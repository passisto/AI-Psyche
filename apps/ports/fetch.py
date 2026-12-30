"""Téléchargement de préparation seulement. Jamais appelé par le produit."""

import concurrent.futures
import hashlib
import json
import os
import subprocess
from pathlib import Path

cache = Path(os.environ["PORTS"])
sources = json.loads(Path(__file__).with_name("dependencies.json").read_text())


def fetch(entry):
    name, (url, digest) = entry
    file = cache / name
    if not file.exists():
        part = file.with_suffix(file.suffix + ".part")
        subprocess.run(["curl", "--retry", "3", "-fsSL", url, "-o", part], check=True)
    else:
        part = file
    with part.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Empreinte incorrecte pour {name}")
    if part != file:
        part.rename(file)
    print("OK", name, flush=True)


if __name__ == "__main__":
    cache.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch, sources.items()))
