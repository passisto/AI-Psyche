use anyhow::Result;
use psyche_importer::Store;
use psyche_importer::{import, open_store};
use serde_json::{json, Value};
use std::{
    fs,
    io::Write,
    path::PathBuf,
    sync::atomic::{AtomicUsize, Ordering},
};

struct Case(PathBuf);
impl Case {
    fn new() -> Self {
        static NEXT: AtomicUsize = AtomicUsize::new(0);
        let path = std::env::temp_dir().join(format!(
            "psyche-lot2-{}-{}",
            std::process::id(),
            NEXT.fetch_add(1, Ordering::Relaxed)
        ));
        fs::create_dir(&path).unwrap();
        Self(path)
    }
    fn store(&self) -> Result<Store> {
        open_store(&self.0.join("test.db"), &[19; 32])
    }
    fn file(&self, name: &str, content: &str) -> PathBuf {
        let path = self.0.join(name);
        fs::write(&path, content).unwrap();
        path
    }
}
impl Drop for Case {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn count(db: &Store, table: &str) -> i64 {
    db.connection()
        .query_row(&format!("SELECT count(*) FROM {table}"), [], |r| r.get(0))
        .unwrap()
}

fn sample() -> Value {
    json!([{"id":"conversation-a","title":"Essai","current_node":"b","mapping":{
        "root":{"parent":null,"children":["a","b"],"message":null},
        "a":{"parent":"root","message":{"id":"m1","author":{"role":"assistant"},"content":{"parts":["Premier essai"]}}},
        "b":{"parent":"root","message":{"id":"m2","author":{"role":"assistant"},"content":{"parts":["Autre réponse",{"asset_pointer":"indisponible"}]}}}
    }}])
}

#[test]
fn branches_revisions_provenance_and_isolation() -> Result<()> {
    let c = Case::new();
    let mut db = c.store()?;
    let mut data = sample();
    let path = c.file("chat.json", &data.to_string());
    assert_eq!(import(&mut db, "p", &path)?, 4);
    import(&mut db, "p", &path)?;
    assert_eq!(
        (
            count(&db, "imports"),
            count(&db, "versions"),
            count(&db, "evidence")
        ),
        (1, 4, 4)
    );
    let record: String =
        db.connection()
            .query_row("SELECT record FROM versions WHERE node='node:b'", [], |r| {
                r.get(0)
            })?;
    let b: Value = serde_json::from_str(&record)?;
    assert_eq!(b["parent_id"], "root");
    assert!(b["timestamp"].is_null());
    assert_eq!(
        b["source_content"]["parts"][1]["asset_pointer"],
        "indisponible"
    );
    data[0]["mapping"]["a"]["message"]["content"]["parts"][0] = json!("Essai modifié");
    fs::write(&path, data.to_string())?;
    import(&mut db, "p", &path)?;
    assert_eq!(
        (
            count(&db, "imports"),
            count(&db, "versions"),
            count(&db, "evidence")
        ),
        (2, 5, 8)
    );
    import(&mut db, "autre", &path)?;
    assert_eq!(count(&db, "versions"), 9);
    Ok(())
}

#[test]
fn text_roles_lines_and_append() -> Result<()> {
    let c = Case::new();
    let mut db = c.store()?;
    let initial = "Sans étiquette\nUtilisateur: Bonjour\nsuite\nAssistant: Salut";
    let p = c.file("dialogue.txt", initial);
    import(&mut db, "p", &p)?;
    let (body,role,location):(String,String,String)=db.connection().query_row(
        "SELECT json_extract(record,'$.content'),json_extract(record,'$.role'),locator FROM versions JOIN evidence ON versions.id=evidence.version WHERE node='line:2'",[],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?)))?;
    assert_eq!(
        (body.as_str(), role.as_str(), location.as_str()),
        ("Bonjour\nsuite", "user", "lines:2-3")
    );
    fs::write(&p, format!("{initial}\nUser: Merci"))?;
    import(&mut db, "p", &p)?;
    assert_eq!(count(&db, "versions"), 4);
    Ok(())
}

#[test]
fn malformed_sources_rollback() -> Result<()> {
    let c = Case::new();
    let mut db = c.store()?;
    import(&mut db, "p", &c.file("ok.txt", "Bonjour"))?;
    for (name, body) in [
        ("bad.json", format!("[{},false]", sample()[0])),
        ("extra.json", format!("{} garbage", sample())),
        ("empty.json", "[]".into()),
        ("empty.txt", " \n".into()),
    ] {
        assert!(import(&mut db, "p", &c.file(name, &body)).is_err());
        assert_eq!(
            (
                count(&db, "imports"),
                count(&db, "versions"),
                count(&db, "evidence")
            ),
            (1, 1, 1)
        );
    }
    Ok(())
}

#[test]
fn archive_members_and_atomicity() -> Result<()> {
    let c = Case::new();
    let mut db = c.store()?;
    let p = c.0.join("archive.zip");
    for invalid in [true, false] {
        let mut writer = zip::ZipWriter::new(fs::File::create(&p)?);
        for (name, body) in [
            ("conversations-000.json", sample().to_string()),
            (
                "nested/conversations-001.json",
                if invalid {
                    "[".into()
                } else {
                    sample().to_string()
                },
            ),
        ] {
            writer.start_file(name, zip::write::SimpleFileOptions::default())?;
            writer.write_all(body.as_bytes())?;
        }
        writer.finish()?;
        assert_eq!(import(&mut db, "p", &p).is_err(), invalid);
        assert_eq!(count(&db, "imports"), if invalid { 0 } else { 2 });
    }
    Ok(())
}

#[test]
fn key_required_to_reopen() -> Result<()> {
    let c = Case::new();
    let path = c.0.join("test.db");
    let mut db = c.store()?;
    import(&mut db, "p", &c.file("local.txt", "EXEMPLE_SYNTHETIQUE"))?;
    drop(db);
    let bytes = fs::read(&path)?;
    assert!(!bytes.starts_with(b"SQLite format"));
    assert!(!bytes.windows(19).any(|s| s == b"EXEMPLE_SYNTHETIQUE"));
    assert!(open_store(&path, &[21; 32]).is_err());
    assert_eq!(count(&c.store()?, "versions"), 1);
    Ok(())
}

#[test]
fn unsafe_archive_member_rolls_back() -> Result<()> {
    let c = Case::new();
    let mut db = c.store()?;
    let p = c.0.join("archive.zip");
    let mut writer = zip::ZipWriter::new(fs::File::create(&p)?);
    let options = zip::write::SimpleFileOptions::default();
    writer.start_file("conversations.json", options)?;
    writer.write_all(sample().to_string().as_bytes())?;
    writer.add_symlink("alias", "outside.txt", options)?;
    writer.finish()?;
    assert!(import(&mut db, "p", &p).is_err());
    assert_eq!(count(&db, "imports"), 0);
    Ok(())
}

#[test]
fn cli_import_and_invalid_key() -> Result<()> {
    let c = Case::new();
    let key = c.0.join("local.key");
    let db = c.0.join("store.db");
    let input = c.file("sample.txt", "User: Bonjour");
    for valid in [false, true] {
        fs::write(&key, vec![19; if valid { 32 } else { 1 }])?;
        let result = std::process::Command::new(env!("CARGO_BIN_EXE_psyche-importer"))
            .arg(&db)
            .arg(&key)
            .arg("test")
            .arg(&input)
            .output()?;
        assert_eq!(result.status.success(), valid);
        assert!(String::from_utf8_lossy(&result.stdout).contains("1 enregistrement") == valid);
    }
    Ok(())
}

#[test]
fn fractional_timestamps_survive_import() -> Result<()> {
    let c = Case::new();
    let mut db = c.store()?;
    // Synthetic decimal inputs with more significant digits than the fast parser retains.
    let mut nodes = Vec::new();
    let mut expected = Vec::new();
    for i in 0..128 {
        let timestamp = format!("1800000000.{:09}", 123456789 + i * 139);
        nodes.push(format!(
            r#""n{i}":{{"message":{{"create_time":{timestamp}}}}}"#
        ));
        expected.push(timestamp.parse::<f64>()?);
    }
    let input = format!(
        r#"[{{"id":"synthetic","mapping":{{{}}}}}]"#,
        nodes.join(",")
    );
    import(&mut db, "p", &c.file("timestamps.json", &input))?;
    for (i, timestamp) in expected.iter().enumerate() {
        let record: String = db.connection().query_row(
            "SELECT record FROM versions WHERE node=?",
            [format!("node:n{i}")],
            |r| r.get(0),
        )?;
        let stored: Value = serde_json::from_str(&record)?;
        assert_eq!(stored["timestamp"].as_f64(), Some(*timestamp));
    }
    Ok(())
}
