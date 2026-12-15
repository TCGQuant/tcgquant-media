import cv2, numpy as np, sys
def mask_at(im, thr):
    pad = cv2.copyMakeBorder(im, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    white = (pad.min(2) >= thr).astype(np.uint8)
    ff = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8); seed = white.copy(); cv2.floodFill(seed, ff, (0, 0), 2)
    fg = (seed != 2)[4:-4, 4:-4].astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg); k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); fg = (lab == k).astype(np.uint8)
    cnts, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = np.zeros_like(fg); cv2.drawContours(out, [max(cnts, key=cv2.contourArea)], -1, 1, -1); return out
def hybrid(pid, tight_thr=215, loose_thr=254, min_area=600, shrink=2, out=None):
    """tight mask (real printed edges, no halo) + only the large white-artwork regions the tight mask misses
    (taken from the straight-edged convex hull of the loose mask). Thin halo strips along the outline are dropped."""
    im = cv2.imread(f'src/{pid}.jpg'); h, w = im.shape[:2]
    tight = mask_at(im, tight_thr); loose = mask_at(im, loose_thr)
    diff = (loose & (1 - tight)).astype(np.uint8)          # non-pure-white pixels the tight mask missed
    diff = cv2.morphologyEx(diff, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))   # halo rims are 1-3px: gone; white panels stay
    n, lab, st, _ = cv2.connectedComponentsWithStats(diff)
    keep = np.zeros_like(diff)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= min_area: keep[lab == i] = 1
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    m = ((tight | keep) * 255).astype(np.uint8)
    cnts, _ = cv2.findContours((m > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    poly = cv2.approxPolyDP(max(cnts, key=cv2.contourArea), 2.2, True).reshape(-1, 2)   # straight product edges, no stair-steps
    S = 4; big = np.zeros((h * S, w * S), np.uint8); cv2.fillPoly(big, [(poly * S + S // 2).astype(np.int32)], 255, lineType=cv2.LINE_AA)
    m2 = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA)
    m2 = cv2.erode(m2, np.ones((2 * shrink + 1, 2 * shrink + 1), np.uint8)); m2 = cv2.GaussianBlur(m2, (3, 3), 0.6)
    rgba = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA); rgba[..., 3] = m2
    ys, xs = np.where(m2 > 8); rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imwrite(out or f'cut_{pid}.png', rgba)
if __name__ == '__main__':
    for p in map(int, sys.argv[1:]): hybrid(p)
