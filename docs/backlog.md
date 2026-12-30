# Lots et critères de passage

Chaque ligne exige un rapport de tests et une validation humaine avant le lot suivant.

| Lot | Dépendance | Conditions à démontrer |
|---|---|---|
| 0 · Socle | Mac et dépôt | Audit, ADR, interfaces, branche, commit et recette locale reproductible. |
| 1 · Référentiel | 0 validé | Schémas JSON versionnés, 18 familles, protections, priorités et exceptions vérifiées sur cas synthétiques. |
| 2 · Import | Contrat du lot 1 | Import ChatGPT et texte, branches et provenance conservées, réimport sans doublon. Qualifier les formats sur exports autorisés et versionnés. |
| 3 · Inférence | Import testé, Rust et chaîne native disponibles | GGUF licencié, exécution hors ligne, sorties validées, mémoire et débit mesurés. |
| 4 · Analyse | Lots 1–3 | Événements sourcés, erreurs de l’IA et contradictions examinées. |
| 5 · Scoring | Événements validés | Déterminisme, chronologie, inconnues et sensibilité aux coefficients testés. |
| 6 · Rapports | Bilan structuré | Deux rapports exportables en HTML et PDF, citations vérifiables. |
| 7 · Interface | CLI validée | Parcours Flutter testé de l’import à la restitution. |
| 8 · Spécialisation | Modèle de référence qualifié | Corpus autorisé, séparation entraînement/évaluation et comparaison reproductible. |
| 9 · Suivi | Consultations persistées | Reprise après interruption et comparaison incrémentale vérifiées. |
| 10 · Sécurité et portages | Produit intégré | Chiffrement, suppression, absence de trafic et tests sur chaque plateforme. |
| 11 · Distribution | Cibles qualifiées | Licences, signatures, installateurs et premier lancement hors ligne vérifiés. |
