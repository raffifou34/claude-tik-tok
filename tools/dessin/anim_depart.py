"""« Le départ » animé en entier (40,5 s de voix + outro ~3,4 s). Bruitages synthétisés + bruits ElevenLabs, pas de musique.
usage: python3 anim_depart.py sortie.mp4 dossier_travail [t_debut t_fin]
       PLANCHE=1 python3 anim_depart.py planche.jpg dossier_travail      (16 images clés)"""
import sys, os, math, json, subprocess, wave, base64, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
from perso import perso, OL
from profil import perso_profil, marche
from decor import wall, baseboard, planks, tiles, rug, plant, picture, window_night, curtains, lamp_table, wardrobe, shelf_books, shadow, light_overlay
import scenes as S
import fonds as F

P = os.path.join(HERE, '..', '..', 'projects', 'depart')
VOICE_FILE, WORDS_FILE = 'voice.mp3', 'words.json'
VOICE = Voice(os.path.join(P, VOICE_FILE))
END = 43.9
SFX = []

def st(f, sw=4): return f'fill="{f}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round"'
GRIS = '<filter id="gris"><feColorMatrix type="saturate" values="0.2"/></filter>'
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
    """désaturation progressive (g = 0 couleur, 1 gris)"""
    if g <= 0: return svg
    return f'<g filter="url(#gris)">{svg}</g>' if g >= 1 else svg + f'<g filter="url(#gris)" opacity="{g:.3f}">{svg}</g>'
def talk(T, a, b): return VOICE.mouth(T) if a < T < b else 0

def letter(x, y, rot=0, sc=1.0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc})"><rect x="-38" y="-50" width="76" height="100" rx="4" {st("#ffffff",3)}/>'
            + ''.join(f'<rect x="-26" y="{-34+k*14}" width="{52 if k%3 else 34}" height="5" fill="#9aa"/>' for k in range(6))
            + '<circle cx="20" cy="34" r="9" fill="#d94f4f"/></g>')

def suitcase(x, y, open_=False, c='#e0663f'):
    if open_:
        return (f'<rect x="{x}" y="{y}" width="300" height="110" rx="14" {st(c,5)}/><rect x="{x+14}" y="{y+12}" width="272" height="86" rx="8" fill="#f3d6b4"/>'
                f'<rect x="{x+30}" y="{y+30}" width="110" height="40" rx="8" {st("#5a8ab0",3)}/><rect x="{x+150}" y="{y+24}" width="120" height="46" rx="8" {st("#f2f2f2",3)}/>'
                f'<path d="M{x} {y} L{x+20} {y-150} L{x+280} {y-150} L{x+300} {y}" {st(c,5)}/>')
    return (f'<rect x="{x}" y="{y}" width="150" height="200" rx="20" {st(c,5)}/><path d="M{x+50} {y} L{x+50} {y-60} L{x+100} {y-60} L{x+100} {y}" fill="none" stroke="{OL}" stroke-width="9"/>'
            f'<path d="M{x+30} {y+20} L{x+30} {y+180} M{x+120} {y+20} L{x+120} {y+180}" stroke="#000" stroke-opacity=".2" stroke-width="6"/>'
            f'<circle cx="{x+25}" cy="{y+212}" r="12" fill="{OL}"/><circle cx="{x+125}" cy="{y+212}" r="12" fill="{OL}"/>')

def window_day(x, y, w, h, t=0.0, sky='#9fd3f0'):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{sky}"/>'
    for k in range(3):
        cx = x + ((k * 170 + t * 12) % (w + 160)) - 80; cy = y + 60 + k * 70
        s += f'<g opacity=".9"><ellipse cx="{cx:.0f}" cy="{cy}" rx="60" ry="22" fill="#fff"/><ellipse cx="{cx+30:.0f}" cy="{cy-14}" rx="36" ry="22" fill="#fff"/></g>'
    s += f'<path d="M{x} {y+h} L{x} {y+h*0.78} Q{x+w*0.3} {y+h*0.66} {x+w*0.6} {y+h*0.78} T{x+w} {y+h*0.74} L{x+w} {y+h}Z" fill="#8cc07a"/>'
    s += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{OL}" stroke-width="14"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#f4efe6" stroke-width="9"/>'
          f'<path d="M{x+w/2} {y} L{x+w/2} {y+h}" stroke="#f4efe6" stroke-width="9"/><rect x="{x-20}" y="{y+h}" width="{w+40}" height="20" {st("#f4efe6",3)}/>')
    return s

# ---------------------------------------------------------------- 1. la lettre d'admission (0 - 3.6)
def room_frere(t, night=False):
    s = wall(-400, -200, 1880, 1640, '#bcd6e8', '#a6c3d8', stripes='#cfe2f0')
    s += planks(-400, 1440, 1880, 520, '#c08f5e', '#a8784a') + baseboard(-400, 1430, 1880)
    s += rug(560, 1640, 440, 80, '#3f9a6a', '#f2e3b0')
    s += (window_night(-260, 330, 330, 430, t) if night else window_day(-260, 330, 330, 430, t)) + curtains(-260, 330, 330, 430, '#e7b85c', t)
    # affiches : Montréal (feuille d'érable) + guitare
    s += f'<rect x="250" y="300" width="230" height="300" rx="6" {st("#d94f4f",4)}/>'
    s += '<path d="M365 360 L380 400 L410 385 L400 430 L430 435 L395 470 L400 500 L370 480 L365 530 L360 480 L330 500 L335 470 L300 435 L330 430 L320 385 L350 400Z" fill="#fff"/>'
    s += f'<rect x="520" y="340" width="170" height="220" rx="6" {st("#2f3a5a",4)}/><circle cx="605" cy="470" r="40" fill="#e7b85c"/><rect x="598" y="370" width="14" height="80" fill="#e7b85c"/>'
    s += shelf_books(760, 420, 300) + shelf_books(760, 600, 260)
    # bureau + ordinateur
    s += f'<rect x="780" y="1120" width="420" height="26" {st("#8a5a3c",4)}/><rect x="800" y="1146" width="20" height="300" fill="#6b4630"/><rect x="1160" y="1146" width="20" height="300" fill="#6b4630"/>'
    s += f'<rect x="860" y="960" width="230" height="150" rx="10" {st("#3a3d44",5)}/><rect x="876" y="976" width="198" height="118" fill="#7fc4ff"/><rect x="950" y="1110" width="50" height="14" fill="#3a3d44"/>'
    s += ''.join(f'<rect x="{1110}" y="{1100-k*22}" width="70" height="20" {st(c,2.5)}/>' for k, c in enumerate(('#d94f4f', '#5a8ab0', '#e7b85c')))
    s += plant(-120, 1460, 1.0, t=t)
    return s

def s_lettre(T):
    u = T
    s = room_frere(u)
    jump = abs(math.sin(u * 5.2)) * seg(u, 0.9, 1.2) * (1 - seg(u, 3.0, 3.4))
    arm = seg(u, 0.7, 1.0)
    s += perso('frere', 520, 760 - 90 * jump, 2.3, expr='sourire' if u > 0.8 else 'choc', look=keys(u, [(0, 6.0), (0.8, 0.0)]),
               pose=dict(blink=blink(u, .5), head=4 * math.sin(u * 5.2) * arm, squash=1 + 0.03 * jump,
                         arm_r=(lerp(30, 165, arm), lerp(60, 10, arm)), arm_l=(lerp(30, 150, arm), lerp(60, 20, arm)), noshadow=True))
    s += shadow(520, 760 + 342 * 2.3, 170 * (1 - 0.3 * jump))
    lx = 520 + 2.3 * 46 + 2.3 * (54 * math.sin(math.radians(lerp(30, 165, arm))) + 50 * math.sin(math.radians(lerp(90, 175, arm))))
    ly = 760 - 90 * jump + 2.3 * 138 + 2.3 * (54 * math.cos(math.radians(lerp(30, 165, arm))) + 50 * math.cos(math.radians(lerp(90, 175, arm))))
    s += letter(lx + 10, ly - 60, 8 * math.sin(u * 6), 2.0)
    # confettis de joie
    for k in range(16):
        p = (u * 0.6 + k * 0.137) % 1
        x = 140 + (k * 97) % 820 + 30 * math.sin(u * 3 + k); y = 300 + p * 1300
        s += f'<rect x="{x:.0f}" y="{y:.0f}" width="16" height="9" fill="{("#ffd23f","#ff7ac4","#4ad0ff","#7be07b")[k%4]}" transform="rotate({k*30+u*200:.0f} {x:.0f} {y:.0f})" opacity="{seg(u,1.0,1.3):.2f}"/>'
    cx, cy, z = keys(u, [(0, (560.0, 1060.0, 1.45)), (0.5, (560.0, 1000.0, 1.1)), (3.6, (540.0, 960.0, 1.18))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 1b. la carte : l'avion décolle de France vers Montréal (2.85 - 4.6)
def plane_top(sc=1.0, c='#f4f4f4'):
    return (f'<g transform="scale({sc:.3f})"><path d="M0 -70 Q12 -60 12 -30 L12 40 Q8 66 0 72 Q-8 66 -12 40 L-12 -30 Q-12 -60 0 -70Z" {st(c,3)}/>'
            f'<path d="M-10 -8 L-80 22 L-80 34 L-10 20 M10 -8 L80 22 L80 34 L10 20" {st(c,3)}/>'
            f'<path d="M-6 50 L-30 66 L-30 74 L0 66 L30 74 L30 66 L6 50" {st(c,3)}/>'
            f'<path d="M-6 -52 Q0 -58 6 -52" fill="none" stroke="#5a8ab0" stroke-width="5"/>'
            f'<rect x="-46" y="8" width="10" height="20" rx="4" fill="#d94f4f"/><rect x="36" y="8" width="10" height="20" rx="4" fill="#d94f4f"/></g>')
A_FR, A_MTL, A_CTRL = (1330.0, 920.0), (-230.0, 820.0), (560.0, 380.0)
def _bez(f):
    x = (1-f)**2*A_FR[0] + 2*(1-f)*f*A_CTRL[0] + f*f*A_MTL[0]; y = (1-f)**2*A_FR[1] + 2*(1-f)*f*A_CTRL[1] + f*f*A_MTL[1]
    dx = 2*(1-f)*(A_CTRL[0]-A_FR[0]) + 2*f*(A_MTL[0]-A_CTRL[0]); dy = 2*(1-f)*(A_CTRL[1]-A_FR[1]) + 2*f*(A_MTL[1]-A_CTRL[1])
    return x, y, math.degrees(math.atan2(dy, dx)) + 90
def s_carte(T):
    u = T - 2.85
    s = '<rect x="-1200" y="-400" width="3400" height="2600" fill="#4f9bd0"/>'
    for k in range(60):
        x = (k * 211) % 3200 - 1100 + 20 * math.sin(u * 2 + k); y = (k * 137) % 2200 - 300
        s += f'<path d="M{x:.0f} {y} q15 -8 30 0 q15 8 30 0" fill="none" stroke="#8cc4ea" stroke-width="4" opacity=".7"/>'
    land = 'fill="#9fd08a" stroke="#2b2320" stroke-width="6" stroke-linejoin="round"'
    # Amérique du Nord (à gauche)
    s += f'<path d="M-1200 200 Q-900 60 -600 120 Q-380 160 -300 320 Q-150 420 -120 600 Q-60 700 -160 820 Q-60 900 -120 1000 Q-260 1100 -360 1300 Q-500 1500 -700 1650 L-1200 1700Z" {land}/>'
    s += f'<path d="M-420 260 Q-320 200 -240 300 Q-260 380 -360 360Z" {land}/>'
    # Groenland + Islande
    s += f'<path d="M80 -200 Q260 -260 380 -120 Q420 40 300 140 Q180 160 120 40 Q40 -60 80 -200Z" fill="#eef4f6" stroke="#2b2320" stroke-width="6"/>'
    s += f'<path d="M760 260 Q850 220 900 280 Q880 330 790 320Z" {land}/>'
    # Europe (à droite) : îles britanniques, France en surbrillance, Espagne
    s += f'<path d="M1180 1500 Q1150 1250 1230 1080 L1190 905 L1320 800 L1500 700 Q1600 500 1800 420 L2200 380 L2200 1700 Z" {land}/>'
    s += f'<path d="M1150 520 Q1210 460 1250 560 Q1290 680 1230 780 Q1170 800 1160 720 Q1110 640 1150 520Z" {land}/>'
    s += f'<path d="M1060 640 Q1110 610 1120 680 Q1090 720 1050 690Z" {land}/>'
    s += f'<path d="M1270 830 L1400 790 L1500 860 L1480 1000 L1400 1080 L1280 1070 L1250 960 L1200 900Z" fill="#7bc0f0" fill-opacity="0" stroke="none"/>'
    s += f'<path d="M1240 860 L1360 800 L1480 850 L1470 990 L1390 1070 L1290 1060 L1270 960 L1200 910Z" fill="#5a8ad0" stroke="#2b2320" stroke-width="6" stroke-linejoin="round"/>'
    s += f'<path d="M1240 860 L1360 800 L1385 830 L1270 960 L1200 910Z" fill="#5a8ad0"/>'
    s += txt(1350, 1000, 'FRANCE', 44, '#fff', 'middle', 'stroke="#2b2320" stroke-width="6" paint-order="stroke"')
    s += txt(-330, 560, 'CANADA', 52, '#fff', 'middle', 'stroke="#2b2320" stroke-width="6" paint-order="stroke"')
    # trajectoire en pointillés qui se dessine
    f = seg(u, 0.15, 1.5)
    n = 40; pts = [ _bez(k / n * f) for k in range(n + 1)]
    s += '<path d="M' + ' L'.join(f'{x:.0f} {y:.0f}' for x, y, _ in pts) + '" fill="none" stroke="#fff" stroke-width="10" stroke-dasharray="26 20" stroke-linecap="round"/>'
    # repères : Paris, Montréal (rebond à l'arrivée)
    s += f'<circle cx="{A_FR[0]}" cy="{A_FR[1]}" r="16" fill="#fff" stroke="#2b2320" stroke-width="5"/>'
    # l'avion : décolle (grossit), plane, puis descend (rapetisse)
    x, y, a = _bez(f)
    alt = math.sin(math.pi * f) ** 0.6
    sc = 0.9 + 0.9 * alt
    s += f'<g transform="translate({x+40*alt:.0f} {y+60*alt:.0f}) rotate({a:.1f})" opacity=".25">' + plane_top(sc, '#000').replace('stroke="#2b2320"', 'stroke="none"') + '</g>'
    s += f'<g transform="translate({x:.0f} {y:.0f}) rotate({a:.1f})">' + plane_top(sc) + '</g>'
    pin = seg(u, 1.35, 1.55); pb = 1 + 0.25 * math.sin(math.pi * pin)
    s += (f'<g transform="translate({A_MTL[0]} {A_MTL[1]}) scale({pb:.2f})"><path d="M0 0 Q-40 -50 -40 -80 A40 40 0 1 1 40 -80 Q40 -50 0 0Z" fill="#d94f4f" stroke="#2b2320" stroke-width="5"/>'
          f'<circle cx="0" cy="-82" r="15" fill="#fff"/></g>')
    s += txt(A_MTL[0], A_MTL[1] + 70, 'MONTRÉAL', 50, '#fff', 'middle', 'stroke="#2b2320" stroke-width="7" paint-order="stroke"')
    # nuages qui passent au-dessus
    for k in range(5):
        cx_ = 1700 - ((u * 500 + k * 520) % 2600); cy_ = 300 + k * 260
        s += f'<g opacity=".75"><ellipse cx="{cx_:.0f}" cy="{cy_}" rx="150" ry="55" fill="#fff"/><ellipse cx="{cx_+60:.0f}" cy="{cy_-35}" rx="90" ry="50" fill="#fff"/></g>'
    cx, cy, z = keys(u, [(0, (1300.0, 900.0, 1.5)), (0.3, (1200.0, 850.0, 1.3)), (0.9, (560.0, 700.0, 0.78)), (1.45, (-120.0, 760.0, 1.15)), (1.75, (-200.0, 760.0, 1.3))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 2. le billet (3.45 - 5.0)
def s_billet(T):
    u = T - 4.45
    s = f'<rect x="-300" width="1680" height="1920" fill="#2f3a5a"/>' + ''.join(f'<circle cx="{(k*173)%1080}" cy="{(k*311)%1920}" r="{3+k%4}" fill="#fff" opacity=".15"/>' for k in range(40))
    slide = seg(u, 0, 0.45)
    s += f'<g transform="translate({lerp(-900, 0, slide):.0f} 0) rotate({lerp(-12, -4, slide):.1f} 540 960)">'
    s += f'<rect x="90" y="700" width="900" height="420" rx="30" fill="#000" opacity=".3" transform="translate(12 16)"/><rect x="90" y="700" width="900" height="420" rx="30" {st("#ffffff",6)}/>'
    s += f'<rect x="90" y="700" width="900" height="100" rx="30" fill="#d94f4f"/><rect x="90" y="760" width="900" height="40" fill="#d94f4f"/>'
    s += txt(140, 772, "CARTE D'EMBARQUEMENT", 40, '#fff', 'start')
    s += txt(140, 900, 'PARIS', 72, '#2b2320', 'start') + txt(940, 900, 'MONTRÉAL', 72, '#2b2320', 'end')
    s += f'<path d="M540 862 l60 0 m-20 -16 l20 16 l-20 16" fill="none" stroke="#2b2320" stroke-width="7"/>'
    s += f'<path d="M520 850 l50 12 l-50 12 l8 -12z" fill="#5a8ab0"/>'
    s += txt(140, 990, 'DATE', 30, '#8a8a8a', 'start') + txt(140, 1050, 'SAMEDI', 58, '#d94f4f', 'start')
    s += txt(640, 990, 'PASSAGER', 30, '#8a8a8a', 'start') + txt(640, 1050, 'TON FRÈRE', 50, '#2b2320', 'start')
    s += f'<path d="M780 700 L780 1120" stroke="#ccc" stroke-width="4" stroke-dasharray="14 12"/>'
    s += '</g>'
    # tampon « SAMEDI »
    g = seg(u, 0.55, 0.7)
    if g > 0:
        sc = lerp(2.2, 1.0, g)
        s += (f'<g transform="translate(870 1150) rotate(-14) scale({sc:.2f})" opacity="{g:.2f}"><rect x="-140" y="-50" width="280" height="100" rx="14" fill="#fff" fill-opacity=".6" stroke="#3fae5a" stroke-width="10"/>'
              + txt(0, 20, 'ADMIS', 58, '#3fae5a') + '</g>')
    return font() + camera(s, 540, 960, keys(u, [(0, 1.0), (1.6, 1.08)]))

# ---------------------------------------------------------------- 3. la valise (4.85 - 8.0)
def s_valise(T):
    u = T - 5.45
    s = room_frere(u + 4)
    s += S.bed(-200, 1180, 760, '#cfe0ea')
    s += suitcase(60, 1120, True)
    fold = (u * 1.1) % 1
    s += perso('frere', 600, 780, 2.2, expr='sourire', look=-10, pose=dict(blink=blink(u, 1.2), head=-5 + 3 * math.sin(u * 2), bob=1.5 * math.sin(u * 2.2), lookY=3,
               arm_l=(lerp(40, 70, math.sin(fold * math.pi)), lerp(60, 30, fold)), arm_r=(20, 40)))
    # t-shirt plié qui vole vers la valise
    tx = lerp(470, 220, seg(fold, 0.2, 0.8)); ty = lerp(1150, 1150, fold) - 120 * math.sin(math.pi * seg(fold, 0.2, 0.8))
    s += f'<rect x="{tx-50:.0f}" y="{ty-20:.0f}" width="100" height="40" rx="8" {st(("#e7b85c","#d94f4f","#5a8ab0")[int(u*1.1)%3],3)}/>'
    # pense-bête « 3 ans de travail » : pile de cahiers sur le bureau
    s += ''.join(f'<rect x="{1060}" y="{1100-k*18}" width="100" height="16" {st(("#f2f2f2","#e7b85c","#d94f4f","#7be07b")[k%4],2)}/>' for k in range(7))
    cx, cy, z = keys(u, [(0, (500.0, 1080.0, 1.0)), (1.2, (430.0, 1040.0, 1.12)), (2.55, (560.0, 980.0, 1.2))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 4. hôpital : tu apprends (7.85 - 11.35)
def s_hopital(T):
    u = T - 7.85
    s = F.hospital(u)
    s += f'<rect x="-300" y="560" width="300" height="180" rx="16" {st("#2f3a44",5)}/>'
    for k in range(4): s += f'<rect x="{-260 + k*60}" y="1220" width="44" height="160" rx="10" {st("#5a8ab0",3)}/>'  # chaises
    hx = keys(u, [(0, -150.0), (1.6, 360.0)])
    if u < 1.7:
        pz = marche(hx + 150, 2.1, amp=1 - seg(u, 1.4, 1.65)); pz['arm_f'] = (40, 60)
        s += perso_profil('heros', hx, 800, 2.1, expr='neutre', facing=1, pose=pz)
        s += f'<rect x="{hx+70:.0f}" y="{1100:.0f}" width="60" height="80" fill="#fff" stroke="{OL}" stroke-width="3"/>'
    else:
        choc = seg(T, 10.3, 10.5)
        shake = 4 * math.sin(u * 40) * seg(T, 10.3, 10.4) * (1 - seg(T, 10.6, 11.0))
        s += perso('heros', 360 + shake, 800, 2.1, expr='choc' if choc > .5 else 'triste', look=0,
                   pose=dict(blink=blink(u, .3), lookY=lerp(5, 0, choc), head=lerp(-6, 2, choc), bob=1.5 * math.sin(u * 2),
                             arm_l=(40, 70), arm_r=(40, 70)))
        py = 800 + 2.1 * 210 + 40 * seg(T, 10.6, 11.0)
        s += f'<g transform="translate(360 {py:.0f}) rotate({8*seg(T,10.6,11.0):.0f})"><rect x="-60" y="-80" width="120" height="150" {st("#fff",3)}/>' \
             + ''.join(f'<rect x="-44" y="{-60+k*20}" width="{88 if k!=3 else 50}" height="7" fill="{"#d94f4f" if k==3 else "#9aa"}"/>' for k in range(6)) + '</g>'
    cx, cy, z = keys(T, [(7.85, (420.0, 1000.0, 1.0)), (9.6, (380.0, 980.0, 1.1)), (10.3, (370.0, 900.0, 1.55)), (11.35, (370.0, 880.0, 1.65))])
    return '<rect width="1080" height="1920" fill="#9fb0c0"/>' + camera(s, cx, cy, z) + '<rect width="1080" height="1920" fill="#3a5a8a" opacity=".1"/>'

# ---------------------------------------------------------------- 5. chambre de maman (11.2 - 20.1)
def room_maman(t):
    s = wall(-400, -200, 1880, 1600, '#e6cfc0', '#d2b8a6', stripes='#f2e0d4')
    s += planks(-400, 1400, 1880, 600, '#9a6e4c', '#83593a') + baseboard(-400, 1390, 1880)
    s += rug(560, 1640, 460, 80, '#8a4a5a', '#e7b85c')
    s += window_day(700, 330, 320, 420, t, '#c9def0') + curtains(700, 330, 320, 420, '#b58ab0', t)
    s += picture(80, 360, 170, 140, inner='landscape') + picture(300, 330, 130, 170, inner='abstract')
    # photo de famille encadrée (les deux frères)
    s += f'<rect x="-170" y="420" width="190" height="150" rx="6" {st("#b8873f",4)}/><rect x="-158" y="432" width="166" height="126" fill="#ffe2b0"/>'
    s += ''.join(f'<circle cx="{-120+k*70}" cy="480" r="24" fill="{c}" stroke="{OL}" stroke-width="2"/><rect x="{-140+k*70}" y="504" width="40" height="50" fill="{d}"/>' for k, (c, d) in enumerate((('#7a4a2a', '#7b4bb7'), ('#5a3520', '#3f9a6a'))))
    s += wardrobe(1080, 520, 300, 880, '#9a6e5c')
    return s

def s_maman(T):
    u = T - 11.2
    s = room_maman(u)
    # table de nuit avec médicaments
    s += f'<rect x="-40" y="1140" width="200" height="260" {st("#8a5a3c",4)}/><rect x="-40" y="1120" width="200" height="24" {st("#a26c48",4)}/>'
    for k, c in enumerate(('#f2f2f2', '#e7b85c', '#f2f2f2')):
        s += f'<rect x="{-10+k*55}" y="{1050-k%2*10}" width="40" height="{70+k%2*10}" rx="6" {st(c,3)}/><rect x="{-12+k*55}" y="{1040-k%2*10}" width="44" height="18" rx="4" {st("#d94f4f",3)}/>'
    s += lamp_table(110, 1000, u, on=False)[0:0]
    cough = seg(T, 12.95, 13.1) * (1 - seg(T, 13.6, 13.9))
    reach = seg(T, 15.7, 16.3)
    mom_talk = talk(T, 17.1, 19.9)
    # maman assise dans son lit, adossée à l'oreiller
    s += f'<rect x="230" y="900" width="420" height="180" rx="60" {st("#ffffff",4)}/>'
    s += perso('maman', 440, 800, 2.0, expr='triste', look=lerp(0, 10, reach),
               pose=dict(blink=blink(u, .4, 3.4), mouth=max(mom_talk, 0.5 * cough), head=keys(T, [(11.2, -4.0), (15.7, -4.0), (16.3, 6.0)]) + 6 * cough * math.sin(u * 22),
                         bob=1.5 * math.sin(u * 1.4) + 4 * cough, squash=1 - 0.02 * cough,
                         arm_l=(14, 60) if cough < .3 else (40, 150), arm_r=(lerp(20, 70, reach), lerp(40, 20, reach)), noshadow=True))
    s += S.bed(180, 1240, 880, '#f2e4ea')
    # toi, assis au bord du lit (de profil vers elle à partir de « Elle t'a pris la main »)
    s += perso('heros', 860, 820, 2.0, expr='triste', look=-12,
               pose=dict(blink=blink(u, 1.3), head=keys(T, [(11.2, -6.0), (16.0, 2.0), (19.0, -4.0)]), bob=1.2 * math.sin(u * 1.8),
                         lookY=keys(T, [(11.2, 4.0), (16.0, 0.0)]), arm_l=(lerp(14, 60, reach), lerp(6, 20, reach)), arm_r=(14, 6)))
    # les deux mains jointes
    if reach > 0.6:
        s += f'<circle cx="{690:.0f}" cy="{1135:.0f}" r="26" fill="#f2c4a2" stroke="{OL}" stroke-width="3" opacity="{seg(reach,.6,1):.2f}"/>'
    cx, cy, z = keys(T, [(11.2, (560.0, 1060.0, 1.0)), (13.4, (520.0, 1040.0, 1.08)), (15.6, (600.0, 1060.0, 1.05)), (16.6, (620.0, 1000.0, 1.25)),
                         (17.1, (470.0, 1000.0, 1.75)), (20.1, (460.0, 990.0, 1.9))])
    return camera(s, cx, cy, z) + '<rect width="1080" height="1920" fill="#5a6aa0" opacity=".08"/>'

# ---------------------------------------------------------------- 6. la cuisine, hier soir (20.0 - 26.55)
def kitchen(t):
    s = wall(-500, -200, 2300, 1640, '#f2d9a8', '#e2c08a')
    s += tiles(-500, 1440, 2300, 520, '#cf8f5a', '#b57a4a')
    s += tiles(160, 780, 900, 260, '#f6f1e6', '#e0d6c4')   # crédence
    s += f'<rect x="160" y="1040" width="900" height="400" {st("#5a8a7a",5)}/><rect x="140" y="1020" width="940" height="30" {st("#e9e4da",4)}/>'
    for k in range(4): s += f'<rect x="{180+k*220}" y="1080" width="200" height="330" rx="8" fill="none" stroke="{OL}" stroke-width="3"/><circle cx="{360+k*220-150}" cy="1240" r="8" fill="#e0b34a"/>'
    s += f'<rect x="160" y="420" width="900" height="260" {st("#5a8a7a",5)}/>' + ''.join(f'<rect x="{180+k*300}" y="440" width="270" height="220" rx="8" fill="none" stroke="{OL}" stroke-width="3"/>' for k in range(3))
    s += window_night(1180, 380, 340, 440, t) + curtains(1180, 380, 340, 440, '#d94f4f', t)
    s += f'<rect x="-420" y="560" width="320" height="880" rx="20" {st("#e9eef3",5)}/><path d="M-420 860 L-100 860" stroke="{OL}" stroke-width="4"/><rect x="-140" y="640" width="14" height="160" fill="#9aa"/>'
    s += f'<rect x="-380" y="900" width="90" height="70" fill="#ffe27a" stroke="{OL}" stroke-width="2"/><rect x="-270" y="910" width="70" height="90" fill="#bfe3f5" stroke="{OL}" stroke-width="2"/>'
    # suspension
    s += f'<path d="M620 -200 L620 230" stroke="{OL}" stroke-width="5"/><path d="M540 300 L700 300 L660 230 L580 230Z" {st("#e7b85c",4)}/><ellipse cx="620" cy="340" rx="600" ry="520" fill="url(#glow)" opacity=".35"/>'
    # calendrier avec SAMEDI entouré
    s += f'<rect x="1600" y="520" width="240" height="280" rx="8" {st("#ffffff",4)}/><rect x="1600" y="520" width="240" height="60" fill="#d94f4f" stroke="{OL}" stroke-width="4"/>'
    for r in range(4):
        for c in range(6): s += f'<rect x="{1614+c*37}" y="{600+r*46}" width="26" height="30" fill="#e6e6e6"/>'
    for c in range(4): s += f'<path d="M{1614+c*37} {600} l26 30 m0 -30 l-26 30" stroke="#888" stroke-width="3"/>'
    s += f'<ellipse cx="{1614+5*37+13}" cy="{600+15}" rx="30" ry="26" fill="none" stroke="#d94f4f" stroke-width="6"/>'
    s += f'<path d="M1700 760 l60 14 l-60 14 l10 -14z" fill="#5a8ab0"/>'
    s += f'<rect x="1600" y="1000" width="200" height="300" fill="#8a5a3c" stroke="{OL}" stroke-width="4"/>' + plant(1700, 1000, 0.8, t=t)
    return s

def s_cuisine(T):
    u = T - 20.0
    s = kitchen(u)
    # la danse : ils tournent l'un autour de l'autre
    a = u * 2.4
    for who, ph in (('frere', 0.0), ('maman', math.pi)):
        x = 640 + 130 * math.cos(a + ph); dep = 10 * math.sin(a + ph)
        sc = 2.05 + 0.05 * math.sin(a + ph)
        if who == 'frere':
            pose = dict(blink=blink(u, .2), head=6 * math.sin(u * 4.8), bob=4 * abs(math.sin(u * 4.8)), mouth=0.3 * (0.5 + 0.5 * math.sin(u * 9)),
                        arm_r=(160, 10), arm_l=(60, 70))
            body = perso('frere', x, 760 + dep, sc, expr='sourire', look=8 * math.cos(a), pose=pose)
            lx = x + sc * (46 + 104 * math.sin(math.radians(165))); ly = 760 + dep + sc * (138 - 100)
            body += letter(lx + 8, ly - 40, 15 * math.sin(u * 5), 1.4)
        else:
            body = perso('maman', x, 790 + dep, sc, expr='sourire', look=-8 * math.cos(a),
                         pose=dict(blink=blink(u, 1.0), head=-6 * math.sin(u * 4.8), bob=4 * abs(math.sin(u * 4.8 + 1)), mouth=0.3 * (0.5 + 0.5 * math.sin(u * 9 + 2)),
                                   arm_l=(60, 70), arm_r=(120, 20)))
        if who == 'frere': fr = (math.sin(a + ph), body)
        else: ma = (math.sin(a + ph), body)
    for _, b in sorted((fr, ma), key=lambda p: p[0]): s += b
    # notes de musique qui flottent
    for k in range(5):
        p = (u * 0.5 + k * 0.2) % 1
        x = 300 + k * 170 + 30 * math.sin(u * 2 + k); y = 700 - p * 400
        s += f'<g opacity="{(1-p)*0.8:.2f}"><ellipse cx="{x:.0f}" cy="{y:.0f}" rx="16" ry="12" fill="#5a4a7a"/><path d="M{x+14:.0f} {y:.0f} l0 -60 l24 10" fill="none" stroke="#5a4a7a" stroke-width="6"/></g>'
    # toi, appuyé à l'encadrement de la porte, au premier plan
    s += f'<rect x="-120" y="-200" width="150" height="2200" {st("#c9a76a",5)}/>'
    s += perso('heros', 120, 980, 2.6, back=True, pose=dict(head=keys(T, [(20.0, 6.0), (23.0, 2.0), (25.2, 16.0)]), bob=1.2 * math.sin(u * 1.8), arm_l=(30, 120), arm_r=(14, 6)))
    cx, cy, z = keys(T, [(20.0, (560.0, 1060.0, 1.0)), (21.6, (600.0, 1020.0, 1.08)), (24.6, (660.0, 1000.0, 1.18)), (25.4, (1500.0, 800.0, 1.4)), (26.55, (1720.0, 680.0, 1.9))])
    return font() + camera(s, cx, cy, z) + '<rect width="1080" height="1920" fill="#ff9a3a" opacity=".07"/>'

# ---------------------------------------------------------------- 7. si tu parles (26.4 - 30.95)
def s_parler(T):
    u = T - 26.4
    s = room_frere(u, night=True)
    s += S.bed(-200, 1180, 900, '#cfe0ea')
    lost = seg(T, 29.65, 30.2)
    s += suitcase(-160, 1120, True)
    s += perso('maman', 280, 800, 2.0, expr='sourire' if lost < .5 else 'triste', look=10, pose=dict(blink=blink(u, .6), head=6, bob=1.2 * math.sin(u * 1.6), arm_r=(60, 40), arm_l=(14, 6)))
    s += perso('frere', 560, 800, 2.0, expr='sourire' if lost < .5 else 'triste', look=lerp(-10, 0, lost),
               pose=dict(blink=blink(u, 1.4), head=keys(T, [(26.4, -6.0), (29.6, -6.0), (30.2, 4.0)]), lookY=lerp(0, 5, lost), bob=1.2 * math.sin(u * 1.6),
                         arm_l=(30, 40), arm_r=(lerp(30, 14, lost), lerp(60, 6, lost))))
    # la lettre tombe de sa main
    ly = lerp(1180, 1620, lost); lr = lerp(0, 70, lost)
    s += letter(700, ly, lr, 1.4)
    s += f'<rect x="-200" y="1340" width="900" height="120" {st("#cfe0ea",4)}/>'  # couverture devant les jambes
    cx, cy, z = keys(T, [(26.4, (440.0, 1040.0, 1.0)), (29.5, (460.0, 1000.0, 1.12)), (30.95, (600.0, 1150.0, 1.3))])
    return gris(camera(s, cx, cy, z), seg(T, 29.6, 30.2))

# ---------------------------------------------------------------- 8. si tu te tais : l'avion (30.85 - 33.3) puis maman seule (33.2 - 35.65)
def s_avion(T):
    u = T - 30.85
    s = f'<rect x="-300" width="1680" height="1920" fill="#e9e4da"/>'
    s += f'<rect x="-300" y="1450" width="1680" height="500" fill="#4a5a7a"/>'
    # hublot avec nuages qui défilent
    s += f'<rect x="560" y="420" width="380" height="560" rx="180" fill="#7fc4ff" stroke="{OL}" stroke-width="10"/>'
    s += f'<clipPath id="hub"><rect x="575" y="435" width="350" height="530" rx="170"/></clipPath><g clip-path="url(#hub)">'
    s += '<rect x="560" y="420" width="380" height="560" fill="url(#sunset)"/>'
    for k in range(5):
        x = 1100 - ((u * 260 + k * 190) % 700); y = 520 + k * 90
        s += f'<ellipse cx="{x:.0f}" cy="{y}" rx="90" ry="30" fill="#fff" opacity=".95"/><ellipse cx="{x+40:.0f}" cy="{y-18}" rx="50" ry="26" fill="#fff"/>'
    s += f'<path d="M560 900 L700 860 L940 880 L940 980 L560 980Z" fill="#c9d4e8"/></g>'
    s += f'<rect x="540" y="400" width="420" height="600" rx="200" fill="none" stroke="#d8d2c4" stroke-width="22"/>'
    s += perso('frere', 330, 760, 2.2, expr='sourire', look=12, pose=dict(blink=blink(u, .3), head=8 + 2 * math.sin(u * 2), bob=1.5 * math.sin(u * 2),
               arm_r=(70, 40), arm_l=(14, 6), mouth=0.15))
    s += f'<rect x="-40" y="560" width="200" height="1000" rx="50" {st("#3f5a8a",5)}/><rect x="-120" y="1280" width="780" height="200" rx="40" {st("#3f5a8a",5)}/>'
    s += f'<rect x="20" y="560" width="120" height="90" rx="20" fill="#f2f2f2" stroke="{OL}" stroke-width="3"/>'
    cx, cy, z = keys(u, [(0, (540.0, 1000.0, 1.05)), (2.45, (560.0, 940.0, 1.18))])
    return camera(s, cx, cy, z)

def s_seule(T):
    u = T - 33.2
    s = room_maman(u + 3)
    s += f'<rect x="680" y="320" width="360" height="460" fill="#c9def0"/>'   # ciel par la fenêtre
    px = keys(u, [(0, 720.0), (2.45, 1000.0)])
    s += f'<g transform="translate({px:.0f} {470 - 0.2*(px-720):.0f}) rotate(-10)"><path d="M-40 0 L40 0 L50 -6 L40 -12 L-30 -10Z" fill="#f2f2f2" stroke="{OL}" stroke-width="2"/><path d="M-5 -8 L15 -30 L22 -30 L10 -6Z" fill="#cfd6db"/></g>'
    s += f'<path d="M{px-40:.0f} {470-0.2*(px-720)+6:.0f} L700 520" stroke="#fff" stroke-width="5" opacity=".7"/>'
    s += window_day(700, 330, 320, 420, u)[0:0]
    s += f'<rect x="700" y="330" width="320" height="420" fill="none" stroke="#f4efe6" stroke-width="9"/><path d="M860 330 L860 750" stroke="#f4efe6" stroke-width="9"/>'
    s += perso('maman', 740, 800, 2.0, back=True, pose=dict(head=keys(u, [(0, -4.0), (2.4, 4.0)]), bob=1.2 * math.sin(u * 1.3), arm_l=(30, 130), arm_r=(14, 6)))
    cx, cy, z = keys(u, [(0, (680.0, 1000.0, 1.05)), (2.45, (760.0, 900.0, 1.25))])
    return gris(camera(s, cx, cy, z), 1.0)

# ---------------------------------------------------------------- 9. l'aéroport (35.5 - fin) + outro
def airport(t):
    s = '<rect x="-600" width="2400" height="1920" fill="#dfe8ef"/>'
    # baie vitrée : pistes et avion
    s += '<rect x="-600" y="260" width="2400" height="900" fill="#ffb47a"/><rect x="-600" y="260" width="2400" height="500" fill="url(#sunset)"/>'
    s += '<rect x="-600" y="900" width="2400" height="260" fill="#8a8f9a"/><path d="M-600 1020 L1800 1020" stroke="#fff" stroke-width="8" stroke-dasharray="60 40"/>'
    ax = 1500 - (t * 40) % 2600
    s += (f'<g transform="translate({ax:.0f} 820)"><path d="M-260 40 Q-280 0 -200 -10 L240 -10 Q300 0 300 30 Q280 60 200 60 L-200 60 Q-260 60 -260 40Z" {st("#f4f4f4",4)}/>'
          f'<path d="M-200 -10 L-250 -110 L-190 -110 L-120 -10Z" {st("#d94f4f",4)}/><path d="M-20 30 L-120 130 L-60 130 L80 30Z" {st("#cfd6db",4)}/>'
          + ''.join(f'<circle cx="{-140+k*40}" cy="15" r="9" fill="#5a8ab0"/>' for k in range(9)) + '</g>')
    for x in range(-600, 1800, 240): s += f'<rect x="{x}" y="250" width="22" height="920" fill="#5a6470"/>'
    s += f'<rect x="-600" y="240" width="2400" height="24" fill="#5a6470"/><rect x="-600" y="1160" width="2400" height="30" fill="#5a6470"/>'
    s += tiles(-600, 1190, 2400, 760, '#c8cfd6', '#b4bcc4')
    # tableau des départs
    s += f'<rect x="260" y="40" width="900" height="190" rx="10" {st("#1d2230",5)}/>'
    s += txt(290, 95, 'DÉPARTS', 40, '#ffd23f', 'start')
    for k, (v, h, e, c) in enumerate((('MONTRÉAL', '14:35', 'EMBARQUEMENT', '#7be07b'), ('LONDRES', '15:10', 'À L\'HEURE', '#fff'))):
        y = 150 + k * 60
        s += txt(290, y, v, 38, '#fff', 'start') + txt(700, y, h, 38, '#fff', 'start') + txt(1140, y, e, 32, c, 'end')
    # portes automatiques
    s += f'<rect x="1200" y="560" width="420" height="640" fill="#9fd3f0" opacity=".5" stroke="{OL}" stroke-width="6"/><path d="M1410 560 L1410 1200" stroke="{OL}" stroke-width="5"/>'
    s += txt(1410, 540, 'PORTE 12', 44, '#2b2320')
    s += plant(-60, 1200, 1.1, t=t) + f'<rect x="-420" y="1100" width="260" height="110" rx="20" {st("#5a8ab0",4)}/>'
    return s

def s_aeroport(T):
    u = T - 35.5
    s = airport(u)
    # le frère part vers la porte d'embarquement avec sa valise, se retourne et fait signe
    fx = keys(u, [(0, 620.0), (2.4, 1180.0)])
    if u < 2.45:
        pz = marche(fx - 620, 2.0, amp=1 - seg(u, 2.2, 2.45)); pz['arm_b'] = (-30, 20)
        s += suitcase(fx - 230, 1300, False, '#e0663f') + perso_profil('frere', fx, 830, 2.0, expr='sourire', facing=1, pose=pz)
    else:
        wave_ = seg(u, 2.6, 2.9)
        s += suitcase(1180 - 200, 1300, False) + perso('frere', 1180, 830, 2.0, expr='sourire', look=-10,
                                                       pose=dict(blink=blink(u, .2), arm_l=(lerp(14, 150, wave_) + 15 * math.sin(u * 10) * wave_, 20), arm_r=(14, 6), bob=1.2 * math.sin(u * 2)))
    # toi, de dos au centre, puis tu te retournes vers le spectateur
    if T < 37.9:
        s += perso('heros', 470, 830, 2.15, back=True, pose=dict(head=keys(u, [(0, 4.0), (2.4, 10.0)]), bob=1.5 * math.sin(u * 2.2), arm_l=(10, 4), arm_r=(10, 4)))
    elif T < 38.1:
        sq = 1 - 0.9 * seg(T, 37.9, 38.1)
        s += f'<g transform="translate(470 0) scale({sq:.3f} 1) translate(-470 0)">' + perso('heros', 470, 830, 2.15, back=True, pose=dict(arm_l=(10, 4), arm_r=(10, 4))) + '</g>'
    else:
        sq = 0.1 + 0.9 * seg(T, 38.1, 38.3)
        tk = talk(T, 38.2, 40.3)
        shrug = seg(T, 39.3, 39.7)
        look = keys(T, [(40.6, 0.0), (41.0, -9.0), (41.9, -9.0), (42.4, 9.0), (43.3, 9.0), (43.7, 0.0)])
        s += (f'<g transform="translate(470 0) scale({sq:.3f} 1) translate(-470 0)">'
              + perso('heros', 470, 830, 2.15, expr='triste' if T < 40.4 else 'neutre', look=look,
                      pose=dict(mouth=tk, blink=blink(u, .3, 2.3), brow=0.8 * shrug, head=keys(T, [(38.2, 0.0), (39.4, 6.0), (41.0, -4.0), (42.4, 4.0)]),
                                arm_l=(lerp(10, 26, shrug), lerp(4, 95, shrug)), arm_r=(lerp(10, 26, shrug), lerp(4, 95, shrug)),
                                bob=1.5 * math.sin(u * 2.4) - 3 * shrug * (1 - seg(T, 39.9, 40.4)))) + '</g>')
    cx, cy, z = keys(T, [(35.5, (640.0, 1000.0, 1.0)), (37.9, (720.0, 1020.0, 1.08)), (38.3, (520.0, 1060.0, 1.2)), (43.9, (500.0, 1050.0, 1.3))])
    return font() + camera(s, cx, cy, z) + choix(T) + cta(T)

def choix(T):
    """deux cases au-dessus de sa tête : Tu lui dis / Tu te tais"""
    if T < 40.4: return ''
    s = ''
    for k, (t_, col, t0) in enumerate((('TU LUI DIS', '#3fae5a', 40.4), ('TU TE TAIS', '#d9483b', 40.65))):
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

def cta(T):
    """appel à l'action façon TikTok : un doigt emoji appuie sur « s'abonner » (+ → ✓) puis sur le cœur (blanc → rouge)"""
    if T < 40.9: return ''
    sl = seg(T, 40.9, 41.2)
    ox = lerp(260, 0, sl)
    AX, AY, HX, HY = 950 + ox, 780, 950 + ox, 1000
    T1, T2 = 41.75, 42.65                      # instants des deux appuis
    s = f'<g opacity="{sl:.2f}">'
    # avatar : le héros pensif dans un rond vert à rayons
    s += f'<clipPath id="ava"><circle cx="{AX:.0f}" cy="{AY}" r="74"/></clipPath><circle cx="{AX:.0f}" cy="{AY}" r="80" fill="#fff"/>'
    s += f'<g clip-path="url(#ava)"><circle cx="{AX:.0f}" cy="{AY}" r="74" fill="#2fae8f"/>'
    s += ''.join(f'<path d="M{AX:.0f} {AY} L{AX+120*math.cos(k*math.pi/8):.0f} {AY+120*math.sin(k*math.pi/8):.0f} L{AX+120*math.cos(k*math.pi/8+.18):.0f} {AY+120*math.sin(k*math.pi/8+.18):.0f}Z" fill="#45c4a3"/>' for k in range(16))
    s += perso('heros', AX, AY - 50, 0.62, look=-6, pose=dict(lookY=-4, blink=blink(T, .7), arm_r=(150, 150), arm_l=(14, 6), noshadow=True)) + '</g>'
    s += f'<text x="{AX+52:.0f}" y="{AY-28}" font-family="MX" font-size="46" fill="#ffd23f" stroke="{OL}" stroke-width="3" paint-order="stroke">?</text>'
    # bouton + qui devient ✓
    d1 = seg(T, T1, T1 + 0.15); press1 = math.sin(math.pi * seg(T, T1 - 0.08, T1 + 0.12))
    b = 1 - 0.18 * press1 + 0.15 * math.sin(math.pi * seg(T, T1 + 0.1, T1 + 0.35))
    s += f'<g transform="translate({AX:.0f} {AY+78}) scale({b:.3f})">'
    if T < T1 + 0.05:
        s += f'<circle r="30" fill="#fe2c55" stroke="#fff" stroke-width="3"/><path d="M-13 0 L13 0 M0 -13 L0 13" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
    else:
        s += f'<circle r="30" fill="#fff"/><path d="M-12 1 L-3 10 L13 -8" fill="none" stroke="#fe2c55" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
    s += '</g>'
    # cœur
    liked = T >= T2 + 0.03
    press2 = math.sin(math.pi * seg(T, T2 - 0.08, T2 + 0.12))
    hb = 1 - 0.18 * press2 + 0.3 * math.sin(math.pi * seg(T, T2 + 0.05, T2 + 0.35))
    s += (f'<g transform="translate({HX:.0f} {HY}) scale({hb:.3f})"><path d="M0 32 C-70 -8 -52 -62 -22 -62 C-8 -62 0 -50 0 -42 C0 -50 8 -62 22 -62 C52 -62 70 -8 0 32Z" '
          f'fill="{"#fe2c55" if liked else "#f2f2f2"}" stroke="#000" stroke-opacity=".25" stroke-width="3" transform="scale(1.25)"/></g>')
    if liked:  # petits cœurs qui s'envolent
        for k in range(6):
            p = seg(T, T2 + 0.05, T2 + 0.9 + k * 0.05)
            a = -math.pi / 2 + (k - 2.5) * 0.45
            x, y = HX + 110 * p * math.cos(a), HY - 20 + 130 * p * math.sin(a)
            s += f'<path d="M0 10 C-22 -2 -16 -18 -7 -18 C-2 -18 0 -14 0 -12 C0 -14 2 -18 7 -18 C16 -18 22 -2 0 10Z" fill="#fe2c55" transform="translate({x:.0f} {y:.0f}) scale({1.4*(1-p)+.3:.2f})" opacity="{1-p:.2f}"/>'
    s += txt(HX, HY + 85, '49,1 K', 34, '#fff', 'middle', f'stroke="{OL}" stroke-width="5" paint-order="stroke"')
    s += '</g>'
    # le doigt emoji : entre par le bas, appuie sur + puis sur le cœur, ressort
    fx, fy = keys(T, [(41.1, (1000.0 + ox, 1700.0)), (T1 - 0.1, (AX + 12, AY + 92)), (T1 + 0.25, (AX + 12, AY + 92)),
                      (T2 - 0.1, (HX + 12, HY + 12)), (T2 + 0.3, (HX + 12, HY + 12)), (43.5, (1060.0, 1800.0))])
    push = 18 * press1 + 18 * press2
    fs = 1 - 0.1 * (press1 + press2)
    s += f'<text x="{fx:.0f}" y="{fy - push:.0f}" font-family="Noto Color Emoji" font-size="{120*fs:.0f}" text-anchor="middle" dominant-baseline="hanging" transform="rotate(-12 {fx:.0f} {fy:.0f})">👆</text>'
    return s

SCENES = [(0.0, 3.0, s_lettre), (2.85, 4.6, s_carte), (4.45, 5.6, s_billet), (5.45, 8.0, s_valise), (7.85, 11.35, s_hopital), (11.2, 20.15, s_maman),
          (20.0, 26.55, s_cuisine), (26.4, 31.0, s_parler), (30.85, 33.35, s_avion), (33.2, 35.65, s_seule), (35.5, END, s_aeroport)]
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
    SFX.append((0.75, 'papier', 0.5))
    SFX.append((2.95, 'decollage', 0.5))
    SFX.append((4.5, 'page', 0.5)); SFX.append((5.05, 'toc', 0.7))      # billet qui glisse + tampon
    for k in range(2): SFX.append((5.9 + k * 0.91, 'tissu', 0.3))
    pas_marche(7.85, 7.85 + 1.7, lambda u: keys(u, [(0, -150.0), (1.6, 360.0)]) + 150, 2.1, False, 0.35, 'pas')
    for k in range(3): SFX.append((8.2 + k * 1.0, 'bip', 0.18))
    SFX.append((10.62, 'papier', 0.35))
    SFX.append((40.4, 'bulle', 0.3)); SFX.append((40.65, 'bulle', 0.3))
    SFX.append((41.0, 'swoosh', 0.4))
    for t in (41.72, 42.62): SFX.append((t, 'tap', 0.8))
    SFX.append((41.8, 'pop', 0.6)); SFX.append((42.7, 'ding', 0.6))
    pas_marche(35.5, 35.5 + 2.45, lambda u: keys(u, [(0, 620.0), (2.4, 1180.0)]) - 620, 2.0, False, 0.3, 'pas')
    for k in range(9): SFX.append((35.55 + k * 0.27, 'roulette', 0.25))
    SFX.append((31.0, 'avion', 0.4)); SFX.append((33.3, 'avion', 0.25))
    # bruits des personnages (fichiers ElevenLabs), discrets sous la narration
    for t, k in ((10.35, 'v_choc'), (12.95, 'v_toux'), (19.72, 'v_renifle'), (20.9, 'v_rires'), (37.95, 'v_renifle2')):
        SFX.append((t, k, 1.0))

SFX_LEVEL = dict(pas=.22, toc=.35, bip=.12, page=.22, papier=.2, tissu=.18, bulle=.2, roulette=.06, avion=.12, decollage=.16, tap=.3, pop=.28, ding=.24, swoosh=.14,
                 v_choc=.3, v_toux=.24, v_renifle=.2, v_renifle2=.16, v_rires=.22)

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
        'toc': lambda: (sum(tone(f, .3) * env(.3, .0008, d) for f, d in ((120, .08), (300, .04))) + lp(noise(.3), .3) * env(.3, .0005, .01)),
        'bip': lambda: tone(1046, .14) * env(.14, .003, .08),
        'page': lambda: (noise(.35) * np.hanning(int(.35*sr)) * .35 - lp(noise(.35), .05) * np.hanning(int(.35*sr)) * .3),
        'papier': lambda: (noise(.25) * np.hanning(int(.25*sr)) * .3),
        'tissu': lambda: lp(noise(.5), .1) * np.hanning(int(.5*sr)),
        'bulle': lambda: np.sin(2*np.pi*np.cumsum(np.linspace(300, 900, int(.5*sr)))/sr) * np.hanning(int(.5*sr)) * .4,
        'tap': lambda: lp(noise(.06), .5) * env(.06, .0005, .008) + tone(1800, .06) * env(.06, .0005, .006) * .5,
        'pop': lambda: np.sin(2*np.pi*np.cumsum(np.linspace(500, 1400, int(.12*sr)))/sr) * env(.12, .002, .05),
        'ding': lambda: sum(tone(f, .8) * env(.8, .002, .25) * a for f, a in ((1318, .6), (1976, .35), (2637, .2))),
        'swoosh': lambda: noise(.35) * np.hanning(int(.35*sr)) * np.linspace(.3, 1, int(.35*sr)),
        'roulette': lambda: lp(noise(.27), .05) * (1 + .5 * tone(30, .27)),
        'avion': lambda: lp(noise(2.2), .03) * np.hanning(int(2.2*sr)),
        'decollage': lambda: (lp(noise(1.6), .05) + .3 * lp(noise(1.6), .3)) * np.hanning(int(1.6*sr)),
    }
    def clip(name, a, b, fade=.08):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', os.path.join(P, 'bruits', name),
                              '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.int16).astype(float) / 32768
        k = min(len(x), int(fade * sr)); x[-k:] *= np.linspace(1, 0, k); x[:200] *= np.linspace(0, 1, 200)
        return x
    lib.update({'v_choc': lambda: clip('gasp.mp3', *CLIPS['gasp']), 'v_toux': lambda: clip('toux.mp3', *CLIPS['toux']),
                'v_renifle': lambda: clip('sniffle.mp3', *CLIPS['sniffle']), 'v_renifle2': lambda: clip('sniffle.mp3', *CLIPS['sniffle2']),
                'v_rires': lambda: clip('rires.mp3', *CLIPS['rires'], .4)})
    for t, kind, g in SFX:
        x = lib[kind](); x = x / (np.max(np.abs(x)) + 1e-9)
        add(t, x, g * SFX_LEVEL.get(kind, 0.3))
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    w = wave.open(out_wav, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes()); w.close()
CLIPS = dict(gasp=(0, .8), toux=(1.55, 2.5), sniffle=(.4, 1.15), sniffle2=(1.5, 2.15), rires=(1.8, 5.2))

def planche(out, work):
    from PIL import Image
    os.makedirs(work + '/psvg', exist_ok=True); os.makedirs(work + '/ppng', exist_ok=True)
    TS = [41.3, 41.78, 42.2, 42.7, 9.0, 10.8, 13.0, 18.0, 22.5, 26.2, 28.0, 30.6, 32.0, 34.5, 37.0, 41.8]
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
