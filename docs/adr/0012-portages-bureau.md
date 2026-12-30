# ADR 012 · Versions de bureau pour Linux et Windows

Le portage demandé après la validation du lot 7 est isolé du travail de spécialisation. Les deux cibles initiales sont des PC x86-64. Le Mac de développement ne contient pas les chaînes natives Flutter Windows et Linux. La même interface Dart est compilée en JavaScript avec CanvasKit local. Une fenêtre Electron par système la charge sous une origine privée, sans serveur HTTP. Le bureau Apple conserve son hôte AppKit.

Le rendu ne reçoit ni Node.js ni accès général au disque. Le processus principal restreint les commandes aux opérations du bureau, à la sélection native d’un export et à l’ouverture des PDF contrôlés ou du dossier de données. Le moteur Python embarqué dialogue par flux JSON UTF-8. Les plateformes conservent les mêmes règles de validation, le binaire Rust SQLCipher et le moteur llama.cpp. Les poids GGUF restent à installer séparément. Les données restent dans le profil du compte et les versions partagent le même format de consultation.

Cette approche augmente la taille des archives et implique de maintenir Chromium. Les versions sont des candidates de recette non signées. Des essais sur les deux systèmes cibles sont nécessaires avant diffusion. Le chiffrement des traces et le coffre de clés restent à qualifier.
