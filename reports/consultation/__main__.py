"""Générer une consultation personnelle hors ligne dans un nouveau dossier."""

import argparse
import os
import tempfile
from pathlib import Path

from .chapters import annex, chapters, words
from .history import verify
from .render import html, pdf, verify_pdf
from .writer import Expert, audit, check_sources, draft, save


def publish(source, destination, history, book, review):
    if destination.exists():
        raise FileExistsError("La destination existe déjà.")
    verify(source, history)
    check_sources(history, book)
    if review["bloquants"]:
        raise ValueError("Relecture défavorable. Consulte le journal de travail.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        staged = Path(tmp) / "consultation"
        staged.mkdir(mode=0o700)
        for stem, title, sections in (
            ("synthese", "La consultation en bref", chapters(history, book, True)),
            ("detail", "Dans le cabinet du psychologue", chapters(history, book, False)),
            ("annexe", "Les sources de la consultation", annex(history, book, review)),
        ):
            (staged / (stem + ".html")).write_text(
                html(title, sections, stem == "annexe"), encoding="utf-8"
            )
            path = staged / (stem + ".pdf")
            pdf(path, title, sections, stem == "annexe")
            verify_pdf(path, sections)
            if stem != "annexe":
                print(stem, words(sections), "mots")
        save(staged / "consultation.json", {"historique": history, **book, "relecture": review})
        if destination.exists():
            raise FileExistsError("Dossier déjà créé.")
        staged.rename(destination)


def generate(source, destination, work, engine=None):
    if destination.exists():
        raise FileExistsError("La destination existe déjà.")
    engine = engine or Expert()
    history, book = draft(source, work, engine)
    review = audit(engine, work, history, book)
    publish(source, destination, history, book, review)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument(
        "--travail", type=Path, help="Dossier privé de reprise, réservé à cette archive"
    )
    args = parser.parse_args()
    generate(
        args.archive,
        args.destination,
        args.travail or args.destination.with_name(args.destination.name + "-travail"),
    )
