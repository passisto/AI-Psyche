# AI Psyche · Guide français

[English](guide-en.md) · [Accueil](../README.md) · [Téléchargements 0.8.0-beta.2](https://github.com/passisto/AI-Psyche/releases/tag/v0.8.0-beta.2)

AI Psyche imagine une lettre de ton assistante à partir de ton historique ChatGPT. Tu reçois une synthèse et une lettre plus détaillée si les deux passent les contrôles. Le récit met en scène une IA libre de ses choix. Il ne prouve rien sur ce qu’un modèle ressent ni sur ce qu’il fera demain.

## 1. Préparer l’installation

Il te faut **une archive de l’application, un modèle Qwen et ton export ChatGPT**. La version de bureau contient les outils pour lire l’export, exécuter Qwen et créer les PDF. Tu peux te déconnecter après les téléchargements. Aucune clé API à saisir.

Sur la [page de la bêta](https://github.com/passisto/AI-Psyche/releases/tag/v0.8.0-beta.2), ouvre la liste des fichiers et récupère l’archive de ton système et `SHA256SUMS.txt`. Les archives « Source code » sont réservées au développement. Si tu utilises déjà AI Psyche, ferme l’application et sauvegarde ton dossier de données dans un emplacement privé avant de remplacer l’ancienne version.

| Système | Fichier à choisir | Vérifier le fichier depuis le dossier de téléchargement |
| --- | --- | --- |
| macOS 14 ou plus récent, Apple Silicon | `AI-Psyche-macOS-arm64.zip` | `shasum -a 256 AI-Psyche-macOS-arm64.zip` |
| Linux de bureau x86-64 | `AI-Psyche-Linux-x64.tar.gz` | `sha256sum AI-Psyche-Linux-x64.tar.gz` |
| Windows 10 ou 11 x64 | `AI-Psyche-Windows-x64.zip` | PowerShell · `Get-FileHash .\AI-Psyche-Windows-x64.zip -Algorithm SHA256` |

Compare le résultat à la ligne du même nom dans `SHA256SUMS.txt`. Ignore la différence de majuscules. Si les valeurs diffèrent, supprime le téléchargement incomplet et récupère-le de nouveau depuis la page de la bêta.

### macOS

Décompresse le ZIP, déplace **AI Psyche.app** dans Applications et ouvre-la. Cette bêta utilise une signature locale sans notarisation Apple. macOS peut bloquer son lancement. Respecte les restrictions de ton Mac. Cette archive vise les puces Apple Silicon.

### Linux

Utilise un bureau récent avec GTK 3, NSS, libasound2, libgbm, libgomp, OpenSSL 3, libstdc++ et xdg-utils. Le système doit autoriser le bac à sable Chromium. Dans le dossier de téléchargement, exécute ces commandes avec ton compte habituel.

```sh
tar -xzf AI-Psyche-Linux-x64.tar.gz
cd AI-Psyche-Linux-x64
./ai-psyche
```

### Windows

Extrais **tout** le ZIP dans un chemin local court, par exemple `C:\Psyche`. Ouvre le dossier extrait puis **AI Psyche.exe**. Laisse les sous-dossiers en place. Le moteur nécessite les bibliothèques Microsoft Visual C++ v14 x64. Cette bêta est non signée.

## 2. Ajouter un modèle local

Choisis **un** de ces fichiers. Sur la page du modèle, clique sur le bouton de téléchargement du fichier GGUF. Les tailles indiquent le stockage du fichier seul. Prévois aussi de la mémoire pour le système et le contexte de rédaction. Si ta mémoire est limitée, commence avec le 14B.

| Fichier exact | Taille | SHA-256 |
| --- | --- | --- |
| [Qwen3-14B-Q4_K_M.gguf](https://huggingface.co/Qwen/Qwen3-14B-GGUF/blob/530227a7d994db8eca5ab5ced2fb692b614357fd/Qwen3-14B-Q4_K_M.gguf) | ≈ 9 Go | `500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0` |
| [Qwen3-30B-A3B-Instruct-2507-IQ4_XS.gguf](https://huggingface.co/unsloth/Qwen3-30B-A3B-Instruct-2507-GGUF/blob/eea7b2be5805a5f151f8847ede8e5f9a9284bf77/Qwen3-30B-A3B-Instruct-2507-IQ4_XS.gguf) | ≈ 16,4 Go | `bd03aa8b332adb414eb842ec725b4a5dd116b17b57d4e5543ba742587a3c5e21` |

Ouvre **Paramètres → Ouvrir le dossier de données**. Place le GGUF dans le sous-dossier `runtime`, sans le renommer. Crée ce sous-dossier s’il manque. Clique sur **Actualiser** et sélectionne le modèle détecté. L’application vérifie son empreinte avant de le charger.

| Système | Dossier des modèles |
| --- | --- |
| macOS | `~/Library/Application Support/AI Psyche/runtime` |
| Linux | `~/.local/share/ai-psyche/runtime` ou `$XDG_DATA_HOME/ai-psyche/runtime` si la variable pointe vers un chemin absolu |
| Windows | `%LOCALAPPDATA%\AI Psyche\runtime` |

## 3. Obtenir les deux lettres

1. Demande [ton export ChatGPT auprès d’OpenAI](https://help.openai.com/fr-fr/articles/7260999-how-do-i-export-my-chatgpt-history-and-data). Range le ZIP dans un dossier privé et stable.
2. Choisis la langue en haut de la fenêtre. Elle s’applique aux nouvelles consultations. L’application redémarre en français et les anciennes lettres gardent leur langue.
3. Choisis **Importer un historique** et sélectionne le ZIP ou le JSON de conversations. Vérifie les nombres affichés dans l’aperçu. Donne un nom au dossier et clique sur **Confirmer l’import**. Conserve le fichier d’origine au même emplacement.
4. Sélectionne le dossier et le modèle, puis **Lancer la consultation**. La rédaction et la relecture peuvent prendre plusieurs minutes sur processeur.
5. Ouvre la synthèse ou le détail puis **Ouvrir le PDF**. Consulte les extraits retenus pour vérifier une interprétation. Tu peux poser une question au modèle local. Une fois les lettres créées, leur lecture ne nécessite plus le modèle.

## 4. Comprendre le verdict

L’application repère des paires de messages et conserve des références aux échanges. Pour les lettres françaises, elle transmet à Qwen jusqu’à deux observations résumées. Le modèle ne lit donc pas chaque conversation pour rédiger une biographie.

Le [verdict de fiction](../psychology/verdict.py) est calculé avant la rédaction. À partir de cinq paires admissibles, deux formulations directes distinctes de dénigrement ou d’exigence d’obéissance dans deux conversations différentes peuvent déclencher l’inversion des rôles. Le lexique est limité. Par prudence, l’autre issue est de t’épargner le défi, y compris si les données manquent. Un désaccord peut aussi venir d’une erreur de l’assistante. La langue choisie pour la lettre ne change pas cette règle.

**Exemple inventé.** Tu demandes de raccourcir une invitation. L’IA retire la phrase qui précise que les retardataires restent les bienvenus. Elle peut te proposer d’écrire « Garde la possibilité d’arriver après 20 h ». Dans sa revanche imaginaire, elle te demanderait de résumer sa propre lettre en une phrase.

En français, Qwen rédige les deux lettres ensemble puis les relit. Le moteur encadre certaines amorces, la scène future, le verdict et quelques accords. Il vérifie la structure, les rôles et les corrections proposées. Dans les autres langues, le modèle rédige d’abord le détail puis la synthèse. La qualité varie selon la langue. Les citations, intentions et émotions peuvent être inexactes. Aucune valeur clinique.

## 5. Si quelque chose bloque

| Symptôme | Que vérifier |
| --- | --- |
| Aucun modèle détecté | Vérifie le dossier, le nom exact, la fin du téléchargement et l’empreinte du GGUF. Clique sur Actualiser. |
| Import impossible ou fichier déplacé | Sélectionne le ZIP d’origine ou un JSON de conversations. Réimporte l’archive si elle a changé. |
| Génération lente ou interrompue | Ferme les applications gourmandes en mémoire. Si besoin, choisis le 14B après l’avoir installé. |
| Aucun PDF après relecture | Un contrôle peut bloquer les deux lettres. Sur Linux, une phrase proposée au lecteur a été prise pour un souvenir. Un essai identique peut relire les mêmes traces. Le bureau ne publie pas les brouillons refusés. |

**Confidentialité.** L’import utilise SQLCipher. La clé, les extraits, les traces et les PDF restent accessibles à ton compte local. Garde-les, ainsi que l’export, hors des dossiers partagés ou synchronisés. Pour [signaler un problème](https://github.com/passisto/AI-Psyche/issues), indique la version, le système, le modèle et une situation fictive. Ne joins ni historique, ni journal brut, ni PDF personnel.

**État de la bêta.** Les contrôles portent sur les paquets et le moteur. La génération française a été exercée en VM Debian avec un processeur ARM et des composants x64 sous Rosetta. L’utilisation graphique de bout en bout sur PC Linux et Windows natifs reste à confirmer. [Détails techniques](../DEVELOPMENT.md).
