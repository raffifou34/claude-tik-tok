---
name: tiktok-dilemme
description: Écrire et produire une vidéo TikTok verticale de ~50 s au format « dilemme moral en 2e personne » (vraie animation cartoon 2D plate dessinée en code, voix et bruits ElevenLabs, sous-titres 2 mots, outro avec deux cases de choix). À utiliser dès que l'utilisateur envoie une histoire ou un thème à transformer en vidéo dans ce style.
---

# Skill : TikTok « Dilemme moral » (style analysé sur 3 vidéos de référence)

> **Procédé validé par RAFF le 2026-12-04 sur « Le mariage » (v8) : à suivre pour TOUTES les vidéos.**
> Résumé : script → voix par l'API ElevenLabs (`tools/elevenlabs_api.py`) → dessin + animation en code (`tools/dessin/`) → bruits ElevenLabs →
> sous-titres → **pas de musique** (il l'ajoute dans TikTok) → outro avec deux cases. Détails au §4.
> Exemple complet de référence : `references/exemple_mariage/` et `tools/dessin/anim_full.py`.

Références analysées (voir `references/transcripts.md`) :
1. **Le père de 87 ans** qui grille un feu rouge en revenant de la tombe de sa femme → *lui prendre ses clés ou le laisser conduire ?*
2. **La femme morte il y a 20 min**, une ado de 14 ans a besoin de son cœur, mais promesse de ne jamais « la laisser ouvrir » → *tenir ta promesse ou sauver sa fille ?*
3. **Le portefeuille avec 800 £** = exactement ton loyer impayé ; le propriétaire du portefeuille est en train de perdre sa maison → *le rendre ou le garder ?*

---

## 1. Les chiffres clés (mesurés)

| Mesure | Valeur |
|---|---|
| Format | 9:16 vertical (référence 576×1024, on produit en 1080×1920, 30 fps) |
| Durée totale | 41–45 s dans les références ; **~50 s** pour nos créations (voix ~47 s + outro ~3 s) |
| Durée de la narration | ~39 s, puis 1–5 s de musique seule à la fin |
| Nombre de mots | **145–148 mots** (en anglais) → viser **135–150 mots en français** |
| Débit | ~3,7 mots/s, régulier, sans temps mort (pauses de 0,4–0,9 s seulement entre les phrases) |
| Plans | ~15–22 plans, **2–3 s chacun**, jamais de coupe franche |
| Sous-titres | **2 mots max** par carton, coupure forcée après la ponctuation |
| Musique | présente dans les références, mais **nous n'en mettons PAS** : RAFF l'ajoute lui-même dans TikTok |
| Voix | masculine, grave (~100–135 Hz), calme, intime, presque chuchotée |

## 2. Structure narrative (la formule)

Tout est écrit **à la 2e personne (« tu »)** : le spectateur EST le personnage principal. Phrases courtes, au présent, une information par phrase.

| # | Bloc | Timing | Rôle | Exemples tirés des références |
|---|---|---|---|---|
| 1 | **Accroche choc** | 0–4 s | 1 phrase, situation extrême déjà en cours. Commence par « Ton/Ta… » ou « Tu viens de… ». | « Ton père vient de griller un feu rouge et n'a jamais vu la petite fille sur le passage piéton. » / « Ta femme est morte il y a 20 minutes et un médecin te demande déjà son cœur. » |
| 2 | **Faits & chiffres** | 4–12 s | 2–3 phrases factuelles avec des **nombres précis** (87 ans, 3 ans, 800 £, 14 ans, d'ici vendredi). | « Il a 87 ans. Sa vue baisse. » |
| 3 | **Ancrage émotionnel** | 12–20 s | Un détail intime, un rituel, un souvenir, **une réplique entre guillemets**. C'est ce qui rend le choix « facile » impossible. | « Je reviens dimanche prochain, ma chérie. » / la promesse au dîner / ta fille qui a déjà commencé à ranger ses jouets. |
| 4 | **Le verrou** | 20–26 s | Pourquoi il n'y a pas de 3e solution : contrainte pratique ou délai. | « Tu habites à 4 h. Il n'y a pas de bus pour le cimetière. » / « réponse dans l'heure » |
| 5 | **Le retournement (optionnel mais puissant)** | 24–30 s | L'autre camp reçoit un visage humain. Introduit par « Puis… / Mais… ». | « Puis tu vois un homme au bout du couloir, encore en tenue de travail, qui tient son cartable. C'est son père. » / « Sur ses grilles : un avis d'huissier. Il va perdre sa maison. Comme toi. » |
| 6 | **Récap symétrique** | 28–36 s | Les 2 options en miroir, même construction grammaticale. | « Si tu prends ses clés, personne n'est blessé. Mais il ne reverra plus jamais la tombe de maman. Si tu le laisses conduire… » / « D'un côté, une promesse… de l'autre, un anniversaire de plus pour sa petite fille. » |
| 7 | **Question finale** | 36–39 s | « Alors, [lieu précis] ce soir, tu [A] ou tu [B] ? » — binaire, courte, verbes concrets. Pousse aux commentaires. | « Alors, assis dans ce couloir ce soir, tu tiens ta promesse ou tu sauves sa fille ? » |

### Règles d'écriture
- **Aucune bonne réponse** : les deux options doivent coûter quelque chose de concret à quelqu'un d'aimable. Personne n'est méchant.
- **Le prix de chaque option est nommé explicitement** (« personne n'est blessé » / « il ne reverra jamais »).
- **Symétrie et rimes internes** : « ta fille garde sa maison / il pourrait garder la sienne » ; « il garde ses dimanches ».
- **Vocabulaire simple, quotidien**, aucun mot savant, aucun jugement du narrateur.
- **Le lieu de la question finale** reprend un lieu montré dans la vidéo (le couloir, sa grille, ce dimanche).
- La dernière phrase est **répétée visuellement** : sous-titre final tenu 1–2 s pendant que la musique continue.
- Pas de « abonne-toi », pas de CTA : la question EST le CTA.

## 3. Direction artistique

### Style graphique
- **Cartoon 2D vectoriel plat** (PAS de 3D, vérifié 2026-12-03 sur les vidéos publiées) : aplats de couleur, ombrage doux simple, fins contours sombres, décors vectoriels détaillés, palette un peu désaturée.
- **Personnages** : grosse tête ronde, grands yeux blancs ronds à pupille noire, sourcils épais, petit nez rond, oreilles visibles, petites taches de rousseur sur les joues, bouche simple ; corps courts (~3 têtes). Émotions lisibles (inquiet, triste, sourire tendre).
- **Héros récurrent (« toi »)** : homme, cheveux bruns en épis, **sweat à capuche violet**, jean, baskets rouges. Le garder identique dans toutes les vidéos = identité de la chaîne.
- **Palettes par ambiance** : nuit/pluie violet-bleu avec lumières de fenêtres jaunes ; couchers de soleil chauds pour les souvenirs heureux ; gris-bleu froid pour l'hôpital ; intérieurs bois orangé pour la maison.
- **Effets** : pluie, halos de lampadaires, lune, vignettage léger permanent.

### Grammaire visuelle (à reproduire)
| Procédé | Quand l'utiliser |
|---|---|
| **Zoom avant rapide** sur le plan d'ouverture | Accroche (0–3 s) |
| **Lent push-in / pan / tilt** continu sur chaque plan | Partout : l'image ne doit jamais être figée |
| **Fondu enchaîné court / tilt vers le ciel puis redescente** | Entre les plans (jamais de cut sec) |
| **Insert document plein cadre** (lisible : « FINAL NOTICE 800 £ / vendredi », formulaire « NON INSCRIT », permis de conduire) | Quand un chiffre ou une règle est énoncé |
| **Bulle de pensée** (nuage blanc au-dessus de la tête, souvenir dedans en tons chauds) | Souvenir / promesse |
| **Désaturation (gris)** | Conséquence hypothétique négative (« la prochaine fois, elle n'aura peut-être pas le temps ») |
| **Écran partagé haut/bas** avec ligne blanche | Récap symétrique et question finale (option A en haut, option B en bas) |
| **Plan serré sur les mains / l'objet du dilemme** (clés, portefeuille) | Question finale |

### Sous-titres
- Police **Montserrat ExtraBold**, blanc, fin contour sombre + ombre portée floue (aucun fond).
- **2 mots** par carton, centré, à ~62 % de la hauteur (remonter à ~35 % si un visage est à cet endroit).
- Synchronisés au mot près (horodatage par `tools/aligner.py`, Whisper étant bloqué).

### Audio (validé 2026-12-04)
- **Voix off** : générée par l'API ElevenLabs à partir du script avec tags (voir §4.2). Voix française
  **sans accent québécois** : « Justin Doré - Documentary Narrator » (prise validée). On ne touche pas à la voix (gain seul).
- **PAS de musique** (RAFF l'ajoute dans TikTok).
- **Bruitages synthétisés en code** (pas, talons, toc à la porte, bips, pages, « bulle », scintillement, choc) : discrets,
  ~15 dB sous la voix. Chaque effet est normalisé puis multiplié par `SFX_LEVEL` × gain de l'événement.
- **Bruits des personnages = vrais sons ElevenLabs** (souffle choqué, rires, soupir ému, reniflement, toux, sanglots, pleurs,
  respiration…). Les versions synthétisées en code ont été refusées. Placés 6–10 dB sous la voix, coupés court.
- **Pluie / ambiance** : seulement un **très léger bruit blanc** filtré (niveau 0.0035). Pas de gouttes synthétisées, pas de
  souffle d'ambiance ailleurs (RAFF l'entend comme un défaut), silence numérique après la voix.
- **Niveau final** : -14 LUFS intégré, crête ≤ -1 dB (volume + `alimiter`, voir §4.7).

## 4. Pipeline de production (procédé validé)

### 4.1 Script
Écrire selon la formule §2 (135–150 mots, ~47 s de voix). Le faire valider par RAFF. Soigner les transitions entre
paragraphes (une phrase-pont, ex. « Mais ce jour-là, ce n'est pas seulement le sien. ») : une coupure brutale lui déplaît.

### 4.2 Voix (API ElevenLabs, automatique)
Script avec tags de ton en tête de paragraphe (`[fast-paced]` accroche et faits, `[slowing down, softer]` phrase-pont,
`[calm]` cœur, `[slowly]` question finale) dans `projects/<nom>/script_fr.txt`, puis :
`python3 tools/elevenlabs_api.py voix projects/<nom>/script_fr.txt projects/<nom>/voice.mp3`
(Justin Doré, `eleven_v4`, mp3_44100_128, ≈ 1 crédit par caractère). Écrit aussi `words.json` à partir des temps
fournis par ElevenLabs. Lancer `credits` ou `--estimer` d'abord ; au-dessus de `--max` (1 000) le script refuse :
demander l'accord de RAFF. Ne marche que sur l'environnement cloud « claude-tik-tok » (le proxy injecte la clé).
Repli si l'API est inaccessible : RAFF génère dans ElevenLabs et envoie le MP3 → `projects/<nom>/voice.mp3`.

### 4.3 Alignement des mots
Inutile si la voix vient de l'API (`words.json` déjà écrit) ; sinon :
`python3 tools/aligner.py projects/<nom>/voice.mp3 projects/<nom>/script_fr.txt projects/<nom>/words.json`
(Whisper/Hugging Face sont bloqués ; l'aligneur utilise les silences + noyaux syllabiques). Vérifier quelques temps.
Si RAFF renvoie une autre prise plus tard : aligner la nouvelle (`words_v2.json`), mettre `VOICE_FILE`/`WORDS_FILE`
dans le script d'animation : tout (scènes, bouches, sous-titres, effets) se recale seul par déformation du temps.

### 4.4 Dessin et animation en code (pas d'images IA, pas de zooms sur images fixes)
Moteur dans `tools/dessin/` (voir `tools/dessin/README.md`) : pantins SVG articulés de face (`perso.py`) et de profil
(`profil.py`), décors détaillés (`decor.py`, `fonds.py`), caméra continue, pluie, bulle de souvenir, filtre gris.
- Copier `tools/dessin/anim_full.py` en `tools/dessin/anim_<nom>.py`, changer `P` (dossier projet) et réécrire les
  fonctions de scène `s_xxx(T)` + la liste `SCENES` (début, fin, fonction ; fondu `XF` = 0,22 s entre scènes).
- **Vraie animation** : lip-sync sur l'enveloppe de la voix (`VOICE.mouth(T)`), clignements, respiration (`bob`),
  balancement de tête, sourcils, cheveux qui bougent, ombres au sol, mouvements de bras, caméra qui bouge toujours.
- **Marche** : toujours `marche(distance_px, échelle, amp, run=False)` de `profil.py` (pieds posés sans glisser, genoux
  dans le bon sens, bras en balancier). La distance vient de la position x du personnage ; bruits de pas avec
  `pas_marche(...)` qui reprend les mêmes paramètres.
- **Décors riches** dans chaque scène : meubles, plantes, cadres, fenêtres de nuit, rideaux, lampes, guirlandes,
  silhouettes, flaques… (RAFF a demandé « plus détaillé et réaliste »).
- Héros récurrent : `perso('heros', …)` (sweat violet, baskets rouges). Distribution dans `CAST` de `perso.py`.
- Vérifier avec une planche de 16 images clés avant le rendu complet.

### 4.5 Outro (obligatoire)
Après la question finale, le héros **se retourne vers le spectateur** (demi-tour par écrasement horizontal), hausse les
épaules en lip-sync sur la fin de la question, puis **deux cases** apparaissent au-dessus de sa tête avec un petit rebond
et un son « bulle » : verte = option A (ex. « TU TOQUES »), rouge = option B (« TU REPARS »), texte Montserrat ExtraBold
en majuscules. Elles restent **~3 s** (RAFF a demandé de raccourcir 4 s → 3 s), il regarde l'une puis l'autre. Voir
`choix(T)` et la fin de `s_porte` dans `anim_full.py`.

### 4.6 Bruits des personnages (API ElevenLabs)
Lister les moments (choc, rires, pleurs…) dans `projects/<nom>/bruits.json` :
`[{"nom": "gasp", "prompt": "young man sharp shocked gasp, quick inhale of surprise, close mic, no music", "duree": 1.5}]`
(prompts courts en anglais finissant par « close mic, no music »), puis
`python3 tools/elevenlabs_api.py bruits projects/<nom>/bruits.json` → `projects/<nom>/bruits/<nom>.mp3`
(`eleven_text_to_sound_v3`, ~17 crédits chacun ; un fichier déjà là n'est jamais régénéré). Annoncer le total à RAFF
dans le même message que la planche. Les découper et les placer dans `build_sfx()` / `clip()` (début, fin, fondu).

### 4.7 Rendu
```
cd tools/dessin && python3 anim_<nom>.py <scratch>/out.mp4 <scratch>/travail      # ~4 min (SVG → PNG Chromium → x264)
AUDIO_SEUL=1 python3 anim_<nom>.py <scratch>/out.mp4 <scratch>/travail            # refaire seulement le son (secondes)
ffmpeg -i out.mp4 -c:v copy -af "volume=XdB,alimiter=limit=0.85:attack=5:release=60:level=false" -c:a aac -b:a 192k final.mp4
```
Ajuster X pour obtenir **-14 LUFS** (mesure : `ffmpeg -i final.mp4 -af ebur128=peak=true -f null -`), crête ≤ -1 dB.
Vidéo 1080×1920, 30 fps, CRF 17, vignettage léger, sous-titres 2 mots Montserrat ExtraBold à 62 % de la hauteur.
Livrer dans `/mnt/project-files/<nom>/<nom>_vN.mp4` (une version numérotée par retour), mettre à jour `memoire/`.

### Ancien procédé (abandonné)
Images générées par IA + `tools/render.py` avec `shots.json` (zooms sur images fixes) : refusé par RAFF (« juste des
frames avec des zooms »). `tools/render.py` sert encore pour `caption_chunks`, `render_caption` et `vignette`.

## 5. Voir aussi
- **Traduire une vidéo existante** (voix FR, sous-titres, textes du décor) : skill `tiktok-traduction`.
- Réglages audio/sous-titres validés sur les traductions (Rubber Band, ducking, −11 LUFS, Montserrat Black contour 8 px)
  : à reprendre aussi pour les créations originales.
