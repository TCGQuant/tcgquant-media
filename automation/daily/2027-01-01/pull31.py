"""Pull it or buy it? python3 pull31.py out.mp4 [--preview] [--part=hook|body]
Odds = TCG Quant per-card pull rate (specific_pull_rate, Jan 1 2027). Pack = TCG Quant loose pack price. Buy = TCGplayer market price (via TCG Quant).
Cost to pull = packs you would open on average (1 / odds) x loose pack price."""
import sys, math, os
sys.path.insert(0, "/home/claude/newreels")
from common import *
from race import cover_crop
from PIL import ImageEnhance
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from zard26 import gtext, tag, place
sys.path.insert(0, os.path.dirname(D))
from cutlib import cutout, cutcard
sys.path.insert(0, "/home/claude/daily/2026-12-31/car")
from cover3 import star

CARDS = [  # countdown: cheapest to pull first
    dict(rank=5, img="zard", name="Mega Charizard X ex", sub="PHANTASMAL FLAMES 125/094", odds=400, pack=11.92, buy=510.44),
    dict(rank=4, img="tmewtwo", name="Team Rocket's Mewtwo ex", sub="DESTINED RIVALS 231/182", odds=1037.7, pack=8.21, buy=315.98),
    dict(rank=3, img="gengar", name="Mega Gengar ex", sub="ASCENDED HEROES 284/217", odds=1540, pack=11.05, buy=636.86),
    dict(rank=2, img="umbreon", name="Umbreon ex", sub="PRISMATIC EVOLUTIONS 161/131", odds=1441.4, pack=13.97, buy=1004.60),
    dict(rank=1, img="rayquaza", name="Rayquaza VMAX (Alt Art)", sub="EVOLVING SKIES 218/203", odds=1992, pack=44.18, buy=1074.58),
]
for c in CARDS:
    c["pull"] = round(c["odds"] * c["pack"]); c["x"] = round(c["pull"] / c["buy"]); c["oddst"] = f"1 IN {int(c['odds'] + 0.5):,} PACKS"
HOOK, XF, SEG, FIN, END = 2.0, 0.3, 3.3, 4.1, 3.2
CW, CH = 560, 782; CTOP = 405
TITLE = "PULL IT OR BUY IT?"
HERO = "rayquaza"
RED = (255, 92, 92)
def big(v): return f"${v:,.0f}"

_src = {}
def src(name):
    if name not in _src: _src[name] = Image.open(os.path.join(D, "src", name + ".png")).convert("RGB")
    return _src[name]

def cut(name, w):
    """Whole card kept (cutlib: geometric rounded mask on the scan edge, radius measured per scan)."""
    return cutcard(os.path.join(D, "src", name + ".png"), w)   # geometric only: rounded rectangle on the measured card edges, nothing inside the card is removed

def chips(img, items, y, size=33, h=58, gap=14):
    f = font("Bold", size); d = ImageDraw.Draw(img, "RGBA"); ws = [d.textlength(t, font=f) + 44 for t, _ in items]
    x = (W - sum(ws) - gap * (len(items) - 1)) / 2
    for (t, hot), w in zip(items, ws):
        d.rounded_rectangle((x + 2, y + 5, x + w + 2, y + h + 5), h / 2, fill=(0, 0, 0, 110))
        if hot: d.rounded_rectangle((x, y, x + w, y + h), h / 2, fill=(240, 244, 250, 255))
        else: d.rounded_rectangle((x, y, x + w, y + h), h / 2, fill=(16, 22, 34, 225), outline=(255, 255, 255, 215), width=2)
        d.text((x + w / 2, y + h / 2 + 1), t, font=f, fill=(14, 20, 32) if hot else (255, 255, 255), anchor="mm"); x += w + gap

class Reel:
    def __init__(s):
        names = [c["img"] for c in CARDS]
        s.hero_c = next(c for c in CARDS if c["img"] == HERO)
        s.hero = cut(HERO, 880).filter(ImageFilter.UnsharpMask(2, 60, 2))
        s.card = {n: cut(n, CW).resize((CW, CH), Image.LANCZOS) for n in names}
        s.bg = {n: dark_bg(src(n).resize((1000, round(1000 * src(n).height / src(n).width))), 0.55) for n in names}
        s.thumb = {n: cut(n, 140).resize((140, 196), Image.LANCZOS) for n in names}
        s.lock = lockup(60)
        # intro background (Dec 24 recipe): the hero card's own art blown up, lightly blurred and bright, then light rays and a warm glow
        h = src(HERO); box = (0.12, 0.155, 0.96, 0.455)
        art = h.crop((int(h.width * box[0]), int(h.height * box[1]), int(h.width * box[2]), int(h.height * box[3])))
        bg = cover_crop(art, W + 44, H + 78, (0.62, 0.5)).filter(ImageFilter.GaussianBlur(11)); s.ibg = ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(1.75)).enhance(1.04).convert("RGBA")
        S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy = W / 2, 800; R = 2400
        for k in range(0, 360, 20):
            a0, a1 = math.radians(k - 5), math.radians(k + 5)
            rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 255, 255, 40))
        s.over = rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
        yy, xx = np.mgrid[0:H, 0:W]; gl = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 700) ** 2)); g = Image.new("RGBA", (W, H), (255, 250, 230, 0)); g.putalpha(Image.fromarray((gl * 95).astype(np.uint8)))
        s.over.alpha_composite(g)
        for cx_, cy_, rx_, ry_, col, a_ in ((0, 1000, 420, 900, (0, 190, 90), 175), (1080, 1000, 420, 900, (255, 30, 130), 165), (540, 1900, 900, 380, (70, 20, 120), 190), (540, 0, 800, 260, (20, 150, 255), 110)):   # green / pink, Rayquaza's own colours
            gg = Image.new("RGBA", (W, H), col + (0,)); gg.putalpha(Image.fromarray((np.exp(-(((xx - cx_) / rx_) ** 2 + ((yy - cy_) / ry_) ** 2)) * a_).astype(np.uint8))); s.over.alpha_composite(gg)
        t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(t)
        for y in range(1120, H):
            u = min(1, (y - 1120) / 300); fd.line([(0, y), (W, y)], fill=(6, 8, 16, int(150 * u * u * (3 - 2 * u))))
        place(t, tag(s.hero_c["oddst"], 56, (244, 246, 250), (14, 18, 28)), 800, 150, ang=-6)
        place(t, tag("COST TO PULL IT", 66, (222, 34, 40)), 372, 1196, ang=4)
        place(t, gtext(big(s.hero_c["pull"]), 262, (255, 240, 110), (255, 170, 0), stroke=14, maxw=1000), W / 2, 1372, ang=2, blur=16, dy=10, alpha=230)
        place(t, gtext(TITLE, 124, (255, 255, 255), (232, 238, 246), stroke=10, maxw=990), W / 2, 1562, blur=12, dy=6)
        lk = lockup(40); t.alpha_composite(lk, ((W - lk.width) // 2, 1668)); s.front = t

    def hook(s, t):
        u = min(1.0, t / 1.5); ph = 2 * math.pi * t / 2.4
        img = s.ibg.crop((22, 39 + int(18 * u), 22 + W, 39 + int(18 * u) + H)); img.alpha_composite(s.over)
        sc = 1 + 0.035 * (1 - (1 - min(1.0, t / 2.0)) ** 2); ang = -4 + 1.0 * math.sin(ph); dx = -4.3 * math.sin(ph); dy = -12 * (1 - math.cos(ph))
        cw = int(880 * sc); card = s.hero.resize((cw, round(cw * s.hero.height / s.hero.width)), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
        shadow_paste(img, card, W / 2 + 6 + dx - card.width / 2, 772 + dy - card.height / 2, blur=30, dy=18, alpha=185)
        for k, (x, y, r) in enumerate(((150, 640, 62), (948, 470, 72), (560, 250, 46))): star(img, x, y, r * (1 + 0.14 * math.sin(t * 4.2 + k * 1.9)), (255, 254, 244))
        img.alpha_composite(s.front); return img

    def seg_frame(s, i, t):
        c = CARDS[i]; fin = i == len(CARDS) - 1; n = c["img"]
        cn0, cn1, by, st = (0.55, 2.0, 2.45, 3.0) if fin else (0.55, 1.5, 1.85, 2.3)
        img = s.bg[n].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        pill(d, "THE HARDEST PULL OF THE FIVE" if fin else f"CHASE CARD {len(CARDS) + 1 - c['rank']} OF {len(CARDS)}", 226, 30,
             fill=(70, 14, 14, 235) if fin else (6, 60, 44, 235), col=(255, 120, 120) if fin else GREEN)
        ttl = fit_text(TITLE, "anton", 960, 100, WHITE, stroke=2); shadow_paste(img, ttl, (W - ttl.width) // 2, 276, blur=8, dy=4)
        ph = 2 * math.pi * t / 2.4
        e = eout(t / 0.4); dx = 4 * math.sin(ph); dy = -9 * (1 - math.cos(ph)) + (1 - e) * 700
        cd = s.card[n]
        if t > by:
            g, pad = glow(cd, GREEN, 24, 1.7); a = eout((t - by) / 0.4)
            g.putalpha(g.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(g, (int(W / 2 + dx - CW / 2 - pad), int(CTOP + dy - pad)))
        rc = cd.rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        shadow_paste(img, rc, W / 2 + dx - rc.width / 2, CTOP + CH / 2 + dy - rc.height / 2, blur=22, dy=14, alpha=175)
        nm = fit_text(c["name"], "Bold", 980, 48, WHITE); shadow_paste(img, nm, (W - nm.width) // 2, CTOP + CH + 12, blur=6, dy=3)
        chips(img, [(c["oddst"], True), (c["sub"], False)], CTOP + CH + 80, size=31)
        # two columns: cost to pull (red, counts up) vs cost to buy (green, pops in)
        y0 = CTOP + CH + 160; lx, rx = 285, 795
        d.rounded_rectangle((40, y0, 530, y0 + 190), 26, fill=(16, 20, 30, 215), outline=(255, 110, 110, 160), width=3)
        d.rounded_rectangle((550, y0, 1040, y0 + 190), 26, fill=(16, 20, 30, 215), outline=GREEN + (170,), width=3)
        ctext(d, "AVG. COST TO PULL IT", font("Bold", 31), y0 + 13, (255, 190, 190), cx=lx)
        ctext(d, "COST TO BUY IT", font("Bold", 31), y0 + 13, (190, 255, 220), cx=rx)
        kk = clamp01((t - cn0) / (cn1 - cn0)); kk = 1 - (1 - kk) ** (4 if fin else 3)
        v = c["pull"] * kk; step = 1000 if c["pull"] > 100000 else 10
        ptxt = "$?,???" if t < cn0 else big(round(v / step) * step if kk < 1 else c["pull"])
        pp = fit_text(ptxt, "anton", 450, 116, RED if t >= cn0 else (200, 208, 222), stroke=2)
        if cn1 <= t: u = eout((t - cn1) / 0.25); z = 1.08 - 0.08 * u; pp = pp.resize((int(pp.width * z), int(pp.height * z)), Image.LANCZOS)
        shadow_paste(img, pp, lx - pp.width // 2, y0 + 116 - pp.height // 2, blur=10, dy=5)
        btxt = "$???" if t < by else big(c["buy"])
        bp = fit_text(btxt, "anton", 450, 116, GREEN if t >= by else (200, 208, 222), stroke=2)
        if t >= by: u = eout((t - by) / 0.25); z = 1.25 - 0.25 * u; bp = bp.resize((int(bp.width * z), int(bp.height * z)), Image.LANCZOS)
        shadow_paste(img, bp, rx - bp.width // 2, y0 + 116 - bp.height // 2, blur=10, dy=5)
        if t >= st:
            a = eout((t - st) / 0.3)
            tx = fit_text(f"BUYING IT IS {c['x']}X CHEAPER", "anton", 900, 64, (255, 226, 90), stroke=2, slant=0.08)
            z = 1.15 - 0.15 * a; tx = tx.resize((int(tx.width * z), int(tx.height * z)), Image.LANCZOS); tx.putalpha(tx.getchannel("A").point(lambda q: int(q * a)))
            shadow_paste(img, tx, (W - tx.width) // 2, y0 + 202 + (72 - tx.height) // 2, blur=8, dy=4, alpha=int(200 * a))
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def end_frame(s, t):
        img = s.bg[HERO].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        ttl = fit_text(TITLE, "anton", 960, 100, WHITE, stroke=2); shadow_paste(img, ttl, (W - ttl.width) // 2, 276, blur=8, dy=4)
        y0, rh = 408, 236
        for i, c in enumerate(CARDS[::-1]):
            k = eout((t - 0.12 * i) / 0.4); y = y0 + i * rh + (1 - k) * 40; al = int(255 * k)
            d.rounded_rectangle((50, y, W - 50, y + rh - 22), 26, fill=(20, 25, 36, int(225 * k)), outline=(255, 255, 255, int(26 * k)), width=2)
            th = s.thumb[c["img"]].copy(); th.putalpha(th.getchannel("A").point(lambda v: v * al // 255)); img.alpha_composite(th, (80, int(y + 9)))
            d.text((250, y + 22), c["name"], font=font("Bold", 38), fill=WHITE + (al,))
            d.text((250, y + 72), f"{c['oddst'].lower()} · {c['sub']}", font=font("SemiBold", 26), fill=(214, 221, 233, al))
            f = font("anton", 62); x = 250
            for txt, col in (("PULL ", (214, 221, 233)), (big(c["pull"]), RED), ("   BUY ", (214, 221, 233)), (big(c["buy"]), GREEN)):
                d.text((x, y + 116), txt, font=f, fill=col + (al,)); x += d.textlength(txt, font=f)
        if t > 1.0: pill(d, "Would you still rip packs for it?", 1612, 34)
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def frames(s, part="all"):
        durs = [SEG] * (len(CARDS) - 1) + [FIN]; starts = np.cumsum([0] + durs)
        total = HOOK + starts[-1] + END; cutf = int(round((HOOK + XF) * FPS))
        def at(u):
            if u >= starts[-1]: return s.end_frame(u - starts[-1])
            i = int(np.searchsorted(starts, u, side="right") - 1); return s.seg_frame(i, u - starts[i])
        rng = range(int(total * FPS)) if part == "all" else (range(cutf) if part == "hook" else range(cutf, int(total * FPS)))
        for fi in rng:
            t = fi / FPS
            if t < HOOK: im = s.hook(t)
            else:
                u = t - HOOK; im = at(u)
                if u < XF: im = Image.blend(s.hook(t).convert("RGB"), im.convert("RGB"), u / XF)
                else:
                    for bb in starts[1:]:
                        if bb <= u < bb + 0.25:
                            im = Image.blend(at(bb - 1e-3).convert("RGB"), im.convert("RGB"), (u - bb) / 0.25)
            yield im

if __name__ == "__main__":
    out = sys.argv[1]; R = Reel()
    for c in CARDS: print(c["name"], c["oddst"], c["pack"], big(c["pull"]), c["buy"], f"{c['x']}x")
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        R.hook(0).convert("RGB").save(b + "_cover.jpg", quality=93)
        R.seg_frame(0, 1.0).convert("RGB").save(b + "_s0a.jpg", quality=88)
        R.seg_frame(0, 3.2).convert("RGB").save(b + "_s0.jpg", quality=88)
        R.seg_frame(2, 3.2).convert("RGB").save(b + "_s2.jpg", quality=88)
        R.seg_frame(4, 4.0).convert("RGB").save(b + "_fin.jpg", quality=88)
        R.end_frame(3).convert("RGB").save(b + "_end.jpg", quality=88)
        sh = Image.new("RGB", (6 * 366, 640), (20, 20, 20))
        for k, n in enumerate(["_cover", "_s0a", "_s0", "_s2", "_fin", "_end"]): sh.paste(Image.open(b + n + ".jpg").resize((360, 640)), (k * 366, 0))
        sh.save(b + "_sheet.jpg", quality=88)
    else: encode(R.frames(next((a.split("=")[1] for a in sys.argv if a.startswith("--part=")), "all")), out)
