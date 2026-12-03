# Le mariage (original)

- 2026-12-03 : script, découpage et prompts prêts (`projects/mariage_original/`, copie dans
  `.claude/skills/tiktok-dilemme/references/exemple_mariage/`). Montage testé avec images factices.
- 2026-12-03 : prompts finalisés (autonomes, plans 10–11 cohérents avec « si tu parles »). Plan de génération proposé
  (flash 406 crédits/image, ≈ 6 900 au total avec la voix) → en attente du choix de l'utilisateur.
- Voir [[Crédits ElevenLabs]].
- 2026-12-03 : style ElevenLabs 3D refusé (pas son style) → images **dessinées en code** (SVG, `tools/dessin/scenes.py`), 0 crédit. 14 plans livrés v1, en attente de ses retours. Reste : voix (lui) + musique + montage.
- 2026-12-03 : vidéo montée (48 s, 1080×1920) : 14 plans dessinés en code, voix Justin Doré v4 envoyée par lui (script avec phrase de liaison « Mais ce jour-là… »), musique piano générée en code (`tools/musique_piano.py`). Livrée, en attente de publication et de stats.
- Whisper indisponible (Hugging Face bloqué) → `tools/aligner.py` (pauses + noyaux syllabiques) pour caler mots et plans.
