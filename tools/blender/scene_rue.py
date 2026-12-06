"""Scène test 2 : rue de maisons en briques, nuit de pluie, papi sous un lampadaire, vieille voiture.
python3 scene_rue.py OUT_DIR [still N | anim A B]"""
import sys, math, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from toon3d import *

OUT = sys.argv[1]; MODE = sys.argv[2] if len(sys.argv) > 2 else 'still'
s = reset(); os.makedirs(OUT, exist_ok=True)
s.world.node_tree.nodes['Background'].inputs[0].default_value = hexc('#23244f')
s.world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
random.seed(7)
sc = bpy.data.collections.new('sans_trait'); s.collection.children.link(sc)

# sol : route, trottoir, bordure
rbox('route', (40, 8, 0.1), (0, -2.5, -0.05), toon('route', '#33365a', lisse=True), bevel=0)
rbox('trottoir', (40, 2.8, 0.14), (0, 2.6, 0.07), toon('trottoir', '#5c5f80', lisse=True), bevel=0)
rbox('bordure', (40, 0.18, 0.16), (0, 1.2, 0.08), toon('bordure', '#8a8ca6'), bevel=0.01)
dalle = flat('joint_dalle', '#5a5d78')
for i in range(-20, 21):
    rbox(f'dj{i}', (0.012, 2.8, 0.004), (i * 0.9, 2.6, 0.142), dalle, bevel=0)
rbox('dj_long', (40, 0.012, 0.004), (0, 2.6, 0.142), dalle, bevel=0)
for i in range(-10, 11):
    rbox(f'marq{i}', (1.2, 0.1, 0.004), (i * 2.6, -2.2, 0.002), flat('marquage', '#c9c9d6'), bevel=0)
# maisons mitoyennes
briques = ['#634556', '#584260', '#6a4a52', '#523f5c']
portes = ['#b8323b', '#2f7f86', '#3b5a8f', '#2f6b45']
lit = flat('fenetre_allumee', '#f2cf7a'); dark = flat('fenetre_noire', '#2a2f5e')
cadre = toon('cadre_f', '#e9e4da')
joint = flat('joint_brique', '#45324a')
x = -12.0; k = 0
while x < 12:
    w = 3.0
    col = briques[k % 4]
    rbox(f'maison{k}', (w, 2.0, 5.2), (x + w / 2, 5.0, 2.6), toon(f'brique{k}', col, ombre=0.8, lisse=True), bevel=0)
    rbox(f'toit{k}', (w + 0.05, 2.2, 0.25), (x + w / 2, 5.0, 5.3), toon('toit', '#3a3550'), bevel=0.02)
    rbox(f'chem{k}', (0.4, 0.4, 0.7), (x + w * 0.8, 5.3, 5.6), toon(f'brique{k}', col, ombre=0.8, lisse=True), bevel=0)
    for zz in [0.4 + 0.33 * j for j in range(15)]:
        rbox(f'jb{k}_{zz:.2f}', (w, 0.01, 0.012), (x + w / 2, 3.995, zz), joint, bevel=0)
    rbox(f'sep{k}', (0.06, 0.05, 5.2), (x, 3.98, 2.6), toon('pilastre', '#4d3a45'), bevel=0)
    # porte + marche
    rbox(f'porte{k}', (0.85, 0.08, 1.75), (x + 0.75, 3.98, 1.02), toon(f'porte{k}', portes[k % 4], ombre=0.75), bevel=0.01)
    rbox(f'porteC{k}', (1.0, 0.06, 1.9), (x + 0.75, 3.99, 1.03), cadre, bevel=0)
    rbox(f'marche{k}', (1.1, 0.3, 0.14), (x + 0.75, 3.85, 0.21), toon('marche', '#9a9cb2'), bevel=0.01)
    rbox(f'poignee{k}', (0.05, 0.05, 0.05), (x + 1.0, 3.93, 1.0), toon('laiton', '#d8b34a'), bevel=0.01)
    rbox(f'numero{k}', (0.12, 0.02, 0.12), (x + 0.75, 3.93, 1.75), flat('plaque', '#f1ede4'), bevel=0)
    # fenêtres
    for (fx, fz, fw, fh) in ((x + 2.1, 1.2, 1.1, 1.2), (x + 0.8, 3.5, 1.0, 1.1), (x + 2.1, 3.5, 1.0, 1.1)):
        on = random.random() < 0.35
        rbox(f'fc{k}_{fx:.1f}{fz}', (fw + 0.14, 0.06, fh + 0.14), (fx, 3.99, fz), cadre, bevel=0)
        rbox(f'fv{k}_{fx:.1f}{fz}', (fw, 0.04, fh), (fx, 3.96, fz), lit if on else dark, bevel=0)
        rbox(f'fm{k}_{fx:.1f}{fz}', (0.05, 0.03, fh), (fx, 3.94, fz), cadre, bevel=0)
        rbox(f'fh{k}_{fx:.1f}{fz}', (fw, 0.03, 0.05), (fx, 3.94, fz + 0.1), cadre, bevel=0)
        rbox(f'fa{k}_{fx:.1f}{fz}', (fw + 0.3, 0.12, 0.07), (fx, 3.93, fz - fh / 2 - 0.1), cadre, bevel=0)
    x += w; k += 1
# poubelle
rbox('poubelle', (0.5, 0.5, 0.85), (-0.9, 3.5, 0.57), toon('poub', '#2f4a3a'), bevel=0.04)
# lampadaire
lamp_m = toon('lampadaire', '#3f4258')
rbox('lamp_mat', (0.1, 0.1, 3.6), (1.6, 1.6, 1.94), lamp_m, bevel=0.02)
rbox('lamp_bras', (0.5, 0.08, 0.08), (1.4, 1.6, 3.72), lamp_m, bevel=0.02)
rbox('lamp_tete', (0.36, 0.26, 0.12), (1.2, 1.6, 3.68), lamp_m, bevel=0.03)
rbox('lamp_ampoule', (0.26, 0.18, 0.04), (1.2, 1.6, 3.61), flat('ampoule', '#fff1c4'), bevel=0.01)
# vieille voiture rouge (sans contour coque : traits Freestyle)
car_m = toon('carrosserie', '#b83a3a', ombre=0.72)
cx, cy = -2.6, 0.2
rbox('voit_bas', (2.9, 1.35, 0.55), (cx, cy, 0.62), car_m, bevel=0.12)
rbox('voit_haut', (1.6, 1.25, 0.5), (cx + 0.15, cy, 1.1), car_m, bevel=0.1)
rbox('voit_vitre', (1.5, 1.27, 0.36), (cx + 0.15, cy, 1.12), flat('vitre', '#2e3866'), bevel=0.06)
rbox('voit_parechoc', (3.0, 1.38, 0.1), (cx, cy, 0.42), toon('chrome', '#b9bccb'), bevel=0.04)
for wx in (-0.9, 0.95):
    for wy in (-0.62, 0.62):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.3, depth=0.22, location=(cx + wx, cy + wy, 0.3), rotation=(math.radians(90), 0, 0))
        wh = bpy.context.object; wh.data.materials.append(toon('pneu', '#22232c')); outline(wh, 0.015)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.15, depth=0.24, location=(cx + wx, cy + wy, 0.3), rotation=(math.radians(90), 0, 0))
        bpy.context.object.data.materials.append(toon('jante', '#c7c9d4'))
rbox('phare', (0.05, 0.25, 0.14), (cx + 1.46, cy - 0.42, 0.7), flat('phare', '#f6e9b8'), bevel=0.01)
rbox('phare2', (0.05, 0.25, 0.14), (cx + 1.46, cy + 0.42, 0.7), flat('phare', '#f6e9b8'), bevel=0.01)

# papi original : lunettes, cheveux blancs, gilet moutarde, pantalon gris
pc = bpy.data.collections.new('persos'); sc.children.link(pc)
before = set(bpy.data.objects)
P = Perso('papi', loc=(0.45, 2.3, 0.14), taille=0.52, haut='#a77d3a', cheveux='#eeeeee', bas='#6d6f7d',
          chaussures='#4a3326', semelle='#2a1f19', cheveux_style='papi', lunettes=True, peau='#e7b48a', cordons='#a77d3a')
for o in set(bpy.data.objects) - before:
    for c in o.users_collection: c.objects.unlink(o)
    pc.objects.link(o)
for o in list(s.collection.objects):
    if o.get('freestyle_off'): s.collection.objects.unlink(o); sc.objects.link(o)

lumieres((60, 0, -40), force=0.8)
point((1.2, 1.6, 3.4), energy=380, color=(1, 0.85, 0.6), r=0.4)
point((-4, 2, 3), energy=120, color=(0.6, 0.65, 1.0), r=2)
cam, cible = camera((-1.6, -2.4, 0.9), (0.4, 2.6, 1.45), lens=22)
reglages(720, 1280, samples=12, line=1.1)
ls = s.view_layers[0].freestyle_settings.linesets[0]
ls.select_by_collection = True; ls.collection = sc; ls.collection_negation = 'EXCLUSIVE'

# animation 3 s
s.frame_start, s.frame_end = 1, 90
F = lambda t: int(1 + t * 30)
for t, kw in [(0.0, dict(head=(8, 0, 10), look=(-0.5, -0.4), brows=-0.7, arms=((4, 2, 6), (4, 2, -6)), elbows=(15, 15), root_rot=25)),
              (1.2, dict(head=(10, 0, 4), look=(-0.2, -0.6), brows=-0.8, arms=((4, 2, 6), (4, 2, -6)), elbows=(15, 15), root_rot=25)),
              (2.2, dict(head=(-2, 0, -12), look=(0.3, 0.2), brows=-0.5, arms=((4, 2, 6), (25, 3, -6)), elbows=(15, 60), root_rot=18)),
              (3.0, dict(head=(-3, 0, -14), look=(0.4, 0.2), brows=-0.5, arms=((4, 2, 6), (28, 3, -6)), elbows=(15, 65), root_rot=16))]:
    P.pose(F(t), **kw)
import math as m
for f in range(1, 91):
    t = (f - 1) / 30
    mo = max(0, 0.5 * abs(m.sin(t * 12)) + 0.2 * m.sin(t * 6.1)) if 1.9 < t < 2.9 else 0
    P.bouche(f, mo, triste=True)
    bl = max([0] + [1 - abs(t - tb) / 0.1 for tb in (0.9,) if abs(t - tb) < 0.1])
    P.cligne(f, bl)
    br = 0.5 + 0.5 * m.sin(t * 2.2)
    P.chest.scale = (1 + 0.012 * br, 1 + 0.012 * br, 1 + 0.02 * br); P.chest.keyframe_insert('scale', frame=f)
for f, (loc, tgt) in ((1, ((-1.9, -2.6, 0.75), (0.3, 2.6, 1.5))), (90, ((-0.6, -0.7, 1.05), (0.45, 2.4, 1.3)))):
    cam.location = loc; cam.keyframe_insert('location', frame=f)
    cible.location = tgt; cible.keyframe_insert('location', frame=f)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'rue.blend'))
if MODE == 'still':
    fr = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    s.frame_set(fr); s.render.filepath = os.path.join(OUT, f'still_{fr:03d}.png'); bpy.ops.render.render(write_still=True)
else:
    s.frame_start, s.frame_end = int(sys.argv[3]), int(sys.argv[4])
    s.render.filepath = os.path.join(OUT, 'f_'); bpy.ops.render.render(animation=True)
