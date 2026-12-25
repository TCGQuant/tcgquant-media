"""Dec 25 Facebook vote post: SUICUNE OR ENTEI (Crown Zenith Galarian Gallery GG38 vs GG36). Layout matches the Dec 23 'Reshiram or Zekrom' post."""
import os, sys, numpy as np
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/daily/2026-12-24/reel")
from race import font, shadow_paste, lockup
import sales26 as S
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1350
def card(name, w, radius=0.048, inset_frac=0.0045):
    im = Image.open(os.path.join(D, name + ".jpg")).convert("RGB"); a = im.size; S4 = 4; inset = max(1.5, inset_frac * a[0])
    m = Image.new("L", (a[0] * S4, a[1] * S4), 0)
    ImageDraw.Draw(m).rounded_rectangle((inset * S4, inset * S4, a[0] * S4 - 1 - inset * S4, a[1] * S4 - 1 - inset * S4), radius * a[0] * S4, fill=255)
    out = im.convert("RGBA"); out.putalpha(m.resize(a, Image.LANCZOS)); return out.resize((w, round(w * a[1] / a[0])), Image.LANCZOS)
def half(name, box, bright, sat):
    im = Image.open(os.path.join(D, name + ".jpg")).convert("RGB"); a = im.crop((int(im.width * box[0]), int(im.height * box[1]), int(im.width * box[2]), int(im.height * box[3])))
    s = max(700 / a.width, H / a.height) * 1.04; big = a.resize((int(a.width * s) + 2, int(a.height * s) + 2), Image.LANCZOS)
    x = (big.width - 700) // 2; y = (big.height - H) // 2; b = big.crop((x, y, x + 700, y + H)).filter(ImageFilter.GaussianBlur(11))
    return ImageEnhance.Brightness(ImageEnhance.Color(b).enhance(sat)).enhance(bright)
def icon(cx):
    ref = Image.open("/home/claude/tcgquant-media/posts/2026-12-23-vs/vs.jpg").convert("RGB"); r = 103; cy = 1102
    c = ref.crop((cx - r, cy - r, cx + r, cy + r)).convert("RGBA"); m = Image.new("L", (8 * r, 8 * r), 0); ImageDraw.Draw(m).ellipse((6, 6, 8 * r - 7, 8 * r - 7), fill=255)
    c.putalpha(m.resize((2 * r, 2 * r), Image.LANCZOS)); return c
def build():
    L = half("suicune", (0.12, 0.12, 0.88, 0.62), 0.92, 1.3); R = half("entei", (0.12, 0.12, 0.88, 0.62), 0.92, 1.3)
    img = Image.new("RGB", (W, H)); img.paste(L, (0, 0)); mk = Image.new("L", (700, H), 0); md = ImageDraw.Draw(mk)
    for x in range(700): md.line([(x, 0), (x, H)], fill=int(255 * min(1, max(0, (x - 120) / 80))))
    img.paste(R, (W - 700, 0), mk); img = img.convert("RGBA")
    # vignette top/bottom so the title and logo read
    f = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(f)
    for y in range(H):
        a = 0
        if y < 240: a = int(95 * (1 - y / 240) ** 1.3)
        if y > H - 300: a = int(150 * ((y - (H - 300)) / 300) ** 1.5)
        if a: fd.line([(0, y), (W, y)], fill=(6, 10, 22, a))
    img.alpha_composite(f)
    rng = np.random.default_rng(7); S2 = 2; lay = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(90):
        x, y = rng.uniform(0, W), rng.uniform(0, H); r = rng.choice([2.0, 3.0, 4.5], p=[.5, .35, .15]); a = int(rng.uniform(120, 230))
        col = (190, 235, 255, a) if x < W / 2 else (255, 190, 90, a); d.ellipse((S2 * (x - r), S2 * (y - r), S2 * (x + r), S2 * (y + r)), fill=col)
    img.alpha_composite(lay.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.9)))
    S.place(img, S.gtext("SUICUNE OR ENTEI", 190, (255, 255, 255), (255, 255, 255), stroke=13, maxw=1030), W / 2, 135, blur=10, dy=5)
    cw = 496
    for name, x, glow in (("suicune", 30, (120, 215, 255)), ("entei", 554, (255, 150, 60))):
        c = card(name, cw); g = Image.new("RGBA", (c.width + 120, c.height + 120), (0, 0, 0, 0)); k = Image.new("RGBA", c.size, glow + (255,)); k.putalpha(c.getchannel("A").point(lambda v: v * 120 // 255))
        g.alpha_composite(k, (60, 60)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(22)), (x - 60, 260 - 60))
        shadow_paste(img, c, x, 260, blur=18, dy=12, alpha=170)
    for cx in (278, 802):
        ic = icon(cx); shadow_paste(img, ic, cx - ic.width // 2, 1102 - ic.height // 2, blur=14, dy=8, alpha=150)
    lk = lockup(34); img.alpha_composite(lk, ((W - lk.width) // 2, H - 58)); return img.convert("RGB")
if __name__ == "__main__":
    build().save(os.path.join(D, "vs.jpg"), quality=93); print("ok")
