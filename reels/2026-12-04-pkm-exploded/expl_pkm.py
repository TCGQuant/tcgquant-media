"""Pokemon cards that exploded (Dec 4 2026), PC-safe layout: python3 expl_pkm.py out.mp4 [--preview]"""
import sys, math
from common import *
from cutout import cutout

CARDS_ = [  # ascending, so the biggest jump is the finale. Pokemon, Dec 4 2026: XY/SM via PriceCharting ungraded (Dec 2025 vs now), SV via TCGplayer NM market (week of Dec 8 2025 vs Nov 30 2026)
    dict(pid="sv35_170", name="Squirtle", tag="151 · Illustration Rare", then=45.33, now=81.62),
    dict(pid="sm9_164", name="Gengar & Mimikyu GX", tag="Team Up · Full Art", then=185.49, now=345.10),
    dict(pid="xy4_122", name="Dialga EX", tag="Phantom Forces · Secret Rare", then=302.31, now=568.36),
    dict(pid="sm8_226", name="Mimikyu GX", tag="Lost Thunder · Rainbow Rare", then=162.64, now=307.47),
    dict(pid="xy5_150", name="Groudon EX", tag="Primal Clash · Full Art", then=50.00, now=95.30),
    dict(pid="xy7_091", name="Tyranitar EX", tag="Ancient Origins · Full Art", then=46.83, now=100.56),
    dict(pid="xy6_104", name="Rayquaza EX", tag="Roaring Skies · Full Art", then=67.95, now=152.57),
    dict(pid="xy3_113", name="M Lucario EX", tag="Furious Fists · Full Art", then=50.00, now=129.94),
]
for c in CARDS_: c["pct"] = round((c["now"] / c["then"] - 1) * 100)
HERO = "xy6_104"   # Rayquaza EX cover (no waifu card among the top gainers)
HOOK, XF, RD, END = 2.6, 0.35, 3.3, 3.6
CW = 680; CH = int(CW * 1006 / 720); CTOP = 300
DARKG = (8, 70, 50)

def arrow(length, shaft, head_w, head_l, ang=-35):
    """green up-arrow, rotated to point up-right; returns RGBA with glow, centred on the arrow's middle"""
    pad = 60; Wd = head_w + 2 * pad; Hd = length + 2 * pad
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = Wd / 2; top = pad; bot = pad + length
    pts = [(cx, top), (cx + head_w / 2, top + head_l), (cx + shaft / 2, top + head_l), (cx + shaft / 2, bot),
           (cx - shaft / 2, bot), (cx - shaft / 2, top + head_l), (cx - head_w / 2, top + head_l)]
    d.polygon(pts, fill=GREEN + (255,))
    # inner highlight for depth
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.polygon([(cx, top + 26), (cx + head_w / 2 - 46, top + head_l - 12), (cx, top + head_l - 12)], fill=(255, 255, 255, 60))
    im.alpha_composite(sh)
    d.line(pts + [pts[0]], fill=DARKG + (255,), width=10, joint="curve")
    g, gp = glow(im, GREEN, 30, 1.6)
    g.alpha_composite(im, (gp, gp))
    return g.rotate(ang, resample=Image.BICUBIC, expand=True)

def pct_tag(pct, size=92, ang=7):
    txt = f"+{pct:,}%"; f = font("anton", size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = tmp.textlength(txt, font=f)
    w, h = int(tw + 70), int(size * 1.35)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 10, h + 10), 22, fill=GREEN + (255,), outline=DARKG + (255,), width=6)
    bb = d.textbbox((0, 0), txt, font=f)
    d.text((10 + w / 2 - (bb[0] + bb[2]) / 2, 10 + h / 2 - (bb[1] + bb[3]) / 2), txt, font=f, fill=(6, 30, 22))
    return im.rotate(ang, resample=Image.BICUBIC, expand=True)

def topbg(pid, k=0.5):
    im = card_img(pid, hi=True)
    return dark_bg(im.crop((0, int(im.height * 0.08), im.width, int(im.height * 0.50))).resize((im.width, int(im.height * 0.9))), k)

class Exploded:
    def __init__(s):
        s.hero = card_img(HERO, hi=True)
        s.hbg = hook_bg(s.hero, box=(0.12, 0.16, 0.88, 0.52), focus=(0.5, 0.5), contrast=1.2, color=1.25)
        s.bg = [topbg(c["pid"]) for c in CARDS_]
        s.card = {c["pid"]: cutout(c["pid"], CW).resize((CW, CH), Image.LANCZOS) for c in CARDS_}
        s.hcut = cutout(HERO, 900)
        s.arr = arrow(1350, 320, 700, 450)
        s.harr = arrow(1900, 380, 800, 520)
        s.tags = [pct_tag(c["pct"]) for c in CARDS_]
        s.htag = pct_tag(next(c for c in CARDS_ if c["pid"] == HERO)["pct"], 120)
        s.lock = lockup(60)
        s.endbg = topbg("xy3_113", 0.42)

    # ---------- hook: same motion / layout as the race reel hook, with the arrow behind the card ----------
    def hook(s, t):
        hero = s.hero; u = min(1.0, t / 1.5); bs = 1 + 0.02 * u
        bw, bh = int(W * bs), int(H * bs)
        img = s.hbg.resize((bw, bh), Image.BICUBIC); ox = (bw - W) // 2; oy = int((bh - H) / 2 + 18 * u)
        img = img.crop((ox, oy, ox + W, oy + H))
        ph = 2 * math.pi * t / 2.4
        sc = 1 + 0.04 * (1 - (1 - min(1.0, t / 2.0)) ** 2)
        ang = 1.0 * math.sin(ph); dx = -4.3 * math.sin(ph); dy = -12 * (1 - math.cos(ph))
        cw = int(900 * sc); ch = int(cw * hero.height / hero.width)
        cx = W / 2 + dx; cy = 250 + int(900 * hero.height / hero.width) / 2 + dy
        a = s.harr; ay = cy - 40 - 30 * math.sin(ph)
        img.alpha_composite(a, (int(cx - a.width / 2), int(ay - a.height / 2)))
        card = s.hcut.resize((cw, ch), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
        shadow_paste(img, card, cx - card.width / 2, cy - card.height / 2, blur=26, dy=14, alpha=170)
        tg = s.htag; shadow_paste(img, tg, cx + cw / 2 - tg.width + 40, cy - ch / 2 + 40, blur=14, dy=8, alpha=200)
        img.alpha_composite(bottom_fade())
        ttl = fit_text("POKEMON CARDS", "anton", 1000, 150, WHITE, stroke=2)
        shadow_paste(img, ttl, (W - ttl.width) // 2, 1225, blur=12, dy=6, alpha=230)
        ims = [skew_text(txt, font("anton", 150), col, slant=0.12 if sl else 0, stroke=2) for txt, col, sl in (("THAT", WHITE, False), ("EXPLODED", GREEN, True))]
        tw = sum(i.width for i in ims) + 34; x = (W - tw) / 2; mh = max(i.height for i in ims)
        for im in ims: shadow_paste(img, im, x, 1395 + (mh - im.height) // 2, blur=12, dy=6); x += im.width + 34
        sub = fit_text(f"UP AS MUCH AS {max(c['pct'] for c in CARDS_):,}% IN ONE YEAR", "anton", 980, 50, GREEN, slant=0.15)
        shadow_paste(img, sub, (W - sub.width) // 2, 1560, blur=8, dy=3)
        lk = lockup(34); img.alpha_composite(lk, ((W - lk.width) // 2, 1640))
        return img

    def round_frame(s, ri, t):
        c = CARDS_[ri]; img = s.bg[ri].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        ph = 2 * math.pi * t / 2.4
        dx = -4 * math.sin(ph); dy = -10 * (1 - math.cos(ph))
        cx = W / 2 + dx; cy = CTOP + 20 + CH / 2 + dy
        # arrow shoots up from below, behind the card
        k = eout(t / 0.55)
        a = s.arr; ax = cx - a.width / 2 + (1 - k) * -260; ay = cy - a.height / 2 - 120 + (1 - k) * 420
        ar = a.copy(); ar.putalpha(ar.getchannel("A").point(lambda v: int(v * k)))
        img.alpha_composite(ar, (int(ax), int(ay)))
        enter = eout(t / 0.4)
        im = s.card[c["pid"]].rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        shadow_paste(img, im, cx - im.width / 2, cy - im.height / 2 + (1 - enter) * 80, blur=22, dy=14, alpha=180)
        pill(d, f"#{len(CARDS_) - ri}", 228, 34)
        # % tag pops onto the card's top-right corner
        tk = eout((t - 0.45) / 0.3)
        if tk > 0:
            tg = s.tags[ri]; sc = 0.6 + 0.4 * tk + 0.08 * math.sin(min(1, (t - 0.45) / 0.45) * math.pi)
            tgi = tg.resize((int(tg.width * sc), int(tg.height * sc)), Image.LANCZOS)
            tgi.putalpha(tgi.getchannel("A").point(lambda v: int(v * tk)))
            shadow_paste(img, tgi, cx + CW / 2 - tgi.width * 0.62, cy - CH / 2 - tgi.height * 0.35, blur=12, dy=6, alpha=int(200 * tk))
        # name + set
        ytxt = cy + CH / 2 + 24
        nm = fit_text(c["name"], "anton", 980, 78, WHITE, stroke=2)
        shadow_paste(img, nm, (W - nm.width) / 2, ytxt, blur=8, dy=4)
        ctext(d, c["tag"], font("SemiBold", 32), ytxt + 100, MUTED)
        # then -> now
        y = ytxt + 150
        lab = font("Bold", 26)
        ctext(d, "DEC 2025", lab, y - 4, MUTED, cx=270); ctext(d, "NOW", lab, y - 4, GREEN, cx=810)
        pt = fit_text(money(c["then"]), "anton", 420, 86, (225, 230, 240), stroke=2)
        shadow_paste(img, pt, 270 - pt.width / 2, y + 52, blur=8, dy=4)
        rk = eout((t - 0.35) / 1.0)
        pn = fit_text(money(c["then"] + (c["now"] - c["then"]) * rk), "anton", 440, 96, GREEN, slant=0.1, stroke=2)
        shadow_paste(img, pn, 810 - pn.width / 2, y + 46, blur=10, dy=5)
        ar2 = skew_text("→", font("Bold", 80), GREEN); shadow_paste(img, ar2, W / 2 - ar2.width / 2, y + 60, blur=6, dy=3)
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def end_frame(s, t):
        img = s.endbg.copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 66))
        ttl = fit_text("WHICH ONE DID YOU SLEEP ON?", "anton", 1000, 92, WHITE, stroke=2)
        shadow_paste(img, ttl, (W - ttl.width) // 2, 292, blur=8, dy=4)
        y0 = 404; rh = 148
        for i, c in enumerate(reversed(CARDS_)):
            k = eout((t - 0.08 * i) / 0.4); y = y0 + i * rh + (1 - k) * 40; al = int(255 * k)
            d.rounded_rectangle((50, y, W - 50, y + rh - 16), 22, fill=(20, 25, 36, int(225 * k)), outline=(255, 255, 255, int(26 * k)), width=2)
            th = cutout(c["pid"], 92).resize((92, 128), Image.LANCZOS)
            th.putalpha(th.getchannel("A").point(lambda v: v * al // 255)); img.alpha_composite(th, (74, int(y + 8)))
            d.text((190, y + 18), f"#{i + 1}  {c['name']}", font=font("Bold", 34), fill=WHITE + (al,))
            d.text((190, y + 68), f"{money(c['then'], False)} → {money(c['now'], False)}", font=font("SemiBold", 30), fill=MUTED + (al,))
            f = font("anton", 58); tx = f"+{c['pct']:,}%"
            d.text((W - 80 - d.textlength(tx, font=f), y + 34), tx, font=f, fill=GREEN + (al,))
        if t > 1.0: pill(d, "Which one are you holding? 👇".replace(" 👇", ""), 1590, 34)
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def frames(s):
        total = HOOK + RD * len(CARDS_) + END
        for fi in range(int(total * FPS)):
            t = fi / FPS
            if t < HOOK: im = s.hook(t)
            else:
                u = t - HOOK; ri = min(int(u // RD), len(CARDS_))
                im = s.round_frame(ri, u - ri * RD) if ri < len(CARDS_) else s.end_frame(u - RD * len(CARDS_))
                if u < XF: im = Image.blend(s.hook(t).convert("RGB"), im.convert("RGB"), u / XF)
                elif ri >= 1 and (u - ri * RD) < 0.25:
                    prev = s.round_frame(ri - 1, RD)
                    im = Image.blend(prev.convert("RGB"), im.convert("RGB"), (u - ri * RD) / 0.25)
            yield im

if __name__ == "__main__":
    out = sys.argv[1]; R = Exploded()
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        R.hook(2.5).convert("RGB").save(b + "_hook.jpg", quality=88)
        for ri in (0, 7): R.round_frame(ri, 2.0).convert("RGB").save(b + f"_r{ri}.jpg", quality=88)
        R.round_frame(3, 0.5).convert("RGB").save(b + "_r3mid.jpg", quality=88)
        R.end_frame(3).convert("RGB").save(b + "_end.jpg", quality=88)
    else: encode(R.frames(), out)
