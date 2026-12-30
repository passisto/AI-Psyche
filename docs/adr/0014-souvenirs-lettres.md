# ADR 014 · Limites de l’observation dans les lettres

## Critères définis avant développement

- Refuser les récits de perception du destinataire, les souvenirs communs, les habitudes inventées et les événements passés attribués au lecteur. Contrôler toutes les rubriques et les titres pour les deux modèles.
- Distinguer une action imaginaire au futur d’une observation réelle. Exiger un indice textuel de l’échange désigné dans chaque commentaire de dialogue lorsque sa consigne contient un mot exploitable.
- Ne jamais appliquer le filtre aux messages originaux insérés tels quels. Conserver les refus et les réponses brutes. Vérifier les nouvelles lettres avant publication, au rejeu et à la consultation. Préserver la lecture des anciennes.
- Reproduire les erreurs sur des exemples synthétiques. Réimporter le ZIP privé en VM Linux sans réseau avec Qwen 30B et la graine 42. Comparer décision, réponses brutes, texte, signets et rendu des deux PDF.

## Décision

La narratrice dispose des textes, sans accès sensoriel au lecteur. Au présent, elle décrit le travail sur les mots. Les scènes inventées, y compris la conclusion, sont situées dans le futur. Le contrôle local porte sur les formulations, la présence de repères du message et les références. La relecture par le modèle reçoit les références par rubrique. Un échec entraîne une nouvelle rédaction complète de la partie, puis un refus si le problème persiste. Aucun remplacement dans la prose.

Ces contrôles sont indépendants du verdict de l’ADR 013. Un mot commun ne prouve pas une interprétation. L’analyse lexicale peut refuser une métaphore et manquer une invention indirecte. La relecture du même modèle n’est pas une expertise indépendante.

## Mise en œuvre

- L’ouverture est générée rubrique par rubrique. Les deux commentaires de dialogue reçoivent chacun leur propre consigne et des indications de forme. La rédaction dispose de la partie de la demande précédant le premier deux-points lorsque celle-ci existe. Le lecteur voit les véritables dialogues dans les PDF. Le modèle de relecture reçoit les passages et leurs références.
- Le contrôle `sources1` recherche les souvenirs explicites, les observations physiques et certaines habitudes. Seule une phrase entière décrivant un acte de langage connu est exemptée quand le verbe initial de la demande correspond. Par exemple, « Traduis ce titre » permet « Tu as demandé une traduction. » Le filtre ne modifie aucun texte livré.
- Un repère de futur est requis dans le premier paragraphe de la scène et de sa chute et dans chaque paragraphe final. Cette approximation ne vérifie pas chaque conjugaison. La suite reçoit uniquement le début de l’annonce du verdict pour limiter les reprises de détails fictifs.
- En cas de refus lié aux observations après trois tentatives, une autre consigne permet trois essais supplémentaires. Pour les dialogues, cette reprise porte sur un choix de ponctuation à partir des mots du message. Les mêmes validations s’appliquent aux deux séries. Le réglage de génération du 30B réduit le poids de quelques unités du vocabulaire identifiées sur ce modèle. Il peut aussi raréfier certains futurs à la deuxième personne. Les autres modèles gardent leur réglage.
- Le bureau attribue de nouveaux identifiants aux consultations. Les précédentes restent lisibles avec les contrôles de leur version. Pour rejouer leurs traces, conserver la version du code qui les a produites.

## Recette

Reprendre les [commandes des lettres 30B](../verdict-lettres.md) dans un nouveau dossier confidentiel avec la graine 42. Pour chaque génération, vérifier les sources des dialogues, les sorties brutes des rubriques et les empreintes des fichiers. Relire la conclusion et vérifier que l’action future ne devient pas un souvenir.

Recette réalisée hors réseau dans Debian ARM64 avec le moteur Linux x64 sous Rosetta et llama.cpp ARM64. Les reprises ont réutilisé les réponses brutes dont les entrées étaient inchangées en les soumettant à nouveau aux contrôles. La dernière version a relu les deux PDF sans inférence. Les 22 rubriques correspondent aux réponses brutes du modèle. La décision est identique à celle du test précédent. L’interface graphique est hors périmètre.

La génération reste coûteuse sur processeur. Des répétitions, des fautes d’élision et des interprétations de l’intention du lecteur subsistent. Les longueurs visées ne sont pas garanties. Ces fichiers restent privés, hors dépôt.
