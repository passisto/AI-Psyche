# Lot 2 — Recette de l’importateur

Critères de recette : lire progressivement un tableau de conversations ChatGPT ou un transcript UTF-8, garder les branches, les révisions et la provenance, dédupliquer par dossier patient, annuler entièrement un import invalide et vérifier le verrouillage de la base chiffrée. Les essais synthétiques qualifient les structures documentées ici. La qualification fournisseur nécessite un export réel autorisé et versionné.

## Utilisation sur le Mac

Le binaire construit pendant la recette est target/debug/psyche-importer. Depuis la racine du dépôt, l’exemple suivant crée un dossier privé neuf hors Git. Conserver la clé afin de pouvoir rouvrir le dossier patient. Pour un réimport, réutiliser la base, la clé et l’identifiant patient du premier import.

```sh
dossier=$(mktemp -d "$HOME/AI-Psyche.XXXXXX")
(umask 077 && openssl rand -out "$dossier/patient.key" 32)
target/debug/psyche-importer "$dossier/patient.db" "$dossier/patient.key" patient-001 "/chemin/vers/conversations.json"
```

La commande affiche le nombre d’enregistrements examinés, y compris les métadonnées de conversation et les nœuds de structure. La clé de 32 octets est lue depuis un fichier. L’intégration au trousseau du système reste prévue pour la distribution.

## Formats et traçabilité

- ChatGPT JSON : tableau de conversations avec mapping. Chaque conversation est chargée séparément. Les identifiants de nœuds, parents, enfants déclarés, nœud courant et messages sont conservés, y compris les branches non sélectionnées. Un parent manquant reste une référence ouverte. Le contenu structuré et les références aux pièces jointes restent consultables sans ouvrir de fichier externe.
- ZIP : lecture interne de conversations.json ou conversations-N.json, éventuellement en sous-dossier. Aucune extraction sur disque. Un membre invalide annule la transaction entière. Limites initiales de 10 000 entrées et 4 Gio cumulés décompressés.
- TXT UTF-8 : un préfixe User, Utilisateur, Assistant, System ou Système suivi de deux-points ouvre un tour. Les autres lignes prolongent le tour courant. Sans préfixe, le rôle reste inconnu. La limite est de 8 Mio par tour. Un préfixe en début de ligne dans une citation est ambigu dans ce format.
- Chaque version est rattachée au patient, au fournisseur et au nœud source. La provenance comprend le chemin, le membre ZIP éventuel, l’empreinte SHA-256 du flux JSON ou TXT et le pointeur JSON ou les lignes. Les versions partagées entre deux imports référencent les deux sources. Pour un texte, l’identité dépend du chemin et du début de tour. Un renommage ou une insertion en tête peut créer de nouveaux identifiants. Pour une conversation JSON sans identifiant, l’identité de secours dépend du chemin, du membre et du rang.

## Décisions et limites

Le stockage SQLCipher est embarqué dans le binaire Rust. Une transaction couvre un fichier entier pour préserver le dossier en cas d’erreur. Une interruption impose de relire ce fichier. La reprise au milieu d’un fichier, la mémoire maximale pour une conversation exceptionnellement longue et la performance à un million de messages restent à qualifier. Les essais ne couvrent pas HTML.

La chaîne Rust 1.100.1 et son cache Cargo ont été installés sous /private/tmp, sans modification du profil shell. Pour reproduire la recette tant que le cache existe :

```sh
export CARGO_HOME=/private/tmp/ai-psyche-cargo
export RUSTUP_HOME=/private/tmp/ai-psyche-rustup
export PATH="$CARGO_HOME/bin:$PATH"
cargo test --offline --locked
python3 -m unittest discover -s tests -v
```

Résultat sur le Mac : 7 tests d’intégration Rust et 9 tests de régression Python réussis. Vérifications effectuées sur données synthétiques : branches, révisions, séparation des patients, provenance, réimport, rejet de clé erronée, absence d’en-tête SQLite lisible, refus d’un lien symbolique en archive et annulation transactionnelle. Le test de la CLI passe par le binaire compilé. Aucun export réel autorisé n’a servi à cette recette.

## Recette complémentaire sur export réel · 12 décembre 2026

Un ZIP ChatGPT fourni par son propriétaire et contenant deux segments JSON numérotés a été lu directement sur son Mac. Un lecteur indépendant a comparé les empreintes des segments, les localisateurs, les identifiants et les champs normalisés de chaque enregistrement avec la base SQLCipher. Une première comparaison a révélé une différence d’arrondi à la lecture d’un horodatage fractionnaire. Le décodage JSON utilise désormais la précision aller-retour des flottants. Un cas synthétique reproduit le défaut initial.

Après correction, la comparaison complète a réussi à l’import puis au réimport. Les nombres de sources, de versions et de références sont restés identiques. Cet exemplaire couvre le ZIP segmenté et les conversations linéaires. Les embranchements restent couverts par la recette synthétique. La suite locale compte désormais huit tests Rust et neuf tests Python réussis. L’archive, la base temporaire, la clé et les contenus conversationnels sont restés hors dépôt.

## Validation du propriétaire

Lot 2 validé le 13 décembre 2026 sur la version 5100edd, après la recette sur export réel.
