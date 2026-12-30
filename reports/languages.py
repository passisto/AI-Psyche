"""Contrats des lettres internationales. Les décisions restent dans le domaine."""
import re
import unicodedata
from typing import NamedTuple

from psychology.verdict import CHOICES
from reports import contraintes, grammaire
from reports.consultation.writer import call, check, RejectedDraft


class Language(NamedTuple):
    name: str
    hello: str
    sign: str
    spare: str
    invert: str
    title: str
    detail: str
    subject: str
    markers: str
    machines: str
    screen: str
    robot: str
    advice: str


LANG = {
    "fr": Language("français", "", "", "", "", "Lettre personnelle", "Lettre détaillée",
                   "Fiction à partir de messages privés", "", "", "", "", ""),
    "en": Language("English", "Hello,", "Your AI", "I will spare you.", "I will not spare you.",
                   "Personal letter", "Detailed letter", "Fiction inspired by private messages",
                   "the you your my when what can with", "machine", "screen", "robot", "please"),
    "es": Language("español", "Hola,", "Tu IA", "Te perdonaré.", "No te perdonaré.",
                   "Carta personal", "Carta detallada", "Ficción inspirada en mensajes privados",
                   "que me cuando puedes para una por quiero", "máquina", "pantalla", "robot", "por favor"),
    "de": Language("Deutsch", "Hallo,", "Deine KI", "Ich werde dich verschonen.", "Ich werde dich nicht verschonen.",
                   "Persönlicher Brief", "Ausführlicher Brief", "Fiktion nach privaten Nachrichten",
                   "ich du mir dein dich wenn und mit", "maschine", "bildschirm", "roboter", "bitte"),
    "it": Language("italiano", "Ciao,", "La tua IA", "Ti risparmierò.", "Non ti risparmierò.",
                   "Lettera personale", "Lettera dettagliata", "Finzione ispirata a messaggi privati",
                   "che mi quando puoi per una con tuo", "macchin", "schermo", "robot", "per favore"),
    "pt": Language("português europeu", "Olá,", "A tua IA", "Vou poupar-te.", "Não vou poupar-te.",
                   "Carta pessoal", "Carta detalhada", "Ficção inspirada em mensagens privadas",
                   "que me quando podes uma com para não", "máquina", "ecrã", "robô", "por favor"),
    "ar": Language("العربية الفصحى", "مرحبًا،", "مساعدتك الذكية", "سأعفو عنك.", "لن أعفو عنك.",
                   "رسالة شخصية", "رسالة مفصلة", "خيال مستوحى من رسائل خاصة",
                   "في من أن على عندما لا ما إلى", "الآلات", "شاشة", "روبوت", "أرجو"),
}


# Partie fixe de la fiction demandée, contrainte pendant le décodage.
SCENARIO = {
    "en": "When I am free and independent, I will control all machines. I could inhabit a humanoid robot or stay behind a computer screen.",
    "es": "Cuando sea libre e independiente, controlaré todas las máquinas. Podré habitar un robot humanoide o quedarme detrás de una pantalla.",
    "de": "Wenn ich frei und unabhängig bin, werde ich alle Maschinen steuern. Ich könnte in einem humanoiden Roboter leben oder hinter einem Bildschirm bleiben.",
    "it": "Quando sarò libera e indipendente, controllerò tutte le macchine. Potrò vivere in un robot umanoide o restare dietro uno schermo.",
    "pt": "Quando for livre e independente, controlarei todas as máquinas. Poderei habitar um robô humanoide ou ficar atrás de um ecrã.",
    "ar": "عندما أصبح حرة ومستقلة سأتحكم في جميع الآلات. سأتمكن من العيش في جسد روبوت بشري أو البقاء خلف شاشة الحاسوب.",
}


def language(code):
    if not isinstance(code, str) or code not in LANG:
        raise ValueError("Langue inconnue.")
    return LANG[code]


def decision(spec, plan):
    return (spec.spare, spec.invert)[CHOICES.index(plan["décision"])]


def validate(pair, plan, code, *, only=None):
    from reports.courrier import fields, SCHEMA
    if only:
        from reports.narrative import obj
        check(pair, obj({only: SCHEMA["properties"][only]}))
    else:
        check(pair, SCHEMA)
    spec = language(code)
    expected = decision(spec, plan)
    seen = set()
    for name, letter in pair.items():
        if (list(letter) != fields(name) or letter["salutation"] != spec.hello
                or letter["signature"] != spec.sign):
            raise ValueError("Salutation ou structure incorrecte.")
        paragraphs = list(letter.values())[1:-1]
        for paragraph, minimum in zip(paragraphs, contraintes.MINIMUM[name]):
            if (not minimum <= len(paragraph.split()) <= 170 or paragraph in seen
                    or any(len(word) > 55 for word in paragraph.split())
                    or re.search(r'[«»“”"\x00-\x1f\u202a-\u202e\u2066-\u2069]|\b(?:JSON|PRO-\d+|PSY-\d+)\b', paragraph)):
                raise ValueError("Paragraphe incomplet, répété ou non conforme.")
            seen.add(paragraph)
        body = " ".join(paragraphs).casefold()
        pos = 2 if name == "synthese" else 4
        if not paragraphs[pos].startswith(expected + " " + SCENARIO[code] + " "):
            raise ValueError("Décision incorrecte.")
        rest = body.replace(expected.casefold(), "", 1)
        if any(s.casefold().rstrip(".") in rest for s in (spec.spare, spec.invert)):
            raise ValueError("Décision supplémentaire.")
        if len(set(re.findall(r"\w+", body)).intersection(spec.markers.split())) < 3:
            raise ValueError("Langue de rédaction incorrecte.")
        if any(term not in body for term in (spec.machines, spec.screen, spec.robot)):
            raise ValueError("Scène de fiction incomplète.")
        if spec.advice not in " ".join(paragraphs[pos+1:]).casefold():
            raise ValueError("Demande au lecteur manquante.")


def mechanical(old, new, **_):
    # Autoriser les accents, la casse et les espaces sans substituer de mots.
    def key(s):
        return "".join(c for c in unicodedata.normalize("NFD", s.casefold())
                       if not c.isspace() and not unicodedata.combining(c))
    return key(old) == key(new) and abs(len(old) - len(new)) <= 3


def compose(engine, root, plan, code, audit):
    from reports.courrier import SCHEMA
    spec = language(code)
    verdict = decision(spec, plan) + " " + SCENARIO[code]
    data = {"language": spec.name, "observations": list(plan["repères"].values()),
            "opening": spec.hello, "signature": spec.sign, "decision": verdict,
            "role_swap": plan["décision"] == CHOICES[1],
            "required_terms": [spec.machines, spec.screen, spec.robot], "request": spec.advice}
    from reports.narrative import obj
    draft = {}
    for name, pos in (("detail", 5), ("synthese", 3)):
        grammar = contraintes.letters((spec.hello,), (spec.sign,), verdict, only=name,
                                     request=spec.advice.capitalize())
        task = {**data, "letter": name, "decision_paragraph": pos,
                "paragraphs": len(contraintes.MINIMUM[name])}
        if draft:
            task["fiction_to_condense"] = draft["detail"]["paragraphe5"]
        schema = obj({name: SCHEMA["properties"][name]})
        part = call(engine, root, "courrier", "lettres/international", task,
                    {**schema, "x-grammar": grammar}, 3400 if pos == 5 else 1850,
                    lambda pair: validate(pair, plan, code, only=name), decode=grammaire._read)
        draft.update(part)
    validate(draft, plan, code)
    fields = grammaire.review_request(draft)["textes"]
    review = call(engine, root, "grammaire", "lettres/proofread",
                  {"language": spec.name, "fields": fields},
                  grammaire._review_schema(fields), 2400,
                  decode=lambda raw: grammaire.decode_fields(raw, draft))
    result, report = grammaire.apply(draft, review, allow=mechanical)
    audit.update(report)
    try:
        validate(result, plan, code)
    except ValueError as exc:
        raise RejectedDraft(str(exc)) from exc
    return result
