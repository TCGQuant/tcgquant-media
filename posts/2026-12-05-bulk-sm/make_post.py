"""Dec 5 carousel: Check your bulk (Sun & Moon era onward): the 10 most valuable reverse holos of Common/Uncommon/Rare cards (holo rares excluded). Raw ungraded prices (PriceCharting), Dec 5 2026. No source line on slides."""
import os, sys, json
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import importlib.util as _u
_sp = _u.spec_from_file_location("nov25", "/home/claude/daily/2026-11-25/carousel/make_post.py"); P = _u.module_from_spec(_sp); _sp.loader.exec_module(P)
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350; GREEN = P.GREEN; WHITE = P.WHITE; GOLD = (255, 204, 77); REDC = (255, 92, 92)
CARDS = [  # name, pid, "rarity · number", set, raw ungraded (reverse holo), Dec 5 2026. Rarity from TCGplayer.
    ("GENGAR", "b_gengar", "RARE · 70/214", "UNBROKEN BONDS", 59.13),
    ("DEDENNE", "b_dedenne", "UNCOMMON · 88/131", "FORBIDDEN LIGHT", 39.29),
    ("CLEFFA", "b_cleffa", "UNCOMMON · 131/214", "UNBROKEN BONDS", 29.24),
    ("MIMIKYU", "b_mimikyu", "RARE · 97/236", "COSMIC ECLIPSE", 28.00),
    ("ALOLAN VULPIX", "b_vulpix", "COMMON · 30/156", "ULTRA PRISM", 27.61),
    ("CHARMANDER", "b_charmander", "COMMON · 1/70", "DRAGON MAJESTY", 25.72),
    ("SYLVEON", "b_sylveon", "RARE · 87/131", "FORBIDDEN LIGHT", 25.49),
    ("UMBREON", "b_umbreon", "RARE · 120/214", "LOST THUNDER", 25.09),
    ("PSYDUCK", "b_psyduck", "COMMON · 40/236", "COSMIC ECLIPSE", 24.55),
    ("SLOWPOKE", "b_slowpoke", "COMMON · 54/214", "LOST THUNDER", 23.48),
]
src = lambda pid: Image.open(f"/home/claude/newreels/cards/{pid}_hi.jpg").convert("RGB")
sys.path.insert(0, "/home/claude/newreels"); from cutout import cutout

def card(pid, h):
    c = cutout(pid, round(h * 733 / 1024)); return c.resize((round(h * c.width / c.height), h), Image.LANCZOS)

def bg(pid, bright=0.55):
    im = src(pid); art = im.crop((int(im.width * 0.1), int(im.height * 0.12), int(im.width * 0.9), int(im.height * 0.6)))
    s = max(W / art.width, H / art.height) * 1.1; big = art.resize((int(art.width * s) + 2, int(art.height * s) + 2), Image.LANCZOS)
    x = (big.width - W) // 2; y = int((big.height - H) * 0.35)
    b = big.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(16))
    return ImageEnhance.Brightness(b).enhance(bright).convert("RGBA")

def fade(img, y0=640, amt=235):
    f = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(f)
    for yy in range(y0, H): u = min(1, (yy - y0) / 380); fd.line([(0, yy), (W, yy)], fill=(8, 10, 16, int(amt * u * u * (3 - 2 * u))))
    img.alpha_composite(f)

def place(img, p, x, y, rot=0):
    if rot: p = p.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", (p.width + 140, p.height + 140), (0, 0, 0, 0)); k = Image.new("RGBA", p.size, (0, 0, 0, 255))
    k.putalpha(p.getchannel("A").point(lambda v: v * 210 // 255)); sh.alpha_composite(k, (70, 82)); sh = sh.filter(ImageFilter.GaussianBlur(28))
    img.alpha_composite(sh, (int(x) - 70, int(y) - 70)); img.alpha_composite(p, (int(x), int(y)))

def money(v): return f"${v:,.2f}"

SHORT = {"MONKEY.D.LUFFY": "LUFFY", "GOL.D.ROGER": "ROGER", "PORTGAS.D.ACE": "ACE", "TONY TONY.CHOPPER": "CHOPPER"}

def colored_line(img, y, parts, size, maxw=W - 80):
    """parts: [(text, colour, slant)] centred on one line."""
    while True:
        f = P.anton(size); ws = [f.getlength(t) + (size * 0.18 if sl else 0) for t, _, sl in parts]
        tot = sum(ws) + size * 0.22 * (len(parts) - 1)
        if tot <= maxw or size < 40: break
        size -= 4
    x = (W - tot) / 2
    for (t, col, sl), w in zip(parts, ws):
        P.shadow_text(img, (x, y), t, f, col, slant=sl, stroke=2); x += w + size * 0.22
    return size

def slide(rank, c):
    # same layout as the Nov 22 PSA 10 carousel: card ~900px tall at the top, 3 text lines below
    name, pid, label, setn, price = c
    img = bg(pid, 0.62); fade(img, 820, 235)
    p = card(pid, 900); place(img, p, (W - p.width) / 2, 42)
    col = GOLD if label.startswith("GOLD") else REDC if label.startswith("RED") else GREEN
    kind, code = "REVERSE HOLO", label
    P.shadow_text(img, (52, 44), f"#{rank}", P.anton(150), col, slant=0.18, stroke=2)
    colored_line(img, 975, [(SHORT.get(name, name), WHITE, 0)] + ([(kind, col, 0.18)] if kind else []), 84)
    pf = P.anton(150)
    P.shadow_text(img, (None, 1068), money(price), pf, col, slant=0.15, stroke=2, blur=10, dy=6)
    sf = P.anton(42); sub = f"{setn} · {code}"
    while sf.getlength(sub) > 980: sf = P.anton(sf.size - 2)
    P.shadow_text(img, (None, 1222), sub, sf, col, slant=0.15, stroke=1)
    P.logo(img, H - 70)
    return img.convert("RGB")

def cover():
    # same layout as the Nov 22 / Gengar covers: two large overlapping cards, 2-line title
    a, b = CARDS[0], CARDS[7]
    img = bg(a[1], 0.85); P.rays(img, W / 2, 400, 34)
    pa, pb = card(a[1], 840), card(b[1], 840)
    place(img, pb, W - pb.width + 40, 40, rot=-4)
    place(img, pa, -40, 30, rot=4)
    fade(img, 760, 235)
    y = 945
    y = P.line_parts(img, y, [("CHECK YOUR", False), ("BULK", True)], 128) + 4
    y = P.line_parts(img, y, [("REVERSE HOLOS WORTH", False), ("$23+", True)], 128) + 10
    P.shadow_text(img, (None, y), "10 MOST VALUABLE SUN & MOON ERA REVERSE HOLOS", P.anton(42), GREEN, slant=0.15, blur=6, dy=3)
    P.logo(img, H - 70)
    return img.convert("RGB")

if __name__ == "__main__":
    slides = [cover()] + [slide(r, c) for r, c in zip(range(10, 0, -1), CARDS[::-1])]
    slides.append(Image.open("/home/claude/tcgquant-media/posts/2026-11-23-drops/06-data.jpg").convert("RGB"))
    names = [f"{i:02d}.jpg" for i in range(len(slides) - 1)] + [f"{len(slides) - 1:02d}-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    bgs = [CARDS[0][1]] + [c[1] for c in CARDS[::-1]] + [CARDS[0][1]]
    for i, (s, pid) in enumerate(zip(slides, bgs)):
        im = src(pid); art = im.crop((int(im.width * 0.1), int(im.height * 0.12), int(im.width * 0.9), int(im.height * 0.6)))
        sc = max(W / art.width, 1920 / art.height); art = art.resize((int(art.width * sc) + 2, int(art.height * sc) + 2), Image.LANCZOS)
        art = art.crop(((art.width - W) // 2, (art.height - 1920) // 2, (art.width - W) // 2 + W, (art.height - 1920) // 2 + 1920)).filter(ImageFilter.GaussianBlur(14))
        art = ImageEnhance.Brightness(art).enhance(0.6)
        m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
        for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
        art.paste(s, (0, (1920 - H) // 2), m); art.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (6 * 360 + 50, 2 * 450 + 10), (24, 24, 24))
    for i, s in enumerate(slides): sh.paste(s.resize((360, 450)), ((i % 6) * 370, (i // 6) * 460))
    sh.save(os.path.join(D, "overview.jpg"), quality=88)
    json.dump([dict(zip(["name", "pid", "label", "set_name", "price"], c)) for c in CARDS], open(os.path.join(D, "data.json"), "w"), indent=1)
