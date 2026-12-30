use anyhow::{ensure, Context, Result};
use std::{env, fs, path::Path};

fn main() -> Result<()> {
    let args: Vec<_> = env::args_os().skip(1).collect();
    ensure!(
        args.len() == 4,
        "Usage : psyche-importer BASE_CHIFFRÉE FICHIER_CLÉ PATIENT HISTORIQUE"
    );
    let key = fs::read(&args[1]).context("Lecture de la clé de 32 octets")?;
    let mut db = psyche_importer::open_store(Path::new(&args[0]), &key)?;
    let n = psyche_importer::import(
        &mut db,
        args[2].to_str().context("Identifiant non UTF-8")?,
        Path::new(&args[3]),
    )?;
    println!("Import terminé. {n} enregistrements sources examinés.");
    Ok(())
}
