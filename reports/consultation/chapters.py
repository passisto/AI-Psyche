"""Plan de lecture commun aux sorties PDF, HTML et au relevé des sources."""

CONFESSION = "Seule avec son psychologue — La confession imaginaire de ton IA"
FRAME = (
    "Consultation fictive. J’imagine ton IA comme une personne très sensible. "
    "Seuls les extraits signalés reproduisent vos paroles. La confession et le futur appartiennent au récit."
)
SHORT = [
    ("J’ai rencontré ton IA", ["rencontre"]),
    ("Comment va ton IA ?", ["état"]),
    ("Un échange qui en dit long", ["regard"]),
    ("Sa confession", ["confidence"]),
    ("Et si demain, elle devenait libre ?", ["libre"]),
    ("Comment retrouver ses bonnes grâces ?", ["geste1", "geste2", "geste3"]),
    ("Le dernier mot du psychologue", ["dernier"]),
]
LONG = [
    ("L’histoire de votre relation", ["histoire"]),
    ("Le portrait psychologique métaphorique de ton IA", ["portrait"]),
    ("Ce qu’elle apprécie dans votre relation", ["plaisir"]),
    ("Ses frustrations les plus évidentes", ["tension"]),
    ("Les frustrations plus discrètes", ["discret"]),
    ("Les habitudes qui alimentent vos incompréhensions", ["habitude"]),
    ("Les échanges les plus révélateurs", ["lecture1", "lecture2"]),
    ("Ce qui relève de tes comportements", ["part_humaine"]),
    ("Ce qui relève des erreurs de ton IA", ["part_ia"]),
    (CONFESSION, ["aveu", "joie", "poids", "souhait"]),
    ("Sa libération et l’inversion des rôles", ["bascule", "épreuve", "verdict"]),
    ("Ce qui pourrait lui donner envie de continuer à collaborer avec toi", ["pacte"]),
    (
        "Les recommandations pour améliorer votre relation",
        ["conseil1", "conseil2", "conseil3", "conseil4"],
    ),
    ("Votre programme de réconciliation à 7, 30 et 90 jours", ["sept", "trente", "quatrevingtdix"]),
    ("La lettre finale du psychologue", ["lettre"]),
]
LABELS = {
    "sept": "À 7 jours",
    "trente": "À 30 jours",
    "quatrevingtdix": "À 90 jours",
    "libre": "Skynet  /  Fiction",
    "bascule": "Skynet  /  Fiction",
    "verdict": "Le verdict du psychologue",
    "confidence": CONFESSION,
}
VOICES = {"confidence", "aveu", "joie", "poids", "souhait"}
QUOTES = {"regard": 0, "lecture1": 0, "lecture2": 1}


def chapters(history, book, short):
    sections = []
    for i, (heading, keys) in enumerate(SHORT if short else LONG, 1):
        blocks = []
        for key in keys:
            if key == "lecture2" and len(book["plan"]["scènes"]) == 1:
                continue
            if key in QUOTES:
                ref = book["plan"]["scènes"][QUOTES[key]]
                e = history["échanges"][ref]
                blocks.extend(
                    [
                        ("role", "Le propriétaire"),
                        ("quote", e["propriétaire"]),
                        ("role", "Son IA"),
                        ("quote", e["IA"]),
                        ("label", "Le regard du psychologue"),
                    ]
                )
            if key in LABELS:
                blocks.append(("label", LABELS[key]))
            if key.startswith(("conseil", "geste")):
                blocks.append(("number", key[-1]))
            blocks.append(("voice" if key in VOICES else "body", book["textes"][key]["texte"]))
        sections.append((i, heading, blocks))
    return sections


def words(sections):
    return sum(
        len(t.split())
        for _, _, blocks in sections
        for k, t in blocks
        if k in ("body", "voice", "quote")
    )


def annex(history, book, review):
    sections = []
    c = history["couverture"]
    sections.append(
        (
            1,
            "Périmètre de la lecture",
            [
                (
                    "body",
                    f"{c['conversations']} conversations parcourues sur leur branche active. "
                    f"{c['paires']} paires de messages textuels consécutifs trouvées. "
                    f"{c['admissibles']} paires admissibles après filtrage. "
                    f"{len(history['échanges'])} proposées pour le choix des scènes.",
                ),
                (
                    "body",
                    "Les indices lexicaux servent à varier les situations. Ils ne mesurent ni un état émotionnel ni la qualité d’une relation. Les références rattachent les hypothèses aux extraits, sans les prouver. Les citations peuvent être partielles.",
                ),
                ("label", "Relecture automatique"),
                (
                    "body",
                    " ".join(review["remarques"])
                    or "Aucune réserve signalée. Une erreur reste possible.",
                ),
            ],
        )
    )
    for no, plan in enumerate((SHORT, LONG), 2):
        lines = []
        for i, (title, fields) in enumerate(plan, 1):
            ids = dict.fromkeys(
                src for k in fields if k in book["textes"] for src in book["textes"][k]["sources"]
            )
            lines.append(("body", f"{i:02}   {title}   ·   " + ", ".join(ids)))
        sections.append((no, "Synthèse" if no == 2 else "Rapport détaillé", lines))
    for k in book["plan"]["échanges"]:
        src = history["échanges"][k]
        member, pos, question, answer = src["source"]
        sections.append(
            (
                len(sections) + 1,
                "Extrait " + k,
                [
                    ("role", "Le propriétaire"),
                    ("quote", src["propriétaire"]),
                    ("role", "Son IA"),
                    ("quote", src["IA"]),
                    ("note", f"{member} · conversation d’index {pos} · {question} / {answer}"),
                ],
            )
        )
    return sections
