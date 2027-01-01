"""Jan 1 2027: $9 budget pick post, Starter Pokemon edition (Facebook single post, 1080x1350). Tiers follow TCGplayer market price via TCG Quant."""
import os, sys, math, random, cv2, numpy as np
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2027-01-01")
from race import font, shadow_paste, lockup, GREEN, WHITE, skew_text
from cutlib import cutcard
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1350; RAW = os.path.join(D, "..", "raw")
CARDS = [  # (tcgplayer id, name, market price Jan 1 2027). Grayson Jan 1: starters only, no evolutions; one card per Pokemon
 (567429, "Squirtle IR 148/142 Stellar Crown", 93.80), (512035, "Charmander 044 Obsidian Flames ETB promo", 50.69), (567418, "Bulbasaur IR 143/142 Stellar Crown", 80.57),
 (642217, "Oshawott IR 105/086 White Flare", 68.01), (201350, "Piplup Secret 239/236 Cosmic Eclipse", 62.07), (497599, "Sprigatito IR 196/193 Paldea Evolved", 45.86),
 (497604, "Fuecoco IR 201/193 Paldea Evolved", 38.99), (542888, "Litten IR 167/162 Temporal Forces", 38.55), (642211, "Tepig IR 096/086 White Flare", 22.15),
 (642536, "Snivy IR 087/086 Black Bolt", 18.73), (497609, "Quaxly IR 206/193 Paldea Evolved", 15.32), (693489, "Froakie IR 088/086 Chaos Rising", 3.82),
]
LIB = set()
# Grayson picked the ETB promo Charmander for the $4 tier (keeps the original three together), so tiers no longer follow price strictly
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
    """grass, fire and water: deep green to ember orange to ocean blue, with leaves, embers and bubbles"""
    rng = np.random.default_rng(11); rnd = random.Random(11); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); n = np.zeros((H, W), np.float32)
    for k, amp in ((3, 1.0), (6, .6), (12, .35), (24, .18)): n += amp * cv2.resize(rng.random((k + 2, k + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    n = (n - n.min()) / (n.max() - n.min()); u = np.clip(xx / W + (n - .5) * .34, 0, 1); stops = [(0, (10, 92, 44)), (.24, (34, 140, 52)), (.42, (206, 92, 20)), (.58, (232, 72, 26)), (.76, (16, 92, 190)), (1, (10, 48, 138))]
    g = np.stack([np.interp(u, [q[0] for q in stops], [q[1][c] for q in stops]) for c in range(3)], -1); g = g * (.52 + .66 * n)[..., None]; img = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA")
    S = 2; lay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(34):                                                    # leaves (left)
        x, y, r, a = rnd.uniform(-10, 330) * S, rnd.uniform(0, H) * S, rnd.uniform(12, 30) * S, rnd.uniform(0, 6.28); P = []
        for t in range(25): v = t / 24; P.append((v * 2 - 1, math.sin(math.pi * v) * .42))
        for t in range(25): v = 1 - t / 24; P.append((v * 2 - 1, -math.sin(math.pi * v) * .42))
        pt = [(x + r * (p * math.cos(a) - q * math.sin(a)), y + r * (p * math.sin(a) + q * math.cos(a))) for p, q in P]; d.polygon(pt, fill=(rnd.randint(90, 160), 230, 90, rnd.randint(90, 170))); d.line([pt[0], pt[24]], fill=(20, 90, 40, 150), width=S)
    for _ in range(170):                                                   # embers (middle)
        x, y, r = rnd.gauss(W * .5, 130) * S, rnd.uniform(0, H) * S, rnd.choice([1.5, 2, 3, 4.5]) * S; d.ellipse((x - r, y - r * 1.5, x + r, y + r * 1.5), fill=(255, rnd.randint(170, 235), 90, rnd.randint(120, 240)))
    for _ in range(60):                                                    # bubbles (right)
        x, y, r = rnd.uniform(760, W + 10) * S, rnd.uniform(0, H) * S, rnd.choice([5, 8, 12, 18]) * S; d.ellipse((x - r, y - r, x + r, y + r), fill=(190, 235, 255, 30), outline=(220, 245, 255, 190), width=2 * S); d.ellipse((x - r * .5, y - r * .6, x - r * .1, y - r * .2), fill=(255, 255, 255, 220))
    lay = lay.resize((W, H), Image.LANCZOS); img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(7))); img.alpha_composite(lay)
    k = Image.new("RGBA", (W, H), (6, 8, 26, 0)); k.putalpha(Image.fromarray((np.clip(1 - np.abs(yy - 140) / 230, 0, 1) * 150).astype(np.uint8))); img.alpha_composite(k); return img
def badge(n, r=21):
    S = 4; im = Image.new("RGBA", (2 * r * S, 2 * r * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 2 * r * S - 1, 2 * r * S - 1), fill=(8, 10, 22, 255)); d.ellipse((3 * S, 3 * S, 2 * r * S - 1 - 3 * S, 2 * r * S - 1 - 3 * S), fill=GREEN + (255,))
    f = font("Bold", 24 * S if n < 10 else 21 * S); d.text((r * S, r * S + S), str(n), font=f, fill=(8, 10, 22), anchor="mm"); return im.resize((2 * r, 2 * r), Image.LANCZOS)
def make():
    img = bg()
    lk = lockup(28); img.alpha_composite(lk, (W - lk.width - 26, 20))
    text(img, W / 2, 50, "YOU HAVE $9 TO SPEND ON 4+ CARDS", font("anton", 76), WHITE, stroke=5)
    text(img, W / 2, 140, "STARTER POKEMON EDITION", font("anton", 82), (255, 208, 92), stroke=5, slant=0.12)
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
