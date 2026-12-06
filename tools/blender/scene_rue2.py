"""Scène test 2 v2 : rue de maisons en briques, nuit de pluie, papi sous un lampadaire, vieille voiture.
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


# ---- détails v2
# nuages sombres
for i, (cx_, cz_) in enumerate(((-4, 7.2), (-1, 7.8), (2.5, 7.0), (5, 7.6))):
    for j in range(3):
        sphere(f'nuage{i}{j}', 0.8 - 0.15 * j, (cx_ + j * 0.7, 9.0, cz_ + 0.1 * j), toon('nuage', '#34365f', ombre=0.85), scale=(1.4, 0.4, 0.7))
# gouttières, pots de cheminée, jardinières, rideaux dans les fenêtres allumées
x = -12.0; k = 0
while x < 12:
    rbox(f'gout{k}', (0.06, 0.06, 5.0), (x + 0.12, 3.95, 2.5), toon('gouttiere', '#2c2e3f'), bevel=0.01)
    for j in range(2):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.07, depth=0.25, location=(x + 3.0 * 0.8 - 0.1 + 0.2 * j, 5.3, 6.08))
        bpy.context.object.data.materials.append(toon('pot_chem', '#b26a4a'))
    rbox(f'jard{k}', (0.9, 0.18, 0.16), (x + 2.1, 3.86, 0.47), toon('jardiniere', '#5b3a26'), bevel=0.02)
    for j in range(4):
        sphere(f'fleur{k}{j}', 0.07, (x + 1.8 + j * 0.2, 3.86, 0.6), toon(f'fleur{j%3}', ['#e2534a', '#f2d94e', '#e07c8c'][j % 3]))
        sphere(f'feuille{k}{j}', 0.08, (x + 1.9 + j * 0.2, 3.84, 0.56), toon('feuille', '#4f8a4a'))
    x += 3.0; k += 1
for o in list(bpy.data.objects):
    if o.name.startswith('fv') and o.data.materials and o.data.materials[0].name.startswith('fenetre_allumee'):
        xs = [v.co.x for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
        lx, lz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2   # (l'origine est à 0 : position appliquée)
        class _D: pass
        dd = _D(); dd.x = max(xs) - min(xs); dd.z = max(zs) - min(zs)
        for sgn in (-1, 1):
            rbox(o.name + f'rid{sgn}', (dd.x * 0.22, 0.02, dd.z * 0.95), (lx + sgn * dd.x * 0.36, 3.93, lz), toon('rideau_f', '#c7785f'), bevel=0.01)
# flaques (reflets clairs sur la route et le trottoir)
for i, (px, py, sx) in enumerate(((-0.8, -0.6, 0.9), (1.6, 0.4, 0.6), (-3.5, 2.1, 0.7), (3.4, -1.6, 1.1))):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=sx, depth=0.005, location=(px, py, 0.01 if py < 1.2 else 0.145))
    o = bpy.context.object; o.scale = (1, 0.45, 1); o.data.materials.append(flat('flaque', '#585c86')); o['freestyle_off'] = 1
# 2e voiture garée au loin + panneau
car2 = toon('carrosserie2', '#3f6fa8', ombre=0.72)
rbox('v2_bas', (2.6, 1.25, 0.5), (4.6, 0.25, 0.58), car2, bevel=0.12)
rbox('v2_haut', (1.4, 1.15, 0.45), (4.5, 0.25, 1.02), car2, bevel=0.1)
rbox('v2_vitre', (1.3, 1.17, 0.32), (4.5, 0.25, 1.04), flat('vitre', '#2e3866'), bevel=0.06)
for wx in (-0.8, 0.85):
    for wy in (-0.58, 0.58):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.28, depth=0.2, location=(4.6 + wx, 0.25 + wy, 0.28), rotation=(math.radians(90), 0, 0))
        bpy.context.object.data.materials.append(toon('pneu', '#22232c'))
rbox('panneau_mat', (0.06, 0.06, 2.2), (-1.7, 1.55, 1.24), lamp_m, bevel=0.01)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.24, depth=0.04, location=(-1.7, 1.52, 2.35), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(toon('panneau', '#d33a3a'))
rbox('panneau_barre', (0.32, 0.02, 0.07), (-1.7, 1.49, 2.35), flat('blanc_p', '#f4f1ea'), bevel=0)
# lumière du lampadaire au sol (disque clair)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.3, depth=0.004, location=(1.2, 1.9, 0.146))
o = bpy.context.object; o.scale = (1, 0.7, 1); o.data.materials.append(flat('flaque_lum', '#7a7a92')); o['freestyle_off'] = 1
# papi original : lunettes, cheveux blancs, gilet moutarde, pantalon gris
pc = bpy.data.collections.new('persos'); sc.children.link(pc)
before = set(bpy.data.objects)
P = Perso('papi', loc=(0.45, 2.3, 0.14), taille=0.62, haut='#a77d3a', cheveux='#eeeeee', bas='#6d6f7d',
          chaussures='#4a3326', semelle='#2a1f19', cheveux_style='papi', lunettes=True, peau='#e7b48a', cordons='#a77d3a',
          moustache='#eeeeee', sourcils='#d9d6d0')
souder(P)
for o in set(bpy.data.objects) - before:
    for c in o.users_collection: c.objects.unlink(o)
    pc.objects.link(o)
for o in list(s.collection.objects):
    if o.get('freestyle_off'): s.collection.objects.unlink(o); sc.objects.link(o)

lumieres((55, 0, -60), force=1.4)
point((1.2, 1.6, 3.4), energy=380, color=(1, 0.85, 0.6), r=0.4)
point((-4, 2, 3), energy=120, color=(0.6, 0.65, 1.0), r=2)
cam, cible = camera((-1.6, -2.4, 0.9), (0.4, 2.6, 1.45), lens=22)
reglages(720, 1280, samples=10, line=1.1)
cam.data.dof.use_dof = True; cam.data.dof.focus_object = P.head; cam.data.dof.aperture_fstop = 1.4
ls = s.view_layers[0].freestyle_settings.linesets[0]
ls.select_by_collection = True; ls.collection = sc; ls.collection_negation = 'EXCLUSIVE'

# animation 3 s : papi qui pleure sous la pluie, essuie ses lunettes du revers de la main, lève les yeux
s.frame_start, s.frame_end = 1, 90
F = lambda t: int(1 + t * 30)
for t, kw in [(0.0, dict(head=(14, 0, 8), arms=((4, 2, 6), (4, 2, -6)), elbows=(15, 15), root_rot=-14, lean=8)),
              (0.9, dict(head=(16, 0, 4), arms=((4, 2, 6), (6, 2, -6)), elbows=(15, 25), root_rot=-14, lean=9)),
              (1.25, dict(head=(9, 0, 6), arms=((75, -20, 25), (6, 2, -6)), elbows=(126, 25), root_rot=-14, lean=8)),
              (1.5, dict(head=(8, -3, 7), arms=((76, -20, 25), (6, 2, -6)), elbows=(136, 25), root_rot=-14, lean=8)),
              (1.75, dict(head=(9, 0, 6), arms=((75, -20, 25), (6, 2, -6)), elbows=(127, 25), root_rot=-14, lean=8)),
              (1.95, dict(head=(8, -3, 7), arms=((76, -20, 25), (6, 2, -6)), elbows=(134, 25), root_rot=-14, lean=7)),
              (2.25, dict(head=(0, 0, -6), arms=((4, 2, 6), (8, 2, -6)), elbows=(15, 25), root_rot=-18, lean=2)),
              (3.0, dict(head=(-8, 0, -10), arms=((4, 2, 6), (6, 2, -6)), elbows=(15, 20), root_rot=-20, lean=0))]:
    P.pose(F(t), **kw)
for f in range(1, 91):
    t = (f - 1) / 30
    if t < 0.5: a_, b_, k_, la = 'triste', None, 0, None
    elif t < 2.2: a_, b_, k_, la = 'triste', 'pleure', min(1, (t - 0.5) / 0.3), (t - 0.5) / 0.8
    else: a_, b_, k_, la = 'pleure', 'triste', min(1, (t - 2.2) / 0.4), (t - 0.5) / 0.8
    look = (0.5, 0.3) if t > 2.3 else None
    bl = max(0, 1 - abs(t - 0.35) / 0.09) if abs(t - 0.35) < 0.09 else 0
    P.expr(f, a_, b_, k_, blink=bl, larme=la, look=look)
    br = 0.5 + 0.5 * math.sin(t * 2.2)
    sob = max(0.0, math.sin(t * 9)) ** 2 if 0.7 < t < 2.2 else 0.0
    P.respire(f, br, sob)
    # micro-mouvements de tête (vivant)
    P.neck.rotation_euler = (math.radians(1.6 * math.sin(t * 1.7) + 0.8 * math.sin(t * 4.3)), math.radians(1.4 * math.sin(t * 1.3 + 1)), math.radians(2.0 * math.sin(t * 0.9 + 2)))
    P.neck.keyframe_insert('rotation_euler', frame=f)
for f, (loc, tgt) in ((1, ((-1.4, -1.6, 0.95), (0.35, 2.4, 1.5))), (90, ((-0.4, 0.25, 1.4), (0.45, 2.3, 1.62)))):
    cam.location = loc; cam.keyframe_insert('location', frame=f)
    cible.location = tgt; cible.keyframe_insert('location', frame=f)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'rue2.blend'))
if MODE == 'still':
    for fr in [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '1').split(',')]:
        s.frame_set(fr); s.render.filepath = os.path.join(OUT, f'still_{fr:03d}.png'); bpy.ops.render.render(write_still=True)
else:
    s.frame_start, s.frame_end = int(sys.argv[3]), int(sys.argv[4])
    s.render.filepath = os.path.join(OUT, 'f_'); bpy.ops.render.render(animation=True)
