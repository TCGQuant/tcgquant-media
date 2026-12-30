"""Dec 30: Legendary Pokemon full-art price guide carousel (price guide layout: 2x2 grid, label above, RAW price below, ascending).
One card per legendary: its most valuable full art from Sun & Moon era onward. Prices: TCGplayer market via TCG Quant, Dec 30 2026.
Kyogre: the Delta Reign Pokemon Center ETB promo (Grayson's pick, Dec 30; TCGplayer market read from its product page). Eternatus dropped to keep 28 cards.
Cover: the Groudon IR extended artwork (automation/extended-art/approved/groudon-ir-paradox-rift.jpg)."""
import os, sys, numpy as np
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-30"); sys.path.insert(0, "/home/claude/daily/2026-12-26/gy"); sys.path.insert(0, "/home/claude/daily/2026-12-26"); sys.path.insert(0, "/home/claude/daily/2026-12-30/covertest")
import make_gy as G
import title as T
import importlib.util as _iu
_sp = _iu.spec_from_file_location('cutlib30', '/home/claude/daily/2026-12-30/cutlib.py'); _m = _iu.module_from_spec(_sp); _sp.loader.exec_module(_m); cutcard = _m.cutcard
from race import WHITE, GREEN
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); RAW = os.path.join(D, "..", "raw"); W, H = 1080, 1350; CW = 366
CARDS = [  # most valuable first: (tcgplayer id, label, raw price)
 (183899, "LATIAS & LATIOS GX ALT · TEAM UP", 4919.69), (246733, "RAYQUAZA VMAX ALT · EVOLVING SKIES", 1074.58), (146698, "MEWTWO GX SHINY · SHINING LEGENDS", 793.53), (284137, "GIRATINA V ALT · LOST ORIGIN", 772.14),
 (201338, "ARCEUS, DIALGA & PALKIA GX ALT · COSMIC ECLIPSE", 589.23), (642623, "ZEKROM EX 172 · BLACK BOLT", 457.75), (451834, "LUGIA V ALT · SILVER TEMPEST", 435.24), (201339, "RESHIRAM & ZEKROM GX · COSMIC ECLIPSE", 417.42),
 (201250, "SOLGALEO & LUNALA GX · COSMIC ECLIPSE", 334.00), (241768, "GALARIAN MOLTRES V ALT · CHILLING REIGN", 207.04), (175508, "ULTRA NECROZMA GX GOLD · DRAGON MAJESTY", 127.37), (178869, "SUICUNE GX RAINBOW · LOST THUNDER", 108.35),
 (633030, "ETHAN'S HO-OH EX SIR · DESTINED RIVALS", 105.67), (726574, "RAIKOU EX SIR · DELTA REIGN", 94.09), (523880, "GROUDON IR · PARADOX RIFT", 85.17), (684339, "MEGA ZYGARDE EX GOLD · PERFECT ORDER", 83.96),
 (165750, "XERNEAS GX RAINBOW · FORBIDDEN LIGHT", 75.26), (517048, "ZAPDOS EX SIR · 151", 72.23), (170848, "ARTICUNO GX RAINBOW · CELESTIAL STORM", 71.75), (165735, "YVELTAL GX RAINBOW · FORBIDDEN LIGHT", 61.37),
 (732872, "KYOGRE 117 · POKEMON CENTER ETB PROMO", 60.08), (642617, "KYUREM EX SIR · BLACK BOLT", 55.35), (241740, "SHADOW RIDER CALYREX VMAX ALT · CHILLING REIGN", 50.67), (478065, "ENTEI V · CROWN ZENITH GG36", 49.36), (478075, "ZACIAN V · CROWN ZENITH GG48", 28.42),
 (478081, "ZAMAZENTA V · CROWN ZENITH GG54", 19.90), (485259, "MIRAIDON EX SIR · SCARLET & VIOLET", 18.53), (490044, "KORAIDON EX SIR · SCARLET & VIOLET", 18.02),
]
assert [c[2] for c in CARDS] == sorted([c[2] for c in CARDS], reverse=True) and len(CARDS) == 28
LIB = "/home/claude/tcgquant-media/library/cards"
def src(pid): return "/home/claude/daily/2026-12-30/extart/raw/mewtwo_full.png" if pid == 146698 else os.path.join(LIB, f"{pid}.png") if pid == 732872 else os.path.join(RAW, f"t_{pid}.jpg")
_c = {}
def card(pid):
    if pid not in _c:
        if pid == 732872: im = Image.open(src(pid)).convert("RGBA"); _c[pid] = im.resize((CW, round(CW * im.height / im.width)), Image.LANCZOS)   # approved library cutout (Dec 27)
        else: _c[pid] = cutcard(src(pid), CW)
    return _c[pid]
def grid_bg(group):
    b = Image.new("RGB", (W, H))
    for k, c in enumerate(group):
        a = Image.open(src(c[0])).convert("RGB"); x0, y0 = a.width * 0.12, a.height * 0.13
        a = a.crop((int(x0), int(y0), int(a.width - x0), int(a.height * 0.52))).resize((W // 2, H // 2)); b.paste(a, ((k % 2) * W // 2, (k // 2) * H // 2))
    b = b.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BICUBIC)
    return ImageEnhance.Brightness(ImageEnhance.Color(b).enhance(1.35)).enhance(0.9).convert("RGBA")
def slide(group):
    img = grid_bg(group); xs = (290, 790); rows = (66, 698)
    for k, (pid, lab, price) in enumerate(group):
        cx = xs[k % 2]; top = rows[k // 2]; cd = card(pid)
        G.text(img, cx, top - 46, lab, G.fitfont(lab, "anton", 33, 452), WHITE, stroke=3)
        G.shadow_paste(img, cd, cx - cd.width / 2, top, blur=16, dy=10, alpha=190)
        p = f"RAW: ${price:,.2f}"; G.text(img, cx, top + cd.height + 8, p, G.fitfont(p, "anton", 50, 470), GREEN, stroke=3)
    G.foot(img); return img.convert("RGB")
def cover():
    img = Image.open("/home/claude/daily/2026-12-30/covertest/groudon_art.jpg").convert("RGB"); g = np.zeros((H, W), np.float32); y0 = 860; g[y0:] = (np.clip(np.arange(H - y0) / 240, 0, 1) ** 1.3)[:, None] * 0.8
    img = Image.composite(Image.new("RGB", (W, H), (10, 6, 12)), img, Image.fromarray((g * 255).astype(np.uint8)))
    p1 = [("LEGENDARY", "lava"), ("POKEMON", "w")]; p2 = [("PRICE GUIDE", "w")]
    img = T.line(img, p1, T.fit(p1, 150, 24), 978, 24); img = T.line(img, p2, T.fit(p2, 220, 0), 1166, 0); img = img.convert("RGBA")
    s = "THE TOP FULL ART FOR 31 LEGENDARIES · SUN & MOON ERA ONWARD"; G.text(img, W / 2, 1282, s, G.fitfont(s, "anton", 40, 980), WHITE, stroke=3); return img.convert("RGB")
if __name__ == "__main__":
    order = CARDS[::-1]; groups = [order[i:i + 4] for i in range(0, 28, 4)]
    slides = [cover()] + [slide(g) for g in groups] + [Image.open("/home/claude/tcgquant-media/posts/2026-12-19-blastoise/08-data.jpg").convert("RGB")]
    names = [f"{i:02d}.jpg" for i in range(8)] + ["08-data.jpg"]
    for s, n in zip(slides, names): s.save(os.path.join(OUT, n), quality=93)
    tb = ImageEnhance.Brightness(slides[0].resize((W * 1920 // H + 2, 1920)).crop(((W * 1920 // H + 2 - W) // 2, 0, (W * 1920 // H + 2 - W) // 2 + W, 1920)).filter(ImageFilter.GaussianBlur(22))).enhance(0.55)
    m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
    for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
    for i, s in enumerate(slides): b = tb.copy(); b.paste(s, (0, (1920 - H) // 2), m); b.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (5 * 438, 2 * 546), (24, 24, 24))
    for i, s in enumerate(slides): sh.paste(s.resize((432, 540)), ((i % 5) * 438, (i // 5) * 546))
    sh.save(os.path.join(D, "overview.jpg"), quality=88); print("ok")
