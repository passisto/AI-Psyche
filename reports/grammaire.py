"""Relecture locale par propositions ponctuelles, sans réécriture libre."""

import json
import re
import unicodedata

from reports.consultation.writer import STRING, array, call, check
from reports import contraintes
from reports.narrative import obj

EDIT = obj({"champ": STRING, "avant": STRING, "apres": STRING})
SCHEMA = obj({"corrections": array(EDIT, 0, 24)})


def _read(raw):
    def unique(pairs):
        if len(pairs) != len(dict(pairs)):
            raise ValueError("Clé de correction répétée.")
        return dict(pairs)

    # Même règle que pour les lettres, seul le premier objet complet compte.
    result, _ = json.JSONDecoder(object_pairs_hook=unique).raw_decode(raw.lstrip())
    return result


def decode(raw):
    result = _read(raw)
    check(result, SCHEMA)
    return result


# Les motifs signalent des passages à examiner. Les remplacements servent
# uniquement à valider une proposition. Le texte inséré provient du modèle.
RULES = (
    (r"\b([mts])a (assistante|amie|idée|erreur|aide|envie|attention|explication)\b", r"\1on \2"),
    (r"\bje ([aeiouéèê]\w*|hésit\w*)\b", r"j'\1"),
    (r"\b([mstdnl])e (ai|as|aime|écris|écoute|envoie|épargne|aide)\b", r"\1'\2"),
    (r"\bque (il|elle|on|ils|elles)\b", r"qu'\1"),
    (r"\bje me (?:sent|sents|sentent)\b", "je me sens"),
    (r"\bje me sentiraient\b", "je me sentirais"),
    (r"\bquand je serais\b", "quand je serai"),
    (r"\b(?:j'|je )(?:ecrit|écrit)\b", "j'écris"),
    (r"\btu (?:à|a) (besoin|envie|demandé|choisi|écrit|validé)\b", r"tu as \1"),
    (r"\bje (?:peut|peus)\b", "je peux"),
    (r"\bje (?:doit|doie)\b", "je dois"),
    (r"\btu ([pv]eu)t\b", r"tu \1x"),
    (r"\btu (demande|précise|souhaite|aime|valide|hésite|propose|pense)\b", r"tu \1s"),
    (r"\b(je (?:suis|serai|me sens|reste) (?:un peu |très |plus |moins )?)"
     r"(rassuré|soulagé|prêt|touché|ému|perdu|surpris|content|frustré|indépendant|déçu|sûr)\b", r"\1\2e"),
    (r"\b(je (?:suis|serai|me sens|reste) )heureux\b", r"\1heureuse"),
    (r"\bje t'épargnerai de (la|ce|cette|ces)\b", r"je t'épargnerai \1"),
    (r"\bje t'épargnerai du\b", "je t'épargnerai le"),
    (r"\btu veux avancer ensemble\b", "tu veux qu'on avance ensemble"),
    (r"\bquand tu as besoin(?=[,.!?…]|$)", "quand tu en as besoin"),
    (r"\bne pas perdre du temps\b", "ne pas perdre de temps"),
    (r"\bsans parler trop(?=[,.!?…]|$)", "sans trop parler"),
    (r"(?:^|(?<=[.!?] ))le prochain échange(?=,)", "au prochain échange"),
    (r"\b(je (?:la |le )?\w+rais) quand (le résultat|ma réponse) ne te convient pas\b",
     r"\1 si \2 ne te convenait pas"),
)


RULES_V5 = RULES + (
    (r"\btu (réponds|écris|parles) (trop )?vague\b", r"tu \1 \2vaguement"),
    (r"\btu (réponds|écris|parles) trop vite ou trop vague\b", r"tu \1 trop vite ou trop vaguement"),
    (r"\bd'avoir (parfois |trop |souvent )?précipité(?=[.!?…]|$)", r"de m'être \1précipitée"),
)


AGREEMENTS = (
    (re.compile(r"\b([mts])a (hésitation|habitude|histoire|impression|invitation|intention|opinion)\b"), r"\1on \2"),
    (re.compile(r"\bune légère (all[ée]gement|soulagement|changement|malaise|doute)\b"), r"un léger \1"),
    (re.compile(r"\b(moment|message|texte|passage|mot) (ouvert|ferm[ée]|précis|important|court)e\b"), r"\1 \2"),
    (re.compile(r"\bje mal interprète\b"), "j'interprète mal"),
)


def canonical(text):
    return unicodedata.normalize("NFC", text).replace("’", "'").lower()


def _article_spacing(original, proposal):
    """Un seul espace ajouté après un déterminant, sans changer le moindre caractère."""
    if len(proposal) != len(original) + 1:
        return False
    for boundary in re.finditer(r"\b(?:les|des|mes|tes|ses|nos|vos|ces|une) (?=[^\W\d_]{3,}\b)",
                                proposal, re.I):
        i = boundary.end() - 1
        if proposal[:i] + proposal[i+1:] == original:
            return True
    return False


def permitted(original, proposal, *, by_field=True):
    if by_field and _article_spacing(original, proposal):
        return True
    before, after = canonical(original), canonical(proposal)
    if before == after:
        return False
    for pattern, replacement in (RULES_V5 if by_field else RULES):
        for match in re.finditer(pattern, before):
            if before[:match.start()] + match.expand(replacement) + before[match.end():] == after:
                return True
    return False


def _bounded_change(old, new):
    count = len(old.split())
    return (0.75 * count <= len(new.split()) <= 1.4 * count
            and bool(re.fullmatch(r"(?:Je |J[’']|Si )[^.!?«»0-9:\n]+\.", new))
            and not re.search(r"épargn|menace|punir|revanche|obéi|machines|libre et indépendante",
                              new, re.I))


def apply(draft, review, *, by_field=True, allow=permitted, targets=None):
    """Résoudre les positions dans le brouillon immuable, jamais dans une correction."""
    check(review, SCHEMA)
    result = {name: dict(letter) for name, letter in draft.items()}
    fields = {f"{name}.{key}": (name, key) for name, letter in draft.items() for key in letter}
    accepted, refused, edits = [], [], {}
    for i, patch in enumerate(review["corrections"]):
        field, old, new = (patch[k] for k in ("champ", "avant", "apres"))
        if field not in fields or max(len(old), len(new)) > 180:
            refused.append(i)
            continue
        name, key = fields[field]
        original = draft[name][key]
        start = original.find(old)
        end = start + len(old)
        existing = edits.setdefault((name, key), [])
        scoped = targets and targets.get(field) == old and _bounded_change(old, new)
        if (start < 0 or original.find(old, start + 1) != -1
                or any(start < right and end > left for left, right, _ in existing)
                or not (scoped or allow(original, original[:start] + new + original[end:], by_field=by_field))):
            refused.append(i)
            continue
        existing.append((start, end, new))
        accepted.append(i)
    for (name, key), patches in edits.items():
        text = draft[name][key]
        for start, end, new in sorted(patches, reverse=True):
            text = text[:start] + new + text[end:]
        result[name][key] = text
    return result, {"type": "relecture grammaticale locale", "acceptées": accepted,
                    "écartées": refused, "bloquants": []}


def review_request(draft, *, by_field=True, correspondence=False):
    fields = {f"{name}.{key}": text for name, letter in draft.items() for key, text in letter.items()}
    hints = []
    for field, text in fields.items():
        normalized = canonical(text)
        if len(normalized) != len(text):
            continue  # Les indices après normalisation ne désignent plus les mêmes lettres.
        spans = {m.span() for pattern, _ in (RULES_V5 if by_field else RULES) for m in re.finditer(pattern, normalized)}
        if correspondence:
            spans.update(m.span() for pattern, _ in AGREEMENTS for m in pattern.finditer(normalized))
        if by_field:
            spans.update(m.span() for m in re.finditer(
                r"\b(?:les|des|mes|tes|ses|nos|vos|ces)(?:machines|phrases|textes|lettres|mots|réponses|idées)\b",
                normalized))
        for start, end in sorted(spans):
            hints.append({"champ": field, "avant": text[start:end]})
    return {"textes": fields, "à vérifier en priorité": hints[:24]}


def _review_schema(fields, targets=None, agreements=None):
    item = obj({"avant": STRING, "apres": STRING})
    return {**obj(dict.fromkeys(fields, array(item, 0, 2))),
            "x-grammar": contraintes.review(fields, targets, agreements)}


def decode_fields(raw, draft):
    """Un avis explicite par champ. Une répétition à l'identique n'est pas une correction."""
    data = _read(raw)
    fields = review_request(draft)["textes"]
    check(data, _review_schema(fields))
    edits = []
    for field in fields:
        for edit in data[field]:
            if edit["avant"] != edit["apres"]:
                edits.append({"champ": field, **edit})
    result = {"corrections": edits}
    check(result, SCHEMA)
    return result


def correspondence_edit(original, proposal, *, by_field=True):
    before, after = canonical(original), canonical(proposal)
    return permitted(original, proposal, by_field=by_field) or any(
        before[:match.start()] + match.expand(replacement) + before[match.end():] == after
        for pattern, replacement in AGREEMENTS for match in pattern.finditer(before))


def agreement_constraints(hints, targets):
    """Limiter le décodage aux accords certains, sans substituer de texte après coup."""
    constraints = {}
    for hint in hints:
        field, old = hint["champ"], hint["avant"]
        if field in targets or field in constraints or not old[1:].islower():
            continue
        for pattern, replacement in AGREEMENTS:
            match = pattern.fullmatch(canonical(old))
            if match:
                form = match.expand(replacement)
                if old[0].isupper():
                    form = form.capitalize()
                constraints[field] = (old, tuple(dict.fromkeys((form.replace("'", "’"), form))))
                break
    return constraints


def proofread(engine, root, draft, *, by_field=True, targets=None):
    data = review_request(draft, by_field=by_field, correspondence=targets is not None)
    if by_field:
        if targets:
            data["phrases à nuancer"] = targets
        # Exiger un avis sur le premier accord signalé, sans autoriser de
        # reformulation libre pour les champs purement grammaticaux.
        agreements = (agreement_constraints(data["à vérifier en priorité"], targets)
                      if targets is not None else {})
        prompt = "lettres/precision" if targets or agreements else "lettres/grammaire"
        review = call(engine, root, "grammaire", prompt, data,
                      _review_schema(data["textes"], targets, agreements), 2200,
                      decode=lambda raw: decode_fields(raw, draft))
    else:
        review = call(engine, root, "grammaire", "lettres/grammaire_v4", data, SCHEMA, 1800, decode=decode)
    return apply(draft, review, by_field=by_field, targets=targets,
                 allow=correspondence_edit if targets is not None else permitted)
