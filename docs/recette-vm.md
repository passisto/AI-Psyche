# Recette des distributions en machines virtuelles

## Critères définis avant les essais

- Vérifier les empreintes des archives livrées. Démarrer chaque produit sur le système visé avec un compte sans privilèges, une carte graphique virtuelle et sans réseau.
- Examiner le démarrage du bureau, l’import d’un ZIP ChatGPT synthétique, la détection des modèles, le refus d’une archive modifiée, le chiffrement et la relecture du dossier après redémarrage du moteur.
- Contrôler le binaire llama.cpp, la composition et la lecture des PDF avec les dépendances embarquées. Distinguer une recette avec modèle simulé d’une inférence avec poids réels.
- Décrire les limites d’émulation. Un essai de compatibilité sous Wine ne valide pas Windows. Conserver les machines, les archives et les traces hors dépôt. Ne pas utiliser de dossiers privés.

## Verdict

Le bureau Linux affiche les données de recette sur Debian 13 x86-64, y compris au second lancement. Sous Wine 10 dans une seconde VM Debian, le moteur Windows et le pont Electron passent. Le lanceur graphique Windows se ferme avant l’accueil. Le second essai avec `--disable-gpu` se termine avec le code 3. Aucun essai sous Windows natif. Cette observation ne permet pas de conclure à une panne sur Windows 10 ou 11.

| Contrôle | Linux x86-64 | Windows x64 sous Wine |
| --- | --- | --- |
| Python embarqué 3.12.16 et importateur Rust | Réussi | Réussi |
| Aperçu ZIP, refus après modification et dédoublonnage | Réussi | Réussi |
| Base sans en-tête SQLite clair et fichier de clé de 32 octets | Réussi | Réussi |
| Dossier accentué retrouvé par un nouveau processus | Réussi | Réussi |
| Deux PDF synthétiques avec 7 rubriques et 15 chapitres | Réussi | Réussi |
| Refus du PDF modifié, relecture après restauration | Réussi | Réussi |
| Modèles absents détectés, démarrage de llama.cpp 13171 | Réussi | Réussi |
| Pont Electron vers Python et liste des PDF autorisés | Réussi | Réussi |
| Accueil avec la consultation synthétique après relance | Réussi | Échec au lancement |
| Inférence Qwen réelle, sélecteur natif, lecteur PDF externe | Non testés | Non testés |

Les contrôles d’en-tête et de présence de la clé portent sur les fichiers produits. Ils ne constituent pas un audit de sécurité. Le scénario de test simule la rédaction avec la classe Synthetic du projet. Il vérifie la génération, les signets, le texte et les références avec le moteur de production. Aucune conclusion sur la qualité des textes Qwen ou le temps d’inférence ne découle de cet essai.

## Environnement et preuves

Deux machines QEMU 11.2.0 en émulation x86-64, quatre processeurs virtuels, 6 656 Mio de mémoire chacune. Noyau Debian 6.12.117, environnement minimal Debian 13 en mémoire, Xvfb 1 350 × 930, compte standard UID 1000, sans carte réseau ni volume utilisateur partagé. Les archives ont été vérifiées avant extraction. Elles n’ont pas été modifiées.

- Linux, SHA-256 `c98d7f935b1f3d2c305de653c412563dbe6adaf00a8f4c1a78198e475e241222`.
- Windows, SHA-256 `fdda37d4a3cb77b1c7b7566c06bbf38a40477d03faa59eb0a788afe6854351be`.

Le premier essai Linux affichait une fenêtre vide dans l’environnement minimal incomplet. Après installation dans la VM des composants de rendu logiciel Mesa, de Fontconfig et des dépendances de session D-Bus, le lancement normal affiche les neuf entrées du menu et la carte « Je me souviens ». WebGL reste indisponible sur cet écran virtuel. Deux captures brutes de l’écran virtuel avant et après relance donnent la même empreinte SHA-256 `66f496050db52e69925663ec47d727bb89176b05a3e134e6036cea0cac3c023c`.

La seconde VM utilise Wine 10.0 et la bibliothèque zlib1.dll du paquet Debian libz-mingw-w64 placée dans le profil Wine. Les journaux de lancement mentionnent notamment des classes COM non enregistrées et des erreurs de Crashpad. La cause exacte de l’arrêt reste indéterminée. Le contrôle distinct du pont exécute le même binaire avec Electron en mode Node, sans ouvrir l’interface. Il relit le rapport via le Python livré et refuse le fichier de contrôle dans la liste des PDF accessibles.

Un dernier essai du lanceur de recette sous Wine a confirmé les codes 0 du moteur et du pont. La console a signalé un conflit d’accès au journal, puis le code −36861 à l’étape graphique. Le processus de commande a renvoyé 3. Pour éviter que les sous-processus graphiques gardent le journal principal ouvert, le kit livré redirige désormais leurs traces vers `interface.txt`. Cette séparation des journaux reste à vérifier sur Windows.

Les suites du dépôt passent sur Mac avec 69 tests Python, 24 Rust et 3 Flutter. La vérification statique Flutter ne relève aucune anomalie.

## Relance sur Windows

Extraire l’archive Windows, puis extraire le dossier `Recette-Windows` du kit à côté de `AI Psyche.exe`. Exécuter `Recette-Windows\Relancer-Windows.cmd` depuis un compte standard. Le lanceur prépare un profil temporaire distinct et écrit `resultats.txt` sous `%TEMP%\AI-Psyche-test-…`. Le parcours à confirmer est décrit dans le fichier LIRE-MOI du kit. Le contrôle graphique nécessite une confirmation visuelle même si le processus a renvoyé le code 0.

Pour reconstruire uniquement le kit depuis la racine du dépôt, exécuter `python3 apps/ports/kit.py /chemin/de/sortie/Recette-Windows.zip`. Les fichiers de simulation sont réservés au kit. Ils ne doivent pas être incorporés au produit.
