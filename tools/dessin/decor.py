"""Éléments de décor détaillés (style vectoriel plat des vidéos modèles)."""
import math, random
from perso import OL

def st(f, sw=4): return f'fill="{f}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round"'

def wall(x, y, w, h, c1, c2, stripes=None):
    """mur avec dégradé vertical (ombre en haut) et éventuelles rayures de papier peint"""
    gid = f'w{abs(hash((x, y, c1, c2))) % 99999}'
    s = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c2}"/>'
         f'<stop offset=".35" stop-color="{c1}"/><stop offset="1" stop-color="{c1}"/></linearGradient></defs>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{gid})"/>')
    if stripes:
        for i in range(int(w // 60) + 1):
            s += f'<rect x="{x + i*60}" y="{y}" width="22" height="{h}" fill="{stripes}" opacity=".18"/>'
    return s

def baseboard(x, y, w, c='#f4eee4'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="34" {st(c, 3)}/><path d="M{x} {y+8} L{x+w} {y+8}" stroke="#d8cfc0" stroke-width="3"/>'

def planks(x, y, w, h, c='#b98a5c', line='#9c7048'):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
    for i in range(0, int(h), 46):
        s += f'<path d="M{x} {y+i} L{x+w} {y+i}" stroke="{line}" stroke-width="3"/>'
        off = (i * 37) % 300
        for j in range(int(x) - off, int(x + w), 300):
            s += f'<path d="M{j} {y+i} L{j} {y+i+46}" stroke="{line}" stroke-width="3"/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="60" fill="#000" opacity=".08"/>'
    return s

def tiles(x, y, w, h, c='#e7ecef', line='#cfd6db'):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
    for i in range(0, int(w) + 1, 90): s += f'<path d="M{x+i} {y} L{x+i} {y+h}" stroke="{line}" stroke-width="3"/>'
    for j in range(0, int(h) + 1, 90): s += f'<path d="M{x} {y+j} L{x+w} {y+j}" stroke="{line}" stroke-width="3"/>'
    return s

def rug(cx, cy, rx, ry, c='#b5493c', c2='#e7b85c'):
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" {st(c, 4)}/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*0.8:.0f}" ry="{ry*0.75:.0f}" fill="none" stroke="{c2}" stroke-width="8" stroke-dasharray="18 12"/>')

def plant(x, y, s=1.0, pot='#d77a4a', t=0.0):
    sw = 2 * math.sin(t * 1.3)
    leaves = ''
    for k, (a, l) in enumerate(((-40, 120), (-15, 160), (10, 150), (35, 125), (-60, 90), (60, 95))):
        a2 = a + sw * (1 if k % 2 else -1)
        x2 = l * math.sin(math.radians(a2)); y2 = -l * math.cos(math.radians(a2))
        leaves += (f'<path d="M0 0 Q{x2*0.3-14:.0f} {y2*0.6:.0f} {x2:.0f} {y2:.0f} Q{x2*0.6+14:.0f} {y2*0.4:.0f} 0 0Z" '
                   f'fill="{"#5f9e4f" if k % 2 else "#4f8a42"}" stroke="{OL}" stroke-width="3"/>')
    return (f'<g transform="translate({x} {y}) scale({s})">{leaves}'
            f'<path d="M-44 -10 L44 -10 L34 80 L-34 80Z" {st(pot, 4)}/><rect x="-50" y="-22" width="100" height="22" rx="6" {st(pot, 4)}/></g>')

def picture(x, y, w, h, frame='#b8873f', inner='landscape'):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" {st(frame, 4)}/>'
    ix, iy, iw, ih = x + 12, y + 12, w - 24, h - 24
    if inner == 'landscape':
        s += (f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="#9fd3f0"/>'
              f'<path d="M{ix} {iy+ih} L{ix} {iy+ih*0.6} Q{ix+iw*0.3} {iy+ih*0.35} {ix+iw*0.55} {iy+ih*0.6} Q{ix+iw*0.8} {iy+ih*0.45} {ix+iw} {iy+ih*0.6} L{ix+iw} {iy+ih}Z" fill="#6aa25a"/>'
              f'<circle cx="{ix+iw*0.78}" cy="{iy+ih*0.28}" r="{min(iw, ih)*0.1:.0f}" fill="#ffe27a"/>')
    elif inner == 'abstract':
        s += (f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="#f2e3c6"/><circle cx="{ix+iw*0.35}" cy="{iy+ih*0.45}" r="{min(iw,ih)*0.25:.0f}" fill="#e08a5a"/>'
              f'<rect x="{ix+iw*0.5}" y="{iy+ih*0.3}" width="{iw*0.35:.0f}" height="{ih*0.5:.0f}" fill="#5a8ab0"/>')
    else:
        s += f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="{inner}"/>'
    return s + f'<path d="M{x+w/2} {y} L{x+w/2} {y-20}" stroke="{OL}" stroke-width="2"/>'

def window_night(x, y, w, h, t=0.0, frame='#e9e4da'):
    r = random.Random(x * 7 + y)
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#1f2350"/>'
    s += f'<circle cx="{x+w*0.75}" cy="{y+h*0.2}" r="{w*0.07:.0f}" fill="#f4f1dc"/>'
    bx = x
    while bx < x + w:
        bw = r.uniform(40, 90); bh = r.uniform(h * 0.2, h * 0.55)
        s += f'<rect x="{bx:.0f}" y="{y+h-bh:.0f}" width="{bw:.0f}" height="{bh:.0f}" fill="#2c2f63"/>'
        for wy in range(int(y + h - bh + 12), int(y + h - 8), 22):
            for wx in range(int(bx + 8), int(bx + bw - 8), 18):
                if r.random() < 0.35:
                    on = 0.55 + 0.45 * math.sin(t * r.uniform(0.3, 1.2) + r.uniform(0, 6))
                    s += f'<rect x="{wx}" y="{wy}" width="8" height="10" fill="#ffd77a" opacity="{on:.2f}"/>'
        bx += bw + 6
    s += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{OL}" stroke-width="14"/>'
          f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{frame}" stroke-width="9"/>'
          f'<path d="M{x+w/2} {y} L{x+w/2} {y+h} M{x} {y+h/2} L{x+w} {y+h/2}" stroke="{frame}" stroke-width="9"/>'
          f'<rect x="{x-20}" y="{y+h}" width="{w+40}" height="20" {st(frame, 3)}/>')
    return s

def curtains(x, y, w, h, c='#c0603f', t=0.0):
    sw = 6 * math.sin(t * 0.9)
    s = ''
    for side in (0, 1):
        x0 = x - 40 if side == 0 else x + w - 60
        s += (f'<path d="M{x0} {y-30} L{x0+100} {y-30} Q{x0+80+sw} {y+h*0.5} {x0+110} {y+h+20} L{x0-10} {y+h+20} Q{x0+20+sw} {y+h*0.5} {x0} {y-30}Z" {st(c, 4)}/>'
              f'<path d="M{x0+35} {y-20} Q{x0+30+sw} {y+h*0.5} {x0+40} {y+h+10}" fill="none" stroke="#000" stroke-opacity=".15" stroke-width="8"/>')
    return s + f'<rect x="{x-70}" y="{y-44}" width="{w+140}" height="14" rx="7" fill="#6b4630"/>'

def lamp_table(x, y, t=0.0, on=True):
    s = f'<rect x="{x-70}" y="{y}" width="140" height="18" {st("#8a5a3c", 4)}/><rect x="{x-60}" y="{y+18}" width="14" height="120" fill="#6b4630"/><rect x="{x+46}" y="{y+18}" width="14" height="120" fill="#6b4630"/>'
    s += f'<rect x="{x-8}" y="{y-70}" width="16" height="70" fill="#6b4630"/><path d="M{x-50} {y-70} L{x+50} {y-70} L{x+34} {y-140} L{x-34} {y-140}Z" {st("#f4dfa8", 4)}/>'
    if on: s += f'<ellipse cx="{x}" cy="{y-80}" rx="220" ry="200" fill="url(#glow)" opacity="{0.45+0.05*math.sin(t*3):.2f}"/>'
    return s

def wardrobe(x, y, w, h, c='#8a5a3c'):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {st(c, 5)}/><path d="M{x+w/2} {y} L{x+w/2} {y+h}" stroke="{OL}" stroke-width="4"/>'
            f'<circle cx="{x+w/2-16}" cy="{y+h/2}" r="8" fill="#e0b34a"/><circle cx="{x+w/2+16}" cy="{y+h/2}" r="8" fill="#e0b34a"/>'
            f'<rect x="{x+20}" y="{y+20}" width="{w/2-40}" height="{h-40}" rx="8" fill="none" stroke="#6b4630" stroke-width="4"/>'
            f'<rect x="{x+w/2+20}" y="{y+20}" width="{w/2-40}" height="{h-40}" rx="8" fill="none" stroke="#6b4630" stroke-width="4"/>')

def shelf_books(x, y, w):
    r = random.Random(x + y)
    s = f'<rect x="{x}" y="{y}" width="{w}" height="16" {st("#8a5a3c", 3)}/>'
    bx = x + 10
    while bx < x + w - 30:
        bw = r.uniform(14, 26); bh = r.uniform(50, 80)
        c = r.choice(['#c0503f', '#3f6fa0', '#e0b34a', '#5f9e4f', '#7b4bb7', '#d77a4a'])
        s += f'<rect x="{bx:.0f}" y="{y-bh:.0f}" width="{bw:.0f}" height="{bh:.0f}" fill="{c}" stroke="{OL}" stroke-width="2.5"/>'
        bx += bw + 2
    return s

def candle(x, y, t, h=90):
    f = 1 + 0.12 * math.sin(t * 17 + x) + 0.08 * math.sin(t * 29 + y)
    return (f'<rect x="{x-10}" y="{y-h}" width="20" height="{h}" fill="#fff8e8" stroke="{OL}" stroke-width="2.5"/>'
            f'<ellipse cx="{x}" cy="{y-h-14}" rx="{7*f:.1f}" ry="{14*f:.1f}" fill="#ffcf5a"/><ellipse cx="{x}" cy="{y-h-10}" rx="3" ry="6" fill="#fff6c4"/>'
            f'<ellipse cx="{x}" cy="{y-h-14}" rx="60" ry="60" fill="url(#glow)" opacity="{0.35*f:.2f}"/>')

def chandelier(x, y, t):
    sw = 1.5 * math.sin(t * 1.1)
    s = f'<g transform="rotate({sw:.2f} {x} {y-200})"><path d="M{x} {y-200} L{x} {y}" stroke="#c9a24a" stroke-width="5"/>'
    s += f'<path d="M{x-110} {y+10} Q{x} {y+80} {x+110} {y+10}" fill="none" stroke="#c9a24a" stroke-width="8"/>'
    for dx in (-110, -55, 0, 55, 110):
        yy = y + 10 + (60 - abs(dx) * 0.5)
        s += f'<circle cx="{x+dx}" cy="{yy:.0f}" r="10" fill="#fff3c4"/><ellipse cx="{x+dx}" cy="{yy:.0f}" rx="50" ry="50" fill="url(#glow)" opacity=".4"/>'
    for k in range(7):
        s += f'<path d="M{x-80+k*27} {y+40} l0 30" stroke="#dff3ff" stroke-width="4"/>'
    return s + '</g>'

def clothes_rack(x, y, colors=('#ffffff', '#f7e1ea', '#fff4dc')):
    s = f'<path d="M{x} {y} L{x+300} {y} M{x+10} {y} L{x+10} {y+500} M{x+290} {y} L{x+290} {y+500}" stroke="#7a6a5a" stroke-width="8"/>'
    for k, c in enumerate(colors):
        cx = x + 60 + k * 90
        s += (f'<path d="M{cx} {y} L{cx} {y+20} M{cx-25} {y+40} Q{cx} {y+14} {cx+25} {y+40}" fill="none" stroke="{OL}" stroke-width="3"/>'
              f'<path d="M{cx-26} {y+40} L{cx+26} {y+40} L{cx+30} {y+110} Q{cx+70} {y+330} {cx+60} {y+400} L{cx-60} {y+400} Q{cx-70} {y+330} {cx-30} {y+110}Z" fill="{c}" stroke="#9aa3ad" stroke-width="3"/>')
    return s

def shadow(cx, cy, rx, op=.25):
    return f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{rx*0.18:.0f}" fill="#000" opacity="{op}"/>'

def light_overlay(cx, cy, r, color='#ffd27a', op=.25):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r}" fill="url(#glow)" opacity="{op}"/>'
