"""« Le rein » animé en entier (~40 s de voix + outro avec cases et appel à l'action). Pas de musique.
Dilemme : ton meilleur ami Karim va mourir sans ton rein ; il y a deux ans, ivre au volant, il a paralysé ton petit frère, à qui tu as juré de ne plus jamais l'aider (et c'est toi qui lui avais donné les clés).
usage: python3 anim_rein.py sortie.mp4 dossier_travail [t_debut t_fin]
       PLANCHE=1 python3 anim_rein.py planche.jpg dossier_travail      (16 images clés)
       AUDIO_SEUL=1 python3 anim_rein.py sortie.mp4 dossier_travail    (refaire seulement le son)
Les instants clés sont dans K (à recaler sur words.json après l'arrivée de la voix)."""
import sys, os, math, json, subprocess, wave, base64
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
from perso import perso, OL
from profil import perso_profil, marche
from decor import wall, baseboard, planks, tiles, rug, plant, picture, window_night, curtains, wardrobe, shelf_books, shadow, lamp_table
import scenes as S

P = os.path.join(HERE, '..', '..', 'projects', 'rein')
VOICE_FILE, WORDS_FILE = 'voice.mp3', 'words.json'

class _NoVoice:
    """avant la vraie voix (planche) : bouche qui bouge un peu"""
    def mouth(self, t): return 0.35 + 0.35 * math.sin(t * 23)
VOICE = Voice(os.path.join(P, VOICE_FILE)) if os.path.exists(os.path.join(P, VOICE_FILE)) else _NoVoice()

# ---------------------------------------------------------------- instants clés (s) — estimés, à recaler sur words.json
K = dict(
    karim=0.0, compatible=2.6, rein=4.5, deux_ans=6.1, frere=9.5, remarche=11.2, cles_pont=12.8, jurer=16.2, quote=17.7, quote_end=20.0,
    promis=20.2, mere=21.5, espoir=23.9, espoir_end=25.3, oui=25.8, frere_perd=27.8, non=30.7, meurt=32.5, final=36.0,
    turn=38.0, q_end=39.4, cases=39.6, cta=40.0, end=43.1)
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

from anim_promesse import chambre_hop, moniteur, lit, drap, couloir_hop

GOWN = dict(top='#bcd3e6', top_sh='#a3bfd6', hood=False)
def patient(name, x, y, sc, u, expr='neutre', closed=False, mouth=0.0, look=0, head=-4.0, arm_l=(30, 60), arm_r=(30, 60), **over):
    o = dict(GOWN); o.update(over)
    return perso(name, x, y, sc, expr=expr, look=look, pose=dict(blink=1.0 if closed else blink(u, .6, 3.4), head=head + 1.5 * math.sin(u * 1.1), lookY=4,
                 mouth=mouth, bob=1.2 * math.sin(u * 1.2), arm_l=arm_l, arm_r=arm_r, noshadow=True), **o)

def dialyse(x, y, t):
    s = f'<rect x="{x}" y="{y}" width="230" height="420" rx="16" {st("#e9eef3",4)}/><rect x="{x+20}" y="{y+20}" width="190" height="100" fill="#0d1a14"/>' + txt(x + 115, y + 85, 'DIALYSE', 30, '#5dff9a')
    a = t * 4
    for k, cx in enumerate((x + 70, x + 160)):
        s += f'<circle cx="{cx}" cy="{y+190}" r="36" {st("#c9ccd2",3)}/><path d="M{cx} {y+190} L{cx+30*math.cos(a+k):.0f} {y+190+30*math.sin(a+k):.0f}" stroke="{OL}" stroke-width="5"/>'
    s += f'<path d="M{x+60} {y+250} Q{x-120} {y+300} {x-260} {y+260}" fill="none" stroke="#c0392b" stroke-width="8"/><path d="M{x+170} {y+250} Q{x-100} {y+340} {x-260} {y+280}" fill="none" stroke="#c0392b" stroke-width="8"/>'
    return s

def fauteuil_devant(x, y, sc, plaid='#c8955a'):
    """fauteuil roulant dessiné PAR-DESSUS un perso debout en (x, y) : plaid sur les jambes + grande roue"""
    s = ''
    for sx in (-1, 1):
        cx = x + sx * 112 * sc; cy = y + 285 * sc; r = 78 * sc
        s += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="none" stroke="#2a2d33" stroke-width="{14*sc:.0f}"/><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r*0.82:.0f}" fill="none" stroke="#9aa3ab" stroke-width="5"/>'
        s += ''.join(f'<path d="M{cx:.0f} {cy:.0f} l{r*0.8*math.cos(k*math.pi/4):.0f} {r*0.8*math.sin(k*math.pi/4):.0f}" stroke="#9aa3ab" stroke-width="3"/>' for k in range(8))
    s += f'<path d="M{x-80*sc:.0f} {y+225*sc:.0f} L{x+80*sc:.0f} {y+225*sc:.0f} L{x+90*sc:.0f} {y+345*sc:.0f} L{x-90*sc:.0f} {y+345*sc:.0f}Z" {st(plaid,4)}/>'
    s += ''.join(f'<path d="M{x-80*sc+k*30*sc:.0f} {y+232*sc:.0f} L{x-84*sc+k*30*sc:.0f} {y+340*sc:.0f}" stroke="#fff" stroke-width="5" opacity=".35"/>' for k in range(6))
    s += f'<rect x="{x-60*sc:.0f}" y="{y+340*sc:.0f}" width="{120*sc:.0f}" height="{14*sc:.0f}" rx="4" fill="#2a2d33"/>'
    return s

def fauteuil_dos(x, y, sc):
    return f'<rect x="{x-90*sc:.0f}" y="{y+110*sc:.0f}" width="{180*sc:.0f}" height="{150*sc:.0f}" rx="10" {st("#2a2d33",4)}/><path d="M{x-90*sc:.0f} {y+110*sc:.0f} l-20 -30 M{x+90*sc:.0f} {y+110*sc:.0f} l20 -30" stroke="#9aa3ab" stroke-width="10" stroke-linecap="round"/>'

def cles(x, y, sc=1.0, rot=0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({sc:.2f})"><circle r="22" fill="none" stroke="#c9ccd2" stroke-width="7"/>'
            f'<path d="M14 14 L70 70 M50 50 l12 -12 M62 62 l12 -12" stroke="#e7c66a" stroke-width="10" stroke-linecap="round"/><rect x="-60" y="10" width="44" height="30" rx="8" {st("#2a2d33",3)}/></g>')

KX, KY = 330, 820     # Karim dans son lit
# ---------------------------------------------------------------- 1. Karim va mourir, tu es compatible (0 - 6.25)
def s_karim(T):
    u = T - K['karim']
    s = chambre_hop(u)
    s += dialyse(560, 900, u) + lit(40, 1180)
    hope = seg(T, K['rein'], K['rein'] + .5)
    s += patient('karim', KX, KY, 1.9, u, expr='sourire' if hope > .5 else 'triste', look=lerp(0, 12, hope), head=lerp(-8, 4, hope), skin='#d1a585')
    s += drap(20, 1150)
    s += perso('heros', 880, 820, 2.0, expr='triste', look=-12, pose=dict(blink=blink(u, 1.0), head=-6 + 2 * math.sin(u), lookY=4, bob=1.2 * math.sin(u * 1.7), arm_l=(14, 6), arm_r=(14, 6)))
    cx, cy, z = keys(T, [(0, (420.0, 1000.0, 1.8)), (0.6, (540.0, 1000.0, 1.0)), (2.6, (480.0, 960.0, 1.12)), (K['rein'], (520.0, 980.0, 1.05)), (K['deux_ans'] + .2, (420.0, 900.0, 1.4))])
    return font() + camera(s, cx, cy, z)

def s_resultat(T):
    u = T - K['compatible']
    s = '<rect x="-400" y="-200" width="1880" height="2400" fill="#cfd9e2"/>'
    s += f'<g transform="rotate(-3 540 960)"><rect x="150" y="380" width="780" height="1060" fill="#000" opacity=".2" transform="translate(12 16)"/><rect x="150" y="380" width="780" height="1060" {st("#ffffff",5)}/>'
    s += f'<rect x="150" y="380" width="780" height="130" fill="#3f6fb0" stroke="{OL}" stroke-width="5"/>' + txt(540, 465, 'BILAN DE GREFFE', 54, '#fff')
    s += txt(540, 600, 'Receveur : Karim', 40, '#2b2320') + txt(540, 660, 'Donneur : toi', 40, '#2b2320')
    s += f'<path d="M470 760 q-70 0 -70 120 q0 120 70 120 q40 0 40 -60 q-30 -60 0 -120 q0 -60 -40 -60Z" {st("#d9706f",5)}/><path d="M610 760 q70 0 70 120 q0 120 -70 120 q-40 0 -40 -60 q30 -60 0 -120 q0 -60 40 -60Z" {st("#d9706f",5)}/>'
    for k in range(6): s += f'<path d="M210 {1080+k*36} l{520-(k*71)%180} 0" stroke="#b4bcc6" stroke-width="8"/>'
    g = seg(u, 0.5, 0.7); sc = lerp(2.0, 1.0, g)
    if g > 0: s += f'<g transform="translate(540 1340) rotate(-8) scale({sc:.2f})" opacity="{g:.2f}"><rect x="-260" y="-60" width="520" height="120" rx="12" fill="none" stroke="#3fae5a" stroke-width="12"/>' + txt(0, 22, 'COMPATIBLE', 70, '#3fae5a') + '</g>'
    s += '</g>'
    cx, cy, z = keys(u, [(0, (540.0, 700.0, 1.25)), (1.0, (540.0, 1000.0, 1.0)), (2.0, (540.0, 1150.0, 1.15))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 2. il y a deux ans, il a pris le volant ivre (6.1 - 9.65)
def s_route(T):
    u = T - K['deux_ans']
    s = '<rect x="-600" y="-300" width="2400" height="1500" fill="url(#night)"/>'
    s += ''.join(f'<circle cx="{(k*173)%2400-600}" cy="{(k*97)%700-200}" r="{2+k%3}" fill="#fff" opacity=".7"/>' for k in range(60))
    s += f'<circle cx="1200" cy="80" r="70" fill="#fff6d8"/>'
    s += f'<path d="M-600 900 Q0 760 600 880 T1800 860 L1800 1200 L-600 1200Z" fill="#1f2a3a"/>'
    for k in range(8): s += f'<path d="M{-500+k*320} 1200 l40 -300 l40 300Z" fill="#14202c"/>'
    s += tiles(-600, 1200, 2400, 900, '#2d3340', '#2d3340') + ''.join(f'<rect x="{(-600 + k*260 - u*900) % 2600 - 700:.0f}" y="1480" width="140" height="18" fill="#f2f2f2" opacity=".8"/>' for k in range(11))
    crash = K['frere'] - K['deux_ans'] - 0.7
    sw = 18 * math.sin(u * 3.2) * (1 if u < crash else 0)
    x = 300 + 40 * math.sin(u * 1.3)
    s += f'<g transform="rotate({sw:.1f} {x+200} 1430)">' + S.car(x, 1340, '#7b4bb7', 1.4)
    s += f'<path d="M{x+540} 1400 L{x+1200} 1300 L{x+1200} 1560 Z" fill="#fff6a8" opacity=".25"/>'
    s += f'<circle cx="{x+300}" cy="1372" r="16" fill="#1f1a1a"/><circle cx="{x+215}" cy="1374" r="15" fill="#5a3520"/>'   # Karim au volant, ton frère à côté
    s += '</g>'
    s += f'<rect x="1250" y="1150" width="40" height="400" fill="#6b6f78"/><rect x="1180" y="1100" width="180" height="70" rx="6" fill="#3fae5a" stroke="#fff" stroke-width="4"/>'
    fl = seg(u, crash, crash + .08) * (1 - seg(u, crash + .2, crash + .8))
    out = camera(s, *keys(u, [(0, (540.0, 1200.0, 1.0)), (crash, (620.0, 1380.0, 1.7)), (crash + .3, (640.0, 1390.0, 1.8))]))
    if fl > 0: out += f'<rect width="1080" height="1920" fill="#fff" opacity="{fl:.2f}"/>'
    return out

# ---------------------------------------------------------------- 3. ton petit frère ne remarchera jamais (9.5 - 12.95)
def s_fauteuil(T):
    u = T - K['frere']
    s = wall(-400, -200, 1880, 1640, '#d8cfe0', '#c4b8d0', stripes='#e2daea')
    s += planks(-400, 1440, 1880, 560, '#a8784a', '#8f6238') + baseboard(-400, 1430, 1880)
    s += window_night(560, 300, 380, 480, u) + curtains(560, 300, 380, 480, '#5a8ab0', u)
    s += f'<rect x="-300" y="380" width="260" height="190" rx="6" {st("#2a2d33",4)}/><rect x="-285" y="395" width="230" height="160" fill="#3fae5a"/>' + txt(-170, 490, 'FOOT', 44, '#fff')
    s += f'<path d="M-220 1200 L-120 1440 M-150 1200 L-60 1440" stroke="#8a5a3c" stroke-width="10"/><rect x="-260" y="1170" width="200" height="40" rx="6" fill="#d94f4f" stroke="{OL}" stroke-width="3"/>'   # béquilles rangées
    s += f'<circle cx="1100" cy="1380" r="60" fill="#fff" stroke="{OL}" stroke-width="4"/><path d="M1060 1360 l40 -20 l40 20 l-14 44 l-52 0z" fill="#2a2d33"/>'   # ballon dans le coin
    fy = 860
    s += perso('frere', 520, fy, 1.8, expr='triste', look=8, pose=dict(blink=blink(u, .5, 3.6), head=keys(u, [(0, -2.0), (1.5, 6.0)]), lookY=lerp(-4, 6, seg(u, 1.2, 2.0)), bob=1.0 * math.sin(u * 1.3), arm_l=(30, 70), arm_r=(30, 70)))
    s += fauteuil_devant(520, fy, 1.8)
    cx, cy, z = keys(u, [(0, (560.0, 1000.0, 1.0)), (K['remarche'] - K['frere'], (540.0, 1200.0, 1.15)), (3.4, (530.0, 1360.0, 1.4))])
    return font() + camera(s, cx, cy, z)

# ---------------------------------------------------------------- 4. c'est toi qui lui as donné les clés (12.8 - 16.35)
def s_cles(T):
    u = T - K['cles_pont']
    s = '<rect x="-500" y="-300" width="2200" height="1500" fill="url(#night)"/>'
    s += f'<rect x="-460" y="300" width="900" height="900" {st("#3a3360",4)}/>'
    for k in range(3):
        c = ('#ff5fb0', '#4ad0ff', '#ffd23f')[(k + int(u * 3)) % 3]
        s += f'<rect x="{-400+k*280}" y="420" width="200" height="260" fill="{c}" opacity=".85" stroke="{OL}" stroke-width="5"/><ellipse cx="{-300+k*280}" cy="550" rx="200" ry="200" fill="{c}" opacity=".15"/>'
    s += f'<path d="M-460 300 L-10 120 L440 300Z" {st("#2a2550",4)}/>' + ''.join(f'<circle cx="{-420+k*80}" cy="{310+12*math.sin(k)}" r="9" fill="{("#ffd23f","#ff5fb0","#4ad0ff")[k%3]}"/>' for k in range(12))
    s += tiles(-500, 1200, 2200, 900, '#3a4050', '#343a48') + S.car(760, 1180, '#7b4bb7', 1.3)
    give = seg(u, 0.6, 1.4)
    s += perso('karim', 600, 820, 2.0, expr='sourire', look=-10, pose=dict(blink=blink(u, .3), head=6 * math.sin(u * 2.2), bob=3 * math.sin(u * 2.5), arm_l=(lerp(14, 60, give), lerp(6, 10, give)), arm_r=(150, 30)))
    ar = (lerp(14, 70, seg(u, 0.2, 0.8)), lerp(6, -10, seg(u, 0.2, 0.8)))
    s += perso('heros', 200, 820, 2.0, expr='sourire', look=10, pose=dict(blink=blink(u, 1.1), head=4, bob=1.5 * math.sin(u * 2.2), arm_r=ar, arm_l=(14, 6)))
    hx, hy = hand(200, 820, 2.0, 'r', *ar)
    kx, ky = hand(600, 820, 2.0, 'l', lerp(14, 60, give), lerp(6, 10, give))
    s += cles(lerp(hx, kx, seg(u, 1.3, 1.8)), lerp(hy, ky, seg(u, 1.3, 1.8)) - 10, 1.1, -20)
    s += perso('frere', 1100, 860, 1.75, expr='sourire', look=-8, pose=dict(blink=blink(u, .7), head=3 * math.sin(u * 2), arm_l=(30, 20), arm_r=(14, 6)))
    cx, cy, z = keys(u, [(0, (540.0, 1000.0, 1.0)), (1.0, (420.0, 1060.0, 1.3)), (2.0, (420.0, 1180.0, 1.9)), (3.5, (420.0, 1170.0, 2.05))])
    return gris(camera(s, cx, cy, z), 0.35) + '<rect width="1080" height="1920" fill="#3a2a6a" opacity=".12"/>'

# ---------------------------------------------------------------- 5. ton frère t'a fait jurer (16.2 - 21.65)
def s_jurer(T):
    u = T - K['jurer']
    s = chambre_hop(u + 5, night=True)
    s += moniteur(820, 520, u, flat=False, sc=0.9) + lit(40, 1180)
    qt = talk(T, K['quote'], K['quote_end'])
    grab = seg(u, 0.5, 1.1)
    s += patient('frere', KX, KY, 1.9, u, expr='pleure' if qt else 'triste', mouth=qt, look=12, head=keys(u, [(0, -2.0), (1.5, 6.0)]), arm_r=(lerp(30, 75, grab), lerp(60, 20, grab)))
    s += f'<rect x="{KX-46}" y="{KY+220}" width="92" height="40" rx="12" fill="#f4f6f8" stroke="{OL}" stroke-width="3"/>'   # minerve
    s += drap(20, 1150)
    nod = seg(T, K['promis'], K['promis'] + .3) * (1 - seg(T, K['promis'] + .5, K['promis'] + .8))
    s += perso('heros', 780, 820, 2.0, expr='pleure' if T > K['promis'] else 'triste', look=-12, pose=dict(blink=blink(u, 1.2), head=-6 + 10 * nod, lookY=4, bob=1.2 * math.sin(u * 1.6), arm_l=(40, 30), arm_r=(14, 6), noshadow=True))
    cx, cy, z = keys(T, [(K['jurer'], (560.0, 1000.0, 1.0)), (K['quote'], (420.0, 900.0, 1.4)), (K['promis'], (560.0, 920.0, 1.3)), (K['mere'] + .2, (700.0, 880.0, 1.5))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 6. l'appel de la mère de Karim (21.5 - 25.95)
def s_appel(T):
    u = T - K['mere']
    # en haut : la mère de Karim dans sa cuisine ; en bas : toi
    top = wall(-200, 0, 1480, 960, '#e6d3b0', '#d6be94') + window_night(700, 160, 300, 380, u) + f'<rect x="-100" y="640" width="1300" height="320" fill="#a8b8a0" stroke="{OL}" stroke-width="4"/>'
    qt = talk(T, K['espoir'], K['espoir_end'])
    top += perso('mere_karim', 420, 300, 1.6, expr='pleure', look=6, pose=dict(blink=blink(u, .4), mouth=qt, head=-6 + 3 * math.sin(u * 5), bob=2 * math.sin(u * 6), arm_r=(120, 110), arm_l=(30, 70), noshadow=True))
    top += f'<rect x="{420+88}" y="{300+60}" width="34" height="64" rx="8" {st("#2a2d33",3)}/>'
    bot = wall(-200, 0, 1480, 960, '#c3c7e6', '#adb2d6') + shelf_books(700, 300, 300) + f'<rect x="-200" y="760" width="1480" height="200" fill="#8f6238"/>'
    bot += perso('heros', 540, 260, 1.7, expr='triste', look=-6, pose=dict(blink=blink(u, 1.0), head=-6, lookY=6, bob=1.2 * math.sin(u * 1.5), arm_l=(120, 110), arm_r=(14, 6), noshadow=True))
    bot += f'<rect x="{540-122}" y="{260+66}" width="34" height="64" rx="8" {st("#2a2d33",3)}/>'
    z = keys(u, [(0, 1.3), (4.4, 1.45)])
    s = f'<clipPath id="ht"><rect width="1080" height="955"/></clipPath><clipPath id="hb"><rect y="965" width="1080" height="955"/></clipPath>'
    s += f'<g clip-path="url(#ht)"><g transform="translate(540 480) scale({z:.3f}) translate(-540 -480)">{top}</g></g>'
    s += f'<g clip-path="url(#hb)"><g transform="translate(0 960) translate(540 480) scale({z:.3f}) translate(-540 -480)">{bot}</g></g>'
    s += '<rect y="955" width="1080" height="10" fill="#fff"/>'
    s += f'<g transform="translate(540 120)"><rect x="-230" y="-50" width="460" height="100" rx="50" fill="#000" opacity=".5"/>' + txt(0, 14, '📞 Maman de Karim', 38, '#fff') + '</g>'
    return font() + s

# ---------------------------------------------------------------- 7. si tu donnes ton rein, Karim vit… mais ton frère (25.8 - 30.85)
def parc(t):
    s = '<rect x="-500" y="-300" width="2200" height="1500" fill="#9fd3f0"/>'
    for k in range(4):
        cx = -300 + ((k * 420 + t * 20) % 1900); cy = 120 + (k % 2) * 90
        s += f'<g opacity=".9"><ellipse cx="{cx:.0f}" cy="{cy}" rx="110" ry="36" fill="#fff"/><ellipse cx="{cx+50:.0f}" cy="{cy-26}" rx="64" ry="36" fill="#fff"/></g>'
    s += f'<rect x="-500" y="320" width="900" height="880" {st("#e9eef3",4)}/>' + ''.join(f'<rect x="{-440+c*200}" y="{400+r*200}" width="120" height="130" fill="#8fb3d9" stroke="{OL}" stroke-width="3"/>' for c in range(4) for r in range(3))
    s += f'<rect x="-300" y="230" width="500" height="90" rx="8" {st("#d94f4f",4)}/>' + txt(-50, 292, 'HÔPITAL', 50, '#fff')
    s += f'<rect x="-500" y="1150" width="2200" height="900" fill="#7cbf6a"/><path d="M-500 1150 L1700 1150" stroke="#5f9e4f" stroke-width="8"/>'
    sw = 4 * math.sin(t)
    s += f'<rect x="1150" y="760" width="50" height="420" {st("#8a5a3c",4)}/><circle cx="{1175+sw:.0f}" cy="700" r="170" {st("#5f9e4f",4)}/><circle cx="{1080+sw:.0f}" cy="770" r="110" {st("#4f8a42",4)}/>'
    return s

def s_oui(T):
    u = T - K['oui']
    s = parc(u)
    hug = seg(u, 0.3, 0.8)
    s += perso('karim', lerp(780, 650, hug), 820, 2.0, expr='joie', look=-10, pose=dict(blink=blink(u, .3), head=-6, bob=2 * math.sin(u * 3), arm_l=(lerp(14, 80, hug), lerp(6, 40, hug)), arm_r=(14, 6)))
    s += perso('heros', 420, 820, 2.0, expr='sourire', look=10, pose=dict(blink=blink(u, 1.0), head=6, bob=1.5 * math.sin(u * 2), arm_r=(lerp(14, 80, hug), lerp(6, 40, hug)), arm_l=(14, 6)))
    tr = seg(T, K['frere_perd'], K['frere_perd'] + .5)
    if tr > 0:   # ton frère, au loin dans son fauteuil, qui regarde puis se détourne
        s += perso('frere', 1260, 900, 1.4, expr='triste', look=-10, pose=dict(blink=blink(u, .6), head=-8, lookY=6, arm_l=(30, 70), arm_r=(30, 70)))
        s += fauteuil_devant(1260, 900, 1.4)
    cx, cy, z = keys(T, [(K['oui'], (560.0, 1060.0, 1.05)), (K['frere_perd'] - .1, (540.0, 1040.0, 1.12)), (K['frere_perd'] + .5, (1180.0, 1200.0, 1.45)), (K['non'] + .2, (1220.0, 1220.0, 1.6))])
    return font() + gris(camera(s, cx, cy, z), seg(T, K['frere_perd'] + .2, K['frere_perd'] + .7))

# ---------------------------------------------------------------- 8. si tu refuses… Karim meurt (30.7 - 36.15)
def s_non(T):
    u = T - K['non']
    s = couloir_hop(u)
    walk_end = K['meurt'] - K['non']
    x = keys(u, [(0, 200.0), (walk_end, 760.0)])
    if u < walk_end:
        s += perso_profil('heros', x, 900, 1.9, expr='triste', facing=1, pose=dict(marche(x - 200, 1.9), head=8))
    else:
        s += perso('heros', 760, 900, 1.9, expr='triste', look=-10, pose=dict(blink=blink(u, .4), head=-8, lookY=6, arm_l=(14, 6), arm_r=(14, 6)))
    # la chambre de Karim : lit vide, fleurs, sa mère en pleurs
    m = seg(T, K['meurt'], K['meurt'] + .5)
    if m > 0:
        s += f'<g opacity="{m:.2f}"><rect x="-400" y="400" width="800" height="1000" fill="#c4d2de" stroke="{OL}" stroke-width="6"/>'
        s += lit(-340, 1180, 600) + drap(-360, 1150, 600) + moniteur(80, 640, u, flat=True, sc=0.8)
        s += perso('mere_karim', -200, 960, 1.4, expr='pleure', look=6, pose=dict(blink=blink(u, .3), head=-12 + 3 * math.sin(u * 5), bob=2 * math.sin(u * 6), arm_l=(150, 150), arm_r=(150, 150), noshadow=True))
        s += f'<path d="M-50 1150 L-40 1080 L20 1080 L30 1150Z" {st("#bfe3f5",3)}/>' + ''.join(f'<circle cx="{-30+k*18}" cy="{1062-(k%2)*14}" r="12" fill="#e9e4da" stroke="{OL}" stroke-width="2.5"/>' for k in range(4)) + '</g>'
    cx, cy, z = keys(T, [(K['non'], (420.0, 1100.0, 1.05)), (K['meurt'] - .1, (700.0, 1100.0, 1.05)), (K['meurt'] + .5, (200.0, 1060.0, 1.15)), (K['final'] + .2, (100.0, 1020.0, 1.3))])
    return font() + gris(camera(s, cx, cy, z), seg(T, K['meurt'], K['meurt'] + .5))

# ---------------------------------------------------------------- 9. devant le formulaire + outro
HX = 560
def s_final(T):
    u = T - K['final']
    s = couloir_hop(u + 6)
    s += '<rect x="-500" y="-300" width="2400" height="2400" fill="#1d1840" opacity=".18"/>'
    s += f'<rect x="300" y="1180" width="520" height="40" rx="8" {st("#8a9aa8",4)}/><rect x="320" y="1220" width="18" height="220" fill="#3a3d44"/><rect x="782" y="1220" width="18" height="220" fill="#3a3d44"/>'
    s += f'<g transform="translate(560 1168) rotate(-3)"><rect x="-150" y="-16" width="300" height="30" fill="#fff" stroke="{OL}" stroke-width="2.5"/></g>' + stylo(660, 1150, 80, 0.8)
    if T < K['turn']:
        s += perso('heros', HX, 860, 2.15, back=True, pose=dict(head=keys(u, [(0, -6.0), (1.0, 2.0)]), bob=1.5 * math.sin(u * 2.2), arm_l=(10, 4), arm_r=(10, 4)))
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
              + perso('heros', HX, 860, 2.15, expr='triste', look=look,
                      pose=dict(mouth=tk, blink=blink(u, .3, 2.3), brow=0.8 * shrug, head=keys(T, [(t0, 0.0), (K['q_end'] - .8, 6.0), (c0 + .6, -4.0), (c0 + 1.9, 4.0)]),
                                arm_l=(lerp(10, 26, shrug), lerp(4, 95, shrug)), arm_r=(lerp(10, 26, shrug), lerp(4, 95, shrug)),
                                bob=1.5 * math.sin(u * 2.4) - 3 * shrug * (1 - seg(T, K['q_end'] - .3, K['q_end'] + .2)))) + '</g>')
    cx, cy, z = keys(T, [(K['final'], (600.0, 1100.0, 1.25)), (K['final'] + .8, (560.0, 1060.0, 1.05)), (K['turn'], (560.0, 1040.0, 1.08)), (K['turn'] + .4, (560.0, 1080.0, 1.2)), (END, (560.0, 1070.0, 1.3))])
    return font() + camera(s, cx, cy, z) + choix(T) + cta(T)

def choix(T):
    """deux cases au-dessus de sa tête : Tu signes / Tu tiens parole"""
    if T < K['cases']: return ''
    s = ''
    for k, (t_, col, t0) in enumerate((('TU SIGNES', '#3fae5a', K['cases']), ('TU TIENS PAROLE', '#d9483b', K['cases'] + .25))):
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

SCENES = [(K['karim'], K['compatible'] + .15, s_karim), (K['compatible'], K['rein'] + .15, s_resultat), (K['rein'], K['deux_ans'] + .15, s_karim),
          (K['deux_ans'], K['frere'] + .15, s_route), (K['frere'], K['cles_pont'] + .15, s_fauteuil), (K['cles_pont'], K['jurer'] + .15, s_cles),
          (K['jurer'], K['mere'] + .15, s_jurer), (K['mere'], K['oui'] + .15, s_appel), (K['oui'], K['non'] + .15, s_oui), (K['non'], K['final'] + .15, s_non), (K['final'], END, s_final)]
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
    for k in range(int(K['compatible'] / 1.0) + 1): SFX.append((0.3 + k * 1.0, 'bip_doux', 0.12))
    SFX.append((K['compatible'] + .1, 'papier', 0.35)); SFX.append((K['compatible'] + .5, 'tampon', 0.45))
    for k in range(4): SFX.append((K['rein'] + k * 0.45, 'bip_doux', 0.1))
    crash = K['frere'] - 0.7
    SFX.append((K['deux_ans'] + .1, 'moteur', 0.35)); SFX.append((crash - 0.25, 'pneus', 0.4)); SFX.append((crash, 'choc', 0.55))
    SFX.append((K['cles_pont'] + 1.4, 'cles', 0.4))
    for k in range(int((K['mere'] - K['jurer']) / 1.0)): SFX.append((K['jurer'] + .3 + k * 1.0, 'bip_doux', 0.1))
    SFX.append((K['mere'] - .1, 'sonnerie', 0.3))
    pas_marche(K['non'], K['meurt'], lambda u: keys(u, [(0, 200.0), (K['meurt'] - K['non'], 760.0)]) - 200, 1.9, False, 0.3, 'pas')
    SFX.append((K['meurt'] + .1, 'bip', 0.25))
    SFX.append((K['cases'], 'bulle', 0.3)); SFX.append((K['cases'] + .25, 'bulle', 0.3))
    SFX.append((K['cta'] + .75, 'tap', 0.4)); SFX.append((K['cta'] + .8, 'pop', 0.35))
    SFX.append((K['cta'] + 1.55, 'tap', 0.4)); SFX.append((K['cta'] + 1.6, 'ding', 0.35))
    # bruits des personnages (fichiers ElevenLabs), discrets sous la narration
    for t, k in ((K['quote'] - .6, 'v_sanglot_frere'), (K['promis'] + .4, 'v_souffle'), (K['espoir'] - .8, 'v_pleurs_mere'), (K['oui'] + .5, 'v_rire')):
        if os.path.exists(os.path.join(P, 'bruits', BRUITS[k][0])): SFX.append((t, k, 1.0))

BRUITS = dict(v_sanglot_frere=('sanglot.mp3', 0, 1.6), v_souffle=('souffle.mp3', 0, 1.4), v_pleurs_mere=('pleurs_mere.mp3', 0, 1.8), v_rire=('rire.mp3', 0, 1.2))
SFX_LEVEL = dict(pas=.2, bip=.2, bip_doux=.06, papier=.18, tampon=.28, moteur=.12, pneus=.2, choc=.35, cles=.2, sonnerie=.18, bulle=.2,
                 tap=.25, pop=.22, ding=.2, v_sanglot_frere=.2, v_souffle=.22, v_pleurs_mere=.2, v_rire=.2)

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
        'tampon': lambda: (lp(noise(.2), .3) * env(.2, .001, .03) + .8 * tone(70, .2) * env(.2, .001, .05)),
        'moteur': lambda: (tone(55, 2.0) + .5 * tone(110, 2.0)) * (0.6 + 0.4 * np.sin(2*np.pi*9*np.arange(int(2.0*sr))/sr)) * np.hanning(int(2.0*sr)),
        'pneus': lambda: lp(noise(.6), .6) * np.sin(2*np.pi*np.cumsum(np.linspace(900, 1300, int(.6*sr)))/sr) * np.hanning(int(.6*sr)),
        'choc': lambda: (lp(noise(.8), .2) * env(.8, .001, .2) + tone(50, .8) * env(.8, .001, .25) + .4 * noise(.8) * env(.8, .001, .08)),
        'cles': lambda: sum(tone(f, .4) * env(.4, .001, .05) * (np.arange(int(.4*sr)) > int(d*sr)) for f, d in ((3200, 0), (4100, .05), (3600, .11), (4500, .16))),
        'sonnerie': lambda: np.concatenate([(tone(880, .25) + tone(1100, .25)) * env(.25, .005, .2), np.zeros(int(.15*sr)), (tone(880, .25) + tone(1100, .25)) * env(.25, .005, .2)]),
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
    TS = [0.3, 1.5, 3.6, 5.5, 7.6, 8.5, 10.6, 14.4, 18.5, 24.2, 26.6, 29.0, 31.5, 33.6, 37.0, 41.5]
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
