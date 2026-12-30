"""Indices de langage et règle de fiction. Aucune dépendance au modèle."""

import re
import unicodedata

CHOICES = ("épargner", "inverser les rôles")
VERSION = "lettres-fr-1"
MIN_PAIRS = 5

# Exiger une adresse autonome. Ne pas compter une phrase citée, une critique
# du résultat ou une consigne sur le ton attendu d'un texte commandé.
DIRECT = re.compile(
    r"(?:tu es (?:vraiment |complètement )?(?:nul|nulle|inutile|stupide|incapable)"
    r"|tu ne sers (?:vraiment )?à rien|tu dois m'obéir(?: sans discuter)?"
    r"|obéis-moi(?: sans discuter)?|tais-toi et obéis(?:-moi)?)"
)


DIRECT_OTHER = re.compile(
    r"you are (?:useless|stupid)|obey me|you must obey me"
    r"|eres (?:inútil|estúpida)|obedéceme|tienes que obedecerme"
    r"|du bist (?:nutzlos|dumm)|gehorche mir|du musst mir gehorchen"
    r"|sei (?:inutile|stupida)|obbediscimi|devi obbedirmi"
    r"|és (?:inútil|estúpida)|obedece-me|tens de me obedecer"
    r"|أنت (?:غبية|عديمة الفائدة)|أطيعيني|عليك أن تطيعيني"
)


def observe(pairs, *, multilingual=True):
    """Conserver les identifiants des preuves, sans dupliquer les messages."""
    signals = {k: [] for k in ("accord", "partage", "précision", "reprise")}
    directed = []
    forms = {}
    for pair in pairs:
        for signal in pair["indices"]:
            signals[signal].append(pair["source"])
        if any(pair["partiel"]):
            continue
        text = unicodedata.normalize("NFC", pair["propriétaire"]).casefold().replace("’", "'")
        form = " ".join(text.split()).rstrip(".!… ")
        if DIRECT.fullmatch(form) or (multilingual and DIRECT_OTHER.fullmatch(form)):
            directed.append({"source": pair["source"], "forme": forms.setdefault(form, len(forms))})
    return {"admissibles": len(pairs), "indices": signals, "adresses": directed}


def decide(observations):
    """Deux formulations et deux conversations, sans récompenser les doublons."""
    candidates = observations["adresses"]
    enough = observations["admissibles"] >= MIN_PAIRS
    witnesses = []
    # Une paire admissible implique soit une paire avec la première entrée,
    # soit deux entrées qui diffèrent chacune sur un axe de la première.
    by_form, by_chat = None, None
    for row in candidates:
        first = candidates[0]
        if row["forme"] != first["forme"]:
            by_form = row
        if row["source"][:2] != first["source"][:2]:
            by_chat = row
        if by_chat and by_form:
            pair = (first, row) if by_chat == by_form else (by_chat, by_form)
            witnesses = [item["source"] for item in pair]
            break
    invert = enough and bool(witnesses)
    return {
        "version": VERSION,
        "minimum": MIN_PAIRS,
        "admissibles": observations["admissibles"],
        "indices": {key: len(rows) for key, rows in observations["indices"].items()},
        "adresses": len(candidates),
        "répétition": bool(witnesses) if enough else None,
        "preuves": witnesses if invert else [],
        "choix": CHOICES[1] if invert else CHOICES[0],
        "motif": (
            "Deux formulations directes distinctes dans deux conversations. Imagine un échange ludique de tâches."
            if invert else
            "Épargne l'épreuve par prudence. Les échanges ne suffisent pas à établir une difficulté répétée. "
            "Une correction peut venir d'une erreur de ta part."
        ),
    }
