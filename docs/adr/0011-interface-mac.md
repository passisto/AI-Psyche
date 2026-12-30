# ADR 011 · Première interface Flutter sur Mac

Le Mac de recette fournit les outils en ligne de commande Apple, sans Xcode complet. Un hôte AppKit minimal charge le moteur Flutter de bureau et le code Dart compilé pour Apple Silicon. Le sélecteur de fichiers est natif. Le SDK et ses caches de compilation restent hors du dépôt.

Pour cette étape, le pont local lance les commandes du produit par des processus enfants et communique par des flux JSON. Cette décision transitoire évite de dupliquer l'import SQLCipher et le moteur de lettres dans Dart. L'API C prévue à l'ADR 001 reste une cible de portage. Aucun serveur HTTP, aucun port à ouvrir et aucun chemin privé codé en dur dans Git. Le pont ne charge pas de code depuis les archives. Le calcul des scores reste dans le domaine. Les lettres ne portent aucun score.

La consultation conserve une référence au fichier original et son empreinte. Seul un import confirmé déclenche l'écriture du dossier. Les rapports et les traces du lot 6 sont privés mais en clair. Le Mac de développement reste nécessaire. La signature de distribution, la qualification du coffre de clés et les installateurs relèvent des lots ultérieurs.
