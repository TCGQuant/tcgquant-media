"""Fills marked areas of an image from their surroundings with the LaMa inpainting model (removes an unwanted detail from generated scenery, or a card icon from official art).
/home/claude/lamaenv/bin/python lamafill.py <in> <out> <shape> [<shape>...]   shapes: box:x0,y0,x1,y1   circle:x,y,r   poly:x,y,x,y,...   (image pixels)"""
import sys, time, numpy as np, cv2
from PIL import Image
def mask_of(shape_args, h, w):
    m = np.zeros((h, w), np.uint8)
    for a in shape_args:
        k, v = a.split(":"); v = [int(float(t)) for t in v.split(",")]
        if k == "box": m[v[1]:v[3], v[0]:v[2]] = 255
        elif k == "circle": cv2.circle(m, (v[0], v[1]), v[2], 255, -1)
        elif k == "poly": cv2.fillPoly(m, [np.array(v, np.int32).reshape(-1, 2)], 255)
    return m
if __name__ == "__main__":
    import torch; torch.set_num_threads(2)
    from simple_lama_inpainting import SimpleLama
    im = Image.open(sys.argv[1]).convert("RGB"); m = mask_of(sys.argv[3:], im.height, im.width); t = time.time()
    out = SimpleLama()(im, Image.fromarray(m)).crop((0, 0, im.width, im.height)); keep = Image.fromarray(m).filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(1.5))
    Image.composite(out, im, keep).save(sys.argv[2]); print("lama", round(time.time() - t, 1), "s, masked", round(float((m > 0).mean()) * 100, 1), "%")
