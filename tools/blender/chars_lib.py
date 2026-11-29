"""Low-poly character construction kit for Blender (run inside Blender via exec).

All characters share ONE material whose base-colour, metal/rough and emissive maps are a
16x16 swatch palette; every face is UV-mapped to the centre of its swatch.
Conventions: Blender Z-up, character faces -Y (= Decentraland +Z), feet at z = 0,
character's RIGHT side is -X.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

TAU = math.tau
G = 16          # palette grid (G x G swatches)
PX = 8          # pixels per swatch
EMIT_STRENGTH = 4.0

PAL_NAMES = []
PAL = {}        # name -> (index, rgb, metal, rough, emit)


def C(name, rgb=None, metal=0.0, rough=0.7, emit=0.0):
    """Register (or fetch) a palette swatch. emit 0..1 scales the emissive texel."""
    if name in PAL:
        return name
    if rgb is None:
        raise KeyError('unknown colour ' + name)
    PAL[name] = (len(PAL_NAMES), tuple(rgb), metal, rough, emit)
    PAL_NAMES.append(name)
    return name


# shared base colours
C('gold', (1.0, 0.74, 0.32), 1.0, 0.26)
C('gold_dk', (0.72, 0.48, 0.18), 1.0, 0.38)
C('iron', (0.16, 0.15, 0.15), 0.8, 0.5)
C('black', (0.03, 0.03, 0.035), 0.0, 0.8)
C('bone', (0.9, 0.85, 0.72), 0.0, 0.6)
C('white', (0.92, 0.92, 0.95), 0.0, 0.7)
C('leather', (0.22, 0.12, 0.07), 0.0, 0.8)
C('red_cloth', (0.55, 0.05, 0.07), 0.0, 0.85)
C('red_dk', (0.28, 0.03, 0.04), 0.0, 0.9)
C('gem_red', (1.0, 0.1, 0.08), 0.0, 0.3, 1.0)
C('eye_red', (1.0, 0.25, 0.1), 0.0, 0.3, 1.0)
C('eye_gold', (1.0, 0.8, 0.2), 0.0, 0.3, 1.0)
C('mouth', (0.08, 0.01, 0.01), 0.0, 0.9)


# =========================================================================================
# geometry generators -> (verts, faces)
# =========================================================================================
def _connect(rings, V, F, seg):
    for A, B in zip(rings, rings[1:]):
        if len(A) == 1 and len(B) == 1:
            continue
        if len(A) == 1:
            for i in range(seg):
                F.append((A[0], B[(i + 1) % seg], B[i]))
        elif len(B) == 1:
            for i in range(seg):
                F.append((A[i], A[(i + 1) % seg], B[0]))
        else:
            for i in range(seg):
                F.append((A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i]))


def _caps(rings, V, F, seg, c0, c1):
    if len(rings[0]) > 1:
        c = len(V)
        V.append(Vector(c0))
        F.extend((c, rings[0][(i + 1) % seg], rings[0][i]) for i in range(seg))
    if len(rings[-1]) > 1:
        c = len(V)
        V.append(Vector(c1))
        F.extend((c, rings[-1][i], rings[-1][(i + 1) % seg]) for i in range(seg))


def lathe(profile, seg=10, sx=1.0, sy=1.0, phase=0.0, cap=True):
    """Surface of revolution about +Z. profile: [(z, r), ...] bottom to top."""
    V, F, rings = [], [], []
    for z, r in profile:
        if r < 1e-5:
            rings.append([len(V)])
            V.append(Vector((0, 0, z)))
        else:
            idx = []
            for i in range(seg):
                a = TAU * i / seg + phase
                idx.append(len(V))
                V.append(Vector((math.cos(a) * r * sx, math.sin(a) * r * sy, z)))
            rings.append(idx)
    _connect(rings, V, F, seg)
    if cap:
        _caps(rings, V, F, seg, (0, 0, profile[0][0]), (0, 0, profile[-1][0]))
    return V, F


def ellipsoid(rx, ry, rz, seg=10, rings=6):
    prof = [(-rz * math.cos(math.pi * k / rings), math.sin(math.pi * k / rings)) for k in range(rings + 1)]
    return lathe(prof, seg, rx, ry, cap=False)


def tube(pts, rad, seg=8, cap=True):
    """Tube swept along pts with per-point radius (parallel-transport frames)."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    rad = rad if isinstance(rad, (list, tuple)) else [rad] * n
    T = []
    for i in range(n):
        t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        T.append(t.normalized())
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = [(up - T[0] * up.dot(T[0])).normalized()]
    for i in range(1, n):
        nv = N[-1] - T[i] * N[-1].dot(T[i])
        N.append(nv.normalized() if nv.length > 1e-6 else N[-1])
    V, F, rings = [], [], []
    for i in range(n):
        r = rad[i]
        if r < 1e-5:
            rings.append([len(V)])
            V.append(pts[i].copy())
            continue
        Bv = T[i].cross(N[i])
        idx = []
        for k in range(seg):
            a = TAU * k / seg
            idx.append(len(V))
            V.append(pts[i] + (N[i] * math.cos(a) + Bv * math.sin(a)) * r)
        rings.append(idx)
    _connect(rings, V, F, seg)
    if cap:
        _caps(rings, V, F, seg, pts[0], pts[-1])
    return V, F


def ribbon(pts, widths, side, thick=0.02):
    """Flat strip along pts; `side` (vector or per-point list) gives the width direction."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    V, F = [], []
    for i in range(n):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        s = Vector(side[i] if isinstance(side, list) else side)
        s = s - t * s.dot(t)
        s = s.normalized() if s.length > 1e-6 else Vector((1, 0, 0))
        nn = t.cross(s).normalized()
        w = widths[i] if isinstance(widths, (list, tuple)) else widths
        th = thick[i] if isinstance(thick, (list, tuple)) else thick
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            V.append(pts[i] + s * (a * w / 2) + nn * (b * th / 2))
    for i in range(n - 1):
        a, b = 4 * i, 4 * (i + 1)
        for k in range(4):
            k2 = (k + 1) % 4
            F.append((a + k, a + k2, b + k2, b + k))
    F.append((0, 3, 2, 1))
    e = 4 * (n - 1)
    F.append((e, e + 1, e + 2, e + 3))
    return V, F


def box(sx, sy, sz):
    V = [Vector((x * sx / 2, y * sy / 2, z * sz / 2)) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
    F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return V, F


def align_z(d):
    """Rotation matrix taking +Z to direction d."""
    return Vector((0, 0, 1)).rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()


def fib_dirs(n):
    out = []
    g = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - z * z)
        out.append(Vector((math.cos(g * i) * r, math.sin(g * i) * r, z)))
    return out


def bez(p0, p1, p2, n=6, p3=None):
    """Points on a quadratic (or cubic when p3 given) Bezier."""
    p0, p1, p2 = Vector(p0), Vector(p1), Vector(p2)
    out = []
    for i in range(n):
        t = i / (n - 1)
        if p3 is None:
            out.append(p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t)
        else:
            q = Vector(p3)
            out.append(p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + q * t ** 3)
    return out


# =========================================================================================
# Character accumulator
# =========================================================================================
class Char:
    def __init__(self, key, name):
        self.key = key
        self.name = name
        self.parts = {}
        self.pivots = {'body': Vector((0, 0, 0))}
        self.parents = {}          # part -> parent part (default: root)
        self.body_group = 'body'   # where geometry added to 'body' actually goes
        self.rng = random.Random(hash(key) & 0xFFFF)

    # -- raw add ---------------------------------------------------------------------------
    def add(self, VF, color, group='body', smooth=True, mat=None):
        if group == 'body':
            group = self.body_group
        V, F = VF
        if mat is not None:
            V = [mat @ v for v in V]
        p = self.parts.setdefault(group, {'v': [], 'f': [], 'c': [], 's': []})
        o = len(p['v'])
        p['v'].extend(V)
        p['f'].extend(tuple(i + o for i in f) for f in F)
        p['c'].extend([PAL[color][0]] * len(F))
        p['s'].extend([smooth] * len(F))

    # -- primitives ------------------------------------------------------------------------
    def ell(self, c, r, color, group='body', rot=None, seg=10, rings=6, smooth=True):
        r = (r, r, r) if isinstance(r, (int, float)) else r
        m = Matrix.Translation(Vector(c))
        if rot is not None:
            m = m @ Matrix.LocRotScale(None, rot, None) if not isinstance(rot, Matrix) else m @ rot
        self.add(ellipsoid(r[0], r[1], r[2], seg, rings), color, group, smooth, m)

    def limb(self, p0, p1, r0, r1, color, group='body', seg=8, joint=True):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        m = Matrix.Translation(p0) @ align_z(d)
        self.add(lathe([(0, r0), (d.length, r1)], seg), color, group, True, m)
        if joint:
            self.ell(p1, r1, color, group, seg=seg, rings=4)

    def cone(self, base, tip, r, color, group='body', seg=6, smooth=False):
        base, tip = Vector(base), Vector(tip)
        d = tip - base
        m = Matrix.Translation(base) @ align_z(d)
        self.add(lathe([(0, r), (d.length, 0)], seg), color, group, smooth, m)

    def tube(self, pts, rad, color, group='body', seg=8, smooth=True):
        self.add(tube(pts, rad, seg), color, group, smooth)

    def ribbon(self, pts, widths, side, color, group='body', thick=0.02, smooth=False):
        self.add(ribbon(pts, widths, side, thick), color, group, smooth)

    def box(self, c, size, color, group='body', rot=None):
        m = Matrix.Translation(Vector(c))
        if rot is not None:
            m = m @ Matrix.LocRotScale(None, rot, None)
        self.add(box(*size), color, group, False, m)

    def lathe(self, c, profile, color, group='body', seg=10, sx=1, sy=1, smooth=True, rot=None):
        m = Matrix.Translation(Vector(c))
        if rot is not None:
            m = m @ Matrix.LocRotScale(None, rot, None)
        self.add(lathe(profile, seg, sx, sy), color, group, smooth, m)

    # -- composite props -------------------------------------------------------------------
    def spikes(self, c, r, n, length, color, group='body', rad=None, hemi=None):
        c = Vector(c)
        for d in fib_dirs(n):
            if hemi is not None and d.dot(Vector(hemi)) < -0.1:
                continue
            self.cone(c + d * r * 0.9, c + d * (r + length), rad or length * 0.35, color, group)

    def spiked_ball(self, c, r, color, spike_color, group='body', n=18):
        self.ell(c, r, color, group, seg=12, rings=8)
        self.spikes(c, r, n, r * 0.55, spike_color, group, rad=r * 0.2)

    def flames(self, c, size, color, group='body', n=5, up=(0, 0, 1), seed=0):
        rng = random.Random(seed)
        c = Vector(c)
        up = Vector(up).normalized()
        for i in range(n):
            a = TAU * i / n + rng.random()
            off = Vector((math.cos(a), math.sin(a), 0)) * size * 0.35
            h = size * (0.9 + rng.random() * 0.8)
            tw = Vector((math.cos(a + 1.6), math.sin(a + 1.6), 0)) * size * 0.3
            pts = bez(c + off, c + off * 1.4 + up * h * 0.5 + tw, c + off * 0.3 + up * h - tw * 0.5, 5)
            self.ribbon(pts, [size * 0.45, size * 0.4, size * 0.3, size * 0.15, 0.0],
                        Vector((-math.sin(a), math.cos(a), 0)), color, group, thick=0.015)

    def wisps(self, c, radius, height, color, group='body', n=8, seed=1, width=0.12):
        rng = random.Random(seed)
        c = Vector(c)
        for i in range(n):
            a = TAU * i / n + rng.random() * 0.5
            r0 = radius * (0.6 + rng.random() * 0.5)
            p0 = c + Vector((math.cos(a) * r0, math.sin(a) * r0, 0))
            p1 = p0 + Vector((math.cos(a + 0.8) * 0.2, math.sin(a + 0.8) * 0.2, height * 0.5))
            p2 = p0 + Vector((math.cos(a + 1.6) * 0.1, math.sin(a + 1.6) * 0.1, height * (0.7 + rng.random() * 0.6)))
            self.ribbon(bez(p0, p1, p2, 5), [width, width * 0.9, width * 0.7, width * 0.4, 0],
                        Vector((-math.sin(a), math.cos(a), 0)), color, group, thick=0.012)

    def lightning(self, p0, p1, color, group='body', n=6, jitter=0.18, seed=2, r=0.025):
        rng = random.Random(seed)
        p0, p1 = Vector(p0), Vector(p1)
        pts = [p0]
        for i in range(1, n):
            t = i / n
            pts.append(p0.lerp(p1, t) + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * jitter)
        pts.append(p1)
        for a, b in zip(pts, pts[1:]):
            self.limb(a, b, r, r * 0.8, color, group, seg=4, joint=False)

    def waves(self, c, radius, height, colors, group='body', n=9, seed=3):
        """Curling water crests around a base."""
        rng = random.Random(seed)
        c = Vector(c)
        for i in range(n):
            a = TAU * i / n + rng.random() * 0.3
            dirv = Vector((math.cos(a), math.sin(a), 0))
            tan = Vector((-math.sin(a), math.cos(a), 0))
            r0 = radius * (0.55 + rng.random() * 0.35)
            h = height * (0.6 + rng.random() * 0.6)
            pts = bez(c + dirv * r0 * 0.4, c + dirv * r0 * 1.2 + Vector((0, 0, h * 1.1)),
                      c + dirv * r0 * 0.95 + Vector((0, 0, h * 0.55)), 6, c + dirv * r0 * 0.7 + Vector((0, 0, h * 0.75)))
            self.tube(pts, [0.22 * radius / 1.2, 0.18 * radius / 1.2, 0.14, 0.1, 0.06, 0.02], colors[i % len(colors)], group, seg=7)
            # spray blob on crest
            self.ell(pts[2] + Vector((0, 0, 0.05)), (0.12, 0.12, 0.08), colors[(i + 1) % len(colors)], group, seg=6, rings=4)


    def chain(self, p0, p1, color, group='body', n=7, r=0.045):
        p0, p1 = Vector(p0), Vector(p1)
        for i in range(n):
            t = (i + 0.5) / n
            p = p0.lerp(p1, t)
            d = (p1 - p0).normalized()
            rot = align_z(d)
            if i % 2:
                rot = rot @ Matrix.Rotation(math.pi / 2, 4, 'Z')
            self.add(ellipsoid(r * 0.45, r * 1.0, r * 1.5, 6, 4), color, group, True, Matrix.Translation(p) @ rot)


# =========================================================================================
# Humanoid base body
# =========================================================================================
def humanoid(ch, skin, bulk=1.0, armor='gold', plate=None, legs='human', stance=0.05,
             armR=None, armL=None, chest='bare', belt=True, pauldrons=True, bracers=True,
             greaves=True, claws=True, skin2=None, foot='gold', arm_bulk=1.0, gut=0.0):
    """Builds legs, torso, arms (no head). Returns key points.
    armR/armL: (elbow, wrist) world points; default relaxed pose."""
    b = bulk
    s2 = skin2 or skin
    pts = {}
    # ---- legs ----
    for s, g in ((-1, 'legR'), (1, 'legL')):
        hip = Vector((s * 0.19 * b, 0, 1.38))
        knee = Vector((s * (0.24 * b + stance), -0.03, 0.78))
        ankle = Vector((s * (0.27 * b + stance * 1.6), 0.02, 0.16))
        ch.pivots[g] = hip
        if legs == 'bird':
            knee = Vector((s * (0.2 * b + stance), 0.12, 0.85))
            ankle = Vector((s * (0.22 * b + stance * 1.5), -0.05, 0.12))
            ch.limb(hip, knee, 0.16 * b, 0.08, skin, g)
            ch.limb(knee, ankle, 0.045, 0.04, foot, g, seg=6)
            for a in (-0.5, 0, 0.5):
                ch.cone(ankle, ankle + Vector((math.sin(a) * 0.22, -math.cos(a) * 0.3, -0.1)), 0.025, foot, g)
            ch.cone(ankle, ankle + Vector((0, 0.18, -0.1)), 0.02, foot, g)
            continue
        ch.limb(hip, knee, 0.16 * b, 0.12 * b, s2 if plate is None else plate, g)
        ch.limb(knee, ankle, 0.12 * b, 0.08 * b, s2, g)
        if legs == 'hoof':
            ch.lathe(ankle + Vector((0, -0.02, -0.16)), [(0, 0.12 * b), (0.12, 0.1 * b), (0.16, 0.08 * b)], 'black', g, seg=8)
        elif legs == 'lion':
            ch.ell(ankle + Vector((0, -0.1, -0.08)), (0.12 * b, 0.18 * b, 0.08), s2, g)
            for a in (-0.4, 0, 0.4):
                ch.cone(ankle + Vector((math.sin(a) * 0.1, -0.22, -0.08)), ankle + Vector((math.sin(a) * 0.12, -0.34, -0.12)), 0.03, 'gold', g)
        else:
            ch.ell(ankle + Vector((0, -0.1, -0.08)), (0.1 * b, 0.19 * b, 0.075), foot if greaves else s2, g)
            if claws:
                for a in (-0.45, 0, 0.45):
                    ch.cone(ankle + Vector((math.sin(a) * 0.08, -0.25, -0.1)), ankle + Vector((math.sin(a) * 0.1, -0.36, -0.13)), 0.03, 'gold', g)
        if greaves:
            ch.limb(knee.lerp(ankle, 0.15), knee.lerp(ankle, 0.92), 0.135 * b, 0.105 * b, armor, g, joint=False)
            ch.ell(knee + Vector((0, -0.06, 0)), (0.12 * b, 0.1, 0.11), armor, g, seg=8, rings=4)
            ch.cone(knee + Vector((0, -0.12, 0.02)), knee + Vector((0, -0.28, 0.12)), 0.05, armor, g)
            ch.cone(knee.lerp(ankle, 0.4) + Vector((s * 0.1 * b, 0, 0)), knee.lerp(ankle, 0.35) + Vector((s * 0.28 * b, 0, 0.1)), 0.04, armor, g)
        pts['ankle' + ('R' if s < 0 else 'L')] = ankle
    # ---- torso ----
    ch.ell((0, 0, 1.45), (0.3 * b, 0.21 * b, 0.19), s2)
    ch.ell((0, -0.01 - gut * 0.15, 1.74), (0.27 * b + gut * 0.2, 0.2 * b + gut * 0.25, 0.24 + gut * 0.08), skin)
    ch.ell((0, -0.02, 2.06), (0.42 * b, 0.26 * b, 0.27), skin if chest != 'plate' else (plate or armor))
    if chest == 'bare':
        for s in (-1, 1):
            ch.ell((s * 0.17 * b, -0.2 * b, 2.1), (0.16 * b, 0.09 * b, 0.12), skin)
        for z in (1.82, 1.7, 1.58):
            for s in (-1, 1):
                ch.ell((s * 0.07 * b, -0.18 * b - gut * 0.35, z), (0.06 * b, 0.05, 0.05), skin, seg=6, rings=4)
    elif chest == 'plate':
        ch.ell((0, -0.13 * b, 2.08), (0.36 * b, 0.17 * b, 0.22), armor, seg=10, rings=5)
        ch.ell((0, -0.28 * b, 2.06), (0.07, 0.05, 0.07), 'gem_red', seg=6, rings=4)
    ch.limb((0, 0, 2.25), (0, -0.02, 2.45), 0.11 * b, 0.1 * b, skin)
    ch.tube([(math.cos(a) * 0.15 * b, math.sin(a) * 0.13 * b - 0.02, 2.3) for a in [TAU * i / 10 for i in range(11)]], 0.025, armor, seg=5)
    if belt:
        ch.lathe((0, 0, 1.52), [(0, 0.31 * b + gut * 0.12), (0.14, 0.3 * b + gut * 0.15)], armor, seg=12, sy=0.75)
        ch.ell((0, -0.25 * b - gut * 0.2, 1.6), (0.14, 0.05, 0.13), armor, seg=8, rings=4)
        ch.ell((0, -0.3 * b - gut * 0.2, 1.6), (0.05, 0.03, 0.05), 'gem_red', seg=6, rings=4)
    pts['chest'] = Vector((0, -0.02, 2.06))
    pts['neck'] = Vector((0, -0.02, 2.45))
    # ---- arms ----
    ab = b * arm_bulk
    for s, g, pose in ((-1, 'armR', armR), (1, 'armL', armL)):
        sh = Vector((s * 0.47 * b, 0, 2.24))
        ch.pivots[g] = sh
        if pose is None:
            el = Vector((s * 0.64 * b, 0.03, 1.82))
            wr = Vector((s * 0.74 * b, -0.06, 1.45))
        else:
            el, wr = Vector(pose[0]), Vector(pose[1])
        ch.ell(sh, (0.16 * ab, 0.15 * ab, 0.15 * ab), skin, g)
        ch.limb(sh, el, 0.11 * ab, 0.09 * ab, skin, g)
        ch.limb(el, wr, 0.09 * ab, 0.065 * ab, skin, g)
        d = (wr - el).normalized()
        hand = wr + d * 0.08
        ch.ell(hand, (0.075 * ab, 0.06 * ab, 0.09 * ab), s2, g, rot=align_z(d).to_3x3() if False else None)
        for k in range(4):
            ch.cone(hand + d * 0.05 + Vector((s * 0.0, -0.03 + k * 0.02, 0)), hand + d * 0.17 + Vector((0, -0.04 + k * 0.025, 0)), 0.018, s2 if not claws else 'black', g, seg=4)
        if bracers:
            ch.limb(el.lerp(wr, 0.25), el.lerp(wr, 0.95), 0.1 * ab, 0.085 * ab, armor, g, joint=False)
            ch.cone(el.lerp(wr, 0.5) + Vector((s * 0.08, 0, 0)), el.lerp(wr, 0.4) + Vector((s * 0.25, 0, 0.08)), 0.04, armor, g)
        if pauldrons:
            pc = sh + Vector((s * 0.05, 0, 0.07))
            ch.ell(pc, (0.22 * ab, 0.21 * ab, 0.13), armor, g, seg=10, rings=5)
            ch.ell(pc + Vector((s * 0.06, 0, -0.08)), (0.2 * ab, 0.2 * ab, 0.08), plate or 'gold_dk', g, seg=8, rings=4)
            for k, (ox, oz) in enumerate(((0.05, 0.1), (0.15, 0.06), (0.0, 0.14))):
                ch.cone(pc + Vector((s * ox, (k - 1) * 0.08, oz * 0.5)), pc + Vector((s * (ox + 0.14), (k - 1) * 0.1, oz + 0.16)), 0.045, armor, g)
        pts['hand' + ('R' if s < 0 else 'L')] = hand
        pts['dir' + ('R' if s < 0 else 'L')] = d
    return pts


def head(ch, skin, c=(0, -0.03, 2.62), r=0.17, eyes='eye_red', eye_n=2, brow=True, nose=True, jaw=True):
    c = Vector(c)
    ch.ell(c, (r * 0.92, r, r * 1.08), skin)
    if jaw:
        ch.ell(c + Vector((0, -r * 0.35, -r * 0.55)), (r * 0.7, r * 0.6, r * 0.5), skin, seg=8, rings=5)
    if eye_n == 1:
        ch.ell(c + Vector((0, -r * 0.86, r * 0.15)), (r * 0.42, r * 0.2, r * 0.42), 'white', seg=10, rings=6)
        ch.ell(c + Vector((0, -r * 1.02, r * 0.15)), (r * 0.26, r * 0.08, r * 0.26), eyes, seg=8, rings=5)
        ch.ell(c + Vector((0, -r * 1.08, r * 0.15)), (r * 0.07, r * 0.04, r * 0.2), 'black', seg=6, rings=4)
    else:
        for s in (-1, 1):
            ch.ell(c + Vector((s * r * 0.36, -r * 0.88, r * 0.12)), (r * 0.17, r * 0.08, r * 0.09), eyes, seg=6, rings=4)
    if brow:
        ch.ribbon([c + Vector((-r * 0.7, -r * 0.88, r * 0.32)), c + Vector((0, -r * 1.0, r * 0.2)), c + Vector((r * 0.7, -r * 0.88, r * 0.32))],
                  r * 0.16, (0, 0, 1), skin, thick=r * 0.15)
    if nose:
        ch.cone(c + Vector((0, -r * 0.9, r * 0.05)), c + Vector((0, -r * 1.2, -r * 0.2)), r * 0.15, skin, seg=5)
    ch.ribbon([c + Vector((-r * 0.35, -r * 0.88, -r * 0.45)), c + Vector((r * 0.35, -r * 0.88, -r * 0.45))], r * 0.07, (0, 0, 1), 'mouth', thick=0.02)
    return c


def hair_mane(ch, c, r, color, n=16, length=0.6, spread=1.0, up=0.3, seed=4, rad=0.07, back=0.15):
    rng = random.Random(seed)
    c = Vector(c)
    for i in range(n):
        a = math.pi * (0.05 + 0.9 * i / max(1, n - 1))   # over the top and sides
        d = Vector((math.cos(a) * spread, back + rng.uniform(0, 0.25), math.sin(a) * 0.8 + up)).normalized()
        p0 = c + Vector((math.cos(a) * r * 0.8, r * 0.3, math.sin(a) * r * 0.8))
        L = length * (0.7 + rng.random() * 0.6)
        p1 = p0 + d * L * 0.5 + Vector((0, 0.05, -0.05))
        p2 = p0 + d * L + Vector((0, 0.15, -L * 0.5))
        ch.tube(bez(p0, p1, p2, 5), [rad, rad * 0.9, rad * 0.7, rad * 0.4, 0.0], color, seg=5)


def crown(ch, c, r, color='gold', n=7, h=0.22, gem='gem_red', tall=1.6):
    c = Vector(c)
    ch.lathe(c, [(0, r), (0.07, r * 1.03)], color, seg=12)
    for i in range(n):
        a = -math.pi / 2 + (i - (n - 1) / 2) * (math.pi * 0.9 / max(1, n - 1)) * 1.6
        p = c + Vector((math.cos(a) * r, math.sin(a) * r, 0.05))
        hh = h * (tall if i == n // 2 else 1.0 - abs(i - n // 2) * 0.08)
        ch.cone(p, p + Vector((math.cos(a) * 0.04, math.sin(a) * 0.04, hh)), 0.045, color)
    ch.ell(c + Vector((0, -r - 0.01, 0.06)), (0.05, 0.03, 0.05), gem, seg=6, rings=4)


def horns(ch, c, color='bone', span=0.35, rise=0.35, curl=0.15, r=0.06, fwd=0.0, n=6):
    c = Vector(c)
    for s in (-1, 1):
        p0 = c + Vector((s * 0.1, 0, 0.05))
        pts = bez(p0, p0 + Vector((s * span * 0.7, fwd, rise * 0.2)), p0 + Vector((s * span, fwd - 0.05, rise)), n,
                  p0 + Vector((s * (span - curl), fwd - 0.1, rise + curl)))
        ch.tube(pts, [r * (1 - i / (n - 1)) + 0.002 for i in range(n)], color, seg=6)


def skirt(ch, colors, z0=1.55, z1=0.75, r0=0.32, r1=0.45, n=12, jag=0.15, front=None, front_len=None,
          gold='gold', sy=0.78, seed=5, width=1.25, front_w=0.22):
    rng = random.Random(seed)
    for i in range(n):
        a = TAU * i / n + math.pi / 2
        dirv = Vector((math.cos(a), math.sin(a) * sy, 0))
        tan = Vector((-math.sin(a), math.cos(a) * sy, 0))
        zb = z1 - rng.random() * jag
        pts = [Vector((0, 0, z0)) + dirv * r0, Vector((0, 0, (z0 + zb) / 2)) + dirv * (r0 + r1) / 2 * 1.05, Vector((0, 0, zb)) + dirv * r1]
        w = TAU * r1 / n * width
        ch.ribbon(pts, [w * 0.8, w, w * (0.6 + rng.random() * 0.4)], tan, colors[i % len(colors)], thick=0.02)
    if front:
        fl = front_len if front_len is not None else z1 - 0.15
        p = [Vector((0, -r0 * sy - 0.03, z0)), Vector((0, -(r0 + r1) / 2 * sy - 0.05, (z0 + fl) / 2)), Vector((0, -r1 * sy - 0.05, fl))]
        ch.ribbon(p, [front_w, front_w * 1.05, front_w * 0.9], (1, 0, 0), front, thick=0.025)
        for s in (-1, 1):
            ch.ribbon([q + Vector((s * front_w * 0.5, -0.01, 0)) for q in p], 0.035, (1, 0, 0), gold, thick=0.035)
        ch.cone(p[-1] + Vector((0, 0, 0.05)), p[-1] + Vector((0, -0.01, -0.16)), 0.07, gold, seg=4)


def cape(ch, color, color2=None, top=2.25, bottom=0.08, w0=0.5, w1=0.95, n=7, back=0.25, jag=0.25, seed=6, flare=0.35):
    rng = random.Random(seed)
    color2 = color2 or color
    for i in range(n):
        t = (i / (n - 1)) * 2 - 1
        zb = bottom + rng.random() * jag
        p = bez((t * w0, back, top), (t * (w0 + w1) / 2, back + flare * 0.7, (top + zb) / 2), (t * w1, back + flare, zb), 5)
        w = (w0 + w1) / n * 1.1
        ch.ribbon(p, [w * 0.7, w * 0.9, w, w, w * 0.6], (1, 0, 0), color if i % 2 == 0 else color2, thick=0.02)


def robe(ch, colors, z0=1.6, r0=0.34, r1=0.7, n=16, jag=0.3, seed=7, sy=0.8, z1=0.05):
    skirt(ch, colors, z0=z0, z1=z1 + jag, r0=r0, r1=r1, n=n, jag=jag, seed=seed, sy=sy, width=1.35)


def sword(ch, grip, d, up, length, width, blade, flame=None, group='armR', curve=0.25, seed=8):
    """Curved sword from grip along d, curving toward `up`."""
    grip, d, up = Vector(grip), Vector(d).normalized(), Vector(up).normalized()
    side = d.cross(up)
    ch.limb(grip - d * 0.12, grip + d * 0.1, 0.035, 0.035, 'leather', group, seg=6, joint=False)
    ch.ribbon([grip + d * 0.1 - up * 0.12, grip + d * 0.1 + up * 0.12], 0.08, d, 'gold', group, thick=0.06)
    pts = []
    n = 7
    for i in range(n):
        t = i / (n - 1)
        pts.append(grip + d * (0.12 + length * t) + up * (curve * length * (t ** 2) - 0.02))
    ws = [width * (0.7 + 0.6 * math.sin(math.pi * min(1, t * 1.1))) if i < n - 1 else 0 for i, t in enumerate([i / (n - 1) for i in range(n)])]
    ch.ribbon(pts, ws, up, blade, group, thick=0.03)
    if flame:
        rng = random.Random(seed)
        for i in range(1, n - 1):
            p = pts[i] + up * ws[i] * 0.4
            ch.ribbon([p, p + up * (0.12 + rng.random() * 0.12) + d * 0.08, p + up * (0.25 + rng.random() * 0.15) + d * 0.14],
                      [0.07, 0.05, 0.0], side.cross(up) if False else d, flame, group, thick=0.012)


def trident(ch, base, top, shaft, prong, group='armR', glow=None):
    base, top = Vector(base), Vector(top)
    d = (top - base).normalized()
    side = d.cross(Vector((0, 1, 0))).normalized()
    ch.limb(base, top, 0.035, 0.035, shaft, group, seg=6, joint=False)
    ch.ell(top, 0.07, prong, group, seg=8, rings=4)
    ch.tube(bez(top - side * 0.28 + d * 0.05, top - side * 0.25 - d * 0.05, top, 4), 0.03, prong, group, seg=5)
    ch.tube(bez(top + side * 0.28 + d * 0.05, top + side * 0.25 - d * 0.05, top, 4), 0.03, prong, group, seg=5)
    for s in (-1, 0, 1):
        p = top + side * 0.27 * s + d * (0.05 if s else 0)
        ch.cone(p, p + d * (0.4 if s == 0 else 0.3), 0.045, prong, group, seg=4)
    if glow:
        for s in (-1, 1):
            ch.lightning(top + side * 0.27 * s, top + side * 0.45 * s + d * 0.35, glow, group, n=3, jitter=0.06, r=0.015, seed=9 + s)
