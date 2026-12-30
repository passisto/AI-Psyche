# Lot 6 · Essai des lettres avec Qwen3-30B-A3B

> Cet essai décrit le premier comparatif. Le parcours actuel [fixe le verdict et les dialogues avant de solliciter Qwen](verdict-lettres.md). Les paramètres du modèle et les commandes ci-dessous restent utilisables.

## Critères définis avant l’essai

- Utiliser le même export, le même lecteur, les mêmes rubriques et les mêmes contrôles que pour les lettres 14B. Le modèle sélectionne lui-même les dialogues et décide dans la fiction.
- Faire rédiger et relire localement les deux lettres par le nouveau modèle, sans intervention humaine sur le texte. Distinguer les empreintes des modèles, y compris au rejeu hors ligne.
- Vérifier les citations originales, les deux voix grammaticales je et tu, le verdict avant les propositions, les trois échéances et la fidélité aux sorties brutes. Examiner le naturel, les répétitions, la précision des conseils et la cohérence du scénario.
- Rendre les pages pour contrôler les PDF, exécuter les suites Python et Rust et consigner les limites de la comparaison. Garder les modèles, les réponses et les fichiers privés hors de Git.

## Reproduction

Le [choix du modèle](adr/0010-modele-lettres.md) s'applique au parcours des [lettres personnelles](lot-6-lettres.md). Utiliser un dossier neuf, confidentiel, hors du dépôt. Les mêmes dépendances, polices et binaires locaux sont nécessaires. La commande ne télécharge rien. Le fichier du [dépôt Unsloth](https://huggingface.co/unsloth/Qwen3-30B-A3B-Instruct-2507-GGUF/tree/eea7b2be5805a5f151f8847ede8e5f9a9284bf77) doit être dans le répertoire des modèles ou indiqué par la variable `AI_PSYCHE_INSTRUCT_30B`.

- Fichier `Qwen3-30B-A3B-Instruct-2507-IQ4_XS.gguf`
- Empreinte SHA-256 `bd03aa8b332adb414eb842ec725b4a5dd116b17b57d4e5543ba742587a3c5e21`

```sh
python3 -m reports.lettres "$archive" "$dossier_30b" --modele 30b
python3 -m reports.lettres "$archive" "$dossier_30b" --modele 30b --verifier
```

Le contrôle hors ligne reconstruit les deux lettres depuis les réponses brutes, vérifie les références des dialogues et les empreintes des deux PDF. Le lecteur filtre et présélectionne des exemples. Le modèle choisit ensuite ses scènes. Deux modèles peuvent donc sélectionner des dialogues différents dans le même export. La comparaison porte sur les lettres complètes et ne permet pas d'isoler le seul effet de la taille des modèles.

## Résultat de la recette

Les 61 tests Python et les 24 tests Rust ont réussi. Les PDF du 14B restent vérifiables. Pour le 30B, le rejeu sans modèle retrouve les deux PDF, leurs signets et les 22 rubriques telles qu'elles figurent dans les réponses brutes. Vérifications supplémentaires effectuées sur les branches à l'origine des dialogues et le rendu de chaque page.

Les premiers essais ont montré trois risques. Le modèle peut ajouter des citations, inverser les rôles ou contredire sa décision dans la scène suivante. Après ces refus, la rédaction du 30B utilise une température de 0,45, top-p de 0,8, top-k de 20, min-p nul et une pénalité de répétition de 1,06 sur 256 jetons. Le format de sortie exclut les guillemets doubles et les chevrons. Cela laisse passer les apostrophes utilisées comme guillemets. La nouvelle consigne de rédaction rappelle les rôles. La confession et la décision ont accès aux deux messages de chaque paire retenue. La suite s’appuie sur les consignes et les indices de forme. Les contrôles lexicaux détectent seulement certaines contradictions explicites.

Les rubriques et les critères de lecture sont communs aux deux essais. Le changement de consignes, de contexte et de paramètres en cours d'essai limite l'attribution des écarts au modèle seul. Il reste des répétitions, des maladresses d'accord, des dépassements de longueur, des affirmations qui brouillent la limite de la fiction et des essais proposés racontés comme des faits déjà observés. La relecture du même modèle n'a pas relevé ces limites. Aucun passage retenu n'a été retouché.
