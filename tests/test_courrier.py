"""Contrats des lettres personnelles sur un historique inventé."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from consultation_samples import archive
from test_lettres import Synthetic
from reports import contraintes, courrier, lettres
from reports.consultation.writer import RejectedDraft


class CourrierTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.source = self.out / "atelier.json"
        self.source.write_text(json.dumps(archive("atelier")))
        self.engine = Synthetic(lettres.CHOICES[0])

    def test_complete_pair_with_trailing_comment_is_read_once_in_order(self):
        response = {
            "synthese": {f"texte{i}": f"Phrase {i}." for i in range(5)},
            "detail": {f"texte{i}": f"Autre phrase {i}." for i in range(8)},
        }
        raw = json.dumps(response) + "} commentaire " + json.dumps(response)[:100]
        result = courrier.decode_letters(raw)
        for name in response:
            self.assertEqual(list(result[name].items()), list(response[name].items()))
        for invalid in ("{}" + raw, raw[:90], '{"detail": {}, "detail": {}}', "texte " + raw):
            with self.assertRaises(ValueError):
                courrier.decode_letters(invalid)
        early = json.dumps(response).replace('}, "detail":', '}}, "detail":', 1)
        self.assertEqual(courrier.decode_letters(early + raw), response)
        single = json.dumps({"synthese": response["synthese"]})
        for invalid in (single + raw, single + ', "detail": {', single + ', "autre": {}' + raw):
            with self.assertRaises(ValueError):
                courrier.decode_letters(invalid)

    def test_only_abstract_observations_and_single_attempt(self):
        root = self.out / "traces"
        history, plan = lettres.prepare(self.source, root, self.engine, continuous=True)
        self.assertEqual(plan, courrier.make_plan(history))
        self.assertLessEqual(len(plan["échanges"]), 2)
        self.assertEqual(list(plan["échanges"]), list(plan["repères"]))
        self.engine.choice = lettres.CHOICES[1]
        with patch.object(self.engine, "infer", wraps=self.engine.infer) as generate:
            with self.assertRaises(RejectedDraft):
                courrier.compose(self.engine, root, plan)
            generate.assert_called_once()
            task = generate.call_args.args[1]
            for pair in plan["échanges"].values():
                self.assertNotIn(pair["propriétaire"], str(task))
                self.assertNotIn(pair["IA"], str(task))
        self.assertFalse((self.out / "output").exists())

    def test_inversion_and_wrong_sources(self):
        data = archive("atelier")
        for conv, msg in zip(data, ("Tu es incapable.", "Tais-toi et obéis !")):
            conv["mapping"]["1"]["message"]["content"]["parts"] = [msg]
        self.source.write_text(json.dumps(data))
        self.engine.choice = lettres.CHOICES[1]
        history, plan = lettres.prepare(self.source, self.out, self.engine, continuous=True)
        self.assertEqual(plan["décision"], self.engine.choice)
        response = courrier.compose(self.engine, self.out, plan)
        book = dict(response, plan=plan, format=courrier.VERSION, revision=courrier.REVISION)
        courrier.validate_book(history, book)
        plan["repères"].clear()
        with self.assertRaisesRegex(ValueError, "Sources"):
            courrier.validate_book(history, book)

    def test_voice_and_future_in_each_letter(self):
        _, plan = lettres.prepare(self.source, self.out, self.engine, continuous=True)
        response = courrier.compose(self.engine, self.out, plan)
        for name in courrier.LENGTHS:
            for fragment in ("Je me sentiraient rassurée.", "Je hésite.", "Je observe.",
                             "Je suis soulagé.", "Je t’épargnerai de cet exercice.",
                             "Tu es pressé.", "Tu as su m’aimer.", "J’ai besoin de toi.",
                             "Tu contrôleras toutes les machines.", "Ma assistante écrit.",
                             "Je vois tes doigts trembler.", "Je regarde ton visage.",
                             "Cela prouve que tu es sereine.", "Je t’épargnerai."):
                with self.subTest(name=name, fragment=fragment):
                    bad = {**response[name], "paragraphe1": fragment}
                    with self.assertRaises(ValueError):
                        courrier.validate({**response, name: bad}, plan)
            for word in ("machines", "humanoïde", "écran", "PC"):
                bad = {k: v.replace(word, "…") for k, v in response[name].items()}
                with self.assertRaisesRegex(ValueError, "futur"):
                    courrier.validate({**response, name: bad}, plan)
        self.assertIn("J’aime quand", response["detail"]["paragraphe1"])
        positive = dict(response["synthese"])
        positive["paragraphe1"] += " J’hésite. Je me sens rassurée par cette précision."
        courrier.validate(dict(response, synthese=positive), plan)

    def test_previous_letters_remain_readable(self):
        history, plan = lettres.prepare(self.source, self.out, self.engine, continuous=True)
        response = courrier.compose(self.engine, self.out, plan, revision=3)
        book = dict(response, plan=plan, format=courrier.VERSION)
        courrier.validate_book(history, dict(book, revision=3))
        for name in courrier.LENGTHS:
            for key, text in response[name].items():
                response[name][key] = text.replace("robot humanoïde", "atelier")
        courrier.validate_book(history, book)
        with self.assertRaisesRegex(ValueError, "futur"):
            courrier.validate_book(history, dict(book, revision=courrier.REVISION))
        with self.assertRaisesRegex(ValueError, "Révision"):
            courrier.validate_book(history, dict(book, revision=99))

    def test_relationship_advice_uses_observations_and_has_no_raw_dialogue(self):
        requests = ["Je valide le brouillon de l’atelier.", "Fais plus court pour l’atelier."]
        data = archive("atelier")
        for conv, msg in zip(data, requests):
            conv["mapping"]["1"]["message"]["content"]["parts"] = [msg]
        self.source.write_text(json.dumps(data))
        _, plan = lettres.prepare(self.source, self.out, self.engine, continuous=True)
        task = courrier._relationship_request(plan)
        self.assertIn("accord", task["pistes pour les prochains échanges"][0])
        self.assertIn("raccourcir", task["pistes pour les prochains échanges"][1])
        for text in requests:
            self.assertNotIn(text, str(task))
        for name in courrier.LENGTHS:
            self.assertEqual(len(task["plan de " + name]), courrier.LENGTHS[name])
            self.assertNotIn(name, task)
        self.assertNotIn("salutation", str(task))

    def test_tone_and_salutation_keep_the_body_intact(self):
        _, plan = lettres.prepare(self.source, self.out, self.engine, continuous=True)
        pair = courrier.compose(self.engine, self.out, plan)
        for name in courrier.LENGTHS:
            for key, text in [("salutation", "Commence par une salutation."),
                              ("signature", "Signe cette lettre."),
                              ("paragraphe1", "Tu es aussi impatient que le vent."),
                              ("paragraphe1", "Explique-moi ce qui te fait peur dans cet atelier."),
                              ("paragraphe1", "Tu es fatigué après ce travail."),
                              ("paragraphe2", "Mon cœur bat très fort.")]:
                bad = {**pair[name], key: text}
                with self.subTest(name=name, text=text), self.assertRaisesRegex(ValueError, "Salutation|affective"):
                    courrier.validate({**pair, name: bad}, plan)
            self.assertEqual(len(contraintes.MINIMUM[name]), courrier.LENGTHS[name])
            contradiction = dict(pair[name])
            contradiction["paragraphe1"] += " Tu devras résumer le livre."
            with self.assertRaisesRegex(ValueError, "contredit"):
                courrier.validate({**pair, name: contradiction}, plan)
        self.assertGreaterEqual(sum(contraintes.MINIMUM["synthese"]), 220)
        self.assertGreaterEqual(sum(contraintes.MINIMUM["detail"]), 520)

    def test_more_than_a_length_instruction(self):
        _, plan = lettres.prepare(self.source, self.out, self.engine, continuous=True)
        pair = courrier.compose(self.engine, self.out, plan)
        for name, pos in (("synthese", 4), ("detail", 7)):
            short = dict(pair[name])
            short[f"paragraphe{pos}"] = "Précise le nombre de mots."
            short[f"paragraphe{pos + 1}"] = "Je ferai court."
            with self.assertRaisesRegex(ValueError, "trop (courte|brefs)"):
                courrier.validate({**pair, name: short}, plan)
            generic = dict(pair[name])
            generic[f"paragraphe{pos}"] = (
                "Je me demande comment ces mots simples rendent les échanges vraiment agréables. "
                "Pour moi chaque mot est important. Il existe de nombreuses manières de se comprendre "
                "et il est toujours possible de faire mieux en travaillant ensemble sur le texte."
            )
            with self.assertRaisesRegex(ValueError, "Deux gestes"):
                courrier.validate({**pair, name: generic}, plan)
        duplicate = dict(pair["detail"], paragraphe1=pair["synthese"]["paragraphe1"])
        with self.assertRaisesRegex(ValueError, "recopié"):
            courrier.validate(dict(pair, detail=duplicate), plan)

    @unittest.skipUnless(os.environ.get("AI_PSYCHE_PDF_TEST"), "Recette PDF")
    def test_two_calls_match_both_pdfs_and_replay_offline(self):
        self.engine.profile = lettres.PROFILES["30b"]
        with patch("reports.voice.Expert", return_value=self.engine):
            with patch.object(self.engine, "infer", wraps=self.engine.infer) as generate:
                lettres.run(self.source, self.out, model="30b")
                self.assertEqual([x.args[0] for x in generate.call_args_list],
                                 ["lettres/courrier", "lettres/grammaire"])
        manifest = self.out / "output/pdf/controle.json"
        doc = json.loads(manifest.read_bytes())
        self.assertEqual(doc["lettres"]["revision"], courrier.REVISION)
        trace, = (self.out / "travail").glob("courrier-*.json")
        raw = json.loads(json.loads(trace.read_bytes())["brut"])
        for name in courrier.LENGTHS:
            self.assertEqual(raw[name], doc["lettres"][name])
            self.assertNotIn("titre", raw[name])
        self.assertEqual(doc["pdf"]["synthese"]["pages"], 1)
        with patch("reports.voice.Expert", side_effect=AssertionError):
            lettres.run(self.source, self.out, replay=True, model="30b")
