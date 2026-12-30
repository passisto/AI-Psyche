"""Composition des carnets. Aucun passage du modèle n’est réécrit ici."""

import unicodedata
from functools import lru_cache
from html import escape
from pathlib import Path

from .chapters import FRAME


def html(label, sections, appendix=False):
    style = """body{max-width:45rem;margin:auto;padding:2rem 5%;font:19px/1.6 Georgia,serif;color:#203638}
    header,h1,h2{color:#15574f}header,.label,.role,.note,.number{font:600 .85rem/1.5 system-ui;color:#89462a}
    h1,h2{font-weight:normal;line-height:1.2}h2{margin-top:2rem}p{white-space:pre-wrap;overflow-wrap:anywhere}
    .quote,.voice{border-left:2px solid #b6754d;padding:.25rem 1.5rem;margin:.5rem 0 1.3rem}.voice{font-style:italic;color:#15574f}
    .number{float:left;margin-right:1rem}.role,.label{margin-bottom:0}section{break-inside:avoid}
    @media print{body{font-size:11pt}}"""
    content = [
        '<!doctype html><html lang="fr"><head><meta charset="utf-8">',
        "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'\">",
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>AI Psyche · {escape(label)}</title><style>{style}</style></head><body>",
        f"<header>AI PSYCHE &nbsp; / &nbsp; CONSULTATION PRIVÉE</header><h1>{escape(label)}</h1>",
    ]
    if not appendix:
        content.append(f'<p class="note">{FRAME}</p>')
    for i, heading, blocks in sections:
        content.append(f"<section><h2>{i:02} &nbsp; {escape(heading)}</h2>")
        content.extend(f'<p class="{kind}">{escape(text)}</p>' for kind, text in blocks)
        content.append("</section>")
    return "".join(content) + "</body></html>"


def pdf(path, label, sections, appendix=False, *, frame=FRAME):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.platypus import Paragraph

    fonts = Path(__file__).resolve().parents[2] / "fonts"
    if fonts.is_dir():
        names = ("DejaVuSerif", "DejaVuSerif-Italic", "DejaVuSans-Bold", "DejaVuSans")
    else:
        fonts = Path("/System/Library/Fonts/Supplemental")
        names = ("Georgia", "Georgia Italic", "Arial Bold", "Arial Unicode")
    for font, name in zip(("Livre", "Confidence", "Repere", "Source"), names):
        pdfmetrics.registerFont(TTFont(font, str(fonts / (name + ".ttf"))))
    W, H = A4
    margin = 60
    width = W - 2 * margin
    room = H - 140
    ink, green, rust, line = map(colors.HexColor, ("#233736", "#15574F", "#924925", "#C5D6CE"))
    canvas = Canvas(str(path), pagesize=A4)
    canvas.setTitle("AI Psyche · " + label)
    canvas.setAuthor("AI Psyche")

    def blocks(size):
        styles = {
            "heading": ("Livre", size + 6, green, 28, 16, 9),
            "body": ("Livre", size, ink, 0, 1, 9),
            "voice": ("Confidence", size + 0.4, green, 20, 2, 9),
            "quote": ("Source", size - 0.15, ink, 18, 0, 8),
            "role": ("Repere", 9.6, rust, 18, 4, 3),
            "label": ("Repere", 10, rust, 0, 5, 4),
            "note": ("Source", 9, green, 0, 2, 10),
        }

        def block(kind, text, number=None):
            font, points, color, offset, before, after = styles[kind]
            if number and kind == "body":
                offset = 24
            if kind == "heading" and number == 1:
                before = 0
            style = ParagraphStyle(
                kind,
                fontName=font,
                fontSize=points,
                textColor=color,
                leading=points * (1.19 if kind == "heading" else 1.42),
                splitLongWords=True,
            )
            para = Paragraph(escape(text).replace("\n", "<br/>"), style)
            _, height = para.wrap(width - offset, room)
            return kind, para, number, offset, before, after, height

        units = []
        for i, title, content in sections:
            pending = [block("heading", title, i)]
            if i == 1 and not appendix:
                pending.insert(0, block("note", frame))
            number = None
            for kind, text in content:
                if kind == "number":
                    number = text
                    continue
                pending.append(block(kind, text, number))
                number = None
                if kind in ("body", "voice", "note"):
                    units.append(pending)
                    pending = []
            if pending:
                units.append(pending)
        return units

    def paginate(units):
        heights = [sum(b[4] + b[5] + b[6] for b in unit) for unit in units]

        @lru_cache(None)
        def plan(start):
            if start == len(units):
                return 0, []
            height = 0
            best = (float("inf"), [])
            for j in range(start, len(units)):
                height += heights[j]
                if height > room:
                    break
                score, pages = plan(j + 1)
                penalty = 0 if j + 1 == len(units) or units[j + 1][0][0] == "heading" else 0.28
                score += 1 + ((room - height) / room) ** 2 + penalty
                if score < best[0]:
                    best = score, [(start, j + 1)] + pages
            return best

        return plan(0)

    options = []
    for size in [10.5, 10, 9.5] if appendix else [12.5, 12, 11.5, 11, 10.5]:
        units = blocks(size)
        score, pages = paginate(units)
        if pages:
            options.append((score + (0.22 * (12.5 - size) * len(pages)), units, pages))
    if not options:
        raise ValueError("Un passage est trop long pour tenir sur une page.")
    _, units, pages = min(options, key=lambda o: o[0])
    for page, (left, right) in enumerate(pages, 1):
        canvas.setStrokeColor(line)
        canvas.setLineWidth(0.7)
        canvas.line(margin, H - 52, W - margin, H - 52)
        canvas.line(margin, 47, W - margin, 47)
        canvas.setFillColor(green)
        canvas.setFont("Repere", 10)
        canvas.drawString(margin, H - 40, "AI   PSYCHE")
        canvas.setFont("Livre", 10)
        canvas.drawRightString(W - margin, H - 40, label)
        canvas.setFont("Source", 9)
        canvas.drawString(
            margin,
            29,
            ("Consultation privée   /   " if frame == FRAME else "Lettre privée   /   ")
            + ("Sources et traçabilité" if appendix else "Récit de fiction"),
        )
        canvas.drawRightString(W - margin, 29, f"{page:02}   /   {len(pages):02}")
        y = H - 69
        for unit in units[left:right]:
            for kind, p, num, offset, before, after, height in unit:
                y -= before
                if kind == "heading":
                    anchor = "chapitre-" + str(num)
                    canvas.bookmarkHorizontalAbsolute(anchor, y + 10)
                    canvas.addOutlineEntry(sections[num - 1][1], anchor)
                    canvas.setFillColor(rust)
                    canvas.setFont("Repere", 10)
                    canvas.drawString(margin, y - 14, f"{num:02}")
                elif num:
                    canvas.setFillColor(rust)
                    canvas.setFont("Repere", 10)
                    canvas.drawString(margin, y - 12, num + ".")
                if kind in ("voice", "quote"):
                    canvas.setStrokeColor(rust if kind == "voice" else line)
                    canvas.setLineWidth(1.3)
                    canvas.line(margin + 3, y - 2, margin + 3, y - height + 2)
                y -= height
                p.drawOn(canvas, margin + offset, y)
                y -= after
        canvas.showPage()
    canvas.save()


def verify_pdf(path, sections):
    from pypdf import PdfReader

    def normal(s):
        return "".join(unicodedata.normalize("NFKC", s).split())

    pages = PdfReader(path).pages
    text = normal("".join(p.extract_text() for p in pages))
    for i, title, blocks in sections:
        for passage in [title] + [s for k, s in blocks if k != "number"]:
            if normal(passage) not in text:
                raise ValueError(f"{path.name} · passage non reproduit au chapitre {i}")
