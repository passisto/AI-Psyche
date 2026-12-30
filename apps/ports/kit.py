"""Crée le kit qui accompagne l'archive Windows, sans donnée de consultation."""

import sys
import zipfile
from pathlib import Path


def build(dest: Path):
    here = Path(__file__).resolve().parent
    tests = here.parents[1] / "tests"
    sources = [
        here / "recette/Relancer-Windows.cmd",
        here / "recette/LIRE-MOI.txt",
        here / "recette/pont.cjs",
        here / "guest_test.py",
        tests / "test_lettres.py",
        tests / "consultation_samples.py",
    ]
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as kit:
        for src in sources:
            raw = src.read_text(encoding="utf-8").replace("\n", "\r\n")
            if src.suffix == ".py":
                compile(raw, src.name, "exec")
            if src.suffix == ".cmd":
                raw.encode("ascii")
            kit.writestr("Recette-Windows/" + src.name, raw.encode("utf-8"))
    with zipfile.ZipFile(dest) as kit:
        assert kit.testzip() is None
        assert len(kit.namelist()) == len(sources)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
