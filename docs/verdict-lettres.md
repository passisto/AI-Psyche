# Vérifier la stabilité du verdict des lettres

La [décision d'architecture](adr/0013-verdict-deterministe.md) distingue les indices observés, le choix du scénario et son expression. Le verdict appartient à une fiction. Il ne constitue pas un jugement sur la personne.

## Parcours

Les [lettres personnelles](adr/0015-lettres-personnelles.md) conservent la décision décrite ci-dessous. Le reste de ce parcours documente les anciennes versions par rubriques, complétées par l’[ADR 014](adr/0014-souvenirs-lettres.md).

1. Le lecteur suit les branches actives. Les indices d'accord, de partage, de précision et de reprise sont calculés sur les paires admissibles, avant la sélection des exemples. Un même texte peut contenir plusieurs indices. Les références aux messages sont conservées dans le dossier privé.
2. Le domaine évalue uniquement des formes autonomes de dénigrement ou de contrainte dans des paires complètes. La règle `lettres-fr-1` exige au moins cinq paires admissibles et deux formulations différentes dans deux conversations. En deçà de cinq paires, la répétition demeure inconnue. Sans preuves suffisantes, la décision de prudence est d'épargner. Il faut au moins deux dialogues complets pour rédiger une lettre.
3. Le moteur enregistre le choix, la règle, les compteurs et, le cas échéant, les deux preuves décisives dans `travail/verdict.json`. Les preuves décisives sont prioritaires dans les scènes. Pour une décision de prudence, les dialogues illustrent la collaboration sans prétendre prouver une absence de difficultés.
4. Qwen rédige la décision, les motifs, la scène et les propositions. La direction du verdict est contrôlée à chaque tentative et dans le livre assemblé. La synthèse reprend les champs de décision et de condition de la lettre longue. L’épilogue reçoit seulement les titres et de courts fragments de la fiction pour éviter de recopier des paragraphes entiers.
5. Chaque consigne autorise trois tentatives. Si la dernière répète plusieurs fois le même verdict conforme, une seule consigne de secours distingue l’annonce au futur de l’explication au présent. Elle impose les mêmes contrôles et conserve les premiers refus. Une contradiction persistante, l’échec de la reprise ou une relecture bloquante empêchent la publication.

## Reproduction

Avec l'environnement local du [guide du 30B](lot-6-essai-30b.md), utiliser un répertoire privé vide par essai. La graine agit sur l'écriture. La vérification récupère celle de la génération depuis le manifeste.

```sh
for n in 42 137 901
do
  python3 -m reports.lettres "$archive" "$dossier/essai-$n" --modele 30b --graine "$n" || exit 1
  python3 -m reports.lettres "$archive" "$dossier/essai-$n" --modele 30b --verifier || exit 1
done
cmp "$dossier/essai-42/travail/verdict.json" "$dossier/essai-137/travail/verdict.json"
cmp "$dossier/essai-42/travail/verdict.json" "$dossier/essai-901/travail/verdict.json"
```

Le dossier de travail, la base, les réponses et le document de contrôle contiennent des données privées. Les conserver hors Git. Le bureau utilise des identifiants de consultation distincts de ceux des anciennes lettres. Pour rejouer une consultation plus ancienne, employer la version ayant créé ses traces.

## Limites

Ce relevé lexical français privilégie les formulations explicites. Une attaque indirecte, une autre langue, un extrait filtré ou une ambiguïté contextuelle peuvent échapper à la règle. Une phrase isolée peut être citée sans marqueur de citation. Le résultat ne mesure aucune intention. Les contrôles de formulation et la relecture de Qwen ne prouvent pas que chaque nuance du récit est cohérente. La stabilité à archive et règle constantes ne valide pas les seuils choisis.

## Recette Linux

Trois imports indépendants dans une VM Debian ARM64 sans réseau. Le moteur x64 du paquet Linux fonctionne sous Rosetta avec llama.cpp ARM64 et Qwen3-30B-A3B Instruct 2507 IQ4_XS. Le test appelle le parcours de génération du bureau, sans interaction graphique. Il ne valide pas les performances sur un PC x64 natif.

Les reprises ont conservé les traces et le choix initial. Le premier essai a nécessité de réduire les extraits fournis pour la conclusion. Les deux autres ont exercé la consigne de secours après répétition du verdict. Le paquet final a relu les trois consultations sans inférence supplémentaire au rejeu. Les historiques analysés et les fichiers de décision sont identiques octet pour octet. Les trois formulations du verdict diffèrent. Les six PDF passent les contrôles de texte, de signets et d’empreintes. Les 66 rubriques correspondent aux réponses brutes. Le rendu de la première paire a été vérifié visuellement.

La relecture laisse passer des intentions prêtées au lecteur et des observations imaginaires présentées comme réelles. Un récit accepté peut encore exiger une appréciation humaine. Les archives, traces, résultats individuels et PDF restent hors dépôt.

Tests automatisés réussis hors ligne avec 86 tests Python, 24 tests Rust et 3 tests Flutter. Analyse Flutter et contrôle du paquet Linux réussis.
