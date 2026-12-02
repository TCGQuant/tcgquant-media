"""Dec 2: Facebook-only "vs" vote post. Boa Hancock SP (EB-03) vs Nami SP (EB-03). Thumb = left, heart = right. Prices: TCGplayer market (NM), Dec 2 2026, kept small and muted."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
import importlib.util as _u
_sp = _u.spec_from_file_location("nov29", "/home/claude/daily/2026-11-29/carousel/make_post.py"); C = _u.module_from_spec(_sp); _sp.loader.exec_module(C)
P = C.P; D = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1350
L = dict(pid=672823, name="BOA HANCOCK", price=1401.46); R = dict(pid=672827, name="NAMI", price=1213.00)
src = lambda pid: Image.open(os.path.join(D, "src", f"m_{pid}.jpg")).convert("RGB")
def card(pid, w):
    im = src(pid); h = round(w * im.height / im.width); im = im.resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (w * 4, h * 4), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), int(w * 4 * 0.045), fill=255)
    im.putalpha(m.resize((w, h), Image.LANCZOS)); return im
def half_bg(pid):
    im = src(pid); art = im.crop((int(im.width * .1), int(im.height * .1), int(im.width * .9), int(im.height * .55)))
    s = max((W / 2) / art.width, H / art.height) * 1.15; big = art.resize((int(art.width * s) + 2, int(art.height * s) + 2), Image.LANCZOS)
    x = (big.width - W // 2) // 2; y = int((big.height - H) * .35)
    return ImageEnhance.Brightness(big.crop((x, y, x + W // 2, y + H)).filter(ImageFilter.GaussianBlur(18))).enhance(.45).convert("RGBA")
def reaction(kind, d=170):
    """Facebook-style reaction badge: coloured circle with a white glyph."""
    col = (24, 119, 242) if kind == "like" else (243, 62, 88)
    im = Image.new("RGBA", (d, d), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse((0, 0, d - 1, d - 1), fill=col + (255,))
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    g = Image.new("RGBA", (136, 128), (0, 0, 0, 0)); ImageDraw.Draw(g).text((0, 0), "👍" if kind == "like" else "❤", font=f, embedded_color=True)
    g = g.crop(g.getbbox()); a = g.getchannel("A"); wg = Image.new("RGBA", g.size, (255, 255, 255, 255)); wg.putalpha(a)
    s = d * 0.56 / max(wg.size); wg = wg.resize((int(wg.width * s), int(wg.height * s)), Image.LANCZOS)
    im.alpha_composite(wg, ((d - wg.width) // 2, (d - wg.height) // 2 + (2 if kind == "like" else 4))); return im
img = Image.new("RGBA", (W, H), (8, 10, 16, 255))
img.alpha_composite(half_bg(L["pid"]), (0, 0)); img.alpha_composite(half_bg(R["pid"]), (W // 2, 0))
v = Image.new("RGBA", (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(v)
for x in range(W // 2 - 120, W // 2 + 120): u = 1 - abs(x - W // 2) / 120; vd.line([(x, 0), (x, H)], fill=(8, 10, 16, int(150 * u)))
img.alpha_composite(v)
C.colored_line(img, 62, [("BOA", P.WHITE, False), ("VS", P.GREEN, False), ("NAMI", P.WHITE, False)], 118)
sub = P.anton(34); t = "ONE PIECE HEROINES EDITION · SP"; P.shadow_text(img, ((W - sub.getlength(t)) / 2, 205), t, sub, P.MUTED)
cw = 478; cy = 285
for c, x in ((L, 42), (R, W - 42 - cw)):
    cd = card(c["pid"], cw); C.place(img, cd, x, cy)
    f = P.anton(32); pt = f"${c['price']:,.2f}"; tw = f.getlength(pt)
    P.shadow_text(img, (x + (cw - tw) / 2, cy + cd.height + 26), pt, f, (175, 186, 204))
    c["bottom"] = cy + cd.height
for c, x, k in ((L, 42, "like"), (R, W - 42 - cw, "love")):
    b = reaction(k); C.place(img, b, x + (cw - b.width) / 2, c["bottom"] + 96)
P.logo(img, H - 44)
img.convert("RGB").save(os.path.join(D, "vs.jpg"), quality=93); print("ok")
