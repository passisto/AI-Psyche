# ADR 001 — Un cœur partagé

Décision proposée à la validation du lot 0. La CLI puis Flutter appelleront le même cœur Rust. Le domaine possède les types et les interfaces. Les adaptateurs dépendent du domaine. Une API C versionnée isolera Dart des types internes Rust. Ce choix évite de réécrire les calculs pour iOS. Il impose de tester les conventions mémoire, les erreurs et chaque cible native avant distribution.

# ADR 002 — Inférence remplaçable

Retenir llama.cpp et GGUF comme cible de qualification. Le modèle propose des observations dans un format structuré. Le cœur vérifie leur forme et leurs références avant le calcul des indicateurs. Un adaptateur factice permettra les tests reproductibles. Le choix du modèle dépendra de sa licence de redistribution, de la fidélité aux citations, de la mémoire de pointe et du débit mesurés sur le M5. Les 24 Go sont partagés avec le système et le GPU. L’édition Standard sera évaluée en premier.

# ADR 003 — Stockage local

Retenir SQLite avec une distribution chiffrée à qualifier. Les clés seront conservées dans le coffre du système. La base, les journaux SQLite, les index de recherche et les exports demandent des vérifications distinctes. Le stockage refusera l’ouverture d’un dossier privé si le chiffrement requis est indisponible. Réserver les exports lisibles à une action explicite.

# ADR 004 — Outillage initial

Utiliser unittest et le compilateur Apple pour la recette du contrat avant installation du SDK Rust. Python sert ici au développement. Les futurs entraînements auront un environnement isolé avec une version compatible avec PyTorch. La recette actuelle ne valide ni une bibliothèque Rust liée ni un appel depuis Flutter.
