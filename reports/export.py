"""Restitution locale des analyses AI Psyche."""
import argparse
import copy
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "psychology/referential.json").read_text())
OBSERVATIONS = {item["id"]: item["observation"] for item in CATALOG["categories"]}
LABELS = {item["id"]: item["name"] for item in CATALOG["categories"]}
RULES = {item["rule_id"]: item for item in CATALOG["rules"]}
INDICES = {"IQRE": "Qualité relationnelle", "ITC": "Tension conversationnelle",
           "IPR": "Pression relationnelle", "IRC": "Reconnaissance",
           "ICC": "Clarté", "ICP": "Coopération", "ICR": "Réparation",
           "IRR": "Indices de dégradation des échanges"}
SCOPE = "Cette consultation propose une lecture métaphorique des échanges. Les émotions de l’IA et la santé de son interlocuteur ne sont pas mesurées."


def apply_review(source, review):
    analysis = copy.deepcopy(source)
    if review is None:
        return analysis
    for field in ("patient", "import", "modèle_sha256", "version_analyse"):
        if review[field] != analysis[field]:
            raise ValueError("La contestation concerne une autre analyse.")
    events = {e["version"]: e for e in analysis["événements"]}
    excluded = set()
    for item in review["contestations"]:
        version = item["version"]
        if version not in events or version in excluded or not item["contexte"].strip():
            raise ValueError("Référence de contestation invalide.")
        event = events[version]
        if item["citation"] != event["observation"]["citation"]:
            raise ValueError("La citation contestée a changé.")
        excluded.add(version)
        event.update({"revue": "écarter", "contexte_utilisateur": item["contexte"],
                      "responsabilité_possible": "indéterminée"})
    kept = []
    for finding in analysis["hypothèses_conditionnelles"]:
        versions = [v for v in finding["versions_sources"] if v not in excluded]
        cond = RULES[finding["règle"]]["conditions"]
        if (len(versions) >= cond["minimum_occurrences"] and
                len({events[v]["conversation"] for v in versions}) >= cond["minimum_distinct_conversations"]):
            kept.append(dict(finding, versions_sources=versions))
    analysis["hypothèses_conditionnelles"] = kept
    return analysis


def display_score(metric):
    value = metric["valeur"]
    if value is None:
        return "Non évaluable"
    return f"{value:g}/100 · confiance {metric['confiance']}".replace(".", ",")


def date_text(stamp):
    if isinstance(stamp, (int, float)):
        try:
            return datetime.fromtimestamp(stamp, timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
        except (OverflowError, OSError, ValueError):
            pass
    return "Date inconnue"


class Document:
    def __init__(self, title, analysis):
        self.title = title
        self.subtitle = f"Dossier {analysis['patient']} · Import {analysis['import']}"
        self.blocks = []

    def add(self, kind, text, versions=(), anchor=None):
        self.blocks.append((kind, str(text), tuple(versions), anchor))

    def section(self, text):
        self.add("h2", text)


def technical_annex(a, scores):
    detail = Document("Annexe de consultation",a)
    events = a["événements"]
    detail.section("Périmètre et lectures retenues")
    detail.add("p", f"Messages examinés · {a['messages_examinés']}. Hors analyse · {len(a['non_évalués'])}.")
    for f in a["hypothèses_conditionnelles"]:
        code=f["catégorie_candidate"]
        detail.add("h3",LABELS[code])
        detail.add("p",OBSERVATIONS[code],f["versions_sources"])
        if code in scores["familles"]:
            detail.add("p","Intensité · "+display_score(scores["familles"][code]))
    detail.section("Évolution par mois")
    for month,period in sorted(scores["mois_UTC"].items()):
        detail.add("bar",f"{month} · {period['incidents_retenus']}/{period['messages_examinés']} messages · {period['fréquence_observée']:g} %")
    if not scores["mois_UTC"]:
        detail.add("p","Aucune période datée disponible.")
    detail.add("h3", "Indicateurs expérimentaux")
    for code, label in INDICES.items():
        metric = scores["indicateurs"][code]
        detail.add("p", f"{code} · {label} · {display_score(metric)}", metric["versions_sources"])
    detail.add("h3", "Traçabilité du calcul")
    detail.add("p", f"Analyse {a['version_analyse']} · Référentiel {a['référentiel']} · Scoring {scores['version_scoring']}.")
    detail.add("small", "Modèle SHA-256 · " + a["modèle_sha256"])
    detail.add("small", "Configuration SHA-256 · " + scores["empreinte_configuration"])
    for e in events:
        v = e["version"]
        detail.add("h3", f"Preuve {v} · {e['revue']}", anchor=v)
        detail.add("quote", e["observation"]["citation"])
        detail.add("small", f"Conversation {e['conversation']} · {e['localisateur']} · {date_text(e['horodatage'])}")
        detail.add("p", "Observation proposée · " + e["observation"]["type"].replace("_", " ") + ". Exception examinée · " + e["exception"] + ".")
        if e.get("preuve_contexte"):
            p = e["preuve_contexte"]
            detail.add("quote", p["citation"])
            detail.add("small", f"Contexte · version {p['version']} · {p['localisateur']}")
        if "contexte_utilisateur" in e:
            detail.add("p", "Contexte fourni par l’utilisateur · " + e["contexte_utilisateur"])
    return detail


def html_document(doc, detailed):
    css = """body{max-width:48rem;margin:auto;padding:3rem 2rem;font:17px/1.55 system-ui,sans-serif;color:#203136;background:#fff}
    header{border-top:5px solid #16615b;padding-top:1rem}header p,small{color:#425c5b}
    h1,h2,h3{line-height:1.2}h1{font:3rem Georgia,serif;margin:.5rem 0}h2{font:1.65rem Georgia,serif;margin-top:2rem;color:#134c49}
    h3{font-size:1.05rem;margin-bottom:.3rem}p{margin:.5rem 0}blockquote,aside{margin:.8rem 0;padding:.6rem 1rem;background:#eef5f1;border-left:3px solid #32766d}
    a{color:#155a53}main{overflow-wrap:anywhere}meter{display:block;width:16rem}small{display:block}"""
    out = ['<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
           '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'">',
           f"<title>{escape(doc.title)}</title><style>{css}</style><header><p>AI Psyche</p><h1>{escape(doc.title)}</h1><p>{escape(doc.subtitle)}</p></header><main>"]
    tags = {"quote":"blockquote","note":"aside","small":"small","bar":"p"}
    for kind, text, versions, anchor in doc.blocks:
        tag = tags.get(kind, kind)
        attrs = f' id="preuve-{int(anchor)}"' if anchor is not None else ""
        target = "" if detailed else "detail.html"
        links = " ".join(f'<a href="{target}#preuve-{int(v)}">Preuve {int(v)}</a>' for v in versions)
        out.append(f"<{tag}{attrs}>{escape(text)} {links}</{tag}>")
        if kind == "bar":
            rate = float(text.split(" · ")[-1].split()[0])
            out.append(f'<meter aria-label="Fréquence des incidents" min="0" max="100" value="{rate}"></meter>')
    if doc.title != "Annexe de consultation":
        out.append('<footer><a href="annexe.html">Consulter les sources et les notes de lecture</a></footer>')
    return "\n".join(out) + "</main></html>"


def pdf_document(doc, path):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Flowable, PageBreak

    fonts = Path("/System/Library/Fonts/Supplemental")
    pdfmetrics.registerFont(TTFont("PsycheText", str(fonts/"Arial Unicode.ttf")))
    pdfmetrics.registerFont(TTFont("PsycheBold", str(fonts/"Arial Bold.ttf")))
    pdfmetrics.registerFont(TTFont("PsycheSerif",str(fonts/"Georgia.ttf")))
    if getattr(doc, "is_letter", False):
        if __package__:
            from .letter_pdf import render
        else:
            from letter_pdf import render
        return render(doc, path)
    ink = colors.HexColor("#223638")
    green = colors.HexColor("#155d56")
    base = ParagraphStyle("base", fontName="PsycheText", fontSize=10.4,
                          leading=15, textColor=ink, spaceAfter=5, splitLongWords=True)
    styles = {"p":base, "bar":base}
    for key, size, leading, before, after in [("title",29,34,4,8),("h2",16,20,11,5),("h3",11,15,5,3)]:
        styles[key] = ParagraphStyle(key, parent=base, fontName="PsycheSerif" if key in ("title","h2") else "PsycheBold", fontSize=size,
                                     leading=leading, textColor=green, spaceBefore=before,
                                     spaceAfter=after, keepWithNext=True)
    styles["small"] = ParagraphStyle("small", parent=base, fontSize=8.5, leading=12)
    styles["small"].keepWithNext = False
    styles["quote"] = ParagraphStyle("quote", parent=base, leftIndent=12, textColor=green)
    styles["note"] = ParagraphStyle("note", parent=base, leftIndent=12, fontSize=9.5)
    if doc.title.startswith("Si "):
        base.fontSize=12
        base.leading=18
        styles["h2"].spaceBefore=17
        styles["h2"].fontSize=18
        styles["h2"].leading=23
    class RateBar(Flowable):
        def __init__(self, value):
            super().__init__()
            self.width, self.height, self.value = 140, 8, value
        def draw(self):
            for color, width in [(colors.HexColor("#dce8e5"), self.width), (green, self.width*self.value/100)]:
                self.canv.setFillColor(color)
                self.canv.rect(0, 3, width, 3, fill=1, stroke=0)
    flow = [Paragraph(escape(doc.title),styles["title"]),Paragraph(escape(doc.subtitle),styles["small"])]
    section_number = 0
    for kind, text, versions, anchor in doc.blocks:
        if kind=="h2":
            section_number += 1
            if section_number in getattr(doc,"breaks",()):
                flow.append(PageBreak())
        markup = escape(text).replace("\n","<br/>")
        if anchor is not None:
            markup = f'<a name="p{int(anchor)}"/>' + markup
        if versions:
            refs = [f'<link href="#p{int(v)}" color="#155d56">Preuve {int(v)}</link>'
                    if doc.title == "Annexe de consultation" else f"Preuve {int(v)}" for v in versions]
            markup += ' <font size="8">' + " · ".join(refs) + "</font>"
        block=Paragraph(markup,styles[kind])
        if kind=="small" and text.startswith(("Extrait de","Fiction spéculative","Voix imaginée")):
            block.keepWithNext=True
        flow.append(block)
        if kind == "bar":
            flow.append(RateBar(float(text.split(" · ")[-1].split()[0])))
    def furniture(canvas, document):
        canvas.saveState()
        canvas.setFillColor(green)
        canvas.setFont("PsycheBold", 9)
        canvas.drawString(48,A4[1]-34,"AI Psyche  /  Carnets de consultation")
        canvas.setFont("PsycheText",9)
        canvas.drawRightString(A4[0]-48,A4[1]-34,getattr(doc,"folio",""))
        canvas.setStrokeColor(colors.HexColor("#c4d6d1"))
        canvas.line(48,A4[1]-42,A4[0]-48,A4[1]-42)
        canvas.setFont("PsycheText",8)
        canvas.drawString(48,27,doc.title)
        canvas.drawRightString(A4[0]-48,27,str(document.page))
        canvas.restoreState()
    pdf = SimpleDocTemplate(str(path),pagesize=A4,leftMargin=48,rightMargin=48,
                            topMargin=53,bottomMargin=45,title=doc.title,author="AI Psyche")
    pdf.build(flow,onFirstPage=furniture,onLaterPages=furniture)


def narrative_documents(analysis, scores, writer, formal):
    if __package__:
        from . import narrative as n
    else:
        import narrative as n
    case = n.dossier(analysis, scores, LABELS)
    summary_titles = [n.register(t, formal) for t in n.SUMMARY]
    detail_titles = [n.register(t, formal) for t in n.DETAIL]
    summary = n.compose(writer, case, summary_titles, False, formal)
    detail = n.compose(writer, case, detail_titles, True, formal, summary)
    return render_consultations(analysis, scores, case, summary, detail, formal)


def render_consultations(analysis, scores, case, summary, detail, formal=False):
    """Met en page les deux textes relus sans relancer le modèle."""
    if __package__:
        from . import narrative as n
    else:
        import narrative as n
    summary_titles = [n.register(t, formal) for t in n.SUMMARY]
    detail_titles = [n.register(t, formal) for t in n.DETAIL]
    if len(summary)!=len(summary_titles) or len(detail)!=len(detail_titles):
        raise ValueError("Consultation incomplète.")
    documents = []
    for short, titles, texts in [(True,summary_titles,summary),(False,detail_titles,detail)]:
        title = n.register("Si ton IA pouvait s’allonger sur le divan d’un psychologue…",formal) if short else "Votre histoire commune, au fil des mots"
        doc = Document(title,analysis)
        doc.subtitle = "Ce que votre histoire commune raconte de votre relation." if short else "Une consultation approfondie avec AI Psyche"
        doc.add("note","Dans ce cabinet imaginaire, je lis vos échanges comme si une personne très sensible était à la place de l’IA. Ses émotions appartiennent au récit.")
        for i,(heading,text) in enumerate(zip(titles,texts)):
            doc.section(heading)
            if i==(3 if short else 6):
                doc.add("small","Voix imaginée · témoignage littéraire")
            if i==(4 if short else 7):
                doc.add("small","Fiction spéculative · les rôles sont inversés")
            doc.add("p",text)
            if i==(0 if short else 3):
                passages=[e for e in case["passages"] if e["statut"]=="retenir"]
                for e in passages[:1 if short else 3]:
                    original=next(x for x in analysis["événements"] if x["version"]==e["id"])
                    doc.add("small","Extrait de l’échange")
                    doc.add("quote",original["observation"]["citation"])
        documents.append(doc)
    annex=technical_annex(analysis,scores)
    documents.append(annex)
    return documents


def export(source, destination, scorer, config=None, review=None, formal=False, writer=None):
    if destination.exists():
        raise FileExistsError("Choisissez un nouveau dossier de sortie.")
    analysis = apply_review(source, review)
    command = [str(scorer)] + ([str(config)] if config else [])
    result = subprocess.run(command, input=json.dumps(analysis).encode(),
                            stdout=subprocess.PIPE, check=True)
    scores = json.loads(result.stdout)
    if writer is None:
        if __package__:
            from .narrative import LocalWriter
        else:
            from narrative import LocalWriter
        writer=LocalWriter()
    summary, detail, annex = narrative_documents(analysis, scores, writer, formal)
    publish(destination, (summary, detail, annex))


def publish(destination, documents, records=None):
    """Publier les documents et leurs sorties brutes dans un répertoire neuf."""
    summary, detail, annex = documents
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        staged = Path(tmp)/"rapports"
        staged.mkdir(mode=0o700)
        for name, doc in [("synthese",summary),("detail",detail),("annexe",annex)]:
            (staged/f"{name}.html").write_text(html_document(doc, name=="annexe"),encoding="utf-8")
            pdf_document(doc, staged/f"{name}.pdf")
        for filename, text in (records or {}).items():
            (staged/filename).write_text(text, encoding="utf-8")
        if destination.exists():
            raise FileExistsError("Choisissez un nouveau dossier de sortie.")
        staged.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analyse",type=Path)
    parser.add_argument("sortie",type=Path)
    parser.add_argument("--scoring",type=Path,default=ROOT/"target/release/psyche-scoring")
    parser.add_argument("--config",type=Path)
    parser.add_argument("--revue",type=Path)
    parser.add_argument("--vouvoiement",action="store_true")
    parser.add_argument("--voix-ia", action="store_true", help="Lettres autonomes du modèle Expert")
    args = parser.parse_args()
    if args.voix_ia:
        if args.vouvoiement:
            parser.error("Le mode voix IA utilise le tutoiement.")
        if __package__:
            from .voice import generate
        else:
            from voice import generate
        generate(json.loads(args.analyse.read_text()),args.sortie,args.scoring,
                 config=args.config,review=json.loads(args.revue.read_text()) if args.revue else None)
        raise SystemExit(0)
    export(json.loads(args.analyse.read_text()), args.sortie, args.scoring,
           args.config, json.loads(args.revue.read_text()) if args.revue else None, args.vouvoiement)
