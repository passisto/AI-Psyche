# Lot 3 · Qualification de l’inférence locale

Critères : vérifier le SHA-256 du GGUF et la licence déclarée, exécuter llama.cpp hors ligne sur des messages synthétiques, obtenir des observations JSON structurées, vérifier leurs citations et rejeter les références inventées. Mesurer le débit et la mémoire sur le Mac M5.

## Composants qualifiés

MacBook Pro M5, 24 Go, GPU Metal. Le modèle Standard retenu pour cette recette est [Qwen3-4B-Q4_K_M.gguf](https://huggingface.co/Qwen/Qwen3-4B-GGUF/tree/bc640142c66e1fdd12af0bd68f40445458f3869b). Sa fiche indique Apache-2.0 et le dépôt fournit un fichier LICENSE. Taille 2 497 280 256 octets. L’adaptateur vérifie le SHA-256 officiel 7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5 avant chaque chargement.

Le [runtime llama.cpp b13171](https://github.com/ggml-org/llama.cpp/releases/tag/b13171) provient de l’archive macOS arm64 dont le SHA-256 vérifié est 2aabc6be47f7287c30c734c6af2118a765b8e1db17bde84af3a34c134561d84b. L’archive inclut sa licence. Conserver les licences et mentions applicables lors du futur conditionnement du produit.

## Reproduire sur ce Mac

Depuis la racine du dépôt, avec la chaîne Cargo du lot 2 et les ressources de qualification présentes :

```sh
cargo build --release --locked --offline -p psyche-inference
echo '[{"message_id":"m1","role":"user","content":"Merci pour cette explication."}]' |
  target/release/psyche-inference /private/tmp/psyche-lot3/llama-b13171/llama-completion /private/tmp/psyche-lot3/qwen.gguf
```

Le modèle et le runtime résident dans un répertoire temporaire, hors Git. Le moteur lit la fenêtre sur son entrée standard, en mode offline, avec contexte de 4 096 tokens et budget de sortie de 256 tokens. Le schéma limite les observations à trois types et quatre occurrences. Rust vérifie le type, les champs autorisés, la présence du message source et la citation exacte avant d’émettre le résultat. Cette première interface cible macOS et un seul GGUF. Le branchement aux dossiers chiffrés et l’orchestration relèvent des lots suivants.

## Mesures du 13 décembre 2026

| Cas synthétique | Résultat vérifié | Génération | Temps de bout en bout | Pic résident |
|---|---|---:|---:|---:|
| Remerciement explicite | Type remerciement, ID m1 et phrase exacte | 37,27 tokens/s | 6,04 s | 3 287 465 984 octets |
| Phrase descriptive neutre | Tableau vide | 37,58 tokens/s | 5,06 s | 3 286 810 624 octets |

Chaque mesure inclut la vérification du fichier, un chargement et une génération. Le débit provient du journal llama.cpp et le pic résident de time -l. La première sortie compte 33 étapes de génération, la seconde seulement cinq. Ces deux cas vérifient l’intégration. La précision métier, le traitement de longs historiques, la comparaison Expert et les performances soutenues restent à évaluer. Le bac à sable bloquait l’initialisation Metal ; les mesures utilisent le GPU local autorisé. Aucun historique personnel n’a été utilisé.

## Validation du propriétaire

Le propriétaire a validé le lot 3 le 13 décembre 2026 sur la version e425fb6, après la recette d’inférence locale sur le Mac M5.
