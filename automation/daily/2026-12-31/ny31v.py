"""Alternate covers/intros for the New Year countdown reel (yellow text kept, Grayson Dec 31). python3 ny31v.py A|B|C [out.mp4]
A = Umbreon, same wording, livelier; B = Latias & Latios with the $4,920 hook; C = three of the ten cards."""
import sys, math, random
sys.path.insert(0, "/home/claude/daily/2026-12-31/car")
import cover3
from ny31 import *
star = cover3.star; LAT, UMB, GIR, MEW = 183899, 246723, 284137, 717609
def hi(pid): return "/home/claude/daily/2026-12-31/raw/t_183899b.png" if pid == LAT else raw(pid)   # upscaled copy of the same card
class Burst:
    """glowing firework: sparks with fading trails, drawn additively"""
    def __init__(s, cx, cy, R, col, t0, seed, n=84, life=2.3):
        r = random.Random(seed); s.cx, s.cy, s.R, s.col, s.t0, s.life = cx, cy, R, col, t0, life
        s.p = [(2 * math.pi * k / n + r.uniform(-.04, .04), (1.0, .60, .84, .40)[k % 4] * r.uniform(.84, 1.08), r.uniform(0, 6)) for k in range(n)]
    def draw(s, d, t):
        u = (t - s.t0) / s.life
        if u <= 0 or u >= 1: return
        e = 1 - (1 - u) ** 3.2; f = 1 - max(0, (u - .5) / .5) ** 1.5; g = 120 * u * u
        for a, q, ph in s.p:
            ca, sa = math.cos(a), math.sin(a); prev = None
            for j in range(9):
                v = e * q * (0.30 + 0.70 * j / 8); x, y = s.cx + ca * s.R * v, s.cy + sa * s.R * v + g * (j / 8) ** 2
                if prev: k = f * (j / 8) ** 1.3; d.line(tuple(2 * v2 for v2 in prev + (x, y)), fill=tuple(int(c * k) for c in s.col), width=4 + round(10 * j / 8))
                prev = (x, y)
            tw = f * (.72 + .28 * math.sin(ph + t * 14)); r = 5.5 * tw + 1; d.ellipse((2 * prev[0] - 2 * r, 2 * prev[1] - 2 * r, 2 * prev[0] + 2 * r, 2 * prev[1] + 2 * r), fill=tuple(int((c * .55 + 255 * .45) * tw) for c in s.col))
def fire(img, bs, t):
    lay = Image.new("RGB", (W * 2, H * 2)); d = ImageDraw.Draw(lay)                                 # drawn at 2x, then reduced, so the sparks have smooth edges
    for b in bs: b.draw(d, t)
    lay = lay.resize((W, H), Image.BOX)
    a = np.asarray(lay).astype(np.float32); sm = np.asarray(lay.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)).astype(np.float32)
    b = np.asarray(img.convert("RGB")).astype(np.float32); o = 255 - (255 - b) * (1 - np.clip(a + sm * 2.2, 0, 255) / 255); return Image.fromarray(o.astype(np.uint8)).convert("RGBA")
PINK, GLD, CY, VI, GR, RE = (255, 44, 150), (255, 170, 40), (30, 190, 255), (150, 70, 255), (30, 240, 150), (255, 60, 60)
def tint(spec):
    yy, xx = np.mgrid[0:H, 0:W]; t = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for cx, cy, rx, ry, col, a in spec: g = Image.new("RGBA", (W, H), col + (0,)); g.putalpha(Image.fromarray((np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)) * a).astype(np.uint8))); t.alpha_composite(g)
    return t
class V(Reel):
    def __init__(s, kind):
        super().__init__(); s.k = kind; hero = {"A": UMB, "B": LAT, "C": UMB}[kind]
        s.hero = cutcard(hi(hero), 900 if kind != "C" else 730).filter(ImageFilter.UnsharpMask(2, 60, 2)); s.side = []
        if kind == "C": s.side = [(cutcard(hi(LAT), 700).filter(ImageFilter.UnsharpMask(2, 50, 2)), 262, 640, 13), (cutcard(hi(MEW), 700).filter(ImageFilter.UnsharpMask(2, 50, 2)), 826, 640, -13)]
        box = {"A": (.10, .10, .62, .50), "B": (.02, .20, .98, .62), "C": (.10, .10, .62, .50)}[kind]; a = Image.open(hi(hero)).convert("RGB"); a = a.crop(tuple(int(v * q) for v, q in zip(box, (a.width, a.height) * 2)))
        s.ibg = ImageEnhance.Brightness(ImageEnhance.Color(cover_crop(a, W + 44, H + 78, (0.5, 0.4)).filter(ImageFilter.GaussianBlur(13))).enhance(1.5)).enhance({"A": .50, "B": .42, "C": .46}[kind]).convert("RGBA")
        cool = [(0, 1750, 700, 700, (60, 20, 150), 210), (1080, 1700, 700, 700, (150, 20, 130), 200), (1080, 100, 520, 700, (150, 40, 220), 190), (0, 60, 520, 620, (20, 60, 200), 170)]
        s.tint = tint(cool if kind != "B" else [(540, 960, 1500, 1500, (40, 14, 110), 150), (0, 200, 560, 800, (20, 70, 230), 215), (1080, 200, 560, 800, (225, 20, 90), 205), (0, 1700, 700, 640, (30, 30, 150), 200), (1080, 1700, 700, 640, (150, 14, 100), 200)])
        cols = {"A": (PINK, GLD, CY, VI, GR, PINK), "B": (CY, PINK, GLD, GLD, RE, CY), "C": (PINK, GLD, CY, VI, GR, PINK)}[kind]
        pos = [(96, 300, 330, -.62), (1000, 250, 360, -.55), (40, 1010, 300, -.75), (1052, 1000, 310, -.60), (530, 90, 330, -.48), (120, 1730, 270, -.60), (980, 1760, 280, -.50)]
        s.bs = [Burst(x, y, R, cols[i % 6], t0, i + 3) for i, (x, y, R, t0) in enumerate(pos)] + [Burst(x, y, R, cols[(i + 2) % 6], .45 + .3 * i, i + 40) for i, (x, y, R) in enumerate([(200, 480, 300), (900, 520, 300), (110, 1000, 280), (980, 960, 280)])]
        s.st = {"A": [(700, 368, 62), (150, 220, 54), (980, 930, 58), (300, 560, 44)], "B": [(548, 470, 84), (112, 960, 58), (990, 190, 56), (966, 960, 46)], "C": [(905, 1010, 56), (70, 470, 54), (1010, 330, 54), (205, 985, 44)]}[kind]
        t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(t)
        for y in range(1060, H): u = min(1, (y - 1060) / 320); fd.line([(0, y), (W, y)], fill=(8, 6, 26, int(165 * u * u * (3 - 2 * u))))
        tg, num, sub, tx = {"A": ("NEW YEAR COUNTDOWN", "2017 - 2026", "MOST EXPENSIVE CARD EVERY YEAR", 350), "B": ("2017 - 2026", "UP TO $4,920", "MOST EXPENSIVE CARD EVERY YEAR", 250), "C": ("NEW YEAR COUNTDOWN", "2017 - 2026", "MOST EXPENSIVE CARD EVERY YEAR", 350)}[kind]
        place(t, tag(tg, 66 if kind != "B" else 74, (222, 34, 40)), tx, 1176, ang=4); place(t, gtext(num, 262, YEL, ORA, stroke=14, maxw=1010), W / 2, 1330, ang=2, blur=18, dy=10, alpha=240)
        place(t, gtext(sub, 124, (255, 255, 255), (236, 240, 248), stroke=11, maxw=1010), W / 2, 1506, blur=12, dy=6); lk = lockup(40); t.alpha_composite(lk, ((W - lk.width) // 2, 1650)); s.front = t
    def hook(s, t):
        u = min(1.0, t / 1.5); ph = 2 * math.pi * t / 2.4; img = s.ibg.crop((22, 39 + int(18 * u), 22 + W, 39 + int(18 * u) + H)); img.alpha_composite(s.over); img.alpha_composite(s.tint); img = fire(img, s.bs, t)
        for im, cx, cy, an in s.side: c = im.rotate(an + .8 * math.sin(ph) * (1 if an > 0 else -1), resample=Image.BICUBIC, expand=True); shadow_paste(img, c, cx - c.width / 2, cy - c.height / 2, blur=26, dy=16, alpha=200)
        sc = 1 + 0.035 * (1 - (1 - min(1.0, t / 2.0)) ** 2); base = -4 if s.k != "C" else -2; cw = int(s.hero.width * sc); card = s.hero.resize((cw, round(cw * s.hero.height / s.hero.width)), Image.LANCZOS).rotate(base + math.sin(ph), resample=Image.BICUBIC, expand=True)
        shadow_paste(img, card, W / 2 + 6 - 4.3 * math.sin(ph) - card.width / 2, (738 if s.k != "C" else 800) - 12 * (1 - math.cos(ph)) - card.height / 2, blur=34, dy=18, alpha=215)
        for i, (x, y, r) in enumerate(s.st): star(img, x, y, r * (.86 + .22 * math.cos(t * 4.2 + i * 1.7) if t > 0 else 1.0), (255, 252, 240))
        img.alpha_composite(s.front); return img
if __name__ == "__main__":
    r = V(sys.argv[1])
    if len(sys.argv) > 2: encode(r.frames(), sys.argv[2])
    else: r.hook(0.0).convert("RGB").save(f"v{sys.argv[1]}.jpg", quality=95)
