from PIL import Image, ImageDraw, ImageFilter, ImageFont
FONT = "/home/user/claude-tik-tok/assets/fonts/Montserrat-Black.ttf"
_f = {}
def caption(text, size=92, stroke=8):
    if size not in _f: _f[size] = ImageFont.truetype(FONT, size)
    f = _f[size]; words = text.split(); gap = int(size * 0.26)
    widths = [f.getlength(w) for w in words]; tw = int(sum(widths) + gap * (len(words) - 1))
    asc, desc = f.getmetrics(); pad = 40
    layer = Image.new("RGBA", (tw + pad * 2, asc + desc + pad * 2), (0, 0, 0, 0))
    def draw(img, dx, dy, fill, sw, sf):
        d = ImageDraw.Draw(img); x = pad + dx
        for w, ww in zip(words, widths):
            d.text((x, pad + dy), w, font=f, fill=fill, stroke_width=sw, stroke_fill=sf); x += ww + gap
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0)); draw(sh, 0, 6, (0, 0, 0, 150), stroke + 2, (0, 0, 0, 150))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    draw(layer, 0, 0, (255, 255, 255, 255), stroke, (12, 12, 16, 255))
    return layer
