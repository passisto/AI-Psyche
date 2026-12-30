# Recette du référentiel 1.0.0

## Critères retenus

- Couvrir les dix-huit familles métaphoriques et les dix facteurs protecteurs du cahier.
- Pour chaque règle, documenter le signal observable, la répétition minimale, les exceptions contextuelles et un exemple synthétique.
- Vérifier les dépendances, les priorités, la présence de preuves et le comportement aux limites avec une recette hors ligne.
- Fournir les protocoles de lecture et les schémas avec le référentiel, indépendamment du modèle.

## Contrat et décisions

Le fichier psychology/referential.json réunit les métadonnées communes, la taxonomie, dix protocoles de lecture et les règles. Chaque règle référence une catégorie stable. Une version s’applique à tout le catalogue pour permettre de reproduire une consultation. Le schéma associé se trouve dans psychology/schemas/.

L’unité de comptage proposée est le message source distinct, identifié dans sa conversation. Les seuils sont des hypothèses de travail. Par exemple, la règle de malentendu chronique exige trois messages répartis sur au moins deux conversations. Un passage cité, fictif ou de contexte insuffisant écarte l’occurrence. Une annotation implique que la demande, la réponse, les contre-exemples et les limites techniques ont été examinés. L’absence de remerciements ne déclenche aucune règle.

L’interpréteur de recette conserve les références des occurrences admises. Quand deux consignes contraires justifient aussi un constat de pression, la double contrainte, plus précise, a priorité pour cette même preuve. Des événements indépendants restent disponibles. Les actions déclarées réservent les observations candidates à une revue contradictoire ultérieure.

## Portée de la vérification

Les fichiers sous tests/fixtures contiennent des exemples inventés et leurs annotations attendues. La recette vérifie le contrat, les seuils, les exclusions, les contrôles requis, les conflits ciblés et les citations. Elle traite des annotations explicites. La reconnaissance automatique de l’ironie, de l’erreur technique ou d’un changement de contexte relève de l’analyse ultérieure. La précision et le rappel devront être mesurés sur un corpus indépendant.

Résultat local : 9 tests réussis, dont 6 pour le référentiel et 3 pour le socle. Aucun modèle ni export personnel utilisé.
