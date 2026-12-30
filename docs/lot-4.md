# Lot 4 · Moteur d’analyse

Critères de recette : partir d’un instantané importé en base chiffrée, respecter les branches et les révisions, proposer des événements du référentiel, examiner une erreur technique et les contre-preuves, vérifier les citations, produire une couverture explicite. Tester les refus et au moins un parcours complet sur le modèle local. Le scoring et les rapports relèvent des lots suivants.

## Utilisation

Reprendre la chaîne Cargo et les chemins du moteur indiqués dans le rapport du lot 3. Compiler avec `cargo build --release --locked --offline -p psyche-agents`. Depuis la racine, utiliser la base et la clé créées lors de l’import :

```sh
target/release/psyche-agents "$base" "$cle" "$patient" --imports
target/release/psyche-agents "$base" "$cle" "$patient" "$id_import" \
  /private/tmp/psyche-lot3/llama-b13171/llama-completion /private/tmp/psyche-lot3/qwen.gguf
```

La commande écrit le résultat JSON sur la sortie standard. Il contient les extraits cités. Un identifiant d’import désigne un instantané de fichier ou de membre ZIP. Le couple import/version et le localisateur permettent de retrouver l’extrait dans son état au moment de l’import.

## Analyse et lecture du résultat

Le moteur rattache chaque message à ses ascendants dans cet instantané. Pour un transcript, il suit l’ordre des lignes. Le linguiste propose au plus un événement sur le message cible. Le vocabulaire du référentiel 1.0.0 et des sélections plus étroites pour certains indices français guident le modèle. Une deuxième lecture examine l’explication technique, les exceptions et les contre-preuves. Rust vérifie les citations et leur appartenance à la branche. Une hypothèse de responsabilité exige une autre source dans la fenêtre ; l’origine d’une erreur de l’IA reste indéterminée si la réponse antérieure manque.

Seules les observations retenues comptent pour les seuils de messages et conversations distincts du référentiel. Une hypothèse conditionnelle porte son code et ses versions sources. Les observations écartées ou incertaines restent visibles dans les événements. Le moteur conserve les horodatages disponibles. La consultation se limite à un membre d’import et à trois tours par fenêtre, avec un budget de 4 Kio pour les messages sérialisés. Les exclusions de couverture sont explicites. Une sortie du modèle qui viole le contrat interrompt la commande avant la publication du résultat.

Chaque appel recharge le modèle. Le débit sur un historique complet, l’exhaustivité des événements et l’exactitude des attributions sur un corpus indépendant restent à mesurer. La validation textuelle d’une citation ne garantit pas la pertinence de la catégorie proposée.

## Résultats du 13 décembre 2026

Les 25 tests automatisés passent (16 Rust, 9 Python). Les sept tests propres au lot couvrent la correction d’une erreur de l’assistant avec preuve, le refus d’une branche sœur et d’une citation inventée, l’exclusion de la fiction, la couverture incomplète, le seuil entre conversations et l’isolation des patients et révisions.

Deux dossiers de test synthétiques ont été importés et relus avec Qwen3-4B sur Metal. Dans le premier essai de développement, le modèle confondait reconnaissance et clarté. Après ajustement de la sélection des catégories, le parcours final retient le remerciement avec la catégorie PRO-01 et la citation de la ligne 1. Dans le dialogue CSV/XML, il repère la correction après erreur possible, mais cite la réclamation elle-même lors de sa seconde lecture. Le superviseur classe donc l’événement comme incertain et laisse l’attribution indéterminée. Cette limite justifie de mesurer séparément la détection et la qualité des contre-preuves sur un corpus annoté. Ces essais utilisent quatre messages au total.
