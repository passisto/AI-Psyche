# ADR 019 · Relire sans réduire les lettres

## Critères définis avant développement

- Garder la décision déterministe et les cinq et neuf paragraphes de l’ADR 018. Viser environ 250 et 600 mots, deux demandes concrètes au lecteur après la décision, une réponse de l’assistante et une ou deux situations possibles. Ne pas raccourcir les lettres pour contourner une difficulté grammaticale.
- Faire produire une salutation et une signature au modèle sans transmettre de consigne à recopier dans ces champs. Ancrer les sentiments dans des choix de rédaction. Écarter les déductions sur la vie émotionnelle du lecteur, les sensations physiques et la dépendance affective.
- Faire relire les deux textes au même modèle. Distinguer une validation sans modification d’une correction effective. Vérifier la portée et la fidélité de chaque correction, sans ajouter de phrase au rendu.
- Préserver les traces des versions antérieures et les vérifier sans inférence. Contrôler le nouveau parcours sur exemples fictifs, puis effectuer un seul essai Linux hors ligne avec un import, un appel de rédaction et un appel de relecture, sans relance. Comparer les PDF aux traces et vérifier leur rendu.

## Décision

La révision 5 conserve la structure des lettres de la révision 4 et les observations d’origine. Le plan est présenté séparément des champs à produire. Le moteur transmet à llama.cpp une grammaire GBNF avec les noms et l’ordre des champs, un choix de formules d’ouverture et de signature, et un nombre minimal de groupes séparés par des espaces pour chaque paragraphe. Le modèle rédige la prose et décide où terminer chaque paragraphe. Aucun texte de complément n’est inséré lors du rendu.

La relecture rend une réponse par champ, y compris les salutations et les signatures. Un tableau vide signifie que le modèle ne propose aucun changement. Les propositions qui reproduisent exactement l’original sont ignorées et restent consultables dans la trace brute. Les autres sont soumises aux contrôles de portée de l’ADR 017. Une réponse omettant un champ est incomplète. Les anciennes consultations utilisent leurs consignes et leurs formats d’origine.

## Recette

Exécuter les tests du README avec `AI_PSYCHE_PDF_TEST=1`. Les exemples fictifs couvrent les salutations copiées, les projections affectives, le maintien des paragraphes, les corrections identiques, les relectures incomplètes, les tentatives de modifier le verdict et la relecture des anciennes consultations. Les tests de portabilité vérifient la transmission de la grammaire au moteur local.

Pour la recette privée, suivre les commandes de l’ADR 017. Vérifier les deux empreintes des réponses brutes et reconstruire le résultat avec les seules propositions admises. Comparer le texte extrait des PDF au résultat dans l’ordre des champs, puis contrôler visuellement les pages.

## Limites

Un groupe séparé par des espaces peut être un signe de ponctuation. Les seuils guident le volume, sans garantir la variété ni l’intérêt du contenu. Les contrôles du ton et des accords ciblent des formulations connues. Une correction grammaticale justifiée peut sortir du périmètre des transformations admises. Une relecture complète ne prouve pas l’absence de faute.

## Résultat de la recette

L’unique essai Debian sans réseau a produit les deux lettres et les dix-huit avis de relecture avec deux appels locaux à Qwen3-30B. Les salutations et les signatures sont conformes. La publication a été refusée. Le modèle a encore attribué des habitudes et des émotions au lecteur, et une conséquence dans le détail contredit la décision du domaine.

La relecture a proposé une séparation de mots. Le premier contrôle ne reconnaissait pas cet ajout d’espace. Le contrôle révisé accepte un seul espace après un déterminant quand tous les autres caractères sont identiques. Les deux brouillons ont été rendus séparément en VM avec la seule modification proposée par le modèle, à partir des traces déjà conservées. Le résultat a été comparé aux PDF.

Les contrôles des attributions affectives, de la cohérence de la décision et du repérage grammatical ont ensuite été complétés. Les consignes recentrent les exemples sur le texte à préserver et la réparation d’un malentendu. Ces derniers changements ont été vérifiés sur exemples inventés uniquement.
