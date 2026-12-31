"""Dec 31 single post (Facebook): Top 15 most expensive cards, Evolving Skies (same layout as the Dec 29 Ascended Heroes top 15, background in this set's look).
Prices = TCGplayer market price (near mint, raw) via TCG Quant, Dec 31 2026."""
import os, sys, math, numpy as np, cv2
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-31"); sys.path.insert(0, "/home/claude/daily/2026-12-24/reel")
from race import font, shadow_paste, lockup, GREEN, WHITE
import sales26 as S
from cutlib import cutcard
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(os.path.dirname(D), "raw"); W, H = 1080, 1350
CARDS = [  # (tcgplayer id, name, price Dec 31, -, 1-in-N packs)
 (246723, "Umbreon VMAX alt art 215/203", 2051.14, 0, 0),
 (246733, "Rayquaza VMAX alt art 218/203", 1074.58, 0, 0),
 (246758, "Dragonite V alt art 192/203", 423.79, 0, 0),
 (246728, "Rayquaza V alt art 194/203", 410.35, 0, 0),
 (246719, "Umbreon V alt art 189/203", 360.5, 0, 0),
 (246704, "Sylveon VMAX alt art 212/203", 341.19, 0, 0),
 (246696, "Leafeon VMAX alt art 205/203", 337.55, 0, 0),
 (246756, "Glaceon VMAX alt art 209/203", 276.42, 0, 0),
 (246689, "Espeon V alt art 180/203", 212.2, 0, 0),
 (246700, "Sylveon V alt art 184/203", 166.51, 0, 0),
 (246747, "Glaceon V alt art 175/203", 145.39, 0, 0),
 (246688, "Leafeon V alt art 167/203", 131.88, 0, 0),
 (246731, "Rayquaza VMAX rainbow 217/203", 96.48, 0, 0),
 (246722, "Umbreon VMAX rainbow 214/203", 78.26, 0, 0),
 (246745, "Noivern V alt art 196/203", 76.41, 0, 0),
]
assert [c[2] for c in CARDS] == sorted((c[2] for c in CARDS), reverse=True) and len(CARDS) == 15
UP, DOWN = (38, 214, 150), (238, 82, 82)
def bg():
    """Evolving Skies look: a bright dusk sky (deep blue to violet to warm peach), soft clouds, an aurora ribbon and stars."""
    rng = np.random.default_rng(21); yy = np.linspace(0, 1, H, dtype=np.float32)
    stops = [(0.0, (16, 26, 92)), (0.28, (38, 78, 176)), (0.52, (110, 96, 206)), (0.76, (226, 128, 190)), (1.0, (255, 188, 140))]
    base = np.stack([np.interp(yy, [q[0] for q in stops], [q[1][c] for q in stops]) for c in range(3)], -1)[:, None, :].repeat(W, 1)
    n = np.zeros((H, W), np.float32)
    for k, amp in ((4, 1.0), (8, .55), (16, .3), (32, .16), (64, .08)):                              # soft cloud noise, stretched sideways
        g = rng.random((k * 2 + 2, k + 2)).astype(np.float32); n += amp * cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
    n = (n - n.min()) / (n.max() - n.min()); w = np.clip((n - 0.50) / 0.30, 0, 1) ** 1.2 * (0.18 + 0.62 * yy[:, None]); tint = np.array([255, 236, 246], np.float32)
    base = base * (1 - w[..., None]) + tint * w[..., None]; img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    rib = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rib)
    for col, off, wd in (((96, 255, 214), 0, 70), ((150, 220, 255), 70, 54), ((255, 160, 230), 130, 46)):
        rd.line([(x, 210 + off + 95 * math.sin(x / 210 + 0.6) + 0.10 * x) for x in range(-40, W + 41, 12)], fill=col + (165,), width=wd, joint="curve")
    img.alpha_composite(rib.filter(ImageFilter.GaussianBlur(34)))
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    for _ in range(210):
        x, y = rng.uniform(0, W), H * rng.uniform(0, 1) ** 1.7 * 0.8; r = float(rng.choice([1, 1.3, 1.8, 2.4])); sd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(rng.uniform(110, 245))))
    img.alpha_composite(st.filter(ImageFilter.GaussianBlur(3))); img.alpha_composite(st)
    v = Image.new("RGBA", (W, H), (10, 10, 40, 0)); xx = np.linspace(-1, 1, W)[None, :]; ya = np.linspace(-1, 1, H)[:, None]; v.putalpha(Image.fromarray((np.clip((xx ** 2 * .5 + ya ** 2 * .6), 0, 1) * 95).astype(np.uint8))); img.alpha_composite(v)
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
def build(asof="12/31/2026"):
    img = bg(); d = ImageDraw.Draw(img, "RGBA")
    lk = lockup(36); img.alpha_composite(lk, ((W - lk.width) // 2, 18))
    S.place(img, S.gtext("EVOLVING SKIES", 112, (255, 246, 170), (255, 176, 40), stroke=9, maxw=1000), W / 2, 110, blur=12, dy=6)
    S.place(img, S.gtext("TOP 15 MOST EXPENSIVE CARDS", 58, (255, 255, 255), (232, 238, 246), stroke=6, maxw=980), W / 2, 192, blur=8, dy=4)
    HW = 250; gap = 70; x0 = (W - 3 * HW - 2 * gap) // 2; hy = 296
    for i in range(3): hh = card(img, i, x0 + i * (HW + gap), hy, HW, 44, 30)
    SW = 154; sg = (W - 44 - 6 * SW) / 5; y2 = hy + hh + 92
    for r in range(2):
        for c in range(6): sh = card(img, 3 + r * 6 + c, round(22 + c * (SW + sg)), y2 + r * (round(SW * 1.394) + 62), SW, 30, 21)
    q = S.gtext("WHICH ONE ARE YOU STILL CHASING?", 50, (255, 240, 110), (255, 190, 40), stroke=5, maxw=900); S.place(img, q, W / 2, 1290, blur=8, dy=4)
    ft = f"TCGPLAYER MARKET PRICE (NEAR MINT, RAW) AS OF {asof}"; f = font("Bold", 19); bb = f.getbbox(ft)
    d.text(((W - (bb[2] - bb[0])) / 2, 1323), ft, font=f, fill=(226, 230, 238), stroke_width=2, stroke_fill=(8, 8, 10))
    return img.convert("RGB")
if __name__ == "__main__":
    build().save(os.path.join(D, "post.jpg"), quality=94); print("ok")
