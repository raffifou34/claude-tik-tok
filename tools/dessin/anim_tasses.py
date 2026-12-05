"""« Les deux tasses » animée en entier (~41 s de voix + outro avec cases et appel à l'action). Pas de musique.
usage: python3 anim_tasses.py sortie.mp4 dossier_travail [t_debut t_fin]
       PLANCHE=1 python3 anim_tasses.py planche.jpg dossier_travail      (16 images clés)
       AUDIO_SEUL=1 python3 anim_tasses.py sortie.mp4 dossier_travail    (refaire seulement le son)
Les instants clés sont dans K (à recaler sur words.json après l'alignement de la voix)."""
import sys, os, math, json, subprocess, wave, base64
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
from perso import perso, OL
from profil import perso_profil, marche
from decor import wall, baseboard, planks, tiles, rug, plant, picture, window_night, curtains, wardrobe, shelf_books, shadow, candle
import scenes as S

P = os.path.join(HERE, '..', '..', 'projects', 'tasses')
VOICE_FILE, WORDS_FILE = 'voice.mp3', 'words.json'

class _NoVoice:
    """avant la vraie voix (planche) : bouche qui bouge un peu"""
    def mouth(self, t): return 0.35 + 0.35 * math.sin(t * 23)
VOICE = Voice(os.path.join(P, VOICE_FILE)) if os.path.exists(os.path.join(P, VOICE_FILE)) else _NoVoice()

# ---------------------------------------------------------------- instants clés (s)
K = dict(
    tasses=0.0, photo=3.6, alz=6.2, premiere=8.6, hier=11.6, souv=13.6, main=15.2, quote=17.3, quote_end=19.6,
    chemise=20.0, noces=22.4, demande=24.6, dq=25.8, dq_end=27.0, verite=27.3, brise=29.6, mens=32.0, trahis=34.0,
    final=36.0, turn=38.3, q_end=40.4, cases=40.6, cta=41.0, end=44.1)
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

# ---------------------------------------------------------------- éléments communs
def tasse(x, y, c='#ffffff', steam=0.0, t=0.0, sc=1.0):
    s = f'<g transform="translate({x:.0f} {y:.0f}) scale({sc})"><path d="M-34 -50 L34 -50 L28 0 Q0 10 -28 0Z" {st(c,4)}/><path d="M33 -40 q26 4 18 24 q-6 12 -22 8" fill="none" stroke="{OL}" stroke-width="5"/>'
    s += f'<ellipse cx="0" cy="-50" rx="34" ry="8" fill="#7a4a2a" stroke="{OL}" stroke-width="3"/><ellipse cx="0" cy="6" rx="52" ry="9" {st("#f4efe6",3)}/>'
    if steam > 0:
        for k in range(3):
            p = (t * 0.6 + k / 3) % 1
            s += f'<path d="M{-14+k*14} {-64-p*80:.0f} q{10*math.sin(t*3+k):.0f} -18 0 -36" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity="{steam*(1-p)*.8:.2f}"/>'
    return s + '</g>'

def cadre_mamie(x, y, sc=1.0, ruban=True, u=0.0, jeune=False):
    s = f'<g transform="translate({x} {y}) scale({sc})"><rect x="-120" y="-150" width="240" height="300" rx="10" fill="#000" opacity=".25" transform="translate(6 10)"/>'
    s += f'<rect x="-120" y="-150" width="240" height="300" rx="10" {st("#b8873f",5)}/><clipPath id="cm{int(x)}"><rect x="-96" y="-126" width="192" height="252"/></clipPath>'
    s += f'<rect x="-96" y="-126" width="192" height="252" fill="#f5e2c4"/><g clip-path="url(#cm{int(x)})">'
    if jeune:
        s += perso('papi', -40, -96, 0.75, expr='sourire', hair='#5a3a22', old=False, glasses=False, beard=False, suit=True, top='#3a3d50', top_sh='#2a2d40', pose=dict(noshadow=True, blink=blink(u, 1.1)))
        s += perso('mamie', 44, -90, 0.72, expr='sourire', hair='#8a5a35', old=False, glasses=False, top='#ffffff', top_sh='#e8e8ee', legs='#ffffff', pose=dict(noshadow=True, blink=blink(u, .3)))
    else:
        s += perso('mamie', 0, -100, 1.05, expr='sourire', pose=dict(noshadow=True, blink=blink(u, .6, 5.0)))
    s += f'</g><rect x="-96" y="-126" width="192" height="252" fill="none" stroke="{OL}" stroke-width="3"/>'
    if ruban:
        s += f'<path d="M50 -150 L120 -80 L120 -40 L10 -150Z" fill="#222" stroke="{OL}" stroke-width="2"/>'
    return s + '</g>'

def bouquet(x, y, sc=1.0, rot=0.0, t=0.0):
    s = f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc})">'
    s += ''.join(f'<path d="M0 60 L{dx} -40" stroke="#4f8a42" stroke-width="6"/>' for dx in (-40, -16, 10, 34))
    for k, (dx, dy, c) in enumerate(((-44, -60, '#e5484d'), (-14, -80, '#ffd23f'), (16, -66, '#e5484d'), (40, -50, '#ff8fb1'), (0, -40, '#ffffff'))):
        w = 3 * math.sin(t * 2 + k)
        s += f'<circle cx="{dx+w:.0f}" cy="{dy}" r="22" fill="{c}" stroke="{OL}" stroke-width="3"/><circle cx="{dx+w:.0f}" cy="{dy}" r="8" fill="#e7a23a"/>'
    s += f'<path d="M-30 30 L30 30 L44 110 L-44 110Z" {st("#f4e6c8",4)}/><path d="M-30 52 L30 52" stroke="#d94f4f" stroke-width="8"/></g>'
    return s

def table_cuisine(x, y, w=760, cups=2, u=0.0, steam=1.0, deux=True, fleurs=False):
    s = f'<rect x="{x-w/2+30}" y="{y+40}" width="24" height="300" fill="#6b4630"/><rect x="{x+w/2-54}" y="{y+40}" width="24" height="300" fill="#6b4630"/>'
    s += f'<rect x="{x-w/2}" y="{y}" width="{w}" height="46" rx="8" {st("#c98a54",4)}/><path d="M{x-w/2+10} {y+46} L{x-w/2+60} {y+120} L{x+w/2-60} {y+120} L{x+w/2-10} {y+46}" fill="#e9e1d0" stroke="{OL}" stroke-width="3"/>'
    s += ''.join(f'<path d="M{x-w/2+60+k*40} {y+46} l-6 74" stroke="#d94f4f" stroke-width="5" opacity=".6"/>' for k in range(int((w-120)/40)))
    if cups >= 1: s += tasse(x - 140, y + 2, '#ffffff', steam, u)
    if cups >= 2: s += tasse(x + 140, y + 2, '#c9d8f2', steam, u + 1.3)
    if fleurs: s += f'<rect x="{x-26}" y="{y-70}" width="52" height="72" rx="8" {st("#a9d8f2",3)}/>' + bouquet(x, y - 70, 0.75, 0, u)
    return s

def cuisine(t, matin=True):
    s = wall(-500, -300, 2100, 1700, '#f2dfb8', '#e2cb9c', stripes='#f7e8c8')
    s += tiles(-500, 1400, 2100, 700, '#d8c8b0', '#bfae94')
    # fenêtre du matin
    s += f'<rect x="560" y="300" width="420" height="460" fill="#bfe6f7"/><circle cx="880" cy="400" r="54" fill="#ffe27a"/>'
    for j in range(2):
        cx = 560 + ((j * 230 + t * 16) % 520) - 50
        s += f'<g opacity=".9"><ellipse cx="{cx:.0f}" cy="{460+j*90}" rx="60" ry="18" fill="#fff"/><ellipse cx="{cx+26:.0f}" cy="{448+j*90}" rx="34" ry="16" fill="#fff"/></g>'
    s += f'<path d="M560 680 Q660 620 770 660 T980 650 L980 760 L560 760Z" fill="#8cc07a"/>'
    s += f'<rect x="560" y="300" width="420" height="460" fill="none" stroke="#f4efe6" stroke-width="16"/><path d="M770 300 L770 760" stroke="#f4efe6" stroke-width="10"/>'
    s += curtains(560, 300, 420, 460, '#e8a0a0', t) + f'<rect x="540" y="760" width="460" height="24" {st("#f4efe6",3)}/>'
    s += plant(620, 760, 0.45, t=t) + f'<rect x="860" y="716" width="40" height="44" rx="6" {st("#ffd23f",3)}/>'
    # placards + plan de travail à gauche
    s += f'<rect x="-480" y="300" width="900" height="300" {st("#9cc4b2",4)}/>' + ''.join(f'<rect x="{-460+k*220}" y="318" width="200" height="264" rx="6" fill="none" stroke="{OL}" stroke-width="3"/><circle cx="{-280+k*220}" cy="560" r="8" fill="#e7c66a"/>' for k in range(4))
    s += f'<rect x="-480" y="1000" width="900" height="400" {st("#9cc4b2",4)}/><rect x="-500" y="980" width="940" height="30" {st("#e9e4da",3)}/>'
    s += f'<rect x="-300" y="900" width="90" height="80" rx="10" {st("#d94f4f",3)}/><path d="M-210 920 q30 0 30 24" fill="none" stroke="{OL}" stroke-width="5"/>'   # bouilloire
    s += f'<rect x="60" y="890" width="130" height="90" rx="8" {st("#f2f2f2",3)}/><rect x="80" y="905" width="40" height="40" fill="#555"/>'   # micro-ondes
    # calendrier + horloge
    s += f'<rect x="1100" y="380" width="200" height="240" rx="6" {st("#ffffff",4)}/><rect x="1100" y="380" width="200" height="60" fill="#d94f4f"/>' + txt(1200, 425, 'JUIN', 34, '#fff')
    s += ''.join(f'<rect x="{1115+(k%5)*36}" y="{455+(k//5)*36}" width="28" height="28" fill="#eee"/>' for k in range(20))
    a = t * 6
    s += f'<circle cx="1200" cy="200" r="64" {st("#ffffff",6)}/><path d="M1200 200 L1200 160" stroke="{OL}" stroke-width="6"/><path d="M1200 200 L{1200+50*math.sin(math.radians(a)):.0f} {200-50*math.cos(math.radians(a)):.0f}" stroke="#d94f4f" stroke-width="3"/>'
    # suspension
    s += f'<path d="M540 -300 L540 160" stroke="{OL}" stroke-width="5"/><path d="M450 240 L630 240 L590 160 L490 160Z" {st("#e7b85c",4)}/><ellipse cx="540" cy="420" rx="560" ry="500" fill="url(#glow)" opacity=".22"/>'
    return s

# ---------------------------------------------------------------- 1. deux tasses (0 - 3.6)
def s_tasses(T):
    u = T - K['tasses']
    s = cuisine(u)
    pose2 = seg(u, 0.9, 1.4)
    # toi, dans l'encadrement de la porte (à droite)
    s += f'<rect x="1120" y="700" width="380" height="740" fill="#8a6a4a"/><rect x="1100" y="680" width="420" height="760" fill="none" stroke="#f4efe6" stroke-width="30"/>'
    s += perso('heros', 1240, 800, 1.85, expr='triste' if u > 2.6 else 'neutre', look=-12, pose=dict(blink=blink(u, .9), head=-4, lookY=lerp(0, 6, seg(u, 1.0, 1.4)), bob=1.2 * math.sin(u * 1.8), arm_l=(14, 6), arm_r=(14, 6)))
    # papi pose la deuxième tasse
    s += perso('papi', 420, 790, 1.95, expr='sourire', look=8, pose=dict(blink=blink(u, .4), head=lerp(-2, 8, pose2) + 2 * math.sin(u * 1.4), lookY=lerp(2, 8, pose2), bob=1.2 * math.sin(u * 1.5),
               arm_r=(lerp(60, 45, pose2), lerp(90, 60, pose2)), arm_l=(30, 70), noshadow=True))
    s += table_cuisine(560, 1180, 820, cups=1, u=u)
    cx_ = keys(u, [(0, 560.0), (0.8, 560.0), (1.4, 700.0)]); cy_ = keys(u, [(0, 1030.0), (0.8, 1080.0), (1.4, 1182.0)])
    s += tasse(cx_, cy_, '#c9d8f2', seg(u, 1.4, 2.0), u + 1.3)
    cx, cy, z = keys(u, [(0, (560.0, 1100.0, 1.9)), (0.6, (560.0, 1060.0, 1.0)), (1.6, (620.0, 1100.0, 1.25)), (2.6, (620.0, 1120.0, 1.3)), (3.8, (560.0, 1040.0, 1.1))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 2. la photo de mamie (3.6 - 6.2)
def s_photo(T):
    u = T - K['photo']
    s = cuisine(u + 3)
    s += '<rect x="-500" y="-300" width="2100" height="2400" fill="#2a1e14" opacity=".35"/>'
    s += f'<rect x="80" y="1180" width="920" height="60" rx="8" {st("#8a5a3c",4)}/><rect x="110" y="1240" width="860" height="300" {st("#7a4e32",4)}/>'
    s += cadre_mamie(540, 980, 1.25, ruban=True, u=u)
    s += candle(820, 1180, u, 110) + candle(270, 1180, u + 1, 80)
    s += f'<g transform="translate(400 1150) rotate(-10)"><circle r="16" fill="#fff" stroke="{OL}" stroke-width="2"/><circle r="6" fill="#ffd23f"/></g>'
    cx, cy, z = keys(u, [(0, (540.0, 1000.0, 1.0)), (2.8, (540.0, 980.0, 1.3))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 3. Alzheimer : les post-it (6.2 - 11.6)
def salon_papi(t):
    s = wall(-500, -300, 2100, 1800, '#d6c9e0', '#c2b3d0', stripes='#e0d6ea')
    s += planks(-500, 1460, 2100, 600, '#a8784a', '#8f6238') + baseboard(-500, 1450, 2100)
    s += f'<rect x="820" y="320" width="320" height="420" fill="#bfe6f7"/><rect x="820" y="320" width="320" height="420" fill="none" stroke="#f4efe6" stroke-width="14"/><path d="M980 320 L980 740" stroke="#f4efe6" stroke-width="9"/>'
    s += curtains(820, 320, 320, 420, '#6a8a5a', t)
    s += picture(-200, 360, 180, 140) + picture(60, 340, 140, 180, inner='abstract') + shelf_books(300, 460, 300)
    s += rug(540, 1700, 520, 90, '#8a4a5a', '#e7b85c') + plant(1260, 1460, 1.1, t=t)
    return s

def fauteuil(x, y, c='#7a5a9a'):
    return (f'<rect x="{x-230}" y="{y-360}" width="460" height="460" rx="80" {st(c,5)}/><rect x="{x-280}" y="{y-130}" width="120" height="300" rx="40" {st(c,5)}/>'
            f'<rect x="{x+160}" y="{y-130}" width="120" height="300" rx="40" {st(c,5)}/><rect x="{x-200}" y="{y+40}" width="400" height="140" rx="30" {st(c,5)}/>'
            f'<rect x="{x-230}" y="{y+170}" width="30" height="60" fill="#5a3a26"/><rect x="{x+200}" y="{y+170}" width="30" height="60" fill="#5a3a26"/>')

POSTITS = [(60, 600, 'CLÉS', -8), (700, 560, 'MÉDICAMENTS', 6), (40, 1080, 'MANGER', 7), (760, 1000, 'DORMIR', -6),
           (90, 840, 'MARDI', 4), (720, 780, 'LE GAZ !', -5), (330, 380, 'OÙ EST\nMARIE ?', -4)]
def postit(x, y, t_, rot, a, c='#ffe27a'):
    lines = t_.split('\n'); w = max(200, 26 * max(len(l) for l in lines) + 40); h = 120 + 40 * (len(lines) - 1)
    sc = lerp(1.6, 1, a)
    s = f'<g transform="translate({x+w/2:.0f} {y+h/2:.0f}) rotate({rot}) scale({sc:.2f})" opacity="{a:.2f}"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" fill="{c}" stroke="{OL}" stroke-width="3"/>'
    s += f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="22" fill="#000" opacity=".06"/>'
    for k, l in enumerate(lines): s += txt(0, 12 + 40 * k - 20 * (len(lines) - 1), l, 40, '#2b2320')
    return s + '</g>'

def s_alz(T):
    u = T - K['alz']
    s = salon_papi(u)
    s += fauteuil(540, 1200)
    conf = seg(T, K['premiere'], K['premiere'] + .5)
    s += perso('papi', 540, 760, 1.9, expr='neutre' if conf < .5 else 'choc', look=keys(u, [(0, -8.0), (1.2, 8.0), (2.4, -8.0), (3.6, 6.0)]),
               pose=dict(blink=blink(u, .2), head=keys(u, [(0, -6.0), (1.2, 6.0), (2.4, -6.0), (3.6, 4.0)]), lookY=-2, bob=1.2 * math.sin(u * 1.5), arm_l=(40, 80), arm_r=(40, 80), brow=4 * conf, noshadow=True))
    s += f'<rect x="300" y="1240" width="480" height="100" rx="30" {st("#7a5a9a",5)}/>'
    for k, (x, y, t_, rot) in enumerate(POSTITS):
        s += postit(x, y, t_, rot, seg(u, 0.3 + k * 0.45, 0.55 + k * 0.45), '#ffe27a' if k < 6 else '#ff9ab8')
    # point d'interrogation au-dessus de sa tête
    q = seg(T, K['premiere'], K['premiere'] + .3)
    if q > 0:
        s += f'<g transform="translate(760 {420 + 8*math.sin(u*4):.0f}) scale({q + .2*math.sin(math.pi*q):.2f})">' + txt(0, 30, '?', 140, '#fff', 'middle', f'stroke="{OL}" stroke-width="6" paint-order="stroke"') + '</g>'
    cx, cy, z = keys(u, [(0, (540.0, 1000.0, 1.0)), (3.4, (540.0, 950.0, 1.08)), (5.6, (540.0, 860.0, 1.2))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 4. hier, il a pleuré une heure (11.6 - 13.6)
def s_hier(T):
    u = T - K['hier']
    s = salon_papi(u + 4)
    s += fauteuil(380, 1200)
    sob = math.sin(u * 7)
    s += perso('papi', 380, 760, 1.9, expr='pleure', look=0, pose=dict(blink=blink(u, .3), head=-10 + 3 * sob, lookY=8, bob=2.5 * sob, arm_l=(150, 150), arm_r=(150, 150), noshadow=True))
    s += f'<rect x="140" y="1240" width="480" height="100" rx="30" {st("#7a5a9a",5)}/>'
    s += perso('heros', 880, 820, 1.9, expr='triste', look=-12, pose=dict(blink=blink(u, 1.0), head=-8, lookY=4, bob=1.2 * math.sin(u * 1.7), arm_l=(70, 40), arm_r=(14, 6)))
    # l'horloge qui tourne vite : une heure
    a = u * 180
    s += f'<circle cx="540" cy="300" r="110" {st("#ffffff",7)}/>' + ''.join(f'<path d="M{540+90*math.sin(k*math.pi/6):.0f} {300-90*math.cos(k*math.pi/6):.0f} L{540+100*math.sin(k*math.pi/6):.0f} {300-100*math.cos(k*math.pi/6):.0f}" stroke="{OL}" stroke-width="5"/>' for k in range(12))
    s += f'<path d="M540 300 L{540+80*math.sin(math.radians(a)):.0f} {300-80*math.cos(math.radians(a)):.0f}" stroke="{OL}" stroke-width="8" stroke-linecap="round"/><path d="M540 300 L{540+50*math.sin(math.radians(a/12+90)):.0f} {300-50*math.cos(math.radians(a/12+90)):.0f}" stroke="{OL}" stroke-width="10" stroke-linecap="round"/>'
    cx, cy, z = keys(u, [(0, (540.0, 900.0, 1.05)), (2.2, (500.0, 940.0, 1.18))])
    return gris(font() + camera(s, cx, cy, z), 1.0)

# ---------------------------------------------------------------- 5. le jour du diagnostic : « Promets-moi » (13.6 - 20.0)
def cabinet(t):
    s = wall(-500, -300, 2100, 1800, '#cfe0e6', '#b7cdd6', stripes='#dce9ee')
    s += tiles(-500, 1440, 2100, 600, '#d6dde2', '#bcc6cd')
    s += f'<rect x="-300" y="320" width="420" height="300" rx="8" {st("#ffffff",4)}/>'
    for k in range(3):   # radio du cerveau
        s += f'<rect x="{-280+k*136}" y="340" width="120" height="260" fill="#1d2633"/><ellipse cx="{-220+k*136}" cy="450" rx="44" ry="56" fill="none" stroke="#bfe3f5" stroke-width="4"/><path d="M{-250+k*136} 450 q30 -30 60 0 q-30 30 -60 0" fill="none" stroke="#bfe3f5" stroke-width="3"/>'
    s += f'<rect x="760" y="320" width="380" height="440" fill="#a9d8f2"/>' + ''.join(f'<rect x="760" y="{330+k*36}" width="380" height="16" fill="#e9eef3" opacity=".8"/>' for k in range(12))
    s += f'<rect x="760" y="320" width="380" height="440" fill="none" stroke="{OL}" stroke-width="8"/>'
    s += f'<rect x="250" y="360" width="200" height="140" rx="6" {st("#ffffff",4)}/><path d="M350 380 l0 100 M300 430 l100 0" stroke="#d94f4f" stroke-width="18"/>'
    s += plant(1250, 1440, 1.0, t=t)
    return s

def chaise(x, y, c='#5a8ab0'):
    return f'<rect x="{x-120}" y="{y}" width="240" height="40" rx="10" {st(c,4)}/><rect x="{x-110}" y="{y+40}" width="18" height="200" fill="#55585e"/><rect x="{x+92}" y="{y+40}" width="18" height="200" fill="#55585e"/>'

def s_souv(T):
    u = T - K['souv']
    s = cabinet(u)
    reach = seg(T, K['main'], K['main'] + .6)
    qt = talk(T, K['quote'], K['quote_end'])
    s += perso('papi', 390, 820, 1.95, expr='triste' if qt == 0 else 'neutre', look=12, pose=dict(blink=blink(u, .6), mouth=qt, head=lerp(-6, 6, reach) + 2 * math.sin(u * 1.3), lookY=lerp(8, 0, reach),
               bob=1.2 * math.sin(u * 1.4), arm_r=(lerp(14, 70, reach), lerp(6, 30, reach)), arm_l=(14, 6)))
    s += perso('heros', 740, 820, 1.95, expr='triste', look=-12, pose=dict(blink=blink(u, 1.3), head=lerp(4, -4, reach), bob=1.2 * math.sin(u * 1.7),
               arm_l=(lerp(14, 70, reach), lerp(6, 30, reach)), arm_r=(14, 6)))
    if reach > .8:   # mains serrées
        s += f'<circle cx="565" cy="{1110:.0f}" r="34" fill="#f0c4a4" stroke="{OL}" stroke-width="4" opacity="{(reach-.8)*5:.2f}"/>'
    # le papier du diagnostic
    s += f'<g transform="translate(200 1540) rotate(-6)"><rect x="-120" y="-40" width="240" height="80" fill="#fff" stroke="{OL}" stroke-width="3"/>' + txt(0, 12, 'DIAGNOSTIC', 32, '#3f5a8a') + '</g>'
    cx, cy, z = keys(T, [(K['souv'], (560.0, 1000.0, 1.0)), (K['main'], (560.0, 1050.0, 1.15)), (K['quote'] - .3, (480.0, 940.0, 1.55)), (K['chemise'] + .2, (460.0, 920.0, 1.7))])
    # teinte souvenir chaude + vignettage marqué
    return font() + f'<g filter="url(#sepia)">' + camera(s, cx, cy, z) + '</g><rect width="1080" height="1920" fill="#ffb060" opacity=".10"/><rect width="1080" height="1920" fill="url(#vigS)"/>'

# ---------------------------------------------------------------- 6. sa plus belle chemise, 50 ans de mariage (20.0 - 24.6)
def chambre_papi(t):
    s = wall(-500, -300, 2100, 1800, '#e6d6c6', '#d4c0aa', stripes='#efe2d4')
    s += planks(-500, 1450, 2100, 600, '#9a6e4c', '#83593a') + baseboard(-500, 1440, 2100)
    s += f'<rect x="-420" y="320" width="320" height="460" fill="#bfe6f7"/><rect x="-420" y="320" width="320" height="460" fill="none" stroke="#f4efe6" stroke-width="14"/>' + curtains(-420, 320, 320, 460, '#c0603f', t)
    s += wardrobe(1100, 300, 380, 1150, '#8a5a3c')
    return s

def s_chemise(T):
    u = T - K['chemise']
    shirt = dict(top='#34446a', top_sh='#28365a', suit=True)
    s = chambre_papi(u)
    # la commode : photo de mariage, bouquet, carte « 50 »
    s += f'<rect x="-40" y="1060" width="600" height="390" {st("#a26c48",4)}/><rect x="-60" y="1040" width="640" height="30" {st("#b97f55",3)}/>' + ''.join(f'<rect x="-20" y="{1090+k*120}" width="560" height="100" rx="6" fill="none" stroke="{OL}" stroke-width="3"/><circle cx="260" cy="{1140+k*120}" r="10" fill="#e7c66a"/>' for k in range(3))
    s += cadre_mamie(110, 900, 0.7, ruban=False, u=u, jeune=True)
    s += bouquet(330, 980, 0.9, -4, u)
    c50 = seg(T, K['noces'], K['noces'] + .4); pop = c50 + .15 * math.sin(math.pi * c50)
    s += f'<g transform="translate(480 960) rotate(6) scale({pop:.2f})"><path d="M0 60 C-90 0 -80 -70 -36 -70 C-14 -70 0 -52 0 -40 C0 -52 14 -70 36 -70 C80 -70 90 0 0 60Z" fill="#e5484d" stroke="{OL}" stroke-width="5"/>' + txt(0, 6, '50', 54, '#fff') + '</g>'
    # papi, de face, ajuste sa cravate et se tient droit
    fix = 0.5 + 0.5 * math.sin(u * 5); proud = seg(T, K['noces'], K['noces'] + .5)
    s += perso('papi', 860, 780, 1.85, expr='sourire', look=lerp(-4, -10, proud), pose=dict(blink=blink(u, .5), head=lerp(-3, -8, proud) + 2 * math.sin(u * 1.3), bob=1.2 * math.sin(u * 1.5),
               arm_l=(lerp(70, 14, proud), lerp(130 + 10 * fix, 6, proud)), arm_r=(lerp(70, 14, proud), lerp(130 + 10 * (1 - fix), 6, proud))), **shirt)
    cx, cy, z = keys(T, [(K['chemise'], (820.0, 900.0, 1.3)), (K['noces'] - .2, (640.0, 1000.0, 1.0)), (K['noces'] + .4, (360.0, 1000.0, 1.35)), (K['demande'] + .2, (360.0, 980.0, 1.45))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 7. « Elle rentre quand ? » (24.6 - 27.3)
def s_demande(T):
    u = T - K['demande']
    s = cuisine(u + 6)
    turn = seg(T, K['dq'] - .5, K['dq'] - .1)
    qt = talk(T, K['dq'], K['dq_end'])
    shirt = dict(top='#34446a', top_sh='#28365a', suit=True)
    s += perso('heros', 840, 790, 1.95, expr='triste', look=-12, pose=dict(blink=blink(u, .7), head=-4 + 2 * math.sin(u), bob=1.2 * math.sin(u * 1.7), arm_l=(14, 6), arm_r=(14, 6), noshadow=True))
    s += perso('papi', 330, 790, 1.95, expr='sourire', look=lerp(-6, 12, turn), pose=dict(blink=blink(u, .3), mouth=qt, head=lerp(-6, 6, turn) + (3 * math.sin(u * 6) if qt else 0), lookY=lerp(6, -2, turn),
               bob=1.2 * math.sin(u * 1.5), arm_l=(60, 110), arm_r=(lerp(30, 60, turn), lerp(60, 30, turn)), noshadow=True), **shirt)
    s += bouquet(lerp(250, 470, turn), lerp(1080, 1040, turn), 0.85, lerp(-10, 14, turn), u)
    s += table_cuisine(560, 1240, 900, cups=2, u=u)
    cx, cy, z = keys(T, [(K['demande'], (560.0, 1060.0, 1.05)), (K['dq'] - .2, (480.0, 1000.0, 1.2)), (K['dq'] + .3, (380.0, 920.0, 1.55)), (K['verite'] + .2, (380.0, 900.0, 1.62))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 8. si tu dis la vérité (27.3 - 32.0)
def s_verite(T):
    u = T - K['verite']
    s = cuisine(u + 9)
    br = seg(T, K['brise'], K['brise'] + .6)
    shirt = dict(top='#34446a', top_sh='#28365a', suit=True)
    s += perso('heros', 760, 790, 1.95, expr='triste', look=-12, pose=dict(blink=blink(u, 1.1), mouth=talk(T, K['verite'] + .1, K['brise'] - .3), head=-6 + 2 * math.sin(u * 2), bob=1.2 * math.sin(u * 1.7),
               arm_l=(30, 40 + 8 * math.sin(u * 3)), arm_r=(14, 6), noshadow=True))
    sob = math.sin(u * 7) * br
    s += perso('papi', 330, 790, 1.95, expr='choc' if br < .4 else 'pleure', look=lerp(10, 0, br), pose=dict(blink=blink(u, .3), head=lerp(4, -12, br) + 2 * sob, lookY=lerp(0, 9, br), bob=2 * sob,
               arm_l=(lerp(60, 150, br), lerp(110, 150, br)), arm_r=(lerp(60, 150, br), lerp(30, 150, br)), noshadow=True), **shirt)
    # le bouquet tombe
    fall = seg(T, K['brise'] - .1, K['brise'] + .4)
    s += table_cuisine(560, 1240, 900, cups=2, u=u, steam=.4)
    s += bouquet(lerp(470, 520, fall), lerp(1040, 1600, fall * fall), 0.85, lerp(14, 100, fall), u)
    cx, cy, z = keys(T, [(K['verite'], (560.0, 1000.0, 1.0)), (K['brise'] - .3, (540.0, 1000.0, 1.08)), (K['brise'] + .5, (380.0, 940.0, 1.5)), (K['mens'] + .2, (380.0, 940.0, 1.58))])
    return gris(font() + camera(s, cx, cy, z), seg(T, K['brise'] + .1, K['brise'] + .7))

# ---------------------------------------------------------------- 9. si tu mens (32.0 - 36.0)
def s_mens(T):
    u = T - K['mens']
    s = cuisine(u + 12)
    shirt = dict(top='#34446a', top_sh='#28365a', suit=True)
    tr = seg(T, K['trahis'], K['trahis'] + .5)
    s += perso('papi', 360, 790, 1.95, expr='sourire', look=6, pose=dict(blink=blink(u, .3), head=4 * math.sin(u * 2), bob=2 * abs(math.sin(u * 3)), lookY=6,
               arm_l=(60, 60 + 10 * math.sin(u * 3)), arm_r=(60, 60 + 10 * math.sin(u * 3 + 1)), noshadow=True), **shirt)
    s += table_cuisine(560, 1240, 900, cups=2, u=u, fleurs=True)
    s += f'<g transform="translate(330 1222)"><ellipse rx="70" ry="12" {st("#ffffff",3)}/></g><g transform="translate(790 1222)"><ellipse rx="70" ry="12" {st("#ffffff",3)}/></g>'   # assiettes
    hero = perso('heros', 860, 790, 1.95, expr='sourire' if tr < .5 else 'coupable', look=lerp(-12, 10, tr), pose=dict(blink=blink(u, 1.1), mouth=0, head=lerp(-2, 10, tr), lookY=lerp(0, 8, tr), bob=1.2 * math.sin(u * 1.7),
                 arm_l=(14, 6), arm_r=(14, 6), noshadow=True))
    s += gris(hero, seg(T, K['trahis'], K['trahis'] + .6))
    # l'homme qu'il était : sa photo de jeune marié, qui se ternit
    ph = seg(T, K['trahis'] - .1, K['trahis'] + .3)
    if ph > 0:
        s += f'<g opacity="{ph:.2f}">' + gris(cadre_mamie(1120, 560, 0.85, ruban=False, u=u, jeune=True), seg(T, K['trahis'] + .4, K['trahis'] + 1.2)) + '</g>'
    cx, cy, z = keys(T, [(K['mens'], (480.0, 980.0, 1.25)), (K['trahis'] - .3, (560.0, 1000.0, 1.0)), (K['trahis'] + .5, (900.0, 860.0, 1.3)), (K['final'] + .2, (920.0, 840.0, 1.36))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 10. dans cette cuisine + outro
HX = 640
def s_final(T):
    u = T - K['final']
    s = cuisine(u + 15)
    shirt = dict(top='#34446a', top_sh='#28365a', suit=True)
    s += perso('papi', 300, 760, 1.6, expr='sourire', look=6, pose=dict(blink=blink(u, .4), head=-4 + 3 * math.sin(u * 1.2), lookY=6, bob=1.2 * math.sin(u * 1.4), arm_l=(40, 60), arm_r=(40, 60), noshadow=True), **shirt)
    s += table_cuisine(380, 1120, 700, cups=2, u=u, fleurs=True)
    if T < K['turn']:
        s += perso('heros', HX, 860, 2.15, back=True, pose=dict(head=keys(u, [(0, -6.0), (0.8, 4.0)]), bob=1.5 * math.sin(u * 2.2), arm_l=(10, 4), arm_r=(10, 4)))
    elif T < K['turn'] + .2:
        sq = 1 - 0.9 * seg(T, K['turn'], K['turn'] + .2)
        s += f'<g transform="translate({HX} 0) scale({sq:.3f} 1) translate(-{HX} 0)">' + perso('heros', HX, 860, 2.15, back=True, pose=dict(arm_l=(10, 4), arm_r=(10, 4))) + '</g>'
    else:
        t0 = K['turn'] + .2
        sq = 0.1 + 0.9 * seg(T, t0, t0 + .2)
        tk = talk(T, t0 + .05, K['q_end'])
        shrug = seg(T, K['q_end'] - 0.9, K['q_end'] - 0.5)
        c0 = K['cases']
        look = keys(T, [(c0 + .2, 0.0), (c0 + .6, -9.0), (c0 + 1.4, -9.0), (c0 + 1.9, 9.0), (c0 + 2.6, 9.0), (c0 + 3.0, 0.0)])
        s += (f'<g transform="translate({HX} 0) scale({sq:.3f} 1) translate(-{HX} 0)">'
              + perso('heros', HX, 860, 2.15, expr='triste' if T < K['cases'] else 'neutre', look=look,
                      pose=dict(mouth=tk, blink=blink(u, .3, 2.3), brow=0.8 * shrug, head=keys(T, [(t0, 0.0), (K['q_end'] - .8, 6.0), (c0 + .6, -4.0), (c0 + 1.9, 4.0)]),
                                arm_l=(lerp(10, 26, shrug), lerp(4, 95, shrug)), arm_r=(lerp(10, 26, shrug), lerp(4, 95, shrug)),
                                bob=1.5 * math.sin(u * 2.4) - 3 * shrug * (1 - seg(T, K['q_end'] - .3, K['q_end'] + .2)))) + '</g>')
    cx, cy, z = keys(T, [(K['final'], (560.0, 1020.0, 1.0)), (K['turn'], (600.0, 1040.0, 1.08)), (K['turn'] + .4, (620.0, 1080.0, 1.2)), (END, (620.0, 1070.0, 1.3))])
    return font() + camera(s, cx, cy, z) + choix(T) + cta(T)

def choix(T):
    """deux cases au-dessus de sa tête : La vérité / Le mensonge"""
    if T < K['cases']: return ''
    s = ''
    for k, (t_, col, t0) in enumerate((('LA VÉRITÉ', '#3fae5a', K['cases']), ('LE MENSONGE', '#d9483b', K['cases'] + .25))):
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

SCENES = [(K['tasses'], K['photo'] + .15, s_tasses), (K['photo'], K['alz'] + .15, s_photo), (K['alz'], K['hier'] + .15, s_alz), (K['hier'], K['souv'] + .15, s_hier),
          (K['souv'], K['chemise'] + .15, s_souv), (K['chemise'], K['demande'] + .15, s_chemise), (K['demande'], K['verite'] + .15, s_demande),
          (K['verite'], K['mens'] + .15, s_verite), (K['mens'], K['final'] + .15, s_mens), (K['final'], END, s_final)]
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
    SFX.append((K['tasses'] + 1.4, 'tasse', 0.45))                                   # la 2e tasse posée sur la table
    for k in range(int((K['photo'] - K['tasses']) / 1.0) + 1): SFX.append((0.3 + k * 1.0, 'tic', 0.2))   # horloge de la cuisine
    SFX.append((K['photo'] + .3, 'allumette', 0.3))
    for k in range(7): SFX.append((K['alz'] + 0.3 + k * 0.45, 'papier', 0.3))        # les post-it qui apparaissent
    SFX.append((K['premiere'] + .05, 'bulle', 0.2))
    for k in range(int((K['souv'] - K['hier']) / 0.25)): SFX.append((K['hier'] + k * 0.25, 'tic', 0.18))   # l'horloge qui file
    SFX.append((K['noces'] + .05, 'pop', 0.25))
    SFX.append((K['brise'] + .35, 'chute', 0.45))                                     # le bouquet tombe
    SFX.append((K['mens'] + .2, 'tasse', 0.3)); SFX.append((K['mens'] + 1.1, 'tasse', 0.25))
    SFX.append((K['cases'], 'bulle', 0.3)); SFX.append((K['cases'] + .25, 'bulle', 0.3))
    SFX.append((K['cta'] + .75, 'tap', 0.4)); SFX.append((K['cta'] + .8, 'pop', 0.35))
    SFX.append((K['cta'] + 1.55, 'tap', 0.4)); SFX.append((K['cta'] + 1.6, 'ding', 0.35))
    # bruits des personnages (fichiers ElevenLabs), discrets sous la narration
    for t, k in ((K['photo'] + .4, 'v_soupir'), (K['premiere'] + .1, 'v_hm'), (K['hier'] + .1, 'v_sanglot'), (K['mens'] + .4, 'v_rire'), (K['brise'] + .3, 'v_choc')):
        if os.path.exists(os.path.join(P, 'bruits', BRUITS[k][0])): SFX.append((t, k, 1.0))

BRUITS = dict(v_soupir=('soupir.mp3', 0, 1.6), v_hm=('hm.mp3', 0, 1.0), v_sanglot=('sanglot.mp3', 0, 2.0), v_rire=('rire.mp3', 0, 1.4), v_choc=('choc.mp3', 0, .9))
SFX_LEVEL = dict(tic=.06, tasse=.22, allumette=.15, papier=.15, bulle=.2, pop=.22, chute=.25, tap=.25, ding=.2,
                 v_soupir=.22, v_hm=.2, v_sanglot=.18, v_rire=.2, v_choc=.26)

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
    TS = [0.3, 2.4, 4.6, 9.8, 12.6, 18.0, 21.0, 23.4, 26.2, 28.6, 30.8, 33.0, 35.0, 37.0, 39.6, 42.2]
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
