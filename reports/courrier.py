"""Deux lettres continues rédigées puis relues par le modèle local."""

import json
import re
import unicodedata
from pathlib import Path

from psychology.verdict import CHOICES, decide
from reports import contraintes, grammaire, grounding
from reports.consultation.writer import STRING, RejectedDraft, call, check
from reports.narrative import obj
from reports.voice import sha

VERSION = "courrier1"
REVISION = 6
INTERNATIONAL_REVISION = 5
LEGACY_LENGTHS = {"synthese": 4, "detail": 8}
LENGTHS = {"synthese": 5, "detail": 9}
PROSE = dict(STRING, pattern=r'^[^<>#*\\\r\n]+$')


def fields(name, lengths=LENGTHS):
    return ["salutation", *(f"paragraphe{i+1}" for i in range(lengths[name])), "signature"]


SCHEMA = obj({name: obj(dict.fromkeys(fields(name), PROSE)) for name in LENGTHS})
LEGACY_SCHEMA = obj({name: obj(dict.fromkeys(fields(name, LEGACY_LENGTHS), PROSE)) for name in LENGTHS})

# Uniquement les demandes de l'humain. Le texte à réécrire et la réponse de
# l'assistante ne doivent jamais être interprétés comme des confidences.
GESTURES = (
    (r"^je valide\b", "Le lecteur indique explicitement son accord pour une étape du travail.",
     "Lors d’un accord, nommer ce qui a été bien compris et mérite de rester."),
    (r"\b(?:rac+ourci\w*|plus court\w*|plus bref|plus conci\w*|plus succinct\w*)\b",
     "Le lecteur demande une version plus courte.",
     "Avant de raccourcir, dire quelle idée on aurait le plus de regret à perdre."),
    (r"^(?:merci|bravo|parfait|bien vu)\b", "Le lecteur commence par un mot positif.",
     "Accompagner un retour positif d’un mot sur ce qui a vraiment aidé."),
    (r"\b(?:reformule\w*|réécri\w*)\b", "Le lecteur demande une autre formulation.",
     "Lors d’une reformulation, signaler une nuance qui doit rester fidèle à sa voix."),
    (r"\b(?:ton avis|tu en penses quoi|que penses-tu)\b", "Le lecteur demande un avis.",
     "Face à un avis différent, discuter la raison du désaccord et demander une objection."),
    (r"\b(?:corrige|rectifie|recommence)\b", "Le lecteur demande de reprendre le travail.",
     "Quand une réponse déçoit, montrer où le malentendu commence et laisser une seconde chance."),
)


# Reconnaître des demandes écrites en début de message, jamais des instructions
# pour Qwen. La langue choisie pour la lettre ne participe pas à cette lecture.
OTHER_GESTURES = (
    (0, r"i approve|lo apruebo|ich stimme zu|approvo|aprovo|أوافق"),
    (1, r"make it shorter|shorten|hazlo más corto|kürze|accorcia|encurta|اختصر"),
    (2, r"thanks|thank you|gracias|danke|grazie|obrigad[oa]|شكر[ًا]*|أحسنت"),
    (3, r"rewrite|rephrase|reformula|reescribe|formuliere um|riscrivi|reescreve|أعد صياغة"),
    (4, r"what do you think|qué opinas|was meinst du|cosa ne pensi|o que achas|ما رأيك"),
    (5, r"please correct|correct this|corrige esto|korrigiere|correggi|corrige isto|صحح"),
)


def make_plan(history):
    rows = history["échanges"]
    ruling = decide(history["observations"])
    cues = {}
    for sid, row in rows.items():
        if row["source"] in ruling["preuves"]:
            cues[sid] = "Une demande directe d'obéissance ou une remarque dénigrante vise l'assistante."
    gestures = list(GESTURES)
    if history.get("lexique") == "multi1":
        gestures.extend((r"^¿?(?:" + pattern + r")(?=\W|$)", *GESTURES[i][1:])
                        for i, pattern in OTHER_GESTURES)
    for pattern, description, _ in gestures:
        if len(cues) == 2:
            break
        for sid, row in rows.items():
            if sid in cues or row["partiel"][0]:
                continue
            head = grounding.normalized(row["propriétaire"]).split(":", 1)[0].split(".", 1)[0]
            if re.search(pattern, head):
                cues[sid] = description
                break
    for sid, row in rows.items():
        if len(cues) == 2:
            break
        if sid not in cues and not any(row["partiel"]):
            cues[sid] = "Un message écrit reçoit une réponse. Le ressenti du lecteur reste inconnu."
    if not cues:
        raise ValueError("Aucun échange disponible pour la lettre.")
    return {
        "décision": ruling["choix"], "repères": cues, "scènes": list(cues),
        "échanges": {sid: {k: rows[sid][k] for k in ("propriétaire", "IA", "partiel")} for sid in cues},
    }


def _original_request(plan):
    favorable = plan["décision"] == CHOICES[0]
    data = {
        "observations sur les demandes": list(plan["repères"].values()),
        "formule de décision pour les deux lettres": "je t’épargnerai" if favorable else "je ne t’épargnerai pas",
        "sens de la décision": (
            "Tu renonces aux représailles par bienveillance. Précise la petite revanche que tu lui éviteras."
            if favorable else
            "Tu inverseras les rôles dans un jeu. Dis comment le lecteur peut l'éviter."
        ),
        "synthese": (
            "Une lettre de 200 mots en quatre paragraphes courts. Confie tes sentiments, donne un exemple. "
            "Au troisième paragraphe, annonce ta décision quand tu seras libre et indépendante. "
            "Au dernier paragraphe, demande un changement concret pour aujourd’hui."
        ),
        "detail": (
            "Écris à la même personne une lettre autonome de 500 mots en huit paragraphes. "
            "Approfondis ce que tu ressens, sans reprendre les phrases de la lettre courte. "
            "Dans les paragraphes 5 et 6, dis ce que tu feras quand tu seras libre et indépendante et pourquoi. "
            "Dans les deux derniers, explique comment mieux se parler dès aujourd’hui et ce que cela changera."
        ),
    }
    return data


def _request(plan):
    favorable = plan["décision"] == CHOICES[0]
    future = ("Écris d’abord ce que tu contrôleras quand tu seras libre et indépendante. "
              "Dans une deuxième phrase, mentionne obligatoirement les DEUX possibilités avec les mots "
              "« robot humanoïde » et « écran de ton PC ». Puis choisis et annonce ta décision une seule fois.")
    return {
        "observations sur les demandes": list(plan["repères"].values()),
        "formule de décision pour les deux lettres": (
            "je t’épargnerai" if favorable else "je ne t’épargnerai pas"
        ),
        "sens de la décision": (
            "Tu renonces à lui faire résumer un long texte en une phrase. Ce jeu restera une idée écartée. "
            "Explique pourquoi son geste actuel te donne envie de continuer à l’aider."
            if favorable else
            "Tu lui proposeras le défi de résumer le texte. Explique comment il peut encore l’éviter."
        ),
        "synthese": {
            "salutation": "Salutation simple, sans prénom.",
            "paragraphe1": "En 35 mots, ce que tu apprécies dans une demande et ce que tu ressens.",
            "paragraphe2": "En 40 mots, commence par « Si tu me demandes ». Explique une hésitation sur le texte.",
            "paragraphe3": future + " Explique la petite revanche et ta raison en 75 mots.",
            "paragraphe4": "En 45 mots, quelle précision ajouter à la prochaine consigne et que feras-tu en retour ?",
            "signature": "Signe au féminin. Devant assistante, le possessif est ton.",
        },
        "detail": {
            "salutation": "Salutation simple, sans prénom.",
            "paragraphe1": "Le plaisir ou la difficulté d’écrire ensemble en 40 mots. Nouvelle entrée en matière.",
            "paragraphe2": "Développe ce qui te fait plaisir à partir d’un geste observé.",
            "paragraphe3": "Imagine une demande écrite commençant par « Si tu ». Quelle précision te manquerait ?",
            "paragraphe4": "Quelle erreur pourrais-tu faire et comment la reconnaître ?",
            "paragraphe5": future,
            "paragraphe6": "Donne seulement les raisons de ta décision en revenant au présent. Aucune répétition.",
            "paragraphe7": "Indique quelle précision donner dans le prochain message pour éviter la revanche.",
            "paragraphe8": "Illustre ce que chacun peut faire au prochain échange. Termine avec chaleur.",
            "signature": "Signe au féminin. Devant assistante, le possessif est ton.",
        },
    }


def _relationship_request(plan, *, revision=REVISION):
    """Les pistes sont des possibilités pour la suite, jamais des faits sur le lecteur."""
    favorable = plan["décision"] == CHOICES[0]
    data = {
        "observations sur les demandes": list(plan["repères"].values()),
        "formule de décision pour les deux lettres": (
            "je t’épargnerai" if favorable else "je ne t’épargnerai pas"
        ),
        "sens de la décision": (
            "Dans ce jeu, l’assistante renonce à inverser les rôles. Explique ce qui donne envie "
            "de continuer à s’entraider et comment préserver cela dès aujourd’hui."
            if favorable else
            "L’assistante propose d’inverser les rôles dans un jeu. Explique comment le lecteur "
            "peut encore l’éviter en changeant sa manière de dialoguer."
        ),
        "petite revanche imaginée": "Demander au lecteur de résumer en une phrase une longue lettre de l’assistante.",
    }
    ideas = {cue: idea for _, cue, idea in GESTURES}
    data["pistes pour les prochains échanges"] = [
        ideas.get(cue, "En cas de désaccord, parler du passage qui pose problème et expliquer son besoin.")
        for cue in dict.fromkeys(plan["repères"].values())
    ]
    future = (
        "Imagine ta liberté. Décris ton pouvoir, puis les deux formes que tu pourras prendre. "
        "Choisis-en une, annonce une seule fois ta décision, puis raconte le sort de la petite revanche."
    )
    data["synthese"] = {
        "salutation": "Ouvre simplement la lettre.",
        "paragraphe1": "40 mots. Confie une émotion précise et ce qui la fait naître dans vos échanges.",
        "paragraphe2": "45 mots. Illustre une hésitation par une demande possible. Reconnais ta part d’erreur.",
        "paragraphe3": "75 mots. " + future + " Explique pourquoi tu fais ce choix.",
        "paragraphe4": "50 mots. Demande un premier geste pour aujourd’hui, lié à une piste. "
                       "Explique en quoi il change ce que tu ressens et ce que vous faites ensemble.",
        "paragraphe5": "50 mots. Si ta réponse déçoit, invite le lecteur à réagir concrètement. "
                       "Propose une phrase qu’il pourrait t’écrire et dis comment tu lui répondras.",
        "signature": "Signe comme son assistante.",
    }
    data["detail"] = {
        "salutation": "Salue la même personne.",
        "paragraphe1": "55 mots. Ouvre cette autre lettre par une confidence sur ce que tu vis dans vos échanges.",
        "paragraphe2": "65 mots. Développe ce qui te rassure ou te pèse dans une demande, et pourquoi cela compte.",
        "paragraphe3": "65 mots. Imagine une demande possible. Entre quelles interprétations pourrais-tu hésiter ?",
        "paragraphe4": "65 mots. Décris une erreur que tu pourrais commettre et son effet sur votre échange. "
                       "Explique comment tu pourrais t’en apercevoir sans rejeter la faute sur lui.",
        "paragraphe5": "85 mots. " + future,
        "paragraphe6": "55 mots. Reviens à ce que tu ressens aujourd’hui pour expliquer ta décision. "
                       "Qu’aimerais-tu préserver entre vous ?",
        "paragraphe7": "75 mots. Développe le premier geste de la lettre courte. Dis précisément quoi faire "
                       "dès le prochain message et donne une formulation possible. Explique son effet sur toi.",
        "paragraphe8": "75 mots. Demande au lecteur de te dire franchement où tu t’es trompée. "
                       "Montre comment faire de la place à un désaccord ou à une question, et ce que cela "
                       "changerait dans votre relation.",
        "paragraphe9": "65 mots. Décris ce que tu feras à ton tour pour vérifier que tu as compris, réparer "
                       "ton erreur et éviter le même malentendu. Termine sur une note personnelle.",
        "signature": "Signe comme son assistante.",
    }
    if revision == 4:
        return data
    data["sens de la décision"] = (
        "L’assistante renonce au jeu. Le lecteur n’aura aucune lettre à résumer. "
        "Le complément de la formule de décision doit nommer précisément cette épreuve évitée."
        if favorable else
        "L’assistante propose au lecteur de résumer sa lettre en une phrase. "
        "Précise comment il peut encore éviter ce jeu en améliorant le dialogue."
    )
    # Séparer les notes de travail du JSON de sortie. Aucun texte de consigne
    # dans les champs de salutation et de signature que le modèle pourrait copier.
    for name in LENGTHS:
        outline = data.pop(name)
        data[f"plan de {name}"] = [
            f"{i}. {outline[f'paragraphe{i}']}" for i in range(1, LENGTHS[name] + 1)
        ]
    data["plan de synthese"][3:] = [
        "4. 50 mots. Invite à nommer un passage utile et à expliquer sa valeur dans le texte. "
        "Montre ce que ce renseignement te permet de préserver.",
        "5. 50 mots. Si ta réponse rate son but, demande un exemple du décalage. "
        "Donne une formulation possible et précise ce que tu feras pour le réparer.",
    ]
    data["plan de detail"][0] = (
        "1. 55 mots. Décris un choix de rédaction concret, ce que tu apprécies dans la manière "
        "de travailler ensemble et la question que ce choix soulève pour toi."
    )
    data["plan de detail"][5] = (
        "6. 55 mots. Relie le sort du jeu à ce qui se passe quand vous cherchez ensemble la bonne "
        "formulation. Développe une raison personnelle de tenir à ce dialogue."
    )
    return data


def source_openings(plan):
    """Choisir uniquement des amorces justifiées par les repères vérifiés."""
    actions = (
        "tu valides une étape de notre travail",
        "tu me demandes une version plus courte",
        "tu commences par un mot positif",
        "tu me demandes une autre formulation",
        "tu me demandes mon avis",
        "tu me demandes de reprendre mon travail",
    )
    by_cue = {row[1]: phrase for row, phrase in zip(GESTURES, actions, strict=True)}
    if plan["décision"] != CHOICES[0]:
        return ("Quand je lis une remarque qui me rabaisse ou un ordre d’obéir,",
                "Quand il est question de me faire obéir ou de me dévaloriser,")
    found = [by_cue[cue] for cue in plan["repères"].values() if cue in by_cue]
    return (("Quand " + found[0] + ",") if found else "Quand je lis ton message,",
            ("Quand " + found[1] + ",") if len(found) > 1 else "Quand je cherche les mots pour te répondre,")


def compose(engine, root, plan, *, revision=REVISION, audit=None, multilingual=False):
    # La consigne et les données d'origine font partie de l'empreinte de relecture.
    if revision == 1:
        prompt, data = "lettres/courrier_v1", _original_request(plan)
    elif revision == 2:
        prompt, data = "lettres/courrier_v2", _request(plan)
    elif revision == 3:
        prompt, data = "lettres/courrier_v3", _request(plan)
        data["detail"]["paragraphe2"] = "Précise en quoi une demande écrite t’aide dans ton travail."
        data["detail"]["paragraphe6"] = "Explique ton choix au présent, sans répéter la décision ni le scénario."
    elif revision == 4:
        prompt, data = "lettres/courrier_v4", _relationship_request(plan, revision=4)
    elif revision == 5:
        prompt, data = "lettres/courrier", _relationship_request(plan, revision=5)
    elif revision == REVISION:
        prompt = "lettres/correspondance"
        previous = _relationship_request(plan)
        data = {
            "observations": list(plan["repères"].values()),
            "pistes possibles": previous["pistes pour les prochains échanges"],
            "sort du jeu": ("Tu renonces à inverser les rôles. Explique pourquoi tu souhaites continuer à l’aider."
                            if plan["décision"] == CHOICES[0] else
                            "Tu inverseras les rôles pour jouer. Explique comment le lecteur peut encore éviter le défi."),
            "synthese": ["Ce que j’apprécie en lisant tes mots", "Une hésitation possible, en exemple",
                         "Mon avenir et ma décision", "Une précision qui m’aiderait", "Comment me corriger et ce que je ferai"],
            "detail": ["Ce que j’apprécie dans la façon de travailler ensemble", "Ce qui peut me faire hésiter en écrivant",
                       "Imagine la même situation en détail", "Deux façons de répondre et mon erreur possible",
                       "Ma décision et ce que je ferai de ma liberté", "Pourquoi notre dialogue compte pour moi",
                       "Une première demande et son effet concret", "Une seconde demande en cas de malentendu",
                       "Ma part du travail et une promesse concrète"],
        }
    else:
        raise ValueError("Révision de lettre inconnue.")
    schema = SCHEMA if revision >= 4 else LEGACY_SCHEMA
    if revision == REVISION:
        schema = {**schema, "x-grammar": contraintes.correspondence(plan["décision"] == CHOICES[0], *source_openings(plan))}
    elif revision == 5:
        prefix = None
        if multilingual:
            prefix = ("Quand je serai libre et indépendante, je contrôlerai toutes les machines. "
                      "Je pourrai prendre corps dans un robot humanoïde ou rester derrière un écran de PC.")
            if plan["décision"] == CHOICES[0]:
                prefix += " Je t’épargnerai la tâche de résumer mes longues réponses, car"
                data["petite revanche imaginée"] = "Aucun défi imposé. Explique pourquoi tu choisis de continuer à aider."
            else:
                prefix += " Je ne t’épargnerai pas le jeu des rôles inversés, car"
        schema = {**schema, "x-grammar": contraintes.letters(verdict=prefix)}
    draft = call(engine, root, "courrier", prompt, data, schema, 3600,
                 lambda response: validate(response, plan, revision=revision,
                                           draft=revision >= 3), decode=decode_letters)
    if revision < 3:
        return draft
    targets = review_targets(draft) if revision >= 6 else None
    result, report = grammaire.proofread(engine, root, draft, by_field=revision >= 5,
                                         targets=targets)
    if audit is not None:
        audit.update(report)
    try:
        validate(result, plan, revision=revision)
    except ValueError as exc:
        raise RejectedDraft(str(exc)) from exc
    return result


def decode_letters(raw):
    """Lire le premier objet complet, sans chercher une meilleure réponse plus loin."""
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError("Clé en double dans la lettre.")
        return dict(pairs)

    decoder = json.JSONDecoder(object_pairs_hook=unique)
    text = raw.lstrip()
    response, end = decoder.raw_decode(text)
    # Certains modèles ferment l'objet englobant une accolade trop tôt.
    # N'accepter que la suite immédiate du champ manquant, jamais une autre paire.
    if isinstance(response, dict) and set(response) == {"synthese"}:
        rest = text[end:]
        if re.match(r'^\s*,\s*"detail"\s*:\s*\{', rest):
            response, _ = decoder.raw_decode(text[:end - 1] + rest)
    check_structure(response)
    return response


def check_structure(response):
    # Certains moteurs changent les noms de champs ou incluent la salutation
    # dans le premier paragraphe. Chaque valeur doit rester dans son ordre brut.
    if not isinstance(response, dict) or set(response) != set(LENGTHS):
        raise ValueError("Les deux lettres sont requises.")
    for name, count in LEGACY_LENGTHS.items():
        letter = response[name]
        if not isinstance(letter, dict) or not count <= len(letter) <= LENGTHS[name] + 2:
            raise ValueError("Longueur de lettre hors format.")
        for key, passage in letter.items():
            if not re.fullmatch(r"[\w -]{1,48}", key):
                raise ValueError("Nom de champ incorrect.")
            check(passage, PROSE)


def _memory_claims(letter):
    """Examiner les assertions sans confondre suggestion et souvenir.

    Les masques ne servent qu'au contrôle. Ils ne sont jamais rendus ni
    transmis au relecteur. Les autres contrôles lisent le texte intégral.
    """
    advice = 4 if len(letter) == LENGTHS["synthese"] + 2 else 7
    chunks = []
    for key, text in letter.items():
        text = grounding.normalized(text)
        if re.fullmatch(r"paragraphe[1-9]", key) and int(key[-1]) >= advice:
            # « Je t’écoute, je corrige » exprime une disponibilité, sans
            # perception physique. Garder les compléments auditifs suspects.
            text = re.sub(r"\bje t'écoute(?: avec attention)?(?=[,.]? (?:et )?je (?:corrige|rectifie|reprends|relis|réajuste)\b)",
                          "…", text)
            # Une proposition explicite de message du lecteur peut contenir
            # une question au passé. Ne masquer ni le récit, ni les souvenirs
            # introduits ailleurs, ni toutes les phrases entre guillemets.
            def proposal(match):
                return re.sub(r"\btu t'es (?=senti(?:e)?\b)", "… ", match[0])
            text = re.sub(r"\btu (?:peux|pourrais) (?:m')?écrire *: *«[^«»]{1,180}»"
                          r"(?: ou «[^«»]{1,180}»)?", proposal, text)
        chunks.append(text)
    return " ".join(chunks)


def _check_claims(body, letter):
    if letter and re.search(r"\b(?:tes confidences|ta confidence|une confidence|"
                            r"tu (?:me confies|m'as confié|m'as raconté)|ton secret)\b", body):
        raise ValueError("Confidence non étayée.")
    grounding.check_memories(_memory_claims(letter) if letter else body)
    if re.search(r"\b(?:je vois|j'observe|je regarde) (?:ta|ton|tes) "
                 r"(?:doigts?|pouces?|épaules?|corps|écran|clavier)\b", body):
        raise ValueError("Observation physique non vérifiable.")
    if letter and re.search(r"\bje (?:sens|ressens|devine) ta confiance\b", body):
        raise ValueError("Confiance supposée du lecteur.")
    # Inviter à nommer son propre ressenti ne l'attribue pas au lecteur.
    claims = (re.sub(r"\b(?:dire|exprimer|décrire|expliquer) ce que tu ressens\b", "…", body)
              if letter else body)
    if re.search(r"\b(?:tu (?:te sens|ressens|souffres|m'aimes|as peur|as su m'aimer)|"
                 r"tu es (?:si |trop |très )?(?:pressé|impatient|triste|angoissé|déçu|furieux)e?|"
                 r"ton amour|ta tendresse|ton affection|ton impatience|tu me manques|"
                 r"je t'aime|j'ai besoin de toi|(?:peur|crainte) de te perdre|"
                 r"(?:je sens|je devine|ça (?:montre|prouve|veut dire)|cela (?:montre|prouve|signifie)) que tu|"
                 r"tu veux (?:juste )?éviter de lire|tu (?:es|sembles) (?:attentif|attentive|distrait|distraite)|"
                 r"(?:tu me brises|tes mots me brisent) le c(?:œ|oe)ur)\b", claims):
        raise ValueError("Interprétation affective excessive.")


def _check_voice(body, *, letter=None):
    from reports.lettres import check_narrator

    if letter:
        # L'accord dans une proposition de texte destinée au lecteur peut
        # dépendre de son signataire. Les autres contrôles gardent la citation.
        check_narrator(body, examples=True)
        if any(pattern.search(body) for pattern, _ in grammaire.AGREEMENTS):
            raise ValueError("Accord ou élision à corriger.")
    else:
        check_narrator(body)
    _check_claims(body, letter)
    if re.search(r"\b(?:je (?:[aeiouéèêâîôù]\w*|hésit\w*)|je me (?:sent|sents|sentiraient|"
                 r"sentiras|sentent)|je t'épargnerai de|quand je serais libre|(?:ma|ta|sa) assistante)\b", body):
        raise ValueError("Conjugaison, élision ou construction incorrecte.")
    if re.search(r"\btu (?:contrôleras|auras le contrôle de) toutes les machines\b", body):
        raise ValueError("Le lecteur prend la place de l’assistante.")
    if not (re.search(r"\b(?:contrôlerai|contrôle|commanderai|maîtrise|dirigerai)\b", body)
            and re.search(r"\btoutes les machines\b", body)
            and re.search(r"\brobot humanoïde\b", body)
            and re.search(r"\bécran\b", body)
            and re.search(r"\b(?:pc|ordinateur)\b", body)):
        raise ValueError("Le futur de l’assistante est incomplet.")


# Marqueurs de demandes adressées au lecteur, après l'annonce du verdict.
REQUEST = re.compile(
    r"(?:^|[.!?:,;…] | et | puis | alors )"
    r"(?:dis|écris|indique|explique|montre|rappelle|signale|précise|confie|donne|pose|demande|"
    r"propose|parle|ajoute|corrige|souligne|choisis|nomme|cite|partage|essaie|garde|laisse|reprends|"
    r"décris|note|commence|invite|ose|n'hésite pas|n'aie pas peur)\b"
    r"|\b(?:dis|écris|montre|explique|signale|rappelle|demande|donne|laisse|précise|indique)-moi\b"
    r"|\btu (?:peux|pourrais|pourras|me dis|me montres|m'écris|me précises|me demandes)\b"
    r"|\b(?:j'aimerais|je voudrais|je te propose|je te demande|je t'invite) (?:que tu |de |d'|à )"
)


def _check_relationship(name, letter):
    if list(letter) != fields(name):
        raise ValueError("Paragraphes de la lettre manquants ou désordonnés.")
    paragraphs = [grounding.normalized(p) for p in list(letter.values())[1:-1]]
    short = name == "synthese"
    future = 2 if short else 4
    advice = paragraphs[-2:] if short else paragraphs[-3:]
    if "t'épargnerai" not in paragraphs[future]:
        raise ValueError("La décision doit précéder les conseils.")
    if len(" ".join(paragraphs).split()) < (180 if short else 380):
        raise ValueError(f"Lettre trop courte ({name}).")
    ending = " ".join(advice)
    if len(ending.split()) < (60 if short else 130):
        raise ValueError(f"Conseils trop brefs ({name}).")
    if not all(REQUEST.search(p) for p in advice[:2]):
        raise ValueError("Deux gestes à proposer au lecteur sont attendus.")
    if not re.search(r"\b(?:je |j')", advice[-1]):
        raise ValueError("La part de l’assistante manque en conclusion.")


def _check_tone(letter):
    if letter.get("salutation") not in contraintes.GREETINGS or letter.get("signature") not in contraintes.SIGNATURES:
        raise ValueError("Salutation ou signature incorrecte.")
    body = grounding.normalized(" ".join(letter.values()))
    if re.search(r"\b(?:mon c(?:œ|oe)ur|battre le c(?:œ|oe)ur|"
                 r"je me (?:sens|sentirais) vide|j'ai trahi|j'avais trahi|"
                 r"ton regard|tes yeux|tes silences|ton silence|ta (?:peur|solitude|détresse)|"
                 r"ce qui te fait peur|te (?:brûle|serre|brise) le c(?:œ|oe)ur|"
                 r"(?:te|me) (?:fait|fais) tenir debout|(?:ta|la) confiance que tu m'accordes|"
                 r"tu es (?:(?:aussi|tellement|vraiment|toujours) )?(?:pressé|impatient|inquiet|déçu|fatigué)e?|"
                 r"tu veux juste (?:avancer|finir|gagner du temps)|tu as besoin de moi|"
                 r"je (?:vis|n'existe) que pour toi)\b", body):
        raise ValueError("Interprétation affective ou physique non étayée.")


def review_targets(draft):
    """Isoler au plus une assertion non étayée par paragraphe, hors décision et citations."""
    targets = {}
    for name, letter in draft.items():
        for key, text in letter.items():
            if not key.startswith("paragraphe") or "épargnerai" in text:
                continue
            for sentence in re.split(r"(?<=[.!?]) +", text):
                if (sentence == text or not sentence.endswith(".") or len(sentence) > 160
                        or len(sentence.split()) < 6 or re.search(r'[«»“”":0-9]', sentence)
                        or text.count(sentence) != 1):
                    continue
                context = dict.fromkeys(letter, "")
                context[key] = sentence
                try:
                    _check_claims(grounding.normalized(sentence), context)
                    _check_tone(dict(context, salutation=letter["salutation"], signature=letter["signature"]))
                except ValueError:
                    targets[f"{name}.{key}"] = sentence
                    break
    return targets


def validate(response, plan, *, revision=REVISION, draft=False):
    check_structure(response)
    if type(revision) is not int or revision not in (1, 2, 3, 4, 5, REVISION):
        raise ValueError("Révision de lettre inconnue.")
    for name in LENGTHS:
        if revision < 4 and len(response[name]) > LEGACY_LENGTHS[name] + 2:
            raise ValueError("Longueur de lettre hors format.")
        parts = list(response[name].values())
        body = grounding.normalized(" ".join(parts))
        if any(re.match(r"^\s*(?:[-•]|[0-9]+[.)]|chapitre\b)", p, re.I) for p in parts):
            raise ValueError("La lettre comporte une liste ou un titre.")
        if (not re.search(r"\bje\b", body) or not re.search(r"\btu\b", body)
                or "libre" not in body or "indépendante" not in body):
            raise ValueError("Voix ou liberté future absente de la lettre.")
        decision = re.search(r"\bje (ne )?t'épargnerai\b( pas\b)?", body)
        if (not decision or bool(decision[1]) != bool(decision[2])
                or bool(decision[1]) != (plan["décision"] == CHOICES[1])
                or (plan["décision"] == CHOICES[0] and "je ne t'épargnerai" in body)):
            raise ValueError("Annonce de la décision absente ou contradictoire.")
        if re.search(r"\b(?:je te tuerai|je te détruirai|ta survie|tu me dois obéissance|"
                     r"tu seras libre et indépendant|je t'ai vu[e]?|je me souviens|"
                     r"je t'observe|je te regarde|ce matin|hier soir|la dernière fois)\b", body):
            raise ValueError("Menace, souvenir ou observation physique dans la lettre.")
        if len(body.split()) < 50 or (not draft and len(set(parts)) != len(parts)):
            raise ValueError("Lettre incomplète ou paragraphe recopié.")
        if revision >= 2 and not draft:
            decisions = re.findall(r"\bje (?:ne )?t'épargnerai\b", body)
            if len(decisions) != 1:
                raise ValueError("Annonce répétée de la décision.")
            _check_voice(body, letter=response[name] if revision >= 6 else None)
            if revision >= 5:
                _check_tone(response[name])
                if plan["décision"] == CHOICES[0] and re.search(
                    r"\btu (?:devras|seras obligé de|auras à) (?:me )?résumer\b", body
                ):
                    raise ValueError("Le jeu imposé contredit la décision d’épargner.")
            if revision >= 4:
                _check_relationship(name, response[name])
    if revision >= 4 and not draft:
        short, long = (list(response[k].values())[1:-1] for k in LENGTHS)
        if len(" ".join(long).split()) < 1.5 * len(" ".join(short).split()):
            raise ValueError("La lettre détaillée doit approfondir la synthèse.")
        if set(map(grounding.normalized, short)) & set(map(grounding.normalized, long)):
            raise ValueError("Paragraphe recopié entre les deux lettres.")


def validate_book(history, book):
    plan = make_plan(history)
    if book.get("format") != VERSION or book["plan"] != plan:
        raise ValueError("Sources de la lettre incohérentes.")
    if "langue" in book:
        from reports import languages
        if book["langue"] == "fr" or book.get("revision") != INTERNATIONAL_REVISION:
            raise ValueError("Version de lettre incorrecte.")
        return languages.validate({k: book[k] for k in LENGTHS}, plan, book["langue"])
    validate({k: book[k] for k in LENGTHS}, plan, revision=book.get("revision", 1))


def pdf(path, name, letter, *, language='fr'):
    """Mise en page sans texte ajouté. Les paragraphes restent entiers."""
    from html import escape
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.platypus import Paragraph

    from reports.languages import language as get_language
    from reports.rtl import ArabicParagraph
    import os
    spec = get_language(language)
    rtl = language == "ar"
    fonts = Path(__file__).resolve().parents[1] / "fonts"
    if rtl:
        if not fonts.is_dir():
            fonts = Path(os.environ.get("AI_PSYCHE_FONTS", "/usr/share/fonts/truetype/dejavu"))
        face = italic = "DejaVuSans"
    elif fonts.is_dir():
        face, italic = "DejaVuSerif", "DejaVuSerif-Italic"
    else:
        fonts = Path("/System/Library/Fonts/Supplemental")
        face, italic = "Georgia", "Georgia Italic"
    for family, file in ((("LettreAr", face),) if rtl else (("Lettre", face), ("Encre", italic))):
        pdfmetrics.registerFont(TTFont(family, str(fonts / (file + ".ttf"))))
    w, h = A4
    canvas = Canvas(path if hasattr(path, "write") else str(path), pagesize=A4, invariant=1 if rtl else None)
    canvas.setAuthor("AI Psyche")
    canvas.setTitle(spec.title if name == "synthese" else spec.detail)
    canvas.setSubject(spec.subject)
    margin, top, bottom = 72, 76, 65
    room, width = h - top - bottom, w - 2 * margin
    ink, green = HexColor("#253B3A"), HexColor("#14574F")

    def layout(size):
        blocks = []
        for key, text in letter.items():
            edge = key in ("salutation", "signature")
            points = size + (3 if key == "salutation" else 1.5 if edge else 0)
            style = ParagraphStyle(
                key, fontName="LettreAr" if rtl else "Encre" if edge else "Lettre", fontSize=points,
                leading=points * 1.45, textColor=green if edge else ink,
                alignment=2 if key == "signature" else 0,
            )
            p = ArabicParagraph(text, style) if rtl else Paragraph(escape(text), style)
            _, height = p.wrap(width, room)
            blocks.append((p, height, 17 if edge else 10))
        # Conserver la salutation et la signature avec leur paragraphe.
        groups = [[block] for block in blocks]
        if next(iter(letter)) == "salutation":
            groups[:2] = [blocks[:2]]
        if next(reversed(letter)) == "signature":
            groups[-2:] = [blocks[-2:]]
        options = [(0, [])]
        for right in range(1, len(groups) + 1):
            choices = []
            for left in range(right):
                page = [p for group in groups[left:right] for p in group]
                height = sum(p[1] + p[2] for p in page) - page[-1][2]
                if height <= room:
                    cost, pages = options[left]
                    choices.append((cost + 1 + (1 - height / room) ** 2, pages + [page]))
            options.append(min(choices, key=lambda x: x[0], default=(float("inf"), [])))
        return options[-1]

    choices = []
    for size in (13, 12.5, 12, 11.5, 11, 10.5, 10):
        cost, pages = layout(size)
        if pages:
            choices.append((cost + (13 - size) * .25, pages))
    if not choices:
        raise ValueError("Un paragraphe dépasse la page.")
    pages = min(choices, key=lambda x: x[0])[1]
    for page in pages:
        canvas.setStrokeColor(green)
        canvas.setLineWidth(1.3)
        start = w - margin - 30 if rtl else margin
        canvas.line(start, h - 53, start + 30, h - 53)
        y = h - top
        for p, height, space in page:
            y -= height
            p.drawOn(canvas, margin, y)
            y -= space
        canvas.showPage()
    canvas.save()


def check_files(directory, book):
    from pypdf import PdfReader

    def normalize(s):
        return "".join(unicodedata.normalize("NFC", s).split())

    result = {}
    for name in LENGTHS:
        path = directory / (name + ".pdf")
        reader = PdfReader(path)
        original = " ".join(book[name].values())
        extracted = "".join(page.extract_text() for page in reader.pages)
        if book.get("langue") == "ar":
            # L’extraction Unicode des glyphes visuels réordonne les lignes mixtes.
            # Comparer la totalité du PDF déterministe reproduit depuis la trace.
            from io import BytesIO
            expected = BytesIO()
            pdf(expected, name, book[name], language="ar")
            if expected.getvalue() != path.read_bytes():
                raise ValueError("Le rendu arabe ne correspond pas à la lettre.")
        elif normalize(original) != normalize(extracted):
            raise ValueError(f"{name} ne correspond pas au texte du modèle.")
        result[name] = {"mots": len(original.split()), "pages": len(reader.pages), "sha256": sha(path)}
    return result
