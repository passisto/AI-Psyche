# Qwen3-30B-A3B · AI Psyche

[Français](#français) · [English](#english) · [Commandes / Commands](#commandes--commands) · [AI Psyche](../README.md)

## Français

### Reproduire le test synthétique sur Mac

1. Installe [llama.cpp b13171](https://github.com/ggml-org/llama.cpp/releases/tag/b13171) pour macOS ARM64 et ajoute le dossier de `llama-bench` au `PATH`. Le binaire testé indique le commit `88405c1af`.
2. Télécharge le [GGUF IQ4_XS du guide](../docs/guide-fr.md#2-ajouter-un-modèle-local). Ouvre un terminal dans le dossier du modèle. Lance les [commandes ci-dessous](#commandes--commands). La vérification SHA-256 doit réussir pour lancer le test. Aucune conversation ni installation d’AI Psyche n’est nécessaire.
3. Compare les résultats aux [échantillons Mac](macos-m5-llama-bench.json). Sur le M5 avec Metal et 24 Gio de mémoire unifiée, chaque épreuve a été répétée trois fois. `n_prompt=512` mesure la lecture de l’entrée et `n_gen=128` la génération. `avg_ts` est la moyenne de `samples_ts` en jetons par seconde, à l’arrondi près. Le champ `model_size` décrit les tenseurs. Le fichier GGUF complet occupe 16 378 073 504 octets.

### Vérifier les temps sous Linux

Les [données Linux](linux-arm64-vm.json) résument une exécution hors ligne sur un historique privé dans une VM Debian ARM64. Les deux appels à `llama-completion` utilisent une sortie JSON contrainte et une graine de 42. Le modèle rédige les deux lettres à une température de 0,28 puis propose des corrections à température nulle.

- Durée cumulée des appels au modèle · 340,08 + 115,62 = **455,70 s**.
- Débit effectif de rédaction · 1 439 ÷ 340,08 ≈ **4,23 jetons/s**. Le tokenizer du même GGUF a recompté les jetons du JSON conservé, sans ajouter de jeton initial ni interpréter les jetons spéciaux. Les 156 jetons de la relecture correspondent aux corrections.
- Le chronomètre inclut le démarrage des processus, le chargement du modèle et la lecture des entrées. Le débit brut de décodage reste inconnu. Le contrôle final a pris une réponse suggérée pour un souvenir et a bloqué les deux PDF.

Seuls les calculs sont reproductibles à partir des agrégats Linux. L’historique, les requêtes, les réponses et les journaux privés restent hors du dépôt. Les résultats synthétiques Mac conservent les échantillons d’origine sans chemin local ni horodatage.

## English

### Reproduce the synthetic Mac benchmark

1. Install [llama.cpp b13171](https://github.com/ggml-org/llama.cpp/releases/tag/b13171) for macOS ARM64 and add the directory containing `llama-bench` to your `PATH`. The tested binary reports commit `88405c1af`.
2. Download the [IQ4_XS GGUF in the guide](../docs/guide-en.md#2-add-one-local-model). Open a terminal in the model directory and run the [commands below](#commandes--commands). The benchmark runs only if the SHA-256 check passes. You can run it without AI Psyche or a chat export.
3. Compare your results with the [Mac samples](macos-m5-llama-bench.json). Each test ran three times on an M5 with Metal and 24 GiB of unified memory. `n_prompt=512` measures prompt processing and `n_gen=128` measures generation. `avg_ts` is the mean of `samples_ts` in tokens per second, subject to rounding. The `model_size` field describes tensor size. The complete GGUF file takes up 16,378,073,504 bytes.

### Check the Linux timings

The [Linux measurements](linux-arm64-vm.json) summarize one offline run on a private chat export in a Debian ARM64 VM. Both `llama-completion` calls used constrained JSON output and seed 42. The model drafted both French letters at temperature 0.28 and proposed edits at temperature zero.

- Combined model calls · 340.08 + 115.62 = **455.70 s**.
- Effective drafting throughput · 1,439 ÷ 340.08 ≈ **4.23 output tokens/s**. The same GGUF tokenizer recounted the saved JSON output without adding a beginning-of-sequence token or parsing special tokens. The 156 proofreading tokens represent suggested edits.
- The timer includes process startup, model loading and prompt processing. Raw decoding speed is unknown. Final validation mistook a suggested reply for a memory and blocked both PDFs.

The Linux aggregates let you check the arithmetic. Repeating the exact run would require the private input. The repository excludes chat history, prompts from the run, model responses and private logs. The synthetic Mac results retain the original samples with local paths and timestamps removed.

## Commandes / Commands

```sh
MODEL="Qwen3-30B-A3B-Instruct-2507-IQ4_XS.gguf"
SHA256="bd03aa8b332adb414eb842ec725b4a5dd116b17b57d4e5543ba742587a3c5e21"
printf '%s  %s\n' "$SHA256" "$MODEL" | shasum -a 256 -c - >&2 &&
  llama-bench -m "$MODEL" -p 512 -n 128 -r 3 -t 4 -ngl 99 -o json
```
