"""Dec 28: 'Best performing booster boxes of 2026' carousel.
Prices = TCG Quant booster box market price history (dashboard, Dec 28 2026). JAN = first reading of 2026
(Dec 29-31 2025 for SV/SWSH, Dec 30 2025 for Sun & Moon, Jan 8 2026 for XY); DEC = latest reading (XY Dec 15, Sun & Moon Dec 1).
Ranked over every XY, Sun & Moon, Sword & Shield and Scarlet & Violet booster box that had a price in January 2026."""
import os, sys, math, numpy as np
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-24/reel")
from race import font, shadow_paste, lockup, GREEN, WHITE, cover_crop
import sales26 as S
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageStat
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); BOXD = os.path.join(D, "box"); W, H = 1080, 1350
BOXES = [
 dict(k="phantom-forces", name="Phantom Forces", era="XY ERA", year=2014, jan=8550.00, dec=22343.34),
 dict(k="evolutions", name="Evolutions", era="XY ERA", year=2016, jan=1692.90, dec=3524.55),
 dict(k="fates-collide", name="Fates Collide", era="XY ERA", year=2016, jan=2229.32, dec=4513.63),
 dict(k="breakpoint", name="BREAKpoint", era="XY ERA", year=2016, jan=2299.67, dec=4650.00),
 dict(k="breakthrough", name="BREAKthrough", era="XY ERA", year=2015, jan=2601.75, dec=5001.67),
 dict(k="lost-thunder", name="Lost Thunder", era="SUN & MOON ERA", year=2018, jan=1433.33, dec=2692.50),
 dict(k="celestial-storm", name="Celestial Storm", era="SUN & MOON ERA", year=2018, jan=1940.83, dec=3209.66),
 dict(k="xy-base", name="XY Base Set", era="XY ERA", year=2014, jan=3225.00, dec=5265.44),
]
for b in BOXES: b["g"] = (b["dec"] / b["jan"] - 1) * 100
BOXES.sort(key=lambda b: -b["g"])
for i, b in enumerate(BOXES): b["rank"] = i + 1
def big(v): return f"${v:,.0f}"
_s = {}
def src(k):
    if k not in _s: _s[k] = Image.open(os.path.join(BOXD, k + ".png")).convert("RGBA")
    return _s[k]
def fit(k, maxw, maxh):
    im = src(k); s = min(maxw / im.width, maxh / im.height); return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
def text(img, cx, y, t, f, fill, blur=6, dy=3, stroke=1):
    bb = f.getbbox(t, stroke_width=stroke); im = Image.new("RGBA", (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), t, font=f, fill=fill, stroke_width=stroke, stroke_fill=(8, 10, 16)); shadow_paste(img, im, cx - im.width / 2, y, blur=blur, dy=dy, alpha=215)
def fitfont(t, kind, size, maxw):
    f = font(kind, size)
    while f.getlength(t) > maxw: size -= 1; f = font(kind, size)
    return f
def flat(k):
    im = src(k); a = np.asarray(im.convert("RGB"))[np.asarray(im.getchannel("A")) > 200].mean(axis=0); b = Image.new("RGB", im.size, tuple(int(v) for v in a)); b.paste(im, (0, 0), im); return b
def spot_bg(k, cy):
    im = flat(k); a = im.crop((int(im.width * .12), int(im.height * .30), int(im.width * .88), int(im.height * .80)))
    s = max(W / a.width, H / a.height) * 1.1; bg = a.resize((int(a.width * s) + 2, int(a.height * s) + 2), Image.LANCZOS)
    x = (bg.width - W) // 2; y = (bg.height - H) // 2; b = ImageEnhance.Color(bg.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(40))).enhance(1.25)
    lum = sum(ImageStat.Stat(b.convert("L")).mean) / 255; b = ImageEnhance.Brightness(b).enhance(min(1.0, 0.24 / max(lum, 1e-3))).convert("RGBA")
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-(((xx - W / 2) / 430) ** 2 + ((yy - cy) / 480) ** 2))
    gl = Image.new("RGBA", (W, H), (255, 244, 220, 0)); gl.putalpha(Image.fromarray((g * 105).astype(np.uint8))); b.alpha_composite(gl); return b
def foot(img):
    lk = lockup(34); img.alpha_composite(lk, ((W - lk.width) // 2, H - 58))
def slide(c):
    TOP, BOX = 138, 640; cy = TOP + BOX / 2
    img = spot_bg(c["k"], cy); d = ImageDraw.Draw(img, "RGBA")
    S.place(img, S.gtext("BEST BOOSTER BOXES OF 2026", 70, (255, 255, 255), (232, 238, 246), stroke=6, maxw=1000), W / 2, 70, blur=8, dy=4)
    it = fit(c["k"], 900, BOX); x0 = (W - it.width) // 2; shadow_paste(img, it, x0, int(cy - it.height / 2), blur=34, dy=26, alpha=215)
    S.place(img, S.gtext(f"#{c['rank']}", 150, (120, 255, 200), (40, 214, 150), stroke=10), max(118, x0 - 92), TOP + 70, ang=6, blur=12, dy=6)
    y = TOP + BOX + 22; nm = c["name"] + " Booster Box"
    text(img, W / 2, y, nm, fitfont(nm, "Bold", 46, 1000), WHITE, stroke=0)
    S.chips(img, [(c["era"], True), (f"RELEASED {c['year']}", False)], y + 64)
    y0 = y + 142
    d.rounded_rectangle((40, y0, 530, y0 + 196), 26, fill=(16, 20, 30, 220), outline=(200, 210, 225, 150), width=3)
    d.rounded_rectangle((550, y0, 1040, y0 + 196), 26, fill=(16, 20, 30, 220), outline=GREEN + (180,), width=3)
    text(img, 285, y0 + 14, "JANUARY 2026", font("Bold", 31), (215, 222, 235), stroke=0, blur=3, dy=1)
    text(img, 795, y0 + 14, "DECEMBER 2026", font("Bold", 31), (190, 255, 220), stroke=0, blur=3, dy=1)
    S.place(img, S.gtext(big(c["jan"]), 122, (255, 255, 255), (214, 222, 234), stroke=8, maxw=450), 285, y0 + 122, blur=10, dy=5)
    S.place(img, S.gtext(big(c["dec"]), 122, (120, 255, 200), (40, 214, 150), stroke=8, maxw=450), 795, y0 + 122, blur=10, dy=5)
    S.place(img, S.gtext(f"UP {c['g']:.0f}% IN 2026", 78, (255, 240, 110), (255, 190, 40), stroke=6, maxw=980), W / 2, y0 + 248, blur=8, dy=4)
    foot(img); return img.convert("RGB")
def cover():
    best = BOXES[0]; top = next(b for b in BOXES if b["k"] == "evolutions"); sec = next(b for b in BOXES if b["k"] == "fates-collide"); h = flat(top["k"])
    # cover boxes = the two sharpest official renders in the top 8 (Phantom Forces only exists as a 200px render); headline says "up as much as"
    art = h.crop((int(h.width * .10), int(h.height * .30), int(h.width * .60), int(h.height * .62)))   # the hero box's own header art, blown up and bright
    img = ImageEnhance.Brightness(ImageEnhance.Color(cover_crop(art, W, H, (0.5, 0.5)).filter(ImageFilter.GaussianBlur(14))).enhance(1.4)).enhance(1.1).convert("RGBA")
    S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy, R = W / 2, 500, 2000
    for k in range(0, 360, 20):
        a0, a1 = math.radians(k - 5), math.radians(k + 5)
        rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 255, 255, 44))
    img.alpha_composite(rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)))
    yy, xx = np.mgrid[0:H, 0:W]; gl = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 640) ** 2)); gw = Image.new("RGBA", (W, H), (255, 250, 220, 0)); gw.putalpha(Image.fromarray((gl * 100).astype(np.uint8))); img.alpha_composite(gw)
    BW = 700   # two boxes the same size, blown up and overlapping
    bk = fit(sec["k"], BW, 1200).rotate(-6, resample=Image.BICUBIC, expand=True); shadow_paste(img, bk, 760 - bk.width // 2, 440 - bk.height // 2, blur=28, dy=18, alpha=200)
    fr = fit(top["k"], BW, 1200).rotate(5, resample=Image.BICUBIC, expand=True); shadow_paste(img, fr, 350 - fr.width // 2, 500 - fr.height // 2, blur=32, dy=20, alpha=210)
    f = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(f)
    for y in range(800, H): u = min(1, (y - 800) / 260); fd.line([(0, y), (W, y)], fill=(6, 8, 16, int(180 * u * u * (3 - 2 * u))))
    img.alpha_composite(f)
    S.place(img, S.tag("UP AS MUCH AS", 58, (222, 34, 40)), 290, 880, ang=4)
    S.place(img, S.gtext(f"+{best['g']:.0f}%", 270, (255, 240, 110), (255, 170, 0), stroke=14, maxw=1010), W / 2, 1036, ang=2, blur=16, dy=10, alpha=230)
    S.place(img, S.gtext("BEST BOOSTER BOXES OF 2026", 104, (255, 255, 255), (232, 238, 246), stroke=9, maxw=1010), W / 2, 1192, blur=12, dy=6)
    text(img, W / 2, 1244, "TOP 8 BY PRICE GAIN SINCE JANUARY", font("anton", 40), WHITE, stroke=3)
    foot(img); return img.convert("RGB")
if __name__ == "__main__":
    for c in BOXES: print(c["rank"], c["name"], c["era"], c["year"], big(c["jan"]), big(c["dec"]), f"+{c['g']:.1f}%")
    slides = [cover()] + [slide(c) for c in BOXES[::-1]] + [Image.open("/home/claude/tcgquant-media/posts/2026-11-23-drops/06-data.jpg").convert("RGB")]
    names = [f"{i:02d}.jpg" for i in range(9)] + ["09-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    a = flat(BOXES[0]["k"]); sc = max(W / a.width, 1920 / a.height) * 1.05; bg = a.resize((int(a.width * sc) + 2, int(a.height * sc) + 2))
    x = (bg.width - W) // 2; y = (bg.height - 1920) // 2; tb = ImageEnhance.Brightness(bg.crop((x, y, x + W, y + 1920)).filter(ImageFilter.GaussianBlur(16))).enhance(0.5)
    m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
    for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
    for i, s in enumerate(slides): b = tb.copy(); b.paste(s, (0, (1920 - H) // 2), m); b.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (5 * 438, 2 * 546), (24, 24, 24))
    for i, s in enumerate(slides): sh.paste(s.resize((432, 540)), ((i % 5) * 438, (i // 5) * 546))
    sh.save(os.path.join(D, "overview.jpg"), quality=88); print("ok")
