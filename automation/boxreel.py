"""Booster box MSRP -> today reel (Dec 7 2026): python3 boxreel.py out.mp4 [--preview]
MSRP = $143.64 (36 packs x $3.99, Sword & Shield era). Today = TCGplayer market price (Dec 7 2026)."""
import sys, math
sys.path.insert(0, "/home/claude/daily/2026-12-07/box")
from common import *
from cutout import cutout

BD = "/home/claude/daily/2026-12-07/box/img/"
MSRP = 143.64
BOXES = [
    dict(k="brs", name="Brilliant Stars", rel="Released Feb 2022", now=616.86),
    dict(k="base", name="Sword & Shield Base Set", rel="Released Feb 2020", now=737.24),
    dict(k="lo", name="Lost Origin", rel="Released Sep 2022", now=772.88),
    dict(k="fs", name="Fusion Strike", rel="Released Nov 2021", now=982.16),
    dict(k="es", name="Evolving Skies", rel="Released Aug 2021", now=2247.48),
]
HB = BOXES[-1]
HOOK, XF, SEG, FIN, END = 2.6, 0.35, 4.6, 6.2, 4.0
BWID = 720; BTOP = 400; BMAXH = 755

def big(v): return f"${v:,.2f}"

class R:
    def __init__(s):
        s.box = {}
        for b in BOXES:
            im = Image.open(BD + b["k"] + ".png").convert("RGBA")
            w = BWID; h = round(im.height * w / im.width)
            if h > BMAXH: h = BMAXH; w = round(im.width * h / im.height)
            s.box[b["k"]] = im.resize((w, h), Image.LANCZOS)
        s.bg = {b["k"]: dark_bg(Image.open(BD + b["k"] + ".jpg").convert("RGB"), 0.45) for b in BOXES}
        s.lock = lockup(60)
        es = Image.open(BD + "es.jpg").convert("RGB")
        s.hbg = hook_bg(es, box=(0.15, 0.05, 0.85, 0.35), focus=(0.5, 0.5))
        s.hbox = Image.open(BD + "es.png").convert("RGBA")
        s.hcard = cutout("m_umbvmax", 900)

    def seg_frame(i, s=None, t=0): pass

    def seg(s, i, t):
        b = BOXES[i]; fin = i == len(BOXES) - 1; k = b["k"]
        cn0, cn1, mx, st = (1.0, 3.6, 3.9, 4.3) if fin else (0.9, 2.4, 2.6, 3.0)
        img = s.bg[k].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        pill(d, "THE BIG REVEAL" if fin else f"BOX {i + 1} / {len(BOXES)}", 236, 30,
             fill=(70, 14, 14, 235) if fin else (6, 60, 44, 235), col=(255, 120, 120) if fin else GREEN)
        ttl = fit_text("BOOSTER BOX: MSRP vs TODAY", "anton", 1000, 88, WHITE, stroke=2); shadow_paste(img, ttl, (W - ttl.width) // 2, 290, blur=8, dy=4)
        # box
        ph = 2 * math.pi * t / 2.4; e = eout(t / 0.45)
        bx = s.box[k]; sc = 0.85 + 0.15 * e
        if t > cn1:
            g, pad = glow(bx, GREEN, 26, 1.4); a = eout((t - cn1) / 0.4)
            g.putalpha(g.getchannel("A").point(lambda v: int(v * a)))
            img.alpha_composite(g, (int(W / 2 - bx.width / 2 - pad), int(BTOP + (BMAXH - bx.height) - pad)))
        bxs = bx.resize((int(bx.width * sc), int(bx.height * sc)), Image.LANCZOS).rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        bxs.putalpha(bxs.getchannel("A").point(lambda v: int(v * e)))
        cy = BTOP + BMAXH - bx.height / 2 - 10 * (1 - math.cos(ph))
        shadow_paste(img, bxs, W / 2 - bxs.width / 2, cy - bxs.height / 2, blur=24, dy=16, alpha=int(170 * e))
        # name
        nm = fit_text(b["name"], "Bold", 1000, 50, WHITE); shadow_paste(img, nm, (W - nm.width) // 2, 1172, blur=6, dy=3)
        ctext(d, f"{b['rel']} · 36 packs", font("Medium", 29), 1232, (200, 208, 222))
        # prices
        y = 1282
        a0 = int(255 * eout((t - 0.4) / 0.3))
        mp = fit_text(big(MSRP), "anton", 420, 84, WHITE, stroke=2); mp.putalpha(mp.getchannel("A").point(lambda v: v * a0 // 255))
        shadow_paste(img, mp, 300 - mp.width / 2, y, blur=10, dy=5, alpha=a0 * 200 // 255)
        ar = skew_text("→", font("anton", 80), GREEN); img.alpha_composite(ar, (W // 2 - ar.width // 2, y + 8))
        kk = clamp01((t - cn0) / (cn1 - cn0)); kk = 1 - (1 - kk) ** (4 if fin else 3)
        val = MSRP + (b["now"] - MSRP) * kk
        tp = fit_text(big(val) if t >= cn0 else "$???", "anton", 440, 84, GREEN if t >= cn0 else (200, 208, 222), slant=0.1, stroke=2)
        shadow_paste(img, tp, 780 - tp.width / 2, y, blur=10, dy=5)
        fl = font("Bold", 26)
        ctext(d, "MSRP", fl, y + 108, (200, 208, 222, a0), cx=300); ctext(d, "TODAY", fl, y + 108, (200, 208, 222, a0), cx=780)
        if t >= mx:
            u = eout((t - mx) / 0.3); scl = 1.25 - 0.25 * u
            parts = [skew_text(f"{b['now'] / MSRP:.1f}x", font("anton", 120), GREEN, slant=0.15, stroke=2), skew_text(" MSRP", font("anton", 120), WHITE, stroke=2)]
            tw = sum(q.width for q in parts) + 26; hh = max(q.height for q in parts)
            row = Image.new("RGBA", (tw, hh), (0, 0, 0, 0)); x = 0
            for q in parts: row.alpha_composite(q, (x, hh - q.height)); x += q.width + 26
            row = row.resize((int(row.width * scl), int(row.height * scl)), Image.LANCZOS)
            row.putalpha(row.getchannel("A").point(lambda v: int(v * u)))
            shadow_paste(img, row, (W - row.width) // 2, 1450 - (row.height - hh) // 2, blur=10, dy=5, alpha=int(200 * u))
        if t >= st:
            a = int(255 * eout((t - st) / 0.3))
            ctext(d, f"That's {big(b['now'] / 36)} per pack", font("SemiBold", 34), 1598, (225, 231, 242, a))
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def end_frame(s, t):
        img = s.bg[HB["k"]].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        ttl = fit_text("BOOSTER BOX: MSRP vs TODAY", "anton", 1000, 84, WHITE, stroke=2); shadow_paste(img, ttl, (W - ttl.width) // 2, 290, blur=8, dy=4)
        y0, rh = 404, 236
        for i, b in enumerate(BOXES):
            k = eout((t - 0.12 * i) / 0.4); y = y0 + i * rh + (1 - k) * 40; al = int(255 * k)
            d.rounded_rectangle((50, y, W - 50, y + rh - 20), 26, fill=(20, 25, 36, int(225 * k)), outline=(255, 255, 255, int(26 * k)), width=2)
            th = s.box[b["k"]]; th = th.resize((round(th.width * 190 / th.height), 190), Image.LANCZOS)
            if th.width > 200: th = th.resize((200, round(th.height * 200 / th.width)), Image.LANCZOS)
            th.putalpha(th.getchannel("A").point(lambda v: v * al // 255))
            img.alpha_composite(th, (int(70 + (200 - th.width) / 2), int(y + 8 + (190 - th.height) / 2)))
            d.text((300, y + 30), b["name"], font=font("Bold", 34), fill=WHITE + (al,))
            d.text((300, y + 78), b["rel"], font=font("Medium", 23), fill=MUTED + (al,))
            d.text((300, y + 120), f"{big(MSRP)} → {big(b['now'])}", font=font("Bold", 31), fill=(225, 231, 242, al))
            mt = f"{b['now'] / MSRP:.1f}x"; fm = font("anton", 68)
            d.text((W - 80 - d.textlength(mt, font=fm), y + 60), mt, font=fm, fill=GREEN + (al,))
        if t > 1.0: pill(d, "Which box would you hold?", 1598, 34)
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def hook(s, t):
        u = min(1.0, t / 1.5); bs = 1 + 0.02 * u
        bgz = s.hbg.resize((int(W * bs), int(H * bs)), Image.BICUBIC); ox = (bgz.width - W) // 2; oy = int((bgz.height - H) / 2 + 18 * u)
        img = bgz.crop((ox, oy, ox + W, oy + H))
        ph = 2 * math.pi * t / 2.4; sc = 1 + 0.04 * (1 - (1 - min(1.0, t / 2.0)) ** 2)
        ang = 1.0 * math.sin(ph); dy = -12 * (1 - math.cos(ph))
        bw = int(590 * sc); bh = round(s.hbox.height * bw / s.hbox.width)
        bx = s.hbox.resize((bw, bh), Image.LANCZOS).rotate(4 + ang, resample=Image.BICUBIC, expand=True)
        shadow_paste(img, bx, 370 - bx.width / 2, 270 + dy, blur=26, dy=14, alpha=170)
        cw = int(470 * sc); ch = round(s.hcard.height * cw / s.hcard.width)
        cd = s.hcard.resize((cw, ch), Image.LANCZOS).rotate(-6 - ang, resample=Image.BICUBIC, expand=True)
        shadow_paste(img, cd, 790 - cd.width / 2, 420 - dy * 0.7, blur=26, dy=14, alpha=180)
        img.alpha_composite(bottom_fade())
        tt = fit_text("BOOSTER BOX: MSRP vs TODAY", "anton", 1020, 120, WHITE, stroke=2); shadow_paste(img, tt, (W - tt.width) // 2, 1225, blur=12, dy=6, alpha=230)
        ims = [skew_text(tx, font("anton", 160), col, slant=0.12 if sl else 0, stroke=2) for tx, col, sl in
               ((f"${round(MSRP)}", WHITE, 0), ("→", WHITE, 0), (f"${HB['now']:,.0f}", GREEN, 1))]
        tw = sum(i.width for i in ims) + 34 * 2
        if tw > 1020: ims = [i.resize((int(i.width * 1020 / tw), int(i.height * 1020 / tw)), Image.LANCZOS) for i in ims]; tw = 1020
        x = (W - tw) / 2; mh = max(i.height for i in ims)
        for im in ims: shadow_paste(img, im, x, 1385 + (mh - im.height) // 2, blur=12, dy=6); x += im.width + 34
        sub = fit_text("Wait for the last one...", "anton", 980, 50, GREEN, slant=0.15); shadow_paste(img, sub, (W - sub.width) // 2, 1580, blur=8, dy=3)
        lk = lockup(34); img.alpha_composite(lk, ((W - lk.width) // 2, 1660))
        return img

    def frames(s):
        durs = [SEG] * (len(BOXES) - 1) + [FIN]; starts = np.cumsum([0] + durs)
        total = HOOK + starts[-1] + END
        def at(u):
            if u >= starts[-1]: return s.end_frame(u - starts[-1])
            i = int(np.searchsorted(starts, u, side="right") - 1); return s.seg(i, u - starts[i])
        for fi in range(int(total * FPS)):
            t = fi / FPS
            if t < HOOK: im = s.hook(t)
            else:
                u = t - HOOK; im = at(u)
                if u < XF: im = Image.blend(s.hook(t).convert("RGB"), im.convert("RGB"), u / XF)
                else:
                    for b in starts[1:]:
                        if b <= u < b + 0.25: im = Image.blend(at(b - 1e-3).convert("RGB"), im.convert("RGB"), (u - b) / 0.25)
            yield im

if __name__ == "__main__":
    out = sys.argv[1]; Rr = R()
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        Rr.hook(2.5).convert("RGB").save(b + "_cover.jpg", quality=92)
        Rr.seg(1, 1.5).convert("RGB").save(b + "_s1.jpg", quality=88)
        Rr.seg(1, 4.0).convert("RGB").save(b + "_s2.jpg", quality=88)
        Rr.seg(4, 5.5).convert("RGB").save(b + "_fin.jpg", quality=88)
        Rr.end_frame(3).convert("RGB").save(b + "_end.jpg", quality=88)
    else: encode(Rr.frames(), out)
