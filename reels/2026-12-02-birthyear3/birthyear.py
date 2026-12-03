"""Birth-year reel: the most valuable card released each year 1999-2012. python3 birthyear.py out.mp4 [--preview]
Values = ungraded (raw) price, PriceCharting, checked Dec 2 2026. Main English expansion sets only
(no promos, prerelease, championship, test prints or sealed); any printing (1st Edition counts)."""
import sys, math
from common import *

YEARS = [  # year, pid (TCGplayer image), name, set line, ungraded value
    (1999, 106999, "Charizard (1st Edition)", "Base Set · #4", 7000.00),
    (2000, 86903, "Lugia (1st Edition)", "Neo Genesis · #9", 1363.44),
    (2001, 89164, "Shining Gyarados (1st Edition)", "Neo Revelation · #65", 1639.51),
    (2002, 89171, "Shining Tyranitar (1st Edition)", "Neo Destiny · #113", 2233.63),
    (2003, 84186, "Charizard (Secret Rare)", "Skyridge · #146", 4973.44),
    (2004, 89965, "Torchic Gold Star", "EX Team Rocket Returns · #108", 5550.00),
    (2005, 88636, "Rayquaza Gold Star", "EX Deoxys · #107", 13305.88),
    (2006, 84198, "Charizard Gold Star", "EX Dragon Frontiers · #100", 4700.00),
    (2007, 86351, "Jolteon Gold Star", "EX Power Keepers · #101", 1396.25),
    (2008, 86684, "Leafeon LV.X", "Majestic Dawn · #99", 767.50),
    (2009, 89397, "Snorlax LV.X", "Rising Rivals · #111", 505.82),
    (2010, 85679, "Gengar Prime", "Triumphant · #94", 455.40),
    (2011, 86911, "Lugia (Shiny)", "Call of Legends · SL7", 946.35),
    (2012, 88630, "Rayquaza (Secret Rare)", "Dragons Exalted · #128", 787.50),
]
HERO = 84186   # Skyridge Charizard cover (Grayson, Dec 2)
HOOK_TXT = ("YOUR BIRTH YEAR CARD", [("IS WORTH", WHITE, False), ("$???", GREEN, True)])   # cover B (Grayson, Dec 2)
HOOK, SEG, END, XF = 2.6, 2.1, 3.6, 0.22
CW = 560; CH = round(CW * 1000 / 727); CTOP = 545

def usd(v): return f"${v:,.2f}"

class BY:
    def __init__(s):
        s.hero = Image.open(f"/home/claude/newreels/cards/{HERO}_sr.png").convert("RGB").filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        s.hbg = hook_bg(s.hero, box=(0.16, 0.16, 0.84, 0.44), focus=(0.5, 0.5))
        s.card = {p: rounded(card_img(p, hi=True).resize((CW, round(CW * card_img(p, hi=True).height / card_img(p, hi=True).width)), Image.LANCZOS), 24) for _, p, *_ in YEARS}
        s.bg = {p: dark_bg(card_img(p, hi=True), 0.42) for _, p, *_ in YEARS}
        s.lock = lockup(56)
        s.thumb = {p: rounded(card_img(p).resize((124, 172), Image.LANCZOS), 9) for _, p, *_ in YEARS}

    def timeline(s, img, d, i):
        f = font("Bold", 25); n = len(YEARS); x0, x1 = 54, W - 54; step = (x1 - x0) / (n - 1)
        for k, (y, *_r) in enumerate(YEARS):
            cx = x0 + k * step; txt = f"'{str(y)[2:]}"; tw = d.textlength(txt, font=f)
            if k == i:
                d.rounded_rectangle((cx - tw / 2 - 12, 150, cx + tw / 2 + 12, 190), 20, fill=GREEN + (255,))
                d.text((cx - tw / 2, 155), txt, font=f, fill=(6, 20, 14))
            else:
                d.text((cx - tw / 2, 155), txt, font=f, fill=(255, 255, 255, 235 if k < i else 120))

    def seg_frame(s, i, t):
        year, p, name, setl, val = YEARS[i]
        img = s.bg[p].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 58))
        s.timeline(img, d, i)
        ctext(d, "IF YOU WERE BORN IN", font("Bold", 38), 222, (226, 232, 242))
        k = eout(t / 0.28); sc = 1.35 - 0.35 * k
        yr = skew_text(str(year), font("anton", 200), WHITE, stroke=3)
        yr = yr.resize((int(yr.width * sc), int(yr.height * sc)), Image.LANCZOS)
        yr.putalpha(yr.getchannel("A").point(lambda v: int(v * k)))
        shadow_paste(img, yr, (W - yr.width) / 2, 268 - (yr.height - yr.height / sc) / 2, blur=12, dy=6, alpha=int(220 * k))
        # card: rises in, then floats
        e = eout((t - 0.05) / 0.35); ph = 2 * math.pi * t / 2.4
        c = s.card[p].rotate(0.9 * math.sin(ph), resample=Image.BICUBIC, expand=True)
        cy = CTOP + s.card[p].height / 2 + (1 - e) * 500 - 8 * (1 - math.cos(ph))
        if e > 0: shadow_paste(img, c, W / 2 - c.width / 2 - 3 * math.sin(ph), cy - c.height / 2, blur=24, dy=14, alpha=int(175 * e))
        img.alpha_composite(bottom_fade())
        nm = fit_text(name, "Bold", 980, 50, WHITE); shadow_paste(img, nm, (W - nm.width) // 2, 1335, blur=6, dy=3)
        ctext(d, setl, font("Medium", 31), 1400, (200, 208, 222))
        kk = clamp01((t - 0.35) / 0.6); kk = 1 - (1 - kk) ** 3
        pr = fit_text(usd(val * kk), "anton", 900, 140, GREEN, slant=0.12, stroke=2)
        shadow_paste(img, pr, (W - pr.width) // 2, 1452, blur=12, dy=6)
        ctext(d, "UNGRADED VALUE", font("Bold", 28), 1640, (226, 232, 242, int(255 * clamp01((t - 0.9) / 0.3))))
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def end_frame(s, t):
        img = s.bg[HERO].copy(); d = ImageDraw.Draw(img, "RGBA")
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 58))
        t1 = fit_text("WHAT YEAR WERE", "anton", 1000, 120, WHITE, stroke=2); shadow_paste(img, t1, (W - t1.width) // 2, 170, blur=8, dy=4)
        t2 = skew_text("YOU BORN?", font("anton", 120), GREEN, slant=0.12, stroke=2); shadow_paste(img, t2, (W - t2.width) // 2, 310, blur=8, dy=4)
        gx = 124 + 14; x0 = (W - (7 * 124 + 6 * 14)) // 2
        for k, (y, p, name, setl, val) in enumerate(YEARS):
            a = eout((t - 0.06 * k) / 0.35); al = int(255 * a)
            col, row = k % 7, k // 7; x = x0 + col * gx; yy = 520 + row * 330 + (1 - a) * 30
            th = s.thumb[p].copy(); th.putalpha(th.getchannel("A").point(lambda v: v * al // 255))
            shadow_paste(img, th, x, yy, blur=10, dy=6, alpha=int(150 * a))
            f1 = font("anton", 38); tw = d.textlength(str(y), font=f1); d.text((x + 62 - tw / 2, yy + 182), str(y), font=f1, fill=WHITE + (al,))
            vt = f"${val / 1000:.1f}K" if val >= 1000 else f"${val:,.0f}"; f2 = font("Bold", 24); tw = d.textlength(vt, font=f2)
            d.text((x + 62 - tw / 2, yy + 232), vt, font=f2, fill=GREEN + (al,))
        if t > 0.9: pill(d, "Comment your year below", 1250, 40)
        ctext(d, "Ungraded value, main English sets", font("Medium", 28), 1330, (200, 208, 222))
        ctext(d, "TCGQuant.com", font("Bold", 38), 1760, GREEN)
        return img

    def hook(s, t):
        return hook_frame(s.hero, s.hbg, t, HOOK_TXT[0], HOOK_TXT[1], "")

    def frames(s):
        n = len(YEARS); segend = n * SEG; total = HOOK + segend + END
        def at(u):
            if u >= segend: return s.end_frame(u - segend)
            i = int(u // SEG); return s.seg_frame(i, u - i * SEG)
        for fi in range(int(total * FPS)):
            t = fi / FPS
            if t < HOOK: im = s.hook(t)
            else:
                u = t - HOOK; im = at(u)
                if u < XF: im = Image.blend(s.hook(t).convert("RGB"), im.convert("RGB"), u / XF)
                else:
                    b = round(u / SEG) * SEG
                    if 0 < b <= segend and b <= u < b + XF:
                        im = Image.blend(at(b - 1e-3).convert("RGB"), im.convert("RGB"), (u - b) / XF)
            yield im

if __name__ == "__main__":
    out = sys.argv[1]; R = BY()
    if "--preview" in sys.argv:
        b = out.rsplit(".", 1)[0]
        R.hook(2.5).convert("RGB").save(b + "_hook.jpg", quality=88)
        for i in (0, 1, 2, 3): R.seg_frame(i, 1.6).convert("RGB").save(b + f"_{YEARS[i][0]}.jpg", quality=88)
        R.end_frame(3).convert("RGB").save(b + "_end.jpg", quality=88)
    else: encode(R.frames(), out)
