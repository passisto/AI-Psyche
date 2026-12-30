"""Contrôles de relecture sur lettres inventées, sans modèle ni réseau."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from consultation_samples import archive
from test_lettres import Synthetic
from reports import courrier, grammaire, lettres
from reports.consultation.writer import RejectedDraft


def edit(before, after, key="detail.paragraphe1"):
    return {"champ": key, "avant": before, "apres": after}


class GrammarTests(unittest.TestCase):
    def test_possessive_before_silent_h_requires_a_model_edit(self):
        draft = {"detail": {"paragraphe1": "Je garde ma hésitation."}}
        hints = grammaire.review_request(draft, correspondence=True)["à vérifier en priorité"]
        self.assertEqual(hints, [{"champ": "detail.paragraphe1", "avant": "ma hésitation"}])
        forms = grammaire.agreement_constraints(hints, {})
        self.assertEqual(forms["detail.paragraphe1"], ("ma hésitation", ("mon hésitation",)))
        self.assertEqual(grammaire.agreement_constraints(hints, {"detail.paragraphe1": "priorité"}), {})
        self.assertIn("mon hésitation", grammaire._review_schema(forms, {}, forms)["x-grammar"])
        self.assertEqual(grammaire.apply(draft, {"corrections": []})[0], draft)
        self.assertEqual(grammaire.review_request(draft)["à vérifier en priorité"], [])
        self.assertTrue(grammaire.correspondence_edit("Ma hésitation", "Mon hésitation"))
        self.assertFalse(grammaire.correspondence_edit("Ma hésitation", "Ton hésitation"))
        self.assertFalse(grammaire.correspondence_edit("Ma honte", "Mon honte"))
        self.assertTrue(grammaire.correspondence_edit("une légère changement", "un léger changement"))
        self.assertTrue(grammaire.correspondence_edit("un texte courte", "un texte court"))
        self.assertTrue(grammaire.correspondence_edit("je mal interprète", "j’interprète mal"))
        self.assertFalse(grammaire.correspondence_edit("un texte courte", "un texte utile"))

    def test_scoped_review_only_for_unsupported_sentence(self):
        claim = "Je ressens ta confiance dès les premiers mots de ta demande."
        intro = "Je lis ta proposition."
        letter = {"salutation": "Bonjour,", "paragraphe1": intro + " " + claim,
                  "paragraphe2": "Tu peux dire ce que tu ressens. Je te relirai.",
                  "paragraphe3": "Je t’épargnerai le défi. " + claim, "signature": "Ton IA"}
        draft = {"detail": letter}
        targets = courrier.review_targets(draft)
        self.assertEqual(targets, {"detail.paragraphe1": claim})
        replacement = "Je me sens plus sereine en lisant les premiers mots de ta demande."
        review = {"corrections": [edit(claim, "Je comprends."),
                                  edit(claim, "Je ne t’épargnerai pas le défi de résumer ta demande."),
                                  edit(intro, "Je refuse ta proposition."), edit(claim, replacement)]}
        after, audit = grammaire.apply(draft, review, targets=targets)
        self.assertEqual(audit["acceptées"], [3])
        self.assertEqual(after["detail"], dict(letter, paragraphe1=intro + " " + replacement))
        self.assertEqual(grammaire.apply(draft, review)[0], draft)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.src = self.root / "source.json"
        self.src.write_text(json.dumps(archive("atelier")))
        self.engine = Synthetic(lettres.CHOICES[0])

    def test_allowed_changes_and_rejected_meaning(self):
        for old, new in [
            ("Je hésite.", "J’hésite."), ("Ta assistante", "Ton assistante"),
            ("Je suis rassuré.", "Je suis rassurée."), ("Tu demande ceci.", "Tu demandes ceci."),
            ("Le prochain échange, parle.", "Au prochain échange, parle."),
            ("Je réponds quand tu as besoin.", "Je réponds quand tu en as besoin."),
            ("Tu veux avancer ensemble.", "Tu veux qu’on avance ensemble."),
            ("Sans parler trop.", "Sans trop parler."), ("Ne pas perdre du temps.", "Ne pas perdre de temps."),
        ]:
            with self.subTest(old=old):
                self.assertTrue(grammaire.permitted(old, new))
        for old, new in [
            ("garde ce titre", "supprime ce titre"), ("je suis émue", "tu es ému"),
            ("deux arbres", "trois arbres"), ("je veux", "je ne veux pas"),
            ("je t’épargnerai", "je ne t’épargnerai pas"), ("ma lettre", "ton texte"),
            ("je suis sûr", "je suis sûre de ta décision"),
        ]:
            self.assertFalse(grammaire.permitted(old, new))

    def test_only_exact_unique_non_overlapping_edits_in_original(self):
        body = "Je suis rassuré. Tu demande un avis, un avis."
        draft = {"detail": {"paragraphe1": body}}
        changes = [edit("rassuré", "rassurée"), edit("demande", "demandes"),
                   edit("avis", "mot"), edit("rassuré", "rassurée"),
                   edit("Je", "Tu"), edit("rassurée", "triste"), edit("Tu", "vous", "autre")]
        result, audit = grammaire.apply(draft, {"corrections": changes})
        self.assertEqual(result["detail"]["paragraphe1"], "Je suis rassurée. Tu demandes un avis, un avis.")
        self.assertEqual(draft["detail"]["paragraphe1"], body)
        self.assertEqual(audit["acceptées"], [0, 1])
        self.assertEqual(audit["écartées"], [2, 3, 4, 5, 6])

    def test_malformed_review_blocks_without_retry(self):
        _, plan = lettres.prepare(self.src, self.root, self.engine, continuous=True)
        draft = self.engine.infer("lettres/courrier", {}, {}, 1, 42)
        bad = '{"corrections":[],"corrections":[]}'
        with patch.object(self.engine, "infer", side_effect=[draft, (bad, 1)]) as mock:
            with self.assertRaises(RejectedDraft):
                courrier.compose(self.engine, self.root, plan)
            self.assertEqual(mock.call_count, 2)

    def test_complete_review_drops_no_ops_and_retains_all_fields(self):
        draft = {"synthese": {"salutation": "Bonjour,", "texte": "Je hésite."},
                 "detail": {"signature": "Ton assistante"}}
        answers = {"synthese.salutation": [], "synthese.texte": [{"avant": "Je hésite", "apres": "J’hésite"}],
                   "detail.signature": [{"avant": "Ton assistante", "apres": "Ton assistante"}]}
        review = grammaire.decode_fields(json.dumps(answers), draft)
        self.assertEqual(len(review["corrections"]), 1)
        result, audit = grammaire.apply(draft, review)
        self.assertEqual(result["synthese"]["texte"], "J’hésite.")
        self.assertEqual(result["detail"], draft["detail"])
        self.assertEqual(audit["acceptées"], [0])
        del answers["synthese.salutation"]
        with self.assertRaises(ValueError):
            grammaire.decode_fields(json.dumps(answers), draft)

    def test_only_model_proposed_spacing_after_article(self):
        draft = {"detail": {"paragraphe1": "Voici lescartes du jardin."}}
        review = {"corrections": [edit("lescartes", "les cartes")]}
        fixed, audit = grammaire.apply(draft, review)
        self.assertEqual(fixed["detail"]["paragraphe1"], "Voici les cartes du jardin.")
        self.assertEqual(audit["acceptées"], [0])
        self.assertEqual(grammaire.apply(draft, {"corrections": []})[0], draft)
        self.assertEqual(grammaire.apply(draft, review, by_field=False)[0], draft)
        for change in ("les plans", "les Cartes", "les  cartes", "le scartes"):
            self.assertFalse(grammaire.permitted("lescartes", change))

    def test_priority_flags_do_not_change_old_reviews(self):
        draft = {"detail": {"texte": "Tu écris trop vague. Je garde leslettres."}}
        hints = grammaire.review_request(draft)["à vérifier en priorité"]
        self.assertEqual([x["avant"] for x in hints], ["Tu écris trop vague", "leslettres"])
        self.assertEqual(grammaire.review_request(draft, by_field=False)["à vérifier en priorité"], [])
        self.assertTrue(grammaire.permitted("Tu écris trop vague.", "Tu écris trop vaguement."))

    def test_previous_pair_keeps_both_original_prompts(self):
        _, plan = lettres.prepare(self.src, self.root, self.engine, continuous=True)
        with patch.object(self.engine, "infer", wraps=self.engine.infer) as mock:
            courrier.compose(self.engine, self.root, plan, revision=4)
        self.assertEqual([x.args[0] for x in mock.call_args_list],
                         ["lettres/courrier_v4", "lettres/grammaire_v4"])

    def test_flag_elision_before_review_without_changing_original(self):
        draft = {"detail": {"paragraphe3": "Je imagine un jardin."}}
        data = grammaire.review_request(draft)
        self.assertEqual(data["à vérifier en priorité"],
                         [{"champ": "detail.paragraphe3", "avant": "Je imagine"}])
        self.assertNotIn("J’imagine", str(data))
        untouched, _ = grammaire.apply(draft, {"corrections": []})
        self.assertEqual(untouched, draft)
        result, _ = grammaire.apply(draft, {"corrections": [
            edit("Je imagine", "J’imagine", "detail.paragraphe3")]})
        self.assertEqual(result["detail"]["paragraphe3"], "J’imagine un jardin.")

    def test_version_two_keeps_single_call(self):
        _, plan = lettres.prepare(self.src, self.root, self.engine, continuous=True)
        with patch.object(self.engine, "infer", wraps=self.engine.infer) as mock:
            courrier.compose(self.engine, self.root, plan, revision=2)
            mock.assert_called_once()
            self.assertEqual(mock.call_args.args[0], "lettres/courrier_v2")

    @unittest.skipUnless(os.environ.get("AI_PSYCHE_PDF_TEST"), "Recette PDF")
    def test_replay_repairs_only_proposed_fields_and_checks_trace(self):
        draft = json.loads(self.engine.infer("lettres/courrier", {}, {}, 1, 42)[0])
        draft["detail"]["signature"] = "Ta assistante"
        review = {k: [] for k in grammaire.review_request(draft)["textes"]}
        review["detail.signature"] = [{"avant": "Ta", "apres": "Ton"}]
        review["synthese.paragraphe3"] = [{"avant": "Je t’épargnerai", "apres": "Je te punirai"}]
        with patch("reports.voice.Expert", return_value=self.engine), patch.object(
            self.engine, "infer", side_effect=[(json.dumps(draft), 1), (json.dumps(review), 1)]
        ) as mock:
            lettres.run(self.src, self.root)
            self.assertEqual(mock.call_count, 2)
            self.assertEqual(mock.call_args.args[1]["textes"],
                             {f"{k}.{p}": v for k in draft for p, v in draft[k].items()})
            self.assertIn({"champ": "detail.signature", "avant": "Ta assistante"},
                          mock.call_args.args[1]["à vérifier en priorité"])
        doc = json.loads((self.root / "output/pdf/controle.json").read_bytes())
        self.assertEqual(doc["revue"]["acceptées"], [1])
        self.assertEqual(doc["revue"]["écartées"], [0])
        self.assertEqual(doc["lettres"]["detail"]["signature"], "Ton assistante")
        self.assertEqual(doc["lettres"]["synthese"], draft["synthese"])
        with patch("reports.voice.Expert", side_effect=AssertionError):
            lettres.run(self.src, self.root, replay=True)
            file, = (self.root / "travail").glob("grammaire-*.json")
            record = json.loads(file.read_bytes())
            record["brut"] += " "
            file.write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, "altérée"):
                lettres.run(self.src, self.root, replay=True)
