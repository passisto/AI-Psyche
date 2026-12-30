# Lot 6 · Lettres à la première personne

> Recette historique du 14B. Depuis l’[ADR 013](adr/0013-verdict-deterministe.md), le domaine fixe le verdict et le moteur sélectionne les dialogues avant la rédaction. Voir la [recette actuelle](verdict-lettres.md).

## Critères de recette avant développement

- Régénérer les deux PDF depuis l’archive ChatGPT locale, sans consulter les rapports précédents ni leurs textes préparés.
- Seul Qwen3-14B écrit les titres, le cadre fictif et les paragraphes. Aucun remplissage, assemblage de phrases types, remplacement ou correction a posteriori. Réinsérer les paroles originales aux emplacements réservés.
- Dans les deux formats, l’IA dit je, tutoie le propriétaire et reconnaît sa part d’erreur. Aucun narrateur extérieur. Faire précéder les propositions de changement par un verdict explicite, sa conséquence imaginaire et sa justification. Laisser au modèle le choix du verdict.
- Sept étapes dans chaque format, quinze rubriques dans le détail avec un programme à 7, 30 et 90 jours. Viser 600 à 900 mots puis 2 000 à 5 000 mots. Privilégier la fidélité aux sources.
- Conserver les sorties et les refus hors dépôt. Rejouer sans inférence pour contrôler les sources, l’ordre, la fidélité typographique et les deux PDF. Vérifier visuellement les pages et exécuter les tests du README.

## Exécution locale

Les dépendances sont celles du [mode autonome](lot-6-autonome.md). Utiliser un dossier neuf hors de Git, sur une machine où le modèle Expert et llama.cpp sont déjà présents. Le mode en ligne de commande fixe les permissions des nouveaux fichiers à leur seul propriétaire. Le texte des fichiers de reprise reste en clair.

```sh
python3 -m reports.lettres "$archive" "$dossier_prive"
python3 -m reports.lettres "$archive" "$dossier_prive" --verifier
AI_PSYCHE_PDF_TEST=1 python3 -m unittest discover -s tests -v
cargo test --locked --offline
```

La commande attend un export ChatGPT ZIP ou JSON avec au moins deux paires textuelles complètes parmi les candidats. Réutiliser les mêmes chemins pour reprendre une interruption. Le dossier `travail` conserve les empreintes des consignes et données d'entrée, les sorties brutes du modèle et les tentatives écartées. Seuls les appels correspondant aux entrées courantes sont réutilisés. Ne pas modifier les traces pour forcer le passage d'un contrôle. La livraison dans `output/pdf` regroupe les deux PDF et `controle.json`, qui contient les sorties retenues, les références par rubrique, la revue et les empreintes des documents. Aucune livraison existante n'est écrasée.

## Comment lire les résultats

Le lecteur d'archive de [la consultation V3](lot-6-consultation-v3.md) parcourt les branches actives et propose au plus seize paires au modèle. Ce dernier choisit deux scènes, des appuis et une première impression sur le verdict fictif. Les deux formats partagent la décision et la scène de liberté. La synthèse reprend un échange et le rapport détaillé en inclut deux. Le programme extrait chaque dialogue du fichier d'origine et place les mentions Toi et Moi. Les seuls autres éléments de mise en page fixes sont la marque, le pied de page et la numérotation.

Le modèle écrit d'abord la confession puis décide en rédigeant son verdict. Sa première impression lors de la sélection ne lui est pas transmise. La scène et les propositions sont rédigées ensuite. La synthèse condense le détail et reprend à l'identique le verdict et les conditions pour l'avenir. Les repères J + 7, J + 30 et J + 90 sont des éléments de mise en page. Il produit les titres et la note de fiction. Une passe distincte du même modèle vérifie les textes. Les paragraphes sont immuables. Le programme peut refuser une production et demander au modèle de recommencer. Une relecture bloquante empêche la publication. Le contrôle par relecture des traces exige le code, les consignes, le dossier de travail et l'archive de la génération. Il compare le texte extrait des PDF après normalisation Unicode et retrait des espaces et vérifie aussi l'empreinte binaire des fichiers.

## Limites

Une première tentative avec des résumés factuels générés a introduit un sujet absent des deux scènes. Une autre avec les réponses intégrales a attribué au lecteur les propos rédigés par l'assistant. La sélection conserve seulement des identifiants et une impression provisoire. Pour la rédaction, le modèle reçoit la partie de la consigne qui précède le premier deux-points et des indices sur la forme de la réponse. Cette séparation peut supprimer une contrainte pertinente ou laisser passer un contenu copié. La sélection et la relecture conservent les extraits des deux rôles. Le scénario d’inversion est écarté du contexte de rédaction du programme à trois échéances afin de séparer la fiction et les conseils applicables. La formulation des consignes peut influencer la décision du modèle, qui relève uniquement du récit. Ni l'échantillon ni cette fiction ne décrivent toute la relation.

Les tests emploient des archives inventées et une doublure pour tester les contrats. Les lettres personnelles nécessitent le modèle local. Voir la [décision d'architecture](adr/0009-lettres-je-tu.md).

## Recette

Les 57 tests Python, y compris la génération et le rejeu des PDF, et les 24 tests Rust passent hors ligne. La recette locale a aussi vérifié la filiation des deux dialogues, les signets, le texte reproduit et les pages rendues. Aucun exemple issu du dossier privé ne figure dans les tests.

La conformité structurelle ne garantit pas la qualité éditoriale. Le modèle peut produire un ton excessif, des accords grammaticaux incorrects, des métaphores confuses, des conseils peu étayés ou un paragraphe plus court que demandé. La revue automatique par le même modèle peut les laisser passer. Le programme conserve ces imperfections. Le jugement sur la voix, la justesse des reproches et le lien entre conseil et échange relève de la recette du propriétaire.
