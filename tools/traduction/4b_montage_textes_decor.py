"""Video 4 FR: erase EN captions + in-scene EN text, redraw in French, smooth time-warp, mux."""
import json, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/tmp/claude-0/-home-user-claude-tik-tok/0b9b0a38-bc8f-5023-ada3-eb9153314d13/scratchpad")
from cap2 import caption

D = "/tmp/claude-0/-home-user-claude-tik-tok/0b9b0a38-bc8f-5023-ada3-eb9153314d13/scratchpad/v4"
VIDEO = f"{D}/video.mp4"
W, H, FPS, NSRC = 1080, 1920, 30, 1062
BLACK = "/home/user/claude-tik-tok/assets/fonts/Montserrat-Black.ttf"
fonts = {}
def font(sz):
    sz = max(int(sz), 6)
    if sz not in fonts: fonts[sz] = ImageFont.truetype(BLACK, sz)
    return fonts[sz]

ocr = {int(k): v for k, v in json.load(open(f"{D}/ocr.json")).items()}
en_words = json.load(open(f"{D}/words.json"))
vmap = json.load(open(f"{D}/timemap_frames.json"))
fr_words = json.load(open(f"{D}/words_fr.json"))

# ---------------------------------------------------------------- EN captions
def is_cap(b): return (b[1] + b[3]) / 2 > 1150 and b[3] - b[1] >= 50
cap_boxes = {k: [b for b in v if is_cap(b)] for k, v in ocr.items()}
def en_visible(t): return any(a - 0.05 <= t <= b + 0.6 for a, b, _ in en_words)

def caption_boxes(s):
    a = (s // 3) * 3; bx = []
    for j in (a - 3, a, a + 3): bx += cap_boxes.get(j, [])
    if bx or not en_visible(s / FPS): return bx, False
    for d in range(6, 31, 3):
        near = cap_boxes.get(a - d, []) + cap_boxes.get(a + d, [])
        if near:
            return [[min(b[0] for b in near) - 60, 1240, max(b[2] for b in near) + 60, 1440]], True
    return [[120, 1250, 960, 1430]], True

K15 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
def erase_captions(f, s):
    bx, fallback = caption_boxes(s)
    if not bx: return None
    y0 = max(min(b[1] for b in bx) - 60, 0); y1 = min(max(b[3] for b in bx) + 60, H)
    roi = f[y0:y1]
    white = ((roi.min(2) > 200) & (roi.max(2).astype(int) - roi.min(2) < 40)).astype(np.uint8) * 255
    mask = np.zeros_like(white)
    for b in bx:
        xa, xb = max(b[0] - 14, 0), min(b[2] + 14, W); ya, yb = max(b[1] - 14 - y0, 0), min(b[3] + 14 - y0, y1 - y0)
        mask[ya:yb, xa:xb] = white[ya:yb, xa:xb]
    if fallback:  # only white strokes hugging a black outline
        dark = cv2.dilate((roi.max(2) < 60).astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
        mask &= dark
    if mask.sum() == 0: return None
    mask = cv2.dilate(mask, K15, iterations=1)  # white fill + thick black outline
    f[y0:y1] = cv2.inpaint(roi, mask, 9, cv2.INPAINT_TELEA)
    return float(np.median([(b[1] + b[3]) / 2 for b in bx]))

# ---------------------------------------------------------------- speech bubble (frames 141-175)
def bubble(f, s):
    if not 141 <= s <= 175: return
    ox, oy = 100, 250; roi = f[250:650, 100:980]
    white = (roi.min(2) > 225).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(white)
    if n < 2: return
    k = 1 + np.argmax(st[1:, 4]); comp = (lab == k).astype(np.uint8) * 255
    filled = np.zeros_like(comp)  # bubble silhouette with the letters' holes filled
    cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(filled, cnts, -1, 255, thickness=-1)
    inner = cv2.erode(filled, np.ones((9, 9), np.uint8))
    dark = ((roi.max(2) < 150) & (inner > 0)).astype(np.uint8) * 255
    ys, xs = np.nonzero(dark)
    if len(xs) < 20: return
    tx0, ty0, tx1, ty1 = xs.min(), ys.min(), xs.max(), ys.max()
    # wipe the English text with the bubble's white, inside the bubble only
    wipe = cv2.dilate(dark, np.ones((5, 5), np.uint8)) & inner
    roi[wipe > 0] = np.median(roi[(comp > 0) & (inner > 0)], axis=0)
    # draw French text with the same cap height, centred on the old text
    text = "JAMAIS EN EHPAD"; cap_h = ty1 - ty0 + 1
    fnt = font(cap_h / 0.73)
    l, t, r, b = fnt.getbbox(text); tw = r - l
    maxw = (tx1 - tx0) * 1.02
    if tw > maxw: fnt = font(cap_h / 0.73 * maxw / tw); l, t, r, b = fnt.getbbox(text); tw = r - l
    im = Image.fromarray(cv2.cvtColor(roi, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    cx, cy = (tx0 + tx1) / 2, (ty0 + ty1) / 2
    d.text((cx - tw / 2 - l, cy - (b + t) / 2), text, font=fnt, fill=(20, 20, 24))
    roi[:] = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------------------------------------------------------------- final titles (overlay, fixed on screen)
cap_ = cv2.VideoCapture(VIDEO); cap_.set(cv2.CAP_PROP_POS_FRAMES, NSRC - 1); _, FINAL = cap_.read()
def title_masks(f):
    b, g, r = [f[..., i].astype(int) for i in range(3)]
    yellow = (r > 200) & (g > 165) & (b < 150) & (r - b > 70)
    blue = (b > 200) & (b - r > 25) & (g > 170)
    region = np.zeros(f.shape[:2], bool); region[300:480, 100:1060] = True
    yellow &= region; blue &= region
    out = {}
    for name, m in (("y", yellow), ("b", blue)):
        m8 = m.astype(np.uint8) * 255
        near = cv2.dilate(m8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
        outline = (f.max(2) < 120) & (near > 0) & region
        ys, xs = np.nonzero(m8)
        outline[:ys.min() - 7] = False  # the wall rail runs just above the titles: leave it alone
        core = (m8 > 0) | outline
        full = cv2.dilate(core.astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
        full[:ys.min() - 7] = 0
        out[name] = dict(fill=m8 > 0, core=core, full=full, box=(xs.min(), ys.min(), xs.max(), ys.max()),
                         color=np.median(f[m8 > 0], axis=0)[::-1].astype(int).tolist())
    return out
TM = title_masks(FINAL)
TMASK = cv2.dilate(np.maximum(TM["y"]["full"], TM["b"]["full"]), np.ones((7, 7), np.uint8))
TMASK[:min(TM["y"]["box"][1], TM["b"]["box"][1]) - 7] = 0
CORE = TM["y"]["core"] | TM["b"]["core"]
TMASK_WIDE = cv2.dilate(TMASK, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
_lim = np.zeros_like(TMASK)
for _k in ("y", "b"):
    _x0, _y0, _x1, _y1 = TM[_k]["box"]
    _lim[max(_y0 - 12, 0):_y1 + 12, max(_x0 - 18, 0):_x1 + 8] = 255
TMASK_WIDE &= _lim
OUTLINE_RGB = (34, 34, 46)

def render_title(lines, fill, box):
    x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
    line_h = bh / len(lines) * 0.80
    fnt = font(line_h / 0.73)
    widest = max(fnt.getlength(l) for l in lines)
    squeeze = 0.86
    scale = min(1.0, bw * 1.08 / (widest * squeeze))
    fnt = font(line_h / 0.73 * scale)
    pad = 30; Wd = int(bw * 1.3 / squeeze) + pad * 2; Hd = int(bh * 1.25) + pad * 2
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    step = bh / len(lines)
    for i, ln in enumerate(lines):
        l, t, r, b = fnt.getbbox(ln); tw = r - l
        x = Wd / 2 - tw / 2 - l; y = pad + step * i + step / 2 - (b + t) / 2 + bh * 0.12
        d.text((x + 3, y + 5), ln, font=fnt, fill=OUTLINE_RGB + (255,), stroke_width=7, stroke_fill=OUTLINE_RGB + (255,))
        d.text((x, y), ln, font=fnt, fill=tuple(fill) + (255,), stroke_width=6, stroke_fill=OUTLINE_RGB + (255,))
    im = im.resize((int(Wd * squeeze), Hd), Image.LANCZOS)
    return im, ((x0 + x1) / 2 - im.width / 2, y0 + bh / 2 - im.height / 2)

TITLE_Y = render_title(["TENIR TA", "PROMESSE"], TM["y"]["color"], TM["y"]["box"])
TITLE_B = render_title(["PROTÉGER TA", "FAMILLE"], TM["b"]["color"], TM["b"]["box"])
FINAL_BG = cv2.inpaint(FINAL, TMASK, 9, cv2.INPAINT_TELEA)
REF = np.abs(FINAL.astype(int) - FINAL_BG.astype(int)).sum(2)
FILLS = TM["y"]["fill"] | TM["b"]["fill"]

def titles(f, s):
    if s < 970: return None  # titles fade in at 973-976 only
    F = f.astype(np.float32); T = FINAL.astype(np.float32); Bw = FINAL_BG.astype(np.float32)
    A = cv2.inpaint(f, TMASK, 9, cv2.INPAINT_TELEA).astype(np.float32)  # rough background under the title
    dT = (T - A)[FILLS]; dF = (F - A)[FILLS]
    alpha = float(np.clip((dF * dT).sum() / max((dT * dT).sum(), 1e-6), 0, 1))  # least-squares title opacity
    if alpha < 0.012: return None
    if alpha < 0.9:
        # fade-in (title also scales slightly): rebuild the plain wall over a wider area
        # door frames = columns that stay dark/grey over the whole title band (letters never do)
        band = f[300:480].max(2) < 175
        cols = np.convolve((band.mean(0) > 0.85).astype(float), np.ones(21), "same") > 0
        m = TMASK_WIDE.copy(); m[:, cols] = TMASK[:, cols]
        f[:] = cv2.inpaint(f, m, 5, cv2.INPAINT_NS)
    else:
        f[:] = A.astype(np.uint8)
    return alpha

# ---------------------------------------------------------------- door plaques (move with the zoom-out)
def plaque_track(word):
    pts = sorted((k, b) for k, v in ocr.items() for b in v if b[4] == word and k >= 990)
    ks = np.array([k for k, _ in pts], float); bs = np.array([b[:4] for _, b in pts], float)
    def box(s):
        if s < 990: return None
        if s <= ks[0]:  # extrapolate backwards with the first measured velocity
            k2 = min(2, len(ks) - 1); vel = (bs[k2] - bs[0]) / (ks[k2] - ks[0])
            return bs[0] + vel * (s - ks[0])
        return np.array([np.interp(s, ks, bs[:, i]) for i in range(4)])
    return box
PLAQUES = [("HOME", "MAISON", plaque_track("HOME")), ("CARE", "EHPAD", plaque_track("CARE"))]

def plaques(f, s):
    for en, fr, track in PLAQUES:
        b = track(s)
        if b is None: continue
        x0, y0, x1, y1 = [int(round(v)) for v in b]
        if x1 < 0 or x0 >= W: continue
        ex0, ey0, ex1, ey1 = max(x0 - 3, 0), max(y0 - 3, 0), min(x1 + 3, W), min(y1 + 3, H)
        if ex1 - ex0 < 6: continue
        roi = f[ey0:ey1, ex0:ex1]
        lum = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY).astype(int)
        bg = np.percentile(lum, 80)
        m = (lum < bg - 35).astype(np.uint8) * 255
        if m.sum() == 0: continue
        txt_rgb = tuple(int(c) for c in np.median(roi[m > 0], axis=0)[::-1])
        ys, xs = np.nonzero(m); cap_h = ys.max() - ys.min() + 1
        m = cv2.dilate(m, np.ones((3, 3), np.uint8))
        roi[:] = cv2.inpaint(roi, m, 3, cv2.INPAINT_TELEA)
        # French word, letter-spaced, same cap height, fitted to the plaque text width
        fnt = font(cap_h / 0.73); spacing = cap_h * 0.18
        widths = [fnt.getlength(c) for c in fr]; tw = sum(widths) + spacing * (len(fr) - 1)
        target = (x1 - x0) * 1.12
        if tw > target:
            fnt = font(cap_h / 0.73 * target / tw); widths = [fnt.getlength(c) for c in fr]
            spacing *= target / tw; tw = sum(widths) + spacing * (len(fr) - 1)
        im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
        l, t, r, bb = fnt.getbbox("H"); cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
        x = cx - tw / 2
        for c, w in zip(fr, widths):
            d.text((x, cy - (bb + t) / 2), c, font=fnt, fill=txt_rgb); x += w + spacing
        f[:] = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------------------------------------------------------------- per-source-frame processing
def process(f, s):
    f = f.copy()
    cap_y = erase_captions(f, s)
    bubble(f, s)
    alpha = titles(f, s)
    plaques(f, s)
    img = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA")
    if alpha:
        for im, (x, y) in (TITLE_Y, TITLE_B):
            layer = im.copy(); layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
            img.alpha_composite(layer, (int(x), int(y)))
    return img, cap_y

# captions: up to 3 words / 18 chars, break after punctuation (like the original)
def chunks(words, maxw=3, maxc=18):
    out, cur = [], []
    for w in words:
        if cur and len(" ".join(x[2] for x in cur + [w])) > maxc:
            out.append(cur); cur = []
        cur.append(w)
        if len(cur) >= maxw or w[2][-1:] in ".,?!…»":
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        end = out[i + 1][0][0] if i + 1 < len(out) else c[-1][1] + 0.8
        if end - c[-1][1] > 0.6: end = c[-1][1] + 0.35  # hide during long pauses
        res.append((c[0][0] - 0.03, end, " ".join(x[2] for x in c)))
    return res
CAPS = chunks(fr_words)

if __name__ == "__main__":
    test = sys.argv[1] if len(sys.argv) > 1 else None
    rd = cv2.VideoCapture(VIDEO); cur_idx = -1; cur = None
    def get(s):
        global cur_idx, cur
        if s < cur_idx: rd.set(cv2.CAP_PROP_POS_FRAMES, s); cur_idx = s - 1
        while cur_idx < s:
            ok, fr = rd.read(); cur_idx += 1
            if ok: cur = fr
        return cur
    if test:  # python compose4.py 150,1000,1061 -> contact sheet of processed source frames
        ims = []
        for s in map(int, test.split(",")):
            img, _ = process(get(s), s); ims.append(np.asarray(img.convert("RGB").resize((360, 640))))
        Image.fromarray(np.hstack(ims)).save(f"{D}/test4.png"); sys.exit()
    out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
                            "-tune", "animation", "-pix_fmt", "yuv420p", f"{D}/video_fr_silent.mp4"], stdin=subprocess.PIPE)
    cache = {}; cap_imgs = {}; last_y = 1335.0
    for j, v in enumerate(vmap):
        s = min(int(round(v * FPS)), NSRC - 1)
        if s not in cache:
            cache.clear(); cache[s] = process(get(s), s)
        img, cy = cache[s]; img = img.copy()
        if cy: last_y = cy
        t = j / FPS
        for c0, c1, text in CAPS:
            if c0 <= t < c1:
                if text not in cap_imgs: cap_imgs[text] = caption(text)
                ci = cap_imgs[text]
                img.alpha_composite(ci, ((W - ci.width) // 2, int(min(max(last_y, 1250), 1420) - ci.height / 2)))
                break
        out.stdin.write(img.convert("RGB").tobytes())
        if j % 150 == 0: print("frame", j, "/", len(vmap), flush=True)
    out.stdin.close(); out.wait(); print("video done")
