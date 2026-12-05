"""Personnage de profil articulé (marche, bras), même style que perso.py. Regarde vers la droite (+x)."""
import math
from perso import CAST, OL, _st, SKIN_SH

def _dark(hexc, f=0.78):
    h = hexc.lstrip('#'); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return '#%02x%02x%02x' % (int(r*f), int(g*f), int(b*f))

def _limb(x0, y0, a1, a2, l1, l2, w, col, end_col, end_r, foot=False):
    """a1 : angle depuis la verticale (positif = vers l'avant), a2 : pli relatif"""
    x1 = x0 + l1 * math.sin(math.radians(a1)); y1 = y0 + l1 * math.cos(math.radians(a1))
    x2 = x1 + l2 * math.sin(math.radians(a1 + a2)); y2 = y1 + l2 * math.cos(math.radians(a1 + a2))
    d = f'M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}'
    s = (f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="{w+6.5}" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
    if foot:
        ang = (a1 + a2) * 0.35
        s += (f'<g transform="rotate({-ang:.1f} {x2:.1f} {y2:.1f})"><path d="M{x2-14:.1f} {y2-10:.1f} L{x2+10:.1f} {y2-12:.1f} '
              f'Q{x2+36:.1f} {y2-6:.1f} {x2+34:.1f} {y2+10:.1f} L{x2-16:.1f} {y2+10:.1f}Z" {_st(end_col)}/>'
              f'<path d="M{x2-14:.1f} {y2+7:.1f} L{x2+32:.1f} {y2+7:.1f}" stroke="#fff" stroke-width="4"/></g>')
    else:
        s += f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{end_r}" {_st(end_col)}/>'
    return s

def walk_pose(phase, amp=1.0):
    """pose de marche (phase en radians)"""
    s = math.sin(phase)
    return dict(thigh_f=28*s*amp, knee_f=max(0, -40*math.sin(phase+0.6))*amp,
                thigh_b=-28*s*amp, knee_b=max(0, 40*math.sin(phase+0.6))*amp,
                arm_f=(-24*s*amp, 18), arm_b=(24*s*amp, 18), bob=-5*abs(math.cos(phase))*amp)


def _ik(fx, fy, hx=0.0, hy=236.0, l1=50.0, l2=52.0):
    """angles (cuisse, pli du genou) pour poser le pied en (fx, fy) ; le genou plie vers l'avant"""
    dx, dy = fx - hx, fy - hy
    D = min(math.hypot(dx, dy), l1 + l2 - 0.1)
    phi = math.degrees(math.atan2(dx, dy))
    a = math.degrees(math.acos(max(-1, min(1, (l1*l1 + D*D - l2*l2) / (2*l1*D)))))
    b = math.degrees(math.acos(max(-1, min(1, (l2*l2 + D*D - l1*l1) / (2*l2*D)))))
    return phi + a, -(a + b)

def marche(d, scale, amp=1.0, run=False):
    """marche (ou course) sans glissement : d = distance parcourue à l'écran (px).
    Le pied d'appui reste fixe au sol pendant que le corps avance ; bras en balancier opposé."""
    SL, beta, lift, bobA = (70.0, 0.42, 34.0, 6.0) if run else (55.0, 0.6, 16.0, 2.5)
    cyc = 2 * SL * scale
    p = (d / cyc) % 1.0
    a = SL * beta                      # demi-course du pied pendant l'appui
    def foot(q):
        if q < beta:                   # appui : le pied recule sous le corps
            return a - 2 * a * q / beta, 0.0
        r = (q - beta) / (1 - beta)    # balancier : le pied passe devant en se levant
        e = 0.5 - 0.5 * math.cos(math.pi * r)
        return -a + 2 * a * e, lift * math.sin(math.pi * r)
    # le corps est le plus haut quand une jambe est à la verticale
    b = -bobA * math.cos(4 * math.pi * (p - beta / 2)) * amp
    bob = 4 + b
    P = {'bob': bob}
    for name, off in (('f', 0.0), ('b', 0.5)):
        fx, fl = foot((p + off) % 1.0)
        fx *= amp; fl *= amp
        th, kn = _ik(fx + (2 if name == 'f' else -2), 338 - fl - bob)
        P['thigh_' + name], P['knee_' + name] = th, kn
        P['_fx_' + name] = fx
    sw = 0.9 if run else 0.55
    P['arm_f'] = (-sw * P['_fx_f'] - (12 if run else 0), 18 + (50 if run else 8) + 0.3 * max(0, -P['_fx_f']))
    P['arm_b'] = (-sw * P['_fx_b'] - (12 if run else 0), 18 + (50 if run else 8) + 0.3 * max(0, -P['_fx_b']))
    P['head'] = (-4 if run else -1) * amp + 1.2 * math.sin(4 * math.pi * p) * amp
    return P

def head_profil(c, expr, P):
    sk = c['skin']; h = c['hair']; hs = c['hair_style']
    blink = P.get('blink', 0); mo = P.get('mouth', 0); look = P.get('look', 0)
    s = ''
    if hs == 'queue':
        s += f'<g transform="rotate({P.get("sway", 0):.1f} -40 50)"><path d="M-40 50 Q-90 110 -60 190 Q-40 140 -30 80Z" {_st(h)}/></g>'
    s += f'<ellipse cx="2" cy="66" rx="57" ry="56" {_st(sk)}/>'
    s += f'<path d="M54 74 Q68 84 56 92" {_st(sk, 3)}/>'  # nez
    s += f'<ellipse cx="-16" cy="76" rx="10" ry="13" {_st(sk)}/><path d="M-13 70 Q-20 76 -13 84" fill="none" stroke="{SKIN_SH}" stroke-width="3"/>'  # oreille
    s += f'<ellipse cx="28" cy="94" rx="12" ry="7" fill="#f08a8a" opacity=".28"/>'
    for dx, dy in ((0, 0), (7, 4), (-5, 6)):
        s += f'<circle cx="{26+dx}" cy="{90+dy}" r="1.7" fill="#c9805e" opacity=".7"/>'
    # oeil
    if blink > 0.8:
        s += f'<path d="M22 68 Q34 76 46 68" fill="none" stroke="{OL}" stroke-width="3.5" stroke-linecap="round"/>'
    else:
        ery = 19 * (1 - blink)
        s += f'<ellipse cx="34" cy="{66 + (19-ery)*0.6:.1f}" rx="13" ry="{ery:.1f}" {_st("#fff", 2.6)}/>'
        s += f'<circle cx="{40+look:.1f}" cy="68" r="{min(6.5, ery*0.6):.1f}" fill="{OL}"/>'
    brow = {'colere': 'M22 38 L46 46', 'triste': 'M22 46 Q34 36 46 40', 'pleure': 'M22 46 Q34 36 46 40'}.get(expr, 'M22 42 Q34 35 46 41')
    s += f'<path d="{brow}" fill="none" stroke="{OL}" stroke-width="5.5" stroke-linecap="round"/>'
    if mo > 0.06:
        s += f'<ellipse cx="40" cy="104" rx="{5+mo*2:.1f}" ry="{2+mo*8:.1f}" {_st("#6b2f2f", 2.4)}/>'
    else:
        m = {'triste': 'M32 106 Q40 100 48 106', 'colere': 'M32 106 Q40 102 48 106', 'sourire': 'M30 100 Q40 110 50 100'}.get(expr, 'M32 104 Q40 106 48 103')
        s += f'<path d="{m}" fill="none" stroke="{OL}" stroke-width="3.2" stroke-linecap="round"/>'
    if expr == 'pleure':
        s += f'<path d="M38 84 q3 10 0 18 q-4 -6 0 -18z" fill="#8fd0ff" stroke="#4a9bd1" stroke-width="1.5"/>'
    if hs == 'frange':
        s += f'<path d="M-30 104 Q-62 96 -56 54 Q-50 4 8 4 Q60 4 60 50 Q52 34 40 34 Q30 44 16 36 Q6 44 -4 40 Q-6 56 -26 58 Q-34 74 -30 104Z" {_st(h)}/>'
        s += f'<path d="M6 6 q10 -14 22 -10" fill="none" stroke="{OL}" stroke-width="3" stroke-linecap="round"/>'
    elif hs == 'court':
        s += f'<path d="M-32 100 Q-60 92 -56 54 Q-52 8 4 8 Q56 8 58 48 Q46 28 20 28 Q-2 30 -8 52 Q-30 56 -32 100Z" {_st(h)}/>'
    elif hs == 'queue':
        s += f'<path d="M-34 110 Q-64 100 -58 54 Q-54 2 6 2 Q62 4 60 52 Q48 30 24 28 Q4 40 -4 36 Q-8 60 -30 62 Q-36 84 -34 110Z" {_st(h)}/>'
    elif hs == 'degarni':
        s += f'<path d="M-50 92 Q-62 50 -36 30 Q-30 60 -26 92Z" {_st(h)}/>'
    if c.get('beard'):
        s += f'<path d="M-6 92 Q-2 124 30 124 Q56 122 58 96 Q50 110 36 108 Q20 106 14 96 Q4 98 -6 92Z" {_st(h, 2.4)}/>'
        s += f'<path d="M34 96 Q46 92 56 96" stroke="{h}" stroke-width="6" stroke-linecap="round"/>'
    if c.get('glasses'):
        s += f'<circle cx="36" cy="66" r="19" fill="none" stroke="#3a3a3a" stroke-width="3.5"/><path d="M17 64 L-6 66" stroke="#3a3a3a" stroke-width="3"/>'
    return s

def perso_profil(name, x, y, scale=1.0, expr='neutre', facing=1, pose=None, **over):
    c = dict(CAST[name]); c.update(over); P = pose or {}
    t, lg, sh = c['top'], c['legs'], c['shoes']
    tf, ta = P.get('thigh_f', 0), P.get('knee_f', 0)
    tb, tbk = P.get('thigh_b', 0), P.get('knee_b', 0)
    af, ab = P.get('arm_f', (6, 12)), P.get('arm_b', (-6, 12))
    s = f'<ellipse cx="{x:.1f}" cy="{y + 342*scale:.1f}" rx="{70*scale:.1f}" ry="{13*scale:.1f}" fill="#000" opacity=".22"/>'
    s += f'<g transform="translate({x:.1f} {y + P.get("bob", 0)*scale:.1f}) scale({scale*facing:.4f} {scale:.4f})">'
    # membres arrière (plus sombres)
    s += _limb(-4, 236, tb, tbk, 50, 52, 30, _dark(lg), _dark(sh), 0, foot=True)
    s += _limb(-2, 140, ab[0], ab[1], 52, 50, 22, _dark(t), _dark(c['skin'], .9), 12)
    # torse
    s += f'<path d="M-34 128 Q-40 132 -38 170 L-34 248 Q0 256 34 248 L38 170 Q40 132 30 126 Q0 118 -34 128Z" {_st(t)}/>'
    if c.get('hood'):
        s += f'<path d="M-30 124 Q-44 150 -26 166" fill="none" stroke="{OL}" stroke-width="3"/>'
        s += f'<path d="M24 140 L28 176" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/>'
        s += f'<path d="M8 206 L36 206 L34 234 L8 234Z" fill="{c["top_sh"]}" stroke="{OL}" stroke-width="2.2"/>'
    if c.get('vest'):
        for yy in (186, 214):
            s += f'<path d="M-37 {yy} L37 {yy}" stroke="#d8dde3" stroke-width="10"/>'
    if c.get('belly'):
        s += f'<path d="M20 170 Q62 210 30 250 L20 250Z" {_st(t)}/>'
    if c.get('suit'):
        s += f'<path d="M18 126 L36 132 L30 180Z" fill="#f4f4f4" stroke="{OL}" stroke-width="2.4"/><path d="M28 136 L36 176" stroke="#2a2f45" stroke-width="8"/>'
    s += _limb(4, 236, tf, ta, 50, 52, 30, lg, sh, 0, foot=True)
    s += f'<g transform="rotate({P.get("head", 0):.2f} 0 122)">' + head_profil(c, expr, P) + '</g>'
    s += _limb(2, 140, af[0], af[1], 52, 50, 22, t, c['skin'], 12.5)
    return s + '</g>'
