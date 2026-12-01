"""Erase burned-in English captions, add French captions, mux French voice + original music."""
import json, subprocess, sys
import cv2, numpy as np
from PIL import Image
sys.path.insert(0, "/home/user/claude-tik-tok/tools")
import render

S = sys.argv[1]
P = f"{S}/fr"
VIDEO = f"{S}/an/v1/video.mp4"
W, H, FPS = 1080, 1920, 30

ocr = {int(k): v for k, v in json.load(open(f"{P}/ocr.json")).items()}
words = json.load(open(f"{P}/words_fr.json"))
caps = render.caption_chunks(words, 2)

cap = cv2.VideoCapture(VIDEO); frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
N = len(frames); src_dur = N / FPS
voice_end = words[-1][1]
total = round(voice_end + 1.8, 2)
SLOW_FROM = 36.8
k = min((total - SLOW_FROM) / (src_dur - SLOW_FROM), 1.5)


def src_index(t):
    st = t if t < SLOW_FROM else SLOW_FROM + (t - SLOW_FROM) / k
    return min(int(st * FPS), N - 1)


def in_band(b):
    return 630 <= (b[1] + b[3]) / 2 <= 750 and b[3] - b[1] >= 30 and abs((b[0] + b[2]) / 2 - 288) < 130 \
        and not any(s in b[4].lower() for s in ("tok", "oddly", "logical", "@"))


cap_boxes = {k: [b for b in v if in_band(b)] for k, v in ocr.items()}
wm_boxes = {k: [b for b in v if any(s in b[4].lower() for s in ("tok", "oddly", "logical", "@"))] for k, v in ocr.items()}
en_words = json.load(open(f"{S}/an/v1/words.json"))


def en_caption_visible(t):
    return any(w0 - 0.05 <= t <= w1 + 0.7 for w0, w1, _ in en_words)


def boxes_for(i):
    a = (i // 3) * 3
    bx = []
    for j in (a - 3, a, a + 3):
        bx += cap_boxes.get(j, [])
    if bx or not en_caption_visible(i / FPS):
        return bx
    # OCR missed: union of the nearest detected caption boxes before/after, widened
    near = []
    for d in range(6, 31, 3):
        near += cap_boxes.get(a - d, []) + cap_boxes.get(a + d, [])
        if near: break
    if not near:
        near = [[110, 650, 466, 730, "", 0]]
    x0 = min(b[0] for b in near) - 40; x1 = max(b[2] for b in near) + 40
    return [[max(x0, 40), 645, min(x1, 400), 738, "fallback", 0]]


def wm_for(i):
    a = (i // 3) * 3
    out = []
    for d in range(0, 46, 3):  # nearest watermark sighting (it sits still for long stretches)
        out = wm_boxes.get(a - d, []) + wm_boxes.get(a + d, [])
        if out: return out
    return out


kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
clean_cache = {}


def clean(i):
    if i in clean_cache: return clean_cache[i]
    f = frames[i]; bx = boxes_for(i)
    if not bx:
        clean_cache[i] = (f, None); return clean_cache[i]
    mask = np.zeros(f.shape[:2], np.uint8)
    hsv_min = f.min(2); hsv_max = f.max(2)
    bright = ((hsv_min > 175) & (hsv_max.astype(int) - hsv_min < 45)).astype(np.uint8) * 255
    ys = []
    for x0, y0, x1, y1, *_ in bx:
        x0, y0 = max(x0 - 8, 0), max(y0 - 8, 0); x1, y1 = min(x1 + 8, f.shape[1]), min(y1 + 8, f.shape[0])
        mask[y0:y1, x0:x1] = bright[y0:y1, x0:x1]
        ys.append((y0 + y1) / 2)
    # text-like only: bright pixels that sit next to the dark drop shadow
    dark = (f.max(2) < 110).astype(np.uint8) * 255
    near_dark = cv2.dilate(dark, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    if any(b[4] == "fallback" for b in bx):
        mask &= near_dark
    mask = cv2.dilate(mask, kernel, iterations=1)
    for x0, y0, x1, y1, *_ in wm_for(i):  # never touch the creator watermark
        mask[max(y0 - 6, 0):y1 + 6, max(x0 - 6, 0):x1 + 6] = 0
    out = cv2.inpaint(f, mask, 7, cv2.INPAINT_TELEA)
    # soften the shadow halo left around the text
    soft = cv2.GaussianBlur(cv2.dilate(mask, kernel, iterations=2), (0, 0), 6)[..., None] / 255.0
    out = (out * (1 - soft * 0.5) + cv2.GaussianBlur(out, (0, 0), 5) * soft * 0.5).astype(np.uint8)
    clean_cache[i] = (out, float(np.median(ys)) / f.shape[0])
    return clean_cache[i]


if len(sys.argv) > 2:  # test mode: python compose.py S 51,204,...
    ims = [cv2.resize(np.vstack([frames[int(x)], clean(int(x))[0]]), (230, 818)) for x in sys.argv[2].split(",")]
    cv2.imwrite(f"{P}/test_clean.png", np.hstack(ims)); sys.exit()

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                       "-pix_fmt", "yuv420p", f"{P}/video_fr_silent.mp4"], stdin=subprocess.PIPE)
cap_imgs = {}; last_y = 0.62
n = int(total * FPS)
for fi in range(n):
    t = fi / FPS
    f, ypos = clean(src_index(t))
    if ypos is not None: last_y = ypos
    img = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).resize((W, H), Image.LANCZOS).convert("RGBA")
    for c0, c1, text in caps:
        if c0 <= t < c1:
            if text not in cap_imgs: cap_imgs[text] = render.render_caption(text)
            ci = cap_imgs[text]
            y = min(max(last_y, 0.12), 0.85)
            img.alpha_composite(ci, ((W - ci.width) // 2, int(H * y - ci.height / 2)))
            break
    ff.stdin.write(img.convert("RGB").tobytes())
    if fi % 300 == 0: print("frame", fi, "/", n, flush=True)
ff.stdin.close(); ff.wait()

# audio: voice level matched to original narration, music stretched to the new length
mtempo = src_dur / total
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{P}/video_fr_silent.mp4", "-i", f"{P}/voice_fr.wav",
                "-i", f"{P}/music.wav", "-filter_complex",
                f"[1:a]loudnorm=I=-16:TP=-2,apad[v];[2:a]atempo={mtempo:.4f},afade=t=out:st={total-1.5}:d=1.5[m];"
                f"[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]",
                "-map", "0:v", "-map", "[a]", "-t", str(total), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                f"{P}/pere_87_ans_FR.mp4"], check=True)
print("done", total, "k", round(k, 2))
