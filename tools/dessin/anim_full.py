"""« Le mariage » animé en entier (45 s de voix + 2,5 s de fin). Effets sonores synthétisés, pas de musique.
usage: python3 anim_full.py sortie.mp4 dossier_travail [t_debut t_fin]"""
import sys, os, math, json, subprocess, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
from perso import perso, OL
from decor import candle, chandelier
from profil import perso_profil, walk_pose, marche
import scenes as S
import anim_mariage as AM
import fonds as F   # scène de pluie + couloir (essai validé)

P = AM.P
VOICE = AM.VOICE
END = 48.7   # fin raccourcie de 1,3 s (2026-12-04)
SFX = []   # (temps, type, gain)

def st(f, sw=4): return f'fill="{f}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round"'
GRIS = '<filter id="gris"><feColorMatrix type="saturate" values="0.25"/></filter>'
DEFS = S.DEFS.replace('</defs>', GRIS + '</defs>')

def steps(t0, t1, rate, gain=0.5, kind='pas'):
    """bruits de pas aux instants où la phase de marche passe par k*pi"""
    k = math.ceil(0.01 * rate / math.pi)
    while True:
        u = k * math.pi / rate
        if u > t1 - t0: break
        SFX.append((t0 + u, kind, gain)); k += 1

# ---------------------------------------------------------------- 1. le baiser (0 - 4.2)
PARK1 = S.parking_bg() + S.lamp(770, 1180, 560) + S.car(640, 1010, '#3a4466', 1.15)
RAIN = AM.RAIN
def s_baiser(T):
    u = T
    s = F.parking(T)
    sway = 2.5 * math.sin(u * 2.2)
    s += f'<g transform="rotate({sway:.2f} 690 1180)">'
    s += perso('fiance', 700, 700, 1.3, pose=dict(head=6 + 2*math.sin(u*2), blink=1.0, arm_l=(18, 30), arm_r=(18, 30)))
    s += perso('autre', 668, 712, 1.3, back=True, pose=dict(head=-8, arm_l=(22, 150), arm_r=(22, 150)))
    s += '</g>'
    # toi, de dos, téléphone qui retombe sur "embrasser"
    drop = seg(u, 2.9, 3.4)
    s += perso('heros', 250, 1000, 2.6, back=True, pose=dict(arm_r=(lerp(22, 12, drop), lerp(150, 6, drop)), arm_l=(10, 4), head=lerp(0, 4, drop), bob=1.2*math.sin(u*2)))
    px, py = lerp(330, 420, drop), lerp(1330, 1640, drop)
    s += f'<rect x="{px-24:.0f}" y="{py-40:.0f}" width="48" height="80" rx="9" fill="#222" stroke="#000" stroke-width="3"/><ellipse cx="{px:.0f}" cy="{py-30:.0f}" rx="60" ry="40" fill="#7fb6ff" opacity="{.35*(1-drop):.2f}"/>'
    s += RAIN.svg(u)
    cx, cy, z = keys(u, [(0, (560.0, 1000.0, 1.0)), (0.6, (600.0, 960.0, 1.18)), (3.6, (660.0, 930.0, 1.32)), (4.2, (660.0, 900.0, 1.4))])
    return '<rect width="1080" height="1920" fill="#1d1840"/>' + camera(s, cx, cy, z) + RAIN.svg(u + .5)

# ---------------------------------------------------------------- 2. le choc (4.0 - 7.6)
CHOC_BG = ('<rect x="-400" width="1880" height="1920" fill="url(#night)"/><rect x="-400" y="0" width="1880" height="1100" fill="#3a2a4f"/>'
           '<rect x="-400" y="1000" width="1880" height="40" fill="#2a2038"/>' + ''.join(f'<rect x="{i*80-400}" y="900" width="10" height="200" fill="#4a3a5c"/>' for i in range(24))
           + '<path d="M-400 940 L1480 940" stroke="#4a3a5c" stroke-width="10"/><rect x="-400" y="1040" width="1880" height="900" fill="#2c2a45"/>')
def s_choc(T):
    u = T - 4.0
    neon = 0.55 + 0.45 * (math.sin(u * 20) > -0.7)
    s = F.wall_choc(u) + f'<ellipse cx="300" cy="420" rx="420" ry="300" fill="url(#glowpink)" opacity="{neon:.2f}"/>'
    s += f'<path d="M120 300 Q200 220 280 300 T440 300 M150 420 L420 420" fill="none" stroke="#ff7ac4" stroke-width="16" stroke-linecap="round" opacity="{0.4+0.6*neon:.2f}"/>'
    for k, (x, c) in enumerate(((820, '#ffd23f'), (900, '#4ad0ff'), (970, '#ff5a7a'))):
        bx = x + 10 + 8 * math.sin(u * 1.5 + k)
        s += f'<path d="M{x} 960 Q{x-20} 700 {bx:.0f} 560" fill="none" stroke="#ddd" stroke-width="2"/><ellipse cx="{bx:.0f}" cy="510" rx="48" ry="60" {st(c,3)}/>'
    shake = 3 * math.sin(u * 30) * (1 - seg(u, 0, 0.5))
    s += perso('heros', 540 + shake, 520, 5.2, expr='choc', pose=dict(blink=blink(u, .9, 2.6), head=keys(u, [(0, 0.0), (1.5, -4.0), (3.5, 3.0)]), bob=1.5*math.sin(u*2.2), lookY=keys(u, [(0, 0.0), (2.0, 3.0)])))
    s += RAIN.svg(u + 2)
    cx, cy, z = keys(u, [(0, (540.0, 900.0, 1.0)), (3.6, (540.0, 860.0, 1.12))])
    return camera(s, cx, cy, z) + RAIN.svg(u + 3)

# ---------------------------------------------------------------- 3. bulle de souvenir : la plage (7.4 - 9.4)
def beach(u):
    s = '<rect width="1080" height="1920" fill="url(#sunset)"/><circle cx="560" cy="900" r="170" fill="#fff3c4" opacity=".9"/>'
    s += f'<rect y="960" width="1080" height="260" fill="#4aa0c8"/>' 
    for k in range(5):
        x = (k * 240 + u * 60) % 1300 - 100
        s += f'<path d="M{x:.0f} {1000+k*40} q30 -14 60 0" stroke="#e9f6ff" stroke-width="5" fill="none"/>'
    s += '<rect y="1220" width="1080" height="700" fill="#f1d39a"/>'
    s += F.beach_extra(u)
    laugh = 0.5 + 0.5 * math.sin(u * 9)
    s += perso('soeur', 400, 720, 2.1, expr='sourire', look=6, pose=dict(mouth=0.35*laugh, head=4*math.sin(u*4), arm_r=(14, 8), blink=blink(u, .3)))
    s += perso('fiance', 680, 710, 2.1, expr='sourire', look=-6, pose=dict(mouth=0.3*(1-laugh), head=-3*math.sin(u*4+1), arm_l=(14, 8), blink=blink(u, 1.1)))
    return s
def s_plage(T):
    u = T - 7.4
    g = seg(u, 0, 0.7)  # la bulle grandit depuis la tête puis remplit l'écran
    r = lerp(60, 1400, g)
    clip = f'<clipPath id="bul"><circle cx="{lerp(720,540,g):.0f}" cy="{lerp(700,960,g):.0f}" r="{r:.0f}"/></clipPath>'
    base = s_choc(min(T, 7.6))
    return (base + f'<defs>{clip}</defs><g clip-path="url(#bul)">' + camera(beach(u), 540, 1000, keys(u, [(0, 1.3), (2.0, 1.12)])) + '</g>'
            + f'<circle cx="{lerp(720,540,g):.0f}" cy="{lerp(700,960,g):.0f}" r="{r:.0f}" fill="none" stroke="#fff" stroke-width="14"/>')

# ---------------------------------------------------------------- 4. boutique : robe, phrase de la sœur, le père (9.2 - 17.4)
SHOP = ('<rect x="-200" width="2300" height="1920" fill="url(#gold)"/><rect x="-200" y="1460" width="2300" height="460" fill="#d8a26a"/>'
        + ''.join(f'<rect x="{x}" y="300" width="140" height="900" rx="70" fill="#fbe7c4" stroke="{OL}" stroke-width="4"/>' for x in (80, 1100, 1700))
        + '<path d="M640 0 L340 1500 L1000 1500 Z" fill="url(#spot)"/>'
        + f'<rect x="660" y="1400" width="20" height="120" fill="#7a5a3a"/><ellipse cx="670" cy="1520" rx="80" ry="16" fill="#7a5a3a"/>'
        + '<path d="M610 620 Q670 600 730 620 L740 760 Q900 1250 860 1420 L480 1420 Q440 1250 600 760Z" fill="#ffffff" stroke="#9aa3ad" stroke-width="4"/>'
        + '<path d="M600 760 Q670 790 740 760" fill="none" stroke="#c9d1da" stroke-width="4"/>'
        + f'<ellipse cx="670" cy="590" rx="34" ry="34" fill="#e8dcc8" stroke="{OL}" stroke-width="3"/>'
        # fauteuil du père
        + f'<rect x="1360" y="1100" width="360" height="420" rx="40" {st("#b0473f",5)}/><rect x="1330" y="1260" width="420" height="160" rx="30" {st("#c45a50",5)}/>'
        + ''.join(f'<rect x="{1380+i*300}" y="1500" width="24" height="80" fill="#5a3a2a"/>' for i in range(2)))
def sparkles(u, cx, cy, n=14):
    s = ''
    for k in range(n):
        a = k * 2.4; r = 120 + 60 * math.sin(u * 2 + k)
        x, y = cx + r * math.cos(a + u * .4), cy + r * math.sin(a + u * .4)
        o = 0.5 + 0.5 * math.sin(u * 6 + k * 1.7)
        s += f'<path d="M{x:.0f} {y-10:.0f} L{x+3:.0f} {y-3:.0f} L{x+10:.0f} {y:.0f} L{x+3:.0f} {y+3:.0f} L{x:.0f} {y+10:.0f} L{x-3:.0f} {y+3:.0f} L{x-10:.0f} {y:.0f} L{x-3:.0f} {y-3:.0f}Z" fill="#fff8d0" opacity="{o:.2f}"/>'
    return s
def s_boutique(T):
    u = T - 9.2
    s = F.shop(u)
    # la sœur entre de profil, s'arrête devant la robe, se tourne, mains sur le cœur
    if u < 1.5:
        x = keys(u, [(0, -150.0), (1.4, 330.0)])
        s += perso_profil('soeur', x, 820, 2.0, expr='sourire', facing=1, pose=marche(x + 150, 2.0, amp=1 - seg(u, 1.25, 1.45)))
    else:
        talk = VOICE.mouth(T) if 11.9 < T < 13.6 else 0
        hands = seg(u, 1.5, 1.9)
        joy = 'joie' if T > 12.4 else 'sourire'
        s += perso('soeur', 330, 820, 2.0, expr=joy, look=keys(u, [(1.5, 8.0), (2.6, 0.0)]), arms='coeur' if hands > .5 else 'rig',
                   pose=dict(mouth=talk, blink=blink(u, .2, 2.7), head=keys(u, [(1.5, 4.0), (3.0, -3.0), (4.5, 2.0)]) + 1.5*math.sin(u*2), bob=1.5*math.sin(u*2.1),
                             arm_l=(20, 30), arm_r=(20, 30)))
        if 11.9 < T < 14.8: s += sparkles(u, 330, 950)
    # le père dans le fauteuil, ému
    wipe = seg(T, 15.9, 16.3) - seg(T, 16.7, 17.1)
    s += perso('pere', 1540, 820, 2.0, expr='sourire', look=-10, pose=dict(blink=blink(u, 1.4, 2.9), head=-4 + 2*math.sin(u*1.6),
               arm_r=(lerp(14, 160, wipe), lerp(4, 72, wipe)), arm_l=(14, 4), bob=1.2*math.sin(u*1.8)))
    s += f'<rect x="1320" y="1330" width="440" height="200" rx="30" {st("#c45a50",5)}/>'  # accoudoir devant les jambes
    cx, cy, z = keys(T, [(9.2, (420.0, 1000.0, 1.05)), (11.6, (400.0, 980.0, 1.15)), (12.1, (340.0, 900.0, 1.7)), (14.6, (340.0, 880.0, 1.8)),
                         (15.6, (1000.0, 1000.0, 1.15)), (16.6, (1480.0, 920.0, 1.45)), (17.5, (1520.0, 900.0, 1.6))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 5. hôpital + calendrier (17.3 - 20.9)
def s_hopital(T):
    u = T - 17.3
    s = F.hospital(u)
    # perfusion
    s += f'<path d="M140 380 L140 1400 M100 1400 L180 1400" stroke="#888" stroke-width="10"/><rect x="110" y="380" width="60" height="100" rx="10" fill="#cfe8ff" stroke="{OL}" stroke-width="3"/>'
    d = (u * 1.4) % 1
    s += f'<circle cx="140" cy="{490 + d*60:.0f}" r="5" fill="#9fd0ff" opacity="{1-d:.2f}"/><path d="M140 480 Q160 900 330 1080" fill="none" stroke="#aac" stroke-width="3"/>'
    # moniteur
    s += f'<rect x="-200" y="560" width="260" height="200" rx="16" {st("#2f3a44",5)}/><rect x="-180" y="580" width="220" height="150" fill="#0d1a14"/>'
    ph = (u % 1.0)
    pts = ' '.join(f'{-180 + i*4},{655 - (40 if abs(((i/55) - ph) % 1) < 0.03 else 0)}' for i in range(56))
    s += f'<polyline points="{pts}" fill="none" stroke="#5dff9a" stroke-width="4"/>'
    # calendrier
    s += f'<rect x="300" y="420" width="190" height="230" rx="8" {st("#f4f4f4",4)}/><rect x="300" y="420" width="190" height="50" fill="#d94f4f" stroke="{OL}" stroke-width="4"/>'
    for i in range(3):
        f = seg(T, 19.4 + i * 0.35, 19.7 + i * 0.35)
        if f < 1:
            s += (f'<g transform="translate(395 470) rotate({-f*70:.1f}) translate({f*-200:.0f} {f*260:.0f}) translate(-395 -470)" opacity="{1-f:.2f}">'
                  f'<rect x="305" y="470" width="180" height="175" fill="#fff" stroke="#ccc" stroke-width="2"/>'
                  + ''.join(f'<rect x="{318+c*32}" y="{485+r*30}" width="20" height="16" fill="#ddd"/>' for c in range(5) for r in range(5)) + '</g>')
    s += perso('pere', 470, 720, 2.0, expr='triste', look=keys(T, [(17.3, 10.0), (19.0, -6.0)]), top='#a9c7e0', top_sh='#8fb0cc', old=False, cane=False,
               pose=dict(blink=blink(u, .5, 2.4), head=-3 + 2.5*math.sin(u*1.3) + (4*math.sin(u*14) if 18.6 < T < 18.9 else 0), bob=2*math.sin(u*1.4)))
    s += S.bed(140, 1240, 800)
    cx, cy, z = keys(T, [(17.3, (540.0, 1000.0, 1.0)), (18.8, (500.0, 960.0, 1.1)), (19.2, (395.0, 560.0, 2.3)), (20.5, (395.0, 560.0, 2.4)), (20.9, (420.0, 700.0, 1.6))])
    return '<rect width="1080" height="1920" fill="#9fb0c0"/>' + camera(s, cx, cy, z) + '<rect width="1080" height="1920" fill="#3a5a8a" opacity=".1"/>'

# ---------------------------------------------------------------- 6. miroir (20.8 - 23.1) puis l'allée (23.0 - 24.7)
def s_miroir(T):
    u = T - 20.8
    s = F.bedroom_mirror(u)
    s += f'<rect x="560" y="360" width="440" height="1180" rx="20" {st("#8a5a3c",8)}/><rect x="590" y="390" width="380" height="1120" fill="#bcd3e0"/>'
    tie = 0.5 + 0.5 * math.sin(u * 5)
    pz = dict(arm_r=(25, 160 + 10 * tie), arm_l=(25, 160 - 10 * tie), blink=blink(u, .6), head=2*math.sin(u*1.5))
    suit = dict(top='#2e3140', top_sh='#23252f', legs='#2e3140')
    s += f'<svg x="590" y="390" width="380" height="1120" viewBox="590 390 380 1120">'
    s += perso('pere', 800, 800, 1.6, expr='sourire', flip=True, suit=True, old=False, pose=dict(pz), **suit)
    s += '<path d="M600 400 L700 400 L590 600Z" fill="#fff" opacity=".35"/></svg>'
    s += perso('pere', 330, 820, 2.0, back=True, pose=dict(pz), **suit)
    cx, cy, z = keys(u, [(0, (540.0, 1000.0, 1.0)), (2.3, (720.0, 900.0, 1.25))])
    return camera(s, cx, cy, z) + '<rect width="1080" height="1920" fill="#ff9a3a" opacity=".06"/>'

CHURCH = ('<rect x="-1500" width="4000" height="1920" fill="#f3ead8"/><rect x="-1500" y="1440" width="4000" height="480" fill="#c9b48f"/>'
          + '<rect x="-1500" y="1500" width="4000" height="120" fill="#b5373f"/>'
          + ''.join(f'<path d="M{x} 1440 L{x} 400 Q{x+110} 250 {x+220} 400 L{x+220} 1440" fill="#cfe6ff" stroke="{OL}" stroke-width="5" opacity=".8"/>' for x in range(-1400, 2400, 520))
          + ''.join(f'<circle cx="{x+(d%2)*30-15}" cy="{1180+d*30}" r="24" fill="#fff" stroke="#c9d1da" stroke-width="3"/>' for x in range(-1300, 2400, 520) for d in range(4)))
def s_allee(T):
    u = T - 23.0
    s = F.church(u)
    x = 200 + u * 150
    pzp = marche(x, 2.0); pzp['arm_f'] = (40, 50)
    pzs = marche(x + 70, 2.0); pzs['arm_b'] = (30, 60)
    s += perso_profil('pere', x, 820, 2.0, expr='sourire', facing=1, pose=pzp, top='#2e3140', top_sh='#23252f', legs='#2e3140', suit=True)
    s += perso_profil('soeur', x + 190, 830, 2.0, expr='sourire', facing=1, pose=pzs, top='#ffffff', top_sh='#e6ebf0', legs='#ffffff', shoes='#ffffff')
    s += F.pews_front(x - 900, x + 1200, 1800, u)
    return camera(s, x + 120, 1000, 1.05) + '<rect width="1080" height="1920" fill="#fff6d8" opacity=".12"/>'

# ---------------------------------------------------------------- 7. pluie (essai validé) 24.5 - 30.3
def s_pluie(T): return AM.scene_pluie(T - 24.5)

# ---------------------------------------------------------------- 8. si tu parles : la sœur (30.2 - 33.3), le père (33.2 - 35.3) en gris
def s_soeur_gris(T):
    u = T - 30.2
    s = F.bedroom_soeur(u)
    s += S.bed(560, 1080, 560, '#f2d6e0')
    sob = abs(math.sin(u * 5)) * seg(u, 0.6, 1.0)
    s += perso('soeur', 470, 780, 2.2, expr='pleure', dress=True, dress_long=True, top='#ffffff', top_sh='#e6ebf0', legs='#ffffff',
               pose=dict(blink=blink(u, .4, 1.9), head=-6 + 3*sob, bob=4*sob, squash=1 - 0.01*sob, arm_l=(lerp(14, 160, seg(u, 1.6, 2.2)), lerp(6, 74, seg(u, 1.6, 2.2))), arm_r=(lerp(14, 160, seg(u, 1.6, 2.2)), lerp(6, 74, seg(u, 1.6, 2.2)))))
    s += AM.tears(u, 470, 780, 2.2)
    # le voile tombe
    f = seg(u, 0.2, 1.4)
    vx, vy, rot = lerp(470, 280, f), lerp(800, 1640, f), lerp(0, -30, f)
    s += f'<g transform="translate({vx:.0f} {vy:.0f}) rotate({rot:.1f})"><path d="M-90 -40 Q0 -80 90 -40 Q60 40 0 40 Q-60 40 -90 -40Z" fill="#fff" fill-opacity=".8" stroke="#c9d1da" stroke-width="3"/></g>'
    cx, cy, z = keys(u, [(0, (540.0, 1000.0, 1.0)), (3.1, (480.0, 940.0, 1.22))])
    return f'<g filter="url(#gris)">' + camera(s, cx, cy, z) + '</g>'

def s_pere_gris(T):
    u = T - 33.2
    s = F.bedroom_pere(u)
    s += f'<rect x="620" y="260" width="400" height="1160" {st("#8a5a3c",6)}/><circle cx="650" cy="840" r="12" fill="#e0b34a"/>'
    s += f'<path d="M820 330 L820 380 M760 400 Q820 360 880 400" fill="none" stroke="{OL}" stroke-width="5"/>'
    s += f'<path d="M740 400 L900 400 L920 1000 L720 1000Z" {st("#2e3140")}/><path d="M800 400 L820 520 L840 400" fill="#f4f4f4" stroke="{OL}" stroke-width="3"/>'
    s += perso('pere', 380, 800, 2.1, expr='triste', pose=dict(blink=blink(u, 0.3, 2.0), head=keys(u, [(0, -2.0), (1.2, -9.0)]), lookY=4, bob=2*math.sin(u*1.2), arm_l=(30, 60), arm_r=(30, 60)))
    s += S.bed(20, 1230, 720, '#d8cbb8')
    cx, cy, z = keys(u, [(0, (500.0, 1000.0, 1.05)), (2.1, (420.0, 900.0, 1.3))])
    return f'<g filter="url(#gris)">' + camera(s, cx, cy, z) + '</g>'

# ---------------------------------------------------------------- 9. si tu te tais : l'autel (35.1 - 39.6)
def s_autel(T):
    u = T - 35.1
    s = '<rect x="-300" width="1680" height="1920" fill="#f3ead8"/><rect x="-300" y="1440" width="1680" height="480" fill="#c9b48f"/>'
    s += f'<path d="M340 1440 L340 300 Q540 80 740 300 L740 1440Z" {st("#fff7e6",6)}/><path d="M400 1440 L400 330 Q540 160 680 330 L680 1440Z" fill="#cfe6ff" opacity=".6"/>'
    s += '<path d="M540 0 L200 1500 L880 1500Z" fill="url(#spot)"/>'
    for x in (120, 960):
        for d in range(5): s += f'<circle cx="{x + (d%2)*30-15}" cy="{1080+d*36}" r="26" fill="#fff" stroke="#c9d1da" stroke-width="3"/>'
        s += f'<rect x="{x-12}" y="1260" width="24" height="200" fill="#c9a76a"/>'
        s += candle(x - 70, 1440, u + x, 130) + candle(x + 70, 1440, u + x + 1, 100)
    s += chandelier(540, 60, u)
    for k in range(18):  # pétales
        y = (k * 137 + u * 120) % 1900; x = (k * 263) % 1080 + 30 * math.sin(u * 1.5 + k)
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="9" ry="5" fill="#ffd1dc" transform="rotate({k*40+u*90:.0f} {x:.0f} {y:.0f})"/>'
    guilty = seg(T, 37.3, 37.7)
    s += perso('soeur', 380, 800, 2.0, expr='joie' if u < 1.0 else 'sourire', look=8, dress=True, dress_long=True, top='#ffffff', top_sh='#e6ebf0', legs='#ffffff', veil=True,
               pose=dict(blink=blink(u, .3), head=4*math.sin(u*1.4), arm_r=(24, 0), arm_l=(14, 4), bob=1.2*math.sin(u*2)))
    s += perso('fiance', 720, 790, 2.0, expr='coupable' if guilty > .5 else 'sourire', look=lerp(-10, 14, guilty),
               pose=dict(blink=blink(u, 1.1), head=lerp(2, -5, guilty), arm_l=(24, 0), arm_r=(14, 4), lookY=lerp(0, 3, guilty)))
    s += F.pews_front(-300, 1400, 1700, u)
    cx, cy, z = keys(T, [(35.1, (540.0, 1000.0, 1.0)), (36.9, (560.0, 980.0, 1.08)), (37.6, (720.0, 940.0, 1.7)), (39.6, (720.0, 930.0, 1.8))])
    return camera(s, cx, cy, z)

# ---------------------------------------------------------------- 10. la porte (39.5 - fin)
def s_porte(T):
    u = T - 39.5
    glow = 0.8 + 0.2 * math.sin(u * 2.2)
    s = AM.hallway(u, glow)
    hx = keys(u, [(0, -120.0), (2.5, 730.0)])
    if u < 2.6:
        s += perso_profil('heros', hx, 830, 2.15, expr='triste', facing=1, pose=marche(hx + 120, 2.15, amp=1 - seg(u, 2.3, 2.55)))
    elif T < 44.38:
        up = seg(T, 43.55, 43.85)                     # "tu frappes" : le poing monte
        knock = max(0.0, math.sin((T - 43.95) / 0.12 * math.pi)) if 43.95 < T < 44.07 else 0  # un seul petit coup
        a = lerp(10, 150, up) - 12 * knock
        a = lerp(a, 12, seg(T, 44.1, 44.3))
        sq = 1 - 0.9 * seg(T, 44.18, 44.38)           # début du demi-tour
        s += (f'<g transform="translate(730 0) scale({sq:.3f} 1) translate(-730 0)">'
              + perso('heros', 730, 830, 2.15, back=True, pose=dict(arm_r=(a, lerp(4, 40, up)), arm_l=(10, 4), bob=1.5 * math.sin(u * 2.4))) + '</g>')
    else:
        # outro : il se retourne vers le spectateur et lui pose la question
        sq = 0.1 + 0.9 * seg(T, 44.38, 44.6)
        talk = VOICE.mouth(T) if 44.6 < T < 45.4 else 0
        shrug = seg(T, 44.75, 45.1)
        look = keys(T, [(45.6, 0.0), (46.2, -9.0), (47.3, -9.0), (47.9, 9.0), (49.0, 9.0), (49.5, 0.0)])
        s += (f'<g transform="translate(730 0) scale({sq:.3f} 1) translate(-730 0)">'
              + perso('heros', 730, 830, 2.15, expr='neutre', look=look,
                      pose=dict(mouth=talk, blink=blink(u, .3, 2.3), brow=0.8 * shrug, head=keys(T, [(44.6, 0.0), (45.1, 6.0), (46.2, -4.0), (47.9, 4.0)]),
                                arm_l=(lerp(10, 26, shrug), lerp(4, 95, shrug)), arm_r=(lerp(10, 26, shrug), lerp(4, 95, shrug)),
                                bob=1.5 * math.sin(u * 2.4) - 3 * shrug * (1 - seg(T, 45.3, 45.8)))) + '</g>')
    s += '<rect x="-600" y="-400" width="2400" height="2400" fill="#1a1440" opacity=".18"/>'
    cx, cy, z = keys(u, [(0, (540.0, 1000.0, 1.0)), (2.6, (680.0, 1020.0, 1.08)), (4.2, (760.0, 960.0, 1.3)), (4.85, (750.0, 930.0, 1.4)),
                         (5.2, (735.0, 1060.0, 1.25)), (10.5, (735.0, 1050.0, 1.32))])
    return '<rect width="1080" height="1920" fill="#2a2744"/>' + camera(s, cx, cy, z) + choix(T)

FONT_B64 = None
def choix(T):
    """deux cases au-dessus de sa tête : Tu toques / Tu repars"""
    global FONT_B64
    if T < 45.3: return ''
    if FONT_B64 is None:
        import base64
        FONT_B64 = base64.b64encode(open(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'), 'rb').read()).decode()
    s = f'<style>@font-face{{font-family:MX;src:url(data:font/ttf;base64,{FONT_B64})}}</style>'
    for k, (txt, col, t0) in enumerate((('TU TOQUES', '#3fae5a', 45.3), ('TU REPARS', '#d9483b', 45.55))):
        g = seg(T, t0, t0 + 0.28)
        if g <= 0: continue
        pop = g + 0.12 * math.sin(g * math.pi)            # petit rebond
        x = 290 + k * 500; y = 520 + 6 * math.sin(T * 2.2 + k * 1.6)
        hl = 0.5 + 0.5 * math.sin(T * 3 + k * math.pi)    # pulsation douce
        s += (f'<g transform="translate({x:.0f} {y:.1f}) scale({pop:.3f})">'
              f'<rect x="-215" y="-78" width="430" height="156" rx="34" fill="#000" opacity=".25" transform="translate(6 10)"/>'
              f'<rect x="-215" y="-78" width="430" height="156" rx="34" fill="{col}" stroke="#fff" stroke-width="{8 + 3*hl:.1f}"/>'
              f'<text x="0" y="22" text-anchor="middle" font-family="MX" font-size="62" fill="#fff" stroke="{OL}" stroke-width="3" paint-order="stroke">{txt}</text></g>')
    return s

SCENES = [(0.0, 4.2, s_baiser), (4.0, 7.6, s_choc), (7.4, 9.45, s_plage), (9.25, 17.45, s_boutique), (17.3, 20.95, s_hopital),
          (20.8, 23.15, s_miroir), (23.0, 24.75, s_allee), (24.6, 30.35, s_pluie), (30.2, 33.35, s_soeur_gris),
          (33.2, 35.25, s_pere_gris), (35.1, 39.65, s_autel), (39.5, END, s_porte)]
XF = 0.22  # fondu court entre deux scènes qui se chevauchent

def frame(T):
    act = [(a, b, f) for a, b, f in SCENES if a <= T < b] or [SCENES[-1]]
    if len(act) == 1: return DEFS + act[0][2](T)
    (a0, b0, f0), (a1, b1, f1) = act[-2], act[-1]
    if f1 is s_plage: return DEFS + f1(T)  # la bulle fait sa propre transition
    x = seg(T, a1, min(b0, a1 + XF * 2))
    return DEFS + f0(T) + f'<g opacity="{x:.3f}">' + f1(T) + '</g>'

# ---------------------------------------------------------------- effets sonores
def pas_marche(t0, t1, dist, scale, run, gain, kind):
    """un bruit de pas chaque fois qu'un pied se pose (mêmes paramètres que marche() dans profil.py)"""
    SL = 70.0 if run else 55.0
    half = SL * scale              # un pied se pose tous les demi-cycles
    prev = dist(0.0) // half
    for k in range(1, int((t1 - t0) * 240) + 1):
        u = k / 240; n = dist(u) // half
        if n > prev: SFX.append((t0 + u, kind, gain))
        prev = n

def build_sfx():
    SFX.clear()
    for t in (2.95,): SFX.append((t, 'choc', 0.5))
    SFX.append((3.35, 'chute_tel', 0.6))
    SFX.append((7.45, 'bulle', 0.45)); SFX.append((9.25, 'bulle', 0.3))
    pas_marche(9.2, 9.2 + 1.45, lambda u: keys(u, [(0, -150.0), (1.4, 330.0)]) + 150, 2.0, False, 0.25, 'talon')
    SFX.append((11.97, 'scintille', 0.35))
    for k in range(4): SFX.append((17.6 + k * 1.0, 'bip', 0.22))
    for i in range(3): SFX.append((19.4 + i * 0.35, 'page', 0.5))
    pas_marche(23.0, 24.75, lambda u: 270 + u * 150, 2.0, False, 0.25, 'talon')
    pas_marche(23.0, 24.75, lambda u: 200 + u * 150, 2.0, False, 0.15, 'pas')
    pas_marche(24.5, 24.5 + 1.9, lambda u: 760 - keys(u, [(0, 760.0), (1.9, 470.0)]), 2.0, False, 0.4, 'pas_mouille')
    pas_marche(24.5, 24.5 + 1.95, lambda u: 1350 - keys(u, [(0, 1350.0), (1.95, 700.0)]), 2.0, True, 0.4, 'pas_mouille')
    SFX.append((26.5, 'agrippe', 0.5))
    SFX.append((30.5, 'tissu', 0.4))
    pas_marche(39.5, 39.5 + 2.55, lambda u: keys(u, [(0, -120.0), (2.5, 730.0)]) + 120, 2.15, False, 0.45, 'pas_bois')
    SFX.append((44.0, 'toc', 0.9))
    SFX.append((45.3, 'bulle', 0.3)); SFX.append((45.55, 'bulle', 0.3))
    # bruits des personnages (fichiers ElevenLabs, voir clip() dans synth), discrets sous la narration
    for t, k in ((2.85, 'v_choc'), (4.3, 'v_souffle'), (7.65, 'v_rires'), (13.45, 'v_emue'), (15.95, 'v_renifle'), (18.5, 'v_toux'),
                 (26.55, 'v_sanglots_h'), (29.9, 'v_sanglots_h2'), (30.4, 'v_pleure_f'), (42.3, 'v_hesite')):
        SFX.append((t, k, 1.0))

# niveau crête de chaque effet (la voix culmine vers 0,63) ; multiplié par le gain de l'événement
SFX_LEVEL = dict(pas=.22, talon=.16, pas_mouille=.18, pas_bois=.28, toc=.42, bip=.12, page=.2, bulle=.2, scintille=.22,
                 v_choc=.3, v_souffle=.2, v_rires=.3, v_emue=.2, v_renifle=.2, v_toux=.22, v_sanglots_h=.4, v_pleure_f=.38,
                 v_soupir=.2, v_respire=.18, v_sanglots_h2=.32, v_hesite=.14,
                 choc=.32, chute_tel=.28, agrippe=.22, tissu=.2, grince=.15)

def synth(out_wav, dur):
    import numpy as np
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
        'talon': lambda: (lp(noise(.08), .3) * env(.08, .001, .015) * 1.5 + tone(900, .08) * env(.08, .001, .01) * .3),
        'pas_mouille': lambda: (lp(noise(.18), .25) * env(.18, .003, .05) * 1.6),
        'pas_bois': lambda: (lp(noise(.15), .06) * env(.15, .002, .04) * 3.5 + tone(110, .15) * env(.15, .002, .05) * .5),
        'toc': lambda: (sum(tone(f, .35) * env(.35, .0008, d) for f, d in ((190, .09), (420, .05), (760, .03))) * .9 + lp(noise(.35), .5) * env(.35, .0005, .006) * .8),
        'bip': lambda: tone(1046, .14) * env(.14, .003, .08),
        'page': lambda: (noise(.35) * np.hanning(int(.35*sr)) * .35 - lp(noise(.35), .05) * np.hanning(int(.35*sr)) * .3),
        'bulle': lambda: tone(1, .5) * 0 + np.sin(2*np.pi*np.cumsum(np.linspace(300, 900, int(.5*sr)))/sr) * np.hanning(int(.5*sr)) * .4,
        'scintille': lambda: sum(tone(f, 1.2) * env(1.2, .002, .35) * .25 for f in (1568, 2093, 2637, 3136)) ,
        'choc': lambda: lp(noise(.9), .02) * env(.9, .01, .35) * 3 + tone(55, .9) * env(.9, .01, .4) * .8,
        'chute_tel': lambda: (lp(noise(.2), .4) * env(.2, .001, .02) * 1.6 + tone(240, .2) * env(.2, .001, .04) * .4),
        'agrippe': lambda: lp(noise(.25), .15) * np.hanning(int(.25*sr)) * 1.2,
        'tissu': lambda: lp(noise(.9), .1) * np.hanning(int(.9*sr)) * 1.0,
        'grince': lambda: np.sin(2*np.pi*np.cumsum(260 + 60*np.sin(np.linspace(0, 14, int(.8*sr))))/sr) * np.hanning(int(.8*sr)) * .25,
    }
    # bruits des personnages : fichiers ElevenLabs envoyés par RAFF (projects/mariage_original/bruits), découpés ici
    def clip(name, a, b, fade=.08):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', os.path.join(P, 'bruits', name),
                              '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.int16).astype(float) / 32768
        k = min(len(x), int(fade * sr)); x[-k:] *= np.linspace(1, 0, k); x[:200] *= np.linspace(0, 1, 200)
        return x
    lib.update({'v_choc': lambda: clip('gasp.mp3', 0, .7), 'v_souffle': lambda: clip('exhale.mp3', .6, 1.45),
                'v_rires': lambda: clip('young_couple_laugh.mp3', .6, 2.85, .3), 'v_emue': lambda: clip('women_happy_sigh.mp3', 0, 1.45),
                'v_renifle': lambda: clip('old_man_sniffle.mp3', .65, 2.0), 'v_toux': lambda: clip('eldery_weak_cough.mp3', 0, 1.65),
                'v_sanglots_h': lambda: clip('man_crying.mp3', .55, 2.4, .2), 'v_sanglots_h2': lambda: clip('man_crying.mp3', 4.3, 5.5, .2),
                'v_pleure_f': lambda: clip('woman_cry.mp3', 0, 3.25, .3), 'v_hesite': lambda: clip('gasp_2.mp3', 0, .65)})
    for t, kind, g in SFX:
        x = lib[kind](); x = x / (np.max(np.abs(x)) + 1e-9)
        add(t, x, g * SFX_LEVEL.get(kind, 0.3))
    # ambiances : pluie (0-7.6 et 24.6-30.35), boutique calme, hôpital
    # pluie : simple bruit blanc très léger (préférence RAFF 2026-12-04, les gouttes ne lui plaisaient pas)
    tt = np.arange(n) / sr
    rain = lp(noise(dur), .35) - lp(noise(dur), .02); rain = rain / np.sqrt(np.mean(rain ** 2)) * 0.0035
    def win(a, b, f=.4): return np.clip(np.minimum((tt - a) / f, (b - tt) / f), 0, 1)
    mix += rain * (win(to_new(0), to_new(7.6)) + 1.2 * win(to_new(24.6), to_new(30.35)))
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    w = wave.open(out_wav, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes()); w.close()


# ---------------------------------------------------------------- recalage sur une autre prise de voix
# Les scènes sont écrites sur les temps de words.json (1re prise). Pour une nouvelle prise, on aligne ses mots
# (tools/aligner.py) et on déforme le temps : chaque début de phrase de l'ancienne prise tombe sur celui de la nouvelle.
VOICE_FILE, WORDS_FILE = 'voice_v2.mp3', 'words_v2.json'
def _anchors():
    a = json.load(open(os.path.join(P, 'words.json'))); b = json.load(open(os.path.join(P, WORDS_FILE)))
    assert [w[2] for w in a] == [w[2] for w in b]
    xs, ys = [0.0], [0.0]
    for k in range(1, len(a)):
        if a[k][0] - a[k-1][1] > 0.1 and a[k][0] > xs[-1] + 0.3 and b[k][0] > ys[-1] + 0.3:
            xs.append(a[k][0]); ys.append(b[k][0])
    xs.append(a[-1][1]); ys.append(b[-1][1])
    return xs, ys
WX, WY = _anchors()
def to_new(t): return float(np.interp(t, WX, WY)) if t <= WX[-1] else WY[-1] + (t - WX[-1])
def to_old(t): return float(np.interp(t, WY, WX)) if t <= WY[-1] else WX[-1] + (t - WY[-1])
END_OLD = END
END = to_new(END_OLD)
_VNEW = Voice(os.path.join(P, VOICE_FILE))
class _VoiceRecalee:
    def mouth(self, t): return _VNEW.mouth(to_new(t))
VOICE = AM.VOICE = _VoiceRecalee()
_frame_ref = frame
def frame(T): return _frame_ref(to_old(T))
_build_sfx_ref = build_sfx
def build_sfx():
    _build_sfx_ref()
    SFX[:] = [(to_new(t), k, g) for t, k, g in SFX]

def main():
    out, work = sys.argv[1], sys.argv[2]
    if os.environ.get('AUDIO_SEUL'):
        return mux(out, work, 0.0, END)
    t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    t1 = float(sys.argv[4]) if len(sys.argv) > 4 else END
    from render import caption_chunks, render_caption, vignette
    from PIL import Image
    import numpy as np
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
    # voix intacte (gain linéaire seulement) + effets ; pas de musique
    filt = (f'[1:a]aresample=44100,pan=mono|c0=c0,apad[v];[2:a]volume=1.0[s];[v][s]amix=inputs=2:duration=first:normalize=0,'
            f'atrim={t0}:{t1},asetpts=PTS-STARTPTS[mx]')
    tmp = work + '/mix.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', voice, '-i', sfx, '-filter_complex', filt, '-map', '[mx]', tmp], check=True)
    meas = subprocess.run(['ffmpeg', '-i', tmp, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', meas)[-1]); peak_gain = -14 - I
    vol = subprocess.run(['ffmpeg', '-i', tmp, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    mx = float(re.findall(r'max_volume: (-?[\d.]+) dB', vol)[-1])
    g = min(peak_gain, -1.0 - mx)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', tmp, '-map', '0:v', '-map', '1:a', '-af', f'volume={g:.2f}dB',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ac', '2', '-shortest', out], check=True)
    print('->', out, f'gain {g:.2f} dB (LUFS avant {I})')

if __name__ == '__main__':
    main()
