"""« Le contrat » animé en entier (~40 s de voix + outro avec cases et appel à l'action). Pas de musique.
Dilemme : ton patron te propose le seul CDI de l'entrepôt ; si tu signes, Michel (58 ans, celui qui t'a tout appris) est licencié.
usage: python3 anim_contrat.py sortie.mp4 dossier_travail [t_debut t_fin]
       PLANCHE=1 python3 anim_contrat.py planche.jpg dossier_travail      (16 images clés)
       AUDIO_SEUL=1 python3 anim_contrat.py sortie.mp4 dossier_travail    (refaire seulement le son)
Les instants clés sont dans K (à recaler sur words.json après l'arrivée de la voix)."""
import sys, os, math, json, subprocess, wave, base64
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
from perso import perso, OL
from profil import perso_profil, marche
from decor import wall, baseboard, planks, tiles, rug, plant, picture, window_night, curtains, wardrobe, shelf_books, shadow, lamp_table
import scenes as S

P = os.path.join(HERE, '..', '..', 'projects', 'contrat')
VOICE_FILE, WORDS_FILE = 'voice.mp3', 'words.json'

class _NoVoice:
    """avant la vraie voix (planche) : bouche qui bouge un peu"""
    def mouth(self, t): return 0.35 + 0.35 * math.sin(t * 23)
VOICE = Voice(os.path.join(P, VOICE_FILE)) if os.path.exists(os.path.join(P, VOICE_FILE)) else _NoVoice()

# ---------------------------------------------------------------- instants clés (s) — estimés, à recaler sur words.json
K = dict(
    bureau=0.0, licencie=1.3, docs=1.75, poste=4.3, maison=5.8, refus=8.3, vitre=10.6,
    souv=12.9, quote=15.2, quote_end=17.3, age=17.9, retraite=20.4, pouce=22.6, rien=24.8,
    signe=26.0, perd=28.2, refuse=30.8, zero=32.9, final=34.6, turn=37.0, q_end=39.2, cases=39.4, cta=39.8, end=42.9)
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

# ---------------------------------------------------------------- l'entrepôt (vu par la vitre, dans le souvenir, quand Michel reste)
def entrepot(t, light=1.0):
    s = '<rect x="-600" y="-400" width="2400" height="2600" fill="#b9c3cc"/>'
    s += ''.join(f'<path d="M{-600+k*240} -400 L{-600+k*240} 480" stroke="#a3adb7" stroke-width="10"/>' for k in range(11))
    s += '<path d="M-600 120 L1800 120 M-600 300 L1800 300" stroke="#a3adb7" stroke-width="10"/>'
    for k in range(5):   # lampes suspendues
        x = -300 + k * 480
        s += f'<path d="M{x} -400 L{x} 40" stroke="{OL}" stroke-width="4"/><path d="M{x-60} 80 L{x+60} 80 L{x+30} 40 L{x-30} 40Z" {st("#e7c66a",3)}/><ellipse cx="{x}" cy="200" rx="260" ry="200" fill="url(#glow)" opacity="{.25*light:.2f}"/>'
    for r in range(3):   # racks bleus à lisses orange, cartons
        x0 = -560 + r * 820
        s += f'<rect x="{x0}" y="300" width="22" height="1000" fill="#3f6fb0" stroke="{OL}" stroke-width="3"/><rect x="{x0+620}" y="300" width="22" height="1000" fill="#3f6fb0" stroke="{OL}" stroke-width="3"/>'
        for j in range(4):
            y = 520 + j * 260
            s += f'<rect x="{x0}" y="{y}" width="642" height="20" fill="#f08a24" stroke="{OL}" stroke-width="3"/>'
            for b in range(4):
                bw, bh = 120 + (b * 37 + j * 13 + r * 7) % 40, 110 + (b * 23 + j * 31) % 70
                bx = x0 + 40 + b * 148
                s += f'<rect x="{bx}" y="{y-bh}" width="{bw}" height="{bh}" {st(("#c8955a","#d9a86a","#b98050")[(b+j+r)%3],3)}/><rect x="{bx+bw/2-12}" y="{y-bh}" width="24" height="{bh}" fill="#e9d2a8" opacity=".6"/>'
    s += f'<rect x="-600" y="1300" width="2400" height="900" fill="#8f979e"/>'
    s += f'<path d="M-600 1420 L1800 1420" stroke="#f2c230" stroke-width="16"/><path d="M-600 1900 L1800 1900" stroke="#f2c230" stroke-width="16" stroke-dasharray="80 50"/>'
    s += f'<rect x="1500" y="700" width="220" height="110" rx="8" {st("#2f4a6a",4)}/>' + txt(1610, 772, 'QUAI 3', 44, '#f2c230')
    return s

def transpalette(x, y, sc=1.0, facing=1):
    s = f'<g transform="translate({x:.0f} {y:.0f}) scale({sc*facing:.2f} {sc:.2f})">'
    s += f'<rect x="-10" y="150" width="300" height="34" fill="#a8784a" stroke="{OL}" stroke-width="3"/>'
    for k in range(2):
        for j in range(2):
            s += f'<rect x="{10+j*140}" y="{40-k*110}" width="130" height="110" {st(("#c8955a","#d9a86a")[(k+j)%2],3)}/>'
    s += f'<rect x="-30" y="184" width="330" height="18" fill="#d6363b" stroke="{OL}" stroke-width="3"/><circle cx="0" cy="210" r="14" fill="#2a2d33"/><circle cx="280" cy="210" r="12" fill="#2a2d33"/>'
    s += f'<path d="M-20 190 L-70 20" stroke="#d6363b" stroke-width="16" stroke-linecap="round"/><path d="M-90 20 L-50 20" stroke="{OL}" stroke-width="14" stroke-linecap="round"/>'
    return s + '</g>'

# ---------------------------------------------------------------- 1. le bureau du patron (0 - 1.9) / vitre (10.6 - 13) / final
WIN = (470, 260, 700, 640)
def bureau_patron(t, michel=None, night=False):
    s = wall(-500, -300, 2200, 1750, '#dcd6c8', '#c6bfae', stripes='#e6e1d5')
    s += tiles(-500, 1440, 2200, 600, '#9aa3ab', '#8a939b') + baseboard(-500, 1430, 2200, '#e9e4da')
    wx, wy, ww, wh = WIN
    s += f'<clipPath id="win"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}"/></clipPath><g clip-path="url(#win)">'
    s += f'<g transform="translate({wx+ww/2} {wy}) scale(.42) translate(-600 0)">' + entrepot(t, 0.5 if night else 1.0) + (michel or '') + '</g>'
    if night: s += f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="#0d0f24" opacity=".55"/>'
    s += f'<path d="M{wx+60} {wy+wh} L{wx+260} {wy}" stroke="#fff" stroke-width="40" opacity=".12"/><path d="M{wx+330} {wy+wh} L{wx+470} {wy}" stroke="#fff" stroke-width="18" opacity=".12"/></g>'
    s += f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="none" stroke="#e9e4da" stroke-width="22"/><path d="M{wx+ww/2} {wy} L{wx+ww/2} {wy+wh}" stroke="#e9e4da" stroke-width="12"/>'
    for k in range(9):   # store vénitien relevé
        s += f'<rect x="{wx-10}" y="{wy-10+k*7}" width="{ww+20}" height="6" fill="#f4f1ea" stroke="{OL}" stroke-width="1"/>'
    # armoire à dossiers + classeurs, horloge, certificat, plante
    s += f'<rect x="-420" y="560" width="380" height="880" {st("#8d969e",4)}/>' + ''.join(f'<rect x="-400" y="{590+k*210}" width="340" height="190" {st("#a3abb3",3)}/><rect x="-270" y="{670+k*210}" width="80" height="14" rx="6" fill="{OL}"/>' for k in range(4))
    s += ''.join(f'<rect x="{-410+k*46}" y="{430+(k%2)*6}" width="40" height="{124-(k%2)*6}" {st(c,3)}/>' for k, c in enumerate(('#d94f4f', '#3f5a8a', '#3fae5a', '#e7b85c', '#7b4bb7', '#d94f4f', '#3f5a8a', '#e7b85c')))
    a = t * 6
    s += f'<circle cx="160" cy="300" r="64" {st("#ffffff",6)}/><path d="M160 300 L160 258" stroke="{OL}" stroke-width="6"/><path d="M160 300 L{160+48*math.sin(math.radians(a)):.0f} {300-48*math.cos(math.radians(a)):.0f}" stroke="#d94f4f" stroke-width="3"/>'
    s += f'<rect x="1260" y="380" width="230" height="170" rx="6" {st("#b8873f",4)}/><rect x="1274" y="394" width="202" height="142" fill="#fffdf4"/>' + txt(1375, 450, 'SÉCURITÉ', 28, '#2b2320') + txt(1375, 500, '365 J', 40, '#3fae5a')
    s += plant(1330, 1440, 1.2, t=t)
    return s

def bureau_desk(docs=True):
    s = f'<rect x="440" y="1080" width="820" height="54" rx="8" {st("#7a5236",4)}/><rect x="470" y="1134" width="760" height="320" {st("#64422a",4)}/><path d="M850 1134 L850 1454" stroke="{OL}" stroke-width="3"/>'
    s += f'<rect x="1000" y="1028" width="200" height="54" rx="4" {st("#e7c66a",3)}/>' + txt(1100, 1066, 'DIRECTION', 28, '#2b2320')
    s += f'<rect x="1110" y="960" width="70" height="70" rx="8" {st("#ffffff",3)}/><path d="M1180 980 q22 6 0 30" fill="none" stroke="{OL}" stroke-width="4"/>'
    if docs:
        s += f'<g transform="translate(700 1066) rotate(-3)"><rect x="-120" y="-16" width="240" height="30" fill="#fff" stroke="{OL}" stroke-width="2.5"/></g>'
        s += f'<g transform="translate(900 1068) rotate(4)"><rect x="-110" y="-14" width="220" height="28" fill="#fff" stroke="{OL}" stroke-width="2.5"/><rect x="-60" y="-8" width="60" height="6" fill="#d94f4f"/></g>'
    return s

PX, PY, PS = 900, 700, 1.9      # le patron derrière son bureau
HX0, HY0, HS0 = 230, 800, 2.15  # toi, côté visiteur

def patron_tend(T, u, reach):
    al = (lerp(20, 84, reach), lerp(40, 4, reach))
    s = perso('patron', PX, PY, PS, expr='neutre', look=-10, pose=dict(blink=blink(u, .6), head=-4 + 1.5 * math.sin(u * 1.3), mouth=0, arm_l=al, arm_r=(30, 50), noshadow=True))
    hx, hy = hand(PX, PY, PS, 'l', *al)
    return s + stylo(hx - 6, hy - 10, -70 * reach + 10, 0.9)

def s_bureau(T):
    u = T - K['bureau']
    s = bureau_patron(u)
    s += patron_tend(T, u, seg(u, 0.1, 0.8))
    s += bureau_desk()
    sh = seg(T, K['licencie'], K['licencie'] + .12)
    shake = 5 * math.sin(u * 40) * sh * (1 - seg(T, K['licencie'] + .3, K['licencie'] + .6))
    s += perso('heros', HX0 + shake, HY0, HS0, expr='choc' if sh > .5 else 'neutre', look=10,
               pose=dict(blink=blink(u, .4) if sh < .5 else 0, head=lerp(2, -4, sh), bob=1.2 * math.sin(u * 2), arm_l=(14, 6), arm_r=(lerp(14, 30, sh), lerp(6, 50, sh))))
    cx, cy, z = keys(u, [(0, (560.0, 1000.0, 1.75)), (0.55, (600.0, 1000.0, 1.05)), (1.2, (520.0, 980.0, 1.1)), (K['docs'] + .2, (420.0, 900.0, 1.35))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 2. les deux feuilles (1.75 - 4.45)
def feuille(x, y, rot, titre, nom, col, stamp=None):
    s = f'<g transform="translate({x} {y}) rotate({rot})"><rect x="-230" y="-310" width="460" height="620" fill="#000" opacity=".22" transform="translate(10 14)"/>'
    s += f'<rect x="-230" y="-310" width="460" height="620" {st("#ffffff",4)}/>' + txt(0, -230, titre, 46, col)
    s += f'<path d="M-180 -200 L180 -200" stroke="{col}" stroke-width="5"/>' + txt(0, -130, nom, 40, '#2b2320')
    s += ''.join(f'<path d="M-180 {-70+k*36} l{340 - (k*53)%120} 0" stroke="#b4bcc6" stroke-width="7"/>' for k in range(8))
    s += f'<path d="M-180 250 l160 0" stroke="#2b2320" stroke-width="3"/>' + txt(-100, 280, 'signature', 22, '#8a929c')
    if stamp: s += stamp
    return s + '</g>'

def s_docs(T):
    u = T - K['docs']
    s = f'<rect x="-400" y="-200" width="1880" height="2400" fill="#7a5236"/>' + ''.join(f'<path d="M-400 {k*90-200} Q540 {k*90-170} 1480 {k*90-210}" stroke="#6a4630" stroke-width="5" fill="none"/>' for k in range(27))
    s += feuille(300, 760, -4, 'CONTRAT CDI', 'à ton nom', '#3fae5a')
    st_ = seg(u, 0.9, 1.05); sc = lerp(2.2, 1.0, st_)
    tampon = (f'<g transform="translate(60 160) rotate(-14) scale({sc:.2f})" opacity="{st_:.2f}"><rect x="-150" y="-50" width="300" height="100" rx="10" fill="none" stroke="#d94f4f" stroke-width="10"/>'
              + txt(0, 18, 'VENDREDI', 54, '#d94f4f') + '</g>') if st_ > 0 else ''
    s += feuille(800, 1180, 5, 'LICENCIEMENT', 'Michel Roux', '#d94f4f', tampon)
    # la main avec le stylo qui hésite au-dessus du CDI
    hx = 330 + 30 * math.sin(u * 2.2); hy = 940 + 14 * math.sin(u * 3.1)
    s += f'<g transform="translate({hx:.0f} {hy:.0f}) rotate(-25)"><path d="M-40 0 L-300 120" stroke="{OL}" stroke-width="76" stroke-linecap="round"/><path d="M-40 0 L-300 120" stroke="#7b4bb7" stroke-width="66" stroke-linecap="round"/>'
    s += f'<ellipse cx="0" cy="0" rx="46" ry="38" {st("#f4c6a0",4)}/></g>' + stylo(hx + 34, hy + 20, 25, 1.2)
    cx, cy, z = keys(u, [(0, (380.0, 820.0, 1.25)), (0.7, (520.0, 960.0, 1.0)), (1.3, (760.0, 1140.0, 1.25)), (2.6, (720.0, 1120.0, 1.35))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 3. un seul poste (4.3 - 5.95)
def badge(x, y, who, label, u, rot=0, dim=False):
    s = f'<g transform="translate({x} {y}) rotate({rot})"><rect x="-150" y="-190" width="300" height="380" rx="14" fill="#000" opacity=".25" transform="translate(8 12)"/>'
    s += f'<rect x="-150" y="-190" width="300" height="380" rx="14" {st("#ffffff",5)}/><clipPath id="b{who}"><rect x="-120" y="-160" width="240" height="250"/></clipPath>'
    s += f'<rect x="-120" y="-160" width="240" height="250" fill="{"#f5d6bf" if who == "michel" else "#d8c8f0"}"/>'
    s += f'<g clip-path="url(#b{who})">' + perso(who, 0, -120, 1.25, expr='sourire' if who == 'michel' else 'neutre', pose=dict(blink=blink(u, 1 if who == 'michel' else 0), noshadow=True)) + '</g>'
    s += f'<rect x="-120" y="-160" width="240" height="250" fill="none" stroke="{OL}" stroke-width="3"/>' + txt(0, 160, label, 50, '#2b2320')
    return s + f'<rect x="-30" y="-214" width="60" height="30" rx="6" fill="#8d969e" stroke="{OL}" stroke-width="3"/></g>'

def s_poste(T):
    u = T - K['poste']
    s = wall(-400, -200, 1880, 2400, '#e9e4da', '#d6d0c2')
    s += f'<rect x="-40" y="260" width="1160" height="1400" rx="16" {st("#f7f7f2",6)}/>' + txt(540, 380, 'POSTE CDI', 74, '#2f4a6a')
    s += f'<rect x="300" y="440" width="480" height="150" rx="14" fill="none" stroke="#3fae5a" stroke-width="8" stroke-dasharray="26 16"/>' + txt(540, 540, '1 PLACE', 64, '#3fae5a')
    s += badge(280, 1020, 'heros', 'TOI', u, -3) + badge(800, 1020, 'michel', 'MICHEL', u, 3)
    vs = seg(u, 0.5, 0.8)
    s += f'<g transform="translate(540 1040) scale({vs + .1*math.sin(math.pi*vs):.2f})"><circle r="70" {st("#d94f4f",5)}/>' + txt(0, 20, 'OU', 56, '#fff') + '</g>'
    cx, cy, z = keys(u, [(0, (540.0, 700.0, 1.2)), (1.6, (540.0, 900.0, 1.0))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 4. ta copine enceinte, l'appartement refusé (5.8 - 10.75)
def studio(t):
    s = wall(-400, -200, 1880, 1640, '#e8d5c4', '#d6bfa9', stripes='#f0e0d2')
    s += planks(-400, 1440, 1880, 560, '#a8784a', '#8f6238') + baseboard(-400, 1430, 1880)
    s += window_night(720, 300, 330, 430, t) + curtains(720, 300, 330, 430, '#5fb3a8', t)
    s += picture(-120, 360, 200, 150) + picture(140, 330, 130, 170, inner='abstract')
    # étendoir avec un petit body de bébé, cartons de déménagement pas défaits
    s += f'<path d="M-330 840 L-90 840 M-310 840 L-330 1430 M-110 840 L-90 1430" stroke="#9aa3ab" stroke-width="8"/>'
    sw = 3 * math.sin(t * 1.4)
    s += f'<g transform="rotate({sw:.1f} -210 840)"><path d="M-250 846 L-170 846 L-160 880 L-176 886 L-178 950 L-242 950 L-244 886 L-260 880Z" {st("#ffe27a",3)}/><circle cx="-210" cy="900" r="10" fill="#ff9ab0"/></g>'
    s += carton(1060, 1300, 240, 140, items=False) + carton(1090, 1170, 190, 130, items=False)
    s += f'<path d="M540 -200 L540 280" stroke="{OL}" stroke-width="5"/><path d="M470 350 L610 350 L575 280 L505 280Z" {st("#f2e3c6",4)}/><ellipse cx="540" cy="420" rx="560" ry="480" fill="url(#glow)" opacity=".28"/>'
    return s

def s_maison(T):
    u = T - K['maison']
    s = studio(u)
    # canapé
    s += f'<rect x="-40" y="1050" width="1000" height="220" rx="40" {st("#7a6a9a",5)}/>'
    ref = seg(T, K['refus'], K['refus'] + .3)
    s += perso('copine', 300, 790, 1.95, expr=('sourire' if ref < .5 else 'triste'), look=lerp(6, 10, ref),
               pose=dict(blink=blink(u, .2), head=keys(u, [(0, 4.0), (1.5, -4.0), (3.0, 3.0)]), sway=3 * math.sin(u * 1.5), bob=1.2 * math.sin(u * 1.4),
                         arm_l=(30, 100), arm_r=(lerp(25, 30, ref), lerp(110, 80, ref)), noshadow=True))
    s += perso('heros', 720, 790, 1.95, expr=('sourire' if ref < .5 else 'triste'), look=lerp(-8, 2, seg(u, 1.4, 2.0)),
               pose=dict(blink=blink(u, 1.1), head=lerp(-4, 6, ref), lookY=lerp(0, 8, seg(u, 1.6, 2.2)), bob=1.2 * math.sin(u * 1.7),
                         arm_l=(40, 75), arm_r=(40, 75), noshadow=True))
    s += f'<rect x="-60" y="1250" width="1040" height="190" rx="30" {st("#6a5a8a",5)}/><rect x="-80" y="1040" width="90" height="300" rx="30" {st("#6a5a8a",5)}/><rect x="930" y="1040" width="90" height="300" rx="30" {st("#6a5a8a",5)}/>'
    # l'ordinateur sur ses genoux, la réponse de l'agence
    s += f'<g transform="translate(700 1185)"><path d="M-130 30 L130 30 L150 54 L-150 54Z" {st("#c9ccd2",4)}/><rect x="-125" y="-150" width="250" height="180" rx="10" {st("#3a3d44",4)}/>'
    s += f'<rect x="-112" y="-138" width="224" height="156" fill="{"#ffffff" if ref < .5 else "#ffe0e0"}"/>'
    if ref < .5:
        s += ''.join(f'<rect x="-96" y="{-120+k*34}" width="{150 - k*20}" height="14" fill="#b4bcc6"/>' for k in range(4))
    else:
        s += txt(0, -70, 'REFUSÉ', 46, '#d94f4f') + txt(0, -24, 'CDI exigé', 28, '#2b2320')
    s += '</g>'
    cx, cy, z = keys(T, [(K['maison'], (520.0, 1000.0, 1.0)), (K['maison'] + 1.6, (420.0, 960.0, 1.15)), (K['refus'] - .1, (560.0, 1000.0, 1.05)), (K['refus'] + .3, (700.0, 1100.0, 1.55)), (K['vitre'] + .2, (690.0, 1080.0, 1.62))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 5. à travers la vitre, Michel (10.6 - 13.05)
def michel_vitre(T, u, x0=300.0):
    """Michel pousse son transpalette dans l'entrepôt (coordonnées de l'entrepôt)"""
    x = x0 + 170 * u
    return transpalette(x + 200, 1060, 1.3) + perso_profil('michel', x, 820, 1.9, expr='sourire', facing=1, pose=dict(marche(170 * u, 1.9), arm_f=(62, 18), arm_b=(55, 22)))

def s_vitre(T):
    u = T - K['vitre']
    s = bureau_patron(u + 3, michel_vitre(T, u))
    s += perso('patron', PX + 120, PY, PS, expr='neutre', look=-10, pose=dict(blink=blink(u, .6), head=-3, arm_l=(30, 60), arm_r=(30, 50), noshadow=True))
    s += bureau_desk()
    turn = seg(u, 0.1, 0.6)
    s += perso('heros', HX0, HY0, HS0, expr='triste', look=lerp(10, 14, turn), pose=dict(blink=blink(u, .8), head=lerp(0, 6, turn), lookY=lerp(0, -4, turn), bob=1.2 * math.sin(u * 2), arm_l=(14, 6), arm_r=(14, 6)))
    cx, cy, z = keys(u, [(0, (440.0, 920.0, 1.3)), (1.0, (720.0, 620.0, 1.25)), (2.45, (720.0, 600.0, 1.55))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 6. le souvenir : le premier jour, les gants (12.9 - 18.05)
def s_souvenir(T):
    u = T - K['souv']
    s = bureau_patron(u + 6, michel_vitre(T, u + 2.4))
    s += '<rect x="-500" y="-300" width="2200" height="2400" fill="#1d1840" opacity=".35"/>'
    s += perso('heros', 330, 760, 2.2, expr='triste', look=6, pose=dict(blink=blink(u, .5, 3.6), head=-4 + 2 * math.sin(u * 1.2), lookY=-4, bob=1.2 * math.sin(u * 1.5), arm_l=(14, 6), arm_r=(14, 6)))
    g = seg(T, K['souv'] + 0.3, K['souv'] + 1.0)
    if g > 0:
        for k, (dx, dy, r) in enumerate(((80, -40, 20), (140, -120, 30))):
            s += f'<circle cx="{330+dx}" cy="{760+dy}" r="{r*seg(T, K["souv"]+.1+k*.12, K["souv"]+.4+k*.12):.0f}" fill="#fff" stroke="{OL}" stroke-width="4"/>'
        bx, by, R = 620, 360, 420 * g
        s += f'<clipPath id="bul"><circle cx="{bx}" cy="{by}" r="{R:.0f}"/></clipPath><g clip-path="url(#bul)">'
        m = f'<g transform="translate({bx} {by-420}) scale(.5) translate(-600 0)">' + entrepot(u) + '</g>'
        m += f'<rect x="{bx-430}" y="{by-430}" width="860" height="860" fill="#ffb060" opacity=".22"/>'
        ku = u - 0.3
        give = seg(ku, 0.9, 1.5)
        al = (lerp(14, 70, give), lerp(6, -10, give))
        qt = talk(T, K['quote'], K['quote_end'])
        m += perso('michel', bx + 150, by - 130, 0.95, expr='sourire', look=-8, pose=dict(blink=blink(ku, 1.3), head=-6 + 3 * math.sin(ku * 2), mouth=qt, arm_l=al, arm_r=(14, 6), noshadow=True))
        hx, hy = hand(bx + 150, by - 130, 0.95, 'l', *al)
        take = seg(ku, 1.8, 2.3)
        m += perso('heros', bx - 150, by - 130, 0.95, expr='sourire' if take > .5 else 'neutre', look=8,
                   pose=dict(blink=blink(ku, .2), head=4, arm_r=(lerp(14, 60, take), lerp(6, -10, take)), arm_l=(14, 6), noshadow=True))
        gx = lerp(hx, bx - 20, take); gy = hy
        m += gants(gx, gy, 0.42, -10)
        s += m + f'</g><circle cx="{bx}" cy="{by}" r="{R:.0f}" fill="none" stroke="{OL}" stroke-width="6"/>'
    cx, cy, z = keys(u, [(0, (480.0, 1000.0, 1.1)), (0.5, (520.0, 880.0, 1.0)), (1.2, (600.0, 560.0, 1.1)), (K['quote'] - K['souv'], (620.0, 380.0, 1.55)), (5.2, (620.0, 360.0, 1.65))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 7. 58 ans, deux ans avant la retraite (17.9 - 22.75)
def vestiaire(t):
    s = wall(-400, -200, 1880, 1640, '#c9d3d9', '#b3bfc7')
    s += tiles(-400, 1440, 1880, 560, '#8f979e', '#7f878e')
    for k in range(4):   # casiers
        x = -380 + k * 150
        s += f'<rect x="{x}" y="500" width="140" height="940" {st(("#5a8ab0","#4a7aa0")[k%2],4)}/>' + ''.join(f'<path d="M{x+35} {540+j*14} l70 0" stroke="#2f4a6a" stroke-width="4"/>' for j in range(4)) + f'<rect x="{x+105}" y="900" width="12" height="44" fill="#e9e4da"/>'
    s += f'<rect x="1000" y="700" width="220" height="300" rx="10" {st("#e9e4da",4)}/><rect x="1020" y="720" width="180" height="120" fill="#3a3d44"/><circle cx="1110" cy="920" r="40" {st("#c9ccd2",3)}/>' + txt(1110, 800, 'CAFÉ', 34, '#f2c230')
    s += f'<rect x="-380" y="1250" width="600" height="40" rx="10" {st("#a8784a",4)}/>'
    return s

def calendrier(x, y, u, cross_n):
    s = f'<g transform="translate({x} {y})"><rect x="-10" y="-10" width="440" height="560" fill="#000" opacity=".2" transform="translate(8 10)"/>'
    s += f'<rect x="-10" y="-10" width="440" height="560" {st("#ffffff",4)}/><rect x="-10" y="-10" width="440" height="110" fill="#d94f4f" stroke="{OL}" stroke-width="4"/>'
    s += txt(210, 66, 'RETRAITE', 56, '#fff')
    for k in range(20):
        cx_, cy_ = 30 + (k % 5) * 80, 150 + (k // 5) * 80
        s += f'<rect x="{cx_-30}" y="{cy_-30}" width="64" height="64" fill="#f4f1ea" stroke="#c9ccd2" stroke-width="2"/>'
        if k < cross_n:
            s += f'<path d="M{cx_-20} {cy_-20} L{cx_+22} {cy_+22} M{cx_+22} {cy_-20} L{cx_-20} {cy_+22}" stroke="#d94f4f" stroke-width="7" stroke-linecap="round"/>'
    s += txt(210, 500, 'encore 2 ans', 40, '#2b2320')
    return s + '</g>'

def s_michel(T):
    u = T - K['age']
    s = vestiaire(u)
    cross = seg(u, 1.0, 1.4)
    s += calendrier(520, 360, u, 12 + int(cross > .5))
    al = (lerp(30, 150, seg(u, 0.4, 0.9)) - 20 * math.sin(u * 7) * cross * (1 - seg(u, 1.5, 1.8)), lerp(30, 20, seg(u, 0.4, 0.9)))
    al = al if u < 2.0 else (lerp(al[0], 14, seg(u, 2.0, 2.5)), lerp(al[1], 6, seg(u, 2.0, 2.5)))
    s += perso('michel', 400, 760, 2.15, expr='sourire' if u > 1.5 else 'neutre', look=8,
               pose=dict(blink=blink(u, .4), head=keys(u, [(0, 4.0), (1.2, 8.0), (2.4, -2.0)]), bob=1.3 * math.sin(u * 1.6), arm_l=(14, 6), arm_r=al))
    cx, cy, z = keys(u, [(0, (480.0, 1000.0, 1.0)), (1.2, (520.0, 860.0, 1.12)), (K['retraite'] - K['age'], (620.0, 760.0, 1.25)), (K['pouce'] - K['age'] + .2, (680.0, 640.0, 1.55))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 8. le signe du pouce, il ne sait rien (22.6 - 26.15)
def s_pouce(T):
    u = T - K['pouce']
    s = bureau_patron(u + 9, '')
    # Michel juste derrière la vitre (au premier plan de l'entrepôt), qui lève le pouce
    up = seg(u, 0.3, 0.7)
    mx, my = 760, 420
    ar = (lerp(14, 140, up), lerp(6, -40, up))
    m = perso('michel', mx, my, 1.55, expr='sourire', look=-10, pose=dict(blink=blink(u, .7), head=4 + 3 * math.sin(u * 2.5), bob=1.2 * math.sin(u * 2), arm_r=ar, arm_l=(14, 6), noshadow=True))
    hx, hy = hand(mx, my, 1.55, 'r', *ar)
    if up > .3: m += pouce(hx, hy, 1.4 * up)
    wx, wy, ww, wh = WIN
    s += f'<g clip-path="url(#win)">{m}<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="#fff" opacity=".08"/></g>'
    s += f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="none" stroke="#e9e4da" stroke-width="22"/><path d="M{wx+ww/2} {wy} L{wx+ww/2} {wy+wh}" stroke="#e9e4da" stroke-width="12"/>'
    # toi, de dos au premier plan, qui le regarde
    s += perso('heros', 330, 820, 2.4, back=True, pose=dict(head=keys(u, [(0, 4.0), (2.0, 8.0), (3.0, -4.0)]), bob=1.2 * math.sin(u * 2), arm_l=(14, 6), arm_r=(14, 6)))
    cx, cy, z = keys(T, [(K['pouce'], (600.0, 900.0, 1.1)), (K['pouce'] + 1.0, (700.0, 760.0, 1.25)), (K['rien'], (760.0, 640.0, 1.6)), (K['signe'] + .2, (770.0, 620.0, 1.75))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 9. si tu signes : la chambre du bébé… (26.0 - 28.35)
def s_signe(T):
    u = T - K['signe']
    s = wall(-400, -200, 1880, 1640, '#f6e3b8', '#ead098', stripes='#fbeccc')
    s += planks(-400, 1440, 1880, 560, '#c08f5e', '#a8784a') + baseboard(-400, 1430, 1880)
    s += f'<rect x="680" y="300" width="360" height="440" fill="url(#sunset)" stroke="#f4efe6" stroke-width="16"/><path d="M860 300 L860 740" stroke="#f4efe6" stroke-width="10"/>'
    s += ''.join(f'<path d="M{-300+k*130} 200 l40 50 l-80 0z" fill="{("#ff9ab0","#7fd4ff","#ffe27a","#7be07b")[k%4]}"/>' for k in range(12))   # fanions
    s += f'<path d="M-300 200 Q400 260 1300 200" fill="none" stroke="{OL}" stroke-width="3"/>'
    # berceau + mobile
    s += f'<rect x="-120" y="1060" width="480" height="40" rx="10" {st("#ffffff",4)}/>' + ''.join(f'<rect x="{-110+k*48}" y="1100" width="16" height="220" fill="#fff" stroke="{OL}" stroke-width="2"/>' for k in range(10))
    s += f'<rect x="-120" y="1300" width="480" height="40" rx="10" {st("#ffffff",4)}/><rect x="-100" y="1340" width="20" height="100" fill="#fff" stroke="{OL}" stroke-width="2"/><rect x="320" y="1340" width="20" height="100" fill="#fff" stroke="{OL}" stroke-width="2"/>'
    s += f'<path d="M120 -200 L120 700" stroke="{OL}" stroke-width="3"/>'
    for k in range(4):
        a = u * 1.2 + k * math.pi / 2; x = 120 + 110 * math.cos(a); y = 760 + 24 * math.sin(a)
        s += f'<path d="M120 700 L{x:.0f} {y-40:.0f}" stroke="{OL}" stroke-width="2"/><circle cx="{x:.0f}" cy="{y:.0f}" r="26" fill="{("#ffe27a","#ff9ab0","#7fd4ff","#7be07b")[k]}" stroke="{OL}" stroke-width="3"/>'
    s += perso('copine', 610, 800, 1.95, expr='sourire', look=8, pose=dict(blink=blink(u, .3), head=-4 + 2 * math.sin(u * 2), sway=3 * math.sin(u * 2), arm_l=(30, 100), arm_r=(30, 105)))
    s += perso('heros', 900, 800, 1.95, expr='sourire', look=-8, pose=dict(blink=blink(u, 1.0), head=4, bob=1.2 * math.sin(u * 2), arm_l=(60, 40), arm_r=(14, 6)))
    for k in range(6):   # petites étoiles chaudes
        p = (u * .5 + k * .17) % 1
        s += f'<circle cx="{200 + k*150}" cy="{700 - 300*p:.0f}" r="{6*(1-p)+2:.1f}" fill="#fff6d8" opacity="{1-p:.2f}"/>'
    cx, cy, z = keys(u, [(0, (500.0, 1000.0, 1.05)), (2.3, (620.0, 960.0, 1.2))])
    return camera(s, cx, cy, z) + '<rect width="1080" height="1920" fill="#ff9a3a" opacity=".06"/>'

# ---------------------------------------------------------------- 10. …mais Michel perd tout (28.2 - 30.95)
def parking_soir(t):
    s = '<rect x="-500" y="-300" width="2200" height="1500" fill="url(#sunset)"/><rect x="-500" y="-300" width="2200" height="1500" fill="#5a4a8a" opacity=".35"/>'
    s += f'<rect x="-500" y="420" width="2200" height="780" {st("#a3adb7",4)}/>' + ''.join(f'<path d="M{-500+k*160} 420 L{-500+k*160} 1200" stroke="#8d969e" stroke-width="6"/>' for k in range(15))
    s += f'<rect x="300" y="560" width="400" height="640" fill="#6b737b" stroke="{OL}" stroke-width="4"/>' + ''.join(f'<path d="M300 {600+k*40} L700 {600+k*40}" stroke="#5a6168" stroke-width="5"/>' for k in range(15))
    s += f'<rect x="-200" y="470" width="600" height="80" rx="8" {st("#2f4a6a",4)}/>' + txt(100, 528, 'ENTREPÔT', 50, '#f2c230')
    s += tiles(-500, 1200, 2200, 900, '#5a5e66', '#50545b') + ''.join(f'<path d="M{-400+k*300} 1300 L{-460+k*300} 1900" stroke="#f2f2f2" stroke-width="10"/>' for k in range(8))
    s += S.car(1000, 1130, '#3a4466', 1.1)
    return s

def s_perd(T):
    u = T - K['perd']
    s = parking_soir(u)
    x = keys(u, [(0, 380.0), (2.7, 860.0)])
    walk = perso_profil('michel', x, 840, 1.95, expr='triste', facing=1, pose=dict(marche(x - 380, 1.95, amp=0.8), arm_f=(55, 45), arm_b=(48, 50), head=8))
    s += walk + carton(x + 10, 1160, 190, 140)
    cx, cy, z = keys(u, [(0, (520.0, 1040.0, 1.1)), (2.7, (700.0, 1060.0, 1.2))])
    return gris(camera(s, cx, cy, z), seg(T, K['perd'], K['perd'] + .4))

# ---------------------------------------------------------------- 11. si tu refuses, Michel reste… et toi tu repars de zéro (30.8 - 34.75)
def s_refuse(T):
    u = T - K['refuse']
    s = entrepot(u)
    x = 120 + 60 * u
    s += transpalette(x + 230, 1210, 1.6)
    wave = seg(u, 0.6, 1.0) * (1 - seg(u, 1.6, 2.0))
    if wave > 0:
        s += perso('michel', x, 880, 2.0, expr='joie', look=0, pose=dict(blink=blink(u, .3), head=4 * math.sin(u * 3), arm_r=(14, 6), arm_l=(150 + 14 * math.sin(u * 12), 20)))
    else:
        s += perso_profil('michel', x, 880, 2.0, expr='sourire', facing=1, pose=dict(marche(60 * u, 2.0), arm_f=(62, 18), arm_b=(55, 22)))
    cx, cy, z = keys(u, [(0, (520.0, 1100.0, 1.0)), (2.2, (560.0, 1060.0, 1.12))])
    return camera(s, cx, cy, z)

def rue(t):
    s = '<rect x="-500" y="-300" width="2200" height="1500" fill="#9aa8c0"/>'
    for k in range(5):
        x = -460 + k * 440; h = 600 + (k * 137) % 300
        s += f'<rect x="{x}" y="{1200-h}" width="400" height="{h}" {st(("#c9b8a0","#b8a890","#d4c4ac")[k%3],4)}/>'
        for r in range(int(h // 160)):
            for c in range(3):
                s += f'<rect x="{x+40+c*120}" y="{1200-h+40+r*160}" width="80" height="100" fill="#e9eef3" stroke="{OL}" stroke-width="3"/>'
    s += f'<rect x="740" y="900" width="300" height="140" rx="8" {st("#ffffff",4)}/>' + txt(890, 960, 'À LOUER', 44, '#d94f4f') + txt(890, 1010, 'CDI exigé', 30, '#2b2320')
    s += tiles(-500, 1200, 2200, 900, '#8f979e', '#7f878e')
    return s

def s_zero(T):
    u = T - K['zero']
    s = rue(u)
    x = keys(u, [(0, 1100.0), (1.8, 560.0)])
    s += perso_profil('heros', x, 840, 1.95, expr='triste', facing=-1, pose=dict(marche(1100 - x, 1.95, amp=1 - seg(u, 1.6, 1.8)), arm_f=(55, 45), arm_b=(48, 50), head=10))
    s += carton(x - 200, 1150, 190, 140, items=False)
    s += perso('copine', 200, 840, 1.95, expr='triste', look=8, pose=dict(blink=blink(u, .5), head=-4, arm_l=(30, 100), arm_r=(30, 105)))
    cx, cy, z = keys(u, [(0, (700.0, 1060.0, 1.1)), (1.85, (440.0, 1040.0, 1.15))])
    return font() + gris(camera(s, cx, cy, z), seg(T, K['zero'] + .3, K['zero'] + .8))

# ---------------------------------------------------------------- 12. le bureau, le soir : la question + outro
HX = 540
def s_final(T):
    u = T - K['final']
    s = bureau_patron(u + 12, '', night=True)
    s += '<rect x="-500" y="-300" width="2200" height="2400" fill="#1d1840" opacity=".28"/>'
    s += f'<ellipse cx="760" cy="1060" rx="420" ry="260" fill="url(#glow)" opacity=".45"/>'
    s += bureau_desk(docs=False)
    s += f'<g transform="translate(760 1066) rotate(-2)"><rect x="-130" y="-16" width="260" height="30" fill="#fff" stroke="{OL}" stroke-width="2.5"/></g>' + stylo(800, 1044, 80, 0.8)
    s += f'<path d="M1180 1080 L1180 960 L1110 900" fill="none" stroke="{OL}" stroke-width="8"/><path d="M1060 930 L1130 860 L1160 900 L1090 970Z" {st("#3a3d44",3)}/><rect x="1140" y="1066" width="80" height="16" rx="6" fill="#3a3d44"/>'
    if T < K['turn']:
        s += perso('heros', HX, 860, 2.15, back=True, pose=dict(head=keys(u, [(0, -4.0), (1.0, 4.0)]), bob=1.5 * math.sin(u * 2.2), arm_l=(10, 4), arm_r=(10, 4)))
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
    cx, cy, z = keys(T, [(K['final'], (640.0, 1000.0, 1.0)), (K['turn'], (600.0, 1040.0, 1.08)), (K['turn'] + .4, (560.0, 1080.0, 1.2)), (END, (550.0, 1070.0, 1.3))])
    return font() + camera(s, cx, cy, z) + choix(T) + cta(T)

def choix(T):
    """deux cases au-dessus de sa tête : Tu signes / Tu refuses"""
    if T < K['cases']: return ''
    s = ''
    for k, (t_, col, t0) in enumerate((('TU SIGNES', '#3fae5a', K['cases']), ('TU REFUSES', '#d9483b', K['cases'] + .25))):
        g = seg(T, t0, t0 + 0.28)
        if g <= 0: continue
        pop = g + 0.12 * math.sin(g * math.pi)
        x = 290 + k * 500; y = 520 + 6 * math.sin(T * 2.2 + k * 1.6)
        hl = 0.5 + 0.5 * math.sin(T * 3 + k * math.pi)
        s += (f'<g transform="translate({x:.0f} {y:.1f}) scale({pop:.3f})">'
              f'<rect x="-225" y="-78" width="450" height="156" rx="34" fill="#000" opacity=".25" transform="translate(6 10)"/>'
              f'<rect x="-225" y="-78" width="450" height="156" rx="34" fill="{col}" stroke="#fff" stroke-width="{8 + 3*hl:.1f}"/>'
              + txt(0, 22, t_, 60, '#fff', 'middle', f'stroke="{OL}" stroke-width="3" paint-order="stroke"') + '</g>')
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

SCENES = [(K['bureau'], K['docs'] + .15, s_bureau), (K['docs'], K['poste'] + .15, s_docs), (K['poste'], K['maison'] + .15, s_poste),
          (K['maison'], K['vitre'] + .15, s_maison), (K['vitre'], K['souv'] + .15, s_vitre), (K['souv'], K['age'] + .15, s_souvenir),
          (K['age'], K['pouce'] + .15, s_michel), (K['pouce'], K['signe'] + .15, s_pouce), (K['signe'], K['perd'] + .15, s_signe),
          (K['perd'], K['refuse'] + .15, s_perd), (K['refuse'], K['zero'] + .15, s_refuse), (K['zero'], K['final'] + .15, s_zero), (K['final'], END, s_final)]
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
    for k in range(int(K['docs'] / 1.0) + 1): SFX.append((0.2 + k * 1.0, 'tic', 0.25))      # horloge du bureau
    SFX.append((K['bureau'] + .5, 'tissu', 0.3))
    SFX.append((K['docs'] + .1, 'papier', 0.4)); SFX.append((K['docs'] + 1.0, 'tampon', 0.5))
    SFX.append((K['poste'] + .55, 'bulle', 0.25))
    SFX.append((K['refus'] + .05, 'erreur', 0.35))
    pas_marche(K['vitre'], K['souv'], lambda u: 170 * u * 0.42, 1.9, False, 0.15, 'pas')
    SFX.append((K['souv'] + .35, 'bulle', 0.25)); SFX.append((K['souv'] + 2.1, 'tissu', 0.3))
    SFX.append((K['age'] + 1.05, 'feutre', 0.35))
    SFX.append((K['pouce'] + .5, 'toc', 0.25))
    for k in range(4): SFX.append((K['signe'] + .3 + k * .55, 'carillon', 0.12))
    pas_marche(K['perd'], K['perd'] + 2.7, lambda u: keys(u, [(0, 380.0), (2.7, 860.0)]) - 380, 1.95, False, 0.3, 'pas')
    pas_marche(K['zero'], K['zero'] + 1.8, lambda u: 1100 - keys(u, [(0, 1100.0), (1.8, 560.0)]), 1.95, False, 0.3, 'pas')
    SFX.append((K['cases'], 'bulle', 0.3)); SFX.append((K['cases'] + .25, 'bulle', 0.3))
    SFX.append((K['cta'] + .75, 'tap', 0.4)); SFX.append((K['cta'] + .8, 'pop', 0.35))
    SFX.append((K['cta'] + 1.55, 'tap', 0.4)); SFX.append((K['cta'] + 1.6, 'ding', 0.35))
    # bruits des personnages (fichiers ElevenLabs), discrets sous la narration
    for t, k in ((K['licencie'] + .02, 'v_choc'), (K['refus'] + .4, 'v_soupir'), (K['pouce'] + .6, 'v_rire'), (K['zero'] + 1.0, 'v_souffle')):
        if os.path.exists(os.path.join(P, 'bruits', BRUITS[k][0])): SFX.append((t, k, 1.0))

BRUITS = dict(v_choc=('gasp.mp3', 0, .8), v_soupir=('soupir.mp3', 0, 1.6), v_rire=('rire.mp3', 0, 1.2), v_souffle=('souffle.mp3', 0, 1.4))
SFX_LEVEL = dict(pas=.22, tic=.06, tissu=.15, papier=.2, tampon=.3, bulle=.2, erreur=.18, feutre=.15, toc=.15, carillon=.1,
                 tap=.25, pop=.22, ding=.2, v_choc=.3, v_soupir=.24, v_rire=.2, v_souffle=.22)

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
    TS = [0.3, 1.5, 3.4, 5.0, 7.0, 9.2, 11.8, 16.0, 19.6, 21.5, 24.0, 27.0, 29.5, 31.8, 34.0, 41.6]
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
