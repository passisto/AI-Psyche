"""Recette en lecture seule. Rejouer les étapes validées sans appel au modèle."""

import argparse
import json
from pathlib import Path

from reports.consultation.chapters import annex, chapters, words
from reports.consultation.history import read
from reports.consultation.render import html, verify_pdf
from reports.consultation.writer import audit, check_sources, compose


class OfflineReplay:
    def infer(self, prompt, *args, **kwargs):
        raise ValueError(f"Trace manquante pour {prompt}. Relecture impossible.")


def verify_delivery(source, destination, work):
    packet = json.loads((destination / "consultation.json").read_bytes())
    history = read(source)
    if (
        packet["historique"] != history
        or json.loads((work / "historique.json").read_bytes()) != history
    ):
        raise ValueError("Origine des échanges différente.")
    engine = OfflineReplay()
    book = compose(engine, work, history)
    check_sources(history, book)
    review = audit(engine, work, history, book)
    if review["bloquants"] or packet != {"historique": history, **book, "relecture": review}:
        raise ValueError("Les textes ou les réserves ne correspondent pas aux étapes validées.")
    for name, title, sections in (
        ("synthese", "La consultation en bref", chapters(history, book, True)),
        ("detail", "Dans le cabinet du psychologue", chapters(history, book, False)),
        ("annexe", "Les sources de la consultation", annex(history, book, review)),
    ):
        if (destination / (name + ".html")).read_text() != html(title, sections, name == "annexe"):
            raise ValueError("HTML modifié.")
        verify_pdf(destination / (name + ".pdf"), sections)
        print(name, len(sections), "chapitres", words(sections), "mots")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("travail", type=Path)
    args = parser.parse_args()
    verify_delivery(args.archive, args.destination, args.travail)
