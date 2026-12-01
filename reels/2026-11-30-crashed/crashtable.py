"""'Cards that crashed' reel, incomplete-table version (Nov 30 test of the 'incomplete list' principle):
the full ranked table is on screen from the start with the CHANGE column blank; each round fills one row (#8 -> #1).
python3 crashtable.py out.mp4 [--preview]
One Piece, TCGplayer market price, first week of data in Dec 2025 vs Nov 30 2026."""
import sys, math
from common import *

CARDS_ = [  # rank order #1..#8 (biggest drop first). then = first Dec 2025 weekly market price, now = Nov 30 2026
    dict(pid=668335, name="Boa Hancock", tag="OP-14 · Alt Art", then=224.99, now=62.19),
    dict(pid=666519, name="Trafalgar Law", tag="OP-14 · Alt Art", then=146.66, now=44.08),
    dict(pid=654142, name="Charlotte Pudding", tag="PRB-02 · SP", then=246.37, now=81.58),
    dict(pid=586197, name="Gum-Gum Red Roc", tag="PRB-01 · Alt Art", then=92.70, now=31.26),
    dict(pid=670254, name="Nami", tag="OP-14 · Alt Art", then=129.99, now=45.84),
    dict(pid=653586, name="Marco", tag="PRB-02 · Alt Art", then=128.15, now=51.19),
    dict(pid=657409, name="Portgas.D.Ace", tag="OP-13 · Wanted Poster", then=663.42, now=270.23),
    dict(pid=654923, name="Portgas.D.Ace", tag="OP-13 · SP", then=165.32, now=77.85),
]
for c in CARDS_: c["pct"] = (c["now"] / c["then"] - 1) * 100
REVEAL = list(range(len(CARDS_) - 1, -1, -1))   # #8 first, #1 last
HERO = 668335   # waifu cover (Grayson, Nov 28)
HOOK, XF, RD, END = 2.4, 0.3, 3.0, 3.4
RED = (255, 84, 84); DARKR = (90, 10, 14); ROW = (18, 22, 32)
TY, RH = 232, 76            # table top, row height
CW = 480; CH = int(CW * 1.395); CTOP = 890

def arrow(length, shaft, head_w, head_l, ang=-145, col=RED, dark=DARKR):
    """red arrow rotated to point down-right (Skypiea style); drawn behind the card"""
    pad = 60; Wd = head_w + 2 * pad; Hd = length + 2 * pad
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = Wd / 2; top = pad; bot = pad + length
    pts = [(cx, top), (cx + head_w / 2, top + head_l), (cx + shaft / 2, top + head_l), (cx + shaft / 2, bot),
           (cx - shaft / 2, bot), (cx - shaft / 2, top + head_l), (cx - head_w / 2, top + head_l)]
    d.polygon(pts, fill=col + (255,))
    d.line(pts + [pts[0]], fill=dark + (255,), width=10, joint="curve")
    g, gp = glow(im, col, 30, 1.5); g.alpha_composite(im, (gp, gp))
    return g.rotate(ang, resample=Image.BICUBIC, expand=True)

def pct_tag(pct, size=92, ang=-7):
    txt = f"{pct:.0f}%"; f = font("anton", size)
    tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=f)
    w, h = int(tw + 70), int(size * 1.35)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 10, h + 10), 22, fill=RED + (255,), outline=DARKR + (255,), width=6)
    bb = d.textbbox((0, 0), txt, font=f)
    d.text((10 + w / 2 - (bb[0] + bb[2]) / 2, 10 + h / 2 - (bb[1] + bb[3]) / 2), txt, font=f, fill=WHITE)
    return im.rotate(ang, resample=Image.BICUBIC, expand=True)

def topbg(pid, k=0.42):
    im = card_img(pid, hi=True)   # SAMPLE watermark sits mid-card: blur the top of the art only
    return dark_bg(im.crop((0, 0, im.width, int(im.height * 0.36))).resize((im.width, int(im.height * 0.9))), k)

class Crash:
    def __init__(s):
        s.hero = card_img(HERO, hi=True)
        s.hbg = hook_bg(s.hero, box=(0.10, 0.06, 0.90, 0.42), focus=(0.5, 0.5), contrast=1.2, color=1.25)
        s.bg = {c["pid"]: topbg(c["pid"]) for c in CARDS_}
        s.card = {c["pid"]: rounded(card_img(c["pid"], hi=True).resize((CW, CH), Image.LANCZOS), 22) for c in CARDS_}
        s.thumb = {c["pid"]: rounded(card_img(c["pid"]).resize((46, 64), Image.LANCZOS), 5) for c in CARDS_}
        s.arr = arrow(820, 240, 560, 340)
        s.harr = arrow(1900, 380, 800, 520)
        s.tags = {c["pid"]: pct_tag(c["pct"]) for c in CARDS_}
        s.htag = pct_tag(CARDS_[0]["pct"], 120)
        s.lock = lockup(50)

    # ---------- table: always on screen after the hook, CHANGE column blank until its round ----------
    def table(s, img, filled, active=None, k_active=1.0):
        d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 44))
        ttl = fit_text("ONE PIECE CARDS THAT CRASHED", "anton", 990, 74, WHITE, stroke=2)
        shadow_paste(img, ttl, (W - ttl.width) // 2, 104, blur=8, dy=4)
        hf = font("Bold", 22)
        d.text((640, TY - 30), "DEC 2025", font=hf, fill=MUTED); d.text((W - 172, TY - 30), "CHANGE", font=hf, fill=MUTED)
        for i, c in enumerate(CARDS_):
            y = TY + i * RH; on = i == active
            d.rounded_rectangle((50, y, W - 50, y + RH - 8), 16, fill=ROW + (235,),
                                outline=(RED + (255,)) if on else (255, 255, 255, 30), width=4 if on else 2)
            d.text((70, y + 18), f"#{i + 1}", font=font("anton", 34), fill=WHITE)
            img.alpha_composite(s.thumb[c["pid"]], (138, int(y + 2)))
            d.text((200, y + 8), c["name"], font=font("Bold", 30), fill=WHITE)
            d.text((200, y + 42), c["tag"], font=font("SemiBold", 20), fill=MUTED)
            d.text((640, y + 18), money(c["then"], False), font=font("anton", 34), fill=(220, 226, 236))
            bx = (W - 210, y + 10, W - 66, y + RH - 18)
            if i in filled or on:
                k = k_active if on else 1.0
                d.rounded_rectangle(bx, 12, fill=RED + (int(255 * min(1, k * 2)),))
                tx = f"{c['pct'] * k:.1f}%"; f = font("anton", 34)
                d.text(((bx[0] + bx[2]) / 2 - d.textlength(tx, font=f) / 2, y + 16), tx, font=f, fill=WHITE)
            else:
                d.rounded_rectangle(bx, 12, fill=(255, 255, 255, 22), outline=(255, 255, 255, 60), width=2)
                f = font("anton", 34); d.text(((bx[0] + bx[2]) / 2 - d.textlength("?", font=f) / 2, y + 16), "?", font=f, fill=MUTED)
        return d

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
        a = s.harr; img.alpha_composite(a, (int(cx - a.width / 2), int(cy + 40 - a.height / 2)))
        card = rounded(hero.resize((cw, ch), Image.LANCZOS), int(40 * sc)).rotate(ang, resample=Image.BICUBIC, expand=True)
        shadow_paste(img, card, cx - card.width / 2, cy - card.height / 2, blur=26, dy=14, alpha=170)
        tg = s.htag; shadow_paste(img, tg, cx + cw / 2 - tg.width + 40, cy - ch / 2 + 40, blur=14, dy=8, alpha=200)
        img.alpha_composite(bottom_fade())
        ttl = fit_text("ONE PIECE CARDS", "anton", 1000, 150, WHITE, stroke=2)
        shadow_paste(img, ttl, (W - ttl.width) // 2, 1225, blur=12, dy=6, alpha=230)
        ims = [skew_text(txt, font("anton", 150), col, slant=0.12 if sl else 0, stroke=2) for txt, col, sl in (("THAT", WHITE, False), ("CRASHED", RED, True))]
        tw = sum(i.width for i in ims) + 34; x = (W - tw) / 2; mh = max(i.height for i in ims)
        for im in ims: shadow_paste(img, im, x, 1395 + (mh - im.height) // 2, blur=12, dy=6); x += im.width + 34
        sub = fit_text(f"DOWN AS MUCH AS {abs(CARDS_[0]['pct']):.0f}% THIS YEAR", "anton", 980, 50, RED, slant=0.15)
        shadow_paste(img, sub, (W - sub.width) // 2, 1560, blur=8, dy=3)
        lk = lockup(34); img.alpha_composite(lk, ((W - lk.width) // 2, 1640))
        return img

    def round_frame(s, ri, t):
        i = REVEAL[ri]; c = CARDS_[i]; img = s.bg[c["pid"]].copy()
        kfill = eout((t - 0.6) / 0.9)
        d = s.table(img, set(REVEAL[:ri]), active=i, k_active=kfill)
        ph = 2 * math.pi * t / 2.4
        cx = W / 2 - 4 * math.sin(ph); cy = CTOP + CH / 2 - 8 * (1 - math.cos(ph))
        k = eout(t / 0.5)
        a = s.arr; ar = a.copy(); ar.putalpha(ar.getchannel("A").point(lambda v: int(v * k)))
        img.alpha_composite(ar, (int(cx - a.width / 2 + 40 + (1 - k) * -200), int(cy - a.height / 2 + 170 + (1 - k) * -300)))
        enter = eout(t / 0.35)
        im = s.card[c["pid"]].rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        shadow_paste(img, im, cx - im.width / 2, cy - im.height / 2 + (1 - enter) * 70, blur=20, dy=12, alpha=180)
        tk = eout((t - 0.5) / 0.3)
        if tk > 0:
            tg = s.tags[c["pid"]]; sc = 0.6 + 0.4 * tk
            tgi = tg.resize((int(tg.width * sc), int(tg.height * sc)), Image.LANCZOS)
            tgi.putalpha(tgi.getchannel("A").point(lambda v: int(v * tk)))
            shadow_paste(img, tgi, cx + CW / 2 - tgi.width * 0.6, cy - CH / 2 - tgi.height * 0.3, blur=12, dy=6, alpha=int(200 * tk))
        y = CTOP + CH + 14
        nm = fit_text(f"#{i + 1}  {c['name']}", "anton", 980, 66, WHITE, stroke=2)
        shadow_paste(img, nm, (W - nm.width) / 2, y, blur=8, dy=4)
        pt = fit_text(money(c["then"]), "anton", 400, 70, (225, 230, 240), stroke=2)
        pn = fit_text(money(c["then"] + (c["now"] - c["then"]) * kfill), "anton", 420, 78, RED, slant=0.1, stroke=2)
        ar2 = skew_text("→", font("Bold", 64), RED)
        tw = pt.width + ar2.width + pn.width + 60; x = (W - tw) / 2; yy = y + 84
        shadow_paste(img, pt, x, yy + 4, blur=6, dy=3); x += pt.width + 30
        shadow_paste(img, ar2, x, yy + 6, blur=6, dy=3); x += ar2.width + 30
        shadow_paste(img, pn, x, yy, blur=8, dy=4)
        ctext(d, "TCGQuant.com", font("Bold", 34), 1800, RED)
        return img

    def end_frame(s, t):
        c = CARDS_[0]; img = s.bg[c["pid"]].copy()
        d = s.table(img, set(range(len(CARDS_))))
        q = fit_text("WHICH ONE HURT THE MOST?", "anton", 960, 96, WHITE, stroke=2)
        k = eout(t / 0.4); shadow_paste(img, q, (W - q.width) / 2, 960 + (1 - k) * 40, blur=10, dy=5)
        sub = fit_text("TCGPLAYER MARKET PRICE · DEC 2025 VS TODAY", "anton", 900, 44, MUTED, slant=0.12)
        shadow_paste(img, sub, (W - sub.width) / 2, 1090, blur=6, dy=3)
        if t > 0.8: pill(d, "Comment the one you're holding", 1200, 34)
        ctext(d, "TCGQuant.com", font("Bold", 34), 1800, RED)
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
                elif 1 <= ri and (u - ri * RD) < 0.2:
                    prev = s.round_frame(ri - 1, RD)
                    im = Image.blend(prev.convert("RGB"), im.convert("RGB"), (u - ri * RD) / 0.2)
            yield im

if __name__ == "__main__":
    out = sys.argv[1]; R = Crash()
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        R.hook(2.3).convert("RGB").save(b + "_hook.jpg", quality=88)
        R.round_frame(0, 0.3).convert("RGB").save(b + "_r0a.jpg", quality=88)
        R.round_frame(3, 2.2).convert("RGB").save(b + "_r3.jpg", quality=88)
        R.round_frame(7, 2.2).convert("RGB").save(b + "_r7.jpg", quality=88)
        R.end_frame(2).convert("RGB").save(b + "_end.jpg", quality=88)
    else: encode(R.frames(), out)
