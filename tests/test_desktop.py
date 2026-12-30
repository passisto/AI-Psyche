"""Parcours local du bureau, exclusivement sur des données synthétiques."""

import json
import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from consultation_samples import archive
from test_lettres import Synthetic

from reports import desktop as d
from reports import lettres


class DesktopTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        home = patch.object(d, "HOME", self.root)
        home.start()
        self.addCleanup(home.stop)
        self.src = self.root / "atelier.zip"
        with zipfile.ZipFile(self.src, "w") as z:
            z.writestr("conversations.json", json.dumps(archive("atelier")))
        info = d.dispatch({"action": "preview", "path": str(self.src)})
        self.request = {
            "action": "import",
            "name": "Atelier",
            "path": str(self.src),
            "archive": info["archive"],
        }

    def test_preview_read_only_and_refuse_changed_file(self):
        self.assertEqual(list(self.root.iterdir()), [self.src])
        with zipfile.ZipFile(self.src, "a") as z:
            z.comment = b"modification"
        with self.assertRaisesRegex(d.Refusal, "changé"):
            d.dispatch(self.request)
        self.assertFalse((self.root / "dossiers").exists())

    def test_no_arbitrary_path(self):
        for action in ("rename", "open", "generate"):
            with self.assertRaises(d.Refusal):
                d.dispatch(
                    {"action": action, "id": "../atelier", "name": "A", "model": "14b"}
                )

    @unittest.skipUnless(d.IMPORTER.is_file(), "Compiler le binaire Rust release")
    def test_import_rename_duplicate(self):
        key = d.dispatch(self.request)["id"]
        self.assertEqual(key, d.dispatch(self.request)["id"])
        base = d.dossier(key)
        self.assertEqual((base / "patient.key").stat().st_mode & 0o777, 0o600)
        self.assertFalse(
            (base / "patient.db").read_bytes().startswith(b"SQLite format")
        )
        d.dispatch({"action": "rename", "id": key, "name": "Peinture"})
        self.assertEqual(d.collection()["people"][key]["name"], "Peinture")

    @unittest.skipUnless(
        os.environ.get("AI_PSYCHE_PDF_TEST") and d.IMPORTER.is_file(),
        "Recette bureau avec Rust et PDF",
    )
    def test_pipeline(self):
        key = d.dispatch(self.request)["id"]
        request = {"action": "generate", "id": key, "model": "14b"}
        previous = [
            d.HOME / "consultations" / f"consultation-{key}-14b{suffix}" / "output/pdf"
            for suffix in ("", "-voix2", "-verdict1-42", "-verdict1-sources1-42",
                           "-verdict1-courrier1-42")
        ]
        for old in previous:
            old.mkdir(parents=True)
            (old / "detail.pdf").write_bytes(b"ancien")
        with (
            patch(
                "reports.voice.Expert", return_value=Synthetic(lettres.CHOICES[0])
            ) as engine,
            patch.object(d, "emit") as events,
        ):
            ident = d.dispatch(request)["id"]
            for old in previous:
                self.assertNotEqual(ident, old.parents[1].name)
                self.assertEqual((old / "detail.pdf").read_bytes(), b"ancien")
            self.assertEqual(ident, d.dispatch(request)["id"])
            engine.assert_called_once()
            self.assertEqual(events.call_args.kwargs["index"], len(d.STEPS))
        report = d.dispatch({"action": "open", "id": ident})
        self.assertEqual(report["format"], "courrier1")
        self.assertIn("signature", report["synthese"])
        self.assertIn("paragraphe8", report["detail"])
        with patch.object(d, "Expert") as expert:
            for sid, answer, error in [
                ("inconnu", "Une réponse", ValueError),
                (next(iter(report["sources"])), "« citation inventée »", d.Refusal),
            ]:
                expert.return_value.infer.return_value = (
                    json.dumps({"réponse": answer, "sources": [sid]}),
                    1,
                )
                with self.assertRaises(error):
                    d.ask(ident, "Que remarques-tu ?")
        with (Path(report["pdf"]) / "detail.pdf").open("ab") as out:
            out.write(b"\n")
        with self.assertRaisesRegex(d.Refusal, "PDF"):
            d.consult(ident)
