import numpy as np, cv2
from PIL import Image
def box_cutout(path, tol=22, erode=3):
    im = Image.open(path).convert("RGB"); a = np.array(im).astype(np.int16)
    h, w = a.shape[:2]
    white = (np.abs(a - 255).max(axis=2) <= tol).astype(np.uint8)
    # connected white regions touching the border = background
    n, lab = cv2.connectedComponents(white, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    alpha = (~bg).astype(np.uint8) * 255
    # remove light halo: erode, then soften
    alpha = cv2.erode(alpha, np.ones((3, 3), np.uint8), iterations=erode)
    # fill small holes inside the object
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0)
    out = im.convert("RGBA"); out.putalpha(Image.fromarray(alpha))
    return out.crop(out.getbbox())
if __name__ == "__main__":
    for k in ["brs", "base", "lo", "fs", "es"]:
        box_cutout(f"img/{k}.jpg").save(f"img/{k}.png")
