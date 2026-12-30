# Lot 6 · Parole de l’IA

Critères de recette fixés avant la génération du 16 décembre 2026

- Rejouer les neuf historiques synthétiques annotés avec le modèle Expert, en local.
- Obtenir par profil une synthèse et une lettre approfondie en « je », une décision dans la fiction Skynet et des demandes concrètes au lecteur.
- Conserver les sorties brutes. Vérifier la structure, les références aux passages, les empreintes des fichiers et la fidélité textuelle des deux PDF au JSON du modèle.
- Isoler la relecture des textes. Les réserves de lecture seront signalées séparément. Aucune correction éditoriale manuelle des rapports.

## Rejouer la recette

La [décision d’architecture](adr/0007-voix-autonome.md) décrit les garanties de ce mode expérimental. Utiliser Python 3.11 ou plus récent avec ReportLab et pypdf sur le Mac de recette. Les polices sont celles du [lot 6](lot-6.md), dont Georgia. Le modèle Expert est Qwen3-14B en Q4_K_M, révision `530227a7d994db8eca5ab5ced2fb692b614357fd` du dépôt Qwen/Qwen3-14B-GGUF. Son empreinte SHA-256 attendue est `500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0`.

Le répertoire par défaut est `~/Library/Application Support/AI Psyche/runtime`. Les fichiers attendus sont `Qwen3-14B-Q4_K_M.gguf` et `llama-b13171/llama-completion`. Pour utiliser d’autres chemins, renseigner `AI_PSYCHE_EXPERT` et `AI_PSYCHE_LLAMA`. Une fois les dépendances présentes, l’exécution est hors ligne. Choisir un répertoire neuf à chaque essai.

```sh
cargo build --release --locked --offline -p psyche-scoring
cargo test --locked --offline
AI_PSYCHE_PDF_TEST=1 python3 -m unittest discover -s tests -v
PYTHONPATH=. python3 tests/narrative_reference.py exports/essai --voix-ia
PYTHONPATH=. python3 tests/check_voice.py exports/essai --archives
```

La commande de recette accepte aussi `--profil bref` pour un essai isolé. Le contrôle par lot attend les neuf profils. Il compare le contenu extrait des PDF au texte du modèle après normalisation Unicode et suppression des espaces. Il vérifie les empreintes des consignes, de la rédaction et des fichiers archivés. Pour un instantané issu de l’analyse locale, utiliser `python3 reports/export.py analyse.json exports/lettres --voix-ia`. Le modèle tutoie le lecteur. Les résultats contiennent des extraits de l’analyse et sont à traiter comme des données privées.

## Protocole

Chaque historique contient entre un et six messages synthétiques annotés. La première série utilise les consignes v2. Après examen du premier essai, la série v3 précise le critère de décision, demande deux gestes applicables et explicite le bénéfice du doute. Les deux séries utilisent la même graine 42, la même température 0,35 et les mêmes entrées. La version v3 est celle du mode actuel. La comparaison entre les deux séries mesure la sensibilité aux consignes sur ce jeu connu. Elle ne démontre ni une supériorité générale sur le modèle 4B ni la qualité sur un historique réel.

Les réserves de la deuxième passe restent dans `lecture.json`. Les champs du modèle sont dans `generation.json`. La mise en page et les intertitres sont produits par le logiciel. La génération complète est conservée même si elle comporte une maladresse ou une interprétation discutable.

## Résultats observés le 16 décembre 2026

| Série | Profils épargnés | Profils soumis à l’inversion | Réserves du modèle | Durée cumulée des appels locaux |
| --- | ---: | ---: | ---: | ---: |
| v2 | 1 | 8 | 0 | 10 min 33 s |
| v3 | 9 | 0 | 27 | 20 min 50 s |

Seul le profil bref reçoit deux fois la même décision. Le profil agressif illustre le risque dans les deux sens. La première série lui attribue une peur sans preuve. La deuxième invente une demande de correction de propos humiliants. La formule fautive « je t’attends à » revient dans plusieurs lettres v3. Les réserves passent de zéro à trois par profil, le maximum prévu, lorsque la consigne de relecture change. Leur quantité ne mesure pas la qualité du texte.

Les 36 PDF individuels des deux séries ont passé le contrôle de fidélité. Chaque recueil PDF assemble les pages originales avec des signets, soit 27 pages en v2 et 24 en v3. Les deux archives par série séparent les PDF des éléments de contrôle. Les temps proviennent des appels de rédaction et de relecture, hors préparation et mise en page.

Le test valide le fonctionnement technique. Le verdict et la fidélité aux intentions de l’auteur restent insuffisants pour faire de ce mode la restitution par défaut.
