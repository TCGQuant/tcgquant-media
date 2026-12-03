"""Clean card cutouts with NO white edge.
- Official pkmncards PNG (transparent corners) when cards/png/{pid}.png exists.
- Gold/textured cards: TCGplayer scan pixels + official PNG alpha (better texture).
- Otherwise: flood-fill near-white connected to the border -> transparent, eroded + feathered.
"""
from PIL import Image, ImageFilter, ImageDraw
import numpy as np, os, cv2
D = os.path.join(os.path.dirname(__file__), "cards")
SCAN_TEXTURE = {654527, 654526, 662185}   # gold MHRs: keep scan foil texture

def _floodfill_alpha(rgb):
    a = np.array(rgb.convert("RGB")).astype(np.int16)
    h, w, _ = a.shape
    whiteish = (a.min(2) > 200) & ((a.max(2) - a.min(2)) < 30)
    mask = np.zeros((h + 2, w + 2), np.uint8)
    seed_img = np.where(whiteish, 255, 0).astype(np.uint8)
    for (x, y) in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)] + [(x, 0) for x in range(0, w, 7)] + [(x, h - 1) for x in range(0, w, 7)] + [(0, y) for y in range(0, h, 7)] + [(w - 1, y) for y in range(0, h, 7)]:
        if seed_img[y, x] == 255 and mask[y + 1, x + 1] == 0:
            cv2.floodFill(seed_img, mask, (x, y), 128)
    bg = (seed_img == 128)
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    alpha = cv2.erode(alpha, np.ones((5, 5), np.uint8))           # eat the light fringe
    return Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.8))

def cutout(pid, w):
    """RGBA card at width w with transparent, whitening-free edges (trimmed tight)."""
    png = os.path.join(D, "png", f"{pid}.png")
    scan = os.path.join(D, f"{pid}_hi.jpg")
    if os.path.exists(png):
        p = Image.open(png).convert("RGBA")
        if pid in SCAN_TEXTURE and os.path.exists(scan):
            s = Image.open(scan).convert("RGB").resize(p.size, Image.LANCZOS)
            al = p.split()[3].filter(ImageFilter.MinFilter(5))       # pull 2px inside the scan's light rim
            p = s.convert("RGBA"); p.putalpha(al)
        im = p
    else:
        # trim the scan to the card, then use an official card's rounded-corner alpha as the mask
        s = Image.open(scan).convert("RGB")
        bb0 = _floodfill_alpha(s).point(lambda v: 255 if v > 128 else 0).getbbox()
        s = s.crop(bb0)
        tmpl = Image.open(os.path.join(D, "png", "633029.png")).split()[3]
        s = s.resize(tmpl.size, Image.LANCZOS)
        im = s.convert("RGBA"); im.putalpha(tmpl.filter(ImageFilter.MinFilter(5)))
    bb = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
    im = im.crop(bb)
    h = round(im.height * w / im.width)
    return im.resize((w, h), Image.LANCZOS)
