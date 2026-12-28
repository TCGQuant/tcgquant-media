"""Card cutouts. The whole card is kept: the only thing removed is the scan background outside the card's rounded corners.
No colour-based removal (Sun & Moon era cards have white/silver borders that look like scan background), so the mask is purely
geometric: a rounded rectangle on the scan edge, with the corner radius measured from the scan's own corners."""
import numpy as np
from PIL import Image, ImageDraw
def _bgkind(p):
    r, g, b = int(p[0]), int(p[1]), int(p[2])
    if r > 185 and b > 170 and g < 150 and r - g > 60: return "mag"
    if min(r, g, b) > 226: return "white"
    return None
def _is(kind, p):
    r, g, b = int(p[0]), int(p[1]), int(p[2])
    return (r > 170 and b > 150 and g < 165 and r - g > 45) if kind == "mag" else min(r, g, b) > 222
def is_capture(a):
    """Screenshots taken on a magenta page keep a 2-3 px pink JPEG fringe on the outer edge."""
    a = a.astype(np.int16); h, w = a.shape[:2]; n = 0
    for outer, inner in ((a[h // 4:3 * h // 4, 0], a[h // 4:3 * h // 4, 7]), (a[h // 4:3 * h // 4, w - 1], a[h // 4:3 * h // 4, w - 8]), (a[0, w // 4:3 * w // 4], a[7, w // 4:3 * w // 4]), (a[h - 1, w // 4:3 * w // 4], a[h - 8, w // 4:3 * w // 4])):
        o, i = outer.mean(axis=0), inner.mean(axis=0)
        if (o[2] - o[1]) - (i[2] - i[1]) > 14 and (o[0] - o[1]) - (i[0] - i[1]) > -4: n += 1
    return n >= 2
def measure(a, start=0):
    """Corner radius in px (None if the scan has square corners), and the background kind."""
    h, w = a.shape[:2]; ds = []; kinds = []
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        x0, y0 = (0 if sx > 0 else w - 1), (0 if sy > 0 else h - 1); k = _bgkind(a[y0 + sy * (start + 1), x0 + sx * (start + 1)])
        if not k: continue
        d = start + 1
        while d < w * 0.08 and _is(k, a[y0 + sy * d, x0 + sx * d]): d += 1
        kinds.append(k)
        if 0.008 * w <= d <= 0.028 * w: ds.append(d)
    if not kinds: return None, None
    kind = max(set(kinds), key=kinds.count)
    return (float(np.median(ds)) / 0.4142 if ds else 0.032 * w), kind
def _ring_is_dark(a):
    """True when the card's border is clearly not white all the way round (so white touching the scan edge can only be background)."""
    h, w = a.shape[:2]; mn = a.min(axis=2).astype(np.int16); c = int(0.07 * w)
    ring = np.concatenate([mn[3:7, c:w - c].ravel(), mn[h - 7:h - 3, c:w - c].ravel(), mn[c:h - c, 3:7].ravel(), mn[c:h - c, w - 7:w - 3].ravel()])
    return (ring > 222).mean() < 0.01, float(np.median(ring))
def _outside(a, kind, border):
    """Background connected to the scan's outer edge (only used when it cannot be confused with the card's own border)."""
    import cv2
    h, w = a.shape[:2]; A = a.astype(np.int16); r, g, b = A[..., 0], A[..., 1], A[..., 2]
    if kind == "mag": cand = (r > 165) & (b > 140) & (g < 170) & (r - g > 40) & (b - g > 25)
    else: cand = np.minimum(np.minimum(r, g), b) > max(200, border + 0.45 * (255 - border))
    pad = np.pad(cand.astype(np.uint8), 1, constant_values=1); n, lab = cv2.connectedComponents(pad, connectivity=4)
    bg = (lab == lab[0, 0])[1:-1, 1:-1].astype(np.uint8) * 255
    # Dec 27: only the four corner zones can hold scan background once the scan is cropped to the card, so the removal is limited to them.
    # (Manga-panel One Piece cards have white art running to the card edge; an unrestricted fill ate into the card.)
    k = int(0.085 * w); z = np.zeros_like(bg)
    for (a0, a1, b0, b1) in ((0, k, 0, k), (0, k, w - k, w), (h - k, h, 0, k), (h - k, h, w - k, w)): z[a0:a1, b0:b1] = bg[a0:a1, b0:b1]
    return cv2.dilate(z, np.ones((3, 3), np.uint8))
def cutout(path, w=None, info=False, exact=False):
    import cv2
    im = Image.open(path).convert("RGB"); a = np.array(im); h, wd = a.shape[:2]
    cap = is_capture(a); r, kind = measure(a, 3 if cap else 0)
    ins = 3.0 if cap else 1.0                       # only the 1-3 px of JPEG fringe at the scan edge
    if r is None: r = 0.034 * wd                    # square-cornered scan: give it a card corner
    else: r = r + 1.5
    S = 4; m = Image.new("L", (wd * S, h * S), 0)
    ImageDraw.Draw(m).rounded_rectangle((ins * S, ins * S, (wd - ins) * S - 1, (h - ins) * S - 1), r * S, fill=255)
    al = np.array(m.resize((wd, h), Image.LANCZOS)); flood = False
    dark, border = _ring_is_dark(a)
    if exact and kind == "white":   # caller has checked the card's border is not white (e.g. silver-bordered SV cards whose scan keeps a white margin)
        dark = True; border = min(border, 180)
    if kind == "mag" or (kind == "white" and dark):  # exact: follow the card's real outline, nothing of the scan background left
        bg = _outside(a, kind, border); al = np.minimum(al, 255 - cv2.GaussianBlur(bg, (0, 0), 0.7)); flood = True
    out = im.convert("RGBA"); out.putalpha(Image.fromarray(al.astype(np.uint8)))
    if w: out = out.resize((w, round(w * out.height / out.width)), Image.LANCZOS)
    return (out, r / wd, (kind, cap, flood)) if info else out
