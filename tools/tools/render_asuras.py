"""Quick software preview (painter's algorithm) of the asura GLBs -> contact sheet PNG."""
import glob, math, os, sys
import numpy as np, trimesh
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(path):
    sc = trimesh.load(path, force='scene')
    T, C = [], []
    for name, g in sc.geometry.items():
        mt = g.visual.material
        col = np.array(mt.baseColorFactor[:3], float) / 255 if max(mt.baseColorFactor[:3]) > 1 else np.array(mt.baseColorFactor[:3], float)
        em = np.array(mt.emissiveFactor if mt.emissiveFactor is not None else [0, 0, 0], float) * 0.6
        T.append(g.vertices[g.faces]); C.append(np.tile(np.concatenate([col, em]), (len(g.faces), 1)))
    return np.concatenate(T), np.concatenate(C)
def render(path, yaw_deg, W=300, H=380):
    tri, col = load(path)
    a = math.radians(yaw_deg)
    R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    tri = tri @ R.T
    lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
    s = min(W * 0.9 / max(hi[0] - lo[0], 1e-6), H * 0.9 / max(hi[1] - lo[1], 1e-6))
    cx = (hi[0] + lo[0]) / 2
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
    L = np.array([0.4, 0.6, 0.7]); L /= np.linalg.norm(L)
    lam = np.clip(n @ L, 0, 1) * 0.65 + 0.35
    rgb = np.clip(col[:, :3] * lam[:, None] + col[:, 3:], 0, 1)
    depth = tri[:, :, 2].mean(1)
    order = np.argsort(depth)
    im = Image.new('RGB', (W, H), (26, 20, 32)); d = ImageDraw.Draw(im)
    for i in order:
        if n[i, 2] < -0.0 and False: continue
        pts = [(W / 2 + (v[0] - cx) * s, H - 14 - (v[1] - lo[1]) * s) for v in tri[i]]
        d.polygon(pts, fill=tuple(int(x * 255) for x in rgb[i]))
    return im
if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(ROOT, 'assets/Models/asuras/*.glb')))
    yaw = float(sys.argv[1]) if len(sys.argv) > 1 else 25
    sub = sys.argv[2] if len(sys.argv) > 2 else ''
    files = [f for f in files if not sub or os.path.basename(f)[0] in sub]
    cols = 5 if len(files) > 5 else len(files); rows = math.ceil(len(files) / cols)
    sheet = Image.new('RGB', (cols * 300, rows * 380))
    for i, f in enumerate(files):
        im = render(f, yaw); ImageDraw.Draw(im).text((8, 6), os.path.basename(f)[:-4], fill=(255, 220, 120))
        sheet.paste(im, ((i % cols) * 300, (i // cols) * 380))
    out = os.environ.get('OUTPNG', '/tmp/claude-0/-home-claude/8ab26831-5489-5fd1-9594-850277e08591/scratchpad/sheet.png')
    sheet.save(out); print(out, sheet.size)
