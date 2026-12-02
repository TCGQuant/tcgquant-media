"""Top 10 bar-chart race renderer (rebuilt Nov 24, 2026 to match the TCG Quant reel look).
usage: python3 race.py config.json out.mp4 [--preview]"""
import json, sys, math, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
ANTON = "/home/claude/posts/fonts/Anton.ttf"
INTER = "/usr/share/fonts/opentype/inter/"
GREEN = (46, 230, 166); BRAND = (22, 184, 138); WHITE = (255, 255, 255)
MUTED = (148, 160, 182); RED = (248, 92, 92); PANEL = (20, 25, 36)
PALETTE = [(34, 197, 214), (167, 139, 250), (250, 204, 21), (244, 114, 182), (52, 211, 153), (251, 146, 60),
           (96, 165, 250), (163, 230, 53), (232, 121, 249), (248, 113, 113), (45, 212, 191), (253, 186, 116)]
_fc = {}
def font(kind, size):
    k = (kind, int(size))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(ANTON if kind == "anton" else INTER + f"Inter-{kind}.otf", int(size))
    return _fc[k]
def ease(t): return t * t * (3 - 2 * t)
def money(v, dec=True): return f"${v:,.2f}" if dec else f"${v:,.0f}"

def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    out = im.convert("RGBA"); a = out.getchannel("A"); out.putalpha(Image.fromarray(np.minimum(np.array(a), np.array(m))))
    return out

def cover_crop(im, w, h, focus=(0.5, 0.4)):
    s = max(w / im.width, h / im.height); im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x = int((im.width - w) * focus[0]); y = int((im.height - h) * focus[1]); return im.crop((x, y, x + w, y + h))

def skew_text(text, f, fill, slant=0.0, stroke=0, stroke_fill=(0, 0, 0)):
    bb = f.getbbox(text, stroke_width=stroke); w, h = bb[2] - bb[0] + 20, bb[3] + 20
    im = Image.new("RGBA", (w + int(h * slant) + 10, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - bb[0] + int(h * slant), 5), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    if slant: im = im.transform(im.size, Image.AFFINE, (1, slant, -slant * 0, 0, 1, 0), Image.BICUBIC)
    return im.crop(im.getbbox())

def shadow_paste(base, im, x, y, blur=10, dy=5, alpha=200):
    sh = Image.new("RGBA", (im.width + 4 * blur, im.height + 4 * blur), (0, 0, 0, 0))
    a = im.getchannel("A").point(lambda v: v * alpha // 255); blk = Image.new("RGBA", im.size, (0, 0, 0, 255)); blk.putalpha(a)
    sh.alpha_composite(blk, (2 * blur, 2 * blur)); sh = sh.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(sh, (int(x - 2 * blur), int(y - 2 * blur + dy))); base.alpha_composite(im, (int(x), int(y)))

def logo_icon(h):
    im = Image.open("/mnt/user-data/uploads/500d60fb-TCG_Quant_Logo.png").convert("RGB")
    a = np.array(im).astype(int); lum = a.max(2)
    alpha = np.clip((lum - 30) * 4, 0, 255).astype(np.uint8)
    out = Image.fromarray(a.astype(np.uint8)).convert("RGBA"); out.putalpha(Image.fromarray(alpha))
    out = out.crop(out.getbbox()); return out.resize((int(out.width * h / out.height), h), Image.LANCZOS)

def lockup(h=64, size=None):
    ic = logo_icon(h); t = skew_text("TCG QUANT", font("ExtraBold", size or h * 0.82), GREEN, stroke=3, stroke_fill=(6, 40, 30))
    im = Image.new("RGBA", (ic.width + 14 + t.width, max(h, t.height)), (0, 0, 0, 0))
    im.alpha_composite(ic, (0, (im.height - ic.height) // 2)); im.alpha_composite(t, (ic.width + 14, (im.height - t.height) // 2)); return im

def fit_text(text, kind, max_w, size, fill, slant=0.0, stroke=0, min_size=30):
    while size > min_size:
        im = skew_text(text, font(kind, size), fill, slant, stroke)
        if im.width <= max_w: return im
        size -= 4
    return skew_text(text, font(kind, min_size), fill, slant, stroke)

def pct_tag(pct, size=120, ang=7):   # same green tag as the exploded reels
    txt = f"+{pct:,}%"; f = font("anton", size)
    tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=f)
    w, h = int(tw + 70), int(size * 1.35)
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w + 10, h + 10), 22, fill=GREEN + (255,), outline=(6, 95, 70, 255), width=6)
    bb = d.textbbox((0, 0), txt, font=f)
    d.text((10 + w / 2 - (bb[0] + bb[2]) / 2, 10 + h / 2 - (bb[1] + bb[3]) / 2), txt, font=f, fill=(6, 30, 22))
    return im.rotate(ang, resample=Image.BICUBIC, expand=True)

class Race:
    def __init__(s, cfg):
        s.c = cfg; s.months = cfg["months"]; s.cards = cfg["cards"]; s.n = len(s.months)
        s.ids = list(s.cards)
        s.val = np.array([[max(0.0, s.cards[p]["series"][i] or 0) for i in range(s.n)] for p in s.ids])
        s.first = {}
        for k, p in enumerate(s.ids):
            nz = [v for v in s.val[k] if v > 0]; s.first[p] = nz[0] if nz else 0
        hero = Image.open(cfg["hero_img"]).convert("RGB")
        bg = cover_crop(hero.crop((40, 90, hero.width - 40, int(hero.height * 0.55))), W, H, (0.5, 0.35)).filter(ImageFilter.GaussianBlur(26))
        s.race_bg = ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(1.15)).enhance(0.42).convert("RGBA")
        hb = cover_crop(hero.crop((int(hero.width * 0.14), int(hero.height * 0.07), int(hero.width * 0.86), int(hero.height * 0.40))), W, H, (0.5, 0.4)).filter(ImageFilter.GaussianBlur(5))
        s.hook_bg = ImageEnhance.Brightness(ImageEnhance.Color(hb).enhance(1.15)).enhance(1.1).convert("RGBA")
        s.hero = hero
        s.thumb = {}
        for p in s.ids:
            f = os.path.join(HERE, "thumbs", f"{p}.jpg")
            if os.path.exists(f): s.thumb[p] = rounded(Image.open(f).convert("RGB").resize((70, 98), Image.LANCZOS), 7)
        s.color = {p: PALETTE[i % len(PALETTE)] for i, p in enumerate(sorted(s.ids, key=lambda p: -max(s.val[s.ids.index(p)])))}
        s.lock = lockup(66)
        s.title = fit_text(cfg["title"], "anton", 980, 112, WHITE)
        # panel
        s.px0, s.py0, s.px1, s.py1 = 36, 420, W - 36, 1760
        pan = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(pan)
        d.rounded_rectangle((s.px0, s.py0, s.px1, s.py1), 34, fill=PANEL + (232,), outline=(255, 255, 255, 26), width=2)
        s.panel = pan
        s.row0, s.rowh = s.py0 + 62, 114
        s.medal = {1: (250, 204, 21), 2: (203, 213, 225), 3: (217, 119, 6)}

    # ---------- timeline ----------
    def timeline(s):
        HOOK, XF, STEP, END = s.c.get("hook_s", 2.6), 0.35, s.c.get("step", 1.25), 3.2
        segs = [("hook", 0, HOOK)]; t = HOOK
        segs.append(("run", t, STEP * (s.n - 1))); t += STEP * (s.n - 1)
        segs.append(("hold", t, END, s.n - 1)); t += END
        return segs, t, XF

    def state_at(s, pos):
        i = int(math.floor(pos)); f = pos - i
        if i >= s.n - 1: return s.val[:, s.n - 1].copy()
        a, b = s.val[:, i], s.val[:, i + 1]
        return a + (b - a) * f

    # ---------- drawing ----------
    def draw_rank(s, img, d, r, y):
        cx, cy = 88, y + 46
        if r in s.medal:
            col = s.medal[r]
            d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=col + (255,))
            d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), outline=(255, 255, 255, 120), width=2)
            t = str(r); f = font("ExtraBold", 26); d.text((cx - d.textlength(t, font=f) / 2, cy - 16), t, font=f, fill=(30, 30, 30))
        else:
            t = str(r); f = font("Bold", 26); d.text((cx - d.textlength(t, font=f) / 2, cy - 15), t, font=f, fill=MUTED)

    def draw_row(s, img, d, p, v, y, vmax, alpha=255):
        k = s.ids.index(p); card = s.cards[p]
        if p in s.thumb:
            th = s.thumb[p]
            if alpha < 255:
                th = th.copy(); th.putalpha(th.getchannel("A").point(lambda q: q * alpha // 255))
            img.alpha_composite(th, (124, int(y)))
        x0 = 212
        nm = card["label"]; tag = card["tag"]
        f1 = font("Bold", 33); f2 = font("Medium", 27)
        d.text((x0, y + 2), nm, font=f1, fill=WHITE + (alpha,))
        d.text((x0 + d.textlength(nm, font=f1) + 12, y + 7), tag, font=f2, fill=MUTED + (alpha,))
        pr = money(v); fp = font("Bold", 38)
        d.text((s.px1 - 30 - d.textlength(pr, font=fp), y - 2), pr, font=fp, fill=WHITE + (alpha,))
        bx0, bx1, by = x0, s.px1 - 150, y + 52
        d.rounded_rectangle((bx0, by, bx1, by + 18), 9, fill=(255, 255, 255, int(20 * alpha / 255)))
        wbar = max(18, (bx1 - bx0) * (v / vmax if vmax else 0))
        d.rounded_rectangle((bx0, by, bx0 + wbar, by + 18), 9, fill=s.color[p] + (alpha,))
        fv = s.first[p]
        if fv and sum(1 for q in s.val[k] if q > 0) > 1:   # no % on cards with a single month of data
            ch = (v / fv - 1) * 100; t = f"{ch:+.0f}%"; fc = font("Bold", 23)
            d.text((s.px1 - 30 - d.textlength(t, font=fc), y + 46), t, font=fc, fill=(GREEN if ch >= 0 else RED) + (alpha,))

    def race_frame(s, pos, hold_idx=None, tt=0):
        img = s.race_bg.copy(); img.alpha_composite(s.panel)
        img.alpha_composite(s.lock, ((W - s.lock.width) // 2, 70))
        shadow_paste(img, s.title, (W - s.title.width) // 2, 158, blur=8, dy=4)
        mi = min(s.n - 1, int(round(pos)))
        m = s.months[mi]; mon = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()[int(m[5:7]) - 1] + " " + m[:4]
        ml = skew_text(mon, font("anton", 128), GREEN, slant=0.18, stroke=3, stroke_fill=(4, 50, 36))
        shadow_paste(img, ml, (W - ml.width) // 2, 268, blur=10, dy=5)
        vals = s.state_at(pos)
        order = sorted(range(len(s.ids)), key=lambda k: -vals[k])
        vmax = max(vals[order[0]], 1)
        d = ImageDraw.Draw(img, "RGBA")
        for r in range(10): s.draw_rank(img, d, r + 1, s.row0 + r * s.rowh)
        if not hasattr(s, "ypos"): s.ypos = {}
        rank = {k: r for r, k in enumerate(order)}
        rows = []
        for k in range(len(s.ids)):
            tgt = rank[k] if vals[k] > 0 else 14
            y = s.ypos.get(k, tgt if tgt < 10 else 11.0)
            y = y + (tgt - y) * 0.3 if abs(tgt - y) > 0.01 else tgt
            s.ypos[k] = y
            if vals[k] <= 0 or y >= 9.98: continue
            rows.append((y, k))
        for rr, k in sorted(rows, key=lambda x: -x[0]):
            yy = s.row0 + rr * s.rowh
            alpha = 255 if rr <= 9.0 else int(255 * max(0, 10 - rr))
            s.draw_row(img, d, s.ids[k], vals[k], yy, vmax, alpha)
        # pill callouts
        pill = None
        if hold_idx is None:
            m = int(round(pos))
            if 0 < m < s.n and abs(pos - m) < 0.45:
                t0 = max(range(len(s.ids)), key=lambda k: s.val[k, m - 1]); t1 = max(range(len(s.ids)), key=lambda k: s.val[k, m])
                if t0 != t1: pill = f"NEW #1 · {s.cards[s.ids[t1]]['label']} ({s.cards[s.ids[t1]]['tag']})"
        if hold_idx is not None:
            top_now = order[0]
            if hold_idx > 0:
                prev_top = max(range(len(s.ids)), key=lambda k: s.val[k, hold_idx - 1])
                if prev_top != top_now: pill = f"NEW #1 · {s.cards[s.ids[top_now]]['label']} ({s.cards[s.ids[top_now]]['tag']})"
            if hold_idx == s.n - 1: pill = s.c.get("end_pill", "Did you pull any of these?")
        if pill:
            fpl = font("Bold", 27); tw = d.textlength(pill, font=fpl); cx = W / 2; y = s.py0 - 20
            d.rounded_rectangle((cx - tw / 2 - 22, y, cx + tw / 2 + 22, y + 40), 20, fill=(6, 60, 44, 235), outline=GREEN + (255,), width=2)
            d.text((cx - tw / 2, y + 4), pill, font=fpl, fill=GREEN)
        # progress + url
        prog = min(1, pos / (s.n - 1)); y = s.py1 - 92
        d.rounded_rectangle((s.px0 + 40, y, s.px1 - 40, y + 6), 3, fill=(255, 255, 255, 30))
        d.rounded_rectangle((s.px0 + 40, y, s.px0 + 40 + (s.px1 - s.px0 - 80) * prog, y + 6), 3, fill=BRAND)
        fu = font("Bold", 38); t = "TCGQuant.com"; d.text(((W - d.textlength(t, font=fu)) / 2, s.py1 - 66), t, font=fu, fill=GREEN)
        return img

    def hook_frame(s, t, dur):
        h = s.c["hook"]
        # background: slow push-in and upward drift over the first 1.5s (as in the original reels)
        u = min(1.0, t / 1.5); bs = 1 + 0.02 * u
        bw, bh = int(W * bs), int(H * bs)
        bgz = s.hook_bg.resize((bw, bh), Image.BICUBIC)
        ox = (bw - W) // 2; oy = int((bh - H) / 2 + 18 * u)
        img = bgz.crop((ox, oy, ox + W, oy + H))
        # card: zoom in ~4%, gentle tilt (+/-1 deg), side-to-side sway and float, 2.4s cycle
        ph = 2 * math.pi * t / 2.4
        sc = 1 + 0.04 * (1 - (1 - min(1.0, t / 2.0)) ** 2)
        ang = 1.0 * math.sin(ph); dx = -4.3 * math.sin(ph); dy = -12 * (1 - math.cos(ph))
        cw = int(900 * sc); ch = int(cw * s.hero.height / s.hero.width)
        card = rounded(s.hero.resize((cw, ch), Image.LANCZOS), int(40 * sc)).rotate(ang, resample=Image.BICUBIC, expand=True)
        cx = W / 2 + dx; cy = 250 + int(900 * s.hero.height / s.hero.width) / 2 + dy
        shadow_paste(img, card, cx - card.width / 2, cy - card.height / 2, blur=26, dy=14, alpha=170)
        if h.get("pct"):   # % tag, pushed right so it sits mostly off the artwork but stays on screen (Grayson, Dec 1)
            if not hasattr(s, "htag"): s.htag = pct_tag(h["pct"])
            tg = s.htag; tx = min(cx + card.width / 2 - tg.width * 0.62, W - tg.width - 6)
            shadow_paste(img, tg, tx, cy - card.height / 2 + 40, blur=14, dy=8, alpha=200)
        # short fade at the bottom only, behind the text
        fade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fade)
        for yy in range(1180, H):
            u = min(1, (yy - 1180) / 330); fd.line([(0, yy), (W, yy)], fill=(8, 12, 20, int(185 * u * u * (3 - 2 * u))))
        img.alpha_composite(fade)
        ttl = fit_text(h["title"], "anton", 1000, 150, WHITE, stroke=2)
        shadow_paste(img, ttl, (W - ttl.width) // 2, 1225, blur=12, dy=6, alpha=230)
        k = min(1, max(0, (t - 0.25) / 1.5)); k = 1 - (1 - k) ** 3
        end = h["end"]; start = h.get("start")
        cur = (start + (end - start) * k) if start else end * k
        parts = []
        if start: parts += [(money(start, False), WHITE), ("→", GREEN)]
        parts.append((money(cur, False), GREEN))
        ims = [skew_text(txt, font("anton", 150), col, slant=0.12 if col == GREEN and i == len(parts) - 1 else 0, stroke=2) for i, (txt, col) in enumerate(parts)]
        tw = sum(i.width for i in ims) + 34 * (len(ims) - 1)
        if tw > 1020: ims = [i.resize((int(i.width * 1020 / tw), int(i.height * 1020 / tw)), Image.LANCZOS) for i in ims]; tw = 1020
        x = (W - tw) / 2; y = 1395
        for im in ims: shadow_paste(img, im, x, y + (max(i.height for i in ims) - im.height) // 2, blur=12, dy=6); x += im.width + 34
        sub = fit_text(h["sub"], "anton", 980, 50, GREEN, slant=0.15)
        shadow_paste(img, sub, (W - sub.width) // 2, 1560, blur=8, dy=3)
        lk = lockup(34); img.alpha_composite(lk, ((W - lk.width) // 2, 1640))
        return img

    def frames(s):
        segs, total, XF = s.timeline()
        nf = int(total * FPS); last = None
        for fi in range(nf):
            t = fi / FPS; seg = next(g for g in segs if g[1] <= t < g[1] + g[2]) if t < total else segs[-1]
            if seg[0] == "hook":
                im = s.hook_frame(t - seg[1], seg[2])
            elif seg[0] == "run":
                im = s.race_frame((t - seg[1]) / seg[2] * (s.n - 1))
            else:
                im = s.race_frame(seg[3], hold_idx=seg[3])
            hook_end = segs[0][2]
            if hook_end <= t < hook_end + XF:
                a = (t - hook_end) / XF; hk = s.hook_frame(t, hook_end)
                im = Image.blend(hk.convert("RGB"), im.convert("RGB"), a)
            yield im.convert("RGB")

def main():
    cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; R = Race(cfg)
    if "--preview" in sys.argv:
        base = os.path.splitext(out)[0]
        R.hook_frame(2.5, 2.6).convert("RGB").save(base + "_hook.jpg", quality=90)
        for i in (0, R.n // 2, R.n - 1): R.race_frame(i, hold_idx=i).convert("RGB").save(base + f"_m{i}.jpg", quality=90)
        R.race_frame(R.n // 2 - 0.5).convert("RGB").save(base + "_move.jpg", quality=90); return
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for im in R.frames(): p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); print("wrote", out)

if __name__ == "__main__":
    main()
