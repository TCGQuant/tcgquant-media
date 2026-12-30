"""Booster box cutout for TCGplayer's Team Up render: the image has a pale blue inner glow about 16px wide along all four edges,
so the studio white is not white there and a plain whiteness threshold keeps the whole frame.
1. Measure the glow: median background colour at each distance from the image border.
2. Flatten it (add back what the glow removed) in a working copy, so the background is pure white everywhere.
3. Find the outline on the flattened copy with the Dec 28 cutter (cutbox.cut), then put the ORIGINAL colours back."""
import sys, numpy as np, cv2
sys.path.insert(0, "/home/claude/daily/2026-12-28/bb")
import cutbox
from PIL import Image
def cut(path, tmp="/tmp/_flat.png", **kw):
    im = cv2.imread(path); h, w = im.shape[:2]; mn = im.min(2); mx = im.max(2)
    yy, xx = np.mgrid[0:h, 0:w]; d = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    pale = (mn >= 195) & ((mx.astype(int) - mn) <= 60); prof = []
    for k in range(40):
        sel = pale & (d == k); prof.append(np.median(im[sel], axis=0) if sel.sum() > 50 else (prof[-1] if prof else np.array([255., 255, 255])))
    prof = np.array(prof + [np.array([255., 255, 255])]); lift = 255 - prof[np.minimum(d, 40)]
    flat = np.clip(im.astype(np.float64) + lift, 0, 255).astype(np.uint8); P = 14
    cv2.imwrite(tmp, cv2.copyMakeBorder(flat, P, P, P, P, cv2.BORDER_CONSTANT, value=(255, 255, 255)))
    c = cutbox.cut(tmp, 1, **kw); bx = cutbox.LAST["box"]; al = np.array(c)[..., 3]; ox, oy = bx[0] + 5 - P, bx[1] + 3 - P   # cutbox.cut drops 5 columns / 3 rows per side first
    rgb = cv2.cvtColor(im, cv2.COLOR_BGR2RGB); H2, W2 = al.shape; sub = np.zeros((H2, W2, 3), np.uint8)
    ys0, xs0 = max(0, -oy), max(0, -ox); ye = min(H2, h - oy); xe = min(W2, w - ox)
    sub[ys0:ye, xs0:xe] = rgb[oy + ys0:oy + ye, ox + xs0:ox + xe]; al = al.copy(); al[:ys0] = 0; al[ye:] = 0; al[:, :xs0] = 0; al[:, xe:] = 0
    return Image.fromarray(np.dstack([sub, al])), Image.fromarray(sub)
if __name__ == "__main__":
    o, full = cut("/home/claude/daily/2026-12-29/raw/b_181698.jpg"); o.save("/home/claude/daily/2026-12-29/era/box/team-up.png"); full.save("/tmp/tu_full.png"); print(o.size)
