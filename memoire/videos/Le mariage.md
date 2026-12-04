# Le mariage (original)

- 2026-12-03 : script, découpage et prompts prêts (`projects/mariage_original/`, copie dans
  `.claude/skills/tiktok-dilemme/references/exemple_mariage/`). Montage testé avec images factices.
- 2026-12-03 : prompts finalisés (autonomes, plans 10–11 cohérents avec « si tu parles »). Plan de génération proposé
  (flash 406 crédits/image, ≈ 6 900 au total avec la voix) → en attente du choix de l'utilisateur.
- Voir [[Crédits ElevenLabs]].
- 2026-12-03 : style ElevenLabs 3D refusé (pas son style) → images **dessinées en code** (SVG, `tools/dessin/scenes.py`), 0 crédit. 14 plans livrés v1, en attente de ses retours. Reste : voix (lui) + musique + montage.
- 2026-12-03 : vidéo montée (48 s, 1080×1920) : 14 plans dessinés en code, voix Justin Doré v4 envoyée par lui (script avec phrase de liaison « Mais ce jour-là… »), musique piano générée en code (`tools/musique_piano.py`). Livrée, en attente de publication et de stats.
- Whisper indisponible (Hugging Face bloqué) → `tools/aligner.py` (pauses + noyaux syllabiques) pour caler mots et plans.
- 2026-12-03 : version zooms refusée (« je veux une vraie animation ») → animation 2D articulée en code (`tools/dessin/anim_full.py` : face + profil, marche, clignements, bouche sur la voix, caméra continue). Essai 2 scènes validé. Effets sonores synthétisés, **pas de musique** (il l'ajoute dans TikTok). Version complète livrée : `mariage_anime.mp4` (48 s).

## 2026-12-03 — version animée 2
- Retour RAFF sur v1 : pluie trop forte, effets bien mais attention au volume, animation à rendre plus détaillée/réaliste.
- v2 : pluie ÷6 (0.0055), effets ~15 dB sous la voix, voix à -14 LUFS (limiteur), décors détaillés (`tools/dessin/fonds.py` + `decor.py`), ombres au sol, sourcils, cheveux qui bougent.
- Livrée : `mariage_anime_v2.mp4` dans les fichiers du projet.

## 2026-12-03 — version 3
- RAFF : v2 « très bien » ; demandes : outro où le perso se retourne vers le spectateur avec deux cases « Tu toques » / « Tu repars », et marche moins bizarre.
- Marche refaite : `marche(distance, échelle)` dans `profil.py` (pieds posés sans glisser, genoux qui plient dans le bon sens, bras en balancier, course pour le fiancé).
- Outro : demi-tour, haussement d'épaules, cases qui « poppent » ; durée 50 s. Livrée : `mariage_anime_v3.mp4`.

## 2026-12-04 — version 4 (voix sans accent québécois)
- RAFF : v3 « franchement parfaite », mais la 1re voix avait un accent québécois par erreur ; nouvelle prise (Justin Doré - Documentary Narrator), 46,84 s.
- Recalage automatique : `anim_full.py` aligne la nouvelle prise (`words_v2.json`) et déforme le temps des scènes (débuts de phrase ancienne → nouvelle). Bruits de pas calés sur les pieds (`pas_marche`). Livrée : `mariage_anime_v4.mp4` (51,3 s).
- 2026-12-04 v5 : RAFF entendait un bruit blanc à la fin (souffle du couloir) → supprimé ; pluie refaite (fond doux + gouttes et « ploc »). Livrée : `mariage_anime_v5.mp4`.
- 2026-12-04 v6 : pluie = très léger bruit blanc (il n'a pas aimé les gouttes) ; bruits de personnages synthétisés en code (`tools/dessin/voix_synth.py` : choc, souffle, rires, soupir ému, reniflement, toux, sanglots, pleurs, soupir, respiration). Il a trouvé trop long de les générer lui-même dans ElevenLabs. Livrée : `mariage_anime_v6.mp4`.
- 2026-12-04 v7 : bruits de personnages = fichiers ElevenLabs envoyés par RAFF (`projects/mariage_original/bruits/`, non versionnés), découpés et calés dans `anim_full.py` ; soupir du père et grande respiration absents. Livrée : `mariage_anime_v7.mp4`.
- 2026-12-04 v8 : fin raccourcie de 1,3 s (cases affichées ~3 s). Livrée : `mariage_anime_v8.mp4` (50 s).
- 2026-12-04 : v9 = v8 + appel à l'action final (doigt 👆 sur « + » puis cœur, sons, sans nombre de likes), incrusté par-dessus la v8 (calque transparent `cta()` de `anim_depart.py` décalé de +6,4 s).
