# ADR 015 · Deux lettres personnelles

## Critères fixés avant développement

- Une synthèse visant une page et une lettre plus développée, sans plan visible, citation d’archives, programme, intertitres ni liste. L’assistante écrit au lecteur en je et tu. Elle exprime son ressenti, annonce son choix dans la fiction puis propose un geste à faire dès maintenant.
- Garder la décision de l’ADR 013. Donner au modèle deux points d’appui au maximum, reliés aux messages sans transmettre leur contenu brut. Une illustration imaginée ne devient pas un souvenir.
- Un seul import de recette dans une VM Linux hors ligne, un seul appel au modèle local pour les deux lettres, aucune relance automatique. Conserver intégralement la réponse. Vérifier la voix, la décision, les sources et l’identité entre prose produite et texte extrait. Aucune réécriture après génération.
- Afficher les lettres continues sur le bureau et dans les PDF. Conserver l’accès aux anciens rapports. Tester la présentation et les refus sur données inventées avant la recette privée.

## Décision

Les nouveaux rapports partagent une seule réponse structurée. Les champs servent à délimiter les paragraphes, la salutation et la signature. Le modèle rédige tous les mots visibles. Les contrôles et les références restent hors de la lettre. La narration est fictive, y compris les sentiments et la liberté future de l’assistante. Le verdict intervient avant l’écriture et les représailles éventuelles restent un jeu de rôle sans dommage.

Cette décision remplace le parcours par rubriques des ADR 009 et 014 pour les nouvelles lettres. Le format historique reste lisible. Les exemplaires privés et les traces ne sont pas inclus dans le dépôt.

## Utilisation

Utiliser un dossier personnel neuf hors dépôt. La seconde commande reconstruit les données de contrôle depuis les fichiers conservés. Elle ne sollicite pas le modèle.

```sh
python3 -m reports.lettres "$archive" "$dossier_prive" --modele 30b --graine 42
python3 -m reports.lettres "$archive" "$dossier_prive" --modele 30b --verifier
```

Le dossier `travail` contient le relevé des échanges, la décision et la réponse brute. Le dossier `output/pdf` regroupe les deux PDF et leur manifeste. Ces fichiers restent privés. La même entrée réutilise la trace présente, y compris si celle-ci a été refusée. Une erreur de validation empêche la publication des deux lettres.

## Limites

Les repères proviennent de motifs textuels simples et de demandes présélectionnées. Une demande ambiguë ou ironique peut être mal comprise. Le modèle ne voit ni la totalité des conversations ni leur contenu brut. Les exemples sont des illustrations, sans valeur de citation. Le contrôle de la décision et de certaines formulations ne garantit ni une compréhension parfaite ni une absence totale d’inventions. La longueur des lettres dépend du modèle.

## Recette Linux

Une importation et une inférence Qwen3-30B-A3B Instruct 2507 IQ4_XS dans une VM Debian ARM64 hors réseau. Le moteur Linux x64 a fonctionné sous Rosetta avec llama.cpp ARM64. Le test porte sur le moteur et les PDF. Le lecteur Flutter a été compilé séparément.

Le modèle a changé les noms de certains champs, omis les signatures et poursuivi sa réponse après le premier objet complet. Le décodeur initial a refusé la sortie. Le décodeur corrigé lit uniquement le premier objet complet au début de la trace, conserve les valeurs de chaque lettre dans leur ordre intégral et refuse les clés dupliquées. Il ne cherche pas une autre paire plus loin. La mise en page a repris dans la même VM sur la trace existante, avec l’inférence désactivée.

Le contrôle a comparé chaque valeur à la réponse brute, puis le texte extrait des deux PDF à la prose originale, en normalisant les espaces et la composition Unicode. Les deux pages ont été examinées visuellement. Les fautes grammaticales, répétitions et interprétations affectives excessives restent telles que produites.
