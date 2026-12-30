"""Dec 29 carousel: '$10,000 into each Pokemon era in January 2026' (data + method in eradata.py). python3 make_era.py"""
import os, sys, math, numpy as np
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-24/reel")
from race import font, shadow_paste, lockup, GREEN, WHITE, cover_crop
import sales26 as S
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageStat
from eradata import ERAS, ORDER, STAKE
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); LIB = "/home/claude/tcgquant-media/library/sealed/"; W, H = 1080, 1350
SHOW = {"XY": ("94623", "evolutions-bb"), "SM": ("175509", "170273"), "SWSH": ("221313", "283389"), "SV": ("476452", "536225"), "MEGA": ("mega-evolution", "654137")}   # Grayson, Dec 29: the regular ME01 box (not the wide Enhanced display) so every slide has the same box shape
DX = {}   # front = the era's best box, back = another top performer
RED = (255, 96, 96)
def big(v): return f"${v:,.0f}"
def pct(x): return f"{x*100:+.1f}%" if abs(x) < 0.005 else f"{x*100:+.0f}%"
_s = {}
def src(k):
    if k not in _s: p = os.path.join(D, "box", k + ".png"); _s[k] = Image.open(p if os.path.exists(p) else LIB + k + ".png").convert("RGBA")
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
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-(((xx - W / 2) / 470) ** 2 + ((yy - cy) / 480) ** 2))
    gl = Image.new("RGBA", (W, H), (255, 244, 220, 0)); gl.putalpha(Image.fromarray((g * 105).astype(np.uint8))); b.alpha_composite(gl); return b
def foot(img):
    lk = lockup(34); img.alpha_composite(lk, ((W - lk.width) // 2, H - 58))
def chip(t, size, fg, bg, outline):
    f = font("Bold", size); tw = int(f.getlength(t)); im = Image.new("RGBA", (tw + 44, size + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, im.width - 2, im.height - 2), (size + 28) // 2, fill=bg, outline=outline, width=3); bb = f.getbbox(t)
    d.text((22 - bb[0], (im.height - (bb[3] - bb[1])) / 2 - bb[1]), t, font=f, fill=fg); return im
def chiprow(img, items, y, gap=16):
    w = sum(i.width for i in items) + gap * (len(items) - 1); x = (W - w) // 2
    for i in items: shadow_paste(img, i, x, y, blur=6, dy=3, alpha=180); x += i.width + gap
def two_boxes(img, front, back, cy, bw, maxh, dx=150, alpha=215):
    bk = fit(back, bw, maxh).rotate(-5, resample=Image.BICUBIC, expand=True); fr = fit(front, bw, maxh).rotate(4, resample=Image.BICUBIC, expand=True)
    shadow_paste(img, bk, int(W / 2 + dx - bk.width / 2), int(cy - 24 - bk.height / 2), blur=28, dy=20, alpha=alpha - 15)
    shadow_paste(img, fr, int(W / 2 - dx - fr.width / 2), int(cy + 18 - fr.height / 2), blur=34, dy=26, alpha=alpha)
    return int(W / 2 - dx - fr.width / 2)
def slide(e):
    TOP, BOX = 138, 640; cy = TOP + BOX / 2; front, back = SHOW[e["k"]]
    img = spot_bg(front, cy); d = ImageDraw.Draw(img, "RGBA")
    S.place(img, S.gtext("$10,000 INTO EACH POKEMON ERA", 70, (255, 255, 255), (232, 238, 246), stroke=6, maxw=1000), W / 2, 70, blur=8, dy=4)
    x0 = two_boxes(img, front, back, cy, 600, 560, dx=DX.get(e["k"], 150))
    S.place(img, S.gtext(f"#{e['rank']}", 150, (120, 255, 200), (40, 214, 150), stroke=10), max(112, x0 - 20), TOP + 66, ang=6, blur=12, dy=6)
    y = TOP + BOX + 22; nm = f"{e['name']} · {e['n']} Booster Boxes"
    text(img, W / 2, y, nm, fitfont(nm, "Bold", 46, 1000), WHITE, stroke=0)
    b, w = e["best"], e["worst"]
    chiprow(img, [chip(f"BEST: {b[0].upper()} {pct(b[1])}", 27, (8, 30, 22), GREEN + (255,), (8, 70, 50, 255)),
                  chip(f"WORST: {w[0].upper()} {pct(w[1])}", 27, (236, 240, 247), (16, 20, 30, 235), (200, 210, 225, 190))], y + 66)
    y0 = y + 142
    d.rounded_rectangle((40, y0, 530, y0 + 196), 26, fill=(16, 20, 30, 220), outline=(200, 210, 225, 150), width=3)
    d.rounded_rectangle((550, y0, 1040, y0 + 196), 26, fill=(16, 20, 30, 220), outline=GREEN + (180,), width=3)
    text(img, 285, y0 + 14, e.get("jl", "JANUARY 2026"), font("Bold", 31), (215, 222, 235), stroke=0, blur=3, dy=1)
    text(img, 795, y0 + 14, "DECEMBER 2026", font("Bold", 31), (190, 255, 220), stroke=0, blur=3, dy=1)
    S.place(img, S.gtext(big(STAKE), 122, (255, 255, 255), (214, 222, 234), stroke=8, maxw=450), 285, y0 + 122, blur=10, dy=5)
    S.place(img, S.gtext(big(e["val"]), 122, (120, 255, 200), (40, 214, 150), stroke=8, maxw=450), 795, y0 + 122, blur=10, dy=5)
    S.place(img, S.gtext(f"UP {e['ret']*100:.0f}% IN 2026", 78, (255, 240, 110), (255, 190, 40), stroke=6, maxw=980), W / 2, y0 + 248, blur=8, dy=4)
    foot(img); return img.convert("RGB")
def board():
    img = spot_bg("94623", 700); d = ImageDraw.Draw(img, "RGBA")
    S.place(img, S.gtext("$10,000 INTO EACH POKEMON ERA", 70, (255, 255, 255), (232, 238, 246), stroke=6, maxw=1000), W / 2, 70, blur=8, dy=4)
    text(img, W / 2, 122, "JANUARY 2026 VS DECEMBER 2026", font("anton", 44), (255, 226, 90), stroke=3)
    n = len(ORDER); top = 200; rh = 202; mx = ORDER[0]["val"]
    for i, e in enumerate(ORDER):
        y = top + i * rh; bh = rh - 18
        d.rounded_rectangle((40, y, 1040, y + bh), 24, fill=(16, 20, 30, 225), outline=(GREEN + (190,)) if i == 0 else (200, 210, 225, 140), width=3)
        b = fit(SHOW[e["k"]][0], 160, 160); shadow_paste(img, b, 70 + (160 - b.width) // 2, y + (bh - b.height) // 2, blur=12, dy=7, alpha=200)
        S.place(img, S.gtext(f"#{e['rank']}", 56, (120, 255, 200), (40, 214, 150), stroke=5), 82, y + 36, ang=6, blur=6, dy=3)
        d.text((262, y + 14), e["name"].upper(), font=font("Bold", 36), fill=WHITE)
        sub = f"{e['n']} booster boxes, {e['years']}" if e["k"] != "MEGA" else "2 booster boxes (the two out before 2026)"
        d.text((262, y + 58), sub, font=font("Bold", 24), fill=(190, 200, 215))
        bx0, bx1, by = 262, 1010, y + 96; s0 = int((bx1 - bx0) * STAKE / mx); bw = int((bx1 - bx0) * e["val"] / mx)
        d.rounded_rectangle((bx0, by, bx1, by + 26), 13, fill=(40, 48, 64, 255)); d.rounded_rectangle((bx0 + s0 - 13, by, bx0 + bw, by + 26), 13, fill=GREEN + (255,)); d.rounded_rectangle((bx0, by, bx0 + s0, by + 26), 13, fill=(150, 160, 178, 255))
        g = S.gtext(big(e["val"]), 52, (120, 255, 200), (40, 214, 150), stroke=5); S.place(img, g, bx0 + g.width / 2 - 6, y + 154, blur=6, dy=3)
        u = S.gtext(f"UP {e['ret']*100:.0f}%", 44, (255, 240, 110), (255, 190, 40), stroke=4); S.place(img, u, bx1 - u.width / 2 + 6, y + 156, blur=6, dy=3)
    text(img, W / 2, top + n * rh - 2, "GREY = THE $10,000 YOU STARTED WITH   ·   GREEN = THE GAIN", font("Bold", 24), (205, 214, 228), stroke=0, blur=3, dy=1)
    text(img, W / 2, top + n * rh + 30, "$10,000 SPLIT EQUALLY ACROSS EVERY BOOSTER BOX IN THE ERA", font("Bold", 24), (205, 214, 228), stroke=0, blur=3, dy=1)
    foot(img); return img.convert("RGB")
def cover(front="247654", back="team-up"):   # Grayson, Dec 29: Fusion Strike and Team Up on the cover
    h = flat(front); art = h.crop((int(h.width * .10), int(h.height * .30), int(h.width * .60), int(h.height * .62)))
    img = ImageEnhance.Brightness(ImageEnhance.Color(cover_crop(art, W, H, (0.5, 0.5)).filter(ImageFilter.GaussianBlur(14))).enhance(1.4)).enhance(1.1).convert("RGBA")
    S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy, R = W / 2, 500, 2000
    for k in range(0, 360, 20):
        a0, a1 = math.radians(k - 5), math.radians(k + 5)
        rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 255, 255, 44))
    img.alpha_composite(rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)))
    yy, xx = np.mgrid[0:H, 0:W]; gl = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 640) ** 2)); gw = Image.new("RGBA", (W, H), (255, 250, 220, 0)); gw.putalpha(Image.fromarray((gl * 100).astype(np.uint8))); img.alpha_composite(gw)
    BW = 700
    bk = fit(back, BW, 1200).rotate(-6, resample=Image.BICUBIC, expand=True); shadow_paste(img, bk, 775 - bk.width // 2, 420 - bk.height // 2, blur=28, dy=18, alpha=200)
    fr = fit(front, BW, 1200).rotate(5, resample=Image.BICUBIC, expand=True); shadow_paste(img, fr, 335 - fr.width // 2, 452 - fr.height // 2, blur=32, dy=20, alpha=210)
    f = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(f)
    for y in range(800, H): u = min(1, (y - 800) / 260); fd.line([(0, y), (W, y)], fill=(6, 8, 16, int(180 * u * u * (3 - 2 * u))))
    img.alpha_composite(f)
    S.place(img, S.tag("IF YOU INVESTED", 58, (222, 34, 40)), 300, 880, ang=4)
    S.place(img, S.gtext("$10,000", 270, (255, 240, 110), (255, 170, 0), stroke=14, maxw=1010), W / 2, 1036, ang=2, blur=16, dy=10, alpha=230)
    S.place(img, S.gtext("INTO EACH POKEMON ERA", 104, (255, 255, 255), (232, 238, 246), stroke=9, maxw=1010), W / 2, 1192, blur=12, dy=6)
    text(img, W / 2, 1244, "JANUARY 2026 VS TODAY: WHICH ERA WON?", font("anton", 40), WHITE, stroke=3)
    foot(img); return img.convert("RGB")
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    slides = [cover()] + [slide(e) for e in ORDER[::-1]] + [board(), Image.open("/home/claude/tcgquant-media/posts/2026-11-23-drops/06-data.jpg").convert("RGB")]
    names = [f"{i:02d}.jpg" for i in range(7)] + ["07-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    a = flat("94623"); sc = max(W / a.width, 1920 / a.height) * 1.05; bg = a.resize((int(a.width * sc) + 2, int(a.height * sc) + 2))
    x = (bg.width - W) // 2; y = (bg.height - 1920) // 2; tb = ImageEnhance.Brightness(bg.crop((x, y, x + W, y + 1920)).filter(ImageFilter.GaussianBlur(16))).enhance(0.5)
    m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
    for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
    for i, s in enumerate(slides): b = tb.copy(); b.paste(s, (0, (1920 - H) // 2), m); b.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (4 * 438, 2 * 546), (24, 24, 24))
    for i, s in enumerate(slides): sh.paste(s.resize((432, 540)), ((i % 4) * 438, (i // 4) * 546))
    sh.save(os.path.join(D, "overview.jpg"), quality=88); print("ok")
