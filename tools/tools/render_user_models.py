import re, json, math, os, sys, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(__file__))
import render_asuras as R
from PIL import Image, ImageDraw
U = '/tmp/usr/Chakravyuh-main'
src = open(U + '/src/generated/models.ts').read()
M = {}
for m in re.finditer(r"^  (\w): \{ height: ([\d.]+), size: \[[^\]]*\], parts: \[(.*)\] \},?$", src, re.M):
    parts = re.findall(r"\{ part: '(\w+)', parent: (null|'\w+'), pos: \[([^\]]*)\] \}", m.group(3))
    M[m.group(1)] = [(p, None if par == 'null' else par.strip("'"), [float(x) for x in pos.split(',')]) for p, par, pos in parts]
def assemble(L):
    T, C = [], []
    off = {}
    for p, par, pos in M[L]:
        o = np.array(pos) + (off[par] if par else 0)
        off[p] = o
        sc = trimesh.load(f'{U}/assets/Models/monsters/{L}/{p}.glb', force='scene')
        for name, g in sc.geometry.items():
            g = g.copy()
            try: g.apply_transform(sc.graph.get(name)[0])
            except Exception: pass
            try:
                vc = g.visual.to_color().vertex_colors[:, :3] / 255.0
                fc = vc[g.faces].mean(1)
            except Exception:
                fc = np.full((len(g.faces), 3), 0.8)
            mt = g.visual.material
            bc = mt.baseColorFactor if getattr(mt, 'baseColorFactor', None) is not None else [200, 200, 200, 255]
            bc = np.array(bc[:3], float); bc = bc / 255 if bc.max() > 1 else bc
            em = np.array(mt.emissiveFactor if getattr(mt, 'emissiveFactor', None) is not None else [0, 0, 0], float) * 0.6
            T.append(g.vertices[g.faces] + o); C.append(np.concatenate([fc, np.tile(em*0, (len(g.faces), 1))], 1))
    return np.concatenate(T), np.concatenate(C)
R.load = None
def render(L, yaw, W=300, H=380):
    tri, col = assemble(L)
    a = math.radians(yaw)
    Rm = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    tri = tri @ Rm.T
    lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    s = min(W * .9 / max(hi[0] - lo[0], 1e-6), H * .9 / max(hi[1] - lo[1], 1e-6)); cx = (hi[0] + lo[0]) / 2
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
    Ld = np.array([.4, .6, .7]); Ld /= np.linalg.norm(Ld)
    lam = np.clip(n @ Ld, 0, 1) * .65 + .35
    rgb = np.clip(col[:, :3] * lam[:, None] + col[:, 3:], 0, 1)
    im = Image.new('RGB', (W, H), (26, 20, 32)); d = ImageDraw.Draw(im)
    for i in np.argsort(tri[:, :, 2].mean(1)):
        d.polygon([(W / 2 + (v[0] - cx) * s, H - 14 - (v[1] - lo[1]) * s) for v in tri[i]], fill=tuple(int(x * 255) for x in rgb[i]))
    return im, len(tri)
letters = sys.argv[1]
cols = 5; rows = math.ceil(len(letters) / cols)
sheet = Image.new('RGB', (cols * 300, rows * 380)); tot = {}
for i, L in enumerate(letters):
    im, n = render(L, 20); tot[L] = n
    ImageDraw.Draw(im).text((8, 6), f'{L} {n} tris', fill=(255, 220, 120)); sheet.paste(im, ((i % cols) * 300, (i // cols) * 380))
sheet.save(sys.argv[2]); print(tot)
