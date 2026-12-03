"""Animation du « mariage » (essai : scènes du fiancé sous la pluie et de la porte)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
from perso import perso, OL
from profil import perso_profil, walk_pose, marche
import scenes as S

P = os.path.join(HERE, '..', '..', 'projects', 'mariage_original')
VOICE = Voice(os.path.join(P, 'voice.mp3'))
RAIN = Rain()
PARKING = S.parking_bg() + S.lamp(880, 1180, 560) + S.car(-80, 1010, '#4a3a2a', 1.1)

def st(f, sw=4): return f'fill="{f}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round"'

def tears(t, x, y, z):
    s = ''
    for k, dx in enumerate((-31, 31)):
        p = (t * 1.3 + k * 0.5) % 1
        s += (f'<path d="M{x+dx*z:.0f} {y+(84+p*40)*z:.0f} q{3*z:.1f} {10*z:.1f} 0 {18*z:.1f} q{-4*z:.1f} {-6*z:.1f} 0 {-18*z:.1f}z" '
              f'fill="#8fd0ff" stroke="#4a9bd1" stroke-width="1.5" opacity="{1-p:.2f}"/>')
    return s

def scene_pluie(u):
    vt = 24.5 + u
    import fonds as F
    s = F.parking(u, lamp_x=880, cars=((-80, 1010, '#4a3a2a', 1.1),))
    # toi : marche vers la gauche puis s'arrête et se retourne
    hx = keys(u, [(0, 760.0), (1.9, 470.0)])
    if u < 2.0:
        s += perso_profil('heros', hx, 850, 2.0, expr='triste', facing=-1, pose=marche(760 - hx, 2.0, amp=1 - seg(u, 1.75, 1.95)))
    else:
        s += perso('heros', hx, 850, 2.0, expr='colere', look=8,
                   pose=dict(blink=blink(u, .4), head=keys(u, [(2.0, -6.0), (2.3, 3.0), (2.6, 0.0)]),
                             arm_l=(14, 6), arm_r=(keys(u, [(2.0, 40.0), (2.4, 18.0)]), 10), bob=2*math.sin(u*3)))
    # le fiancé : court, attrape le bras, puis supplie face caméra
    fx = keys(u, [(0, 1350.0), (1.95, 700.0)])
    if u < 2.75:
        reach = seg(u, 1.3, 1.95)
        pz = marche(1350 - fx, 2.0, amp=1 - seg(u, 1.8, 2.0), run=True)
        pz['arm_f'] = (lerp(pz['arm_f'][0], 88, reach), lerp(18, -8, reach))
        pz['head'] = 4 * math.sin(u * 9) * seg(u, 2.0, 2.2)
        pz['blink'] = blink(u, 1.2)
        s += perso_profil('fiance', fx, 860, 2.0, expr='pleure', facing=-1, pose=pz)
    else:
        m = VOICE.mouth(vt) if 27.25 < vt < 29.95 else 0
        s += perso('fiance', 700, 860, 2.0, expr='pleure', arms='mains_jointes', look=-2,
                   pose=dict(mouth=m, blink=blink(u, 0.7, 2.2), head=3 * math.sin(u * 1.7), bob=2 * math.sin(u * 2.5)))
        s += tears(u, 700, 860, 2.0)
    s += RAIN.svg(u)
    # caméra : plan large -> gros plan sur le fiancé quand il parle
    cx, cy, z = keys(u, [(0, (560.0, 1060.0, 1.05)), (2.0, (600.0, 1080.0, 1.12)), (2.85, (700.0, 1060.0, 2.0)), (5.8, (700.0, 1050.0, 2.15))])
    body = '<rect width="1080" height="1920" fill="#1d1840"/>' + camera(s, cx, cy, z)
    return body + RAIN.svg(u + 0.37)  # pluie au premier plan aussi

def hallway(u, glow=1.0):
    s = '<rect x="-600" y="-400" width="2400" height="1800" fill="#3f3c66"/>'
    s += f'<rect x="-600" y="1380" width="2400" height="40" {st("#2f2d4a",3)}/><rect x="-600" y="1420" width="2400" height="900" fill="#5a4038"/>'
    for i in range(-14, 22): s += f'<path d="M{540+i*40} 1420 L{540+i*190} 2300" stroke="#47322c" stroke-width="4"/>'
    s += f'<rect x="90" y="420" width="190" height="150" rx="6" {st("#b8873f")}/><rect x="108" y="438" width="154" height="114" fill="#6b7fb0" stroke="{OL}" stroke-width="2.5"/>'
    s += f'<svg x="108" y="438" width="154" height="114" viewBox="-200 -40 600 440">' + perso('soeur', 0, 0, 1) + perso('pere', 200, 0, 1, expr='sourire') + '</svg>'
    s += f'<rect x="-420" y="300" width="300" height="420" {st("#2c2a4a",5)}/><circle cx="-270" cy="420" r="40" fill="#f4f1dc"/>'
    s += f'<rect x="520" y="520" width="420" height="870" {st("#6b4630",5)}/><rect x="545" y="545" width="370" height="845" {st("#8a5a3c",3.5)}/>'
    for y, h in ((590, 340), (1000, 330)): s += f'<rect x="585" y="{y}" width="290" height="{h}" rx="6" fill="#7d5136" stroke="{OL}" stroke-width="3"/>'
    s += f'<circle cx="880" cy="980" r="16" {st("#e0b34a",3)}/><rect x="545" y="1376" width="370" height="12" fill="#ffd77a" opacity="{0.7+0.3*glow:.2f}"/>'
    s += f'<ellipse cx="730" cy="1440" rx="360" ry="120" fill="url(#glow)" opacity="{glow:.2f}"/>'
    s += f'<circle cx="330" cy="690" r="10" {st("#c9c9c9",3)}/><path d="M330 700 L330 740 M300 760 Q330 730 360 760" fill="none" stroke="{OL}" stroke-width="4"/>'
    import fonds as F
    s += F.hallway_extra(u)
    sway = 2 * math.sin(u * 1.3)
    s += f'<g transform="rotate({sway:.2f} 330 700)"><path d="M262 760 L398 760 L420 1210 L240 1210Z" fill="#dfe7ef" fill-opacity=".85" stroke="{OL}" stroke-width="3.5"/>'
    s += '<path d="M300 780 Q330 830 360 780 L372 880 Q420 1100 410 1190 L250 1190 Q240 1100 288 880Z" fill="#fff" stroke="#9aa3ad" stroke-width="3"/></g>'
    return s

def scene_porte(u):
    glow = 0.8 + 0.2 * math.sin(u * 2.2)
    s = hallway(u, glow)
    hx = keys(u, [(0, -120.0), (2.5, 730.0)])
    if u < 2.6:
        s += perso_profil('heros', hx, 830, 2.15, expr='triste', facing=1, pose=marche(hx + 120, 2.15, amp=1 - seg(u, 2.3, 2.55)))
    else:
        raise_ = seg(u, 4.05, 4.6)
        tremble = 3 * math.sin(u * 23) * seg(u, 4.6, 4.8) * (1 - seg(u, 6.6, 7.4))
        hesit = 8 * seg(u, 5.2, 5.7) - 8 * seg(u, 6.0, 6.6)
        s += perso('heros', 730, 830, 2.15, back=True,
                   pose=dict(arm_r=(lerp(10, 158, raise_) + tremble - hesit, lerp(4, 34, raise_)), arm_l=(10, 4),
                             head=keys(u, [(2.6, 0.0), (5.2, 0.0), (5.8, -7.0), (7.0, -7.0), (7.8, 0.0)]),
                             bob=1.5 * math.sin(u * 2.4)))
    s += '<rect x="-600" y="-400" width="2400" height="2400" fill="#1a1440" opacity=".18"/>'
    cx, cy, z = keys(u, [(0, (540.0, 1000.0, 1.0)), (2.6, (680.0, 1020.0, 1.08)), (4.2, (760.0, 960.0, 1.3)), (8.3, (800.0, 880.0, 1.62))])
    return '<rect width="1080" height="1920" fill="#2a2744"/>' + camera(s, cx, cy, z)

DEFS = S.DEFS
if __name__ == '__main__':
    out = sys.argv[1]; work = sys.argv[2]
    wrap = lambda f: (lambda t: DEFS + f(t))
    render([(wrap(scene_pluie), 24.5, 5.8), (wrap(scene_porte), 39.5, 8.3)],
           os.path.join(P, 'voice.mp3'), os.path.join(P, 'words.json'), os.path.join(P, 'music.mp3'), out, work)
