---
name: tiktok-traduction
description: Traduire en français (ou autre langue) une vidéo TikTok existante en qualité « publiable » — voix off IA calée sur l'image, musique d'origine conservée, sous-titres anglais incrustés effacés et remplacés, textes dessinés dans le décor (bulles, panneaux, plaques) traduits. À utiliser dès que l'utilisateur envoie une vidéo (.mp4) à traduire, doubler ou « refaire en français ».
---

# Skill : traduire une vidéo TikTok (voix + sous-titres + décor)

Validé sur deux vidéos de dilemme moral : « le père de 87 ans » (576×1024, filigrane TikTok) et « EHPAD »
(1080×1920 natif, bulle + panneaux + plaques). L'utilisateur a jugé le résultat « exactement ce que j'attendais ».
Objectif : **qualité visuelle et sonore avant tout** — on vérifie chaque étape en images avant de passer à la suivante.

Scripts : `tools/traduction/` (chaîne numérotée 0 → 6, un dossier de travail par vidéo).
Exemples de fichiers d'entrée réels : `references/exemple_ehpad/` et `references/exemple_pere/`.

---

## 0. Installation (une fois par conteneur, ~3 min)

```bash
pip install -q faster-whisper fonttools brotli librosa soundfile opencv-python-headless
pip install -q --index-url https://download.pytorch.org/whl/cpu torch torchaudio
pip install -q demucs easyocr
# torch et torchvision DOIVENT avoir la même version (sinon « operator torchvision::nms does not exist ») :
T=$(python3 -c "import torch;print(torch.__version__.split('+')[0])")
pip install -q --force-reinstall --no-deps --index-url https://download.pytorch.org/whl/cpu torchvision "torch==$T"
ffmpeg -hide_banner -filters | grep rubberband   # doit exister (accélération de la voix sans changer le timbre)
```
Polices : `assets/fonts/Montserrat-Black.ttf` et `Montserrat-ExtraBold.ttf` (OFL), déjà dans le dépôt.
Lancer les scripts Python avec `python3 -I` (isolement : le dossier de la vidéo ne doit pas pouvoir injecter de module).

## 1. Déroulé (≈ 40–60 min par vidéo, dont ~25 min de calcul)

Travailler dans un dossier du scratchpad, ex. `D=$SCRATCH/trad_<nom>`. Les rendus longs se lancent en arrière-plan
(`nohup … &` + attente par une boucle `until` en `run_in_background`), jamais en `sleep` au premier plan.

| # | Commande | Ce qu'il faut regarder avant de continuer |
|---|---|---|
| 0 | `python3 -I tools/traduction/0_preparer.py <video.mp4> $D` | `sheet.png` (scènes, **écran de fin TikTok**, textes dans le décor, filigrane) et `en_sentences.txt` |
| 1 | `python3 -I tools/traduction/1_separer_musique.py $D` | doit afficher `music.wav OK` (aucune voix résiduelle) |
| 2 | `nohup python3 -I tools/traduction/2_reperer_soustitres.py $D &` | ~6–14 min. Lancer tôt, en parallèle des étapes 3a–3c |
| 3a | écrire `$D/script_fr.txt` | **exactement une ligne par ligne de `en_sentences.txt`** |
| 3b | générer la voix ElevenLabs → `$D/voice_fr_raw.mp3` | voir §3 |
| 3c | `python3 -I tools/traduction/3_caler_voix.py $D --continu` | alignement ≥ 95 % ; colonne « ralenti » idéalement ≤ 1,5 |
| 4 | `python3 -I tools/traduction/4_lisser_ralenti.py $D [2.0] [1.1]` | « décalage max » ≤ 0,30 s ; voix FR `[fast-paced]` plus rapide que l'EN → `1.2 1.3` (image accélérée jusqu'à ×1,3) |
| 5a | écrire `$D/config.json` (après lecture de `ocr.json`) | voir §4 |
| 5b | `python3 -I tools/traduction/5_montage.py $D 150,520,975,1061` | **mode test** → `$D/test.png` ; itérer jusqu'à ce que ce soit propre |
| 5c | `nohup python3 -I tools/traduction/5_montage.py $D &` | ~10–15 min en 1080p |
| 6 | `python3 -I tools/traduction/6_mixer.py $D <sortie.mp4>` | volume ≈ -11 LUFS et transcription finale fidèle |
| 7 | contrôle final §6, puis livrer avec `SendUserFile` (display `render`) | |

**Écran de fin TikTok** (logo + pseudo sur fond noir, souvent les 3–5 dernières s) : le couper AVANT l'étape 0 :
`ffmpeg -i in.mp4 -t <fin_en_s> -c:v libx264 -crf 14 -preset slow -c:a copy coupe.mp4`.

## 2. Traduction (script_fr.txt)

- Une ligne = une phrase anglaise, dans le même ordre (le calage se fait phrase à phrase). Si la transcription anglaise
  a mal coupé une phrase, garder quand même le même nombre de lignes.
- Garder la **2e personne (« tu »)**, des phrases courtes, le présent, les chiffres précis. Ton oral, naturel en France :
  « care home » → **EHPAD** ; « mortgage » → crédit immobilier ; « mum/mom » → ta mère ; « £800 » → garder ou convertir selon la cible.
- **Adapter, ne pas traduire mot à mot** : viser **le même nombre de syllabes que l'anglais** (±5 %). Une traduction
  littérale fait ~20–45 % de syllabes en plus → il faut accélérer la voix → elle perd son calme. Exemples validés :
  « It was easy to say » → « Facile à dire. » ; « Now you're 40 » → « Aujourd'hui, 40 ans. » ; « But you'd be up every
  night » → « Mais tes nuits seraient blanches. » ; « Your kids barely see you » → « Tes enfants te voient à peine. »
  Compter les syllabes (groupes de voyelles, e muet final retiré) pour EN et FR avant de générer la voix.
- Les citations entre « » : écrire `« Ne me mets jamais dans un EHPAD. »` (les guillemets sont recollés aux mots automatiquement).
- Faire valider le texte par l'utilisateur seulement s'il l'a demandé ; sinon l'annoncer dans le compte rendu.

## 3. Voix (ElevenLabs)

- Outil `creative_generate_speech`, modèle **`eleven_v3`** (mesuré : seul modèle pleine bande — aigus à -14/-22 dB, fond à -85 dB ;
  v4 et multilingual_v2 sont coupés à ~8,5 kHz avec un fond à -65 dB → voix « radio » + souffle audible en voix seule), **`generations_count: 1`**, tout le texte en **une seule prise**
  (prosodie naturelle). Ne jamais relancer une génération pour « réessayer » : chaque appel est facturé.
- Voix de la chaîne : **Aurele** `dWO8qUk49XKRMp3TSmAT` (homme, français standard, grave et calme) — garder la même voix
  d'une vidéo à l'autre. Sinon `creative_list_voices` avec `languages:["fr"]`, `gender`, `descriptives:["deep","calm"]`.
- **Ton calme et posé** (demande explicite de l'utilisateur) : commencer le prompt par `[calm]` (PAS `[softly]` : respirations et graves en trop), et `[slowly]`
  + « … » sur la question finale. v4 n'a pas de réglage de vitesse : le rythme vient du texte court + des balises.
- Coût observé : ~700–800 crédits pour ~130–140 mots. Écrire les nombres en lettres dans le prompt (« quatre-vingt-deux »)
  et les garder en chiffres dans `script_fr.txt` (sous-titres).
- Interroger `creative_get_flow_run_status` jusqu'à `all_completed`, puis `curl -sfL -o $D/voice_fr_raw.mp3 "<content_url>"`.

### Calage (étape 3) — réglages qui ont marché
- **Mode `--continu` = la règle** : la prise ElevenLabs reste d'un seul tenant (ni coupe, ni accélération, pauses et
  respirations naturelles) et c'est l'image qui se cale dessus. L'ancien mode (phrases découpées puis recollées avec
  des pauses « à l'anglaise ») produisait des **coupures audibles** (fins de mots rognées, silences numériques) —
  l'utilisateur l'a entendu dès que la musique a été retirée. Bonus : vidéo plus courte et moins ralentie.
- **Tempo 1.0 (aucune accélération) dès que le texte est adapté** : c'est ce qui garde l'intonation calme.
  Sinon Rubber Band `tempo` ≤ 1.18 (timbre et formants préservés) — jamais `atempo`.
- Comparer la prosodie au narrateur d'origine (`vocals_en.wav`) : hauteur médiane, temps de parole, syllabes/s.
  Si la voix FR parle nettement plus vite que l'original, raccourcir le texte plutôt que d'accélérer.
- Pauses entre phrases = 90 % des pauses anglaises, bornées 0,20–0,45 s.
- Découpage de la voix FR en phrases par **alignement de texte** (diff mot à mot script ↔ transcription) : robuste
  quand Whisper fusionne des phrases courtes en liste à virgules (« 40 ans, deux enfants, un crédit ») ou écrit
  « épade » pour EHPAD. Viser ≥ 95 % de mots retrouvés (affiché). Les sous-titres utilisent le **texte exact** du script.
- Si le français déborde encore : **l'image est ralentie** (étape 4) avec une courbe de vitesse **lissée** (σ = 2 s),
  jamais d'à-coups. Ralenti moyen observé 1,2×, max 1,6×, décalage voix/image ≤ 0,3 s.
- **Ne pas** utiliser `minterpolate` (interpolation de mouvement) : images fantômes sur le dessin animé. On répète des images.

### Voix plus humaine (balises d'émotion, eleven_v3)
- Placer quelques balises aux moments clés, pas à chaque phrase : `[sighs]` après le fait choc, `[elderly voice]` pour
  la réplique d'un vieux parent, `[warmly]`, `[serious]`, `[thoughtful]`, `[tired]`, `[sad]`, `[hesitant]`,
  `[exhales]`, puis `[pause] [slowly]` avant la question finale. Les balises ne sont pas prononcées.
- Effet secondaire : ~1–1,6 s de pause (silence numérique pur) par balise → `resserrer_pauses.py <dossier> 0.5`
  AVANT `3_caler_voix.py` : retire seulement le silence pur, garde 0,5 s par pause, soupirs intacts.
- Ne pas utiliser `--adoucir-souffles` au mixage : il aplatirait les soupirs voulus.

### Voix fournie par l'utilisateur (le plus sûr pour la qualité)
L'outil ElevenLabs de la session rend un MP3 128 kb/s et, en v4 / multilingual_v2, coupé vers 8,5 kHz ; sur le site,
l'utilisateur choisit format et réglages (il travaille en **v4**). Si le rendu ne lui convient pas, lui proposer
de générer la voix lui-même (texte de `script_fr.txt` d'un bloc) et d'envoyer le fichier : le copier en
`voice_fr_raw.mp3` (ou `.wav`), puis `3_caler_voix.py --continu`, et `6_mixer.py … --sans-musique --voix-brute`
(aucun traitement autre que le volume).
**C'est la méthode retenue par l'utilisateur** (validée sur EHPAD, voix « Justin Doré – Documentary Narrator » v4) :
- l'utilisateur envoie la vidéo d'origine + le fichier ElevenLabs (une prise d'un bloc) ; si la vidéo est déjà
  connue (même durée), reprendre le dossier existant (video.mp4 1080p, ocr.json, config.json, script_fr.txt) ;
- contrôler le fichier (bande passante, fond, crête, LUFS) mais NE PAS resserrer les pauses ni « restaurer » ;
- `--voix-brute` = un seul gain linéaire vers -14 LUFS, plafonné à -1 dBFS de crête, sans limiteur ni
  rééchantillonnage : si la prise est à -19 LUFS avec crête -2 dBFS, la vidéo sort vers -18 LUFS. C'est voulu ;
  forcer -14 compresserait des secondes entières de voix ;
- **durée cible < 40 s** : v4 n'a PAS de curseur Vitesse sur le site → faire générer sans balises de pause
  ([short pause], [long pause], [inhales deeply]), phrases courtes reliées par des virgules, `[fast-paced]` en tête ;
  puis `resserrer_pauses.py $D 0.15 -60` (silence < -60 dB seulement, souffles gardés, pause sans souffle
  ≥ 0,4 s) : EHPAD 44,4 s → 38,4 s de voix → vidéo 39,8 s, ralenti moyen 1,12× ;
- une prise site de ~50 s pour une source de 35 s donne un ralenti moyen ~1,45× : acceptable ; au-delà,
  suggérer à l'utilisateur la vitesse 1,05–1,1 dans les réglages du site.

### Sous-titres fixes, sans emojis (préférence du 2 déc. : vidéo « portefeuille »)
L'utilisateur a demandé des sous-titres **immobiles** et **sans emojis** : `"caption": {"fixed": true, "default_y": <y des
sous-titres EN>}` et pas de clé `emojis`. Demander (ou reprendre la dernière préférence) à chaque nouvelle vidéo.
- Ponctuation française (« toi ? », « prévenu : ») : collée au mot précédent par une espace insécable, jamais seule.
- Un bloc de sous-titre se termine aussi après « : » et « ; ».
- Si l'EN garde sa dernière phrase jusqu'à la fin, la dernière FR reste aussi affichée jusqu'à la fin (sinon on
  voit la tache d'effacement).
- OCR : un sous-titre qui « perd » son premier mot (« it home? » → « home? ») garde la boîte la plus large.
- Plaque : `"en"` peut être une liste de lectures OCR (« £800 » est lu E800, {800, 2800) ; une plaque
  disparaît 4 images après sa dernière lecture OCR. Montants : convertir en € à l'image comme dans la voix.

### Sources basse définition / sous-titres EN qui bougent (vidéo « don d'organes »)
- Sous-titres EN à des hauteurs variables : `band` large (ex. [60, 720] sur 1024) + `fixed` pour les FR ;
  ajouter à `protect` les mots des textes du décor que la bande traverse (formulaire, panneaux : « cardiac »,
  « registered », « not »…) sinon ils sont effacés.
- `"outline": 9` (caption) : efface aussi le contour sombre flou des lettres sur les sources 576 px.
- Les grandes formes blanches pleines (horloge, feuille) et les fines lignes blanches (séparation d'écran partagé)
  traversées par un sous-titre sont gardées automatiquement.
- `"near_black": 70` (caption) : n'efface que le blanc collé au contour quasi noir des lettres ; les néons,
  lampes et feuilles (contours gris) traversés par un sous-titre restent intacts.
- `"pad_x": 30` (caption) : élargit les boîtes OCR (l'OCR rate souvent un petit premier mot : « a promise »).
- `"erase": [{"frames": [a, b], "roi": [x0, y0, x1, y1]}]` : zone à effacer en plus quand une lettre touche
  un objet blanc (bougie) et reste visible. Vérifier les écrans partagés à l'aperçu.
- **Ne pas mettre « @ » dans `protect`** s'il n'y a pas de filigrane : l'OCR lit parfois « @On the » et toute la
  zone du sous-titre devient intouchable pendant ±45 images. Même piège avec un mot du décor qui est AUSSI dit dans
  les sous-titres (« warning », « reckless ») : vérifier `ocr.json` (hauteur des boîtes) et utiliser des entrées
  précises (« reckless driving ») ou sensibles à la casse : `"=WARNING"` (texte exact), `"^PRISO"` (sous-chaîne) —
  utile quand le document dit « PRISON RECORD » et le sous-titre « left prison » au même moment.
- Les textes des `buttons` (« NAME HIM ») sont exclus d'office des sous-titres (sinon leur petite hauteur fausse la
  règle des formes pleines et des lettres du vrai sous-titre ne sont pas effacées).
- Rythme voix : `[fast-paced]` sur l'exposition, puis `[calm]` / `[slowly]` à partir de l'émotion (demande utilisateur) ;
  dans ce cas ne retirer que le silence mort (`resserrer_pauses.py $D 0.35 -60`).

- `2b_effacer_temporel.py` (EXPÉRIMENTAL, non validé) : reprend le vrai décor des images voisines au lieu de
  l'inpainting ; lent (~20–30 min sur 1 200 images) et efficace seulement quand le sous-titre EN se déplace.
  L'utilisateur préfère publier vite : le proposer, ne pas l'imposer.

### Emojis dans les sous-titres (sur demande)
`config.json` → `"emojis": [["mot", "😔"], …]` dans l'ordre du script, `"emoji_size": 150`. Chaque emoji s'affiche
**au-dessus** du bloc de sous-titre qui contient ce mot (même ponctuation que `words_fr.json`, ex. `"seul."`), avec
un petit « pop » de 0,25 s. En mettre sur ~1 bloc sur 2 : mots concrets (👴 82 ans, 💸 crédit, 💼 travail,
🩺 médecin, 🏥 EHPAD, 🌳 jardin) et émotions (😔 seul, 😰 tombé, 🥱 nuits blanches, 😫 épuisée, 💔 rompu).
Police Noto Color Emoji (`fonts-noto-color-emoji`). **Éviter** les séquences ZWJ (👨‍👩‍👧, 👩‍⚕️, 😮‍💨),
les variantes ❤️/☀️ (U+FE0F) et 👪 (rendu gris) : vérifier la planche avant le rendu.
Aperçu sans tout rendre : `PEEK=50,250,600 python3 -I tools/traduction/5_montage.py $D` → `$D/peek.png`
(images de SORTIE, sous-titres et emojis compris ; ne touche pas à video_fr_silent.mp4).

## 4. config.json (textes à l'image)

Lire `ocr.json` pour trouver : la bande verticale des sous-titres anglais (grands textes, souvent centre à ~69 % de la hauteur),
le filigrane, et les textes du décor avec leurs images de début/fin. Script d'inspection utile :
```python
import json; o = json.load(open(f"{D}/ocr.json"))
for k in sorted(o, key=int):
    for b in o[k]: print(int(k), round(int(k)/30, 1), b)   # filtrer par hauteur, y, texte…
```
Clés (toutes optionnelles, coordonnées en pixels source — voir docstring de `5_montage.py`) :
- `caption.band` : [y_min, y_max] des **centres** des sous-titres anglais. Trop large = des textes du décor
  (pierre tombale, panneau « NO SERVICE ») seraient effacés ; trop étroit = sous-titres oubliés.
- `caption.default_y`, `max_words` (3), `max_chars` (18), `size` (92), `stroke` (8), `font` : **copier le style de la source**
  (mesurer sur une image pleine résolution ; Montserrat Black + contour noir 8 px colle à la plupart des TikTok).
- `caption.fallback_x_max` + `protect` : vidéo avec filigrane (ex. `["tiktok","@","oddly","logical"]`, x max ≈ 0,69×largeur).
  **Ne jamais effacer le filigrane d'un créateur.**
- `bubbles` : bulle de dialogue blanche → `frames` [début, fin] (mesurer quand le blanc apparaît/disparaît), `roi`, `text`.
- `titles` : textes en surimpression fixes (couleur unie + contour sombre) → `start_frame` = **première image où le titre
  apparaît vraiment** (sinon faux positifs : titres fantômes et flou sur la scène précédente), `region`, `items`
  (`color` ∈ yellow/blue/red/green/white, `lines` FR).
- `plaques` : petits panneaux qui bougent avec la caméra → `from_frame`, `items` [{en, fr}] (suivis via l'OCR, extrapolés à l'entrée du champ).
- Les petits textes du décor croisés par un sous-titre (ex. légendes « mute / keypad / speaker » d'un téléphone) sont
  protégés et **restaurés automatiquement** à partir de leur dernière apparition intacte (suivi zoom + translation).
- Laisser en anglais ce qui se comprend tel quel (« Work » sur un écran, « Dr. Patel », UI de téléphone) — le dire à l'utilisateur.

## 5. Son (étape 6)

- **Voix ElevenLabs « étouffée / comme à la radio »** : les prises arrivent en MP3 44,1 kHz mais leur contenu est
  coupé net vers 8,5 kHz (-60 dB au-dessus de 10 kHz, contre ≈ -20 dB pour une vraie voix). Sans musique, ça s'entend.
  `6_mixer.py` le détecte et **restaure** automatiquement : harmoniques d'exciteur gardées uniquement > 8,5 kHz,
  ajoutées en parallèle (+5 dB), passe-haut 75 Hz, -3 dB à 220 Hz (les prises `[softly]` sont boomy), de-esser léger.
  Cible : bande 10–16 kHz ≈ -20/-25 dB (relatif au total), comme la voix d'origine. `--voix-brute` pour désactiver.
  Mesurer avec un profil par bandes (20-120, 120-300, 300-1k, 1-3k, 3-6k, 6-10k, 10-16k Hz) voix FR vs `vocals_en.wav`.

- Musique d'origine séparée par demucs. Si elle est trop courte : **rallonger par répétition d'un passage de N temps**
  (similarité chroma+MFCC > ~0,95, raccord 80 ms) — **jamais la ralentir**.
- Musique 5 dB sous la voix ; **ducking** −4 dB pendant la voix, −9 dB sur la dernière phrase (la question finale doit
  être limpide) ; creux d'égaliseur −4 dB à 2,5 kHz et −2 dB à 1,2 kHz ; fondu de sortie 2 s.
- Normalisation 2 passes + limiteur → ≈ −11 LUFS (les originaux mesurés : −10,4 / −10,5 LUFS).
- **Version voix seule** (`--sans-musique`) : demandée par l'utilisateur pour la vidéo EHPAD — la voix posée sur l'image,
  rien d'autre. Dans ce cas la qualité de la voix est exposée : c'est là que l'adaptation courte + tempo 1.0 compte le plus.

## 6. Contrôle qualité (obligatoire avant de livrer)

1. **Planche contact** du rendu final (`fps=1,scale=150:-1,tile=11x4`) : aucun mot anglais, sous-titres FR présents et bien placés.
2. **Recadrages pleine résolution** sur : chaque texte du décor remplacé, les images juste AVANT l'apparition des titres
   (faux positifs), les zones où un sous-titre croise un élément du décor (icônes, légendes, boutons), les ratés d'OCR.
   Pour retrouver une image source s dans la sortie : index j tel que `round(timemap_frames[j]*fps) == s`.
3. **Transcription Whisper `medium`** du mix final (affichée par l'étape 6) : comparer au script. Si un mot clé est mal
   entendu, transcrire la voix seule : si elle est correcte, c'est la musique → augmenter le ducking ; sinon,
   régénérer seulement la phrase concernée (≈ 40 crédits) après accord de l'utilisateur.
   (Whisper se laisse influencer par le contexte : « ta femme » vs « ta famille » — juger aussi passage isolé.)
4. Durée, résolution (1080×1920), volume. Livrer `SendUserFile` + compte rendu : ce qui est fait, crédits dépensés,
   défauts résiduels **nommés honnêtement** (ex. « encoche de 3 images sur un bord de porte »), ce qui est resté en anglais.

## 7. Pièges rencontrés (et réglés)

| Symptôme | Cause | Réglage |
|---|---|---|
| `operator torchvision::nms does not exist` | torch/torchvision désaccordés | réinstaller torchvision CPU à la version de torch |
| OCR ~14 min | lecture pleine résolution | `2_reperer` lit à 540 px de large au-dessus de 700 px |
| Texte du décor effacé (pierre tombale) | bande des sous-titres trop large | resserrer `caption.band` |
| Filigrane rongé | zone de secours trop large | `protect` + `fallback_x_max` |
| Icônes/légendes effacées | zone de secours trop haute / sous-titre qui chevauche | secours = hauteur des sous-titres voisins ; restauration des légendes |
| Lettres pleines non effacées dans une bulle | « fermeture » morphologique insuffisante | remplissage par contours (déjà dans le script) |
| Titres fantômes avant leur apparition | `start_frame` trop tôt | le régler sur la vraie première image |
| Bord de porte grignoté au fondu des titres | reconstruction trop large | colonnes sombres exclues (déjà dans le script) ; résidu de ~3 images acceptable |
| Voix qui « pompe » / timbre modifié | `atempo` | Rubber Band, tempo ≤ 1,22 |
| Caméra qui accélère/freine | ralenti par phrase | courbe lissée σ = 2 s |
| Bruit parasite en voix seule | souffle de fond de la prise v4 remonté par la normalisation + grésillement de l'exciteur | **eleven_v3** + respirations adoucies + -14 LUFS sans écraser |
| Voix étouffée, « radio » | prise ElevenLabs coupée à ~8,5 kHz + graves gonflés par `[softly]` | restauration auto dans `6_mixer.py` |
| Coupures brutales entre les phrases | voix découpée puis recollée | `--continu` (voix intacte) |
| Mot final mal compris | musique qui monte à la fin | ducking −9 dB sur la dernière phrase + creux EQ |
| Image fantôme au ralenti | `minterpolate` | répétition d'images |

## 8. Droits

Ces vidéos appartiennent à leurs créateurs. Garder leur filigrane, ne pas le masquer ; rappeler à l'utilisateur que la
version traduite sert à étudier le format et que pour publier il vaut mieux produire ses propres histoires
(skill `tiktok-dilemme`).
