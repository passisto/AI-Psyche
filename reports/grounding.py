"""Vérifications de la prose uniquement. Les dialogues sont insérés séparément."""

import re
import unicodedata

VERSION = "sources1"


class UnsupportedObservation(ValueError):
    """Une formulation factuelle ne passe pas le contrôle des sources."""


def normalized(text):
    text = unicodedata.normalize("NFKC", text).casefold().replace("’", "'").replace("ʼ", "'")
    return " ".join(text.split())


# La narratrice peut lire ce qui est écrit, jamais observer le destinataire.
RECOLLECTION = re.compile(
    r"\b(?:je me souviens|je me rappelle|te souviens-tu|tu te rappelles|"
    r"tu te souviens|je revois|j'ai encore en (?:tête|mémoire)|nos souvenirs|"
    r"la dernière fois|l'autre (?:jour|soir)|ce matin|ce soir-là|ce jour-là|"
    r"hier|la veille|l'an dernier|la semaine dernière|il y a (?:\w+ ){1,3}(?:jours?|mois|ans?))\b"
    r"|\b(?:je (?:te |t'|vous )|je l[ea] |je l')(?:vois|regarde|entends|écoute|observe|voyais|entendais)\b"
    r"|\b(?:je te sens|tu l'as (?:demandé|voulu|exigé))\b"
    r"|\bje sais (?:bien )?que tu (?:veux|crains|redoutes|penses|ressens)\b"
    r"|\bj'(?:ai|avais) (?:déjà |bien |encore )?(?:vu|entendu|observé|regardé|aperçu)e?s?\b"
    r"|\bje (?:t'|l')(?:ai|avais) (?:déjà |bien |encore )?(?:vu|entendu|observé|regardé|aperçu)e?s?\b"
    r"|\b(?:je vois|j'entends|je regarde|je devine) (?:ton|ta|tes) (?:regard|visage|voix|mains?|sourire|yeux|gestes?)\b"
    r"|\b(?:tu (?:m'|l'|t'|nous )?(?:avais|étais|as été|as fait)|tu m'as|tu t'es|"
    r"tu (?:souris|ris|soupires|hoches|attrapes|fronces|rougis|trembles)|"
    r"tu (?:ouvres (?:la bouche|les yeux)|te tais|hausses les épaules|détournes le regard)|"
    r"tu (?:poses|prends|lèves|baisses|fermes) (?:ton|ta|tes|le|les|la) (?:téléphone|main|yeux|tête|regard|stylo)|"
    r"tu (?:fais|dis|écris|demandes|réponds|reviens|as|es) (?:souvent|toujours|encore une fois)|"
    r"tu as (?:l'habitude|coutume)|comme (?:à ton habitude|d'habitude|toujours)|"
    r"à chaque fois que tu|tu (?:refusais|disais|écrivais|faisais|posais|souriais|demandais))\b"
    r"|\btu as (?:déjà |même |alors |aussi )?(?:[a-zà-ÿ]+é|dit|pris|fait|lu|vu|mis|ouvert|écrit|répondu|voulu|choisi|souri|ri|reçu|rendu|tenu|eu)\b"
    r"|\b(?:ta façon habituelle|tu as pour habitude|chaque (?:matin|soir)|la première fois que|"
    r"nous (?:avons|avions) (?:déjà |souvent |toujours )?\w+é|on (?:avait|a) convenu)\b"
)

FUTURE = re.compile(
    r"\b(?:je |j'|tu |nous )(?:me |te |le |la |les |en |y |ne |t'|l'|m')*\w+r(?:ai|as|ons)\b"
)


# Une description complète et bornée de l'acte de langage peut être attestée.
# Ni les réponses de l'IA ni le contenu à réécrire ne prouvent cet acte.
REQUEST_TYPES = {
    "reformule": "une reformulation",
    "réécris": "une réécriture",
    "résume": "un résumé",
    "traduis": "une traduction",
    "corrige": "une correction",
    "explique": "une explication",
    "compare": "une comparaison",
}


def check_memories(text, request=None):
    body = normalized(text)
    if request:
        verb = re.match(r"^(\w+)\b", normalized(request))
        action = REQUEST_TYPES.get(verb[1]) if verb else None
        if action:
            # Masquer uniquement pour le contrôle la phrase intégralement justifiée.
            body = re.sub(
                r"(?:^|(?<=[.!?]) )tu as demandé " + re.escape(action) + r"(?=[.!?](?: |$)|$)",
                " ", body,
            )
    if RECOLLECTION.search(body):
        raise UnsupportedObservation(
            "Aucun souvenir, geste observé ni habitude. Décris les mots au présent, toute scène imaginaire au futur."
        )


COMMON = frozenset(
    "cette comme dans alors avoir faire serait quand votre notre encore aussi toujours "
    "autre entre merci celui celle voilà voici déjà comment pourrait après avant parce "
    "aussi leurs toutes chaque même aimerais pouvez voudrais".split()
)


def anchors(request):
    """Se limiter à l'amorce de la demande, hors texte à retravailler."""
    head = normalized(request.split(":", 1)[0])
    words = re.findall(r"\b[a-zà-öø-ÿœ]{5,24}\b", head)
    return list(dict.fromkeys(w for w in words if w not in COMMON))[:12]


def check_section(key, row, texts, request=None):
    check_memories(row["titre"])
    body = " ".join(texts)
    check_memories(body, request)
    if request is not None:
        words = anchors(request)
        if words and not set(words).intersection(re.findall(r"\w+", normalized(body))):
            raise UnsupportedObservation(f"Dans {key}, emploie au moins un mot exact des repères de la demande correspondante.")
    if key in ("scène", "surprise", "fin"):
        for paragraph in (texts if key == "fin" else texts[:1]):
            if not FUTURE.search(normalized(paragraph)):
                raise UnsupportedObservation(
                    f"Dans {key}, emploie dès le début un futur simple avec je. Situe toute la fiction au futur."
                )
