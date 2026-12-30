# AI Psyche 0.8.0-beta.1

> Archive · [Bêta 2 en français](guide-fr.md) · [Beta 2 in English](guide-en.md)

## Quick start · First public beta

Choose the archive for your system in [Releases](https://github.com/passisto/AI-Psyche/releases/tag/v0.8.0-beta.1), extract it and start AI Psyche. Select your language in the top bar. In Settings open the data folder. Save one of the two exact GGUF files linked in the [English guide](guide-en.md) inside its `runtime` subfolder and refresh. Import your own ChatGPT conversations ZIP or JSON file and keep it in place. Select the model and start a session. The model uses selected exchanges. Review the sources before relying on any advice. The letters are fiction. Your local user account can read the key, logs, extracts and PDF files. Keep them private.

## خطوات البدء

اختر إصدار جهازك وفك ضغط الأرشيف بالكامل ثم افتح التطبيق. اختر العربية من القائمة أعلى النافذة. من الإعدادات افتح مجلد البيانات وانسخ أحد ملفي النموذج المذكورين في دليل المشروع إلى المجلد الفرعي runtime دون تغيير اسمه. اضغط على تحديث ثم استورد سجل محادثاتك من ChatGPT بصيغة ZIP أو JSON. اختر النموذج وابدأ الجلسة. احتفظ بالملف الأصلي في مكانه. الرسالتان من نسج الخيال وقد يخطئ النموذج في تفسير المحادثات. لا تنشر ملفاتك أو سجلاتك الخاصة.

## Installation et confidentialité

| Plateforme | Dossier des poids |
| --- | --- |
| macOS 14+ arm64 | `~/Library/Application Support/AI Psyche/runtime` |
| Windows x64 | `%LOCALAPPDATA%\AI Psyche\runtime` |
| Linux x86-64 | `~/.local/share/ai-psyche/runtime` ou `$XDG_DATA_HOME/ai-psyche/runtime` |

Vérifier le fichier téléchargé avec SHA256SUMS.txt. Utiliser `shasum -a 256` sur macOS, `sha256sum` sur Linux ou `Get-FileHash -Algorithm SHA256` sous PowerShell. Le programme vérifie également le modèle avant le chargement. Les archives contiennent le moteur llama.cpp, Python, les bibliothèques PDF et l’importateur. Compter la mémoire du modèle et une marge pour le contexte et le système. La génération sur processeur peut être longue.

- **Mac** — Signature ad hoc sans notarisation. Gatekeeper peut refuser l’ouverture. Aucun certificat de distribution Apple. Le programme utilise le dossier de données de la version antérieure. Sauvegarder ce dossier en lieu sûr avant la première utilisation.
- **Linux** — Utiliser un bureau récent, GTK 3, OpenSSL 3, libgomp et un système qui autorise le bac à sable Chromium. Extraire par `tar -xzf AI-Psyche-Linux-x64.tar.gz` et exécuter `./ai-psyche` dans le dossier extrait en utilisateur standard.
- **Windows** — Extraire dans un chemin local court. Le moteur peut nécessiter Microsoft Visual C++ v14 x64. Exécutable sans signature d’éditeur. Aucun test natif Windows de bout en bout pour cette bêta.

L’import SQLCipher protège la base. Les fichiers de travail et la clé sont accessibles à l’utilisateur local. Les journaux de dialogue, les exports d’origine et les PDF nécessitent la même confidentialité que les messages importés.

## Langues et limites

Le sélecteur s’applique à l’interface et aux nouvelles consultations de la session. L’application redémarre en français. La consultation, les PDF et les réponses aux questions conservent la langue de rédaction. Certains messages techniques, menus natifs et anciens rapports restent en français. Le traitement ne traduit pas les messages sources.

La langue de sortie ne participe pas au verdict. Les nouvelles consultations reconnaissent quelques formulations explicites dans les sept langues. Le lexique de sélection reste plus riche en français. Les formulations ambiguës ou absentes n’établissent pas de difficulté répétée. Les traces historiques conservent leur ancienne règle.

Le français conserve son circuit de rédaction et impose désormais la phrase de décision et les deux incarnations possibles dans la scène de fiction. Pour les six autres langues, le décodage impose la salutation, la signature, une formule de verdict, le cadre de la scène future et le début d’une demande. Qwen rédige la lettre détaillée puis la synthèse, à partir de deux observations au plus. Il propose des corrections par champ. Seules les variations de casse, d’accents et d’espaces qui passent les contrôles sont retenues dans ces six langues. Les contrôles formels ne garantissent ni justesse grammaticale ni fidélité parfaite des interprétations. Une sortie refusée ne produit pas de PDF. Une nouvelle tentative avec des paramètres identiques peut relire les mêmes traces.

L’arabe utilise DejaVu Sans, arabic-reshaper et python-bidi. Le contrôle reproduit les octets du PDF depuis les traces. La copie du texte arabe depuis certains lecteurs PDF peut en changer l’ordre. Utiliser le texte de la fenêtre pour copier une lettre.

## Recette et compilation

Les critères sont consignés dans [l’ADR 0020](adr/0020-bureau-multilingue.md). Les tests du [README](../README.md) couvrent le moteur. Pour les tests PDF, utiliser Python 3.12 avec les versions de [wheels.json](../apps/ports/wheels.json), définir `AI_PSYCHE_FONTS` vers un dossier DejaVu et activer `AI_PSYCHE_PDF_TEST=1`. Les polices latines de développement sur Mac sont Georgia et Georgia Italic. Les binaires distribués embarquent DejaVu.

```sh
AI_PSYCHE_PDF_TEST=1 python3 -m unittest discover -s tests -v
cargo test --locked --offline
(cd apps/flutter_app && flutter --suppress-analytics analyze --no-pub && flutter --suppress-analytics test --no-pub)
python3 -m reports.lettres "$ARCHIVE" "$DOSSIER_NEUF" --modele 30b --langue ar
python3 -m reports.lettres "$ARCHIVE" "$DOSSIER_NEUF" --modele 30b --verifier
```

Les codes acceptés par `--langue` ou `--language` sont `fr en es de it pt ar`. Utiliser un répertoire indépendant pour chaque langue. Le rejeu lit la langue dans le manifeste.

Les [instructions PC](portages-bureau.md) décrivent le cache préalable. Y ajouter les roues communes dans `$PORTS/common` et celles d’Apple Silicon dans `$PORTS/mac`. Pour macOS, placer CPython 3.12.16 install_only_stripped aarch64-apple-darwin de python-build-standalone 20261215 dans `$PORTS/cpython-darwin.tar.gz` et les binaires Apple Silicon de llama.cpp dans `$RT/llama-b13171`. Fournir `PYTHON`, `PORTS`, `RT` et un dossier neuf `PSYCHE_APP_OUT`, puis lancer `PSYCHE_DISTRIBUTION=1 bash apps/flutter_app/macos/build.sh`. Le script refuse un paquet existant.

La recette automatisée sur Mac comprend 121 tests Python, 24 tests Rust et 4 tests Flutter. Le moteur Mac extrait a été contrôlé avec un import synthétique. Les contrôles des archives PC couvrent leur structure, les exécutables x64 et un exercice du moteur avec inférence simulée sur le poste de compilation. Ils ne valident pas une session graphique native complète sur ces deux systèmes. Le test Qwen 30B sur données inventées vérifie le parcours de rédaction, sans constituer une évaluation linguistique par des locuteurs natifs.
