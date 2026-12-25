"""Dec 25: 'Biggest One Piece card sales of 2026' carousel. Public auction results, checked Dec 25 2026 on Goldin's own lot pages
(Goldin sold lots, One Piece category, sorted by price). Item photos are Goldin's lot photos of the actual items sold."""
import os, sys, math, numpy as np
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-24/reel")
from race import font, shadow_paste, lockup, GREEN, WHITE
import sales26 as S
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageStat
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); W, H = 1080, 1350
SALES = [  # rank order
 dict(rank=1, img="op1", name="Chinese World Championship 1st Place Luffy", grade="TROPHY DISPLAY", when="Aug 2026", price=713700, stat="The highest public sale ever for a One Piece card"),
 dict(rank=2, img="op2", name="Korean Championship Top Prize Luffy", grade="WINNER DISPLAY", when="May 2026", price=440420, stat="Serial numbered 001/077"),
 dict(rank=3, img="op3", name="Chinese Championship Top Prize Luffy", grade="BGS 9.5", when="Aug 2026", price=305000, stat="Serial numbered 001/248"),
 dict(rank=4, img="op4", name="Flame-Flame Fruit · North America Champion", grade="PSA 10", when="Dec 2026", price=269620, stat="A 1 of 1 trophy card"),
 dict(rank=5, img="op5", name="World Championship Finals 2nd Place Luffy", grade="TAG 10", when="Nov 2026", price=173240, stat="The only copy graded TAG 10"),
]
HOUSE = "Goldin"
_s = {}
def src(n):
    if n not in _s: _s[n] = Image.open(os.path.join(D, "src", n + ".png")).convert("RGBA")
    return _s[n]
def fit(n, maxw, maxh):
    im = src(n); k = min(maxw / im.width, maxh / im.height); return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
def text(img, cx, y, t, f, fill, blur=6, dy=3, stroke=1):
    bb = f.getbbox(t, stroke_width=stroke); im = Image.new("RGBA", (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), t, font=f, fill=fill, stroke_width=stroke, stroke_fill=(8, 10, 16)); shadow_paste(img, im, cx - im.width / 2, y, blur=blur, dy=dy, alpha=215)
def fitfont(t, kind, size, maxw):
    f = font(kind, size)
    while f.getlength(t) > maxw: size -= 1; f = font(kind, size)
    return f
def spot_bg(n, cy):
    im = src(n).convert("RGB"); a = im.crop((int(im.width * .2), int(im.height * .3), int(im.width * .8), int(im.height * .8)))
    s = max(W / a.width, H / a.height) * 1.1; big = a.resize((int(a.width * s) + 2, int(a.height * s) + 2), Image.LANCZOS)
    x = (big.width - W) // 2; y = (big.height - H) // 2; b = ImageEnhance.Color(big.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(40))).enhance(1.25)
    lum = sum(ImageStat.Stat(b.convert("L")).mean) / 255; b = ImageEnhance.Brightness(b).enhance(min(1.0, 0.24 / max(lum, 1e-3))).convert("RGBA")
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-(((xx - W / 2) / 430) ** 2 + ((yy - cy) / 520) ** 2))
    gl = Image.new("RGBA", (W, H), (255, 244, 220, 0)); gl.putalpha(Image.fromarray((g * 105).astype(np.uint8))); b.alpha_composite(gl); return b
def foot(img):
    lk = lockup(34); img.alpha_composite(lk, ((W - lk.width) // 2, H - 58))
def slide(c):
    TOP, BOX = 150, 730; cy = TOP + BOX / 2
    img = spot_bg(c["img"], cy); d = ImageDraw.Draw(img, "RGBA")
    # header: rank + series title
    hd = S.gtext("BIGGEST ONE PIECE SALES OF 2026", 62, (255, 255, 255), (232, 238, 246), stroke=6, maxw=1000); S.place(img, hd, W / 2, 74, blur=8, dy=4)
    it = fit(c["img"], 900, BOX); shadow_paste(img, it, (W - it.width) // 2, int(cy - it.height / 2), blur=34, dy=26, alpha=215)
    rk = S.gtext(f"#{c['rank']}", 150, (120, 255, 200), (40, 214, 150), stroke=10); x0 = (W - it.width) // 2
    S.place(img, rk, max(104, x0 - 72), TOP + 64, ang=6, blur=12, dy=6)
    y = TOP + BOX + 26
    text(img, W / 2, y, c["name"], fitfont(c["name"], "Bold", 46, 1000), WHITE, stroke=0)
    S.chips(img, [(c["grade"], True), (HOUSE.upper(), False), (c["when"].upper(), False)], y + 66)
    pr = S.gtext(f"${c['price']:,.0f}", 176, (255, 240, 110), (255, 170, 0), stroke=11, maxw=1000); S.place(img, pr, W / 2, y + 230, blur=14, dy=8, alpha=230)
    text(img, W / 2, y + 328, c["stat"], font("SemiBold", 34), (236, 240, 248), stroke=0)
    foot(img); return img.convert("RGB")
def cover():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = W / 2, 470
    r = np.clip(np.sqrt(((xx - cx) / 780) ** 2 + ((yy - cy) / 940) ** 2), 0, 1)[..., None]
    base = np.array([96, 204, 255], np.float32) * (1 - r) + np.array([12, 54, 160], np.float32) * r
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); R = 2300
    for k in range(0, 360, 20):
        a0, a1 = math.radians(k - 5), math.radians(k + 5)
        rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 255, 255, 46))
    img.alpha_composite(rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)))
    # Dec 25 v3: whole Luffy card visible (no display), Gear 5 Luffy TAG 10 slab beside it
    bk = fit("op5", 452, 780).rotate(-6, resample=Image.BICUBIC, expand=True); shadow_paste(img, bk, 826 - bk.width // 2, 462 - bk.height // 2, blur=26, dy=16, alpha=195)
    fr = fit("op1card", 590, 830).rotate(4, resample=Image.BICUBIC, expand=True); shadow_paste(img, fr, 324 - fr.width // 2, 452 - fr.height // 2, blur=30, dy=18, alpha=205)
    f = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(f)
    for y in range(820, H): u = min(1, (y - 820) / 260); fd.line([(0, y), (W, y)], fill=(4, 14, 44, int(185 * u * u * (3 - 2 * u))))
    img.alpha_composite(f)
    S.place(img, S.tag("SOLD FOR", 62, (222, 34, 40)), 236, 880, ang=4)
    S.place(img, S.gtext("$713,700", 250, (255, 240, 110), (255, 170, 0), stroke=14, maxw=1010), W / 2, 1050, ang=2, blur=16, dy=10, alpha=230)
    S.place(img, S.gtext("BIGGEST ONE PIECE SALES OF 2026", 100, (255, 255, 255), (232, 238, 246), stroke=9, maxw=1010), W / 2, 1222, blur=12, dy=6)
    foot(img); return img.convert("RGB")
if __name__ == "__main__":
    order = sorted(SALES, key=lambda c: -c["rank"])   # carousel runs #5 up to #1
    slides = [cover()] + [slide(c) for c in order] + [Image.open("/home/claude/tcgquant-media/posts/2026-11-23-drops/06-data.jpg").convert("RGB")]
    names = [f"{i:02d}.jpg" for i in range(6)] + ["06-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    a = src("op1").convert("RGB"); sc = max(W / a.width, 1920 / a.height) * 1.05; big = a.resize((int(a.width * sc) + 2, int(a.height * sc) + 2))
    x = (big.width - W) // 2; y = (big.height - 1920) // 2; tb = ImageEnhance.Brightness(big.crop((x, y, x + W, y + 1920)).filter(ImageFilter.GaussianBlur(16))).enhance(0.5)
    m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
    for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
    for i, s in enumerate(slides): b = tb.copy(); b.paste(s, (0, (1920 - H) // 2), m); b.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (7 * 438, 540), (24, 24, 24))
    for i, s in enumerate(slides): sh.paste(s.resize((432, 540)), (i * 438, 0))
    sh.save(os.path.join(D, "overview.jpg"), quality=88); print("ok")
