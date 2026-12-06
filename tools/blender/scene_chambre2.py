"""Scène test v2 : chambre d'enfant de nuit (comme « wallet p1 »), perso original, caméra en orbite.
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
mr = toon('rideau', '#d9707f', ombre=0.72)
for yy in (0.0, 1.8):
    for j in range(4):   # plis du rideau
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.055, depth=1.4, location=(W - 0.13 - 0.02 * (j % 2), yy - 0.15 + j * 0.09, 1.6))
        c = bpy.context.object; c.data.materials.append(mr)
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


# ---- détails v2
# vue de nuit derrière la fenêtre : maisons + fenêtres allumées
for i, (yy, hh) in enumerate(((0.4, 0.35), (0.75, 0.5), (1.15, 0.3), (1.45, 0.42))):
    rbox(f'silh{i}', (0.005, 0.32, hh), (W - 0.07, yy, 1.17 + hh / 2), flat('silh', '#191a3d'), bevel=0)
    rbox(f'silhf{i}', (0.004, 0.06, 0.07), (W - 0.075, yy + 0.05, 1.2 + hh * 0.6), flat('lumiere', '#f4d68a'), bevel=0)
# guirlande de fanions sur le mur du fond
cols = ['#e2534a', '#f0a03c', '#f2d94e', '#5fb85b', '#4f8fd6', '#a066c9']
for i in range(14):
    x0 = -2.7 + i * 0.4; z0 = 2.42 - 0.12 * math.sin(math.pi * i / 13)
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.11, radius2=0, depth=0.01, location=(x0, W - 0.04, z0 - 0.08), rotation=(math.radians(90), math.radians(180), math.radians(0)))
    t = bpy.context.object; t.scale = (1, 1.5, 1); t.data.materials.append(toon(f'fanion{i%6}', cols[i % 6]))
curve_line('ficelle', [(-2.8, W - 0.035, 2.43), (0, W - 0.035, 2.3), (2.8, W - 0.035, 2.43)], 0.006, flat('ficelleM', '#f1ede4'))
# cadre photo + horloge
rbox('cadre_photo', (0.42, 0.03, 0.34), (-0.3, W - 0.02, 1.85), toon('cadre_bois', '#8b5a3c'), bevel=0.01)
rbox('photo', (0.34, 0.01, 0.26), (-0.3, W - 0.04, 1.85), flat('photo_ciel', '#9fd1ea'), bevel=0)
rbox('photo_sol', (0.34, 0.012, 0.09), (-0.3, W - 0.045, 1.76), flat('photo_herbe', '#86c06f'), bevel=0)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.17, depth=0.05, location=(1.9, W - 0.03, 2.0), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(toon('horloge', '#f4efe2'))
curve_line('aiguille1', [(1.9, W - 0.06, 2.0), (1.9, W - 0.06, 2.12)], 0.008, flat('aig', '#222222'))
curve_line('aiguille2', [(1.9, W - 0.06, 2.0), (1.98, W - 0.06, 1.97)], 0.008, flat('aig', '#222222'))
# plus de livres
for i, c in enumerate(('#d9493f', '#3f63b5', '#e8b83a', '#4fa36a', '#a066c9')):
    rbox(f'livreB{i}', (0.055, 0.17, 0.2 + 0.03 * (i % 2)), (0.5 + i * 0.065, W - 0.15, 1.45 + 0.015 * (i % 2)), toon(f'livreB{i}', c), bevel=0.004)
rbox('boite_etag', (0.25, 0.18, 0.15), (1.2, W - 0.15, 2.18), toon('boite', '#e07c8c'), bevel=0.01)
# tapis rond rose à pois
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.0, depth=0.02, location=(-0.1, 0.5, 0.01))
bpy.context.object.data.materials.append(toon('tapis_rose', '#e6a1b4', ombre=0.85, lisse=True)); bpy.context.object.scale = (1.15, 0.95, 1)
for i in range(9):
    ang = i * 2 * math.pi / 9
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.09, depth=0.022, location=(-0.1 + 0.68 * math.cos(ang), 0.5 + 0.55 * math.sin(ang), 0.012))
    bpy.context.object.data.materials.append(flat('pois', '#f6dbe3')); bpy.context.object['freestyle_off'] = 1
# suspension au plafond
# suspension décalée vers le fond à gauche : décor du plan large, hors du gros plan
LX, LY = -0.85, 1.7
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.26, radius2=0.07, depth=0.19, location=(LX, LY, HW - 0.36))
bpy.context.object.data.materials.append(toon('suspension', '#e8c26a', ombre=0.7))
rbox('fil', (0.01, 0.01, 0.28), (LX, LY, HW - 0.13), flat('filM', '#333333'), bevel=0)
sphere('ampoule_p', 0.06, (LX, LY, HW - 0.46), flat('ampouleM', '#fff4cf'))
# bureau sous la fenêtre + lampe + ordinateur
rbox('bureau', (0.6, 1.2, 0.06), (2.6, -0.9, 0.75), bois, bevel=0.01)
for (dx, dy) in ((-0.25, -0.55), (0.25, -0.55), (-0.25, 0.55), (0.25, 0.55)):
    rbox(f'pied{dx}{dy}', (0.05, 0.05, 0.72), (2.6 + dx, -0.9 + dy, 0.36), bois, bevel=0.005)
rbox('pc_ecran', (0.04, 0.5, 0.32), (2.75, -1.0, 0.98), toon('pc', '#2d2f3d'), bevel=0.01)
rbox('pc_lum', (0.01, 0.44, 0.26), (2.725, -1.0, 0.98), flat('ecran', '#8fc8ee'), bevel=0)
rbox('pc_clavier', (0.25, 0.5, 0.02), (2.5, -1.0, 0.79), toon('pc', '#2d2f3d'), bevel=0.005)
rbox('chaise', (0.45, 0.45, 0.06), (2.05, -0.9, 0.45), toon('chaise', '#4f8fd6'), bevel=0.02)
rbox('chaise_dos', (0.06, 0.45, 0.5), (1.82, -0.9, 0.72), toon('chaise', '#4f8fd6'), bevel=0.02)
# nounours sur le lit
mb = toon('nounours', '#b5835a')
sphere('ours_corps', 0.14, (-2.2, 2.35, 0.75), mb, scale=(1, 0.9, 1.1))
sphere('ours_tete', 0.1, (-2.2, 2.33, 0.95), mb)
for sx in (-1, 1): sphere(f'ours_or{sx}', 0.04, (-2.2 + 0.075 * sx, 2.35, 1.03), mb)
# couverture à rayures
for i in range(4):
    rbox(f'raye{i}', (1.16, 0.12, 0.225), (-2.35, 1.2 + i * 0.35, 0.485), toon('raye', '#f2b7c2'), bevel=0.05)
# ---------- personnage original (collection 'persos')
sc = bpy.data.collections.new('sans_trait'); s.collection.children.link(sc)
pc = bpy.data.collections.new('persos'); sc.children.link(pc)
before = set(bpy.data.objects)
P = Perso('noe', loc=(0.1, 0.3, 0), taille=0.62, haut='#3f8f86', bas='#33417a')
souder(P)
for o in set(bpy.data.objects) - before:
    for c in o.users_collection: c.objects.unlink(o)
    pc.objects.link(o)
# décalcos sans freestyle : exclure via collection 'sans_trait'
for o in list(s.collection.objects):
    if o.get('freestyle_off'):
        s.collection.objects.unlink(o); sc.objects.link(o)

# ---------- lumière + caméra
lumieres((50, 0, -48), force=2.0)
point((-1.45, 2.7, 1.0), energy=60, color=(1, 0.85, 0.6))
point((0, 0, HW - 0.3), energy=250, color=(0.95, 0.93, 1.0), r=1.5)
cam, cible = camera((-1.9, -3.2, 2.3), (0.35, 0.9, 0.85), lens=20)
reglages(720, 1280, samples=10, line=1.1)
cam.data.dof.use_dof = True; cam.data.dof.focus_object = P.head; cam.data.dof.aperture_fstop = 1.4
fs = s.view_layers[0].freestyle_settings
ls = fs.linesets[0]
ls.select_by_collection = True; ls.collection = sc; ls.collection_negation = 'EXCLUSIVE'
# 2e jeu de traits : rien pour persos (déjà coque) -> on exclut aussi persos en masquant freestyle par objet
for o in pc.objects:
    if o.type == 'MESH':
        pass

# ---------- animation v2 (6 s) : plan large puis gros plan
s.frame_start, s.frame_end = 1, 180
F = lambda t: int(1 + t * 30)
body = [
    (0.0, dict(head=(16, 0, 4), arms=((8, 2, 6), (8, 2, -6)), elbows=(25, 25), lean=8)),
    (1.3, dict(head=(18, 0, 0), arms=((8, 2, 6), (10, 2, -6)), elbows=(25, 30), lean=9, breathe=1)),
    # il s'essuie la joue avec le poing (bras côté caméra), petits allers-retours
    (1.75, dict(head=(9, 0, 6), arms=((75, -20, 25), (10, 2, -6)), elbows=(126, 30), lean=7)),
    (2.0, dict(head=(8, -3, 7), arms=((76, -20, 25), (10, 2, -6)), elbows=(136, 30), lean=7)),
    (2.25, dict(head=(9, 0, 6), arms=((75, -20, 25), (10, 2, -6)), elbows=(127, 30), lean=7)),
    (2.5, dict(head=(8, -3, 7), arms=((76, -20, 25), (10, 2, -6)), elbows=(135, 30), lean=7)),
    (2.8, dict(head=(10, 0, 0), arms=((10, 2, 6), (12, 2, -6)), elbows=(28, 30), lean=6)),
    (3.0, dict(head=(-6, 0, -18), arms=((14, 6, 6), (14, 6, -6)), elbows=(35, 35), lean=-3, root_rot=-6)),
    (3.4, dict(head=(-8, 0, -22), arms=((16, 8, 6), (16, 8, -6)), elbows=(38, 38), lean=-4, root_rot=-10)),
    (4.6, dict(head=(-2, 0, -8), arms=((10, 4, 6), (10, 4, -6)), elbows=(30, 30), lean=0, root_rot=-14)),
    (6.0, dict(head=(6, 0, -4), arms=((8, 2, 6), (8, 2, -6)), elbows=(25, 25), lean=4, root_rot=-16)),
]
for t, kw in body: P.pose(F(t), **kw)
def visage(t):
    """(a, b, k, parole, larme)"""
    if t < 1.2: return 'triste', None, 0, 0, None
    if t < 2.9: return 'triste', 'pleure', min(1, (t - 1.2) / 0.3), 0, (t - 1.2) / 0.85
    if t < 3.15: return 'pleure', 'choc', (t - 2.9) / 0.25, 0, None
    if t < 3.9: return 'choc', None, 0, 0, None
    if t < 4.3: return 'choc', 'inquiet', (t - 3.9) / 0.4, 0, None
    if t < 5.2:
        return 'inquiet', None, 0, max(0, 0.6 * abs(math.sin(t * 13)) + 0.2 * math.sin(t * 7.1)), None
    return 'inquiet', 'pleure', min(1, (t - 5.2) / 0.3), 0, (t - 5.2) / 0.8
for f in range(1, 181):
    t = (f - 1) / 30
    a_, b_, k_, mo, la = visage(t)
    bl = 0
    for tb in (0.8, 4.7):
        if abs(t - tb) < 0.09: bl = 1 - abs(t - tb) / 0.09
    look = (0.9, 0.15) if 3.0 < t < 4.0 else ((0.7, 0.0) if t >= 4.0 else None)
    fin = (1 - (t - 2.9) / 0.35) if 2.9 <= t < 3.25 else None     # larmes qui sèchent après les pleurs
    P.expr(f, a_, b_, k_, mo=mo, blink=bl, larme=la, look=look, humide=fin, trace=fin)
    br = 0.5 + 0.5 * math.sin(t * 2.4)                                   # respiration
    sob = max(0.0, math.sin(t * 9)) ** 2 if (1.3 < t < 2.9 or t > 5.3) else 0.0   # sanglots (secousses)
    P.respire(f, br, sob)
    # micro-mouvements de tête (vivant)
    P.neck.rotation_euler = (math.radians(1.6 * math.sin(t * 1.7) + 0.8 * math.sin(t * 4.3)), math.radians(1.4 * math.sin(t * 1.3 + 1)), math.radians(2.0 * math.sin(t * 0.9 + 2)))
    P.neck.keyframe_insert('rotation_euler', frame=f)
# caméra : plan large en orbite (0-3.4 s) puis COUPE sur gros plan du visage (3.4-6 s)
CUT = F(3.4)
for f, loc, tgt in ((1, (-1.25, -1.95, 1.95), (0.25, 0.6, 0.95)), (CUT - 1, (-0.7, -1.3, 1.7), (0.15, 0.45, 1.2)),
                    (CUT, (-0.9, -1.45, 1.78), (0.1, 0.3, 1.55)), (180, (-0.74, -1.12, 1.75), (0.1, 0.3, 1.56))):
    cam.location = loc; cam.keyframe_insert('location', frame=f)
    cible.location = tgt; cible.keyframe_insert('location', frame=f)
def _fcurves(ob):
    ad = ob.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, 'fcurves'): return act.fcurves
    out = []
    for lay in act.layers:
        for st in lay.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
cam.data.lens = 20; cam.data.keyframe_insert('lens', frame=CUT - 1)
cam.data.lens = 30; cam.data.keyframe_insert('lens', frame=CUT)
for ob in (cam, cible, cam.data):
    for fc in _fcurves(ob):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if int(kp.co[0]) == CUT - 1 else 'BEZIER'
if os.environ.get('CAMDBG'):
    cam.animation_data_clear(); cible.animation_data_clear()
    cam.location = (-0.3, -1.3, 1.45); cible.location = (0.1, 0.3, 1.15)
    for o in pc.objects: o.animation_data_clear()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'chambre2.blend'))
if MODE == 'still':
    for fr in [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '140').split(',')]:
        s.frame_set(fr); s.render.filepath = os.path.join(OUT, f'still_{fr:03d}.png')
        bpy.ops.render.render(write_still=True)
else:
    a, b = int(sys.argv[3]), int(sys.argv[4])
    s.frame_start, s.frame_end = a, b
    s.render.filepath = os.path.join(OUT, 'f_')
    bpy.ops.render.render(animation=True)
