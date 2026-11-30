"""Raw vs PSA 10 reel: python3 rvp.py out.mp4 [--preview]"""
import sys, math
from common import *

CARDS_ = [  # Raw vs PSA 10 #3 (XY, Sun & Moon, Sword & Shield). psa = most recent English PSA 10 sale (eBay/Fanatics, via PriceCharting, checked Nov 30 2026), raw = TCG Quant market, pop = PSA (TCG Quant, Nov 23)
    dict(pid=264211, l1="2022 POKEMON SWSH BRILLIANT STARS TG", l2="VAPOREON", num="TG02", name="Vaporeon (Trainer Gallery)", tag="Brilliant Stars · TG02/TG30", era="SWSH", year="2022", sl1="POKEMON SWSH BRILLIANT STARS", sl2="VAPOREON TRAINER GALLERY #TG02", raw=21.50, psa=495.51, g10=1905, tot=8064),
    dict(pid=170934, l1="2018 POKEMON SUN & MOON CELESTIAL STORM", l2="LATIAS-HOLO", num="107", name="Latias Prism Star", tag="Celestial Storm · 107/168", era="SM", year="2018", sl1="POKEMON SUN & MOON CELESTIAL STORM", sl2="LATIAS PRISM STAR #107", raw=42.95, psa=3300.00, g10=48, tot=537),
    dict(pid=96054, l1="2015 POKEMON XY PRIMAL CLASH", l2="FA/M GARDEVOIR EX", num="156", name="M Gardevoir EX (Full Art)", tag="Primal Clash · 156/160", era="XY", year="2015", sl1="POKEMON XY PRIMAL CLASH", sl2="M GARDEVOIR EX FULL ART #156", raw=110.79, psa=10000.00, g10=10, tot=602),
    dict(pid=92289, l1="2014 POKEMON XY FURIOUS FISTS", l2="FA/SEISMITOAD EX", num="106", name="Seismitoad EX (Full Art)", tag="Furious Fists · 106/111", era="XY", year="2014", sl1="POKEMON XY FURIOUS FISTS", sl2="SEISMITOAD EX FULL ART #106", raw=31.83, psa=10000.00, g10=17, tot=356),
    dict(pid=94689, l1="2014 POKEMON XY PHANTOM FORCES", l2="FA/DIALGA EX", num="122", name="Dialga EX (Secret)", tag="Phantom Forces · 122/119", era="XY", year="2014", sl1="POKEMON XY PHANTOM FORCES", sl2="DIALGA EX SECRET #122", raw=1053.88, psa=65000.00, g10=55, tot=3332),
]
HOOK, XF, SEG, FIN, END = 2.6, 0.35, 4.4, 6.4, 3.8
CWID, CHT = 340, 475
SW = 430; SH = round(1981 * SW / 1170); STOP = 395
CARD_TOP = STOP + round(550 * SW / 1170)
RX, SX = 300, 765   # kept inside the area IG/TikTok show on tall phones (they crop ~100px off each side)
YS = 35  # text block shift for the taller slab
sys.path.insert(0, "/home/claude/newreels/slab"); import psaslab

def big(v): return f"${v:,.0f}" if v >= 1000 else f"${v:,.2f}"

def make_slab(c, card):
    """Grayson's own PSA 10 slab photo with this card swapped in and the label rewritten (his barcode and cert kept, as he asked)."""
    full = psaslab.build(card_img(c["pid"], hi=True), c["l1"], c["l2"], "", c["num"], seed=c["pid"])
    return full.resize((SW, SH), Image.LANCZOS)

from PIL import ImageOps
def blue(im, lo, hi):
    g = ImageOps.colorize(im.convert("L"), lo, hi); return g.convert("RGBA")

class RVP:
    def __init__(s):
        s.hero = card_img(94689, hi=True); s.hbg = blue(hook_bg(s.hero), (10, 22, 70), (110, 170, 255))   # silver Dialga cover (Grayson, Nov 30); blue tint so the silver card stands out
        s.card = {c["pid"]: rounded(card_img(c["pid"]).resize((CWID, CHT), Image.LANCZOS), 18) for c in CARDS_}
        s.slab = {c["pid"]: make_slab(c, s.card[c["pid"]]) for c in CARDS_}
        s.bg = {c["pid"]: dark_bg(card_img(c["pid"]), 0.5) for c in CARDS_}
        s.bg[94689] = blue(dark_bg(card_img(94689), 0.9), (4, 8, 28), (70, 110, 200))
        s.lock = lockup(60)

    def seg_frame(s, i, t):
        c = CARDS_[i]; fin = i == len(CARDS_) - 1; p = c["pid"]
        sl0, sl1, cn0, cn1, mx, st = (1.0, 1.5, 1.6, 3.6, 3.8, 4.15) if fin else (0.7, 1.15, 1.2, 2.3, 2.4, 2.7)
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
            line = f"Only {c['g10']:,} PSA 10s out of {c['tot']:,} graded ({c['g10'] / c['tot'] * 100:.1f}%)"
            ctext(d, line, font("SemiBold", 32), 1610 + YS, (225, 231, 242, a))
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def end_frame(s, t):
        img = s.bg[CARDS_[-1]["pid"]].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        ttl = fit_text("RAW vs PSA 10", "anton", 1000, 100, WHITE, stroke=2); shadow_paste(img, ttl, (W - ttl.width) // 2, 176, blur=8, dy=4)
        y0, rh = 350, 250
        for i, c in enumerate(CARDS_):
            k = eout((t - 0.12 * i) / 0.4); y = y0 + i * rh + (1 - k) * 40; al = int(255 * k)
            d.rounded_rectangle((50, y, W - 50, y + rh - 22), 26, fill=(20, 25, 36, int(225 * k)), outline=(255, 255, 255, int(26 * k)), width=2)
            th = rounded(card_img(c["pid"]).resize((140, 196), Image.LANCZOS), 10); th.putalpha(th.getchannel("A").point(lambda v: v * al // 255))
            img.alpha_composite(th, (80, int(y + 16)))
            d.text((250, y + 30), c["name"], font=font("Bold", 36), fill=WHITE + (al,))
            d.text((250, y + 78), f"{c['era']} · {c['tag']}", font=font("Medium", 24), fill=MUTED + (al,))
            d.text((250, y + 124), f"{money(c['raw'])}  →  {big(c['psa'])}", font=font("SemiBold", 32), fill=GREEN + (al,))
            mt = f"{c['psa'] / c['raw']:.0f}x"; fm = font("anton", 72)
            d.text((W - 80 - d.textlength(mt, font=fm), y + 60), mt, font=fm, fill=GREEN + (al,))
        if t > 1.0: pill(d, "Would you grade any of these?", 1648, 34)
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def hook(s, t):
        return hook_frame(s.hero, s.hbg, t, "RAW vs PSA 10", [(f"${round(CARDS_[-1]['raw']):,}", WHITE, False), ("→", GREEN, False), (big(CARDS_[-1]["psa"]), GREEN, True)], "Wait for the last one...")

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
        R.hook(2.5).convert("RGB").save(b + "_hook.jpg", quality=88)
        R.seg_frame(2, 0.9).convert("RGB").save(b + "_s0.9.jpg", quality=88)
        R.seg_frame(2, 4.0).convert("RGB").save(b + "_s4.jpg", quality=88)
        R.seg_frame(4, 6.0).convert("RGB").save(b + "_fin.jpg", quality=88)
        R.end_frame(3).convert("RGB").save(b + "_end.jpg", quality=88)
    else: encode(R.frames(), out)
