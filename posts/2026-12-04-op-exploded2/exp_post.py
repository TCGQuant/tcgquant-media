"""Dec 4 carousel: One Piece cards that exploded (all female characters; no 'waifu' in the title per Grayson).
Green-arrow version of the Dec 3 crash carousel. TCGplayer market (NM): week of Dec 8 2025 vs live market Dec 4 2026. Booster pulls only."""
import sys, os, json, math
sys.path.insert(0, "/home/claude/newreels")
from common import *   # font, fit_text, skew_text, shadow_paste, rounded, lockup, card_img, hook_bg, dark_bg, glow, money, WHITE, GREEN, MUTED
sys.path.insert(0, "/home/claude/newreels")
from cutout import cutout
import exploded as EX
RED = GREEN
def arrow(length, shaft, head_w, head_l): return EX.arrow(length, shaft, head_w, head_l)
def pct_tag(p, size=92): return EX.pct_tag(round(p), size)

D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); os.makedirs(OUT, exist_ok=True)
SW, SH = 1080, 1350

CARDS = [  # rank #1 = biggest gain. then = TCGplayer market week of Dec 8 2025, now = live TCGplayer market Dec 4 2026
    dict(pid=629175, name="Perona", tag="EB-02 ANIME 25TH · SP · OP06-021", then=198.74, now=1199.99),
    dict(pid=629169, name="Belo Betty", tag="EB-02 ANIME 25TH · SP · OP05-002", then=181.87, now=820.00),
    dict(pid=629177, name="Vinsmoke Reiju", tag="EB-02 ANIME 25TH · SP · OP06-042", then=236.36, now=781.30),
    dict(pid=545841, name="Boa Hancock", tag="OP-07 500 YEARS IN THE FUTURE · MANGA · OP07-051", then=730.48, now=2118.75),
    dict(pid=516555, name="Boa Hancock", tag="OP-04 KINGDOMS OF INTRIGUE · SP · OP01-078", then=517.64, now=1081.62),
    dict(pid=629180, name="Jewelry Bonney", tag="EB-02 ANIME 25TH · SP · OP07-019", then=363.63, now=731.15),
    dict(pid=545927, name="O-Nami", tag="OP-07 500 YEARS IN THE FUTURE · SP · OP06-101", then=230.34, now=453.97),
    dict(pid=587966, name="Nami", tag="PRB-01 PREMIUM BOOSTER · MANGA · OP01-016", then=1029.22, now=1986.01),
    dict(pid=629111, name="Nami", tag="EB-02 ANIME 25TH · ALT ART · EB02-017", then=63.83, now=119.90),
    dict(pid=596999, name="Nico Robin", tag="OP-09 EMPERORS IN THE NEW WORLD · PARALLEL · OP09-062", then=41.83, now=66.46),
]
for c in CARDS: c["pct"] = (c["now"] / c["then"] - 1) * 100
HERO = CARDS[3]   # Boa Hancock manga on the cover
MAXUP = max(c["pct"] for c in CARDS)

def crop_h(im, h=SH, top=None):
    top = (im.height - h) // 2 if top is None else top
    return im.crop((0, top, im.width, top + h))

def topbg(pid):
    im = card_img(pid, hi=True)
    return crop_h(dark_bg(im.crop((0, 0, im.width, int(im.height * 0.36))).resize((im.width, int(im.height * 0.9))), 0.42))

def cover():
    hero = card_img(HERO["pid"], hi=True)
    img = crop_h(hook_bg(hero, box=(0.10, 0.06, 0.90, 0.40), focus=(0.5, 0.5), contrast=1.2, color=1.25), top=250).convert("RGBA")
    cw = 630; ch = round(cw * hero.height / hero.width); cx, cy = SW / 2, 40 + ch / 2
    a = arrow(1750, 300, 640, 420); img.alpha_composite(a, (int(cx - a.width / 2), int(cy - a.height / 2)))
    card = cutout(HERO["pid"], cw); ch = card.height; cy = 40 + ch / 2
    shadow_paste(img, card, cx - cw / 2, cy - ch / 2, blur=24, dy=12, alpha=170)
    tg = pct_tag(HERO["pct"], 110); shadow_paste(img, tg, cx + cw / 2 - tg.width + 70, cy - ch / 2 + 30, blur=14, dy=8, alpha=200)
    fade = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); fd = ImageDraw.Draw(fade)
    for y in range(760, SH): fd.line([(0, y), (SW, y)], fill=(8, 10, 16, int(235 * min(1, (y - 760) / 260))))
    img.alpha_composite(fade)
    t1 = fit_text("ONE PIECE CARDS", "anton", 1000, 138, WHITE, stroke=2); shadow_paste(img, t1, (SW - t1.width) // 2, 930, blur=12, dy=6, alpha=230)
    ims = [skew_text(txt, font("anton", 138), col, slant=0.12 if sl else 0, stroke=2) for txt, col, sl in (("THAT", WHITE, False), ("EXPLODED", GREEN, True))]
    tw = sum(i.width for i in ims) + 30; x = (SW - tw) / 2; mh = max(i.height for i in ims)
    for im in ims: shadow_paste(img, im, x, 1070 + (mh - im.height) // 2, blur=12, dy=6); x += im.width + 30
    sub = fit_text(f"UP AS MUCH AS {MAXUP:,.0f}% THIS YEAR", "anton", 960, 48, RED, slant=0.15)
    shadow_paste(img, sub, (SW - sub.width) // 2, 1222, blur=8, dy=3)
    lk = lockup(34); img.alpha_composite(lk, ((SW - lk.width) // 2, 1292))
    return img.convert("RGB")

def slide(rank, c):
    img = topbg(c["pid"]).convert("RGBA"); d = ImageDraw.Draw(img, "RGBA")
    hero = card_img(c["pid"], hi=True)
    cw = 610; ch = round(cw * hero.height / hero.width); cx, cy = SW / 2, 34 + ch / 2
    a = arrow(1300, 260, 600, 380); img.alpha_composite(a, (int(cx - a.width / 2), int(cy - a.height / 2 + 30)))
    card = cutout(c["pid"], cw); ch = card.height; cy = 34 + ch / 2
    shadow_paste(img, card, cx - cw / 2, cy - ch / 2, blur=22, dy=12, alpha=175)
    tg = pct_tag(c["pct"], 96); shadow_paste(img, tg, cx + cw / 2 - tg.width * 0.6, cy - ch / 2 - tg.height * 0.25, blur=12, dy=6, alpha=200)
    fade = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); fd = ImageDraw.Draw(fade)
    for y in range(760, SH): fd.line([(0, y), (SW, y)], fill=(8, 10, 16, int(225 * min(1, (y - 760) / 200))))
    img.alpha_composite(fade)
    y = 34 + ch + 14
    rk = skew_text(f"#{rank}", font("anton", 76), RED, slant=0.12, stroke=2)
    nm = fit_text(c["name"].upper(), "anton", 980 - rk.width - 24, 76, WHITE, stroke=2)
    tw = rk.width + 24 + nm.width; x = (SW - tw) / 2
    shadow_paste(img, rk, x, y + (nm.height - rk.height) / 2, blur=8, dy=4); shadow_paste(img, nm, x + rk.width + 24, y, blur=8, dy=4)
    sb = fit_text(c["tag"], "anton", 940, 34, MUTED, slant=0.12); shadow_paste(img, sb, (SW - sb.width) / 2, y + 96, blur=6, dy=3)
    pt = fit_text(money(c["then"]), "anton", 420, 92, (225, 230, 240), stroke=2)
    pn = fit_text(money(c["now"]), "anton", 440, 100, RED, slant=0.1, stroke=2)
    ar2 = skew_text("→", font("Bold", 80), RED)
    tw = pt.width + ar2.width + pn.width + 60; x = (SW - tw) / 2; yy = y + 150
    shadow_paste(img, pt, x, yy + 6, blur=6, dy=3); x += pt.width + 30
    shadow_paste(img, ar2, x, yy + 8, blur=6, dy=3); x += ar2.width + 30
    shadow_paste(img, pn, x, yy, blur=8, dy=4)
    lb = fit_text("DEC 2025 → NOW · TCGPLAYER MARKET", "anton", 900, 30, MUTED, slant=0.12); shadow_paste(img, lb, (SW - lb.width) / 2, yy + 122, blur=6, dy=3)
    lk = lockup(32); img.alpha_composite(lk, ((SW - lk.width) // 2, SH - 62))
    return img.convert("RGB")

if __name__ == "__main__":
    slides = [cover()] + [slide(r, CARDS[r - 1]) for r in range(len(CARDS), 0, -1)]
    slides.append(Image.open("/home/claude/tcgquant-media/posts/2026-11-23-drops/06-data.jpg").convert("RGB"))
    names = [f"{i:02d}.jpg" for i in range(len(slides) - 1)] + [f"{len(slides) - 1:02d}-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    bgs = [HERO["pid"]] + [CARDS[r - 1]["pid"] for r in range(len(CARDS), 0, -1)] + [HERO["pid"]]
    for i, (s, pid) in enumerate(zip(slides, bgs)):
        im = card_img(pid, hi=True); art = im.crop((int(im.width * 0.1), int(im.height * 0.06), int(im.width * 0.9), int(im.height * 0.40)))
        sc = max(SW / art.width, 1920 / art.height); art = art.resize((int(art.width * sc) + 2, int(art.height * sc) + 2), Image.LANCZOS)
        art = art.crop(((art.width - SW) // 2, (art.height - 1920) // 2, (art.width - SW) // 2 + SW, (art.height - 1920) // 2 + 1920)).filter(ImageFilter.GaussianBlur(14))
        art = ImageEnhance.Brightness(art).enhance(0.6)
        m = Image.new("L", (SW, SH), 255); md = ImageDraw.Draw(m)
        for k in range(70): md.line([(0, k), (SW, k)], fill=int(255 * k / 70)); md.line([(0, SH - 1 - k), (SW, SH - 1 - k)], fill=int(255 * k / 70))
        art.paste(s, (0, (1920 - SH) // 2), m); art.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (6 * 360 + 50, 2 * 450 + 10), (24, 24, 24))
    for i, s in enumerate(slides): sh.paste(s.resize((360, 450)), ((i % 6) * 370, (i // 6) * 460))
    sh.save(os.path.join(D, "overview.jpg"), quality=88)
    json.dump(CARDS, open(os.path.join(D, "data.json"), "w"), indent=1)
