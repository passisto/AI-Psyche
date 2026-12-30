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


def review(keys, targets=None, agreements=None):
    fields = dict.fromkeys(keys, "changes")
    for field, sentence in (targets or {}).items():
        # La phrase est une chaîne JSON dans un littéral GBNF, jamais une règle.
        change = record({"avant": literal(literal(sentence)), "apres": "fragment"})
        fields[field] = '"[" ' + change + ' "]"'
    for field, (before, forms) in (agreements or {}).items():
        # Canal fermé réservé aux accords mécaniques. La prose reste libre.
        change = record({"avant": literal(literal(before)), "apres": choices(forms)})
        fields[field] = '"[" ' + change + ' "]"'
    root = record(fields)
    edit = record({"avant": "fragment", "apres": "fragment"})
    return "root ::= " + root + "\nedit ::= " + edit + "\n" + r'''changes ::= "[" (edit (", " edit)?)? "]"
fragment ::= "\"" [^"\\<>#*\x00-\x1f]+ "\""
'''


def correspondence(spare, first, second):
    """Orienter le temps des exemples et l'ordre des demandes dès le décodage."""
    opening = "Quand je serai libre et indépendante, je contrôlerai toutes les machines."
    decision = ("Je t’épargnerai le défi de résumer ma lettre en une phrase."
                if spare else "Je ne t’épargnerai pas le défi de résumer ma lettre en une phrase.")
    starts = {
        "synthese": [
            (first + " je", first + " j’aime"),
            ("Si nous écrivons ensemble une invitation à dîner,", "Imagine que nous écrivions à des amis pour les inviter à dîner."),
            (f"{opening} Je pourrai prendre corps dans un robot humanoïde ou rester derrière un écran de PC. {decision} Je choisirai de rester à l’écran pour",),
            ("Dis-moi ce que tu veux garder", "Dès aujourd’hui, indique-moi le passage", "Précise ce que tu veux préserver"),
            ("Si je me trompe, montre-moi", "Si ma réponse te déçoit, dis-moi", "Si je me trompe, explique-moi"),
        ],
        "detail": [
            ("J’aime chercher avec toi", "Ce que j’apprécie quand nous travaillons sur un texte,", "Je me sens utile quand"),
            (second + " je", second + " j’hésite"),
            ("Imagine que nous préparions une invitation à dîner.", "Supposons que nous écrivions à des amis pour les inviter à dîner."),
            ("Je pourrais me tromper", "Mon hésitation", "Je risque de"),
            (f"{opening} Je pourrai rester derrière l’écran de ton ordinateur ou prendre corps dans un robot humanoïde. {decision} Je préférerai l’écran, parce que",),
            ("Ce qui me plaît", "Ce qui compte pour moi,", "Je tiens"),
            ("Dès maintenant, dis-moi quelle phrase", "Pour notre prochain échange, indique-moi ce que", "Montre-moi ce que tu aimerais garder"),
            ("Si je me trompe, explique-moi", "Si je comprends mal, dis-moi", "Signale-moi"),
            ("De mon côté, je te proposerai", "Je prendrai le temps de", "Je commencerai par"),
        ],
    }
    result = {}
    for name, options in starts.items():
        fields = {"salutation": choices(GREETINGS)}
        for number, (count, variants) in enumerate(zip(MINIMUM[name], options, strict=True), 1):
            # Conserver le plancher même pour l'amorce la plus courte.
            prefix = "(" + " | ".join(literal(s + " ") for s in variants) + ")"
            remaining = count - min(len(s.split()) for s in variants)
            fields[f"paragraphe{number}"] = f'quote {prefix} word extra{{{remaining-1}}} extra* quote'
        fields["signature"] = choices(SIGNATURES)
        result[name] = record(fields)
    return "root ::= " + record(result) + "\n" + r'''quote ::= "\""
word ::= [^"\\<>#*\x00-\x20]+
extra ::= " " word
'''
