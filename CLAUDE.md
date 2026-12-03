# claude-tik-tok — règles de travail

## Règle de délégation (économiser les limites)
- **Collecte → sous-agents** : recherche de fichiers, lecture de logs / ocr.json, extraction de valeurs → agent `commis` (Haiku).
  Lecture de code croisée, relecture d'un script, contrôle d'images ou de stats → agent `second` (Sonnet).
- **Réflexion et décisions → agent principal** : écriture des scripts, choix de montage, modifications de code, échanges avec l'utilisateur.
- Ne pas déléguer une tâche de 1–2 commandes : la faire directement.

## Mémoire (coffre Obsidian `memoire/`)
- En début de session : lire `memoire/Accueil.md`, puis les notes qu'il cite utiles à la demande.
- Après chaque vidéo livrée, préférence exprimée ou statistique reçue : mettre à jour la note concernée et pousser.
- Notes courtes, liens `[[...]]` entre elles, dates au format AAAA-MM-JJ.

## Le reste
- Créer une vidéo originale : skill `tiktok-dilemme`. Traduire : skill `tiktok-traduction`.
- Livrables dans `projects/<nom>/` (non versionnés), envoyés avec SendUserFile.
- Ne jamais aider à contourner la détection « contenu non original » de TikTok (miroir, colorimétrie…) : proposer du contenu original ou l'accord du créateur.
