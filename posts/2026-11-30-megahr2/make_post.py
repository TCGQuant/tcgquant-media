"""Nov 30: PSA stopped grading English Mega Hyper Rares on Nov 25, 2026. What raw prices did next.
Raw = TCGplayer market price (Near Mint), Nov 24 vs Nov 30 2026. PSA pop = TCG Quant, as of Nov 23 2026.
Built on the locked card carousel template (Nov 22 / Gengar layout)."""
import os, sys, json
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import importlib.util as _u
_sp = _u.spec_from_file_location("tpl", "/home/claude/daily/2026-11-29/carousel/make_post.py"); T = _u.module_from_spec(_sp); _sp.loader.exec_module(T)
P = T.P
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); os.makedirs(OUT, exist_ok=True)
T.D = D   # template helpers read src/m_{pid}.jpg from this folder
W, H = T.W, T.H; GREEN, WHITE, REDC, GOLD = T.GREEN, T.WHITE, T.REDC, T.GOLD
MUTED = (175, 186, 205)

CARDS = [  # short name, pid, set, number, Nov 24, Nov 30, PSA 10 pop, PSA graded
    ("MEGA DRAGONITE EX", 676107, "ASCENDED HEROES", "295/217", 134.93, 122.89, 1007, 5812),
    ("MEGA GRENINJA EX", 693518, "CHAOS RISING", "122/086", 111.87, 104.74, 851, 3890),
    ("MEGA GARDEVOIR EX", 654526, "MEGA EVOLUTION", "187/132", 140.64, 132.44, 2010, 9394),
    ("MEGA LUCARIO EX", 654527, "MEGA EVOLUTION", "188/132", 177.86, 169.08, 2881, 11298),
    ("MEGA CHARIZARD X EX", 662185, "PHANTASMAL FLAMES", "130/094", 178.86, 171.70, 2130, 21703),
    ("MEGA ZYGARDE EX", 684339, "PERFECT ORDER", "124/088", 81.32, 81.84, 1236, 5002),
    ("MEGA CHARIZARD Y EX", 676106, "ASCENDED HEROES", "294/217", 201.52, 204.20, 1733, 9047),
    ("MEGA RAYQUAZA EX", 728062, "DELTA REIGN", "141/103", 204.86, 208.70, 67, 85),
    ("MEGA DARKRAI EX", 704877, "PITCH BLACK", "120/084", 115.32, 124.81, 282, 1297),
]
SOLD_BEFORE, SOLD_AFTER = 145, 502   # all 9 cards, TCGplayer NM sales Nov 20-23 vs Nov 26-29
src = lambda pid: Image.open(os.path.join(D, "src", f"m_{pid}.jpg")).convert("RGB")
pct = lambda a, b: (b / a - 1) * 100
from PIL import ImageOps
def bg(pid, bright):
    """this carousel only (Grayson, Nov 30): deep-blue background so the gold cards stand out"""
    b = T.bg(pid, 1.0).convert("L"); b = ImageEnhance.Contrast(b).enhance(1.3)
    out = ImageOps.colorize(b, (6, 12, 44), (70, 120, 235)).convert("RGBA")
    return ImageEnhance.Brightness(out).enhance(bright / 0.62 * 0.8)

def slide(c):
    name, pid, setn, num, before, now, g10, tot = c
    ch = pct(before, now); col = GREEN if ch >= 0 else REDC
    img = bg(pid, 0.62); T.fade(img, 820, 235)
    p = T.card(pid, 900); T.place(img, p, (W - p.width) / 2, 42)
    P.shadow_text(img, (52, 44), f"{ch:+.1f}%", P.anton(110), col, slant=0.18, stroke=2)
    T.colored_line(img, 975, [(name, WHITE, 0)], 84)
    P.shadow_text(img, (None, 1068), T.money(now), P.anton(150), col, slant=0.15, stroke=2, blur=10, dy=6)
    sf = P.anton(42); sub = f"NOV 24: {T.money(before)} · {setn} {num}"
    while sf.getlength(sub) > 980: sf = P.anton(sf.size - 2)
    P.shadow_text(img, (None, 1222), sub, sf, col, slant=0.15, stroke=1)
    P.logo(img, H - 70)
    return img.convert("RGB")

def cover():
    a, b = CARDS[3], CARDS[7]   # Mega Lucario + Mega Rayquaza (Grayson, Nov 30)
    img = bg(a[1], 0.85); P.rays(img, W / 2, 400, 34)
    pa, pb = T.card(a[1], 840), T.card(b[1], 840)
    T.place(img, pb, W - pb.width + 40, 40, rot=-4)
    T.place(img, pa, -40, 30, rot=4)
    T.fade(img, 760, 235)
    y = 945
    y = P.line_parts(img, y, [("PSA STOPPED", False), ("GRADING", True)], 128) + 4
    y = P.line_parts(img, y, [("THESE.", False), ("NOW WHAT?", True)], 128) + 10
    P.shadow_text(img, (None, y), "RAW PRICES OF ALL 9 MEGA HYPER RARES, NOV 24 VS NOV 30", P.anton(42), GREEN, slant=0.15, blur=6, dy=3)
    P.logo(img, H - 70)
    return img.convert("RGB")

def summary():
    """recap slide: same background treatment, the 9 cards as a strip, 2 headline numbers"""
    img = bg(CARDS[7][1], 0.5); T.fade(img, 500, 235)
    tw = 196; x0 = (W - (5 * tw + 4 * 14)) / 2
    for i, c in enumerate(CARDS):
        r, k = divmod(i, 5); p = T.card(c[1], int(tw * 1.395))
        xx = x0 + k * (tw + 14) + (0 if r == 0 else (tw + 14) / 2); yy = 50 + r * 300
        T.place(img, p, xx, yy)
        ch = pct(c[4], c[5]); f = P.anton(40); t = f"{ch:+.1f}%"
        P.shadow_text(img, (xx + tw / 2 - f.getlength(t) / 2, yy + 278 - 56), t, f, GREEN if ch >= 0 else REDC, stroke=2)
    down = sum(1 for c in CARDS if c[5] < c[4])
    y = 690
    y = P.line_parts(img, y, [(f"{down} OF 9", False), ("WENT DOWN", True)], 120) + 18
    P.shadow_text(img, (None, y), "RAW, NOV 24 TO NOV 30", P.anton(44), MUTED, slant=0.15, blur=6, dy=3); y += 90
    y = P.line_parts(img, y, [("SALES", False), (f"{SOLD_AFTER / SOLD_BEFORE:.1f}X", True)], 120) + 18
    P.shadow_text(img, (None, y), f"{SOLD_BEFORE} SOLD NOV 20-23  >  {SOLD_AFTER} SOLD NOV 26-29", P.anton(44), MUTED, slant=0.15, blur=6, dy=3)
    P.logo(img, H - 70)
    return img.convert("RGB")

if __name__ == "__main__":
    slides = [cover()] + [slide(c) for c in CARDS] + [summary()]
    slides.append(Image.open("/home/claude/tcgquant-media/posts/2026-11-23-drops/06-data.jpg").convert("RGB"))
    names = [f"{i:02d}.jpg" for i in range(len(slides) - 1)] + [f"{len(slides) - 1:02d}-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    bgs = [CARDS[3][1]] + [c[1] for c in CARDS] + [CARDS[7][1], CARDS[2][1]]
    for i, (s, pid) in enumerate(zip(slides, bgs)):   # TikTok 9:16 versions, same as previous days
        im = src(pid); art = im.crop((int(im.width * 0.1), int(im.height * 0.12), int(im.width * 0.9), int(im.height * 0.6)))
        sc = max(W / art.width, 1920 / art.height); art = art.resize((int(art.width * sc) + 2, int(art.height * sc) + 2), Image.LANCZOS)
        art = art.crop(((art.width - W) // 2, (art.height - 1920) // 2, (art.width - W) // 2 + W, (art.height - 1920) // 2 + 1920)).filter(ImageFilter.GaussianBlur(14))
        art = ImageOps.colorize(ImageEnhance.Contrast(art.convert('L')).enhance(1.3), (6, 12, 44), (70, 120, 235)); art = ImageEnhance.Brightness(art).enhance(0.75)
        m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
        for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
        art.paste(s, (0, (1920 - H) // 2), m); art.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (6 * 360 + 50, 2 * 450 + 10), (24, 24, 24))
    for i, s in enumerate(slides): sh.paste(s.resize((360, 450)), ((i % 6) * 370, (i // 6) * 460))
    sh.save(os.path.join(D, "overview.jpg"), quality=88)
    json.dump([dict(zip(["name", "pid", "set", "num", "nov24", "nov30", "psa10_pop", "psa_graded"], c)) for c in CARDS], open(os.path.join(D, "data.json"), "w"), indent=1)
