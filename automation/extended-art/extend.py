"""Extended-artwork builder (Dec 30, v2). The Pokemon always comes straight from the official card image; Canva only paints scenery.
  python3 extend.py ref <name>   -> <name>_ref.jpg  : clean art band on a 4:5 canvas; the Pokemon, any card text/icons and the margins are blank grey for Canva to paint
  python3 extend.py art <name>   -> <name>_art.jpg  : stitched Canva scenery lined up with the band + the official Pokemon (soft halo) on top
  python3 extend.py check <name> -> <name>_check.jpg: the card with crop, outlines and boxes drawn on it
Config <name>.json: card, crop [x0,y0,x1,y1] (clean art), poly (one outline or a list, card pixels), erase (boxes of card text / icons / other creatures to blank),
detext (boxes where thin card text crosses the Pokemon and is filled from the surrounding art), bw/bx/by (band width and position on 1080x1350), halo, feather [top,bottom,left,right];
bottom (canvas y of the band's lower edge, instead of by), color / contrast (band tweak), bgcolor, noalign (true = trust bw/bx/by, skip the automatic line-up),
wipeboxes [x0,y0,x1,y1] and blurboxes [x0,y0,x1,y1,sigma] (canvas pixels: remove / soften a generated detail), disk {c, r, ring, sample, rows} (complete a round prop under the art);
bg (canvas-sized scenery cleaned beforehand with lamafill.py, used instead of the tiles), props [{src, scale, at, clip, feathers, opacity, mode}] (an official background element such as a screen,
placed on its own behind the Pokemon); after the browser capture: tiles [a,b], vw, css_h, shift. "card" paths in the configs point at the build machine: change them to wherever the card scans are."""
import sys, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
W, H = 1080, 1350; GREY = (236, 236, 236)
def load(name):
    c = json.load(open(name + ".json")); x0, y0, x1, y1 = c["crop"]; c["s"] = c["bw"] / (x1 - x0); c["bh"] = round((y1 - y0) * c["s"]); c.setdefault("bx", (W - c["bw"]) // 2)
    if "bottom" in c: c["by"] = c["bottom"] - c["bh"]
    c["polys"] = c["poly"] if isinstance(c["poly"][0][0], list) else [c["poly"]]; return c
def card_of(c):
    im = Image.open(c["card"]).convert("RGB")
    if c.get("detext"):
        from detext import detext
        o, _ = detext(cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR), [tuple(b) for b in c["detext"]]); im = Image.fromarray(cv2.cvtColor(o, cv2.COLOR_BGR2RGB))
    return im
def band_of(c): return card_of(c).crop(tuple(c["crop"])).resize((c["bw"], c["bh"]), Image.LANCZOS)
def pmask(c, grow):
    x0, y0 = c["crop"][:2]; m = Image.new("L", (c["bw"], c["bh"]), 0); d = ImageDraw.Draw(m)
    for poly in c["polys"]: d.polygon([((x - x0) * c["s"], (y - y0) * c["s"]) for x, y in poly], fill=255)
    return m.filter(ImageFilter.MaxFilter(2 * (grow // 2) + 1)) if grow > 1 else m
def emask(c, pad=0):
    x0, y0 = c["crop"][:2]; m = Image.new("L", (c["bw"], c["bh"]), 0); d = ImageDraw.Draw(m)
    for a, b, e, f in c.get("erase", []): d.rectangle(((a - x0) * c["s"] - pad, (b - y0) * c["s"] - pad, (e - x0) * c["s"] + pad, (f - y0) * c["s"] + pad), fill=255)
    return m
def ref(name):
    c = load(name); band = band_of(c); hole = Image.fromarray(np.maximum(np.array(pmask(c, 21)), np.array(emask(c, 4))))
    band = Image.composite(Image.new("RGB", band.size, GREY), band, hole); out = Image.new("RGB", (W, H), GREY); out.paste(band, (c["bx"], c["by"])); out.save(name + "_ref.jpg", quality=95)
    print(name, "band", c["bw"], c["bh"], "at", c["bx"], c["by"], "to", c["by"] + c["bh"])
def check(name):
    c = load(name); im = card_of(c).convert("RGB"); d = ImageDraw.Draw(im, "RGBA"); d.rectangle(tuple(c["crop"]), outline=(0, 255, 0, 255), width=3)
    for p in c["polys"]: d.polygon([tuple(q) for q in p], outline=(255, 255, 0, 255), fill=(255, 255, 0, 50))
    for b in c.get("erase", []): d.rectangle(tuple(b), outline=(255, 0, 0, 255), fill=(255, 0, 0, 70), width=2)
    for b in c.get("detext", []): d.rectangle(tuple(b), outline=(0, 160, 255, 255), width=2)
    im.save(name + "_check.jpg", quality=88)
def art(name):
    c = load(name); BW, BH, BX, BY = c["bw"], c["bh"], c["bx"], c["by"]; halo = c.get("halo", 30)
    t1 = np.array(Image.open(c["tiles"][0]).convert("RGB")).astype(np.float32); t2 = np.array(Image.open(c["tiles"][1]).convert("RGB")).astype(np.float32)
    th, tw = t1.shape[:2]; K = tw / c["vw"]; ih = int(c["css_h"] * K); o = int(round(c["shift"] * K)); full = np.zeros((ih, tw, 3), np.float32); full[:th] = t1; ov = th - o
    a = np.linspace(0, 1, ov)[:, None, None]; full[o:th] = t1[o:th] * (1 - a) + t2[:ov] * a; full[th:ih] = t2[ov:ov + ih - th]
    gen = Image.fromarray(full.clip(0, 255).astype(np.uint8)); gen.save(name + "_scenery.jpg", quality=95); bg = gen.resize((W, H), Image.LANCZOS)
    r = cv2.cvtColor(np.array(Image.open(name + "_ref.jpg").convert("RGB")), cv2.COLOR_RGB2GRAY); g = cv2.cvtColor(np.array(bg), cv2.COLOR_RGB2GRAY)
    hole = np.maximum(np.array(pmask(c, 31)), np.array(emask(c, 10))); mask = np.zeros((H, W), np.uint8); mask[BY + 6:BY + BH - 6, BX + 6:BX + BW - 6] = 255 - hole[6:BH - 6, 6:BW - 6]
    warp = np.eye(2, 3, dtype=np.float32); sm = 4; ok = False
    if c.get("noalign"): print(name, "placed by hand against the generated scene (no automatic alignment)")
    elif mask.mean() > 255 * 0.04:
        try:
            cc, wp = cv2.findTransformECC(cv2.GaussianBlur(cv2.resize(r, (W // sm, H // sm)), (0, 0), 3), cv2.GaussianBlur(cv2.resize(g, (W // sm, H // sm)), (0, 0), 3), warp.copy(), cv2.MOTION_AFFINE,
                                          (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 400, 1e-6), cv2.resize(mask, (W // sm, H // sm)), 5)
            wp[:, 2] *= sm; ok = cc > 0.55 and abs(wp[0, 0] - 1) < 0.12 and abs(wp[1, 1] - 1) < 0.12 and abs(wp[0, 2]) < 90 and abs(wp[1, 2]) < 90
            print(name, "ecc", round(cc, 3), wp.round(3).tolist(), "used" if ok else "REJECTED")
            if ok: warp = wp
        except Exception as e: print(name, "ecc failed", e)
    else: print(name, "too little scenery in the band to align on; using the scenery as generated")
    bg = Image.fromarray(cv2.warpAffine(np.array(bg), warp, (W, H), flags=cv2.INTER_LANCZOS4 + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT))
    if c.get("bg"): bg = Image.open(c["bg"]).convert("RGB").resize((W, H), Image.LANCZOS)   # scenery cleaned up beforehand (lamafill.py), already canvas-sized
    bg = ImageEnhance.Color(bg).enhance(c.get("bgcolor", 1.0))
    for x0, y0, x1, y1 in c.get("wipeboxes", []):                # remove a small generated detail by filling it from its surroundings (canvas pixels)
        m = np.zeros((H, W), np.uint8); m[y0:y1, x0:x1] = 255; bg = Image.fromarray(cv2.cvtColor(cv2.inpaint(cv2.cvtColor(np.array(bg), cv2.COLOR_RGB2BGR), m, 7, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB))
    for x0, y0, x1, y1, sg in c.get("blurboxes", []):          # soften a generated detail (canvas pixels)
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle((x0, y0, x1, y1), 30, fill=255); bg = Image.composite(bg.filter(ImageFilter.GaussianBlur(sg)), bg, m.filter(ImageFilter.GaussianBlur(14)))
    band = band_of(c).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2)); band = ImageEnhance.Contrast(ImageEnhance.Color(band).enhance(c.get("color", 1.2))).enhance(c.get("contrast", 1.06))
    al = np.array(pmask(c, halo).filter(ImageFilter.GaussianBlur(halo * 0.55))).astype(np.float32) / 255
    al = al * (1 - np.array(emask(c, 6).filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255)
    yy = np.arange(BH, dtype=np.float32)[:, None]; xx = np.arange(BW, dtype=np.float32)[None, :]; e = lambda t: t * t * (3 - 2 * t); ft, fb, fl, fr = c.get("feather", [30, 24, 24, 24])
    al = al * e(np.clip(yy / ft, 0, 1)) * e(np.clip((BH - yy) / fb, 0, 1)) * e(np.clip(xx / fl, 0, 1)) * e(np.clip((BW - xx) / fr, 0, 1))
    if c.get("disk"):                                           # complete a plain round prop (e.g. a bubble) where the card's frame cuts it off: flat fill + outline ring, drawn under the official art
        dk = c["disk"]; x0c, y0c = c["crop"][:2]; cx = BX + (dk["c"][0] - x0c) * c["s"]; cy = BY + (dk["c"][1] - y0c) * c["s"]; R = dk["r"] * c["s"]; rw = dk.get("ring", 6) * c["s"]
        px0, py0, px1, py1 = dk["sample"]; fill = tuple(int(v) for v in np.median(np.array(card_of(c).crop((px0, py0, px1, py1))).reshape(-1, 3), axis=0)); S2 = 3
        lay = Image.new("RGBA", (W * S2, H * S2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.ellipse(((cx - R) * S2, (cy - R) * S2, (cx + R) * S2, (cy + R) * S2), fill=tuple(dk.get("ringcol", [250, 253, 255])) + (255,))
        d.ellipse(((cx - R + rw) * S2, (cy - R + rw) * S2, (cx + R - rw) * S2, (cy + R - rw) * S2), fill=fill + (255,)); lay = lay.resize((W, H), Image.LANCZOS)
        cut = np.zeros((H, W), np.float32); cut[:BY + dk.get("rows", 44)] = 1; cut = cv2.GaussianBlur(cut, (0, 0), 3); la = np.array(lay).astype(np.float32); la[..., 3] *= cut
        bgi = bg.convert("RGBA"); bgi.alpha_composite(Image.fromarray(la.astype(np.uint8))); bg = bgi.convert("RGB")
    for p in c.get("props", []):                                 # an official background element (e.g. a screen) placed on its own, behind the Pokemon: src box (card px), scale, at (canvas), clip (canvas box it must stay inside)
        x0, y0, x1, y1 = p["src"]; sc = p["scale"]; pw, ph = round((x1 - x0) * sc), round((y1 - y0) * sc); px, py = p["at"]; f = p.get("feather", 12); op = p.get("opacity", 0.8)
        pt = card_of(c).crop((x0, y0, x1, y1)).resize((pw, ph), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2)); pt = np.array(ImageEnhance.Contrast(ImageEnhance.Color(pt).enhance(p.get("color", 1.15))).enhance(p.get("contrast", 1.05))).astype(np.float32) * p.get("gain", 1.0)
        fe = p.get("feathers", [f, f, f, f]); ys = np.arange(ph, dtype=np.float32)[:, None]; xs = np.arange(pw, dtype=np.float32)[None, :]; sm_ = lambda t: t * t * (3 - 2 * t)
        m = sm_(np.clip(ys / max(fe[0], 1e-3), 0, 1)) * sm_(np.clip((ph - ys) / max(fe[1], 1e-3), 0, 1)) * sm_(np.clip(xs / max(fe[2], 1e-3), 0, 1)) * sm_(np.clip((pw - xs) / max(fe[3], 1e-3), 0, 1))
        if p.get("clip"): cx0, cy0, cx1, cy1 = p["clip"]; m = m * ((xs + px >= cx0) & (xs + px < cx1) & (ys + py >= cy0) & (ys + py < cy1))
        base = np.array(bg).astype(np.float32); reg = base[py:py + ph, px:px + pw]; mixed = reg * (1 - op * m[..., None]) + pt * (op * m[..., None])
        base[py:py + ph, px:px + pw] = np.maximum(mixed, pt * m[..., None]) if p.get("mode", "holo") == "holo" else reg * (1 - m[..., None]) + pt * m[..., None]; bg = Image.fromarray(base.clip(0, 255).astype(np.uint8))
    out = np.array(bg).astype(np.float32); out[BY:BY + BH, BX:BX + BW] = out[BY:BY + BH, BX:BX + BW] * (1 - al[..., None]) + np.array(band).astype(np.float32) * al[..., None]
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(name + "_art.jpg", quality=95)
if __name__ == "__main__":
    for n in sys.argv[2:]: {"ref": ref, "art": art, "check": check}[sys.argv[1]](n)
