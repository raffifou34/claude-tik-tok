# Remplace les pancartes GIVE IT TO HIM / KEEP IT par du français, image par image (suivi par couleur).
import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
src, dst = sys.argv[1], sys.argv[2]
FONT = "/home/claude/claude-tik-tok/assets/fonts/Montserrat-Black.ttf"
import json, os
WH = float(os.environ.get("WH", "0.8"))
PL = [([tuple(map(tuple, r)) for r in it["hsv"]], tuple(it["roi"]), it["top"], it["bot"], it["from"]) for it in json.load(open(sys.argv[3]))]
def text_img(t, w, h, color):
    S = 4; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    size = h * S
    while size > 4:
        f = ImageFont.truetype(FONT, size); b = d.textbbox((0, 0), t, font=f)
        if b[2] - b[0] <= w * S * 0.86 and b[3] - b[1] <= h * S * 0.62: break
        size -= 2
    d.text(((w * S - (b[2] - b[0])) / 2 - b[0], (h * S - (b[3] - b[1])) / 2 - b[1]), t, font=f, fill=color)
    return im
def plate(frame, c, rw, rh, ang, col, top, bot):
    S = 4; ol = 3.2; wh = rh * WH
    W_ = rw + 2 * ol; H_ = rh + wh + 3 * ol
    im = Image.new("RGBA", (int(W_ * S) + 8, int(H_ * S) + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = rh * 0.22 * S; o = 4
    d.rounded_rectangle([o, o, o + W_ * S, o + H_ * S], r, fill=(30, 28, 40, 255))
    d.rounded_rectangle([o + ol * S, o + ol * S, o + (W_ - ol) * S, o + (H_ - ol) * S], r * 0.8, fill=(250, 247, 238, 255))
    cb = (int(col[2]), int(col[1]), int(col[0]), 255)
    d.rounded_rectangle([o + ol * S, o + ol * S, o + (W_ - ol) * S, o + (ol + rh) * S], r * 0.8, fill=cb, corners=(True, True, False, False))
    d.rectangle([o + ol * S, o + (ol + rh) * S, o + (W_ - ol) * S, o + (2 * ol + rh) * S], fill=(30, 28, 40, 255))
    for t, y_, h_, fc in ((top, ol, rh, (255, 255, 255, 255)), (bot, 2 * ol + rh, wh, (25, 25, 40, 255))):
        ti = text_img(t, int(rw * 0.9), int(h_), fc); im.alpha_composite(ti, (int(o + ol * S + (rw * 0.05) * S), int(o + y_ * S)))
    # centre de la plaque = centre de la bande colorée décalé vers le bas
    t_ = np.deg2rad(ang); dy = (H_ / 2) - (ol + rh / 2)
    center = (c[0] - np.sin(t_) * dy, c[1] + np.cos(t_) * dy)
    paste(frame, im, center, ang)
def paste(frame, im, center, angle):
    im = im.rotate(-angle, resample=Image.BICUBIC, expand=True)
    im = im.resize((im.width // 4, im.height // 4), Image.LANCZOS)
    a = np.asarray(im).astype(float); x0 = int(center[0] - a.shape[1] / 2); y0 = int(center[1] - a.shape[0] / 2)
    H, W = frame.shape[:2]; xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x0 + a.shape[1], W), min(y0 + a.shape[0], H)
    if xb <= xa or yb <= ya: return
    s = a[ya - y0:yb - y0, xa - x0:xb - x0]; al = s[..., 3:4] / 255
    frame[ya:yb, xa:xb] = (frame[ya:yb, xa:xb] * (1 - al) + s[..., 2::-1] * al).astype(np.uint8)
cap = cv2.VideoCapture(src); fps = cap.get(5); W = int(cap.get(3)); H = int(cap.get(4))
out = cv2.VideoWriter(dst + ".tmp.avi", cv2.VideoWriter_fourcc(*"FFV1"), fps, (W, H)); i = 0; log = []
while True:
    ok, f = cap.read()
    if not ok: break
    for rng, roi, top, bot, start in PL:
        if i < start: continue
        x0, y0, x1, y1 = roi; sub = f[y0:y1, x0:x1]; hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
        m = sum(cv2.inRange(hsv, np.array(a), np.array(b)) for a, b in rng).clip(0, 255).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        if n < 2: continue
        c = 1 + int(np.argmax(st[1:, 4]))
        if st[c, 4] < 300: continue
        pts = np.column_stack(np.nonzero(lab == c))[:, ::-1].astype(np.float32)
        (cx, cy), (rw, rh), ang = cv2.minAreaRect(pts)
        rw, rh = max(rw, rh), min(rw, rh); ang = ((ang + 45) % 90) - 45
        col = np.median(sub[lab == c], axis=0)
        plate(f, (cx + x0, cy + y0), rw, rh, ang, col, top, bot)
        if i % 30 == 0: log.append((i, top, round(cx), round(cy), round(rw), round(rh), round(ang, 1)))
    out.write(f); i += 1
out.release()
import subprocess
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst + ".tmp.avi", "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", dst], check=True)
import os; os.remove(dst + ".tmp.avi")
for l in log: print(l)
