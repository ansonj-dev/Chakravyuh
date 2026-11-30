#!/usr/bin/env python3
"""Generate the war-sunset sky panorama, the Chakravyuh floor mandala (+ emissive map) and the thumbnail.

Output: assets/Images/sky.jpg  floor.png  floor_emissive.png   images/scene-thumbnail.png
"""
import math
import os
import sys

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout as L  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.environ.get("FONT_DIR", os.path.join(ROOT, "tools", "fonts", "node_modules", "@fontsource"))
IMG = os.path.join(ROOT, "assets", "Images")
os.makedirs(IMG, exist_ok=True)
rng = np.random.default_rng(26)


def ttf_from_woff(pkg, subset, weight, out):
    src = os.path.join(FONT_DIR, pkg, "files", f"{pkg}-{subset}-{weight}-normal.woff")
    if not os.path.exists(src):
        # no @fontsource packages installed: reuse a previously converted TTF
        for cand in (out, os.path.join(ROOT, "tools", "tools", "out", os.path.basename(out))):
            if os.path.exists(cand):
                return cand
    f = TTFont(src)
    f.flavor = None
    f.save(out)
    return out


TMP = os.path.join(ROOT, "tools", "out")
os.makedirs(TMP, exist_ok=True)
DEVA_TTF = ttf_from_woff("noto-sans-devanagari", "devanagari", 900, os.path.join(TMP, "deva.ttf"))
LAT_TTF = ttf_from_woff("cinzel", "latin", 900, os.path.join(TMP, "lat.ttf"))


# ----------------------------------------------------------------------------------------------
# SKY  (equirectangular 2:1, centre = +Z / north, top = zenith)
# ----------------------------------------------------------------------------------------------
def gradient(deg, stops):
    xs = [s[0] for s in stops][::-1]
    out = np.zeros(deg.shape + (3,))
    for c in range(3):
        ys = [s[1][c] for s in stops][::-1]
        out[..., c] = np.interp(deg, xs, ys)
    return out


def periodic_noise(u, octaves=5, seed=0):
    r = np.random.default_rng(seed)
    n = np.zeros_like(u)
    for o in range(octaves):
        f = 2 ** (o + 1)
        a = 0.5 ** o
        ph = r.uniform(0, 2 * math.pi)
        n += a * np.sin(2 * math.pi * f * u + ph) * np.sin(2 * math.pi * (f + 1) * u * 0.37 + r.uniform(0, 6.28))
    return n


def make_sky(W=2048, H=1024):
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    lat = (0.5 - (ys + 0.5) / H) * 180.0  # degrees, +90 zenith
    u = (xs + 0.5) / W
    img = gradient(lat, [
        (90, (6, 8, 44)), (62, (18, 24, 92)), (42, (58, 40, 132)), (26, (128, 56, 150)),
        (14, (214, 86, 120)), (6, (255, 156, 80)), (1, (255, 212, 134)), (0, (255, 226, 156)),
        (-4, (110, 64, 100)), (-12, (30, 22, 56)), (-90, (10, 8, 26)),
    ])
    img = np.broadcast_to(img, (H, W, 3)).copy()

    # --- streaky war clouds (periodic in u so the panorama wraps) ---
    cl = np.zeros((H, W))
    for k, (fx, fy, a) in enumerate([(3, 14, 1.0), (7, 28, 0.7), (13, 50, 0.45), (23, 90, 0.3)]):
        ph = rng.uniform(0, 6.28, 3)
        cl += a * (np.sin(2 * math.pi * fx * u + ph[0] + 1.7 * np.sin(2 * math.pi * 2 * u + ph[1]))
                   * np.sin(2 * math.pi * fy * (lat / 180.0) * 2 + ph[2]))
    cl = (cl - cl.min()) / (cl.max() - cl.min())
    band = np.clip(1 - np.abs(lat - 22) / 30.0, 0, 1)   # clouds concentrate low in the sky
    cmask = np.clip((cl - 0.52) * 3.2, 0, 1) * band
    dark = np.array([40, 26, 84])
    hot = np.array([255, 150, 100])
    img = img * (1 - cmask[..., None] * 0.7) + dark * cmask[..., None] * 0.7
    rim = np.clip((cl - 0.5) * 6, 0, 1) * np.clip(1 - np.clip((cl - 0.62) * 8, 0, 1), 0, 1) * band
    img += hot * rim[..., None] * 0.35

    # --- the sun, centred on north (u = 0.5), half sunk behind the ridgeline ---
    az = (u - 0.5) * 360.0
    d = np.hypot(az * math.cos(math.radians(8)), lat - 6.5)
    sun = np.clip(1 - d / 9.0, 0, 1) ** 0.6
    core = (d < 6.3).astype(float)
    glow = np.exp(-(d / 24.0) ** 2)
    img += np.array([255, 150, 50]) * glow[..., None] * 0.55
    img = img * (1 - core[..., None]) + np.array([255, 238, 190]) * core[..., None]
    img += np.array([255, 200, 120]) * (sun * (1 - core))[..., None] * 0.6
    # god rays
    ang = np.arctan2(lat - 6.5, az + 1e-6)
    rays = (0.5 + 0.5 * np.sin(ang * 22 + 0.4)) ** 6
    img += np.array([255, 150, 60]) * (rays * np.exp(-(d / 55.0) ** 1.5))[..., None] * 0.28

    # --- stars in the upper sky ---
    st = rng.random((H, W)) > 0.9985
    star_a = np.clip((lat - 30) / 40.0, 0, 1) * st
    img += 255 * star_a[..., None] * 0.9

    # --- layered mountain ridgelines (peaky) ---
    def ridge(seed, base, amp, sharp):
        n = periodic_noise(u[0], 7, seed)
        n2 = np.abs(periodic_noise(u[0] * 3 % 1.0, 5, seed + 9))
        return base + amp * (np.abs(n) ** sharp * 1.4 + 0.5 * n2)
    layers = [
        (11, 4.0, 8.0, 0.9, (92, 28, 70), 0.55),
        (23, 1.0, 9.5, 0.8, (52, 14, 48), 0.78),
        (37, -3.0, 11.5, 0.75, (20, 6, 24), 1.0),
    ]
    for seed, base, amp, sharp, col, op in layers:
        h = ridge(seed, base, amp, sharp)[None, :]
        m = (lat < h).astype(float)
        # warm rim light along the ridge crest
        crest = np.clip(1 - np.abs(lat - h) / 0.8, 0, 1) * (lat < h + 0.2)
        a = np.clip(m * op, 0, 1)[..., None]
        img = img * (1 - a) + np.array(col) * a
        img += np.array([255, 130, 50]) * crest[..., None] * 0.35 * (op if op < 1 else 0.4)

    # --- war banners, spears and a siege silhouette on the nearest ridge ---
    near = ridge(37, -3.0, 11.5, 0.75)
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(pil)
    for k in range(46):
        x = int(rng.uniform(0, W))
        h = near[x % W]
        ytop = int((0.5 - (h + rng.uniform(1.5, 4.5)) / 180.0) * H)
        ybase = int((0.5 - (h - 0.5) / 180.0) * H)
        dr.line([(x, ybase), (x, ytop)], fill=(10, 3, 12), width=2)
        if k % 2 == 0:
            dr.polygon([(x, ytop), (x + 22, ytop + 6), (x, ytop + 14)], fill=(10, 3, 12))
    # tiny embers
    arr = np.array(pil).astype(float)
    em = rng.random((H, W)) > 0.9993
    em &= (lat > -2) & (lat < 40)
    arr[em] = [255, 190, 90]
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    out.save(os.path.join(IMG, "sky.jpg"), quality=88)
    return out


# ----------------------------------------------------------------------------------------------
# FLOOR  (80 m square -> 2048 px;  +u = +x, +v(up in image) = +z ... see note in scene generator)
# ----------------------------------------------------------------------------------------------
S = 2048
PX = S / L.SIZE


def to_px(x, z):
    # image x grows with world x; image y grows DOWN while world z grows UP (north)
    return x * PX, (L.SIZE - z) * PX


def ring(draw, r, col, w):
    cx, cy = to_px(L.CX, L.CZ)
    rr = r * PX
    draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col, width=int(w))


def text_on_circle(img, text_list, r, font_lat, font_dev, col, size):
    cx, cy = to_px(L.CX, L.CZ)
    n = len(text_list)
    for i, (t, deva) in enumerate(text_list):
        th = 2 * math.pi * i / n
        f = ImageFont.truetype(DEVA_TTF if deva else LAT_TTF, size)
        tile = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        bb = td.textbbox((0, 0), t, font=f)
        td.text((size - (bb[0] + bb[2]) / 2, size - (bb[1] + bb[3]) / 2), t, font=f, fill=col)
        # glyph "up" points outward from the centre
        ang_deg = -(math.degrees(th) - 90)  # PIL rotates CCW in image space
        tile = tile.rotate(ang_deg, resample=Image.BICUBIC, expand=False)
        px = cx + r * PX * math.cos(th)
        py = cy - r * PX * math.sin(th)
        img.alpha_composite(tile, (int(px - size), int(py - size)))


def make_floor():
    yy, xx = np.mgrid[0:S, 0:S]
    wx = xx / PX
    wz = L.SIZE - yy / PX
    r = np.hypot(wx - L.CX, wz - L.CZ)
    th = np.arctan2(wz - L.CZ, wx - L.CX)

    # base: scorched obsidian with warm tint that deepens toward the centre
    n = rng.normal(0, 1, (S // 8, S // 8))
    n = np.array(Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC)) / 255.0
    base = np.zeros((S, S, 3))
    base[..., 0] = 40 + 20 * n
    base[..., 1] = 40 + 20 * n
    base[..., 2] = 58 + 24 * n

    # corridor tint per band
    bands = [L.WALL_R[0] + 0.5, *L.WALL_R[1:]]
    tints = [(86, 28, 40), (100, 66, 26), (28, 90, 56), (24, 78, 104), (70, 44, 120), (110, 38, 98)]
    EC = [(255, 90, 100), (255, 175, 60), (80, 235, 140), (70, 205, 255), (165, 125, 255), (255, 100, 210)]
    for k in range(5):
        inner = L.WALL_R[k + 1] + L.WALL_T / 2
        outer = L.WALL_R[k] - L.WALL_T / 2
        m = ((r > inner) & (r < outer))[..., None]
        base = np.where(m, base * 0.5 + np.array(tints[k + 1]) * 1.0, base)
    m = ((r > L.WALL_R[0] + L.WALL_T / 2) & (r < L.YARD_OUT + 4))[..., None]
    base = np.where(m, base * 0.5 + np.array(tints[0]) * 1.0, base)
    core = (r < L.CORE_R)[..., None]
    base = np.where(core, base * 0.5 + np.array([96, 76, 30]) * 0.9 + 18 * np.sin(r[..., None] * 3.0), base)
    # outside the arena: darker ash
    base = np.where((r > L.YARD_OUT + 4)[..., None], base * 0.6, base)

    # radial cracks / spoke seams
    seam = (np.abs(np.sin(th * 12)) < 0.012) & (r > 3)
    base[seam] *= 0.55

    alb = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    emi = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    da, de = ImageDraw.Draw(alb), ImageDraw.Draw(emi)

    gold, ember, crimson, saffron = (255, 196, 70), (255, 110, 30), (230, 40, 50), (255, 150, 40)

    # wall footprints + glowing guide rings
    for k, rw in enumerate(L.WALL_R):
        for dd, w, col in [(-L.WALL_T / 2, 6, EC[min(k, 5)]), (L.WALL_T / 2, 6, EC[min(k, 5)])]:
            ring(de, rw + dd, col, w)
        ring(da, rw, (8, 3, 10, 255), int(L.WALL_T * PX))
        # corridor centre line
        if k < 5:
            mid = (L.WALL_R[k] + L.WALL_R[k + 1]) / 2
            ring(de, mid, tuple(int(c * 0.5) for c in EC[k + 1]), 3)
    ring(de, L.CORE_R, gold, 10)
    ring(de, L.YARD_OUT, EC[0], 8)

    # letters on every corridor floor: English / Devanagari alternating, around the ring
    letters = [chr(65 + i) for i in range(26)]
    devas = ["अ", "ब", "च", "द", "ए", "फ", "ग", "ह", "इ", "ज", "क", "ल", "म", "न", "ओ", "प", "ख", "र", "स", "त", "उ", "व", "ऊ", "ष", "य", "ॐ"]
    for k in range(5):
        mid = (L.WALL_R[k] + L.WALL_R[k + 1]) / 2
        count = int(2 * math.pi * mid / 1.7)
        seq = [(letters[i % 26], False) if i % 2 == 0 else (devas[(i // 2 + k * 3) % 26], True) for i in range(count)]
        text_on_circle(emi, seq, mid, LAT_TTF, DEVA_TTF, EC[k + 1] + (255,), 40)
        text_on_circle(alb, seq, mid, LAT_TTF, DEVA_TTF, tuple(int(c * 0.55) for c in EC[k + 1]) + (255,), 40)
    ymid = (L.WALL_R[0] + L.YARD_OUT) / 2 + 0.6
    count = int(2 * math.pi * ymid / 2.1)
    seq = [(letters[i % 26], False) if i % 2 == 0 else (devas[(i // 2) % 26], True) for i in range(count)]
    text_on_circle(emi, seq, ymid, LAT_TTF, DEVA_TTF, EC[0] + (255,), 46)

    # core: lotus + interlocked triangles (yantra) + OM
    cx, cy = to_px(L.CX, L.CZ)
    for rr, w in [(L.CORE_R - 1.2, 5), (L.CORE_R - 2.6, 4), (L.CORE_R - 4.2, 5), (2.4, 6)]:
        ring(de, rr, gold, w)
    petals = 16
    for i in range(petals):
        a = 2 * math.pi * i / petals
        for rin, rout, wid in [(L.CORE_R - 4.2, L.CORE_R - 1.4, 0.55)]:
            pts = []
            for t in np.linspace(0, 1, 14):
                rr = rin + (rout - rin) * t
                hw = wid * math.sin(math.pi * t) * 1.5
                pts.append((rr, hw))
            outline = [(rr * math.cos(a) - hw * math.sin(a), rr * math.sin(a) + hw * math.cos(a)) for rr, hw in pts]
            outline += [(rr * math.cos(a) + hw * math.sin(a), rr * math.sin(a) - hw * math.cos(a)) for rr, hw in reversed(pts)]
            P = [(cx + x * PX, cy - y * PX) for x, y in outline]
            de.polygon(P, outline=saffron, fill=(110, 36, 10))
    for flip, col in [(1, gold), (-1, crimson)]:
        R = 4.2
        tri = [(cx + R * PX * math.cos(math.radians(90 * flip + 120 * i)), cy - R * PX * math.sin(math.radians(90 * flip + 120 * i))) for i in range(3)]
        de.polygon(tri, outline=col, width=7)
    f = ImageFont.truetype(DEVA_TTF, int(3.2 * PX))
    de.text((cx, cy), "ॐ", font=f, fill=(255, 220, 120, 255), anchor="mm")
    da.text((cx, cy), "ॐ", font=f, fill=(90, 40, 10, 255), anchor="mm")

    # gate markers: glowing chevrons at each gate
    for k, g in enumerate(L.GATE_DEG):
        gx, gz = L.pol(L.WALL_R[k], math.radians(g))
        px, py = to_px(gx, gz)
        rr = (L.GATE_W / 2 + 0.3) * PX
        de.ellipse([px - rr, py - rr, px + rr, py + rr], outline=gold, width=7)

    # entry path: arrow from the spawn to gate 1
    sx, sz = L.pol(L.YARD_OUT - 1.2, math.radians(-90))
    gx, gz = L.pol(L.WALL_R[0], math.radians(-90))
    for i in range(5):
        z = sz + (gz - sz) * i / 5
        x, y = to_px(L.CX, z)
        de.polygon([(x, y - 24), (x - 40, y + 20), (x + 40, y + 20)], outline=gold, width=5)

    emi_arr = np.array(emi).astype(float)
    emi_arr[..., 3] = 255
    emi_glow = emi.filter(ImageFilter.GaussianBlur(5))
    emi = Image.blend(emi, emi_glow, 0.5)
    alb.convert("RGB").save(os.path.join(IMG, "floor.jpg"), quality=90)
    emi.convert("RGB").save(os.path.join(IMG, "floor_emissive.jpg"), quality=90)
    return alb, emi


def make_thumb(sky, floor):
    # 16:9 thumbnail: sky crop + floor mandala inset + title
    W, H = 1280, 720
    t = sky.crop((int(2048 * 0.30), 150, int(2048 * 0.70), 700)).resize((W, H), Image.BICUBIC).convert("RGB")
    fl = floor.convert("RGB").resize((520, 520))
    mask = Image.new("L", (520, 520), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 519, 519], fill=255)
    t.paste(fl, (380, 230), mask)
    d = ImageDraw.Draw(t)
    f = ImageFont.truetype(LAT_TTF, 92)
    d.text((W // 2, 110), "CHAKRAVYUH", font=f, fill=(255, 226, 150), anchor="mm", stroke_width=4, stroke_fill=(70, 10, 20))
    f2 = ImageFont.truetype(DEVA_TTF, 70)
    d.text((W // 2, 200), "चक्रव्यूह", font=f2, fill=(255, 150, 60), anchor="mm", stroke_width=3, stroke_fill=(60, 8, 16))
    os.makedirs(os.path.join(ROOT, "images"), exist_ok=True)
    t.save(os.path.join(ROOT, "images", "scene-thumbnail.png"))


if __name__ == "__main__":
    if "--floor" in sys.argv:
        # only the floor mandala (keeps the hand-tuned sky and thumbnail)
        make_floor()
        print("floor done")
    else:
        sky = make_sky()
        a, e = make_floor()
        make_thumb(sky, a)
        print("textures done")
