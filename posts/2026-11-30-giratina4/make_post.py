"""Nov 30 extra: Giratina V Alt Art (Lost Origin 186/196) BGS 10 Black Label sold for $195,200 at Goldin (record public sale).
What every grade of the same card is worth. Raw = TCG Quant market; graded tiers = TCG Quant graded prices; pops = TCG Quant (PSA Nov 23, CGC Nov 27, BGS Nov 23).
Locked card carousel layout (Nov 22 / Gengar)."""
import os, json
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import importlib.util as _u
_sp = _u.spec_from_file_location("tpl", "/home/claude/daily/2026-11-29/carousel/make_post.py"); T = _u.module_from_spec(_sp); _sp.loader.exec_module(T)
P = T.P
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); os.makedirs(OUT, exist_ok=True)
T.D = D
W, H = T.W, T.H; GREEN, WHITE, REDC, GOLD = T.GREEN, T.WHITE, T.REDC, T.GOLD
MUTED = (175, 186, 205); PID = 284137
RAW = 754.42; BL = 195200
TIERS = [  # label, price, colour, sub line
    ("RAW", 754.42, WHITE, "UNGRADED · TCG QUANT MARKET PRICE"),
    ("PSA 10", 2750.00, GREEN, "9,939 OF 24,731 PSA GRADED (40%)"),
    ("BGS 10 PRISTINE", 3400.00, GREEN, "94 OF 1,676 BGS GRADED"),
    ("BGS 10 BLACK LABEL", 195200.00, GOLD, "ONLY 10 OF 1,676 BGS GRADED · GOLDIN RECORD"),
]
TIERS_ALL = [  # recap chart keeps every grade (Grayson, Nov 30); only 4 get their own slide
    ("RAW", 754.42, WHITE), ("PSA 9", 798.93, WHITE), ("CGC 10", 1325.00, WHITE), ("PSA 10", 2750.00, GREEN),
    ("CGC PRISTINE 10", 3345.31, GREEN), ("BGS 10 PRISTINE", 3400.00, GREEN), ("BGS 10 BLACK LABEL", 195200.00, GOLD)]
src = lambda pid: Image.open(os.path.join(D, "src", f"m_{pid}.jpg")).convert("RGB")

def slide(t):
    label, price, col, sub = t
    img = T.bg(PID, 0.62); T.fade(img, 820, 235)
    p = T.card(PID, 900); T.place(img, p, (W - p.width) / 2, 42)
    T.colored_line(img, 975, [("GIRATINA V ALT ART · ", WHITE, 0), (label, col if col != WHITE else GOLD, 0)], 84)
    P.shadow_text(img, (None, 1068), T.money(price), P.anton(150), col, slant=0.15, stroke=2, blur=10, dy=6)
    sf = P.anton(42)
    while sf.getlength(sub) > 980: sf = P.anton(sf.size - 2)
    P.shadow_text(img, (None, 1222), sub, sf, col if col != WHITE else MUTED, slant=0.15, stroke=1)
    P.logo(img, H - 70)
    return img.convert("RGB")

def cover():
    """single-card cover in the Raw vs PSA 10 reel style (Grayson, Nov 30)"""
    img = T.bg(PID, 0.85); P.rays(img, W / 2, 420, 34)
    p = T.card(PID, 930); T.place(img, p, (W - p.width) / 2, 28)
    T.fade(img, 800, 235)
    y = 975
    y = P.line_parts(img, y, [("RAW vs", False), ("BLACK LABEL", True)], 118) + 6
    size = 112; f = P.anton(size); aw = 96; gap = 26
    w1, w2 = f.getlength("$754.42"), f.getlength("$195,200") + size * 0.18
    x = (W - (w1 + aw + w2 + 2 * gap)) / 2
    _, h = P.shadow_text(img, (x, y), "$754.42", f, WHITE, stroke=2); x += w1 + gap
    d = ImageDraw.Draw(img); cy = y + h * 0.55     # drawn arrow: the condensed font has no arrow glyph
    d.polygon([(x, cy - 12), (x + aw - 44, cy - 12), (x + aw - 44, cy - 34), (x + aw, cy), (x + aw - 44, cy + 34), (x + aw - 44, cy + 12), (x, cy + 12)], fill=GREEN)
    x += aw + gap
    P.shadow_text(img, (x, y), "$195,200", f, GREEN, slant=0.18, stroke=2)
    P.logo(img, H - 70)
    return img.convert("RGB")

def cover_b():
    """alternative cover (Grayson asked for a 'this card just sold for $195k' version)"""
    img = T.bg(PID, 0.85); P.rays(img, W / 2, 420, 34)
    p = T.card(PID, 930); T.place(img, p, (W - p.width) / 2, 28)
    T.fade(img, 800, 235)
    y = 975
    y = P.line_parts(img, y, [("THIS CARD JUST", False)], 118) + 6
    y = P.line_parts(img, y, [("SOLD FOR", False), ("$195,200", True)], 118) + 12
    P.shadow_text(img, (None, y), "BGS 10 BLACK LABEL · A RAW COPY IS $754", P.anton(46), GOLD, slant=0.15, blur=6, dy=3)
    P.logo(img, H - 70)
    return img.convert("RGB")

def recap():
    img = T.bg(PID, 0.5); T.fade(img, 120, 235)
    P.shadow_text(img, (None, 70), "ONE CARD, EVERY GRADE", P.anton(84), WHITE, slant=0.15, blur=8, dy=4); d = ImageDraw.Draw(img, "RGBA")
    y0, rh = 200, 104; mx = max(t[1] for t in TIERS_ALL)
    import math
    for i, (label, price, col) in enumerate(TIERS_ALL):
        y = y0 + i * rh
        d.text((60, y + 14), label, font=P.anton(44), fill=WHITE)
        frac = math.log10(price / 500) / math.log10(mx / 500)       # log scale so the lower tiers stay visible
        x0, x1 = 440, 440 + int(330 * max(0.05, frac))
        d.rounded_rectangle((x0, y + 18, x1, y + 66), 12, fill=(col if col != WHITE else (120, 132, 156)) + (255,))
        tx = T.money(price).replace('.00', ''); f = P.anton(44)
        d.text((x1 + 16, y + 14), tx, font=f, fill=GOLD if price == BL else WHITE)
    y = y0 + len(TIERS_ALL) * rh + 50
    y = P.line_parts(img, y, [("BLACK LABEL =", False), (f"{BL / RAW:.0f}X RAW", True)], 110) + 18
    P.shadow_text(img, (None, y), f"AND {BL / 2750:.0f}X A PSA 10", P.anton(64), GOLD, slant=0.15, blur=6, dy=3); y += 100
    P.shadow_text(img, (None, y), "BAR LENGTHS ON A LOG SCALE", P.anton(30), MUTED, slant=0.15, blur=6, dy=3)
    P.logo(img, H - 70)
    return img.convert("RGB")

if __name__ == "__main__":
    cover_b().save(os.path.join(OUT, "00-alt.jpg"), quality=93)
    slides = [cover_b()]   # alt cover chosen for posting (Nov 30) + [slide(t) for t in TIERS] + [recap()]
    slides.append(Image.open("/home/claude/tcgquant-media/posts/2026-11-23-drops/06-data.jpg").convert("RGB"))
    names = [f"{i:02d}.jpg" for i in range(len(slides) - 1)] + [f"{len(slides) - 1:02d}-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    for i, s in enumerate(slides):   # TikTok 9:16 versions
        im = src(PID); art = im.crop((int(im.width * 0.1), int(im.height * 0.12), int(im.width * 0.9), int(im.height * 0.6)))
        sc = max(W / art.width, 1920 / art.height); art = art.resize((int(art.width * sc) + 2, int(art.height * sc) + 2), Image.LANCZOS)
        art = art.crop(((art.width - W) // 2, (art.height - 1920) // 2, (art.width - W) // 2 + W, (art.height - 1920) // 2 + 1920)).filter(ImageFilter.GaussianBlur(14))
        art = ImageEnhance.Brightness(art).enhance(0.6)
        m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
        for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
        art.paste(s, (0, (1920 - H) // 2), m); art.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (5 * 370 + 10, 2 * 460 + 10), (24, 24, 24))
    for i, s in enumerate(slides): sh.paste(s.resize((360, 450)), ((i % 5) * 370, (i // 5) * 460))
    sh.save(os.path.join(D, "overview.jpg"), quality=88)
