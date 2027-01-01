"""Jan 1 2027: Black Bolt & White Flare, the 10 most expensive cards, with pull odds. Same single-card layout as Dec 31.
Prices: TCGplayer market (near mint, raw) via TCG Quant, Jan 1 2027. Odds: TCG Quant per-card pull rates."""
import os, sys, importlib.util as iu, numpy as np
sys.path.insert(0, "/home/claude/daily/2027-01-01/car"); sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-30/covertest")
from race import font, shadow_paste, lockup, skew_text, fit_text, cover_crop, GREEN, WHITE
import title as T
sp = iu.spec_from_file_location("c31", "/home/claude/daily/2027-01-01/cutlib.py"); m_ = iu.module_from_spec(sp); sp.loader.exec_module(m_); cutcard = m_.cutcard
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, "out"); W, H = 1080, 1350; GOLD = (255, 208, 92)
CARDS = [(642546, "VICTINI", "BLACK WHITE RARE", "BLACK BOLT 171/086", 564.20, 992), (644350, "VICTINI", "BLACK WHITE RARE", "WHITE FLARE 172/086", 488.06, 992), (642623, "ZEKROM EX", "BLACK WHITE RARE", "BLACK BOLT 172/086", 455.16, 992), (642289, "RESHIRAM EX", "BLACK WHITE RARE", "WHITE FLARE 173/086", 389.19, 992),
         (642618, "ZEKROM EX", "SIR", "BLACK BOLT 166/086", 181.83, 560), (642558, "SEISMITOAD", "IR", "BLACK BOLT 105/086", 166.77, 421), (642283, "RESHIRAM EX", "SIR", "WHITE FLARE 166/086", 141.83, 560), (642217, "OSHAWOTT", "IR", "WHITE FLARE 105/086", 68.01, 427),
         (642551, "CHANDELURE", "IR", "WHITE FLARE 103/086", 56.16, 427), (642286, "HYDREIGON EX", "SIR", "WHITE FLARE 169/086", 55.96, 560)]
SETV = {"BLACK BOLT": 3324.62, "WHITE FLARE": 3035.01}   # TCG Quant set value, one copy of every card incl. ball patterns (318 / 322 cards)
assert [c[4] for c in CARDS] == sorted((c[4] for c in CARDS), reverse=True) and len(CARDS) == 10
def path(pid): return f"/home/claude/daily/2027-01-01/raw/hi_{pid}.png"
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
    pid, name, kind, num, price, odds = c; img = bg(pid); fade(img, 800, 205)
    cd = cutcard(path(pid), 648).filter(ImageFilter.UnsharpMask(1.5, 40, 2)); center(img, cd, 40, blur=30, dy=18, alpha=205)
    r = skew_text(f"#{rank}", font("anton", 150), GREEN, slant=0.18, stroke=3); shadow_paste(img, r, 34, 26, blur=12, dy=7)
    parts = [(name, WHITE, 0)] + ([(kind, GREEN, 0.14)] if kind else []); size = 88
    while sum(font("anton", size).getlength(t) for t, _, _ in parts) + 26 * (len(parts) - 1) > 1000: size -= 2
    ims = [skew_text(t, font("anton", size), col, slant=sl, stroke=3) for t, col, sl in parts]; tw = sum(i.width for i in ims) + 14 * (len(ims) - 1); x = (W - tw) / 2
    for i in ims: shadow_paste(img, i, x, 962 + (max(j.height for j in ims) - i.height), blur=9, dy=5); x += i.width + 14
    p = skew_text(f"${price:,.2f}", font("anton", 158), GREEN, slant=0.14, stroke=3); center(img, p, 1064, blur=12, dy=7)
    center(img, fit_text(f"{num} · 1 IN {odds} PACKS", "anton", 1000, 46, GREEN, slant=0.14, stroke=2), 1226, blur=6, dy=3); foot(img); return img.convert("RGB")
def total():
    """what one copy of every card costs in each set"""
    img = bg(642618, 0.75); fade(img, 640, 215)
    center(img, fit_text("ONE COPY OF EVERY CARD", "anton", 1000, 112, WHITE, stroke=3), 34, blur=10, dy=5)
    for i, c in enumerate(CARDS):
        r, k = divmod(i, 5); cd = cutcard(path(c[0]), 196); shadow_paste(img, cd, 26 + k * 208, 176 + r * 290, blur=12, dy=7, alpha=200)
    for i, (n, v) in enumerate(SETV.items()):
        cx = 275 + 530 * i
        for im, y in ((fit_text(n, "anton", 480, 84, WHITE, stroke=3), 806), (skew_text(f"${v:,.0f}", font("anton", 158), GREEN, slant=0.14, stroke=4), 922)): shadow_paste(img, im, cx - im.width // 2, y, blur=12, dy=7)
    center(img, fit_text("INCLUDING THE BALL PATTERNS", "anton", 980, 62, GOLD, stroke=3), 1160, blur=8, dy=4); foot(img); return img.convert("RGB")
def cover():
    import cover4; return cover4.cover()
if __name__ == "__main__":
    sl = [cover()] + [slide(r, c) for r, c in zip(range(10, 0, -1), CARDS[::-1])] + [total(), Image.open("/home/claude/tcgquant-media/posts/2026-12-30-legendary-guide/08-data.jpg").convert("RGB")]
    names = [f"{i:02d}.jpg" for i in range(12)] + ["12-data.jpg"]; pids = [642618] + [c[0] for c in CARDS[::-1]] + [642618, 642618]
    m = Image.new("L", (W, H), 255); md = ImageDraw.Draw(m)
    for k in range(70): md.line([(0, k), (W, k)], fill=int(255 * k / 70)); md.line([(0, H - 1 - k), (W, H - 1 - k)], fill=int(255 * k / 70))
    for i, (s, n, pid) in enumerate(zip(sl, names, pids)): s.save(os.path.join(OUT, n), quality=93); b = bg(pid, 0.55, (W, 1920)).convert("RGB"); b.paste(s, (0, 285), m); b.save(os.path.join(OUT, f"tt-{i:02d}.jpg"), quality=92)
    sh = Image.new("RGB", (5 * 438, 3 * 546), (24, 24, 24))
    for i, s in enumerate(sl): sh.paste(s.resize((432, 540), Image.LANCZOS), ((i % 5) * 438, (i // 5) * 546))
    sh.save(os.path.join(D, "overview.jpg"), quality=88); print("ok", sum(c[4] for c in CARDS))
