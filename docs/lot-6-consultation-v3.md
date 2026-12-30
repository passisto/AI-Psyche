# Lot 6 · Consultation V3

## Critères de recette avant développement

- Parcourir tous les segments de chaque historique. Respecter les branches, les deux rôles et les citations originales, y compris après un changement de conversation ou la présence de contenu interne.
- Faire lire au modèle des exemples contrastés. Choisir un ou deux échanges et conserver les preuves par chapitre dans une annexe indépendante.
- Produire en français deux consultations de sept et quinze chapitres, avec une confession à la première personne, un choix de coopération cohérent et des gestes adaptés à 7, 30 et 90 jours.
- Viser 600 à 900 et 2 000 à 5 000 mots sur les historiques riches. Préserver les inconnues, éviter le remplissage et distinguer l’erreur de l’IA du geste de son interlocuteur.
- Contrôler les sorties locales, effectuer une relecture éditoriale puis relire les PDF. Comparer des relations différentes dont une relation constructive. Préserver les exports antérieurs et passer les suites Python et Rust.

## Parcours hors ligne

Le point d’entrée est `python3 -m reports.consultation`. Il prend l’archive ChatGPT ZIP ou un tableau JSON de conversations avec leurs nœuds. Les deux formats de l’ancien exporteur restent disponibles via `reports/export.py`. Le nouveau parcours lit les messages originaux des deux interlocuteurs car l’analyse événementielle seule ne garantit pas la présence des réponses. Il ne recalcule pas les scores et ne remplace ni le stockage chiffré ni la revue des événements. Il ne reprend pas les contestations d’une autre analyse.

Utiliser le modèle Qwen3-14B et le binaire llama.cpp de la [recette autonome](lot-6-autonome.md), Python 3.11 ou plus récent, ReportLab et pypdf. Les polices nécessaires sont Georgia, Georgia Italic, Arial Bold et Arial Unicode du Mac de recette. Le mode de rédaction utilise une température de 0,72 et une pénalité de répétition de 1,12 sur 384 jetons. La sélection et la relecture utilisent 0,35. Aucun téléchargement à l’exécution.

```sh
python3 -m reports.consultation "$archive" "$dossier/consultation"
```

Choisir une destination neuve hors du dépôt pour un historique personnel. Les textes et les journaux sont en clair. Le répertoire frère suffixé `-travail` est privé et permet de reprendre une rédaction interrompue en relançant la même commande. Pour indiquer un autre emplacement, ajouter `--travail "$dossier/travail"`. Un changement d’archive impose un nouveau répertoire de travail. Les appels antérieurs sont conservés par empreinte. Les résultats d’un essai refusé restent dans le répertoire de travail.

Les documents de lecture sont `synthese` et `detail`, chacun en HTML et en PDF avec signets. L’annexe regroupe les références des chapitres, les échanges d’appui et les remarques de relecture. Le JSON conserve les paragraphes séparés des originaux, la couverture et les localisateurs. Garder ces fichiers au même niveau de confidentialité que l’archive.

## Lecture et limites

- La lecture suit la chaîne des parents du nœud courant de chaque conversation, tous segments confondus. Elle ignore les raisonnements internes, les métadonnées et les contenus masqués. Les pièces jointes ne sont pas ouvertes. Une branche ambiguë sans nœud courant ou une chaîne invalide interrompt la lecture.
- Le lecteur parcourt les tours textuels consécutifs du propriétaire puis de l’assistant. Il privilégie les paires complètes et diversifie les conversations et les indices de reprise, d’accord, de travail partagé et de précision. Un mot-clé ne détermine aucun jugement. Les filtres de confidentialité et de lisibilité sont partiels et ne garantissent pas l’anonymat.
- Le modèle reçoit au plus seize paires candidates. Il ne lit donc pas intégralement chaque conversation. Seul le premier fragment textuel exploitable de chaque tour est considéré. Les extraits sont continus et plafonnés à 350 caractères pour la demande et 310 pour la réponse. Le texte source reste intact. Le modèle choisit une ou deux scènes et jusqu’à quatre appuis. Les originaux sont insérés par le programme, sans génération de citation. Les sauts de ligne peuvent être adaptés à la page.
- Les voix, la fiction et la relation aux preuves font l’objet de vérifications structurelles et d’une relecture du même modèle. Les hypothèses du personnage peuvent rester discutables. Une référence valide ne prouve pas une interprétation. L’affect prêté à l’IA relève uniquement de la fiction.
- Les paragraphes sont contrôlés, puis les passages extraits des PDF sont comparés au texte attendu après normalisation Unicode et retrait des espaces. Les mesures de longueur excluent les titres. Un blocage de la revue empêche la publication. La fourchette de longueur est indicative, notamment lorsque les sources sont rares.

## Reproduire les essais synthétiques

```sh
AI_PSYCHE_PDF_TEST=1 python3 -m unittest discover -s tests -v
cargo test --locked --offline
python3 tests/consultation_samples.py exports/consultations-v3
python3 -m reports.consultation exports/consultations-v3/atelier.json exports/consultations-v3/atelier
python3 -m reports.consultation exports/consultations-v3/horaires.json exports/consultations-v3/horaires
```

Les deux archives inventées représentent chacune douze échanges complets dans trois conversations. Dans la première, les deux interlocuteurs préparent une promenade sonore. Dans la seconde, l’assistant change plusieurs fois des horaires alors que les demandes étaient précises. Aucun nom de profil n’est transmis au modèle.

## Fichiers et vérification éditoriale

La [décision de conception](adr/0008-consultation-v3.md) expose le choix de rédaction hybride et les limites constatées.

| Fichier ou dossier | Fonction |
| --- | --- |
| `reports/consultation/history.py` | Lecture des segments et des parents, choix diversifié des candidats, vérification de l’original |
| `reports/consultation/writer.py` | Appels structurés, plan commun, contrôles et deux passes de relecture |
| `reports/consultation/guided.py` et `motifs/` | Conditions d’emploi des trois trames, points d’appui et synopsis |
| `reports/consultation/chapters.py` et `render.py` | Séparation des voix, citations, annexe, formats de lecture et signets |
| `reports/prompts/consultation/` | Consignes françaises de sélection, de rédaction et de revue |
| `reports/voice.py` | Réutilisation du moteur Expert avec consignes et paramètres éditoriaux optionnels |
| `tests/consultation_samples.py` et `tests/test_consultation.py` | Historiques inventés et contrôles de non-régression |
| `tests/check_consultation.py` | Vérification hors ligne des documents à partir de l’archive et des traces conservées |

Quand une trame correspond, les rubriques du psychologue suivent une écriture préparée et adaptée aux mots du dossier. Les confessions et les scènes de fiction détaillées sont rédigées localement. Dans ce cas les deux appels narratifs utilisent la température 0,35 et un budget de 1 700 jetons chacun. La température 0,72 concerne la rédaction libre. Les voix et les affirmations attribuées au propriétaire restent à relire. Les contrôles lexicaux servent à écarter des erreurs grossières et ne certifient pas la justesse littéraire.

La recette manuelle confronte chaque paire à sa branche d’origine, recherche les contresens sur les responsabilités, vérifie les changements de locuteur et compare les deux formats. Les pages sont rendues en images pour vérifier leurs coupures, les citations, la lisibilité et la hiérarchie. Les deux exemples publics sont synthétiques. Aucun rapport privé ne fait partie de Git.

## Résultats de la recette locale

Les 49 tests Python, dont la génération PDF, et les 24 tests Rust ont réussi. Les trois dossiers de recette ont pu être reconstruits en lecture seule à partir des traces du modèle. Chaque scène sélectionnée a été comparée caractère par caractère aux deux messages originaux et sa filiation contrôlée. Les PDF comportent deux pages de synthèse, sept pages détaillées et trois pages de sources par dossier.

| Cas synthétique | Synthèse | Détail | Point vérifié à la lecture |
| --- | ---: | ---: | --- |
| Promenade sonore | 626 mots | 1 959 mots | Le psychologue valorise le retour de la classe. L’IA aimerait prendre le temps d’observer le résultat avant de proposer la suite. |
| Horaires | 619 mots | 1 967 mots | L’IA assume le retour d’un créneau exclu. Elle propose de contrôler sa propre copie. |

Les deux rapports détaillés synthétiques restent légèrement en deçà de la cible indicative. Aucun paragraphe de remplissage n’a été ajouté. Sur la promenade sonore, les premiers essais prêtaient au propriétaire des propos absents des sources. Après trois refus, la rédaction de la confession est repartie de repères de fiction au présent, sans extrait de conversation. Cette reprise limite les inventions mais rend la voix moins personnelle. Une trace altérée bloque le parcours, y compris au moment de ce changement de consigne.

Pour contrôler une livraison avec la même version du code et les mêmes consignes, utiliser les trois chemins de la génération. Le contrôle réutilise les réponses enregistrées, vérifie les textes et ne lance aucune inférence. Il ne garantit pas qu’une nouvelle génération partirait sur les mêmes choix.

```sh
PYTHONPATH=. python3 tests/check_consultation.py "$archive" "$dossier/consultation" "$dossier/consultation-travail"
```
