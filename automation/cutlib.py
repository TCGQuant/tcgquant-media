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

# ---- Dec 28: purely geometric card cut (no colour-based removal at all, so nothing inside the card can ever be eaten) ----
def _edges(mn, lim, rgb=None):
    """How many outer columns/rows on each side are scan background or its blended fringe: a line counts as background when its
    median colour is closer to white than to the card's own border colour (0 when the border itself is near-white and can't be told apart)."""
    h, w = mn.shape; out = []
    a = rgb.astype(np.float32) if rgb is not None else np.repeat(mn[..., None], 3, axis=2).astype(np.float32)
    for prof in (lambda i: a[int(.2 * h):int(.8 * h), i], lambda i: a[int(.2 * h):int(.8 * h), w - 1 - i], lambda i: a[i, int(.2 * w):int(.8 * w)], lambda i: a[h - 1 - i, int(.2 * w):int(.8 * w)]):
        p = [np.median(prof(i), axis=0) for i in range(lim + 8)]; ref = np.median(np.array(p[lim:lim + 8]), axis=0); e = 0
        if np.linalg.norm(255 - ref) > 58:
            while e < lim and np.linalg.norm(255 - p[e]) < np.linalg.norm(ref - p[e]): e += 1
            if e == lim: e = 0
        out.append(e)
    return out   # left, right, top, bottom
def _fit_radius(mn, box, rgb=None):
    """Corner radius that best separates white scan background from the card, fitted per corner; median of the four.
    A pixel is background when it is closer to white than to the card's border colour (so a pale blend of white and a bright
    yellow or rainbow border still counts as background); near-white borders fall back to a plain whiteness test."""
    x0, y0, x1, y1 = box; w = x1 - x0; K = int(0.075 * w); best = []
    yy, xx = np.mgrid[0:K, 0:K] + 0.5
    ref = None
    if rgb is not None:
        c = rgb[y0:y1, x0:x1].astype(np.float32); t = max(3, int(0.006 * w)); m = int(0.2 * w)
        ring = np.concatenate([c[2:2 + t, m:-m].reshape(-1, 3), c[-2 - t:-2, m:-m].reshape(-1, 3), c[m:-m, 2:2 + t].reshape(-1, 3), c[m:-m, -2 - t:-2].reshape(-1, 3)])
        ref = np.median(ring, axis=0)
        if np.linalg.norm(255 - ref) < 90: ref = None
    for fx, fy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        sl = (slice(y1 - K, y1) if fy else slice(y0, y0 + K), slice(x1 - K, x1) if fx else slice(x0, x0 + K))
        z = mn[sl]; q = rgb[sl].astype(np.float32) if ref is not None else None
        if fx: z = z[:, ::-1]; q = q[:, ::-1] if q is not None else None
        if fy: z = z[::-1, :]; q = q[::-1, :] if q is not None else None
        if q is not None:
            white = np.linalg.norm(255 - q, axis=2) < np.linalg.norm(q - ref, axis=2); dark = ~white
        else:
            white = z > 236; dark = z < 215
        costs = []; rs = np.arange(0.028 * w, 0.062 * w, 0.25)
        for r in rs:
            out = ((xx < r) & (yy < r) & ((xx - r) ** 2 + (yy - r) ** 2 > r * r))
            costs.append((white & ~out & (xx < r) & (yy < r) & ((xx - r) ** 2 + (yy - r) ** 2 > (r - 3) ** 2)).sum() + (dark & out).sum() + (~white & out).sum() * 0.5 + (white & ~out & (xx + yy < 0.45 * r)).sum())
        j = int(np.argmin(costs))
        if white[:3, :3].mean() > 0.6 and 6 < j < len(rs) - 7: best.append(float(rs[j]))   # corner shows scan background and the fit is not pinned to the search limits (white art in the corner)
    return (float(np.median(best)) if best else 0.045 * w), best
def cutcard(path, w=None, info=False, ins=0.75):
    """Rounded-rectangle mask placed on the card's measured edges with its measured corner radius. Nothing else is removed."""
    im = Image.open(path).convert("RGB"); a = np.array(im); h, wd = a.shape[:2]; mn = a.min(axis=2).astype(np.int16)
    l, r_, t, b = _edges(mn, max(4, int(round(0.009 * wd))), a); box = (l, t, wd - r_, h - b)
    rad, per = _fit_radius(mn, box, a)
    S = 4; m = Image.new("L", (wd * S, h * S), 0)
    ImageDraw.Draw(m).rounded_rectangle(((box[0] + ins) * S, (box[1] + ins) * S, (box[2] - ins) * S - 1, (box[3] - ins) * S - 1), (rad + 0.5) * S, fill=255)
    out = im.convert("RGBA"); out.putalpha(m.resize((wd, h), Image.LANCZOS))
    out = out.crop(box)
    if w: out = out.resize((w, round(w * out.height / out.width)), Image.LANCZOS)
    return (out, dict(edges=(l, r_, t, b), radius=round(rad / (box[2] - box[0]), 4), per=[round(x / (box[2] - box[0]), 4) for x in per])) if info else out
