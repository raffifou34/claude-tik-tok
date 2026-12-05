# Préférences (mises à jour 2026-12-03)

- Voix générée **par l'utilisateur** sur le site ElevenLabs : modèle **v4**, voix « Justin Doré – Documentary Narrator ».
  Il envoie le MP3, on ne touche pas l'audio (`--voix-brute`, seul un gain linéaire).
- Rythme : `[fast-paced]` au début, `[calm]` à partir de l'émotion, `[slowly]` sur la question finale.
- Sous-titres **fixes** (pas animés), **sans emojis**.
- Qualité d'image importante, mais il préfère publier vite plutôt que viser la perfection.
- Montants convertis en euros (800 £ → 800 €).
- Workflow traduction : vidéo → script FR pour ElevenLabs → il envoie le MP3 → montage → vidéo.
- **Style d'image : 2D vectoriel plat** comme ses vidéos publiées, pas de 3D (2026-12-03, la planche 3D ne lui allait pas).
- Images : il préfère qu'on les **dessine en code** (`tools/dessin/`) et garder ElevenLabs pour la voix seulement (2026-12-03).
- Veut une **vraie animation** (personnages qui bougent), pas des images fixes avec zooms. Effets sonores oui ; **musique non**, il l'ajoute lui-même dans TikTok (2026-12-03).
- Voir aussi [[Stratégie]].
- Fin de vidéo : le perso se retourne vers le spectateur, deux cases de choix au-dessus de sa tête (2026-12-03).
- Pas de souffle/bruit blanc d'ambiance : il l'entend comme un défaut (2026-12-04). Pluie = gouttes, pas un souffle.
- 2026-12-04 : procédé de « Le mariage » v8 validé comme **procédé standard pour toutes les vidéos** → skill `tiktok-dilemme` §4 et `tools/dessin/README.md`.
- 2026-12-05 : la voix est trop **plate, pas assez engageante** → une balise d'émotion par phrase ([urgent], [whispers], [voice breaking], [pained]…), « … » pour les silences, MAJUSCULES sur le mot clé, réglage Stability « Creative ». Mais PAS de saut brutal entre deux tons opposés ([urgent] puis [softly] refusé) : garder une même tension qui monte, tags voisins ([tense] → [tense, quieter] → [intense]). Rythme : accroche RAPIDE ([fast-paced, intense], 1-2 phrases avec l enjeu) puis débit NORMAL le reste du texte (pas rapide tout du long), passage par [intense, slightly slower], question finale [slowly].
- 2026-12-05 : animation **dynamique comme « La bourse »** obligatoire : chaque scène a un mouvement fort (perso qui entre en marchant/courant, objet qui claque ou pop, saut, chute), caméra qui part zoomée et bouge vite, secousses sur les impacts. Personnages plantés immobiles + lents travellings = refusé (« Léo » v1).
