# 0021 — Préserver la lettre française sans inventer de passé

## Critères de recette avant développement

- Conserver la forme validée, cinq et neuf paragraphes de prose, avec une cible de 250 à 280 mots puis 600 à 650. Garder la première personne, le tutoiement, la salutation et la signature, une décision identique avant les conseils, deux demandes précises et une réponse de l’assistante.
- Distinguer les indices écrits, les exemples hypothétiques et l’avenir imaginaire. Aucune affirmation sur les émotions, le corps ou les habitudes de la personne. Conserver les contrôles de sources, de ton, de rôle, d’accord et de fidélité.
- Maintenir les anciennes traces et les six autres langues. Utiliser une nouvelle révision pour les nouvelles lettres françaises. Ne pas réutiliser une génération antérieure.
- Vérifier le contrat sur données inventées. Faire une seule consultation Linux hors réseau dans un dossier vierge, avec un appel de rédaction et un de relecture locale. Ne pas retoucher les textes. Contrôler le contenu des PDF par rapport aux traces puis le rendu visuel.

## Décision

La révision 6 concerne les nouvelles lettres françaises. Le bureau et le moteur emploient le même identifiant de consultation. Le rejeu des anciennes lettres conserve leur révision et les autres langues restent en révision 5.

Le moteur calcule la décision avant la rédaction. Il transmet à Qwen jusqu’à deux observations abstraites dont les sources restent dans le dossier local. Les amorces encadrent la voix, les demandes, le scénario fictif et l’annonce du verdict pendant le décodage. Le modèle développe son ressenti, l’exemple hypothétique, ses raisons et la suite du dialogue. Les longueurs minimales des paragraphes sont conservées.

La relecture s’effectue en un seul appel. En dehors des corrections grammaticales autorisées, elle ne peut proposer de reformulation que pour une phrase non étayée identifiée dans le brouillon, au plus une par paragraphe. Le champ du verdict et les citations sont exclus de ce traitement. L’application vérifie la position unique et la longueur de chaque modification puis contrôle les lettres complètes. Un rejet ne provoque aucune nouvelle inférence.

## Recette et limites

Sur des données fictives, vérifier les deux décisions, les amorces avec et sans indice, la séparation des anciennes traces et le rejet des corrections qui modifient une phrase non signalée. Exécuter les suites Python avec le rendu PDF, Rust hors ligne et Flutter, puis contrôler l’archive Linux et ses ressources.

Les contrôles linguistiques reposent sur des motifs. Ils peuvent refuser une tournure valable ou manquer une maladresse. La longueur ne garantit ni la qualité du français ni la pertinence des conseils. Le choix de l’invitation fictive et la scène du futur imposent une part commune aux lettres. Dans une VM Debian ARM64, Python et l’importateur x64 passent par Rosetta et llama.cpp utilise le processeur ARM64. Cette recette couvre la génération locale et les PDF, pas le bureau graphique ni les performances sur un PC x64 natif.

## Retour de recette

L’essai Linux de la révision 81f90c2 a produit une paire refusée. Le contrôle de genre traitait un exemple de rédaction comme une parole de la narratrice. La consigne sur le ressenti laissait aussi le modèle présenter une hypothèse comme une confidence reçue. Le correctif distingue les exemples de la voix de l’assistante pour le seul accord du genre, sans masquer les rôles ou les assertions de souvenirs. Il ancre l’exemple hypothétique dans une invitation précise. Les expressions de confidence sans source sont refusées.

Sur le cas fictif, le modèle pouvait recopier un accord fautif malgré le signalement. Pour le premier accord mécanique reconnu dans chaque champ disponible, la grammaire de décodage impose désormais la forme attendue au relecteur. Cela concerne une liste limitée de possessifs, de groupes nominaux et une élision. Le contrôle final exige toujours une proposition exacte dans la sortie du modèle et bloque une faute détectée qui subsiste. Ces règles ne constituent pas une grammaire générale du français. Le retour de recette a été traité sur des données fictives uniquement. La version ajustée doit encore être confirmée sur Linux.
