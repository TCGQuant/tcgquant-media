"""Dec 28: 'You have $9 to spend on 4+ cards' budget pick post, Full Art Trainers edition (Facebook single post, 1080x1350).
Tiers follow TCGplayer market price (via TCG Quant, Dec 28 2026): most valuable three cost $4 each, then $3, $2, $1."""
import os, sys, math, random, numpy as np
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-28"); sys.path.insert(0, "/home/claude/daily/2026-12-26/reel")
from race import font, shadow_paste, lockup, GREEN, WHITE, skew_text
from cutlib import cutout, cutcard
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1350; RAW = os.path.join(D, "..", "raw")
CARDS = [  # (tcgplayer id, name, market price) - 6 female and 6 male trainers
 (195296, "Misty's Favor Full Art 235/236 Unified Minds", 378.50), (201651, "Rosa Full Art 236/236 Cosmic Eclipse", 241.56), (201346, "Red & Blue Full Art 234/236 Cosmic Eclipse", 221.90),
 (157764, "Cynthia Full Art 148/156 Ultra Prism", 219.57), (550264, "Perrin SIR 220/167 Twilight Masquerade", 124.57), (201979, "N's Resolve Full Art 232/236 Cosmic Eclipse", 122.25),
 (183925, "Brock's Grit Full Art 172/181 Team Up", 66.57), (542932, "Morty's Conviction SIR 211/162 Temporal Forces", 52.23), (138609, "Acerola Full Art 142/147 Burning Shadows", 51.93),
 (171017, "Steven's Resolve Full Art 165/168 Celestial Storm", 51.64), (208496, "Marnie Full Art 200/202 Sword & Shield", 25.52), (550262, "Kieran SIR 218/167 Twilight Masquerade", 20.28),
]
assert [c[2] for c in CARDS] == sorted([c[2] for c in CARDS], reverse=True)
def text(img, cx, y, t, f, fill, stroke=4, blur=6, dy=4, slant=0.0):
    im = skew_text(t, f, fill, slant=slant, stroke=stroke, stroke_fill=(8, 10, 22)); shadow_paste(img, im, cx - im.width / 2, y, blur=blur, dy=dy, alpha=215); return im
def bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = (yy / H)[..., None]
    c0, c1, c2 = np.array([46, 16, 84], np.float32), np.array([196, 52, 138], np.float32), np.array([255, 164, 142], np.float32)
    g = np.where(v < 0.6, c0 + (c1 - c0) * (v / 0.6), c1 + (c2 - c1) * ((v - 0.6) / 0.4))
    r = np.sqrt(((xx - W / 2) / 760) ** 2 + ((yy - H * 1.02) / 700) ** 2)[..., None]; g = g + np.array([255, 206, 190], np.float32) * np.clip(1 - r, 0, 1) ** 1.6 * 0.7
    img = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA")
    S = 2; rays = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy, R = W / 2, H * 1.02, 2200
    for k in range(184, 360, 11):
        a0, a1 = math.radians(k - 2.6), math.radians(k + 2.6)
        rd.polygon([(cx * S, cy * S), ((cx + R * math.cos(a0)) * S, (cy + R * math.sin(a0)) * S), ((cx + R * math.cos(a1)) * S, (cy + R * math.sin(a1)) * S)], fill=(255, 226, 236, 26))
    img.alpha_composite(rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(4)))
    rnd = random.Random(28); bk = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd_ = ImageDraw.Draw(bk)
    for _ in range(38):   # soft out-of-focus lights
        x, y, rr = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(18, 62); bd_.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, rnd.randint(190, 235), rnd.randint(215, 250), rnd.randint(22, 52)))
    img.alpha_composite(bk.filter(ImageFilter.GaussianBlur(7)))
    st = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    for _ in range(170):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H * 0.62); rr = rnd.choice([1, 1, 1.5, 2, 2.6]); a = int(rnd.uniform(110, 255) * (1 - y / (H * 0.7)))
        sd.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 250, 235, a))
    for (x, y, rr) in ((120, 80, 9), (955, 196, 7), (60, 248, 6), (1010, 60, 6)):
        sd.polygon([(x, y - rr * 2.4), (x + rr * 0.45, y - rr * 0.45), (x + rr * 2.4, y), (x + rr * 0.45, y + rr * 0.45), (x, y + rr * 2.4), (x - rr * 0.45, y + rr * 0.45), (x - rr * 2.4, y), (x - rr * 0.45, y - rr * 0.45)], fill=(255, 248, 220, 235))
    img.alpha_composite(st); return img
def badge(n, r=21):
    S = 4; im = Image.new("RGBA", (2 * r * S, 2 * r * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 2 * r * S - 1, 2 * r * S - 1), fill=(8, 10, 22, 255)); d.ellipse((3 * S, 3 * S, 2 * r * S - 1 - 3 * S, 2 * r * S - 1 - 3 * S), fill=GREEN + (255,))
    f = font("Bold", 24 * S if n < 10 else 21 * S); d.text((r * S, r * S + S), str(n), font=f, fill=(8, 10, 22), anchor="mm"); return im.resize((2 * r, 2 * r), Image.LANCZOS)
def make():
    img = bg()
    lk = lockup(28); img.alpha_composite(lk, (W - lk.width - 26, 20))
    text(img, W / 2, 50, "YOU HAVE $9 TO SPEND ON 4+ CARDS", font("anton", 76), WHITE, stroke=5)
    text(img, W / 2, 140, "FULL ART TRAINERS", font("anton", 82), GREEN, stroke=5, slant=0.12)
    cw = 240; colw = 258; x0 = (W - 4 * colw) / 2; tiers = [("$4", "1-2-3"), ("$3", "4-5-6"), ("$2", "7-8-9"), ("$1", "10-11-12")]
    top = 312; rh = 339
    for c in range(4):
        cx = x0 + colw * c + colw / 2
        a = skew_text(tiers[c][0], font("anton", 66), WHITE, stroke=4, stroke_fill=(8, 10, 22)); b = skew_text(tiers[c][1], font("anton", 38), GREEN, stroke=3, stroke_fill=(8, 10, 22))
        tw = a.width + 6 + b.width; shadow_paste(img, a, cx - tw / 2, 238, blur=6, dy=4, alpha=215); shadow_paste(img, b, cx - tw / 2 + a.width + 6, 238 + a.height - b.height - 4, blur=5, dy=3, alpha=215)
        for r in range(3):
            n = c * 3 + r; cd = cutcard(os.path.join(RAW, f"t_{CARDS[n][0]}.jpg"), cw); y = top + r * rh
            shadow_paste(img, cd, cx - cw / 2, y, blur=12, dy=7, alpha=190)
            bd = badge(n + 1); shadow_paste(img, bd, cx - cw / 2 - 9, y - 9, blur=5, dy=3, alpha=200)
    return img.convert("RGB")
if __name__ == "__main__":
    im = make(); im.save(os.path.join(D, "post.jpg"), quality=94); im.resize((648, 810)).save("/tmp/budget.jpg", quality=88); print("ok")
