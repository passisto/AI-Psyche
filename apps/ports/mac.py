"""Install the vetted dependencies in a newly assembled Apple Silicon app."""
import os
import subprocess
import sys
from pathlib import Path

from package import CACHE, copy, digest, engine_files, python_runtime, rust_licenses


def install(resources):
    py = CACHE / "cpython-darwin.tar.gz"
    if digest(py) != "608715a9847420a9928bdf8d2fb8138b85fdd688880a5f957c25513160597255":
        raise ValueError("Empreinte CPython macOS incorrecte.")
    python_runtime(resources, py, "mac/")
    rust_licenses(resources / "licences")
    engine_files(resources / "engine")
    llama = Path(os.environ["RT"]) / "llama-b13171"
    dest = resources / "llama"
    for pattern in ("LICENSE", "llama-completion", "libggml*.dylib", "libllama.*dylib",
                    "libllama-common.*dylib", "libllama-completion-impl.dylib", "libmtmd.*dylib"):
        for path in llama.glob(pattern):
            if path.is_symlink():
                target = path.readlink()
                if target.name != str(target):
                    raise ValueError(path)
                (dest / path.name).symlink_to(target)
            else:
                copy(path, dest / path.name)
    for path in resources.parent.rglob("*"):
        if path.is_symlink():
            if not path.resolve(strict=True).is_relative_to(resources.parent.resolve()):
                raise ValueError(path)
        elif path.is_file():
            if (path.suffix.lower() in {".gguf", ".pdf", ".db", ".key", ".sqlite", ".pyc"}
                    or path.name in {"patient.json", "historique.json", "controle.json"}
                    or str(Path.home()).encode() in path.read_bytes()):
                raise ValueError(f"Fichier ou chemin privé dans {path}")
            if (path.is_relative_to(resources) and
                    (path.suffix in {".dylib", ".so"} or path.name in {"python3.12", "llama-completion", "psyche-importer"})):
                subprocess.run(["codesign", "--force", "--sign", "-", path], check=True)


if __name__ == "__main__":
    install(Path(sys.argv[1]))
