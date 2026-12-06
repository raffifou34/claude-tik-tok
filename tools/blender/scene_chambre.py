"""Scène test : chambre d'enfant de nuit (comme « wallet p1 »), perso original, caméra en orbite.
python3 scene_chambre.py OUT_DIR [still|anim] [frame_start frame_end]"""
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from toon3d import *

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/chambre'
MODE = sys.argv[2] if len(sys.argv) > 2 else 'still'
s = reset()
os.makedirs(OUT, exist_ok=True)

# ---------- décor (collection 'decor')
W = 3.0; HW = 2.7
wall = toon('mur', '#8d93a8', ombre=0.82, lisse=True)
wall2 = toon('mur2', '#878ca1', ombre=0.82, lisse=True)
strip = flat('rainure', '#6d7287')
floor = toon('parquet', '#b77f4f', ombre=0.84, lisse=True)
plank = flat('joint', '#9c6a42')
ceil = toon('plafond', '#a9a7ad', ombre=0.8, lisse=True)
rbox('sol', (2 * W, 2 * W, 0.1), (0, 0, -0.05), floor, bevel=0)
rbox('plafond', (2 * W, 2 * W, 0.1), (0, 0, HW + 0.05), ceil, bevel=0)
rbox('mur_fond', (2 * W, 0.1, HW), (0, W + 0.05, HW / 2), wall, bevel=0)
rbox('mur_droit', (0.1, 2 * W, HW), (W + 0.05, 0, HW / 2), wall2, bevel=0)
rbox('mur_gauche', (0.1, 2 * W, HW), (-W - 0.05, 0, HW / 2), wall2, bevel=0)
# rainures verticales des murs
x = -W + 0.33
while x < W:
    rbox(f'r_f{x:.2f}', (0.012, 0.01, HW), (x, W - 0.002, HW / 2), strip, bevel=0); x += 0.33
y = -W + 0.33
while y < W:
    rbox(f'r_d{y:.2f}', (0.01, 0.012, HW), (W - 0.002, y, HW / 2), strip, bevel=0)
    rbox(f'r_g{y:.2f}', (0.01, 0.012, HW), (-W + 0.002, y, HW / 2), strip, bevel=0); y += 0.33
# lames de parquet
y = -W
k = 0
while y < W:
    rbox(f'lame{k}', (2 * W, 0.008, 0.004), (0, y, 0.002), plank, bevel=0)
    for j in range(4):
        xo = -W + ((j * 1.7 + k * 0.63) % (2 * W))
        rbox(f'bout{k}_{j}', (0.008, 0.16, 0.004), (xo, y + 0.08, 0.002), plank, bevel=0)
    y += 0.16; k += 1
# plinthes + corniche
for nm, sz, lc in (('pl_f', (2 * W, 0.04, 0.1), (0, W - 0.02, 0.05)), ('pl_d', (0.04, 2 * W, 0.1), (W - 0.02, 0, 0.05)),
                   ('co_f', (2 * W, 0.06, 0.06), (0, W - 0.03, HW - 0.03)), ('co_d', (0.06, 2 * W, 0.06), (W - 0.03, 0, HW - 0.03))):
    rbox(nm, sz, lc, toon('plinthe', '#c9c6cc'), bevel=0)
# fenêtre (mur droit) avec nuit
rbox('fenetre_cadre', (0.06, 1.5, 1.1), (W - 0.03, 0.9, 1.65), toon('cadre', '#f1ede4'), bevel=0.01)
rbox('fenetre_nuit', (0.02, 1.36, 0.96), (W - 0.065, 0.9, 1.65), flat('nuit', '#2c2c63'), bevel=0)
rbox('fenetre_lune', (0.01, 0.16, 0.16), (W - 0.08, 1.15, 1.9), flat('lumiere', '#f4d68a'), bevel=0)
rbox('fenetre_toit', (0.01, 1.36, 0.2), (W - 0.075, 0.9, 1.25), flat('toits', '#1e1e45'), bevel=0)
rbox('tringle', (0.04, 1.9, 0.04), (W - 0.12, 0.9, 2.3), toon('bois_f', '#5b3a26'), bevel=0.01)
for yy in (0.05, 1.75):
    rbox(f'rideau{yy}', (0.06, 0.28, 1.35), (W - 0.12, yy, 1.62), toon('rideau', '#d9707f', ombre=0.75), bevel=0.03)
# étagère murale fond
etag = toon('etagere', '#c9ab86')
rbox('etag_dos', (1.0, 0.04, 0.8), (0.9, W - 0.03, 1.7), etag, bevel=0)
for zz in (1.32, 1.7, 2.08):
    rbox(f'etag_p{zz}', (1.0, 0.25, 0.04), (0.9, W - 0.15, zz), etag, bevel=0)
for sx in (0.4, 1.4):
    rbox(f'etag_c{sx}', (0.04, 0.25, 0.8), (sx, W - 0.15, 1.7), etag, bevel=0)
rbox('livre1', (0.06, 0.18, 0.26), (0.75, W - 0.15, 1.85), toon('livre', '#6b4a8f'), bevel=0.005)
rbox('livre2', (0.05, 0.18, 0.22), (0.83, W - 0.15, 1.83), toon('livre2', '#c9a24a'), bevel=0.005)
# poster arc-en-ciel + étoiles
rbox('poster', (0.55, 0.02, 0.7), (-1.6, W - 0.02, 1.75), flat('papier', '#f6f3ea'), bevel=0)
for i, c in enumerate(('#e2534a', '#f0a03c', '#f2d94e', '#5fb85b', '#4f8fd6')):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.2 - i * 0.028, minor_radius=0.013, location=(-1.6, W - 0.04, 1.68), rotation=(math.radians(90), 0, 0))
    t = bpy.context.object; t.data.materials.append(flat(f'arc{i}', c)); t.scale = (1, 1, 1)
rbox('poster_herbe', (0.5, 0.01, 0.12), (-1.6, W - 0.045, 1.5), flat('herbe', '#7cbf6a'), bevel=0)
mst = flat('etoile', '#f2cf4a')
import random; random.seed(3)
for i in range(16):
    px, pz = random.uniform(-2.6, 2.6), random.uniform(2.05, 2.5)
    bpy.ops.mesh.primitive_circle_add(vertices=5, radius=0.045, fill_type='NGON', location=(px, W - 0.015, pz), rotation=(math.radians(90), 0, random.uniform(0, 1)))
    st = bpy.context.object; st.data.materials.append(mst); st['freestyle_off'] = 1
# lit (gauche) + table de nuit + lampe
bois = toon('bois', '#c9a27a')
rbox('lit_cadre', (1.2, 2.1, 0.35), (-2.35, 1.85, 0.2), bois, bevel=0.03)
rbox('lit_matelas', (1.15, 2.05, 0.22), (-2.35, 1.85, 0.48), toon('drap', '#e07c8c', ombre=0.78), bevel=0.06)
rbox('oreiller', (0.7, 0.4, 0.14), (-2.35, 2.62, 0.66), toon('oreiller', '#f4efe9'), bevel=0.06)
rbox('chevet', (0.45, 0.4, 0.55), (-1.45, 2.7, 0.28), bois, bevel=0.02)
rbox('lampe_pied', (0.05, 0.05, 0.3), (-1.45, 2.7, 0.7), toon('pied', '#7a5a40'), bevel=0.01)
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.17, radius2=0.1, depth=0.2, location=(-1.45, 2.7, 0.92))
lp = bpy.context.object; lp.data.materials.append(flat('abatjour', '#f3e2b5'))
# cartons + jouets
carton = toon('carton', '#c08a52', ombre=0.78)
rbox('carton1', (0.6, 0.5, 0.45), (1.6, 2.3, 0.23), carton, bevel=0.01)
rbox('carton2', (0.55, 0.45, 0.4), (1.62, 2.32, 0.66), carton, bevel=0.01)
rbox('carton3', (0.7, 0.55, 0.5), (2.2, 1.0, 0.25), carton, bevel=0.01)
for i, (c, lc) in enumerate((('#d9493f', (0.9, -0.6, 0.12)), ('#e8b83a', (0.92, -0.62, 0.36)), ('#3f63b5', (1.18, -0.55, 0.12)))):
    rbox(f'cube{i}', (0.24, 0.24, 0.24), lc, toon(f'jouet{i}', c), bevel=0.01, rot=(0, 0, 0.3 * i))
sphere('balle', 0.15, (-0.9, -0.9, 0.15), toon('balle', '#df4535', ombre=0.7))
rbox('tapis', (1.8, 1.3, 0.01), (-0.1, 0.6, 0.006), toon('tapis', '#7d6f9e', ombre=0.85, lisse=True), bevel=0)

# ---------- personnage original (collection 'persos')
sc = bpy.data.collections.new('sans_trait'); s.collection.children.link(sc)
pc = bpy.data.collections.new('persos'); sc.children.link(pc)
before = set(bpy.data.objects)
P = Perso('noe', loc=(0.1, 0.3, 0), taille=0.52, haut='#3f8f86', cheveux='#2f1e16', bas='#33417a')
for o in set(bpy.data.objects) - before:
    for c in o.users_collection: c.objects.unlink(o)
    pc.objects.link(o)
# décalcos sans freestyle : exclure via collection 'sans_trait'
for o in list(s.collection.objects):
    if o.get('freestyle_off'):
        s.collection.objects.unlink(o); sc.objects.link(o)

# ---------- lumière + caméra
lumieres((55, 0, 35), force=2.2)
point((-1.45, 2.7, 1.0), energy=60, color=(1, 0.85, 0.6))
point((0, 0, HW - 0.3), energy=250, color=(0.95, 0.93, 1.0), r=1.5)
cam, cible = camera((-1.9, -3.2, 2.3), (0.35, 0.9, 0.85), lens=20)
reglages(720, 1280, samples=12, line=1.1)
fs = s.view_layers[0].freestyle_settings
ls = fs.linesets[0]
ls.select_by_collection = True; ls.collection = sc; ls.collection_negation = 'EXCLUSIVE'
# 2e jeu de traits : rien pour persos (déjà coque) -> on exclut aussi persos en masquant freestyle par objet
for o in pc.objects:
    if o.type == 'MESH':
        pass

# ---------- animation (5 s, 30 i/s)
s.frame_start, s.frame_end = 1, 150
F = lambda t: int(1 + t * 30)
# perso : regarde au sol, soupire, relève la tête, parle, se tourne vers caméra
keys = [
    (0.0, dict(head=(18, 0, 0), look=(0, -1), brows=-0.8, arms=((8, 2, 6), (8, 2, -6)), elbows=(25, 25), lean=6)),
    (0.8, dict(head=(20, 0, 6), look=(0.2, -1), brows=-0.8, arms=((8, 2, 6), (8, 2, -6)), elbows=(28, 28), lean=7, breathe=1)),
    (1.6, dict(head=(12, 0, -4), look=(-0.2, -0.6), brows=-0.6, arms=((10, 2, 6), (8, 2, -6)), elbows=(28, 25), lean=5, breathe=0)),
    (2.4, dict(head=(0, 0, -10), look=(0.6, 0.1), brows=-0.3, arms=((30, 5, 6), (8, 2, -6)), elbows=(70, 20), lean=0, root_rot=-8)),
    (3.4, dict(head=(-4, 0, -14), look=(0.7, 0.2), brows=-0.5, arms=((35, 5, 6), (8, 2, -6)), elbows=(80, 20), lean=-1, root_rot=-14)),
    (4.2, dict(head=(-2, 0, -16), look=(0.8, 0.2), brows=-0.6, arms=((12, 4, 6), (8, 2, -6)), elbows=(30, 20), lean=0, root_rot=-18)),
    (5.0, dict(head=(0, 0, -16), look=(0.8, 0.2), brows=-0.6, arms=((10, 2, 6), (8, 2, -6)), elbows=(25, 20), lean=0, root_rot=-18)),
]
for t, kw in keys:
    P.pose(F(t), **kw)
# bouche (parole 2.3 s -> 4.4 s), clignements
import math as m
for f in range(1, 151):
    t = (f - 1) / 30
    mo = 0.0
    if 2.3 < t < 4.4:
        mo = max(0, 0.55 * abs(m.sin(t * 13)) + 0.25 * m.sin(t * 7.3)) * (1 if (t * 4) % 1.7 > 0.25 else 0.1)
    P.bouche(f, mo, triste=True)
    bl = 0
    for tb in (1.25, 3.9):
        d = abs(t - tb)
        if d < 0.1: bl = 1 - d / 0.1
    P.cligne(f, bl)
    # respiration continue
    br = 0.5 + 0.5 * m.sin(t * 2.4)
    P.chest.scale = (1 + 0.012 * br, 1 + 0.012 * br, 1 + 0.02 * br); P.chest.keyframe_insert('scale', frame=f)
# caméra : orbite lente + rapprochement (comme les originales)
for f, (loc, tgt) in ((1, ((-2.1, -3.0, 2.25), (0.35, 1.0, 0.45))), (150, ((-0.45, -1.45, 1.5), (0.12, 0.4, 0.95)))):
    cam.location = loc; cam.keyframe_insert('location', frame=f)
    cible.location = tgt; cible.keyframe_insert('location', frame=f)
for fc in (cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, 'fcurves') else []):
    for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'

if os.environ.get('CAMDBG'):
    cam.animation_data_clear(); cible.animation_data_clear()
    cam.location = (-0.3, -1.3, 1.45); cible.location = (0.1, 0.3, 1.15)
    for o in pc.objects: o.animation_data_clear()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'chambre.blend'))
if MODE == 'still':
    fr = int(sys.argv[3]) if len(sys.argv) > 3 else 140
    s.frame_set(fr); s.render.filepath = os.path.join(OUT, f'still_{fr:03d}.png')
    bpy.ops.render.render(write_still=True)
else:
    a, b = int(sys.argv[3]), int(sys.argv[4])
    s.frame_start, s.frame_end = a, b
    s.render.filepath = os.path.join(OUT, 'f_')
    bpy.ops.render.render(animation=True)
