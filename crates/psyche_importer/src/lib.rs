//! Import transactionnel de sources locales. Les identifiants sont propres au patient.
use anyhow::{anyhow, bail, ensure, Context, Result};
use rusqlite::{params, Connection, Transaction};
use serde::de::{Deserializer as _, Error as _, SeqAccess, Visitor};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{
    fmt,
    fs::{self, File},
    io::{self, BufRead, BufReader, Read},
    path::Path,
};

const MAX_SOURCE: u64 = 4 << 30;
const MAX_TURN: usize = 8 << 20;
const FORMAT: &str = "1.0";

pub struct Store(Connection);

impl Store {
    pub fn connection(&self) -> &Connection {
        &self.0
    }
}

pub fn open_store(path: &Path, key: &[u8]) -> Result<Store> {
    ensure!(
        key.len() == 32,
        "La clé doit contenir exactement 32 octets."
    );
    let db = Connection::open(path)?;
    let hex: String = key.iter().map(|b| format!("{b:02x}")).collect();
    db.execute_batch(&format!("PRAGMA key = \"x'{hex}'\";"))?;
    let cipher: String = db.query_row("PRAGMA cipher_version", [], |r| r.get(0))?;
    ensure!(!cipher.is_empty(), "Chiffrement SQLCipher indisponible.");
    db.execute_batch("PRAGMA foreign_keys=ON; PRAGMA temp_store=MEMORY;
        CREATE TABLE IF NOT EXISTS imports(id INTEGER PRIMARY KEY, patient TEXT NOT NULL, file TEXT NOT NULL, member TEXT NOT NULL, digest TEXT, UNIQUE(patient,file,member,digest));
        CREATE TABLE IF NOT EXISTS versions(id INTEGER PRIMARY KEY, patient TEXT NOT NULL, provider TEXT NOT NULL, conversation TEXT NOT NULL, node TEXT NOT NULL, record TEXT NOT NULL, UNIQUE(patient,provider,conversation,node,record));
        CREATE TABLE IF NOT EXISTS evidence(source INTEGER REFERENCES imports ON DELETE CASCADE, version INTEGER REFERENCES versions, locator TEXT NOT NULL, PRIMARY KEY(source,version,locator));")?;
    Ok(Store(db))
}

struct Sink<'a> {
    tx: &'a Transaction<'a>,
    patient: &'a str,
    provider: &'a str,
    source: i64,
    count: usize,
}

impl Sink<'_> {
    fn save(&mut self, conversation: &str, node: &str, record: Value, locator: &str) -> Result<()> {
        let args = params![
            self.patient,
            self.provider,
            conversation,
            node,
            record.to_string()
        ];
        self.tx.execute("INSERT INTO versions(patient,provider,conversation,node,record) VALUES(?,?,?,?,?) ON CONFLICT DO NOTHING", args)?;
        self.tx.execute("INSERT OR IGNORE INTO evidence SELECT ?,id,? FROM versions WHERE patient=? AND provider=? AND conversation=? AND node=? AND record=?",
            params![self.source,locator,self.patient,self.provider,conversation,node,record.to_string()])?;
        self.count += 1;
        Ok(())
    }

    fn conversation(&mut self, c: Value, index: usize, stream: &str) -> Result<()> {
        let mapping = c["mapping"]
            .as_object()
            .context("Champ mapping absent ou invalide.")?;
        let generated = format!("local:{stream}:{index}");
        let id = c["conversation_id"]
            .as_str()
            .or(c["id"].as_str())
            .unwrap_or(&generated);
        let prefix = format!("/{index}");
        self.save(id, "conversation", json!({"schema_version":FORMAT,"title":c["title"],"current_node":c["current_node"],"model":c["default_model_slug"]}), &prefix)?;
        for (node_id, node) in mapping {
            ensure!(
                node.is_object(),
                "Nœud invalide dans la conversation {index}."
            );
            let m = &node["message"];
            ensure!(m.is_null() || m.is_object(), "Message invalide.");
            let body = &m["content"];
            let content = body["parts"].as_array().map(|parts| {
                parts
                    .iter()
                    .filter_map(Value::as_str)
                    .collect::<Vec<_>>()
                    .join("\n")
            });
            let locator = format!(
                "{prefix}/mapping/{}",
                node_id.replace('~', "~0").replace('/', "~1")
            );
            self.save(id, &format!("node:{node_id}"), json!({
                "schema_version":FORMAT,"node_id":node_id,"parent_id":node["parent"],"children":node["children"],
                "message_id":m["id"],"role":m["author"]["role"],"timestamp":m["create_time"],
                "model":m["metadata"]["model_slug"],"content":content,"source_content":body,
                "attachments":m["metadata"]["attachments"],"has_message":!m.is_null()
            }), &locator)?;
        }
        Ok(())
    }
}

struct Conversations<'s, 't>(&'s mut Sink<'t>, &'s str);
impl<'de> Visitor<'de> for Conversations<'_, '_> {
    type Value = ();
    fn expecting(&self, f: &mut fmt::Formatter) -> fmt::Result {
        f.write_str("un tableau de conversations")
    }
    fn visit_seq<A: SeqAccess<'de>>(self, mut seq: A) -> Result<(), A::Error> {
        let mut i = 0;
        while let Some(c) = seq.next_element::<Value>()? {
            self.0
                .conversation(c, i, self.1)
                .map_err(A::Error::custom)?;
            i += 1;
        }
        Ok(())
    }
}

struct Hashed<R>(R, Sha256);
impl<R: Read> Read for Hashed<R> {
    fn read(&mut self, out: &mut [u8]) -> io::Result<usize> {
        let n = self.0.read(out)?;
        self.1.update(&out[..n]);
        Ok(n)
    }
}

fn save_turn(
    sink: &mut Sink,
    stream: &str,
    start: usize,
    end: usize,
    role: &str,
    body: &str,
) -> Result<()> {
    let node = format!("line:{start}");
    sink.save(
        stream,
        &node,
        json!({"schema_version":FORMAT,"message_id":node,"role":role,"content":body,
        "parent_id":null,"timestamp":null,"model":null}),
        &format!("lines:{start}-{end}"),
    )
}

fn transcript(reader: impl Read, sink: &mut Sink, stream: &str) -> Result<()> {
    let mut reader = BufReader::new(reader);
    let mut body = String::new();
    let mut role = "unknown";
    let mut start = 1;
    let mut number = 0;
    let mut line = String::new();
    loop {
        line.clear();
        let n = (&mut reader)
            .take(MAX_TURN as u64 + 1)
            .read_line(&mut line)?;
        if n == 0 {
            break;
        }
        ensure!(n <= MAX_TURN, "Ligne trop longue.");
        number += 1;
        let raw = line.trim_end_matches(['\r', '\n']);
        let split = raw.split_once(':').and_then(|(label, rest)| {
            let role = match label.to_ascii_lowercase().as_str() {
                "user" | "utilisateur" => "user",
                "assistant" => "assistant",
                "system" | "système" => "system",
                _ => return None,
            };
            Some((role, rest.strip_prefix(' ').unwrap_or(rest)))
        });
        if let Some((new_role, rest)) = split {
            if number > start && (!body.trim().is_empty() || role != "unknown") {
                save_turn(sink, stream, start, number - 1, role, &body)?;
            }
            start = number;
            role = new_role;
            body.clear();
            body.push_str(rest);
        } else {
            if number > start {
                body.push('\n');
            }
            body.push_str(raw);
        }
        ensure!(body.len() <= MAX_TURN, "Tour de parole trop long.");
    }
    if !body.trim().is_empty() || role != "unknown" {
        save_turn(sink, stream, start, number, role, &body)?;
    }
    Ok(())
}

fn ingest(
    tx: &Transaction,
    patient: &str,
    file: &str,
    member: &str,
    input: impl Read,
    plain: bool,
) -> Result<usize> {
    tx.execute(
        "INSERT INTO imports(patient,file,member) VALUES(?,?,?)",
        params![patient, file, member],
    )?;
    let source = tx.last_insert_rowid();
    let stream = format!("{:x}", Sha256::digest(serde_json::to_vec(&(file, member))?));
    let mut reader = Hashed(input, Sha256::new());
    let mut sink = Sink {
        tx,
        patient,
        source,
        provider: if plain { "generic" } else { "openai" },
        count: 0,
    };
    if plain {
        transcript(&mut reader, &mut sink, &stream)?;
    } else {
        let mut parser = serde_json::Deserializer::from_reader(BufReader::new(&mut reader));
        parser.deserialize_seq(Conversations(&mut sink, &stream))?;
        parser.end()?;
    }
    ensure!(sink.count > 0, "Source vide.");
    let digest = format!("{:x}", reader.1.finalize());
    let duplicate = tx.query_row(
        "SELECT EXISTS(SELECT 1 FROM imports WHERE patient=? AND file=? AND member=? AND digest=?)",
        params![patient, file, member, digest],
        |r| r.get::<_, bool>(0),
    )?;
    if duplicate {
        tx.execute("DELETE FROM imports WHERE id=?", [source])?;
    } else {
        tx.execute(
            "UPDATE imports SET digest=? WHERE id=?",
            params![digest, source],
        )?;
    }
    Ok(sink.count)
}

/// Chaque fichier ou archive forme une seule transaction.
pub fn import(db: &mut Store, patient: &str, path: &Path) -> Result<usize> {
    ensure!(!patient.trim().is_empty(), "Identifiant patient vide.");
    let file = File::open(path)?;
    ensure!(
        file.metadata()?.len() <= MAX_SOURCE,
        "Source trop volumineuse."
    );
    let name = fs::canonicalize(path)?
        .into_os_string()
        .into_string()
        .map_err(|_| anyhow!("Chemin non UTF-8."))?;
    let tx = db.0.transaction()?;
    let count = match path
        .extension()
        .and_then(|s| s.to_str())
        .unwrap_or("")
        .to_ascii_lowercase()
        .as_str()
    {
        "json" => ingest(&tx, patient, &name, "", file, false)?,
        "txt" => ingest(&tx, patient, &name, "", file, true)?,
        "zip" => {
            let mut archive = zip::ZipArchive::new(file)?;
            ensure!(archive.len() <= 10000, "Archive contenant trop d’entrées.");
            let mut total = 0u64;
            let mut count = 0;
            let mut names = std::collections::HashSet::new();
            for index in 0..archive.len() {
                let entry = archive.by_index(index)?;
                let member = entry.name().to_owned();
                ensure!(
                    entry.enclosed_name().is_some()
                        && !member.contains('\\')
                        && !entry.is_symlink(),
                    "Chemin d’archive refusé."
                );
                total = total
                    .checked_add(entry.size())
                    .context("Taille invalide.")?;
                ensure!(
                    total <= MAX_SOURCE,
                    "Archive décompressée trop volumineuse."
                );
                let basename = member.rsplit('/').next().unwrap_or("");
                let numbered = basename
                    .strip_prefix("conversations-")
                    .and_then(|n| n.strip_suffix(".json"))
                    .is_some_and(|s| !s.is_empty() && s.bytes().all(|b| b.is_ascii_digit()));
                if basename == "conversations.json" || numbered {
                    ensure!(names.insert(member.clone()), "Entrée ZIP dupliquée.");
                    let size = entry.size();
                    let mut limited = entry.take(size + 1);
                    count += ingest(&tx, patient, &name, &member, &mut limited, false)?;
                    ensure!(limited.limit() == 1, "Taille de membre ZIP incohérente.");
                }
            }
            ensure!(count > 0, "Aucun fichier conversations JSON reconnu.");
            count
        }
        _ => bail!("Formats acceptés : JSON ChatGPT, ZIP ChatGPT, TXT UTF-8."),
    };
    tx.commit()?;
    Ok(count)
}
