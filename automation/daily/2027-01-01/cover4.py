"""Zekrom cover on the full approved extended artwork (Mewtwo cover recipe: relight, bloom, sparkles, foil title)."""
import sys, importlib.util as iu, numpy as np
sp = iu.spec_from_file_location("cv3", "/home/claude/daily/2026-12-31/car/cover3.py"); C = iu.module_from_spec(sp); sp.loader.exec_module(C)
from PIL import Image, ImageDraw
W, H = 1080, 1350; ART = np.asarray(Image.open("/home/claude/tcgquant-media/automation/extended-art/approved/zekrom-ex-sir-black-bolt.jpg").convert("RGB")).astype(np.float32) / 255
C.HOLO = [(0, (255, 226, 40)), (.25, (255, 244, 130)), (.5, (255, 214, 24)), (.75, (255, 244, 130)), (1, (255, 226, 40))]     # lightning yellow: picks up the yellow sky, strongest contrast against the blue (Grayson Jan 1: cyan did not pop)
def cover():
    import cv2
    b = (ART * 255).astype(np.uint8).copy(); src = b[842:926, 486:526].astype(np.float32); m = np.zeros((84, 40), np.float32); m[8:-8, 8:-5] = 1; m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
    b[842:926, 532:572] = (b[842:926, 532:572] * (1 - m) + src * m).astype(np.uint8)            # pale smear beside the foot: covered with the rock next to it
    a = b.astype(np.float32) / 255; band = np.exp(-((C.yy - 365) / 9) ** 2) * ((C.xx > 395) & (C.xx < 655)); bl = cv2.GaussianBlur(a, (0, 0), sigmaX=2, sigmaY=14); a = a * (1 - band[..., None]) + bl * band[..., None]   # faint horizontal join above the wings
    lum = a.mean(-1, keepdims=True); sat = a.max(-1, keepdims=True) - a.min(-1, keepdims=True); a = np.clip(lum + (a - lum) * 1.16, 0, 1)
    z = C.g(560, 620, 330, 290); body = z * (1 - C.sm(sat, .10, .30)) * (1 - C.sm(lum, .62, .85)); body = C.blur(body.astype(np.float32), 2.5)[..., None]        # Zekrom = the grey, unsaturated part in the middle
    a = a ** .82 * (1 - body) + np.clip(a, 0, 1) ** 1.12 * body                                                                  # scene brighter, Zekrom stays black
    a = a + (a - C.blur(a, 14)) * .60 * body; halo = C.g(545, 500, 430, 390) * (1 - body); a = C.screen(a, np.array([.08, .62, .76]) * halo * .36)
    hi = np.clip(a - .66, 0, 1) * 1.6; a = C.screen(a, (C.blur(hi, 8) * .55 + C.blur(hi, 32) * .85) * (1 - .75 * body)); im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    rng = np.random.default_rng(4); d = ImageDraw.Draw(im, "RGBA")
    for _ in range(90): x, y = rng.uniform(0, W), rng.uniform(60, 1000); r = float(rng.choice([1.2, 1.8, 2.6, 3.4])); d.ellipse((x - r, y - r, x + r, y + r), fill=(190, 250, 255, int(rng.uniform(70, 220))))     # sparks
    for x, y, r in ((520, 176, 88), (985, 470, 66), (80, 430, 56), (690, 640, 46), (232, 880, 40), (905, 820, 40)): C.star(im, x, y, r)
    f = np.asarray(im.convert("RGB")).astype(np.float32) / 255; k = (C.sm(C.yy, 930, 1160) * .78)[..., None]; im = Image.fromarray(((f * (1 - k) + np.array([.01, .03, .09]) * k) * 255).astype(np.uint8)).convert("RGBA")
    t1, t2 = "BLACK BOLT & WHITE FLARE", "TOP 10 CARDS"; C.put(im, C.word(t1, C.fit(t1, 1010), "holo"), 1068, (255, 200, 30)); C.put(im, C.word(t2, C.fit(t2, 1000), "w"), 1222); return im.convert("RGB")
if __name__ == "__main__": cover().save("/tmp/zk.jpg", quality=93)
