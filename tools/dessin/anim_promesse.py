"""« La promesse » animée en entier (~40 s de voix + outro avec cases et appel à l'action). Pas de musique.
Dilemme : le cœur de ta mère s'arrête ; tu lui as promis « pas de machines », mais ta petite sœur n'a pas pu lui dire au revoir.
usage: python3 anim_promesse.py sortie.mp4 dossier_travail [t_debut t_fin]
       PLANCHE=1 python3 anim_promesse.py planche.jpg dossier_travail      (16 images clés)
       AUDIO_SEUL=1 python3 anim_promesse.py sortie.mp4 dossier_travail    (refaire seulement le son)
Les instants clés sont dans K (à recaler sur words.json après l'arrivée de la voix)."""
import sys, os, math, json, subprocess, wave, base64
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
from perso import perso, OL
from profil import perso_profil, marche
from decor import wall, baseboard, planks, tiles, rug, plant, picture, window_night, curtains, wardrobe, shelf_books, shadow, lamp_table
import scenes as S

P = os.path.join(HERE, '..', '..', 'projects', 'promesse')
VOICE_FILE, WORDS_FILE = 'voice.mp3', 'words.json'

class _NoVoice:
    """avant la vraie voix (planche) : bouche qui bouge un peu"""
    def mouth(self, t): return 0.35 + 0.35 * math.sin(t * 23)
VOICE = Voice(os.path.join(P, VOICE_FILE)) if os.path.exists(os.path.join(P, VOICE_FILE)) else _NoVoice()

# ---------------------------------------------------------------- instants clés (s) — estimés, à recaler sur words.json
K = dict(
    choc=0.0, crie=2.9, crie_end=4.7, dix=5.0, oui=6.4, hier=10.6, quote=13.2, quote_end=16.4, promis=16.8,
    court=18.2, petite=20.3, revoir=22.5, si_oui=25.0, trahis=27.5, si_non=29.4, tard=31.3, final=34.4,
    turn=36.6, q_end=38.8, cases=39.0, cta=39.4, end=42.5)
END = K['end']
SFX = []

def st(f, sw=4): return f'fill="{f}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round"'
GRIS = '<filter id="gris"><feColorMatrix type="saturate" values="0.15"/></filter>'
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

def hand(x, y, sc, side, a, e, bob=0.0):
    """position écran de la main d'un pantin de face (bras 'rig' : épaule a, coude e)"""
    sx = -1 if side == 'l' else 1
    x1 = 46 * sx + sx * 54 * math.sin(math.radians(a)); y1 = 138 + 54 * math.cos(math.radians(a))
    x2 = x1 + sx * 56 * math.sin(math.radians(a + e)); y2 = y1 + 56 * math.cos(math.radians(a + e))
    return x + sc * x2, y + sc * (y2 + bob)

def stylo(x, y, rot=0, sc=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc})"><rect x="-8" y="-70" width="16" height="110" rx="6" {st("#1f2a44",3)}/>'
            f'<rect x="-8" y="-70" width="16" height="22" rx="4" fill="#e7c66a" stroke="{OL}" stroke-width="3"/><path d="M-8 40 L0 62 L8 40Z" {st("#c9ccd2",3)}/></g>')

def pouce(x, y, sc=1.0, side=1):
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({sc*side:.2f} {sc:.2f})"><rect x="-16" y="-14" width="32" height="30" rx="10" {st("#f0c4a4",3)}/>'
            f'<rect x="-10" y="-46" width="15" height="36" rx="7" {st("#f0c4a4",3)}/></g>')

def gants(x, y, sc=1.0, rot=0):
    s = f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot}) scale({sc})">'
    for dx in (-26, 22):
        s += (f'<path d="M{dx-22} 30 L{dx-22} -10 Q{dx-22} -22 {dx-16} -30 L{dx-16} -44 Q{dx-12} -50 {dx-8} -44 L{dx-6} -30 L{dx-4} -50 Q{dx} -56 {dx+4} -50 '
              f'L{dx+6} -30 L{dx+10} -46 Q{dx+14} -50 {dx+18} -44 L{dx+18} -14 L{dx+28} -24 Q{dx+34} -20 {dx+28} -10 L{dx+18} 6 L{dx+18} 30Z" {st("#f2c230",3)}/>'
              f'<rect x="{dx-24}" y="22" width="44" height="16" fill="#3a5a8a" stroke="{OL}" stroke-width="3"/>')
    return s + '</g>'

def carton(x, y, w=200, h=140, items=True):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {st("#c8955a",4)}/><path d="M{x} {y+26} L{x+w} {y+26}" stroke="#a87840" stroke-width="4"/>'
    if items:
        s += f'<rect x="{x+20}" y="{y-40}" width="50" height="60" rx="4" {st("#b8873f",3)}/><rect x="{x+28}" y="{y-32}" width="34" height="44" fill="#bfe3f5"/>'
        s += f'<path d="M{x+w-60} {y-30} q20 -40 40 0" {st("#5f9e4f",3)}/><rect x="{x+w-70}" y="{y-10}" width="56" height="16" fill="#d77a4a" stroke="{OL}" stroke-width="3"/>'
        s += gants(x + w / 2, y - 6, 0.45, -12)
    return s

# ---------------------------------------------------------------- la chambre d'hôpital
def chambre_hop(t, night=False, alarm=0.0):
    s = wall(-500, -300, 2200, 1750, '#c4d2de', '#a9bccb', stripes='#d0dce6')
    s += tiles(-500, 1440, 2200, 600, '#dfe5ea', '#c8d0d7') + baseboard(-500, 1430, 2200, '#e9eef3')
    s += f'<rect x="760" y="280" width="400" height="500" fill="{"#1d1840" if night else "#8fb3d9"}"/>'
    if night:
        s += f'<circle cx="1060" cy="380" r="40" fill="#fff6d8"/>' + ''.join(f'<rect x="{780+k*70}" y="{600-(k*37)%120}" width="50" height="{180+(k*37)%120}" fill="#2d2a5a"/>' for k in range(6))
        s += ''.join(f'<rect x="{790+k*70}" y="{640-(k*37)%120+j*40}" width="12" height="14" fill="#ffd27a"/>' for k in range(6) for j in range(3) if (k + j) % 2)
    else:
        for k in range(9): s += f'<rect x="760" y="{290+k*40}" width="400" height="18" fill="#e9eef3" opacity=".8"/>'
    s += f'<rect x="760" y="280" width="400" height="500" fill="none" stroke="{OL}" stroke-width="8"/>'
    s += f'<path d="M-500 160 L1700 160" stroke="#9aa6b2" stroke-width="10"/>'
    sw = 6 * math.sin(t * 0.7)
    s += f'<path d="M1200 170 L1500 170 L{1490+sw:.0f} 1420 L{1210+sw:.0f} 1420Z" fill="#9fc6c0" stroke="{OL}" stroke-width="4"/>' + ''.join(f'<path d="M{1250+k*60} 180 Q{1260+k*60+sw:.0f} 800 {1250+k*60+sw:.0f} 1410" stroke="#86aea8" stroke-width="6" fill="none"/>' for k in range(4))
    s += picture(-200, 380, 200, 150, inner='landscape') + f'<rect x="80" y="420" width="140" height="100" rx="4" {st("#fffdf4",3)}/>' + ''.join(f'<path d="M95 {445+k*18} l{100-k*15} 0" stroke="#9aa" stroke-width="4"/>' for k in range(4))
    # perfusion
    s += f'<path d="M1080 420 L1080 1440 M1030 1440 L1130 1440" stroke="#888" stroke-width="10"/><rect x="1045" y="420" width="70" height="110" rx="10" fill="#cfe8ff" stroke="{OL}" stroke-width="3"/>'
    d = (t * 1.2) % 1
    s += f'<circle cx="1080" cy="{545 + d*50:.0f}" r="5" fill="#9fd0ff" opacity="{1-d:.2f}"/><path d="M1080 540 Q1060 900 760 1100" fill="none" stroke="#aac" stroke-width="3"/>'
    # table de nuit + fleurs + photo
    s += f'<rect x="-420" y="1120" width="220" height="320" {st("#e9eef3",4)}/><path d="M-360 1120 L-350 1040 L-290 1040 L-280 1120Z" {st("#bfe3f5",3)}/>'
    s += ''.join(f'<circle cx="{-345+k*20}" cy="{1020-(k%2)*16}" r="14" fill="{c}" stroke="{OL}" stroke-width="2.5"/>' for k, c in enumerate(('#f39ab0', '#ffd23f', '#f39ab0', '#ffffff')))
    s += f'<rect x="-270" y="1040" width="60" height="80" rx="4" {st("#b8873f",3)}/><rect x="-262" y="1048" width="44" height="54" fill="#ffe2b0"/>'
    if night: s += '<rect x="-500" y="-300" width="2200" height="2400" fill="#1d1840" opacity=".42"/><ellipse cx="-200" cy="980" rx="420" ry="360" fill="url(#glow)" opacity=".5"/>'
    if alarm > 0: s += f'<rect x="-500" y="-300" width="2200" height="2400" fill="#ff2a2a" opacity="{alarm:.3f}"/>'
    return s

def moniteur(x, y, t, flat=False, sc=1.0, machines=False):
    s = f'<g transform="translate({x} {y}) scale({sc})"><path d="M120 200 L120 760" stroke="#888" stroke-width="12"/>'
    s += f'<rect x="-10" y="-20" width="260" height="210" rx="16" {st("#2f3a44",5)}/><rect x="10" y="0" width="220" height="150" fill="#0d1a14"/>'
    if flat:
        s += f'<path d="M10 85 L230 85" stroke="#ff4a4a" stroke-width="5"/>' + txt(190, 40, '0', 34, '#ff4a4a')
        if (t * 2) % 1 < .5: s += f'<circle cx="30" cy="25" r="10" fill="#ff4a4a"/>'
    else:
        ph = t % 1.0
        pts = ' '.join(f'{10 + i*4},{85 - (45 if abs(((i/55) - ph) % 1) < 0.025 else 0)}' for i in range(56))
        s += f'<polyline points="{pts}" fill="none" stroke="#5dff9a" stroke-width="4"/>' + txt(195, 40, '62', 30, '#5dff9a')
    return s + '</g>'

def lit(x, y, w=760):
    s = f'<rect x="{x-20}" y="{y-330}" width="40" height="440" rx="10" {st("#c9ccd2",4)}/><rect x="{x}" y="{y-300}" width="70" height="20" fill="#c9ccd2"/>'
    s += f'<path d="M{x+30} {y-210} Q{x+20} {y-310} {x+220} {y-300} Q{x+420} {y-290} {x+410} {y-210}Z" {st("#ffffff",4)}/>'   # oreiller
    return s

def drap(x, y, w=760):
    return (f'<path d="M{x} {y} Q{x+w*0.5} {y-30} {x+w} {y+10} L{x+w} {y+250} L{x} {y+250}Z" {st("#e8eef4",4)}/>'
            f'<path d="M{x} {y+20} Q{x+w*0.5} {y-10} {x+w} {y+30}" fill="none" stroke="#c4d2de" stroke-width="6"/>'
            f'<rect x="{x}" y="{y+250}" width="{w}" height="80" {st("#9aa3ad",4)}/><circle cx="{x+80}" cy="{y+350}" r="22" fill="#3a3d44"/><circle cx="{x+w-80}" cy="{y+350}" r="22" fill="#3a3d44"/>')

def maman_lit(T, u, mx=330, my=820, sc=1.9, eyes_closed=True, expr='neutre', mouth=0.0, head=None, arm_r=(30, 60), tubes=False):
    s = perso('maman_malade', mx, my, sc, expr=expr, look=0,
              pose=dict(blink=1.0 if eyes_closed else blink(u, .6, 3.4), head=(-12 if eyes_closed else -4 + 2 * math.sin(u * 1.1)) if head is None else head,
                        lookY=6, mouth=mouth, bob=(0 if eyes_closed else 1.2 * math.sin(u * 1.2)), arm_l=(30, 60), arm_r=arm_r, noshadow=True))
    if tubes:
        s += f'<path d="M{mx-30} {my+105*sc:.0f} Q{mx-10} {my+120*sc:.0f} {mx+30} {my+105*sc:.0f} L{mx+26} {my+86*sc:.0f} L{mx-26} {my+86*sc:.0f}Z" fill="#cfe8ff" fill-opacity=".8" stroke="{OL}" stroke-width="3"/>'
        s += f'<path d="M{mx+20} {my+115*sc:.0f} Q{mx+220} {my+260*sc:.0f} {mx+520} {my+160}" fill="none" stroke="#9fb0c0" stroke-width="12"/>'
    return s

def respirateur(x, y, t):
    k = 0.5 + 0.5 * math.sin(t * 2.2)
    s = f'<rect x="{x}" y="{y}" width="220" height="380" rx="14" {st("#c9ccd2",4)}/><rect x="{x+20}" y="{y+20}" width="180" height="110" fill="#0d1a14"/>'
    s += f'<path d="M{x+30} {y+90} q20 -40 40 0 t40 0 t40 0 t40 0" fill="none" stroke="#7fd4ff" stroke-width="4"/>'
    s += f'<rect x="{x+70}" y="{y+170 + 60*(1-k):.0f}" width="80" height="{120 + 60*k:.0f}" rx="10" fill="#bfe3f5" stroke="{OL}" stroke-width="3"/>'
    return s

# ---------------------------------------------------------------- 1. le cœur s'arrête (0 - 5.15)
MX, MY = 330, 820
def s_choc(T):
    u = T - K['choc']
    al = 0.18 * (0.5 + 0.5 * math.sin(u * 9))
    s = chambre_hop(u, alarm=al)
    s += lit(40, 1180) + maman_lit(T, u, MX, MY) + drap(20, 1150)
    s += moniteur(560, 560, u, flat=True)
    crie = talk(T, K['crie'], K['crie_end'])
    s += perso('medecin', 860, 800, 2.0, expr='colere' if crie else 'choc', look=-12,
               pose=dict(blink=blink(u, .3), mouth=crie, head=-6 + 4 * math.sin(u * 6) * (crie > 0), bob=1.5 * math.sin(u * 3), arm_l=(lerp(20, 60, seg(u, 1.0, 1.4)), 40), arm_r=(30, 50)))
    sh = seg(u, 0.25, 0.35)
    s += perso('heros', 640 + 4 * math.sin(u * 40) * sh * (1 - seg(u, .6, .9)), 900, 2.2, back=True,
               pose=dict(head=lerp(0, 10, sh), bob=1.5 * math.sin(u * 2.5), arm_l=(14, 6), arm_r=(14, 6)))
    cx, cy, z = keys(u, [(0, (420.0, 1000.0, 1.8)), (0.6, (540.0, 1000.0, 1.0)), (1.6, (560.0, 980.0, 1.05)), (K['crie'] - K['choc'] + .3, (800.0, 900.0, 1.45)), (K['dix'] + .1, (780.0, 900.0, 1.55))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 2. dix secondes (5.0 - 6.55)
def s_dix(T):
    u = T - K['dix']
    s = '<rect x="-400" y="-200" width="1880" height="2400" fill="#1a1d24"/>'
    s += moniteur(100, 500, u, flat=True, sc=3.4)
    n = max(1, 10 - int(u / 0.16))
    p = (u / 0.16) % 1
    s += f'<g transform="translate(540 1500) scale({1 + .15*(1-p):.2f})"><circle r="170" fill="#ff2a2a" opacity=".2"/><circle r="140" fill="none" stroke="#ff4a4a" stroke-width="12"/>'
    s += f'<path d="M0 -140 A140 140 0 {1 if n > 5 else 0} 1 {140*math.sin(2*math.pi*n/10):.1f} {-140*math.cos(2*math.pi*n/10):.1f}" fill="none" stroke="#fff" stroke-width="12"/>' + txt(0, 44, f'{n}', 130, '#fff') + '</g>'
    s += f'<rect x="-400" y="-200" width="1880" height="2400" fill="#ff2a2a" opacity="{.12*(0.5+0.5*math.sin(u*9)):.3f}"/>'
    cx, cy, z = keys(u, [(0, (540.0, 900.0, 1.2)), (1.5, (540.0, 1000.0, 1.0))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 3. quelques jours, branchée à des machines (6.4 - 10.75)
def s_machines(T):
    u = T - K['oui']
    s = chambre_hop(u + 4)
    s += respirateur(560, 760, u) + moniteur(820, 520, u, flat=False)
    s += lit(40, 1180) + maman_lit(T, u, MX, MY, tubes=True) + drap(20, 1150)
    for k in range(3): s += f'<path d="M{MX+60+k*20} {1000+k*10} Q{MX+300} {900+k*40} {820} {700+k*20}" fill="none" stroke="{("#ffd23f","#7fd4ff","#ff9ab0")[k]}" stroke-width="5"/>'
    # calendrier : quelques jours
    s += f'<rect x="80" y="400" width="190" height="200" rx="8" {st("#f4f4f4",4)}/><rect x="80" y="400" width="190" height="46" fill="#d94f4f" stroke="{OL}" stroke-width="4"/>' + txt(175, 540, f'J+{1 + int(u*0.9)}', 54, '#2b2320')
    cx, cy, z = keys(u, [(0, (520.0, 1000.0, 1.0)), (2.5, (480.0, 960.0, 1.15)), (4.3, (460.0, 940.0, 1.22))])
    return font() + gris(camera(s, cx, cy, z), seg(T, K['oui'] + .1, K['oui'] + .7))

# ---------------------------------------------------------------- 4. hier soir, elle t'a serré la main (10.6 - 18.35)
def s_hier(T):
    u = T - K['hier']
    s = chambre_hop(u, night=True)
    s += moniteur(820, 520, u, flat=False, sc=0.9)
    s += lit(40, 1180)
    qt = talk(T, K['quote'], K['quote_end'])
    s += maman_lit(T, u, MX, MY, eyes_closed=False, expr='sourire' if qt == 0 else 'triste', mouth=qt, head=keys(u, [(0, -2.0), (2.5, 6.0)]), arm_r=(70, 30))
    s += drap(20, 1150)
    nod = seg(T, K['promis'], K['promis'] + .3) * (1 - seg(T, K['promis'] + .5, K['promis'] + .8))
    s += perso('heros', 760, 820, 2.0, expr='pleure' if T > K['promis'] else 'triste', look=-12,
               pose=dict(blink=blink(u, 1.2), head=-6 + 10 * nod, lookY=4, bob=1.2 * math.sin(u * 1.6), arm_l=(60, 40), arm_r=(14, 6), noshadow=True))
    hx = 560; hy = 1080   # les deux mains jointes sur le drap
    s += f'<ellipse cx="{hx}" cy="{hy}" rx="40" ry="26" {st("#efd2be",3)}/><ellipse cx="{hx+30}" cy="{hy-6}" rx="34" ry="24" {st("#f4c6a0",3)}/>'
    s += txt(-260 + 0, 0, '', 10)
    lab = seg(u, 0.2, 0.6) * (1 - seg(u, 2.0, 2.4))
    out = camera(s, *keys(u, [(0, (560.0, 1000.0, 1.25)), (1.2, (520.0, 1000.0, 1.0)), (K['quote'] - K['hier'], (420.0, 900.0, 1.35)), (K['promis'] - K['hier'], (520.0, 940.0, 1.3)), (7.8, (640.0, 900.0, 1.45))]))
    out += '<rect width="1080" height="1920" fill="#ff9a3a" opacity=".07"/>'
    if lab > 0: out += f'<g opacity="{lab:.2f}"><rect x="340" y="230" width="400" height="100" rx="20" fill="#000" opacity=".45"/>' + txt(540, 300, 'HIER SOIR', 56, '#fff6d8') + '</g>'
    return font() + out

# ---------------------------------------------------------------- 5. ta petite sœur court dans le couloir (18.2 - 25.15)
def couloir_hop(t):
    s = wall(-500, -300, 2400, 1700, '#d6e0e8', '#bccbd6')
    s += tiles(-500, 1400, 2400, 700, '#e6ebef', '#cfd6db') + f'<path d="M-500 1400 L1900 1400" stroke="#8fb3d9" stroke-width="14"/>'
    for k in range(4):
        x = -400 + k * 560
        s += f'<rect x="{x}" y="560" width="260" height="840" {st("#8fb3d9",5)}/><rect x="{x+40}" y="620" width="180" height="200" fill="#e9eef3" stroke="{OL}" stroke-width="3"/><circle cx="{x+220}" cy="1000" r="14" fill="#e9e4da" stroke="{OL}" stroke-width="3"/>'
        s += f'<rect x="{x+60}" y="480" width="140" height="56" rx="8" {st("#ffffff",3)}/>' + txt(x + 130, 522, f'{212 + k}', 36, '#3f5a8a')
        s += f'<rect x="{x+300}" y="1100" width="200" height="40" rx="8" {st("#5a8ab0",3)}/><rect x="{x+310}" y="1140" width="14" height="260" fill="#3a3d44"/><rect x="{x+476}" y="1140" width="14" height="260" fill="#3a3d44"/>'
    for k in range(6):
        x = -300 + k * 400
        s += f'<rect x="{x}" y="60" width="240" height="40" rx="10" fill="#fff6d8" stroke="{OL}" stroke-width="3"/><ellipse cx="{x+120}" cy="200" rx="260" ry="180" fill="url(#glow)" opacity=".18"/>'
    s += f'<rect x="1500" y="300" width="300" height="90" rx="10" {st("#3fae5a",4)}/>' + txt(1650, 362, 'SORTIE', 46, '#fff')
    return s

def dessin(x, y, sc=1.0, rot=0):
    s = f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc:.2f})"><rect x="-130" y="-100" width="260" height="200" fill="#fffdf4" stroke="{OL}" stroke-width="4"/>'
    s += f'<circle cx="80" cy="-60" r="20" fill="#ffd23f"/><path d="M-130 70 Q0 40 130 70 L130 100 L-130 100Z" fill="#7be07b"/>'
    for dx, h, c in ((-60, 70, '#c27080'), (10, 50, '#ff8fb0')):
        s += f'<circle cx="{dx}" cy="{30-h}" r="16" fill="none" stroke="{OL}" stroke-width="4"/><path d="M{dx} {46-h} L{dx} {70} M{dx-18} {60-h*0.4} L{dx+18} {60-h*0.4} M{dx} 70 l-12 20 M{dx} 70 l12 20" stroke="{c}" stroke-width="5"/>'
    s += f'<path d="M-25 -40 q-8 -12 0 -16 q8 -2 8 8 q0 -10 8 -8 q8 4 0 16 l-8 10z" fill="#ff4a6a"/>' + txt(0, -66, 'MAMAN', 30, '#d94f4f')
    return s + '</g>'

def s_couloir(T):
    u = T - K['court']
    s = couloir_hop(u)
    run_end = K['revoir'] - K['court'] - 0.2
    x = keys(u, [(0, -200.0), (run_end, 700.0)])
    if u < run_end:
        s += perso_profil('petite', x, 960, 1.5, expr='neutre', facing=1, pose=dict(marche(x + 200, 1.5, run=True), arm_f=(70, 30)))
        s += dessin(x + 120, 1180, 0.55, -10 + 8 * math.sin(u * 12))
    else:
        v = u - run_end
        s += perso('petite', 700, 960, 1.5, expr='triste', look=8, pose=dict(blink=blink(v, .2), head=keys(v, [(0, 0.0), (1.0, 8.0)]), lookY=lerp(0, 6, seg(v, .8, 1.4)),
                   bob=-2 * math.sin(v * 9) * (1 - seg(v, 0, .6)), arm_l=(30, 70), arm_r=(30, 70)))
        s += dessin(700, 1310, 0.6, -3)
    cx, cy, z = keys(T, [(K['court'], (300.0, 1100.0, 1.05)), (K['petite'], (520.0, 1150.0, 1.2)), (K['revoir'] - .2, (700.0, 1180.0, 1.25)), (K['revoir'] + .4, (700.0, 1180.0, 1.7)), (K['si_oui'] + .2, (700.0, 1130.0, 1.95))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 6. si tu dis oui… mais tu trahis (25.0 - 29.55)
def s_si_oui(T):
    u = T - K['si_oui']
    s = chambre_hop(u + 9)
    tr = seg(T, K['trahis'], K['trahis'] + .5)
    if tr > .5: s += respirateur(560, 760, u)
    s += moniteur(820, 520, u, flat=False)
    s += lit(40, 1180) + maman_lit(T, u, MX, MY, eyes_closed=tr > .5, expr='sourire', head=4 if tr < .5 else -12, arm_r=(80, 40) if tr < .5 else (30, 60), tubes=tr > .5)
    s += drap(20, 1150)
    s += perso('petite', 620, 980, 1.5, expr='pleure' if tr > .5 else 'joie', look=-10, pose=dict(blink=blink(u, .3), head=-8, bob=1.5 * math.sin(u * 3), arm_l=(110, 20), arm_r=(14, 6)))
    s += dessin(380, 1120, 0.5, -8)
    cx, cy, z = keys(u, [(0, (500.0, 1000.0, 1.1)), (K['trahis'] - K['si_oui'], (460.0, 980.0, 1.25)), (4.6, (520.0, 1000.0, 1.05))])
    return gris(camera(s, cx, cy, z), tr)

# ---------------------------------------------------------------- 7. si tu dis non… trente secondes trop tard (29.4 - 34.55)
def s_si_non(T):
    u = T - K['si_non']
    s = chambre_hop(u + 13)
    s += moniteur(560, 560, u, flat=True)
    s += lit(40, 1180) + maman_lit(T, u, MX, MY, expr='sourire', arm_r=(70, 30)) + drap(20, 1150)
    s += perso('heros', 760, 820, 2.0, expr='pleure', look=-12, pose=dict(blink=blink(u, 1.2), head=-10, lookY=6, bob=1.2 * math.sin(u * 1.4), arm_l=(60, 40), arm_r=(14, 6), noshadow=True))
    s += f'<ellipse cx="560" cy="1080" rx="40" ry="26" {st("#efd2be",3)}/><ellipse cx="590" cy="1074" rx="34" ry="24" {st("#f4c6a0",3)}/>'
    # la porte s'ouvre : ta sœur, le dessin tombe
    ar = seg(T, K['tard'], K['tard'] + .5)
    if ar > 0:
        s += f'<rect x="-480" y="420" width="380" height="1020" fill="#e6ebef"/>'
        s += perso('petite', -290, 980, 1.5, expr='pleure' if T > K['tard'] + 1.2 else 'choc', look=12, pose=dict(blink=blink(u, .5), head=4, arm_l=(14, 6), arm_r=(14, 6)))
        f = seg(T, K['tard'] + 1.0, K['tard'] + 1.8)
        s += dessin(-230 + 60 * f, lerp(1240, 1500, f), 0.5, lerp(-5, 60, f))
        s += f'<path d="M-480 420 L{-480 + 380*(1-ar):.0f} 380 L{-480 + 380*(1-ar):.0f} 1480 L-480 1440Z" {st("#8fb3d9",4)}/>'
    s += f'<rect x="-500" y="400" width="20" height="1040" fill="{OL}"/>'
    cx, cy, z = keys(T, [(K['si_non'], (500.0, 980.0, 1.1)), (K['tard'] - .2, (520.0, 1000.0, 1.0)), (K['tard'] + .5, (20.0, 1080.0, 1.15)), (K['final'] + .2, (-60.0, 1120.0, 1.35))])
    return gris(camera(s, cx, cy, z), seg(T, K['tard'], K['tard'] + .6))

# ---------------------------------------------------------------- 8. la question + outro
HX = 600
def s_final(T):
    u = T - K['final']
    al = 0.1 * (0.5 + 0.5 * math.sin(u * 9))
    s = chambre_hop(u + 17, alarm=al)
    s += lit(40, 1180) + maman_lit(T, u, MX, MY) + drap(20, 1150) + moniteur(820, 520, u, flat=True)
    s += perso('medecin', 1000, 800, 1.9, expr='choc', look=-10, pose=dict(blink=blink(u, .4), head=-4, bob=1.2 * math.sin(u * 3), arm_l=(40, 60), arm_r=(40, 60)))
    if T < K['turn']:
        s += perso('heros', HX, 880, 2.2, back=True, pose=dict(head=keys(u, [(0, -6.0), (1.0, 2.0)]), bob=1.5 * math.sin(u * 2.2), arm_l=(10, 4), arm_r=(10, 4)))
    elif T < K['turn'] + .2:
        sq = 1 - 0.9 * seg(T, K['turn'], K['turn'] + .2)
        s += f'<g transform="translate({HX} 0) scale({sq:.3f} 1) translate(-{HX} 0)">' + perso('heros', HX, 880, 2.2, back=True, pose=dict(arm_l=(10, 4), arm_r=(10, 4))) + '</g>'
    else:
        t0 = K['turn'] + .2
        sq = 0.1 + 0.9 * seg(T, t0, t0 + .2)
        tk = talk(T, t0 + .05, K['q_end'])
        shrug = seg(T, K['q_end'] - 0.9, K['q_end'] - 0.5)
        c0 = K['cases']
        look = keys(T, [(c0 + .2, 0.0), (c0 + .6, -9.0), (c0 + 1.4, -9.0), (c0 + 1.9, 9.0), (c0 + 2.6, 9.0), (c0 + 3.0, 0.0)])
        s += (f'<g transform="translate({HX} 0) scale({sq:.3f} 1) translate(-{HX} 0)">'
              + perso('heros', HX, 880, 2.2, expr='pleure' if T < K['cases'] else 'triste', look=look,
                      pose=dict(mouth=tk, blink=blink(u, .3, 2.3), brow=0.8 * shrug, head=keys(T, [(t0, 0.0), (K['q_end'] - .8, 6.0), (c0 + .6, -4.0), (c0 + 1.9, 4.0)]),
                                arm_l=(lerp(10, 26, shrug), lerp(4, 95, shrug)), arm_r=(lerp(10, 26, shrug), lerp(4, 95, shrug)),
                                bob=1.5 * math.sin(u * 2.4) - 3 * shrug * (1 - seg(T, K['q_end'] - .3, K['q_end'] + .2)))) + '</g>')
    cx, cy, z = keys(T, [(K['final'], (560.0, 1000.0, 1.0)), (K['turn'], (600.0, 1040.0, 1.08)), (K['turn'] + .4, (600.0, 1090.0, 1.2)), (END, (600.0, 1080.0, 1.3))])
    return font() + camera(s, cx, cy, z) + choix(T) + cta(T)

def choix(T):
    """deux cases au-dessus de sa tête : Tu réanimes / Tu tiens parole"""
    if T < K['cases']: return ''
    s = ''
    for k, (t_, col, t0) in enumerate((('TU RÉANIMES', '#3fae5a', K['cases']), ('TU TIENS PAROLE', '#d9483b', K['cases'] + .25))):
        g = seg(T, t0, t0 + 0.28)
        if g <= 0: continue
        pop = g + 0.12 * math.sin(g * math.pi)
        x = 290 + k * 500; y = 520 + 6 * math.sin(T * 2.2 + k * 1.6)
        hl = 0.5 + 0.5 * math.sin(T * 3 + k * math.pi)
        s += (f'<g transform="translate({x:.0f} {y:.1f}) scale({pop:.3f})">'
              f'<rect x="-240" y="-78" width="480" height="156" rx="34" fill="#000" opacity=".25" transform="translate(6 10)"/>'
              f'<rect x="-240" y="-78" width="480" height="156" rx="34" fill="{col}" stroke="#fff" stroke-width="{8 + 3*hl:.1f}"/>'
              + txt(0, 20, t_, min(60, int(720 / len(t_))), '#fff', 'middle', f'stroke="{OL}" stroke-width="3" paint-order="stroke"') + '</g>')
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

SCENES = [(K['choc'], K['dix'] + .15, s_choc), (K['dix'], K['oui'] + .15, s_dix), (K['oui'], K['hier'] + .15, s_machines), (K['hier'], K['court'] + .15, s_hier),
          (K['court'], K['si_oui'] + .15, s_couloir), (K['si_oui'], K['si_non'] + .15, s_si_oui), (K['si_non'], K['final'] + .15, s_si_non), (K['final'], END, s_final)]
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
    for k in range(int(K['oui'] / 0.5)): SFX.append((0.1 + k * 0.5, 'alarme', 0.3))          # alarme du moniteur
    SFX.append((K['dix'] + .05, 'bip', 0.3))
    for k in range(int((K['hier'] - K['oui']) / 1.4)): SFX.append((K['oui'] + .5 + k * 1.4, 'souffle_machine', 0.3))
    for k in range(int((K['court'] - K['hier']) / 1.0)): SFX.append((K['hier'] + .3 + k * 1.0, 'bip_doux', 0.12))
    pas_marche(K['court'], K['revoir'] - .2, lambda u: keys(u, [(0, -200.0), (K['revoir'] - K['court'] - .2, 700.0)]) + 200, 1.5, True, 0.3, 'pas')
    for k in range(int((K['si_non'] - K['trahis']) / 1.4) + 1): SFX.append((K['trahis'] + .5 + k * 1.4, 'souffle_machine', 0.25))
    SFX.append((K['tard'] + .05, 'porte', 0.4)); SFX.append((K['tard'] + 1.75, 'papier', 0.3))
    for k in range(int((K['cases'] - K['final']) / 0.5)): SFX.append((K['final'] + k * 0.5, 'alarme', 0.15))
    SFX.append((K['cases'], 'bulle', 0.3)); SFX.append((K['cases'] + .25, 'bulle', 0.3))
    SFX.append((K['cta'] + .75, 'tap', 0.4)); SFX.append((K['cta'] + .8, 'pop', 0.35))
    SFX.append((K['cta'] + 1.55, 'tap', 0.4)); SFX.append((K['cta'] + 1.6, 'ding', 0.35))
    # bruits des personnages (fichiers ElevenLabs), discrets sous la narration
    for t, k in ((0.3, 'v_choc'), (K['promis'] + .3, 'v_sanglot'), (K['revoir'] + .6, 'v_fille'), (K['tard'] + 1.2, 'v_pleurs')):
        if os.path.exists(os.path.join(P, 'bruits', BRUITS[k][0])): SFX.append((t, k, 1.0))

BRUITS = dict(v_choc=('gasp.mp3', 0, .8), v_sanglot=('sanglot.mp3', 0, 1.6), v_fille=('essoufflee.mp3', 0, 1.4), v_pleurs=('pleurs.mp3', 0, 2.0))
SFX_LEVEL = dict(pas=.2, alarme=.12, bip=.2, bip_doux=.06, souffle_machine=.1, porte=.25, papier=.18, bulle=.2,
                 tap=.25, pop=.22, ding=.2, v_choc=.3, v_sanglot=.2, v_fille=.2, v_pleurs=.22)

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
        'tampon': lambda: (lp(noise(.2), .3) * env(.2, .001, .03) + .8 * tone(70, .2) * env(.2, .001, .05)),
        'erreur': lambda: np.concatenate([tone(440, .12) * env(.12, .002, .08), tone(330, .3) * env(.3, .002, .12)]),
        'feutre': lambda: (np.diff(lp(noise(.35), .6), prepend=0) * np.hanning(int(.35*sr))),
        'toc': lambda: (lp(noise(.08), .3) * env(.08, .0005, .01) + tone(600, .08) * env(.08, .0005, .015)),
        'carillon': lambda: (tone(1046, .9) + .4 * tone(1568, .9)) * env(.9, .003, .35),
        'alarme': lambda: np.concatenate([tone(960, .14) * env(.14, .002, .1), np.zeros(int(.04*sr)), tone(960, .14) * env(.14, .002, .1)]),
        'bip': lambda: tone(1000, .6) * env(.6, .002, .5),
        'bip_doux': lambda: tone(880, .08) * env(.08, .002, .04),
        'souffle_machine': lambda: lp(noise(1.0), .05) * np.hanning(int(1.0*sr)),
        'porte': lambda: (lp(noise(.5), .08) * env(.5, .01, .15) + .5 * tone(140, .5) * env(.5, .005, .1)),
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
    TS = [0.3, 1.0, 3.6, 5.6, 8.5, 11.5, 14.5, 17.3, 19.5, 21.6, 23.8, 26.2, 28.3, 30.5, 32.8, 41.2]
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
