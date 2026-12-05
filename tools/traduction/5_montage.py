#!/usr/bin/env python3
"""Étape 5 — effacer les textes anglais, poser les textes français, appliquer le ralenti, encoder.

    python3 -I tools/traduction/5_montage.py <dossier>                 # rendu complet (~10–15 min en 1080p)
    python3 -I tools/traduction/5_montage.py <dossier> 150,975,1061    # TEST : images source traitées -> test.png

Entrées : video.mp4, info.json, ocr.json, words.json, words_fr.json, timemap_frames.json, config.json (optionnel)
Sortie  : video_fr_silent.mp4 (H.264 crf 15, preset slow, tune animation)

config.json (toutes les clés sont optionnelles ; coordonnées en pixels source) :
{
  "emojis":   [["mot", "😔"], ...]              // emoji au-dessus du sous-titre contenant ce mot (ordre du script)
  "caption":  {"band": [y_min, y_max],          // centres verticaux possibles des sous-titres EN
               "default_y": 1335,               // hauteur des sous-titres FR si aucun EN détecté
               "fixed": true,                   // sous-titres FR toujours à default_y (immobiles), sinon suivent l'EN
               "max_words": 3, "max_chars": 18, "size": 92, "stroke": 8, "font": "Montserrat-Black.ttf",
               "fallback_x_max": 1080},         // limite droite de la zone de secours (protège un filigrane)
  "erase":    [{"frames": [910, 930], "roi": [150, 450, 195, 495]}],  // zones à effacer en plus (lettre ratée par l'OCR)
  "protect":  ["tiktok", "@"],                  // textes OCR à ne JAMAIS effacer (filigrane du créateur)
  "bubbles":  [{"frames": [141, 175], "roi": [x0, y0, x1, y1], "text": "JAMAIS EN EHPAD"}],
  "titles":   {"start_frame": 970, "region": [x0, y0, x1, y1],
               "items": [{"color": "yellow", "lines": ["TENIR TA", "PROMESSE"]},
                         {"color": "blue",   "lines": ["PROTÉGER TA", "FAMILLE"]}]},
  "buttons":  {"from_frame": 1090, "items": [{"en": "NAME HIM", "fr": "DÉNONCER"}]},  // texte blanc sur pastille colorée
  "plaques":  {"from_frame": 990, "items": [{"en": "HOME", "fr": "MAISON"}, {"en": "CARE", "fr": "EHPAD"}]}
}
"""
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from captions import caption, emoji, get_font

D = sys.argv[1]
info = json.load(open(f"{D}/info.json"))
W, H, FPS, NSRC = info["width"], info["height"], info["fps"], info["frames"]
K = W / 1080  # every pixel size below is tuned for 1080 px wide sources
cfg = json.load(open(f"{D}/config.json")) if os.path.exists(f"{D}/config.json") else {}
CC = {"band": [0.55 * H, 0.85 * H], "default_y": 0.695 * H, "max_words": 3, "max_chars": 18, "size": 92,
      "stroke": 8, "font": "Montserrat-Black.ttf", "fallback_x_max": W, **cfg.get("caption", {})}
PROTECT = [p if p[:1] in "=^" else p.lower() for p in cfg.get("protect", [])]  # "=Text" exact / "^Text" substring, case-sensitive
TITLE_FONT = "Montserrat-Black.ttf"
odd = lambda x: max(int(x) | 1, 3)

ocr = {int(k): v for k, v in json.load(open(f"{D}/ocr.json")).items()}
en_words = json.load(open(f"{D}/words.json"))
vmap = json.load(open(f"{D}/timemap_frames.json"))
fr_words = json.load(open(f"{D}/words_fr.json"))
_fw = []  # French spacing: "toi ?" / "prévenu :" — glue lone punctuation to the previous word (non-breaking space)
for w in fr_words:
    if _fw and not any(c.isalnum() for c in w[2]): _fw[-1] = [_fw[-1][0], w[1], _fw[-1][2] + "\u00a0" + w[2]]
    else: _fw.append(list(w))
fr_words = _fw

# ---------------------------------------------------------------- English captions
def protected(b): return any(b[4].strip() == p[1:] if p[0] == "=" else p[1:] in b[4] if p[0] == "^" else p in b[4].lower() for p in PROTECT)
_BTN = {t for it in cfg.get("buttons", {}).get("items", []) for t in ([it["en"]] if isinstance(it["en"], str) else it["en"])}
def is_cap(b):  # button labels are drawn scenery handled by buttons(), never captions
    return (CC["band"][0] <= (b[1] + b[3]) / 2 <= CC["band"][1] and b[3] - b[1] >= 0.026 * H and not protected(b)
            and b[4].strip() not in _BTN)
cap_boxes = {k: [b for b in v if is_cap(b)] for k, v in ocr.items()}
# OCR sometimes drops the first word of a caption that stays on screen ("it home?" -> "home?"): keep the wider box
for k in sorted(cap_boxes):
    prev = cap_boxes.get(k - 3, [])
    cap_boxes[k] = [next((p for p in prev if p[4].endswith(b[4]) and p[2] - p[0] > b[2] - b[0] and p[0] <= b[2] and b[0] <= p[2]), b)
                    for b in cap_boxes[k]]
wm_boxes = {k: [b for b in v if protected(b)] for k, v in ocr.items()}
def en_visible(t): return any(a - 0.05 <= t <= b + 0.6 for a, b, _ in en_words)

def caption_boxes(s):
    a = (s // 3) * 3; bx = []
    for j in (a - 3, a, a + 3): bx += cap_boxes.get(j, [])
    if bx or not en_visible(s / FPS): return bx, False
    for d in range(6, 31, 3):  # OCR missed this frame: borrow the neighbours' boxes, widened sideways only
        near = cap_boxes.get(a - d, []) + cap_boxes.get(a + d, [])
        if near:
            return [[max(min(b[0] for b in near) - 60 * K, 0), min(b[1] for b in near) - 10 * K,
                     min(max(b[2] for b in near) + 60 * K, CC["fallback_x_max"]), max(b[3] for b in near) + 10 * K]], True
    return [[0.11 * W, CC["band"][0], min(0.89 * W, CC["fallback_x_max"]), CC["band"][1]]], True

def watermark_boxes(s):
    a = (s // 3) * 3
    for d in range(0, 46, 3):
        out = wm_boxes.get(a - d, []) + wm_boxes.get(a + d, [])
        if out: return out
    return []

# Small non-caption texts (phone UI labels, signs). OCR often loses one when the caption crosses it,
# so a label that vanishes is carried on for up to 5 samples, moved like the labels still visible.
def _small(k): return {b[4]: [float(x) for x in b[:4]] for b in ocr.get(k, []) if b[3] - b[1] < 0.026 * H and not is_cap(b)}
SMALL, _prev, _age = {}, {}, {}
for _k in sorted(ocr):
    cur = _small(_k); shared = [t for t in cur if t in _prev]
    ctr = lambda b: np.array([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2])
    if len(shared) >= 2:  # similarity transform (zoom + pan) estimated from the labels still visible
        P = np.array([ctr(_prev[t]) for t in shared]); C = np.array([ctr(cur[t]) for t in shared])
        dp = np.linalg.norm(P - P.mean(0), axis=1).sum(); dc = np.linalg.norm(C - C.mean(0), axis=1).sum()
        sc = dc / dp if dp > 1 else 1.0; tr = C.mean(0) - sc * P.mean(0)
    elif shared:
        sc, tr = 1.0, ctr(cur[shared[0]]) - ctr(_prev[shared[0]])
    else:
        sc, tr = 1.0, np.zeros(2)
    for t, b in _prev.items():
        if t not in cur and _age.get(t, 0) < 5:
            c = sc * ctr(b) + tr; hw, hh = (b[2] - b[0]) / 2 * sc, (b[3] - b[1]) / 2 * sc
            cur[t] = [c[0] - hw, c[1] - hh, c[0] + hw, c[1] + hh]; _age[t] = _age.get(t, 0) + 1
    for t in cur:
        if t in _small(_k): _age[t] = 0
    SMALL[_k] = cur; _prev = cur

def small_text_boxes(s):
    """Small scene texts at frame s, position interpolated between the two surrounding OCR samples."""
    a = (s // 3) * 3; r = (s - a) / 3
    A, B = SMALL.get(a, {}), SMALL.get(a + 3, {})
    out = [[A[t][i] + (B[t][i] - A[t][i]) * r for i in range(4)] if t in B else A[t] for t in A]
    return out + [B[t] for t in B if t not in A]

LAST_MASK, CLEAN = {}, None
def erase_captions(f, s):
    bx, fallback = caption_boxes(s)
    if not bx: return None
    y0 = int(max(min(b[1] for b in bx) - 60 * K, 0)); y1 = int(min(max(b[3] for b in bx) + 60 * K, H))
    roi = f[y0:y1]
    white = ((roi.min(2) > 200) & (roi.max(2).astype(int) - roi.min(2) < 40)).astype(np.uint8) * 255
    mask = np.zeros_like(white); p = int(14 * K); px = p + CC.get("pad_x", 0)  # pad_x: OCR often drops a short first word ("a")
    for b in bx:
        xa, xb = int(max(b[0] - px, 0)), int(min(b[2] + px, W)); ya, yb = int(max(b[1] - p - y0, 0)), int(min(b[3] + p - y0, y1 - y0))
        mask[ya:yb, xa:xb] = white[ya:yb, xa:xb]
    # big solid white shapes crossed by the caption (clock face, paper) are scenery, not letters: keep them
    n_, lab_, st_, _ = cv2.connectedComponentsWithStats(mask)
    ch = np.median([b[3] - b[1] for b in bx])
    for c in range(1, n_ if not CC.get("keep_solid") is False else 1):  # "keep_solid": false = bold letters on low-res sources
        x, y, w, h, a = st_[c]
        if (a > 0.35 * ch * ch and a > 0.55 * w * h) or (w > 1.5 * ch and h < 0.35 * ch): mask[lab_ == c] = 0  # + thin lines
    for it in cfg.get("erase", []):  # manual zones: {"frames": [a, b], "roi": [x0, y0, x1, y1]} (letters OCR missed)
        if it["frames"][0] <= s <= it["frames"][1]:
            x0_, ya_, x1_, yb_ = it["roi"]; ya_, yb_ = max(ya_ - y0, 0), max(yb_ - y0, 0)
            mask[ya_:yb_, x0_:x1_] = white[ya_:yb_, x0_:x1_]
    if CC.get("near_black"):  # letters = white hugging a near-black outline; lamps / paper only have grey edges
        nb = (roi.max(2) < CC["near_black"]).astype(np.uint8) * 255
        mask &= cv2.dilate(nb, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (odd(12 * K),) * 2))
    if CC.get("outline"):  # low-res sources: the caption's dark outline is blurred wide, erase it too
        k = odd(CC["outline"] * K); box = np.zeros_like(mask)
        for b in bx:
            box[int(max(b[1] - p - y0, 0)):int(min(b[3] + p - y0, y1 - y0)), int(max(b[0] - px, 0)):int(min(b[2] + px, W))] = 255
        for it in cfg.get("erase", []):
            if it["frames"][0] <= s <= it["frames"][1]:
                x0_, ya_, x1_, yb_ = it["roi"]; box[max(ya_ - y0, 0):max(yb_ - y0, 0), x0_:x1_] = 255
        mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) & box
    if fallback:  # only white strokes hugging a dark outline
        mask &= cv2.dilate((roi.max(2) < 60).astype(np.uint8) * 255, np.ones((odd(7 * K),) * 2, np.uint8))
    if not mask.any(): return None
    # small scene labels crossed by the caption: their letters are bright blobs lying wholly inside the
    # label's box; caption strokes spill out of it. Keep the former, erase the latter.
    keep = np.zeros_like(mask)
    sboxes = [b for b in small_text_boxes(s) if b[3] + 4 * K > y0 and b[1] - 4 * K < y1]
    if sboxes:
        bright = ((roi.min(2) > 150) & (roi.max(2).astype(int) - roi.min(2) < 60)).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(bright)
        for b in sboxes:
            bx0, by0, bx1, by1 = b[0] - 4 * K, b[1] - 4 * K - y0, b[2] + 4 * K, b[3] + 4 * K - y0
            for c in range(1, n):
                x, y, w, h, _ = st[c]
                if x >= bx0 and y >= by0 and x + w <= bx1 and y + h <= by1:
                    keep[lab == c] = 255
        mask[keep > 0] = 0
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (odd(15 * K),) * 2))
    if keep.any():
        mask[cv2.dilate(keep, np.ones((odd(3 * K),) * 2, np.uint8)) > 0] = 0
    for b in watermark_boxes(s):  # never touch the creator's watermark
        mask[int(max(b[1] - 6 * K - y0, 0)):int(max(b[3] + 6 * K - y0, 0)), int(max(b[0] - 6 * K, 0)):int(b[2] + 6 * K)] = 0
    LAST_MASK["y0"], LAST_MASK["m"] = y0, mask.copy()  # read by 2b_effacer_temporel.py
    if CLEAN is not None:  # captions already removed from video_clean.mp4 (temporal fill): just keep the labels logic
        f[y0:y1] = CLEAN[y0:y1]
    else:
        f[y0:y1] = cv2.inpaint(roi, mask, int(9 * K) or 3, cv2.INPAINT_TELEA)
    restore_labels(f, s, bx)
    return float(np.median([(b[1] + b[3]) / 2 for b in bx]))

# Labels crossed by a caption are restored from their last clean appearance (frames are processed in order).
PATCH = {}
def _overlap(a, b, pad=0):
    return not (a[2] + pad < b[0] or b[2] + pad < a[0] or a[3] + pad < b[1] or b[3] + pad < a[1])
def restore_labels(f, s, cap_bx):
    a = (s // 3) * 3; r = (s - a) / 3
    A, B = SMALL.get(a, {}), SMALL.get(a + 3, {})
    for t in set(A) | set(B):
        box = [A[t][i] + (B[t][i] - A[t][i]) * r for i in range(4)] if t in A and t in B else (A.get(t) or B.get(t))
        x0, y0, x1, y1 = [int(round(v)) for v in box]
        x0, y0 = max(x0 - int(4 * K), 0), max(y0 - int(4 * K), 0); x1, y1 = min(x1 + int(4 * K), W), min(y1 + int(4 * K), H)
        if x1 - x0 < 4 or y1 - y0 < 4: continue
        if not any(_overlap((x0, y0, x1, y1), c, 10 * K) for c in cap_bx):
            PATCH[t] = f[y0:y1, x0:x1].copy()  # clean: remember it
        elif t in PATCH:
            p = cv2.resize(PATCH[t], (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
            ramp = np.minimum.outer(np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1]),
                                    np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]))
            al = np.clip(ramp / max(2 * K, 1), 0, 1)[..., None]  # feathered edges
            f[y0:y1, x0:x1] = (p * al + f[y0:y1, x0:x1] * (1 - al)).astype(np.uint8)

# ---------------------------------------------------------------- speech bubbles
def bubbles(f, s):
    for bc in cfg.get("bubbles", []):
        if not bc["frames"][0] <= s <= bc["frames"][1]: continue
        x0, y0, x1, y1 = bc["roi"]; roi = f[y0:y1, x0:x1]
        white = (roi.min(2) > 225).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(white)
        if n < 2: continue
        k = 1 + np.argmax(st[1:, 4]); comp = (lab == k).astype(np.uint8) * 255
        filled = np.zeros_like(comp)  # bubble silhouette with the letters' holes filled
        cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(filled, cnts, -1, 255, thickness=-1)
        inner = cv2.erode(filled, np.ones((odd(9 * K),) * 2, np.uint8))
        dark = ((roi.max(2) < 150) & (inner > 0)).astype(np.uint8) * 255
        ys, xs = np.nonzero(dark)
        if len(xs) < 20: continue
        tx0, ty0, tx1, ty1 = xs.min(), ys.min(), xs.max(), ys.max()
        wipe = cv2.dilate(dark, np.ones((5, 5), np.uint8)) & inner
        roi[wipe > 0] = np.median(roi[(comp > 0) & (inner > 0)], axis=0)
        text = bc["text"]; cap_h = ty1 - ty0 + 1
        fnt = get_font(TITLE_FONT, cap_h / 0.73); l, t, r, b = fnt.getbbox(text); tw = r - l
        if tw > (tx1 - tx0) * 1.02:
            fnt = get_font(TITLE_FONT, cap_h / 0.73 * (tx1 - tx0) * 1.02 / tw); l, t, r, b = fnt.getbbox(text); tw = r - l
        im = Image.fromarray(cv2.cvtColor(roi, cv2.COLOR_BGR2RGB))
        ImageDraw.Draw(im).text(((tx0 + tx1) / 2 - tw / 2 - l, (ty0 + ty1) / 2 - (b + t) / 2), text, font=fnt,
                                fill=tuple(bc.get("color", (20, 20, 24))))
        roi[:] = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------------------------------------------------------------- overlay titles (fixed on screen)
COLOR_TESTS = {
    "yellow": lambda r, g, b: (r > 200) & (g > 165) & (b < 150) & (r - b > 70),
    "blue":   lambda r, g, b: (b > 200) & (b - r > 25) & (g > 170),
    "red":    lambda r, g, b: (r > 180) & (r - g > 80) & (r - b > 80),
    "green":  lambda r, g, b: (g > 160) & (g - r > 50) & (g - b > 40),
    "white":  lambda r, g, b: (r > 225) & (g > 225) & (b > 225),
}
TC = cfg.get("titles")
if TC:
    rd0 = cv2.VideoCapture(f"{D}/video.mp4"); rd0.set(cv2.CAP_PROP_POS_FRAMES, NSRC - 1); _, FINAL = rd0.read()
    rx0, ry0, rx1, ry1 = TC["region"]
    region = np.zeros(FINAL.shape[:2], bool); region[ry0:ry1, rx0:rx1] = True
    bch, gch, rch = [FINAL[..., i].astype(int) for i in range(3)]
    TM = []
    for it in TC["items"]:
        m8 = ((COLOR_TESTS[it["color"]](rch, gch, bch)) & region).astype(np.uint8) * 255
        ys, xs = np.nonzero(m8)
        near = cv2.dilate(m8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (odd(17 * K),) * 2))
        outline = (FINAL.max(2) < 120) & (near > 0) & region
        outline[:max(ys.min() - int(7 * K), 0)] = False  # keep scene lines just above the titles
        core = (m8 > 0) | outline
        full = cv2.dilate(core.astype(np.uint8) * 255, np.ones((5, 5), np.uint8)); full[:max(ys.min() - int(7 * K), 0)] = 0
        TM.append(dict(fill=m8 > 0, full=full, box=(xs.min(), ys.min(), xs.max(), ys.max()), lines=it["lines"],
                       color=np.median(FINAL[m8 > 0], axis=0)[::-1].astype(int).tolist()))
    top = min(t["box"][1] for t in TM)
    TMASK = cv2.dilate(np.maximum.reduce([t["full"] for t in TM]), np.ones((7, 7), np.uint8)); TMASK[:max(top - int(7 * K), 0)] = 0
    TMASK_WIDE = cv2.dilate(TMASK, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (odd(21 * K),) * 2))
    lim = np.zeros_like(TMASK)
    for t in TM:
        x0, y0, x1, y1 = t["box"]; lim[max(y0 - int(12 * K), 0):y1 + int(12 * K), max(x0 - int(18 * K), 0):x1 + int(8 * K)] = 255
    TMASK_WIDE &= lim
    FILLS = np.logical_or.reduce([t["fill"] for t in TM])
    OUTLINE_RGB = (34, 34, 46)

    def render_title(lines, fill, box):
        x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0; squeeze = 0.86
        line_h = bh / len(lines) * 0.80; fnt = get_font(TITLE_FONT, line_h / 0.73)
        widest = max(fnt.getlength(l) for l in lines)
        fnt = get_font(TITLE_FONT, line_h / 0.73 * min(1.0, bw * 1.08 / (widest * squeeze)))
        pad = 30; Wd = int(bw * 1.3 / squeeze) + pad * 2; Hd = int(bh * 1.25) + pad * 2
        im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im); step = bh / len(lines)
        sw = max(int(6 * K), 2)
        for i, ln in enumerate(lines):
            l, t, r, b = fnt.getbbox(ln); x = Wd / 2 - (r - l) / 2 - l; y = pad + step * i + step / 2 - (b + t) / 2 + bh * 0.12
            d.text((x + 3 * K, y + 5 * K), ln, font=fnt, fill=OUTLINE_RGB + (255,), stroke_width=sw + 1, stroke_fill=OUTLINE_RGB + (255,))
            d.text((x, y), ln, font=fnt, fill=tuple(fill) + (255,), stroke_width=sw, stroke_fill=OUTLINE_RGB + (255,))
        im = im.resize((int(Wd * squeeze), Hd), Image.LANCZOS)
        return im, ((x0 + x1) / 2 - im.width / 2, y0 + bh / 2 - im.height / 2)
    TITLES = [render_title(t["lines"], t["color"], t["box"]) for t in TM]

def titles(f, s):
    if not TC or s < TC["start_frame"]: return None  # start exactly where the titles appear (avoid false positives)
    F = f.astype(np.float32); T = FINAL.astype(np.float32)
    A = cv2.inpaint(f, TMASK, int(9 * K) or 3, cv2.INPAINT_TELEA).astype(np.float32)
    dT = (T - A)[FILLS]; dF = (F - A)[FILLS]
    alpha = float(np.clip((dF * dT).sum() / max((dT * dT).sum(), 1e-6), 0, 1))  # least-squares opacity
    if alpha < 0.012: return None
    if alpha < 0.9:  # fading in (and often slightly scaling): rebuild the background over a wider area
        band = f[ry0:ry1].max(2) < 175  # door frames etc. = columns dark over the whole band
        cols = np.convolve((band.mean(0) > 0.85).astype(float), np.ones(21), "same") > 0
        m = TMASK_WIDE.copy(); m[:, cols] = TMASK[:, cols]
        f[:] = cv2.inpaint(f, m, 5, cv2.INPAINT_NS)
    else:
        f[:] = A.astype(np.uint8)
    return alpha

# ---------------------------------------------------------------- small moving signs (tracked from OCR)
PC = cfg.get("plaques")
def make_track(word, start):
    words = [w.upper() for w in (word if isinstance(word, list) else [word])]  # OCR spelling variants (£800 -> E800, {800)
    pts = sorted((k, b) for k, v in ocr.items() for b in v if b[4].upper() in words and k >= start)
    if not pts: return lambda s: None
    ks = np.array([k for k, _ in pts], float); bs = np.array([b[:4] for _, b in pts], float)
    def box(s):
        if s < start or s > ks[-1] + 4: return None  # sign gone (OCR reads 1 frame in 3)
        if s <= ks[0]:  # entering the frame: extrapolate backwards with the first measured velocity
            if len(ks) < 2: return bs[0]
            k2 = min(2, len(ks) - 1); return bs[0] + (bs[k2] - bs[0]) / (ks[k2] - ks[0]) * (s - ks[0])
        return np.array([np.interp(s, ks, bs[:, i]) for i in range(4)])
    return box
PLAQUES = [(it["fr"], make_track(it["en"], PC["from_frame"])) for it in PC["items"]] if PC else []

def plaques(f, s):
    for fr, track in PLAQUES:
        b = track(s)
        if b is None: continue
        x0, y0, x1, y1 = [int(round(v)) for v in b]
        if x1 < 0 or x0 >= W: continue
        ex0, ey0, ex1, ey1 = max(x0 - 3, 0), max(y0 - 3, 0), min(x1 + 3, W), min(y1 + 3, H)
        if ex1 - ex0 < 6: continue
        roi = f[ey0:ey1, ex0:ex1]; lum = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY).astype(int)
        m = (lum < np.percentile(lum, 80) - 35).astype(np.uint8) * 255
        if not m.any(): continue
        rgb = tuple(int(c) for c in np.median(roi[m > 0], axis=0)[::-1])
        ys, _ = np.nonzero(m); cap_h = ys.max() - ys.min() + 1
        roi[:] = cv2.inpaint(roi, cv2.dilate(m, np.ones((3, 3), np.uint8)), 3, cv2.INPAINT_TELEA)
        fnt = get_font(TITLE_FONT, cap_h / 0.73); sp = cap_h * 0.18
        ws = [fnt.getlength(c) for c in fr]; tw = sum(ws) + sp * (len(fr) - 1); target = (x1 - x0) * 1.12
        if tw > target:
            fnt = get_font(TITLE_FONT, cap_h / 0.73 * target / tw); ws = [fnt.getlength(c) for c in fr]
            sp *= target / tw; tw = sum(ws) + sp * (len(fr) - 1)
        im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
        l, t, r, bb = fnt.getbbox("H"); x = (x0 + x1) / 2 - tw / 2
        for c, w in zip(fr, ws):
            d.text((x, (y0 + y1) / 2 - (bb + t) / 2), c, font=fnt, fill=rgb); x += w + sp
        f[:] = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------------------------------------------------------------- buttons (white text on a coloured pill, tracked from OCR)
BC = cfg.get("buttons")
BUTTONS = [(it["fr"], make_track(it["en"], it.get("from", BC["from_frame"]))) for it in BC["items"]] if BC else []
def buttons(f, s):
    for fr, track in BUTTONS:
        b = track(s)
        if b is None: continue
        x0, y0, x1, y1 = [int(round(v)) for v in b]; pad = max(int(3 * K), 2)
        ex0, ey0, ex1, ey1 = max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, W), min(y1 + pad, H)
        if ex1 - ex0 < 6 or ey1 - ey0 < 4: continue
        roi = f[ey0:ey1, ex0:ex1]
        col = np.median(roi.reshape(-1, 3), axis=0)  # the pill is a flat colour
        lum = roi.max(2).astype(int); c = np.percentile(lum, 99) - col.max()  # letter contrast (low while fading in)
        if c < 25: continue  # no letters visible yet
        text = lum - col.max() > max(8, 0.4 * c)
        alpha = float(np.clip((c - 22) / 50, 0, 1))  # fade-in: draw the new label as transparent as the old one
        roi[:] = col.astype(np.uint8)  # repaint the pill under the old letters
        cap_h = (y1 - y0) * 0.62; fnt = get_font(TITLE_FONT, cap_h / 0.73)
        l, t, r, bb = fnt.getbbox(fr); tw = r - l; target = (x1 - x0) * 1.02
        if tw > target: fnt = get_font(TITLE_FONT, cap_h / 0.73 * target / tw); l, t, r, bb = fnt.getbbox(fr); tw = r - l
        im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
        d.text(((x0 + x1) / 2 - tw / 2 - l, (y0 + y1) / 2 - (bb + t) / 2), fr, font=fnt, fill=(255, 255, 255))
        f[:] = (cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR) * alpha + f * (1 - alpha)).astype(np.uint8) if alpha < 0.98 else cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------------------------------------------------------------- per source frame
def process(f, s):
    f = f.copy()
    cap_y = erase_captions(f, s)
    bubbles(f, s)
    alpha = titles(f, s)
    plaques(f, s)
    buttons(f, s)
    img = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA")
    if alpha:
        for im, (x, y) in TITLES:
            layer = im.copy(); layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
            img.alpha_composite(layer, (int(x), int(y)))
    return img, cap_y

def chunks(words, maxw, maxc):
    out, cur = [], []
    for w in words:
        if cur and len(" ".join(x[2] for x in cur + [w])) > maxc: out.append(cur); cur = []
        cur.append(w)
        if len(cur) >= maxw or w[2][-1:] in ".,?!…»:;": out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        end = out[i + 1][0][0] if i + 1 < len(out) else c[-1][1] + 0.8
        if end - c[-1][1] > 0.6: end = c[-1][1] + 0.35  # hide during long pauses
        res.append((c[0][0] - 0.03, end, " ".join(x[2] for x in c)))
    return res
CAPS = chunks(fr_words, CC["max_words"], CC["max_chars"])
# Emojis above some captions: config "emojis": [["mot", "😔"], ...] in script order; each pair goes on the first
# caption chunk (after the previous one) containing that word. Size "emoji_size" (110 px at 1080 wide).
import re as _re
_nw = lambda t: _re.sub(r"[^\w']", "", t.lower())
EMO, _k = {}, 0
for _w, _e in cfg.get("emojis", []):
    while _k < len(CAPS) and _nw(_w) not in [_nw(x) for x in CAPS[_k][2].split()]: _k += 1
    if _k == len(CAPS): print("emoji non placé (mot introuvable) :", _w, _e); break
    EMO[_k] = _e; _k += 1

if __name__ == "__main__":
    rd = cv2.VideoCapture(f"{D}/video.mp4"); state = {"i": -1, "f": None}
    _cl = f"{D}/video_clean.mp4" if os.path.exists(f"{D}/video_clean.mp4") else None  # from 2b_effacer_temporel.py
    rc = cv2.VideoCapture(_cl) if _cl else None
    if _cl: print("source nettoyée :", _cl)
    def get(s):
        global CLEAN
        if s < state["i"]:
            rd.set(cv2.CAP_PROP_POS_FRAMES, s)
            if rc: rc.set(cv2.CAP_PROP_POS_FRAMES, s)
            state["i"] = s - 1
        while state["i"] < s:
            ok, fr = rd.read(); state["i"] += 1
            if ok: state["f"] = fr
            if rc:
                ok2, fc = rc.read()
                if ok2: state["c"] = fc
        CLEAN = state.get("c") if rc else None
        return state["f"]
    if len(sys.argv) > 2:  # test mode
        ims = [np.asarray(process(get(s), s)[0].convert("RGB").resize((360, int(360 * H / W)))) for s in map(int, sys.argv[2].split(","))]
        Image.fromarray(np.hstack(ims)).save(f"{D}/test.png"); print("->", f"{D}/test.png"); sys.exit()
    ow, oh = (W, H) if W >= 1080 else (1080, int(round(1080 * H / W / 2)) * 2)  # small sources: upscale once, captions drawn sharp
    sc = ow / W
    PEEK = [int(x) for x in os.environ.get("PEEK", "").split(",") if x]  # PEEK=120,300 : only these output frames -> peek.png
    enc = None if PEEK else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-tune", "animation",
                            "-pix_fmt", "yuv420p", f"{D}/video_fr_silent.mp4"], stdin=subprocess.PIPE)
    cache, cap_imgs, last_y = {}, {}, CC["default_y"]
    if any(cap_boxes.get(k) for k in range(NSRC - 10, NSRC)): CAPS[-1] = (CAPS[-1][0], len(vmap) / FPS + 1, CAPS[-1][2])  # EN shows its last caption to the end: so do we
    shots = []
    for j, v in enumerate(vmap):
        if PEEK and j not in PEEK: continue
        s = min(int(round(v * FPS)), NSRC - 1)
        if s not in cache: cache.clear(); cache[s] = process(get(s), s)
        img, cy = cache[s]; img = img.copy()
        if sc != 1: img = img.resize((ow, oh), Image.LANCZOS)
        if cy: last_y = cy
        t = j / FPS
        for k, (c0, c1, text) in enumerate(CAPS):
            if c0 <= t < c1:
                if text not in cap_imgs:
                    cap_imgs[text] = caption(text, CC["size"], CC["stroke"], CC["font"], scale=ow / 1080)
                ci = cap_imgs[text]; y = (CC["default_y"] if CC.get("fixed") else min(max(last_y, CC["band"][0]), CC["band"][1])) * sc
                img.alpha_composite(ci, ((ow - ci.width) // 2, int(y - ci.height / 2)))
                if k in EMO:  # pop-in: 0.6 -> 1.12 -> 1.0 over 0.25 s, then still
                    u = (t - c0) / 0.25
                    z = 1.0 if u >= 1 else (0.6 + 0.52 * u / 0.6 if u < 0.6 else 1.12 - 0.12 * (u - 0.6) / 0.4)
                    key = (EMO[k], round(z, 2))
                    if key not in cap_imgs: cap_imgs[key] = emoji(EMO[k], cfg.get("emoji_size", 110) * z * ow / 1080)
                    ei = cap_imgs[key]; ey = y - ci.height / 2 + 0.25 * ci.height - cfg.get("emoji_size", 110) * ow / 1080 * 0.62
                    img.alpha_composite(ei, ((ow - ei.width) // 2, int(ey - ei.height / 2)))
                break
        if PEEK: shots.append(np.asarray(img.convert("RGB").resize((360, int(360 * oh / ow))))); continue
        enc.stdin.write(img.convert("RGB").tobytes())
        if j % 150 == 0: print("image", j, "/", len(vmap), flush=True)
    if PEEK: Image.fromarray(np.hstack(shots)).save(f"{D}/peek.png"); print("->", f"{D}/peek.png"); sys.exit()
    enc.stdin.close(); enc.wait(); print("video_fr_silent.mp4 OK")
