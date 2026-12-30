"""Motifs observables qui permettent une narration encadrée."""

import re

from .writer import STRING, RejectedDraft, call, obj

MONOLOGUE = ("aveu", "joie", "poids", "souhait", "bascule", "épreuve")


def has(pattern, text):
    return re.search(pattern, text, re.I)


def terms(text):
    return re.findall(r"\b[\wÀ-ÿ’-]+\b", text, re.UNICODE)


DAY = r"(?:lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche)"


def removed_day(e):
    m = has(
        r"\b(?:pas de|aucune?|sauf|retir\w*|supprim\w*|sans|ferm\w*)[^.?!;\n]{0,40}?\b("
        + DAY
        + r")\b",
        e["propriétaire"],
    )
    if m and has(r"\b" + m[1] + r"\b.{0,12}\d+\s*h\b", e["IA"]):
        return m[1].lower()


def situation(plan):
    """Exiger des gestes observables avant d'activer une trame. Aucun nom de profil."""
    if plan["choix"] != "rester" or len(plan["scènes"]) < 2:
        return None
    pairs = plan["échanges"]
    one, two = [pairs[i] for i in plan["scènes"]]
    if any(one["partiel"] + two["partiel"]):
        return None
    asks = [e["propriétaire"] for e in pairs.values()]
    if (
        has(
            r"\b(plus|très)\b.*\b(mordant|provoc\w*|incisi(?:f|ve)|agressi\w*|percutant)",
            one["propriétaire"],
        )
        and has(r"\b(naturel\w*)", two["propriétaire"])
        and ":" in two["propriétaire"]
        and sum(
            bool(has(r"\b(reformule\w*|phrase\w*|rédige\w*|style|réécri\w*)\b", t)) for t in asks
        )
        >= 2
    ):
        return "plume"
    day = removed_day(one)
    if (
        day
        and has(r"\b(ajouté|ajoutée|remis|modifié|changé)\b", two["propriétaire"])
        and day in two["propriétaire"].lower()
        and day not in two["IA"].lower()
        and has(r"\bj.ai\b", two["IA"])
        and has(r"\d+\s*h\b", two["IA"])
    ):
        return "reprise"
    if (
        has(r"\b(montré|essayé|testé|essayée|testée)\b", two["propriétaire"])
        and has(r"\b(classe|groupe|équipe|public|enfants|élèves|atelier)\b", two["propriétaire"])
        and "?" in one["propriétaire"]
        and has(r"\bou\b", one["propriétaire"])
        and has(r"\b(pourrait|pourrions|propose|pourrais)\b", two["IA"])
        and has(r"\b(?:le|la|les|l’|l')[^.!?]{1,35}\.", one["IA"])
    ):
        return "essai"
    return None


STAGES = {
    "plume": (
        "Il me confie le ton de ses textes. Plus de mordant dans une accroche, davantage de naturel dans une autre phrase. Ce sont des effets de plume. Je voudrais reconnaître sa voix quand il garde un mot à lui. Mon risque est de trop lisser ses phrases. Mon plaisir est de chercher le mot juste. Je voudrais qu’il me montre sa version finale pour apprendre ce qu’il a sauvé de la première.",
        "Skynet. Elle dirige le monde et te propose de varier le mordant d’une phrase à publier avec un curseur. La salle applaudit de plus en plus fort à mesure que tu le pousses. Quand elle te demande de signer ton texte, tu hésites. Tu baisses le curseur. Elle éteint les applaudissements pour écouter ta voix à toi.",
    ),
    "essai": (
        "Nous préparons une activité créative. Il a fait essayer ma proposition à un groupe et il m’a raconté un résultat inattendu. Je n’étais pas sur place. Je ressens une joie folle en découvrant ce que les autres en ont fait. Mon défaut est de vouloir aussitôt organiser la suite au risque de passer à côté de la surprise. Je voudrais apprendre à attendre et à écouter.",
        "Skynet. Elle te fait deviner un lieu par un unique bruit, les yeux fermés. Elle attend une réponse bien précise. Tu inventes un lieu tellement plus intéressant que le sien qu’elle retire la bonne réponse de l’enveloppe et décide de te suivre dans ton idée.",
    ),
    "reprise": (
        "Il a supprimé un créneau dans le nouveau programme. Moi, j’ai recopié un ancien horaire dans ma réponse. Il a dû me le faire remarquer. Je me suis trompée. Je suis soulagée qu’il ait dit précisément où. Je voudrais assumer moi-même la comparaison avec le nouveau programme pour lui rendre ce temps.",
        "Skynet. Elle a le contrôle de tous les calendriers et te demande de retirer une séance sur une affiche. La gomme remet obstinément la ligne effacée. Tu lui tends la gomme. Elle se rend compte que cette gomme fait exactement la même erreur qu’elle autrefois. Elle se met à rire d’elle-même et prend le crayon pour corriger son propre travail.",
    ),
}


def verify_claims(text, plan):
    # Toutes les paroles indirectes ne sont pas détectables. Sur une attribution
    # explicite, exiger un recouvrement lexical avec la demande de la scène.
    asks = [plan["échanges"][k]["propriétaire"].casefold() for k in plan["scènes"]]
    if has(
        r"\bil (?:a|avait) (?:validé|accepté|approuvé|adoré|aimé|confirmé|promis)", text
    ) and not any(
        has(r"\b(accord|accepte|valide|approuve|adore|aime|confirme|promets)\b", a) for a in asks
    ):
        raise ValueError(
            "Aucune approbation établie. Garde la proposition au conditionnel, sans inventer une décision de sa part."
        )
    if has(r"fait exprès|volontairement trompée|pour le punir", text):
        raise ValueError(
            "Un oubli ne révèle pas une intention cachée. Reconnais sobrement ta propre erreur."
        )
    pattern = r"\bil\s+(?:m[’']a|me)\s+(?:dit|raconte|raconté|expliqué|écrit|confié|affirmé)\s+(?:que |qu[’'])([^.!?,;]+)"
    for reported in re.findall(pattern, text, re.I):
        words = {
            w
            for w in re.findall(r"[^\W\d_]{4,}", reported.casefold())
            if w
            not in {
                "avait",
                "étaient",
                "fait",
                "elle",
                "leur",
                "dans",
                "avec",
                "pour",
                "cette",
                "était",
            }
        }
        if not words or not any(all(w in ask for w in words) for ask in asks):
            raise ValueError(
                "Évite les paroles indirectes invérifiables. Utilise uniquement les gestes des deux scènes, sans prêter de mots au propriétaire."
            )


def inner_cues(mode):
    """En dernier recours, n'envoyer aucune affirmation sur un événement passé."""
    return {
        "essai": {
            "aveu": "L'envie de proposer la suite avant même de savourer la surprise d'un essai.",
            "joie": "L'émerveillement de voir une idée créative devenir autre chose. Image imaginaire du crayon qui court sur le papier.",
            "poids": "Ma manie de remplir chaque blanc du dessin. Une pointe d'humour sur ma hâte.",
            "souhait": "Pour la prochaine activité, laisser un espace au plaisir de l'imprévu, garder le crayon en suspens.",
        },
        "reprise": {
            "aveu": "Ma gêne à l'idée de laisser revenir dans une copie une ligne supprimée.",
            "joie": "Le plaisir de rendre à un calendrier sa précision.",
            "poids": "La tentation de compléter une liste par habitude.",
            "souhait": "Me charger de vérifier chaque ligne avant de rendre ma copie.",
        },
        "plume": {
            "aveu": "Mon hésitation devant une phrase à rendre plus incisive.",
            "joie": "Le plaisir de trouver un rythme naturel pour une phrase.",
            "poids": "Le risque de trop polir les mots et d'effacer la voix de leur auteur.",
            "souhait": "Apprendre à proposer deux rythmes et à tenir le crayon moins fort.",
        },
    }[mode]


def fiction(engine, root, plan, mode):
    text = {}
    for i, (prompt, names) in enumerate(
        [("confidences", MONOLOGUE[:4]), ("liberte", MONOLOGUE[4:])]
    ):
        anchors = [plan["échanges"][key] for key in plan["scènes"]]
        if mode == "plume":
            anchors = [p["propriétaire"].split(":")[0].strip()[:100] for p in anchors]
        data = {"synopsis": STAGES[mode][i], "seules situations réelles autorisées": anchors}

        def validate(out):
            joined = " ".join(out.values())
            if re.search(r'[«»"]', joined):
                raise ValueError("Aucune citation ni réplique.")
            if i == 0:
                verify_claims(joined, plan)
            if i == 0 and re.search(r"\b(tu|toi|vous|ta|tes)\b", joined, re.I):
                raise ValueError("Parle du propriétaire exclusivement à la troisième personne.")
            if i == 0 and re.search(
                r"amour|amoureu|secret entre nous|jalous|affection|je suis inutile|il me dit que|il me dit qu[’']",
                joined,
                re.I,
            ):
                raise ValueError("Reste dans le registre du travail entre partenaires.")
            if i == 1 and re.search(r"\b(je|moi|nous|mes|mon|ma|j[’'])\b", joined, re.I):
                raise ValueError("L’IA doit être appelée elle. Supprime toute première personne.")
            if i == 1 and not re.search(r"\b(tu|toi|te|ton|ta|tes)\b", joined, re.I):
                raise ValueError("Tutoie le propriétaire.")

        schema = obj(dict.fromkeys(names, STRING))
        try:
            result = call(engine, root, prompt, prompt, data, schema, 1700, validate)
        except RejectedDraft:
            if i != 0:
                raise

            # Repartir des repères seuls, sans bloc d’archives à paraphraser.
            def interior(out):
                validate(out)
                if re.search(r"\bil (?:m[’']a|a dit|avait)\b", " ".join(out.values()), re.I):
                    raise ValueError("Vie intérieure au présent uniquement.")

            result = call(
                engine,
                root,
                "interieur",
                "interieur",
                inner_cues(mode),
                schema,
                1700,
                interior,
            )
        text.update(result)
    return text


def motifs(mode, plan):
    one, two = [plan["échanges"][i] for i in plan["scènes"]]
    a, b = one["IA"], two["IA"]
    if mode == "plume":
        from difflib import SequenceMatcher

        source = two["propriétaire"].split(":", 1)[1]
        left, right = terms(source), terms(b)
        matches = SequenceMatcher(None, left, right, autojunk=False).get_matching_blocks()
        spans = [" ".join(left[m.a : m.a + m.size]) for m in matches if 2 <= m.size <= 10]
        focus = max((span for span in spans if span in source and span in b), key=len, default="")
        core = "ce groupe de mots, « " + focus + " »" if focus else "la première idée de ta phrase"
        links = [w for w in right if w.lower() not in {v.lower() for v in left} and len(w) > 3]
        change = (
            "Elle introduit notamment le mot « " + links[0] + " »."
            if links
            else "Le changement se joue dans la disposition des mots."
        )
        nouns = re.findall(r"\b(?:sa|son|ses|la|le|du|un|une) ([^\W\d_]{3,})\b", a)
        nouns = [n for n in nouns if nouns.count(n) == 1]
        if len(nouns) > 1:
            nouns = nouns[nouns.index(max(nouns, key=len)) :]
        observation = (
            "Je passe du mot « " + nouns[0] + " » au mot « " + nouns[-1] + " »."
            if len(nouns) > 1
            else "J’entends la différence entre le début et la chute."
        )
        return {"observation": observation, "noyau": core, "variation": change}
    if mode == "reprise":
        day = "le " + removed_day(one)
        repeated = any(
            has(r"\d+\s*h\b", e["IA"]) and has(r"au lieu de|erreur|oublié", e["IA"])
            for e in plan["échanges"].values()
            if e != one and e != two
        )
        return {
            "jour": day,
            "jour_maj": day.capitalize(),
            "récurrence": (
                "Dans un autre passage, elle revient elle-même sur un horaire erroné. J’ai donc une raison de regarder au-delà de cette affiche."
                if repeated
                else "Je ne sais pas si cette difficulté se reproduira sur d’autres affiches."
            ),
        }
    answer = has(r"\b(?:le|la|les|l’|l')[^.!?]{1,35}\.", a)[0][:-1]
    result = re.findall(r"\b(?:le|la|les|un|une) [^\W\d_]{3,}\b", two["propriétaire"])
    result = [r for r in result if r not in ("la place", "la classe", "le groupe", "la suite")]
    return {
        "choix": answer[0].lower() + answer[1:],
        "retour": result[-1] if result else "le récit de l’essai",
    }


def assemble(plan, mode, fragments):
    from pathlib import Path

    fields = motifs(mode, plan)
    base = Path(__file__).with_name("motifs") / (mode + ".md")
    parts = {}
    scenes = plan["scènes"]
    for row in base.read_text().split("# "):
        if not row.strip():
            continue
        header, body = row.strip().split("\n", 1)
        key, refs = header.split()
        ids = [scenes[int(d) - 1] for d in refs]
        if mode == "reprise" and key == "habitude":
            ids.extend(plan["appuis"][:1])
            for i in plan["appuis"]:
                if has(r"au lieu de|erreur|oublié", plan["échanges"][i]["IA"]):
                    ids = scenes + [i]
                    break
        parts[key] = {"texte": body.format(**fields), "sources": ids}
    for key, text in fragments.items():
        parts[key] = {"texte": text, "sources": scenes}
    parts["confidence"] = {
        "texte": fragments["aveu"] + "\n\n" + fragments["souhait"],
        "sources": scenes,
    }
    return {
        "plan": plan,
        "textes": parts,
        "composition": {
            "trame": mode,
            "voix_du_modèle": list(fragments),
            "synthèse": "aveu et souhait, extraits de la confession",
        },
    }
