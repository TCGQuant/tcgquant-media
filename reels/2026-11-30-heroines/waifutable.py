"""Top 10 waifu cards reel, incomplete-table version (built from crashtable.py). Price column blank until each round fills it (#10 -> #1).
Earlier header kept for reference: 'Cards that crashed' reel, incomplete-table version (Nov 30 test of the 'incomplete list' principle):
the full ranked table is on screen from the start with the CHANGE column blank; each round fills one row (#8 -> #1).
python3 crashtable.py out.mp4 [--preview]
One Piece, TCGplayer market price, first week of data in Dec 2025 vs Nov 30 2026."""
import sys, math
from common import *

CARDS_ = [  # #1..#10, most valuable female-character One Piece cards you can pull from a booster pack. TCG Quant market, Nov 30 2026
    # (EB-02 Boa Hancock SP and Charlotte Pudding SP: latest TCGplayer weekly market price, TCG Quant has no current price)
    dict(pid=629181, name="Boa Hancock", tag="EB-02 · SP", now=4999.00),
    dict(pid=545841, name="Boa Hancock", tag="OP-07 · Manga", now=2118.75),
    dict(pid=587966, name="Nami", tag="PRB-01 · Manga", now=2043.68),
    dict(pid=722645, name="Nami", tag="EB-05 · Gold Stamped", now=1497.34),
    dict(pid=672823, name="Boa Hancock", tag="EB-03 · SP", now=1452.80),
    dict(pid=672828, name="Nico Robin", tag="EB-03 · SP", now=1364.83),
    dict(pid=726218, name="Nico Robin", tag="EB-05 · Super Leader AA", now=1292.71),
    dict(pid=672827, name="Nami", tag="EB-03 · SP", now=1212.03),
    dict(pid=629175, name="Perona", tag="EB-02 · SP", now=1199.99),
    dict(pid=629189, name="Charlotte Pudding", tag="EB-02 · SP", now=1199.01),
]
REVEAL = list(range(len(CARDS_) - 1, -1, -1))   # #8 first, #1 last
HERO = 587966   # cover: Nami manga (Grayson asked for a different cover than the #1 Boa, Nov 30)
HOOK, XF, RD, END = 2.4, 0.3, 2.6, 3.4
RED = (255, 84, 84); DARKR = (90, 10, 14); ROW = (18, 22, 32)
TY, RH = 226, 64            # table top, row height
CW = 460; CH = int(CW * 1.395); CTOP = 900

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
        s.thumb = {c["pid"]: rounded(card_img(c["pid"]).resize((43, 60), Image.LANCZOS), 5) for c in CARDS_}
        s.lock = lockup(50)

    # ---------- table: always on screen after the hook, CHANGE column blank until its round ----------
    def table(s, img, filled, active=None, k_active=1.0):
        d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 44))
        ttl = fit_text("ONE PIECE'S MOST VALUABLE HEROINES", "anton", 990, 72, WHITE, stroke=2)
        shadow_paste(img, ttl, (W - ttl.width) // 2, 104, blur=8, dy=4)
        hf = font("Bold", 22)
        d.text((W - 200, TY - 30), "PRICE", font=hf, fill=MUTED)
        for i, c in enumerate(CARDS_):
            y = TY + i * RH; on = i == active
            d.rounded_rectangle((50, y, W - 50, y + RH - 8), 16, fill=ROW + (235,),
                                outline=(GREEN + (255,)) if on else (255, 255, 255, 30), width=4 if on else 2)
            d.text((70, y + 12), f"#{i + 1}", font=font("anton", 32), fill=WHITE)
            img.alpha_composite(s.thumb[c["pid"]], (140, int(y + 2)))
            d.text((196, y + 6), c["name"], font=font("Bold", 27), fill=WHITE)
            d.text((196, y + 34), c["tag"], font=font("SemiBold", 18), fill=MUTED)
            bx = (W - 270, y + 8, W - 66, y + RH - 16)
            if i in filled or on:
                k = k_active if on else 1.0
                d.rounded_rectangle(bx, 12, fill=GREEN + (int(255 * min(1, k * 2)),))
                tx = money(c["now"] * (0.6 + 0.4 * k), False) if k > 0 else "$???"; f = font("anton", 32)
                d.text(((bx[0] + bx[2]) / 2 - d.textlength(tx, font=f) / 2, y + 10), tx, font=f, fill=(4, 30, 22))
            else:
                d.rounded_rectangle(bx, 12, fill=(255, 255, 255, 22), outline=(255, 255, 255, 60), width=2)
                f = font("anton", 32); d.text(((bx[0] + bx[2]) / 2 - d.textlength("$???", font=f) / 2, y + 10), "$???", font=f, fill=MUTED)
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
        card = rounded(hero.resize((cw, ch), Image.LANCZOS), int(40 * sc)).rotate(ang, resample=Image.BICUBIC, expand=True)
        shadow_paste(img, card, cx - card.width / 2, cy - card.height / 2, blur=26, dy=14, alpha=170)
        img.alpha_composite(bottom_fade())
        ttl = fit_text("THE 10 MOST VALUABLE", "anton", 1000, 150, WHITE, stroke=2)
        shadow_paste(img, ttl, (W - ttl.width) // 2, 1225, blur=12, dy=6, alpha=230)
        t2 = skew_text("HEROINES", font("anton", 150), GREEN, slant=0.12, stroke=2)
        shadow_paste(img, t2, (W - t2.width) // 2, 1395, blur=12, dy=6)
        sub = fit_text("ONE PIECE · CAN YOU GUESS #1?", "anton", 980, 50, GREEN, slant=0.15)
        shadow_paste(img, sub, (W - sub.width) // 2, 1560, blur=8, dy=3)
        lk = lockup(34); img.alpha_composite(lk, ((W - lk.width) // 2, 1640))
        return img

    def round_frame(s, ri, t):
        i = REVEAL[ri]; c = CARDS_[i]; img = s.bg[c["pid"]].copy()
        kfill = eout((t - 0.5) / 0.9)
        d = s.table(img, set(REVEAL[:ri]), active=i, k_active=kfill)
        ph = 2 * math.pi * t / 2.4
        cx = W / 2 - 4 * math.sin(ph); cy = CTOP + CH / 2 - 8 * (1 - math.cos(ph))
        g, gp = glow(Image.new("RGBA", (CW, CH), GREEN + (255,)), GREEN, 40, 1.0)
        gk = eout(t / 0.5); gg = g.copy(); gg.putalpha(gg.getchannel("A").point(lambda v: int(v * 0.55 * gk)))
        img.alpha_composite(gg, (int(cx - g.width / 2), int(cy - g.height / 2)))
        enter = eout(t / 0.35)
        im = s.card[c["pid"]].rotate(0.8 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        shadow_paste(img, im, cx - im.width / 2, cy - im.height / 2 + (1 - enter) * 70, blur=20, dy=12, alpha=180)
        y = CTOP + CH + 14
        nm = fit_text(f"#{i + 1}  {c['name']}", "anton", 980, 66, WHITE, stroke=2)
        shadow_paste(img, nm, (W - nm.width) / 2, y, blur=8, dy=4)
        pn = fit_text(money(c["now"] * (0.6 + 0.4 * kfill)) if kfill > 0 else "$???", "anton", 700, 96, GREEN, slant=0.1, stroke=2)
        shadow_paste(img, pn, (W - pn.width) / 2, y + 78, blur=8, dy=4)
        ctext(d, "TCGQuant.com", font("Bold", 34), 1800, GREEN)
        return img

    def end_frame(s, t):
        c = CARDS_[0]; img = s.bg[c["pid"]].copy()
        d = s.table(img, set(range(len(CARDS_))))
        q = fit_text("WHO'S YOUR FAVOURITE?", "anton", 960, 104, WHITE, stroke=2)
        k = eout(t / 0.4); shadow_paste(img, q, (W - q.width) / 2, 990 + (1 - k) * 40, blur=10, dy=5)
        sub = fit_text("TCG QUANT MARKET PRICE · BOOSTER PULLS ONLY", "anton", 900, 44, MUTED, slant=0.12)
        shadow_paste(img, sub, (W - sub.width) / 2, 1130, blur=6, dy=3)
        if t > 0.8: pill(d, "Comment the one you'd pull 👇".replace(" 👇", ""), 1240, 34)
        ctext(d, "TCGQuant.com", font("Bold", 34), 1800, GREEN)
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
        R.round_frame(4, 2.0).convert("RGB").save(b + "_r3.jpg", quality=88)
        R.round_frame(9, 2.0).convert("RGB").save(b + "_r7.jpg", quality=88)
        R.end_frame(2).convert("RGB").save(b + "_end.jpg", quality=88)
    else: encode(R.frames(), out)
