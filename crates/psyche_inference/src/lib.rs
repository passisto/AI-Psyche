use anyhow::{ensure, Context, Result};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{
    fs::File,
    io::{self, Write},
    path::Path,
    process::{Command, Stdio},
};
pub const DIGEST: &str = "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5";
pub fn verify_model(model: &Path) -> Result<()> {
    let mut hash = Sha256::new();
    io::copy(&mut File::open(model)?, &mut hash)?;
    ensure!(
        format!("{:x}", hash.finalize()) == DIGEST,
        "Empreinte GGUF incorrecte"
    );
    Ok(())
}
pub fn generate(
    runtime: &Path,
    model: &Path,
    prompt: &str,
    schema: &str,
    budget: &str,
) -> Result<Value> {
    let mut child = Command::new(runtime)
        .arg("-m")
        .arg(model)
        .args([
            "--offline",
            "--no-escape",
            "--no-conversation",
            "--no-display-prompt",
            "--temp",
            "0",
            "--seed",
            "42",
            "-c",
            "4096",
            "-n",
            budget,
            "--json-schema",
            schema,
            "-f",
            "/dev/stdin",
        ])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    child
        .stdin
        .take()
        .context("Entrée inaccessible")?
        .write_all(prompt.as_bytes())?;
    let out = child.wait_with_output()?;
    ensure!(out.status.success(), "Échec du moteur local");
    let output = std::str::from_utf8(&out.stdout)?.trim();
    let payload = output.strip_suffix(" [end of text]").unwrap_or(output);
    let result: Value = serde_json::from_str(payload).context("Sortie JSON invalide")?;
    Ok(result)
}
