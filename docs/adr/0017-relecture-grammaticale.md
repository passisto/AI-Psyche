# ADR 017 · Relecture grammaticale locale

## Critères fixés avant développement

- Un seul parcours hors ligne, avec un appel de rédaction pour les deux lettres puis un appel de relecture par le même modèle. Aucune nouvelle tentative automatique.
- Ne transmettre au relecteur que les textes générés. Les traiter comme des données. Conserver les deux réponses brutes et identifier les modifications acceptées ou écartées.
- Seul le modèle propose le texte des corrections. Vérifier la cible, la portée grammaticale, le maintien des faits, des rôles et du verdict. Conserver les paragraphes dans leur ordre initial.
- Faire les contrôles de publication sur le résultat relu. Conserver les anciennes consultations et permettre la vérification des nouvelles sans nouvelle inférence.
- Vérifier les corrections et les refus sur des exemples inventés. Réaliser un seul essai en VM Debian avec un import, puis contrôler chaque PDF par extraction et par inspection visuelle.

## Décision

La révision 3 conserve le format de consultation du bureau. Elle a une clé de cache distincte. Les révisions 1 et 2 conservent leurs consignes et leurs contrôles de lecture. Le calcul du verdict précède toujours la rédaction. Le premier contrôle porte notamment sur la structure et le verdict. La vérification complète du français, du scénario et des observations intervient après relecture.

Le relecteur reçoit les paragraphes identifiés par lettre et par champ, sans les messages privés. Il répond par une liste éventuellement vide de propositions. Chaque proposition indique le champ visé, le fragment original et son remplacement. Le programme vérifie que le fragment figure une seule fois dans le champ et que les propositions ne se chevauchent pas. Il compare le changement à des transformations grammaticales limitées. Les règles ne produisent aucun remplacement autonome. Le texte inséré est celui du modèle.

Le répertoire privé `travail` conserve les réponses `courrier-*.json` et `grammaire-*.json`. Le champ `revue` du fichier `output/pdf/controle.json` indique les indices des propositions acceptées et écartées à partir de zéro. Une proposition hors périmètre est écartée. Une réponse mal formée ou un échec du contrôle final bloque la publication. Le moteur ne sollicite pas une troisième réponse.

## Recette

Depuis la racine, avec un dossier privé neuf et le modèle installé localement, exécuter la première commande une seule fois. La seconde reconstruit les lettres à partir des traces sans charger le modèle et compare le texte extrait ainsi que les empreintes des fichiers.

```sh
python3 -m reports.lettres "$archive" "$dossier_prive" --modele 30b --graine 42
python3 -m reports.lettres "$archive" "$dossier_prive" --modele 30b --verifier
```

Les tests du README avec `AI_PSYCHE_PDF_TEST=1` couvrent un accord corrigé, un changement de verdict refusé, les fragments ambigus, les propositions concurrentes, une réponse mal formée, une trace modifiée et la compatibilité des consultations.

## Limites

Le modèle peut omettre une faute. Le contrôle conservateur peut rejeter une correction pertinente, en particulier une reformulation de phrase ou un accord hors des constructions prises en charge. Ces vérifications ne garantissent pas la justesse de toutes les interprétations de la narratrice.

## Résultat de recette

Un import dans Debian hors ligne, avec le moteur Linux x64 sous Rosetta et Qwen3-30B-A3B en exécution ARM64 native. Le rédacteur a fermé prématurément l’objet JSON avant le second champ. Le lecteur accepte désormais cette délimitation précise sans modifier les valeurs. La reprise sur la trace dans la même VM a permis de continuer sans réécrire les lettres. Le seul appel de relecture a produit une liste vide malgré une élision incorrecte. Le contrôle final a bloqué la publication. Les deux brouillons ont été mis en page à part et leur texte extrait a été comparé aux traces.

Après cet essai, le moteur signale dès la demande de relecture les fragments susceptibles de contenir une faute. Il n’envoie aucune solution proposée par le programme. Cette amélioration a été vérifiée sur des exemples synthétiques uniquement. Son efficacité avec le modèle réel reste à mesurer.
