"""Removes card text from official card art with the LaMa inpainting model. Only the letters themselves are masked (dark, colourless fill plus its thin
pale outline), so the model fills letter-width gaps from the art around them and the Pokemon's own shapes are left alone.
/home/claude/lamaenv/bin/python lamatext.py <in> <out> x0,y0,x1,y1 [more boxes...]   (boxes = rows/areas that contain text, card pixels)
Needs the venv at /home/claude/lamaenv (torch 2.6 + simple-lama-inpainting; the system torch has no torch.jit.load)."""
import sys, time, numpy as np, cv2
from PIL import Image
def text_mask(img, boxes, vmax=118, smax=100, grow=6):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); S, V = hsv[..., 1], hsv[..., 2]; fill = ((V < vmax) & (S < smax)).astype(np.uint8) * 255; m = np.zeros(img.shape[:2], np.uint8)
    for x0, y0, x1, y1 in boxes: m[y0:y1, x0:x1] = fill[y0:y1, x0:x1]
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)                      # drop specks and big dark areas that are not letters
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 12 or h > 60 or w > 90: m[lab == i] = 0
    return cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1)))
def clean(img_bgr, boxes, **kw):
    import torch; torch.set_num_threads(2)
    from simple_lama_inpainting import SimpleLama
    m = text_mask(img_bgr, boxes, **kw); t = time.time(); out = SimpleLama()(Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)), Image.fromarray(m))
    out = cv2.cvtColor(np.array(out), cv2.COLOR_RGB2BGR)[:img_bgr.shape[0], :img_bgr.shape[1]]; print("lama", round(time.time() - t, 1), "s, masked", round(float((m > 0).mean()) * 100, 1), "%")
    keep = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 1.0)[..., None]; return (img_bgr * (1 - keep) + out * keep).astype(np.uint8), m
if __name__ == "__main__":
    img = cv2.imread(sys.argv[1]); boxes = [tuple(int(v) for v in b.split(",")) for b in sys.argv[3:]]
    if sys.argv[2] == "--mask":
        m = text_mask(img, boxes); v = img.copy(); v[m > 0] = (0, 0, 255); cv2.imwrite("mask_preview.jpg", v); print("masked", round(float((m > 0).mean()) * 100, 1), "%")
    else:
        o, m = clean(img, boxes); cv2.imwrite(sys.argv[2], o)
