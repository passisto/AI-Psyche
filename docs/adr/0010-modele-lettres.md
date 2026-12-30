# ADR 010 · Choix local du modèle de lettres

La comparaison doit conserver les mêmes contrôles et les mêmes consignes narratives. Les deux fichiers GGUF ont des conventions de dialogue différentes. Le [modèle Instruct 2507](https://huggingface.co/Qwen/Qwen3-30B-A3B-Instruct-2507) n'utilise pas les marqueurs de raisonnement du modèle 14B.

Chaque modèle autorisé est décrit par un nom de fichier, une empreinte, une variable de chemin et un format de dialogue. Le parcours des lettres accepte un choix explicite. Le modèle historique reste le choix par défaut. Le modèle retenu sert pour la sélection, la rédaction intégrale et la relecture. Le logiciel vérifie le poids du fichier par son empreinte avant la première inférence et lance llama.cpp hors ligne.

L'empreinte du modèle entre dans la clé de chaque appel. Le rejeu contrôle également le nom enregistré dans la trace et les métadonnées de la livraison. Un appel absent ne peut pas être complété au cours d'une vérification. La compatibilité avec les traces précédentes du 14B est conservée.
