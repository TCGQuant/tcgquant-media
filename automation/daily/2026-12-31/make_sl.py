"""Dec 31: Shining Legends, the 10 most expensive cards (single-card layout of the Nov 22 / Dec 10 carousels) + what the whole 78-card set costs.
Prices: TCGplayer market (near mint, raw) via TCG Quant, Dec 31 2026. Set value = one copy of each of the 78 cards (TCG Quant set value).
Cover: the approved Mewtwo extended artwork (automation/extended-art/approved/mewtwo-gx-shining-legends.jpg)."""
import os, sys, importlib.util as iu, numpy as np
sys.path.insert(0, "/home/claude/daily/2026-12-31/car"); sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-30/covertest")
from race import font, shadow_paste, lockup, skew_text, fit_text, cover_crop, GREEN, WHITE
import title as T
sp = iu.spec_from_file_location("c31", "/home/claude/daily/2026-12-31/cutlib.py"); m_ = iu.module_from_spec(sp); sp.loader.exec_module(m_); cutcard = m_.cutcard
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); W, H = 1080, 1350; GOLD = (255, 208, 92)
CARDS = [(146698, "MEWTWO GX", "SHINY", "78/73", 793.53, 526.09), (146699, "SHINING MEW", "", "40/73", 196.54, 79.63), (146719, "SHINING RAYQUAZA", "", "56/73", 148.30, 69.19), (146697, "MEWTWO GX", "RAINBOW", "76/73", 100.61, 69.78),
         (146737, "RAICHU GX", "RAINBOW", "75/73", 47.57, 40.57), (146701, "SHINING JIRACHI", "", "42/73", 40.61, 26.84), (146720, "SHINING ARCEUS", "", "57/73", 34.30, 24.82), (146696, "MEWTWO GX", "FULL ART", "72/73", 34.24, 20.89),
         (146735, "ENTEI GX", "RAINBOW", "74/73", 33.69, 28.43), (146716, "ZOROARK GX", "RAINBOW", "77/73", 28.72, 15.83)]
SETV = 1568.55
assert [c[4] for c in CARDS] == sorted((c[4] for c in CARDS), reverse=True) and len(CARDS) == 10
def path(pid): return "/home/claude/daily/2026-12-30/extart/raw/mewtwo_full.png" if pid == 146698 else f"/home/claude/daily/2026-12-31/raw/t_{pid}.jpg"
def bg(pid, bright=0.85, size=(W, H), blur=20):
    a = Image.open(path(pid)).convert("RGB"); a = a.crop((int(a.width * .10), int(a.height * .13), int(a.width * .90), int(a.height * .50)))
    return ImageEnhance.Brightness(ImageEnhance.Color(cover_crop(a, *size, (0.5, 0.4)).filter(ImageFilter.GaussianBlur(blur))).enhance(1.35)).enhance(bright).convert("RGBA")
def fade(img, y0, amt):
    f = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(f)
    for y in range(y0, H): u = min(1, (y - y0) / 300); fd.line([(0, y), (W, y)], fill=(8, 10, 18, int(amt * u * u * (3 - 2 * u))))
    img.alpha_composite(f)
def center(img, im, y, **k): shadow_paste(img, im, (W - im.width) // 2, y, **k)
def foot(img): lk = lockup(34); img.alpha_composite(lk, ((W - lk.width) // 2, H - 62))
def slide(rank, c):
    pid, name, kind, num, price, jan = c; img = bg(pid); fade(img, 800, 205)
    cd = cutcard(path(pid), 648).filter(ImageFilter.UnsharpMask(1.5, 40, 2)); center(img, cd, 40, blur=30, dy=18, alpha=205)
    r = skew_text(f"#{rank}", font("anton", 150), GREEN, slant=0.18, stroke=3); shadow_paste(img, r, 34, 26, blur=12, dy=7)
    parts = [(name, WHITE, 0)] + ([(kind, GREEN, 0.14)] if kind else []); size = 88
    while sum(font("anton", size).getlength(t) for t, _, _ in parts) + 26 * (len(parts) - 1) > 1000: size -= 2
    ims = [skew_text(t, font("anton", size), col, slant=sl, stroke=3) for t, col, sl in parts]; tw = sum(i.width for i in ims) + 14 * (len(ims) - 1); x = (W - tw) / 2
    for i in ims: shadow_paste(img, i, x, 962 + (max(j.height for j in ims) - i.height), blur=9, dy=5); x += i.width + 14
    p = skew_text(f"${price:,.2f}", font("anton", 158), GREEN, slant=0.14, stroke=3); center(img, p, 1064, blur=12, dy=7)
    center(img, fit_text(f"SHINING LEGENDS · {num}", "anton", 980, 44, GREEN, slant=0.14, stroke=2), 1226, blur=6, dy=3); foot(img); return img.convert("RGB")
def total():
    """what the whole set costs: the ten cards fanned out in two rows, the 78-card price below"""
    img = bg(146719, 0.75); fade(img, 700, 215); cw = 224
    center(img, fit_text("THE WHOLE SET", "anton", 1000, 112, WHITE, stroke=3), 34, blur=10, dy=5)
    for i, c in enumerate(CARDS):
        r, k = divmod(i, 5); cd = cutcard(path(c[0]), 196); shadow_paste(img, cd, 26 + k * 208, 188 + r * 292, blur=12, dy=7, alpha=200)
    center(img, fit_text("ONE COPY OF ALL 78 CARDS", "anton", 1000, 74, WHITE, stroke=3), 800, blur=9, dy=5)
    center(img, skew_text(f"${SETV:,.0f}", font("anton", 220), GREEN, slant=0.14, stroke=4), 912, blur=14, dy=8)
    pc = round(sum(c[4] for c in CARDS) / SETV * 100); center(img, fit_text(f"THESE 10 CARDS ARE {pc}% OF IT", "anton", 980, 66, GOLD, stroke=3), 1166, blur=8, dy=4); foot(img); return img.convert("RGB")
def cover():
    import cover3; return cover3.cover(False)                       # Grayson's pick Dec 31: full extended artwork, relit, foil title, sparkles
if __name__ == "__main__":
    sl = [cover()] + [slide(r, c) for r, c in zip(range(10, 0, -1), CARDS[::-1])] + [total(), Image.open("/home/claude/tcgquant-media/posts/2026-12-30-legendary-guide/08-data.jpg").convert("RGB")]
    names = [f"{i:02d}.jpg" for i in range(12)] + ["12-data.jpg"]; pids = [146698] + [c[0] for c in CARDS[::-1]] + [146719, 146698]
    m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
    for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
    for i, (s, n, pid) in enumerate(zip(sl, names, pids)): s.save(os.path.join(OUT, n), quality=93); b = bg(pid, 0.55, (W, 1920)).convert("RGB"); b.paste(s, (0, 285), m); b.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (5 * 438, 3 * 546), (24, 24, 24))
    for i, s in enumerate(sl): sh.paste(s.resize((432, 540), Image.LANCZOS), ((i % 5) * 438, (i // 5) * 546))
    sh.save(os.path.join(D, "overview.jpg"), quality=88); print("ok", sum(c[4] for c in CARDS))
