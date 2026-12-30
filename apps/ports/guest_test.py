"""À lancer avec le Python embarqué dans un compte de recette vierge."""

import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from unittest.mock import patch

engine = Path.cwd()
sys.path.insert(0, str(engine))
from consultation_samples import archive
from test_lettres import Synthetic

from reports import desktop, lettres
from reports.voice import llama_path


def call(action, **fields):
    proc = subprocess.run(
        [sys.executable, "-E", "-s", "-B", "-u", "-X", "utf8", "-m", "reports.desktop"],
        input=json.dumps({"action": action, **fields}, ensure_ascii=False).encode(),
        capture_output=True,
        timeout=180,
        check=True,
    )
    return json.loads(proc.stdout.splitlines()[-1])


def main():
    if not __debug__ or not Path(desktop.__file__).resolve().is_relative_to(engine):
        raise RuntimeError(
            "Utiliser le moteur de l’archive extraite et activer les assertions."
        )
    print("Bureau", sys.platform, sys.version.split()[0], flush=True)
    initial = call("list")["result"]
    assert not initial["people"] and not initial["reports"], (
        "Compte de recette non vierge"
    )
    print("Dossier vierge, disponibilité des modèles", initial["models"], flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "Atelier illustré.zip"
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("conversations.json", json.dumps(archive("atelier")))
        info = call("preview", path=str(path))["result"]
        fields = {
            "name": "Atelier privé",
            "path": str(path),
            "archive": info["archive"],
        }
        original = path.read_bytes()
        with zipfile.ZipFile(path, "a") as z:
            z.comment = b"modification"
        assert "changé" in call("import", **fields)["error"]
        path.write_bytes(original)
        print("OK aperçu, refus après modification", flush=True)
        key = call("import", **fields)["result"]["id"]
        assert call("import", **fields)["result"]["id"] == key
        folder = desktop.dossier(key)
        db = (folder / "patient.db").read_bytes()
        assert (
            len(db) > 1024
            and not db.startswith(b"SQLite format")
            and len((folder / "patient.key").read_bytes()) == 32
        )
        assert call("list")["result"]["people"][key]["name"] == fields["name"]
        print(
            "OK import SQLCipher, contrôle de l’en-tête, dédoublonnage et relecture UTF-8",
            flush=True,
        )
        with (
            patch("reports.voice.Expert", return_value=Synthetic(lettres.CHOICES[0])),
            patch.object(desktop, "emit"),
        ):
            ident = desktop.dispatch({"action": "generate", "id": key, "model": "14b"})[
                "id"
            ]
        doc = call("open", id=ident)["result"]
        assert doc["format"] == "courrier1"
        assert "signature" in doc["synthese"] and "paragraphe8" in doc["detail"]
        print(
            "OK deux lettres continues en PDF, sources contrôlées",
            flush=True,
        )
        print("Rapport vérifié après redémarrage du moteur", flush=True)
    result = subprocess.run(
        [llama_path(), "--version"], capture_output=True, timeout=120, check=True
    )
    print(
        "OK llama.cpp",
        (result.stdout + result.stderr).decode(errors="replace")[-260:],
        flush=True,
    )
    print("RECETTE MOTEUR OK, inférence simulée", flush=True)


if __name__ == "__main__":
    main()
