# Traduire une vidéo existante (exemple : vidéo 1 → FR)

1. `1_separer_musique.py orig.wav music.wav vocals.wav` : isole la musique (demucs htdemucs).
2. `2_reperer_soustitres.py video.mp4 ocr.json` : localise les sous-titres incrustés (easyocr, 1 image sur 3, ~14 min CPU).
3. Générer la voix FR (ElevenLabs, voix « Aurele », eleven_v4) puis la transcrire (faster-whisper) → `words_fr_raw.json`.
4. `3_caler_voix.py <dossier>` : accélère la voix (x1.12), place chaque phrase FR au début de la phrase EN, produit `voice_fr.wav` + `words_fr.json` (texte exact du script).
5. `4_montage.py <scratch>` : efface les sous-titres EN (inpainting OpenCV, filigrane protégé), pose les sous-titres FR à la même hauteur, ralentit la fin si besoin, mixe voix + musique.

Dépendances : `pip install demucs easyocr opencv-python-headless soundfile faster-whisper` + torch/torchvision CPU de même version.
Les chemins sont écrits pour la vidéo d'exemple : à adapter pour une autre vidéo.
