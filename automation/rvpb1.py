"""Raw vs PSA 10 vs BGS 10 Black Label reel #1 (modern, Dec 6 2026): python3 rvpb1.py out.mp4 [--preview] [--cover A|B|C]
raw = TCGplayer market (SV) / PriceCharting ungraded (SWSH); psa / bl = most recent completed sale on Alt (Dec 6 2026, pending/unpaid/relisted excluded);
blpop = BGS Black Label pop on Alt."""
import sys, math
from common import *
from cutout import cutout
sys.path.insert(0, "/home/claude/newreels/slab"); import psaslab, bgsslab

CARDS_ = [
    dict(pid="m_charv", name="Charizard V (Alt Art)", tag="Brilliant Stars · 154/172", era="2022",
         p=("2022 POKEMON SWSH BRILLIANT STARS", "CHARIZARD V", "", "154"),
         b=("2022 POKEMON SWORD & SHIELD", "BRILLIANT STARS", "#154 CHARIZARD V"), raw=224.99, psa=720.00, bl=25100.00, blpop=10),
    dict(pid="m_rayq", name="Rayquaza VMAX (Alt Art)", tag="Evolving Skies · 218/203", era="2021",
         p=("2021 POKEMON SWSH EVOLVING SKIES", "RAYQUAZA VMAX", "", "218"),
         b=("2021 POKEMON SWORD & SHIELD", "EVOLVING SKIES", "#218 RAYQUAZA VMAX"), raw=950.00, psa=1850.00, bl=32400.00, blpop=40),
    dict(pid="m_pikaex", name="Pikachu ex (SIR)", tag="Surging Sparks · 238/191", era="2024",
         p=("2024 POKEMON SSP EN-SURGING SPARKS", "SPECIAL ILLUSTRATION RARE", "PIKACHU EX", "238"),
         b=("2024 POKEMON SCARLET & VIOLET", "SURGING SPARKS", "#238 PIKACHU EX SIR"), raw=209.76, psa=615.00, bl=41617.00, blpop=6),
    dict(pid="m_umbex", name="Umbreon ex (SIR)", tag="Prismatic Evolutions · 161/131", era="2025",
         p=("2025 POKEMON PRE EN-PRISMATIC EVOLUTIONS", "SPECIAL ILLUSTRATION RARE", "UMBREON EX", "161"),
         b=("2025 POKEMON SCARLET & VIOLET", "PRISMATIC EVOLUTIONS", "#161 UMBREON EX SIR"), raw=1050.65, psa=4000.00, bl=50000.00, blpop=16),
    dict(pid="m_bmew", name="Mew ex (SIR)", tag="Paldean Fates · 232/091", era="2024",
         p=("2024 POKEMON PAF EN-PALDEAN FATES", "SPECIAL ILLUSTRATION RARE", "MEW EX", "232"),
         b=("2024 POKEMON SCARLET & VIOLET", "PALDEAN FATES", "#232 MEW EX SIR"), raw=743.56, psa=2000.00, bl=236543.00, blpop=2),
]
HC = CARDS_[-1]
GOLD = (238, 208, 150)
HOOK, XF, SEG, FIN, END = 2.6, 0.35, 5.2, 7.4, 4.0
CW = 248; CH = round(CW * 1024 / 734)                     # raw card
PW = 330; PH = round(1981 * PW / 1170)                    # PSA slab
BW = 330; BH = round(1600 * BW / 1012)                    # BGS slab
XR, XP, XB = 160, 466, 820
TOP = 420; BOT = TOP + PH                                 # slabs bottom-aligned
def big(v): return f"${v:,.0f}" if v >= 1000 else f"${v:,.2f}"

def psa_slab(c):
    return psaslab.build(card_img(c["pid"], hi=True), *c["p"], seed=c["pid"]).resize((PW, PH), Image.LANCZOS)
def bgs_slab(c):
    return bgsslab.build(card_img(c["pid"], hi=True), *c["b"]).resize((BW, BH), Image.LANCZOS)

def title_row(size, small=0.55, col_last=WHITE):
    """RAW vs PSA 10 vs BGS 10 with smaller 'vs'"""
    parts = [("RAW", WHITE, 1), ("vs", MUTED, small), ("PSA 10", WHITE, 1), ("vs", MUTED, small), ("BGS 10", col_last, 1)]
    ims = [skew_text(t, font("anton", int(size * k)), c, stroke=2) for t, c, k in parts]
    gap = int(size * 0.16); tw = sum(i.width for i in ims) + gap * 4; hh = max(i.height for i in ims)
    row = Image.new("RGBA", (tw, hh), (0, 0, 0, 0)); x = 0
    for i in ims: row.alpha_composite(i, (x, hh - i.height - (int(size * 0.06) if i.height < hh else 0))); x += i.width + gap
    return row

class R:
    def __init__(s, cover="A"):
        s.cover = cover
        s.hbg = hook_bg(card_img(HC["pid"], hi=True), box=(0.16, 0.12, 0.84, 0.50), focus=(0.5, 0.5)); s.hero = cutout(HC["pid"], 1000)
        s.card = {c["pid"]: cutout(c["pid"], CW).resize((CW, CH), Image.LANCZOS) for c in CARDS_}
        s.ps = {c["pid"]: psa_slab(c) for c in CARDS_}
        s.bs = {c["pid"]: bgs_slab(c) for c in CARDS_}
        s.bg = {c["pid"]: dark_bg(card_img(c["pid"]), 0.5) for c in CARDS_}
        s.lock = lockup(60)

    def seg_frame(s, i, t):
        c = CARDS_[i]; fin = i == len(CARDS_) - 1; p = c["pid"]
        if fin: P0, P1, PC0, PC1, B0, B1, BC0, BC1, MX, ST = 0.8, 1.2, 1.25, 2.1, 2.5, 3.0, 3.1, 5.2, 5.5, 5.9
        else:   P0, P1, PC0, PC1, B0, B1, BC0, BC1, MX, ST = 0.6, 1.0, 1.05, 1.8, 2.0, 2.4, 2.45, 3.6, 3.85, 4.2
        img = s.bg[p].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        pill(d, "THE BIG REVEAL" if fin else f"CARD {i + 1} / {len(CARDS_)}", 236, 30,
             fill=(70, 14, 14, 235) if fin else (6, 60, 44, 235), col=(255, 120, 120) if fin else GREEN)
        ttl = title_row(88); shadow_paste(img, ttl, (W - ttl.width) // 2, 290, blur=8, dy=4)
        ph = 2 * math.pi * t / 2.4
        # raw card
        e = eout(t / 0.4); dx = -(1 - e) * 600; dy = -8 * (1 - math.cos(ph))
        rc = s.card[p].rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        cy = BOT - CH / 2 - 16
        shadow_paste(img, rc, XR + dx - rc.width / 2, cy + dy - rc.height / 2, blur=18, dy=10, alpha=170)
        def tag(x, txt, y, bg=(235, 240, 248, 255), fg=(14, 20, 32)):
            fb = font("ExtraBold", 24); tw = d.textlength(txt, font=fb)
            d.rounded_rectangle((x - tw / 2 - 16, y, x + tw / 2 + 16, y + 38), 19, fill=bg); d.text((x - tw / 2, y + 5), txt, font=fb, fill=fg)
        tag(XR, "RAW", BOT - CH - 70)
        # slabs
        for (x, sim, a0, a1, glow_t, col, h, label) in ((XP, s.ps[p], P0, P1, PC1, GREEN, PH, None), (XB, s.bs[p], B0, B1, BC1, GOLD, BH, "BLACK LABEL")):
            k = eout((t - a0) / (a1 - a0)); y0 = BOT - h
            if k > 0:
                sx = x + (1 - k) * 650; sy = y0 - 8 * (1 - math.cos(ph + math.pi))
                if t > glow_t:
                    g, pad = glow(sim, col, 20, 1.6); a = eout((t - glow_t) / 0.4)
                    g.putalpha(g.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(g, (int(sx - sim.width / 2 - pad), int(sy - pad)))
                rs = sim.rotate(0.8 * math.sin(ph + math.pi), resample=Image.BICUBIC, expand=True)
                shadow_paste(img, rs, sx - rs.width / 2, sy + h / 2 - rs.height / 2, blur=20, dy=12, alpha=170)
            else:
                d.rounded_rectangle((x - sim.width / 2, y0, x + sim.width / 2, BOT), 20, outline=(255, 255, 255, 230), width=3)
                q = skew_text("?", font("anton", 180), (235, 240, 248)); shadow_paste(img, q, x - q.width / 2, y0 + h / 2 - q.height / 2, blur=10)
        tag(XB, "BLACK LABEL", BOT + 12, bg=(16, 16, 18, 240), fg=GOLD)
        # name
        nm = fit_text(c["name"], "Bold", 1000, 44, WHITE); shadow_paste(img, nm, (W - nm.width) // 2, BOT + 66, blur=6, dy=3)
        ctext(d, c["tag"], font("Medium", 28), BOT + 120, (200, 208, 222))
        # prices
        y = BOT + 168
        rp = fit_text(money(c["raw"]), "anton", 270, 76, WHITE, stroke=2); ra = int(255 * eout((t - 0.3) / 0.3))
        rp.putalpha(rp.getchannel("A").point(lambda v: v * ra // 255)); shadow_paste(img, rp, XR - rp.width / 2, y, blur=10, dy=5, alpha=ra * 200 // 255)
        for x, c0, c1, val, col in ((XP, PC0, PC1, c["psa"], GREEN), (XB, BC0, BC1, c["bl"], GOLD)):
            kk = clamp01((t - c0) / (c1 - c0)); kk = 1 - (1 - kk) ** (4 if fin else 3)
            txt = "$???" if t < c0 else big(val * kk)
            pp = fit_text(txt, "anton", 330, 76, col if t >= c0 else (200, 208, 222), slant=0.1, stroke=2)
            shadow_paste(img, pp, x - pp.width / 2, y, blur=10, dy=5)
        # multiplier
        if t >= MX:
            u = eout((t - MX) / 0.3); sc = 1.25 - 0.25 * u
            mult = c["bl"] / c["raw"]
            parts = [skew_text("BLACK LABEL = ", font("anton", 96), WHITE, stroke=2), skew_text(f"{mult:,.0f}x", font("anton", 96), GOLD, slant=0.15, stroke=2),
                     skew_text(" RAW", font("anton", 96), WHITE, stroke=2)]
            tw = sum(q.width for q in parts) + 12; hh = max(q.height for q in parts)
            row = Image.new("RGBA", (tw, hh), (0, 0, 0, 0)); x = 0
            for q in parts: row.alpha_composite(q, (x, hh - q.height)); x += q.width + 6
            row = row.resize((int(row.width * sc), int(row.height * sc)), Image.LANCZOS)
            if row.width > 1000: row = row.resize((1000, int(row.height * 1000 / row.width)), Image.LANCZOS)
            row.putalpha(row.getchannel("A").point(lambda v: int(v * u)))
            shadow_paste(img, row, (W - row.width) // 2, BOT + 300 - (row.height - hh) // 2, blur=10, dy=5, alpha=int(200 * u))
        if t >= ST:
            a = int(255 * eout((t - ST) / 0.3)); n = c["blpop"]
            ctext(d, f"Only {n} Black Label{'s' if n != 1 else ''} exist{'s' if n == 1 else ''}", font("SemiBold", 32), BOT + 446, (225, 231, 242, a))
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def end_frame(s, t):
        img = s.bg[HC["pid"]].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        ttl = title_row(84); shadow_paste(img, ttl, (W - ttl.width) // 2, 290, blur=8, dy=4)
        y0, rh = 404, 238
        for i, c in enumerate(CARDS_):
            k = eout((t - 0.12 * i) / 0.4); y = y0 + i * rh + (1 - k) * 40; al = int(255 * k)
            d.rounded_rectangle((50, y, W - 50, y + rh - 20), 26, fill=(20, 25, 36, int(225 * k)), outline=(255, 255, 255, int(26 * k)), width=2)
            th = cutout(c["pid"], 140).resize((140, 196), Image.LANCZOS); th.putalpha(th.getchannel("A").point(lambda v: v * al // 255))
            img.alpha_composite(th, (80, int(y + 16)))
            d.text((250, y + 22), c["name"], font=font("Bold", 34), fill=WHITE + (al,))
            d.text((250, y + 66), f"{c['era']} · {c['tag']}", font=font("Medium", 23), fill=MUTED + (al,))
            d.text((250, y + 106), f"Raw {money(c['raw'])}  ·  PSA 10 {big(c['psa'])}", font=font("SemiBold", 27), fill=(225, 231, 242, al))
            d.text((250, y + 148), f"Black Label {big(c['bl'])}", font=font("Bold", 31), fill=GOLD + (al,))
            mt = f"{c['bl'] / c['raw']:,.0f}x"; fm = font("anton", 68)
            d.text((W - 80 - d.textlength(mt, font=fm), y + 66), mt, font=fm, fill=GOLD + (al,))
        if t > 1.0: pill(d, "Would you grade any of these?", 1598, 34)
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def hook(s, t, v=None):
        v = v or s.cover
        raw, psa, bl = f"${round(HC['raw']):,}", big(HC["psa"]), big(HC["bl"])
        if v == "A":   # one line, small 'vs'
            img = hook_frame(s.hero, s.hbg, t, "", [(raw, WHITE, False), ("→", MUTED, False), (psa, GREEN, False), ("→", MUTED, False), (bl, GOLD, True)], "Wait for the last one...")
            row = title_row(150, small=0.5)
            if row.width > 1010: row = row.resize((1010, round(row.height * 1010 / row.width)), Image.LANCZOS)
            shadow_paste(img, row, (W - row.width) // 2, 1240, blur=12, dy=6, alpha=230)
            return img
        if v == "B":   # two stacked lines
            img = hook_frame(s.hero, s.hbg, t, "", [], None)
            l1 = skew_text("RAW vs PSA 10", font("anton", 132), WHITE, stroke=2)
            l2a = skew_text("vs ", font("anton", 132), WHITE, stroke=2); l2b = skew_text("BLACK LABEL", font("anton", 132), GOLD, slant=0.12, stroke=2)
            shadow_paste(img, l1, (W - l1.width) // 2, 1120, blur=12, dy=6, alpha=230)
            tw = l2a.width + l2b.width; x = (W - tw) / 2
            shadow_paste(img, l2a, x, 1262, blur=12, dy=6); shadow_paste(img, l2b, x + l2a.width, 1262, blur=12, dy=6)
            ims = [skew_text(tx, font("anton", 118), col, slant=0.12 if sl else 0, stroke=2) for tx, col, sl in ((raw, WHITE, 0), ("→", MUTED, 0), (psa, GREEN, 0), ("→", MUTED, 0), (bl, GOLD, 1))]
            tw = sum(i.width for i in ims) + 26 * 4
            if tw > 1020: ims = [i.resize((int(i.width * 1020 / tw), int(i.height * 1020 / tw)), Image.LANCZOS) for i in ims]; tw = 1020
            x = (W - tw) / 2; mh = max(i.height for i in ims)
            for im in ims: shadow_paste(img, im, x, 1412 + (mh - im.height) // 2, blur=12, dy=6); x += im.width + 26
            sub = fit_text("Wait for the last one...", "anton", 980, 46, GREEN, slant=0.15); shadow_paste(img, sub, (W - sub.width) // 2, 1566, blur=8, dy=3)
            return img
        # C: three price columns with labels
        img = hook_frame(s.hero, s.hbg, t, "", [], None); d = ImageDraw.Draw(img, "RGBA")
        tt = fit_text("HOW MUCH IS IT WORTH?", "anton", 1000, 120, WHITE, stroke=2); shadow_paste(img, tt, (W - tt.width) // 2, 1200, blur=12, dy=6, alpha=230)
        cols = ((165, raw, WHITE, "RAW"), (490, psa, GREEN, "PSA 10"), (850, bl, GOLD, "BLACK LABEL"))
        for x, val, col, lab in cols:
            v_ = fit_text(val, "anton", 400 if lab == "BLACK LABEL" else 270, 112, col, slant=0.1 if lab == "BLACK LABEL" else 0, stroke=2)
            shadow_paste(img, v_, x - v_.width / 2, 1372 + (112 * 1.2 - v_.height) / 2, blur=12, dy=6)
            fb = font("ExtraBold", 28); tw = d.textlength(lab, font=fb)
            bg = (16, 16, 18, 240) if lab == "BLACK LABEL" else ((6, 60, 44, 235) if lab == "PSA 10" else (235, 240, 248, 255))
            fg = GOLD if lab == "BLACK LABEL" else (GREEN if lab == "PSA 10" else (14, 20, 32))
            d.rounded_rectangle((x - tw / 2 - 18, 1528, x + tw / 2 + 18, 1572), 22, fill=bg); d.text((x - tw / 2, 1533), lab, font=fb, fill=fg)
        for xa in (316, 660):
            ar = skew_text("→", font("anton", 70), MUTED); img.alpha_composite(ar, (int(xa - ar.width / 2), 1402))
        return img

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
    out = sys.argv[1]; cv = sys.argv[sys.argv.index("--cover") + 1] if "--cover" in sys.argv else "A"
    Rr = R(cv)
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        for v in "ABC": Rr.hook(2.5, v).convert("RGB").save(f"{b}_cover{v}.jpg", quality=90)
        Rr.seg_frame(1, 1.5).convert("RGB").save(b + "_s1.5.jpg", quality=88)
        Rr.seg_frame(1, 5.0).convert("RGB").save(b + "_s5.jpg", quality=88)
        Rr.seg_frame(4, 7.0).convert("RGB").save(b + "_fin.jpg", quality=88)
        Rr.end_frame(3).convert("RGB").save(b + "_end.jpg", quality=88)
    else: encode(Rr.frames(), out)
