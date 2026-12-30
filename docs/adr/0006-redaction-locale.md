# ADR 006 · Une rédaction locale en deux lectures

Le lot 6 initial transformait chaque catégorie en phrases prédéfinies. Le texte présentait les compteurs avant les scènes et mêlait les identifiants de preuve à la consultation.

La nouvelle rédaction intervient après la contestation éventuelle et le recalcul Rust. Le dossier éditorial associe les thèmes soutenus, les observations, les contre-exemples, les responsabilités possibles et les limites. Un premier passage du modèle rédige la synthèse. Le rédacteur du bilan approfondi reçoit aussi cette synthèse. Un passage éditorial compare chaque groupe de chapitres au dossier et propose les paragraphes de remplacement avant la mise en page. Les intitulés, le cadre fictionnel et les extraits verbatim restent sous le contrôle du programme. Une erreur de génération empêche la création des fichiers finaux.

Les trois prompts français résident dans reports/prompts/v1. La qualification utilise le modèle Qwen3-4B et le binaire llama.cpp déjà présents. L’empreinte attendue est vérifiée avant la rédaction. Les citations viennent des sources après génération ; elles sont échappées au rendu HTML et PDF. La relecture est une deuxième utilisation du même modèle ; elle ne constitue pas un contrôle humain indépendant.

La synthèse et le bilan approfondi sont livrés avec une annexe séparée. Les rapports peuvent être lus hors ligne sans consulter celle-ci.
