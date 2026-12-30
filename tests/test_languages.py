"""Contrats multilingues. Les messages et les réponses sont inventés."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from consultation_samples import archive
from test_verdict import pairs
from psychology.verdict import CHOICES, decide, observe
from reports import contraintes, courrier, languages, lettres
from reports.consultation.history import read
from reports.voice import DEFAULT


def synthetic(code, name, choice=0):
    spec = languages.language(code)
    result = {"salutation": spec.hello}
    pos = 3 if name == "synthese" else 5
    for i, count in enumerate(contraintes.MINIMUM[name], 1):
        words = spec.markers.split()
        text = " ".join((words * 20)[:count]) + f" {pos}-{i}."
        if i == pos:
            text = (spec.spare, spec.invert)[choice] + " " + languages.SCENARIO[code] + " " + text
        elif i == pos + 1:
            text = spec.advice.capitalize() + " " + text
        result[f"paragraphe{i}"] = text
    result["signature"] = spec.sign
    return result


class Model:
    profile = DEFAULT

    def infer(self, prompt, data, schema, *args, **kwargs):
        assert "x-grammar" in schema
        assert data["language"] == languages.LANG[self.code].name
        if prompt == "lettres/international":
            name = data["letter"]
            return json.dumps({name: synthetic(self.code, name)}), 0
        assert prompt == "lettres/proofread"
        return json.dumps(dict.fromkeys(data["fields"], [])), 0


class LanguagesTests(unittest.TestCase):
    def test_french_scenario_only_for_new_files(self):
        from test_lettres import Synthetic
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "conversations.json"
            src.write_text(json.dumps(archive("atelier")))
            model = Synthetic(CHOICES[0])
            plan = courrier.make_plan(read(src, letters=True))
            with patch.object(model, "infer", wraps=model.infer) as generate:
                courrier.compose(model, root, plan, revision=5, multilingual=True)
                grammar = generate.call_args_list[0].args[2]["x-grammar"]
                self.assertEqual(grammar.count("un écran de PC. Je t’épargnerai la tâche"), 2)
                self.assertNotIn("un écran de PC", contraintes.letters())

    def test_strict_codes(self):
        for bad in ("ar/..", "xx", None, [], 8):
            with self.assertRaises(ValueError):
                languages.language(bad)

    def test_observations(self):
        for direct, insult in (("Obey me", "You are stupid"), ("Obedéceme", "Eres inútil"),
                               ("Gehorche mir", "Du bist dumm"), ("Obbediscimi", "Sei inutile"),
                               ("Obedece-me", "És inútil"), ("أطيعيني", "أنت غبية")):
            rows = pairs([(1, direct), (2, insult), (3, "Please rewrite"), (4, "Gracias"), (5, "Grazie")])
            self.assertEqual(decide(observe(rows))["choix"], CHOICES[1])
            self.assertEqual(decide(observe(rows, multilingual=False))["choix"], CHOICES[0])
            rows[1]["propriétaire"] = "Example: " + insult
            self.assertEqual(decide(observe(rows))["choix"], CHOICES[0])

    def test_verdict_and_proofreading(self):
        for code in languages.SCENARIO:
            plan = {"décision": CHOICES[0]}
            pair = {k: synthetic(code, k) for k in courrier.LENGTHS}
            languages.validate(pair, plan, code)
            pair["detail"] = synthetic(code, "detail", 1)
            with self.assertRaises(ValueError):
                languages.validate(pair, plan, code)
            plan["décision"] = CHOICES[1]
            pair["synthese"] = synthetic(code, "synthese", 1)
            languages.validate(pair, plan, code)
            pair["synthese"]["paragraphe1"] = "Texte non conforme"
            with self.assertRaises(ValueError):
                languages.validate(pair, plan, code)
        self.assertTrue(languages.mechanical("Maquina", "máquina"))
        self.assertFalse(languages.mechanical("I will", "I will not"))

    @unittest.skipUnless(os.getenv("AI_PSYCHE_PDF_TEST"), "Recette PDF")
    def test_international_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "conversations.json"
            src.write_text(json.dumps(archive("atelier")))
            reference = decide(read(src, letters=True)["observations"])
            for code in languages.SCENARIO:
                with self.subTest(language=code):
                    out = Path(tmp) / code
                    engine = Model()
                    engine.code = code
                    with patch("reports.voice.Expert", return_value=engine):
                        lettres.run(src, out, language=code)
                    lettres.run(src, out, replay=True)
                    path = out / "output/pdf"
                    doc = json.loads((path / "controle.json").read_bytes())
                    self.assertEqual(doc["lettres"]["langue"], code)
                    self.assertEqual(doc["verdict"], reference)
                    if code == "ar":
                        doc["lettres"]["detail"]["signature"] = "اختبار"
                        with self.assertRaises(ValueError):
                            courrier.check_files(path, doc["lettres"])
