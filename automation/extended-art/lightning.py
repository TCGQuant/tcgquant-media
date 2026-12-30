"""Makes existing purple lightning stand out more: finds bright violet strokes in the sky and adds a soft glow plus a brighter core. python3 lightning.py <name> [strength]"""
import sys, numpy as np, cv2
name = sys.argv[1]; k = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
img = cv2.imread(name + "_art.jpg").astype(np.float32); hsv = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2HSV); h, s, v = [hsv[..., i].astype(np.float32) for i in range(3)]
m = ((h > 128) & (h < 165) & (v > 150) & (s > 40) & (s < 215)).astype(np.float32); m[212:] = 0; m[:, :520] = 0       # violet, bright, upper sky where the bolts are
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); thin = m - cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); thin = np.clip(thin, 0, 1)   # keep thin strokes, drop broad cloud highlights
core = cv2.GaussianBlur(cv2.dilate(thin, np.ones((2, 2), np.uint8)), (0, 0), 1.0); g1 = cv2.GaussianBlur(thin, (0, 0), 7); g2 = cv2.GaussianBlur(thin, (0, 0), 24)
violet = np.array([255, 120, 205], np.float32); white = np.array([255, 235, 250], np.float32)   # BGR
out = img + k * (g1[..., None] * violet * 0.9 + g2[..., None] * violet * 1.5) ; a = np.clip(core * 0.6 * k, 0, 1)[..., None]; out = out * (1 - a) + white * a
cv2.imwrite(name + "_art.jpg", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print("lightning px", int(thin.sum()))
