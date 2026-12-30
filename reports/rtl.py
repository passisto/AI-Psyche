"""Composition arabe ligne par ligne, sans modification de la lettre source."""
from functools import lru_cache


@lru_cache(maxsize=1)
def reshaper():
    from arabic_reshaper import ArabicReshaper
    return ArabicReshaper(configuration={"delete_harakat": False, "shift_harakat_position": True,
                                         "support_ligatures": False})


def visual(text):
    from bidi.algorithm import get_display
    return get_display(reshaper().reshape(text), base_dir="R")


class ArabicParagraph:
    def __init__(self, text, style):
        self.text = text
        self.style = style

    def wrap(self, width, room):
        from reportlab.pdfbase.pdfmetrics import getFont
        font = getFont(self.style.fontName)
        self.width, self.lines = width, []
        # Mesurer après mise en forme. Un retour à la ligne change les jonctions.
        line = ""
        for word in self.text.split():
            candidate = (line + " " + word).lstrip()
            if font.stringWidth(visual(candidate), self.style.fontSize) > width:
                self.lines.append(visual(line))
                line = word
            else:
                line = candidate
        self.lines.append(visual(line))
        for line in self.lines:
            if not line or font.stringWidth(line, self.style.fontSize) > width or any(
                    ord(char) not in font.face.charWidths for char in line):
                raise ValueError("Police ou largeur incompatible avec la ligne arabe.")
        return width, len(self.lines) * self.style.leading

    def drawOn(self, canvas, x, y):
        canvas.saveState()
        canvas.setFont(self.style.fontName, self.style.fontSize)
        canvas.setFillColor(self.style.textColor)
        for i, line in enumerate(reversed(self.lines)):
            baseline = y + i * self.style.leading + self.style.fontSize * .28
            if self.style.name == "signature":
                canvas.drawString(x, baseline, line)
            else:
                canvas.drawRightString(x + self.width, baseline, line)
        canvas.restoreState()
