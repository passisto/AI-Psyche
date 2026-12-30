# Portage du bureau Linux et Windows

## Critères fixés avant développement

- Livrer séparément une archive Linux x86-64 et une archive Windows x64, avec un lanceur, l’interface des neuf écrans, le moteur local et les instructions de démarrage.
- Conserver le parcours validé sur Mac, le même import Rust SQLCipher, les lettres 14B et 30B, leurs références et les deux PDF. Ne toucher ni à l’application Mac installée ni aux dossiers privés.
- Charger l’interface et ses polices sans CDN ni serveur. Garder les modèles hors dépôt et hors archives. Indiquer comment les installer localement. Un modèle absent ou incorrect ne doit jamais provoquer un repli distant.
- Tester les chemins par système, les caractères français, la génération synthétique, les erreurs, le contenu des distributions et l’interface. Vérifier les architectures des programmes et exécuter les suites du README.
- Identifier séparément les contrôles exécutés sur Mac et les essais natifs restant à réaliser. Exclure les données personnelles, les clés et les bases de chaque livraison.

## Première ouverture

Les archives et `SHA256SUMS.txt` se trouvent dans `~/Library/Application Support/AI Psyche/distributions` sur le Mac de construction. Chaque archive contient un fichier `LIRE-MOI.txt` à sa racine. Elles ne contiennent aucun historique, rapport personnel ou modèle. Elles ne synchronisent pas l’import effectué sur Mac.

| Plateforme | Archive | Démarrage après extraction | Dossier des poids |
| --- | --- | --- | --- |
| Windows 10 ou 11 x64 | `AI-Psyche-Windows-x64.zip` | `AI Psyche.exe` | `%LOCALAPPDATA%\AI Psyche\runtime` |
| Linux de bureau x86-64 | `AI-Psyche-Linux-x64.tar.gz` | `./ai-psyche` | `~/.local/share/ai-psyche/runtime` ou `$XDG_DATA_HOME/ai-psyche/runtime` |

Prévoir le runtime Microsoft Visual C++ v14 x64 sous Windows. Sur Linux, viser un bureau récent avec GTK 3, glibc 2.35 ou ultérieure, OpenSSL 3, libstdc++ fournissant GLIBCXX_3.4.30, libgomp, les bibliothèques de Chromium et un bac à sable fonctionnel. Le contrôle statique ne garantit pas la disponibilité de ces bibliothèques. Les deux versions sont destinées au processeur.

Depuis `~/Library/Application Support/AI Psyche/runtime` sur le Mac, copier au choix `Qwen3-14B-Q4_K_M.gguf` (9 Go) ou `Qwen3-30B-A3B-Instruct-2507-IQ4_XS.gguf` (16,4 Go) dans le dossier indiqué. L’application crée ce dossier au démarrage. Sous **Paramètres**, utiliser **Dossier de données**, puis **Actualiser** après la copie. Le nom exact détermine la détection. Le contrôle de l’empreinte a lieu au premier appel du moteur. L’interface, l’import et la consultation des rapports présents restent utilisables sans charger le modèle.

## Compte rendu de recette

- 69 tests Python dont le circuit de génération synthétique des PDF, 24 tests Rust et 3 tests Flutter réussis. L’analyse statique Flutter est passée. Les tests des conventions Windows vérifient les chemins et le passage du texte et du schéma par fichiers temporaires sur un hôte Mac.
- Le test de la fenêtre Electron sur Mac emploie la même compilation Flutter et un dossier utilisateur temporaire. La sélection est simulée. L’import Rust d’un fichier JSON avec nom accentué, la lecture des métadonnées via le pont et la première requête du bureau fonctionnent. Un premier essai avait révélé une demande de police distante, bloquée par la politique de contenu. Après correction, la recette ne signale plus cette demande.
- Extraction des deux archives, contrôle des CRC ZIP, des liens et droits Linux, des en-têtes PE32+ ou ELF x86-64 du lanceur, de Python, de l’importateur et de llama.cpp. Examen des dépendances dynamiques et des ressources embarquées. Les fichiers distribués ont été vérifiés contre la présence de chemins du profil de développement, de bases, de clés et de poids.
- Le Python du Mac a exécuté pour chaque distribution le moteur de lettres extrait avec ses polices DejaVu, sur des données synthétiques et une inférence simulée. Le contrôle retrouve les sept sections du bilan et les quinze chapitres du rapport. Les deux empreintes du fichier de contrôle ont été recalculées.
- Les binaires Windows et Linux n’ont pas été exécutés sur leur système cible. L’application Mac installée et sa base restent inchangées. Les poids, l’export privé et la base utilisateur n’ont pas été copiés.

## Essais à mener sur chacun des deux PC

Vérifier le démarrage hors réseau, la sélection d’un ZIP puis d’un JSON, le refus après modification, l’import SQLCipher, le chargement effectif des modèles, l’annulation sans processus résiduel, la création des deux PDF et leur ouverture dans le lecteur local. Après redémarrage, contrôler les échanges sources et poser une question. Vérifier également l’absence de trafic pendant ce parcours, la compatibilité des caractères non latins et le comportement de la veille. Le [choix technique](adr/0012-portages-bureau.md) conserve les limites du lot 7 sur les dossiers privés. La clé de base reste un fichier, les métadonnées et les lettres sont en clair. Les archives de recette ne sont pas signées.

## Reproduction de la construction sur le Mac

Reprendre les variables du [lot 7](lot-7.md) et les caches Rust et Flutter déjà installés. Utiliser Python 3.12 et Node pour la recette. Les paquets publics requis sont téléchargés uniquement en préparation. Le cache des portages et les livraisons restent hors du dépôt.

```sh
export PYTHON="$AI_PSYCHE_PYTHON"
export PORTS="$DEVROOT/ports"
export PATH="$PORTS/bin:$PATH"
out="$DEVROOT/../distributions"
mkdir -p "$PORTS/bin"
rustup target add x86_64-unknown-linux-gnu x86_64-pc-windows-gnullvm
"$PYTHON" -m pip install --target "$PORTS/zig" ziglang==0.14.1
"$PYTHON" -m pip install --target "$PORTS/utils" zstandard==0.26.0
"$PYTHON" apps/ports/fetch.py
for target in win_amd64 manylinux_2_28_x86_64
do
  "$PYTHON" -m pip download --only-binary=:all: --platform "$target" --implementation cp --python-version 312 --abi cp312 --dest "$PORTS/$target" reportlab==4.4.10 pypdf==6.21.4 pillow==13.0.0 charset-normalizer==3.5.3
done
ditto -x -k "$PORTS/electron-v45.8.2-darwin-arm64.zip" "$PORTS/mac-test"
```

Construction et contrôles après préparation, depuis la racine du dépôt, avec le moteur Flutter web préchargé.

```sh
apps/ports/cross.sh
cargo build --release --locked --offline -p psyche-importer
(cd apps/flutter_app && flutter --suppress-analytics pub get --offline && flutter --suppress-analytics build web --release --no-pub --no-web-resources-cdn --csp)
"$PYTHON" -B apps/ports/smoke.py
"$PYTHON" -B apps/ports/package.py windows "$out"
"$PYTHON" -B apps/ports/package.py linux "$out"
"$PYTHON" -B apps/ports/verify.py "$out"/AI-Psyche-Linux-x64.tar.gz "$out"/AI-Psyche-Windows-x64.zip
(cd "$out" && shasum -a 256 AI-Psyche-Linux-x64.tar.gz AI-Psyche-Windows-x64.zip > SHA256SUMS.txt && shasum -a 256 -c SHA256SUMS.txt)
```

## Mise à jour après essais en VM

Le [rapport de recette en machines virtuelles](recette-vm.md) distingue les contrôles réalisés sous Debian, les résultats du moteur Windows sous Wine et les validations restantes sous Windows natif. Il décrit également le kit autonome de relance des tests.
