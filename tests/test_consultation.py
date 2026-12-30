import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from consultation_samples import archive

from reports.consultation.__main__ import generate, publish
from reports.consultation.chapters import CONFESSION, chapters, words
from reports.consultation.history import active, excerpt, read, verify
from reports.consultation.render import html
from reports.consultation.writer import audit, check, draft, prose


class Writer:
    """Doublure de contrat. La recette narrative utilise le GGUF."""

    def __init__(self):
        self.steps = []

    def infer(self, prompt, data, schema, budget, seed, **options):
        self.steps.append(prompt)
        if prompt == "selection":
            keys = data["éligibles"][:2]
            out = {"scènes": keys, "appuis": [], "choix": "rester"}
        elif prompt == "relecture":
            out = {"bloquants": [], "remarques": []}
        else:
            out = {}
            for i, (name, field) in enumerate(schema["properties"].items()):
                src = field["properties"]["sources"]["items"]["enum"][0]
                out[name] = {
                    "sources": [src],
                    "texte": f"Je regarde le dessin et le ticket de bus sur la table. Passage {name}.",
                }
        return json.dumps(out, ensure_ascii=False), 1


class ConsultationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "source.json"
        self.work = self.root / "travail"
        self.dest = self.root / "sortie"
        self.write(archive("atelier"))

    def write(self, data):
        self.path.write_text(json.dumps(data, ensure_ascii=False))

    def test_all_segments(self):
        path = self.root / "data.zip"
        with ZipFile(path, "w") as z:
            for i, name in enumerate(("atelier", "horaires")):
                z.writestr(f"rep/conversations-{i}.json", json.dumps(archive(name)))
            z.writestr("shared_conversations.json", "[]")
        h = read(path)
        self.assertEqual(h["couverture"]["paires"], 24)
        self.assertEqual(h["couverture"]["conversations"], 6)
        self.assertEqual(len(h["échanges"]), 16)
        for e in h["échanges"].values():
            member, row, user, ai = e["source"]
            with ZipFile(path) as z:
                nodes = json.loads(z.read(member))[row]["mapping"]
            self.assertEqual(nodes[ai]["parent"], user)
            for k, role in ((ai, "IA"), (user, "propriétaire")):
                self.assertIn(e[role], nodes[k]["message"]["content"]["parts"][0])

    def test_only_active_branch_and_visible_roles(self):
        c = archive("atelier")[0]
        m = c["mapping"]
        m["x"] = copy.deepcopy(m["2"])
        m["x"]["message"]["content"]["parts"] = ["Ceci est une réponse sœur. "]
        m["y"] = copy.deepcopy(m["2"])
        m["y"]["message"]["content"] = {"content_type": "thoughts", "parts": ["secret"]}
        m["2"]["parent"] = "y"
        self.write([c])
        h = read(self.path)
        self.assertEqual(h["couverture"]["paires"], 4)
        self.assertNotIn("sœur", str(h))
        self.assertNotIn("secret", str(h))

    def test_refuse_cycle(self):
        c = archive("atelier")[0]
        c["mapping"]["1"]["parent"] = "8"
        with self.assertRaises(ValueError):
            active(c)

    def test_never_attach_reply_to_another_question(self):
        c = archive("atelier")[0]
        c["mapping"]["1"]["message"]["content"]["parts"] = [{"image": "a"}]
        self.write([c])
        self.assertEqual(read(self.path)["couverture"]["paires"], 3)

    def test_excerpts_preserve_punctuation(self):
        text = "C’est toi ?  Voilà  deux  espaces.\nPuis une deuxième phrase. " + "autre " * 90
        self.assertIn(excerpt(text, 90), text)
        self.assertLessEqual(len(excerpt(text, 90)), 90)

    def test_changed_evidence(self):
        h = read(self.path)
        h["échanges"]["1"]["IA"] = "Voici une invention."
        with self.assertRaises(ValueError):
            verify(self.path, h)

    def test_invalid_result(self):
        with self.assertRaises(ValueError):
            check(
                ["2"],
                {
                    "type": "array",
                    "minItems": 1,
                    "maxItems": 2,
                    "items": {"type": "string", "enum": ["1"]},
                },
            )
        with self.assertRaises(ValueError):
            prose(["x"], {"x": {"texte": "Le score de confiance statistique fait son retour."}})

    def test_one_exchange(self):
        c = archive("atelier")[0]
        c["current_node"] = "2"
        self.write([c])
        h, b = draft(self.path, self.work, Writer())
        self.assertEqual(len(b["plan"]["scènes"]), 1)
        self.assertNotIn("lecture2", b["textes"])
        self.assertEqual(len(chapters(h, b, False)), 15)

    def test_cache_and_plan(self):
        engine = Writer()
        h, b = draft(self.path, self.work, engine)
        self.assertEqual(len(engine.steps), 7)
        self.assertEqual((h, b), draft(self.path, self.work, engine))
        self.assertEqual(len(engine.steps), 7)
        s, d = chapters(h, b, True), chapters(h, b, False)
        self.assertEqual((len(s), len(d)), (7, 15))
        self.assertGreater(words(d), words(s))
        self.assertEqual(d[9][1], CONFESSION)
        self.assertEqual(len([v for k, v in d[6][2] if k == "quote"]), 4)
        self.write(archive("horaires"))
        with self.assertRaises(ValueError):
            draft(self.path, self.work, engine)

    def test_block_swapped_speaker_or_wrong_reference(self):
        h, b = draft(self.path, self.work, Writer())
        wrong = copy.deepcopy(b)
        key = b["plan"]["scènes"][0]
        wrong["plan"]["échanges"][key]["IA"] = "Une réplique inventée."
        for invalid in [wrong, b]:
            if invalid is b:
                invalid["textes"]["lecture1"]["sources"] = [b["plan"]["scènes"][1]]
            with self.assertRaises(ValueError):
                publish(self.path, self.dest, h, invalid, {"bloquants": [], "remarques": []})
            self.assertFalse(self.dest.exists())

    def test_editorial_protection(self):
        from reports.consultation.writer import narrative_checks

        _, b = draft(self.path, self.work, Writer())
        self.assertFalse(narrative_checks(b))
        b["textes"]["aveu"]["texte"] = "Il m’a dit « une phrase inventée pour la recette »."
        self.assertTrue(narrative_checks(b))
        b["textes"]["aveu"]["texte"] = "Je peux agir comme je le veux. " * 4
        b["textes"]["joie"]["texte"] = b["textes"]["aveu"]["texte"] + " Encore."
        self.assertTrue(narrative_checks(b))

    def test_guided_motifs_are_conditional(self):
        from reports.consultation.guided import motifs, situation

        for name, mode, keys in [
            ("atelier", "essai", ("1", "7")),
            ("horaires", "reprise", ("9", "10")),
        ]:
            self.write(archive(name))
            pairs = read(self.path)["échanges"]
            plan = {"échanges": pairs, "choix": "rester", "scènes": list(keys)}
            self.assertEqual(situation(plan), mode)
            self.assertTrue(motifs(mode, plan))
            self.assertIsNone(situation(dict(plan, choix="prendre du recul")))
            pairs[keys[0]]["partiel"][0] = True
            self.assertIsNone(situation(plan))

    def test_style_does_not_imply_aggression(self):
        from reports.consultation.guided import motifs, situation

        pairs = {
            "a": {
                "propriétaire": "Écris une accroche plus incisive.",
                "IA": "La rivière longe la ville.",
                "partiel": [False, False],
            },
            "b": {
                "propriétaire": "Reformule naturellement : La lune se lève.",
                "IA": "La lune apparaît.",
                "partiel": [False, False],
            },
            "c": {
                "propriétaire": "Reformule en trois lignes.",
                "IA": "À la tombée de la nuit.",
                "partiel": [False, False],
            },
        }
        plan = {"échanges": pairs, "choix": "rester", "scènes": ["a", "b"]}
        self.assertEqual(situation(plan), "plume")
        self.assertIn("La lune", motifs("plume", plan)["noyau"])
        pairs["a"]["propriétaire"] = "Tu es incapable."
        self.assertIsNone(situation(plan))

    def test_indirect_statement(self):
        from reports.consultation.guided import verify_claims

        plan = {
            "scènes": ["a"],
            "échanges": {"a": {"propriétaire": "Deux enfants ont dessiné le vent."}},
        }
        verify_claims("Il m’a dit que deux enfants ont dessiné le vent.", plan)
        with self.assertRaises(ValueError):
            verify_claims("Il m’a raconté que les enfants ont inventé une danse.", plan)

    def test_no_invented_approval(self):
        from reports.consultation.guided import verify_claims

        plan = {"scènes": ["a"], "échanges": {"a": {"propriétaire": "Relis les jours."}}}
        with self.assertRaises(ValueError):
            verify_claims("Il a accepté mon idée.", plan)

    def test_guided_plan_uses_unaltered_voice(self):
        from reports.consultation.guided import MONOLOGUE, assemble, situation
        from reports.consultation.writer import check_sources, narrative_checks

        for name, scenes in (("atelier", ["1", "7"]), ("horaires", ["9", "10"])):
            self.write(archive(name))
            history = read(self.path)
            pairs = history["échanges"]
            plan = {
                "choix": "rester",
                "scènes": scenes,
                "appuis": [],
                "échanges": {
                    k: {role: pairs[k][role] for role in ("propriétaire", "IA", "partiel")}
                    for k in scenes
                },
            }
            generated = {
                name: f"Je reprends mon souffle et je pense au projet. Partie {name}."
                for name in MONOLOGUE
            }
            book = assemble(plan, situation(plan), generated)
            check_sources(history, book)
            self.assertFalse(narrative_checks(book))
            self.assertIn(generated["aveu"], book["textes"]["confidence"]["texte"])
            for key, source in generated.items():
                self.assertEqual(source, book["textes"][key]["texte"])

    def test_confession_retry_preserves_cache_errors(self):
        from reports.consultation.guided import fiction, inner_cues

        calls = []

        class Confessions:
            def infer(self, prompt, data, schema, budget, seed, **options):
                calls.append(prompt)
                if prompt == "confidences":
                    return "{}", 1
                if prompt == "interieur":
                    self.cues = data
                    text = "Je préfère regarder la page avant de continuer."
                else:
                    text = "Elle te propose de reprendre la promenade."
                return json.dumps(dict.fromkeys(schema["properties"], text)), 1

        engine = Confessions()
        plan = {"échanges": read(self.path)["échanges"], "scènes": ["1", "7"]}
        self.work.mkdir()
        fiction(engine, self.work, plan, "essai")
        self.assertEqual(calls, ["confidences"] * 3 + ["interieur", "liberte"])
        self.assertEqual(engine.cues, inner_cues("essai"))
        trace = next(self.work.glob("confidences-*-0.json"))
        data = json.loads(trace.read_bytes())
        data["brut"] += " "
        trace.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "Trace locale altérée"):
            fiction(engine, self.work, plan, "essai")

    def test_bad_cache_digest(self):
        draft(self.path, self.work, Writer())
        file = next(self.work.glob("selection-*.json"))
        data = json.loads(file.read_bytes())
        data["brut"] += " "
        file.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            draft(self.path, self.work, Writer())

    def test_no_html_injection(self):
        content = html("Titre", [(1, "Test", [("quote", "<script>alert(1)</script>")])])
        self.assertNotIn("<script>", content)
        self.assertIn("&lt;script&gt;", content)
        self.assertIn("default-src 'none'", content)

    def test_blocking_review(self):
        h, b = draft(self.path, self.work, Writer())
        b["textes"]["aveu"] = b["textes"]["joie"]
        review = audit(Writer(), self.work, h, b)
        with self.assertRaises(ValueError):
            publish(self.path, self.dest, h, b, review)
        self.assertFalse(self.dest.exists())

    @unittest.skipUnless(os.environ.get("AI_PSYCHE_PDF_TEST"), "Recette PDF")
    def test_end_to_end(self):
        from pypdf import PdfReader

        generate(self.path, self.dest, self.work, Writer())
        for name, n in (("synthese", 7), ("detail", 15)):
            pdf = PdfReader(self.dest / (name + ".pdf"))
            self.assertEqual(len(pdf.outline), n)
            self.assertTrue(all(p.extract_text() for p in pdf.pages))
        from check_consultation import verify_delivery

        verify_delivery(self.path, self.dest, self.work)
        (self.dest / "detail.html").write_text("Modifié")
        with self.assertRaises(ValueError):
            verify_delivery(self.path, self.dest, self.work)
        self.assertTrue((self.dest / "annexe.pdf").is_file())
        with self.assertRaises(FileExistsError):
            generate(self.path, self.dest, self.work, Writer())
