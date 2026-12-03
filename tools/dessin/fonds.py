"""Décors détaillés du « mariage » (remplacent les fonds simples)."""
import math, random
from perso import OL
from decor import *
import scenes as S

def _bricks(x, y, w, h, c='#5a3d55', line='#4a3048'):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
    for j in range(0, int(h), 34):
        s += f'<path d="M{x} {y+j} L{x+w} {y+j}" stroke="{line}" stroke-width="3"/>'
        off = 0 if (j // 34) % 2 else 40
        for i in range(int(x) + off, int(x + w), 80):
            s += f'<path d="M{i} {y+j} L{i} {y+j+34}" stroke="{line}" stroke-width="3"/>'
    return s

def parking(t=0.0, lamp_x=770, cars=((640, 1010, '#3a4466', 1.15),)):
    r = random.Random(5)
    s = '<rect x="-600" y="-400" width="2300" height="1500" fill="url(#night)"/>'
    for k in range(40):
        x, y = r.uniform(-500, 1600), r.uniform(-300, 380)
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(1.5,3):.1f}" fill="#fff" opacity="{0.4+0.4*math.sin(t*2+k):.2f}"/>'
    s += '<circle cx="880" cy="240" r="60" fill="#f4f1dc"/><circle cx="880" cy="240" r="160" fill="url(#glow)" opacity=".3"/>'
    for k in range(9):  # silhouettes d'immeubles au loin
        bx = -500 + k * 240; bh = r.uniform(160, 320)
        s += f'<rect x="{bx}" y="{490-bh:.0f}" width="200" height="{bh+40:.0f}" fill="#2a2450"/>'
        for wy in range(int(500 - bh + 20), 470, 40):
            for wx in range(bx + 20, bx + 180, 40):
                if r.random() < .3: s += f'<rect x="{wx}" y="{wy}" width="14" height="18" fill="#ffd77a" opacity=".6"/>'
    y0 = 560
    s += _bricks(-500, y0, 2100, 520)
    s += f'<path d="M-520 {y0} L1620 {y0} L1600 {y0-70} L-500 {y0-70}Z" {st("#3c2a40")}/>'
    for i in range(6):
        x = -400 + i * 300
        if i == 3:  # porte du restaurant avec auvent rayé
            s += f'<rect x="{x}" y="{y0+60}" width="200" height="460" {st("#ffcf7a",5)}/><rect x="{x+20}" y="{y0+80}" width="160" height="440" fill="#ffe7b0"/>'
            s += f'<ellipse cx="{x+100}" cy="{y0+300}" rx="260" ry="260" fill="url(#glow)" opacity=".5"/>'
            for k in range(6):
                s += f'<path d="M{x-40+k*47} {y0+20} L{x-40+(k+1)*47} {y0+20} L{x-40+(k+1)*47} {y0+70} Q{x-16+k*47} {y0+90} {x-40+k*47} {y0+70}Z" fill="{"#c0392b" if k%2 else "#f4eee4"}" stroke="{OL}" stroke-width="3"/>'
            s += plant(x - 70, y0 + 470, 0.8, t=t) + plant(x + 270, y0 + 470, 0.8, t=t + 1)
            continue
        s += f'<rect x="{x}" y="{y0+90}" width="190" height="230" rx="8" {st("#ffd27a")}/>'
        s += f'<path d="M{x+95} {y0+90} L{x+95} {y0+320} M{x} {y0+205} L{x+190} {y0+205}" stroke="{OL}" stroke-width="4"/>'
        for p in range(2):  # silhouettes de clients
            px = x + 50 + p * 90 + 6 * math.sin(t * 0.8 + i + p)
            s += f'<circle cx="{px:.0f}" cy="{y0+250}" r="22" fill="#b8843f" opacity=".55"/><rect x="{px-26:.0f}" y="{y0+272}" width="52" height="48" rx="18" fill="#b8843f" opacity=".55"/>'
        s += f'<path d="M{x-10} {y0+90} Q{x+40} {y0+150} {x+20} {y0+320} L{x-10} {y0+320}Z M{x+200} {y0+90} Q{x+150} {y0+150} {x+170} {y0+320} L{x+200} {y0+320}Z" fill="#a8463a" opacity=".8"/>'
        s += f'<ellipse cx="{x+95}" cy="{y0+205}" rx="200" ry="200" fill="url(#glow)" opacity=".3"/>'
    s += f'<path d="M-500 {y0-40} Q-230 {y0+30} 40 {y0-40} Q310 {y0+30} 580 {y0-40} Q850 {y0+30} 1120 {y0-40} Q1390 {y0+30} 1600 {y0-40}" fill="none" stroke="#222" stroke-width="3"/>'
    for i in range(44):
        tt = i / 43; x = -500 + tt * 2100; ph = (tt * 2100 / 540) % 1
        yy = y0 - 40 + 70 * 4 * ph * (1 - ph) * 0.9
        on = 0.7 + 0.3 * math.sin(t * 3 + i * 1.7)
        s += f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="9" fill="#ffe9a8" opacity="{on:.2f}"/><circle cx="{x:.0f}" cy="{yy:.0f}" r="24" fill="url(#glow)" opacity="{0.6*on:.2f}"/>'
    s += f'<rect x="-500" y="1060" width="2100" height="30" {st("#77748f",3)}/>'  # trottoir
    s += '<rect x="-500" y="1090" width="2100" height="900" fill="#2c2a45"/>'
    for i in range(8):
        s += f'<path d="M{-300+i*260} 1150 L{-360+i*280} 1990" stroke="#d9d6c8" stroke-opacity=".45" stroke-width="10"/>'
    for i in range(10):  # flaques avec reflets
        x = r.uniform(-300, 1400); y = r.uniform(1180, 1880); w = r.uniform(60, 140)
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w:.0f}" ry="{w*0.13:.0f}" fill="#4d4b78"/><ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w*0.5:.0f}" ry="{w*0.05:.0f}" fill="#ffd27a" opacity="{0.25+0.15*math.sin(t*4+i):.2f}"/>'
        rp = (t * 1.6 + i * 0.37) % 1
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w*0.5*rp:.0f}" ry="{w*0.06*rp:.0f}" fill="none" stroke="#c9d4ff" stroke-opacity="{0.6*(1-rp):.2f}" stroke-width="2"/>'
    s += S.lamp(lamp_x, 1180, 560)
    for cx, cy, col, sc in cars: s += S.car(cx, cy, col, sc)
    return s

def wall_choc(t):
    s = _bricks(-400, -200, 1880, 1300, '#3a2a4f', '#30223f')
    s += window_night(820, 120, 300, 360, t, '#5a4a6f')
    s += '<rect x="-400" y="1000" width="1880" height="40" fill="#2a2038"/>' + ''.join(f'<rect x="{i*80-400}" y="900" width="10" height="200" fill="#4a3a5c"/>' for i in range(24))
    s += '<path d="M-400 940 L1480 940" stroke="#4a3a5c" stroke-width="10"/><rect x="-400" y="1040" width="1880" height="900" fill="#2c2a45"/>'
    s += f'<rect x="-120" y="760" width="170" height="240" rx="10" {st("#4f6a5a",4)}/><rect x="-130" y="740" width="190" height="30" rx="8" {st("#3f5a4a",4)}/>'
    return s

def shop(t):
    s = wall(-300, -200, 2500, 1680, '#f6dcb0', '#e6be86', stripes='#fff3dc')
    s += planks(-300, 1460, 2500, 500, '#d8a26a', '#bf8a55')
    s += rug(700, 1560, 520, 70, '#c97a8a', '#f7d9e0')
    for x in (80, 1100, 1700): s += f'<rect x="{x}" y="300" width="140" height="900" rx="70" fill="#fbe7c4" stroke="{OL}" stroke-width="4"/><rect x="{x+20}" y="330" width="40" height="840" rx="20" fill="#fff" opacity=".5"/>'
    s += picture(-220, 420, 220, 170, inner='abstract') + picture(1250, 380, 200, 260)
    s += clothes_rack(-260, 820) + clothes_rack(1830, 820, ('#fde8ef', '#ffffff', '#eaf2ff'))
    s += chandelier(640, 120, t)
    s += plant(1060, 1440, 1.0, t=t) + plant(-120, 1440, 0.9, '#5a8ab0', t)
    s += '<path d="M640 0 L340 1500 L1000 1500 Z" fill="url(#spot)"/>'
    s += f'<rect x="660" y="1400" width="20" height="120" fill="#7a5a3a"/><ellipse cx="670" cy="1520" rx="80" ry="16" fill="#7a5a3a"/>'
    s += '<path d="M610 620 Q670 600 730 620 L740 760 Q900 1250 860 1420 L480 1420 Q440 1250 600 760Z" fill="#ffffff" stroke="#9aa3ad" stroke-width="4"/>'
    s += '<path d="M600 760 Q670 790 740 760" fill="none" stroke="#c9d1da" stroke-width="4"/><path d="M640 820 Q600 1100 560 1380 M700 820 Q740 1100 780 1380" stroke="#eef1f5" stroke-width="5" fill="none"/>'
    s += f'<ellipse cx="670" cy="590" rx="34" ry="34" fill="#e8dcc8" stroke="{OL}" stroke-width="3"/>'
    s += f'<rect x="1360" y="1100" width="360" height="420" rx="40" {st("#b0473f",5)}/><rect x="1330" y="1260" width="420" height="160" rx="30" {st("#c45a50",5)}/>'
    s += ''.join(f'<rect x="{1380+i*300}" y="1500" width="24" height="80" fill="#5a3a2a"/>' for i in range(2))
    return s

def hospital(t):
    s = wall(-300, -200, 1680, 1620, '#c4d2de', '#a9bccb')
    s += tiles(-300, 1400, 1680, 560, '#dfe5ea', '#c8d0d7')
    s += f'<rect x="560" y="300" width="400" height="520" fill="#8fb3d9"/>'
    for k in range(9): s += f'<rect x="560" y="{310+k*40}" width="400" height="18" fill="#e9eef3" opacity=".85"/>'  # store
    s += f'<rect x="560" y="300" width="400" height="520" fill="none" stroke="{OL}" stroke-width="8"/>'
    s += f'<path d="M-300 160 L1380 160" stroke="#9aa6b2" stroke-width="10"/>'
    sw = 8 * math.sin(t * 0.7)
    s += f'<path d="M980 170 L1300 170 L{1290+sw:.0f} 1380 L{1000+sw:.0f} 1380Z" fill="#9fc6c0" stroke="{OL}" stroke-width="4"/>'
    for k in range(5): s += f'<path d="M{1030+k*60} 180 Q{1040+k*60+sw:.0f} 800 {1030+k*60+sw:.0f} 1370" stroke="#86aea8" stroke-width="6" fill="none"/>'
    s += f'<rect x="860" y="1100" width="180" height="300" {st("#e9eef3",4)}/><rect x="880" y="1130" width="140" height="110" fill="none" stroke="#b9c3cc" stroke-width="4"/>'
    s += f'<path d="M920 1100 L930 1020 L980 1020 L990 1100Z" {st("#bfe3f5",3)}/>' + ''.join(f'<circle cx="{935+k*18}" cy="{1000-(k%2)*16}" r="13" fill="{c}" stroke="{OL}" stroke-width="2.5"/>' for k, c in enumerate(('#f39ab0', '#ffd23f', '#f39ab0', '#ffffff')))
    s += picture(-160, 380, 200, 150, inner='landscape')
    return s

def bedroom_mirror(t):
    s = wall(-300, -200, 1680, 1660, '#e8c294', '#d2a676', stripes='#f7dcb8')
    s += planks(-300, 1460, 1680, 500, '#a7744c', '#8e603c')
    s += rug(420, 1600, 420, 80, '#5a7fa8', '#e7b85c')
    s += window_night(-230, 360, 320, 420, t) + curtains(-230, 360, 320, 420, '#7a9a6a', t)
    s += lamp_table(220, 1180, t)
    s += picture(140, 400, 160, 200, inner='abstract') + picture(1040, 520, 160, 130)
    s += plant(1100, 1450, 0.9, t=t)
    return s

def church(t):
    s = wall(-1500, -200, 4000, 1660, '#f3ead8', '#e2d4b8')
    s += planks(-1500, 1440, 4000, 520, '#c9b48f', '#b39d78')
    s += '<rect x="-1500" y="1500" width="4000" height="120" fill="#b5373f"/><rect x="-1500" y="1506" width="4000" height="10" fill="#e0b34a"/>'
    for x in range(-1400, 2400, 520):
        s += f'<path d="M{x} 1440 L{x} 400 Q{x+110} 250 {x+220} 400 L{x+220} 1440" fill="#cfe6ff" stroke="{OL}" stroke-width="5" opacity=".85"/>'
        s += f'<path d="M{x+110} 280 L{x+110} 1440 M{x} 800 L{x+220} 800" stroke="#9fb8d0" stroke-width="5"/>'
        s += f'<path d="M{x+40} 1440 L{x+90} 420" stroke="#fff" stroke-opacity=".4" stroke-width="14"/>'
        s += candle(x + 300, 1440, t, 120) + candle(x + 340, 1440, t + 1, 90)
        for d in range(4): s += f'<circle cx="{x+(d%2)*30-15}" cy="{1180+d*30}" r="24" fill="#fff" stroke="#c9d1da" stroke-width="3"/>'
    for x in range(-1200, 2400, 700): s += chandelier(x, 90, t + x)
    return s

def pews_front(x0, x1, y, t, heads=True):
    """bancs au premier plan avec invités vus de dos"""
    r = random.Random(11); s = ''
    for x in range(int(x0), int(x1), 140):
        if heads and r.random() < .75:
            c = r.choice(['#7a4a2a', '#1f1a1a', '#d9a441', '#8a5230', '#e8e8e8'])
            body = r.choice(['#4a5d8a', '#8a4a5d', '#5d8a6a', '#6a6a6a', '#b07a3a'])
            bob = 3 * math.sin(t * 1.3 + x)
            s += f'<rect x="{x+20}" y="{y-110+bob:.0f}" width="100" height="140" rx="40" fill="{body}" stroke="{OL}" stroke-width="4"/>'
            s += f'<circle cx="{x+70}" cy="{y-150+bob:.0f}" r="48" fill="{c}" stroke="{OL}" stroke-width="4"/>'
    s += f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="120" {st("#8a5a3c",5)}/><rect x="{x0}" y="{y-20}" width="{x1-x0}" height="26" rx="10" {st("#a26c48",4)}/>'
    return s

def bedroom_soeur(t):
    s = wall(-300, -200, 1680, 1580, '#d8c6d8', '#c2adc2', stripes='#efe2ef')
    s += planks(-300, 1380, 1680, 600, '#9a7f8f', '#86707e')
    s += rug(500, 1600, 420, 80, '#e8b9c9', '#ffffff')
    s += window_night(80, 300, 380, 520, t) + curtains(80, 300, 380, 520, '#e8a0b8', t)
    s += wardrobe(-280, 500, 300, 880, '#b48a9a')
    s += picture(560, 380, 180, 140, inner='abstract') + picture(780, 420, 130, 170)
    s += lamp_table(1000, 1060, t)
    s += plant(-60, 1420, 0.8, '#c97a8a', t)
    return s

def bedroom_pere(t):
    s = wall(-300, -200, 1680, 1600, '#c9b597', '#b39e80', stripes='#dccaa8')
    s += planks(-300, 1400, 1680, 600, '#7d6450', '#6a5342')
    s += rug(380, 1620, 380, 70, '#8a4a3a', '#e7b85c')
    s += window_night(-220, 330, 300, 420, t) + curtains(-220, 330, 300, 420, '#6a7a8a', t)
    s += picture(140, 360, 170, 140, inner='landscape') + picture(340, 330, 120, 160, inner='abstract')
    s += lamp_table(1150, 1130, t, on=True)
    return s

def hallway_extra(t):
    s = rug(730, 1700, 520, 110, '#7a3a3a', '#d9a441')
    s += lamp_table(160, 1180, t)
    s += picture(-140, 470, 160, 120) + picture(390, 380, 110, 140, inner='abstract')
    s += plant(1020, 1420, 0.9, t=t)
    s += f'<path d="M730 -400 L730 200" stroke="#2a2840" stroke-width="6"/><ellipse cx="730" cy="210" rx="70" ry="26" {st("#e9d9b0",3)}/>'
    return s

def beach_extra(t):
    sw = 4 * math.sin(t * 1.2)
    s = f'<g transform="rotate({sw:.1f} 930 1300)"><path d="M930 1300 Q900 900 960 700" fill="none" stroke="{OL}" stroke-width="40"/><path d="M930 1300 Q900 900 960 700" fill="none" stroke="#8a5a3c" stroke-width="32"/>'
    for a in (-70, -30, 10, 50, 90, 130):
        x2 = 960 + 230 * math.cos(math.radians(a - 90 + 180)); y2 = 700 + 150 * math.sin(math.radians(a))
        s += f'<path d="M960 700 Q{(960+x2)/2:.0f} {min(700, y2)-80:.0f} {x2:.0f} {y2:.0f} Q{(960+x2)/2:.0f} {min(700, y2)-20:.0f} 960 700Z" fill="#4f8a42" stroke="{OL}" stroke-width="3"/>'
    s += '</g>'
    gx = (t * 120) % 1400 - 200; gy = 420 + 20 * math.sin(t * 2)
    w = 14 * math.sin(t * 9)
    s += f'<path d="M{gx-30:.0f} {gy+w:.0f} Q{gx-15:.0f} {gy-10:.0f} {gx:.0f} {gy:.0f} Q{gx+15:.0f} {gy-10:.0f} {gx+30:.0f} {gy+w:.0f}" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
    for k in range(6): s += f'<ellipse cx="{120+k*170}" cy="{1500+(k%3)*80}" rx="20" ry="8" fill="#e0bf82"/>'
    return s
