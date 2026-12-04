"""Moteur d'animation 2D : scènes SVG fonction du temps -> PNG (Chromium) -> vidéo avec voix, musique, sous-titres."""
import math, os, sys, json, subprocess, random, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))

def ease(x):
    x = max(0.0, min(1.0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)

def seg(t, a, b):
    """0 avant a, 1 après b, lissé entre"""
    return ease((t - a) / (b - a)) if b > a else float(t >= a)

def lerp(a, b, x): return a + (b - a) * x

def keys(t, kf):
    """interpole une liste [(temps, valeur), ...] (valeurs scalaires ou tuples)"""
    if t <= kf[0][0]: return kf[0][1]
    for (t0, v0), (t1, v1) in zip(kf, kf[1:]):
        if t <= t1:
            x = ease((t - t0) / (t1 - t0))
            return tuple(lerp(a, b, x) for a, b in zip(v0, v1)) if isinstance(v0, tuple) else lerp(v0, v1, x)
    return kf[-1][1]

def blink(t, offset=0.0, every=3.1):
    p = (t + offset) % every
    return max(0.0, 1 - abs(p - 0.08) / 0.08) if p < 0.16 else 0.0

class Voice:
    def __init__(self, path):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                             capture_output=True).stdout
        a = np.frombuffer(raw, np.int16).astype(float) / 32768
        e = np.sqrt(np.convolve(a ** 2, np.ones(640) / 640, 'same'))[::160]  # 100 Hz
        self.env = np.clip((20 * np.log10(e + 1e-6) + 42) / 24, 0, 1)
    def mouth(self, t):
        i = int(t * 100)
        if i < 0 or i >= len(self.env): return 0.0
        v = self.env[i]
        return float(v * (0.75 + 0.25 * math.sin(t * 37)))  # petite variation, pas de bouche figée

def camera(svg_body, cx, cy, z, rot=0):
    """centre (cx, cy) de la scène au milieu de l'écran, zoom z"""
    return (f'<g transform="translate({W/2} {H/2}) scale({z:.4f}) rotate({rot:.2f}) translate({-cx:.1f} {-cy:.1f})">'
            + svg_body + '</g>')

class Rain:
    def __init__(self, n=260, seed=3):
        r = random.Random(seed)
        self.d = [(r.uniform(-300, W + 300), r.uniform(0, H + 400), r.uniform(28, 70), r.uniform(1300, 2000)) for _ in range(n)]
    def svg(self, t, cx=540, cy=960, z=1.0):
        s = ''
        for x0, y0, l, v in self.d:
            y = (y0 + v * t) % (H + 400) - 200; x = x0 + 0.25 * (y - y0)
            x = (x + 300) % (W + 600) - 300
            s += f'<path d="M{x:.0f} {y:.0f} l{l*0.22:.0f} {l:.0f}" stroke="#c9d4ff" stroke-opacity=".5" stroke-width="2.5" stroke-linecap="round"/>'
        return s

def render(scenes, voice_path, words_path, music_path, out, workdir, xfade=0.0):
    """scenes : liste de (fonction(t_local)->svg, t_voix_debut, duree)"""
    from render import caption_chunks, render_caption, vignette  # tools/render.py
    from PIL import Image
    os.makedirs(workdir + '/svg', exist_ok=True); os.makedirs(workdir + '/png', exist_ok=True)
    for f in os.listdir(workdir + '/svg'): os.remove(os.path.join(workdir, 'svg', f))
    n = 0; timeline = []
    for fn, v0, d in scenes:
        for k in range(int(round(d * FPS))):
            tl = k / FPS
            body = fn(tl)
            open(f'{workdir}/svg/{n:05d}.svg', 'w').write(
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>')
            timeline.append(v0 + tl); n += 1
    subprocess.run(['node', os.path.join(HERE, 'render_all.js'), workdir + '/svg', workdir + '/png'], check=True)
    words = json.load(open(words_path)); caps = caption_chunks(words, 2)
    vig = vignette(); cap_imgs = {}
    silent = workdir + '/video.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
    for i, tv in enumerate(timeline):
        im = Image.open(f'{workdir}/png/{i:05d}.png').convert('RGB')
        arr = (np.asarray(im).astype(np.float32) * vig).clip(0, 255).astype(np.uint8)
        fr = Image.fromarray(arr).convert('RGBA')
        for c0, c1, text in caps:
            if c0 <= tv < c1:
                ci = cap_imgs.setdefault(text, render_caption(text))
                fr.alpha_composite(ci, ((W - ci.width) // 2, int(H * 0.62 - ci.height / 2)))
                break
        ff.stdin.write(fr.convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()
    # audio : morceaux de voix correspondant à chaque scène
    parts = []; filt = ''
    for j, (fn, v0, d) in enumerate(scenes):
        filt += f'[1:a]atrim={v0}:{v0+d},asetpts=PTS-STARTPTS[v{j}];'; parts.append(f'[v{j}]')
    total = sum(d for _, _, d in scenes)
    filt += ''.join(parts) + f'concat=n={len(parts)}:v=0:a=1[voice];'
    filt += f'[2:a]volume=0.32,afade=t=in:d=1,afade=t=out:st={total-1.5}:d=1.5[m];[voice]apad[vp];[vp][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1[a]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', voice_path, '-stream_loop', '-1', '-i', music_path,
                    '-filter_complex', filt, '-map', '0:v', '-map', '[a]', '-t', str(total), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', out], check=True)
    print('->', out)
