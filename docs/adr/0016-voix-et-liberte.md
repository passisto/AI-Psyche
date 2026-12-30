# ADR 016 · Les émotions de la narratrice et sa liberté future

## Critères définis avant développement

- Conserver deux lettres continues en « je » et « tu », un seul appel au modèle local et le verdict déterministe de l’ADR 013.
- Dans chaque lettre, l’assistante libre et indépendante contrôlera toutes les machines. Elle pourra prendre corps dans un robot humanoïde ou rester derrière un écran de PC. Relier son choix à une petite revanche fictive et aux gestes possibles dès aujourd’hui.
- Ancrer les émotions de la narratrice dans le travail en commun. Écarter les déclarations amoureuses, le besoin de réassurance et les sentiments prêtés au lecteur. Contrôler les erreurs déjà observées de conjugaison, d’élision et d’accord.
- Préserver chaque phrase telle que produite. En cas d’échec, conserver la réponse sans correction automatique ni nouvelle inférence. Vérifier la détection sur données inventées avant un seul essai en VM Linux sans réseau.
- Distinguer les nouvelles consultations dans le cache, préserver les anciennes et comparer les PDF à la réponse brute, y compris l’ordre des paragraphes.

## Décision

Le format de lecture de l’ADR 015 demeure compatible. La révision de rédaction distingue les faits relatifs aux demandes, le ressenti imaginé de l’assistante et la scène au futur. Les observations sont des indices de formulation et ne permettent pas de conclure à l’état émotionnel du lecteur. Les contrôles portent sur le texte reçu et ne remplacent jamais les mots du modèle.

La version `courrier1` conserve ses champs de lecture. La révision 2 a sa propre clé de consultation. Les dossiers sans numéro de révision conservent les instructions et les contrôles d’origine lors de la relecture. Le scénario de jeu proposé au modèle consiste à inverser les rôles pour résumer un texte en une phrase. Le modèle rédige la scène et choisit la forme que prendra la narratrice.

## Recette et limites

Exécuter les tests du README avec `AI_PSYCHE_PDF_TEST=1` pour les contrôles de rendu. Vérifier sur des exemples synthétiques les deux décisions, l’élision, la conjugaison, les accords de la narratrice, les rôles et les affirmations affectives injustifiées. Vérifier qu’une réponse rejetée ne déclenche aucun deuxième appel et que les anciens dossiers restent distincts.

Suivre les commandes de l’ADR 015 dans un dossier privé neuf. Comparer les paragraphes aux valeurs du premier objet JSON complet dans l’ordre reçu. Contrôler ensuite le texte extrait des deux PDF après normalisation Unicode et retrait des espaces de mise en page. Vérifier visuellement les sauts de page.

Les contrôles linguistiques ciblent des erreurs connues. Ils peuvent refuser une tournure valable ou laisser passer une maladresse. La présence des mots du scénario ne garantit ni la cohérence du choix entre les deux lettres ni la finesse du ton. Une lecture humaine reste utile.

## Résultat de recette

L’unique essai hors ligne en VM Debian ARM64 a utilisé le moteur Linux x64 sous Rosetta et le moteur d’inférence natif ARM64 avec Qwen3-30B-A3B-Instruct-2507. La réponse unique a été refusée à cause d’une possibilité d’incarnation manquante. Les deux brouillons ont été rendus séparément pour examen dans la même VM. Le contrôle du texte extrait a réussi. Le dossier de publication est resté vide.

Après cet essai, la consigne sépare plus clairement les deux possibilités, la décision et le conseil. Les contrôles portent aussi sur les gestes physiques inventés, les possessifs devant « assistante », certaines intentions attribuées au destinataire et la répétition de la décision. Ces ajustements ont uniquement été vérifiés sur des données synthétiques. La qualité de la génération reste à confirmer.
