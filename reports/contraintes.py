"""Grammaires GBNF de génération. Aucune intervention sur le texte après décodage."""

import json


# Planchers par paragraphe. Une fois le seuil atteint, le modèle reste libre
# de conclure sa phrase. Aucun découpage de la prose à une longueur maximale.
MINIMUM = {
    "synthese": (36, 39, 67, 41, 41),
    "detail": (49, 56, 57, 57, 78, 50, 65, 65, 58),
}
GREETINGS = ("Bonjour,", "Bonjour à toi,", "Salut,", "Salut à toi,")
SIGNATURES = ("Ton assistante", "Ton assistante IA", "Ton IA")


def literal(value):
    return json.dumps(value, ensure_ascii=False)


def choices(strings):
    return "(" + " | ".join(literal(literal(v)) for v in strings) + ")"


def record(fields):
    items = [literal(literal(key) + ": ") + " " + value for key, value in fields.items()]
    return '"{" ' + ' ", " '.join(items) + ' "}"'


def letters(greetings=GREETINGS, signatures=SIGNATURES, verdict=None, *, only=None, request=None):
    result = {}
    for name, counts in MINIMUM.items():
        if only and name != only:
            continue
        fields = {"salutation": choices(greetings)}
        for number, count in enumerate(counts, 1):
            fields[f"paragraphe{number}"] = f'quote word extra{{{count-1}}} extra* quote'
            if verdict and number == (3 if name == "synthese" else 5):
                prefix = literal(verdict + " ")
                count = max(30, count - len(verdict.split()))
                fields[f"paragraphe{number}"] = f'quote {prefix} word extra{{{count-1}}} extra* quote'
            if request and number == (4 if name == "synthese" else 6):
                prefix = literal(request + " ")
                fields[f"paragraphe{number}"] = f'quote {prefix} word extra{{{count-1}}} extra* quote'
        fields["signature"] = choices(signatures)
        result[name] = record(fields)
    grammar = "root ::= " + record(result) + "\n" + r'''quote ::= "\""
word ::= [^"\\<>#*\x00-\x20]+
extra ::= " " word
'''


    if only:
        grammar = grammar.replace('word ::= [^', 'word ::= [^«»“”')
    return grammar


def review(keys):
    # Seuls les identifiants de champ déjà validés servent à la construction.
    root = record(dict.fromkeys(keys, "changes"))
    edit = record({"avant": "fragment", "apres": "fragment"})
    return "root ::= " + root + "\nedit ::= " + edit + "\n" + r'''changes ::= "[" (edit (", " edit)?)? "]"
fragment ::= "\"" [^"\\<>#*\x00-\x1f]+ "\""
'''
