# tools/blender : rendu 3D « cartoon à contours » (style des vidéos « video original »)

Installation (conteneur Linux) : `pip install bpy` (Blender 5.3 en module Python) puis
`apt-get install -y libegl1 libgl1-mesa-dri libegl-mesa0` pour qu'Eevee tourne sans GPU (llvmpipe).

- `toon3d.py` : bibliothèque. Matériau `toon()` (aplat + une ombre douce), `flat()` (aplat pur),
  `outline()` (contour noir par coque inversée), primitives arrondies, `Perso` (pantin 3D articulé :
  grosse tête arrondie, yeux/bouche/sourcils en décalcomanies plaquées sur le crâne par shrinkwrap,
  cheveux « mèches » ou « papi », lunettes, moustache), `pose()`, `bouche()`, `cligne()`,
  `camera()`, `reglages()` (Eevee + Freestyle fin pour le décor, persos exclus).
- `scene_chambre.py` : chambre d'enfant de nuit, ado en sweat, caméra en orbite (5 s).
- `scene_rue.py` : rue de maisons en briques, nuit, papi à lunettes, vieille voiture (3 s).
- `post.py` : vignette sombre + flou des bords + voile, options `--pluie --halo --nuit`, sortie 1080×1920.

Usage : `python3 scene_chambre.py OUT still 140` (une image) ou `python3 scene_chambre.py OUT anim 1 150`,
puis `python3 post.py OUT/ OUT_post/ [--pluie --halo --nuit]` et ffmpeg à 30 i/s.
Temps : ~20 s par image 720×1280 (chambre), ~45 s (rue), sur 4 cœurs sans GPU.

Pièges connus : ne pas utiliser le modificateur SIMPLE_DEFORM (décale les pièces quand le perso n'est
pas à l'origine) ; `setp()` met à jour la scène avant de parenter (sinon matrices périmées) ;
les décalcomanies d'un disque tourné de 90° en X ont leur hauteur sur l'axe local Y.
