import sys; sys.path.insert(0, __file__.rsplit('/',1)[0])
from perso import perso
W,H=1600,900
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
svg+='<rect width="100%" height="100%" fill="#e9ebee"/><ellipse cx="800" cy="800" rx="760" ry="40" fill="#d7dade"/>'
for i,(n,e) in enumerate([('heros','neutre'),('soeur','sourire'),('fiance','neutre'),('pere','sourire')]):
    svg+=perso(n, 230+380*i, 150, 1.85, e)
svg+='</svg>'
open(sys.argv[1],'w').write(svg)
