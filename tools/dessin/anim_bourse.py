"""« La bourse » animée en entier (~41 s de voix + outro avec cases et appel à l'action). Pas de musique.
usage: python3 anim_bourse.py sortie.mp4 dossier_travail [t_debut t_fin]
       PLANCHE=1 python3 anim_bourse.py planche.jpg dossier_travail      (16 images clés)
       AUDIO_SEUL=1 python3 anim_bourse.py sortie.mp4 dossier_travail    (refaire seulement le son)
Les instants clés sont dans K (à recaler sur words.json après l'alignement de la voix)."""
import sys, os, math, json, subprocess, wave, base64
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
from perso import perso, OL
from profil import perso_profil, marche
from decor import wall, baseboard, planks, tiles, rug, plant, picture, window_night, curtains, wardrobe, shelf_books, shadow
import scenes as S

P = os.path.join(HERE, '..', '..', 'projects', 'bourse')
VOICE_FILE, WORDS_FILE = 'voice.mp3', 'words.json'

class _NoVoice:
    """avant la vraie voix (planche) : bouche qui bouge un peu"""
    def mouth(self, t): return 0.35 + 0.35 * math.sin(t * 23)
VOICE = Voice(os.path.join(P, VOICE_FILE)) if os.path.exists(os.path.join(P, VOICE_FILE)) else _NoVoice()

# ---------------------------------------------------------------- instants clés (s)
K = dict(
    exam=0.0, phone=1.1, vu=4.33,                # « …tu es le seul à l'avoir vu » : choc
    bourse=4.85, maison=7.2, cour=9.25, souv=11.5, quote=16.4, quote_end=17.6,
    convoc=18.1, pere=21.1, lui_aussi=24.5, parler=26.25, perds=28.5, taire=30.0, ranges=32.5,
    couloir=34.3, turn=36.9, q_end=39.0, cases=39.2, cta=39.6, end=42.7)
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

def cahier(x, y, c='#5a8ab0', rot=0, sc=1.0, open_=False):
    if open_:
        return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc})"><path d="M-110 -8 L0 0 L110 -8 L110 62 L0 70 L-110 62Z" {st("#ffffff",3)}/>'
                f'<path d="M0 0 L0 70" stroke="{OL}" stroke-width="3"/>'
                + ''.join(f'<path d="M{-96 if k%2 else 12} {10+k//2*14} l{80 if k%3 else 56} 0" stroke="#7a8aa8" stroke-width="3"/>' for k in range(8)) + '</g>')
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc})"><rect x="-70" y="-50" width="140" height="100" rx="6" {st(c,3)}/>'
            f'<rect x="-40" y="-26" width="80" height="26" rx="4" fill="#fff" opacity=".85"/></g>')

def carton(x, y, w=260, h=170, flaps=True):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {st("#c8955a",4)}/><path d="M{x} {y+30} L{x+w} {y+30}" stroke="#a87840" stroke-width="4"/>'
    if flaps:
        s += f'<path d="M{x} {y} L{x-40} {y-50} L{x+w*0.45} {y-40} L{x+w*0.5} {y}Z" {st("#d9a86a",4)}/><path d="M{x+w} {y} L{x+w+40} {y-50} L{x+w*0.55} {y-40} L{x+w*0.5} {y}Z" {st("#d9a86a",4)}/>'
    return s

# ---------------------------------------------------------------- 1. la salle d'examen (0 - 6.6)
def classroom(t):
    s = wall(-500, -300, 2100, 1500, '#e9dcc0', '#d9c9a8', stripes='#f1e6cf')
    s += planks(-500, 1180, 2100, 900, '#b98a5c', '#9c7048') + baseboard(-500, 1170, 2100)
    for k in range(3):   # grandes fenêtres
        x = -380 + k * 560
        s += f'<rect x="{x}" y="160" width="400" height="520" fill="#a9d8f2"/>'
        for j in range(3):
            cx = x + ((j * 150 + t * 14 + k * 60) % 520) - 60; cy = 240 + j * 80
            s += f'<g opacity=".85"><ellipse cx="{cx:.0f}" cy="{cy}" rx="55" ry="18" fill="#fff"/><ellipse cx="{cx+26:.0f}" cy="{cy-12}" rx="32" ry="18" fill="#fff"/></g>'
        s += f'<path d="M{x} 620 Q{x+120} 560 {x+240} 610 T{x+400} 600 L{x+400} 680 L{x} 680Z" fill="#8cc07a"/>'
        s += f'<rect x="{x}" y="160" width="400" height="520" fill="none" stroke="#f4efe6" stroke-width="14"/><path d="M{x+200} 160 L{x+200} 680 M{x} 420 L{x+400} 420" stroke="#f4efe6" stroke-width="9"/>'
        s += f'<rect x="{x-14}" y="680" width="428" height="22" {st("#f4efe6",3)}/>'
    # horloge
    a = t * 6
    s += f'<circle cx="540" cy="80" r="62" {st("#ffffff",6)}/><path d="M540 80 L540 40" stroke="{OL}" stroke-width="6"/>'
    s += f'<path d="M540 80 L{540+48*math.sin(math.radians(a)):.0f} {80-48*math.cos(math.radians(a)):.0f}" stroke="#d94f4f" stroke-width="3"/><path d="M540 80 L575 92" stroke="{OL}" stroke-width="6"/>'
    # affiche « SILENCE – EXAMEN » + porte-manteaux
    s += f'<rect x="1260" y="760" width="250" height="170" rx="8" {st("#ffffff",4)}/>' + txt(1385, 835, 'SILENCE', 44, '#d94f4f') + txt(1385, 890, 'EXAMEN', 36, '#2b2320')
    s += f'<rect x="-460" y="780" width="300" height="20" {st("#8a5a3c",3)}/>' + ''.join(f'<path d="M{-430+k*80} 800 l0 30 q0 14 14 14" fill="none" stroke="{OL}" stroke-width="6"/><path d="M{-440+k*80} 820 q-20 120 10 190 l60 0 q20 -80 0 -190z" fill="{c}" stroke="{OL}" stroke-width="3"/>' for k, c in enumerate(('#d94f4f', '#3f5a8a', '#e7b85c')))
    return s

def desk(x, y, w=380, papers=True, t=0.0):
    s = f'<rect x="{x-w/2+20}" y="{y+40}" width="22" height="260" fill="#6b6f78"/><rect x="{x+w/2-42}" y="{y+40}" width="22" height="260" fill="#6b6f78"/>'
    s += f'<rect x="{x-w/2}" y="{y}" width="{w}" height="46" rx="6" {st("#d9a86a",4)}/><rect x="{x-w/2+10}" y="{y+46}" width="{w-20}" height="250" {st("#c8955a",4)}/><path d="M{x-w/2+30} {y+120} L{x+w/2-30} {y+120}" stroke="#a87840" stroke-width="4"/>'
    if papers:
        s += f'<path d="M{x-120} {y+4} L{x+40} {y-6} L{x+60} {y+30} L{x-110} {y+40}Z" fill="#fff" stroke="{OL}" stroke-width="2.5"/>'
        s += ''.join(f'<path d="M{x-100} {y+6+k*8} l{120-k*14} -2" stroke="#9aa" stroke-width="2.5"/>' for k in range(4))
    return s

def s_examen(T):
    u = T - K['exam']
    s = classroom(u)
    # élèves du fond (plus petits)
    for k, (x, c) in enumerate(((-160, '#3f9a6a'), (180, '#d94f4f'), (1000, '#5a8ab0'), (1340, '#e7b85c'))):
        s += perso('soeur' if k % 2 else 'frere', x, 640, 1.25, expr='neutre', look=0, top=c, pose=dict(blink=blink(u, k * .7), head=-8 + 2 * math.sin(u + k), lookY=6, noshadow=True))
        s += desk(x, 900, 300, t=u)
    # toi et ton meilleur ami au premier rang
    vu = seg(T, K['vu'], K['vu'] + 0.15)
    write = math.sin(u * 14) * (1 - vu)
    shake = 5 * math.sin(u * 40) * seg(T, K['vu'], K['vu'] + .1) * (1 - seg(T, K['vu'] + .3, K['vu'] + .7))
    s += perso('heros', 330 + shake, 760, 1.75, expr='choc' if vu > .5 else 'neutre', look=lerp(0, 12, seg(T, K['vu'] - .6, K['vu'])),
               pose=dict(blink=blink(u, .4) if vu < .5 else 0, head=lerp(-6, 4, vu) + 1.5 * write, lookY=lerp(6, 0, seg(T, K['vu'] - .6, K['vu'])),
                         arm_r=(lerp(40, 30, vu), lerp(70, 40, vu) + 6 * write), arm_l=(30, 60), noshadow=True))
    ph = seg(T, K['phone'], K['phone'] + .4)
    sneak = keys(u, [(0, 0.0), (1.0, -10.0), (1.25, 10.0), (1.5, -10.0), (1.8, 0.0)])
    s += perso('ami', 760, 760, 1.75, expr='coupable', look=sneak if u < 2 else 6,
               pose=dict(blink=blink(u, 1.1), head=keys(u, [(0, 0.0), (1.0, -5.0), (1.5, 5.0), (2.0, -8.0)]), lookY=lerp(0, 8, seg(u, 2.0, 2.3)),
                         arm_l=(30, 70), arm_r=(30, 70), noshadow=True))
    s += desk(330, 1060, 400, t=u) + desk(760, 1060, 400, t=u)
    s += cahier(330, 1050, open_=True, sc=0.9)
    s += f'<path d="M{330+30+8*write:.0f} {1040:.0f} l30 -40" stroke="#3a3d44" stroke-width="9" stroke-linecap="round"/>'
    # le téléphone caché sous la table, écran allumé
    if ph > 0:
        py = lerp(1140, 1092, ph)
        s += f'<g transform="translate({800} {py:.0f}) rotate(-8)"><rect x="-34" y="-58" width="68" height="116" rx="12" {st("#2a2d33",4)}/><rect x="-26" y="-48" width="52" height="92" rx="5" fill="#7fd4ff"/>'
        s += ''.join(f'<rect x="-20" y="{-40+k*14}" width="{40 if k%2 else 30}" height="6" fill="#fff"/>' for k in range(5)) + '</g>'
        s += f'<ellipse cx="800" cy="{py-30:.0f}" rx="120" ry="80" fill="#7fd4ff" opacity="{0.25*ph:.2f}"/>'
    cx, cy, z = keys(u, [(0, (560.0, 900.0, 1.7)), (0.6, (560.0, 920.0, 1.0)), (1.2, (600.0, 960.0, 1.05)), (2.0, (780.0, 1000.0, 1.75)),
                         (3.6, (790.0, 990.0, 1.85)), (K['vu'] - .2, (360.0, 900.0, 1.7)), (K['vu'] + .2, (340.0, 880.0, 2.0)), (K['bourse'] + .2, (340.0, 880.0, 2.1))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 2. l'affiche de la bourse (6.45 - 10.2)
def idcard(x, y, who, label, u, rot=0):
    s = f'<g transform="translate({x} {y}) rotate({rot})"><rect x="-150" y="-190" width="300" height="380" rx="14" fill="#000" opacity=".25" transform="translate(8 12)"/>'
    s += f'<rect x="-150" y="-190" width="300" height="380" rx="14" {st("#ffffff",5)}/><clipPath id="c{who}"><rect x="-120" y="-160" width="240" height="250"/></clipPath>'
    s += f'<rect x="-120" y="-160" width="240" height="250" fill="{"#bfe3f5" if who == "ami" else "#f5d6bf"}"/>'
    s += f'<g clip-path="url(#c{who})">' + perso(who, 0, -120, 1.25, expr='neutre', pose=dict(blink=blink(u, 1 if who == 'ami' else 0), noshadow=True)) + '</g>'
    s += f'<rect x="-120" y="-160" width="240" height="250" fill="none" stroke="{OL}" stroke-width="3"/>' + txt(0, 160, label, 54, '#2b2320')
    return s + f'<circle cx="0" cy="-200" r="16" fill="#d94f4f" stroke="{OL}" stroke-width="3"/></g>'

def s_bourse(T):
    u = T - K['bourse']
    s = '<rect x="-400" y="-200" width="1880" height="2400" fill="#c8955a"/>'
    for k in range(260):
        s += f'<circle cx="{(k*137)%1880-400}" cy="{(k*251)%2400-200}" r="{3+k%3}" fill="#a87840" opacity=".7"/>'
    s += f'<rect x="-400" y="-200" width="1880" height="2400" fill="none" stroke="#8a5a3c" stroke-width="60"/>'
    # affiche principale
    s += f'<g transform="rotate(-2 540 560)"><rect x="110" y="300" width="860" height="560" rx="10" fill="#000" opacity=".25" transform="translate(10 14)"/>'
    s += f'<rect x="110" y="300" width="860" height="560" rx="10" {st("#fffdf4",5)}/><rect x="110" y="300" width="860" height="120" rx="10" fill="#3f5a8a"/>'
    s += txt(540, 385, "BOURSE D'EXCELLENCE", 60, '#ffd23f')
    a1, a2 = seg(u, 0.2, 0.5), seg(u, 1.2, 1.5)
    s += f'<g opacity="{a1:.2f}">' + txt(540, 530, '1 SEULE PLACE', 78, '#d94f4f') + '</g>'
    s += f'<g opacity="{a2:.2f}" transform="translate(540 700) scale({lerp(1.4, 1, a2):.2f})">' + txt(0, 30, '4 000 € / AN', 104, '#2b2320') + '</g>'
    s += f'<circle cx="540" cy="306" r="20" fill="#3fae5a" stroke="{OL}" stroke-width="4"/></g>'
    # les deux candidats
    c1, c2 = seg(u, 0.45, 0.75), seg(u, 0.75, 1.05)
    s += f'<g transform="translate({lerp(-500, 0, c1):.0f} 0)">' + idcard(290, 1250, 'ami', 'LUI', u, -5) + '</g>'
    s += f'<g transform="translate({lerp(600, 0, c2):.0f} 0)">' + idcard(790, 1250, 'heros', 'TOI', u, 4) + '</g>'
    o = seg(u, 1.0, 1.25); pop = o + 0.2 * math.sin(math.pi * o)
    s += f'<g transform="translate(540 1250) scale({pop:.2f})"><circle r="80" fill="#ffd23f" stroke="{OL}" stroke-width="6"/>' + txt(0, 24, 'OU', 64, '#2b2320') + '</g>'
    cx, cy, z = keys(u, [(0, (540.0, 700.0, 1.25)), (1.0, (540.0, 860.0, 1.0)), (3.8, (540.0, 900.0, 1.08))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 3. à la maison : sans elle, tu arrêtes (10.05 - 12.7)
def salon(t):
    s = wall(-400, -200, 1880, 1600, '#cfd9c4', '#b9c6ac', stripes='#dbe4d2')
    s += planks(-400, 1380, 1880, 600, '#9a6e4c', '#83593a') + baseboard(-400, 1370, 1880)
    s += window_night(-260, 300, 340, 440, t) + curtains(-260, 300, 340, 440, '#b5493c', t)
    s += picture(260, 360, 170, 130) + picture(470, 330, 120, 160, inner='abstract') + shelf_books(820, 420, 300)
    s += f'<path d="M540 -200 L540 520" stroke="{OL}" stroke-width="5"/><path d="M460 590 L620 590 L585 520 L495 520Z" {st("#e7b85c",4)}/><ellipse cx="540" cy="640" rx="560" ry="480" fill="url(#glow)" opacity=".3"/>'
    s += plant(1180, 1380, 1.0, t=t)
    return s

def s_maison(T):
    u = T - K['maison']
    s = salon(u)
    # maman compte les factures, toi tu refermes ton cahier
    s += perso('maman', 300, 760, 1.9, expr='triste', look=4, pose=dict(blink=blink(u, .3), head=-6 + 2 * math.sin(u * 1.5), lookY=8,
               arm_l=(40, 60 + 10 * math.sin(u * 3)), arm_r=(40, 70), noshadow=True))
    close = seg(u, 1.2, 1.7)
    s += perso('heros', 790, 760, 1.9, expr='triste', look=-4, pose=dict(blink=blink(u, 1.1), head=lerp(4, -6, close), lookY=lerp(4, 8, close),
               arm_l=(lerp(30, 45, close), lerp(70, 40, close)), arm_r=(30, 70), noshadow=True))
    s += f'<rect x="60" y="1090" width="960" height="40" rx="8" {st("#a26c48",4)}/><rect x="100" y="1130" width="26" height="300" fill="#6b4630"/><rect x="954" y="1130" width="26" height="300" fill="#6b4630"/>'
    for k in range(5):
        s += f'<g transform="translate({190+k*36} {1080-k*3}) rotate({-10+k*6})"><rect x="-50" y="-30" width="100" height="62" {st("#fffdf4",2.5)}/><rect x="-36" y="-18" width="60" height="6" fill="#9aa"/><rect x="10" y="12" width="30" height="8" fill="#d94f4f"/></g>'
    s += f'<rect x="380" y="1040" width="80" height="54" rx="8" {st("#5a5d66",3)}/><rect x="392" y="1048" width="56" height="16" fill="#bfe3c0"/>'
    s += cahier(790, 1075, open_=close < .5, sc=0.9) if close < .5 else cahier(790, 1070, '#5a8ab0', 0, 0.9) + cahier(790, 1052, '#d94f4f', 3, 0.85)
    cx, cy, z = keys(u, [(0, (540.0, 1000.0, 1.05)), (2.65, (620.0, 980.0, 1.22))])
    return gris(camera(s, cx, cy, z), seg(T, K['maison'] + 1.0, K['maison'] + 1.8))

# ---------------------------------------------------------------- 4. la cour : mais ce n'est pas n'importe qui (12.55 - 15.1)
def cour(t):
    s = '<rect x="-500" y="-300" width="2200" height="1400" fill="#9fd3f0"/>'
    for k in range(4):
        cx = -300 + ((k * 420 + t * 20) % 1900); cy = 120 + (k % 2) * 90
        s += f'<g opacity=".9"><ellipse cx="{cx:.0f}" cy="{cy}" rx="110" ry="36" fill="#fff"/><ellipse cx="{cx+50:.0f}" cy="{cy-26}" rx="64" ry="36" fill="#fff"/></g>'
    s += f'<rect x="-500" y="300" width="2200" height="860" {st("#e8c9a0",5)}/>'
    for r in range(2):
        for c in range(9):
            s += f'<rect x="{-440+c*240}" y="{380+r*300}" width="150" height="190" fill="#7fb5dc" stroke="#f4efe6" stroke-width="10"/><path d="M{-365+c*240} {380+r*300} l0 190" stroke="#f4efe6" stroke-width="6"/>'
    s += f'<rect x="400" y="260" width="280" height="80" rx="8" {st("#3f5a8a",4)}/>' + txt(540, 318, 'LYCÉE', 50, '#fff')
    s += tiles(-500, 1160, 2200, 900, '#c9ccd2', '#b4b8bf')
    s += f'<path d="M-500 1500 L1700 1500" stroke="#fff" stroke-width="10" stroke-dasharray="50 30"/>'
    # arbre + panier de basket
    sw = 4 * math.sin(t)
    s += f'<rect x="1150" y="760" width="50" height="420" {st("#8a5a3c",4)}/><circle cx="{1175+sw:.0f}" cy="700" r="170" {st("#5f9e4f",4)}/><circle cx="{1080+sw:.0f}" cy="770" r="110" {st("#4f8a42",4)}/>'
    s += f'<rect x="-330" y="560" width="20" height="640" fill="#6b6f78"/><rect x="-420" y="500" width="200" height="140" {st("#ffffff",4)}/><path d="M-360 640 l80 0 l-10 60 l-60 0z" fill="none" stroke="#d94f4f" stroke-width="6"/>'
    return s

def s_cour(T):
    u = T - K['cour']
    s = cour(u)
    fx = keys(u, [(0, 1250.0), (1.3, 760.0)])
    if u < 1.35:
        s += perso_profil('ami', fx, 820, 2.0, expr='sourire', facing=-1, pose=marche(1250 - fx, 2.0, amp=1 - seg(u, 1.1, 1.35)))
    else:
        wv = seg(u, 1.4, 1.7)
        s += perso('ami', 760, 820, 2.0, expr='sourire', look=-8, pose=dict(blink=blink(u, .2), head=-4 + 3 * math.sin(u * 3), bob=1.5 * math.sin(u * 2.4),
                   arm_r=(lerp(14, 150, wv) + 14 * math.sin(u * 11) * wv, 20), arm_l=(14, 6)))
    smile = seg(u, 1.5, 1.9)
    s += perso('heros', 300, 820, 2.0, expr='sourire' if smile > .5 else 'triste', look=keys(u, [(0, 4.0), (0.6, 10.0)]),
               pose=dict(blink=blink(u, .9), head=lerp(-4, 3, smile), bob=1.2 * math.sin(u * 1.8), arm_l=(14, 6), arm_r=(14, 6)))
    cx, cy, z = keys(u, [(0, (560.0, 1040.0, 1.0)), (2.55, (520.0, 1000.0, 1.15))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 5. le souvenir (14.95 - 22.3)
def chambre(t):
    s = wall(-400, -200, 1880, 1640, '#c3c7e6', '#adb2d6', stripes='#d2d5ee')
    s += planks(-400, 1440, 1880, 520, '#a8784a', '#8f6238') + baseboard(-400, 1430, 1880)
    s += window_night(700, 330, 330, 430, t) + curtains(700, 330, 330, 430, '#3f5a8a', t)
    s += f'<rect x="-200" y="330" width="220" height="300" rx="6" {st("#d94f4f",4)}/><circle cx="-90" cy="450" r="60" fill="#ffd23f"/>'
    s += shelf_books(120, 420, 300) + rug(540, 1680, 440, 80, '#5a4a8a', '#e7b85c')
    return s

def s_souvenir(T):
    u = T - K['souv']
    s = chambre(u)
    s += S.bed(-150, 1150, 900, '#e8eef4')
    s += perso('heros', 420, 800, 2.0, expr='triste', look=0, pose=dict(blink=blink(u, .5, 3.6), head=-6 + 2 * math.sin(u * 1.2), lookY=8, bob=1.2 * math.sin(u * 1.5),
               arm_l=(40, 70), arm_r=(40, 70), noshadow=True))
    s += f'<g transform="translate(420 1210) rotate(-4)"><rect x="-80" y="-60" width="160" height="120" rx="6" {st("#b8873f",4)}/><rect x="-66" y="-46" width="132" height="92" fill="#ffe2b0"/>'
    s += '<circle cx="-26" cy="-6" r="20" fill="#7a4a2a"/><circle cx="26" cy="-6" r="20" fill="#d9a441"/><rect x="-44" y="14" width="36" height="32" fill="#7b4bb7"/><rect x="8" y="14" width="36" height="32" fill="#e0773a"/></g>'
    s += f'<rect x="-150" y="1370" width="900" height="80" {st("#e8eef4",4)}/>'
    # la bulle de souvenir (tons chauds) qui grandit depuis sa tête
    g = seg(T, K['souv'] + 0.4, K['souv'] + 1.1)
    if g > 0:
        for k, (dx, dy, r) in enumerate(((60, -40, 18), (110, -110, 28))):
            s += f'<circle cx="{420+dx}" cy="{800+dy}" r="{r*seg(T, K["souv"]+.2+k*.12, K["souv"]+.5+k*.12):.0f}" fill="#fff" stroke="{OL}" stroke-width="4"/>'
        bx, by, R = 600, 380, 400 * g
        s += f'<clipPath id="bul"><circle cx="{bx}" cy="{by}" r="{R:.0f}"/></clipPath><g clip-path="url(#bul)">'
        m = f'<rect x="{bx-420}" y="{by-420}" width="840" height="840" fill="url(#sunset)"/>'
        m += f'<rect x="{bx-420}" y="{by+120}" width="840" height="300" fill="#c08f5e"/>'
        m += f'<rect x="{bx+180}" y="{by-260}" width="160" height="200" fill="#ffd27a" stroke="#f4efe6" stroke-width="10"/>'
        m += f'<rect x="{bx-330}" y="{by+40}" width="660" height="150" rx="20" {st("#f2e3c6",4)}/>'
        ku = u - 0.4
        arm = seg(ku, 2.0, 2.6)
        m += perso('heros', bx - 110, by - 150, 0.95, expr='pleure', look=6, pose=dict(blink=blink(ku, .2), head=-8 + 4 * math.sin(ku * 5) * (1 - arm), lookY=6,
                   bob=2 * math.sin(ku * 6) * (1 - arm), arm_l=(40, 80), arm_r=(40, 80), noshadow=True))
        fx = keys(ku, [(0, 340.0), (1.2, 340.0), (2.0, 110.0)])
        qt = talk(T, K['quote'], K['quote_end'])
        m += perso('ami', bx + fx, by - 150, 0.95, expr='triste' if qt == 0 else 'sourire', look=-8,
                   pose=dict(blink=blink(ku, 1.3), head=-6, mouth=qt, arm_l=(lerp(20, 80, arm), lerp(20, 30, arm)), arm_r=(30, 90), noshadow=True))
        m += f'<rect x="{bx+fx+60:.0f}" y="{by-30}" width="90" height="56" rx="20" {st("#ffffff",3)}/>'   # son oreiller
        s += m + f'</g><circle cx="{bx}" cy="{by}" r="{R:.0f}" fill="none" stroke="{OL}" stroke-width="6"/><circle cx="{bx}" cy="{by}" r="{R:.0f}" fill="#ff9a3a" opacity=".08"/>'
    cx, cy, z = keys(u, [(0, (480.0, 1050.0, 1.15)), (0.5, (500.0, 900.0, 1.0)), (1.3, (560.0, 640.0, 1.05)), (K['quote'] - K['souv'], (600.0, 420.0, 1.6)), (7.4, (600.0, 400.0, 1.7))])
    return camera(s, cx, cy, z) + '<rect width="1080" height="1920" fill="#3a3a7a" opacity=".08"/>'

# ---------------------------------------------------------------- 6. la convocation (22.15 - 25.5)
def s_convoc(T):
    u = T - K['convoc']
    s = chambre(u + 7)
    s += '<rect x="-400" y="-200" width="1880" height="2400" fill="#0d0f24" opacity=".55"/>'
    s += f'<ellipse cx="540" cy="900" rx="520" ry="700" fill="#7fd4ff" opacity=".12"/>'
    # main qui tient le téléphone
    s += f'<g transform="translate(540 960) rotate({-3+1.5*math.sin(u*1.3):.1f})"><rect x="-230" y="-430" width="460" height="860" rx="60" {st("#22252b",8)}/><rect x="-205" y="-395" width="410" height="790" rx="30" fill="#2f3a5a"/>'
    s += txt(0, -300, '07:42', 110, '#fff') + txt(0, -240, 'samedi', 38, '#cfd6e8')
    n = seg(u, 0.25, 0.55); pop = n + 0.12 * math.sin(math.pi * n)
    s += f'<g transform="translate(0 {lerp(-160, -80, n):.0f}) scale({pop:.2f})" opacity="{n:.2f}"><rect x="-190" y="-90" width="380" height="250" rx="26" fill="#f4f4f8"/>'
    s += f'<rect x="-170" y="-70" width="56" height="56" rx="12" fill="#3f5a8a"/>' + txt(-142, -30, 'L', 40, '#ffd23f')
    s += txt(-100, -32, 'LYCÉE · DIRECTION', 28, '#3f5a8a', 'start')
    s += txt(-170, 30, 'Convocation', 40, '#2b2320', 'start') + txt(-170, 80, 'demain 8 h', 40, '#d94f4f', 'start') + txt(-170, 128, 'bureau du directeur', 30, '#5a5d66', 'start') + '</g>'
    s += '</g>'
    cx, cy, z = keys(u, [(0, (540.0, 1000.0, 1.0)), (0.6, (540.0, 920.0, 1.25)), (3.35, (540.0, 900.0, 1.4))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 7. le père de ton ami (25.35 - 31.0)
def cuisine_ami(t):
    s = wall(-400, -200, 1880, 1640, '#e6d3b0', '#d6be94')
    s += tiles(-400, 1420, 1880, 560, '#8a9aa8', '#76889a')
    s += f'<rect x="-380" y="420" width="560" height="240" {st("#a8b8a0",4)}/>' + ''.join(f'<rect x="{-360+k*180}" y="440" width="160" height="200" rx="6" fill="none" stroke="{OL}" stroke-width="3"/>' for k in range(3))
    s += f'<rect x="-380" y="1020" width="560" height="400" {st("#a8b8a0",4)}/><rect x="-400" y="1000" width="600" height="28" {st("#e9e4da",3)}/>'
    s += window_night(260, 330, 320, 400, t) + curtains(260, 330, 320, 400, '#e7b85c', t)
    s += f'<path d="M540 -200 L540 300" stroke="{OL}" stroke-width="5"/><path d="M470 370 L610 370 L575 300 L505 300Z" {st("#f2f2f2",4)}/><ellipse cx="540" cy="420" rx="520" ry="460" fill="url(#glow)" opacity=".28"/>'
    # encadrement de porte à droite
    s += f'<rect x="900" y="340" width="340" height="1100" fill="#6b5a4a"/><rect x="880" y="320" width="380" height="1120" fill="none" stroke="#c9a76a" stroke-width="36"/>'
    return s

def s_pere(T):
    u = T - K['pere']
    s = cuisine_ami(u)
    sigh = seg(u, 1.0, 1.6) * (1 - seg(u, 2.2, 3.0))
    s += perso('pere_ami', 360, 800, 2.0, expr='triste', look=0,
               pose=dict(blink=blink(u, .7, 3.8), head=keys(u, [(0, -8.0), (1.0, -14.0), (2.6, -4.0), (4.0, -12.0)]), lookY=8, bob=1.5 * math.sin(u * 1.2) - 6 * sigh,
                         arm_l=(150, 150), arm_r=(150, 150), noshadow=True))
    s += f'<rect x="-60" y="1110" width="840" height="40" rx="8" {st("#8a5a3c",4)}/><rect x="-20" y="1150" width="26" height="290" fill="#6b4630"/><rect x="714" y="1150" width="26" height="290" fill="#6b4630"/>'
    # le carton de son bureau + la lettre
    s += carton(470, 950, 250, 160)
    s += plant(560, 945, 0.45, t=u) + f'<rect x="640" y="880" width="60" height="80" rx="4" {st("#b8873f",3)}/>'
    s += f'<g transform="translate(250 1090) rotate(-4)"><rect x="-110" y="-24" width="220" height="44" fill="#fff" stroke="{OL}" stroke-width="3"/>' + txt(0, 10, 'LICENCIEMENT', 30, '#d94f4f') + '</g>'
    s += f'<rect x="320" y="1060" width="50" height="50" rx="6" {st("#f2f2f2",3)}/>'
    # ton ami dans l'encadrement de la porte, son sac sur l'épaule
    drop = seg(T, K['lui_aussi'], K['lui_aussi'] + 0.8)
    s += perso('ami', 1070, 800, 2.0, expr='triste', look=lerp(-10, 0, drop),
               pose=dict(blink=blink(u, 1.4), head=lerp(-6, -10, drop), lookY=lerp(2, 9, drop), bob=1.2 * math.sin(u * 1.6),
                         arm_l=(lerp(20, 14, drop), lerp(90, 6, drop)), arm_r=(14, 6)))
    by = lerp(1020, 1380, drop)
    s += f'<rect x="{960:.0f}" y="{by:.0f}" width="110" height="140" rx="26" {st("#3f9a6a",4)}/><rect x="975" y="{by+70:.0f}" width="80" height="40" rx="10" fill="#2f7d55"/>'
    cx, cy, z = keys(T, [(K['pere'], (520.0, 1020.0, 1.0)), (K['pere'] + 2.4, (420.0, 980.0, 1.2)), (K['lui_aussi'] - .4, (500.0, 1000.0, 1.0)),
                         (K['lui_aussi'] + .4, (1040.0, 1000.0, 1.45)), (K['parler'] + .2, (1060.0, 960.0, 1.6))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 8. si tu parles (30.85 - 34.7)
def bureau(t):
    s = wall(-400, -200, 1880, 1640, '#d8c8b0', '#c4b298', stripes='#e2d4c0')
    s += planks(-400, 1430, 1880, 560, '#7a5236', '#64422a') + baseboard(-400, 1420, 1880)
    s += shelf_books(-300, 420, 360) + shelf_books(-300, 620, 360)
    s += f'<rect x="200" y="360" width="160" height="120" rx="4" {st("#b8873f",4)}/><rect x="214" y="374" width="132" height="92" fill="#fffdf4"/><circle cx="280" cy="440" r="14" fill="#d94f4f"/>'
    s += f'<rect x="400" y="360" width="160" height="120" rx="4" {st("#b8873f",4)}/><rect x="414" y="374" width="132" height="92" fill="#fffdf4"/><circle cx="480" cy="440" r="14" fill="#3f5a8a"/>'
    s += f'<rect x="620" y="300" width="340" height="440" fill="#a9d8f2"/>' + ''.join(f'<rect x="620" y="{310+k*36}" width="340" height="16" fill="#e9eef3" opacity=".8"/>' for k in range(12))
    s += f'<rect x="620" y="300" width="340" height="440" fill="none" stroke="{OL}" stroke-width="8"/>'
    s += f'<path d="M-400 120 L1480 120" stroke="#a89878" stroke-width="10"/>' + plant(1040, 1430, 1.1, t=t)
    # porte ouverte à droite
    s += f'<rect x="1150" y="420" width="300" height="1010" fill="#3a3d44"/><path d="M1150 420 L1260 380 L1260 1470 L1150 1430Z" {st("#a26c48",4)}/>'
    return s

def s_parler(T):
    u = T - K['parler']
    s = bureau(u)
    s += perso('directeur', 620, 760, 1.95, expr='neutre', look=-10, pose=dict(blink=blink(u, .5), head=-3 + 2 * math.sin(u), lookY=2, arm_l=(40, 70), arm_r=(40, 70), noshadow=True))
    s += f'<rect x="330" y="1100" width="620" height="50" rx="6" {st("#6b4630",4)}/><rect x="350" y="1150" width="580" height="290" {st("#5a3a26",4)}/>'
    s += f'<rect x="700" y="1050" width="180" height="50" rx="4" {st("#e7c66a",3)}/>' + txt(790, 1086, 'DIRECTEUR', 26, '#2b2320')
    s += f'<rect x="420" y="1070" width="150" height="30" fill="#fff" stroke="{OL}" stroke-width="2"/>'
    s += perso('heros', 170, 800, 2.0, expr='triste', look=10, pose=dict(blink=blink(u, 1.2), mouth=talk(T, K['parler'] + .1, K['perds'] - .3), head=4 + 2 * math.sin(u * 2),
               bob=1.2 * math.sin(u * 1.8), arm_l=(14, 6), arm_r=(30, 40 + 10 * math.sin(u * 3))))
    # ton ami t'a entendu : il s'en va par la porte
    fx = keys(T, [(K['perds'] - .2, 1210.0), (K['perds'] + 1.4, 1600.0)])
    if T < K['perds'] - .2:
        s += perso('ami', 1210, 800, 1.9, expr='choc' if T > K['parler'] + 1.0 else 'neutre', look=-10, pose=dict(blink=blink(u, .2), head=-4, arm_l=(14, 6), arm_r=(14, 6)))
    else:
        s += perso_profil('ami', fx, 800, 1.9, expr='triste', facing=1, pose=marche(fx - 1210, 1.9))
    cx, cy, z = keys(T, [(K['parler'], (560.0, 1020.0, 1.0)), (K['perds'] - .4, (500.0, 1000.0, 1.1)), (K['perds'] + .3, (900.0, 980.0, 1.15)), (K['taire'] + .2, (980.0, 960.0, 1.22))])
    return gris(camera(s, cx, cy, z), seg(T, K['perds'] + .1, K['perds'] + .7))

# ---------------------------------------------------------------- 9. si tu te tais (34.55 - 38.4)
def s_taire(T):
    u = T - K['taire']
    s = cour(u + 3)
    s += f'<rect x="300" y="1000" width="420" height="230" rx="6" {st("#c8955a",5)}/><rect x="330" y="1020" width="360" height="190" fill="#fffdf4"/>' + txt(510, 1085, 'BOURSE', 46, '#3f5a8a') + txt(510, 1160, 'ACCORDÉE', 40, '#3fae5a')
    jump = abs(math.sin(u * 5)) * (1 - seg(T, K['ranges'] + .4, K['ranges'] + .8))
    s += perso('ami', 760, 780 - 70 * jump, 1.9, expr='sourire', look=-4, pose=dict(blink=blink(u, .3), head=4 * math.sin(u * 5), arm_l=(160, 10), arm_r=(150, 20), noshadow=True))
    s += shadow(760, 780 + 342 * 1.9, 150 * (1 - .3 * jump))
    s += f'<g transform="translate(800 {780 - 70*jump + 30:.0f}) rotate({10*math.sin(u*5):.0f})"><rect x="-60" y="-40" width="120" height="80" {st("#ffffff",3)}/><path d="M-60 -40 L0 6 L60 -40" fill="none" stroke="{OL}" stroke-width="3"/></g>'
    for k in range(14):
        p = (u * 0.6 + k * 0.137) % 1
        x = 500 + (k * 97) % 600 + 30 * math.sin(u * 3 + k); y = 500 + p * 900
        s += f'<rect x="{x:.0f}" y="{y:.0f}" width="16" height="9" fill="{("#ffd23f","#ff7ac4","#4ad0ff","#7be07b")[k%4]}" transform="rotate({k*30+u*200:.0f} {x:.0f} {y:.0f})"/>'
    # toi, au premier plan, tu ranges tes cahiers dans un carton
    hero = perso('heros', 200, 900, 2.3, expr='triste', look=4, pose=dict(blink=blink(u, 1.0), head=-8, lookY=8, bob=1.2 * math.sin(u * 1.6),
                 arm_l=(40, 50 + 15 * math.sin(u * 4)), arm_r=(40, 50 + 15 * math.sin(u * 4 + 2))))
    hero += carton(40, 1360, 340, 230)
    fl = (u * 0.9) % 1
    hero += cahier(lerp(320, 210, fl), lerp(1250, 1380, fl), ('#5a8ab0', '#d94f4f', '#3fae5a')[int(u * 0.9) % 3], lerp(0, 30, fl), 0.9)
    s += gris(hero, seg(T, K['ranges'], K['ranges'] + .6))
    cx, cy, z = keys(T, [(K['taire'], (700.0, 1000.0, 1.05)), (K['ranges'] - .2, (640.0, 1000.0, 1.0)), (K['ranges'] + .6, (300.0, 1180.0, 1.3)), (K['couloir'] + .2, (280.0, 1160.0, 1.38))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 10. devant le bureau du directeur + outro
def couloir(t):
    s = wall(-500, -300, 2200, 1500, '#dfe4d6', '#c9d0be', stripes='#e8ecdf')
    s += tiles(-500, 1190, 2200, 800, '#c9ccd2', '#b4b8bf')
    for k in range(5):   # casiers
        x = -480 + k * 130
        s += f'<rect x="{x}" y="560" width="120" height="630" {st(("#5a8ab0","#4a7aa0")[k%2],4)}/>' + ''.join(f'<path d="M{x+30} {600+j*14} l60 0" stroke="#2f4a6a" stroke-width="4"/>' for j in range(4)) + f'<rect x="{x+90}" y="860" width="12" height="40" fill="#e9e4da"/>'
    # la porte du directeur
    s += f'<rect x="380" y="380" width="420" height="810" {st("#a26c48",6)}/><rect x="420" y="430" width="340" height="220" fill="#d9eef8" stroke="{OL}" stroke-width="4"/>'
    s += f'<rect x="460" y="700" width="260" height="70" rx="6" {st("#e7c66a",3)}/>' + txt(590, 750, 'DIRECTION', 40, '#2b2320')
    s += f'<circle cx="740" cy="880" r="18" fill="#e7c66a" stroke="{OL}" stroke-width="3"/><rect x="360" y="360" width="460" height="830" fill="none" stroke="#e9e4da" stroke-width="22"/>'
    s += f'<rect x="1000" y="620" width="300" height="220" rx="6" {st("#c8955a",5)}/>' + ''.join(f'<rect x="{1020+k*90}" y="{650+(k%2)*30}" width="70" height="90" fill="{c}" stroke="{OL}" stroke-width="2" transform="rotate({-5+k*5} {1055+k*90} 690)"/>' for k, c in enumerate(('#fffdf4', '#ffd23f', '#bfe3f5')))
    s += plant(1220, 1190, 1.0, t=t) + f'<rect x="900" y="1080" width="280" height="40" rx="10" {st("#8a5a3c",4)}/><rect x="920" y="1120" width="16" height="70" fill="#6b4630"/><rect x="1144" y="1120" width="16" height="70" fill="#6b4630"/>'
    s += f'<path d="M-500 230 L1700 230" stroke="#b9c0aa" stroke-width="10"/>' + ''.join(f'<rect x="{-300+k*600}" y="236" width="200" height="30" fill="#fffbe6" stroke="{OL}" stroke-width="3"/>' for k in range(4))
    return s

HX = 560
def s_couloir(T):
    u = T - K['couloir']
    s = couloir(u)
    if T < K['turn']:
        hand = seg(u, 0.1, 0.5) * (1 - seg(T, K['turn'] - .25, K['turn']))
        s += perso('heros', HX, 830, 2.15, back=True, pose=dict(head=keys(u, [(0, -4.0), (0.6, 4.0)]), bob=1.5 * math.sin(u * 2.2), arm_l=(10, 4), arm_r=(lerp(10, 60, hand), lerp(4, 80, hand))))
    elif T < K['turn'] + .2:
        sq = 1 - 0.9 * seg(T, K['turn'], K['turn'] + .2)
        s += f'<g transform="translate({HX} 0) scale({sq:.3f} 1) translate(-{HX} 0)">' + perso('heros', HX, 830, 2.15, back=True, pose=dict(arm_l=(10, 4), arm_r=(10, 4))) + '</g>'
    else:
        t0 = K['turn'] + .2
        sq = 0.1 + 0.9 * seg(T, t0, t0 + .2)
        tk = talk(T, t0 + .05, K['q_end'])
        shrug = seg(T, K['q_end'] - 0.9, K['q_end'] - 0.5)
        c0 = K['cases']
        look = keys(T, [(c0 + .2, 0.0), (c0 + .6, -9.0), (c0 + 1.4, -9.0), (c0 + 1.9, 9.0), (c0 + 2.6, 9.0), (c0 + 3.0, 0.0)])
        s += (f'<g transform="translate({HX} 0) scale({sq:.3f} 1) translate(-{HX} 0)">'
              + perso('heros', HX, 830, 2.15, expr='triste' if T < K['cases'] else 'neutre', look=look,
                      pose=dict(mouth=tk, blink=blink(u, .3, 2.3), brow=0.8 * shrug, head=keys(T, [(t0, 0.0), (K['q_end'] - .8, 6.0), (c0 + .6, -4.0), (c0 + 1.9, 4.0)]),
                                arm_l=(lerp(10, 26, shrug), lerp(4, 95, shrug)), arm_r=(lerp(10, 26, shrug), lerp(4, 95, shrug)),
                                bob=1.5 * math.sin(u * 2.4) - 3 * shrug * (1 - seg(T, K['q_end'] - .3, K['q_end'] + .2)))) + '</g>')
    cx, cy, z = keys(T, [(K['couloir'], (620.0, 1000.0, 1.0)), (K['turn'], (600.0, 1020.0, 1.08)), (K['turn'] + .4, (580.0, 1060.0, 1.2)), (END, (570.0, 1050.0, 1.3))])
    return font() + camera(s, cx, cy, z) + choix(T) + cta(T)

def choix(T):
    """deux cases au-dessus de sa tête : Tu parles / Tu te tais"""
    if T < K['cases']: return ''
    s = ''
    for k, (t_, col, t0) in enumerate((('TU PARLES', '#3fae5a', K['cases']), ('TU TE TAIS', '#d9483b', K['cases'] + .25))):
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

SCENES = [(K['exam'], K['bourse'] + .15, s_examen), (K['bourse'], K['maison'] + .15, s_bourse), (K['maison'], K['cour'] + .15, s_maison), (K['cour'], K['souv'] + .15, s_cour),
          (K['souv'], K['convoc'] + .15, s_souvenir), (K['convoc'], K['pere'] + .15, s_convoc), (K['pere'], K['parler'] + .15, s_pere),
          (K['parler'], K['taire'] + .15, s_parler), (K['taire'], K['couloir'] + .15, s_taire), (K['couloir'], END, s_couloir)]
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
    for k in range(int(K['vu'] / 1.0) + 2): SFX.append((0.2 + k * 1.0, 'tic', 0.25))       # horloge de la salle
    for k in range(6): SFX.append((0.3 + k * 0.55, 'stylo', 0.25))
    SFX.append((K['phone'] + .1, 'tissu', 0.3))
    SFX.append((K['bourse'] + .05, 'papier', 0.4)); SFX.append((K['bourse'] + .5, 'pin', 0.4)); SFX.append((K['bourse'] + .8, 'pin', 0.4)); SFX.append((K['bourse'] + 1.05, 'bulle', 0.25))
    SFX.append((K['maison'] + 1.5, 'livre', 0.45))
    pas_marche(K['cour'], K['cour'] + 1.35, lambda u: 1250 - keys(u, [(0, 1250.0), (1.3, 760.0)]), 2.0, False, 0.3, 'pas')
    SFX.append((K['convoc'] + .3, 'notif', 0.35))
    SFX.append((K['lui_aussi'] + .7, 'sac', 0.45))
    pas_marche(K['perds'] - .2, K['perds'] + 1.4, lambda u: keys(K['perds'] - .2 + u, [(K['perds'] - .2, 1210.0), (K['perds'] + 1.4, 1600.0)]) - 1210, 1.9, False, 0.3, 'pas')
    for k in range(3): SFX.append((K['ranges'] + .3 + k * 1.11, 'livre', 0.35))
    SFX.append((K['cases'], 'bulle', 0.3)); SFX.append((K['cases'] + .25, 'bulle', 0.3))
    SFX.append((K['cta'] + .75, 'tap', 0.4)); SFX.append((K['cta'] + .8, 'pop', 0.35))
    SFX.append((K['cta'] + 1.55, 'tap', 0.4)); SFX.append((K['cta'] + 1.6, 'ding', 0.35))
    # bruits des personnages (fichiers ElevenLabs), discrets sous la narration
    for t, k in ((K['vu'] + .02, 'v_choc'), (K['souv'] + 1.0, 'v_sanglot'), (K['pere'] + 1.0, 'v_soupir')):
        if os.path.exists(os.path.join(P, 'bruits', BRUITS[k][0])): SFX.append((t, k, 1.0))

BRUITS = dict(v_choc=('gasp.mp3', 0, .8), v_sanglot=('sanglot.mp3', 0, 2.0), v_soupir=('soupir.mp3', 0, 1.6))
SFX_LEVEL = dict(pas=.22, tic=.06, stylo=.07, tissu=.15, papier=.2, pin=.18, bulle=.2, livre=.25, notif=.2, sac=.25, tap=.25, pop=.22, ding=.2,
                 v_choc=.3, v_sanglot=.18, v_soupir=.24)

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
    TS = [0.3, 2.6, 4.5, 6.3, 8.5, 10.6, 13.5, 16.8, 19.5, 22.5, 25.5, 27.5, 29.4, 31.2, 33.5, 41.4]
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
