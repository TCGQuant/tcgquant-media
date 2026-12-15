import cv2, numpy as np, sys
from hybridcut import mask_at
def hullcut(pid, tight_thr=215, loose_thr=250, min_area=600, shrink=1, out=None):
    """Boxes with white artwork: outline = union of the convex hull of the printed (non-white) box and the convex hull
    of each large white-artwork panel. All edges are straight lines through the real box corners; no halo, no stair-steps."""
    im = cv2.imread(f'src/{pid}.jpg'); h, w = im.shape[:2]
    tight = mask_at(im, tight_thr); loose = mask_at(im, loose_thr)
    diff = cv2.morphologyEx((loose & (1 - tight)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(diff)
    parts = [max(cv2.findContours(tight, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)]
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= min_area:
            parts.append(max(cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea))
    S = 4; big = np.zeros((h * S, w * S), np.uint8)
    for c in parts:
        hu = cv2.convexHull(c).reshape(-1, 2); cv2.fillPoly(big, [(hu * S + S // 2).astype(np.int32)], 255, lineType=cv2.LINE_AA)
    m = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA)
    if shrink: m = cv2.erode(m, np.ones((2 * shrink + 1, 2 * shrink + 1), np.uint8))
    m = cv2.GaussianBlur(m, (3, 3), 0.6)
    rgba = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA); rgba[..., 3] = m
    ys, xs = np.where(m > 8); rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    cv2.imwrite(out or f'cut_{pid}.png', rgba); return len(parts)
if __name__ == '__main__':
    for p in map(int, sys.argv[1:]): print(p, hullcut(p))
