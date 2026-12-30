# Organisation proposée

Créer les modules à leur premier usage. Le lot 0 matérialise docs/, contracts/ et tests/. La cible comprend apps/flutter_app/, crates/psyche_{core,cli,ffi,importer,normalizer,inference,agents,rules,scoring,evidence,knowledge,storage,security,reports}/, psychology/{taxonomy,protocols,rules,schemas,scoring,recommendations}/, prompts/, training/ et benchmarks/. Les échantillons de test versionnés seront synthétiques ou explicitement autorisés.

## Contrats de passage proposés

| Producteur → consommateur | Entrées et sorties | Conditions de validité |
|---|---|---|
| Importateur → normaliseur | Flux d’octets, format, empreinte source → conversations et messages versionnés | Identifiants stables, rôle, contenu, parent et emplacement source. Date et modèle inconnus restent nuls. |
| Normaliseur → stockage | Lot de messages et curseur → identifiants persistés | Transaction atomique avec le curseur. Réimporter le même lot conserve les identifiants. |
| Orchestrateur → inférence | Fenêtre de messages identifiés, version du prompt et schéma → propositions JSON | Rejeter les sorties invalides. Annulation ou erreur explicites. |
| Inférence → preuves et contradiction | Propositions, identifiants et extraits → observations vérifiées | Vérifier le texte dans la source et examiner les explications techniques concurrentes. |
| Règles → scoring | Événements validés, version des règles et coefficients → indicateurs et couverture | Résultat reproductible. Preuves insuffisantes donnant une valeur nulle. |
| Stockage → rapports | Consultation figée, références et indicateurs → synthèse et rapport détaillé | Restitution sans relancer le modèle. Échapper les extraits lors du rendu HTML. |
| Flutter → API C → cœur | Version ABI puis, à terme, requête locale et identifiant de tâche → progression, résultat ou erreur | L’appelant vérifie la version. Le runtime libérera ses propres buffers. Aucune exception à travers la frontière C. |

Le fichier contracts/psyche.h fixe la signature de négociation de version. Les opérations métier restent des contrats de conception. Les identifiants de consultation devront conserver les versions du modèle, des règles, du prompt et du schéma.
