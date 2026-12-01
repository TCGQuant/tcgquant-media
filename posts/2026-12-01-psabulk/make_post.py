"""Dec 1 extra: PSA Bulk is back at $31.99/card (psacard.com, Dec 1 2026) + the 10 best grading plays at that fee.
Expected profit per card = gem rate x PSA 10 + (1 - gem rate) x PSA 9 - raw - $31.99  (same formula as TCG Quant's 'Grade it?' panel).
Filters: English Pokemon/One Piece booster cards, raw > $10, PSA 10 <= $500 (Bulk max insured value), 50+ PSA 10 sales,
100+ PSA graded, PSA 9 below 70% of PSA 10. Prices/pops: TCG Quant data (build Nov 27 2026).
Locked card carousel layout (Nov 22 / Gengar)."""
import os, json
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import importlib.util as _u
_sp = _u.spec_from_file_location("tpl", "/home/claude/daily/2026-11-29/carousel/make_post.py"); T = _u.module_from_spec(_sp); _sp.loader.exec_module(T)
P = T.P
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); os.makedirs(OUT, exist_ok=True)
T.D = D
W, H = T.W, T.H; GREEN, WHITE, REDC, GOLD = T.GREEN, T.WHITE, T.REDC, T.GOLD
MUTED = (175, 186, 205); PSARED = (206, 17, 38); FEE = 31.99

CARDS = [  # rank #1..#10: short name, pid, set code, raw, psa10, psa9, gem rate %, psa10 sales
    ("RESHIRAM GX FULL ART", 175495, "DRAGON MAJESTY", 35.14, 430.00, 86.10, 60.8, 113),
    ("DRAGONITE GX FULL ART", 175497, "DRAGON MAJESTY", 78.05, 435.50, 80.50, 59.4, 101),
    ("CHARIZARD", 250320, "CELEBRATIONS CLASSIC", 108.98, 435.16, 152.75, 58.7, 1975),
    ("DRAGONITE GX", 175450, "DRAGON MAJESTY", 26.52, 394.50, 66.95, 50.7, 54),
    ("MIMIKYU V FULL ART", 234045, "BATTLE STYLES", 51.36, 379.84, 55.66, 59.1, 104),
    ("M STEELIX EX FULL ART", 121233, "STEAM SIEGE", 29.04, 491.33, 82.50, 30.3, 137),
    ("MIMIKYU V TRAINER GALLERY", 264221, "BRILLIANT STARS", 83.42, 371.50, 112.50, 54.5, 469),
    ("GARDEVOIR & SYLVEON GX", 189315, "UNBROKEN BONDS", 129.94, 460.00, 122.18, 52.1, 64),
    ("PIKACHU EX", 676089, "ASCENDED HEROES", 186.75, 475.00, 194.99, 55.8, 546),
    ("M GARDEVOIR EX FULL ART", 121236, "STEAM SIEGE", 55.70, 493.00, 84.88, 32.7, 194),
]
ev = lambda c: c[6] / 100 * c[4] + (1 - c[6] / 100) * c[5] - c[3] - FEE
logo_png = Image.open(os.path.join(D, "psa_logo.png")).convert("RGBA")

def psa_badge(h):
    """white PSA wordmark on a red rounded badge (news cover)"""
    lg = logo_png.resize((int(logo_png.width * (h * 0.62) / logo_png.height), int(h * 0.62)), Image.LANCZOS)
    w = lg.width + int(h * 0.55)
    b = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.rounded_rectangle((0, 0, w - 1, h - 1), int(h * 0.2), fill=PSARED + (255,), outline=(255, 255, 255, 255), width=max(3, h // 30))
    b.alpha_composite(lg, ((w - lg.width) // 2, (h - lg.height) // 2))
    return b

def slide(rank, c):
    name, pid, setn, raw, p10, p9, gem, n10 = c
    e = ev(c)
    img = T.bg(pid, 0.62); T.fade(img, 820, 235)
    p = T.card(pid, 900); T.place(img, p, (W - p.width) / 2, 42)
    P.shadow_text(img, (52, 44), f"#{rank}", P.anton(110), WHITE, slant=0.18, stroke=2)
    T.colored_line(img, 975, [(name, WHITE, 0)], 84)
    P.shadow_text(img, (None, 1068), f"+${e:,.0f} EV", P.anton(150), GREEN, slant=0.15, stroke=2, blur=10, dy=6)
    sub = f"RAW {T.money(raw)} · PSA 10 {T.money(p10)} · {gem:.0f}% GEM RATE"
    sf = P.anton(42)
    while sf.getlength(sub) > 990: sf = P.anton(sf.size - 2)
    P.shadow_text(img, (None, 1222), sub, sf, GREEN, slant=0.15, stroke=1)
    P.logo(img, H - 70)
    return img.convert("RGB")

def cover():
    a, b = CARDS[0], CARDS[2]   # Reshiram GX (#1) + Celebrations Charizard
    img = T.bg(a[1], 0.85); P.rays(img, W / 2, 400, 34)
    pa, pb = T.card(a[1], 840), T.card(b[1], 840)
    T.place(img, pb, W - pb.width + 40, 40, rot=-4)
    T.place(img, pa, -40, 30, rot=4)
    T.fade(img, 760, 235)
    y = 945
    bd = psa_badge(118); f = P.anton(128); txt = "BULK IS BACK"
    tw = bd.width + 28 + f.getlength(txt) + 128 * 0.18; x = (W - tw) / 2
    T.place(img, bd, x, y + 14)
    P.shadow_text(img, (x + bd.width + 28, y), txt, f, WHITE, stroke=2)
    y += 150
    y = P.line_parts(img, y, [("$31.99", True), ("A CARD", False)], 128) + 10
    P.shadow_text(img, (None, y), "THE 10 BEST GRADING PLAYS AT THE NEW PRICE", P.anton(42), GREEN, slant=0.15, blur=6, dy=3)
    P.logo(img, H - 70)
    return img.convert("RGB")

def news():
    img = T.bg(CARDS[0][1], 0.42); T.fade(img, 200, 235); d = ImageDraw.Draw(img, "RGBA")
    bd = psa_badge(150); T.place(img, bd, (W - bd.width) / 2, 70)
    P.shadow_text(img, (None, 250), "BULK GRADING RETURNS TODAY", P.anton(84), WHITE, slant=0.12, stroke=2)
    rows = [("PRICE", "$31.99 PER CARD", "WAS $24.99"), ("WHO", "COLLECTORS CLUB", "MEMBERS ONLY"),
            ("LIMITS", "15 MIN · 50 A MONTH", "RESETS ON THE 1ST"), ("TURNAROUND", "90-110 BUSINESS DAYS", "ABOUT 4-5 MONTHS"),
            ("INSURED", "$500 MAX PER CARD", "DECLARED VALUE CAP")]
    y = 400
    for lab, big, small in rows:
        d.rounded_rectangle((70, y, W - 70, y + 140), 26, fill=(14, 18, 28, 225), outline=(255, 255, 255, 40), width=2)
        d.text((110, y + 22), lab, font=P.anton(34), fill=MUTED)
        d.text((110, y + 62), big, font=P.anton(58), fill=WHITE)
        f = P.anton(34); d.text((W - 110 - d.textlength(small, font=f), y + 76), small, font=f, fill=GREEN)
        y += 160
    P.shadow_text(img, (None, y + 30), "SO WHAT'S WORTH SENDING IN? >>>", P.anton(56), GREEN, slant=0.15, blur=6, dy=3)
    P.logo(img, H - 70)
    return img.convert("RGB")

def recap():
    img = T.bg(CARDS[2][1], 0.4); T.fade(img, 120, 235); d = ImageDraw.Draw(img, "RGBA")
    P.shadow_text(img, (None, 54), "EXPECTED PROFIT PER CARD", P.anton(80), WHITE, slant=0.12, stroke=2)
    y0, rh = 170, 78
    for i, c in enumerate(CARDS):
        y = y0 + i * rh
        d.rounded_rectangle((60, y, W - 60, y + rh - 12), 16, fill=(14, 18, 28, 225))
        d.text((84, y + 12), f"#{i + 1}", font=P.anton(40), fill=WHITE)
        nm = c[0].title().replace("Gx", "GX").replace("Ex", "EX").replace(" V ", " V ").replace("M ", "M ")
        d.text((170, y + 8), nm, font=P.anton(34), fill=WHITE)
        d.text((170, y + 44), c[2], font=P.anton(20), fill=MUTED)
        t = f"+${ev(c):,.0f}"; f = P.anton(44); d.text((W - 90 - d.textlength(t, font=f), y + 10), t, font=f, fill=GREEN)
    y = y0 + 10 * rh + 20
    for line, col, sz in (("GEM RATE x PSA 10  +  MISSES AT PSA 9", WHITE, 40), ("-  RAW PRICE  -  $31.99 BULK FEE", WHITE, 40),
                          ("PSA 10 UNDER $500 · 50+ PSA 10 SALES · TCG QUANT DATA", MUTED, 30)):
        P.shadow_text(img, (None, y), line, P.anton(sz), col, slant=0.12, blur=6, dy=3); y += sz + 22
    P.logo(img, H - 70)
    return img.convert("RGB")

if __name__ == "__main__":
    ranked = [slide(len(CARDS) - i, CARDS[len(CARDS) - 1 - i]) for i in range(len(CARDS))]   # #10 first, #1 last
    slides = [cover(), news()] + ranked + [recap()]
    slides.append(Image.open("/home/claude/tcgquant-media/posts/2026-11-23-drops/06-data.jpg").convert("RGB"))
    names = [f"{i:02d}.jpg" for i in range(len(slides) - 1)] + [f"{len(slides) - 1:02d}-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    bgp = [CARDS[0][1], CARDS[0][1]] + [CARDS[len(CARDS) - 1 - i][1] for i in range(len(CARDS))] + [CARDS[2][1], CARDS[0][1]]
    for i, (s, pid) in enumerate(zip(slides, bgp)):   # TikTok 9:16 versions
        im = Image.open(os.path.join(D, "src", f"m_{pid}.jpg")).convert("RGB")
        art = im.crop((int(im.width * 0.1), int(im.height * 0.12), int(im.width * 0.9), int(im.height * 0.6)))
        sc = max(W / art.width, 1920 / art.height); art = art.resize((int(art.width * sc) + 2, int(art.height * sc) + 2), Image.LANCZOS)
        art = art.crop(((art.width - W) // 2, (art.height - 1920) // 2, (art.width - W) // 2 + W, (art.height - 1920) // 2 + 1920)).filter(ImageFilter.GaussianBlur(14))
        art = ImageEnhance.Brightness(art).enhance(0.6)
        m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
        for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
        art.paste(s, (0, (1920 - H) // 2), m); art.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (5 * 370 + 10, 3 * 460 + 10), (24, 24, 24))
    for i, s in enumerate(slides): sh.paste(s.resize((360, 450)), ((i % 5) * 370, (i // 5) * 460))
    sh.save(os.path.join(D, "overview.jpg"), quality=88)
    json.dump([dict(zip(["name", "pid", "set", "raw", "psa10", "psa9", "gem_pct", "psa10_sales"], c), ev=round(ev(c), 2)) for c in CARDS], open(os.path.join(D, "data.json"), "w"), indent=1)
