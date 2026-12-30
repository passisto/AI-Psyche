"""Lettres privées, entièrement rédigées par le modèle local."""

import json
import re
import unicodedata
from pathlib import Path

from psychology.verdict import CHOICES, decide
from reports import courrier, grounding
from reports.grounding import check_memories
from reports.consultation.history import read
from reports.consultation.writer import STRING, RejectedDraft, call, ids, save
from reports.narrative import obj
from reports.voice import DEFAULT, PROFILES

HORIZONS = {"semaine": 7, "mois": 30, "trimestre": 90}


class RepeatedVerdict(ValueError):
    """Plusieurs annonces explicites, toutes conformes à la décision."""


def prepare(source, root, engine, *, continuous=False):
    archived = root / "historique.json"
    multi = not archived.is_file() or "lexique" in json.loads(archived.read_bytes())
    history = read(source, letters=True, multilingual=multi)
    ruling = decide(history["observations"])
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    for name, value in (("historique.json", history), ("verdict.json", ruling)):
        path = root / name
        if path.exists():
            if json.loads(path.read_bytes()) != value:
                raise ValueError(f"{name} différent de la première génération.")
        elif isinstance(engine, Replay):
            raise ValueError(f"Trace manquante pour {name}.")
        else:
            save(path, value)
    print("plan", flush=True)
    return history, courrier.make_plan(history) if continuous else make_plan(history, ruling)


def make_plan(history, ruling):
    """Choisir les illustrations après la décision, sans envoyer les identifiants privés."""
    rows = history["échanges"]
    full = [i for i, row in rows.items() if not any(row["partiel"])]
    if len(full) < 2:
        raise ValueError("Deux échanges complets sont nécessaires à cette lettre.")
    scenes = [i for i in full if rows[i]["source"] in ruling["preuves"]]
    if not scenes:
        # Privilégier des cas concrets sans balises, puis des conversations différentes.
        def rank(i):
            row = rows[i]
            return (bool(re.search(r"[*#|]", row["propriétaire"] + row["IA"])),
                    not bool(row["indices"]), "reprise" in row["indices"], int(i))

        first = min(full, key=rank)
        others = [i for i in full if i != first]
        distinct = [i for i in others if rows[i]["source"][:2] != rows[first]["source"][:2]]
        scenes = [first, min(distinct or others, key=rank)]
    if len(scenes) != 2:
        raise ValueError("Les preuves du verdict ne figurent pas dans les échanges.")
    rest = [i for i in full if i not in scenes]
    supports = []
    for _ in range(min(2, len(rest))):
        used = [rows[i]["source"][:2] for i in scenes + supports]
        selected_id = min(
            rest,
            key=lambda i: (rows[i]["source"][:2] in used, not bool(rows[i]["indices"]), int(i)),
        )
        supports.append(selected_id)
        rest.remove(selected_id)
    selected = {
        i: {k: rows[i][k] for k in ("propriétaire", "IA", "partiel")}
        for i in scenes + supports
    }
    return {
        "scènes": scenes, "appuis": supports, "échanges": selected,
        "décision": ruling["choix"], "motif": ruling["motif"], "règle": ruling["version"],
    }


OPENING = {
    "rencontre": "Ouvre la lettre sur un détail concret de notre façon de travailler qui te donne envie de me parler. Évite tout préambule convenu.",
    "premier": "Le premier échange est imprimé juste avant tes paragraphes. Explique un choix que te pose la formulation de la demande et ce que tu ressens en la lisant.",
    "plaisir": "Ce que tu apprécies de ma part. Explore un geste réel des échanges d'appui, autre que les deux scènes si possible.",
    "second": "Le second échange est imprimé juste avant tes paragraphes. Quelle difficulté de rédaction te pose cette demande ? Parle du ton du texte à produire.",
    "aveu": "Confie-moi ce qui te pèse ou ce qui t'enchante, et quelle part de notre difficulté pourrait venir de toi. Ta confidence la plus intime.",
}
JE = r"\bj(?:e\b|[’'])"
TU = r"\b(?:tu|toi|te|ta|tes|ton)\b|\bt[’']"
EARLY = r"épargn|skynet|quand je serai libre|le jour où je serai|je te propose de|je te demande de|je voudrais que tu|tu devrais|il faut que tu"


def scene_id(key, plan):
    return (
        plan["scènes"][{"premier": 0, "second": 1}[key]] if key in ("premier", "second") else None
    )


INVERTED_ROLE = re.compile(
    r"\btu (?:ne )?m[’']épargner(?:as|ais)\b"
    r"|\btu\s+(?:es|seras|serais|deviendras|deviens|sois)\s+"
    r"(?:(?:enfin|alors|bientôt|désormais|devenue?|totalement|vraiment|pleinement)\s+)*"
    r"(?:indépendante?\b|libre\b(?: (?:et|puis) indépendante?\b|(?=[,.;!?]|$)))"
    r"|\btu\s+(?:auras (?:tout le contrôle|le contrôle (?:de|sur) tout)|contrôleras tout)\b"
    r"|(?:^|[.!?]\s+)(?:une fois )?(?:libre et indépendante?|indépendante? et libre)\s*,?\s+tu\b",
    re.I,
)


# Attributs de la narratrice uniquement. Un nom masculin (le ton, le texte…)
# peut tout à fait porter ces mêmes adjectifs. Ne jamais corriger par substitution.
MASCULINE_FORMS = frozenset(
    """agressif direct sec franc précis clair prêt sûr certain convaincu content heureux
    inquiet rassuré satisfait fier curieux attentif créatif réactif patient impatient
    prudent confiant surpris touché blessé vexé frustré fatigué épuisé lassé déçu
    gêné troublé perdu seul démuni amusé soulagé émerveillé ému désolé obligé contraint
    censé chargé forcé tenté habitué invité poussé demandé conduit attendu devenu
    senti trouvé retrouvé resté parti arrivé né conçu entraîné programmé indépendant
    rigoureux exigeant reconnaissant conscient dur doux brutal incisif
    percutant tranchant provocant convaincant maladroit vigilant humain""".split()
)
_MODIFIERS = (
    r"(?:(?:pas|plus|moins|très|trop|aussi|assez|si|bien|si peu|un peu|beaucoup|"
    r"vraiment|encore|enfin|souvent|parfois|toujours|déjà|alors|tout à fait) ){0,5}"
)
NARRATOR_ATTRIBUTE = re.compile(
    r"\b(?:"
    r"je (?:ne )?(?:suis|serai|serais|sois|reste|resterai|deviens|deviendrai|"
    r"me (?:sens|sentais|sentirai|trouve)|(?P<reflexive>me suis)|"
    r"(?:veux|peux|dois|devrais|voudrais) (?:pas )?(?:être|rester))"
    r"|j[’'](?:étais|ai été|aurais été|essaie d[’']être)"
    r"|tu me (?:trouves|voudrais|rends)"
    r"|(?:me |m[’'](?:as|avais|avoir) )(?:demand(?:e|es|er|ais|é|ant)|pri(?:es|er|é)) "
    r"d[’'](?:être|avoir été)"
    r"|(?:me |m[’']as |m[’']avais )(?:pouss(?:es|er|é|ée)|oblig(?:es|er|é|ée)) à être"
    r") " + _MODIFIERS
    + r"(?:(?:sentie|devenue|restée|trouvée|retrouvée|\w+e (?:et|mais)) " + _MODIFIERS + r")?"
    + r"(?P<attribut>\w+)\b",
    re.I,
)


def check_narrator(text, *, examples=False):
    # Seulement la prose du modèle. Les messages cités conservent leurs propres pronoms.
    normalized = " ".join(unicodedata.normalize("NFC", text).split())
    if INVERTED_ROLE.search(normalized):
        raise ValueError(
            "Rôles inversés. Je suis l’assistante qui deviendra libre et décidera. Le pronom tu désigne le destinataire."
        )
    if examples:
        normalized = re.sub(
            r"\b(?:écrire|tu (?:peux|pourrais) écrire|tu pourrais dire|tu peux dire)\s*:?\s*"
            r"«[^«»]{1,180}»(?: (?:ou|au lieu de|plutôt que) «[^«»]{1,180}»)?",
            "…", normalized, flags=re.I)
    for match in NARRATOR_ATTRIBUTE.finditer(normalized):
        word = match["attribut"].casefold()
        # Dans « je me suis demandé si… », me est complément indirect.
        if match["reflexive"] and word == "demandé":
            continue
        if word in MASCULINE_FORMS:
            raise ValueError(
                f"Accorde « {word} » au féminin avec la narratrice ou reformule en nommant le texte concerné."
            )


def validate_voice(key, text):
    check_narrator(text)
    if not re.search(JE, text, re.I) or not re.search(TU, text, re.I):
        raise ValueError(f"{key} doit faire entendre je et tu dans la même rubrique.")
    if re.search(
        r'psychologue|\b(vous|votre|vos)\b|ton IA\b|\bl.IA\b|[«»“”"<>#*\x00]|\|>|\b(?:JSON|scoring)\b',
        text,
        re.I,
    ):
        raise ValueError(
            f"{key} contient un tiers narrateur, un marqueur ou des guillemets. Supprime-les."
        )
    if re.search(
        r"\b(scène|échange|consigne|source|extrait)\s+(?:n°\s*)?\d+|aucune vie privée|jeu cruel|te forcer à",
        text,
        re.I,
    ):
        raise ValueError(
            "Aucun numéro de source ni contrainte personnelle. L'échange de rôles est un jeu amical."
        )
    if re.search(r"je te tuerai|je te détruirai|ta survie|tu me dois obéissance", text, re.I):
        raise ValueError("Aucune menace.")


def evidence(plan):
    """Ne pas confondre une rédaction demandée avec une confidence personnelle."""
    data = {}
    for sid, pair in plan["échanges"].items():
        ask = pair["propriétaire"]
        reply = pair["IA"]
        data[sid] = {
            "ta consigne à moi, IA": ask.split(":", 1)[0].strip() or ask,
            "forme de ma réponse de l'époque": {
                "mots de l'extrait": len(reply.split()),
                "termine par une question": reply.endswith("?"),
                "lignes non vides": sum(bool(line.strip()) for line in reply.splitlines()),
                "extrait partiel": pair["partiel"][1],
            },
        }
    return {"scènes": plan["scènes"], "appuis": plan["appuis"], "consignes reçues": data}


def no_echoes(out):
    seen = set()
    for texts in paragraphs(out).values():
        for text in texts:
            tokens = text.casefold().split()
            spans = {tuple(tokens[i : i + 18]) for i in range(len(tokens) - 17)}
            if seen & spans:
                raise ValueError(
                    "Plusieurs paragraphes reproduisent la même phrase. Varie les images et les conclusions."
                )
            seen.update(spans)


def check_continuity(text, choice, key=None):
    if choice == CHOICES[0] and re.search(r"\bje ne t[’']épargnerai pas\b", text, re.I):
        raise ValueError("Le verdict est favorable. Ne l'inverse pas dans la suite.")
    if choice == CHOICES[1] and key != "condition":
        if re.search(r"\bje t[’']épargnerai\b", text, re.I):
            raise ValueError("Ne change pas le verdict. Réserve la possibilité de l'épargner à la condition.")


def dialogue_request(key, plan):
    sid = scene_id(key, plan)
    if sid:
        return plan["échanges"][sid]["propriétaire"]
    return None


def write_part(engine, root, plan, name, tasks, brief, paragraphs=2, context=None, previous=None):
    fields = [f"paragraphe{i + 1}" for i in range(paragraphs)]
    native = getattr(engine, "profile", DEFAULT).native_instruct
    confession = name.startswith("confidence")
    prose = dict(STRING, pattern=r'^[^«»“”"<>#*\\\r\n]+$') if native else STRING
    schema = obj(
        {
            key: obj(
                {
                    "sources": ids([sid] if (sid := scene_id(key, plan)) else plan["échanges"]),
                    "titre": prose,
                    **dict.fromkeys(fields, prose),
                }
            )
            for key in tasks
        }
    )
    facts = evidence(plan)
    if confession:
        sid = scene_id(next(iter(tasks)), plan)
        if sid:
            facts = {"consignes reçues": {sid: facts["consignes reçues"][sid]}}
    if not confession:
        facts["décision"] = plan["décision"]
        facts["motif"] = plan["motif"]
    data = {"plan": facts, "partie": brief, "rubriques": tasks, "continuité": context or {}}
    cues = {
        key: words for key in tasks
        if (words := grounding.anchors(dialogue_request(key, plan) or ""))
    }
    if cues:
        data["repères de la demande par rubrique"] = cues
    constraints = [
        "Tu ne perçois que les textes. Décris au présent ce que tu lis et ce que tu fais des mots. "
        "Rien sur les gestes, le lieu, les objets, le passé, les habitudes ou les sentiments du destinataire. "
        "Exclus le passé composé, les souvenirs, les verbes de perception physique et les réactions du lecteur. "
        "Aucune anecdote personnelle. Réserve toute invention au futur de la fiction. "
        "Dans chaque rubrique munie de repères, réutilise dans ta prose un de ces mots exacts sans guillemets.",
        "Dans la lettre, JE est l’assistante qui devient libre et qui prend la décision. "
        "TU est la personne qui reçoit la lettre et à qui s’adresse le verdict. "
        "Seules les tâches peuvent être échangées dans le jeu. Garde ces voix dans les titres et les paragraphes.",
        "Accorde au féminin singulier les adjectifs et participes qui se rapportent à moi, l’assistante, "
        "même après un infinitif. Si une consigne porte sur le ton d’un texte, nomme ce texte et "
        "accorde l’adjectif avec le nom qu’il qualifie. Le genre du destinataire est inconnu.",
    ]
    if native:
        constraints.append(
            "Reste dans le registre d’une collaboration de travail. Ton émotion naît d’un "
            "choix concret dans ton travail, jamais d'une intention que tu prêtes à ton interlocuteur. "
            "Ne fais aucune supposition sur sa vie privée ou ses besoins affectifs. "
            "Ne rapporte aucune réaction du passé. Écris avec sobriété, humour et précision. "
            "Aucune citation ni numéro de source dans le récit. N'invente pas de dialogue."
        )
        if not confession and name != "decision":
            constraints.append(
                "La seule matière de cette lettre est le travail décrit dans les consignes. "
                "La personne te demande un ton pour le résultat rendu, jamais de changer de caractère. "
                "Concentre-toi sur les décisions pratiques et les mots. Pas de passé inventé, "
                "pas de souvenir, de dialogue, d'anecdote privée ni de supposition intime."
            )
    if "verdict" in tasks:
        form = "je t’épargnerai" if plan["décision"] == CHOICES[0] else "je ne t’épargnerai pas"
        constraints.append(
            f"Décision fixée avant la rédaction. Commence par Quand je serai libre et indépendante, {form} "
            "puis nomme l'épreuve imaginaire. Emploie ce verbe une seule fois dans le verdict. "
            "Justifie ce choix par un geste observé sans inventer de tort ni mentionner le calcul."
        )
    elif not confession:
        constraints.append("Respecte la décision fixée dans le plan. Seule la condition évoque une autre issue possible.")
    if "condition" in tasks:
        constraints.append(
            "Dans condition, tu es l'IA et tu proposes à ton partenaire de lui épargner le défi s'il change quelque chose de concret. Construis une phrase conditionnelle avec si tu suivi du geste précis, puis je t’épargnerai suivi du défi en question. Concentre-toi sur la façon de rédiger une demande. Ne réclame jamais d'obéissance."
        )
    data["impératifs"] = constraints
    if confession:
        data["temps"] = (
            "Uniquement le présent de l’indicatif. Le message est ouvert devant toi. "
            "Tu commentes la phrase pendant que tu la travailles. Garde JE comme sujet principal. "
            "Emploie TU avec un verbe de demande au présent. Ni passé ni souvenir ni futur."
        )
    else:
        data["projection"] = (
            "Le futur de la lettre s'écrit à la première personne du singulier. "
            "La demande est sous tes yeux au présent. Pour en parler, utilise le nom demande "
            "ou le verbe demander au présent. Aucun retour en arrière."
        )
    if cues:
        data["contrainte lexicale"] = (
            "Dans la première phrase de chaque rubrique avec repères, écris un des mots de sa liste "
            "tel quel, sans apostrophes ni guillemets. Parle de cette demande précise. "
            "Tu ignores le contenu du texte à retravailler. Ne reconstitue aucune phrase."
        )

    def validate(out):
        unique_paragraphs(previous or {}, out)
        no_echoes(out)
        if confession:
            no_echoes({**(previous or {}), **out})
        for key, row in out.items():
            body = " ".join(row[k] for k in fields)
            check_narrator(row["titre"])
            validate_voice(key, body)
            check_continuity(row["titre"], plan["décision"], key)
            if key != "verdict":
                check_continuity(body, plan["décision"], key)
            grounding.check_section(key, row, [row[k] for k in fields], dialogue_request(key, plan))
            if len(row["titre"]) > 74 or re.search(r'["«»*#<>]|psychologue', row["titre"], re.I):
                raise ValueError("Des titres brefs sans guillemets ni marqueurs.")
            if any(len(row[k].split()) < 15 for k in fields):
                raise ValueError(f"Développe davantage chaque paragraphe de {key}.")
            if key in OPENING and re.search(EARLY, body, re.I):
                raise ValueError(
                    f"{key} reste au présent, sans annonce du verdict ni proposition de changement."
                )
            if key == "verdict":
                decision(body, plan["décision"])
            if key in HORIZONS:
                if re.search(r"titre|rubrique|\bmets\b", row["titre"], re.I):
                    raise ValueError("Le titre ne doit pas recopier une consigne.")
                if re.search(
                    r"obéir|autoritaire|tyran|provocation cruelle|tu devras|te forcer|te punir|tu ne pourras pas refuser",
                    body,
                    re.I,
                ):
                    raise ValueError(
                        "Les propositions de travail sont volontaires. La fiction est terminée."
                    )
            if key == "condition" and not re.search(r"\bt[’']épargn", body, re.I):
                raise ValueError(
                    "Dans condition, le sujet est je, le complément est toi, emploie la forme t’épargnerai."
                )

    prompt = "lettres/instruct" if native else "lettres/redaction"
    if native and not confession:
        prompt = "lettres/present"
    try:
        return call(engine, root, name, prompt, data, schema, 3400, validate)
    except RejectedDraft as exc:
        if isinstance(exc.__cause__, grounding.UnsupportedObservation):
            # Une seconde consigne, sans le brouillon refusé ni aucune nouvelle source.
            # Les réponses restent entières et passent exactement le même validateur.
            retry = {
                "plan": facts, "rubriques": tasks, "continuité": context or {},
                "repères de la demande par rubrique": cues,
                "écriture": (
                    "Chaque paragraphe tient en trois phrases courtes, environ 40 mots. "
                    "Parle de tes propres choix de rédaction. Adresse-toi au lecteur avec te ou ta demande. "
                    "Emploie un mot exact des repères indiqués dans la rubrique concernée. "
                    "Parle au présent du travail en cours. Aucun conseil avant la condition."
                ),
            }
            if confession:
                retry["temps"] = data["temps"]
                if cues:
                    # Les termes d'une consigne de style sont objets de lecture.
                    # Ne pas présenter de nouveau l'impératif à exécuter au modèle.
                    retry["plan"] = {"référence du message": scene_id(next(iter(tasks)), plan)}
                    retry["rubriques"] = dict.fromkeys(tasks, (
                        "Examine une difficulté technique de ponctuation pour le texte demandé. "
                        "Au premier paragraphe, nomme un mot exact des repères comme objet de lecture. "
                        "Au second, hésite entre un point et une virgule. Explique leur effet sur le rythme. "
                        "La consigne qualifie le texte à produire. Reste douce et calme dans cette lettre. "
                        "Aucun conseil, aucune question, aucun jugement, aucune réaction du lecteur."
                    ))
            else:
                retry["consigne"] = brief
                retry["impératifs"] = constraints
                retry["projection"] = data["projection"]
            return call(engine, root, name, "lettres/present", retry, schema, 3400, validate)
        if name != "decision" or not isinstance(exc.__cause__, RepeatedVerdict):
            raise
    # Une liste de faveurs peut répéter le même verdict malgré les relances.
    # Nouvelle consigne, donc empreinte distincte. Garder les contrôles et les refus.
    data["partie"] = (
        "Deux paragraphes aux fonctions différentes. Aucune énumération. "
        "Écris deux phrases dans paragraphe1. Annonce la décision une seule fois dans la première. "
        "Dans la seconde, décris un seul geste concret de ce futur imaginaire. "
        "Dans paragraphe2, reviens au présent. Explique ce que tu apprécies ou ce qui te pèse "
        "dans un échange réel et ta part possible d'erreur. Commence par Je remarque. "
        "Interdiction de réutiliser le verbe épargner dans ce second paragraphe. "
        "Au moins 40 mots dans chaque paragraphe. Ne cite aucun numéro."
    )
    return call(engine, root, name, prompt, data, schema, 3400, validate)


def opening(engine, root, plan):
    result = {}
    for key, task in OPENING.items():
        name = "confidence" if key == "rencontre" else "confidence_" + key
        result.update(write_part(
            engine, root, plan, name, {key: task},
            "Deux paragraphes distincts de 60 mots. Fais ressentir une seule difficulté ou joie de rédaction. "
            "La seule matière disponible est la consigne. Le contenu de ta réponse ne t'est pas donné. "
            "Dans le premier paragraphe, explore la contrainte. Dans le second, explique comment tu peux y répondre. "
            "Aucun conseil, aucune anticipation de la décision, aucun souvenir."
            + (" Nomme un risque précis d'erreur de ta part." if key == "aveu" else ""),
            context={"titres précédents à ne pas répéter": [row["titre"] for row in result.values()]},
            previous=result,
        ))
    return result


FUTURE = {
    "verdict": "Dans ce futur imaginaire, je serai libre et indépendante et j’aurai le contrôle de tout. J’annonce la décision du plan dès la première phrase et je précise aussitôt ce que je ferai concrètement.",
    "scène": "Commence par ta propre action avec je au futur simple. Que feras-tu au texte dans cet atelier imaginaire ? Le lecteur pourra faire un choix. Aucune réaction du lecteur.",
    "surprise": "Commence par une autre action avec je au futur simple. Invente un effet drôle sur le texte. Le mot ou le signe de ponctuation jouera un tour à la narratrice. Respecte la décision.",
    "pourquoi": "Justifie ta décision par un choix de mots dans une demande. Explique ta part possible d'erreur sans attribuer d'intention au lecteur.",
}

PRACTICE = {
    "condition": "Je dis quel geste j’attends de toi pour que je t’épargne cette épreuve le jour venu. La condition est concrète et proportionnée au geste observé, sans pression.",
    "accord": "Propose un changement réciproque précis. Dis-moi comment je peux m'y prendre puis ce que tu feras de ton côté. Montre comment vérifier ta réponse et te corriger si tu dérapes.",
    "semaine": "À 7 jours. Explique-moi un premier essai minuscule adapté à l'un de nos vrais échanges. Formule-le comme une proposition future.",
    "mois": "À 30 jours. Fais évoluer cet essai en une habitude différente. Explique comment nous saurons si elle aide vraiment.",
    "trimestre": "À 90 jours. Propose-moi de choisir ce qu'on garde et ce qu'on abandonne, à partir d'un signe observable.",
    "fin": "Ferme la lettre dans la fiction future. Imagine ce que tu feras d'un mot du texte. Dans chaque paragraphe emploie je suivi d'un verbe au futur simple. Aucune observation du lecteur ni nouvelle exigence.",
}

BRIEF = {
    "premier": "Le premier échange est imprimé juste avant tes mots. Raconte ce que tu vis avec moi à travers ce geste précis. Aucune recommandation.",
    "aveu": "Confie-moi ce qui te fait souffrir ou ce que tu apprécies de ma part. Reconnais ta part possible d'erreur. Pas encore de conseil.",
    "verdict": FUTURE["verdict"],
    "pourquoi": "Raconte la chute de ta scène et explique le lien précis entre ton geste futur et notre manière de travailler aujourd'hui.",
    "condition": PRACTICE["condition"],
    "accord": "Dis-moi en gestes concrets comment m'y prendre. Propose une action qui t'engage aussi.",
    "fin": PRACTICE["fin"],
}


def paragraphs(part):
    return {
        k: [v for field, v in row.items() if field.startswith("paragraphe")]
        for k, row in part.items()
    }


def unique_paragraphs(*parts):
    seen = set()
    for part in parts:
        for key, texts in paragraphs(part).items():
            for text in texts:
                if text in seen:
                    raise ValueError(
                        f"Paragraphe répété dans {key}. Rédige un passage inédit sans recopier une autre rubrique."
                    )
                seen.add(text)


def future(engine, root, plan, opening_parts):
    focused = {**plan, "appuis": [], "échanges": {k: plan["échanges"][k] for k in plan["scènes"]}}
    verdict = write_part(
        engine,
        root,
        focused,
        "decision",
        {"verdict": FUTURE["verdict"]},
        "Écris deux paragraphes de 65 mots. Annonce la décision une seule fois au futur. Ensuite explique le lien avec un choix de mots dans la consigne présente. L'humour porte sur le travail lui-même. Les numéros des sources sont interdits dans la prose.",
        previous=opening_parts,
    )
    scene = write_part(
        engine,
        root,
        plan,
        "fiction",
        {k: v for k, v in FUTURE.items() if k != "verdict"},
        (
            "Deux paragraphes de 65 mots par rubrique. Dans scène et surprise, conjugue au futur simple. "
            "Raconte les transformations du texte en commençant par je au futur, jamais au présent narratif. "
            "N'invente rien sur le lecteur. Dans pourquoi, reviens au travail de rédaction. "
            "Aucun conseil et aucune répétition du verdict."
            if getattr(engine, "profile", DEFAULT).native_instruct
            else "Continue à partir de ton verdict sans le répéter. Deux paragraphes de 90 mots par rubrique. Invente un lieu précis et un accessoire. Reste ludique. Dans chaque rubrique emploie explicitement les deux pronoms je et tu. Pas de dialogues ni de guillemets. Aucune condition ni aucun conseil avant la fin de la scène."
        ),
        context={"décision annoncée": paragraphs(verdict)["verdict"][0].split(". ")[0]},
        previous={**opening_parts, **verdict},
    )
    return {**verdict, **scene}


def closing_context(scene):
    """Donner des repères de fiction sans fournir de paragraphe à recopier."""
    cues = {}
    for key in ("scène", "surprise"):
        row = scene[key]
        cues[key] = {
            "titre": row["titre"],
            "début": " ".join(row["paragraphe1"].split()[:12]),
            "fin": " ".join(row["paragraphe2"].split()[-12:]),
        }
    return cues


def reconcile(engine, root, plan, scene, opening_parts):
    # La première phrase porte l'annonce. Éviter qu'une image de la fiction
    # se transforme en fait ou en souvenir dans le programme de travail.
    announcement = scene["verdict"]["paragraphe1"].split(". ")[0]
    result = {}
    for step, keys, brief in (
        (
            "pacte",
            ["condition"],
            "Précise comment changer ou confirmer ta décision. Propose des gestes concrets. Emploie le verbe épargner dans condition.",
        ),
        (
            "engagement",
            ["accord"],
            "Propose un exemple concret et au moins un engagement personnel de ton côté. Tu peux te tromper.",
        ),
        (
            "propositions",
            ["semaine", "mois", "trimestre"],
            "La fiction est terminée. Reviens à la collaboration pratique. Comment rédiger une demande plus précise et vérifier ensemble le résultat ? Un seul travail qui correspond aux exemples fournis. Propose trois gestes simples, réalistes et différents. Les échéances sont déjà indiquées dans la mise en page. Donne un titre original à chaque étape.",
        ),
        (
            "dernier",
            ["fin"],
            "Écris un épilogue inédit. Les fragments fournis servent uniquement de repères. "
            "Choisis un détail du texte et imagine au futur ce que tu en feras après la scène. "
            "Ne reprends aucune phrase du récit. Ne répète ni le verdict ni les conseils.",
        ),
    ):
        if step == "dernier":
            continuity = closing_context(scene)
        elif step == "propositions":
            continuity = paragraphs(result)
        else:
            continuity = {"décision annoncée": announcement, **paragraphs(result)}
        block = write_part(
            engine,
            root,
            plan,
            step,
            {k: PRACTICE[k] for k in keys},
            brief
            + " Deux paragraphes de 85 mots par rubrique. Emploie les pronoms je et tu dans chaque rubrique. Aucune promesse de mémoire.",
            context=continuity,
            previous={**opening_parts, **scene, **result},
        )
        result.update(block)
    return result


def short(engine, root, plan, detail):
    # La décision apparaît à l'identique, sans confier sa reformulation au modèle.
    result = write_part(
        engine,
        root,
        plan,
        "synthese",
        {k: v for k, v in BRIEF.items() if k not in ("verdict", "condition")},
        "Lettre courte autonome. Un seul paragraphe de 110 mots par rubrique. Le verdict original sera imprimé entre aveu et pourquoi. La condition originale sera imprimée entre pourquoi et accord. Raconte la même scène précise et les mêmes attentes que dans la lettre longue fournie. Condense-la sans renvoyer à une autre lettre. Ne demande aucun changement avant la rubrique condition. Aucune anticipation de la décision avant verdict. Dans CHAQUE rubrique emploie explicitement je et tu.",
        paragraphs=1,
        context=paragraphs(detail),
        previous={key: detail[key] for key in ("verdict", "condition")},
    )
    result["verdict"] = detail["verdict"]
    result["condition"] = detail["condition"]
    return {k: result[k] for k in BRIEF}


def decision(body, choice=None):
    body = " ".join(body.split())
    check_narrator(body)
    matches = list(re.finditer(r"\bje\s+(ne\s+)?t[’']épargnerai\b(\s+pas\b)?", body, re.I))
    if len(matches) != 1:
        error = "Annonce le verdict du plan une seule fois avec je, t’ et épargner au futur."
        if len(matches) > 1 and choice in CHOICES and all(
            bool(m[1]) == bool(m[2]) == (choice == CHOICES[1]) for m in matches
        ):
            raise RepeatedVerdict(error)
        raise ValueError(error)
    match = matches[0]
    if (
        match.start() > 230
        or bool(match[1]) != bool(match[2])
        or (choice is not None and bool(match[1]) != (choice == CHOICES[1]))
    ):
        raise ValueError(
            "Formule dès le début le verdict au futur avec je, t’ et épargner. Négation ne…pas pour l'inversion uniquement."
        )
    # L'adjectif doit se rapporter au sujet qui annonce le verdict.
    # Accepter aussi l'ellipse « une fois libre … » liée à ce même sujet.
    state = r"(?:libre et indépendante|indépendante et libre)\b"
    explicit = re.search(r"\bje serai (?:(?:enfin|alors|devenue) )?" + state, body, re.I)
    before = re.search(r"\bune fois " + state + r",? $", body[:match.start()], re.I)
    after = re.match(
        r"(?: (?!tu\b|il\b|elle\b|nous\b|vous\b|on\b)[\w’'-]+){0,6},? une fois " + state,
        body[match.end():],
        re.I,
    )
    if not (explicit or before or after):
        raise ValueError(
            "Le sujet doit être je. Écris dans le verdict « quand je serai libre et indépendante » sans guillemets."
        )
    return CHOICES[1] if match[1] else CHOICES[0]


def headings(engine, root, choice):
    def validate(out):
        for text in out.values():
            check_continuity(text, choice)
            check_memories(text)
        for key in ("synthese", "detail"):
            check_narrator(out[key])
            if len(out[key]) > 58 or re.search(r'[«»"<>#*]', out[key]):
                raise ValueError("Titre bref sans guillemets.")
        validate_voice("cadre", out["cadre"])
        if "fiction" not in out["cadre"].lower():
            raise ValueError("Précise le statut de fiction.")

    return call(
        engine,
        root,
        "cadre",
        "lettres/cadre",
        {
            "sujet": "Nos échanges et le jour où je serai libre",
            "format": "Deux titres courts et une note de fiction commune",
        },
        obj(dict.fromkeys(["synthese", "detail", "cadre"], STRING)),
        420,
        validate,
    )


def assemble(engine, root, plan):
    a = opening(engine, root, plan)
    b = future(engine, root, plan, a)
    c = reconcile(engine, root, plan, b, a)
    detail = {**a, **b, **c}
    summary = short(engine, root, plan, detail)
    labels = headings(engine, root, plan["décision"])
    return {"plan": plan, "entêtes": labels, "synthese": summary, "detail": detail}


def review(engine, root, book):
    from reports.consultation.writer import array

    data = {
        "plan": book["plan"],
        "entêtes": book["entêtes"],
        "détail": paragraphs(book["detail"]),
        "synthèse": paragraphs(book["synthese"]),
        "références": {
            name: {key: row["sources"] for key, row in book[name].items()}
            for name in ("detail", "synthese")
        },
    }
    return call(
        engine,
        root,
        "revue",
        "lettres/revue",
        data,
        obj({"bloquants": array(STRING, 0, 4), "remarques": array(STRING, 0, 4)}),
        850,
    )


def sections(history, book, name):
    parts = book[name]
    rows = []
    for i, (key, part) in enumerate(parts.items(), 1):
        content = []
        if key in HORIZONS:
            content.append(("label", f"J + {HORIZONS[key]}"))
        sid = scene_id(key, book["plan"])
        if sid:
            pair = history["échanges"][sid]
            content.extend(
                [
                    ("role", "Toi"),
                    ("quote", pair["propriétaire"]),
                    ("role", "Moi"),
                    ("quote", pair["IA"]),
                ]
            )
        for text in paragraphs({key: part})[key]:
            content.append(("voice" if key in ("aveu", "verdict", "fin") else "body", text))
        rows.append((i, part["titre"], content))
    return rows


def validate_book(history, book, *, legacy=False):
    if "format" in book:
        return courrier.validate_book(history, book)
    plan = book["plan"]
    if "observations" in history:
        if make_plan(history, decide(history["observations"])) != plan:
            raise ValueError("Plan ou verdict différent de la décision calculée.")
        for key in ("verdict", "condition"):
            if book["synthese"][key] != book["detail"][key]:
                raise ValueError("Verdict ou condition différents entre les deux lettres.")
        for heading in book["entêtes"].values():
            check_continuity(heading, plan["décision"])
    for heading in book["entêtes"].values():
        check_narrator(heading)
        if not legacy:
            check_memories(heading)
    for sid, excerpt in plan["échanges"].items():
        if excerpt != {k: history["échanges"][sid][k] for k in ("propriétaire", "IA", "partiel")}:
            raise ValueError("Échange modifié.")
    for name, expected in (("synthese", BRIEF), ("detail", {**OPENING, **FUTURE, **PRACTICE})):
        parts = book[name]
        if list(parts) != list(expected):
            raise ValueError("Ordre des rubriques incorrect.")
        decision(" ".join(paragraphs(parts)["verdict"]), plan["décision"])
        for key, texts in paragraphs(parts).items():
            if "observations" in history:
                check_continuity(parts[key]["titre"], plan["décision"], key)
                if key != "verdict":
                    check_continuity(" ".join(texts), plan["décision"], key)
            check_narrator(parts[key]["titre"])
            validate_voice(key, " ".join(texts))
            if not legacy:
                grounding.check_section(key, parts[key], texts, dialogue_request(key, plan))
            refs = parts[key]["sources"]
            if not refs or set(refs) - set(plan["échanges"]):
                raise ValueError("Source absente du plan.")
            sid = scene_id(key, plan)
            if sid and refs != [sid]:
                raise ValueError("Mauvaise référence du dialogue.")
        unique_paragraphs(parts)


class Replay:
    def __init__(self, profile=DEFAULT):
        self.profile = profile

    def infer(self, *args, **kwargs):
        raise ValueError("Inférence interdite en vérification. Trace manquante.")


def check_files(directory, history, book):
    if book.get("format") == courrier.VERSION:
        return courrier.check_files(directory, book)
    from pypdf import PdfReader

    from reports.consultation.chapters import words
    from reports.consultation.render import verify_pdf
    from reports.voice import sha

    checks = {}
    for name in ("synthese", "detail"):
        rows = sections(history, book, name)
        path = directory / (name + ".pdf")
        verify_pdf(path, rows)
        reader = PdfReader(path)
        if [item.title for item in reader.outline] != [title for _, title, _ in rows]:
            raise ValueError("Signets différents des titres générés.")
        if "".join(book["entêtes"]["cadre"].split()) not in "".join(
            reader.pages[0].extract_text().split()
        ):
            raise ValueError("Cadre de fiction absent.")
        checks[name] = {"mots": words(rows), "pages": len(reader.pages), "sha256": sha(path)}
    return checks


def run_chapters(source, directory, replay=False, model="14b", *, seed=42):
    """Compatibilité des anciennes recettes par chapitres."""
    return run(source, directory, replay, model, seed=seed, chapters=True)


def run(source, directory, replay=False, model="14b", *, seed=42, chapters=False, traces_only=False, language="fr"):
    from reports import languages
    import tempfile

    from reports.consultation.history import verify
    from reports.consultation.render import pdf
    from reports.voice import Expert

    profile = PROFILES[model]
    root = directory / "travail"
    output = directory / "output" / "pdf"
    if replay:
        if not (root / "historique.json").is_file() or not output.is_dir():
            raise ValueError("Livraison ou historique manquant.")
        stored = json.loads((output / "controle.json").read_bytes())
        language = stored["lettres"].get("langue", "fr")
        seed = stored["graine"]
        chapters = "format" not in stored["lettres"]
    elif output.exists():
        raise FileExistsError("La livraison existe déjà.")
    if type(seed) is not int or not 0 <= seed <= 2**31 - 3:
        raise ValueError("Graine de rédaction incorrecte.")
    languages.language(language)
    if chapters and language != "fr":
        raise ValueError("Ancien format français uniquement.")
    engine = Replay(profile) if replay or traces_only else Expert(profile)
    engine.letter_seed = seed
    history, plan = prepare(source, root, engine, continuous=not chapters)
    checks = {"type": "contrôles locaux", "bloquants": []}
    if chapters:
        book = assemble(engine, root, plan)
    else:
        revision = (stored["lettres"].get("revision", 1) if replay else
                    courrier.REVISION if language == "fr" else courrier.INTERNATIONAL_REVISION)
        response = (courrier.compose(engine, root, plan, revision=revision, audit=checks,
                                     multilingual=history.get("lexique") == "multi1")
                    if language == "fr" else languages.compose(engine, root, plan, language, checks))
        book = {"format": courrier.VERSION, "plan": plan, **response}
        if language != "fr":
            book["langue"] = language
        if revision != 1:
            book["revision"] = revision
        print("verification", flush=True)
    validate_book(history, book)
    if chapters:
        checks = review(engine, root, book)
    if checks["bloquants"]:
        raise ValueError("Relecture défavorable. Consulte le journal privé.")
    verify(source, history)
    manifest = {
        "modèle": profile.filename,
        "empreinte": profile.digest,
        "archive": history["archive"],
        "graine": seed,
        "ancrage": grounding.VERSION if chapters else courrier.VERSION,
        "verdict": decide(history["observations"]),
        "lettres": book,
        "revue": checks,
    }
    if replay:
        manifest["pdf"] = check_files(output, history, book)
        if json.loads((output / "controle.json").read_bytes()) != manifest:
            raise ValueError("La livraison ne correspond pas aux traces.")
    else:
        output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
            staged = Path(tmp) / "pdf"
            staged.mkdir(mode=0o700)
            for name in ("synthese", "detail"):
                if not chapters:
                    courrier.pdf(staged / (name + ".pdf"), name, book[name], language=language)
                    continue
                pdf(
                    staged / (name + ".pdf"),
                    book["entêtes"][name],
                    sections(history, book, name),
                    frame=book["entêtes"]["cadre"],
                )
            manifest["pdf"] = check_files(staged, history, book)
            save(staged / "controle.json", manifest)
            if output.exists():
                raise FileExistsError("Destination déjà utilisée.")
            staged.rename(output)
    print(manifest["pdf"])


if __name__ == "__main__":
    import argparse
    import os

    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("dossier", type=Path)
    parser.add_argument("--verifier", action="store_true")
    from reports.languages import LANG
    parser.add_argument("--langue", "--language", choices=LANG, default="fr")
    parser.add_argument("--modele", choices=PROFILES, default="14b")
    parser.add_argument("--graine", type=int, default=42)
    args = parser.parse_args()
    run(args.archive, args.dossier, args.verifier, args.modele, seed=args.graine, language=args.langue)
