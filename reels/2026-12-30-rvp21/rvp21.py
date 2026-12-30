"""Raw vs PSA 10 reel: python3 rvp.py out.mp4 [--preview]"""
import sys, math
sys.path.insert(0, "/home/claude/newreels")
from common import *
from race import cover_crop
from PIL import ImageEnhance
sys.path.insert(0, "/home/claude/daily/2026-12-26/reel")
from zard26 import gtext, tag, place

CARDS_ = [  # raw = PriceCharting ungraded from Grayson's screenshots of each card page, Dec 30 2026 (raw_prices.json); psa = most recent PSA 10 sale listed on Alt; g10 = PSA 10 population shown on Alt
    dict(pid="flareon", l1="2016 POKEMON XY", l2="FA/FLAREON EX", l3="GENERATIONS", num="RC28", name="Flareon EX (Full Art)", tag="Generations · RC28/RC32", raw=180.76, psa=10000, g10=312, sold="Dec 29, 2026"),
    dict(pid="charizard", l1="2014 POKEMON XY", l2="FA/CHARIZARD EX", l3="FLASHFIRE", num="100", name="Charizard EX (Full Art)", tag="Flashfire · 100/106", raw=326.32, psa=14500, g10=184, sold="Dec 12, 2026"),
    dict(pid="rayquaza", l1="2015 POKEMON XY", l2="FA/M RAYQUAZA EX", l3="ROARING SKIES", num="105", name="M Rayquaza EX (Full Art)", tag="Roaring Skies · 105/108", raw=707.98, psa=21600, g10=116, sold="Dec 20, 2026"),
    dict(pid="gengar", l1="2014 POKEMON XY", l2="FA/GENGAR EX", l3="PHANTOM FORCES", num="114", name="Gengar EX (Full Art)", tag="Phantom Forces · 114/119", raw=886.77, psa=43200, g10=86, sold="Dec 18, 2026"),
    dict(pid="dragonite", l1="2014 POKEMON XY", l2="FA/DRAGONITE EX", l3="FURIOUS FISTS", num="108", name="Dragonite EX (Full Art)", tag="Furious Fists · 108/111", raw=180.39, psa=72000, g10=20, sold="Nov 29, 2026"),
]
import json as _json, os as _os
_rp = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "raw_prices.json")
if _os.path.exists(_rp):
    for c in CARDS_: c["raw"] = _json.load(open(_rp)).get(c["pid"], c["raw"])
HERO = "dragonite"
HOOK, XF, SEG, FIN, END = 2.0, 0.3, 3.3, 4.1, 3.2
CWID, CHT = 340, 475
SW = 430; SH = round(1981 * SW / 1170); STOP = 395
CARD_TOP = STOP + round(550 * SW / 1170)
RX, SX = 300, 765   # kept inside the area IG/TikTok show on tall phones (they crop ~100px off each side)
YS = 35  # text block shift for the taller slab
import os
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import psaslab
psaslab.SRC = os.path.join(D, "slab_src.png")
def card_img(pid, hi=False):
    """Clean RGBA cutouts made from auction-house scans of graded copies (reel/src)."""
    return Image.open(os.path.join(D, "src", pid + ".png")).convert("RGBA")
def flat(im, col=(18, 20, 28)):
    b = Image.new("RGB", im.size, col); b.paste(im, (0, 0), im); return b

def big(v): return f"${v:,.0f}" if v >= 1000 else f"${v:,.2f}"

def make_slab(c, card):
    """Grayson's own PSA 10 slab photo with this card swapped in and the label rewritten (his barcode and cert kept, as he asked)."""
    full = psaslab.build(card_img(c["pid"], hi=True), c["l1"], c["l2"], c["l3"], c["num"], seed=0)
    return full.resize((SW, SH), Image.LANCZOS)

class RVP:
    def __init__(s):
        s.hero = card_img(HERO, hi=True)
        s.hero = s.hero.resize((880, round(880 * s.hero.height / s.hero.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))
        # intro/cover background (Dec 24 recipe): the hero card's own art blown up, lightly blurred and bright, then light rays and a warm glow
        h = flat(card_img(HERO, hi=True)); box = (0.14, 0.15, 0.86, 0.46); hc = CARDS_[-1]
        art = h.crop((int(h.width * box[0]), int(h.height * box[1]), int(h.width * box[2]), int(h.height * box[3])))
        bg = cover_crop(art, W + 44, H + 78, (0.5, 0.5)).filter(ImageFilter.GaussianBlur(9)); s.ibg = ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(1.35)).enhance(1.08).convert("RGBA")
        S2 = 2; rays = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy = W / 2, 800; R = 2400
        for k in range(0, 360, 20):
            a0, a1 = math.radians(k - 5), math.radians(k + 5)
            rd.polygon([(cx * S2, cy * S2), ((cx + R * math.cos(a0)) * S2, (cy + R * math.sin(a0)) * S2), ((cx + R * math.cos(a1)) * S2, (cy + R * math.sin(a1)) * S2)], fill=(255, 255, 255, 40))
        s.over = rays.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
        yy, xx = np.mgrid[0:H, 0:W]; gl = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 700) ** 2)); g = Image.new("RGBA", (W, H), (255, 250, 230, 0)); g.putalpha(Image.fromarray((gl * 95).astype(np.uint8)))
        s.over.alpha_composite(g)
        t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(t)
        for y in range(1120, H):
            u = min(1, (y - 1120) / 300); fd.line([(0, y), (W, y)], fill=(6, 8, 16, int(150 * u * u * (3 - 2 * u))))
        # Dec 30 (Grayson): cover/intro = the raw card and its PSA 10 slab side by side; the small white RAW price tag is dropped
        hh = card_img(HERO, hi=True); s.hraw = hh.resize((640, round(640 * hh.height / hh.width)), Image.LANCZOS)
        fs = psaslab.build(hh, hc["l1"], hc["l2"], hc["l3"], hc["num"], seed=0); s.hslab = fs.resize((640, round(640 * fs.height / fs.width)), Image.LANCZOS)
        place(t, tag("PSA 10 SOLD FOR", 66, (222, 34, 40)), 386, 1215, ang=4)
        place(t, gtext(big(hc["psa"]), 262, (255, 240, 110), (255, 170, 0), stroke=14, maxw=1010), W / 2, 1372, ang=2, blur=16, dy=10, alpha=230)
        place(t, gtext("RAW vs PSA 10", 124, (255, 255, 255), (232, 238, 246), stroke=10, maxw=990), W / 2, 1562, blur=12, dy=6)
        lk = lockup(40); t.alpha_composite(lk, ((W - lk.width) // 2, 1668)); s.front = t
        s.card = {c["pid"]: card_img(c["pid"]).resize((CWID, CHT), Image.LANCZOS) for c in CARDS_}
        s.slab = {c["pid"]: make_slab(c, s.card[c["pid"]]) for c in CARDS_}
        s.bg = {c["pid"]: dark_bg(flat(card_img(c["pid"])), 0.5) for c in CARDS_}
        s.lock = lockup(60)

    def seg_frame(s, i, t):
        c = CARDS_[i]; fin = i == len(CARDS_) - 1; p = c["pid"]
        sl0, sl1, cn0, cn1, mx, st = (0.6, 0.95, 1.0, 2.3, 2.45, 2.7) if fin else (0.5, 0.85, 0.9, 1.75, 1.85, 2.1)
        img = s.bg[p].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        pill(d, "THE BIG REVEAL" if fin else f"CARD {i + 1} / {len(CARDS_)}", 176, 30,
             fill=(70, 14, 14, 235) if fin else (6, 60, 44, 235), col=(255, 120, 120) if fin else GREEN)
        ttl = skew_text("RAW vs PSA 10", font("anton", 100), WHITE, stroke=2)
        shadow_paste(img, ttl, (W - ttl.width) // 2, 216, blur=8, dy=4)
        ph = 2 * math.pi * t / 2.4
        # raw card
        e = eout(t / 0.4); dx = -4 * math.sin(ph) - (1 - e) * 600; dy = -9 * (1 - math.cos(ph))
        rc = s.card[p].rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        shadow_paste(img, rc, RX + dx - rc.width / 2, CARD_TOP + CHT / 2 + dy - rc.height / 2, blur=20, dy=12, alpha=170)
        fb = font("ExtraBold", 28); tw = d.textlength("RAW", font=fb)
        d.rounded_rectangle((RX - tw / 2 - 20, CARD_TOP - 64, RX + tw / 2 + 20, CARD_TOP - 22), 21, fill=(235, 240, 248, 255))
        d.text((RX - tw / 2, CARD_TOP - 60), "RAW", font=fb, fill=(14, 20, 32))
        # slab
        k = eout((t - sl0) / (sl1 - sl0))
        if k > 0:
            sx = SX + 4 * math.sin(ph + math.pi) + (1 - k) * 650; sy = STOP - 9 * (1 - math.cos(ph + math.pi))
            sim = s.slab[p]
            if t > cn1:
                g, pad = glow(sim, GREEN, 22, 1.6); a = eout((t - cn1) / 0.4)
                g.putalpha(g.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(g, (int(sx - SW / 2 - pad), int(sy - pad)))
            rs = sim.rotate(0.8 * math.sin(ph + math.pi), resample=Image.BICUBIC, expand=True)
            shadow_paste(img, rs, sx - rs.width / 2, sy + SH / 2 - rs.height / 2, blur=22, dy=14, alpha=170)
        else:
            d.rounded_rectangle((SX - SW / 2, STOP, SX + SW / 2, STOP + SH), 22, outline=(255, 255, 255, 255), width=3)
            q = skew_text("?", font("anton", 220), (235, 240, 248)); shadow_paste(img, q, SX - q.width / 2, STOP + SH / 2 - q.height / 2, blur=10)
        # name
        nm = fit_text(c["name"], "Bold", 1000, 46, WHITE); shadow_paste(img, nm, (W - nm.width) // 2, 1180 + YS, blur=6, dy=3)
        ctext(d, c["tag"], font("Medium", 29), 1240 + YS, (200, 208, 222))
        # prices
        y = 1292 + YS
        rp = fit_text(money(c["raw"]), "anton", 470, 84, WHITE, stroke=2); ra = int(255 * eout((t - 0.3) / 0.3))
        rp.putalpha(rp.getchannel("A").point(lambda v: v * ra // 255)); shadow_paste(img, rp, RX - rp.width / 2, y, blur=10, dy=5, alpha=ra * 200 // 255)
        ar = skew_text("→", font("anton", 80), GREEN); img.alpha_composite(ar, (W // 2 - ar.width // 2, y + 8))
        kk = clamp01((t - cn0) / (cn1 - cn0)); kk = 1 - (1 - kk) ** (4 if fin else 3)
        ptxt = "$???" if t < cn0 else big(c["psa"] * kk)
        pp = fit_text(ptxt, "anton", 470, 84, GREEN if t >= cn0 else (200, 208, 222), slant=0.1, stroke=2)
        shadow_paste(img, pp, SX - pp.width / 2, y, blur=10, dy=5)
        # multiplier
        if t >= mx:
            u = eout((t - mx) / 0.3); sc = 1.25 - 0.25 * u
            mult = c["psa"] / c["raw"]
            parts = [skew_text("PSA 10 = ", font("anton", 104), WHITE, stroke=2), skew_text(f"{mult:.0f}x", font("anton", 104), GREEN, slant=0.15, stroke=2),
                     skew_text(" RAW", font("anton", 104), WHITE, stroke=2)]
            tw = sum(q.width for q in parts) + 12; hh = max(q.height for q in parts)
            row = Image.new("RGBA", (tw, hh), (0, 0, 0, 0)); x = 0
            for q in parts: row.alpha_composite(q, (x, hh - q.height)); x += q.width + 6
            row = row.resize((int(row.width * sc), int(row.height * sc)), Image.LANCZOS)
            if row.width > 1000: row = row.resize((1000, int(row.height * 1000 / row.width)), Image.LANCZOS)
            row.putalpha(row.getchannel("A").point(lambda v: int(v * u)))
            shadow_paste(img, row, (W - row.width) // 2, 1450 + YS - (row.height - hh) // 2, blur=10, dy=5, alpha=int(200 * u))
        if t >= st:
            a = int(255 * eout((t - st) / 0.3))
            line = f"Only {c['g10']} PSA 10s exist · last sold {c['sold']}"
            ctext(d, line, font("SemiBold", 32), 1572 + YS, (225, 231, 242, a))
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def end_frame(s, t):
        img = s.bg[HERO].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        ttl = fit_text("RAW vs PSA 10", "anton", 1000, 100, WHITE, stroke=2); shadow_paste(img, ttl, (W - ttl.width) // 2, 176, blur=8, dy=4)
        y0, rh = 350, 250
        for i, c in enumerate(CARDS_):
            k = eout((t - 0.12 * i) / 0.4); y = y0 + i * rh + (1 - k) * 40; al = int(255 * k)
            d.rounded_rectangle((50, y, W - 50, y + rh - 22), 26, fill=(20, 25, 36, int(225 * k)), outline=(255, 255, 255, int(26 * k)), width=2)
            th = card_img(c["pid"]).resize((140, 196), Image.LANCZOS); th.putalpha(th.getchannel("A").point(lambda v: v * al // 255))
            img.alpha_composite(th, (80, int(y + 16)))
            d.text((250, y + 30), c["name"], font=font("Bold", 36), fill=WHITE + (al,))
            d.text((250, y + 78), f"{c['tag']} · PSA 10 pop {c['g10']}", font=font("Medium", 24), fill=MUTED + (al,))
            d.text((250, y + 124), f"{money(c['raw'])}  →  {big(c['psa'])}", font=font("SemiBold", 32), fill=GREEN + (al,))
            mt = f"{c['psa'] / c['raw']:.0f}x"; fm = font("anton", 72)
            d.text((W - 80 - d.textlength(mt, font=fm), y + 60), mt, font=fm, fill=GREEN + (al,))
        if t > 1.0: pill(d, "Would you grade any of these?", 1648, 34)
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def hook(s, t):
        u = min(1.0, t / 1.5); ph = 2 * math.pi * t / 2.4
        img = s.ibg.crop((22, 39 + int(18 * u), 22 + W, 39 + int(18 * u) + H)); img.alpha_composite(s.over)
        sc = 1 + 0.035 * (1 - (1 - min(1.0, t / 2.0)) ** 2); ang = -4 + 1.0 * math.sin(ph); dx = -4.3 * math.sin(ph); dy = -12 * (1 - math.cos(ph))
        c1 = s.hraw.resize((int(640 * sc), int(s.hraw.height * sc)), Image.LANCZOS).rotate(7 - 0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        c2 = s.hslab.resize((int(640 * sc), int(s.hslab.height * sc)), Image.LANCZOS).rotate(-6 + 0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        shadow_paste(img, c1, 300 - dx - c1.width / 2, 700 + dy - c1.height / 2, blur=28, dy=16, alpha=185)
        shadow_paste(img, c2, 760 + dx - c2.width / 2, 730 + dy * 0.6 - c2.height / 2, blur=30, dy=18, alpha=195)
        img.alpha_composite(s.front); return img

    def frames(s):
        durs = [SEG] * (len(CARDS_) - 1) + [FIN]; starts = np.cumsum([0] + durs)
        total = HOOK + starts[-1] + END
        def at(u):
            if u >= starts[-1]: return s.end_frame(u - starts[-1])
            i = int(np.searchsorted(starts, u, side="right") - 1); return s.seg_frame(i, u - starts[i])
        for fi in range(int(total * FPS)):
            t = fi / FPS
            if t < HOOK: im = s.hook(t)
            else:
                u = t - HOOK; im = at(u)
                if u < XF: im = Image.blend(s.hook(t).convert("RGB"), im.convert("RGB"), u / XF)
                else:
                    for b in starts[1:]:
                        if b <= u < b + 0.25:
                            im = Image.blend(at(b - 1e-3).convert("RGB"), im.convert("RGB"), (u - b) / 0.25)
            yield im

if __name__ == "__main__":
    out = sys.argv[1]; R = RVP()
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        R.hook(0).convert("RGB").save(b + "_cover.jpg", quality=93)
        R.seg_frame(2, 0.7).convert("RGB").save(b + "_a.jpg", quality=88)
        R.seg_frame(2, 3.2).convert("RGB").save(b + "_b.jpg", quality=88)
        R.seg_frame(4, 4.0).convert("RGB").save(b + "_fin.jpg", quality=88)
        R.end_frame(3).convert("RGB").save(b + "_end.jpg", quality=88)
        sh = Image.new("RGB", (5 * 366, 640), (20, 20, 20))
        for k, n in enumerate(["_cover", "_a", "_b", "_fin", "_end"]): sh.paste(Image.open(b + n + ".jpg").resize((360, 640)), (k * 366, 0))
        sh.save(b + "_sheet.jpg", quality=88)
    else: encode(R.frames(), out)
