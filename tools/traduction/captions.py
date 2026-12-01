"""Sous-titres TikTok : blanc, contour sombre épais, ombre douce. Taille/contour en px pour une largeur de 1080."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "fonts")
_cache = {}


def font_path(name):
    return name if os.path.isabs(name) else os.path.join(FONTS, name)


def get_font(name, size):
    key = (name, int(size))
    if key not in _cache:
        _cache[key] = ImageFont.truetype(font_path(name), max(int(size), 6))
    return _cache[key]


def caption(text, size=92, stroke=8, font="Montserrat-Black.ttf", scale=1.0):
    size, stroke = int(size * scale), max(int(round(stroke * scale)), 1)
    f = get_font(font, size); words = text.split(); gap = int(size * 0.26)
    widths = [f.getlength(w) for w in words]; tw = int(sum(widths) + gap * (len(words) - 1))
    asc, desc = f.getmetrics(); pad = int(40 * scale) + stroke
    layer = Image.new("RGBA", (tw + pad * 2, asc + desc + pad * 2), (0, 0, 0, 0))

    def draw(img, dy, fill, sw, sf):
        d = ImageDraw.Draw(img); x = pad
        for w, ww in zip(words, widths):
            d.text((x, pad + dy), w, font=f, fill=fill, stroke_width=sw, stroke_fill=sf); x += ww + gap

    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    draw(sh, int(6 * scale), (0, 0, 0, 150), stroke + 2, (0, 0, 0, 150))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * scale)))
    draw(layer, 0, (255, 255, 255, 255), stroke, (12, 12, 16, 255))
    return layer
