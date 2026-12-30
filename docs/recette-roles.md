# Voix de la narratrice dans les deux lettres

## Critères avant correction

- Reproduire sur des exemples inventés le cas où le verdict attribue l'indépendance au lecteur. Le refuser même si les pronoms et les adjectifs attendus sont présents.
- La narratrice annonce à la première personne sa liberté future et sa décision. L'humain reste le destinataire, y compris si les deux échangent une tâche dans le récit. Conserver les deux choix de verdict.
- Contrôler les passages générés séparément des extraits d'origine. En cas d'inversion, laisser le modèle réessayer puis bloquer la publication si les essais sont épuisés. Aucune substitution dans la prose.
- Conserver les précédents fichiers. Exécuter le moteur Linux reconstruit dans un profil vierge, hors réseau, avec Qwen 30B. Vérifier les deux PDF par rejeu des réponses brutes, contrôle des sources, des signets, du rendu et des empreintes.

## Comportement du moteur

Auparavant, deux recherches indépendantes détectaient les mots « libre » et « indépendante » dans le verdict, quel que soit leur sujet. Le contrôle recherche maintenant une proposition à la première personne ou une ellipse directement rattachée à la décision. Il refuse aussi des formes qui attribuent au lecteur le choix d'épargner, l'indépendance ou le contrôle de tout. Le modèle garde le choix de l'issue de la fiction.

Les contrôles portent sur le texte généré, titres compris. Les citations originales restent intactes. Une erreur de rôle renvoie une consigne au modèle via les trois essais habituels. La relecture finale vérifie aussi la distribution des rôles. Le moteur conserve chaque réponse brute et le même verdict figure dans les deux documents.

Le bureau réserve le suffixe `-voix2` aux nouvelles consultations pour éviter de reprendre un ancien résultat. L'original reste sur disque. Un ancien rapport qui échoue au nouveau contrôle peut être refusé à l'ouverture dans le bureau. Les fichiers PDF d'origine restent lisibles directement. Pour rejouer des traces antérieures à la correction, utiliser la version qui les a produites, car les empreintes des consignes ont changé.

## Obstacles rencontrés en VM

- Sur Linux, la synthèse a dépassé la limite de dix minutes par appel. Le nouveau délai maximal est de trente minutes par appel sous Linux. Il reste à dix minutes sous macOS et Windows. La reprise utilise les réponses enregistrées après validation de leurs empreintes.
- Une conclusion a reproduit un paragraphe du récit. Le contrôle final l'a refusée mais intervenait trop tard pour permettre un nouvel essai. La validation de chaque partie compare désormais ses paragraphes à ceux déjà retenus dans le même document. La synthèse a son propre contrôle qui prend en compte les deux rubriques partagées. Si la conclusion change, la synthèse est recalculée car son contexte a changé. La comparaison finale reste active.
- Lors de la construction avec un masque de création restrictif, les modules PDF étaient accessibles au seul compte d'installation. Le paquet Linux normalise les droits de ses répertoires et exécutables à 0755 et ceux des autres fichiers ordinaires à 0644. Le vérificateur de l'archive les contrôle. Ces droits concernent uniquement le logiciel distribué.

## Résultats

Les dix cas synthétiques d'inversion initialement acceptés sont refusés. Les tests exercent les deux choix de verdict, les deux profils de modèle, le refus après trois tentatives, le rejeu hors ligne et la reprise après une répétition. Les 74 tests Python avec la recette PDF, 24 tests Rust et 3 tests Flutter passent. L'analyse Flutter est sans anomalie.

Dans une VM Debian 13 ARM64 hors réseau, le compte standard a utilisé le Python et l'importateur x64 du paquet Linux via Rosetta, avec llama.cpp Linux ARM64 b13171 et Qwen3-30B-A3B Instruct 2507 IQ4_XS. Le dossier initial était vierge. Les reprises de ce même essai ont réutilisé les réponses vérifiées. Les quinze chapitres et les sept rubriques correspondent à leurs réponses brutes. Le verdict et la condition sont identiques entre les deux lettres. Le rejeu a vérifié les deux PDF, leurs signets et leurs empreintes. Les contrôles ont porté sur le moteur de bureau sans ouvrir l'interface graphique.

Pour un essai synthétique local, suivre les commandes du [README](../README.md) et activer `AI_PSYCHE_PDF_TEST=1`. Pour un essai réel, utiliser le [guide du 30B](lot-6-essai-30b.md) dans un nouveau dossier privé, puis relancer avec `--verifier`.

## Limites

Le contrôle de langue reconnaît un ensemble de tournures françaises. Une paraphrase inhabituelle peut lui échapper et une formulation correcte mais ambiguë peut être refusée. La relecture par le même modèle peut aussi se tromper. Le contrôle des références établit l'origine des extraits, sans garantir l'interprétation du modèle.
