# tools/blender : rendu 3D « cartoon à contours » (style des vidéos « video original »)

Installation (conteneur Linux) : `pip install bpy` (Blender 5.3 en module Python) puis
`apt-get install -y libegl1 libgl1-mesa-dri libegl-mesa0 libgles2` pour qu'Eevee tourne sans GPU (llvmpipe).

- `toon3d.py` : bibliothèque.
  - Décor : `toon()` (aplat + une ombre douce, reçoit les ombres), `flat()` (aplat pur), primitives
    arrondies `rbox / sphere / tube`, `curve_line()`.
  - Personnages : `toon_p()` = lumière « peinte » calculée depuis la normale (dégradé doux, aucune ombre
    portée parasite sur le corps ; direction réglée par `lumieres()` ou `set_ldir()`), `outline()`
    (contour noir par coque inversée), `fondre()` (soude des pièces en UN maillage lisse : remesh voxel
    + lissage), `meche()` (mèche plate effilée), `lock()` (tube effilé : doigts).
  - `Perso(...)` : pantin articulé. Cheveux `mop` (casque arrondi + frange en zigzag, un seul maillage)
    ou `papi` (touffes + mèche), mains-moufles à 3 doigts et pouce, yeux / bouche / sourcils / larmes
    en décalcomanies plaquées sur le crâne (shrinkwrap), lunettes, moustache.
    `expr(f, 'triste', 'pleure', k, mo=parole, larme=avancement)` (7 expressions, larmes qui glissent et
    disparaissent sans saut, yeux mouillés), `respire(f, br, sanglot)`, `pose(f, ...)`.
  - `souder(P)` : sweat et pantalon en un maillage chacun, déformés par un squelette qui suit les
    articulations (à appeler juste après `Perso`).
  - `camera()`, `lumieres()`, `point()`, `reglages()` (Eevee + Freestyle fin pour le décor, persos exclus).
- `scene_chambre2.py` : chambre d'enfant de nuit, ado en sweat, plan large puis gros plan (6 s).
- `scene_rue2.py` : rue de maisons en briques la nuit, papi à lunettes et moustache (3 s).
- `post.py` : vignette légère + flou des bords + voile, options `--halo --nuit --pluie --grain`, sortie 1080×1920.
- `board.py` : planche de comparaison originale | rendu.

Usage : `python3 scene_chambre2.py OUT still 30,95,140` (images fixes) ou `python3 scene_chambre2.py OUT anim 1 180`,
puis `python3 post.py OUT/ OUT_post/ --halo [--nuit --pluie]` et ffmpeg à 30 i/s.
Temps : ~25 s par image 720×1280 sur 4 cœurs sans GPU (on peut lancer 2-3 rendus en parallèle :
Freestyle est mono-cœur).

Pièges connus : `transform_apply()` applique aussi la position (l'origine des pièces passe à 0 : lire
les sommets, pas `o.location`) ; ne pas utiliser SIMPLE_DEFORM ; `setp()` met à jour la scène avant de
parenter ; un disque tourné de 90° en X a sa hauteur sur l'axe local Y ; le remesh voxel veut des
volumes fermés ; ne pas gonfler l'empty du torse pour respirer (tête et bras grossissent) : `respire()`.
