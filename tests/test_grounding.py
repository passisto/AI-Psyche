"""Archives et rédactions entièrement synthétiques."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from consultation_samples import archive
from reports import grounding, lettres
from reports.consultation.writer import RejectedDraft
from reports.voice import Expert, PROFILES
from test_lettres import Synthetic


class ObservationTests(unittest.TestCase):
    def test_generation_bias_is_scoped_to_the_known_model_and_prompt(self):
        for model, prompt, task, expected in (
            ("30b", "lettres/present", {"projection": "Futur"}, 5),
            ("30b", "lettres/present", {}, 4),
            ("30b", "lettres/instruct", {}, 0),
            ("30b", "lettres/revue", {}, 0),
            ("14b", "lettres/present", {"projection": "Futur"}, 0),
        ):
            profile = PROFILES[model]
            with patch("reports.voice.sha", return_value=profile.digest):
                engine = Expert(profile)
            with patch("reports.voice.subprocess.run") as run:
                run.return_value.stdout = b"{} [end of text]\n"
                engine.infer(prompt, task, {}, 60, 42, instructions="Test", editorial=True)
                self.assertEqual(run.call_args.args[0].count("--logit-bias"), expected)

    def test_past_habits_and_sensory_claims(self):
        for text in (
            "Je t’ai vue soulever la tasse.",
            "Je l’ai vu ce matin.",
            "Tu as toujours ce petit geste.",
            "Hier, tu souriais en silence.",
            "Je me souviens de notre première journée.",
            "Je te vois tourner les pages.",
            "Tu m'as confié ton projet.",
            "Tu as posé ta valise.",
            "Je t’AI\u00a0entendu rire.",
            "Comme d’habitude, tu gardes le silence.",
            "Tu as dit que le titre était parfait.",
            "J’entends ta voix.",
        ):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "souvenir"):
                grounding.check_memories(text)

    def test_reading_and_future_are_distinct_from_observation(self):
        for text in (
            "Je lis ta demande et je peux mal comprendre ce que tu attends.",
            "Quand tu poses une question, je vérifie le mot qui change.",
            "Je te confierai les crayons dans ce futur imaginaire.",
            "Je te laisserai choisir ce que tu garderas.",
        ):
            grounding.check_memories(text)
        row = {"titre": "Une virgule"}
        with self.assertRaisesRegex(ValueError, "futur"):
            grounding.check_section("fin", row, ["Je te lirai la fin.", "Tu poses un livre."])
        grounding.check_section("fin", row, ["Je te lirai la fin.", "J'en ferai un jeu."])
        for key in ("scène", "surprise"):
            with self.assertRaisesRegex(ValueError, "futur"):
                grounding.check_section(key, row, ["Je te montre le papier.", "Je te lirai la fin."])
            with self.assertRaisesRegex(ValueError, "souvenir"):
                grounding.check_section(key, row, ["Je te lirai la fin.", "Tu ouvres la bouche."])
            grounding.check_section(key, row, ["Je te lirai la fin.", "Le mot s'envolera."])

    def test_request_anchor_excludes_commissioned_text(self):
        req = "Raccourcis : ton voisin prépare un marathon."
        row = {"titre": "Le verbe"}
        self.assertEqual(grounding.anchors(req), ["raccourcis"])
        with self.assertRaisesRegex(ValueError, "repères"):
            grounding.check_section("premier", row, ["Je te parle du marathon."], req)
        grounding.check_section("premier", row, ["Je raccourcis ta phrase."], req)
        self.assertEqual(grounding.anchors("OK"), [])

    def test_only_a_complete_statement_of_a_supported_request_is_allowed(self):
        source = "Traduis cette phrase en italien."
        grounding.check_memories("Je lis ta phrase. Tu as demandé une traduction.", source)
        for text, request in (
            ("Tu as demandé une traduction.", "Résume ce texte : traduis cette phrase."),
            ("Tu as demandé une traduction.", None),
            ("Tu as demandé une traduction dimanche.", source),
            ("En colère, tu as demandé une traduction.", source),
            ("Tu as demandé une traduction. Je t’ai vu sourire.", source),
        ):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "souvenir"):
                grounding.check_memories(text, request)


class GenerationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "dialogues.json"
        self.src.write_text(json.dumps(archive("atelier")))

    def test_rejection_retry_and_raw_history_on_both_models(self):
        for model in ("14b", "30b"):
            root = self.root / model
            engine = Synthetic(lettres.CHOICES[0])
            engine.profile = PROFILES[model]
            history, plan = lettres.prepare(self.src, root, engine)
            infer = engine.infer
            stages = {"rencontre": "confidence", "verdict": "decision", "fin": "dernier"}
            refused = {}

            def propose(prompt, data, schema, *args, **kwargs):
                raw, duration = infer(prompt, data, schema, *args, **kwargs)
                out = json.loads(raw)
                for key, name in stages.items():
                    if key not in out or (key == "fin" and "accord" in out):
                        continue
                    if name not in refused:
                        out[key]["paragraphe1"] += " Je t’ai vu ouvrir un colis."
                        raw = refused[name] = json.dumps(out)
                    else:
                        self.assertIn("souvenir", data["contrôle"])
                return raw, duration

            with patch.object(engine, "infer", side_effect=propose):
                book = lettres.assemble(engine, root, plan)
            self.assertEqual(set(refused), set(stages.values()))
            for name, raw in refused.items():
                trace, = root.glob(f"{name}-*-0.json")
                self.assertEqual(json.loads(trace.read_bytes())["brut"], raw)
            self.assertEqual(book, lettres.assemble(lettres.Replay(engine.profile), root, plan))
            lettres.validate_book(history, book)
            for field in (book["entêtes"], book["synthese"]["fin"], book["detail"]["aveu"]):
                key = "detail" if field is book["entêtes"] else "titre"
                with patch.dict(field, {key: "Je me souviens de toi"}):
                    with self.assertRaisesRegex(ValueError, "souvenir"):
                        lettres.validate_book(history, book)

    def test_isolated_dialogues_and_targeted_retry(self):
        engine = Synthetic(lettres.CHOICES[0])
        engine.profile = PROFILES["30b"]
        _, plan = lettres.prepare(self.src, self.root, engine)
        infer = engine.infer
        order = []

        def propose(prompt, data, schema, *args, **kwargs):
            key, = schema["properties"]
            order.append(key)
            self.assertNotIn("décision", data["plan"])
            if key in ("premier", "second"):
                self.assertEqual(list(data["plan"]["consignes reçues"]), [lettres.scene_id(key, plan)])
            raw, duration = infer(prompt, data, schema, *args, **kwargs)
            if key == "second" and order.count("second") == 1:
                row = json.loads(raw)
                row[key]["titre"] = "La dernière fois"
                raw = json.dumps(row)
            return raw, duration

        with patch.object(engine, "infer", side_effect=propose):
            parts = lettres.opening(engine, self.root, plan)
        self.assertEqual(list(parts), list(lettres.OPENING))
        self.assertEqual(order, ["rencontre", "premier", "plaisir", "second", "second", "aveu"])

    def test_persistent_memory_in_short_letter_blocks_both_pdfs(self):
        class BadSummary(Synthetic):
            def infer(self, prompt, data, schema, *args, **kwargs):
                raw, duration = super().infer(prompt, data, schema, *args, **kwargs)
                if "accord" in schema["properties"] and "fin" in schema["properties"]:
                    out = json.loads(raw)
                    out["fin"]["paragraphe1"] += " Tu m’as raconté ton voyage."
                    raw = json.dumps(out)
                return raw, duration

        with patch("reports.voice.Expert", return_value=BadSummary(lettres.CHOICES[0])):
            with self.assertRaisesRegex(RejectedDraft, "souvenir"):
                lettres.run_chapters(self.src, self.root)
        self.assertFalse((self.root / "output").exists())
        traces = list((self.root / "travail").glob("synthese-*.json"))
        self.assertEqual(len(traces), 6)
        self.assertEqual(len({t.name.split("-")[1] for t in traces}), 2)

    def test_verbatim_archive_is_preserved(self):
        engine = Synthetic(lettres.CHOICES[0])
        history, plan = lettres.prepare(self.src, self.root, engine)
        sid = plan["scènes"][0]
        original = "Hier je t’ai vu. Raccourcis cette phrase."
        history["échanges"][sid]["propriétaire"] = original
        plan["échanges"][sid]["propriétaire"] = original
        book = lettres.assemble(engine, self.root, plan)
        lettres.validate_book(history, book)
        for name in ("detail", "synthese"):
            rows = lettres.sections(history, book, name)
            self.assertIn(("quote", original), [block for _, _, blocks in rows for block in blocks])
