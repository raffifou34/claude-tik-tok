"""« Le lac gelé » animée en entier (~41 s de voix + outro avec cases et appel à l'action). Pas de musique.
usage: python3 anim_lac.py sortie.mp4 dossier_travail [t_debut t_fin]
       PLANCHE=1 python3 anim_lac.py planche.jpg dossier_travail      (16 images clés)
       AUDIO_SEUL=1 python3 anim_lac.py sortie.mp4 dossier_travail    (refaire seulement le son)
Les instants clés sont dans K (à recaler sur words.json après l'alignement de la voix)."""
import sys, os, math, json, subprocess, wave, base64
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
from perso import perso, OL
from profil import perso_profil, marche
from decor import wall, baseboard, planks, tiles, rug, plant, picture, window_night, curtains, wardrobe, shelf_books, shadow, candle
import scenes as S

P = os.path.join(HERE, '..', '..', 'projects', 'lac')
VOICE_FILE, WORDS_FILE = 'voice.mp3', 'words.json'

class _NoVoice:
    """avant la vraie voix (planche) : bouche qui bouge un peu"""
    def mouth(self, t): return 0.35 + 0.35 * math.sin(t * 23)
VOICE = Voice(os.path.join(P, VOICE_FILE)) if os.path.exists(os.path.join(P, VOICE_FILE)) else _NoVoice()

# ---------------------------------------------------------------- instants clés (s)
K = dict(
    lac=0.0, branche=3.0, promesse=6.4, quote=8.2, quote_end=10.8, mais=11.2, deux=13.2, sur=14.4,
    cri=17.0, mere=19.6, frere=22.3, perdre=25.0, ami=27.6, seul=30.2, final=33.8, turn=36.4, q_end=38.8, cases=39.0, cta=39.4, end=42.5)
END = K['end']
SFX = []


def st(f, sw=4): return f'fill="{f}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round"'
GRIS = ('<filter id="gris"><feColorMatrix type="saturate" values="0.15"/></filter>'
        '<filter id="sepia"><feColorMatrix type="matrix" values=".55 .35 .12 0 0  .45 .45 .1 0 0  .32 .3 .3 0 0  0 0 0 1 0"/></filter>'
        '<radialGradient id="vigS" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#2a1a0a" stop-opacity="0"/><stop offset="1" stop-color="#2a1a0a" stop-opacity=".6"/></radialGradient>')
DEFS = S.DEFS.replace('</defs>', GRIS + '</defs>')
_FB = None
def font():
    global _FB
    if _FB is None:
        _FB = base64.b64encode(open(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'), 'rb').read()).decode()
    return f'<style>@font-face{{font-family:MX;src:url(data:font/ttf;base64,{_FB})}}</style>'
def txt(x, y, t, size, fill='#fff', anchor='middle', extra=''):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="MX" font-size="{size}" fill="{fill}" {extra}>{t}</text>'
def gris(svg, g):
    if g <= 0: return svg
    return f'<g filter="url(#gris)">{svg}</g>' if g >= 1 else svg + f'<g filter="url(#gris)" opacity="{g:.3f}">{svg}</g>'
def talk(T, a, b): return VOICE.mouth(T) if a < T < b else 0

# ---------------------------------------------------------------- éléments communs : l'hiver, le lac gelé
def flocons(t, n=70, op=.9):
    s = ''
    for k in range(n):
        p = (t * (0.08 + (k % 5) * 0.015) + k * 0.0731) % 1
        x = (k * 173) % 1700 - 300 + 30 * math.sin(t * 1.3 + k)
        y = -300 + p * 2400
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{3 + k % 4}" fill="#fff" opacity="{op*(0.5 + 0.1*(k%5)):.2f}"/>'
    return s

def sapin(x, y, sc=1.0, c='#2f5a4a'):
    s = f'<g transform="translate({x} {y}) scale({sc})"><rect x="-12" y="-40" width="24" height="60" fill="#5a3a26"/>'
    for k, (w, h) in enumerate(((120, 120), (95, 110), (70, 100))):
        yy = -40 - k * 70
        s += f'<path d="M{-w} {yy} L0 {yy-h} L{w} {yy}Z" {st(c,3)}/><path d="M{-w+10} {yy} Q0 {yy-26} {w-10} {yy} L{w*.6} {yy-18} L0 {yy-30} L{-w*.6} {yy-18}Z" fill="#fff"/>'
    return s + '</g>'

def hiver(t, y_lac=1060):
    s = f'<defs><linearGradient id="ciel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6d7fa8"/><stop offset=".7" stop-color="#d9a9b4"/><stop offset="1" stop-color="#f3d2b8"/></linearGradient></defs>'
    s += f'<rect x="-600" y="-400" width="2300" height="{y_lac+400}" fill="url(#ciel)"/><circle cx="820" cy="{y_lac-330}" r="70" fill="#ffe2c4" opacity=".8"/>'
    s += f'<path d="M-600 {y_lac-200} Q-200 {y_lac-420} 200 {y_lac-240} T900 {y_lac-300} T1700 {y_lac-220} L1700 {y_lac} L-600 {y_lac}Z" fill="#e6ecf5" stroke="#b9c4d8" stroke-width="4"/>'
    for k in range(9): s += sapin(-500 + k * 260 + (k % 2) * 60, y_lac - 40 + (k % 3) * 10, 0.7 + (k % 3) * 0.15)
    # la glace
    s += f'<rect x="-600" y="{y_lac}" width="2300" height="1400" fill="#bfe0ee"/>'
    for k in range(10):
        s += f'<path d="M{-500 + k*230} {y_lac + 60 + (k%4)*120} l{120 + (k%3)*40} -10" stroke="#fff" stroke-width="{6 + k%3*2}" stroke-linecap="round" opacity=".8"/>'
    return s

def trou(x, y, w=260, t=0.0):
    pts = []
    for k in range(18):
        a = k / 18 * 2 * math.pi; r = 1 + 0.12 * math.sin(k * 2.7)
        pts.append(f'{x + w * r * math.cos(a):.0f},{y + w * 0.32 * r * math.sin(a):.0f}')
    s = f'<polygon points="{" ".join(pts)}" fill="#1d3550" stroke="#ffffff" stroke-width="10" stroke-linejoin="round"/>'
    for k in range(3):
        p = (t * 0.7 + k / 3) % 1
        s += f'<ellipse cx="{x}" cy="{y + 10}" rx="{w*0.3 + p*w*0.55:.0f}" ry="{(w*0.3 + p*w*0.55)*0.28:.0f}" fill="none" stroke="#7fb5dc" stroke-width="4" opacity="{(1-p)*.8:.2f}"/>'
    return s

def noye(name, x, y, sc, t, cri=0.0, k=0, **over):
    """enfant dans l'eau jusqu'aux épaules, bras qui battent"""
    fl = math.sin(t * 9 + k)
    bob = 10 * math.sin(t * 4 + k)
    p = perso(name, x, y - 150 * sc + bob, sc, expr='choc' if cri < .5 else 'pleure', look=-6 + 4 * math.sin(t * 2 + k),
              pose=dict(blink=0, mouth=cri * (0.5 + 0.5 * abs(math.sin(t * 12))), head=8 * math.sin(t * 5 + k), arm_l=(150 + 20 * fl, 40 * fl), arm_r=(150 - 20 * fl, -40 * fl), noshadow=True), **over)
    return f'<clipPath id="eau{k}"><rect x="{x-400}" y="{y-1200}" width="800" height="{1200 + 6}"/></clipPath><g clip-path="url(#eau{k})">{p}</g>' + \
           f'<ellipse cx="{x}" cy="{y+4}" rx="{90*sc:.0f}" ry="{18*sc:.0f}" fill="none" stroke="#bfe3f5" stroke-width="5" opacity=".9"/>'

def branche(x, y, rot, L=520, sc=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc})"><path d="M0 0 L{L} -10" stroke="{OL}" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="M0 0 L{L} -10" stroke="#8a5a3c" stroke-width="22" stroke-linecap="round"/><path d="M{L*.4:.0f} -4 l60 -50 M{L*.7:.0f} -7 l50 40" stroke="#8a5a3c" stroke-width="12" stroke-linecap="round"/></g>')

PETIT = dict(top='#3f8fd9', top_sh='#2f74b8', legs='#2f3a4a')            # ton petit frère (bonnet bleu)
AMI = dict(top='#e5484d', top_sh='#c43237', legs='#2f3a4a', hair='#1f1a1a')  # son meilleur ami (anorak rouge)

# ---------------------------------------------------------------- 1. passés à travers la glace (0 - 6.4)
def s_lac(T):
    u = T - K['lac']
    s = hiver(u)
    s += trou(380, 1500, 220, u) + noye('frere', 380, 1500, 1.15, u, 0, 0, **PETIT)
    s += trou(760, 1300, 180, u + .5) + noye('frere', 760, 1300, 1.0, u, seg(u, 1.0, 1.3), 1, **AMI)
    # fissures qui s'étendent
    c = seg(u, 0, 1.2)
    s += f'<path d="M380 1500 L{380+180*c:.0f} {1500-120*c:.0f} L{380+300*c:.0f} {1500-130*c:.0f} M380 1500 L{380-200*c:.0f} {1500+80*c:.0f}" stroke="#fff" stroke-width="6" fill="none"/>'
    # toi, qui arrives en courant sur la berge avec la branche
    hx = keys(u, [(0, 1500.0), (2.6, 1000.0)])
    if u < 2.7:
        s += perso_profil('heros', hx, 760, 1.6, expr='choc', facing=-1, pose=marche(1500 - hx, 1.6, amp=1 - seg(u, 2.4, 2.7), run=True))
    else:
        s += perso('heros', 1000, 760, 1.6, expr='choc', look=-12, pose=dict(blink=0, head=-6 + 3 * math.sin(u * 3), bob=2 * math.sin(u * 6), arm_l=(40, 60), arm_r=(60, 60)))
    s += branche(hx + 40, 1090, -150 + 6 * math.sin(u * 3), 380, 1)
    s += flocons(u)
    cx, cy, z = keys(u, [(0, (560.0, 1350.0, 2.0)), (0.7, (560.0, 1200.0, 1.0)), (2.8, (700.0, 1150.0, 1.05)), (K['branche'] - K['lac'], (880.0, 1060.0, 1.4)), (6.6, (900.0, 1080.0, 1.55))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 2. ce matin, la promesse à maman (6.4 - 11.2)
def entree(t):
    s = wall(-500, -300, 2100, 1800, '#e9d2b0', '#d8bc94', stripes='#f1dfc4')
    s += planks(-500, 1450, 2100, 600, '#9a6e4c', '#83593a') + baseboard(-500, 1440, 2100)
    s += f'<rect x="760" y="420" width="400" height="1030" fill="#dfeaf4"/>' + f'<g opacity=".8">{flocons(t, 25)}</g>'.replace('cx="', 'cx="') 
    s += f'<rect x="760" y="420" width="400" height="1030" fill="none" stroke="#f4efe6" stroke-width="26"/>'
    s += f'<path d="M760 420 L640 470 L640 1490 L760 1450Z" {st("#a26c48",4)}/>'   # porte ouverte
    s += f'<rect x="-420" y="560" width="400" height="20" {st("#8a5a3c",3)}/>' + ''.join(f'<path d="M{-390+k*120} 580 q-24 140 10 230 l70 0 q24 -100 0 -230z" fill="{c}" stroke="{OL}" stroke-width="3"/>' for k, c in enumerate(('#3f8fd9', '#7b4bb7', '#d98a9a')))
    s += picture(80, 380, 180, 140) + plant(500, 1450, 0.9, t=t)
    s += f'<rect x="-460" y="1330" width="260" height="120" {st("#6b4630",3)}/>' + ''.join(f'<ellipse cx="{-410+k*80}" cy="1325" rx="34" ry="14" fill="{c}" stroke="{OL}" stroke-width="3"/>' for k, c in enumerate(('#d6363b', '#3f8fd9', '#555')))
    return s

def s_promesse(T):
    u = T - K['promesse']
    s = entree(u)
    hug = seg(T, K['promesse'] + .3, K['promesse'] + .9)
    qt = talk(T, K['quote'], K['quote_end'])
    s += perso('maman', 420, 800, 1.95, expr='triste' if qt == 0 else 'neutre', look=12, pose=dict(blink=blink(u, .5), mouth=qt, head=lerp(0, 8, hug) + 2 * math.sin(u * 1.3),
               bob=1.2 * math.sin(u * 1.4), arm_r=(lerp(14, 80, hug), lerp(6, 70, hug)), arm_l=(14, 6)))
    s += perso('heros', 680, 800, 1.95, expr='sourire', look=-12, pose=dict(blink=blink(u, 1.2), head=-4, bob=1.2 * math.sin(u * 1.7), arm_l=(lerp(14, 60, hug), lerp(6, 60, hug)), arm_r=(14, 6)))
    # le petit frère dehors, bonnet bleu, qui attend avec sa luge
    s += perso('frere', 960, 1050, 1.15, expr='joie', look=-10, pose=dict(blink=blink(u, .2), head=4 * math.sin(u * 4), bob=3 * abs(math.sin(u * 5)), arm_l=(150, 20), arm_r=(20, 10)), **PETIT)
    s += f'<path d="M880 1440 L1080 1440 q30 0 30 -30" fill="none" stroke="#d6363b" stroke-width="12"/><rect x="900" y="1400" width="170" height="24" rx="8" {st("#d6363b",3)}/>'
    cx, cy, z = keys(T, [(K['promesse'], (620.0, 1000.0, 1.0)), (K['quote'] - .2, (560.0, 980.0, 1.1)), (K['quote'] + .4, (480.0, 860.0, 1.5)), (K['mais'] + .2, (470.0, 850.0, 1.6))])
    return f'<g filter="url(#sepia)">' + camera(s, cx, cy, z) + '</g><rect width="1080" height="1920" fill="#ffb060" opacity=".10"/><rect width="1080" height="1920" fill="url(#vigS)"/>'

# ---------------------------------------------------------------- 3. vue du ciel : 6 mètres / 2 mètres (11.2 - 17.0)
def s_carte(T):
    u = T - K['mais']
    s = f'<rect x="-600" y="-400" width="2300" height="2800" fill="#eef3f8"/>'
    s += f'<path d="M-200 300 Q300 120 800 260 Q1300 380 1250 900 Q1200 1500 700 1650 Q200 1780 -100 1400 Q-400 1000 -200 300Z" fill="#bfe0ee" stroke="#ffffff" stroke-width="14"/>'
    for k in range(14):
        s += sapin(-420 + (k * 211) % 1800, -200 + (k * 397) % 2400 if (k * 397) % 2400 < 200 or (k * 397) % 2400 > 1750 else -260 + (k % 3) * 80, 0.5)
    for k in range(8): s += f'<path d="M{(k*163)%900} {500 + (k*211)%900} l90 -14" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".8"/>'
    HERO = (540, 1640); FR = (420, 900); AM = (700, 1340)
    def tete(x, y, cheveux, bonnet, t, k):
        ss = trou(x, y, 140, t)
        r = 52 + 3 * math.sin(t * 4 + k)
        ss += f'<circle cx="{x}" cy="{y}" r="{r:.0f}" fill="{bonnet}" stroke="{OL}" stroke-width="4"/><circle cx="{x}" cy="{y}" r="{r*.45:.0f}" fill="{cheveux}"/>'
        for sx in (-1, 1):
            a = t * 8 + k + sx
            ss += f'<path d="M{x+sx*45} {y} l{sx*60*math.cos(a):.0f} {-40 + 30*math.sin(a):.0f}" stroke="{OL}" stroke-width="22" stroke-linecap="round"/>'
        return ss
    s += tete(*FR, '#5a3520', '#3f8fd9', u, 0) + tete(*AM, '#1f1a1a', '#e5484d', u, 1)
    s += f'<circle cx="{HERO[0]}" cy="{HERO[1]}" r="46" fill="#7b4bb7" stroke="{OL}" stroke-width="5"/><circle cx="{HERO[0]}" cy="{HERO[1]}" r="24" fill="#7a4a2a"/>'
    s += branche(HERO[0] - 10, HERO[1] - 30, -78, 160, 1)
    # lignes de distance
    for (tx, ty), lab, col, t0 in ((FR, '6 m', '#d9483b', K['mais'] + .2), (AM, '2 m', '#3fae5a', K['deux'])):
        g = seg(T, t0, t0 + .6)
        if g <= 0: continue
        ex, ey = lerp(HERO[0], tx, g), lerp(HERO[1], ty, g)
        s += f'<path d="M{HERO[0]} {HERO[1]-50} L{ex:.0f} {ey:.0f}" stroke="{col}" stroke-width="12" stroke-dasharray="30 20" stroke-linecap="round"/>'
        mx, my = (HERO[0] + tx) / 2, (HERO[1] + ty) / 2
        pop = seg(T, t0 + .4, t0 + .7)
        s += f'<g transform="translate({mx + (-110 if lab == "6 m" else 110):.0f} {my:.0f}) scale({pop + .2*math.sin(math.pi*pop):.2f})"><rect x="-90" y="-50" width="180" height="100" rx="24" fill="{col}" stroke="#fff" stroke-width="6"/>' + txt(0, 20, lab, 60, '#fff') + '</g>'
    # « sûr » / « peut-être »
    o = seg(T, K['sur'], K['sur'] + .3)
    if o > 0:
        s += f'<g opacity="{o:.2f}"><circle cx="{AM[0]}" cy="{AM[1]}" r="110" fill="none" stroke="#3fae5a" stroke-width="10"/></g>'
        q = seg(T, K['sur'] + 1.4, K['sur'] + 1.7)
        s += f'<g opacity="{q:.2f}" transform="translate({FR[0]} {FR[1]-150})">' + txt(0, 30, '?', 160, '#d9483b', 'middle', f'stroke="#fff" stroke-width="8" paint-order="stroke"') + '</g>'
    s += flocons(u, 40, .7)
    cx, cy, z = keys(T, [(K['mais'], (540.0, 1300.0, 1.4)), (K['mais'] + .8, (540.0, 1200.0, 1.0)), (K['sur'], (580.0, 1220.0, 1.05)), (K['sur'] + 1.2, (620.0, 1300.0, 1.3)), (K['cri'] + .2, (460.0, 1000.0, 1.3))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 4. l'ami crie ton prénom ; sa mère l'élève seule (17.0 - 22.3)
def s_cri(T):
    u = T - K['cri']
    s = hiver(u + 3, 700)
    s += trou(540, 1300, 300, u) + noye('frere', 540, 1300, 1.7, u, 1.0 if T < K['mere'] else 0.4, 2, **AMI)
    s += flocons(u)
    # sa mère, seule à la fenêtre, qui l'attend (encart)
    m = seg(T, K['mere'], K['mere'] + .5)
    if m > 0:
        s2 = f'<rect x="-200" y="-260" width="400" height="520" fill="#2a3150"/><rect x="-170" y="-230" width="340" height="460" fill="#ffd27a"/>'
        s2 += perso('maman', 0, -150, 0.9, expr='neutre', look=0, hair='#3a2a20', top='#5a7a9a', top_sh='#4a6888', pose=dict(blink=blink(u, .4), head=-4 + 2 * math.sin(u), noshadow=True, arm_l=(60, 120), arm_r=(60, 120)))
        s2 += f'<path d="M0 -230 L0 230 M-170 0 L170 0" stroke="#f4efe6" stroke-width="12"/><rect x="-170" y="-230" width="340" height="460" fill="none" stroke="#f4efe6" stroke-width="16"/>'
        s2 += f'<rect x="-210" y="230" width="420" height="30" {st("#f4efe6",3)}/>' + txt(0, 330, 'FILS UNIQUE', 46, '#fff', 'middle', f'stroke="{OL}" stroke-width="3" paint-order="stroke"')
        s += f'<g transform="translate(540 560) scale({lerp(.7, 1.25, m):.2f})" opacity="{m:.2f}"><rect x="-230" y="-290" width="460" height="660" rx="24" fill="#fff" stroke="{OL}" stroke-width="6"/>{s2}</g>'
    cx, cy, z = keys(T, [(K['cri'], (540.0, 1150.0, 1.5)), (K['mere'] - .3, (540.0, 1080.0, 1.3)), (K['mere'] + .3, (540.0, 900.0, 1.0)), (K['frere'] + .2, (540.0, 900.0, 1.06))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 5. si tu vas vers ton frère (22.3 - 27.6)
def s_vers_frere(T):
    u = T - K['frere']
    s = hiver(u + 6, 600)
    s += trou(300, 1150, 200, u) + noye('frere', 300, 1150, 1.1, u, .3, 3, **PETIT)
    gone = seg(T, K['perdre'] - .2, K['perdre'] + 1.2)
    s += trou(860, 1500, 180, u + .4)
    if gone < 1:
        s += f'<g transform="translate(0 {gone*260:.0f})" opacity="{1-gone:.2f}">' + noye('frere', 860, 1500 - gone * 260, 1.0, u, .8, 4, **AMI) + '</g>'
    # toi, à plat ventre sur la glace qui craque, la branche tendue vers ton frère
    cr = keys(u, [(0, 760.0), (2.5, 560.0)])
    s += f'<g transform="translate({cr:.0f} 1320) rotate(-90)">' + perso('heros', 0, -170, 1.1, expr='choc', look=-8, pose=dict(blink=0, head=4 * math.sin(u * 3), arm_l=(170, 10 * math.sin(u * 4)), arm_r=(170, -10 * math.sin(u * 4)), noshadow=True)) + '</g>'
    s += branche(cr - 240, 1310, -180 + 4 * math.sin(u * 3), 300, 1)
    c = seg(T, K['frere'] + 1.0, K['perdre'])
    s += f'<path d="M{cr:.0f} 1340 L{cr+120*c:.0f} {1340+90*c:.0f} L{cr+60*c:.0f} {1340+200*c:.0f} M{cr:.0f} 1340 L{cr-180*c:.0f} {1340+60*c:.0f} L{cr-260*c:.0f} {1340+160*c:.0f}" stroke="#fff" stroke-width="7" fill="none"/>'
    s += flocons(u)
    cx, cy, z = keys(T, [(K['frere'], (560.0, 1200.0, 1.05)), (K['perdre'] - .4, (480.0, 1260.0, 1.2)), (K['perdre'] + .4, (800.0, 1400.0, 1.45)), (K['ami'] + .2, (820.0, 1420.0, 1.5))])
    return gris(camera(s, cx, cy, z), seg(T, K['perdre'], K['perdre'] + .6))

# ---------------------------------------------------------------- 6. si tu sauves son ami (27.6 - 33.8)
def s_sauve_ami(T):
    u = T - K['ami']
    if T < K['seul']:
        # sa mère le serre dans ses bras, enroulé dans ta veste
        s = hiver(u + 9, 700)
        hug = seg(u, 0.2, 0.8)
        s += perso('maman', 380, 760, 1.85, expr='pleure', look=10, hair='#3a2a20', top='#5a7a9a', top_sh='#4a6888', pose=dict(blink=blink(u, .5), head=lerp(0, 10, hug), bob=2 * math.sin(u * 6), arm_r=(lerp(14, 85, hug), lerp(6, 80, hug)), arm_l=(14, 6)))
        s += perso('frere', 600, 1000, 1.25, expr='pleure', look=-10, pose=dict(blink=blink(u, .2), head=-6, bob=2 * math.sin(u * 9), arm_l=(lerp(14, 70, hug), lerp(6, 60, hug)), arm_r=(14, 6)), **AMI)
        s += f'<path d="M520 1150 q80 -40 160 0 l10 260 q-90 30 -180 0z" fill="#7b4bb7" stroke="{OL}" stroke-width="4"/>'   # ta veste violette sur ses épaules
        s += perso('heros', 900, 760, 1.85, expr='triste', look=-12, hood=False, top='#efefef', top_sh='#d8d8d8', pose=dict(blink=blink(u, 1.0), head=-10, lookY=8, bob=1.2 * math.sin(u * 1.7), arm_l=(14, 6), arm_r=(14, 6)))
        s += flocons(u)
        cx, cy, z = keys(T, [(K['ami'], (540.0, 1080.0, 1.0)), (K['seul'], (600.0, 1060.0, 1.15))])
        return camera(s, cx, cy, z)
    # tu rentres seul, maman t'attend sur le pas de la porte
    v = T - K['seul']
    s = hiver(v + 12, 900)
    s += f'<rect x="560" y="300" width="700" height="760" {st("#c98a54",5)}/><path d="M520 320 L910 60 L1300 320Z" {st("#8a4a3c",5)}/><path d="M540 300 L910 40 L1280 300" fill="none" stroke="#fff" stroke-width="22"/>'
    s += f'<rect x="700" y="640" width="200" height="420" fill="#ffd27a" stroke="{OL}" stroke-width="5"/><rect x="980" y="480" width="180" height="160" fill="#ffd27a" stroke="{OL}" stroke-width="5"/>'
    s += perso('maman', 800, 700, 1.0, expr='neutre' if v < 1.2 else 'choc', look=-10, pose=dict(blink=blink(v, .3), head=-4, noshadow=True))
    hx = keys(v, [(0, 0.0), (3.0, 420.0)])
    s += perso_profil('heros', 60 + hx, 900, 1.5, expr='triste', facing=1, hood=False, top='#efefef', top_sh='#d8d8d8', pose=marche(hx, 1.5, amp=0.7))
    s += flocons(v)
    cx, cy, z = keys(v, [(0, (480.0, 1100.0, 1.05)), (3.6, (620.0, 1060.0, 1.2))])
    return gris(camera(s, cx, cy, z), seg(T, K['seul'] + 1.0, K['seul'] + 1.6))

# ---------------------------------------------------------------- 7. au bord de ce lac + outro
HX = 560
def s_final(T):
    u = T - K['final']
    s = hiver(u + 15, 1000)
    s += trou(300, 1300, 160, u) + noye('frere', 300, 1300, 0.8, u, .5, 5, **PETIT)
    s += trou(820, 1180, 140, u + .4) + noye('frere', 820, 1180, 0.7, u, .5, 6, **AMI)
    s += f'<path d="M-600 1500 Q540 1420 1700 1520 L1700 2400 L-600 2400Z" fill="#f4f8fc" stroke="#cfdbe8" stroke-width="6"/>'   # berge enneigée
    if T < K['turn']:
        s += perso('heros', HX, 900, 2.0, back=True, pose=dict(head=keys(u, [(0, -8.0), (0.9, 8.0), (1.8, -6.0)]), bob=1.5 * math.sin(u * 2.2), arm_l=(10, 4), arm_r=(30, 30)))
        s += branche(HX + 60, 1300, -10, 420, 1)
    elif T < K['turn'] + .2:
        sq = 1 - 0.9 * seg(T, K['turn'], K['turn'] + .2)
        s += f'<g transform="translate({HX} 0) scale({sq:.3f} 1) translate(-{HX} 0)">' + perso('heros', HX, 900, 2.0, back=True, pose=dict(arm_l=(10, 4), arm_r=(10, 4))) + '</g>'
    else:
        t0 = K['turn'] + .2
        sq = 0.1 + 0.9 * seg(T, t0, t0 + .2)
        tk = talk(T, t0 + .05, K['q_end'])
        shrug = seg(T, K['q_end'] - 0.9, K['q_end'] - 0.5)
        c0 = K['cases']
        look = keys(T, [(c0 + .2, 0.0), (c0 + .6, -9.0), (c0 + 1.4, -9.0), (c0 + 1.9, 9.0), (c0 + 2.6, 9.0), (c0 + 3.0, 0.0)])
        s += (f'<g transform="translate({HX} 0) scale({sq:.3f} 1) translate(-{HX} 0)">'
              + perso('heros', HX, 900, 2.0, expr='triste' if T < K['cases'] else 'choc', look=look,
                      pose=dict(mouth=tk, blink=blink(u, .3, 2.3), brow=0.8 * shrug, head=keys(T, [(t0, 0.0), (K['q_end'] - .8, 6.0), (c0 + .6, -4.0), (c0 + 1.9, 4.0)]),
                                arm_l=(lerp(10, 26, shrug), lerp(4, 95, shrug)), arm_r=(lerp(10, 26, shrug), lerp(4, 95, shrug)),
                                bob=1.5 * math.sin(u * 2.4) - 3 * shrug * (1 - seg(T, K['q_end'] - .3, K['q_end'] + .2)))) + '</g>')
        s += branche(HX - 200, 1640, 8, 420, 1)
    s += flocons(u)
    cx, cy, z = keys(T, [(K['final'], (560.0, 1120.0, 1.0)), (K['turn'], (580.0, 1140.0, 1.08)), (K['turn'] + .4, (560.0, 1150.0, 1.2)), (END, (560.0, 1140.0, 1.3))])
    return font() + camera(s, cx, cy, z) + choix(T) + cta(T)

def choix(T):
    """deux cases au-dessus de sa tête : Ton frère / Son ami"""
    if T < K['cases']: return ''
    s = ''
    for k, (t_, col, t0) in enumerate((('TON FRÈRE', '#3fae5a', K['cases']), ('SON AMI', '#d9483b', K['cases'] + .25))):
        g = seg(T, t0, t0 + 0.28)
        if g <= 0: continue
        pop = g + 0.12 * math.sin(g * math.pi)
        x = 290 + k * 500; y = 520 + 6 * math.sin(T * 2.2 + k * 1.6)
        hl = 0.5 + 0.5 * math.sin(T * 3 + k * math.pi)
        s += (f'<g transform="translate({x:.0f} {y:.1f}) scale({pop:.3f})">'
              f'<rect x="-225" y="-78" width="450" height="156" rx="34" fill="#000" opacity=".25" transform="translate(6 10)"/>'
              f'<rect x="-225" y="-78" width="450" height="156" rx="34" fill="{col}" stroke="#fff" stroke-width="{8 + 3*hl:.1f}"/>'
              + txt(0, 20, t_, 60 if len(t_) < 10 else 50, '#fff', 'middle', f'stroke="{OL}" stroke-width="3" paint-order="stroke"') + '</g>')
    return s

# ---------------------------------------------------------------- appel à l'action : doigt 👆 sur « + » puis sur le cœur (sans nombre)
AV = (945, 775); HEART = (945, 965)
def heart_path(c, sc=1.0):
    return (f'<g transform="scale({sc:.3f})"><path d="M0 34 C-60 -6 -52 -54 -22 -54 C-8 -54 0 -42 0 -34 C0 -42 8 -54 22 -54 C52 -54 60 -6 0 34Z" '
            f'fill="{c}" stroke="#fff" stroke-width="4" transform="scale(1.25)"/></g>')
def cta(T):
    c0 = K['cta']
    if T < c0: return ''
    a = seg(T, c0, c0 + .3)
    t_plus, t_heart = c0 + 0.75, c0 + 1.55
    s = f'<g opacity="{a:.2f}">'
    # avatar de la chaîne (le héros) + « + » / ✓
    s += f'<circle cx="{AV[0]}" cy="{AV[1]}" r="58" fill="#3fb5a8" stroke="#fff" stroke-width="6"/>'
    s += f'<clipPath id="avc"><circle cx="{AV[0]}" cy="{AV[1]}" r="54"/></clipPath><g clip-path="url(#avc)">' + perso('heros', AV[0], AV[1] - 50, 0.62, expr='neutre', pose=dict(noshadow=True, blink=blink(T, .3))) + '</g>'
    sub = seg(T, t_plus, t_plus + .15); pp = 1 + 0.35 * math.sin(math.pi * sub)
    pc = (AV[0], AV[1] + 60)
    if sub < .5:
        s += f'<g transform="translate({pc[0]} {pc[1]}) scale({pp:.2f})"><circle r="24" fill="#fe2c55" stroke="#fff" stroke-width="4"/><path d="M-11 0 L11 0 M0 -11 L0 11" stroke="#fff" stroke-width="6" stroke-linecap="round"/></g>'
    else:
        s += f'<g transform="translate({pc[0]} {pc[1]}) scale({pp:.2f})"><circle r="24" fill="#f2f2f2" stroke="#fff" stroke-width="4"/><path d="M-10 0 L-3 8 L11 -8" fill="none" stroke="#fe2c55" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></g>'
    lk = seg(T, t_heart, t_heart + .15); hp = 1 + 0.4 * math.sin(math.pi * lk)
    s += f'<g transform="translate({HEART[0]} {HEART[1]})">' + heart_path('#fe2c55' if lk > .5 else '#e9e9ee', hp) + '</g>'
    if lk > 0:   # petites étincelles
        for k in range(6):
            ang = k * math.pi / 3; r = 60 + 50 * lk
            s += f'<circle cx="{HEART[0] + r*math.cos(ang):.0f}" cy="{HEART[1] + r*math.sin(ang):.0f}" r="{8*(1-lk)+1:.1f}" fill="#fe2c55" opacity="{1-lk:.2f}"/>'
    # le doigt
    fx, fy = keys(T, [(c0, (1150.0, 1500.0)), (t_plus - .1, (pc[0] + 30.0, pc[1] + 70.0)), (t_plus + .25, (pc[0] + 30.0, pc[1] + 70.0)),
                      (t_heart - .1, (HEART[0] + 30.0, HEART[1] + 80.0)), (t_heart + .3, (HEART[0] + 30.0, HEART[1] + 80.0)), (t_heart + 1.0, (1200.0, 1600.0))])
    press = max(1 - abs(T - t_plus) / .12, 1 - abs(T - t_heart) / .12, 0)
    s += f'<text x="{fx:.0f}" y="{fy:.0f}" font-size="{110*(1-0.15*press):.0f}" text-anchor="middle" font-family="Noto Color Emoji">👆</text>'
    return s + '</g>'

SCENES = [(K['lac'], K['promesse'] + .15, s_lac), (K['promesse'], K['mais'] + .15, s_promesse), (K['mais'], K['cri'] + .15, s_carte), (K['cri'], K['frere'] + .15, s_cri),
          (K['frere'], K['ami'] + .15, s_vers_frere), (K['ami'], K['final'] + .15, s_sauve_ami), (K['final'], END, s_final)]
XF = 0.22

def frame(T):
    act = [(a, b, f) for a, b, f in SCENES if a <= T < b] or [SCENES[-1]]
    if len(act) == 1: return DEFS + act[0][2](T)
    (a0, b0, f0), (a1, b1, f1) = act[-2], act[-1]
    x = seg(T, a1, min(b0, a1 + XF * 2))
    return DEFS + f0(T) + f'<g opacity="{x:.3f}">' + f1(T) + '</g>'

# ---------------------------------------------------------------- effets sonores
def pas_marche(t0, t1, dist, scale, run, gain, kind):
    SL = 70.0 if run else 55.0
    half = SL * scale
    prev = dist(0.0) // half
    for k in range(1, int((t1 - t0) * 240) + 1):
        u = k / 240; n = dist(u) // half
        if n > prev: SFX.append((t0 + u, kind, gain))
        prev = n

def build_sfx():
    SFX.clear()
    SFX.append((0.05, 'glace', 0.5)); SFX.append((0.25, 'plouf', 0.45))                 # la glace cède
    for k in range(int(K['branche'] / .9)): SFX.append((0.4 + k * .9, 'eau', 0.25))     # remous
    pas_marche(K['lac'], K['lac'] + 2.7, lambda u: 1500 - keys(u, [(0, 1500.0), (2.6, 1000.0)]), 1.6, True, 0.3, 'neige')
    SFX.append((K['promesse'] + .4, 'tissu', 0.3))
    SFX.append((K['mais'] + .3, 'trait', 0.3)); SFX.append((K['deux'] + .1, 'trait', 0.3)); SFX.append((K['sur'] + 1.4, 'bulle', 0.2))
    for k in range(4): SFX.append((K['cri'] + .2 + k * .8, 'eau', 0.3))
    SFX.append((K['mere'] + .05, 'pop', 0.2))
    SFX.append((K['frere'] + 1.0, 'glace', 0.35)); SFX.append((K['frere'] + 2.2, 'glace', 0.4)); SFX.append((K['perdre'], 'plouf', 0.35))
    pas_marche(K['seul'], K['seul'] + 3.0, lambda u: keys(u, [(0, 0.0), (3.0, 420.0)]), 1.5, False, 0.25, 'neige')
    SFX.append((K['cases'], 'bulle', 0.3)); SFX.append((K['cases'] + .25, 'bulle', 0.3))
    SFX.append((K['cta'] + .75, 'tap', 0.4)); SFX.append((K['cta'] + .8, 'pop', 0.35))
    SFX.append((K['cta'] + 1.55, 'tap', 0.4)); SFX.append((K['cta'] + 1.6, 'ding', 0.35))
    # bruits des personnages (fichiers ElevenLabs)
    for t, k in ((K['lac'] + .5, 'v_cris'), (K['cri'] + .1, 'v_appel'), (K['ami'] + .3, 'v_sanglot'), (K['seul'] + 1.2, 'v_choc'), (K['final'] + .2, 'v_souffle')):
        if os.path.exists(os.path.join(P, 'bruits', BRUITS[k][0])): SFX.append((t, k, 1.0))

BRUITS = dict(v_cris=('cris.mp3', 0, 2.2), v_appel=('appel.mp3', 0, 2.0), v_sanglot=('sanglot.mp3', 0, 2.0), v_choc=('choc.mp3', 0, .9), v_souffle=('souffle.mp3', 0, 2.0))
SFX_LEVEL = dict(neige=.2, glace=.25, plouf=.25, eau=.12, tissu=.15, trait=.15, bulle=.2, pop=.22, tap=.25, ding=.2,
                 v_cris=.2, v_appel=.2, v_sanglot=.18, v_choc=.26, v_souffle=.18)

def synth(out_wav, dur):
    sr = 44100; n = int(dur * sr); mix = np.zeros(n); rng = np.random.default_rng(1)
    def add(t, sig, g):
        i = int(t * sr); j = min(n, i + len(sig))
        if 0 <= i < n: mix[i:j] += g * sig[:j - i]
    def lp(x, a):
        y = np.zeros_like(x); acc = 0.0
        for k in range(len(x)): acc += a * (x[k] - acc); y[k] = acc
        return y
    def env(L, att, dec): t = np.arange(int(L*sr))/sr; return (1-np.exp(-t/att)) * np.exp(-t/dec)
    def noise(L): return rng.standard_normal(int(L*sr))
    def tone(f, L): return np.sin(2*np.pi*f*np.arange(int(L*sr))/sr)
    lib = {
        'pas': lambda: lp(noise(.12), .08) * env(.12, .002, .03) * 3,
        'tic': lambda: (tone(2400, .05) * env(.05, .0005, .006) + .3 * noise(.05) * env(.05, .0003, .004)),
        'stylo': lambda: (np.diff(lp(noise(.4), .5), prepend=0) * (0.6 + 0.4 * np.abs(np.sin(2*np.pi*7*np.arange(int(.4*sr))/sr))) * np.hanning(int(.4*sr))),
        'tissu': lambda: lp(noise(.5), .1) * np.hanning(int(.5*sr)),
        'papier': lambda: (noise(.3) * np.hanning(int(.3*sr)) * .3),
        'pin': lambda: (tone(900, .08) * env(.08, .0005, .015) + lp(noise(.08), .4) * env(.08, .0005, .01)),
        'bulle': lambda: np.sin(2*np.pi*np.cumsum(np.linspace(300, 900, int(.5*sr)))/sr) * np.hanning(int(.5*sr)) * .4,
        'livre': lambda: (lp(noise(.25), .25) * env(.25, .001, .04) + .5 * tone(110, .25) * env(.25, .001, .05)),
        'notif': lambda: np.concatenate([tone(1320, .12) * env(.12, .002, .06), tone(1760, .25) * env(.25, .002, .1)]),
        'sac': lambda: (lp(noise(.4), .12) * env(.4, .003, .09) + .6 * tone(80, .4) * env(.4, .002, .07)),
        'tap': lambda: lp(noise(.06), .5) * env(.06, .0005, .008) + tone(1800, .06) * env(.06, .0005, .01),
        'pop': lambda: np.sin(2*np.pi*np.cumsum(np.linspace(500, 1300, int(.12*sr)))/sr) * env(.12, .001, .04),
        'neige': lambda: lp(noise(.14), .2) * env(.14, .004, .04) * 2,
        'glace': lambda: (np.diff(noise(.6), prepend=0) * env(.6, .001, .12) + .8 * tone(70, .6) * env(.6, .002, .15)),
        'plouf': lambda: (lp(noise(.7), .1) * env(.7, .003, .2) + .5 * np.sin(2*np.pi*np.cumsum(np.linspace(300, 120, int(.7*sr)))/sr) * env(.7, .002, .1)),
        'eau': lambda: lp(noise(.6), .06) * np.hanning(int(.6*sr)) * (1 + .5 * np.sin(2*np.pi*6*np.arange(int(.6*sr))/sr)),
        'tissu': lambda: lp(noise(.5), .1) * np.hanning(int(.5*sr)),
        'trait': lambda: noise(.4) * np.hanning(int(.4*sr)) * .3,
        'tasse': lambda: (tone(2100, .25) * env(.25, .0005, .05) + .6 * tone(3150, .25) * env(.25, .0005, .03) + lp(noise(.25), .4) * env(.25, .0005, .01)),
        'allumette': lambda: (noise(.35) * env(.35, .002, .08) * .6 + lp(noise(.35), .05) * np.hanning(int(.35*sr))),
        'chute': lambda: (lp(noise(.4), .15) * env(.4, .003, .08) + .5 * noise(.4) * env(.4, .001, .02)),
        'ding': lambda: (tone(1568, .7) + .5 * tone(2352, .7)) * env(.7, .002, .25),
    }
    def clip(name, a, b, fade=.08):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', os.path.join(P, 'bruits', name),
                              '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.int16).astype(float) / 32768
        k = min(len(x), int(fade * sr)); x[-k:] *= np.linspace(1, 0, k); x[:200] *= np.linspace(0, 1, 200)
        return x
    for key, (f, a, b) in BRUITS.items(): lib[key] = (lambda f=f, a=a, b=b: clip(f, a, b))
    for t, kind, g in SFX:
        x = lib[kind](); x = x / (np.max(np.abs(x)) + 1e-9)
        add(t, x, g * SFX_LEVEL.get(kind, 0.3))
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    w = wave.open(out_wav, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes()); w.close()

def planche(out, work):
    from PIL import Image
    os.makedirs(work + '/psvg', exist_ok=True); os.makedirs(work + '/ppng', exist_ok=True)
    TS = [0.3, 2.0, 4.5, 7.2, 9.6, 12.4, 15.6, 18.0, 20.6, 23.4, 26.0, 28.6, 31.4, 34.6, 37.6, 40.6]
    for i, T in enumerate(TS):
        open(f'{work}/psvg/{i:02d}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{frame(T)}</svg>')
    subprocess.run(['node', os.path.join(HERE, 'render_all.js'), work + '/psvg', work + '/ppng'], check=True)
    tw, th = 270, 480; sheet = Image.new('RGB', (tw * 8, th * 2), 'white')
    for i in range(len(TS)):
        sheet.paste(Image.open(f'{work}/ppng/{i:02d}.png').convert('RGB').resize((tw, th)), ((i % 8) * tw, (i // 8) * th))
    sheet.save(out, quality=88)

def main():
    out, work = sys.argv[1], sys.argv[2]
    if os.environ.get('PLANCHE'): return planche(out, work)
    if os.environ.get('AUDIO_SEUL'): return mux(out, work, 0.0, END)
    t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    t1 = float(sys.argv[4]) if len(sys.argv) > 4 else END
    from render import caption_chunks, render_caption, vignette
    from PIL import Image
    os.makedirs(work + '/svg', exist_ok=True); os.makedirs(work + '/png', exist_ok=True)
    for d in ('svg', 'png'):
        for f in os.listdir(os.path.join(work, d)): os.remove(os.path.join(work, d, f))
    times = [t0 + k / FPS for k in range(int(round((t1 - t0) * FPS)))]
    for i, T in enumerate(times):
        open(f'{work}/svg/{i:05d}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{frame(T)}</svg>')
    print('svg ok', len(times), flush=True)
    subprocess.run(['node', os.path.join(HERE, 'render_all.js'), work + '/svg', work + '/png'], check=True)
    print('png ok', flush=True)
    words = json.load(open(os.path.join(P, WORDS_FILE))); caps = caption_chunks(words, 2)
    vig = vignette(); cimg = {}
    silent = work + '/video.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
    for i, T in enumerate(times):
        im = Image.open(f'{work}/png/{i:05d}.png').convert('RGB')
        fr = Image.fromarray((np.asarray(im).astype(np.float32) * vig).clip(0, 255).astype(np.uint8)).convert('RGBA')
        for c0, c1, text in caps:
            if c0 <= T < c1:
                ci = cimg.setdefault(text, render_caption(text))
                fr.alpha_composite(ci, ((W - ci.width) // 2, int(H * 0.62 - ci.height / 2))); break
        ff.stdin.write(fr.convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()
    mux(out, work, t0, t1)

def mux(out, work, t0, t1):
    import re
    silent = work + '/video.mp4'
    build_sfx(); sfx = work + '/sfx.wav'; synth(sfx, END + 0.5)
    voice = os.path.join(P, VOICE_FILE)
    filt = (f'[1:a]aresample=44100,pan=mono|c0=c0,apad[v];[2:a]volume=1.0[s];[v][s]amix=inputs=2:duration=first:normalize=0,'
            f'atrim={t0}:{t1},asetpts=PTS-STARTPTS[mx]')
    tmp = work + '/mix.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', voice, '-i', sfx, '-filter_complex', filt, '-map', '[mx]', tmp], check=True)
    meas = subprocess.run(['ffmpeg', '-i', tmp, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', meas)[-1]); g = -14 - I
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', tmp, '-map', '0:v', '-map', '1:a',
                    '-af', f'volume={g:.2f}dB,alimiter=limit=0.85:attack=5:release=60:level=false',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-shortest', out], check=True)
    print('->', out, f'gain {g:.2f} dB (LUFS avant {I})')

if __name__ == '__main__':
    main()
