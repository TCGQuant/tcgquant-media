"""Cards that exploded in 2026 (Dec 29): python3 expl29.py out.mp4 [--preview]
Prices = TCG Quant single-card market price history (TCGplayer market, near mint raw), pulled Dec 29 2026.
JAN = the reading closest to Jan 1 2026 (Dec 30 2025 - Jan 3 2026); NOW = Dec 28 2026. Sun & Moon era onward, cards not used in earlier content.
Format (Grayson, Dec 29): Dec 24 style hook, January price shown first with today's hidden, count-up, green arrow + % tag, $1,000 line, countdown 5 to 1."""
import sys, math, os
sys.path.insert(0, "/home/claude/newreels")
from common import *
from race import cover_crop
from PIL import ImageEnhance
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
from zard26 import gtext, tag, place
sys.path.insert(0, os.path.dirname(D))
from cutlib import cutcard

CARDS = [  # countdown: smallest gain first
    dict(pid=183909, name="Eevee & Snorlax GX (Rainbow)", sub="TEAM UP 191/181", jan=217.98, now=385.75),
    dict(pid=194956, name="Slowpoke & Psyduck GX (Rainbow)", sub="UNIFIED MINDS 239/236", jan=145.40, now=275.26),
    dict(pid=201612, name="Blastoise & Piplup GX (Rainbow)", sub="COSMIC ECLIPSE 253/236", jan=87.56, now=196.51),
    dict(pid=170937, name="Rayquaza GX (Full Art)", sub="CELESTIAL STORM 160/168", jan=79.83, now=185.12),
    dict(pid=146699, name="Shining Mew", sub="SHINING LEGENDS 40/73", jan=79.63, now=196.54),
]
for i, c in enumerate(CARDS):
    c["rank"] = len(CARDS) - i; c["pct"] = round((c["now"] / c["jan"] - 1) * 100); c["k"] = round(1000 * c["now"] / c["jan"]); c["img"] = str(c["pid"])
assert [c["pct"] for c in CARDS] == sorted(c["pct"] for c in CARDS)
HOOK, XF, SEG, FIN, END = 2.0, 0.3, 3.3, 4.2, 3.0
CW, CH = 560, 782; CTOP = 405
TITLE = "EXPLODED IN 2026"
HERO = "170937"   # Rayquaza GX full art: the reel cover must be a full art of a popular Pokemon (#1, Shining Mew, is a shiny holo)
DARKG = (8, 70, 50)
def big(v): return f"${v:,.0f}"

_src = {}
def src(name):
    if name not in _src: _src[name] = Image.open(os.path.join(os.path.dirname(D), "raw", "t_" + name + ".jpg")).convert("RGB")
    return _src[name]

def cut(name, w):
    return cutcard(os.path.join(os.path.dirname(D), "raw", "t_" + name + ".jpg"), w)   # geometric only: nothing inside the card is removed

def arrow(length, shaft, head_w, head_l, ang=-35):
    """green up-arrow pointing up-right, with glow"""
    pad = 60; Wd = head_w + 2 * pad; Hd = length + 2 * pad
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = Wd / 2; top = pad; bot = pad + length
    pts = [(cx, top), (cx + head_w / 2, top + head_l), (cx + shaft / 2, top + head_l), (cx + shaft / 2, bot), (cx - shaft / 2, bot), (cx - shaft / 2, top + head_l), (cx - head_w / 2, top + head_l)]
    d.polygon(pts, fill=GREEN + (255,))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(cx, top + 26), (cx + head_w / 2 - 46, top + head_l - 12), (cx, top + head_l - 12)], fill=(255, 255, 255, 60)); im.alpha_composite(sh)
    d.line(pts + [pts[0]], fill=DARKG + (255,), width=10, joint="curve")
    g, gp = glow(im, GREEN, 30, 1.6); g.alpha_composite(im, (gp, gp)); return g.rotate(ang, resample=Image.BICUBIC, expand=True)

def pct_tag(pct, size=96, ang=7):
    txt = f"+{pct:,}%"; f = font("anton", size); tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=f); w, h = int(tw + 70), int(size * 1.35)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 10, h + 10), 22, fill=GREEN + (255,), outline=DARKG + (255,), width=6); bb = d.textbbox((0, 0), txt, font=f)
    d.text((10 + w / 2 - (bb[0] + bb[2]) / 2, 10 + h / 2 - (bb[1] + bb[3]) / 2), txt, font=f, fill=(6, 30, 22)); return im.rotate(ang, resample=Image.BICUBIC, expand=True)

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
        s.lock = lockup(60); s.arr = arrow(1060, 240, 540, 360); s.tag = {c["img"]: pct_tag(c["pct"]) for c in CARDS}
        # intro background (Dec 24 recipe): the hero card's own art blown up, lightly blurred and bright, then light rays and a warm glow
        h = src(HERO); box = (0.07, 0.10, 0.93, 0.60)
        art = h.crop((int(h.width * box[0]), int(h.height * box[1]), int(h.width * box[2]), int(h.height * box[3])))
        bg = cover_crop(art, W + 44, H + 78, (0.52, 0.5)).filter(ImageFilter.GaussianBlur(9)); s.ibg = ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(1.35)).enhance(1.08).convert("RGBA")
        S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy = W / 2, 800; R = 2400
        for k in range(0, 360, 20):
            a0, a1 = math.radians(k - 5), math.radians(k + 5)
            rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 255, 255, 40))
        s.over = rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
        yy, xx = np.mgrid[0:H, 0:W]; gl = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 700) ** 2)); g = Image.new("RGBA", (W, H), (255, 250, 230, 0)); g.putalpha(Image.fromarray((gl * 95).astype(np.uint8)))
        s.over.alpha_composite(g)
        t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(t)
        for y in range(1080, H):
            u = min(1, (y - 1080) / 300); fd.line([(0, y), (W, y)], fill=(6, 8, 16, int(160 * u * u * (3 - 2 * u))))
        hc = s.hero_c
        place(t, tag(f"{big(hc['jan'])} TO {big(hc['now'])}", 56, (244, 246, 250), (14, 18, 28)), 790, 150, ang=-6)
        place(t, tag("UP IN 2026", 66, (222, 34, 40)), 300, 1168, ang=4)
        place(t, gtext(f"+{hc['pct']}%", 270, (255, 240, 110), (255, 170, 0), stroke=14, maxw=1000), W / 2, 1326, ang=2, blur=16, dy=10, alpha=230)
        place(t, gtext("CARDS THAT EXPLODED", 124, (255, 255, 255), (232, 238, 246), stroke=10, maxw=990), W / 2, 1508, blur=12, dy=6)
        tz = fit_text("...AND #1 DID EVEN BETTER", "anton", 900, 54, (255, 226, 90), stroke=3); shadow_paste(t, tz, (W - tz.width) // 2, 1576, blur=8, dy=4)
        lk = lockup(40); t.alpha_composite(lk, ((W - lk.width) // 2, 1672)); s.front = t

    def hook(s, t):
        u = min(1.0, t / 1.5); ph = 2 * math.pi * t / 2.4
        img = s.ibg.crop((22, 39 + int(18 * u), 22 + W, 39 + int(18 * u) + H)); img.alpha_composite(s.over)
        sc = 1 + 0.035 * (1 - (1 - min(1.0, t / 2.0)) ** 2); ang = -4 + 1.0 * math.sin(ph); dx = -4.3 * math.sin(ph); dy = -12 * (1 - math.cos(ph))
        cw = int(880 * sc); card = s.hero.resize((cw, round(cw * s.hero.height / s.hero.width)), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
        shadow_paste(img, card, W / 2 + 6 + dx - card.width / 2, 742 + dy - card.height / 2, blur=30, dy=18, alpha=185)
        img.alpha_composite(s.front); return img

    def seg_frame(s, i, t):
        c = CARDS[i]; fin = i == len(CARDS) - 1; n = c["img"]
        cn0, cn1, st = (0.7, 2.3, 2.9) if fin else (0.6, 1.6, 2.15)   # count-up start, count-up end (arrow + % tag land here), $1,000 line
        img = s.bg[n].copy(); d = ImageDraw.Draw(img, "RGBA")
        ph = 2 * math.pi * t / 2.4
        e = eout(t / 0.4); dx = 4 * math.sin(ph); dy = -9 * (1 - math.cos(ph)) + (1 - e) * 700
        cd = s.card[n]; ccx, ccy = W / 2 + dx, CTOP + CH / 2 + dy
        if t > cn1:   # green arrow shoots up behind the card (never over it), under the header text
            a = eout((t - cn1) / 0.35); ar = s.arr
            if a < 1: ar = ar.copy(); ar.putalpha(ar.getchannel("A").point(lambda v: int(v * a)))
            off = (1 - a) * 170; img.alpha_composite(ar, (int(ccx - ar.width / 2 - off * 0.55 + 50), int(ccy - ar.height / 2 + off * 0.8 - 6)))
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        pill(d, "THE BIGGEST GAINER OF THE FIVE" if fin else f"#{c['rank']} OF 5", 226, 30, fill=(70, 14, 14, 235) if fin else (6, 60, 44, 235), col=(255, 120, 120) if fin else GREEN)
        ttl = fit_text(TITLE, "anton", 960, 100, WHITE, stroke=2); shadow_paste(img, ttl, (W - ttl.width) // 2, 276, blur=8, dy=4)
        rc = cd.rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        shadow_paste(img, rc, ccx - rc.width / 2, ccy - rc.height / 2, blur=22, dy=14, alpha=185)
        if t > cn1 + 0.12:   # % tag slams onto the card's top-right corner
            a = eout((t - cn1 - 0.12) / 0.28); z = 1.7 - 0.7 * a; tg = s.tag[n]; tg = tg.resize((int(tg.width * z), int(tg.height * z)), Image.LANCZOS)
            if a < 1: tg.putalpha(tg.getchannel("A").point(lambda v: int(v * a)))
            shadow_paste(img, tg, ccx + CW / 2 - 40 - tg.width / 2, CTOP + dy + 150 - tg.height / 2, blur=12, dy=7, alpha=int(200 * a))
        nm = fit_text(c["name"], "Bold", 980, 48, WHITE); shadow_paste(img, nm, (W - nm.width) // 2, CTOP + CH + 12, blur=6, dy=3)
        chips(img, [(c["sub"], False)], CTOP + CH + 80, size=31)
        y0 = CTOP + CH + 160; lx, rx = 285, 795
        d.rounded_rectangle((40, y0, 530, y0 + 190), 26, fill=(16, 20, 30, 215), outline=(200, 210, 225, 150), width=3)
        d.rounded_rectangle((550, y0, 1040, y0 + 190), 26, fill=(16, 20, 30, 215), outline=GREEN + (170,), width=3)
        ctext(d, "JANUARY 2026", font("Bold", 31), y0 + 13, (215, 222, 235), cx=lx)
        ctext(d, "TODAY", font("Bold", 31), y0 + 13, (190, 255, 220), cx=rx)
        jp = fit_text(big(c["jan"]), "anton", 450, 116, WHITE, stroke=2); shadow_paste(img, jp, lx - jp.width // 2, y0 + 116 - jp.height // 2, blur=10, dy=5)
        kk = clamp01((t - cn0) / (cn1 - cn0)); kk = 1 - (1 - kk) ** (4 if fin else 3); v = c["jan"] + (c["now"] - c["jan"]) * kk
        ntxt = "$???" if t < cn0 else big(v if kk < 1 else c["now"])
        np_ = fit_text(ntxt, "anton", 450, 116, GREEN if t >= cn0 else (200, 208, 222), stroke=2)
        if t >= cn1: u = eout((t - cn1) / 0.25); z = 1.22 - 0.22 * u; np_ = np_.resize((int(np_.width * z), int(np_.height * z)), Image.LANCZOS)
        shadow_paste(img, np_, rx - np_.width // 2, y0 + 116 - np_.height // 2, blur=10, dy=5)
        if t >= st:
            a = eout((t - st) / 0.3)
            tx = fit_text(f"$1,000 IN JANUARY IS {big(c['k'])} TODAY", "anton", 980, 62, (255, 226, 90), stroke=2, slant=0.08)
            z = 1.15 - 0.15 * a; tx = tx.resize((int(tx.width * z), int(tx.height * z)), Image.LANCZOS); tx.putalpha(tx.getchannel("A").point(lambda q: int(q * a)))
            shadow_paste(img, tx, (W - tx.width) // 2, y0 + 202 + (72 - tx.height) // 2, blur=8, dy=4, alpha=int(200 * a))
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def end_frame(s, t):
        img = s.bg[CARDS[-1]["img"]].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        ttl = fit_text(TITLE, "anton", 960, 100, WHITE, stroke=2); shadow_paste(img, ttl, (W - ttl.width) // 2, 276, blur=8, dy=4)
        y0, rh = 408, 236
        for i, c in enumerate(CARDS[::-1]):
            k = eout((t - 0.12 * i) / 0.4); y = y0 + i * rh + (1 - k) * 40; al = int(255 * k)
            d.rounded_rectangle((50, y, W - 50, y + rh - 22), 26, fill=(20, 25, 36, int(225 * k)), outline=(255, 255, 255, int(26 * k)), width=2)
            th = s.thumb[c["img"]].copy(); th.putalpha(th.getchannel("A").point(lambda v: v * al // 255)); img.alpha_composite(th, (80, int(y + 9)))
            nf = font("Bold", 38)
            while d.textlength(c["name"], font=nf) > 560: nf = font("Bold", nf.size - 1)
            d.text((250, y + 22), c["name"], font=nf, fill=WHITE + (al,))
            d.text((250, y + 72), c["sub"].title().replace("Xy", "XY"), font=font("SemiBold", 26), fill=(214, 221, 233, al))
            f = font("anton", 62); x = 250
            for txt, col in ((big(c["jan"]), (214, 221, 233)), ("  >  ", (140, 150, 168)), (big(c["now"]), GREEN)):
                d.text((x, y + 116), txt, font=f, fill=col + (al,)); x += d.textlength(txt, font=f)
            pf = font("anton", 66); pt = f"+{c['pct']}%"; d.text((W - 80 - d.textlength(pt, font=pf), y + 62), pt, font=pf, fill=(255, 226, 90, al))
        if t > 1.0: pill(d, "Which one did you sell too early?", 1612, 34)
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
    for c in CARDS: print(c["rank"], c["name"], c["jan"], c["now"], f"+{c['pct']}%", "$1,000 ->", big(c["k"]))
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        R.hook(0).convert("RGB").save(b + "_cover.jpg", quality=93)
        R.seg_frame(0, 0.5).convert("RGB").save(b + "_s0a.jpg", quality=88)
        R.seg_frame(0, 3.3).convert("RGB").save(b + "_s0.jpg", quality=88)
        R.seg_frame(2, 1.85).convert("RGB").save(b + "_s2.jpg", quality=88)
        R.seg_frame(4, 4.1).convert("RGB").save(b + "_fin.jpg", quality=88)
        R.end_frame(3).convert("RGB").save(b + "_end.jpg", quality=88)
        sh = Image.new("RGB", (6 * 366, 640), (20, 20, 20))
        for k, n in enumerate(["_cover", "_s0a", "_s0", "_s2", "_fin", "_end"]): sh.paste(Image.open(b + n + ".jpg").resize((360, 640)), (k * 366, 0))
        sh.save(b + "_sheet.jpg", quality=88)
    else: encode(R.frames(next((a.split("=")[1] for a in sys.argv if a.startswith("--part=")), "all")), out)
