"""Raw vs PSA 10 vs BGS 10 Black Label reel, v2 (Dec 6 2026, Grayson's layout): each card plays in two parts.
Part 1 = the usual Raw (left) vs PSA 10 (right). Then the raw card slides out, the PSA 10 slab moves to the left,
and part 2 = PSA 10 (left) vs Black Label (right), with the same count-up. Data and summary slide come from rvpb1.
python3 rvpb2.py out.mp4 [--preview]"""
import sys, math
from common import *
from cutout import cutout
import rvpb1 as V1
from rvpb1 import CARDS_, HC, GOLD, big, title_row

HOOK, XF, SEG, FIN, END = 2.6, 0.35, 6.9, 8.9, 4.0
CWID, CHT = 340, 475
PSW = 430; PSH = round(1981 * PSW / 1170); STOP = 425
BSW = round(PSH * 1012 / 1600); BSH = PSH
CARD_TOP = STOP + round(550 * PSW / 1170)
RX, SX = 300, 765

def psa_slab(c): return V1.psaslab.build(card_img(c["pid"], hi=True), *c["p"], seed=c["pid"]).resize((PSW, PSH), Image.LANCZOS)
def bgs_slab(c): return V1.bgsslab.build(card_img(c["pid"], hi=True), *c["b"]).resize((BSW, BSH), Image.LANCZOS)

def cover_title(size):
    """RAW vs PSA 10 vs BGS 10, all white, 'vs' smaller, half the usual gap inside 'PSA 10' / 'BGS 10'"""
    f = font("anton", size); sp = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(" ", font=f)
    items = [("RAW", 1, None), ("vs", 0.5, None), ("PSA", 1, "tight"), ("10", 1, None), ("vs", 0.5, None), ("BGS", 1, "tight"), ("10", 1, None)]
    ims = [skew_text(t, font("anton", int(size * k)), WHITE, stroke=2) for t, k, _ in items]
    gaps = [sp * 0.5 if items[i][2] == "tight" else size * 0.16 for i in range(len(items) - 1)]
    tw = int(sum(i.width for i in ims) + sum(gaps)); hh = max(i.height for i in ims)
    row = Image.new("RGBA", (tw, hh), (0, 0, 0, 0)); x = 0
    for i, im in enumerate(ims):
        row.alpha_composite(im, (int(x), hh - im.height - (int(size * 0.06) if im.height < hh else 0)))
        if i < len(gaps): x += im.width + gaps[i]
    return row

class R:
    def __init__(s):
        s.hbg = hook_bg(card_img(HC["pid"], hi=True), box=(0.16, 0.12, 0.84, 0.50), focus=(0.5, 0.5)); s.hero = cutout(HC["pid"], 1000)
        s.card = {c["pid"]: cutout(c["pid"], CWID).resize((CWID, CHT), Image.LANCZOS) for c in CARDS_}
        s.ps = {c["pid"]: psa_slab(c) for c in CARDS_}
        s.bs = {c["pid"]: bgs_slab(c) for c in CARDS_}
        s.bg = {c["pid"]: dark_bg(card_img(c["pid"]), 0.5) for c in CARDS_}
        s.lock = lockup(60)

    def seg_frame(s, i, t):
        c = CARDS_[i]; fin = i == len(CARDS_) - 1; p = c["pid"]
        # part 1: raw vs PSA 10
        sl0, sl1, cn0, cn1, mx = 0.7, 1.15, 1.2, 2.3, 2.4
        T0, T1 = 3.3, 3.95                                   # reset: raw out, PSA 10 slides left
        if fin: b0, b1, bc0, bc1, mx2, st = 4.35, 4.85, 4.95, 7.1, 7.35, 7.7
        else:   b0, b1, bc0, bc1, mx2, st = 4.15, 4.6, 4.65, 5.75, 5.9, 6.2
        img = s.bg[p].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        pill(d, "THE BIG REVEAL" if fin else f"CARD {i + 1} / {len(CARDS_)}", 236, 30,
             fill=(70, 14, 14, 235) if fin else (6, 60, 44, 235), col=(255, 120, 120) if fin else GREEN)
        ttl = title_row(88); shadow_paste(img, ttl, (W - ttl.width) // 2, 290, blur=8, dy=4)
        ph = 2 * math.pi * t / 2.4
        tr = eout((t - T0) / (T1 - T0))                    # 0 before the reset, 1 after
        # raw card (leaves to the left during the reset)
        if tr < 1:
            e = eout(t / 0.4); dx = -4 * math.sin(ph) - (1 - e) * 600 - tr * 700; dy = -9 * (1 - math.cos(ph))
            rc = s.card[p].rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
            if tr > 0: rc.putalpha(rc.getchannel("A").point(lambda v: int(v * (1 - tr))))
            shadow_paste(img, rc, RX + dx - rc.width / 2, CARD_TOP + CHT / 2 + dy - rc.height / 2, blur=20, dy=12, alpha=int(170 * (1 - tr)))
            fb = font("ExtraBold", 28); tw = d.textlength("RAW", font=fb); a = int(255 * (1 - tr)); x = RX + dx
            d.rounded_rectangle((x - tw / 2 - 20, CARD_TOP - 64, x + tw / 2 + 20, CARD_TOP - 22), 21, fill=(235, 240, 248, a))
            d.text((x - tw / 2, CARD_TOP - 60), "RAW", font=fb, fill=(14, 20, 32, a))
        # PSA 10 slab: right in part 1, slides to the left at the reset
        k = eout((t - sl0) / (sl1 - sl0))
        px = SX + (RX - SX) * tr
        if k > 0:
            sx = px + 4 * math.sin(ph + math.pi) + (1 - k) * 650; sy = STOP - 9 * (1 - math.cos(ph + math.pi))
            sim = s.ps[p]
            if t > cn1:
                g, pad = glow(sim, GREEN, 22, 1.6); a = eout((t - cn1) / 0.4)
                g.putalpha(g.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(g, (int(sx - PSW / 2 - pad), int(sy - pad)))
            rs = sim.rotate(0.8 * math.sin(ph + math.pi), resample=Image.BICUBIC, expand=True)
            shadow_paste(img, rs, sx - rs.width / 2, sy + PSH / 2 - rs.height / 2, blur=22, dy=14, alpha=170)
        else:
            d.rounded_rectangle((SX - PSW / 2, STOP, SX + PSW / 2, STOP + PSH), 22, outline=(255, 255, 255, 255), width=3)
            q = skew_text("?", font("anton", 220), (235, 240, 248)); shadow_paste(img, q, SX - q.width / 2, STOP + PSH / 2 - q.height / 2, blur=10)
        # Black Label slab (part 2, right)
        if t >= T1:
            kb = eout((t - b0) / (b1 - b0))
            if kb > 0:
                bx = SX + 4 * math.sin(ph) + (1 - kb) * 650; by = STOP - 9 * (1 - math.cos(ph))
                if t > bc1:
                    g, pad = glow(s.bs[p], GOLD, 22, 1.6); a = eout((t - bc1) / 0.4)
                    g.putalpha(g.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(g, (int(bx - BSW / 2 - pad), int(by - pad)))
                rs = s.bs[p].rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
                shadow_paste(img, rs, bx - rs.width / 2, by + BSH / 2 - rs.height / 2, blur=22, dy=14, alpha=170)
            else:
                a = int(255 * eout((t - T1) / 0.25))
                d.rounded_rectangle((SX - BSW / 2, STOP, SX + BSW / 2, STOP + BSH), 22, outline=(255, 255, 255, a), width=3)
                q = skew_text("?", font("anton", 220), (235, 240, 248)); q.putalpha(q.getchannel("A").point(lambda v: v * a // 255))
                shadow_paste(img, q, SX - q.width / 2, STOP + BSH / 2 - q.height / 2, blur=10, alpha=a * 200 // 255)
            fb = font("ExtraBold", 26); tw = d.textlength("BLACK LABEL", font=fb); a = int(255 * eout((t - T1) / 0.3))
            d.rounded_rectangle((SX - tw / 2 - 18, STOP + BSH - 22, SX + tw / 2 + 18, STOP + BSH + 18), 20, fill=(16, 16, 18, int(240 * a / 255)))
            d.text((SX - tw / 2, STOP + BSH - 17), "BLACK LABEL", font=fb, fill=GOLD + (a,))
        # name
        nm = fit_text(c["name"], "Bold", 1000, 46, WHITE); shadow_paste(img, nm, (W - nm.width) // 2, 1188, blur=6, dy=3)
        ctext(d, c["tag"], font("Medium", 29), 1244, (200, 208, 222))
        # prices
        y = 1290
        if tr < 1:
            rp = fit_text(money(c["raw"]), "anton", 470, 84, WHITE, stroke=2); ra = int(255 * eout((t - 0.3) / 0.3) * (1 - tr))
            rp.putalpha(rp.getchannel("A").point(lambda v: v * ra // 255)); shadow_paste(img, rp, RX - rp.width / 2 - tr * 700, y, blur=10, dy=5, alpha=ra * 200 // 255)
        ar = skew_text("→", font("anton", 80), GOLD if t >= T1 else GREEN); img.alpha_composite(ar, (W // 2 - ar.width // 2, y + 8))
        kk = clamp01((t - cn0) / (cn1 - cn0)); kk = 1 - (1 - kk) ** 3
        ptxt = "$???" if t < cn0 else big(c["psa"] * kk)
        pp = fit_text(ptxt, "anton", 470, 84, GREEN if t >= cn0 else (200, 208, 222), slant=0.1, stroke=2)
        shadow_paste(img, pp, px - pp.width / 2, y, blur=10, dy=5)
        if t >= T1:
            kb = clamp01((t - bc0) / (bc1 - bc0)); kb = 1 - (1 - kb) ** (4 if fin else 3)
            btxt = "$???" if t < bc0 else big(c["bl"] * kb)
            bp = fit_text(btxt, "anton", 470, 84, GOLD if t >= bc0 else (200, 208, 222), slant=0.1, stroke=2)
            shadow_paste(img, bp, SX - bp.width / 2, y, blur=10, dy=5)
        # multipliers
        def mrow(left, val, right, col, u):
            sc = 1.25 - 0.25 * u
            parts = [skew_text(left, font("anton", 100), WHITE, stroke=2), skew_text(val, font("anton", 100), col, slant=0.15, stroke=2), skew_text(right, font("anton", 100), WHITE, stroke=2)]
            tw = sum(q.width for q in parts) + 12; hh = max(q.height for q in parts)
            row = Image.new("RGBA", (tw, hh), (0, 0, 0, 0)); x = 0
            for q in parts: row.alpha_composite(q, (x, hh - q.height)); x += q.width + 6
            row = row.resize((int(row.width * sc), int(row.height * sc)), Image.LANCZOS)
            if row.width > 1000: row = row.resize((1000, int(row.height * 1000 / row.width)), Image.LANCZOS)
            return row, hh
        if mx <= t < T0 + 0.25:
            u = eout((t - mx) / 0.3); fade = 1 - clamp01((t - T0) / 0.25)
            row, hh = mrow("PSA 10 = ", f"{c['psa'] / c['raw']:.0f}x", " RAW", GREEN, u)
            row.putalpha(row.getchannel("A").point(lambda v: int(v * u * fade)))
            shadow_paste(img, row, (W - row.width) // 2, 1408 - (row.height - hh) // 2, blur=10, dy=5, alpha=int(200 * u * fade))
        if t >= mx2:
            u = eout((t - mx2) / 0.3)
            row, hh = mrow("BLACK LABEL = ", f"{c['bl'] / c['psa']:,.0f}x", " PSA 10", GOLD, u)
            row.putalpha(row.getchannel("A").point(lambda v: int(v * u)))
            shadow_paste(img, row, (W - row.width) // 2, 1408 - (row.height - hh) // 2, blur=10, dy=5, alpha=int(200 * u))
        if t >= st:
            a = int(255 * eout((t - st) / 0.3)); n = c["blpop"]
            ctext(d, f"Only {n} Black Labels exist", font("SemiBold", 32), 1550, (225, 231, 242, a))
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def end_frame(s, t):
        return V1.R.end_frame(s, t)

    def hook(s, t):
        img = hook_frame(s.hero, s.hbg, t, "", [], None)
        # darken + soften the busy bottom of the card behind the title
        y0, y1 = 1150, 1560
        band = img.crop((0, y0, W, y1)).filter(ImageFilter.GaussianBlur(3))
        m = Image.new("L", band.size, 0); md = ImageDraw.Draw(m)
        for y in range(band.height):
            e = min(1, y / 60, (band.height - y) / 60); md.line([(0, y), (W, y)], fill=int(255 * e))
        img.paste(band, (0, y0), m)
        dk = Image.new("RGBA", (W, y1 - y0), (0, 0, 0, 0)); dd = ImageDraw.Draw(dk)
        for y in range(y1 - y0):
            e = min(1, y / 80, (y1 - y0 - y) / 80); dd.line([(0, y), (W, y)], fill=(6, 8, 14, int(120 * e)))
        img.alpha_composite(dk, (0, y0))
        row = cover_title(168)
        if row.width > 1040: row = row.resize((1040, round(row.height * 1040 / row.width)), Image.LANCZOS)
        shadow_paste(img, row, (W - row.width) // 2, 1196, blur=12, dy=6, alpha=230)
        ims = [skew_text(tx, font("anton", 176), col, slant=0.12 if sl else 0, stroke=2) for tx, col, sl in
               ((f"${round(HC['raw']):,}", WHITE, 0), ("→", WHITE, 0), (big(HC["bl"]), GREEN, 1))]
        tw = sum(i.width for i in ims) + 34 * 2
        if tw > 1030: ims = [i.resize((int(i.width * 1030 / tw), int(i.height * 1030 / tw)), Image.LANCZOS) for i in ims]; tw = 1030
        x = (W - tw) / 2; mh = max(i.height for i in ims)
        for im in ims: shadow_paste(img, im, x, 1372 + (mh - im.height) // 2, blur=12, dy=6); x += im.width + 34
        sub = fit_text("Wait for the last one...", "anton", 980, 48, GREEN, slant=0.15); shadow_paste(img, sub, (W - sub.width) // 2, 1580, blur=8, dy=3)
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
    out = sys.argv[1]; Rr = R()
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        Rr.hook(2.5).convert("RGB").save(b + "_cover.jpg", quality=92)
        for tt in (2.8, 3.6, 4.4, 6.4): Rr.seg_frame(2, tt).convert("RGB").save(f"{b}_s{tt}.jpg", quality=88)
        Rr.seg_frame(4, 8.4).convert("RGB").save(b + "_fin.jpg", quality=88)
    else: encode(Rr.frames(), out)
