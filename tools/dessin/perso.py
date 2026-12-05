"""Personnages 2D plats en SVG (style des vidéos dilemme). Unités : tête ≈ 120 px, perso ≈ 360 px de haut."""
OL = '#2b2320'   # contour
SW = 3.2

def _st(fill, sw=SW):
    return f'fill="{fill}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'

SKIN = '#f4c6a0'; SKIN_SH = '#e5a987'

CAST = {
 'heros':  dict(hair='#7a4a2a', hair_style='frange', top='#7b4bb7', top_sh='#653a9c', hood=True,
                legs='#3d5f9e', shoes='#d6363b', skin=SKIN),
 'soeur':  dict(hair='#8a5230', hair_style='queue', top='#efe3c8', top_sh='#d9caa8', legs='#4a6aa8',
                shoes='#f2f2f2', skin=SKIN, lashes=True),
 'fiance': dict(hair='#1f1a1a', hair_style='court', top='#4a4d55', top_sh='#3a3d44', suit=True, beard=True,
                legs='#43464e', shoes='#2a2220', skin='#e9b993'),
 'autre':  dict(hair='#d9a441', hair_style='queue', top='#c8323a', top_sh='#a5262d', legs='#c8323a',
                shoes='#c8323a', skin='#f2c2a0', lashes=True, dress=True),
 'pere':   dict(hair='#e8e8e8', hair_style='degarni', top='#8d9096', top_sh='#767980', legs='#54565c',
                shoes='#4a3426', skin='#f0c4a4', glasses=True, cane=True, old=True),
 'frere':  dict(hair='#5a3520', hair_style='court', top='#3f9a6a', top_sh='#2f7d55', hood=True,
                legs='#2f4a7a', shoes='#f2f2f2', skin=SKIN),
 'ami':    dict(hair='#d9a441', hair_style='court', top='#e0773a', top_sh='#c45f28', hood=True,
                legs='#2f3a4a', shoes='#f2f2f2', skin='#f2c2a0'),
 'directeur': dict(hair='#9a9a9a', hair_style='degarni', top='#4a4d55', top_sh='#3a3d44', suit=True, glasses=True,
                legs='#43464e', shoes='#2a2220', skin='#f0c4a4'),
 'pere_ami': dict(hair='#6a4a2a', hair_style='degarni', top='#5a7a9a', top_sh='#4a6888', beard=True,
                legs='#3a3d44', shoes='#4a3426', skin='#e9b993'),
 'patron': dict(hair='#2a2220', hair_style='court', top='#3a4a6a', top_sh='#2e3c58', suit=True,
                legs='#2e3442', shoes='#1f1a1a', skin='#e9b993'),
 'michel': dict(hair='#cfcfcf', hair_style='degarni', top='#f08a24', top_sh='#d4721a', vest=True, beard=True,
                legs='#3a4a6a', shoes='#5a3a26', skin='#f0c4a4', old=True),
 'copine': dict(hair='#3a2418', hair_style='queue', top='#5fb3a8', top_sh='#4a9a90', belly=True, legs='#4a5a8a',
                shoes='#f2f2f2', skin='#f2c4a2', lashes=True),
 'medecin': dict(hair='#3a2a20', hair_style='court', top='#f4f6f8', top_sh='#d9e0e6', coat=True, glasses=True,
                legs='#5a8ab0', shoes='#f2f2f2', skin='#e9b993'),
 'petite': dict(hair='#7a4a2a', hair_style='queue', top='#ff8fb0', top_sh='#e57396', legs='#4a6aa8',
                shoes='#ffd23f', skin=SKIN, lashes=True),
 'maman_malade': dict(hair='#8a6a55', hair_style='court', scarf='#c27080', top='#bcd3e6', top_sh='#a3bfd6', legs='#bcd3e6',
                shoes='#f2f2f2', skin='#efd2be', lashes=True),
 'karim':  dict(hair='#1f1a1a', hair_style='court', top='#d94f4f', top_sh='#b83a3a', hood=True,
                legs='#2f3a4a', shoes='#f2f2f2', skin='#d9a27a'),
 'mere_karim': dict(hair='#2a1a14', hair_style='queue', top='#8a5a9a', top_sh='#734882', legs='#3a3d55',
                shoes='#5a3a26', skin='#d9a27a', lashes=True),
 'maman':  dict(hair='#8a6a55', hair_style='queue', top='#d98a9a', top_sh='#c27080', legs='#5a5a7a',
                shoes='#7a4a3a', skin='#f2c4a2', lashes=True),
}

def eyes(expr, look=0, P=None):
    P = P or {}; blink = P.get('blink', 0); mo = P.get('mouth', 0); ly = P.get('lookY', 0); bw = P.get('brow', 0)
    """renvoie le SVG des yeux/sourcils/bouche selon l'expression"""
    pupil_dy = {'coupable': 2, 'triste': 4, 'choc': 0, 'neutre': 1, 'sourire': 1, 'colere': 1, 'pleure': 4}.get(expr, 1)
    ry = 21 if expr == 'choc' else 19
    pr = 5 if expr == 'choc' else 6.5
    s = ''
    for sx in (-1, 1):
        x = 23 * sx
        if blink > 0.8:
            s += f'<path d="M{x-15} 68 Q{x} 76 {x+15} 68" fill="none" stroke="{OL}" stroke-width="3.5" stroke-linecap="round"/>'
        else:
            ery = ry * (1 - blink)
            s += f'<ellipse cx="{x}" cy="{66 + (ry-ery)*0.6:.1f}" rx="16" ry="{ery:.1f}" {_st("#fff", 2.6)}/>'
            s += f'<circle cx="{x + look:.1f}" cy="{68 + pupil_dy + ly:.1f}" r="{min(pr, ery*0.6):.1f}" fill="{OL}"/>'
            s += f'<circle cx="{x + 2 + look:.1f}" cy="{65 + pupil_dy + ly:.1f}" r="1.8" fill="#fff"/>'
        # sourcils
        s += f'<g transform="translate(0 {-bw:.1f})">'
        if expr in ('triste', 'pleure'):
            s += f'<path d="M{x-11*sx} 38 Q{x} 37 {x+12*sx} 47" fill="none" stroke="{OL}" stroke-width="5.5" stroke-linecap="round"/>'
        elif expr == 'colere':
            s += f'<path d="M{x+12*sx} 38 L{x-12*sx} 46" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
        elif expr == 'choc':
            s += f'<path d="M{x-12*sx} 36 Q{x} 28 {x+12*sx} 35" fill="none" stroke="{OL}" stroke-width="5.5" stroke-linecap="round"/>'
        else:
            s += f'<path d="M{x-12*sx} 42 Q{x} 36 {x+12*sx} 41" fill="none" stroke="{OL}" stroke-width="5.5" stroke-linecap="round"/>'
        s += '</g>'
    mouth = {'triste': 'M-9 104 Q0 97 9 104', 'pleure': 'M-10 105 Q0 96 10 105',
             'sourire': 'M-12 99 Q0 112 12 99', 'joie': 'M-14 98 Q0 116 14 98', 'neutre': 'M-7 102 Q0 104 7 102',
             'colere': 'M-9 104 Q0 99 9 104', 'coupable': 'M-10 101 Q0 106 10 100'}
    if mo > 0.06:
        s += f'<ellipse cx="0" cy="{103 + mo*3:.1f}" rx="{7 + mo*3:.1f}" ry="{2 + mo*9:.1f}" {_st("#6b2f2f", 2.4)}/>'
        if mo > 0.4: s += f'<ellipse cx="0" cy="{105 + mo*8:.1f}" rx="{4 + mo*2:.1f}" ry="{1 + mo*2:.1f}" fill="#d9706f"/>'
    elif expr == 'choc':
        s += f'<ellipse cx="0" cy="104" rx="6" ry="8" {_st("#6b2f2f", 2.4)}/>'
    else:
        s += f'<path d="{mouth.get(expr, mouth["neutre"])}" fill="none" stroke="{OL}" stroke-width="3.2" stroke-linecap="round"/>'
    if expr in ('pleure', 'joie') or (expr == 'joie'):
        for sx in (-1, 1):
            s += f'<path d="M{23*sx+8*sx} 84 q{3*sx} 10 0 18 q-{4*sx} -6 0 -18z" fill="#8fd0ff" stroke="#4a9bd1" stroke-width="1.5"/>'
    return s

def head(c, expr='neutre', back=False, look=0, P=None):
    sk = c['skin']
    s = ''
    # oreilles
    for sx in (-1, 1):
        s += f'<ellipse cx="{58*sx}" cy="72" rx="11" ry="14" {_st(sk)}/>'
    if c.get('veil'):
        s += f'<path d="M-40 20 Q-90 160 -70 300 L70 300 Q90 160 40 20Z" fill="#ffffff" fill-opacity=".55" stroke="#c9d1da" stroke-width="2"/>'
    # cheveux arrière (queue de cheval)
    if c['hair_style'] == 'queue':
        sw = (P or {}).get('sway', 0)
        s += f'<g transform="rotate({sw:.1f} -40 60)"><path d="M-50 60 Q-70 140 -40 190 Q-20 150 -30 90Z" {_st(c["hair"])}/></g>'
        s += f'<g transform="rotate({sw:.1f} 40 50)"><path d="M40 50 Q75 120 55 175 Q35 130 35 80Z" {_st(c["hair"])}/></g>'
    s += f'<ellipse cx="0" cy="66" rx="58" ry="56" {_st(sk)}/>'
    if back:
        s += f'<path d="M-58 70 Q-62 4 0 4 Q62 4 58 70 Q40 110 0 112 Q-40 110 -58 70Z" {_st(c["hair"])}/>'
        return s
    # joues / taches de rousseur
    for sx in (-1, 1):
        for dx, dy in ((0, 0), (7, 4), (-6, 5)):
            s += f'<circle cx="{38*sx+dx}" cy="{90+dy}" r="1.7" fill="#c9805e" opacity=".7"/>'
    for sx in (-1, 1):
        s += f'<ellipse cx="{36*sx}" cy="94" rx="12" ry="7" fill="#f08a8a" opacity=".28"/>'
    s += eyes(expr, look, P)
    s += f'<ellipse cx="0" cy="86" rx="5.5" ry="4.5" fill="{SKIN_SH}"/>'
    hs = c['hair_style']; h = c['hair']
    if hs == 'frange':
        s += f'<path d="M-60 62 Q-66 4 2 2 Q66 2 60 58 Q52 36 36 30 Q20 44 -6 36 Q-20 46 -34 34 Q-50 40 -60 62Z" {_st(h)}/>'
        s += f'<path d="M-4 4 q10 -14 22 -10" fill="none" stroke="{OL}" stroke-width="3" stroke-linecap="round"/>'
        s += '<path d="M-40 22 Q-10 8 24 14" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="7" stroke-linecap="round"/>'
    elif hs == 'queue':
        s += f'<path d="M-62 78 Q-70 2 0 2 Q70 2 62 78 Q56 40 30 24 Q0 40 -34 26 Q-56 40 -62 78Z" {_st(h)}/>'
        s += '<path d="M-36 16 Q0 4 30 12" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="7" stroke-linecap="round"/>'
    elif hs == 'court':
        s += f'<path d="M-58 56 Q-60 6 0 6 Q60 6 58 56 Q52 30 0 26 Q-52 30 -58 56Z" {_st(h)}/>'
    elif hs == 'degarni':
        for sx in (-1, 1):
            s += f'<path d="M{56*sx} 80 Q{66*sx} 46 {44*sx} 30 Q{48*sx} 56 {46*sx} 80Z" {_st(h)}/>'
    if c.get('scarf'):   # foulard (traitement)
        s += f'<path d="M-62 70 Q-70 -2 0 -2 Q70 -2 62 70 Q56 34 0 30 Q-56 34 -62 70Z" {_st(c["scarf"])}/>'
        s += f'<path d="M-40 14 Q0 4 34 12" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="7" stroke-linecap="round"/>'
    if c.get('beard'):
        s += f'<path d="M-55 74 Q-52 122 0 124 Q52 122 55 74 Q46 104 26 110 Q0 116 -26 110 Q-46 104 -55 74Z" {_st(h, 2.4)}/>'
        s += f'<path d="M-15 97 Q0 91 15 97 Q8 100 0 98 Q-8 100 -15 97Z" fill="{h}"/>'
        s += f'<path d="M-8 106 Q0 109 8 106" fill="none" stroke="#fff" stroke-width="0" />'
    if c.get('beard') and not (P or {}).get('mouth', 0) > 0.06:
        s += f'<path d="M-8 104 Q0 108 8 104" fill="none" stroke="#c98b74" stroke-width="3.5" stroke-linecap="round"/>'
    if c.get('glasses'):
        for sx in (-1, 1):
            s += f'<circle cx="{23*sx}" cy="66" r="20" fill="none" stroke="#3a3a3a" stroke-width="3.5"/>'
        s += f'<path d="M-3 64 Q0 60 3 64" fill="none" stroke="#3a3a3a" stroke-width="3.5"/>'
    if c.get('old'):
        s += f'<path d="M-30 30 q10 -4 20 0 M10 28 q10 -4 20 0" fill="none" stroke="{SKIN_SH}" stroke-width="2.5"/>'
    return s

def body(c, back=False, arms='bas', P=None):
    P = P or {}
    t, ts, lg = c['top'], c['top_sh'], c['legs']
    s = ''
    # jambes
    if c.get('dress'):
        long_ = c.get('dress_long', False)
        bot = 345 if long_ else 290
        if not long_:
            for sx in (-1, 1):
                s += f'<path d="M{8*sx} 280 L{30*sx} 280 L{28*sx} 330 L{12*sx} 330Z" {_st(c["skin"])}/>'
                s += f'<path d="M{8*sx} 326 Q{8*sx} 342 {36*sx} 342 Q{40*sx} 330 {30*sx} 326Z" {_st(c["shoes"])}/>'
        s += f'<path d="M-46 200 Q-70 {bot-40} -78 {bot} Q0 {bot+14} 78 {bot} Q70 {bot-40} 46 200Z" {_st(c["legs"])}/>'
    for sx in ((-1, 1) if not c.get('dress') else ()):
        lift = P.get('leg_l' if sx < 0 else 'leg_r', 0)
        s += f'<g transform="translate(0 {-lift:.1f})">'
        s += f'<path d="M{6*sx} 232 L{40*sx} 232 L{38*sx} 318 L{10*sx} 318Z" {_st(lg)}/>'
        s += f'<path d="M{6*sx} 312 Q{6*sx} 340 {(26+18)*sx} 340 Q{(46+10)*sx} 340 {44*sx} 318 L{36*sx} 310Z" {_st(c["shoes"])}/>'
        s += f'<path d="M{12*sx} 335 L{48*sx} 335" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
        s += '</g>'
    # torse
    s += f'<path d="M-46 128 Q-54 130 -52 160 L-46 244 Q0 252 46 244 L52 160 Q54 130 46 128 Q0 118 -46 128Z" {_st(t)}/>'
    s += f'<path d="M20 132 Q40 190 42 244 Q46 244 46 244 L52 160 Q54 130 46 128Z" fill="{ts}" opacity=".6"/>'
    if c.get('coat') and not back:   # blouse blanche + stéthoscope
        s += f'<path d="M0 128 L0 246" stroke="#b9c3cc" stroke-width="3"/><path d="M-26 124 L0 160 L26 124" fill="#8fc7e8" stroke="{OL}" stroke-width="2.4"/>'
        s += f'<path d="M-20 130 Q-30 190 0 196 Q30 190 20 130" fill="none" stroke="#3a3d44" stroke-width="4"/><circle cx="0" cy="198" r="9" fill="#c9ccd2" stroke="{OL}" stroke-width="2.5"/>'
        s += f'<rect x="20" y="168" width="22" height="28" fill="#d9e0e6" stroke="{OL}" stroke-width="2"/><path d="M26 166 l0 10" stroke="#3f5a8a" stroke-width="4"/>'
    if c.get('vest'):   # gilet haute visibilité : bandes réfléchissantes
        for y in (186, 214):
            s += f'<path d="M-49 {y} L49 {y}" stroke="#d8dde3" stroke-width="10"/>'
        if not back:
            s += f'<path d="M0 128 L0 246" stroke="{OL}" stroke-width="2.4"/><path d="M-22 124 L0 150 L22 124" fill="#efe9dc" stroke="{OL}" stroke-width="2.4"/>'
    if c.get('belly') and not back:
        s += f'<path d="M-36 176 Q-40 250 0 252 Q42 250 38 176 Q0 168 -36 176Z" {_st(t)}/><path d="M18 184 Q34 214 22 244" fill="none" stroke="{ts}" stroke-width="5" opacity=".7"/>'
    if c.get('hood') and not back:
        s += f'<path d="M-34 124 Q0 150 34 124" fill="none" stroke="{OL}" stroke-width="3"/>'
        for sx in (-1, 1):
            s += f'<path d="M{10*sx} 140 L{12*sx} 176" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/>'
        s += f'<path d="M-26 206 L26 206 L22 232 L-22 232Z" fill="{ts}" stroke="{OL}" stroke-width="2.2"/>'
    if c.get('hood') and back:
        s += f'<path d="M-36 120 Q0 168 36 120 Q0 132 -36 120Z" {_st(ts)}/>'
    if c.get('suit') and not back:
        s += f'<path d="M-16 126 L0 176 L16 126Z" fill="#f4f4f4" stroke="{OL}" stroke-width="2.4"/>'
        s += f'<path d="M-4 134 L4 134 L8 172 L0 182 L-8 172Z" fill="#2a2f45" stroke="{OL}" stroke-width="2" transform="rotate(8 0 150)"/>'
        s += f'<path d="M-30 126 L-4 186 M30 126 L4 186" stroke="{OL}" stroke-width="2.6" fill="none"/>'
    if c['hair_style'] == 'queue' and not back:  # pull col rond, texture
        s += f'<path d="M-24 124 Q0 140 24 124" fill="none" stroke="{OL}" stroke-width="2.6"/>'
        for y in (170, 200):
            s += f'<path d="M-40 {y} L40 {y}" stroke="{ts}" stroke-width="3"/>'
    if c.get('old') and not back:
        s += f'<path d="M-10 126 L-6 244 M10 126 L6 244" stroke="{OL}" stroke-width="2.4"/>'
        for y in (160, 190, 220):
            s += f'<circle cx="0" cy="{y}" r="3" fill="{OL}"/>'
    # bras
    if arms == 'rig':
        import math
        for sx in (-1, 1):
            a, e = P.get('arm_l' if sx < 0 else 'arm_r', (12, 0))
            x0, y0 = 46 * sx, 138
            x1 = x0 + sx * 54 * math.sin(math.radians(a)); y1 = y0 + 54 * math.cos(math.radians(a))
            x2 = x1 + sx * 50 * math.sin(math.radians(a + e)); y2 = y1 + 50 * math.cos(math.radians(a + e))
            d = f'M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}'
            s += f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="29" stroke-linecap="round" stroke-linejoin="round"/>'
            s += f'<path d="{d}" fill="none" stroke="{t}" stroke-width="22.5" stroke-linecap="round" stroke-linejoin="round"/>'
            s += f'<circle cx="{x2 + sx*6*math.sin(math.radians(a+e)):.1f}" cy="{y2 + 6*math.cos(math.radians(a+e)):.1f}" r="12.5" {_st(c["skin"])}/>'
        arms = 'none'
    for sx in ((-1, 1) if arms != 'none' else ()):
        if arms == 'coeur':
            s += f'<path d="M{44*sx} 134 Q{64*sx} 170 {40*sx} 186 L{10*sx} 178 L{14*sx} 164 L{36*sx} 166 Q{40*sx} 156 {40*sx} 150Z" {_st(t)}/>'
            s += f'<circle cx="{10*sx}" cy="170" r="12" {_st(c["skin"])}/>'
            continue
        if arms == 'tend' and sx == 1:
            s += f'<path d="M44 132 L140 140 L140 162 L44 166Z" {_st(t)}/>'
            s += f'<circle cx="150" cy="151" r="13" {_st(c["skin"])}/>'
            continue
        if arms == 'mains_jointes':
            s += f'<path d="M{44*sx} 134 Q{64*sx} 190 {40*sx} 200 L{12*sx} 186 L{16*sx} 170 L{34*sx} 176 Q{40*sx} 160 {40*sx} 150Z" {_st(t)}/>'
            if sx == 1: s += f'<ellipse cx="0" cy="176" rx="18" ry="22" {_st(c["skin"])}/><path d="M0 158 L0 194" stroke="{OL}" stroke-width="2.5"/>'
            continue
        if arms == 'leve' and sx == 1:
            s += f'<path d="M44 138 Q78 120 92 86 L76 76 Q64 104 40 118Z" {_st(t)}/>'
            s += f'<circle cx="86" cy="76" r="13" {_st(c["skin"])}/>'
            continue
        s += f'<path d="M{44*sx} 134 Q{66*sx} 160 {64*sx} 222 L{46*sx} 222 Q{46*sx} 180 {40*sx} 160Z" {_st(t)}/>'
        s += f'<circle cx="{56*sx}" cy="230" r="12" {_st(c["skin"])}/>'
    if c.get('cane'):
        s += f'<path d="M58 228 L64 340" stroke="#7a4b2a" stroke-width="8" stroke-linecap="round"/>'
        s += f'<path d="M58 228 Q58 212 72 214" fill="none" stroke="#7a4b2a" stroke-width="8" stroke-linecap="round"/>'
    return s

def perso(name, x, y, scale=1.0, expr='neutre', back=False, arms='bas', flip=False, look=0, pose=None, **over):
    """pose (animation) : head (deg), bob (px), blink, mouth (0-1), lookY, arm_l/arm_r (épaule, coude en deg),
    leg_l/leg_r (levée en px), squash (étirement vertical)"""
    c = dict(CAST[name]); c.update(over)
    P = pose or {}
    if pose is not None and arms == 'bas': arms = 'rig'
    fx = -1 if flip else 1
    sq = P.get('squash', 1)
    hd = P.get('head', 0)
    sh = '' if P.get('noshadow') or over.get('noshadow') else f'<ellipse cx="{x}" cy="{y + 342*scale:.1f}" rx="{78*scale:.1f}" ry="{14*scale:.1f}" fill="#000" opacity=".22"/>'
    return (sh + f'<g transform="translate({x} {y + P.get("bob", 0)*scale:.1f}) scale({scale*fx} {scale*sq:.4f})">'
            + body(c, back, arms, P)
            + f'<g transform="rotate({hd:.2f} 0 122)">' + head(c, expr, back, look, P) + '</g></g>')
