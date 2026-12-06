"""Planche de comparaison : originale | rendu Blender toon."""
import sys
from PIL import Image, ImageDraw, ImageFont
rows = [r.split('|') for r in sys.argv[2:]]  # "orig.png|nouveau.jpg|titre"
W, H = 540, 960
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
except Exception: F = ImageFont.load_default()
out = Image.new('RGB', (W * 2 + 30, (H + 60) * len(rows) + 10), (24, 22, 30))
d = ImageDraw.Draw(out)
for i, (a, b, t) in enumerate(rows):
    y = i * (H + 60) + 50
    for j, (p, lab) in enumerate(((a, 'ORIGINALE'), (b, 'NOTRE RENDU 3D'))):
        im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)
        out.paste(im, (10 + j * (W + 10), y))
        d.text((20 + j * (W + 10), y - 40), f'{lab} : {t}' if j == 0 else lab, fill=(240, 240, 240), font=F)
out.save(sys.argv[1], quality=92)
