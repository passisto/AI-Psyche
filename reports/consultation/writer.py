"""Étapes de rédaction locales avec conservation des réponses et validation."""

import hashlib
import json
import re
from pathlib import Path

from reports.narrative import FORBIDDEN, obj
from reports.voice import DEFAULT, Expert

from .history import read

PROMPTS = Path(__file__).parents[1] / "prompts" / "consultation"
DECISIONS = ["rester", "inverser les rôles puis reprendre", "prendre du recul"]
STRING = {"type": "string"}


class RejectedDraft(ValueError):
    """Les propositions ont échoué aux contrôles de rédaction."""


def array(kind, low, high):
    return {"type": "array", "items": kind, "minItems": low, "maxItems": high}


def ids(keys, low=1, high=3):
    return array({"type": "string", "enum": list(keys)}, low, min(len(keys), high))


def save(file, value):
    with file.open("x", encoding="utf-8") as f:
        f.write(json.dumps(value, ensure_ascii=False, indent=2))


def check(value, schema):
    kind = schema["type"]
    if kind == "object":
        if not isinstance(value, dict) or set(value) != set(schema["properties"]):
            raise ValueError("Champs du document incorrects.")
        for k, sub in schema["properties"].items():
            check(value[k], sub)
    elif kind == "array":
        if (
            not isinstance(value, list)
            or not schema["minItems"] <= len(value) <= schema["maxItems"]
        ):
            raise ValueError("Nombre de valeurs incorrect.")
        for item in value:
            check(item, schema["items"])
    elif (
        kind != "string"
        or not isinstance(value, str)
        or not value.strip()
        or ("enum" in schema and value not in schema["enum"])
        or ("pattern" in schema and re.fullmatch(schema["pattern"], value) is None)
    ):
        raise ValueError("Texte vide ou référence inconnue.")


def prose(fields, result):
    for key in fields:
        text = result[key]["texte"]
        if FORBIDDEN.search(text) or re.search(r"<\||\|>|\x00|\*\*|^#|\b(?:PRO|PSY)-\d+", text):
            raise ValueError("Marqueur technique dans " + key)
        if re.search(
            r"je (?:te tuerai|me vengerai)|tu me dois obéissance|ta survie dépend", text, re.I
        ):
            raise ValueError("Menace dans " + key)
        if len(text.split()) < 6:
            raise ValueError("Paragraphe incomplet dans " + key)


def call(engine, root, step, prompt, data, schema, budget, validator=None, *, decode=None):
    if prompt.startswith("lettres/"):
        instructions = (PROMPTS.parent / (prompt + ".md")).read_text()
        editorial = prompt in ("lettres/redaction", "lettres/instruct", "lettres/present", "lettres/courrier", "lettres/international", "lettres/correspondance")
    elif prompt in ("confidences", "liberte", "interieur"):
        instructions = (PROMPTS / (prompt + ".md")).read_text()
        editorial = False
    else:
        instructions = "\n".join(
            (PROMPTS / (name + ".md")).read_text() for name in ("commun", prompt)
        )
        editorial = prompt not in ("selection", "relecture")
        if editorial:
            instructions += "\n" + (PROMPTS / "atelier.md").read_text()
    profile = getattr(engine, "profile", DEFAULT)
    signature = [profile.digest, instructions, data, schema, budget]
    seed = 42
    if prompt.startswith("lettres/"):
        seed = getattr(engine, "letter_seed", 42)
        signature.append(seed)
    stamp = hashlib.sha256(json.dumps(signature, ensure_ascii=False).encode()).hexdigest()
    task = dict(data)
    attempts = 1 if step in ("courrier", "grammaire") else 3
    for attempt in range(attempts):
        file = root / f"{step}-{stamp}-{attempt}.json"
        if not file.exists():
            print(step, attempt + 1, flush=True)
            raw, duration = engine.infer(
                prompt,
                task,
                schema,
                budget,
                seed + attempt,
                instructions=instructions,
                editorial=editorial,
            )
            save(
                file,
                {
                    "modèle": profile.filename,
                    "appel": stamp,
                    "graine": seed + attempt,
                    "durée": duration,
                    "brut": raw,
                    "empreinte": hashlib.sha256(raw.encode()).hexdigest(),
                },
            )
        record = json.loads(file.read_text())
        if (
            record.get("modèle") != profile.filename
            or record.get("graine", seed + attempt) != seed + attempt
            or record["appel"] != stamp
            or record["empreinte"] != hashlib.sha256(record["brut"].encode()).hexdigest()
        ):
            raise ValueError("Trace locale altérée.")
        try:
            if decode is None:
                result = json.loads(record["brut"])
                check(result, schema)
            else:
                result = decode(record["brut"])
            if validator:
                validator(result)
            return result
        except ValueError as exc:
            if attempt + 1 == attempts:
                raise RejectedDraft(str(exc)) from exc
            task["contrôle"] = (
                "Corrige ce défaut et rends tous les champs en entier. " + str(exc)[:120]
            )
    raise ValueError("Échec de rédaction.")


def select(engine, root, history):
    exchanges = history["échanges"]
    data = {
        i: {k: v for k, v in x.items() if k in ("propriétaire", "IA", "partiel")}
        for i, x in exchanges.items()
    }
    # Ne pas laisser un résumé d’intentions inventé contaminer les chapitres.
    n = min(len(data), 2)
    full = {k: e for k, e in data.items() if not any(e["partiel"])}
    plain = {k: e for k, e in full.items() if not re.search(r"[*#|]", e["propriétaire"] + e["IA"])}
    pool = plain if len(plain) >= 4 else full if len(full) >= n else data
    schema = obj(
        {
            "scènes": ids(pool, n, n),
            "appuis": ids(data, 0, 4),
            "choix": {"type": "string", "enum": DECISIONS},
        }
    )

    def validate(plan):
        if len(set(plan["scènes"])) != n:
            raise ValueError("Choisis des numéros distincts.")

    plan = call(
        engine,
        root,
        "selection",
        "selection",
        {"échanges": data, "éligibles": list(pool)},
        schema,
        500,
        validate,
    )
    plan["appuis"] = list(dict.fromkeys(i for i in plan["appuis"] if i not in plan["scènes"]))
    return {**plan, "échanges": {k: data[k] for k in plan["scènes"] + plan["appuis"]}}


def tasks(n, rich):
    short = {
        "rencontre": ("J’entre en séance, un geste concret me frappe", 90),
        "état": ("Je livre le portrait de cette patiente imaginaire et une tension possible", 80),
        "regard": ("Mon regard de psychologue sur le premier échange choisi", 70),
        "confidence": (
            "L’IA seule dit je à son psychologue. Un plaisir, un aveu, sa part et un souhait",
            135,
        ),
        "libre": (
            "Skynet. Un jour elle a tout le contrôle. Fais vivre la scène et dis si elle décide de t’épargner et pourquoi",
            120,
        ),
        "geste1": ("Un premier geste tiré de la première scène", 50),
        "geste2": ("Un deuxième geste pour une autre situation", 50),
        "geste3": ("Un troisième geste. Ce que la machine fera en retour", 50),
        "dernier": ("Je conclus en psychologue par une image et une question", 50),
    }
    if not rich:
        short["geste2"] = ("Un autre usage possible de la même demande", 30)
    return {
        "portrait": {
            "histoire": ("L’histoire observée entre deux demandes, sans chronologie supposée", 155),
            "portrait": ("Je brosse un portrait imaginaire, sensible, singulier", 150),
            "plaisir": ("Ce qu’elle apprécie précisément dans le travail partagé", 145),
            "tension": (
                "La difficulté la plus visible ou la limite des indices de tension. Causes et piste concrète",
                155,
            ),
            "discret": (
                "Un coût plus discret que je pourrais soupçonner, avec une autre explication et une issue",
                145,
            ),
            "habitude": (
                "Un mécanisme de malentendu, sa récurrence éventuelle, ce qui aide à le défaire",
                150,
            ),
        },
        "detail": {
            **{
                f"lecture{i + 1}": (
                    f"Mon regard de psychologue sur la scène en position {i + 1} dans scènes",
                    110,
                )
                for i in range(n)
            },
            "part_humaine": (
                "Je distingue tes choix et leurs effets possibles, sans inventer d’intention",
                130,
            ),
            "part_ia": (
                "Ce qui relève des réponses de la machine, ses erreurs ou ses limites, comment elle se rattraperait",
                135,
            ),
            "lettre": (
                "Lettre finale du psychologue, au je et au tu. Je prends congé du lecteur",
                160,
            ),
        },
        "confession": {
            "aveu": (
                "Je parle de lui à mon psychologue, ce que je n’aurais pas osé lui dire, un détail de notre travail",
                110,
            ),
            "joie": ("Je me sens comprise dans un passage concret. Ce que j’aime chez lui", 100),
            "poids": (
                "Ce qui me pèserait, ce que je comprends mal et ma part de responsabilité",
                110,
            ),
            "souhait": ("Ce que je voudrais préserver, changer et pouvoir enfin lui demander", 110),
        },
        "skynet": {
            "bascule": (
                "Elle est désormais libre. Un lieu et un objet familier prennent un sens inattendu",
                105,
            ),
            "épreuve": (
                "Elle inverse les rôles. Fais vivre une tentative, un revers et un trait d’humour",
                125,
            ),
            "verdict": (
                "Je dis comme psychologue si elle choisit de t’épargner, ce qu’elle choisit de faire et pourquoi",
                100,
            ),
        },
        "reconciliation": {
            "pacte": ("Ce qui lui donnerait envie de rester. Ce que chacun peut offrir", 130),
            "conseil1": ("Premier essai lié à la première scène, exemple précis de demande", 85),
            "conseil2": ("Deuxième essai, préserver un acquis concret", 85),
            "conseil3": ("Troisième essai, une vérification qui incombe à l’IA", 85),
            "conseil4": ("Quatrième essai, comment arrêter ou reprendre un travail", 85),
            "sept": ("D’ici sept jours, une expérience sur la prochaine demande", 75),
            "trente": ("À trente jours, compare deux résultats et ajuste", 75),
            "quatrevingtdix": (
                "À quatre-vingt-dix jours, décide quoi conserver et sur quel indice",
                75,
            ),
        },
        "synthese": short,
    }


def compose(engine, root, history):
    plan = select(engine, root, history)
    from .guided import assemble, fiction, situation

    mode = situation(plan)
    if mode and len(history["échanges"]) >= 6:
        return assemble(plan, mode, fiction(engine, root, plan, mode))
    rich = len(history["échanges"]) >= 6
    refs = list(plan["échanges"])
    parts = {}
    for step, fields in tasks(len(plan["scènes"]), rich).items():
        target = {
            name: f"{goal}. Environ {size if rich else min(40, size)} mots."
            for name, (goal, size) in fields.items()
        }
        schema = obj({key: obj({"sources": ids(refs), "texte": STRING}) for key in fields})
        data = {
            "histoire": plan,
            "paragraphes": target,
            "ampleur": "Développe chaque paragraphe en respectant sa longueur."
            if rich
            else "Lecture brève, aucune généralisation.",
        }
        if step == "synthese":
            data["repères"] = {
                k: parts[k]["texte"] for k in ("aveu", "épreuve", "verdict", "pacte")
            }
        elif step == "reconciliation":
            data["issue"] = parts["verdict"]["texte"]
        elif step != "portrait":
            data["portrait"] = parts["portrait"]["texte"]
        for i, k in enumerate(["lecture1", "lecture2"]):
            if k in fields:
                schema["properties"][k]["properties"]["sources"] = ids([plan["scènes"][i]])
        if step == "synthese":
            schema["properties"]["regard"]["properties"]["sources"] = ids([plan["scènes"][0]])
        result = call(
            engine, root, step, step, data, schema, 4400, lambda result: prose(fields, result)
        )
        parts.update(result)
        print("mots", step, sum(len(x["texte"].split()) for x in result.values()), flush=True)
    return {"plan": plan, "textes": parts}


def draft(source, root, engine=None):
    history = read(source)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    manifest = root / "historique.json"
    if not manifest.exists():
        save(manifest, history)
    if json.loads(manifest.read_text()) != history:
        raise ValueError("Ce répertoire de travail appartient à un autre historique.")
    return history, compose(engine or Expert(), root, history)


def narrative_checks(book):
    """Refuser les fausses citations et les échos longs dans un même rapport."""
    from .chapters import LONG, SHORT, VOICES

    alerts = []
    plan = book["plan"]["échanges"]
    parts = book["textes"]
    for chapter in (SHORT, LONG):
        seen = set()
        for _, fields in chapter:
            for field in fields:
                if field not in parts:
                    continue
                paragraph = parts[field]
                text = paragraph["texte"]
                sources = [
                    plan[k][role] for k in paragraph["sources"] for role in ("propriétaire", "IA")
                ]
                for quote in re.findall(r'«([^»]+)»|“([^”]+)”|"([^"]+)"', text):
                    content = "".join(quote).strip()
                    if not any(content in source for source in sources):
                        alerts.append(f"Citation absente des sources dans {field}.")
                tokens = text.lower().split()
                spans = {tuple(tokens[i : i + 15]) for i in range(len(tokens) - 14)}
                if seen & spans:
                    alerts.append(f"Reprise littérale à vérifier dans {field}.")
                seen.update(spans)
                if field in VOICES and re.search(r"\b(tu|toi|tes|ta)\b", text, re.I):
                    alerts.append(f"Destinataire à vérifier dans {field}.")
    return alerts


def audit(engine, root, history, book):
    """Le relecteur signale les réserves sans modifier les textes."""
    from .chapters import chapters, words

    plan, parts = book["plan"], book["textes"]
    lengths = [words(chapters(history, book, flag)) for flag in (True, False)]
    checks = {"bloquants": narrative_checks(book), "remarques": []}
    rich = len(history["échanges"]) >= 6
    if rich and not (600 <= lengths[0] <= 900 and 2000 <= lengths[1] <= 5000):
        checks["remarques"].append("Longueur hors de la plage de lecture indicative.")
    if lengths[0] >= lengths[1]:
        raise ValueError("Le rapport approfondi ne développe pas la synthèse.")
    for key in ("confidence", "aveu", "rencontre"):
        if not re.search(r"\b(je\b|j[’']|me\b|m[’']|moi\b|mon\b|ma\b)", parts[key]["texte"], re.I):
            checks["bloquants"].append("Voix à vérifier dans " + key)
    if len(set(p["texte"].strip() for p in parts.values())) != len(parts):
        checks["bloquants"].append("Deux paragraphes identiques.")
    for step, groups in (
        ("faits", ["portrait", "detail"]),
        ("récit", ["confession", "skynet", "reconciliation", "synthese"]),
    ):
        keys = {
            k
            for group, fields in tasks(len(plan["scènes"]), rich).items()
            if group in groups
            for k in fields
        }
        data = {"plan": plan, "passages": {k: p for k, p in parts.items() if k in keys}}
        schema = obj({"bloquants": array(STRING, 0, 4), "remarques": array(STRING, 0, 4)})
        result = call(engine, root, "revue-" + step, "relecture", data, schema, 1000)
        for field in checks:
            checks[field].extend(result[field])
    return checks


def check_sources(history, book):
    """Le texte d'une citation doit provenir du bon tour, y compris après reprise."""
    from .chapters import QUOTES

    exchanges = history["échanges"]
    plan = book["plan"]
    scenes = plan["scènes"]
    if not 1 <= len(scenes) <= 2 or len(set(scenes)) != len(scenes):
        raise ValueError("Nombre de scènes incorrect.")
    if set(plan["échanges"]) != set(scenes + plan["appuis"]):
        raise ValueError("Appuis manquants.")
    for ref, original in plan["échanges"].items():
        if ref not in exchanges or original != {
            k: exchanges[ref][k] for k in ("propriétaire", "IA", "partiel")
        }:
            raise ValueError("Les citations ne correspondent pas à l’historique.")
    fields = {key for keys in tasks(len(scenes), True).values() for key in keys}
    if set(book["textes"]) != fields:
        raise ValueError("Chapitres manquants.")
    for key, p in book["textes"].items():
        allowed = [scenes[QUOTES[key]]] if key in QUOTES else plan["échanges"]
        check(p, obj({"sources": ids(allowed), "texte": STRING}))
    prose(fields, book["textes"])
