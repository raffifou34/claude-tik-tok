# Pré-passe : traduit les pastilles SHOW HER / LET HIM SEE IT / Follow for Part 2 (source 576x1024).
import cv2, numpy as np, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1], sys.argv[2]
FONT = "/home/claude/claude-tik-tok/assets/fonts/Montserrat-Black.ttf"
S = 4
def draw_text(f, box, txt, color, hfrac=0.42):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    patch = Image.fromarray(cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2RGB)).resize((w * S, h * S), Image.LANCZOS)
    d = ImageDraw.Draw(patch); size = int(h * S * hfrac / 0.72)
    while size > 6:
        fo = ImageFont.truetype(FONT, size); b = d.textbbox((0, 0), txt, font=fo)
        if b[2] - b[0] <= w * S * 0.92 and b[3] - b[1] <= h * S * hfrac: break
        size -= 2
    d.text(((w * S - (b[2] - b[0])) / 2 - b[0], (h * S - (b[3] - b[1])) / 2 - b[1]), txt, font=fo, fill=color)
    f[y0:y1, x0:x1] = cv2.cvtColor(np.asarray(patch.resize((w, h), Image.LANCZOS)), cv2.COLOR_RGB2BGR)
def pill(f, mask, roi, txt, fix=None):
    x0, y0, x1, y1 = roi; m = mask[y0:y1, x0:x1].astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2 and not fix: return
    if n < 2: n, st = 2, np.zeros((2, 5), int); c = 1
    c = 1 + int(np.argmax(st[1:, 4]))
    if fix or st[c, 4] < 300 or st[c, 2] < 60 or st[c, 3] < 25:
        if fix:
            sub = f[fix[1]:fix[3], fix[0]:fix[2]].reshape(-1, 3); g = sub.astype(int).sum(1)
            f[fix[1]:fix[3], fix[0]:fix[2]] = np.median(sub[g < np.percentile(g, 50)], axis=0).astype(np.uint8)
            draw_text(f, list(fix), txt, (255, 255, 255))
        return
    ys, xs = np.nonzero(lab == c)
    bx = [x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1]
    sub = f[bx[1]:bx[3], bx[0]:bx[2]]; mm = (lab == c)[bx[1]-y0:bx[3]-y0, bx[0]-x0:bx[2]-x0] & mask[bx[1]:bx[3], bx[0]:bx[2]]
    col = np.median(sub[mm > 0], axis=0)
    h = bx[3] - bx[1]; r = int(h * 0.28)
    ins = [bx[0] + r // 2 + 4, bx[1] + 6, bx[2] - r // 2 - 4, bx[3] - 6]
    # remplir l'intérieur (efface le texte blanc), sans toucher au bord arrondi
    f[ins[1]:ins[3], ins[0]:ins[2]] = col.astype(np.uint8)
    draw_text(f, ins, txt, (255, 255, 255))
cap = cv2.VideoCapture(src); fps = cap.get(5); W = int(cap.get(3)); H = int(cap.get(4))
out = cv2.VideoWriter(dst + ".avi", cv2.VideoWriter_fourcc(*"FFV1"), fps, (W, H)); i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    if i >= 1205:
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        red = (((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 100))
        blue = ((hsv[..., 0] > 105) & (hsv[..., 0] < 130) & (hsv[..., 1] > 45) & (hsv[..., 2] > 60))
        pill(f, red, (0, 120, 290, 250), "ZEIG ES IHR")
        pill(f, blue, (290, 120, 576, 250), "LASS IHN ZUSEHEN", (324, 156, 524, 211) if 1225 <= i < 1236 else None)
        if 1244 <= i <= 1249:
            reg = f[55:115, 150:430].astype(int)
            m = ((reg[..., 2] - reg[..., 0] > 6) & (reg.min(2) > 150)).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)))
            if n > 1:
                c = 1 + int(np.argmax(st[1:, 4])); x, y, w, h, a = st[c]
                if w > 40 and h > 6:
                    bx = (150 + x + int(0.17 * w), 55 + y + int(0.12 * h), 150 + x + int(0.96 * w), 55 + y + int(0.88 * h))
                    sub = f[bx[1]:bx[3], bx[0]:bx[2]].reshape(-1, 3); g = sub.astype(int).sum(1)
                    f[bx[1]:bx[3], bx[0]:bx[2]] = np.median(sub[g >= np.percentile(g, 60)], axis=0).astype(np.uint8)
                    if h > 10: draw_text(f, bx, "Folge für Teil 2", (40, 38, 55), 0.95)
        if 1250 <= i <= 1281:
            box = (212, 75, 396, 96); sub = f[box[1]:box[3], box[0]:box[2]]
            cream = np.median(sub.reshape(-1, 3)[sub.reshape(-1, 3).min(1) > 200], axis=0)
            f[box[1]:box[3], box[0]:box[2]] = cream.astype(np.uint8)
            draw_text(f, box, "Folge für Teil 2", (40, 38, 55), 0.95)
    out.write(f); i += 1
out.release()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst + ".avi", "-i", src, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "10", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "copy", dst], check=True)
