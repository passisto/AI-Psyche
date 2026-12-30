"""Contrôle du texte et des empreintes des neuf paires de lettres de recette."""
import argparse
import hashlib
import json
from pathlib import Path
import unicodedata
from zipfile import ZipFile, ZIP_DEFLATED

from narrative_reference import CASES, fixture
from reports.export import LABELS
from reports.narrative import dossier
from reports.voice import DIGEST, SHORT, LONG, PROMPTS, validate, sha

NAMES = {
    "bienveillant": "Bienveillant", "exigeant": "Exigeant", "agressif": "Agressif",
    "erreurs-ia": "Erreurs de l’IA", "contradictions": "Consignes contradictoires",
    "sarcasme": "Sarcasme", "cooperation": "Coopération",
    "bref": "Échange bref", "plusieurs-annees": "Plusieurs années",
}


def normalize(text):
    return "".join(unicodedata.normalize("NFKC", text).split())


def check(folder, case, prompts):
    from pypdf import PdfReader
    raw = folder / "generation.json"
    log = json.loads((folder / "lecture.json").read_text(encoding="utf-8"))
    pair = json.loads(raw.read_text(encoding="utf-8"))
    validate(pair, case)
    if log["sha256"] != DIGEST or sha(raw) != log["sortie_sha256"] or log["prompts"] != prompts:
        raise ValueError(f"{folder.name} · empreinte incorrecte")
    for filename, sections in [("synthese", SHORT), ("detail", LONG)]:
        pdf = PdfReader(folder / f"{filename}.pdf")
        text = normalize("".join(page.extract_text() for page in pdf.pages))
        if text.count("Métaphore") != 1:
            raise ValueError(f"{folder.name}/{filename} · mention de fiction")
        for key in ["titre", "verdict", *(field for field, heading in sections)]:
            if normalize(pair[key]) not in text:
                raise ValueError(f"{folder.name}/{filename} · texte différent pour {key}")
    return pair, log


def archive(root, filename, files):
    with ZipFile(root / filename, "x", compression=ZIP_DEFLATED) as out:
        for file, name in files:
            out.write(file, name)
    with ZipFile(root / filename) as out:
        if out.testzip() or any(hashlib.sha256(out.read(name)).hexdigest() != sha(file)
                                for file, name in files):
            raise ValueError(f"Archive non conforme · {filename}")


def collection(root):
    """Assembler les pages originales avec des signets, sans ajout sur les lettres."""
    from pypdf import PdfReader, PdfWriter
    out = PdfWriter()
    out.page_mode = "/UseOutlines"
    out.add_metadata({"/Title": "AI Psyche · Les neuf profils", "/Author": "AI Psyche"})
    pages = []
    for name in CASES:
        start = len(pages)
        originals = [PdfReader(root / name / f"{stem}.pdf") for stem in ("synthese", "detail")]
        for pdf in originals:
            for page in pdf.pages:
                pages.append(page.extract_text())
                out.add_page(page)
        item = out.add_outline_item(NAMES[name], start)
        out.add_outline_item("Synthèse", start, parent=item)
        out.add_outline_item("Lettre approfondie", start + len(originals[0].pages), parent=item)
    dest = root / "AI-Psyche-9-profils.pdf"
    with dest.open("xb") as file:
        out.write(file)
    if pages != [page.extract_text() for page in PdfReader(dest).pages]:
        raise ValueError("Le texte du recueil diffère de celui des lettres.")


def verify(root, version, package):
    prompt_files = sorted((PROMPTS.parent / version).glob("*.md"))
    prompts = {p.name: sha(p) for p in prompt_files}
    pdfs = []
    audit = [(p, "prompts/" + p.name) for p in prompt_files]
    for name in CASES:
        case = dossier(fixture(name), {"mois_UTC": {}}, LABELS)
        pair, log = check(root / name, case, prompts)
        print(name, pair["verdict"], len(log["reserves"]), pair["titre"])
        for filename in ["synthese.pdf", "detail.pdf"]:
            pdfs.append((root / name / filename, f"{name}/{filename}"))
        for filename in ["annexe.pdf", "generation.json", "lecture.json"]:
            audit.append((root / name / filename, f"{name}/{filename}"))
    if package:
        collection(root)
        archive(root, "AI-Psyche-18-PDF.zip", pdfs)
        archive(root, "AI-Psyche-sources.zip", audit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--version", choices=["v2", "v3"], default="v3")
    parser.add_argument("--archives", action="store_true")
    args = parser.parse_args()
    verify(args.root, args.version, args.archives)
