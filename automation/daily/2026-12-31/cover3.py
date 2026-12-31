"""Shining Legends cover on the FULL approved extended artwork (no zoom): relit, bloom, bubbles, sparkles, foil title."""
import sys, math, numpy as np, cv2
sys.path.insert(0, "/home/claude/sp"); sys.path.insert(0, "/home/claude/newreels")
from race import font
from PIL import Image, ImageDraw, ImageFilter
W, H = 1080, 1350; R = "/home/claude/daily/2026-12-31/raw/t_%d.jpg"
ART = np.asarray(Image.open("/home/claude/tcgquant-media/automation/extended-art/approved/mewtwo-gx-shining-legends.jpg").convert("RGB")).astype(np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def sm(a, lo, hi): u = np.clip((a - lo) / (hi - lo), 0, 1); return u * u * (3 - 2 * u)
def screen(a, b): return 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(b, 0, 1))
def g(cx, cy, rx, ry): return np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))[..., None]
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s)
TX0, TX1, TY0, TY1 = 322, 764, 290, 962                                                  # the glass tube in the artwork
def relit():
    a = ART.copy(); tube = (sm(xx, TX0 - 10, TX0 + 14) * (1 - sm(xx, TX1 - 14, TX1 + 10)) * sm(yy, TY0 - 14, TY0 + 30) * (1 - sm(yy, TY1 - 20, TY1 + 8)))[..., None]
    lum = a.mean(-1, keepdims=True); a = lum + (a - lum) * 1.22
    room = np.clip(a, 0, 1) ** 0.80 * 1.06; inn = np.clip(a, 0, 1) ** 0.84; inn = inn + (inn - blur(inn, 22)) * 0.42                                          # room lifted, tube gets local contrast so Mewtwo stands out
    a = room * (1 - tube) + inn * tube
    pale = tube * sm(np.minimum(np.minimum(ART[..., 0], ART[..., 1]), ART[..., 2]), .42, .66)[..., None]; pale = blur(pale, 3)[..., None]; a = a * (1 + .13 * pale) + np.array([.035, .0, .045]) * pale      # Mewtwo itself: brighter, slightly warmer lilac
    a = screen(a, np.array([.02, .62, .74]) * (g(543, 640, 330, 430) * .42 * (1 - tube)))                                                               # light spilling out of the tube into the room
    a = screen(a, np.array([.50, .16, .95]) * g(0, 260, 300, 520) * .38 * (.35 + lum * 1.6)); a = screen(a, np.array([.62, .18, .95]) * g(1080, 300, 300, 560) * .42 * (.35 + lum * 1.6))   # violet accent on the far edges only
    hi = np.clip(a - .62, 0, 1) * 1.5; a = screen(a, blur(hi, 9) * .55 + blur(hi, 34) * .75)                                                               # bloom
    beam = np.zeros((H, W), np.float32)
    for x0, dx, w0, w1, k in ((395, -40, 14, 80, .5), (480, -14, 18, 90, .7), (600, 12, 18, 96, .7), (690, 42, 14, 80, .5)):                               # light shafts inside the water
        u = np.clip((yy - 300) / 640, 0, 1); beam += k * np.exp(-((xx - (x0 + dx * u)) / (w0 + (w1 - w0) * u)) ** 2) * (1 - u) ** 1.1 * (yy > 300)
    a = screen(a, blur(beam, 4)[..., None] * np.array([.55, .95, 1.0]) * .30 * tube); return np.clip(a, 0, 1), tube[..., 0]
def particles(a, tube):
    rng = np.random.default_rng(8); S = 2; lay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for _ in range(46):                                                                              # round glass bubbles, mostly along the tube walls so Mewtwo stays clear
        side = rng.random() < .5; x = rng.uniform(TX0 + 16, TX0 + 74) if side else rng.uniform(TX1 - 84, TX1 - 16); y = rng.uniform(TY0 + 40, TY1 - 30); r = float(rng.choice([4, 6, 8, 11, 15], p=[.34, .28, .2, .12, .06])); b = (x * S - r * S, y * S - r * S, x * S + r * S, y * S + r * S)
        d.ellipse(b, fill=(200, 255, 255, 34), outline=(225, 255, 255, 190), width=2); d.ellipse((x * S - r * S * .5, y * S - r * S * .6, x * S - r * S * .05, y * S - r * S * .15), fill=(255, 255, 255, 230))
    lay = lay.resize((W, H), Image.LANCZOS); im = Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA"); im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5))); im.alpha_composite(lay)
    bo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(bo)
    for _ in range(26):                                                                              # soft out-of-focus lights in front of the room
        x = rng.uniform(0, 290) if rng.random() < .5 else rng.uniform(800, W); y = rng.uniform(120, 1010); r = rng.uniform(5, 20); c = (120, 245, 255) if rng.random() < .65 else (214, 130, 255); d.ellipse((x - r, y - r, x + r, y + r), fill=c + (int(rng.uniform(40, 100)),))
    im.alpha_composite(bo.filter(ImageFilter.GaussianBlur(3))); return im
def star(im, x, y, r, col=(235, 255, 255)):
    """four-point 'shiny' sparkle"""
    S = 3; q = int(r * 1.3) * S; s = Image.new("L", (2 * q, 2 * q), 0); d = ImageDraw.Draw(s)
    for a0, L in ((0, r), (90, r), (45, r * .34), (135, r * .34)):
        c, sn = math.cos(math.radians(a0)), math.sin(math.radians(a0)); w = r * .092
        d.polygon([(q + c * L * S, q + sn * L * S), (q - sn * w * S, q + c * w * S), (q - c * L * S, q - sn * L * S), (q + sn * w * S, q - c * w * S)], fill=255)
    d.ellipse((q - r * .13 * S, q - r * .13 * S, q + r * .13 * S, q + r * .13 * S), fill=255); s = s.resize((2 * q // S, 2 * q // S), Image.LANCZOS)
    for m, k in ((s.filter(ImageFilter.GaussianBlur(r * .22)).point(lambda v: min(255, int(v * 1.8))), 1.0), (s.filter(ImageFilter.GaussianBlur(r * .07)), 1.0), (s, 1.0)): t = Image.new("RGBA", s.size, col + (0,)); t.putalpha(m); im.alpha_composite(t, (int(x - q / S), int(y - q / S)))
HOLO = [(0, (84, 208, 255)), (.2, (150, 172, 255)), (.4, (226, 146, 255)), (.58, (255, 158, 214)), (.76, (138, 218, 255)), (1, (96, 248, 214))]; SILV = [(0, (255, 255, 255)), (1, (226, 234, 246))]
def word(t, size, kind):
    """foil lettering: colour runs across the word, light band and bevelled edges; or plain bright white"""
    S = 2; f = font("anton", size * S); bb = f.getbbox(t); w, h = bb[2] - bb[0] + 24 * S, bb[3] - bb[1] + 24 * S; m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text((12 * S - bb[0], 12 * S - bb[1]), t, font=f, fill=255); M = np.asarray(m).astype(np.float32) / 255
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); st = HOLO if kind == "holo" else SILV; u = ((x / w) * 1.0 + (y / h) * .22) / 1.22 if kind == "holo" else y / h; c = np.stack([np.interp(u, [q[0] for q in st], [q[1][k] for q in st]) for k in range(3)], -1) / 255
    if kind == "holo":
        c = c + (1 - c) * (.34 * (1 - sm(y / h, .12, .62)))[..., None]; band = np.exp(-(((x + y * .55) % (w * .36) - w * .12) / (w * .022)) ** 2); c = c + band[..., None] * .20
        hgt = cv2.GaussianBlur(M, (0, 0), 2.2 * S); gy, gx = np.gradient(hgt); e = np.clip((-gy - gx * .5) * -1, -1, 1) * 11 * S / 2; c = c + np.clip(-e, 0, 1)[..., None] * -.30 + np.clip(e, 0, 1)[..., None] * .34
    o = np.dstack([np.clip(c, 0, 1), M]); return Image.fromarray((o * 255).astype(np.uint8), "RGBA").resize((w // S, h // S), Image.LANCZOS)
def fit(t, maxw, cap=400):
    s = cap
    while font("anton", s).getlength(t) > maxw: s -= 2
    return s
def put(im, w, cy, glow=None):
    x, y = (W - w.width) // 2, int(cy - w.height / 2); A = w.getchannel("A")
    for col, s, dy, n in (((2, 8, 20), 12, 8, 2),) + (((glow, 26, 0, 1),) if glow else ()):
        t = Image.new("RGBA", (W, H), col + (0,)); al = Image.new("L", (W, H), 0); al.paste(A, (x, y + dy)); t.putalpha(al.filter(ImageFilter.GaussianBlur(s)))
        for _ in range(n): im.alpha_composite(t)
    if glow:                                                                                          # crisp dark outline so the pastel letters separate from the scene
        al = Image.new("L", (W, H), 0); al.paste(A, (x, y)); al = Image.fromarray(cv2.dilate(np.asarray(al), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))).filter(ImageFilter.GaussianBlur(.8)); t = Image.new("RGBA", (W, H), (5, 12, 34, 0)); t.putalpha(al); im.alpha_composite(t)
    im.alpha_composite(w, (x, y))
def orb(pid, box, r, rim):
    """glass orb holding a card's official art"""
    S = 2; q = 2 * r * S; a = Image.open(R % pid).convert("RGB"); a = a.crop(tuple(int(v * s) for v, s in zip(box, (a.width, a.height, a.width, a.height)))); k = q / min(a.size); a = a.resize((math.ceil(a.width * k), math.ceil(a.height * k)), Image.LANCZOS); a = a.crop(((a.width - q) // 2, (a.height - q) // 2, (a.width - q) // 2 + q, (a.height - q) // 2 + q))
    y, x = np.mgrid[0:q, 0:q].astype(np.float32); X, Y = (x - q / 2) / (q / 2), (y - q / 2) / (q / 2); rr = np.sqrt(X * X + Y * Y); n = np.asarray(a).astype(np.float32) / 255; e = sm(rr, .70, 1.0)[..., None]; n = n * (1 - .55 * e) + np.array(rim) * .75 * e
    n = screen(n, (np.exp(-(((X + .36) / .30) ** 2 + ((Y + .62) / .13) ** 2)) * .75)[..., None] * np.ones(3)); n = screen(n, (np.exp(-((rr - .93) / .035) ** 2) * .8)[..., None] * np.ones(3)); al = np.clip((1 - rr) * q / 4, 0, 1)
    return Image.fromarray((np.dstack([np.clip(n, 0, 1), al]) * 255).astype(np.uint8), "RGBA").resize((2 * r, 2 * r), Image.LANCZOS)
def putorb(im, o, cx, cy, col):
    t = Image.new("RGBA", (W, H), col + (0,)); al = Image.new("L", (W, H), 0); al.paste(o.getchannel("A"), (cx - o.width // 2, cy - o.height // 2)); t.putalpha(al.filter(ImageFilter.GaussianBlur(26))); im.alpha_composite(t); im.alpha_composite(o, (cx - o.width // 2, cy - o.height // 2))
def cover(orbs=False):
    a, tube = relit(); im = particles(a, tube)
    for x, y, r in ((470, 332, 84), (706, 640, 62), (420, 640, 40)) + (() if orbs else ((206, 300, 58), (904, 330, 48), (96, 560, 34), (962, 800, 36))): star(im, x, y, r)
    if orbs: putorb(im, orb(146719, (.085, .125, .575, .478), 138, (.62, .95, 1)), 158, 790, (130, 220, 255)); putorb(im, orb(146699, (.10, .125, .90, .478), 138, (.75, .92, 1)), 922, 790, (130, 220, 255)); star(im, 252, 690, 34); star(im, 1012, 692, 34)
    f = np.asarray(im.convert("RGB")).astype(np.float32) / 255; k = (sm(yy, 890, 1130) * .80)[..., None]; im = Image.fromarray(((f * (1 - k) + np.array([.01, .05, .09]) * k) * 255).astype(np.uint8)).convert("RGBA")
    put(im, word("SHINING LEGENDS", fit("SHINING LEGENDS", 996), "holo"), 1048, (90, 220, 255)); put(im, word("TOP 10 CARDS", fit("TOP 10 CARDS", 1000), "w"), 1222); return im.convert("RGB")
if __name__ == "__main__":
    s = Image.new("RGB", (1500, 940)); 
    for i, o in enumerate((False, True)): c = cover(o); c.save(f"cover3_{i+1}.jpg", quality=95); s.paste(c.resize((744, 930), Image.LANCZOS), (i * 750, 0))
    s.save("covers3.jpg", quality=90)
