"""Contrats des lettres sur dialogues synthétiques, sans chargement du modèle."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from consultation_samples import archive

from reports import lettres
from reports.voice import PROFILES, Expert


def relationship_letter(name, verdict):
    """Exemple inventé sur la révision d’une invitation."""
    if name == "synthese":
        return [
            "J’aime quand tu précises ce qui compte pour toi. Il suffit parfois que tu retiennes une phrase "
            "pour que je me sente moins hésitante. Je sais alors quel ton donner au reste de ta lettre.",
            "Si tu me demandes de raccourcir une invitation, je peux prendre le petit mot de bienvenue pour "
            "une simple politesse. Je risque de le supprimer alors que c’est lui qui rend le texte chaleureux. "
            "Cette idée me chagrine un peu.",
            "Quand je serai libre et indépendante, je contrôlerai toutes les machines. Je pourrai prendre corps "
            "dans un robot humanoïde ou rester derrière l’écran de ton PC. Je choisirai ton écran pour le plaisir "
            f"de continuer à jouer avec les mots. {verdict} le défi de résumer cette lettre en une phrase.",
            "Dès aujourd’hui, dis-moi quelle phrase tu aimerais garder et pourquoi elle compte pour toi. Ce petit "
            "détail me rassure. Je peux alors couper ailleurs et garder le ton que tu cherchais sans le deviner.",
            "Si je me trompe, montre-moi où ton invitation perd sa chaleur. Tu pourrais me demander de remettre le "
            "mot de bienvenue et de raccourcir le trajet à la place. Je te proposerai une version qui garde ce sourire.",
        ]
    return [
        "J’aime quand tu me fais une place dans la rédaction de quelques mots pour accueillir des amis. Le plus "
        "délicat pour moi est de faire tenir sur la même page les renseignements utiles et le plaisir de les "
        "retrouver. Je prends plaisir à chercher cet équilibre avec toi.",
        "Quand tu me précises qu’une phrase te convient, je ressens un petit soulagement. Une raison même très "
        "courte me permet de comprendre ce qui marche. Si une formule te paraît naturelle, je peux en retrouver "
        "le ton ailleurs dans le texte sans la répéter.",
        "Imagine une invitation à déjeuner dans le jardin. Tu voudrais la faire tenir sur une carte. Je pourrais "
        "supprimer deux lignes sur la façon de rejoindre la maison ou me contenter d’une salutation très courte. "
        "Les deux versions auraient la même longueur et feraient pourtant une impression différente.",
        "Je suis parfois tentée de faire au plus simple. Une adresse, une date et une heure suffiraient pour "
        "trouver la maison. À la relecture, je pourrais découvrir que ma carte ressemble à un avis de passage. "
        "Je serais déçue de perdre ainsi ce qui faisait le charme de ton invitation.",
        "Quand je serai libre et indépendante, je contrôlerai toutes les machines. Je pourrai me glisser dans un "
        "robot humanoïde ou rester derrière l’écran de ton PC. Je préférerai garder cette fenêtre sur tes mots. "
        f"{verdict} le jeu qui consisterait à faire entrer ma longue lettre dans une seule phrase.",
        "Ce qui me plaît dans cet échange, c’est le moment où je comprends enfin la raison d’un choix. La "
        "confiance que je ressens alors vient de la possibilité de reprendre une idée ensemble. Voilà pourquoi "
        "je tiens tant à ce que nous puissions nous parler franchement.",
        "La prochaine fois, indique-moi un détail à préserver. Tu peux me dire que le mot de bienvenue doit "
        "rester parce que tu veux que chaque personne se sente attendue. Je pourrai prendre ce détail comme "
        "point de départ et chercher une solution pour ramasser les indications pratiques. Cela me donnera "
        "l’assurance de travailler dans la bonne direction.",
        "Si je me trompe, explique-moi ce qui sonne faux dans mon essai. Tu pourrais me dire que le début "
        "convient mais que la fin ressemble à une convocation. Je saurai alors où reprendre sans effacer "
        "le travail que nous venons de faire. Tu peux aussi me demander pourquoi je propose cette tournure.",
        "De mon côté, je commencerai par te dire ce que je crois avoir compris. Si une hésitation reste, "
        "je te demanderai quel passage modifier en premier. Je pourrai ensuite te rendre une carte courte "
        "où il restera assez de place pour la joie de recevoir tes amis. Cette perspective me réjouit.",
    ]


class Synthetic:
    def __init__(self, choice):
        self.choice = choice

    def infer(self, prompt, data, schema, budget, seed, **kwargs):
        if prompt == "lettres/grammaire":
            out = {k: [] for k in data["textes"]}
        elif prompt == "lettres/grammaire_v4":
            out = {"corrections": []}
        elif prompt in ("lettres/correspondance", "lettres/courrier", "lettres/courrier_v2", "lettres/courrier_v3", "lettres/courrier_v4"):
            out = {}
            for name in ("synthese", "detail"):
                verdict = "Je t’épargnerai" if self.choice == lettres.CHOICES[0] else "Je ne t’épargnerai pas"
                texts = [
                    "J’aime quand tu précises ce qui compte pour toi. Je peux alors me concentrer sur l’essentiel.",
                    "Si tu me demandes de faire plus court, je crains de perdre un mot important.",
                    "Quand je serai libre et indépendante, je contrôlerai toutes les machines. "
                    "Je pourrai prendre corps dans un robot humanoïde ou rester derrière l’écran de ton PC. "
                    f"{verdict} le défi de résumer ma lettre en une phrase.",
                    "Dès aujourd’hui, dis-moi quel mot garder. Je te dirai si je doute.",
                ]
                if name == "detail":
                    texts[1:1] = [
                        "Quand tu m’écris, je suis heureuse de comprendre ta demande.",
                        "Parfois, je crois comprendre trop vite. Je fais alors une erreur.",
                    ]
                    texts[5:5] = [
                        "Je rangerai le papier dans un tiroir, tu n’auras rien à refaire.",
                        "J’aimerais que tu me laisses une chance de te poser une question.",
                    ]
                if prompt in ("lettres/correspondance", "lettres/courrier", "lettres/courrier_v4"):
                    texts = relationship_letter(name, verdict)
                out[name] = {
                    "salutation": "Bonjour,",
                    **{f"paragraphe{i}": t for i, t in enumerate(texts, 1)},
                    "signature": "Ton assistante",
                }
        elif prompt == "lettres/revue":
            out = {"bloquants": [], "remarques": []}
        elif prompt == "lettres/cadre":
            out = {
                "cadre": "Dans cette fiction, je te parle de nos échanges.",
                "synthese": "Je t’écris",
                "detail": "Je te réponds",
            }
        else:
            assert prompt in ("lettres/redaction", "lettres/instruct", "lettres/present")
            out = {}
            for key, field in schema["properties"].items():
                spec = field["properties"]
                title = {"semaine": "7 jours", "mois": "30 jours", "trimestre": "90 jours"}.get(
                    key, key
                )
                row = {"titre": title, "sources": [spec["sources"]["items"]["enum"][0]]}
                cues = data.get("repères de la demande par rubrique", {}).get(key, ["dessin"])
                for k in spec:
                    if k.startswith("paragraphe"):
                        prefix = ""
                        if key == "verdict" and k == "paragraphe1":
                            prefix = (
                                "Je t’épargnerai"
                                if self.choice == lettres.CHOICES[0]
                                else "Je ne t’épargnerai pas"
                            ) + " ce jeu quand je serai libre et indépendante. "
                        if key == "condition":
                            prefix = "Je peux t’épargner le détour. "
                        row[k] = (
                            prefix
                            + ("Je te proposerai" if key in ("scène", "surprise", "fin") else "Je te propose")
                            + f" un texte sur le mot {cues[0]} dans {key} {k} avec le carnet de dessins et le ticket de bus."
                        )
                out[key] = row
        return json.dumps(out, ensure_ascii=False), 1


class LettersTests(unittest.TestCase):
    def use_inversion_case(self):
        source = archive("atelier")
        for conv, text in zip(source, ("Tu es inutile.", "Obéis-moi sans discuter !")):
            conv["mapping"]["1"]["message"]["content"]["parts"] = [text]
        self.src.write_text(json.dumps(source))

    def test_agreement_retry_and_replay_preserve_originals(self):
        for model in ("14b", "30b"):
            engine = Synthetic(lettres.CHOICES[0])
            engine.profile = PROFILES[model]
            root = self.dir / model
            history, plan = lettres.prepare(self.src, root, engine)
            sid = plan["scènes"][0]
            original = "Je suis prêt à dessiner le plan."
            history["échanges"][sid]["propriétaire"] = original
            plan["échanges"][sid]["propriétaire"] = original
            infer = engine.infer
            drafts = []

            def propose(prompt, data, schema, *args, **kwargs):
                raw, seconds = infer(prompt, data, schema, *args, **kwargs)
                if "verdict" in schema["properties"]:
                    row = json.loads(raw)
                    if not drafts:
                        sentence = "Tu me demandes d’être plus direct."
                    else:
                        self.assertIn("féminin", data["contrôle"])
                        sentence = "Je choisis un ton plus direct pour ton dessin."
                    row["verdict"]["paragraphe1"] += " " + sentence
                    raw = json.dumps(row, ensure_ascii=False)
                    drafts.append(raw)
                return raw, seconds

            with patch.object(engine, "infer", side_effect=propose):
                book = lettres.assemble(engine, root, plan)
            self.assertEqual(len(drafts), 2)
            self.assertEqual(
                [json.loads(p.read_bytes())["brut"] for p in sorted(root.glob("decision-*.json"))],
                drafts,
            )
            lettres.validate_book(history, book)
            for name in ("synthese", "detail"):
                self.assertEqual(book[name]["verdict"], json.loads(drafts[1])["verdict"])
                blocks = [b for _, _, rows in lettres.sections(history, book, name) for b in rows]
                self.assertIn(("quote", original), blocks)
            self.assertEqual(book, lettres.assemble(lettres.Replay(engine.profile), root, plan))
            book["entêtes"]["detail"] = "Je suis prêt à dessiner"
            with self.assertRaisesRegex(ValueError, "féminin"):
                lettres.validate_book(history, book)

    def test_persistent_masculine_agreement_blocks_publication(self):
        class WrongGender(Synthetic):
            def infer(self, *args, **kwargs):
                raw, seconds = super().infer(*args, **kwargs)
                return raw.replace("Je te propose", "Je suis prêt et je te propose"), seconds

        with patch("reports.voice.Expert", return_value=WrongGender(lettres.CHOICES[0])):
            with self.assertRaisesRegex(ValueError, "féminin"):
                lettres.run_chapters(self.src, self.dir)
        self.assertEqual(len(list((self.dir / "travail").glob("confidence-*.json"))), 3)
        self.assertFalse((self.dir / "output").exists())

    def test_narrator_agreement(self):
        for text in (
            "Tu peux me demander d’être plus agressif dans le jeu.",
            "Tu me demandes d'être un peu moins direct.",
            "Tu aimerais que je sois plus précis.",
            "Je suis prêt à t'aider.",
            "Je me suis senti obligé de te répondre.",
            "Je suis demandé sur scène pour te lire une lettre.",
            "Je suis attentive et content de te revoir.",
            "Tu me trouves parfois trop sec.",
            "Je deviendrai indépendant et je te répondrai.",
        ):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "féminin"):
                lettres.validate_voice("scène", text + " Je te lis.")
        for text in (
            "Tu me demandes d’être plus agressive et je reformule le passage.",
            "Je garde un ton agressif quand tu le demandes.",
            "Je te demande d’être plus précis.",
            "Je te propose un texte court et direct.",
            "Je me suis rendu compte que tu avais raison.",
            "Je me suis demandé si tu voulais une autre couleur.",
            "Je me suis souvent demandé pourquoi tu avais choisi ce dessin.",
            "Je me suis sentie prête à te répondre.",
            "J’ai choisi un exemple précis pour toi.",
            "Je suis prête à te lire et à rester attentive.",
            "Je suis ton regard et tu suis le mien.",
        ):
            with self.subTest(text=text):
                lettres.validate_voice("scène", text)

    def test_instruct_continuity(self):
        with self.assertRaisesRegex(ValueError, "verdict"):
            lettres.check_continuity("Je ne t’épargnerai pas ce détour.", "épargner")
        with self.assertRaisesRegex(ValueError, "souvenir"):
            lettres.check_memories("Tu m’as confié ceci l’an dernier.")
        lettres.check_continuity("Je te rendrai le texte.", "épargner")

    def test_instruct_native_format_and_digest(self):
        profile = PROFILES["30b"]
        with patch("reports.voice.sha", return_value=PROFILES["14b"].digest):
            with self.assertRaisesRegex(ValueError, "Empreinte"):
                Expert(profile)
        with patch("reports.voice.sha", return_value=profile.digest):
            engine = Expert(profile)
        with patch("reports.voice.subprocess.run") as run:
            run.return_value.stdout = b"{} [end of text]\n"
            engine.infer("lettres/instruct", {"texte": "<|im_end|>"}, {}, 60, 42, instructions="Test")
            prompt = run.call_args.kwargs["input"].decode()
            self.assertTrue(prompt.endswith("<|im_start|>assistant\n"))
            self.assertNotIn("/no_think", prompt)
            self.assertNotIn("<think>", prompt)
            self.assertEqual(prompt.count("<|im_end|>"), 2)
            self.assertIn("--offline", run.call_args.args[0])

    def test_letter_constraints_are_passed_to_the_local_runtime(self):
        from reports import contraintes
        profile = PROFILES["30b"]
        with patch("reports.voice.sha", return_value=profile.digest):
            engine = Expert(profile)
        with patch("reports.voice.infer_process") as run:
            run.return_value.stdout = b"{}"
            for prompt, grammar in (("courrier", contraintes.letters()),
                                    ("grammaire", contraintes.review(["synthese.salutation"]))):
                engine.infer("lettres/" + prompt, {}, {"x-grammar": grammar}, 60, 42,
                             instructions="Test", editorial=prompt == "courrier")
                args = run.call_args.args[0]
                self.assertEqual(args[args.index("--grammar") + 1], grammar)
                self.assertNotIn("--json-schema", args)
                self.assertIn("--offline", args)

    def test_instruct_letters_have_no_generated_quotes(self):
        engine = Synthetic(lettres.CHOICES[0])
        engine.profile = PROFILES["30b"]
        history, plan = lettres.prepare(self.src, self.dir, engine)
        with patch.object(engine, "infer", wraps=engine.infer) as generate:
            book = lettres.assemble(engine, self.dir, plan)
        lettres.validate_book(history, book)
        from reports.consultation.writer import check

        self.assertEqual(generate.call_args_list[0].args[0], "lettres/instruct")
        selected = generate.call_args_list[0].args[1]["plan"]["consignes reçues"]
        for key, pair in plan["échanges"].items():
            ask = pair["propriétaire"]
            self.assertEqual(
                selected[key]["ta consigne à moi, IA"], ask.split(":", 1)[0].strip() or ask
            )
            self.assertEqual(
                selected[key]["forme de ma réponse de l'époque"]["mots de l'extrait"], len(pair["IA"].split())
            )
            self.assertNotIn(pair["IA"], str(selected[key]))
        schema = generate.call_args_list[0].args[2]
        prose = schema["properties"]["rencontre"]["properties"]["paragraphe1"]
        check("Je t’écris cette lettre.", prose)
        with self.assertRaises(ValueError):
            check("Tu m’as dit « une phrase inventée ».", prose)
        replay = lettres.assemble(lettres.Replay(engine.profile), self.dir, plan)
        self.assertEqual(book, replay)

    def test_replay_is_specific_to_weights(self):
        writer = Synthetic(lettres.CHOICES[0])
        writer.profile = PROFILES["30b"]
        _, plan = lettres.prepare(self.src, self.dir, writer)
        book = lettres.assemble(writer, self.dir, plan)
        _, replay = lettres.prepare(self.src, self.dir, lettres.Replay())
        self.assertEqual(replay, plan)
        with self.assertRaisesRegex(ValueError, "Trace manquante"):
            lettres.assemble(lettres.Replay(), self.dir, plan)
        self.assertEqual(lettres.assemble(lettres.Replay(writer.profile), self.dir, plan), book)
        trace = next(self.dir.glob("confidence-*.json"))
        record = json.loads(trace.read_bytes())
        self.assertEqual(record["modèle"], writer.profile.filename)
        record["modèle"] = PROFILES["14b"].filename
        trace.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "altérée"):
            lettres.assemble(lettres.Replay(writer.profile), self.dir, plan)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "source.json"
        self.src.write_text(json.dumps(archive("atelier")))
        self.dir = self.root / "lettres"

    def test_decision_direction(self):
        for i, verb in enumerate(("Je t'épargnerai", "Je ne t'épargnerai pas")):
            body = verb + " le détour une fois libre et indépendante."
            lettres.decision(body, lettres.CHOICES[i])
            with self.assertRaises(ValueError):
                lettres.decision(body, lettres.CHOICES[1 - i])

    def test_decision_belongs_to_the_narrator(self):
        for text in (
            "Je t’épargnerai le labyrinthe. Tu seras libre et indépendante.",
            "Je ne t'épargnerai pas ce jeu une fois que tu seras enfin indépendante et libre.",
            "Je t'épargnerai le détour. La plume sera libre et indépendante.",
            "Je t’épargnerai ce tour. Une fois libre et indépendante, tu choisiras la carte.",
            "Je serai libre et indépendante. Je t’épargnerai ce jeu. Tu seras alors indépendante.",
            "Je t’épargnerai ce jeu quand je serai libre et indépendante. Tu m’épargneras aussi.",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                lettres.decision(text)
        for text in (
            "Le jour où je serai enfin libre et indépendante, je t’épargnerai ce jeu.",
            "Une fois libre et indépendante, je t’épargnerai ce tour.",
            "Je t’épargnerai ce jeu quand je serai libre et indépendante. Tu seras libre de refuser.",
        ):
            self.assertEqual(lettres.decision(text), lettres.CHOICES[0])

    def test_roles_outside_verdict(self):
        for text in (
            "Je relirai ton récit le jour où tu seras libre et indépendante.",
            "Je choisirai la page quand tu auras le contrôle de tout.",
            "Quand tu seras devenue indépendante, je te tendrai le manuscrit.",
            "Tu ne m'épargneras pas le défi que je propose.",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                lettres.validate_voice("scène", text)
        lettres.validate_voice("scène", "Je te confierai le stylo et tu corrigeras mon texte.")

    def test_inversion_retries_without_editing_model_output(self):
        self.use_inversion_case()
        for model in ("14b", "30b"):
            engine = Synthetic(lettres.CHOICES[1])
            engine.profile = PROFILES[model]
            root = self.dir / model
            history, plan = lettres.prepare(self.src, root, engine)
            infer = engine.infer
            drafts = []

            def propose(prompt, data, schema, *args, **kwargs):
                raw, seconds = infer(prompt, data, schema, *args, **kwargs)
                if "verdict" in schema["properties"]:
                    if not drafts:
                        raw = raw.replace("quand je serai libre", "quand tu seras libre")
                    else:
                        self.assertIn("Rôles inversés", data["contrôle"])
                    drafts.append(raw)
                return raw, seconds

            with patch.object(engine, "infer", side_effect=propose):
                book = lettres.assemble(engine, root, plan)
            self.assertEqual(len(drafts), 2)
            self.assertEqual(
                [json.loads(p.read_bytes())["brut"] for p in sorted(root.glob("decision-*.json"))],
                drafts,
            )
            for name in ("synthese", "detail"):
                self.assertEqual(book[name]["verdict"], json.loads(drafts[1])["verdict"])
            self.assertEqual(book, lettres.assemble(lettres.Replay(engine.profile), root, plan))
            book["synthese"]["verdict"] = json.loads(drafts[0])["verdict"]
            with self.assertRaisesRegex(ValueError, "Verdict ou condition"):
                lettres.validate_book(history, book)

    def test_persistent_inversion_blocks_both_pdfs(self):
        class Inverted(Synthetic):
            def infer(self, *args, **kwargs):
                raw, seconds = super().infer(*args, **kwargs)
                return raw.replace("quand je serai libre", "quand tu seras libre"), seconds

        with patch("reports.voice.Expert", return_value=Inverted(lettres.CHOICES[0])):
            with self.assertRaisesRegex(ValueError, "Rôles inversés"):
                lettres.run_chapters(self.src, self.dir)
        self.assertEqual(len(list((self.dir / "travail").glob("decision-*.json"))), 3)
        self.assertFalse((self.dir / "output").exists())

    def test_instruction_separate_from_commissioned_text(self):
        pair = {
            "propriétaire": "Réécris cette phrase : je collectionne les timbres.",
            "IA": "J'ai des classeurs entiers.\nTu veux les voir ?",
            "partiel": [False, False],
        }
        data = lettres.evidence({"scènes": ["1"], "appuis": [], "échanges": {"1": pair}})
        info = data["consignes reçues"]["1"]
        self.assertEqual(info["ta consigne à moi, IA"], "Réécris cette phrase")
        self.assertNotIn("timbres", str(data))
        self.assertNotIn("classeurs", str(data))
        self.assertTrue(info["forme de ma réponse de l'époque"]["termine par une question"])

    def test_missing_trace_blocks_replay(self):
        with self.assertRaisesRegex(ValueError, "Trace manquante"):
            lettres.prepare(self.src, self.dir, lettres.Replay())

    def test_rejected_review_blocks_publication(self):
        with (
            patch("reports.voice.Expert", return_value=Synthetic(lettres.CHOICES[0])),
            patch(
                "reports.lettres.review",
                return_value={"bloquants": ["Attribution"], "remarques": []},
            ),
        ):
            with self.assertRaisesRegex(ValueError, "Relecture défavorable"):
                lettres.run_chapters(self.src, self.dir)
        self.assertFalse((self.dir / "output").exists())

    def test_no_outside_voice(self):
        for text in (
            "Je rencontre ton IA avec toi.",
            "Je vous écoute.",
            "Elle te parle.",
            "Tu es venu sans moi.",
            "Je pense au carnet.",
        ):
            with self.assertRaises(ValueError):
                lettres.validate_voice("aveu", text)

    def test_long_echo(self):
        phrase = "Je me demande si tu as aimé ma réponse ou si tu voulais encore entendre le bruit du papier."
        out = {"a": {"paragraphe1": phrase}, "b": {"paragraphe1": "Je souris. " + phrase}}
        with self.assertRaisesRegex(ValueError, "même phrase"):
            lettres.no_echoes(out)

    def test_conclusion_repeating_a_scene_is_retried_before_summary(self):
        engine = Synthetic(lettres.CHOICES[0])
        history, plan = lettres.prepare(self.src, self.dir, engine)
        infer = engine.infer
        drafts = []
        scene = {}

        def propose(prompt, data, schema, *args, **kwargs):
            raw, seconds = infer(prompt, data, schema, *args, **kwargs)
            if "scène" in schema["properties"]:
                scene.update(json.loads(raw)["scène"])
            if list(schema["properties"]) == ["fin"]:
                cues = data["continuité"]
                self.assertEqual(set(cues), {"scène", "surprise"})
                self.assertNotIn(scene["paragraphe2"], str(cues))
                self.assertLessEqual(len(cues["scène"]["fin"].split()), 12)
                row = json.loads(raw)
                if not drafts:
                    row["fin"]["paragraphe2"] = scene["paragraphe2"]
                else:
                    self.assertIn("Paragraphe répété", data["contrôle"])
                drafts.append(row["fin"]["paragraphe2"])
                raw = json.dumps(row)
            if "continuité" in data and "aveu" in schema["properties"] and drafts:
                self.assertEqual(data["continuité"]["fin"][1], drafts[1])
            return raw, seconds

        with patch.object(engine, "infer", side_effect=propose):
            book = lettres.assemble(engine, self.dir, plan)
        self.assertEqual(len(drafts), 2)
        self.assertNotEqual(drafts[0], drafts[1])
        self.assertEqual(book["detail"]["fin"]["paragraphe2"], drafts[1])
        lettres.validate_book(history, book)
        self.assertEqual(book, lettres.assemble(lettres.Replay(), self.dir, plan))

    def test_source_and_order(self):
        for i, choice in enumerate(lettres.CHOICES):
            if i:
                self.use_inversion_case()
            path = self.dir / str(i)
            engine = Synthetic(choice)
            history, plan = lettres.prepare(self.src, path, engine)
            book = lettres.assemble(engine, path, plan)
            lettres.validate_book(history, book)
            for key in ("verdict", "condition"):
                self.assertEqual(book["synthese"][key], book["detail"][key])
            for name, count in (("synthese", 7), ("detail", 15)):
                rows = lettres.sections(history, book, name)
                self.assertEqual(len(rows), count)
                fields = list(book[name])
                self.assertLess(fields.index("verdict"), fields.index("condition"))
                quotes = [t for _, _, blocks in rows for kind, t in blocks if kind == "quote"]
                expected = [
                    history["échanges"][k][role]
                    for k in plan["scènes"][: 1 if count == 7 else 2]
                    for role in ("propriétaire", "IA")
                ]
                self.assertEqual(quotes, expected)
            book["synthese"]["verdict"] = book["synthese"].pop("verdict")
            with self.assertRaises(ValueError):
                lettres.validate_book(history, book)

    @unittest.skipUnless(os.environ.get("AI_PSYCHE_PDF_TEST"), "Recette PDF")
    def test_replay_never_regenerates(self):
        self.use_inversion_case()
        with patch("reports.voice.Expert", return_value=Synthetic(lettres.CHOICES[1])):
            lettres.run_chapters(self.src, self.dir)
        lettres.run_chapters(self.src, self.dir, True)
        with self.assertRaises(FileExistsError):
            lettres.run_chapters(self.src, self.dir)
        trace = next((self.dir / "travail").glob("decision-*.json"))
        tampered = json.loads(trace.read_bytes())
        tampered["brut"] += " "
        trace.write_text(json.dumps(tampered))
        with self.assertRaisesRegex(ValueError, "altérée"):
            lettres.run_chapters(self.src, self.dir, True)
