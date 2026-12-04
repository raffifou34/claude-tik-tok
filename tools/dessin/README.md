# Moteur d'animation 2D en code (procédé validé 2026-12-04)

Dessin vectoriel SVG en Python, rendu image par image par Chromium (Playwright), montage ffmpeg.
Référence complète : `anim_full.py` (« Le mariage », version finale v8). Pour une nouvelle vidéo, copier
`anim_full.py` en `anim_<nom>.py`, changer `P` (dans `anim_mariage.py`, ou le redéfinir) et réécrire les scènes.

## Fichiers
| Fichier | Rôle |
|---|---|
| `anim.py` | outils : `ease`, `seg(t,a,b)` (0→1 adouci), `lerp`, `keys(t, [(t, val), …])` (images clés, tuples ok), `blink`, `Voice(mp3).mouth(t)` (lip-sync sur l'enveloppe), `camera(svg, cx, cy, zoom)`, `Rain().svg(t)` |
| `perso.py` | pantin de face : `perso(nom, x, y, échelle, expr, back, arms, flip, look, pose=dict(...), **tenue)`. `CAST` = distribution (heros, soeur, fiance, autre, pere). Expressions : neutre, sourire, joie, triste, pleure, choc, colere, coupable. Pose : `head`, `blink`, `mouth`, `look`, `lookY`, `brow`, `bob`, `squash`, `arm_l/arm_r=(épaule, coude)` (angle depuis la verticale, positif vers l'extérieur). Bras prédéfinis : `arms='coeur'`, `'mains_jointes'`, `'tend'`, `'leve'` |
| `profil.py` | pantin de profil : `perso_profil(nom, x, y, échelle, expr, facing=±1, pose)`. **Marche : `marche(distance_px, échelle, amp=1, run=False)`** (pieds posés sans glisser, IK des genoux, bras en balancier). `walk_pose` = ancienne marche, ne plus l'utiliser |
| `decor.py` | éléments de décor : murs, parquet, carrelage, tapis, plantes, cadres, fenêtre de nuit, rideaux, lampe, armoire, étagère, bougie, lustre, portant, ombre, halo |
| `fonds.py` | décors complets du « mariage » (parking pluvieux, boutique, hôpital, chambres, église, couloir, plage) : à reprendre / adapter |
| `scenes.py` | `DEFS` (dégradés et filtres SVG communs) + quelques éléments (lampadaire, voiture, lit) |
| `anim_mariage.py` | scènes pluie et porte + `P`, `VOICE` |
| `anim_full.py` | la vidéo complète : `SCENES`, fondus, outro `choix(T)`, effets `build_sfx()` / `synth()`, `pas_marche`, recalage sur une autre prise de voix (`VOICE_FILE`, `WORDS_FILE`, `to_new/to_old`), rendu `main()` et mixage `mux()` |
| `render_all.js` | `node render_all.js dossier_svg dossier_png` (1080×1920, attend les polices) |

## Recettes
- **Scène** : `def s_xxx(T): u = T - début; s = fond(u); s += perso(...); return camera(s, cx, cy, z)` avec la caméra en `keys(...)`.
- **Parler** : `pose=dict(mouth=VOICE.mouth(T) if t0 < T < t1 else 0)` sur les temps de `words.json`.
- **Marcher** : `x = keys(u, [(0, -150.0), (1.4, 330.0)])` puis `perso_profil(..., pose=marche(x + 150, échelle, amp=1 - seg(u, 1.25, 1.45)))` et dans `build_sfx` `pas_marche(t0, t1, lambda u: <même distance>, échelle, False, gain, 'pas')`.
- **Souvenir** : bulle qui grandit depuis la tête (`s_plage`). **Conséquence négative** : `<g filter="url(#gris)">`.
- **Demi-tour** : `scale(sq 1)` horizontal autour du personnage, passage dos → face quand `sq` est minimal.
- **Outro** : `choix(T)` (deux cases qui rebondissent, police Montserrat incrustée en base64).
- **Planche de contrôle** : écrire `frame(T)` pour 16 instants dans des SVG, `node render_all.js`, assembler avec PIL.
- **Son** : effets synthétisés dans `synth()` (`lib`), bruits de personnages = fichiers ElevenLabs découpés par `clip(nom, début, fin)`, niveaux dans `SFX_LEVEL`. Pluie = bruit blanc filtré à 0.0035. Pas de musique.
