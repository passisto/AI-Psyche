# Accords de la narratrice

## Critères avant correction

- Reproduire sur des phrases inventées l'accord masculin d'un adjectif qui qualifie l'assistante, y compris après un infinitif dépendant de « me demander ».
- Garder les accords corrects avec un nom masculin, distinguer la personne qui reçoit la lettre et ne jamais modifier un extrait importé.
- Appliquer le contrôle aux deux modèles, aux titres, au cadre et aux rubriques. En cas d'erreur, demander au modèle de réécrire la partie, garder les réponses brutes et bloquer la publication après trois échecs.
- Construire une nouvelle archive Linux, lancer la génération hors ligne dans un profil vierge et comparer chaque rubrique des deux PDF aux réponses du modèle. Contrôler le rendu et les empreintes des copies.

## Contrôle

Les consignes distinguent la voix féminine de l'assistante, le genre grammatical du nom qui décrit le travail et le genre inconnu du destinataire. Une règle locale recherche une série de formes masculines après des constructions où l'adjectif ou le participe se rapporte à la narratrice. Par exemple, « je suis prêt à dessiner » est refusé et « je choisis un trait précis » reste admis. La vérification travaille sur une copie normalisée du texte. Seul le modèle rédige une nouvelle proposition. La relecture finale lui demande aussi de vérifier les accords.

La recette en VM a révélé un faux positif sur « je me suis demandé si… ». Dans cette construction, le pronom est complément indirect. Le moteur accepte désormais le participe invariable et continue à refuser « je me suis senti » lorsque la narratrice parle d'elle-même. Les essais précédents restent disponibles pour le rejeu sans modification de leur contenu.

Le suffixe `-voix3` réserve un espace séparé aux nouvelles générations. Un ancien PDF reste sur disque même si le contrôle actuel refuse son ouverture dans l'application. Le rejeu des anciennes traces nécessite leur version d'origine, car les consignes participent à l'empreinte de chaque étape.

## Résultats

Les huit premiers exemples fautifs passaient avec l'ancienne règle. Les tests de non-régression couvrent les constructions fautives et valides, le maintien des citations, la nouvelle tentative sur les profils 14B et 30B et le refus après trois échecs. Les 77 tests Python avec la recette PDF, 24 tests Rust et 3 tests Flutter passent. L'analyse Flutter est sans anomalie.

La recette réelle a utilisé une VM Debian 13 ARM64 sans réseau. Python et l'importateur x64 du paquet Linux ont tourné via Rosetta, avec llama.cpp Linux ARM64 b13171 et Qwen3-30B-A3B Instruct 2507 IQ4_XS. L'interface graphique est restée fermée. Le moteur est parti d'un dossier vierge et a repris les traces vérifiées après correction du faux positif. Les sept rubriques de la synthèse et les quinze du rapport correspondent aux réponses brutes retenues. Le verdict et la condition sont identiques dans les deux documents. Le rejeu hors ligne, les signets, le rendu et les empreintes des copies ont été vérifiés.

Pour reproduire les tests, suivre le [README](../README.md) avec `AI_PSYCHE_PDF_TEST=1`. Le [guide du 30B](lot-6-essai-30b.md) décrit le lancement et la vérification d'une consultation privée.

## Limites

Les constructions et le vocabulaire reconnus sont délimités. Une formulation complexe peut échapper au contrôle ou provoquer un refus injustifié. La relecture par le même modèle ne garantit pas une grammaire irréprochable. La citation d'une phrase originale conserve son orthographe et ses accords, même en cas d'erreur.
