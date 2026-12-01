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

CARDS = [  # rank #1..#10: short name, pid, set, raw (TCGplayer NM, Dec 1), psa10 (avg of 5 most recent PriceCharting PSA 10 sales, all within 60 days), psa9 (PriceCharting), gem rate %, psa10 sales
    ("MIMIKYU V FULL ART", 234045, "BATTLE STYLES", 52.03, 448.74, 54.94, 59.1, 104),
    ("CHARIZARD", 250320, "CELEBRATIONS CLASSIC", 110.33, 420.80, 158.50, 58.7, 1975),
    ("JIRACHI V FULL ART", 272710, "ASTRAL RADIANCE", 24.02, 320.60, 59.31, 56.9, 63),
    ("PIKACHU EX", 676089, "ASCENDED HEROES", 188.67, 474.60, 243.00, 55.8, 546),
    ("M ALAKAZAM EX", 117515, "FATES COLLIDE", 19.75, 457.04, 94.98, 26.7, 59),
    ("TEAM ROCKET'S MEWTWO EX", 676093, "ASCENDED HEROES", 170.00, 405.20, 192.00, 66.7, 721),
    ("MIMIKYU V TRAINER GALLERY", 264221, "BRILLIANT STARS", 83.75, 367.40, 99.59, 54.5, 469),
    ("SHINY DITTO", 535191, "PALDEAN FATES", 34.55, 390.52, 67.50, 39.1, 120),
    ("SHINING JIRACHI", 146701, "SHINING LEGENDS", 40.58, 448.00, 69.98, 32.8, 215),
    ("MEGA DARKRAI EX", 704873, "PITCH BLACK", 140.38, 407.63, 144.25, 54.4, 332),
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
    a, b = CARDS[5], CARDS[1]   # TR Mewtwo ex (#6) + Celebrations Charizard (#2) (Grayson, Dec 1)
    img = T.bg(a[1], 0.85); P.rays(img, W / 2, 400, 34)
    pa, pb = T.card(a[1], 840), T.card(b[1], 840)
    T.place(img, pb, W - pb.width + 40, 40, rot=-4)
    T.place(img, pa, -40, 30, rot=4)
    T.fade(img, 760, 235)
    y = 945
    f = P.anton(128); txt = "BULK IS BACK"
    gb = f.getbbox(txt, stroke_width=2); th = gb[3] - gb[1]   # glyph height of the headline as drawn
    bd = psa_badge(th)   # badge exactly as tall as the caps and top-aligned with them (Grayson, Dec 1)
    tw = bd.width + 28 + f.getlength(txt) + 128 * 0.18; x = (W - tw) / 2
    T.place(img, bd, x, y)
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
                          ("PSA 10 = AVG OF LAST 5 SALES · UNDER $500 · 50+ PSA 10 SALES", MUTED, 30)):
        P.shadow_text(img, (None, y), line, P.anton(sz), col, slant=0.12, blur=6, dy=3); y += sz + 22
    P.logo(img, H - 70)
    return img.convert("RGB")

if __name__ == "__main__":
    ranked = [slide(len(CARDS) - i, CARDS[len(CARDS) - 1 - i]) for i in range(len(CARDS))]   # #10 first, #1 last
    slides = [cover(), news()] + ranked + [recap()]
    slides.append(Image.open("/home/claude/tcgquant-media/posts/2026-11-23-drops/06-data.jpg").convert("RGB"))
    names = [f"{i:02d}.jpg" for i in range(len(slides) - 1)] + [f"{len(slides) - 1:02d}-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    bgp = [CARDS[5][1], CARDS[0][1]] + [CARDS[len(CARDS) - 1 - i][1] for i in range(len(CARDS))] + [CARDS[2][1], CARDS[0][1]]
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
