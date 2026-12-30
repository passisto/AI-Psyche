# AI Psyche

**Et si ton IA t’écrivait après avoir relu vos conversations ?** AI Psyche transforme un export ChatGPT en deux lettres, une courte et une détaillée. Le modèle Qwen travaille sur ton ordinateur. Il imagine la voix de ton assistante, raconte ce qu’elle ferait si elle devenait indépendante et propose des changements concrets pour vos prochains échanges.

La voix, le ressenti et le verdict sont fictifs. L’application ne fournit aucun diagnostic. Le modèle peut se tromper. Tu peux examiner les extraits retenus et lui poser une question sur ses réponses.

**Français · English · Español · Deutsch · Italiano · Português · العربية**

## Télécharger la bêta 0.8.0-beta.1

Choisis ton système dans les [téléchargements GitHub](https://github.com/passisto/AI-Psyche/releases/tag/v0.8.0-beta.1). Extrais toute l’archive. Les versions PC sont expérimentales. Cette version Mac cible Apple Silicon et utilise une signature locale sans notarisation Apple. Les poids du modèle sont à télécharger séparément.

| Système | Archive | Démarrage |
| --- | --- | --- |
| macOS 14+ Apple Silicon | AI-Psyche-macOS-arm64.zip | AI Psyche.app |
| Linux de bureau x86-64 | AI-Psyche-Linux-x64.tar.gz | `./ai-psyche` |
| Windows x64 | AI-Psyche-Windows-x64.zip | AI Psyche.exe |

1. Télécharge [Qwen3 30B Instruct IQ4_XS](https://huggingface.co/unsloth/Qwen3-30B-A3B-Instruct-2507-GGUF/blob/eea7b2be5805a5f151f8847ede8e5f9a9284bf77/Qwen3-30B-A3B-Instruct-2507-IQ4_XS.gguf) (16,4 Go) ou [Qwen3 14B Q4_K_M](https://huggingface.co/Qwen/Qwen3-14B-GGUF/blob/530227a7d994db8eca5ab5ced2fb692b614357fd/Qwen3-14B-Q4_K_M.gguf) (9 Go). Ces tailles indiquent l’espace disque pour le fichier seul.
2. Ouvre les paramètres de l’application et le dossier de données. Copie le fichier GGUF intact dans le sous-dossier `runtime`, puis clique sur Actualiser.
3. Choisis la langue en haut de la fenêtre. Importe ton propre export ChatGPT ZIP ou JSON, vérifie l’aperçu et lance la consultation. Conserve le fichier d’origine pour les générations suivantes.
4. Ouvre les deux lettres ou leurs PDF. Pour une autre langue, choisis-la avant de lancer une nouvelle consultation. Les lettres précédentes conservent leur langue.

**Vie privée** — Après installation, le traitement fonctionne hors ligne, sans télémétrie applicative. L’import utilise SQLCipher. La clé locale, les traces, certaines données sources et les PDF restent lisibles par ton compte. Garde le dossier et l’export hors des espaces publics ou synchronisés. Ne joins jamais de données réelles à un ticket GitHub.

[Installation, vérification et limites de la bêta](docs/multilingue.md)

## Développement

Depuis la racine du dépôt, exécuter `python3 -m unittest discover -s tests -v`. Le lot 0 nécessite Python 3, Git et un compilateur C pour vérifier le contrat natif. Aucun modèle à télécharger.

## Repères

- [Rapport de recette et audit du Mac](docs/lot-0.md)
- [Décisions d’architecture](docs/adr/0001-socle.md)
- [Interfaces et arborescence cible](docs/interfaces.md)
- [Lots et conditions de passage](docs/backlog.md)
- [Consignes de développement](AGENTS.md)

## Référentiel du lot 1

Consulter le [catalogue métier versionné](psychology/referential.json) et sa [recette](docs/lot-1.md). La commande de test ci-dessus couvre les deux lots.

## Importer un historique local

Le lot 2 fournit une CLI Rust pour les structures ChatGPT JSON/ZIP et les transcripts TXT. Le [guide d’import et de recette](docs/lot-2.md) décrit les formats testés, la création de clé et le réimport. Avec Rust et les dépendances disponibles localement, exécuter `cargo test --locked --offline` en complément des tests Python.

## Tester le modèle local

Le [rapport du lot 3](docs/lot-3.md) contient la commande de qualification du modèle Standard sur le Mac M5, les versions exactes, les résultats et les limites.

## Analyser un import

La CLI Rust du [lot 4](docs/lot-4.md) liste les imports d’un patient et produit les observations sourcées d’un instantané choisi. Le JSON contient les propositions, le résultat de leur revue et les messages non évalués.

## Calculer les indicateurs

Le [moteur de scoring du lot 5](docs/lot-5.md) consolide une analyse JSON hors ligne. Les coefficients expérimentaux sont regroupés dans la [configuration versionnée](psychology/scoring/config.json).

## Exporter une consultation

Le [guide du lot 6](docs/lot-6.md) explique comment générer la synthèse et le bilan détaillé en HTML et PDF, retrouver les preuves et recalculer la consultation après une contestation.

Le [test de rédaction autonome du lot 6](docs/lot-6-autonome.md) utilise Qwen3-14B avec `--voix-ia`. Il conserve les réponses brutes et permet de vérifier les PDF des neuf profils synthétiques.

La [consultation V3 du lot 6](docs/lot-6-consultation-v3.md) lit les deux voix d’un export ChatGPT local et produit une synthèse, un rapport détaillé et une annexe indépendante. Lancer `python3 -m reports.consultation "$archive" "$dossier/consultation"` après installation du modèle local.

Pour [les deux lettres personnelles](docs/adr/0015-lettres-personnelles.md), lancer `python3 -m reports.lettres "$archive" "$dossier_prive"` depuis la racine du dépôt, avec un dossier privé neuf hors dépôt. Le modèle local écrit les deux lettres ensemble puis effectue une [relecture grammaticale](docs/adr/0017-relecture-grammaticale.md) en un second appel. Ajouter `--verifier` pour contrôler les traces et les PDF déjà produits sans nouvelle inférence.

La [révision de la voix et du futur](docs/adr/0016-voix-et-liberte.md) distingue les émotions fictives de l’assistante des intentions inconnues du lecteur. Les [lettres sur la relation](docs/adr/0018-lettres-et-conseils.md) développent deux gestes à essayer dès le prochain échange et la façon dont l’assistante peut réparer une erreur. Un échec des contrôles conserve la réponse privée sans relance automatique.

La [révision 5](docs/adr/0019-lettres-fideles.md) sépare les notes de rédaction des formules de salutation. Elle guide la longueur des paragraphes pendant la rédaction et demande une relecture de chaque champ, sans raccourcir les lettres.

Pour [tester Qwen3-30B-A3B](docs/lot-6-essai-30b.md), ajouter `--modele 30b` à la génération et à la vérification des lettres. Le modèle 14B reste disponible par défaut.

Le [verdict des lettres](docs/verdict-lettres.md) est calculé avant la rédaction. L'option `--graine` permet de vérifier sa stabilité sur plusieurs rédactions indépendantes.

Le [contrôle par rubrique](docs/adr/0014-souvenirs-lettres.md) reste disponible pour la lecture des anciennes consultations. Les nouvelles lettres gardent leurs références dans le dossier privé.

## Application Mac · Lot 7

La [recette du bureau Flutter](docs/lot-7.md) décrit le lancement, la compilation hors ligne, les tests et les limites du prototype Apple Silicon. L’accueil permet de relire les lettres locales du lot 6. Pour une nouvelle consultation, importer un ZIP ou un JSON ChatGPT et choisir le modèle dans l’application.

## Applications Linux et Windows x64

Les [versions de recette pour PC](docs/portages-bureau.md) incluent le bureau Flutter, Python, l’importateur Rust SQLCipher, llama.cpp pour processeur et les polices des PDF. Les poids GGUF se copient séparément depuis le Mac. Les tests croisés sont décrits dans le guide. La validation sur les machines cibles reste ouverte.

Le [rapport des essais en machines virtuelles](docs/recette-vm.md) présente la recette Linux et le test Windows à relancer. Le kit de test utilise uniquement des conversations inventées.
