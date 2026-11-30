"""Small procedural-modelling kit used by gen_asuras.py (numpy + trimesh only)."""
import math
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial

V = lambda *a: np.array(a, dtype=float)


def norm(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else V(0, 1, 0)


def basis(z):
    z = norm(z)
    a = V(1, 0, 0) if abs(z[0]) < 0.9 else V(0, 1, 0)
    x = norm(np.cross(a, z))
    y = np.cross(z, x)
    return x, y, z


def rotm(rx=0, ry=0, rz=0):
    rx, ry, rz = map(math.radians, (rx, ry, rz))
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def mk(v, f):
    return trimesh.Trimesh(vertices=np.array(v, float), faces=np.array(f, int), process=False)


_ICO = {1: trimesh.creation.icosphere(subdivisions=1), 2: trimesh.creation.icosphere(subdivisions=2)}


def ell(c, r, rot=(0, 0, 0), sub=1):
    s = _ICO[sub].copy()
    r = V(*r) if not np.isscalar(r) else V(r, r, r)
    v = s.vertices * r
    v = v @ rotm(*rot).T + V(*c)
    return mk(v, s.faces)


def box(c, size, rot=(0, 0, 0)):
    b = trimesh.creation.box(extents=size)
    v = b.vertices @ rotm(*rot).T + V(*c)
    return mk(v, b.faces)


def frustum(p0, p1, r0, r1, seg=8, cap=True):
    p0, p1 = V(*p0), V(*p1)
    d = p1 - p0
    if np.linalg.norm(d) < 1e-9:
        return None
    x, y, z = basis(d)
    r0 = max(r0, 1e-4)
    r1 = max(r1, 1e-4)
    ang = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    ring = np.stack([np.cos(ang), np.sin(ang)], 1)
    v0 = p0 + r0 * (ring[:, :1] * x + ring[:, 1:] * y)
    v1 = p1 + r1 * (ring[:, :1] * x + ring[:, 1:] * y)
    verts = np.vstack([v0, v1, p0[None], p1[None]])
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        faces += [[i, j, seg + j], [i, seg + j, seg + i]]
        if cap:
            faces += [[2 * seg, j, i], [2 * seg + 1, seg + i, seg + j]]
    return mk(verts, faces)


def cone(base, tip, r, seg=8):
    return frustum(base, tip, r, 0.0005, seg)


def torus(c, R, r, normal=(0, 1, 0), nu=18, nv=6, squash=1.0):
    x, y, z = basis(V(*normal))
    verts = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        ca, sa = math.cos(a), math.sin(a)
        for j in range(nv):
            b = 2 * math.pi * j / nv
            rr = R + r * math.cos(b)
            verts.append(V(*c) + x * rr * ca + y * rr * sa + z * r * squash * math.sin(b))
    faces = []
    for i in range(nu):
        for j in range(nv):
            a, b = i * nv + j, i * nv + (j + 1) % nv
            c2, d = ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv
            faces += [[a, b, d], [a, d, c2]]
    return mk(verts, faces)


def chain(pts, radii, seg=8, joints=True):
    out = []
    for i in range(len(pts) - 1):
        f = frustum(pts[i], pts[i + 1], radii[i], radii[i + 1], seg)
        if f is not None:
            out.append(f)
        if joints and i > 0:
            out.append(ell(pts[i], radii[i], sub=1))
    return out


def bezier(p0, p1, p2, n):
    p0, p1, p2 = V(*p0), V(*p1), V(*p2)
    return [(1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t * t * p2 for t in np.linspace(0, 1, n)]


def bezier3(p0, p1, p2, p3, n):
    p0, p1, p2, p3 = V(*p0), V(*p1), V(*p2), V(*p3)
    return [(1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3 for t in np.linspace(0, 1, n)]


class Mat:
    def __init__(self, name, rgb, metal=0.15, rough=0.7, em=None, emi=0.0, alpha=1.0):
        self.name, self.rgb, self.metal, self.rough, self.em, self.emi, self.alpha = name, rgb, metal, rough, em, emi, alpha

    def pbr(self):
        kw = dict(
            name=self.name,
            baseColorFactor=[self.rgb[0], self.rgb[1], self.rgb[2], self.alpha],
            metallicFactor=self.metal,
            roughnessFactor=self.rough,
        )
        if self.em is not None and self.emi > 0:
            em = np.array(self.em, float)
            e = em / max(em.max(), 1e-6) if self.emi >= 1 else np.clip(em * self.emi, 0, 1)
            kw['emissiveFactor'] = [float(e[0]), float(e[1]), float(e[2])]
        if self.alpha < 1:
            kw['alphaMode'] = 'BLEND'
        return PBRMaterial(**kw)


class Model:
    def __init__(self):
        self.parts = {}
        self.mats = {}

    def add(self, mesh, mat):
        if mesh is None:
            return
        if isinstance(mesh, (list, tuple)):
            for q in mesh:
                self.add(q, mat)
            return
        self.mats[mat.name] = mat
        self.parts.setdefault(mat.name, []).append(mesh)

    def tris(self):
        return sum(len(m.faces) for ms in self.parts.values() for m in ms)

    def scene(self, scale=1.0):
        sc = trimesh.Scene()
        for name, ms in self.parts.items():
            mm = trimesh.util.concatenate(ms)
            mm.apply_scale(scale)
            mm.visual = trimesh.visual.TextureVisuals(material=self.mats[name].pbr())
            sc.add_geometry(mm, node_name=name, geom_name=name)
        return sc


def spikes(m, mat, c, r, n, length, seed=0, hemi=None, base=0.03, up_bias=0.0):
    """cones radiating from a sphere surface. hemi: vector - only directions with dot>0."""
    rng = np.random.default_rng(seed)
    got = 0
    c = V(*c)
    guard = 0
    while got < n and guard < n * 40:
        guard += 1
        d = norm(rng.normal(size=3) + V(0, up_bias, 0))
        if hemi is not None and np.dot(d, norm(V(*hemi))) < 0.1:
            continue
        L = length * rng.uniform(0.6, 1.2)
        m.add(cone(c + d * r * 0.85, c + d * (r + L), base * rng.uniform(0.8, 1.3), 6), mat)
        got += 1


def horn(m, mat, root, out, up, curl, r0=0.05, n=6, length=0.5):
    """curved horn: root point, 'out' direction, 'up' direction."""
    root, out, up = V(*root), norm(V(*out)), norm(V(*up))
    p0 = root
    p1 = root + out * length * 0.55
    p2 = root + out * length * 0.7 + up * length * 0.75
    p3 = root + out * length * 0.35 * (1 - curl) + up * length * 1.1
    pts = bezier3(p0, p1, p2, p3, n)
    rad = [r0 * (1 - i / (n - 0.6)) + 0.004 for i in range(n)]
    m.add(chain(pts, rad, 7), mat)
