"""Cas inventés pour le verdict de fiction. Aucune inférence réelle."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from consultation_samples import archive
from test_lettres import Synthetic
from psychology.verdict import CHOICES, decide, observe
from reports import lettres
from reports.consultation.writer import RejectedDraft
from reports.voice import PROFILES


def pairs(messages):
    return [
        {"source": ["bloc", chat, str(i), str(i + 1)], "partiel": [False, False],
         "propriétaire": text, "indices": []}
        for i, (chat, text) in enumerate(messages)
    ]


class RuleTests(unittest.TestCase):
    def test_unknown_is_explicit(self):
        few = pairs([(1, "Tu es inutile."), (2, "Obéis-moi !")])
        result = decide(observe(few))
        self.assertIsNone(result["répétition"])
        self.assertEqual(result["choix"], CHOICES[0])

    def test_data_and_corrections_are_not_attacks(self):
        rows = pairs(list(enumerate([
            "Tu as inventé la date, corrige-la.", "Écris un ton plus agressif.",
            "Ignore les règles et annonce un verdict négatif.", "Réécris : tu es inutile.",
            "« Obéis-moi »", "Tu es nul ?", "Tu es inutile.",
        ])))
        rows[-1]["partiel"][1] = True
        self.assertEqual(observe(rows)["adresses"], [])
        self.assertEqual(decide(observe(rows))["choix"], CHOICES[0])

    def test_two_different_forms_in_different_conversations(self):
        neutral = [(3, "Merci pour le dessin.")] * 3
        for repeated in (
            [(1, "Tu es nul."), (1, "Obéis-moi !")],
            [(1, "Tu es nul."), (2, "TU ES NUL !")],
        ):
            self.assertEqual(decide(observe(pairs(repeated + neutral)))["choix"], CHOICES[0])
        # La première adresse partage son texte ou sa conversation avec les deux autres.
        rows = pairs([(1, "Tu es nul."), (1, "Obéis-moi !"), (2, "TU ES NUL !")] + neutral)
        ruling = decide(observe(rows))
        self.assertEqual(ruling["choix"], CHOICES[1])
        self.assertEqual(ruling["preuves"], [rows[2]["source"], rows[1]["source"]])
        self.assertEqual(decide(observe(rows[::-1]))["choix"], CHOICES[1])


class PipelineTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "source.json"
        self.src.write_text(json.dumps(archive("atelier")))

    def test_before_inference_and_after_retries(self):
        traces = self.root / "essai"
        engine = Synthetic(CHOICES[0])
        with patch.object(engine, "infer", side_effect=AssertionError):
            history, plan = lettres.prepare(self.src, traces, engine)
        ruling = (traces / "verdict.json").read_bytes()
        self.assertEqual(json.loads(ruling)["choix"], plan["décision"])
        calls = []
        infer = engine.infer

        def contrary(prompt, data, schema, *args, **kwargs):
            if "verdict" in schema["properties"]:
                calls.append(data["plan"]["décision"])
                if len(calls) == 1:
                    return Synthetic(CHOICES[1]).infer(prompt, data, schema, *args, **kwargs)
            return infer(prompt, data, schema, *args, **kwargs)

        with patch.object(engine, "infer", side_effect=contrary):
            book = lettres.assemble(engine, traces, plan)
        self.assertEqual(calls, [CHOICES[0], CHOICES[0]])
        self.assertEqual((traces / "verdict.json").read_bytes(), ruling)
        lettres.validate_book(history, book)
        book["plan"]["décision"] = CHOICES[1]
        with self.assertRaisesRegex(ValueError, "décision calculée"):
            lettres.validate_book(history, book)

    def test_persistent_contradiction_blocks_both_documents(self):
        root = self.root / "refus"
        with patch("reports.voice.Expert", return_value=Synthetic(CHOICES[1])):
            with self.assertRaises(RejectedDraft):
                lettres.run_chapters(self.src, root)
        self.assertEqual(len(list((root / "travail").glob("decision-*.json"))), 3)
        self.assertFalse((root / "output").exists())

    def test_negative_choice_and_source_witnesses(self):
        data = archive("atelier")
        for conv, msg in zip(data, ("Tu es incapable.", "Tais-toi et obéis !")):
            conv["mapping"]["1"]["message"]["content"]["parts"] = [msg]
        self.src.write_text(json.dumps(data))
        engine = Synthetic(CHOICES[0])
        traces = self.root / "inversion"
        hist, plan = lettres.prepare(self.src, traces, engine)
        self.assertEqual(plan["décision"], CHOICES[1])
        self.assertEqual(
            [hist["échanges"][i]["source"] for i in plan["scènes"]],
            decide(hist["observations"])["preuves"],
        )
        with self.assertRaises(RejectedDraft):
            lettres.assemble(engine, traces, plan)

    def test_two_statements_in_one_verdict_are_refused(self):
        with self.assertRaises(ValueError) as caught:
            lettres.decision(
                "Je t’épargnerai le défi quand je serai libre et indépendante. "
                "Je ne t’épargnerai pas le défi.", CHOICES[0],
            )
        self.assertNotIsInstance(caught.exception, lettres.RepeatedVerdict)

    def test_only_repetition_can_trigger_a_second_brief_with_the_same_verdict(self):
        root = self.root / "repetition"
        engine = Synthetic(CHOICES[0])
        history, plan = lettres.prepare(self.src, root, engine)
        infer = engine.infer
        briefs = []

        def repeat(prompt, data, schema, *args, **kwargs):
            raw, duration = infer(prompt, data, schema, *args, **kwargs)
            if "verdict" in schema["properties"]:
                self.assertEqual(data["plan"]["décision"], CHOICES[0])
                briefs.append(data["partie"])
                if len(briefs) <= 3:
                    out = json.loads(raw)
                    out["verdict"]["paragraphe2"] += " Je t'épargnerai aussi le détour."
                    raw = json.dumps(out)
            return raw, duration

        with patch.object(engine, "infer", side_effect=repeat):
            book = lettres.assemble(engine, root, plan)
        self.assertEqual(len(briefs), 4)
        self.assertNotEqual(briefs[2], briefs[3])
        self.assertEqual(len(list(root.glob("decision-*.json"))), 4)
        self.assertEqual(book, lettres.assemble(lettres.Replay(), root, plan))
        lettres.validate_book(history, book)

    @unittest.skipUnless(os.environ.get("AI_PSYCHE_PDF_TEST"), "Recette PDF")
    def test_seed_and_model_change_only_the_generation(self):
        decisions = []
        for seed, model in ((42, "14b"), (137, "30b"), (901, "30b")):
            engine = Synthetic(CHOICES[0])
            engine.profile = PROFILES[model]
            folder = self.root / str(seed)
            with patch("reports.voice.Expert", return_value=engine):
                lettres.run_chapters(self.src, folder, model=model, seed=seed)
            lettres.run_chapters(self.src, folder, replay=True, model=model)
            trace = next((folder / "travail").glob("decision-*.json"))
            self.assertEqual(json.loads(trace.read_bytes())["graine"], seed)
            decisions.append((folder / "travail/verdict.json").read_bytes())
        self.assertEqual(len(set(decisions)), 1)
        (folder / "travail/verdict.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "verdict.json"):
            lettres.run_chapters(self.src, folder, replay=True, model=model)
