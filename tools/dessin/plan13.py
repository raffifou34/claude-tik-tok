import sys; sys.path.insert(0, __file__.rsplit('/',1)[0])
from perso import perso, OL
W,H=1080,1920
def st(f,sw=4): return f'fill="{f}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round"'
s=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
s+='''<defs>
<radialGradient id="glow" cx=".5" cy="1" r=".9"><stop offset="0" stop-color="#ffcf6b" stop-opacity=".85"/><stop offset="1" stop-color="#ffcf6b" stop-opacity="0"/></radialGradient>
<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></radialGradient>
<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b3a5e"/><stop offset="1" stop-color="#4a4772"/></linearGradient>
</defs>'''
# mur + plinthe + sol
s+='<rect width="1080" height="1400" fill="url(#wall)"/>'
s+=f'<rect x="0" y="1380" width="1080" height="40" {st("#2f2d4a",3)}/>'
s+='<rect x="0" y="1420" width="1080" height="500" fill="#5a4038"/>'
for i in range(-6,14):
    s+=f'<path d="M{540+i*40} 1420 L{540+i*190} 1920" stroke="#47322c" stroke-width="4"/>'
s+='<path d="M0 1540 L1080 1540 M0 1700 L1080 1700" stroke="#47322c" stroke-width="3"/>'
# cadre photo + applique
s+=f'<rect x="90" y="420" width="190" height="150" rx="6" {st("#b8873f")}/>'
s+=f'<rect x="108" y="438" width="154" height="114" fill="#6b7fb0" stroke="{OL}" stroke-width="2.5"/>'
s+='<circle cx="160" cy="485" r="16" fill="#f4c6a0"/><circle cx="208" cy="488" r="15" fill="#f4c6a0"/><path d="M144 478 q16 -22 32 0" fill="#8a5230"/><path d="M193 480 q15 -20 30 0" fill="#e8e8e8"/>'
s+=f'<path d="M135 552 q25 -40 50 0 M185 552 q25 -40 50 0" fill="#efe3c8" stroke="{OL}" stroke-width="2"/>'
# porte
s+=f'<rect x="520" y="520" width="420" height="870" {st("#6b4630",5)}/>'
s+=f'<rect x="545" y="545" width="370" height="845" {st("#8a5a3c",3.5)}/>'
for y in (590,1000):
    s+=f'<rect x="585" y="{y}" width="290" height="{340 if y==590 else 330}" rx="6" fill="#7d5136" stroke="{OL}" stroke-width="3"/>'
s+=f'<circle cx="880" cy="980" r="16" {st("#e0b34a",3)}/>'
# lumière sous la porte
s+='<rect x="545" y="1376" width="370" height="12" fill="#ffd77a"/>'
s+='<ellipse cx="730" cy="1440" rx="320" ry="90" fill="url(#glow)"/>'
# housse avec robe sur crochet
s+=f'<circle cx="330" cy="690" r="10" {st("#c9c9c9",3)}/>'
s+=f'<path d="M330 700 L330 740 M300 760 Q330 730 360 760" fill="none" stroke="{OL}" stroke-width="4"/>'
s+=f'<path d="M262 760 L398 760 L420 1210 L240 1210Z" fill="#dfe7ef" fill-opacity=".85" stroke="{OL}" stroke-width="3.5"/>'
s+=f'<path d="M300 780 Q330 830 360 780 L372 880 Q420 1100 410 1190 L250 1190 Q240 1100 288 880Z" fill="#ffffff" stroke="#9aa3ad" stroke-width="3"/>'
s+='<path d="M300 900 Q330 920 360 900" fill="none" stroke="#c9d1da" stroke-width="3"/>'
s+='<path d="M330 760 L330 1210" stroke="#9aa3ad" stroke-width="2" stroke-dasharray="6 6"/>'
# héros de dos, éclairé par le bas
s+=perso('heros', 560, 830, 2.15, back=True)
s+='<rect width="1080" height="1920" fill="#1a1440" opacity=".18"/>'
s+='<rect width="1080" height="1920" fill="url(#vig)"/></svg>'
open(sys.argv[1],'w').write(s)
