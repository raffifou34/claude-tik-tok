#!/usr/bin/env python3
"""Assemble a vertical "moral dilemma" TikTok from stills + voiceover.

Usage:
    python3 tools/render.py projects/<name>            # -> projects/<name>/out.mp4

Project folder layout:
    shots.json      shot list (see SKILL.md for the schema)
    voice.mp3|wav   narration
    music.mp3       (optional) background music
    words.json      (optional) [[start, end, "word"], ...]; auto-generated with
                    faster-whisper when missing
    img/            shot images (any size, ideally 1080x1920 or larger)
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "assets/fonts/Montserrat-ExtraBold.ttf")


def ease(t):  # smooth ease-in-out
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


# ---------------------------------------------------------------- words
def load_words(proj, voice, lang):
    p = os.path.join(proj, "words.json")
    if os.path.exists(p):
        return json.load(open(p))
    from faster_whisper import WhisperModel
    wav = os.path.join(proj, ".voice16k.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice, "-ac", "1", "-ar", "16000", wav], check=True)
    a = np.frombuffer(wave.open(wav).readframes(10**9), np.int16).astype(np.float32) / 32768
    segs, _ = WhisperModel("small", compute_type="int8").transcribe(a, word_timestamps=True, language=lang)
    words = [[round(w.start, 3), round(w.end, 3), w.word.strip()] for s in segs for w in s.words]
    json.dump(words, open(p, "w"), ensure_ascii=False, indent=0)
    return words


def caption_chunks(words, max_words=2, max_chars=16):
    """Group words like the reference videos: 2 words max, break after punctuation."""
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        text = " ".join(x[2] for x in cur)
        if len(cur) >= max_words or w[2][-1:] in ".,?!…:;»" or len(text) >= max_chars:
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    out = []
    for i, c in enumerate(chunks):
        start = c[0][0]
        end = chunks[i + 1][0][0] if i + 1 < len(chunks) else c[-1][1] + 0.6
        out.append((start, end, " ".join(x[2] for x in c)))
    return out


# ---------------------------------------------------------------- drawing
_font_cache = {}


def font(size):
    if size not in _font_cache:
        _font_cache[size] = ImageFont.truetype(FONT, size)
    return _font_cache[size]


def render_caption(text, size=96):
    f = font(size)
    words = text.split()
    gap = int(size * 0.24)
    widths = [f.getlength(w) for w in words]
    tw = int(sum(widths) + gap * (len(words) - 1))
    asc, desc = f.getmetrics()
    pad = 40
    layer = Image.new("RGBA", (tw + pad * 2, asc + desc + pad * 2), (0, 0, 0, 0))

    def draw(d, dx, dy, fill, stroke):
        x = pad + dx
        for w, ww in zip(words, widths):
            d.text((x, pad + dy), w, font=f, fill=fill, stroke_width=stroke[0], stroke_fill=stroke[1])
            x += ww + gap

    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    draw(ImageDraw.Draw(sh), 3, 6, (0, 0, 0, 210), (7, (0, 0, 0, 210)))  # soft drop shadow
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    draw(ImageDraw.Draw(layer), 0, 0, (255, 255, 255, 255), (3, (25, 25, 35, 255)))
    return layer


_img_cache = {}


def load_img(proj, name, w=W, h=H):
    key = (name, w, h)
    if key not in _img_cache:
        im = Image.open(os.path.join(proj, "img", name)).convert("RGB")
        # cover-fit at 1.25x so camera moves never show borders
        s = max(w / im.width, h / im.height) * 1.25
        _img_cache[key] = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return _img_cache[key]


MOVES = {  # (zoom_start, zoom_end, (cx0, cy0), (cx1, cy1)) - centre in 0..1
    "push_in":    (1.0, 1.18, (.5, .5), (.5, .5)),
    "push_in_fast": (1.0, 1.35, (.5, .5), (.5, .5)),
    "pull_out":   (1.2, 1.0, (.5, .5), (.5, .5)),
    "pan_left":   (1.1, 1.1, (.62, .5), (.38, .5)),
    "pan_right":  (1.1, 1.1, (.38, .5), (.62, .5)),
    "tilt_up":    (1.1, 1.1, (.5, .62), (.5, .38)),
    "tilt_down":  (1.1, 1.1, (.5, .38), (.5, .62)),
    "static":     (1.04, 1.06, (.5, .5), (.5, .5)),
}


def camera_frame(src, move, t, w=W, h=H, focus=None):
    z0, z1, c0, c1 = MOVES.get(move, MOVES["push_in"])
    e = ease(t)
    z = z0 + (z1 - z0) * e
    if focus:  # push toward a point of interest
        c0, c1 = (.5, .5), tuple(focus)
    cx = c0[0] + (c1[0] - c0[0]) * e
    cy = c0[1] + (c1[1] - c0[1]) * e
    # src was cover-fitted at 1.25x the output, so zoom 1.0 = window of w*1.25 x h*1.25 source px
    vw, vh = w * 1.25 / z, h * 1.25 / z
    vw, vh = min(vw, src.width), min(vh, src.height)
    x = min(max(cx * src.width - vw / 2, 0), src.width - vw)
    y = min(max(cy * src.height - vh / 2, 0), src.height - vh)
    return src.resize((w, h), Image.BILINEAR, box=(x, y, x + vw, y + vh))


def shot_frame(proj, shot, t):
    if "split" in shot:  # two stacked halves: the dilemma choice
        top = camera_frame(load_img(proj, shot["split"][0], W, H // 2), shot.get("move", "static"), t, W, H // 2)
        bot = camera_frame(load_img(proj, shot["split"][1], W, H // 2), shot.get("move", "static"), t, W, H // 2)
        fr = Image.new("RGB", (W, H)); fr.paste(top, (0, 0)); fr.paste(bot, (0, H // 2))
        ImageDraw.Draw(fr).rectangle((0, H // 2 - 3, W, H // 2 + 3), fill=(245, 245, 245))
        return fr
    fr = camera_frame(load_img(proj, shot["image"]), shot.get("move", "push_in"), t, focus=shot.get("focus"))
    if shot.get("desaturate"):
        g = fr.convert("L").convert("RGB")
        fr = Image.blend(fr, g, shot["desaturate"])
    return fr


def vignette():
    y, x = np.ogrid[-1:1:H * 1j, -1:1:W * 1j]
    v = 1 - 0.38 * np.clip((x**2 * 0.9 + y**2 * 0.6) - 0.15, 0, 1)
    return v[..., None].astype(np.float32)


# ---------------------------------------------------------------- main
def main(proj):
    cfg = json.load(open(os.path.join(proj, "shots.json")))
    voice = next(os.path.join(proj, f) for f in ("voice.mp3", "voice.wav") if os.path.exists(os.path.join(proj, f)))
    words = load_words(proj, voice, cfg.get("language", "fr"))
    caps = caption_chunks(words, cfg.get("caption_words", 2))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", voice]).decode()) + cfg.get("tail", 1.2)
    shots = cfg["shots"]
    # shots carry "start" (seconds) or "at_word" (index in words.json); end = next start
    for s in shots:
        if "at_word" in s:
            s["start"] = words[s["at_word"]][0] - 0.15
    shots[0]["start"] = 0
    for i, s in enumerate(shots):
        s["end"] = shots[i + 1]["start"] if i + 1 < len(shots) else dur
    xf = cfg.get("crossfade", 0.35)
    cap_y = cfg.get("caption_y", 0.62)
    cap_imgs = {}
    vig = vignette()

    out = os.path.join(proj, "out.mp4")
    silent = os.path.join(proj, ".video.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                           "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    n = int(dur * FPS)
    for fi in range(n):
        t = fi / FPS
        i = max(k for k, s in enumerate(shots) if s["start"] <= t)
        s = shots[i]
        # each shot's camera move spans its duration (+ crossfade overlap)
        frame = shot_frame(proj, s, (t - s["start"]) / max(s["end"] - s["start"] + xf, 0.1))
        if i + 1 < len(shots) and t > shots[i + 1]["start"] - xf and shots[i + 1].get("transition", "fade") == "fade":
            nx = shots[i + 1]
            a = ease((t - (nx["start"] - xf)) / xf)
            frame = Image.blend(frame, shot_frame(proj, nx, 0), a)
        arr = np.asarray(frame).astype(np.float32) * vig
        frame = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert("RGBA")
        for (c0, c1, text) in caps:
            if c0 <= t < c1:
                if text not in cap_imgs:
                    cap_imgs[text] = render_caption(text)
                ci = cap_imgs[text]
                frame.alpha_composite(ci, ((W - ci.width) // 2, int(H * cap_y - ci.height / 2)))
                break
        ff.stdin.write(frame.convert("RGB").tobytes())
        if fi % 150 == 0:
            print(f"  frame {fi}/{n}", flush=True)
    ff.stdin.close(); ff.wait()

    music = os.path.join(proj, "music.mp3")
    if os.path.exists(music):
        mv = cfg.get("music_volume", 0.35)
        filt = (f"[1:a]volume={mv},afade=t=in:d=1.5,afade=t=out:st={dur-2}:d=2[m];"
                f"[2:a]apad[v];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1[a]")
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", silent, "-stream_loop", "-1", "-i", music, "-i", voice,
               "-filter_complex", filt, "-map", "0:v", "-map", "[a]", "-t", str(dur)]
    else:
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", voice, "-filter_complex",
               "[1:a]apad,loudnorm=I=-14:TP=-1[a]", "-map", "0:v", "-map", "[a]", "-t", str(dur)]
    subprocess.run(cmd + ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out], check=True)
    os.remove(silent)
    print("done ->", out)


if __name__ == "__main__":
    main(sys.argv[1])
