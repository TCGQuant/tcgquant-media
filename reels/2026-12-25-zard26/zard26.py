"""Most expensive Charizard cards of 2026 (each card's highest public sale): python3 zard26.py out.mp4 [--preview] [--part=hook|body]
Sources checked Dec 25 2026 on the original lot pages: Alt (1st Edition PSA 10, Oct 8), Goldin (No Rarity PSA 10 Mar 7; Japanese Base BGS Black Label Aug 9),
Fanatics Collect (Legendary Collection reverse holo Oct 11; Gold Star Oct 25). Private sales left out (e.g. the reported $1.7M No Rarity sale, Mar 2026)."""
import sys, math, os
sys.path.insert(0, "/home/claude/newreels")
from common import *
D = os.path.dirname(os.path.abspath(__file__))

SALES = [  # countdown order: #5 first, #1 last. One entry per card: that card's highest public sale of 2026.
    dict(rank=5, img="goldstar", name="Gold Star Charizard (Dragon Frontiers)", grade="PSA 10", house="Fanatics Collect", when="Oct 2026", price=504000, stat="Only 98 copies are graded PSA 10"),
    dict(rank=4, img="jpbl", name="Japanese Base Set Charizard", grade="BGS 10 BLACK LABEL", house="Goldin", when="Aug 2026", price=518500, stat="One of only 3 Black Label copies"),
    dict(rank=3, img="lc", name="Legendary Collection Reverse Holo Charizard", grade="PSA 10", house="Fanatics Collect", when="Oct 2026", price=600000, stat="A PSA 10 sold for $120,000 in June"),
    dict(rank=2, img="norarity", name='Japanese "No Rarity" Charizard', grade="PSA 10", house="Goldin", when="Mar 2026", price=1232200, stat="Case signed by the artist, Mitsuhiro Arita"),
    dict(rank=1, img="first", name="1st Edition Base Set Charizard", grade="PSA 10", house="Alt", when="Oct 2026", price=1385274, stat="The highest public sale ever for a Charizard"),
]
HOOK, XF, SEG, FIN, END = 2.0, 0.3, 3.3, 4.1, 3.2
CW, CH = 560, 782; CTOP = 425
TITLE = "MOST EXPENSIVE CHARIZARDS OF 2026"
HERO = os.environ.get("HERO", "first")

def big(v): return f"${v:,.0f}"

_src = {}
def src(name):
    if name not in _src: _src[name] = Image.open(os.path.join(D, "src", name + ".png")).convert("RGB")
    return _src[name]

def cut(name, w, inset=0.006, radius=0.047):
    """Whole card kept; rounded mask slightly inside the scan edge so no scan background survives at the corners."""
    im = src(name); S = 3; iw, ih = im.size; ins = inset * iw
    m = Image.new("L", (iw * S, ih * S), 0)
    ImageDraw.Draw(m).rounded_rectangle((ins * S, ins * S, (iw - ins) * S - 1, (ih - ins) * S - 1), radius * iw * S, fill=255)
    out = im.convert("RGBA"); out.putalpha(m.resize((iw, ih), Image.LANCZOS))
    out = out.crop((int(ins), int(ins), iw - int(ins), ih - int(ins)))
    return out.resize((w, round(w * out.height / out.width)), Image.LANCZOS)

def chips(img, items, y, size=33, h=58, gap=14):
    """Grade / auction house / date as three pills; the grade pill is solid white so it is the first thing found."""
    f = font("Bold", size); d = ImageDraw.Draw(img, "RGBA"); ws = [d.textlength(t, font=f) + 44 for t, _ in items]
    x = (W - sum(ws) - gap * (len(items) - 1)) / 2
    for (t, hot), w in zip(items, ws):
        d.rounded_rectangle((x + 2, y + 5, x + w + 2, y + h + 5), h / 2, fill=(0, 0, 0, 110))
        if hot: d.rounded_rectangle((x, y, x + w, y + h), h / 2, fill=(240, 244, 250, 255))
        else: d.rounded_rectangle((x, y, x + w, y + h), h / 2, fill=(16, 22, 34, 225), outline=(255, 255, 255, 215), width=2)
        d.text((x + w / 2, y + h / 2 + 1), t, font=f, fill=(14, 20, 32) if hot else (255, 255, 255), anchor="mm"); x += w + gap

# ---------- cover / intro pieces (yellow 'SOLD FOR' design) ----------
def gtext(text, size, top, bot, stroke=12, maxw=1000):
    """Anton text with a vertical gradient fill, thick black outline and a light gloss (RGBA)."""
    f = font("anton", size)
    while f.getlength(text) + 2 * stroke > maxw: size -= 4; f = font("anton", size)
    bb = f.getbbox(text, stroke_width=stroke); w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40; o = (20 - bb[0], 20 - bb[1])
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.text(o, text, font=f, fill=(8, 8, 12, 255), stroke_width=stroke, stroke_fill=(8, 8, 12, 255))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text(o, text, font=f, fill=255)
    g = Image.new("RGBA", (w, h)); gd = ImageDraw.Draw(g); y0, y1 = o[1] + f.getbbox(text)[1], o[1] + f.getbbox(text)[3]
    for yy in range(h):
        u = clamp01((yy - y0) / max(1, y1 - y0)); gd.line([(0, yy), (w, yy)], fill=tuple(int(top[i] + (bot[i] - top[i]) * u) for i in range(3)) + (255,))
    g.putalpha(m); out.alpha_composite(g)
    hl = Image.new("RGBA", (w, h), (255, 255, 255, 0)); hm = Image.new("L", (w, h), 0); ImageDraw.Draw(hm).rectangle((0, y0, w, y0 + (y1 - y0) * 0.42), fill=46)
    hl.putalpha(Image.fromarray(np.minimum(np.array(hm), np.array(m)))); out.alpha_composite(hl)
    return out

def tag(text, size, fill, col=(255, 255, 255)):
    f = font("anton", size); tw = f.getlength(text); bb = f.getbbox(text); h = bb[3] - bb[1]
    im = Image.new("RGBA", (int(tw + 64), int(h + 44)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 16, fill=(8, 8, 12, 255)); d.rounded_rectangle((5, 5, im.width - 6, im.height - 6), 12, fill=fill + (255,))
    d.text((32, 22 - bb[1]), text, font=f, fill=col); return im

def place(img, im, cx, cy, ang=0, blur=14, dy=8, alpha=200):
    if ang: im = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    shadow_paste(img, im, cx - im.width / 2, cy - im.height / 2, blur=blur, dy=dy, alpha=alpha)

class Reel:
    def __init__(s):
        names = {c["img"] for c in SALES}
        s.hero_sale = next(c for c in SALES if c["img"] == HERO and (HERO != "illustrator" or c["rank"] == 1))
        s.hero = cut(HERO, 880)
        s.card = {n: cut(n, CW).resize((CW, CH), Image.LANCZOS) for n in names}
        s.bg = {n: dark_bg(src(n).resize((1000, round(1000 * src(n).height / src(n).width))), 0.55) for n in names}
        s.thumb = {n: cut(n, 140).resize((140, 196), Image.LANCZOS) for n in names}
        s.lock = lockup(60)
        # intro background: the hero's own art, bright, with light rays and a warm glow behind the card
        # Dec 25 v2: clean fire burst (bright yellow core, orange, deep red edge) instead of the blurred card art
        bw, bh = W + 44, H + 78; yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32); r = np.clip(np.sqrt(((xx - bw / 2) / 820) ** 2 + ((yy - 840) / 1180) ** 2), 0, 1)[..., None]
        c0, c1, c2 = np.array([255, 214, 70], np.float32), np.array([250, 108, 22], np.float32), np.array([150, 14, 16], np.float32)
        g = np.where(r < 0.5, c0 + (c1 - c0) * (r / 0.5), c1 + (c2 - c1) * ((r - 0.5) / 0.5)); s.ibg = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA")
        S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy = W / 2, 800; R = 2400
        for k in range(0, 360, 20):
            a0, a1 = math.radians(k - 5), math.radians(k + 5)
            rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 244, 200, 52))
        s.over = rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
        yy, xx = np.mgrid[0:H, 0:W]; gl = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 700) ** 2)); g = Image.new("RGBA", (W, H), (255, 250, 220, 0)); g.putalpha(Image.fromarray((gl * 70).astype(np.uint8)))
        s.over.alpha_composite(g)
        # everything in front of the card: shade behind the text, tag, price, title, logo
        t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(t)
        for y in range(1120, H):
            u = min(1, (y - 1120) / 300); fd.line([(0, y), (W, y)], fill=(40, 4, 6, int(165 * u * u * (3 - 2 * u))))
        place(t, tag(s.hero_sale["grade"], 64, (244, 246, 250), (14, 18, 28)), 902, 152, ang=-7)
        place(t, tag("SOLD FOR", 70, (222, 34, 40)), 300, 1215, ang=4)
        place(t, gtext(big(s.hero_sale["price"]), 262, (255, 240, 110), (255, 170, 0), stroke=14, maxw=1000), W / 2, 1372, ang=2, blur=16, dy=10, alpha=230)
        place(t, gtext(TITLE, 110, (255, 255, 255), (232, 238, 246), stroke=10, maxw=990), W / 2, 1562, blur=12, dy=6)
        lk = lockup(40); t.alpha_composite(lk, ((W - lk.width) // 2, 1668)); s.front = t

    def hook(s, t):
        """Intro = the cover itself (t=0 is the cover frame), with the card gently floating."""
        u = min(1.0, t / 1.5); ph = 2 * math.pi * t / 2.4
        img = s.ibg.crop((22, 39 + int(18 * u), 22 + W, 39 + int(18 * u) + H)); img.alpha_composite(s.over)
        sc = 1 + 0.035 * (1 - (1 - min(1.0, t / 2.0)) ** 2); ang = -4 + 1.0 * math.sin(ph); dx = -4.3 * math.sin(ph); dy = -12 * (1 - math.cos(ph))
        cw = int(880 * sc); card = s.hero.resize((cw, round(cw * s.hero.height / s.hero.width)), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
        shadow_paste(img, card, W / 2 + 6 + dx - card.width / 2, 772 + dy - card.height / 2, blur=30, dy=18, alpha=185)
        img.alpha_composite(s.front); return img

    def seg_frame(s, i, t):
        c = SALES[i]; fin = i == len(SALES) - 1; n = c["img"]
        cn0, cn1, st = (0.55, 2.5, 2.75) if fin else (0.55, 1.9, 2.1)
        img = s.bg[n].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        pill(d, "THE BIGGEST CHARIZARD SALE OF 2026" if fin else f"CHARIZARD #{c['rank']} OF 2026", 236, 30,
             fill=(70, 14, 14, 235) if fin else (6, 60, 44, 235), col=(255, 120, 120) if fin else GREEN)
        ttl = fit_text(TITLE, "anton", 960, 100, WHITE, stroke=2); shadow_paste(img, ttl, (W - ttl.width) // 2, 290, blur=8, dy=4)
        ph = 2 * math.pi * t / 2.4
        e = eout(t / 0.4); dx = 4 * math.sin(ph); dy = -9 * (1 - math.cos(ph)) + (1 - e) * 700
        cd = s.card[n]
        if t > cn1:
            g, pad = glow(cd, GREEN, 24, 1.7); a = eout((t - cn1) / 0.4)
            g.putalpha(g.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(g, (int(W / 2 + dx - CW / 2 - pad), int(CTOP + dy - pad)))
        rc = cd.rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        shadow_paste(img, rc, W / 2 + dx - rc.width / 2, CTOP + CH / 2 + dy - rc.height / 2, blur=22, dy=14, alpha=175)
        k = eout((t - 0.25) / 0.3)
        if k > 0:   # rank, left of the card
            rk = skew_text(f"#{c['rank']}", font("anton", 128), GREEN, slant=0.12, stroke=4)
            sc = 1.3 - 0.3 * k; rk = rk.resize((int(rk.width * sc), int(rk.height * sc)), Image.LANCZOS)
            rk.putalpha(rk.getchannel("A").point(lambda v: int(v * k)))
            shadow_paste(img, rk, 182 - rk.width / 2, CTOP + 8, blur=12, dy=6, alpha=int(220 * k))
        nm = fit_text(c["name"], "Bold", 980, 46, WHITE); shadow_paste(img, nm, (W - nm.width) // 2, CTOP + CH + 14, blur=6, dy=3)
        chips(img, [(c["grade"], True), (c["house"].upper(), False), (c["when"].upper(), False)], CTOP + CH + 82)
        kk = clamp01((t - cn0) / (cn1 - cn0)); kk = 1 - (1 - kk) ** (4 if fin else 3)
        ptxt = "$?,???,???" if t < cn0 else big(round(c["price"] * kk, -3) if kk < 1 else c["price"])
        pp = fit_text(ptxt, "anton", 980, 160, GREEN if t >= cn0 else (200, 208, 222), slant=0.1 if t >= cn0 else 0, stroke=2)
        if t >= cn1:
            u = eout((t - cn1) / 0.25); z = 1.08 - 0.08 * u; pp = pp.resize((int(pp.width * z), int(pp.height * z)), Image.LANCZOS)
        shadow_paste(img, pp, (W - pp.width) // 2, CTOP + CH + 150 - (pp.height - 190) // 2, blur=12, dy=6)
        if t >= st:
            a = int(255 * eout((t - st) / 0.3)); ctext(d, c["stat"], font("SemiBold", 34), CTOP + CH + 350, (232, 237, 246, a))
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def end_frame(s, t):
        img = s.bg[HERO].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        ttl = fit_text(TITLE, "anton", 960, 100, WHITE, stroke=2); shadow_paste(img, ttl, (W - ttl.width) // 2, 290, blur=8, dy=4)
        y0, rh = 408, 236
        for i, c in enumerate(SALES[::-1]):
            k = eout((t - 0.12 * i) / 0.4); y = y0 + i * rh + (1 - k) * 40; al = int(255 * k)
            d.rounded_rectangle((50, y, W - 50, y + rh - 22), 26, fill=(20, 25, 36, int(225 * k)), outline=(255, 255, 255, int(26 * k)), width=2)
            th = s.thumb[c["img"]].copy(); th.putalpha(th.getchannel("A").point(lambda v: v * al // 255)); img.alpha_composite(th, (80, int(y + 9)))
            fn = font("Bold", 36); nmt = f"#{c['rank']}  {c['name']}"
            while d.textlength(nmt, font=fn) > W - 50 - 250 - 30: fn = font("Bold", fn.size - 1)
            d.text((250, y + 26), nmt, font=fn, fill=WHITE + (al,))
            d.text((250, y + 74), f"{c['grade']} · {c['house']} · {c['when']}", font=font("SemiBold", 27), fill=(214, 221, 233, al))
            d.text((250, y + 112), big(c["price"]), font=font("anton", 70), fill=GREEN + (al,))
        if t > 1.0: pill(d, "Which one surprised you most?", 1612, 34)
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def frames(s, part="all"):
        durs = [SEG] * (len(SALES) - 1) + [FIN]; starts = np.cumsum([0] + durs)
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
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        R.hook(0).convert("RGB").save(b + "_cover.jpg", quality=93)
        R.hook(1.2).convert("RGB").save(b + "_hook.jpg", quality=88)
        R.seg_frame(0, 1.2).convert("RGB").save(b + "_s0.jpg", quality=88)
        R.seg_frame(3, 3.2).convert("RGB").save(b + "_s3.jpg", quality=88)
        R.seg_frame(4, 4.0).convert("RGB").save(b + "_fin.jpg", quality=88)
        R.end_frame(3).convert("RGB").save(b + "_end.jpg", quality=88)
        sh = Image.new("RGB", (6 * 366, 640), (20, 20, 20))
        for k, n in enumerate(["_cover", "_hook", "_s0", "_s3", "_fin", "_end"]): sh.paste(Image.open(b + n + ".jpg").resize((360, 640)), (k * 366, 0))
        sh.save(b + "_sheet.jpg", quality=88)
    else: encode(R.frames(next((a.split("=")[1] for a in sys.argv if a.startswith("--part=")), "all")), out)
