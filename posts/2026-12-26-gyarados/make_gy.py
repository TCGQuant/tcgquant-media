"""Dec 26: Gyarados card price guide carousel (Blastoise guide layout: 2x2 grid, label above, RAW price below, ascending).
Prices: PriceCharting ungraded for pre-Sun & Moon cards (product pages fetched Dec 26 2026), TCGplayer market for Sun & Moon onward."""
import os, sys, numpy as np, cv2
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-26"); sys.path.insert(0, "/home/claude/daily/2026-12-26/reel")
from race import font, shadow_paste, lockup, GREEN, WHITE, cover_crop
from cutlib import cutout
from zard26 import gtext, place, tag
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); W, H = 1080, 1350
CARDS = [  # most valuable first: (image, label, raw price, source)
 ("goldstar", "HOLON PHANTOMS · 102 GOLD STAR", 3855.05, "PC"),
 ("xy60staff", "XY PROMO · XY60 STAFF PRERELEASE", 1082.58, "PC"),
 ("shining1st_hi", "NEO REVELATION · SHINING 1ST EDITION", 950.00, "PC"),
 ("lcrev", "LEGENDARY COLLECTION · 12 REVERSE HOLO", 657.18, "PC"),
 ("shiningunl", "NEO REVELATION · 65 SHINING", 634.40, "PC"),
 ("evostaff", "EVOLUTIONS · 34 STAFF PRERELEASE", 603.46, "PC"),
 ("base1st_hi", "BASE SET · 6 1ST EDITION", 540.00, "PC"),
 ("xy60", "XY PROMO · XY60 PRERELEASE", 450.77, "PC"),
 ("skyrev", "SKYRIDGE · 11 REVERSE HOLO", 348.15, "PC"),
 ("trrrev", "TEAM ROCKET RETURNS · 36 DARK RH", 343.59, "PC"),
 ("misty1st", "GYM CHALLENGE · MISTY'S 1ST EDITION", 325.00, "PC"),
 ("dragonpre", "EX DRAGON · 32 PRERELEASE", 317.48, "PC"),
 ("hprev", "HOLON PHANTOMS · 8 REVERSE HOLO", 276.50, "PC"),
 ("gio1st", "GYM CHALLENGE · GIOVANNI'S 1ST EDITION", 225.00, "PC"),
 ("rumble", "POKEMON RUMBLE · 6", 208.75, "PC"),
 ("sky", "SKYRIDGE · 11", 199.99, "PC"),
 ("hgss123", "HEARTGOLD SOULSILVER · 123 SECRET", 189.50, "PC"),
 ("hp8", "HOLON PHANTOMS · 8 HOLO", 180.00, "PC"),
 ("evopre", "EVOLUTIONS · 34 PRERELEASE", 178.70, "PC"),
 ("dark1st", "TEAM ROCKET · 8 DARK 1ST EDITION", 167.75, "PC"),
 ("deoxrev", "EX DEOXYS · 8 REVERSE HOLO", 164.83, "PC"),
 ("frlg", "FIRERED & LEAFGREEN · 109 EX", 159.65, "PC"),
 ("bkp123", "BREAKPOINT · 123 EX SECRET", 140.00, "PC"),
 ("deox", "EX DEOXYS · 8 HOLO", 119.54, "PC"),
 ("giounl", "GYM CHALLENGE · 5 GIOVANNI'S", 95.17, "PC"),
 ("gxsecret", "CRIMSON INVASION · 112 GX SECRET", 85.40, "TCG"),
 ("mistyunl", "GYM CHALLENGE · 13 MISTY'S", 81.18, "PC"),
 ("mgy115", "BREAKPOINT · 115 M EX FULL ART", 80.01, "PC"),
]
CW = 366
BGSRC, BGBOX, BGFOCUS = os.environ.get("BGSRC", "goldstar_alt"), (0.10, 0.11, 0.90, 0.47), (0.55, 0.5)
def text(img, cx, y, t, f, fill, blur=5, dy=3, stroke=3):
    bb = f.getbbox(t, stroke_width=stroke); im = Image.new("RGBA", (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), t, font=f, fill=fill, stroke_width=stroke, stroke_fill=(8, 10, 16)); shadow_paste(img, im, cx - im.width / 2, y, blur=blur, dy=dy, alpha=215)
def fitfont(t, kind, size, maxw):
    f = font(kind, size)
    while f.getlength(t) > maxw: size -= 1; f = font(kind, size)
    return f
_c = {}
def card(n):
    if n not in _c: _c[n] = cutout(os.path.join(D, "src", n + ".png"), CW)
    return _c[n]
def foot(img):
    lk = lockup(30); img.alpha_composite(lk, ((W - lk.width) // 2, H - 46))
def grid_bg(group):
    """Blurred, bright collage of the slide's own four cards."""
    b = Image.new("RGB", (W, H))
    for k, c in enumerate(group):
        a = Image.open(os.path.join(D, "src", c[0] + ".png")).convert("RGB"); x0, y0 = a.width * 0.12, a.height * 0.13
        a = a.crop((int(x0), int(y0), int(a.width - x0), int(a.height * 0.52))).resize((W // 2, H // 2)); b.paste(a, ((k % 2) * W // 2, (k // 2) * H // 2))
    b = b.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BICUBIC)
    b = ImageEnhance.Color(b).enhance(1.35); b = ImageEnhance.Brightness(b).enhance(0.9)
    return b.convert("RGBA")
def slide(group):
    img = grid_bg(group); xs = (290, 790); rows = (66, 698)
    for k, (n, lab, price, _) in enumerate(group):
        cx = xs[k % 2]; top = rows[k // 2]; cd = card(n)
        text(img, cx, top - 46, lab, fitfont(lab, "anton", 33, 452), WHITE, stroke=3)
        shadow_paste(img, cd, cx - cd.width / 2, top, blur=16, dy=10, alpha=190)
        p = f"RAW: ${price:,.2f}"; text(img, cx, top + cd.height + 8, p, fitfont(p, "anton", 50, 470), GREEN, stroke=3)
    foot(img); return img.convert("RGB")
def cover():
    """v2: the three best-known Gyarados cards, large and overlapping, on a bright water-blue burst; text kept low."""
    import math
    # background (Dec 24 recipe): a Gyarados card's own art blown up, lightly blurred and bright, then light rays and a glow behind the cards
    h = Image.open(os.path.join(D, "src", BGSRC + ".png")).convert("RGB"); bx = BGBOX
    art = h.crop((int(h.width * bx[0]), int(h.height * bx[1]), int(h.width * bx[2]), int(h.height * bx[3])))
    img = ImageEnhance.Brightness(ImageEnhance.Color(cover_crop(art, W, H, BGFOCUS).filter(ImageFilter.GaussianBlur(9))).enhance(1.35)).enhance(1.06).convert("RGBA")
    S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy, R = W / 2, 520, 2000
    for k in range(0, 360, 20):
        a0, a1 = math.radians(k - 5), math.radians(k + 5)
        rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 255, 255, 40))
    img.alpha_composite(rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)))
    yy, xx = np.mgrid[0:H, 0:W]; gl = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 640) ** 2)); gw = Image.new("RGBA", (W, H), (255, 250, 220, 0)); gw.putalpha(Image.fromarray((gl * 95).astype(np.uint8))); img.alpha_composite(gw)
    def big(n, w): return cutout(os.path.join(D, "src", n + ".png"), w)
    place(img, big("shining1st_hi", 486), 262, 520, ang=9, blur=24, dy=14, alpha=190)
    place(img, big("base1st_hi", 486), 818, 520, ang=-9, blur=24, dy=14, alpha=190)
    place(img, big("goldstar", 610), W / 2, 486, ang=-2, blur=30, dy=18, alpha=200)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for y in range(800, H):
        u = min(1, (y - 800) / 240); sd.line([(0, y), (W, y)], fill=(6, 8, 16, int(165 * u * u * (3 - 2 * u))))
    img.alpha_composite(sh)
    place(img, tag("RAW: $3,855", 62, (222, 34, 40)), 846, 846, ang=-5)
    place(img, gtext("GYARADOS", 250, (255, 240, 110), (255, 170, 0), stroke=14, maxw=1020), W / 2, 1014, blur=16, dy=10, alpha=230)
    place(img, gtext("CARD PRICE GUIDE", 118, (255, 255, 255), (232, 238, 246), stroke=9, maxw=900), W / 2, 1178, blur=12, dy=6)
    text(img, W / 2, 1238, "28 ENGLISH GYARADOS WORTH $80+", fitfont("28 ENGLISH GYARADOS WORTH $80+", "anton", 40, 900), WHITE, stroke=3)
    foot(img); return img.convert("RGB")
def cover3():
    """v3 (the Dec 24 reel-cover recipe): one huge card on blown-up card art, red tag, yellow price, white title; text low."""
    import math
    h = Image.open(os.path.join(D, "src", BGSRC + ".png")).convert("RGB"); bx = BGBOX
    art = h.crop((int(h.width * bx[0]), int(h.height * bx[1]), int(h.width * bx[2]), int(h.height * bx[3])))
    img = ImageEnhance.Brightness(ImageEnhance.Color(cover_crop(art, W, H, BGFOCUS).filter(ImageFilter.GaussianBlur(9))).enhance(1.35)).enhance(1.06).convert("RGBA")
    S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy, R = W / 2, 540, 2000
    for k in range(0, 360, 20):
        a0, a1 = math.radians(k - 5), math.radians(k + 5)
        rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 255, 255, 40))
    img.alpha_composite(rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)))
    yy, xx = np.mgrid[0:H, 0:W]; gl = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 640) ** 2)); gw = Image.new("RGBA", (W, H), (255, 250, 220, 0)); gw.putalpha(Image.fromarray((gl * 95).astype(np.uint8))); img.alpha_composite(gw)
    hero = Image.open(os.path.join(D, "src", "goldstar_alt.png")); hero = hero.resize((800, round(800 * hero.height / hero.width)), Image.LANCZOS)
    place(img, hero, W / 2 + 4, 606, ang=-4, blur=30, dy=18, alpha=190)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for y in range(830, H):
        u = min(1, (y - 830) / 260); sd.line([(0, y), (W, y)], fill=(6, 8, 16, int(160 * u * u * (3 - 2 * u))))
    img.alpha_composite(sh)
    place(img, tag("WORTH UP TO", 62, (222, 34, 40)), 330, 868, ang=4)
    place(img, gtext("$3,855", 250, (255, 240, 110), (255, 170, 0), stroke=14, maxw=1000), W / 2, 1012, ang=2, blur=16, dy=10, alpha=230)
    place(img, gtext("GYARADOS PRICE GUIDE", 118, (255, 255, 255), (232, 238, 246), stroke=10, maxw=1010), W / 2, 1190, blur=12, dy=6)
    foot(img); return img.convert("RGB")
def cover4():
    """v4: the art-crop style of the first cover, with the Gold Star's own art (Alt's scan of a graded copy, art window at full resolution)."""
    a = Image.open(os.path.join(D, "src", "goldstar_art.jpg")).convert("RGB")
    art = a.crop((222, 99, 1050, 787)); art = art.resize((W, round(art.height * W / art.width)), Image.LANCZOS)
    art = Image.fromarray(cv2.edgePreservingFilter(np.array(art), flags=1, sigma_s=18, sigma_r=0.16)).filter(ImageFilter.UnsharpMask(2, 60, 2))
    art = ImageEnhance.Contrast(ImageEnhance.Color(art).enhance(1.18)).enhance(1.05)
    img = Image.new("RGB", (W, H)); ext = art.resize((W, H)).filter(ImageFilter.GaussianBlur(40)); img.paste(ext, (0, 0)); img.paste(art, (0, 0)); img = img.convert("RGBA")
    fade = Image.new("L", (W, H), 0); fd = ImageDraw.Draw(fade); y0 = art.height - 200
    for y in range(y0, H): u = min(1, (y - y0) / 200); fd.line([(0, y), (W, y)], fill=int(255 * u * u * (3 - 2 * u)))
    low = ImageEnhance.Brightness(ext).enhance(0.62).convert("RGBA"); low.putalpha(fade); img.alpha_composite(low)
    place(img, gtext("GYARADOS", 250, (255, 240, 110), (255, 150, 20), stroke=13, maxw=1020), W / 2, 950, blur=16, dy=10, alpha=230)
    place(img, gtext("CARD PRICE GUIDE", 118, (255, 255, 255), (232, 238, 246), stroke=9, maxw=900), W / 2, 1122, blur=12, dy=6)
    text(img, W / 2, 1196, "28 ENGLISH GYARADOS WORTH $80+", fitfont("28 ENGLISH GYARADOS WORTH $80+", "anton", 46, 900), WHITE, stroke=3)
    foot(img); return img.convert("RGB")
def cover5():
    """v5: art-crop style with the blue XY60 Ancient Origins prerelease Gyarados art (Goldin's full-resolution scan of a graded copy).
    The crop sits to the right of the Ancient Origins stamp, and the lower edge (where that copy's STAFF stamp is) lies under the title fade,
    so no stamp shows and nothing is painted in."""
    # Dec 26 enhancement: the scan crop (native x 330-1060, y 60-730) upscaled 4x with Real-ESRGAN (anime 6B model, sr/sr.py), then sized down to the cover
    A = Image.open(os.path.join(D, "src", "xy60_art_sr.png")).convert("RGB")
    art = A.crop((180, 180, 2908, 2452)); art = art.resize((W, round(art.height * W / art.width)), Image.LANCZOS)
    art = ImageEnhance.Contrast(ImageEnhance.Color(art).enhance(1.15)).enhance(1.04)
    img = Image.new("RGB", (W, H)); ext = art.resize((W, H)).filter(ImageFilter.GaussianBlur(40)); img.paste(ext, (0, 0)); img.paste(art, (0, 0)); img = img.convert("RGBA")
    yy = np.mgrid[0:H, 0:W][0].astype(np.float32); y0 = art.height - 225
    u = np.clip((yy - y0) / 190, 0, 1); f = u * u * (3 - 2 * u)
    low = ImageEnhance.Brightness(ext).enhance(0.62).convert("RGBA"); low.putalpha(Image.fromarray((f * 255).astype(np.uint8))); img.alpha_composite(low)
    place(img, gtext("GYARADOS", 250, (255, 240, 110), (255, 150, 20), stroke=13, maxw=1020), W / 2, 950, blur=16, dy=10, alpha=230)
    place(img, gtext("CARD PRICE GUIDE", 118, (255, 255, 255), (232, 238, 246), stroke=9, maxw=900), W / 2, 1122, blur=12, dy=6)
    text(img, W / 2, 1196, "28 ENGLISH GYARADOS WORTH $80+", fitfont("28 ENGLISH GYARADOS WORTH $80+", "anton", 46, 900), WHITE, stroke=3)
    foot(img); return img.convert("RGB")
if __name__ == "__main__":
    order = CARDS[::-1]; groups = [order[i:i + 4] for i in range(0, 28, 4)]
    slides = [cover5()] + [slide(g) for g in groups] + [Image.open("/home/claude/tcgquant-media/posts/2026-12-19-blastoise/08-data.jpg").convert("RGB")]
    names = [f"{i:02d}.jpg" for i in range(8)] + ["08-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    tb = ImageEnhance.Brightness(slides[0].resize((W * 1920 // H + 2, 1920)).crop(((W * 1920 // H + 2 - W) // 2, 0, (W * 1920 // H + 2 - W) // 2 + W, 1920)).filter(ImageFilter.GaussianBlur(22))).enhance(0.55)
    m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
    for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
    for i, s in enumerate(slides): b = tb.copy(); b.paste(s, (0, (1920 - H) // 2), m); b.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (5 * 438, 2 * 546), (24, 24, 24))
    for i, s in enumerate(slides): sh.paste(s.resize((432, 540)), ((i % 5) * 438, (i // 5) * 546))
    sh.save(os.path.join(D, "overview.jpg"), quality=88); print("ok")
