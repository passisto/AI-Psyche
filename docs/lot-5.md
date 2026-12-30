# Lot 5 · Scoring et consolidation

Critères de recette : fournir les huit indicateurs et les dix-huit intensités par famille, distinguer une valeur nulle d’un résultat non évaluable, conserver les références aux preuves, normaliser par le nombre de messages examinés, séparer confiance et intensité, tester chronologie, stabilité et sensibilité aux coefficients. Aucune inférence requise pour recalculer une analyse enregistrée.

## Utilisation

Compiler avec `cargo build --release --locked --offline -p psyche-scoring`. Transmettre la sortie JSON du lot 4 sur l’entrée standard. Les analyses nouvellement produites incluent les identifiants, dates et parents des messages examinés. Une analyse antérieure reste utilisable pour les taux globaux. Sans dénominateurs datés, ses séries temporelles restent vides.

```sh
target/release/psyche-scoring < analyse.json
target/release/psyche-scoring psychology/scoring/config.json < analyse.json
```

## Conventions de lecture proposées

La consolidation utilise l’instantané choisi. Chaque hypothèse doit référencer des événements retenus, porter la bonne catégorie et atteindre les seuils du référentiel. Le moteur vérifie l’unicité des versions, la présence de la citation et la correspondance avec le type de règle. Le contrôle de la citation exacte dans la conversation appartient au lot 4.

| Indicateur | Valeur expérimentale sur 100 |
|---|---|
| IQRE | Part des protections parmi les versions soutenant une catégorie de protection ou de tension |
| ITC | Messages soutenant une catégorie PSY par cent messages examinés |
| IPR | Même fréquence pour les catégories de pression 04, 09, 14 et 17 |
| IRC, ICC, ICP | Fréquences respectives de reconnaissance, clarté et coopération |
| ICR | Part des réparations PRO-08 parmi les issues PRO-08 et PSY-18 documentées |
| IRR | Fréquence des indices de dégradation PSY-08, 15, 16 et 18 ; cet indicateur décrit l’historique |

Les seuils initiaux sont cinq messages examinés et deux preuves propres à l’indicateur. Une absence de preuves donne une valeur JSON null. La confiance est faible par défaut et peut atteindre « modérée » avec dix preuves, au moins 90 % de couverture et aucune revue incertaine ou écartée. Ces seuils demandent une calibration humaine. La sortie conserve les références qui permettent de retrouver les éléments de preuve dans le dossier d’analyse.

Pour chaque famille PSY, F est le pourcentage de messages examinés concernés. G est un coefficient de gravité expérimental fixé par famille. D est la proportion de jours observés présentant au moins une occurrence. E est l’augmentation, en points, de la fréquence entre les deux moitiés des jours observés, bornée à zéro en cas de diminution. D et E nécessitent au moins deux jours et la datation de tous les messages examinés. N est la part de refus parmi les issues explicites reliées par un lien parent-enfant direct dans la même conversation. Ce lien fournit une approximation de la résolution et peut manquer des réparations plus tardives. Un silence laisse l’issue inconnue.

La pondération initiale F/G/D/E/N est 30/25/20/15/10. Une dimension requise inconnue laisse l’intensité inconnue. Les paramètres et leur empreinte permettent de reproduire le résultat. Les chronologies UTC récapitulent les jours, semaines commençant le lundi et mois calendaires avec leurs propres dénominateurs. Les fréquences descriptives journalières peuvent être nulles au sens numérique quand aucun incident retenu n’apparaît parmi les messages effectivement examinés.

## Résultats de recette

Les 33 tests automatisés passent sur le Mac (24 Rust et 9 Python). Les huit tests propres au scoring vérifient les calculs, les jours liminaires du calendrier, les seuils, les issues inconnues, la normalisation, le rejet des incohérences, la rétrocompatibilité, les poids et la stabilité quand les entrées sont réordonnées. Dans un exemple avec deux incidents retenus, ITC passe de 33,33 à 16,67 lorsque le nombre de messages examinés passe de six à douze. La chaîne réelle import synthétique → analyse sur Metal → consolidation a produit huit indices non évaluables pour un seul message. Le recalcul d’une analyse du lot 4 à trois messages a également réussi hors ligne.
