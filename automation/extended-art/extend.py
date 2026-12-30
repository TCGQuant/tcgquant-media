"""Extended-artwork builder (Dec 30). Official card art stays untouched for the Pokemon itself; Canva paints new scenery around it.
  python3 extend.py ref <name>     -> <name>_ref.jpg: the art band on a 4:5 canvas with the Pokemon painted out (scenery only), for Canva to extend
  python3 extend.py art <name>     -> <name>_art.jpg: stitched Canva scenery lined up with the band, official Pokemon (+ soft halo) placed back on top
Each piece has a config <name>.json: card (image path), crop [x0,y0,x1,y1] = clean part of the art, poly = rough outline of the Pokemon in card pixels,
bw/bx/by = band width and position on the 1080x1350 canvas, halo, and after the browser capture: tiles [a,b], vw, css_h, shift."""
import sys, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
W, H = 1080, 1350
def load(name):
    c = json.load(open(name + ".json")); x0, y0, x1, y1 = c["crop"]; c["s"] = c["bw"] / (x1 - x0); c["bh"] = round((y1 - y0) * c["s"]); return c
def band_of(c):
    x0, y0, x1, y1 = c["crop"]; return Image.open(c["card"]).convert("RGB").crop((x0, y0, x1, y1)).resize((c["bw"], c["bh"]), Image.LANCZOS)
def pmask(c, grow):
    x0, y0 = c["crop"][:2]; m = Image.new("L", (c["bw"], c["bh"]), 0); d = ImageDraw.Draw(m)
    for poly in (c["poly"] if isinstance(c["poly"][0][0], list) else [c["poly"]]): d.polygon([((x - x0) * c["s"], (y - y0) * c["s"]) for x, y in poly], fill=255)
    return m.filter(ImageFilter.MaxFilter(2 * (grow // 2) + 1)) if grow > 1 else m
def ref(name):
    c = load(name); band = band_of(c); m = pmask(c, 25)
    f = cv2.inpaint(cv2.cvtColor(np.array(band), cv2.COLOR_RGB2BGR), np.array(m), 9, cv2.INPAINT_TELEA); f = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    f = Image.composite(f.filter(ImageFilter.GaussianBlur(22)), f, m.filter(ImageFilter.GaussianBlur(15)))
    out = Image.new("RGB", (W, H), (236, 236, 236)); out.paste(f, (c["bx"], c["by"])); out.save(name + "_ref.jpg", quality=95); print(name, "band", c["bw"], c["bh"], "at", c["bx"], c["by"])
def art(name):
    c = load(name); BW, BH, BX, BY = c["bw"], c["bh"], c["bx"], c["by"]; halo = c.get("halo", 30)
    t1 = np.array(Image.open(c["tiles"][0]).convert("RGB")).astype(np.float32); t2 = np.array(Image.open(c["tiles"][1]).convert("RGB")).astype(np.float32)
    th, tw = t1.shape[:2]; K = tw / c["vw"]; ih = int(c["css_h"] * K); o = int(round(c["shift"] * K)); full = np.zeros((ih, tw, 3), np.float32); full[:th] = t1; ov = th - o
    a = np.linspace(0, 1, ov)[:, None, None]; full[o:th] = t1[o:th] * (1 - a) + t2[:ov] * a; full[th:ih] = t2[ov:ov + ih - th]
    gen = Image.fromarray(full.clip(0, 255).astype(np.uint8)); gen.save(name + "_scenery.jpg", quality=95); bg = gen.resize((W, H), Image.LANCZOS)
    r = cv2.cvtColor(np.array(Image.open(name + "_ref.jpg").convert("RGB")), cv2.COLOR_RGB2GRAY); g = cv2.cvtColor(np.array(bg), cv2.COLOR_RGB2GRAY)
    mask = np.zeros((H, W), np.uint8); mask[BY + 6:BY + BH - 6, BX + 6:BX + BW - 6] = 255; warp = np.eye(2, 3, dtype=np.float32); sm = 4
    try:
        cc, warp = cv2.findTransformECC(cv2.GaussianBlur(cv2.resize(r, (W // sm, H // sm)), (0, 0), 3), cv2.GaussianBlur(cv2.resize(g, (W // sm, H // sm)), (0, 0), 3), warp, cv2.MOTION_AFFINE,
                                        (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 400, 1e-6), cv2.resize(mask, (W // sm, H // sm)), 5)
        warp[:, 2] *= sm; print("ecc", round(cc, 3), warp.round(3).tolist())
        if cc < 0.6 or abs(warp[0, 0] - 1) > 0.12 or abs(warp[1, 1] - 1) > 0.12: print("WARNING: weak alignment, check the joins")
    except Exception as e: print("ecc failed", e)
    bg = Image.fromarray(cv2.warpAffine(np.array(bg), warp, (W, H), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT))
    band = band_of(c).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2)); band = ImageEnhance.Contrast(ImageEnhance.Color(band).enhance(c.get("color", 1.25))).enhance(1.08)
    al = np.array(pmask(c, halo).filter(ImageFilter.GaussianBlur(halo * 0.55))).astype(np.float32) / 255
    yy = np.arange(BH, dtype=np.float32)[:, None]; xx = np.arange(BW, dtype=np.float32)[None, :]; e = lambda t: t * t * (3 - 2 * t); ft, fb, fl, fr = c.get("feather", [30, 22, 30, 14])
    al = al * e(np.clip(yy / ft, 0, 1)) * e(np.clip((BH - yy) / fb, 0, 1)) * e(np.clip(xx / fl, 0, 1)) * e(np.clip((BW - xx) / fr, 0, 1))
    out = np.array(bg).astype(np.float32); out[BY:BY + BH, BX:BX + BW] = out[BY:BY + BH, BX:BX + BW] * (1 - al[..., None]) + np.array(band).astype(np.float32) * al[..., None]
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(name + "_art.jpg", quality=95); print(name, "art saved")
if __name__ == "__main__": {"ref": ref, "art": art}[sys.argv[1]](sys.argv[2])
