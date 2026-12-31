"""New Year's countdown reel (Dec 31 2026): python3 ny31.py out.mp4 [--preview]
Counts down 10 to 1 like the ball drop; every number is a year (2017 to 2026) and shows that year's most expensive card today.
Year = release year of the English set; promos not included. Prices = TCGplayer market (near mint, raw) via TCG Quant, Dec 31 2026."""
import sys, os, random
sys.path.insert(0, "/home/claude/newreels"); sys.path.insert(0, "/home/claude/daily/2026-12-31"); sys.path.insert(0, "/home/claude/daily/2026-12-26/reel")
from common import *
from zard26 import gtext, tag, place
import importlib.util as _iu
_sp = _iu.spec_from_file_location("cutlib31", "/home/claude/daily/2026-12-31/cutlib.py"); _m = _iu.module_from_spec(_sp); _sp.loader.exec_module(_m); cutcard = _m.cutcard
D = os.path.dirname(os.path.abspath(__file__)); RAW = "/home/claude/daily/2026-12-31/raw/"
CARDS = [(2017, 138497, "Charizard GX (Rainbow)", "BURNING SHADOWS 150/147", 829.58), (2018, 157767, "Lillie (Full Art)", "ULTRA PRISM 151/156", 453.16), (2019, 183899, "Latias & Latios GX (Alt Art)", "TEAM UP 170/181", 4919.69),
         (2020, 223078, "Charizard V (Shiny)", "CHAMPION'S PATH 79/73", 219.03), (2021, 246723, "Umbreon VMAX (Alt Art)", "EVOLVING SKIES 215/203", 2051.14), (2022, 284137, "Giratina V (Alt Art)", "LOST ORIGIN 186/196", 771.02),
         (2023, 517045, "Charizard ex (SIR)", "151 199/165", 306.13), (2024, 534919, "Mew ex (SIR)", "PALDEAN FATES 232/091", 737.50), (2025, 610516, "Umbreon ex (SIR)", "PRISMATIC EVOLUTIONS 161/131", 1004.60),
         (2026, 717609, "Mew (RGB Blue)", "30TH CELEBRATION B/RGB", 3855.37)]
FILES = {223078: "t_223078b.jpg"}; N = len(CARDS); HERO = 4
HOOK, XF, SEG, FIN, END = 2.0, 0.25, 1.65, 3.1, 2.5
CW = 590; CH = round(CW * 1.395); CTOP = 536
YEL, ORA, GOLD = (255, 240, 110), (255, 170, 0), (255, 208, 92)
def big(v): return f"${v:,.0f}"
def raw(pid): return RAW + FILES.get(pid, f"t_{pid}.jpg")
def bg_of(pid, bright, blur=22, color=1.35):
    a = Image.open(raw(pid)).convert("RGB"); a = a.crop((int(a.width * .08), int(a.height * .11), int(a.width * .92), int(a.height * .55)))
    return ImageEnhance.Brightness(ImageEnhance.Color(cover_crop(a, W, H, (0.5, 0.45)).filter(ImageFilter.GaussianBlur(blur))).enhance(color)).enhance(bright).convert("RGBA")
class Firework:
    def __init__(s, cx, cy, R, col, t0, rnd, n=44):
        s.cx, s.cy, s.R, s.col, s.t0 = cx, cy, R, col, t0; s.p = [(2 * math.pi * k / n + rnd.uniform(-.05, .05), rnd.uniform(.72, 1.0)) for k in range(n)]
    def draw(s, d, t, k=1.0):
        u = (t - s.t0) / 1.25
        if u <= 0 or u >= 1: return
        e = 1 - (1 - u) ** 3; fade = (1 - max(0, (u - .45) / .55) ** 1.4) * k; g = 90 * u * u
        for a, q in s.p:
            r1 = s.R * e * q; r0 = r1 * (0.45 + 0.5 * u); ca, sa = math.cos(a), math.sin(a); x0, y0, x1, y1 = s.cx + ca * r0, s.cy + sa * r0 + g * .7, s.cx + ca * r1, s.cy + sa * r1 + g
            d.line((x0, y0, x1, y1), fill=s.col + (int(150 * fade),), width=5); d.ellipse((x1 - 6, y1 - 6, x1 + 6, y1 + 6), fill=(255, 250, 235, int(250 * fade)))
def show(fws, img, t, k=1.0):
    lay = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0)); full = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(full)
    for f in fws: f.draw(d, t, k)
    g = full.resize((W // 2, H // 2), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR); img.alpha_composite(g); img.alpha_composite(g); img.alpha_composite(full)
def fw_set(seed, times, zones, R=(210, 330)):
    rnd = random.Random(seed); cols = [(255, 208, 92), (255, 104, 150), (64, 230, 150), (120, 190, 255), (190, 140, 255)]
    return [Firework(rnd.uniform(*z[0]), rnd.uniform(*z[1]), rnd.uniform(*R), cols[(i + seed) % 5], t0, rnd) for i, (t0, z) in enumerate(zip(times, zones))]
class Reel:
    def __init__(s):
        s.card = [cutcard(raw(c[1]), CW) for c in CARDS]; s.bg = [bg_of(c[1], 0.70, color=1.55) for c in CARDS]; s.lock = lockup(60)
        s.year = [gtext(str(c[0]), 196, YEL, ORA, stroke=12) for c in CARDS]; s.num = [gtext(str(N - i), 900, (255, 255, 255), (232, 238, 246), stroke=22, maxw=1060) for i in range(N)]
        s.price = [gtext(big(c[4]), 138, (150, 255, 205), (30, 214, 140), stroke=10, maxw=980) for c in CARDS]
        s.thumb = [cutcard(raw(c[1]), 178) for c in CARDS]
        for th in s.card: assert abs(th.height - CH) < 14, th.size
        s.hero = cutcard(raw(CARDS[HERO][1]), 900).filter(ImageFilter.UnsharpMask(2, 60, 2))
        # cover background (Dec 24 recipe): the hero card's own art, bright and lightly blurred, light rays, plus fireworks
        a = Image.open(raw(CARDS[HERO][1])).convert("RGB"); a = a.crop((int(a.width * .10), int(a.height * .27), int(a.width * .90), int(a.height * .66)))
        s.ibg = ImageEnhance.Brightness(ImageEnhance.Color(cover_crop(a, W + 44, H + 78, (0.5, 0.4)).filter(ImageFilter.GaussianBlur(11))).enhance(1.5)).enhance(1.25).convert("RGBA")
        S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy = W / 2, 760; R = 2400
        for k in range(0, 360, 20):
            a0, a1 = math.radians(k - 5), math.radians(k + 5); rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 255, 255, 40))
        s.over = rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)); yy, xx = np.mgrid[0:H, 0:W]
        gl = np.exp(-(((xx - cx) / 560) ** 2 + ((yy - cy) / 760) ** 2)); g = Image.new("RGBA", (W, H), (255, 244, 250, 0)); g.putalpha(Image.fromarray((gl * 105).astype(np.uint8))); s.over.alpha_composite(g)
        t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(t)
        for y in range(1090, H): u = min(1, (y - 1090) / 300); fd.line([(0, y), (W, y)], fill=(8, 8, 22, int(150 * u * u * (3 - 2 * u))))
        place(t, tag("NEW YEAR COUNTDOWN", 66, (222, 34, 40)), 350, 1176, ang=4)
        place(t, gtext("2017 - 2026", 262, YEL, ORA, stroke=14, maxw=1010), W / 2, 1330, ang=2, blur=16, dy=10, alpha=230)
        place(t, gtext("MOST EXPENSIVE CARD EVERY YEAR", 124, (255, 255, 255), (232, 238, 246), stroke=9, maxw=1010), W / 2, 1506, blur=12, dy=6)
        lk = lockup(40); t.alpha_composite(lk, ((W - lk.width) // 2, 1650)); s.front = t
        s.hfw = fw_set(1, [-0.55, -0.42, 0.25, 0.75], [((130, 200), (240, 330)), ((900, 970), (210, 290)), ((860, 960), (900, 1000)), ((120, 220), (820, 900))])
        s.ffw = fw_set(3, [1.45, 1.6, 1.85, 2.1, 2.3], [((130, 230), (420, 560)), ((860, 960), (380, 520)), ((120, 220), (1050, 1200)), ((870, 960), (1000, 1150)), ((420, 640), (300, 380))])
        s.efw = fw_set(4, [-0.5, -0.2, 0.25, 0.6, 1.0, 1.35, 1.7, 2.0], [((150, 300), (330, 480)), ((800, 930), (300, 460)), ((90, 240), (1500, 1640)), ((840, 980), (1480, 1640)), ((480, 620), (300, 380)), ((60, 160), (1660, 1780)), ((900, 1000), (150, 240)), ((300, 760), (1640, 1780))])
    def hook(s, t):
        u = min(1.0, t / 1.5); ph = 2 * math.pi * t / 2.4; img = s.ibg.crop((22, 39 + int(18 * u), 22 + W, 39 + int(18 * u) + H)); img.alpha_composite(s.over); show(s.hfw, img, t)
        sc = 1 + 0.035 * (1 - (1 - min(1.0, t / 2.0)) ** 2); ang = -4 + math.sin(ph); cw = int(900 * sc)
        card = s.hero.resize((cw, round(cw * s.hero.height / s.hero.width)), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
        shadow_paste(img, card, W / 2 + 6 - 4.3 * math.sin(ph) - card.width / 2, 738 - 12 * (1 - math.cos(ph)) - card.height / 2, blur=30, dy=18, alpha=185); img.alpha_composite(s.front); return img
    def clock(s, img, x, y, n, frac, r=92):
        """round countdown badge: the number, with a ring that empties like a clock"""
        S = 3; im = Image.new("RGBA", (2 * r * S, 2 * r * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = 2 * r * S
        d.ellipse((0, 0, q - 1, q - 1), fill=(10, 12, 26, 255)); d.arc((8 * S, 8 * S, q - 8 * S, q - 8 * S), -90, -90 + 360 * max(0.002, 1 - frac), fill=GOLD + (255,), width=13 * S)
        d.text((r * S, r * S + 2 * S), str(n), font=font("anton", 92 * S), fill=(255, 255, 255), anchor="mm"); im = im.resize((2 * r, 2 * r), Image.LANCZOS); shadow_paste(img, im, x - r, y - r, blur=10, dy=6, alpha=200)
    def seg(s, i, t):
        year, pid, name, sub, v = CARDS[i]; fin = i == N - 1; dur = FIN if fin else SEG; c0, c1 = (0.55, 1.4) if fin else (0.22, 0.72)
        img = s.bg[i].copy(); 
        if fin: show(s.ffw, img, t)
        d = ImageDraw.Draw(img, "RGBA"); img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66)); pill(d, "MOST EXPENSIVE CARD FROM", 312, 33, fill=(10, 14, 30, 235), col=GOLD)
        ph = 2 * math.pi * t / 2.4; e = eout(t / 0.3); y = s.year[i]; z = 1 + 0.25 * (1 - e); yi = y.resize((int(y.width * z), int(y.height * z)), Image.BILINEAR) if e < 1 else y; shadow_paste(img, yi, (W - yi.width) / 2, 432 - yi.height / 2, blur=12, dy=7)
        cd = s.card[i].rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True); cx, cy = W / 2 + 4 * math.sin(ph) + (1 - e) * 900, CTOP + CH / 2 - 7 * (1 - math.cos(ph)); shadow_paste(img, cd, cx - cd.width / 2, cy - cd.height / 2, blur=22, dy=14, alpha=190)
        s.clock(img, 196, CTOP + 70, N - i, min(1, t / dur))
        nm = fit_text(name, "Bold", 980, 50, WHITE); shadow_paste(img, nm, (W - nm.width) // 2, CTOP + CH + 14, blur=6, dy=3); f = font("SemiBold", 31); ctext(d, sub, f, CTOP + CH + 80, (226, 232, 244))
        k = clamp01((t - c0) / (c1 - c0)); k = 1 - (1 - k) ** 3
        if t < c0: p = gtext("$???", 138, (230, 234, 242), (190, 198, 214), stroke=10)
        elif k < 1: p = gtext(big(v * k), 138, (150, 255, 205), (30, 214, 140), stroke=10, maxw=980)
        else: p = s.price[i]; q = eout((t - c1) / 0.22); z = 1.16 - 0.16 * q; p = p.resize((int(p.width * z), int(p.height * z)), Image.LANCZOS) if q < 1 else p
        shadow_paste(img, p, (W - p.width) / 2, CTOP + CH + 194 - p.height / 2, blur=12, dy=7)
        if t < 0.34:   # the number slams through like a ball-drop countdown
            u = t / 0.34; nn = s.num[i]; z = 1.0 - 0.55 * u; nn = nn.resize((int(nn.width * z), int(nn.height * z)), Image.BILINEAR); al = int(255 * (1 - u ** 2.2)); nn.putalpha(nn.getchannel("A").point(lambda q: q * al // 255)); img.alpha_composite(nn, (int(W / 2 + (196 - W / 2) * u ** 2 - nn.width / 2), int(900 + (CTOP + 70 - 900) * u ** 2 - nn.height / 2)))
        site = fit_text("TCGQuant.com", "Bold", 500, 38, GREEN, stroke=3); shadow_paste(img, site, (W - site.width) // 2, 1756, blur=5, dy=2); return img
    def end(s, t):
        img = Image.new("RGBA", (W, H), (10, 10, 34, 255)); 
        if not hasattr(s, "ebg"):
            yy = np.arange(H, dtype=np.float32)[:, None, None] / H; g = np.array([9, 12, 40]) * (1 - yy) + np.array([44, 30, 110]) * yy; s.ebg = Image.fromarray(np.repeat(g, W, 1).astype(np.uint8)).convert("RGBA"); s.hny = gtext("HAPPY NEW YEAR!", 150, YEL, ORA, stroke=11, maxw=1010)
        img = s.ebg.copy(); show(s.efw, img, t); d = ImageDraw.Draw(img, "RGBA"); img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        e = eout(t / 0.35); z = 1.3 - 0.3 * e; h = s.hny.resize((int(s.hny.width * z), int(s.hny.height * z)), Image.BILINEAR) if e < 1 else s.hny; shadow_paste(img, h, (W - h.width) / 2, 400 - h.height / 2, blur=14, dy=8)
        for i, c in enumerate(CARDS):
            k = eout((t - 0.04 * i) / 0.3); r, col = divmod(i, 5); x = 34 + col * 206; y = 560 + r * 470 + (1 - k) * 60; cx = x + 94
            if k <= 0: continue
            th = s.thumb[i]; ctext(d, str(c[0]), font("anton", 60), y - 2, GOLD + (int(255 * k),), cx=cx); shadow_paste(img, th, cx - th.width / 2, y + 84, blur=10, dy=6, alpha=int(170 * k)); ctext(d, big(c[4]), font("anton", 52), y + 346, GREEN + (int(255 * k),), cx=cx)
        if t > 0.8: pill(d, "Which year had the best card?", 1574, 38, fill=(10, 14, 30, 235), col=GOLD)
        site = fit_text("TCGQuant.com", "Bold", 500, 38, GREEN, stroke=3); shadow_paste(img, site, (W - site.width) // 2, 1756, blur=5, dy=2); return img
    def frames(s):
        durs = [SEG] * (N - 1) + [FIN]; st = np.cumsum([0] + durs); total = HOOK + st[-1] + END
        for fi in range(int(total * FPS)):
            t = fi / FPS
            if t < HOOK: yield s.hook(t); continue
            u = t - HOOK; im = s.end(u - st[-1]) if u >= st[-1] else None
            if im is None: i = int(np.searchsorted(st, u, side="right") - 1); im = s.seg(i, u - st[i])
            if u < XF: im = Image.blend(s.hook(t).convert("RGB"), im.convert("RGB"), u / XF)
            yield im
if __name__ == "__main__":
    out = sys.argv[1]; R = Reel(); print("total", HOOK + SEG * (N - 1) + FIN + END)
    if "--preview" in sys.argv:
        ims = [R.hook(0), R.seg(0, 0.08), R.seg(1, 1.2), R.seg(4, 1.2), R.seg(9, 2.3), R.end(2.2)]; ims[0].convert("RGB").save("pv_cover.jpg", quality=94)
        sh = Image.new("RGB", (6 * 366, 640), (20, 20, 20))
        for k, m in enumerate(ims): m.convert("RGB").save(f"pv_{k}.jpg", quality=90); sh.paste(m.convert("RGB").resize((360, 640), Image.LANCZOS), (k * 366, 0))
        sh.save("pv_sheet.jpg", quality=90)
    else: encode(R.frames(), out)
