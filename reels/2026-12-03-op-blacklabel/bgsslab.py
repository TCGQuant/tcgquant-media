"""BGS 10 Black Label slab built from Grayson's own Black Label photo (OP01-016 Nami, Dec 3 2026):
swaps in the given card and rewrites the 3 description lines; keeps the Beckett logo, subgrades,
PRISTINE 10 and his cert number (same approach as the PSA slab)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

SRC = "/home/claude/newreels/slab/bgs_src.png"
CARD = (130, 384, 892, 1452)          # card window in the photo
TXT_X, LINES_Y = 280, (78, 107, 135)  # cap tops of the 3 label lines
CAP = 17                              # cap height in px
ERASE = (272, 72, 728, 157)
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
MAXW = 440

_base = None
def base():
    global _base
    if _base is None: _base = Image.open(SRC).convert("RGB")
    return _base

def _font():
    for sz in range(16, 40):
        f = ImageFont.truetype(FONT, sz)
        if f.getbbox("H")[3] - f.getbbox("H")[1] >= CAP: return f
    return ImageFont.truetype(FONT, 24)

def _gold(im):
    a = np.array(im).astype(int)[78:95, 280:560].reshape(-1, 3)
    t = a[a.sum(1) > 330]
    return tuple(int(v) for v in np.median(t, axis=0))

def build(card_img, line1, line2, line3, num=None):
    im = base().copy()
    gold = (238, 208, 150)
    # --- card ---
    x0, y0, x1, y1 = CARD; w, h = x1 - x0, y1 - y0
    card = card_img.convert("RGB").resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(0.8))
    im.paste(card, (x0, y0), m)
    # --- label text: paint over the old lines with the label's own dark texture, then write new ones ---
    a = np.array(im)
    ex0, ey0, ex1, ey1 = ERASE
    base_c = np.median(a[75:150, 600:720].reshape(-1, 3), axis=0)
    rng = np.random.default_rng(7)
    fill = np.clip(base_c + rng.normal(0, 3.2, (ey1 - ey0, ex1 - ex0, 1)), 0, 255).astype(np.uint8)
    a[ey0:ey1, ex0:ex1] = fill
    im = Image.fromarray(a)
    f = _font(); top = f.getbbox("H")[1]
    for t, y in zip((line1, line2, line3), LINES_Y):
        if not t: continue
        f2 = ImageFont.truetype(FONT, f.size * 3)
        tw = int(f2.getlength(t)) + 8
        tmp = Image.new("RGBA", (tw, f2.size + 36), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((2, 0), t, font=f2, fill=gold + (255,), stroke_width=1, stroke_fill=gold + (255,))
        tmp = tmp.resize((tmp.width // 3, tmp.height // 3), Image.LANCZOS)
        if tmp.width > MAXW: tmp = tmp.resize((MAXW, tmp.height), Image.LANCZOS)
        tmp = tmp.filter(ImageFilter.GaussianBlur(0.35))
        im.paste(tmp, (TXT_X, y - top), tmp)
    out = im.convert("RGBA")
    mk = Image.new("L", im.size, 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 18, fill=255)
    out.putalpha(mk)
    return out

if __name__ == "__main__":
    c = Image.open("/home/claude/newreels/cards/657401_hi.jpg")
    s = build(c, "2025 ONE PIECE", "CARRYING ON HIS WILL", "#OP13118 MONKEY.D.LUFFY RED MANGA")
    s.convert("RGB").save("/tmp/bgs_full.jpg", quality=92)
    s.convert("RGB").crop((0, 0, 1012, 420)).save("/tmp/bgs_top.jpg", quality=92)
