"""One card > a whole set reel. python3 cardset.py out.mp4 [--preview]
Card = TCGplayer market (NM, raw). Set = TCG Quant total set value (sum of every card's TCGplayer market price, one copy each). Dec 2 2026."""
import sys, math, random
from common import *

ROUNDS = [
    dict(pid=662184, name="Mega Charizard X ex (SIR)", sub="Phantasmal Flames · 125/094", price=525.07,
         set="Perfect Order", n=107, total=419.90, thumbs=[684339, 684342, 684338, 684385, 684392, 684362, 684395, 684415, 684341, 684333, 684361, 684368, 684413, 684391]),
    dict(pid=610516, name="Umbreon ex (SIR)", sub="Prismatic Evolutions · 161/131", price=1077.81,
         set="Obsidian Flames", n=223, total=389.37, thumbs=[509980, 509945, 509989, 509949, 509944, 509983, 509963, 509952, 509955, 509957, 509951, 509956, 509979, 509950]),
    dict(pid=246723, name="Umbreon VMAX (Alt Art)", sub="Evolving Skies · 215/203", price=2117.92,
         set="Chaos Rising", n=113, total=412.21, thumbs=[693517, 693518, 693465, 693510, 693513, 693451, 693542, 693516, 693564, 693489, 693446, 693491, 693501, 693548]),
    dict(pid=183899, name="Latias & Latios GX (Alt Art)", sub="Team Up · 170/181", price=4766.24,
         set="Darkness Ablaze", n=196, total=239.73, thumbs=[219233, 219312, 219319, 219320, 219318, 219232, 219298, 219297, 219321, 219313, 219055, 219443, 219323, 219305]),
]
HERO = 662184   # Mega Charizard X on the cover (Grayson: Lillie used too often lately, Dec 2)
HOOK, SEG, FIN, END, XF = 2.6, 5.4, 7.2, 3.8, 0.25
LX, RX = 285, 800
CW = 410; CH = round(CW * 1000 / 717); CTOP = 500
TW = 150
TH_DIR = "/home/claude/newreels/thumbs/"

def usd(v): return f"${v:,.2f}"
def verdict(r):
    m = r["price"] / r["total"]
    return ("WORTH", f"{m:.1f}x THE WHOLE SET")

class CS:
    def __init__(s):
        s.hero = Image.open(f"/home/claude/newreels/cards/{HERO}_sr.png").convert("RGB").filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2)); s.hbg = hook_bg(s.hero, box=(0.16, 0.16, 0.84, 0.44), focus=(0.5, 0.5))
        s.card = {r["pid"]: rounded(card_img(r["pid"], hi=True).resize((CW, CH), Image.LANCZOS), 20) for r in ROUNDS}
        s.bg = {r["pid"]: dark_bg(card_img(r["pid"], hi=True), 0.38) for r in ROUNDS}
        s.th = {}
        for r in ROUNDS:
            for p in r["thumbs"]:
                im = Image.open(TH_DIR + f"{p}.jpg").convert("RGB"); s.th[p] = rounded(im.resize((TW, round(TW * im.height / im.width)), Image.LANCZOS), 9)
        s.lock = lockup(56)
        s.pile = {}
        for i, r in enumerate(ROUNDS):
            rnd = random.Random(100 + i)
            s.pile[i] = [(rnd.uniform(-85, 85), rnd.uniform(-60, 70), rnd.uniform(-18, 18)) for _ in r["thumbs"]]
        s.pile_left = {}
        for i, r in enumerate(ROUNDS):
            xs = []
            for k, (ox, oy, rot) in enumerate(s.pile[i]):
                th = s.th[r["thumbs"][k]]; c, sn = abs(math.cos(math.radians(rot))), abs(math.sin(math.radians(rot)))
                xs.append(RX + ox - (th.width * c + th.height * sn) / 2)
            s.pile_left[i] = min(xs)

    def seg_frame(s, i, t):
        r = ROUNDS[i]; fin = i == len(ROUNDS) - 1; p = r["pid"]
        c0, c1, vt = (0.7, 4.4, 4.7) if fin else (0.6, 3.0, 3.3)
        img = s.bg[p].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 58))
        pill(d, "THE BIG ONE" if fin else f"ROUND {i + 1} / {len(ROUNDS)}", 168, 30,
             fill=(70, 14, 14, 235) if fin else (6, 60, 44, 235), col=(255, 120, 120) if fin else GREEN)
        ttl = fit_text("1 CARD vs THE WHOLE SET", "anton", 1000, 92, WHITE, stroke=2)
        shadow_paste(img, ttl, (W - ttl.width) // 2, 206, blur=8, dy=4)
        won = t >= vt; ph = 2 * math.pi * t / 2.4
        # labels
        for cx, txt in ((LX, "1 CARD"), (RX, "THE WHOLE SET")):
            fb = font("ExtraBold", 28); tw = d.textlength(txt, font=fb)
            d.rounded_rectangle((cx - tw / 2 - 20, CTOP - 66, cx + tw / 2 + 20, CTOP - 24), 21, fill=(235, 240, 248, 255))
            d.text((cx - tw / 2, CTOP - 62), txt, font=fb, fill=(14, 20, 32))
        # single card
        e = eout(t / 0.4); dx = -(1 - e) * 600; dy = -8 * (1 - math.cos(ph))
        cd = s.card[p]
        if won:
            g, pad = glow(cd, GREEN, 24, 1.8); a = eout((t - vt) / 0.4)
            g.putalpha(g.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(g, (int(LX - CW / 2 - pad + dx), int(CTOP + dy - pad)))
        rc = cd.rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        shadow_paste(img, rc, LX - rc.width / 2 + dx, CTOP + CH / 2 + dy - rc.height / 2, blur=20, dy=12, alpha=170)
        # set pile: thumbs drop in while the counter climbs
        n = len(r["thumbs"]); py0 = CTOP + CH / 2 + 5
        for k, (ox, oy, rot) in enumerate(s.pile[i]):
            tk = c0 + (c1 - c0 - 0.35) * k / max(1, n - 1)
            u = eout((t - tk) / 0.32)
            if u <= 0: continue
            th = s.th[r["thumbs"][k]]
            if won: th = dim(th, 0.55)
            th = th.rotate(rot, resample=Image.BICUBIC, expand=True)
            shadow_paste(img, th, RX + ox - th.width / 2, py0 + oy - th.height / 2 - (1 - u) * 520, blur=10, dy=6, alpha=int(150 * u))
        more = r["n"] - n
        if t >= c1 - 0.2:
            a = int(255 * eout((t - c1 + 0.2) / 0.3)); fb = font("ExtraBold", 30); txt = f"+ {more} MORE CARDS"; tw = d.textlength(txt, font=fb)
            d.rounded_rectangle((RX - tw / 2 - 18, py0 + 190, RX + tw / 2 + 18, py0 + 234), 22, fill=(20, 25, 36, min(235, a)), outline=(255, 255, 255, a // 4), width=2)
            d.text((RX - tw / 2, py0 + 195), txt, font=fb, fill=(255, 255, 255, a))
        # VS
        vs = skew_text("VS", font("anton", 96), GREEN, slant=0.12, stroke=2); vx = ((LX + CW / 2) + s.pile_left[i]) / 2   # midway between the card and this round's set pile
        shadow_paste(img, vs, vx - vs.width / 2, CTOP + CH / 2 - vs.height / 2 - 30, blur=10, dy=5)
        # names
        yN = CTOP + CH + 34
        nm = fit_text(r["name"], "Bold", 470, 36, WHITE); shadow_paste(img, nm, LX - nm.width / 2, yN, blur=6, dy=3)
        sb = fit_text(r["sub"], "Medium", 470, 25, (200, 208, 222)); img.alpha_composite(sb, (int(LX - sb.width / 2), yN + 50))
        sn = fit_text(r["set"], "Bold", 470, 36, WHITE); shadow_paste(img, sn, RX - sn.width / 2, yN, blur=6, dy=3)
        ss = fit_text(f"All {r['n']} cards, 1 of each", "Medium", 470, 25, (200, 208, 222)); img.alpha_composite(ss, (int(RX - ss.width / 2), yN + 50))
        # prices
        yP = yN + 96
        lp = fit_text(usd(r["price"]), "anton", 470, 78, GREEN if won else WHITE, slant=0.1 if won else 0, stroke=2)
        la = int(255 * eout((t - 0.3) / 0.3)); lp.putalpha(lp.getchannel("A").point(lambda v: v * la // 255))
        shadow_paste(img, lp, LX - lp.width / 2, yP, blur=10, dy=5, alpha=la * 200 // 255)
        kk = clamp01((t - c0) / (c1 - c0)); kk = 1 - (1 - kk) ** 2.2
        rp = fit_text(usd(r["total"] * kk), "anton", 470, 78, (255, 120, 120) if won else WHITE, stroke=2)
        shadow_paste(img, rp, RX - rp.width / 2, yP, blur=10, dy=5)
        # verdict
        if won:
            u = eout((t - vt) / 0.3); sc = 1.25 - 0.25 * u
            a_, b_ = verdict(r)
            l1 = fit_text(a_, "anton", 1000, 86, WHITE, stroke=2); l2 = fit_text(b_, "anton", 1000, 112, GREEN, slant=0.14, stroke=2)
            for im_, yy in ((l1, yP + 120), (l2, yP + 212)):
                im2 = im_.resize((int(im_.width * sc), int(im_.height * sc)), Image.LANCZOS)
                im2.putalpha(im2.getchannel("A").point(lambda v: int(v * u)))
                shadow_paste(img, im2, (W - im2.width) / 2, yy - (im2.height - im_.height) / 2, blur=10, dy=5, alpha=int(200 * u))
        ctext(d, "TCGQuant.com", font("Bold", 38), 1785, GREEN)
        return img

    def end_frame(s, t):
        img = s.bg[ROUNDS[-1]["pid"]].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 58))
        ttl = fit_text("1 CARD vs THE WHOLE SET", "anton", 1000, 92, WHITE, stroke=2); shadow_paste(img, ttl, (W - ttl.width) // 2, 160, blur=8, dy=4)
        y0, rh = 330, 280
        for i, r in enumerate(ROUNDS):
            k = eout((t - 0.12 * i) / 0.4); y = y0 + i * rh + (1 - k) * 40; al = int(255 * k)
            d.rounded_rectangle((50, y, W - 50, y + rh - 26), 26, fill=(20, 25, 36, int(225 * k)), outline=(255, 255, 255, int(26 * k)), width=2)
            th = rounded(card_img(r["pid"]).resize((150, 209), Image.LANCZOS), 10); th.putalpha(th.getchannel("A").point(lambda v: v * al // 255))
            img.alpha_composite(th, (80, int(y + 22)))
            d.text((260, y + 30), r["name"], font=font("Bold", 34), fill=WHITE + (al,))
            d.text((260, y + 78), usd(r["price"]), font=font("SemiBold", 32), fill=GREEN + (al,))
            d.text((260, y + 130), f"vs {r['set']} (all {r['n']} cards)", font=font("Medium", 26), fill=MUTED + (al,))
            d.text((260, y + 168), usd(r["total"]), font=font("SemiBold", 32), fill=(255, 120, 120, al))
            m = r["price"] / r["total"]; mt = f"{m:.1f}x"; fm = font("anton", 76)
            d.text((W - 80 - d.textlength(mt, font=fm), y + 72), mt, font=fm, fill=GREEN + (al,))
        if t > 1.0: pill(d, "The card or the whole set? Comment below", 1520, 34)
        ctext(d, "TCGQuant.com", font("Bold", 38), 1785, GREEN)
        return img

    def hook(s, t):
        return hook_frame(s.hero, s.hbg, t, "THIS ONE CARD", [("BEATS A", WHITE, False), ("WHOLE SET", GREEN, True)], "Wait for the last one...")

    def frames(s):
        durs = [SEG] * (len(ROUNDS) - 1) + [FIN]; starts = np.cumsum([0] + durs)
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
                        if b <= u < b + XF:
                            im = Image.blend(at(b - 1e-3).convert("RGB"), im.convert("RGB"), (u - b) / XF)
            yield im

if __name__ == "__main__":
    out = sys.argv[1]; R = CS()
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        R.hook(2.5).convert("RGB").save(b + "_hook.jpg", quality=88)
        R.seg_frame(0, 1.8).convert("RGB").save(b + "_r1mid.jpg", quality=88)
        R.seg_frame(0, 4.5).convert("RGB").save(b + "_r1end.jpg", quality=88)
        R.seg_frame(3, 6.5).convert("RGB").save(b + "_fin.jpg", quality=88)
        R.end_frame(3).convert("RGB").save(b + "_end.jpg", quality=88)
    else: encode(R.frames(), out)
