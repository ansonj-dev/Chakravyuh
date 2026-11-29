#!/usr/bin/env python3
"""
Generate extruded 3D letter models (GLB) for the Chakravyuh scene.

  * 26 English letters (A-Z), each in its own font style + its own colour
  * 26 Devanagari (Sanskrit/Hindi) letters paired with them, each with its own font + colour
  * a Sudarshan-chakra ring model and an Om (Z) emblem

Fonts are SIL Open Font License fonts from the npm "@fontsource/*" packages.
    npm i @fontsource/cinzel-decorative @fontsource/bungee ...   (see FONT_DIR)

Usage:  FONT_DIR=/path/to/node_modules/@fontsource python3 tools/gen_glyphs.py
Output: assets/Models/glyphs/*.glb   and   tools/out/glyph_manifest.json
"""
import colorsys
import json
import math
import os
import sys

import numpy as np
import mapbox_earcut as earcut
import trimesh
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.environ.get("FONT_DIR", os.path.join(ROOT, "tools", "fonts", "node_modules", "@fontsource"))
OUT_DIR = os.path.join(ROOT, "assets", "Models", "glyphs")
MANIFEST = os.path.join(ROOT, "tools", "out", "glyph_manifest.json")

# --------------------------------------------------------------------------------------
# Styles.  (fontsource package, subset, weight)
# --------------------------------------------------------------------------------------
LATIN_FONTS = {
    "A": ("cinzel-decorative", "latin", 900),
    "B": ("bungee", "latin", 400),
    "C": ("pirata-one", "latin", 400),
    "D": ("abril-fatface", "latin", 400),
    "E": ("metal-mania", "latin", 400),
    "F": ("unifrakturcook", "latin", 700),
    "G": ("righteous", "latin", 400),
    "H": ("black-ops-one", "latin", 400),
    "I": ("uncial-antiqua", "latin", 400),
    "J": ("creepster", "latin", 400),
    "K": ("orbitron", "latin", 900),
    "L": ("almendra", "latin", 700),
    "M": ("rozha-one", "latin", 400),
    "N": ("bangers", "latin", 400),
    "O": ("ultra", "latin", 400),
    "P": ("fascinate", "latin", 400),
    "Q": ("yatra-one", "latin", 400),
    "R": ("cinzel", "latin", 900),
    "S": ("jolly-lodger", "latin", 400),
    "T": ("press-start-2p", "latin", 400),
    "U": ("teko", "latin", 700),
    "V": ("khand", "latin", 700),
    "W": ("amita", "latin", 700),
    "X": ("rajdhani", "latin", 700),
    "Y": ("modak", "latin", 400),
    "Z": ("laila", "latin", 700),
}

# English letter -> (Devanagari character, label).  Phonetic pairing; Z is Om.
DEVA_CHARS = {
    "A": "अ", "B": "ब", "C": "च", "D": "द", "E": "ए", "F": "फ", "G": "ग", "H": "ह", "I": "इ",
    "J": "ज", "K": "क", "L": "ल", "M": "म", "N": "न", "O": "ओ", "P": "प", "Q": "ख", "R": "र",
    "S": "स", "T": "त", "U": "उ", "V": "व", "W": "ऊ", "X": "ष", "Y": "य", "Z": "ॐ",
}
DEVA_FONTS = [
    ("noto-sans-devanagari", "devanagari", 900),
    ("rozha-one", "devanagari", 400),
    ("amita", "devanagari", 700),
    ("tiro-devanagari-hindi", "devanagari", 400),
    ("khand", "devanagari", 700),
    ("yatra-one", "devanagari", 400),
    ("modak", "devanagari", 400),
    ("palanquin-dark", "devanagari", 700),
    ("sahitya", "devanagari", 700),
    ("noto-serif-devanagari", "devanagari", 900),
    ("laila", "devanagari", 700),
    ("karma", "devanagari", 700),
    ("arya", "devanagari", 700),
    ("teko", "devanagari", 700),
    ("halant", "devanagari", 700),
    ("rajdhani", "devanagari", 700),
]
DEVA_FALLBACK = ("noto-sans-devanagari", "devanagari", 900)

LETTERS = [chr(c) for c in range(ord("A"), ord("Z") + 1)]


def font_path(pkg, subset, weight):
    p = os.path.join(FONT_DIR, pkg, "files", f"{pkg}-{subset}-{weight}-normal.woff")
    return p if os.path.exists(p) else None


_font_cache = {}


def load_font(spec):
    pkg, subset, weight = spec
    key = spec
    if key in _font_cache:
        return _font_cache[key]
    p = font_path(pkg, subset, weight)
    if not p:
        # try any weight available for the package/subset
        d = os.path.join(FONT_DIR, pkg, "files")
        if os.path.isdir(d):
            cands = sorted(f for f in os.listdir(d) if f.startswith(f"{pkg}-{subset}-") and f.endswith("-normal.woff"))
            if cands:
                p = os.path.join(d, cands[-1])
    if not p:
        _font_cache[key] = None
        return None
    f = TTFont(p)
    _font_cache[key] = f
    return f


# --------------------------------------------------------------------------------------
# Outline extraction
# --------------------------------------------------------------------------------------
class FlatPen(BasePen):
    def __init__(self, glyph_set, steps=5):
        super().__init__(glyph_set)
        self.contours = []
        self.cur = None
        self.steps = steps

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps
            mt = 1 - t
            x = mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0]
            y = mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]
            self.cur.append((x, y))

    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        for i in range(1, self.steps + 1):
            t = i / self.steps
            mt = 1 - t
            x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            self.cur.append((x, y))

    def _closePath(self):
        if self.cur and len(self.cur) >= 3:
            self.contours.append(self.cur)
        self.cur = None

    _endPath = _closePath


def rdp(points, eps):
    """Ramer-Douglas-Peucker for an open polyline (numpy)."""
    pts = np.asarray(points, dtype=float)
    n = len(pts)
    if n < 3:
        return pts
    keep = np.zeros(n, dtype=bool)
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        s, e = stack.pop()
        if e <= s + 1:
            continue
        a, b = pts[s], pts[e]
        ab = b - a
        L = np.hypot(*ab)
        seg = pts[s + 1:e]
        if L < 1e-12:
            d = np.hypot(*(seg - a).T)
        else:
            d = np.abs(ab[0] * (seg[:, 1] - a[1]) - ab[1] * (seg[:, 0] - a[0])) / L
        i = int(np.argmax(d))
        if d[i] > eps:
            m = s + 1 + i
            keep[m] = True
            stack.append((s, m))
            stack.append((m, e))
    return pts[keep]


def simplify_closed(poly, eps):
    pts = np.asarray(poly, dtype=float)
    # drop consecutive duplicates
    keep = [0]
    for i in range(1, len(pts)):
        if np.hypot(*(pts[i] - pts[keep[-1]])) > 1e-9:
            keep.append(i)
    pts = pts[keep]
    if len(pts) > 1 and np.hypot(*(pts[0] - pts[-1])) < 1e-9:
        pts = pts[:-1]
    if len(pts) < 4:
        return pts
    closed = np.vstack([pts, pts[:1]])
    s = rdp(closed, eps)[:-1]
    return s if len(s) >= 3 else pts


def signed_area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def point_in_poly(pt, poly):
    x, y = pt
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-18) + xi:
            inside = not inside
        j = i
    return inside


def build_shapes(contours):
    """Return list of (outer, [holes]) with outer CCW, holes CW."""
    polys = [np.asarray(c, dtype=float) for c in contours if len(c) >= 3]
    polys = [p for p in polys if abs(signed_area(p)) > 1e-8]
    info = []
    for i, p in enumerate(polys):
        a = abs(signed_area(p))
        info.append({"i": i, "p": p, "a": a})
    info.sort(key=lambda d: -d["a"])
    for d in info:
        depth, parent = 0, None
        for o in info:
            if o is d or o["a"] <= d["a"]:
                continue
            if point_in_poly(d["p"][0], o["p"]):
                depth += 1
                if parent is None or o["a"] < parent["a"]:
                    parent = o
        d["depth"], d["parent"] = depth, parent
    shapes = {}
    for d in info:
        if d["depth"] % 2 == 0:
            p = d["p"] if signed_area(d["p"]) > 0 else d["p"][::-1]
            shapes[id(d)] = (d, p, [])
    for d in info:
        if d["depth"] % 2 == 1 and d["parent"] is not None and id(d["parent"]) in shapes:
            p = d["p"] if signed_area(d["p"]) < 0 else d["p"][::-1]
            shapes[id(d["parent"])][2].append(p)
    return [(s[1], s[2]) for s in shapes.values()]


# --------------------------------------------------------------------------------------
# Extrusion
# --------------------------------------------------------------------------------------
def extrude(shapes, depth, bevel=0.0):
    """shapes: [(outer CCW, [holes CW])] in unit coords -> (verts, faces, normals), flat shaded."""
    V, N, F = [], [], []

    def add_tri(a, b, c, n):
        base = len(V)
        V.extend([a, b, c])
        N.extend([n, n, n])
        F.append((base, base + 1, base + 2))

    h = depth / 2.0
    for outer, holes in shapes:
        rings = [outer] + list(holes)
        flat = np.vstack(rings)
        ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
        idx = earcut.triangulate_float64(flat.astype(np.float64), ends).reshape(-1, 3)
        for t in idx:
            p = flat[t]
            cross = (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0])
            a, b, c = p
            if cross < 0:
                b, c = c, b
            add_tri((a[0], a[1], h), (b[0], b[1], h), (c[0], c[1], h), (0, 0, 1))      # front
            add_tri((a[0], a[1], -h), (c[0], c[1], -h), (b[0], b[1], -h), (0, 0, -1))  # back
        for ring in rings:
            n = len(ring)
            for i in range(n):
                a, b = ring[i], ring[(i + 1) % n]
                e = b - a
                L = math.hypot(*e)
                if L < 1e-12:
                    continue
                nrm = (e[1] / L, -e[0] / L, 0.0)
                at, ab_, bt, bb = (a[0], a[1], h), (a[0], a[1], -h), (b[0], b[1], h), (b[0], b[1], -h)
                add_tri(at, ab_, bb, nrm)
                add_tri(at, bb, bt, nrm)
    return np.array(V, dtype=np.float32), np.array(F, dtype=np.uint32), np.array(N, dtype=np.float32)


def glyph_mesh(font, ch, depth, fit=1.0, flat_steps=5, eps=0.004):
    cmap = font.getBestCmap()
    cp = ord(ch)
    if cp not in cmap:
        return None
    gs = font.getGlyphSet()
    pen = FlatPen(gs, steps=flat_steps)
    gs[cmap[cp]].draw(pen)
    if not pen.contours:
        return None
    allpts = np.vstack([np.asarray(c, dtype=float) for c in pen.contours])
    mn, mx = allpts.min(axis=0), allpts.max(axis=0)
    size = mx - mn
    scale = fit / max(size[0], size[1])
    center = (mn + mx) / 2.0
    contours = []
    for c in pen.contours:
        p = (np.asarray(c, dtype=float) - center) * scale
        p = simplify_closed(p, eps)
        if len(p) >= 3:
            contours.append(p)
    shapes = build_shapes(contours)
    if not shapes:
        return None
    V, F, N = extrude(shapes, depth)
    w, hgt = size[0] * scale, size[1] * scale
    return V, F, N, float(w), float(hgt)


def to_glb(V, F, N, color, emissive, metallic, rough, path):
    mat = trimesh.visual.material.PBRMaterial(
        baseColorFactor=[int(color[0] * 255), int(color[1] * 255), int(color[2] * 255), 255],
        emissiveFactor=[float(emissive[0]), float(emissive[1]), float(emissive[2])],
        metallicFactor=float(metallic),
        roughnessFactor=float(rough),
        doubleSided=False,
    )
    mesh = trimesh.Trimesh(vertices=V, faces=F, vertex_normals=N, process=False)
    mesh.visual = trimesh.visual.TextureVisuals(uv=np.zeros((len(V), 2)), material=mat)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mesh.export(path)
    # sanity: outward normals -> positive volume
    vol = trimesh.Trimesh(vertices=V, faces=F, process=False).volume
    return vol


# --------------------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------------------
def hsv(h, s, v):
    return colorsys.hsv_to_rgb(h % 1.0, s, v)


STYLES = ["neon", "gold", "gem", "ember", "ice", "jade"]


def style_for(idx, hue):
    """Different look per letter: returns color, emissive, metallic, roughness."""
    st = STYLES[idx % len(STYLES)]
    if st == "gold":
        c = hsv(0.115 + 0.02 * ((idx * 7) % 5), 0.85, 1.0)
        return c, tuple(x * 0.35 for x in c), 0.95, 0.28
    if st == "neon":
        c = hsv(hue, 0.9, 1.0)
        return c, tuple(x * 0.85 for x in c), 0.1, 0.4
    if st == "gem":
        c = hsv(hue, 0.85, 0.95)
        return c, tuple(x * 0.5 for x in c), 0.4, 0.15
    if st == "ember":
        c = hsv(0.02 + 0.06 * ((idx * 3) % 5) / 5.0, 0.95, 1.0)
        return c, tuple(x * 0.9 for x in c), 0.2, 0.5
    if st == "ice":
        c = hsv(0.5 + 0.08 * ((idx * 5) % 4), 0.55, 1.0)
        return c, tuple(x * 0.7 for x in c), 0.3, 0.2
    c = hsv(0.33 + 0.07 * ((idx * 5) % 4), 0.8, 0.95)
    return c, tuple(x * 0.6 for x in c), 0.35, 0.3


def main():
    if not os.path.isdir(FONT_DIR):
        sys.exit(f"FONT_DIR not found: {FONT_DIR}")
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    manifest = {"latin": {}, "deva": {}}
    tri_total = 0

    for i, L in enumerate(LETTERS):
        # golden-ratio hue spacing => every letter a clearly different colour
        hue_en = (i * 0.61803398875) % 1.0
        hue_de = (i * 0.61803398875 + 0.37) % 1.0

        # ---- English
        spec = LATIN_FONTS[L]
        font = load_font(spec)
        depth = 0.22 + 0.04 * (i % 4)
        res = glyph_mesh(font, L, depth) if font else None
        if res is None:
            font = load_font(("cinzel", "latin", 900))
            res = glyph_mesh(font, L, depth)
            spec = ("cinzel", "latin", 900)
        V, F, N, w, h = res
        c, e, m, r = style_for(i, hue_en)
        vol = to_glb(V, F, N, c, e, m, r, os.path.join(OUT_DIR, f"en_{L}.glb"))
        manifest["latin"][L] = {"font": spec[0], "w": round(w, 4), "h": round(h, 4), "tris": int(len(F)),
                                "color": [round(x, 3) for x in c], "vol": round(vol, 4)}
        tri_total += len(F)

        # ---- Devanagari
        ch = DEVA_CHARS[L]
        dspec = DEVA_FONTS[i % len(DEVA_FONTS)]
        dfont = load_font(dspec)
        dres = glyph_mesh(dfont, ch, depth) if dfont else None
        if dres is None:
            dspec = DEVA_FALLBACK
            dfont = load_font(dspec)
            dres = glyph_mesh(dfont, ch, depth)
        if dres is None:
            print(f"!! no Devanagari glyph for {L} {ch}")
            continue
        V, F, N, w, h = dres
        c, e, m, r = style_for(i + 3, hue_de)
        vol = to_glb(V, F, N, c, e, m, r, os.path.join(OUT_DIR, f"de_{L}.glb"))
        manifest["deva"][L] = {"char": ch, "font": dspec[0], "w": round(w, 4), "h": round(h, 4), "tris": int(len(F)),
                               "color": [round(x, 3) for x in c], "vol": round(vol, 4)}
        tri_total += len(F)

    # ---- Sudarshan chakra: saw-toothed ring with a round hole + inner spokes ring
    teeth = 24
    pts = []
    for k in range(teeth * 2):
        a0 = 2 * math.pi * k / (teeth * 2)
        rad = 0.5 if k % 2 == 0 else 0.36
        # slanted teeth for a blade-like look
        a = a0 + (0.03 if k % 2 == 0 else 0.0)
        pts.append((rad * math.cos(a), rad * math.sin(a)))
    outer = np.array(pts)
    hole = np.array([(0.24 * math.cos(-2 * math.pi * k / 32), 0.24 * math.sin(-2 * math.pi * k / 32)) for k in range(32)])
    hub_o = np.array([(0.09 * math.cos(2 * math.pi * k / 16), 0.09 * math.sin(2 * math.pi * k / 16)) for k in range(16)])
    shapes = [(outer, [hole]), (hub_o, [])]
    # spokes
    for k in range(6):
        a = 2 * math.pi * k / 6
        ca, sa = math.cos(a), math.sin(a)
        w = 0.025
        sp = np.array([(0.08 * ca - w * sa, 0.08 * sa + w * ca), (0.26 * ca - w * sa, 0.26 * sa + w * ca),
                       (0.26 * ca + w * sa, 0.26 * sa - w * ca), (0.08 * ca + w * sa, 0.08 * sa - w * ca)])
        if signed_area(sp) < 0:
            sp = sp[::-1]
        shapes.append((sp, []))
    V, F, N = extrude(shapes, 0.08)
    to_glb(V, F, N, hsv(0.12, 0.9, 1.0), (1.0, 0.55, 0.12), 0.9, 0.25, os.path.join(OUT_DIR, "chakra.glb"))
    manifest["chakra"] = {"tris": int(len(F))}
    tri_total += len(F)

    with open(MANIFEST, "w") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)

    tris = [v["tris"] for v in manifest["latin"].values()] + [v["tris"] for v in manifest["deva"].values()]
    bad = [k for k, v in {**{"en_" + a: b for a, b in manifest["latin"].items()}, **{"de_" + a: b for a, b in manifest["deva"].items()}}.items() if v["vol"] <= 0]
    print(f"glyph GLBs: {len(tris)}  tris avg {np.mean(tris):.0f}  min {min(tris)}  max {max(tris)}  total {tri_total}")
    print("fonts used (latin):", sorted({v['font'] for v in manifest['latin'].values()}))
    print("fonts used (deva):", sorted({v['font'] for v in manifest['deva'].values()}))
    print("non-positive volume (bad winding):", bad)


if __name__ == "__main__":
    main()
