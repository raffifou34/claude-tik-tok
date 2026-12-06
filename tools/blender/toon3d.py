"""toon3d — rendu 3D « cartoon à contours » façon vidéos originales (Blender bpy, Eevee).

Briques :
  reset(), toon(nom, couleur, ombre=0.78, doux=0.08)  -> matériau aplat + 1 ombre douce
  outline(obj, epaisseur)                              -> contour noir (coque inversée)
  rbox / sphere / tube                                  -> primitives arrondies
  Perso(...)                                            -> pantin 3D articulé (tête, yeux décalcomanie,
                                                           bouche, bras, jambes) avec poses par image
  camera(...), lumieres(), rendu(...)                   -> réglages Eevee + Freestyle fin pour le décor
"""
import bpy, math, bmesh
from mathutils import Vector, Euler

def hexc(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    # sRGB -> linéaire
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'BLENDER_EEVEE'
    s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'None'
    s.render.film_transparent = False
    w = bpy.data.worlds.new('W'); s.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.35, 0.35, 0.4, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    # le fond se voit à la caméra mais n'éclaire pas (ombres toon nettes, sans bruit)
    nt = w.node_tree; lp = nt.nodes.new('ShaderNodeLightPath')
    mx = nt.nodes.new('ShaderNodeMixShader'); out = nt.nodes['World Output']
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    nt.links.new(nt.nodes['Background'].outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    try: s.eevee.use_raytracing = False
    except Exception: pass
    return s

_MATS = {}
def toon(nom, couleur, ombre=0.72, doux=0.12, lisse=False, emi=0.0):
    """Aplat de couleur + une ombre douce (ShaderToRGB -> rampe). lisse=True : dégradé plus doux (murs)."""
    key = (nom, couleur, ombre, doux, lisse)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new(nom); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links
    for x in list(n): n.remove(x)
    out = n.new('ShaderNodeOutputMaterial')
    dif = n.new('ShaderNodeBsdfDiffuse'); dif.inputs[0].default_value = (1, 1, 1, 1)
    s2r = n.new('ShaderNodeShaderToRGB')
    bw = n.new('ShaderNodeRGBToBW')
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 2.4
    ramp = n.new('ShaderNodeValToRGB')
    r = ramp.color_ramp
    froid = lambda k: (k * 0.93, k * 0.92, min(1.0, k * 1.06), 1)   # ombres teintées bleu-violet
    if not lisse:
        r.interpolation = 'EASE'
        r.elements[0].position = 0.17; r.elements[0].color = froid(ombre)
        r.elements[1].position = 0.17 + doux * 0.6; r.elements[1].color = (1, 1, 1, 1)
        e = r.elements.new(0.62); e.color = (1, 1, 1, 1)
        e = r.elements.new(0.80); e.color = (1.07, 1.05, 1.0, 1)  # reflet chaud côté lumière
    else:
        r.interpolation = 'LINEAR'
        r.elements[0].position = 0.0; r.elements[0].color = froid(ombre)
        r.elements[1].position = 0.45; r.elements[1].color = (1, 1, 1, 1)
        e = r.elements.new(0.9); e.color = (1.04, 1.03, 1.0, 1)
    mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs[0].default_value = 1.0
    mul.inputs[6].default_value = hexc(couleur)
    em = n.new('ShaderNodeEmission'); em.inputs[1].default_value = 1.0
    l.new(dif.outputs[0], s2r.inputs[0]); l.new(s2r.outputs[0], bw.inputs[0])
    l.new(bw.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], ramp.inputs[0])
    l.new(ramp.outputs[0], mul.inputs[7]); l.new(mul.outputs[2], em.inputs[0])
    l.new(em.outputs[0], out.inputs[0])
    _MATS[key] = m
    return m

def flat(nom, couleur):
    """Aplat pur, sans ombre (yeux, reflets, textes)."""
    key = ('flat', nom, couleur)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new(nom); m.use_nodes = True
    n = m.node_tree.nodes; n.remove(n['Principled BSDF'])
    em = n.new('ShaderNodeEmission'); em.inputs[0].default_value = hexc(couleur)
    m.node_tree.links.new(em.outputs[0], n['Material Output'].inputs[0])
    _MATS[key] = m
    return m

def _hull_mat(couleur='#1b1416'):
    key = ('hull', couleur)
    if key in _MATS: return _MATS[key]
    m = flat('contour', couleur).copy(); m.name = 'contour_hull'
    m.use_backface_culling = True
    _MATS[key] = m
    return m

def outline(obj, ep=0.02, couleur='#1b1416'):
    """Contour noir épais par coque inversée (comme le trait des personnages des originales)."""
    if obj.type != 'MESH': return
    obj.data.materials.append(_hull_mat(couleur))
    idx = len(obj.data.materials) - 1
    mod = obj.modifiers.new('contour', 'SOLIDIFY')
    mod.thickness = ep; mod.offset = 1.0; mod.use_flip_normals = True
    mod.use_rim = False; mod.material_offset = idx
    mod.use_quality_normals = True
    obj['freestyle_off'] = 1

def _finish(o, mat, smooth=True, sub=0):
    o.data.materials.append(mat)
    if sub:
        m = o.modifiers.new('sub', 'SUBSURF'); m.levels = sub; m.render_levels = sub
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o

def rbox(nom, size, loc, mat, bevel=0.1, seg=4, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = nom; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = seg
        b.limit_method = 'NONE'
    _finish(o, mat, smooth=bevel > 0)
    if bevel > 0:
        o.data.shade_smooth() if hasattr(o.data, 'shade_smooth') else None
    if parent: setp(o, parent)
    return o

def sphere(nom, r, loc, mat, scale=(1, 1, 1), parent=None, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.name = nom; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    _finish(o, mat)
    if parent: setp(o, parent)
    return o

def tube(nom, r1, r2, length, loc, mat, parent=None, seg=24, axis='-Z'):
    """Cylindre arrondi vers le bas depuis loc (articulation en haut)."""
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r2, radius2=r1, depth=length,
                                    location=(loc[0], loc[1], loc[2] - length / 2))
    o = bpy.context.object; o.name = nom
    _finish(o, mat)
    b = o.modifiers.new('bev', 'BEVEL'); b.width = min(r1, r2) * 0.8; b.segments = 4
    if parent: setp(o, parent)
    return o

def empty(nom, loc, parent=None):
    o = bpy.data.objects.new(nom, None); bpy.context.collection.objects.link(o)
    o.location = loc
    if parent: setp(o, parent)
    return o

def setp(o, p):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = p; o.matrix_world = mw

def curve_line(nom, pts, ep, mat, parent=None, closed=False, poly=False):
    cu = bpy.data.curves.new(nom, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY' if (len(pts) < 3 or poly) else 'BEZIER')
    if sp.type == 'BEZIER':
        sp.bezier_points.add(len(pts) - 1)
        for bp, p in zip(sp.bezier_points, pts):
            bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    else:
        sp.points.add(len(pts) - 1)
        for pp, p in zip(sp.points, pts): pp.co = (*p, 1)
    sp.use_cyclic_u = closed
    cu.bevel_depth = ep; cu.bevel_resolution = 3; cu.use_fill_caps = True
    o = bpy.data.objects.new(nom, cu); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    o['freestyle_off'] = 1
    if parent: setp(o, parent)
    return o

def p_fix(parent, o):
    o.matrix_parent_inverse = parent.matrix_world.inverted()
    return parent

def disc(nom, r, loc, mat, normal_rot, parent=None, scale=(1, 1, 1), depth=0.004, wrap=None, off=0.0, half=False):
    """Décalcomanie ronde. wrap=objet : plaquée sur sa surface (shrinkwrap) avec décalage off."""
    if wrap is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=depth, location=loc, rotation=normal_rot)
        o = bpy.context.object
    else:
        bpy.ops.mesh.primitive_circle_add(vertices=40, radius=r, fill_type='TRIFAN', location=loc, rotation=normal_rot)
        o = bpy.context.object
        bm = bmesh.new(); bm.from_mesh(o.data)
        if half:
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 1e-5], context='VERTS')
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
        bm.to_mesh(o.data); bm.free()
        sw = o.modifiers.new('plaque', 'SHRINKWRAP'); sw.target = wrap; sw.offset = off
        sw.wrap_method = 'NEAREST_SURFACEPOINT'
    o.name = nom; o.scale = scale
    _finish(o, mat, smooth=False)
    o['freestyle_off'] = 1
    if parent: setp(o, parent)
    return o



# ------------------------------------------------ matériau personnage « lumière peinte »
_LDIR = [Vector((-0.57, -0.51, 0.64)).normalized()]
def toon_p(nom, couleur, ombre=(0.74, 0.68, 0.80), clair=1.08, bord=0.16, reflet=0.0, pos=(0.30, 0.60)):
    """Matériau des personnages : lumière calculée depuis la normale (N·L, demi-Lambert) -> dégradé
    doux et propre comme les originales, aucune ombre portée parasite sur le corps.
    ombre = teinte (multiplicateur RVB) côté ombre ; clair = côté lumière ; reflet = bande brillante
    (cheveux) ; bord = léger assombrissement des contours (volume)."""
    key = ('p', nom, couleur, tuple(ombre), clair, bord, reflet, tuple(pos))
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new(nom); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links
    for x in list(n): n.remove(x)
    out = n.new('ShaderNodeOutputMaterial')
    geo = n.new('ShaderNodeNewGeometry')
    ld = n.new('ShaderNodeCombineXYZ'); ld.name = 'LDIR'; ld.label = 'LDIR'
    for i in range(3): ld.inputs[i].default_value = _LDIR[0][i]
    dot = n.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    l.new(geo.outputs['Normal'], dot.inputs[0]); l.new(ld.outputs[0], dot.inputs[1])
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1.0; mr.inputs[2].default_value = 1.0
    l.new(dot.outputs['Value'], mr.inputs[0])
    ramp = n.new('ShaderNodeValToRGB'); r = ramp.color_ramp; r.interpolation = 'EASE'
    b = hexc(couleur)
    sh = tuple(b[i] * ombre[i] for i in range(3)) + (1,)
    r.elements[0].position = pos[0]; r.elements[0].color = sh
    r.elements[1].position = pos[1]; r.elements[1].color = b
    if reflet > 0:
        e = r.elements.new(0.84); e.color = b
        e = r.elements.new(0.92); e.color = tuple(min(1.0, b[i] * (1 + reflet)) for i in range(3)) + (1,)
    else:
        e = r.elements.new(0.97); e.color = tuple(min(1.0, b[i] * clair) for i in range(3)) + (1,)
    l.new(mr.outputs[0], ramp.inputs[0])
    lw = n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.5
    pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5
    l.new(lw.outputs['Facing'], pw.inputs[0])
    mb_ = n.new('ShaderNodeMath'); mb_.operation = 'MULTIPLY'; mb_.inputs[1].default_value = bord
    l.new(pw.outputs[0], mb_.inputs[0])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    l.new(mb_.outputs[0], mix.inputs[0]); l.new(ramp.outputs[0], mix.inputs[6])
    mix.inputs[7].default_value = (0.5, 0.45, 0.58, 1)
    em = n.new('ShaderNodeEmission'); em.inputs[1].default_value = 1.0
    l.new(mix.outputs[2], em.inputs[0]); l.new(em.outputs[0], out.inputs[0])
    _MATS[key] = m
    return m

def set_ldir(v):
    """Direction (vers la lumière) utilisée par tous les matériaux toon_p."""
    v = Vector(v).normalized(); _LDIR[0] = v
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree and 'LDIR' in m.node_tree.nodes:
            nd = m.node_tree.nodes['LDIR']
            for i in range(3): nd.inputs[i].default_value = v[i]

def lock(nom, pts, r, mat, radii=None, parent=None, res=4):
    """Mèche / doigt : tube courbe (Bézier) effilé (rayon par point), bouts fermés."""
    cu = bpy.data.curves.new(nom, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
        bp.radius = radii[i] if radii else 1.0
    cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True; cu.resolution_u = 10
    o = bpy.data.objects.new(nom, cu); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    if parent: setp(o, parent)
    return o

def curve_mesh(o):
    """Convertit une courbe en maillage (pour pouvoir lui mettre un contour)."""
    for x in bpy.context.selected_objects: x.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    return o


def meche(nom, pts, w, mat, centre, plat=0.45, n=28, k=12, prof=None):
    """Mèche de cheveux en maillage : ellipse balayée le long d'une courbe (pts, coordonnées monde),
    aplatie dans la direction qui sort de la tête (centre), effilée jusqu'à une pointe. Fermée (soudable)."""
    import mathutils
    P_ = [Vector(p) for p in pts]
    # courbe de Catmull-Rom échantillonnée
    def cr(t):
        m = len(P_) - 1; x = min(t * m, m - 1e-6); i = int(x); u = x - i
        p0 = P_[max(i - 1, 0)]; p1 = P_[i]; p2 = P_[i + 1]; p3 = P_[min(i + 2, m)]
        return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u)
    C = [cr(i / (n - 1)) for i in range(n)]
    prof = prof or (lambda u: max(0.04, (1 - u) ** 0.85 * (0.75 + 0.25 * min(1, u * 6))))
    bm = bmesh.new(); rings = []
    for i, c in enumerate(C):
        t = (C[min(i + 1, n - 1)] - C[max(i - 1, 0)]).normalized()
        r = (c - Vector(centre)).normalized()
        b = t.cross(r).normalized(); nn = b.cross(t).normalized()
        u = i / (n - 1); ww = w * prof(u)
        if i == n - 1:
            rings.append([bm.verts.new(c)]); continue
        ring = []
        for j in range(k):
            a = 2 * math.pi * j / k
            ring.append(bm.verts.new(c + b * math.cos(a) * ww + nn * math.sin(a) * ww * plat))
        rings.append(ring)
    for i in range(len(rings) - 2):
        A, B = rings[i], rings[i + 1]
        for j in range(k):
            bm.faces.new((A[j], A[(j + 1) % k], B[(j + 1) % k], B[j]))
    A, tip = rings[-2], rings[-1][0]
    for j in range(k): bm.faces.new((A[j], A[(j + 1) % k], tip))
    bm.faces.new(list(reversed(rings[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(o)
    me.materials.append(mat)
    return o

def _sans_ilots(o, frac=0.05):
    """Supprime les petits morceaux détachés (îlots) d'un maillage remeshé."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    seen = set(); comps = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; comp = []; seen.add(v.index)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        comps.append(comp)
    if len(comps) > 1:
        big = max(len(c) for c in comps)
        dele = [v for c in comps if len(c) < big * frac for v in c]
        if dele: bmesh.ops.delete(bm, geom=dele, context='VERTS')
    bm.to_mesh(o.data); bm.free()

def fondre(nom, parts, mat, voxel, parent=None, ep=None, lisse=(0.6, 4), garder=False):
    """Fond plusieurs pièces (maillages ou courbes) en UN maillage lisse : remesh voxel + lissage.
    Rattaché rigidement à parent. Les pièces d'origine sont supprimées (ou cachées si garder)."""
    bpy.context.view_layer.update()
    for o in parts:
        for md in o.modifiers:
            if md.name == 'contour': md.show_render = md.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    bm = bmesh.new()
    for o in parts:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh(); me.transform(o.matrix_world); bm.from_mesh(me); ev.to_mesh_clear()
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
    so = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(so)
    me.materials.append(mat)
    rm = so.modifiers.new('remesh', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = voxel; rm.use_smooth_shade = True
    for x in bpy.context.selected_objects: x.select_set(False)
    bpy.context.view_layer.objects.active = so; so.select_set(True)
    bpy.ops.object.modifier_apply(modifier='remesh')
    _sans_ilots(so)
    if lisse and lisse[1] > 0:
        sm = so.modifiers.new('lisse', 'SMOOTH'); sm.factor, sm.iterations = lisse
        bpy.ops.object.modifier_apply(modifier='lisse')
    for p_ in so.data.polygons: p_.use_smooth = True
    for o in parts:
        if garder: o.hide_render = o.hide_viewport = True
        else: bpy.data.objects.remove(o, do_unlink=True)
    if parent is not None:
        bpy.context.view_layer.update()
        so.parent = parent; so.matrix_parent_inverse = parent.matrix_world.inverted()
    if ep: outline(so, ep)
    so['freestyle_off'] = 1
    return so

# ---------------------------------------------------------------- personnage
SKIN = '#e9b98c'

def _sstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

class Perso:
    """Pantin 3D articulé dans le style des originales : grosse tête ronde, yeux ovales plaqués,
    cheveux en casque arrondi à grosses mèches (un seul maillage lisse), corps fin, mains-moufles à
    doigts, contour noir épais, lumière « peinte » douce (toon_p).
    Unité : la tête fait ~1 de large avant taille. Toutes les cotes sont multipliées par taille."""
    def __init__(self, nom='perso', loc=(0, 0, 0), peau=SKIN, cheveux='#82502f', haut='#3f8f86',
                 bas='#2f3f73', chaussures='#b8323b', semelle='#f1ece4', ep=0.022, taille=1.0,
                 cheveux_style='mop', cordons='#f4efe6', lunettes=False, moustache=None, joues=None,
                 taches=False, sourcils='#3a2416'):
        ep = ep * taille
        self.nom = nom; self.ep = ep
        T = taille; self.t = T
        TP = lambda n, c, **k: toon_p(f'{nom}_{n}', c, **k)
        mp = TP('peau', peau, ombre=(0.87, 0.71, 0.69), clair=1.05)
        mc = TP('cheveux', cheveux, ombre=(0.6, 0.54, 0.56), reflet=0.32, pos=(0.30, 0.60))
        mh, mb = TP('haut', haut), TP('bas', bas)
        ms = TP('chaus', chaussures)
        msem = TP('semelle', semelle, ombre=(0.80, 0.80, 0.88), bord=0.08)
        self.root = empty(f'{nom}_root', loc)
        R = self.root
        L = lambda v: Vector(loc) + Vector(v) * T
        # bassin et jambes
        self.hips = empty(f'{nom}_hips', L((0, 0, 1.15)), R)
        bas_o = rbox(f'{nom}_bassin', (0.46 * T, 0.32 * T, 0.30 * T), L((0, 0, 1.12)), mb, bevel=0.12 * T, parent=self.hips)
        self.legs = []
        for sgn in (-1, 1):
            hip = empty(f'{nom}_hanche{sgn}', L((0.11 * sgn, 0, 1.05)), self.hips)
            th = tube(f'{nom}_cuisse{sgn}', 0.098 * T, 0.088 * T, 0.52 * T, L((0.11 * sgn, 0, 1.08)), mb, parent=hip)
            knee = empty(f'{nom}_genou{sgn}', L((0.11 * sgn, 0, 0.56)), hip)
            sh = tube(f'{nom}_tibia{sgn}', 0.088 * T, 0.08 * T, 0.48 * T, L((0.11 * sgn, 0, 0.58)), mb, parent=knee)
            foot = empty(f'{nom}_pied{sgn}', L((0.11 * sgn, 0, 0.1)), knee)
            shoe = rbox(f'{nom}_chaussure{sgn}', (0.22 * T, 0.38 * T, 0.18 * T), L((0.11 * sgn, -0.08, 0.11)), ms, bevel=0.088 * T, seg=6, parent=foot)
            sole = rbox(f'{nom}_semelle{sgn}', (0.22 * T, 0.37 * T, 0.05 * T), L((0.11 * sgn, -0.07, 0.03)), msem, bevel=0.02 * T, parent=foot)
            kn = sphere(f'{nom}_rotule{sgn}', 0.09 * T, L((0.11 * sgn, 0, 0.57)), mb, parent=knee)
            for o in (th, sh, kn, shoe, sole): outline(o, ep)
            self.legs.append((hip, knee, foot))
        outline(bas_o, ep)
        # torse (sweat) : couvre le bassin, bas élargi avec bande
        self.chest = empty(f'{nom}_torse', L((0, 0, 1.2)), self.hips)
        torso = rbox(f'{nom}_sweat', (0.54 * T, 0.38 * T, 0.80 * T), L((0, 0, 1.50)), mh, bevel=0.185 * T, seg=6, parent=self.chest)
        outline(torso, ep)
        band = rbox(f'{nom}_bande', (0.58 * T, 0.42 * T, 0.10 * T), L((0, 0, 1.12)), mh, bevel=0.05 * T, parent=self.chest)
        outline(band, ep * 0.8)
        hood = sphere(f'{nom}_capuche', 0.22 * T, L((0, 0.1, 1.93)), mh, scale=(1.15, 0.7, 0.42), parent=self.chest)
        outline(hood, ep * 0.8)
        mcord = flat(f'{nom}_cord', cordons)
        mline = flat(f'{nom}_trait', '#1b1416')
        for sgn in (-1, 1):
            c = curve_line(f'{nom}_cordon{sgn}', [L((0.06 * sgn, -0.2, 1.88)), L((0.065 * sgn, -0.205, 1.74)), L((0.07 * sgn, -0.205, 1.64))], 0.014 * T, mcord, self.chest)
            sw = c.modifiers.new('plaque', 'SHRINKWRAP'); sw.target = torso; sw.offset = 0.012 * T
        c = curve_line(f'{nom}_poche', [L((-0.2, -0.205, 1.18)), L((-0.14, -0.21, 1.33)), L((0.14, -0.21, 1.33)), L((0.2, -0.205, 1.18))], 0.008 * T, mline, self.chest, poly=True)
        sw = c.modifiers.new('plaque', 'SHRINKWRAP'); sw.target = torso; sw.offset = 0.01 * T
        # bras (manches continues) + mains-moufles à 3 doigts et pouce, soudées en un maillage lisse
        self.arms = []; self.hands = []
        for sgn in (-1, 1):
            x0 = 0.33 * sgn
            sho = empty(f'{nom}_epaule{sgn}', L((0.29 * sgn, 0, 1.84)), self.chest)
            up = tube(f'{nom}_bras{sgn}', 0.072 * T, 0.068 * T, 0.46 * T, L((x0, 0, 1.9)), mh, parent=sho)
            elb = empty(f'{nom}_coude{sgn}', L((x0, 0, 1.5)), sho)
            fo = tube(f'{nom}_avbras{sgn}', 0.068 * T, 0.078 * T, 0.40 * T, L((x0, 0, 1.54)), mh, parent=elb)
            wr = empty(f'{nom}_poignet{sgn}', L((x0, 0, 1.14)), elb)
            ep_s = sphere(f'{nom}_epauleB{sgn}', 0.085 * T, L((0.29 * sgn, 0, 1.85)), mh, parent=sho)
            cd = sphere(f'{nom}_coudeB{sgn}', 0.07 * T, L((x0, 0, 1.52)), mh, parent=elb)
            for o in (up, fo, ep_s, cd): outline(o, ep)
            parts = [sphere(f'{nom}_paume{sgn}', T, L((x0, -0.005, 1.058)), mp, scale=(0.052, 0.088, 0.086))]
            for k, (yy, zt) in enumerate(((-0.05, 0.952), (0.0, 0.94), (0.05, 0.955))):
                parts.append(lock(f'{nom}_doigt{sgn}{k}', [L((x0, yy, 1.03)), L((x0 - 0.006 * sgn, yy, 0.988)), L((x0 - 0.028 * sgn, yy, zt))],
                                  0.028 * T, mp, radii=(1.0, 1.0, 0.9)))
            parts.append(lock(f'{nom}_pouce{sgn}', [L((x0 - 0.01 * sgn, -0.04, 1.09)), L((x0 - 0.03 * sgn, -0.098, 1.055)), L((x0 - 0.046 * sgn, -0.122, 1.008))],
                              0.029 * T, mp, radii=(1.0, 1.0, 0.9)))
            hand = fondre(f'{nom}_main{sgn}', parts, mp, voxel=0.0045 * T / 0.62, parent=wr, ep=ep * 0.85, lisse=(0.5, 3))
            self.hands.append(hand)
            self.arms.append((sho, elb, wr))
        # cou + tête
        self.neck = empty(f'{nom}_cou', L((0, 0, 2.0)), self.chest)
        self.head = empty(f'{nom}_tete', L((0, 0, 2.06)), self.neck)
        H = self.head
        hc = L((0, 0, 2.5))
        head = rbox(f'{nom}_crane', (1.04 * T, 0.9 * T, 0.92 * T), hc, mp, bevel=0.445 * T, seg=8, parent=H)
        sub = head.modifiers.new('sub', 'SUBSURF'); sub.levels = sub.render_levels = 2
        self.skull = head
        proxy = head.copy(); proxy.name = f'{nom}_crane_cible'; bpy.context.collection.objects.link(proxy)
        proxy.parent = head.parent; proxy.matrix_world = head.matrix_world.copy(); proxy.hide_render = True
        proxy.display_type = 'WIRE'; proxy.matrix_parent_inverse = head.matrix_parent_inverse.copy()
        self.proxy = proxy
        for sgn in (-1, 1):
            ear = sphere(f'{nom}_oreille{sgn}', 0.12 * T, L((0.52 * sgn, 0.04, 2.45)), mp, scale=(0.55, 0.8, 1.05), parent=H)
            outline(ear, ep)
            curve_line(f'{nom}_oreilleC{sgn}', [L((0.585 * sgn, -0.01, 2.51)), L((0.595 * sgn, 0.03, 2.45)), L((0.585 * sgn, 0.01, 2.39))], 0.007 * T, mline, H)
        # surface du crâne (lancer de rayon) pour poser mèches et branches de lunettes au bon endroit
        from mathutils.bvhtree import BVHTree
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        tree = BVHTree.FromObject(proxy, dg)
        Mw = proxy.matrix_world.copy(); Mi = Mw.inverted()
        def surf(p, d):
            """Point de la surface du crâne touché depuis l'extérieur, en coordonnées tête (non mises à l'échelle)."""
            d = Vector(d).normalized(); o = L(Vector(p) - d * 3.0)
            hit = tree.ray_cast(Mi @ o, (Mi.to_3x3() @ d).normalized())
            if hit[0] is None: return Vector(p)
            return ((Mw @ hit[0]) - Vector(loc)) / T
        # cheveux
        self.hair = []
        if cheveux_style in ('mop', 'mèches'):
            # casque arrondi (ellipsoïde) découpé selon une ligne de cheveux naturelle + grosses mèches,
            # le tout fondu en UN maillage lisse
            c0 = L((0, 0.0, 2.56))
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=c0)
            cap = bpy.context.object; cap.name = f'{nom}_calotte'
            cap.scale = (0.59 * T, 0.535 * T, 0.53 * T); bpy.ops.object.transform_apply(scale=True)
            # ligne des cheveux autour de la tête (angle 0 = face) : frange en zigzag de 4 pointes qui
            # balaient vers la gauche du perso, côtés au-dessus des oreilles, nuque derrière
            kn = ((0, 2.81), (58, 2.81), (80, 2.66), (100, 2.58), (128, 2.42), (180, 2.25))
            def zbord(x, y):
                ths = math.degrees(math.atan2(x, -y)); th = abs(ths)
                z = kn[-1][1]
                for (a0, z0), (a1, z1) in zip(kn, kn[1:]):
                    if th <= a1: z = z0 + (z1 - z0) * (th - a0) / (a1 - a0); break
                if -60 <= ths <= 60:
                    ph = ((ths + 60) / 30.0) % 1.0
                    g = ph / 0.72 if ph < 0.72 else (1 - ph) / 0.28
                    edge = min(1.0, (60 - th) / 12.0)
                    z -= 0.105 * (g ** 1.4) * edge
                return z
            def ycap(x, z):
                q = 1 - (x / 0.59) ** 2 - ((z - 2.56) / 0.53) ** 2
                return 0.0 - 0.535 * math.sqrt(max(q, 0.0))
            bm = bmesh.new(); bm.from_mesh(cap.data)
            Mc = cap.matrix_world; Mci = Mc.inverted()
            for v_ in bm.verts:
                v = (Mc @ v_.co - Vector(loc)) / T
                zb = zbord(v.x, v.y)
                if v.z < zb:
                    # bas de l'ellipsoïde écrasé sur la ligne des cheveux (bord net), un peu rentré
                    k_ = _sstep(zb, zb - 0.12, v.z)
                    v_.co = Mci @ (Vector(loc) + Vector((v.x * (1 - 0.16 * k_), v.y * (1 - 0.16 * k_), zb + 0.02 * k_)) * T)
            bm.to_mesh(cap.data); bm.free()
            cap.data.materials.append(mc)
            parts = [cap]
            # reliefs des mèches : 4 bourrelets du sommet jusqu'aux pointes de la frange
            HC = L((0, 0.02, 2.5))
            for k, ths in enumerate((-60 + 30 * 0.72, -30 + 30 * 0.72, 30 * 0.72, 30 + 30 * 0.72)):
                ang = math.radians(ths)
                d = Vector((math.sin(ang), -math.cos(ang), 0))
                xt = d.x * 0.42; zt = zbord(d.x * 0.45, d.y * 0.45) + 0.01
                st = surf((xt, 0, zt), (0, 1, 0))
                xm = xt - 0.10; xr = xt - 0.2
                pts = [L((xr * 0.6, 0.05, 3.02)), L((xm, ycap(xm, 2.98) + 0.0, 2.98)), L((xm + 0.06, ycap(xm + 0.06, 2.86) + 0.005, 2.86)), L((xt, st.y - 0.035, zt))]
                parts.append(meche(f'{nom}_meche{k}', pts, 0.12 * T, mc, HC, plat=0.4))
            # petit épi sur le dessus
            parts.append(meche(f'{nom}_epi', [L((-0.03, 0.08, 3.0)), L((0.0, 0.05, 3.1)), L((0.07, 0.1, 3.16))], 0.04 * T, mc, L((0, 0.0, 2.6)), plat=0.6))
            hair = fondre(f'{nom}_cheveux', parts, mc, voxel=0.0085 * T / 0.62, parent=H, ep=ep * 0.85, lisse=(0.6, 4))
            self.hair.append(hair)
        else:
            # papi : crâne dégarni, touffes blanches au-dessus des oreilles + petite mèche sur le dessus
            parts = []
            for sgn in (-1, 1):
                parts.append(sphere(f'{nom}_touffe{sgn}', 0.17 * T, L((0.47 * sgn, 0.08, 2.66)), mc, scale=(0.6, 1.0, 0.8)))
                parts.append(sphere(f'{nom}_touffeD{sgn}', 0.15 * T, L((0.30 * sgn, 0.3, 2.74)), mc, scale=(0.9, 0.8, 0.7)))
                parts.append(sphere(f'{nom}_touffeB{sgn}', 0.14 * T, L((0.14 * sgn, 0.40, 2.62)), mc, scale=(1.0, 0.7, 0.8)))
            parts.append(lock(f'{nom}_meche_top', [L((-0.08, -0.05, 2.95)), L((0.03, -0.16, 2.97)), L((0.14, -0.2, 2.93))], 0.05 * T, mc, radii=(0.8, 1.0, 0.2)))
            hair = fondre(f'{nom}_cheveux', parts, mc, voxel=0.0085 * T / 0.62, parent=H, ep=ep, lisse=(0.6, 4))
            self.hair.append(hair)
        outline(head, ep * 1.15)
        # visage : décalcomanies plaquées sur le crâne (shrinkwrap), qui suivent sa courbure
        fy = -0.47
        rot = (math.radians(90), 0, 0)
        mw, mk = flat(f'{nom}_blanc', '#fbfaf6'), flat(f'{nom}_noir', '#17110f')
        D = lambda *a, **k: disc(*a, wrap=proxy, **k)
        self.eyes = []; self.pupils = []; self.wet = []
        mlac = flat(f'{nom}_lac', '#bfe5fa')
        for sgn in (-1, 1):
            ex = 0.19 * sgn
            eo = empty(f'{nom}_oeil{sgn}', L((ex, fy, 2.50)), H)
            D(f'{nom}_oeilC{sgn}', 0.126 * T, L((ex, fy, 2.50)), mk, rot, eo, scale=(0.80, 1.15, 1), off=0.002 * T)
            D(f'{nom}_oeilB{sgn}', 0.112 * T, L((ex, fy, 2.50)), mw, rot, eo, scale=(0.80, 1.15, 1), off=0.005 * T)
            lac = empty(f'{nom}_lacE{sgn}', L((ex, fy, 2.38)), eo)   # pivot en bas : les larmes montent
            D(f'{nom}_lac{sgn}', 0.104 * T, L((ex, fy, 2.445)), mlac, rot, lac, scale=(0.78, 0.66, 1), off=0.0065 * T, half=True)
            pe = empty(f'{nom}_pupille{sgn}', L((ex, fy, 2.48)), eo)
            D(f'{nom}_pup{sgn}', 0.06 * T, L((ex, fy, 2.48)), mk, rot, pe, scale=(0.88, 1.12, 1), off=0.008 * T)
            D(f'{nom}_reflet{sgn}', 0.02 * T, L((ex + 0.022, fy, 2.505)), mw, rot, pe, off=0.011 * T)
            D(f'{nom}_reflet2{sgn}', 0.011 * T, L((ex - 0.02, fy, 2.455)), mw, rot, pe, off=0.011 * T)
            if joues:
                D(f'{nom}_joue{sgn}', 0.075 * T, L((0.27 * sgn, fy, 2.33)), flat(f'{nom}_joueM', joues), rot, H, scale=(1.25, 0.8, 1), off=0.003 * T)
            self.eyes.append(eo); self.pupils.append(pe); self.wet.append(lac)
        self.brows = []
        mbr = flat(f'{nom}_sourcil', sourcils)
        for sgn in (-1, 1):
            bo = empty(f'{nom}_sourcilE{sgn}', L((0.19 * sgn, fy, 2.655)), H)
            c = curve_line(f'{nom}_sourcil{sgn}', [L((0.07 * sgn, fy - 0.02, 2.64)), L((0.19 * sgn, fy - 0.02, 2.653)), L((0.31 * sgn, fy - 0.02, 2.64))], 0.027 * T, mbr, bo)
            sw = c.modifiers.new('plaque', 'SHRINKWRAP'); sw.target = proxy; sw.offset = 0.012 * T
            self.brows.append(bo)
        self.mouth = empty(f'{nom}_bouche', L((0.0, fy, 2.27)), H)
        self.mouth_line = curve_line(f'{nom}_boucheT', [L((-0.075, fy - 0.02, 2.285)), L((0, fy - 0.02, 2.268)), L((0.075, fy - 0.02, 2.285))], 0.011 * T, mk, self.mouth)
        sw = self.mouth_line.modifiers.new('plaque', 'SHRINKWRAP'); sw.target = proxy; sw.offset = 0.01 * T
        self.mouth_sad = curve_line(f'{nom}_boucheTriste', [L((-0.07, fy - 0.02, 2.262)), L((0, fy - 0.02, 2.285)), L((0.07, fy - 0.02, 2.262))], 0.011 * T, mk, self.mouth)
        sw = self.mouth_sad.modifiers.new('plaque', 'SHRINKWRAP'); sw.target = proxy; sw.offset = 0.01 * T
        self.mouth_open = empty(f'{nom}_boucheO', L((0, fy, 2.26)), self.mouth)
        mg = flat(f'{nom}_gorge', '#5a1f22')
        D(f'{nom}_boucheOc', 0.075 * T, L((0, fy, 2.26)), mk, rot, self.mouth_open, scale=(1.15, 0.85, 1), off=0.004 * T)
        D(f'{nom}_gorgeD', 0.062 * T, L((0, fy, 2.26)), mg, rot, self.mouth_open, scale=(1.15, 0.85, 1), off=0.007 * T)
        D(f'{nom}_langue', 0.032 * T, L((0, fy, 2.225)), flat(f'{nom}_langueM', '#d9626a'), rot, self.mouth_open, scale=(1.4, 0.7, 1), off=0.009 * T)
        # bouche « O » (surprise) et bouche « D » (grand sourire)
        self.mouth_O = empty(f'{nom}_boucheOO', L((0, fy, 2.27)), self.mouth)
        D(f'{nom}_boucheOOc', 0.05 * T, L((0, fy, 2.27)), mk, rot, self.mouth_O, scale=(0.85, 1.15, 1), off=0.004 * T)
        D(f'{nom}_boucheOOg', 0.037 * T, L((0, fy, 2.27)), mg, rot, self.mouth_O, scale=(0.85, 1.15, 1), off=0.007 * T)
        self.mouth_D = empty(f'{nom}_boucheDD', L((0, fy, 2.30)), self.mouth)
        D(f'{nom}_boucheDDc', 0.11 * T, L((0, fy, 2.30)), mk, rot, self.mouth_D, scale=(1.0, 0.85, 1), off=0.004 * T, half=True)
        D(f'{nom}_boucheDDg', 0.092 * T, L((0, fy, 2.295)), mg, rot, self.mouth_D, scale=(1.0, 0.85, 1), off=0.007 * T, half=True)
        D(f'{nom}_boucheDDl', 0.045 * T, L((0, fy, 2.235)), flat(f'{nom}_langueM', '#d9626a'), rot, self.mouth_D, scale=(1.3, 0.6, 1), off=0.009 * T)
        # larmes : goutte (contour, intérieur, reflet) qui glisse en apparaissant / disparaissant
        # + traînée humide sur la joue
        self.tears = []; self.streaks = []
        mt, mto = flat(f'{nom}_larme', '#8fd3f7'), flat(f'{nom}_larmeC', '#3b84c4')
        for sgn in (-1, 1):
            tx = 0.255 * sgn
            te = empty(f'{nom}_larmeE{sgn}', L((tx, fy, 2.405)), H)
            D(f'{nom}_larmeO{sgn}', 0.041 * T, L((tx, fy, 2.40)), mto, rot, te, scale=(0.82, 1.0, 1), off=0.014 * T)
            D(f'{nom}_larmeOp{sgn}', 0.026 * T, L((tx, fy, 2.437)), mto, rot, te, scale=(0.7, 1.15, 1), off=0.014 * T)
            D(f'{nom}_larmeI{sgn}', 0.031 * T, L((tx, fy, 2.40)), mt, rot, te, scale=(0.82, 1.0, 1), off=0.017 * T)
            D(f'{nom}_larmeIp{sgn}', 0.016 * T, L((tx, fy, 2.433)), mt, rot, te, scale=(0.7, 1.15, 1), off=0.017 * T)
            D(f'{nom}_larmeR{sgn}', 0.009 * T, L((tx - 0.009 * sgn, fy, 2.41)), mw, rot, te, off=0.02 * T)
            se = empty(f'{nom}_traineeE{sgn}', L((0.235 * sgn, fy, 2.44)), H)
            c = curve_line(f'{nom}_trainee{sgn}', [L((0.235 * sgn, fy - 0.02, 2.44)), L((0.26 * sgn, fy - 0.02, 2.36)), L((0.27 * sgn, fy - 0.02, 2.27))], 0.012 * T, mt, se)
            sw = c.modifiers.new('plaque', 'SHRINKWRAP'); sw.target = proxy; sw.offset = 0.009 * T
            self.tears.append(te); self.streaks.append(se)
        if taches:
            mf = flat(f'{nom}_rousseur', '#c98a66')
            for sgn in (-1, 1):
                for (dx, dz) in ((0.28, 2.37), (0.32, 2.345), (0.25, 2.34)):
                    D(f'{nom}_tache{sgn}{dx}', 0.008 * T, L((dx * sgn, fy, dz)), mf, rot, H, off=0.004 * T)
        n = curve_line(f'{nom}_nez', [L((-0.02, fy, 2.41)), L((0.016, fy, 2.385)), L((0.0, fy, 2.365))], 0.008 * T, mline, H)
        sw = n.modifiers.new('plaque', 'SHRINKWRAP'); sw.target = proxy; sw.offset = 0.012 * T
        if lunettes:
            mg2 = toon_p(f'{nom}_monture', '#3a3a44', ombre=(0.7, 0.7, 0.75))
            for sgn in (-1, 1):
                bpy.ops.mesh.primitive_torus_add(major_radius=0.15 * T, minor_radius=0.014 * T, location=L((0.19 * sgn, fy - 0.07, 2.52)), rotation=(math.radians(90), 0, 0))
                g = bpy.context.object; g.name = f'{nom}_verre{sgn}'; g.scale = (0.95, 1.0, 1.0); _finish(g, mg2); setp(g, H); outline(g, ep * 0.5)
                # branche : du bord du verre jusque derrière l'oreille, collée au côté de la tête
                a = surf((0, -0.36, 2.54), (-sgn, 0, 0)); b = surf((0, -0.14, 2.53), (-sgn, 0, 0))
                pts = [L((0.33 * sgn, fy - 0.07, 2.53)), L(((a.x + 0.025 * sgn), -0.36, 2.545)), L(((b.x + 0.022 * sgn), -0.14, 2.535)), L((0.53 * sgn, 0.03, 2.51))]
                br = curve_line(f'{nom}_branche{sgn}', pts, 0.012 * T, mg2, H)
                curve_mesh(br); outline(br, ep * 0.45)
            pont = rbox(f'{nom}_pont', (0.1 * T, 0.02 * T, 0.02 * T), L((0, fy - 0.07, 2.56)), mg2, bevel=0.005, parent=H)
        if moustache:
            mm = toon_p(f'{nom}_moustacheM', moustache, ombre=(0.75, 0.75, 0.8))
            mu = sphere(f'{nom}_moustache', 0.11 * T, L((0, fy + 0.02, 2.34)), mm, scale=(1.5, 0.45, 0.45), parent=H)
            outline(mu, ep * 0.7)
        self.head.scale = (1.12, 1.12, 1.12)
        self.mouth.scale = (1.35, 1.35, 1.35)
        self._rest = {}

    def _r(self, o):
        return self._rest.setdefault(o.name, Vector(o.location))

    def bouche(self, f, mo, triste=False):
        mo = max(0.0, min(1.0, mo))
        self.mouth_open.scale = (0.65 + 0.35 * mo, 1, max(0.01, mo)); self.mouth_open.keyframe_insert('scale', frame=f)
        on, off = (1, 1, 1), (0.01, 0.01, 0.01)
        self.mouth_line.scale = on if (mo < 0.12 and not triste) else off; self.mouth_line.keyframe_insert('scale', frame=f)
        self.mouth_sad.scale = on if (mo < 0.12 and triste) else off; self.mouth_sad.keyframe_insert('scale', frame=f)

    # préréglages : (sourcils dz, angle sourcils (+ = intérieur levé, triste), taille yeux, regard, bouche, taille pupilles)
    EXPR = {
        'neutre':  (0.00, 0, 1.00, (0, 0), 'ligne', 1.0),
        'triste':  (0.03, 42, 0.86, (0, -0.6), 'triste', 1.0),
        'pleure':  (0.045, 46, 0.80, (0, -0.4), 'triste', 1.05),
        'choc':    (0.075, 12, 1.16, (0, 0.1), 'O', 0.72),
        'inquiet': (0.045, 34, 1.02, (0.4, 0), 'triste', 0.95),
        'content': (0.04, -6, 0.95, (0, 0), 'D', 1.05),
        'colere':  (-0.035, -32, 0.92, (0, 0), 'triste', 0.95),
    }
    def expr(self, f, a='neutre', b=None, k=0.0, mo=0.0, blink=0.0, larme=None, look=None, humide=None, trace=None):
        """Expression du visage à l'image f : mélange a -> b (k 0..1), parole mo, clignement,
        larme = avancement des gouttes (0, 1, 2… : une goutte par unité, sans saut), humide = yeux mouillés (0..1),
        trace = traînée sur la joue (0..1) : pour les faire disparaître en douceur après les pleurs."""
        A = self.EXPR[a]; B = self.EXPR[b] if b else A
        mix = lambda x, y: x + (y - x) * k
        dz, ang, sz, lk, bt, ps = mix(A[0], B[0]), mix(A[1], B[1]), mix(A[2], B[2]), (mix(A[3][0], B[3][0]), mix(A[3][1], B[3][1])), (B[4] if k > 0.5 else A[4]), mix(A[5], B[5])
        if look is not None: lk = look
        rad = math.radians
        for bo, sgn in zip(self.brows, (-1, 1)):
            bo.location = self._r(bo) + Vector((0, 0, dz * self.t)); bo.rotation_euler = (0, rad(ang * sgn), 0)
            bo.keyframe_insert('location', frame=f); bo.keyframe_insert('rotation_euler', frame=f)
        for eo in self.eyes:
            eo.scale = (sz * 1.1, 1, max(0.06, sz * 1.1 * (1 - blink))); eo.keyframe_insert('scale', frame=f)
        for pe in self.pupils:
            pe.location = self._r(pe) + Vector((lk[0] * 0.05 * self.t, 0, lk[1] * 0.05 * self.t)); pe.scale = (ps, ps, ps)
            pe.keyframe_insert('location', frame=f); pe.keyframe_insert('scale', frame=f)
        on, off = (1, 1, 1), (0.001, 0.001, 0.001)
        parle = mo > 0.12
        for obj, typ in ((self.mouth_line, 'ligne'), (self.mouth_sad, 'triste'), (self.mouth_O, 'O'), (self.mouth_D, 'D')):
            obj.scale = on if (bt == typ and not parle) else off; obj.keyframe_insert('scale', frame=f)
        m2 = max(0.0, min(1.0, mo))
        self.mouth_open.scale = (0.65 + 0.35 * m2, 1, max(0.001, m2)) if parle else off; self.mouth_open.keyframe_insert('scale', frame=f)
        pleure = larme is not None and larme > 0
        if humide is None: humide = min(1.0, larme / 0.3) if pleure else 0.0
        for lac in self.wet:
            h = max(0.001, humide); lac.scale = (1, 1, h); lac.keyframe_insert('scale', frame=f)
        for te in self.tears:
            r0 = self._r(te)
            if not pleure:
                te.scale = off; te.location = r0
            else:
                p = larme % 1.0
                s_ = max(0.001, _sstep(0.0, 0.16, p) * (1 - _sstep(0.80, 1.0, p)))
                te.scale = (s_, s_, s_)
                te.location = r0 + Vector((0, 0, -0.17 * self.t * p))
            te.keyframe_insert('scale', frame=f); te.keyframe_insert('location', frame=f)
        for se in self.streaks:
            g = min(1.0, larme / 0.3) if pleure else (trace or 0.0)
            se.scale = (1, 1, g) if g > 0.002 else off; se.keyframe_insert('scale', frame=f)

    def respire(self, f, br=0.0, sanglot=0.0):
        """Respiration / sanglots : le haut du corps se soulève (sans gonfler la tête ni les bras)."""
        self.chest.location = self._r(self.chest) + Vector((0, 0, (0.007 * br + 0.016 * sanglot) * self.t))
        self.chest.keyframe_insert('location', frame=f)

    def cligne(self, f, b):
        for eo in self.eyes:
            eo.scale = (1, 1, max(0.06, 1 - b)); eo.keyframe_insert('scale', frame=f)

    # --- pose -------------------------------------------------------------
    def pose(self, f, root_loc=None, root_rot=0.0, lean=0.0, twist=0.0, head=(0, 0, 0),
             arms=((10, 0, 8), (10, 0, -8)), elbows=(10, 10), legs=((0, 0), (0, 0)),
             look=(0, 0), blink=0.0, mouth=0.0, brows=0.0, breathe=0.0, bob=0.0, face=False):
        """Pose clé à l'image f. Angles en degrés. arms = (avant, côté, rotation) par bras (-1,+1).
        legs = (cuisse, genou). face=True : pose aussi un visage simple (sinon utiliser expr())."""
        rad = math.radians
        if root_loc is not None:
            self.root.location = root_loc; self.root.keyframe_insert('location', frame=f)
        self.root.rotation_euler = (0, 0, rad(root_rot)); self.root.keyframe_insert('rotation_euler', frame=f)
        self.chest.rotation_euler = (rad(lean), 0, rad(twist)); self.chest.keyframe_insert('rotation_euler', frame=f)
        self.respire(f, breathe)
        self.head.rotation_euler = tuple(rad(a) for a in head); self.head.keyframe_insert('rotation_euler', frame=f)
        for (sho, elb, wr), (a, b, c), e, sgn in zip(self.arms, arms, elbows, (-1, 1)):
            sho.rotation_euler = (rad(-a), rad(-b * sgn), rad(c)); sho.keyframe_insert('rotation_euler', frame=f)
            elb.rotation_euler = (rad(-e), 0, 0); elb.keyframe_insert('rotation_euler', frame=f)
        for (hip, knee, foot), (th, kn) in zip(self.legs, legs):
            hip.rotation_euler = (rad(th), 0, 0); hip.keyframe_insert('rotation_euler', frame=f)
            knee.rotation_euler = (rad(-kn), 0, 0); knee.keyframe_insert('rotation_euler', frame=f)
        if face:
            for pe in self.pupils:
                pe.location = self._r(pe) + Vector((look[0] * 0.05 * self.t, 0, look[1] * 0.05 * self.t)); pe.keyframe_insert('location', frame=f)
            for eo in self.eyes:
                eo.scale = (1, 1, max(0.06, 1 - blink)); eo.keyframe_insert('scale', frame=f)
            for bo, sgn in zip(self.brows, (-1, 1)):
                bo.location = self._r(bo) + Vector((0, 0, 0.04 * brows * self.t)); bo.rotation_euler = (0, rad(-14 * brows * sgn) if brows < 0 else 0, 0)
                bo.keyframe_insert('location', frame=f); bo.keyframe_insert('rotation_euler', frame=f)
            self.bouche(f, mouth, triste=brows < -0.3)
        self.hips.location = (0, 0, 1.15 * self.t + bob * 0.03); self.hips.keyframe_insert('location', frame=f)


def _local_hips(p):
    pass

# --------------------------------------------------------------- caméra / rendu
def camera(loc, cible, lens=24, nom='cam'):
    cd = bpy.data.cameras.new(nom); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 200
    c = bpy.data.objects.new(nom, cd); bpy.context.collection.objects.link(c)
    c.location = loc
    t = empty(nom + '_cible', cible)
    tr = c.constraints.new('TRACK_TO'); tr.target = t; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    bpy.context.scene.camera = c
    return c, t

def lumieres(soleil_rot=(50, 10, 30), force=3.0, fill=0.0, ldir=None):
    sd = bpy.data.lights.new('soleil', 'SUN'); sd.energy = force; sd.angle = math.radians(1.5)
    so = bpy.data.objects.new('soleil', sd); bpy.context.collection.objects.link(so)
    so.rotation_euler = tuple(math.radians(a) for a in soleil_rot)
    try: sd.use_shadow = True
    except Exception: pass
    # les personnages (toon_p) sont éclairés depuis la même direction que le soleil, sauf ldir imposée
    v = Vector(ldir) if ldir is not None else (Euler(so.rotation_euler).to_matrix() @ Vector((0, 0, 1)))
    set_ldir(v)
    return so

def point(loc, energy=200, color=(1, 0.92, 0.8), r=1.0):
    ld = bpy.data.lights.new('lampe', 'POINT'); ld.energy = energy; ld.color = color; ld.shadow_soft_size = r
    lo = bpy.data.objects.new('lampe', ld); bpy.context.collection.objects.link(lo); lo.location = loc
    return lo

def reglages(w=720, h=1280, samples=16, freestyle=True, line=1.3, line_col=(0.08, 0.06, 0.07)):
    s = bpy.context.scene
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100
    s.eevee.taa_render_samples = samples
    s.render.fps = 30
    s.render.image_settings.file_format = 'PNG'
    if freestyle:
        s.render.use_freestyle = True
        s.render.line_thickness_mode = 'ABSOLUTE'; s.render.line_thickness = line
        vl = s.view_layers[0]
        fs = vl.freestyle_settings
        ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('L')
        ls.select_by_visibility = True; ls.select_by_edge_types = True
        ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
        ls.select_external_contour = True
        fs.crease_angle = math.radians(140)
        # exclure les personnages (déjà contourés) : collection 'persos'
        if 'persos' in bpy.data.collections:
            ls.select_by_collection = True; ls.collection = bpy.data.collections['persos']; ls.collection_negation = 'EXCLUSIVE'
        if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new('trait')
        lst = ls.linestyle; lst.color = line_col; lst.thickness = line
    return s


# ------------------------------------------------------- corps d'une seule pièce
def souder(P, voxel=0.011):
    """Remplace les morceaux du corps (sweat, pantalon) par UN maillage lisse par vêtement,
    déformé par un squelette qui suit les articulations (empties) du pantin. À appeler juste après
    Perso(...), avant toute pose. Les mains, la tête et les chaussures restent des pièces rigides."""
    import re
    nom = P.nom; T = P.t
    bpy.context.view_layer.update()
    groupes = {
        'sweat': [r'_sweat$', r'_bande$', r'_capuche$', r'_bras-?1$', r'_avbras-?1$', r'_epauleB-?1$', r'_coudeB-?1$'],
        'pantalon': [r'_bassin$', r'_cuisse-?1$', r'_tibia-?1$', r'_rotule-?1$'],
    }
    dg = bpy.context.evaluated_depsgraph_get()
    joints = [P.hips, P.chest, P.neck] + [j for arm in P.arms for j in arm] + [j for leg in P.legs for j in leg]
    # squelette : un os par articulation, sans parent, qui suit son empty (Child Of + inverse au repos)
    arm_d = bpy.data.armatures.new(f'{nom}_squelette'); arm_o = bpy.data.objects.new(f'{nom}_squelette', arm_d)
    bpy.context.collection.objects.link(arm_o)
    for o in bpy.context.selected_objects: o.select_set(False)
    bpy.context.view_layer.objects.active = arm_o; arm_o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    kids = {}
    for j in joints:
        ch = [c for c in j.children if c in joints]
        kids[j.name] = ch
    for j in joints:
        b = arm_d.edit_bones.new(j.name)
        h = j.matrix_world.translation.copy()
        ch = kids[j.name]
        tail = ch[0].matrix_world.translation.copy() if ch else h + Vector((0, 0, -0.12 * T))
        if (tail - h).length < 1e-3: tail = h + Vector((0, 0, -0.12 * T))
        if j is P.chest: tail = P.neck.matrix_world.translation.copy()
        if j is P.neck: tail = h + Vector((0, 0, 0.12 * T))
        if j is P.hips: tail = h + Vector((0, 0, 0.12 * T))
        b.head, b.tail = h, tail
    bpy.ops.object.mode_set(mode='OBJECT')
    for j in joints:
        pb = arm_o.pose.bones[j.name]
        c = pb.constraints.new('CHILD_OF'); c.target = j
        c.inverse_matrix = j.matrix_world.inverted()
    # maillages soudés
    soudes = []
    for gname, pats in groupes.items():
        parts = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(nom + '_') and any(re.search(pp, o.name) for pp in pats)]
        if not parts: continue
        mat = parts[0].data.materials[0]
        bm = bmesh.new()
        for o in parts:
            mods = [m for m in o.modifiers if m.name == 'contour']
            for m in mods: m.show_render = m.show_viewport = False
            dg.update()
            ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            me = ev.to_mesh(); me.transform(o.matrix_world)
            bm.from_mesh(me); ev.to_mesh_clear()
            o.hide_render = True; o.hide_viewport = True
        me = bpy.data.meshes.new(f'{nom}_{gname}_soude'); bm.to_mesh(me); bm.free()
        so = bpy.data.objects.new(f'{nom}_{gname}_soude', me); bpy.context.collection.objects.link(so)
        me.materials.append(mat)
        rm = so.modifiers.new('remesh', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = voxel * T / 0.62; rm.use_smooth_shade = True
        bpy.context.view_layer.objects.active = so
        for o in bpy.context.selected_objects: o.select_set(False)
        so.select_set(True)
        bpy.ops.object.modifier_apply(modifier='remesh')
        sm = so.modifiers.new('lisse', 'SMOOTH'); sm.factor = 0.6; sm.iterations = 5
        bpy.ops.object.modifier_apply(modifier='lisse')
        for p_ in so.data.polygons: p_.use_smooth = True
        # rattacher au squelette (poids automatiques)
        for o in bpy.context.selected_objects: o.select_set(False)
        so.select_set(True); arm_o.select_set(True); bpy.context.view_layer.objects.active = arm_o
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
        outline(so, P.ep)
        so['freestyle_off'] = 1
        soudes.append(so)
        # décalcomanies (cordons, poche) : plaquées sur le maillage soudé, plus sur les pièces cachées
        for o in bpy.data.objects:
            if o.name.startswith(nom + '_'):
                for md in o.modifiers:
                    if md.type == 'SHRINKWRAP' and md.target in parts: md.target = so
    P.squelette = arm_o; P.soudes = soudes
    return soudes
