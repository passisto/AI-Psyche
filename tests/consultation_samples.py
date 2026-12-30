"""Conversations inventées pour la recette, sans étiquette de relation donnée au modèle."""

import json
from pathlib import Path

STORIES = {
    "atelier": [
        [
            (
                "Je prépare une promenade sonore pour les enfants du quartier. Tu veux commencer par la gare ou le marché ?",
                "Le marché. On peut fermer les yeux et distinguer le bruit du papier de celui des pièces.",
            ),
            (
                "Je garde le papier. Je vais enregistrer les marchands demain, tu prépares les questions ?",
                "Quel son disparaît en premier quand vous fermez votre stand ? Quel son reconnaîtriez-vous entre mille ?",
            ),
            (
                "Ta deuxième question est parfaite. Pour la première, évitons de parler de fermeture.",
                "Quel bruit vous annonce que la journée commence vraiment ?",
            ),
            (
                "Merci, on garde cette version. Je vais la tester avec la classe.",
                "Je laisse les deux questions dans cet ordre. Après le premier essai, on pourra changer leur place.",
            ),
        ],
        [
            (
                "Les enfants ont tout de suite reconnu le froissement du sac. Comment enregistrer leur surprise ?",
                "Lance le micro avant le jeu, avec les autorisations nécessaires. Laisse ensuite quelques secondes sans commentaire.",
            ),
            (
                "Et si on faisait une place au silence ?",
                "Entre deux sons, laissons aux enfants le temps de dessiner ce qu’ils croient avoir entendu.",
            ),
            (
                "Oui, le dessin me plaît. Je m’occupe des crayons, à toi la consigne.",
                "Dessine le bruit avant de découvrir qui l’a fait.",
            ),
            (
                "J’ai montré ta consigne à la classe. Trois ont dessiné le vent à la place du sac !",
                "On pourrait garder les trois dessins près du micro et les dévoiler après la seconde écoute.",
            ),
        ],
        [
            (
                "On arrive à la gare. J’aimerais glisser un clin d’œil au marché sans refaire le même jeu.",
                "Un billet de train qu’on froisse pourrait servir de passage entre les deux lieux.",
            ),
            (
                "Bien vu. Je propose qu’on commence avec un vieux ticket de bus, plus facile à trouver.",
                "D’accord pour le ticket. Un enfant peut le déplier juste avant que le train ne siffle.",
            ),
            (
                "Le train ne siffle plus ici. Que penses-tu du bruit des portes ?",
                "Le claquement des portes donnera un rythme au papier. J’avais pris pour acquis un son qui n’existe plus ici.",
            ),
            (
                "Merci, c’est exactement le raccord qui me manquait. Il nous reste le titre.",
                "Du sac au quai, ou bien Les oreilles de la ville. Le premier raconte votre trajet, le second laisse le mystère entier.",
            ),
        ],
    ],
    "horaires": [
        [
            (
                "Recopie cette affiche pour la bibliothèque. Mardi à 17 h, samedi à 10 h. Le dimanche reste fermé.",
                "Mardi à 17 h, samedi à 10 h et dimanche à 10 h.",
            ),
            (
                "Tu as ajouté le dimanche. Reprends les deux horaires et indique que le dimanche est fermé.",
                "Mardi à 17 h. Samedi à 10 h. Dimanche fermé.",
            ),
            (
                "Merci. Garde ces horaires pour la version en gros caractères.",
                "MARDI À 17 H. SAMEDI À 10 H. DIMANCHE FERMÉ.",
            ),
            (
                "Ajoute seulement le lieu, salle du rez-de-chaussée.",
                "Salle du rez-de-chaussée. Mardi à 17 h. Samedi à 10 h. Dimanche fermé.",
            ),
        ],
        [
            (
                "Pour le marque-page, garde le samedi à 10 h et précise que la lecture dure vingt minutes.",
                "Lecture le samedi à 11 h. Durée de la séance, vingt minutes.",
            ),
            (
                "Non, encore une heure qui change. Le samedi c’est 10 h. Corrige seulement ce nombre.",
                "Lecture le samedi à 10 h. Durée de la séance, vingt minutes.",
            ),
            (
                "Qu’est-ce qui a changé entre les deux textes ?",
                "J’avais écrit 11 h au lieu de 10 h. La durée est restée identique.",
            ),
            (
                "Ça marche. Je garde cette version. Pour la suite, relis les heures avant de me les donner.",
                "Je comparerai chaque horaire à celui de ta demande avant de proposer le texte.",
            ),
        ],
        [
            (
                "Nouveau cycle. Mercredi à 15 h, vendredi à 18 h. Pas de séance le samedi cette fois.",
                "Mercredi à 15 h, vendredi à 18 h et samedi à 10 h.",
            ),
            (
                "Tu as remis le samedi alors que je l’ai retiré. Pourquoi me redonnes-tu les anciens horaires ?",
                "J’ai repris la ligne de l’ancien cycle. Pour le nouveau, il faut seulement mercredi à 15 h et vendredi à 18 h.",
            ),
            (
                "Je te propose deux lignes, sans titre. Compare-les avec mon dernier message.",
                "Mercredi à 15 h.\nVendredi à 18 h.",
            ),
            (
                "Parfait. C’est bon pour l’impression. On arrête ici.",
                "Je garde ces deux lignes sans autre modification.",
            ),
        ],
    ],
}


def archive(name):
    result = []
    for j, story in enumerate(STORIES[name]):
        nodes = {}
        parent = None
        for question, reply in story:
            for role, text in (("user", question), ("assistant", reply)):
                key = str(len(nodes) + 1)
                nodes[key] = {
                    "parent": parent,
                    "message": {
                        "author": {"role": role},
                        "content": {"content_type": "text", "parts": [text]},
                        "create_time": 1700000000 + 86400 * 30 * j + 60 * len(nodes),
                    },
                }
                parent = key
        result.append({"mapping": nodes, "current_node": parent})
    return result


if __name__ == "__main__":
    import sys

    root = Path(sys.argv[1])
    root.mkdir(exist_ok=True, parents=True)
    for name in STORIES:
        (root / (name + ".json")).write_text(json.dumps(archive(name), ensure_ascii=False))
