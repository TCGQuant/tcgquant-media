"""Booster box cutouts for the Dec 28 carousel (v2, after Grayson flagged white edges and a rough Lost Thunder outline).
1. Small official renders are enlarged first (Lanczos), so the outline is traced at the final size and comes out smooth.
2. TIGHT mask: background = anything light (min channel >= 236) connected to the image border. No halo, but it bites into
   white artwork that touches the outline (Lugia on Lost Thunder, lightning on BREAKpoint).
3. LOOSE mask: background = only pure studio white (>= 252). Keeps the white artwork but also a 1-3px light halo.
4. Result = TIGHT + the thick regions that only LOOSE keeps (the bitten artwork). Thin halo strips are dropped.
   No convex hull any more: that filled the real notch between the packs and the box wall with white background.
5. Outline smoothed, pulled in by a few pixels and feathered so no light fringe is left."""
import numpy as np, cv2, os
from PIL import Image
RAW = "/home/claude/daily/2026-12-28/raw/"; OUT = "/home/claude/daily/2026-12-28/bb/box/"
SRC = {"phantom-forces": ("sr_94623.png", 1), "fates-collide": ("pc_fc.png", 1), "breakpoint": ("pc_bp.png", 2), "breakthrough": ("sr_107101.png", 1),
       "lost-thunder": ("t_175509.jpg", 2), "celestial-storm": ("t_170273.jpg", 2), "xy-base": ("sr_91601.png", 1)}
def mask_at(im, thr):
    pad = cv2.copyMakeBorder(im, 6, 6, 6, 6, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    white = (pad.min(2) >= thr).astype(np.uint8); ff = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8); seed = white.copy(); cv2.floodFill(seed, ff, (0, 0), 2)
    fg = (seed != 2)[6:-6, 6:-6].astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg); k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); fg = (lab == k).astype(np.uint8)
    cnts, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = np.zeros_like(fg); cv2.drawContours(m, [max(cnts, key=cv2.contourArea)], -1, 1, -1); return m
LAST = {}
def cut(path, scale=1, tight=236, loose=252, shrink=3, openk=9, nick=0, vx=1.0, keepx=1.0, nbox=None, info=False):
    im = cv2.imread(path); im = im[3:-3, 5:-5]   # drop the outermost rows/columns (capture bleed / JPEG edge)
    if scale != 1: im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_LANCZOS4)
    h, w = im.shape[:2]; f = w / 800.0
    t = mask_at(im, tight); l = mask_at(im, loose); diff = (l & (1 - t)).astype(np.uint8)
    k = max(3, int(round(openk * f)) | 1); diff = cv2.morphologyEx(diff, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(diff); keep = np.zeros_like(diff); kept = 0
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 500 * f * f: keep[lab == i] = 1; kept += 1
    keep = cv2.dilate(keep, np.ones((3, 3), np.uint8)) & l     # reach back to the outline the opening rounded off
    if keepx < 1: keep[:, int(w * keepx):] = 0
    m = ((t | keep) * 255).astype(np.uint8)
    if nick:   # small nicks where pure-white artwork sits right on a straight edge: close them along the edge direction only
        # (a line-shaped closing bridges a nick in an edge but cannot fill the real inside corners of the box outline)
        nv, nh = (nick if isinstance(nick, tuple) else (nick, nick)); nv = max(3, int(round(nv * f)) | 1); nh = max(3, int(round(nh * f)) | 1); n_ = max(nv, nh)
        mp = cv2.copyMakeBorder(m, n_, n_, n_, n_, cv2.BORDER_CONSTANT, value=0)   # pad so the closing cannot stick to the image border
        mv = cv2.morphologyEx(mp, cv2.MORPH_CLOSE, np.ones((nv, 1), np.uint8))[n_:-n_, n_:-n_]; mh = cv2.morphologyEx(mp, cv2.MORPH_CLOSE, np.ones((1, nh), np.uint8))[n_:-n_, n_:-n_]
        if vx < 1: mv[:, int(w * vx):] = cv2.morphologyEx(mp, cv2.MORPH_CLOSE, np.ones((nh, 1), np.uint8))[n_:-n_, n_:-n_][:, int(w * vx):]   # long vertical bridge only on the left part
        add = mv | mh
        if nbox:   # only close nicks inside this (x0, y0, x1, y1) fraction box
            lim = np.zeros_like(add); lim[int(h * nbox[1]):int(h * nbox[3]), int(w * nbox[0]):int(w * nbox[2])] = 255; add = add & lim
        m = m | add
    s = 1.6 * f; m = cv2.GaussianBlur(m, (0, 0), s); m = ((m > 127) * 255).astype(np.uint8)          # smooth the stair-steps
    e = max(1, int(round(shrink * f))); m = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1, 2 * e + 1))); m = cv2.GaussianBlur(m, (0, 0), 0.8 * f)
    rgba = cv2.cvtColor(im, cv2.COLOR_BGR2RGBA); rgba[..., 3] = m; ys, xs = np.where(m > 8)
    LAST.update(rgb=rgba[..., :3].copy(), box=(xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    o = Image.fromarray(rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    return (o, kept) if info else o
# per-box settings. nick = (along vertical edges, along horizontal edges) in px at 800 wide; vx = long vertical bridging only left of this fraction
OPT = {"lost-thunder": dict(nick=45), "fates-collide": dict(nick=45, nbox=(0.55, 0.0, 1.0, 0.24)),
       "breakpoint": dict(nick=(170, 25), vx=0.45, keepx=0.5), "breakthrough": dict(nick=(150, 21), vx=0.45, nbox=(0, 0.29, 1, 1)),
       "phantom-forces": dict(nick=(80, 3), nbox=(0, 0.3, 0.08, 0.8)), "celestial-storm": dict(nick=(3, 31), nbox=(0.6, 0.93, 1, 1)),
       "xy-base": dict(loose=236, nick=(80, 3), nbox=(0, 0.5, 0.1, 0.85))}   # XY Base: the render has a faint floor shadow that must not be restored
# nbox = only close nicks inside this (x0, y0, x1, y1) fraction of the image, so real inside corners elsewhere stay open
if __name__ == "__main__":
    for k, (fn, sc) in SRC.items():
        o, kept = cut(RAW + fn, sc, info=True, **OPT.get(k, {}))
        if o.width != 800: s = 800 / o.width; o = o.resize((800, round(o.height * s)), Image.LANCZOS)
        o.save(OUT + k + ".png"); print(k, o.size, "white-art regions restored:", kept)
    Image.open("/home/claude/tcgquant-media/library/sealed/evolutions-bb.png").save(OUT + "evolutions.png")
