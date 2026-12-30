"""Dec 30: 'You have $9 to spend on 4+ cards' budget pick post, Best of 2026 edition (Facebook single post, 1080x1350).
Cards: top chase cards from the sets released in 2026 (Ascended Heroes left out: its top 15 ran on Dec 29).
Tiers follow TCGplayer market price (via TCG Quant, Dec 30 2026): most valuable three cost $4 each, then $3, $2, $1."""
import os, sys, math, random, numpy as np
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-30")
from race import font, shadow_paste, lockup, GREEN, WHITE, skew_text
from cutlib import cutcard
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1350; RAW = os.path.join(D, "..", "raw")
CARDS = [  # (tcgplayer id, name, market price). Dec 30 afternoon (Grayson): trainers and the gold Darkrai swapped for Mega Gengar ex SIR and the Umbreon / Espeon 30th Celebration UPC promos
 (676096, "Mega Gengar ex SIR 284/217 Ascended Heroes", 632.97), (728061, "Mega Rayquaza ex SIR 138/103 Delta Reign", 247.59), (693517, "Mega Greninja ex SIR 116/086 Chaos Rising", 117.68),
 (684342, "Meowth ex SIR 121/088 Perfect Order", 77.34), (704874, "Morpeko ex SIR 117/084 Pitch Black", 56.54), (713259, "Umbreon ex 110 30th Celebration UPC promo", 48.90),
 (684338, "Mega Zygarde ex SIR 120/088 Perfect Order", 38.37), (684385, "Mega Clefable ex SIR 119/088 Perfect Order", 34.09), (704871, "Mega Zeraora ex SIR 114/084 Pitch Black", 33.93),
 (693465, "Cinccino ex SIR 119/086 Chaos Rising", 33.15), (684362, "Mega Starmie ex SIR 118/088 Perfect Order", 29.73), (713258, "Espeon ex 108 30th Celebration UPC promo", 29.30),
]
LIB = {713258, 713259}   # approved cutouts already in the library
assert [c[2] for c in CARDS] == sorted([c[2] for c in CARDS], reverse=True)
def text(img, cx, y, t, f, fill, stroke=4, blur=6, dy=4, slant=0.0):
    im = skew_text(t, f, fill, slant=slant, stroke=stroke, stroke_fill=(8, 10, 22)); shadow_paste(img, im, cx - im.width / 2, y, blur=blur, dy=dy, alpha=215); return im
def burst(layer, cx, cy, R, col, rnd, n=46):
    S = 2; im = Image.new("RGBA", (int(R * 2.4 * S), int(R * 2.4 * S)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = R * 1.2 * S
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-0.05, 0.05); r1 = R * S * rnd.uniform(0.82, 1.0); r0 = R * S * rnd.uniform(0.10, 0.24)
        for t in range(14):                                         # streak that brightens towards its tip
            u0, u1 = t / 14, (t + 1) / 14; al = int(40 + 215 * u1 ** 1.6)
            d.line([(c + math.cos(a) * (r0 + (r1 - r0) * u0), c + math.sin(a) * (r0 + (r1 - r0) * u0) + 26 * S * u0 * u0), (c + math.cos(a) * (r0 + (r1 - r0) * u1), c + math.sin(a) * (r0 + (r1 - r0) * u1) + 26 * S * u1 * u1)], fill=col + (al,), width=int(3 * S))
        x, y = c + math.cos(a) * r1, c + math.sin(a) * r1 + 26 * S; d.ellipse((x - 5 * S, y - 5 * S, x + 5 * S, y + 5 * S), fill=(255, 255, 255, 255))
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS); glow = im.filter(ImageFilter.GaussianBlur(9))
    for g in (glow, glow, im): layer.alpha_composite(g, (int(cx - im.width / 2), int(cy - im.height / 2)))
def bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = (yy / H)[..., None]
    c0, c1, c2 = np.array([9, 12, 40], np.float32), np.array([30, 24, 96], np.float32), np.array([18, 92, 96], np.float32)
    g = np.where(v < 0.55, c0 + (c1 - c0) * (v / 0.55), c1 + (c2 - c1) * ((v - 0.55) / 0.45))
    img = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA"); rnd = random.Random(2027)
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    for _ in range(220):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); rr = rnd.choice([1, 1, 1.5, 2]); sd.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 250, 235, int(rnd.uniform(70, 210))))
    img.alpha_composite(st); fw = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for cx, cy, R, col in ((120, 150, 190, (255, 208, 92)), (975, 120, 170, (255, 104, 150)), (545, 40, 150, (64, 230, 150)), (40, 760, 210, (120, 190, 255)), (1050, 700, 220, (255, 208, 92)), (300, 1290, 200, (255, 104, 150)), (820, 1300, 210, (64, 230, 150)), (560, 690, 250, (150, 130, 255))):
        burst(fw, cx, cy, R, col, rnd)
    fw.putalpha(fw.getchannel("A").point(lambda a: int(a * 0.62))); img.alpha_composite(fw)
    d = Image.new("RGBA", (W, H), (6, 8, 26, 0)); d.putalpha(Image.fromarray((np.clip(1 - np.abs(yy - 150) / 190, 0, 1) * 120).astype(np.uint8))); img.alpha_composite(d)   # calm band behind the title
    return img
def badge(n, r=21):
    S = 4; im = Image.new("RGBA", (2 * r * S, 2 * r * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 2 * r * S - 1, 2 * r * S - 1), fill=(8, 10, 22, 255)); d.ellipse((3 * S, 3 * S, 2 * r * S - 1 - 3 * S, 2 * r * S - 1 - 3 * S), fill=GREEN + (255,))
    f = font("Bold", 24 * S if n < 10 else 21 * S); d.text((r * S, r * S + S), str(n), font=f, fill=(8, 10, 22), anchor="mm"); return im.resize((2 * r, 2 * r), Image.LANCZOS)
def make():
    img = bg()
    lk = lockup(28); img.alpha_composite(lk, (W - lk.width - 26, 20))
    text(img, W / 2, 50, "YOU HAVE $9 TO SPEND ON 4+ CARDS", font("anton", 76), WHITE, stroke=5)
    text(img, W / 2, 140, "BEST OF 2026", font("anton", 82), (255, 208, 92), stroke=5, slant=0.12)
    cw = 240; colw = 258; x0 = (W - 4 * colw) / 2; tiers = [("$4", "1-2-3"), ("$3", "4-5-6"), ("$2", "7-8-9"), ("$1", "10-11-12")]
    top = 312; rh = 339
    for c in range(4):
        cx = x0 + colw * c + colw / 2
        a = skew_text(tiers[c][0], font("anton", 66), WHITE, stroke=4, stroke_fill=(8, 10, 22)); b = skew_text(tiers[c][1], font("anton", 38), GREEN, stroke=3, stroke_fill=(8, 10, 22))
        tw = a.width + 6 + b.width; shadow_paste(img, a, cx - tw / 2, 238, blur=6, dy=4, alpha=215); shadow_paste(img, b, cx - tw / 2 + a.width + 6, 238 + a.height - b.height - 4, blur=5, dy=3, alpha=215)
        for r in range(3):
            n = c * 3 + r; cd = (lambda im: im.resize((cw, round(cw * im.height / im.width)), Image.LANCZOS))(Image.open(f"/home/claude/tcgquant-media/library/cards/{CARDS[n][0]}.png").convert("RGBA")) if CARDS[n][0] in LIB else cutcard(os.path.join(RAW, f"t_{CARDS[n][0]}.jpg"), cw); y = top + r * rh
            shadow_paste(img, cd, cx - cw / 2, y, blur=12, dy=7, alpha=190)
            bd = badge(n + 1); shadow_paste(img, bd, cx - cw / 2 - 9, y - 9, blur=5, dy=3, alpha=200)
    return img.convert("RGB")
if __name__ == "__main__":
    im = make(); im.save(os.path.join(D, "post.jpg"), quality=94); im.resize((864, 1080)).save("/tmp/budget.jpg", quality=88); print("ok")
