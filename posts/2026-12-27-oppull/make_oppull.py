"""Dec 27: 'Pull it or buy it? One Piece edition' carousel.
Odds = TCG Quant per-card pull rate (specific_pull_rate, Dec 27 2026). Box = TCG Quant booster box market price (24 packs a box).
Buy = TCGplayer market price (via TCG Quant). Cost to pull = packs opened on average (1 / odds) x box price / 24."""
import os, sys, math, numpy as np
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-24/reel"); sys.path.insert(0, "/home/claude/daily/2026-12-27")
from race import font, shadow_paste, lockup, GREEN, WHITE, cover_crop
import sales26 as S
from cutlib import cutout
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageStat
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); RAW = os.path.join(D, "..", "raw"); W, H = 1080, 1350
RED = (255, 92, 92)
CARDS = [
 dict(pid=629171, name="Monkey D. Luffy 060 (Special)", set="EB-02", sp=0.00013354700854700856, box=642.90, buy=4999.99),
 dict(pid=632503, name="Monkey D. Luffy 119 (Silver Signature)", set="OP-11", sp=0.00014467592592592592, box=498.05, buy=4500.00),
 dict(pid=597068, name="Monkey D. Luffy 119 (Manga)", set="OP-09", sp=0.0002900232018561485, box=572.97, buy=2326.66),
 dict(pid=646573, name="Marshall D. Teach (SP Gold)", set="OP-12", sp=0.00014467592592592592, box=258.85, buy=1804.99),
 dict(pid=712084, name="Shanks 022 (Manga)", set="OP-17", sp=0.0002900232018561485, box=210.83, buy=1149.37),
 dict(pid=695986, name="Sakazuki (Manga)", set="OP-16", sp=0.0003866976024748647, box=185.06, buy=985.04),
]
for c in CARDS:
    c["packs"] = int(1 / c["sp"] + 0.5); c["boxes"] = int(c["packs"] / 24 + 0.5); c["pull"] = round(c["packs"] * c["box"] / 24); c["x"] = round(c["pull"] / c["buy"])
CARDS.sort(key=lambda c: -c["pull"])
for i, c in enumerate(CARDS): c["rank"] = i + 1
def big(v): return f"${v:,.0f}"
_s = {}
def src(pid):
    # real card scans (cropped from graded-slab scans, see op/scan), so no SAMPLE watermark
    if pid not in _s:
        im = Image.open(os.path.join(RAW, f"s_{pid}.png")).convert("RGBA")
        if pid == 629171:   # this slab scan came out dark: lift the mid-tones a little so the art reads on a phone
            al = im.getchannel("A"); rgb = ImageEnhance.Color(im.convert("RGB").point([round(255 * (v / 255) ** 0.84) for v in range(256)] * 3)).enhance(1.08); im = rgb.convert("RGBA"); im.putalpha(al)
        _s[pid] = im
    return _s[pid]
def fit(pid, maxw, maxh):
    im = src(pid); k = min(maxw / im.width, maxh / im.height); return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
def text(img, cx, y, t, f, fill, blur=6, dy=3, stroke=1):
    bb = f.getbbox(t, stroke_width=stroke); im = Image.new("RGBA", (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), t, font=f, fill=fill, stroke_width=stroke, stroke_fill=(8, 10, 16)); shadow_paste(img, im, cx - im.width / 2, y, blur=blur, dy=dy, alpha=215)
def fitfont(t, kind, size, maxw):
    f = font(kind, size)
    while f.getlength(t) > maxw: size -= 1; f = font(kind, size)
    return f
def raw(pid):
    im = src(pid); a = np.asarray(im.convert("RGB")).reshape(-1, 3).mean(axis=0); b = Image.new("RGB", im.size, tuple(int(v) for v in a)); b.paste(im, (0, 0), im); return b
def spot_bg(pid, cy):
    im = raw(pid); a = im.crop((int(im.width * .15), int(im.height * .12), int(im.width * .85), int(im.height * .55)))
    s = max(W / a.width, H / a.height) * 1.1; bg = a.resize((int(a.width * s) + 2, int(a.height * s) + 2), Image.LANCZOS)
    x = (bg.width - W) // 2; y = (bg.height - H) // 2; b = ImageEnhance.Color(bg.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(40))).enhance(1.25)
    lum = sum(ImageStat.Stat(b.convert("L")).mean) / 255; b = ImageEnhance.Brightness(b).enhance(min(1.0, 0.24 / max(lum, 1e-3))).convert("RGBA")
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-(((xx - W / 2) / 430) ** 2 + ((yy - cy) / 480) ** 2))
    gl = Image.new("RGBA", (W, H), (255, 244, 220, 0)); gl.putalpha(Image.fromarray((g * 105).astype(np.uint8))); b.alpha_composite(gl); return b
def foot(img):
    lk = lockup(34); img.alpha_composite(lk, ((W - lk.width) // 2, H - 58))
def slide(c):
    TOP, BOX = 138, 640; cy = TOP + BOX / 2
    img = spot_bg(c["pid"], cy); d = ImageDraw.Draw(img, "RGBA")
    hd = S.gtext("PULL IT OR BUY IT?", 70, (255, 255, 255), (232, 238, 246), stroke=6, maxw=1000); S.place(img, hd, W / 2, 70, blur=8, dy=4)
    it = fit(c["pid"], 900, BOX); shadow_paste(img, it, (W - it.width) // 2, int(cy - it.height / 2), blur=34, dy=26, alpha=215)
    rk = S.gtext(f"#{c['rank']}", 150, (120, 255, 200), (40, 214, 150), stroke=10); x0 = (W - it.width) // 2
    S.place(img, rk, max(118, x0 - 92), TOP + 70, ang=6, blur=12, dy=6)
    y = TOP + BOX + 22
    text(img, W / 2, y, c["name"], fitfont(c["name"], "Bold", 46, 1000), WHITE, stroke=0)
    S.chips(img, [(f"1 IN {c['packs']:,} PACKS", True), (f"ABOUT {c['boxes']} BOXES OF {c['set']}", False)], y + 64)
    y0 = y + 142
    d.rounded_rectangle((40, y0, 530, y0 + 196), 26, fill=(16, 20, 30, 220), outline=(255, 110, 110, 170), width=3)
    d.rounded_rectangle((550, y0, 1040, y0 + 196), 26, fill=(16, 20, 30, 220), outline=GREEN + (180,), width=3)
    text(img, 285, y0 + 14, "AVG. COST TO PULL IT", font("Bold", 31), (255, 190, 190), stroke=0, blur=3, dy=1)
    text(img, 795, y0 + 14, "COST TO BUY IT", font("Bold", 31), (190, 255, 220), stroke=0, blur=3, dy=1)
    S.place(img, S.gtext(big(c["pull"]), 122, (255, 150, 150), (255, 70, 70), stroke=8, maxw=450), 285, y0 + 122, blur=10, dy=5)
    S.place(img, S.gtext(big(c["buy"]), 122, (120, 255, 200), (40, 214, 150), stroke=8, maxw=450), 795, y0 + 122, blur=10, dy=5)
    S.place(img, S.gtext(f"BUYING IT IS {c['x']}X CHEAPER", 66, (255, 240, 110), (255, 190, 40), stroke=6, maxw=980), W / 2, y0 + 246, blur=8, dy=4)
    foot(img); return img.convert("RGB")
def cover(bgsrc=None, box=(0.06, 0.07, 0.94, 0.50), bri=1.06, name=None):
    top = CARDS[0]; h = raw(bgsrc or top["pid"])   # background: the hero card's own art blown up, lightly blurred and bright (Dec 24 recipe)
    art = h.crop((int(h.width * box[0]), int(h.height * box[1]), int(h.width * box[2]), int(h.height * box[3])))
    img = ImageEnhance.Brightness(ImageEnhance.Color(cover_crop(art, W, H, (0.5, 0.45)).filter(ImageFilter.GaussianBlur(9))).enhance(1.4)).enhance(bri).convert("RGBA")
    S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy, R = W / 2, 500, 2000
    for k in range(0, 360, 20):
        a0, a1 = math.radians(k - 5), math.radians(k + 5)
        rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 255, 255, 40))
    img.alpha_composite(rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)))
    yy, xx = np.mgrid[0:H, 0:W]; gl = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 640) ** 2)); gw = Image.new("RGBA", (W, H), (255, 250, 220, 0)); gw.putalpha(Image.fromarray((gl * 95).astype(np.uint8))); img.alpha_composite(gw)
    CWD = 664   # both cards the same size, as large as the frame allows (running slightly off the edges)
    bk = fit(COVER2, CWD, 1200).rotate(-7, resample=Image.BICUBIC, expand=True); shadow_paste(img, bk, 768 - bk.width // 2, 480 - bk.height // 2, blur=26, dy=16, alpha=195)
    fr = fit(top["pid"], CWD, 1200).filter(ImageFilter.UnsharpMask(2, 40, 2)).rotate(5, resample=Image.BICUBIC, expand=True); shadow_paste(img, fr, 346 - fr.width // 2, 494 - fr.height // 2, blur=30, dy=18, alpha=205)
    f = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(f)
    for y in range(800, H): u = min(1, (y - 800) / 260); fd.line([(0, y), (W, y)], fill=(6, 8, 16, int(175 * u * u * (3 - 2 * u))))
    img.alpha_composite(f)
    S.place(img, S.tag("COST TO PULL IT", 58, (222, 34, 40)), 300, 872, ang=4)
    S.place(img, S.gtext(big(top["pull"]), 250, (255, 240, 110), (255, 170, 0), stroke=14, maxw=1010), W / 2, 1030, ang=2, blur=16, dy=10, alpha=230)
    S.place(img, S.gtext("PULL IT OR BUY IT?", 118, (255, 255, 255), (232, 238, 246), stroke=9, maxw=1000), W / 2, 1188, blur=12, dy=6)
    text(img, W / 2, 1244, "ONE PIECE EDITION", font("anton", 42), WHITE, stroke=3)
    foot(img); return img.convert("RGB")
COVER2 = 712084
if __name__ == "__main__":
    for c in CARDS: print(c["rank"], c["name"], c["set"], f"1 in {c['packs']:,}", c["boxes"], "boxes", big(c["pull"]), c["buy"], f"{c['x']}x")
    order = CARDS[::-1]
    slides = [cover()] + [slide(c) for c in order] + [Image.open("/home/claude/tcgquant-media/posts/2026-11-23-drops/06-data.jpg").convert("RGB")]
    names = [f"{i:02d}.jpg" for i in range(7)] + ["07-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    a = raw(CARDS[0]["pid"]); sc = max(W / a.width, 1920 / a.height) * 1.05; bg = a.resize((int(a.width * sc) + 2, int(a.height * sc) + 2))
    x = (bg.width - W) // 2; y = (bg.height - 1920) // 2; tb = ImageEnhance.Brightness(bg.crop((x, y, x + W, y + 1920)).filter(ImageFilter.GaussianBlur(16))).enhance(0.5)
    m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
    for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
    for i, s in enumerate(slides): b = tb.copy(); b.paste(s, (0, (1920 - H) // 2), m); b.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (8 * 438, 540), (24, 24, 24))
    for i, s in enumerate(slides): sh.paste(s.resize((432, 540)), (i * 438, 0))
    sh.save(os.path.join(D, "overview.jpg"), quality=88); print("ok")
