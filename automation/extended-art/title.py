"""Adds the two-line cover title to <name>_art.jpg -> <name>_cover.jpg (placeholder wording from the config). python3 title.py <name>"""
import sys, json, numpy as np
sys.path.insert(0, "/home/claude/sp")
from PIL import Image, ImageDraw, ImageFilter
from race import font
W, H = 1080, 1350; COL = {"w": ((255, 255, 255), (232, 232, 238)), "lava": ((255, 214, 92), (255, 92, 30)), "gold": ((255, 236, 140), (255, 170, 30)), "ice": ((190, 240, 255), (70, 160, 255)), "violet": ((230, 190, 255), (150, 90, 255)), "green": ((190, 255, 190), (40, 200, 120)), "pink": ((255, 200, 230), (255, 90, 170))}
def word(t, size, top, bot):
    f = font("anton", size); bb = f.getbbox(t); w, h = bb[2] - bb[0], bb[3] - bb[1]; m = Image.new("L", (w + 8, h + 8), 0); ImageDraw.Draw(m).text((4 - bb[0], 4 - bb[1]), t, font=f, fill=255)
    gr = np.linspace(0, 1, h + 8)[:, None, None]; col = (np.array(top)[None, None] * (1 - gr) + np.array(bot)[None, None] * gr).repeat(w + 8, 1).astype(np.uint8); im = Image.fromarray(col).convert("RGBA"); im.putalpha(m); return im
def line(img, parts, size, cy, gap):
    ims = [word(t, size, *COL[k]) for t, k in parts]; tw = sum(i.width for i in ims) + gap * (len(ims) - 1); hh = max(i.height for i in ims); row = Image.new("RGBA", (tw, hh), (0, 0, 0, 0)); x = 0
    for i in ims: row.alpha_composite(i, (x, hh - i.height)); x += i.width + gap
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); blk = Image.new("RGBA", row.size, (0, 0, 0, 255)); blk.putalpha(row.getchannel("A")); px, py = (W - tw) // 2, int(cy - hh / 2)
    sh.alpha_composite(blk, (px, py + 7)); sh = sh.filter(ImageFilter.GaussianBlur(9)); base = img.convert("RGBA"); base.alpha_composite(sh); base.alpha_composite(sh); base.alpha_composite(row, (px, py)); return base.convert("RGB")
def fit(parts, size, gap, maxw=984):
    while sum(font("anton", size).getlength(t) for t, _ in parts) + gap * (len(parts) - 1) > maxw: size -= 2
    return size
def cover(name):
    c = json.load(open(name + ".json")); img = Image.open(name + "_art.jpg").convert("RGB"); g = np.zeros((H, W), np.float32); y0 = 960; g[y0:] = (np.clip(np.arange(H - y0) / 240, 0, 1) ** 1.3)[:, None] * 0.78
    img = Image.composite(Image.new("RGB", (W, H), (10, 6, 12)), img, Image.fromarray((g * 255).astype(np.uint8))); p1, p2 = c["title"]
    img = line(img, p1, fit(p1, 150, 24), 1106, 24); img = line(img, p2, fit(p2, 220, 0), 1240, 0); img.save(name + "_cover.jpg", quality=95); print(name, "cover saved")
if __name__ == "__main__": cover(sys.argv[1])
