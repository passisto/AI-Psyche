# Lot 7 · Application de bureau

## Critères de recette avant développement

- Ouvrir une application Flutter native sur ce Mac, sans serveur distant, télémétrie ni compte.
- Nommer un dossier, prévisualiser un historique ChatGPT ZIP ou JSON, confirmer son import via le moteur Rust et vérifier un refus explicite si le fichier a changé.
- Choisir le 14B ou le 30B installé, présenter les étapes réelles de génération, gérer l'annulation et les erreurs. Permettre de rouvrir les lettres déjà présentes sans nouvelle inférence.
- Lire la synthèse, le rapport par chapitre et les messages sources. Proposer les deux PDF. Ne pas inventer d'indicateur absent des lettres.
- Présenter les consultations enregistrées et permettre une question locale appuyée sur des sources vérifiables. Réserver la comparaison longitudinale calculée au lot 9.
- Vérifier le parcours Flutter avec un échantillon synthétique, contrôler le pont local, exécuter les suites du README et examiner visuellement le rendu de bureau. Documenter les limites et livrer la recette sur une branche locale dédiée.

## Recette sur le Mac de développement

Dans le Finder, ouvrir `~/Library/Application Support/AI Psyche/desktop/AI Psyche.app`. Les consultations compatibles du lot 6 apparaissent à l’accueil. On peut les relire sans réimporter le fichier et sans charger de modèle.

1. Choisir une carte, puis **Lire le rapport détaillé**. Sélectionner le chapitre du verdict et déplier un échange pour examiner la demande et la réponse. **Ouvrir le PDF** correspond à la lettre affichée.
2. Dans **Psychologue**, demander « Quelles erreurs pourraient venir de l’assistante ? ». Vérifier le sens de la réponse dans les extraits référencés. Le modèle utilisé est celui de la consultation sélectionnée.
3. Dans **Importation**, choisir un ZIP ou un JSON ChatGPT. L’aperçu indique les conversations, les paires et la sélection admissible. Nommer le dossier et confirmer. **Mes patients** permet de le renommer. Le même nom et le même contenu réutilisent le dossier.
4. Dans **Consultation**, choisir un modèle disponible et lancer la rédaction. La progression suit les appels du moteur. **Annuler** interrompt la tâche. Les traces intermédiaires privées peuvent subsister et être réutilisées. Une livraison achevée pour le dossier et le modèle est rouverte.
5. **Suivi** donne accès aux consultations par date et par modèle. **Paramètres** affiche les modèles détectés et permet de retrouver le stockage dans le Finder.

## Construction et vérification hors ligne

Mac Apple Silicon, macOS 14 ou supérieur. La recette utilise les outils Apple en ligne de commande, Flutter 3.50.4 avec moteur macOS arm64, Rust 1.100.1 et les caches Cargo et Pub préchargés. Les chemins ci-dessous sont ceux de la machine de recette. Voir la [décision d’architecture](adr/0011-interface-mac.md) et les [prérequis du moteur](lot-6-essai-30b.md). La version de bureau cherche Python dans le runtime local de Codex ou dans `AI_PSYCHE_PYTHON` si cette variable est transmise au lancement. Python doit pouvoir importer ReportLab et pypdf sans paquets du site utilisateur. Les modèles et llama.cpp restent dans `runtime`, hors dépôt.

Fermer l’application avant de reconstruire. Depuis la racine du dépôt, avec les dépendances en cache, exécuter les commandes suivantes.

```sh
export DEVROOT="$HOME/Library/Application Support/AI Psyche/development"
export FLUTTER_ROOT="$DEVROOT/flutter" PUB_CACHE="$DEVROOT/pub-cache"
export CARGO_HOME="$DEVROOT/cargo" RUSTUP_HOME="$DEVROOT/rustup"
export PATH="$FLUTTER_ROOT/bin:$CARGO_HOME/bin:$PATH"
export FLUTTER_SUPPRESS_ANALYTICS=true DART_SUPPRESS_ANALYTICS=true CI=true
export AI_PSYCHE_PYTHON="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"
apps/flutter_app/macos/build.sh
AI_PSYCHE_PDF_TEST=1 "$AI_PSYCHE_PYTHON" -m unittest discover -s tests -v
cargo test --locked --offline
(cd apps/flutter_app && flutter --suppress-analytics analyze --no-pub && flutter --suppress-analytics test --no-pub)
codesign --verify --deep --strict "$DEVROOT/../desktop/AI Psyche.app"
```

## Résultats

- 65 tests Python, 24 Rust et 3 Flutter réussis. Analyse Flutter sans anomalie. La signature locale a été vérifiée.
- Les tests Flutter simulent le pont, le sélecteur et l’ouverture externe des PDF. Ils couvrent les neuf écrans, le format minimal 870 × 580, l’annulation, la remontée des erreurs et la relecture sans modèle.
- Le test Python de bout en bout utilise un ZIP synthétique, le vrai binaire SQLCipher, un modèle simulé, les deux PDF et leurs contrôles. Les modifications d’archive ou de PDF, les références absentes et une fausse citation sont refusées.
- Sur le Mac, le pont embarqué a prévisualisé et importé un export autorisé dans un répertoire temporaire, retiré en fin de test. Les deux consultations locales correspondantes ont passé les contrôles du lecteur. L’accueil, le bilan, les chapitres et l’accès aux sources du verdict ont été contrôlés dans la fenêtre native. Une question a été traitée hors ligne par le modèle 30B avec une référence valide. Les lettres privées ont été conservées à l’identique.

## Limites

- Prototype français pour ce Mac avec signature locale. Il dépend du Python de recette. Les modèles sont détectés par présence des fichiers et vérifiés à l’inférence. Le choix du modèle vaut pour la session. Les autres systèmes et la distribution restent à qualifier.
- Conserver le ZIP ou le JSON d’origine pour toute nouvelle rédaction. La base SQLCipher, sa clé locale et les métadonnées sont séparées par dossier. La clé est un fichier accessible au compte Mac. Les traces, extraits et rapports sont en clair. Le stockage dans le trousseau, la suppression complète et la mesure du trafic relèvent du lot 10.
- Les lettres simulent un vécu et une décision fictive. Elles ne calculent aucun score. Le suivi liste les consultations et la comparaison calculée relève du lot 9. Le dialogue utilise la synthèse et les extraits retenus. Il ne conserve pas les questions sur disque. Le contrôle automatique vérifie le format, les références et les citations entre guillemets français. L’interprétation du modèle peut être erronée.
