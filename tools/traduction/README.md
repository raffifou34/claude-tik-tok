# Traduire une vidéo existante (exemple : vidéo 1 → FR)

1. `1_separer_musique.py orig.wav music.wav vocals.wav` : isole la musique (demucs htdemucs).
2. `2_reperer_soustitres.py video.mp4 ocr.json` : localise les sous-titres incrustés (easyocr, 1 image sur 3, ~14 min CPU).
3. Générer la voix FR (ElevenLabs, voix « Aurele », eleven_v4) puis la transcrire (faster-whisper) → `words_fr_raw.json`.
4. `3_caler_voix.py <dossier>` : accélère la voix (x1.12), place chaque phrase FR au début de la phrase EN, produit `voice_fr.wav` + `words_fr.json` (texte exact du script).
5. `4_montage.py <scratch>` : efface les sous-titres EN (inpainting OpenCV, filigrane protégé), pose les sous-titres FR à la même hauteur, ralentit la fin si besoin, mixe voix + musique.

Dépendances : `pip install demucs easyocr opencv-python-headless soundfile faster-whisper` + torch/torchvision CPU de même version.
Les chemins sont écrits pour la vidéo d'exemple : à adapter pour une autre vidéo.

## Version 2 (vidéo « EHPAD », 1080×1920 natif) — leçons retenues

- **Repérage HD** : `2b_reperer_soustitres_hd.py` lit les images réduites à 540×960 (2× plus rapide), coordonnées remises à l'échelle.
- **Voix** : accélération avec **Rubber Band** (`rubberband=tempo=1.18:transients=mixed:detector=soft:formant=preserved:pitchq=quality`) plutôt qu'`atempo` → timbre préservé. Pauses entre phrases = 90 % des pauses anglaises (0,20–0,45 s).
- **Image** : si le français reste plus long, ralentir l'image avec une **courbe de vitesse lissée** (`3c_lisser_ralenti.py`, gaussienne σ = 2 s) → pas d'à-coups, chaque phrase reste à < 0,3 s de son image. Ne PAS utiliser l'interpolation `minterpolate` : fantômes sur le dessin animé.
- **Musique** : séparer (demucs), puis la **rallonger par une répétition de N temps** trouvée par similarité chroma+MFCC (librosa), jonction en fondu à puissance constante de 80 ms. Ne pas la ralentir.
- **Textes dessinés dans le décor** (`4b_montage_textes_decor.py`) :
  - bulle : silhouette blanche remplie par contours, texte effacé en blanc, texte FR à la même hauteur de capitales ;
  - titres en surimpression : masque par couleur sur la dernière image, opacité estimée par moindres carrés, reconstruction du mur pendant le fondu ; ne traiter qu'à partir de l'image où le titre apparaît réellement (sinon faux positifs) ;
  - plaques qui bougent : suivi par interpolation des boîtes OCR (+ extrapolation à l'entrée du champ).
- **Sous-titres** : copier le style de la vidéo source (ici Montserrat Black, contour noir 8 px, ≤ 3 mots / 18 caractères).
- **Mixage** : musique ≈ 5 dB sous la voix, normalisation 2 passes + limiteur à ≈ -11 LUFS (niveau des originaux).
- **Encodage** : `libx264 -preset slow -crf 15 -tune animation`, audio AAC 256 kb/s 48 kHz.
