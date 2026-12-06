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


# ---- v2 (Dec 4 2026): vector-smooth corners, slight inset to drop the scan/render rim, and colour bleed
# under the transparent corners so rotation/resizing never shows a light or dark fringe.
_cut_old = cutout
def _corner_trim(s):
    a = np.array(s).astype(int); h, w, _ = a.shape
    cs = np.concatenate([a[:6, :6].reshape(-1, 3), a[:6, -6:].reshape(-1, 3), a[-6:, :6].reshape(-1, 3), a[-6:, -6:].reshape(-1, 3)])
    bg = np.median(cs, axis=0); diff = np.abs(a - bg).sum(2) > 60
    rows = np.where(diff.mean(1) > 0.6)[0]; cols = np.where(diff.mean(0) > 0.6)[0]
    return s.crop((cols[0], rows[0], cols[-1] + 1, rows[-1] + 1))

def _card_rgb(pid):
    if str(pid).startswith(("v_", "b_", "m_")):
        return Image.open(os.path.join(D, f"{pid}_hi.jpg")).convert("RGB")   # tight digital scans: rounded mask + inset handle corners
    png = os.path.join(D, "png", f"{pid}.png"); scan = os.path.join(D, f"{pid}_hi.jpg")
    if os.path.exists(png) and not (pid in SCAN_TEXTURE and os.path.exists(scan)):
        p = Image.open(png).convert("RGBA"); bb = p.split()[3].point(lambda v: 255 if v > 128 else 0).getbbox()
        rgb = Image.new("RGB", p.size, (0, 0, 0)); rgb.paste(p.convert("RGB"), mask=p.split()[3]); return rgb.crop(bb)
    s = Image.open(scan).convert("RGB")
    if os.path.exists(png):  # gold MHRs: scan texture, sized to the official card
        bb0 = _floodfill_alpha(s).point(lambda v: 255 if v > 128 else 0).getbbox(); return s.crop(bb0)
    bb0 = _floodfill_alpha(s).point(lambda v: 255 if v > 128 else 0).getbbox()
    return s.crop(bb0)

def cutout(pid, w, radius=0.046, inset=0.007):
    rgb = _card_rgb(pid)
    i = max(1, round(rgb.width * inset)); rgb = rgb.crop((i, i, rgb.width - i, rgb.height - i))
    h = round(rgb.height * w / rgb.width); rgb = rgb.resize((w, h), Image.LANCZOS)
    S = 4; m = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S - 1, h * S - 1), round(radius * w * S), fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    a = np.array(rgb); hole = (np.array(m) < 250).astype(np.uint8) * 255
    a = cv2.inpaint(a, hole, 5, cv2.INPAINT_TELEA)     # fill the corners with card colours (no white/black fringe)
    out = Image.fromarray(a).convert("RGBA"); out.putalpha(m)
    return out
