"""Final edge pass for box cutouts (Grayson Dec 16: edges looked sharp/jagged with missing pixels and light fringe).
1) optional: strip white tray-wall wedges hugging the left/right edge inside a y-range
2) solid mask: fill holes + close small notches; smooth outline, refill anti-aliased (4x supersample)
3) pull the outline in 1px and bleed interior colour into the edge band so no light rim survives; soft 1px feather"""
import cv2, numpy as np, sys
def strip_wedges(r, spans, maxrun=40):
    """per span: measure where the white wedge ends on each row, fit ONE straight line through those points (robust),
    and cut everything outside that line, so the new edge is a clean straight box edge, not a ragged row-by-row cut"""
    a = r[..., 3]; rgb = r[..., :3].astype(int)
    W = (rgb.min(2) > 200) & ((rgb.max(2) - rgb.min(2)) < 45)
    for side, y0, y1 in spans:
        pts = []
        for y in range(y0, y1):
            xs = np.where(a[y] > 128)[0]
            if not len(xs): continue
            x = xs[0] if side == 'L' else xs[-1]; d = 1 if side == 'L' else -1; n = 0
            while n < maxrun and W[y, x + d * n]: n += 1
            pts.append((y, x + d * n))
        P = np.array(pts, float); fit = np.polyfit(P[:, 0], P[:, 1], 1)
        for _ in range(3):   # drop outliers, refit
            res = P[:, 1] - np.polyval(fit, P[:, 0]); keep = np.abs(res) < max(2.0, 2 * res.std()); fit = np.polyfit(P[keep, 0], P[keep, 1], 1)
        if side == 'L': fit[1] += 1.0
        else: fit[1] -= 1.0
        for y in range(y0, y1):
            xe = int(round(np.polyval(fit, y)))
            if side == 'L': a[y, :max(xe, 0)] = 0
            else: a[y, xe + 1:] = 0
    return r
def _old_strip(r, spans, maxrun=40):
    a = r[..., 3]; rgb = r[..., :3].astype(int)
    W = (rgb.min(2) > 200) & ((rgb.max(2) - rgb.min(2)) < 45)
    for side, y0, y1 in spans:
        for y in range(y0, y1):
            xs = np.where(a[y] > 128)[0]
            if not len(xs): continue
            if side == 'L':
                x = xs[0]; n = 0
                while n < maxrun and W[y, x + n]: n += 1
                a[y, :x + n + (1 if n else 0)] = 0
            else:
                x = xs[-1]; n = 0
                while n < maxrun and W[y, x - n]: n += 1
                a[y, x - n - (1 if n else 0) + 1:] = 0
    return r
def finish(src, out, spans=()):
    r = cv2.imread(src, cv2.IMREAD_UNCHANGED); h, w = r.shape[:2]
    r = cv2.copyMakeBorder(r, 8, 8, 8, 8, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    if spans: r = strip_wedges(r, [(s, y0 + 8, y1 + 8) for s, y0, y1 in spans])
    m = (r[..., 3] > 128).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea).reshape(-1, 2).astype(np.float32)
    # smooth the outline (circular moving average) to kill 1px stair-steps, keep corners via small window
    k = 3; cc = np.concatenate([c[-k:], c, c[:k]]); sm = np.stack([np.convolve(cc[:, i], np.ones(2 * k + 1) / (2 * k + 1), 'valid') for i in range(2)], 1)
    S = 4; big = np.zeros(((h + 16) * S, (w + 16) * S), np.uint8)
    cv2.fillPoly(big, [np.round(sm * S + S / 2).astype(np.int32)], 255, lineType=cv2.LINE_AA)
    al = cv2.resize(big, (w + 16, h + 16), interpolation=cv2.INTER_AREA)
    al = cv2.erode(al, np.ones((3, 3), np.uint8))                                    # pull in 1px
    al = cv2.GaussianBlur(al, (0, 0), 0.7)
    # colour bleed: edge band takes the colour of the nearest pixel 3px inside
    inner = (cv2.erode((al > 250).astype(np.uint8), np.ones((5, 5), np.uint8)))
    _, lab = cv2.distanceTransformWithLabels(1 - inner, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(inner > 0); idx = np.zeros(lab.max() + 1, np.int64); idx[lab[ys, xs]] = ys * (w + 16) + xs
    flat = r[..., :3].reshape(-1, 3); band = (al > 0) & (inner == 0)
    bl = flat[idx[lab]].reshape(r.shape[0], r.shape[1], 3)
    rgb = r[..., :3].copy(); rgb[band] = bl[band]
    o = np.dstack([rgb, al]); ys, xs = np.where(al > 4)
    cv2.imwrite(out, o[ys.min():ys.max() + 1, xs.min():xs.max() + 1]); return o.shape
if __name__ == '__main__':
    SP = {256141: [('L', 418, 895), ('R', 380, 560)]}
    for p in [256141, 536225, 501257, 476452, 654137, 221313]:
        print(p, finish(f'/tmp/pre_fin_{p}.png', f'cut_{p}.png', SP.get(p, ())))
