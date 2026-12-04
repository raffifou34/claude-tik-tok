"""Les 14 plans du « mariage » dessinés en SVG. usage: python3 scenes.py <dossier_sortie_svg>"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perso import perso, OL
W, H = 1080, 1920
R = random.Random(7)

def st(f, sw=4): return f'fill="{f}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round"'

DEFS = '''<defs>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd27a" stop-opacity=".9"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient>
<radialGradient id="glowpink" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ff5fb0" stop-opacity=".75"/><stop offset="1" stop-color="#ff5fb0" stop-opacity="0"/></radialGradient>
<radialGradient id="glowred" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ff3030" stop-opacity=".9"/><stop offset="1" stop-color="#ff3030" stop-opacity="0"/></radialGradient>
<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></radialGradient>
<linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1d1840"/><stop offset="1" stop-color="#3d2f6b"/></linearGradient>
<linearGradient id="sunset" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff9a5a"/><stop offset=".55" stop-color="#ffcf7a"/><stop offset="1" stop-color="#ffe7b0"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6d9a6"/><stop offset="1" stop-color="#e9b979"/></linearGradient>
<linearGradient id="hosp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b7c6d3"/><stop offset="1" stop-color="#9fb0c0"/></linearGradient>
<linearGradient id="spot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6d8" stop-opacity=".8"/><stop offset="1" stop-color="#fff6d8" stop-opacity="0"/></linearGradient>
</defs>'''

def svg(body, tint=None, rain=0, vig=True):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + DEFS + body
    if rain:
        for _ in range(rain):
            x, y = R.uniform(-100, W), R.uniform(-50, H); l = R.uniform(30, 70)
            s += f'<path d="M{x:.0f} {y:.0f} l{l*0.25:.0f} {l:.0f}" stroke="#c9d4ff" stroke-opacity=".55" stroke-width="2.5" stroke-linecap="round"/>'
    if tint: s += f'<rect width="{W}" height="{H}" fill="{tint[0]}" opacity="{tint[1]}"/>'
    if vig: s += f'<rect width="{W}" height="{H}" fill="url(#vig)"/>'
    return s + '</svg>'

def lamp(x, y, h):
    return (f'<path d="M{x} {y} L{x} {y-h} Q{x} {y-h-30} {x+50} {y-h-30}" fill="none" stroke="#2a2840" stroke-width="12"/>'
            f'<ellipse cx="{x+60}" cy="{y-h-22}" rx="26" ry="10" fill="#ffe39a"/>'
            f'<ellipse cx="{x+60}" cy="{y-h+60}" rx="190" ry="230" fill="url(#glow)" opacity=".55"/>')

def car(x, y, color='#2d3550', s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M0 90 L0 50 Q10 40 60 36 L110 0 L260 0 L320 40 Q380 46 390 60 L390 90Z" {st(color)}/>'
            f'<path d="M125 12 L180 12 L180 40 L95 40Z M195 12 L250 12 L295 40 L195 40Z" fill="#6f84b8" stroke="{OL}" stroke-width="3"/>'
            f'<circle cx="80" cy="92" r="30" {st("#222")}/><circle cx="310" cy="92" r="30" {st("#222")}/>'
            f'<circle cx="80" cy="92" r="12" fill="#888"/><circle cx="310" cy="92" r="12" fill="#888"/>'
            f'<rect x="376" y="56" width="14" height="14" fill="#ff4a4a"/></g>')

def restaurant(y0=520):
    s = f'<rect x="0" y="{y0}" width="1080" height="560" {st("#5a3d55")}/>'
    s += f'<path d="M-20 {y0} L1100 {y0} L1080 {y0-70} L0 {y0-70}Z" {st("#3c2a40")}/>'
    for i in range(4):
        x = 60 + i * 260
        s += f'<rect x="{x}" y="{y0+90}" width="180" height="220" rx="8" {st("#ffd27a")}/>'
        s += f'<path d="M{x+90} {y0+90} L{x+90} {y0+310} M{x} {y0+200} L{x+180} {y0+200}" stroke="{OL}" stroke-width="4"/>'
        s += f'<ellipse cx="{x+90}" cy="{y0+200}" rx="190" ry="190" fill="url(#glow)" opacity=".35"/>'
    # guirlande
    s += f'<path d="M0 {y0-40} Q270 {y0+30} 540 {y0-40} Q810 {y0+30} 1080 {y0-40}" fill="none" stroke="#222" stroke-width="3"/>'
    for i in range(22):
        t = i / 21; x = t * 1080; tt = (t * 2) % 1
        yy = y0 - 40 + 70 * 4 * tt * (1 - tt) * 0.9
        s += f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="9" fill="#ffe9a8"/><circle cx="{x:.0f}" cy="{yy:.0f}" r="22" fill="url(#glow)" opacity=".7"/>'
    return s

def parking_bg():
    s = '<rect width="1080" height="1920" fill="url(#night)"/>'
    s += '<circle cx="880" cy="240" r="60" fill="#f4f1dc"/><circle cx="880" cy="240" r="140" fill="url(#glow)" opacity=".3"/>'
    s += restaurant(560)
    s += '<rect x="0" y="1080" width="1080" height="840" fill="#2c2a45"/>'
    for i in range(5):
        s += f'<path d="M{100+i*220} 1120 L{40+i*240} 1920" stroke="#d9d6c8" stroke-opacity=".5" stroke-width="10"/>'
    for i in range(10):
        x = R.uniform(0, 1000); y = R.uniform(1150, 1880)
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{R.uniform(40,110):.0f}" ry="10" fill="#6b6aa0" opacity=".35"/>'
    return s

# ---------------- plans ----------------
def p01():
    s = parking_bg() + lamp(770, 1180, 560)
    s += car(640, 1010, '#3a4466', 1.15)
    # le baiser : femme de dos, fiancé de face, têtes collées
    s += perso('fiance', 700, 700, 1.3, expr='neutre')
    s += perso('autre', 668, 712, 1.3, back=True)
    # toi de dos au premier plan, téléphone
    s += perso('heros', 250, 1000, 2.6, back=True)
    s += '<rect x="372" y="1500" width="56" height="96" rx="10" fill="#222" stroke="#000" stroke-width="3"/><ellipse cx="400" cy="1500" rx="60" ry="40" fill="#7fb6ff" opacity=".35"/>'
    return svg(s, rain=220)

def p02():
    s = '<rect width="1080" height="1920" fill="url(#night)"/>'
    s += '<rect x="0" y="0" width="1080" height="1100" fill="#3a2a4f"/>'
    s += '<ellipse cx="300" cy="420" rx="420" ry="300" fill="url(#glowpink)"/>'
    s += '<path d="M120 300 Q200 220 280 300 T440 300 M150 420 L420 420" fill="none" stroke="#ff7ac4" stroke-width="16" stroke-linecap="round"/>'
    s += '<rect x="0" y="1000" width="1080" height="40" fill="#2a2038"/>'
    for i in range(14): s += f'<rect x="{i*80}" y="900" width="10" height="200" fill="#4a3a5c"/>'
    s += '<path d="M0 940 L1080 940" stroke="#4a3a5c" stroke-width="10"/>'
    for x, c in ((820, '#ffd23f'), (900, '#4ad0ff'), (970, '#ff5a7a')):
        s += f'<path d="M{x} 960 Q{x-20} 700 {x+10} 560" fill="none" stroke="#ddd" stroke-width="2"/><ellipse cx="{x+10}" cy="510" rx="48" ry="60" {st(c,3)}/>'
    s += perso('heros', 540, 520, 5.2, expr='choc')
    return svg(s, rain=200)

def p03():
    s = '<rect width="1080" height="1920" fill="#e9d3b0"/><rect y="1420" width="1080" height="500" fill="#b98a5c"/>'
    s += f'<rect x="60" y="1380" width="960" height="60" {st("#8a5a3c")}/>'
    s += '<path d="M120 1380 q-20 -120 40 -160 q50 60 10 160z M170 1380 q10 -150 70 -170 q20 90 -40 170z" fill="#6aa25a" stroke="#2b2320" stroke-width="3"/>'
    s += f'<rect x="100" y="1300" width="110" height="90" rx="10" {st("#d77a4a")}/>'
    # cadre
    s += f'<rect x="250" y="560" width="680" height="830" rx="14" {st("#b8873f",6)}/>'
    s += f'<rect x="290" y="600" width="600" height="750" fill="url(#sunset)" stroke="{OL}" stroke-width="4"/>'
    s += '<circle cx="590" cy="1010" r="110" fill="#fff3c4" opacity=".9"/><rect x="290" y="1040" width="600" height="120" fill="#4aa0c8"/>'
    s += '<rect x="290" y="1160" width="600" height="190" fill="#f1d39a"/>'
    s += f'<svg x="290" y="600" width="600" height="750" viewBox="290 600 600 750">'
    s += perso('soeur', 500, 820, 1.6, expr='sourire', look=4)
    s += perso('fiance', 690, 820, 1.6, expr='sourire', look=-4)
    s += '</svg>'
    return svg(s)

def p04():
    s = '<rect width="1080" height="1920" fill="url(#gold)"/><rect y="1460" width="1080" height="460" fill="#d8a26a"/>'
    for x in (80, 860): s += f'<rect x="{x}" y="300" width="140" height="900" rx="70" fill="#fbe7c4" stroke="{OL}" stroke-width="4"/>'
    s += '<path d="M640 0 L340 1500 L1000 1500 Z" fill="url(#spot)"/>'
    # mannequin + robe
    s += f'<rect x="660" y="1400" width="20" height="120" fill="#7a5a3a"/><ellipse cx="670" cy="1520" rx="80" ry="16" fill="#7a5a3a"/>'
    s += f'<path d="M610 620 Q670 600 730 620 L740 760 Q900 1250 860 1420 L480 1420 Q440 1250 600 760Z" fill="#ffffff" stroke="#9aa3ad" stroke-width="4"/>'
    s += '<path d="M600 760 Q670 790 740 760" fill="none" stroke="#c9d1da" stroke-width="4"/>'
    for i in range(12): s += f'<circle cx="{R.uniform(560,780):.0f}" cy="{R.uniform(640,750):.0f}" r="4" fill="#e3e8ee"/>'
    s += f'<ellipse cx="670" cy="590" rx="34" ry="34" fill="#e8dcc8" stroke="{OL}" stroke-width="3"/>'
    s += perso('soeur', 270, 820, 2.0, expr='sourire', arms='coeur', look=8)
    return svg(s)

def p05():
    s = '<rect width="1080" height="1920" fill="url(#sunset)"/>'
    s += f'<rect x="80" y="160" width="600" height="760" {st("#fff2dc",6)}/><path d="M380 160 L380 920 M80 540 L680 540" stroke="{OL}" stroke-width="6"/>'
    s += '<ellipse cx="380" cy="540" rx="600" ry="600" fill="url(#glow)" opacity=".6"/>'
    for _ in range(40): s += f'<circle cx="{R.uniform(0,1080):.0f}" cy="{R.uniform(100,1500):.0f}" r="{R.uniform(2,6):.1f}" fill="#fff8d0" opacity=".8"/>'
    s += perso('soeur', 560, 600, 5.0, expr='joie')
    return svg(s)

def bed(x, y, w=700, sheet='#e8eef4'):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="300" rx="20" {st(sheet)}/>'
            f'<rect x="{x}" y="{y+260}" width="{w}" height="90" {st("#9aa3ad")}/>')

def p06():
    s = '<rect width="1080" height="1920" fill="url(#hosp)"/><rect y="1400" width="1080" height="520" fill="#d9dee3"/>'
    s += f'<rect x="560" y="300" width="400" height="520" {st("#8fb3d9",6)}/><path d="M760 300 L760 820" stroke="{OL}" stroke-width="5"/>'
    s += '<circle cx="880" cy="420" r="30" fill="#e6eef7"/>'
    s += f'<path d="M140 380 L140 1400 M100 1400 L180 1400" stroke="#888" stroke-width="10"/><rect x="110" y="380" width="60" height="100" rx="10" fill="#cfe8ff" stroke="{OL}" stroke-width="3"/>'
    s += '<path d="M140 480 Q160 900 330 1080" fill="none" stroke="#aac" stroke-width="3"/>'
    s += perso('pere', 470, 720, 2.0, expr='triste', look=10, top='#a9c7e0', top_sh='#8fb0cc', old=False, cane=False)
    s += bed(140, 1240, 800)
    s += f'<rect x="830" y="1100" width="200" height="260" {st("#8a9aa8")}/><path d="M900 1100 L960 900" stroke="#7a4b2a" stroke-width="10" stroke-linecap="round"/>'
    return svg(s, tint=('#3a5a8a', .12))

def p07():
    s = '<rect width="1080" height="1920" fill="#e0b98a"/><rect y="1460" width="1080" height="460" fill="#a7744c"/>'
    s += '<ellipse cx="220" cy="560" rx="300" ry="300" fill="url(#glow)" opacity=".7"/><path d="M170 520 L270 520 L250 440 L190 440Z" fill="#ffe7a8" stroke="#2b2320" stroke-width="3"/>'
    # miroir
    s += f'<rect x="560" y="360" width="440" height="1180" rx="20" {st("#8a5a3c",8)}/>'
    s += '<rect x="590" y="390" width="380" height="1120" fill="#bcd3e0"/>'
    s += f'<svg x="590" y="390" width="380" height="1120" viewBox="590 390 380 1120">'
    s += perso('pere', 800, 800, 1.6, expr='sourire', flip=True, top='#2e3140', top_sh='#23252f', legs='#2e3140', suit=True, old=False)
    s += '<path d="M600 400 L700 400 L590 600Z" fill="#fff" opacity=".35"/></svg>'
    s += perso('pere', 330, 820, 2.0, expr='sourire', back=True, top='#2e3140', top_sh='#23252f', legs='#2e3140')
    return svg(s, tint=('#ff9a3a', .06))

def p08():
    s = parking_bg() + car(-60, 1000, '#4a3a2a', 1.1)
    s += perso('heros', 360, 820, 2.1, expr='colere', look=-8, flip=True)
    s += perso('fiance', 760, 830, 2.1, expr='pleure', arms='tend', flip=True, look=-8)
    return svg(s, rain=260)

def p09():
    s = '<rect width="1080" height="1920" fill="url(#night)"/>'
    for x, y in ((180, 760), (330, 760), (820, 820), (960, 820)):
        s += f'<ellipse cx="{x}" cy="{y}" rx="170" ry="120" fill="url(#glowred)" opacity=".7"/>'
    s += '<rect x="0" y="1150" width="1080" height="770" fill="#2c2a45"/>'
    s += perso('fiance', 540, 560, 4.6, expr='pleure', arms='mains_jointes')
    return svg(s, rain=260)

def p10():
    s = '<rect width="1080" height="1920" fill="#c9b7c9"/><rect y="1380" width="1080" height="540" fill="#9a7f8f"/>'
    s += f'<rect x="80" y="300" width="380" height="520" {st("#e9e2ef",6)}/><path d="M270 300 L270 820" stroke="{OL}" stroke-width="5"/>'
    s += bed(560, 1080, 560, '#f2d6e0')
    s += perso('soeur', 470, 780, 2.2, expr='pleure', dress=True, dress_long=True, top='#ffffff', top_sh='#e6ebf0', legs='#ffffff', veil=False)
    s += '<path d="M160 1640 Q260 1560 380 1650 Q300 1720 160 1640Z" fill="#fff" fill-opacity=".8" stroke="#c9d1da" stroke-width="3"/>'
    s += '<path d="M780 1660 L880 1600" stroke="#4a7a3a" stroke-width="8"/>'
    for dx, dy in ((0, 0), (30, -20), (-10, -40), (25, 20)): s += f'<circle cx="{880+dx}" cy="{1590+dy}" r="22" fill="#fff" stroke="#c9d1da" stroke-width="3"/>'
    return svg(s, tint=('#5a5a7a', .12))

def p11():
    s = '<rect width="1080" height="1920" fill="#b9a68f"/><rect y="1400" width="1080" height="520" fill="#7d6450"/>'
    s += f'<rect x="620" y="260" width="400" height="1160" {st("#8a5a3c",6)}/><circle cx="650" cy="840" r="12" fill="#e0b34a"/>'
    s += f'<path d="M820 330 L820 380 M760 400 Q820 360 880 400" fill="none" stroke="{OL}" stroke-width="5"/>'
    s += f'<path d="M740 400 L900 400 L920 1000 L720 1000Z" {st("#2e3140")}/><path d="M800 400 L820 520 L840 400" fill="#f4f4f4" stroke="{OL}" stroke-width="3"/>'
    s += perso('pere', 380, 800, 2.1, expr='triste', look=0)
    s += bed(20, 1230, 720, '#d8cbb8')
    return svg(s, tint=('#4a4a6a', .15))

def p12():
    s = '<rect width="1080" height="1920" fill="#f3ead8"/><rect y="1440" width="1080" height="480" fill="#c9b48f"/>'
    s += f'<path d="M340 1440 L340 300 Q540 80 740 300 L740 1440Z" {st("#fff7e6",6)}/>'
    s += '<path d="M400 1440 L400 330 Q540 160 680 330 L680 1440Z" fill="#cfe6ff" opacity=".6"/>'
    s += '<path d="M540 0 L200 1500 L880 1500Z" fill="url(#spot)"/>'
    for x in (120, 960):
        for dy in range(0, 5): s += f'<circle cx="{x + (dy%2)*30-15}" cy="{1080+dy*36}" r="26" fill="#fff" stroke="#c9d1da" stroke-width="3"/>'
        s += f'<rect x="{x-12}" y="1260" width="24" height="200" fill="#c9a76a"/>'
    s += perso('soeur', 380, 800, 2.0, expr='sourire', look=8, dress=True, dress_long=True, top='#ffffff', top_sh='#e6ebf0', legs='#ffffff', veil=True)
    s += perso('fiance', 720, 790, 2.0, expr='coupable', look=-10)
    return svg(s)

def p13():
    s = '<rect width="1080" height="1400" fill="#3f3c66"/>'
    s += f'<rect x="0" y="1380" width="1080" height="40" {st("#2f2d4a",3)}/><rect x="0" y="1420" width="1080" height="500" fill="#5a4038"/>'
    for i in range(-6, 14): s += f'<path d="M{540+i*40} 1420 L{540+i*190} 1920" stroke="#47322c" stroke-width="4"/>'
    s += f'<rect x="90" y="420" width="190" height="150" rx="6" {st("#b8873f")}/><rect x="108" y="438" width="154" height="114" fill="#6b7fb0" stroke="{OL}" stroke-width="2.5"/>'
    s += f'<svg x="108" y="438" width="154" height="114" viewBox="-200 -40 600 440">' + perso('soeur', 0, 0, 1) + perso('pere', 200, 0, 1, expr='sourire') + '</svg>'
    s += f'<rect x="520" y="520" width="420" height="870" {st("#6b4630",5)}/><rect x="545" y="545" width="370" height="845" {st("#8a5a3c",3.5)}/>'
    for y, h in ((590, 340), (1000, 330)): s += f'<rect x="585" y="{y}" width="290" height="{h}" rx="6" fill="#7d5136" stroke="{OL}" stroke-width="3"/>'
    s += f'<circle cx="880" cy="980" r="16" {st("#e0b34a",3)}/><rect x="545" y="1376" width="370" height="12" fill="#ffd77a"/>'
    s += '<ellipse cx="730" cy="1440" rx="340" ry="110" fill="url(#glow)"/>'
    s += f'<circle cx="330" cy="690" r="10" {st("#c9c9c9",3)}/><path d="M330 700 L330 740 M300 760 Q330 730 360 760" fill="none" stroke="{OL}" stroke-width="4"/>'
    s += f'<path d="M262 760 L398 760 L420 1210 L240 1210Z" fill="#dfe7ef" fill-opacity=".85" stroke="{OL}" stroke-width="3.5"/>'
    s += '<path d="M300 780 Q330 830 360 780 L372 880 Q420 1100 410 1190 L250 1190 Q240 1100 288 880Z" fill="#fff" stroke="#9aa3ad" stroke-width="3"/>'
    s += perso('heros', 600, 830, 2.15, back=True)
    return svg(s, tint=('#1a1440', .18))

def p14():
    s = '<rect width="1080" height="1920" fill="#2a2340"/>'
    s += f'<rect x="300" y="0" width="900" height="1700" {st("#7d5136",6)}/>'
    s += f'<rect x="380" y="120" width="620" height="700" rx="10" fill="#6e462f" stroke="{OL}" stroke-width="5"/>'
    s += f'<rect x="380" y="900" width="620" height="700" rx="10" fill="#6e462f" stroke="{OL}" stroke-width="5"/>'
    for y in range(40, 1700, 90): s += f'<path d="M320 {y} Q600 {y+15} 1180 {y-5}" stroke="#6a4430" stroke-width="3" fill="none" opacity=".6"/>'
    s += '<rect x="300" y="1690" width="900" height="16" fill="#ffd77a"/><ellipse cx="740" cy="1780" rx="520" ry="150" fill="url(#glow)"/>'
    # bras + poing
    s += f'<path d="M-60 1900 L240 980" stroke="{OL}" stroke-width="250" stroke-linecap="round"/>'
    s += '<path d="M-60 1900 L240 980" stroke="#7b4bb7" stroke-width="238" stroke-linecap="round"/>'
    s += '<path d="M40 1800 L290 1040" stroke="#653a9c" stroke-width="60" stroke-linecap="round" opacity=".6"/>'
    s += f'<rect x="150" y="730" width="250" height="280" rx="90" {st("#f4c6a0",6)}/>'
    for i in range(4): s += f'<path d="M398 {770+i*58} q-50 8 -90 -4" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
    s += f'<path d="M170 860 Q230 810 290 860" fill="none" stroke="{OL}" stroke-width="6"/>'
    s += f'<path d="M110 1000 L420 1040" stroke="{OL}" stroke-width="8"/>'
    return svg(s)

PLANS = {'01_parking_baiser': p01, '02_parking_choc': p02, '03_couple_photo': p03, '04_robe_souvenir': p04,
         '05_soeur_sourire': p05, '06_pere_malade': p06, '07_pere_costume': p07, '08_fiance_pluie': p08,
         '09_fiance_supplie': p09, '10_soeur_effondree': p10, '11_pere_seul': p11, '12_autel_mensonge': p12,
         '13_couloir_porte': p13, '14_main_porte': p14}

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    only = sys.argv[2:] or list(PLANS)
    for k in only:
        open(f'{out}/{k}.svg', 'w').write(PLANS[k]())
    print('ok', len(only))
