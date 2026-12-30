"""Dec 29 single post (Facebook): Top 15 most expensive cards, Ascended Heroes (v2 after Grayson's feedback: background in the set's own
look, top 3 as hero cards, a question on the image). v3 (Dec 29 evening): Grayson found v2 too busy, so the 30-day move chips and the
pull-odds lines are off the image (move_chip and odds= kept but unused); v2 saved as make_top15_v2.py.
Prices = TCGplayer market price (near mint, raw) via the TCG Quant dashboard, latest reading Dec 28 2026; 30-day move = vs the Nov 28 reading.
Pull odds = TCG Quant per-card pull rate. python3 make_top15.py"""
import os, sys, math, numpy as np, cv2
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-29"); sys.path.insert(0, "/home/claude/daily/2026-12-24/reel")
from race import font, shadow_paste, lockup, GREEN, WHITE
import sales26 as S
from cutlib import cutcard
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(os.path.dirname(D), "raw"); W, H = 1080, 1350
CARDS = [  # (tcgplayer id, name, price Dec 28, price Nov 28, 1-in-N packs)
 (676096, "Mega Gengar ex SIR 284/217", 625.67, 502.91, 1540), (676088, "Pikachu ex SIR 276/217", 541.35, 484.28, 1540), (676102, "Mega Dragonite ex SIR 290/217", 352.35, 365.09, 1540),
 (676106, "Mega Charizard Y ex Mega Hyper Rare 294/217", 192.13, 197.95, 1080), (676089, "Pikachu ex SIR 277/217", 190.60, 186.82, 1540), (676093, "Team Rocket's Mewtwo ex SIR 281/217", 178.71, 151.79, 1540),
 (676107, "Mega Dragonite ex Mega Hyper Rare 295/217", 108.67, 131.57, 1080), (676098, "N's Zoroark ex SIR 286/217", 93.95, 89.52, 1540), (676092, "Lillie's Clefairy ex SIR 280/217", 91.00, 67.36, 1540),
 (676086, "Mega Feraligatr ex SIR 274/217", 64.96, 52.60, 1540), (676101, "Steven's Metagross ex SIR 289/217", 57.69, 54.39, 1540), (676084, "Mega Meganium ex SIR 272/217", 44.93, 37.10, 1540),
 (676038, "Psyduck IR 226/217", 40.42, 37.50, 297), (676087, "Mega Froslass ex SIR 275/217", 40.42, 38.15, 1540), (676100, "Fezandipiti ex SIR 288/217", 39.52, 37.01, 1540),
]
assert [c[2] for c in CARDS] == sorted((c[2] for c in CARDS), reverse=True) and len(CARDS) == 15
UP, DOWN = (38, 214, 150), (238, 82, 82)
def bg():
    """Ascended Heroes packaging look: charcoal black, a warm gold glow, drifting gold embers, teal and pink light ribbons."""
    rng = np.random.default_rng(7); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx - W * 0.5) / 620) ** 2 + ((yy - H * 0.36) / 560) ** 2)); g2 = np.exp(-(((xx - W * 0.5) / 900) ** 2 + ((yy - H * 1.02) / 420) ** 2))
    base = np.zeros((H, W, 3), np.float32)
    for ch, (lo, a, b) in enumerate(((17, 92, 40), (14, 52, 20), (20, 16, 14))): base[..., ch] = lo + a * g + b * g2
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy, R = W / 2, H * 0.36, 2200
    for k in range(0, 360, 15):
        a0, a1 = math.radians(k - 3.2), math.radians(k + 3.2)
        rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 200, 90, 15))
    img.alpha_composite(rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(4)))
    rib = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rdr = ImageDraw.Draw(rib)
    for col, box, a0, a1, wd in (((64, 214, 200), (-520, 120, 900, 1700), 205, 330, 64), ((244, 92, 160), (-420, 40, 1000, 1560), 210, 325, 40), ((64, 214, 200), (260, -500, 1700, 1180), 30, 150, 54),
                                 ((244, 92, 160), (180, -380, 1620, 1260), 25, 150, 36), ((255, 190, 70), (-300, 500, 1400, 2100), 215, 320, 26)):
        rdr.arc(box, a0, a1, fill=col + (215,), width=wd)
    img.alpha_composite(rib.filter(ImageFilter.GaussianBlur(22))); core = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(core)
    for col, box, a0, a1 in (((150, 255, 240), (-520, 120, 900, 1700), 205, 330), ((255, 170, 210), (-420, 40, 1000, 1560), 210, 325), ((150, 255, 240), (260, -500, 1700, 1180), 30, 150), ((255, 170, 210), (180, -380, 1620, 1260), 25, 150)):
        cd.arc(box, a0, a1, fill=col + (175,), width=6)
    img.alpha_composite(core.filter(ImageFilter.GaussianBlur(3)))
    em = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ed = ImageDraw.Draw(em)
    for _ in range(260):
        x, y = int(rng.integers(0, W)), int(rng.integers(0, H)); r = float(rng.choice([1.5, 2, 2.5, 3, 4, 6])); c = [(255, 214, 110), (255, 170, 60), (255, 236, 170)][int(rng.integers(0, 3))]
        ed.ellipse((x - r, y - r, x + r, y + r), fill=c + (int(rng.integers(120, 235)),))
    img.alpha_composite(em.filter(ImageFilter.GaussianBlur(5))); img.alpha_composite(em.filter(ImageFilter.GaussianBlur(0.8)))
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0)); va = (1 - np.exp(-(((xx - W / 2) / 780) ** 2 + ((yy - H / 2) / 960) ** 2))) * 150; v.putalpha(Image.fromarray(va.astype(np.uint8))); img.alpha_composite(v)
    return img
def pill(t, f, fill, outline, fg, padx=17, h=None, r=None):
    bb = f.getbbox(t); h = h or (bb[3] - bb[1] + 18); w = bb[2] - bb[0] + 2 * padx; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r if r is not None else h // 2, fill=fill, outline=outline, width=3); d.text((padx - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), t, font=f, fill=fg); return im
def move_chip(now, then, size):
    p = round((now / then - 1) * 100); up = p >= 0; f = font("anton", size); t = f"{abs(p)}%"; bb = f.getbbox(t); tri = int(size * 0.62); h = size + 14; w = tri + 8 + (bb[2] - bb[0]) + 22
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); col = UP if up else DOWN
    d.rounded_rectangle((0, 0, w - 1, h - 1), 9, fill=(12, 14, 20, 245), outline=col + (255,), width=3); x, cy = 11, h / 2
    d.polygon([(x, cy + tri * 0.42), (x + tri, cy + tri * 0.42), (x + tri / 2, cy - tri * 0.46)] if up else [(x, cy - tri * 0.42), (x + tri, cy - tri * 0.42), (x + tri / 2, cy + tri * 0.46)], fill=col + (255,))
    d.text((x + tri + 8 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), t, font=f, fill=col + (255,)); return im
def badge(n, size):
    f = font("anton", size); t = f"#{n}"; bb = f.getbbox(t); w = bb[2] - bb[0] + 22; h = size + 14; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 10, fill=(255, 200, 40, 255), outline=(20, 16, 6, 255), width=3); d.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), t, font=f, fill=(20, 16, 6)); return im
def card(img, i, x, y, cw, psize, csize, odds=False):
    pid, name, now, then, n = CARDS[i]; cd = cutcard(os.path.join(RAW, f"t_{pid}.jpg"), cw); shadow_paste(img, cd, x, y, blur=14 if cw > 200 else 10, dy=9 if cw > 200 else 6, alpha=215)
    p = pill(f"${now:,.2f}", font("anton", psize), GREEN + (255,), (8, 70, 50, 255), (6, 30, 22), h=psize + 16); shadow_paste(img, p, x + (cw - p.width) // 2, y - p.height - 8, blur=6, dy=3, alpha=200)
    b = badge(i + 1, csize + 4); shadow_paste(img, b, x + cw - b.width + 9, y + cd.height - b.height + 8, blur=6, dy=3, alpha=210)
    if odds:
        t = f"1 IN {n:,} PACKS"; f = font("Bold", 24); bb = f.getbbox(t); ImageDraw.Draw(img).text((x + (cw - (bb[2] - bb[0])) / 2 - bb[0], y + cd.height + 16), t, font=f, fill=(255, 236, 190), stroke_width=2, stroke_fill=(10, 8, 6))
    return cd.height
def build(asof="12/28/2026"):
    img = bg(); d = ImageDraw.Draw(img, "RGBA")
    lk = lockup(36); img.alpha_composite(lk, ((W - lk.width) // 2, 18))
    S.place(img, S.gtext("ASCENDED HEROES", 106, (255, 240, 150), (255, 160, 20), stroke=9, maxw=1000), W / 2, 110, blur=12, dy=6)
    S.place(img, S.gtext("TOP 15 MOST EXPENSIVE CARDS", 58, (255, 255, 255), (232, 238, 246), stroke=6, maxw=980), W / 2, 192, blur=8, dy=4)
    HW = 250; gap = 70; x0 = (W - 3 * HW - 2 * gap) // 2; hy = 296
    for i in range(3): hh = card(img, i, x0 + i * (HW + gap), hy, HW, 44, 30)
    SW = 154; sg = (W - 44 - 6 * SW) / 5; y2 = hy + hh + 92
    for r in range(2):
        for c in range(6): sh = card(img, 3 + r * 6 + c, round(22 + c * (SW + sg)), y2 + r * (round(SW * 1.394) + 62), SW, 30, 21)
    q = S.gtext("WHICH ONE ARE YOU CHASING?", 50, (255, 240, 110), (255, 190, 40), stroke=5, maxw=900); S.place(img, q, W / 2, 1290, blur=8, dy=4)
    ft = f"TCGPLAYER MARKET PRICE (NEAR MINT, RAW) AS OF {asof}"; f = font("Bold", 19); bb = f.getbbox(ft)
    d.text(((W - (bb[2] - bb[0])) / 2, 1323), ft, font=f, fill=(226, 230, 238), stroke_width=2, stroke_fill=(8, 8, 10))
    return img.convert("RGB")
if __name__ == "__main__":
    build().save(os.path.join(D, "post.jpg"), quality=94); print("ok")
