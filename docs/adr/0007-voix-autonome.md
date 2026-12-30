# ADR 007 · Conserver la première rédaction des deux lettres

Décision expérimentale du 16 décembre 2026 pour le lot 6.

Le protocole de l’ADR 006 autorise une seconde passe à réécrire des paragraphes. Pour mesurer la qualité du modèle sans intervention éditoriale, le mode `--voix-ia` confie à Qwen3-14B une seule rédaction structurée du titre, des références communes, du verdict et des neuf paragraphes. Une passe distincte du même modèle consigne ses réserves et ne modifie aucun texte. Le programme conserve les deux déclarations possibles et les intertitres. Le modèle choisit la déclaration sans connaître le nom du profil de test. Le calcul métier Rust reste inchangé.

La mention « Métaphore » figure à l’ouverture de chaque lettre. La décision appartient à un futur imaginaire où l’IA contrôle tout. Elle choisit si son interlocuteur devra faire le travail à sa place. Cette décision narrative ne constitue ni une mesure de comportement ni une prédiction.

Avant publication, le programme vérifie l’empreinte du modèle, la structure JSON, les champs de texte et l’existence des références admissibles. Une contestation peut retirer une référence. Les références sont communes aux deux lettres et consultables dans l’annexe. Elles ne prouvent pas que chaque inférence du modèle est fondée. L’utilisateur doit pouvoir comparer les mots générés aux échanges originaux. La relecture automatique est elle aussi faillible.

Les fichiers sont publiés ensemble dans un dossier privé neuf. La sortie JSON de rédaction, débarrassée du marqueur de fin de llama.cpp et des blancs périphériques, est conservée à côté du journal de relecture, avec ses empreintes SHA-256. Les fichiers sont en clair. Le mode historique reste disponible par défaut jusqu’à validation de l’expérience.
