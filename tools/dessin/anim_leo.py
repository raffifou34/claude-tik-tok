"""« La promesse à ta sœur » (Léo) animée en entier (~41 s de voix + outro avec cases et appel à l'action). Pas de musique.
usage: python3 anim_leo.py sortie.mp4 dossier_travail [t_debut t_fin]
       PLANCHE=1 python3 anim_leo.py planche.jpg dossier_travail      (16 images clés)
       AUDIO_SEUL=1 python3 anim_leo.py sortie.mp4 dossier_travail    (refaire seulement le son)
Les instants clés sont dans K (à recaler sur words.json après l'alignement de la voix)."""
import sys, os, math, json, subprocess, wave, base64
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
from perso import perso, OL
from profil import perso_profil, marche
from decor import wall, baseboard, planks, tiles, rug, plant, picture, window_night, curtains, wardrobe, shelf_books, shadow, candle
import scenes as S

P = os.path.join(HERE, '..', '..', 'projects', 'leo')
VOICE_FILE, WORDS_FILE = 'voice.mp3', 'words.json'

class _NoVoice:
    """avant la vraie voix (planche) : bouche qui bouge un peu"""
    def mouth(self, t): return 0.35 + 0.35 * math.sin(t * 23)
VOICE = Voice(os.path.join(P, VOICE_FILE)) if os.path.exists(os.path.join(P, VOICE_FILE)) else _NoVoice()

# ---------------------------------------------------------------- instants clés (s)
K = dict(   # calé sur words.json (voix du 2026-12-05, 37,95 s)
    juge=0.0, leo=2.3, soeur=4.75, promesse=7.0, quote=9.25, quote_end=11.0, escalier=11.25, failli=14.38, sobre=15.75, recup=17.9,
    soir=19.3, question=21.5, dq=22.95, dq_end=24.1, verite=24.5, perd=27.34, mens=28.6, rechute=30.86,
    final=34.0, turn=35.4, q_end=37.75, cases=37.95, cta=38.35, end=41.5)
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

# ---------------------------------------------------------------- distribution propre à cette vidéo
LEO = dict(top='#3fae5a', top_sh='#2f8f48', legs='#2f4a7a', hair='#8a5230', hood=True)       # Léo, 8 ans (sweat vert)
PERE = dict(hair='#2a2220', hair_style='court', top='#6a7380', top_sh='#555d68', legs='#3a3d44', shoes='#2a2220', beard=True, skin='#e9b993')
JUGE = dict(top='#1f1f26', top_sh='#121218', suit=False, legs='#1f1f26', hair='#c9c9c9', glasses=True)
def leo(x, y, sc, expr, u, **kw):
    pose = kw.pop('pose', {}); look = kw.pop('look', 0)
    return perso('frere', x, y, sc, expr=expr, look=look, pose=dict(dict(blink=blink(u, .2)), **pose), **LEO)
def papa(x, y, sc, expr, u, **kw):
    pose = kw.pop('pose', {}); look = kw.pop('look', 0)
    return perso('pere_ami', x, y, sc, expr=expr, look=look, pose=dict(dict(blink=blink(u, .7)), **pose), **PERE, **kw)

def flash_bleu(t):
    on = (math.sin(t * 18) > 0)
    return f'<rect x="-600" y="-400" width="2300" height="2800" fill="{"#2f6bff" if on else "#ff3040"}" opacity=".16"/>'

def maison(t):
    s = wall(-500, -300, 2100, 1800, '#e9d2b0', '#d8bc94', stripes='#f1dfc4')
    s += planks(-500, 1450, 2100, 600, '#9a6e4c', '#83593a') + baseboard(-500, 1440, 2100)
    s += window_night(780, 330, 340, 430, t) + curtains(780, 330, 340, 430, '#3f5a8a', t)
    s += picture(-200, 360, 180, 140) + shelf_books(60, 440, 320) + plant(1280, 1450, 1.0, t=t)
    return s

# ---------------------------------------------------------------- 1. la tombe de ta sœur (0 - 2.0)
# ---------------------------------------------------------------- 1b. tu élèves Léo (2.0 - 4.4)
# ---------------------------------------------------------------- 2. la promesse (4.4 - 9.0) : souvenir sépia
def s_promesse(T):
    u = T - K['promesse']
    s = wall(-500, -300, 2100, 1800, '#c3c7e6', '#adb2d6', stripes='#d2d5ee')
    s += planks(-500, 1440, 2100, 600, '#a8784a', '#8f6238') + baseboard(-500, 1430, 2100)
    s += window_night(-380, 330, 330, 430, u) + curtains(-380, 330, 330, 430, '#b5493c', u) + picture(820, 380, 200, 150)
    s += S.bed(60, 1150, 960, '#f4eef4')
    qt = talk(T, K['quote'], K['quote_end'])
    grip = seg(T, K['quote'] - .4, K['quote'])
    s += perso('soeur', 380, 860, 1.7, expr='triste' if qt == 0 else 'neutre', look=12, pose=dict(blink=blink(u, .4, 3.5), mouth=qt, head=8 + 2 * math.sin(u), lookY=-2,
               arm_r=(lerp(30, 70, grip), lerp(40, 30, grip)), arm_l=(30, 40), noshadow=True), top='#f4f4f8', top_sh='#dcdce6')
    s += f'<rect x="60" y="1220" width="960" height="230" rx="30" {st("#e8d8f0",4)}/>'   # couverture
    s += perso('heros', 780, 800, 1.9, expr='pleure', look=-12, pose=dict(blink=blink(u, 1.1), head=-6, bob=1.2 * math.sin(u * 1.5), arm_l=(lerp(14, 70, grip), lerp(6, 30, grip)), arm_r=(14, 6)))
    if grip > .8: s += f'<circle cx="590" cy="1120" r="32" fill="#f2c4a2" stroke="{OL}" stroke-width="4"/>'
    cx, cy, z = keys(T, [(K['promesse'], (700.0, 1000.0, 1.3)), (K['promesse'] + .6, (560.0, 1000.0, 1.0)), (K['quote'] - .2, (520.0, 1000.0, 1.12)), (K['quote'] + .4, (420.0, 900.0, 1.55)), (K['quote'] + .65, (420.0, 880.0, 1.55)), (K['quote'] + .8, (410.0, 860.0, 1.9)), (K['escalier'] + .2, (410.0, 850.0, 2.0))])
    return f'<g filter="url(#sepia)">' + camera(s, cx, cy, z) + '</g><rect width="1080" height="1920" fill="#ffb060" opacity=".10"/><rect width="1080" height="1920" fill="url(#vigS)"/>'

# ---------------------------------------------------------------- 3. il y a cinq ans : l'escalier (9.0 - 14.0)
def escalier(t):
    s = wall(-500, -300, 2100, 2000, '#b9a890', '#a39278')
    for k in range(9):   # marches qui descendent de gauche à droite
        x = -300 + k * 130; y = 560 + k * 110
        s += f'<rect x="{x}" y="{y}" width="{1500 - x}" height="110" fill="#8a5a3c" stroke="{OL}" stroke-width="4"/><rect x="{x}" y="{y}" width="{1500 - x}" height="18" fill="#a8744c"/>'
    s += f'<path d="M-300 470 L860 1420" stroke="#6b4630" stroke-width="18"/>' + ''.join(f'<path d="M{-260+k*130} {500+k*110} l0 -110" stroke="#6b4630" stroke-width="10"/>' for k in range(9))
    s += planks(-500, 1550, 2100, 600, '#7a5236', '#64422a')
    return s

# ---------------------------------------------------------------- 4. il ne boit plus depuis trois ans ; il veut récupérer son fils (14.0 - 18.0)
def ecole(t):
    s = '<rect x="-600" y="-400" width="2300" height="1600" fill="#9fd3f0"/>'
    s += f'<rect x="-500" y="300" width="2100" height="860" {st("#e8c9a0",5)}/>'
    for c in range(8): s += f'<rect x="{-440+c*260}" y="400" width="160" height="200" fill="#7fb5dc" stroke="#f4efe6" stroke-width="10"/>'
    s += f'<rect x="380" y="240" width="320" height="90" rx="8" {st("#3f5a8a",4)}/>' + txt(540, 302, 'ÉCOLE', 54, '#fff')
    s += tiles(-500, 1160, 2100, 900, '#c9ccd2', '#b4b8bf')
    s += ''.join(f'<rect x="{-500+k*60}" y="900" width="14" height="300" fill="#3a3d44"/>' for k in range(36)) + f'<rect x="-500" y="900" width="2100" height="16" fill="#3a3d44"/><rect x="-500" y="1040" width="2100" height="12" fill="#3a3d44"/>'
    return s

# ---------------------------------------------------------------- 5. chaque soir, Léo réclame son papa (18.0 - 20.6)
# ---------------------------------------------------------------- 6. la convocation du juge (20.6 - 23.6)
# ---------------------------------------------------------------- tribunal (commun aux deux options et à la fin)
def salle(t):
    s = wall(-500, -300, 2100, 1800, '#d9c9a8', '#c4b290', stripes='#e2d4b8')
    s += planks(-500, 1450, 2100, 600, '#6b4630', '#56381f') + baseboard(-500, 1440, 2100, '#5a3a26')
    s += f'<rect x="300" y="160" width="480" height="300" rx="10" {st("#7a4e32",5)}/><path d="M540 220 L540 400 M480 400 L600 400 M420 260 L660 260 M420 260 L380 340 L460 340Z M660 260 L620 340 L700 340Z" fill="none" stroke="#e7c66a" stroke-width="9" stroke-linejoin="round"/><path d="M380 340 Q420 380 460 340 M620 340 Q660 380 700 340" fill="#e7c66a" stroke="#e7c66a" stroke-width="6"/>'
    s += f'<rect x="-480" y="200" width="160" height="1000" fill="#3f5a8a"/><rect x="1240" y="200" width="160" height="1000" fill="#3f5a8a"/>'
    return s

# ---------------------------------------------------------------- 7. demain, devant ce juge + outro
def couloir_trib(t):
    s = wall(-500, -300, 2100, 1800, '#d9d2c4', '#c6bca8', stripes='#e4ddd0')
    s += tiles(-500, 1200, 2100, 900, '#b8b0a2', '#a39a8a')
    s += f'<rect x="300" y="300" width="560" height="900" {st("#6b4630",6)}/><path d="M580 300 L580 1200" stroke="{OL}" stroke-width="5"/><circle cx="550" cy="780" r="16" fill="#e7c66a"/><circle cx="610" cy="780" r="16" fill="#e7c66a"/>'
    s += f'<rect x="380" y="200" width="400" height="80" rx="8" {st("#e7c66a",4)}/>' + txt(580, 256, "SALLE D'AUDIENCE", 36, '#2b2320')
    s += f'<rect x="-420" y="1000" width="560" height="40" rx="10" {st("#8a5a3c",4)}/><rect x="-400" y="1040" width="18" height="160" fill="#5a3a26"/><rect x="100" y="1040" width="18" height="160" fill="#5a3a26"/>'
    s += plant(1180, 1200, 1.1, t=t)
    return s

def shake(T, t0, d=.35, a=18.0):
    if T < t0 or T > t0 + d: return 0.0, 0.0
    k = 1 - (T - t0) / d
    return a * k * math.sin(T * 90), a * k * math.cos(T * 77)
def cam(s, T, cx, cy, z, hits=()):
    dx = dy = 0.0
    for h in hits:
        a, b = shake(T, *h) if isinstance(h, tuple) else shake(T, h); dx += a; dy += b
    return camera(s, cx + dx, cy + dy, z)
def leo_p(x, y, sc, expr, facing, d, run=False, amp=1.0):
    return perso_profil('frere', x, y, sc, expr=expr, facing=facing, pose=marche(d, sc, amp, run), **LEO)
def papa_p(x, y, sc, expr, facing, d, amp=1.0):
    return perso_profil('pere_ami', x, y, sc, expr=expr, facing=facing, pose=marche(d, sc, amp), **PERE)

# ---------------------------------------------------------------- 0. la convocation (ouverture : la lettre claque)
def s_juge(T):
    u = T - K['juge']
    s = '<rect x="-600" y="-400" width="2300" height="2800" fill="#a26c48"/>' + ''.join(f'<path d="M-600 {k*120-400} L1700 {k*120-400}" stroke="#8e5a3a" stroke-width="5"/>' for k in range(24))
    sl = seg(u, 0, .35)
    s += f'<g transform="translate(0 {lerp(1500, 0, sl):.0f}) rotate({lerp(25, -3, sl):.1f} 540 900)"><rect x="160" y="420" width="760" height="980" fill="#000" opacity=".25" transform="translate(12 16)"/><rect x="160" y="420" width="760" height="980" {st("#fffdf4",5)}/>'
    s += txt(540, 540, 'TRIBUNAL', 70, '#3f5a8a') + txt(540, 600, 'JUGE AUX AFFAIRES FAMILIALES', 30, '#5a5d66')
    s += f'<circle cx="540" cy="720" r="70" fill="none" stroke="#3f5a8a" stroke-width="6"/><path d="M540 670 L540 770 M490 700 L590 700 M490 700 L470 740 L510 740Z M590 700 L570 740 L610 740Z" fill="none" stroke="#3f5a8a" stroke-width="5"/>'
    s += txt(540, 900, 'AUDIENCE', 60, '#2b2320')
    b = seg(u, 1.3, 1.6)
    s += f'<g opacity="{b:.2f}">' + txt(540, 1110, 'Garde de Léo', 50, '#2b2320') + txt(540, 1190, 'Témoin : toi', 46, '#5a5d66') + '</g>'
    s += ''.join(f'<path d="M240 {1260+k*30} l{600-k*90} 0" stroke="#bbb" stroke-width="5"/>' for k in range(4))
    st_ = seg(u, .75, .9)   # le tampon « DEMAIN 9 H » qui s'écrase
    if st_ > 0:
        s += f'<g transform="translate(540 990) rotate(-8) scale({lerp(2.6, 1, st_):.2f})" opacity="{st_:.2f}"><rect x="-260" y="-70" width="520" height="120" rx="14" fill="none" stroke="#d94f4f" stroke-width="10"/>' + txt(0, 22, 'DEMAIN · 9 H', 72, '#d94f4f') + '</g>'
    s += '</g>'
    cx, cy, z = keys(u, [(0, (540.0, 900.0, 1.0)), (0.35, (540.0, 900.0, 1.0)), (0.8, (540.0, 980.0, 1.35)), (1.3, (540.0, 1000.0, 1.25)), (2.6, (540.0, 1060.0, 1.5))])
    return font() + cam(s, T, cx, cy, z, (K['juge'] + .35, K['juge'] + .9))

# ---------------------------------------------------------------- 1. Léo arrive en courant au petit-déjeuner
def s_leo(T):
    u = T - K['leo']
    s = maison(u)
    s += f'<rect x="60" y="1120" width="960" height="40" rx="8" {st("#a26c48",4)}/><rect x="100" y="1160" width="26" height="290" fill="#6b4630"/><rect x="954" y="1160" width="26" height="290" fill="#6b4630"/>'
    give = seg(u, 1.0, 1.4)
    s += perso('heros', 780, 760, 1.95, expr='sourire', look=-10, pose=dict(blink=blink(u, .8), head=-4 + 3 * math.sin(u * 3), bob=1.5 * math.sin(u * 2.5), arm_l=(lerp(20, 75, give), lerp(20, 30, give)), arm_r=(14, 6), noshadow=True))
    lx = keys(u, [(0, -200.0), (0.8, 380.0)])
    if u < 0.85:
        s += leo_p(lx, 900, 1.45, 'joie', 1, lx + 200, run=True)
    else:
        jump = abs(math.sin((u - .85) * 6)) * (1 - seg(u, 1.4, 1.8))
        s += leo(380, 900 - 60 * jump, 1.45, 'joie', u, look=10, pose=dict(head=5 * math.sin(u * 4), arm_l=(lerp(150, 40, give), 20), arm_r=(lerp(150, 70, give), lerp(20, 30, give)), noshadow=True))
    bx, by = lerp(700, 470, give), lerp(1060, 1010, give)
    s += f'<g transform="translate({bx:.0f} {by:.0f}) rotate({lerp(0, -12, give):.0f})"><rect x="-60" y="-50" width="120" height="100" rx="20" {st("#d9483b",4)}/><rect x="-40" y="-20" width="80" height="40" rx="10" fill="#b8352b"/></g>'
    s += f'<g transform="translate(330 1110)"><ellipse rx="90" ry="16" {st("#ffffff",3)}/><circle cx="-20" cy="-6" r="20" fill="#ffd23f" stroke="{OL}" stroke-width="2"/></g>'
    cx, cy, z = keys(u, [(0, (300.0, 1050.0, 1.35)), (0.8, (420.0, 1000.0, 1.15)), (1.5, (560.0, 1000.0, 1.0)), (2.6, (560.0, 960.0, 1.12))])
    return cam(s, T, cx, cy, z)

# ---------------------------------------------------------------- 2. la tombe : vous arrivez, Léo pose les fleurs
def s_tombe(T):
    u = T - K['soeur']
    s = '<rect x="-600" y="-400" width="2300" height="1600" fill="#9fb4c8"/>'
    for k in range(4):
        cx = -300 + ((k * 460 + u * 40) % 1900)
        s += f'<g opacity=".8"><ellipse cx="{cx:.0f}" cy="{150+(k%2)*80}" rx="120" ry="34" fill="#e9eef3"/><ellipse cx="{cx+50:.0f}" cy="{125+(k%2)*80}" rx="64" ry="34" fill="#e9eef3"/></g>'
    s += '<rect x="-600" y="1100" width="2300" height="1400" fill="#7fa86a"/>'
    for k in range(5):
        x = -400 + k * 420
        s += f'<path d="M{x} 1120 L{x} 960 Q{x+70} 900 {x+140} 960 L{x+140} 1120Z" fill="#b9bcc4" stroke="{OL}" stroke-width="3"/>'
    s += f'<path d="M300 1500 L300 980 Q540 820 780 980 L780 1500Z" {st("#c9ccd4",5)}/>' + txt(540, 1080, 'CLARA', 64, '#3a3d44') + txt(540, 1150, '1995 – 2025', 40, '#3a3d44')
    s += f'<rect x="240" y="1480" width="600" height="80" {st("#a9acb4",4)}/>'
    # feuilles qui volent
    for k in range(8):
        p = (u * .5 + k * .13) % 1
        s += f'<ellipse cx="{-200 + p*1500 + 40*math.sin(u*3+k):.0f}" cy="{700 + (k*97)%600 + 60*math.sin(u*2+k):.0f}" rx="14" ry="7" fill="{("#e7a23a","#d9483b","#c9a03a")[k%3]}" transform="rotate({u*200+k*40:.0f})"/>'
    hx = keys(u, [(0, -250.0), (1.2, 880.0)])
    if u < 1.25:
        s += perso_profil('heros', hx, 1000, 1.6, expr='triste', facing=1, pose=marche(hx + 250, 1.6))
        s += leo_p(hx + 200, 1250, 1.05, 'triste', 1, hx + 250)
        fl = 0.0
    else:
        s += perso('heros', 880, 1000, 1.6, back=True, pose=dict(head=-6, bob=1.2 * math.sin(u * 1.6), arm_l=(10, 4), arm_r=(30, 20)))
        fl = seg(u, 1.4, 2.0)
        s += leo(lerp(1080, 760, seg(u, 1.25, 1.6)), 1250, 1.05, 'triste', u, look=-8, pose=dict(head=-8, lookY=8, arm_l=(lerp(20, 60, fl), lerp(20, 60, fl)), arm_r=(14, 6)))
    for k, c in enumerate(('#e5484d', '#ffd23f', '#ff8fb1', '#ffffff')):
        y = lerp(1300, 1460, fl) if fl < 1 else 1460
        if fl > 0: s += f'<circle cx="{lerp(700, 420+k*70, fl):.0f}" cy="{y + 6*math.sin(u*2+k):.0f}" r="26" fill="{c}" stroke="{OL}" stroke-width="3"/>'
    cx, cy, z = keys(u, [(0, (300.0, 1150.0, 1.3)), (1.2, (700.0, 1180.0, 1.1)), (1.6, (640.0, 1200.0, 1.15)), (2.4, (580.0, 1250.0, 1.35))])
    return font() + cam(s, T, cx, cy, z)

# ---------------------------------------------------------------- 4. l'escalier : secousse à l'impact
def s_escalier(T):
    u = T - K['escalier']
    s = escalier(u)
    push = seg(u, 0.5, 0.75)
    sway = 6 * math.sin(u * 3)
    s += papa(-60, 140, 1.5, 'colere', u, look=10, pose=dict(head=-6 + sway, bob=3 * math.sin(u * 2), arm_r=(lerp(30, 110, push), lerp(40, 10, push)), arm_l=(40, 80), noshadow=True))
    s += f'<g transform="translate(-170 560) rotate({-20 + 20*push:.0f})"><rect x="-20" y="-80" width="40" height="110" rx="10" {st("#3f7a4a",3)}/><rect x="-8" y="-110" width="16" height="34" fill="#3f7a4a" stroke="{OL}" stroke-width="3"/></g>'
    f = seg(u, 0.7, 1.7)
    lx, ly, rot = lerp(220, 800, f), lerp(260, 1150, f), lerp(0, 720, f)
    if f < 1:
        s += f'<g transform="rotate({rot:.0f} {lx:.0f} {ly+200:.0f})">' + leo(lx, ly, 1.0, 'choc', u, pose=dict(blink=0, arm_l=(150, 20), arm_r=(150, -20), noshadow=True)) + '</g>'
    else:
        s += f'<g transform="translate(860 1450) rotate(-90)">' + leo(0, -150, 1.0, 'triste', u, pose=dict(blink=1, arm_l=(40, 20), arm_r=(90, 10), noshadow=True)) + '</g>'
    s += f'<rect x="-600" y="-400" width="2300" height="2800" fill="#0d0f24" opacity=".35"/>'
    imp = K['escalier'] + 1.7
    if imp < T < imp + .25: s += f'<rect x="-600" y="-400" width="2300" height="2800" fill="#ff2020" opacity="{.35*(1-(T-imp)/.25):.2f}"/>'
    if T > K['failli']: s += flash_bleu(T)
    cx, cy, z = keys(u, [(0, (300.0, 560.0, 1.6)), (0.6, (260.0, 600.0, 1.45)), (1.7, (760.0, 1200.0, 1.3)), (K['failli'] - K['escalier'], (820.0, 1300.0, 1.5)), (4.6, (860.0, 1350.0, 1.8))])
    return gris(cam(s, T, cx, cy, z, ((imp, .45, 28.0), (K['escalier'] + .6, .25, 10.0))), .6)

# ---------------------------------------------------------------- 5. sobre depuis 3 ans : il arrive à l'école, Léo accourt
def s_sobre(T):
    u = T - K['sobre']
    s = ecole(u)
    px = keys(u, [(0, -250.0), (1.1, 380.0)])
    wv = seg(T, K['recup'] + .3, K['recup'] + .6)
    if u < 1.15:
        s += papa_p(px, 820, 2.0, 'neutre', 1, px + 250)
    else:
        s += papa(380, 820, 2.0, 'sourire' if T > K['recup'] else 'neutre', u, look=10, pose=dict(head=-4 + 3 * math.sin(u * 2), bob=1.5 * math.sin(u * 2), arm_l=(14, 6),
                  arm_r=(lerp(14, 150, wv) + 14 * math.sin(u * 11) * wv, 20)))
    m = seg(u, .4, .7); pop = m + .25 * math.sin(math.pi * m)
    if m > 0:
        s += f'<g transform="translate(800 560) scale({pop:.2f}) rotate({lerp(-180, 0, m) + 8*math.sin(u*3):.0f})"><circle r="120" fill="#e7c66a" stroke="{OL}" stroke-width="7"/><circle r="94" fill="none" stroke="#b8963a" stroke-width="6"/>' + txt(0, 0, '3 ANS', 52, '#2b2320') + txt(0, 50, 'SOBRE', 32, '#2b2320') + '</g>'
        for k in range(6):
            a = k * math.pi / 3 + u; r = 150 + 20 * math.sin(u * 6 + k)
            s += f'<path d="M{800+r*math.cos(a):.0f} {560+r*math.sin(a):.0f} l10 0" stroke="#ffd23f" stroke-width="10" stroke-linecap="round" opacity="{m:.2f}"/>'
    lx = keys(T, [(K['recup'] - .3, 1300.0), (K['recup'] + .5, 820.0)])
    if T < K['recup'] + .5:
        s += leo_p(lx, 1000, 1.3, 'joie', -1, 1300 - lx, run=True)
    else:
        jump = abs(math.sin(u * 7))
        s += leo(820, 1000 - 40 * jump, 1.3, 'joie', u, look=-10, pose=dict(head=4 * math.sin(u * 4), arm_l=(150, 20 * math.sin(u * 10)), arm_r=(150, -20 * math.sin(u * 10))))
    cx, cy, z = keys(T, [(K['sobre'], (300.0, 900.0, 1.3)), (K['sobre'] + 1.1, (480.0, 860.0, 1.15)), (K['recup'] - .3, (560.0, 1000.0, 1.0)), (K['soir'] + .2, (620.0, 1020.0, 1.15))])
    return font() + cam(s, T, cx, cy, z)

# ---------------------------------------------------------------- 6. chaque soir : Léo serre la photo, larmes
def s_soir(T):
    u = T - K['soir']
    s = wall(-500, -300, 2100, 1800, '#3e4a7a', '#34406a')
    s += planks(-500, 1450, 2100, 600, '#5a4a5a', '#4a3a4a')
    s += window_night(640, 300, 360, 440, u) + curtains(640, 300, 360, 440, '#6a5a9a', u)
    for k in range(6):
        tw = .4 + .4 * abs(math.sin(u * 3 + k))
        s += f'<path d="M{-300+k*160} {200+(k%2)*80} l12 26 28 4 -20 18 6 28 -26 -14 -26 14 6 -28 -20 -18 28 -4z" fill="#ffe27a" opacity="{tw:.2f}"/>'
    s += S.bed(-100, 1150, 900, '#9ab8e8')
    rock = math.sin(u * 3.2)
    hug = seg(u, 0.3, 0.8)
    s += leo(300, 880, 1.5, 'pleure', u, look=0, pose=dict(head=-8 + 4 * rock, lookY=8, bob=2 * rock, arm_l=(lerp(40, 60, hug), lerp(70, 110, hug)), arm_r=(lerp(40, 60, hug), lerp(70, 110, hug)), noshadow=True))
    py = lerp(1180, 1110, hug)
    s += f'<g transform="translate(300 {py:.0f}) rotate({-4 + 3*rock:.1f})"><rect x="-80" y="-60" width="160" height="120" rx="6" {st("#b8873f",4)}/><rect x="-66" y="-46" width="132" height="92" fill="#ffe2b0"/>'
    s += f'<clipPath id="ph"><rect x="-66" y="-46" width="132" height="92"/></clipPath><g clip-path="url(#ph)">' + perso('pere_ami', -24, -40, 0.4, expr='sourire', **PERE, pose=dict(noshadow=True)) + perso('frere', 26, -10, 0.3, expr='joie', **LEO, pose=dict(noshadow=True)) + '</g></g>'
    for k in range(3):   # larmes qui tombent
        p = (u * 1.2 + k / 3) % 1
        s += f'<path d="M{276 + k*24} {1060 + p*120:.0f} q-8 14 0 20 q8 -6 0 -20z" fill="#7fd4ff" opacity="{1-p:.2f}"/>'
    s += f'<rect x="-100" y="1300" width="900" height="150" {st("#9ab8e8",4)}/>'
    cx, cy, z = keys(u, [(0, (600.0, 900.0, 1.0)), (0.6, (420.0, 1000.0, 1.2)), (2.4, (310.0, 1020.0, 1.6))])
    return cam(s, T, cx, cy, z)

# ---------------------------------------------------------------- 7. le juge pose la question : 3 coups de marteau
def s_question(T):
    u = T - K['question']
    s = salle(u)
    s += perso('directeur', 540, 560, 1.5, expr='neutre', look=keys(T, [(K['dq'] - .2, 0.0), (K['dq'], -8.0)]), pose=dict(blink=blink(u, .5), mouth=talk(T, K['dq'], K['dq_end']), head=-3 + 3 * math.sin(u * 2), noshadow=True), **JUGE)
    s += f'<rect x="200" y="880" width="680" height="320" {st("#7a4e32",5)}/><rect x="180" y="860" width="720" height="40" {st("#8a5a3c",4)}/>'
    hits = [K['question'] + .2 + k * .35 for k in range(3)]
    ang = -35
    for h in hits:
        ang += 35 * (seg(T, h - .12, h) - seg(T, h, h + .15))
    s += f'<g transform="translate(700 850) rotate({ang:.0f})"><rect x="-14" y="-10" width="28" height="90" fill="#6b4630"/><rect x="-50" y="-40" width="100" height="44" rx="8" {st("#8a5a3c",4)}/></g>'
    shock = seg(T, K['dq_end'] - .5, K['dq_end'] - .3)
    s += perso('heros', 200, 900, 1.9, expr='choc' if shock > .5 else 'triste', look=8, pose=dict(blink=blink(u, 1.1) if shock < .5 else 0, head=4 - 6 * shock, lookY=-4, arm_l=(14, 6), arm_r=(14, 6), bob=1.2 * math.sin(u * 1.7) - 8 * shock))
    s += papa(880, 900, 1.9, 'coupable', u, look=-8, pose=dict(head=-4, lookY=4, arm_l=(14, 6), arm_r=(14, 6), bob=1.2 * math.sin(u * 1.4)))
    cx, cy, z = keys(T, [(K['question'], (600.0, 880.0, 1.4)), (K['question'] + 1.0, (560.0, 920.0, 1.1)), (K['dq'] - .1, (540.0, 760.0, 1.5)), (K['dq_end'] - .5, (540.0, 780.0, 1.6)),
                         (K['dq_end'] - .25, (260.0, 860.0, 1.9)), (K['verite'] + .2, (250.0, 860.0, 2.0))])
    return cam(s, T, cx, cy, z, tuple((h, .2, 12.0) for h in hits) + ((K['dq_end'] - .25, .3, 16.0),))

# ---------------------------------------------------------------- 8. si tu dis la vérité : il s'en va
def s_verite(T):
    u = T - K['verite']
    s = salle(u)
    s += perso('directeur', 540, 560, 1.5, expr='neutre', look=-6, pose=dict(blink=blink(u, .5), head=-3, noshadow=True), **JUGE)
    s += f'<rect x="200" y="880" width="680" height="320" {st("#7a4e32",5)}/><rect x="180" y="860" width="720" height="40" {st("#8a5a3c",4)}/>'
    s += perso('heros', 200, 900, 1.9, expr='triste', look=8, pose=dict(blink=blink(u, 1.1), mouth=talk(T, K['verite'] + .1, K['perd'] - .3), head=4 + 3 * math.sin(u * 4), arm_l=(14, 6), arm_r=(30, 40 + 15 * math.sin(u * 5)), bob=1.5 * math.sin(u * 2.2)))
    t0 = K['perd'] + .2
    if T < t0:
        s += papa(880, 900, 1.9, 'neutre', u, look=-8, pose=dict(head=-2, arm_l=(14, 6), arm_r=(14, 6), bob=1.2 * math.sin(u * 1.4)))
    else:
        px = keys(T, [(t0, 880.0), (t0 + 1.0, 1450.0)])
        s += papa_p(px, 900, 1.9, 'triste', 1, px - 880)
    lp_ = seg(T, K['perd'] + .3, K['perd'] + .6)
    if lp_ > 0:
        s += f'<g transform="translate(1120 660) scale({lp_ + .15*math.sin(math.pi*lp_):.2f}) translate(-1120 -660)"><rect x="1000" y="500" width="240" height="320" fill="#d9eef8" stroke="{OL}" stroke-width="6"/><clipPath id="vit"><rect x="1000" y="500" width="240" height="320"/></clipPath><g clip-path="url(#vit)">' + leo(1120, 560, 1.0, 'pleure', u, pose=dict(head=-6 + 4 * math.sin(u * 7), noshadow=True)) + '</g></g>'
    cx, cy, z = keys(T, [(K['verite'], (300.0, 900.0, 1.5)), (K['verite'] + .8, (480.0, 1000.0, 1.05)), (K['perd'] - .1, (520.0, 1000.0, 1.0)), (K['perd'] + .5, (980.0, 900.0, 1.3)), (K['mens'] + .2, (1060.0, 800.0, 1.6))])
    return gris(cam(s, T, cx, cy, z), seg(T, K['perd'] + .2, K['perd'] + .8))

# ---------------------------------------------------------------- 9. si tu mens : Léo saute dans ses bras ; puis la rechute
def s_mens(T):
    u = T - K['mens']
    if T < K['rechute']:
        s = ecole(u + 3)
        lx = keys(u, [(0, 1300.0), (0.8, 700.0)])
        if u < 0.8:
            s += papa(560, 820, 2.0, 'joie', u, look=10, pose=dict(head=6, arm_l=(14, 6), arm_r=(lerp(14, 100, seg(u, .3, .8)), lerp(6, 40, seg(u, .3, .8)))))
            s += leo_p(lx, 1000, 1.3, 'joie', -1, 1300 - lx, run=True)
        else:
            lift = seg(u, .8, 1.1); spin = math.sin((u - .8) * 5) * lift
            s += papa(560, 820, 2.0, 'joie', u, look=-8, pose=dict(head=6 + 6 * spin, bob=2 * math.sin(u * 8), arm_l=(lerp(100, 120, lift), 40), arm_r=(lerp(100, 120, lift), 40)))
            s += leo(lerp(700, 600, lift), lerp(1000, 760, lift) + 10 * math.sin(u * 8), 1.3, 'joie', u, look=-10, pose=dict(head=6 * spin, arm_l=(150, 30), arm_r=(150, 30)))
            for k in range(10):   # petits cœurs
                p = (u * .8 + k * .1) % 1
                s += f'<path d="M{400 + (k*67)%400 + 20*math.sin(u*3+k):.0f} {900 - p*500:.0f} c-12 -14 -30 0 0 24 c30 -24 12 -38 0 -24z" fill="#ff5a7a" opacity="{(1-p)*lift:.2f}"/>'
        cx, cy, z = keys(u, [(0, (900.0, 1000.0, 1.3)), (0.8, (640.0, 980.0, 1.05)), (2.2, (600.0, 900.0, 1.3))])
        return font() + cam(s, T, cx, cy, z, ((K['mens'] + .82, .2, 8.0),))
    v = T - K['rechute']
    s = escalier(v)
    s += f'<rect x="-600" y="-400" width="2300" height="2800" fill="#0d0f24" opacity=".35"/>'
    s += leo(-40, 160, 1.3, 'choc' if v > .6 else 'triste', v, look=8, pose=dict(head=-6, lookY=8, arm_l=(14, 6), arm_r=(14, 6), noshadow=True, blink=0 if v > .6 else blink(v, .2)))
    sh = seg(v, 0.2, 0.7)
    s += f'<g opacity="{.75*sh:.2f}" transform="translate(900 1400) scale({lerp(.6, 1.15, sh):.2f}) translate(-900 -1400)"><ellipse cx="900" cy="900" rx="180" ry="520" fill="#000"/><circle cx="900" cy="380" r="120" fill="#000"/></g>'
    fall = seg(v, .8, 1.3)
    s += f'<g transform="translate({lerp(780, 1000, fall):.0f} 1440) rotate({lerp(0, 90, fall):.0f})"><rect x="-26" y="-110" width="52" height="140" rx="12" {st("#3f7a4a",3)}/><rect x="-10" y="-150" width="20" height="44" fill="#3f7a4a" stroke="{OL}" stroke-width="3"/></g>'
    cx, cy, z = keys(v, [(0, (700.0, 1200.0, 1.3)), (0.7, (600.0, 1000.0, 1.0)), (1.4, (150.0, 520.0, 1.5)), (3.2, (120.0, 480.0, 1.8))])
    return gris(cam(s, T, cx, cy, z, ((K['rechute'] + 1.3, .3, 14.0),)), 1.0)

# ---------------------------------------------------------------- 10. tu arrives devant la salle d'audience + outro
HX = 560
def s_final(T):
    u = T - K['final']
    s = couloir_trib(u)
    s += leo(-180, 760, 1.2, 'triste', u, look=10, pose=dict(head=-4 + 3 * math.sin(u * 2), arm_l=(14, 6), arm_r=(14, 6), noshadow=True))
    s += papa(1000, 820, 1.7, 'triste', u, look=-10, pose=dict(head=-6 + 2 * math.sin(u * 1.5), arm_l=(14, 6), arm_r=(14, 6)))
    wk = keys(u, [(0, -200.0), (0.9, float(HX))])
    if u < 0.95:
        s += perso_profil('heros', wk, 860, 2.15, expr='triste', facing=1, pose=marche(wk + 200, 2.15, amp=1 - seg(u, .75, .95)))
    elif T < K['turn']:
        s += perso('heros', HX, 860, 2.15, back=True, pose=dict(head=keys(u, [(0.95, 0.0), (1.2, -6.0)]), bob=1.5 * math.sin(u * 2.2), arm_l=(10, 4), arm_r=(10, 4)))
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
    cx, cy, z = keys(T, [(K['final'], (300.0, 1000.0, 1.2)), (K['final'] + .9, (540.0, 1000.0, 1.0)), (K['turn'], (580.0, 1040.0, 1.1)), (K['turn'] + .4, (560.0, 1080.0, 1.25)), (END, (560.0, 1070.0, 1.32))])
    return font() + cam(s, T, cx, cy, z) + choix(T) + cta(T)

def choix(T):
    """deux cases au-dessus de sa tête : La vérité / Tu mens"""
    if T < K['cases']: return ''
    s = ''
    for k, (t_, col, t0) in enumerate((('LA VÉRITÉ', '#3fae5a', K['cases']), ('TU MENS', '#d9483b', K['cases'] + .25))):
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

SCENES = [(K['juge'], K['leo'] + .15, s_juge), (K['leo'], K['soeur'] + .15, s_leo), (K['soeur'], K['promesse'] + .15, s_tombe), (K['promesse'], K['escalier'] + .15, s_promesse),
          (K['escalier'], K['sobre'] + .15, s_escalier), (K['sobre'], K['soir'] + .15, s_sobre), (K['soir'], K['question'] + .15, s_soir), (K['question'], K['verite'] + .15, s_question),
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
    SFX.append((K['juge'] + .3, 'papier', 0.4)); SFX.append((K['juge'] + .9, 'marteau', 0.4))
    pas_marche(K['leo'], K['leo'] + .85, lambda u: keys(u, [(0, -200.0), (0.8, 380.0)]) + 200, 1.45, True, 0.25, 'pas')
    pas_marche(K['soeur'], K['soeur'] + 1.25, lambda u: keys(u, [(0, -250.0), (1.2, 880.0)]) + 250, 1.6, False, 0.25, 'pas')
    pas_marche(K['sobre'], K['sobre'] + 1.15, lambda u: keys(u, [(0, -250.0), (1.1, 380.0)]) + 250, 2.0, False, 0.25, 'pas')
    pas_marche(K['recup'] - .3, K['recup'] + .5, lambda u: 1300 - keys(K['recup'] - .3 + u, [(K['recup'] - .3, 1300.0), (K['recup'] + .5, 820.0)]), 1.3, True, 0.25, 'pas')
    for k in range(3): SFX.append((K['question'] + .2 + k * .35, 'marteau', 0.4))
    SFX.append((K['escalier'] + 1.7, 'boum', 0.5))
    pas_marche(K['perd'] + .2, K['perd'] + 1.2, lambda u: keys(K['perd'] + .2 + u, [(K['perd'] + .2, 880.0), (K['perd'] + 1.2, 1450.0)]) - 880, 1.9, False, 0.25, 'pas')
    pas_marche(K['mens'], K['mens'] + .8, lambda u: 1300 - keys(u, [(0, 1300.0), (0.8, 700.0)]), 1.3, True, 0.25, 'pas')
    pas_marche(K['final'], K['final'] + .95, lambda u: keys(u, [(0, -200.0), (0.9, 560.0)]) + 200, 2.15, False, 0.25, 'pas')
    SFX.append((K['leo'] + .4, 'tasse', 0.3))
    SFX.append((K['escalier'] + .1, 'verre', 0.3)); SFX.append((K['escalier'] + .75, 'tissu', 0.35))
    for k in range(5): SFX.append((K['escalier'] + .9 + k * .22, 'chute', 0.35))      # Léo qui dévale les marches
    SFX.append((K['failli'], 'sirene', 0.25))
    SFX.append((K['sobre'] + .55, 'pop', 0.25)); SFX.append((K['sobre'] + .6, 'ding', 0.2))
    SFX.append((K['perd'] + .5, 'marteau', 0.3))
    SFX.append((K['rechute'] + .1, 'verre', 0.3))
    SFX.append((K['cases'], 'bulle', 0.3)); SFX.append((K['cases'] + .25, 'bulle', 0.3))
    SFX.append((K['cta'] + .75, 'tap', 0.4)); SFX.append((K['cta'] + .8, 'pop', 0.35))
    SFX.append((K['cta'] + 1.55, 'tap', 0.4)); SFX.append((K['cta'] + 1.6, 'ding', 0.35))
    # bruits des personnages (fichiers ElevenLabs)
    for t, k in ((K['soeur'] + .6, 'v_reniflement'), (K['escalier'] + .85, 'v_cri'), (K['soir'] + .2, 'v_papa'), (K['perd'] + .4, 'v_sanglot'), (K['mens'] + .3, 'v_rire')):
        if os.path.exists(os.path.join(P, 'bruits', BRUITS[k][0])): SFX.append((t, k, 1.0))

BRUITS = dict(v_reniflement=('reniflement.mp3', 0, 1.2), v_cri=('cri.mp3', 0, 1.0), v_papa=('papa.mp3', 0, 1.4), v_sanglot=('sanglot.mp3', 0, 2.0), v_rire=('rire.mp3', 0, 1.5))
SFX_LEVEL = dict(pas=.2, boum=.3, tasse=.2, verre=.2, tissu=.15, chute=.22, sirene=.12, pop=.22, ding=.2, papier=.2, marteau=.25, bulle=.2, tap=.25,
                 v_reniflement=.18, v_cri=.24, v_papa=.2, v_sanglot=.18, v_rire=.2)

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
        'pas': lambda: lp(noise(.12), .08) * env(.12, .002, .03) * 3,
        'boum': lambda: (lp(noise(.5), .05) * env(.5, .002, .12) + tone(60, .5) * env(.5, .002, .15)),
        'verre': lambda: (tone(2600, .3) * env(.3, .0005, .04) + .7 * tone(3900, .3) * env(.3, .0005, .03)),
        'tissu': lambda: lp(noise(.5), .1) * np.hanning(int(.5*sr)),
        'papier': lambda: noise(.3) * np.hanning(int(.3*sr)) * .3,
        'marteau': lambda: (lp(noise(.3), .3) * env(.3, .0005, .03) + tone(180, .3) * env(.3, .001, .06)),
        'sirene': lambda: np.sin(2*np.pi*np.cumsum(700 + 250*np.sign(np.sin(2*np.pi*1.5*np.arange(int(2.0*sr))/sr)))/sr) * np.hanning(int(2.0*sr)),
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
    TS = [0.6, 3.2, 5.6, 9.8, 13.0, 14.9, 18.4, 20.4, 23.4, 26.0, 28.0, 29.8, 32.4, 35.0, 37.0, 40.6]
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
