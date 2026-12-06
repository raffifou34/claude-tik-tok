"""Post-traitement « look originales » : vignette légère + flou des bords + léger voile, upscale 1080x1920.
python3 post.py in.png out.png   |  python3 post.py DIR_IN DIR_OUT   [--halo] [--nuit] [--pluie] [--grain]
(sans grain par défaut : les originales n'en ont pas et il alourdit la vidéo)"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
_cache = {}
def masks(w, h):
    if (w, h) in _cache: return _cache[(w, h)]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = (x / w - 0.5) * 2, (y / h - 0.5) * 2
    r = np.sqrt((nx * 1.0) ** 2 + (ny * 0.82) ** 2)
    vig = np.clip((r - 0.62) / 0.7, 0, 1) ** 1.6          # assombrissement
    blur = np.clip((r - 0.68) / 0.5, 0, 1) ** 1.4            # flou des bords
    _cache[(w, h)] = (vig[..., None], blur[..., None])
    return _cache[(w, h)]
def post(src, dst, pluie=False, halo=False, nuit=False, grain=False, seed=0):
    im = Image.open(src).convert('RGB').resize((1080, 1920), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    b = np.asarray(im.filter(ImageFilter.GaussianBlur(9))).astype(np.float32)
    if halo:   # halo doux autour des sources très claires (lampadaires, fenêtres)
        lum = a.mean(axis=2)
        m = (np.clip((lum - 215) / 30, 0, 1) * np.clip((a[..., 0] - a[..., 2] - 20) / 20, 0, 1))[..., None] * a
        g = np.asarray(Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.GaussianBlur(40))).astype(np.float32)
        a = np.clip(a + g * 1.6, 0, 255)
        b = np.clip(b + g * 1.6, 0, 255)
    vig, bl = masks(1080, 1920)
    o = a * (1 - bl) + b * bl
    dark = np.array([38, 34, 46], np.float32)
    o = o * (1 - 0.5 * vig) + dark * 0.5 * vig
    # léger voile / désaturation (les originales sont un peu « laiteuses »)
    g = o.mean(axis=2, keepdims=True)
    o = o * 0.93 + g * 0.07
    if grain:
        rng0 = np.random.default_rng(seed + 99)
        o = o + rng0.normal(0, 2.2, o.shape[:2])[..., None]
    if nuit:
        o = o * np.array([0.86, 0.86, 1.0], np.float32)
    im2 = Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
    if pluie:   # fins traits blancs obliques, renouvelés à chaque image
        from PIL import ImageDraw
        lay = Image.new('L', im2.size, 0); d = ImageDraw.Draw(lay)
        rng = np.random.default_rng(seed)
        for _ in range(140):
            x, y = rng.uniform(-100, 1080), rng.uniform(-100, 1920); L = rng.uniform(25, 60)
            d.line([(x, y), (x + L * 0.12, y + L)], fill=int(rng.uniform(70, 140)), width=2)
        im2 = Image.composite(Image.new('RGB', im2.size, (225, 228, 245)), im2, lay)
    im2.save(dst, quality=95)
if __name__ == '__main__':
    a, b = sys.argv[1], sys.argv[2]
    opt = dict(pluie='--pluie' in sys.argv, halo='--halo' in sys.argv, nuit='--nuit' in sys.argv, grain='--grain' in sys.argv)
    if os.path.isdir(a):
        os.makedirs(b, exist_ok=True)
        for i, f in enumerate(sorted(os.listdir(a))):
            if f.endswith('.png'): post(os.path.join(a, f), os.path.join(b, f), seed=i, **opt)
    else: post(a, b, **opt)
