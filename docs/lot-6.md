# Lot 6 · Restitution

La refonte éditoriale du 14 décembre 2026 remplace la restitution technique par une synthèse de huit parties et une consultation approfondie de douze chapitres. Le récit utilise le tutoiement par défaut. Les chiffres, références et contestations restent dans une annexe facultative. Les [décisions de conception](adr/0006-redaction-locale.md) expliquent le passage de la rédaction fixe au modèle local.

## Export sur le Mac

Compiler le moteur avec `cargo build --release --locked --offline -p psyche-scoring`. Utiliser Python avec ReportLab, et les polices Arial Unicode et Arial Bold disponibles dans les polices supplémentaires de macOS. Le runtime Python de recette est situé à `~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3`.

```sh
python3 reports/export.py analyse.json exports/consultation-001
```

La commande accepte la sortie JSON de psyche-agents. Elle recalcule les indicateurs localement et crée six fichiers dans un nouveau dossier privé, en HTML et PDF : synthèse, bilan approfondi et annexe. Leur contenu est en clair. Le cadre imaginaire est expliqué dès l’ouverture. Le témoignage et la scène Skynet portent des mentions explicites de fiction. Pour choisir le vouvoiement, ajouter `--vouvoiement`.

Le binaire llama-completion et le GGUF sont ceux du lot 3. Si nécessaire, définir AI_PSYCHE_LLAMA et AI_PSYCHE_GGUF pour indiquer leurs chemins. Le mode --offline du moteur est activé pour chaque appel. Le prompt passe par l’entrée standard. Les erreurs, notamment un modèle incompatible ou une sortie éditoriale refusée, interrompent l’export avant publication.

## Contester une observation

Créer hors Git un JSON reprenant les valeurs exactes de patient, import, modèle_sha256 et version_analyse du document d’analyse, plus un tableau contestations. Chaque entrée contient version, citation (extrait identique à la proposition) et contexte (explication de l’utilisateur). Exécuter :

```sh
python3 reports/export.py analyse.json exports/consultation-revue --revue contestation.json
```

Une contestation écarte l’observation du calcul, conserve sa citation et l’explication de l’utilisateur en annexe, puis réapplique les seuils du référentiel avant le scoring. L’analyse source est conservée. Le moteur ne réinterprète pas le contexte fourni avec un LLM. Les options --config et --scoring permettent de sélectionner la configuration et le binaire local.

## Reproduire les tests

Exécuter les suites Rust et Python du README. Pour inclure le test intégral du PDF et du recalcul, utiliser le Python de recette avec ReportLab et pypdf :

```sh
AI_PSYCHE_PDF_TEST=1 ~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 -m unittest discover -s tests -v
```

Le rendu A4 a été vérifié sur macOS en français. La consultation porte sur un instantané d’import. Le suivi à plusieurs consultations et la distribution multiplateforme figurent dans les lots ultérieurs.

## Rédaction et recette narrative

Les deux consultations sont rédigées en français par Qwen3-4B à partir d’un dossier éditorial borné à vingt extraits contextualisés. Les passages sont sélectionnés par diversité de lecture, puis par ordre temporel. Les pièces volumineuses sont abrégées pour le modèle ; la citation affichée est relue depuis l’analyse. Les attributions incertaines, les interprétations écartées et les contestations conservent leur statut. Les versions récentes du moteur d’analyse fournissent aussi le rôle des messages. Un ancien dossier peut omettre cette information.

Chaque groupe de rubriques passe par un rédacteur puis par un relecteur local. La seconde consultation reçoit la première pour assurer leur cohérence. L’exporteur refuse les résultats incomplets et le vocabulaire technique interdit. Le modèle reçoit des cibles de longueur proportionnées au dossier ; la longueur finale reste variable. Les gestes proposés, la voix littéraire et le miroir de science-fiction sont rédigés pour le dossier considéré.

Pour rejouer la qualification sur les neuf historiques synthétiques annotés, sélectionner un dossier de sortie neuf et utiliser le même Python que pour l’export :

```sh
PYTHONPATH=. python3 tests/narrative_reference.py exports/recette-narrative
```

Ajouter par exemple `--profil sarcasme` ou `--profil erreurs-ia` pour limiter la recette. Ce test isole la restitution : les événements de référence sont annotés à l’avance et le scoring Rust est réellement exécuté. La suite rapide utilise une doublure de rédaction pour tester les refus, la correction éditoriale, la contestation, l’échappement HTML et les six exports indépendamment du GPU.

## Série du 15 décembre 2026

Les ressources de rédaction sont désormais cherchées dans ~/Library/Application Support/AI Psyche/runtime. Le GGUF est qwen.gguf et le binaire est llama-b13171/llama-completion. Les deux variables d’environnement documentées plus haut gardent la priorité.

Dans cette recette, chaque profil contient entre un et six extraits synthétiques annotés. Les neuf dossiers couvrent bienveillance, exigence, hostilité, erreurs rapportées, incompatibilité des consignes, humour, coopération, historique bref et historique pluriannuel. Il s’agit d’une comparaison éditoriale de situations courtes. La série pluriannuelle est un échantillon de six passages.

Les sorties automatiques initiales ont montré des inversions de rôles et des répétitions. La rédaction a été découpée par rubrique. Les textes des 18 PDF de démonstration ont été rédigés ou réécrits par Codex à partir de ces situations puis soumis au relecteur local Qwen3-4B. Les suggestions du relecteur ont été examinées avant publication. Le moteur Rust calcule les scores de l’annexe. Les 36 pages ont été rendues avec Poppler et examinées. Ces exemples édités constituent une cible de qualité et ne mesurent pas la qualité autonome du modèle. La règle de longueur des dossiers riches reste à qualifier sur des conversations plus longues.
