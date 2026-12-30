"""Mise en page adaptative des lettres, sans modification de leur contenu."""
from html import escape


def render(doc, path):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, SimpleDocTemplate, PageBreak

    width, height = A4
    margin = 63
    available = width - 2 * margin - 12
    room = height - 157
    ink = colors.HexColor("#183035")
    green = colors.HexColor("#155d56")
    copper = colors.HexColor("#8A4524")
    pale = colors.HexColor("#C4D5CE")

    def furniture(canvas, page):
        canvas.saveState()
        canvas.setStrokeColor(pale)
        canvas.setLineWidth(0.65)
        canvas.line(margin, height-52, width-margin, height-52)
        canvas.line(margin, 48, width-margin, 48)
        canvas.setFillColor(green)
        canvas.setFont("PsycheBold", 10)
        canvas.drawString(margin, height-40, "AI PSYCHE")
        canvas.setFont("PsycheText", 10)
        canvas.drawRightString(width-margin, height-40, doc.folio)
        canvas.setFont("PsycheSerif", 9)
        if doc.subtitle and canvas.stringWidth(doc.title, "PsycheSerif", 9) < available - 30:
            canvas.drawString(margin, 31, doc.title)
        canvas.drawRightString(width-margin, 31, f"{page.page:02d}")
        canvas.restoreState()

    def paragraph(text, font, size, leading, color, after, keep=False):
        style = ParagraphStyle("letter", fontName=font, fontSize=size, leading=leading,
                               textColor=color, spaceAfter=after, keepWithNext=keep,
                               allowOrphans=False, allowWidows=False)
        return Paragraph(escape(text).replace("\n", "<br/>"), style)

    def layout(size):
        blocks = [[paragraph(doc.title, "PsycheSerif", 30, 36, ink, 15, True),
                   paragraph(doc.blocks[0][1], "PsycheSerif", 21, 28, copper, 23, True)]]
        if doc.subtitle:
            blocks[0].insert(0, paragraph(doc.subtitle, "PsycheBold", 10, 14, copper, 10, True))
        for kind, text, _, _ in doc.blocks[1:]:
            if kind == "h2":
                blocks.append([paragraph(text, "PsycheBold", size + 0.5, size*1.35, green, 6, True)])
            else:
                blocks[-1].append(paragraph(text, "PsycheSerif", size, size*1.48, ink, size*1.4))
        heights = [sum(p.wrap(available, room)[1]+p.getSpaceAfter() for p in group) for group in blocks]
        return blocks, heights

    # Conserver chaque section sur une seule page quand le texte le permet.
    for size in (14, 13.5, 13, 12.5, 12, 11.5):
        sections, lengths = layout(size)
        if sum(lengths) <= room:
            split = None
            break
    else:
        for size in (14, 13.5, 13, 12.5, 12, 11.5):
            sections, lengths = layout(size)
            split = min(range(2, len(lengths)), key=lambda i: abs(sum(lengths[:i])-sum(lengths[i:])))
            if max(sum(lengths[:split]), sum(lengths[split:])) <= room:
                break
        else:
            split = None  # Les textes très longs restent paginés par ReportLab.
    flow = []
    for i, group in enumerate(sections):
        if i == split:
            flow.append(PageBreak())
        flow.extend(group)
    pdf = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=margin, rightMargin=margin,
                            topMargin=74, bottomMargin=65, title=doc.title, author="AI Psyche")
    pdf.build(flow, onFirstPage=furniture, onLaterPages=furniture)
