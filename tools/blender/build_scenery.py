"""Background scenery pieces (each < 2000 triangles, one palette material), placed by src/scenery.ts.

peak (unit jagged mountain, scaled per instance), temple (shikhara with lit windows), island (floating rock
with shrine + torches), pillar (8 m gate column with flame bowl), statue (seated yali lion), brazier.
Run inside Blender with CHARS_DIR set (MCP) or `blender --background --python tools/blender/build_scenery.py`.
Builds in a separate "Scenery" scene. Origin = base centre; Blender -Y = front (DCL +Z).
"""
import math
import os
import random

import bpy

HERE = globals().get('CHARS_DIR') or os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'Models', 'scenery')
exec(compile(open(os.path.join(HERE, 'chars_lib.py'), encoding='utf8').read(), 'chars_lib.py', 'exec'), globals())
V = Vector

C('stone', (0.34, 0.25, 0.22), 0.0, 0.85)
C('stone_dk', (0.17, 0.11, 0.11), 0.0, 0.9)
C('mtn_m', (0.22, 0.05, 0.07), 0.0, 0.95)
C('mtn_v', (0.13, 0.06, 0.19), 0.0, 0.95)
C('snow_v', (0.3, 0.18, 0.36), 0.0, 0.9)
C('lava', (1.0, 0.32, 0.08), 0.0, 0.5, 0.8)
C('window', (1.0, 0.68, 0.28), 0.0, 0.4, 1.0)
C('saffron', (1.0, 0.5, 0.08), 0.0, 0.8, 0.35)
C('moss', (0.16, 0.24, 0.11), 0.0, 0.9)
C('flame', (1.0, 0.5, 0.1), 0.0, 0.5, 1.0)
C('coal', (1.0, 0.25, 0.05), 0.0, 0.6, 0.9)


def jag_cone(ch, base, rings, color_fn, seg=7, seed=0):
    """rings: [(z, r)], bottom -> top; per-vertex random radius for a craggy silhouette."""
    rng = random.Random(seed)
    Vs, Fs = [], []
    idx = []
    for k, (z, r) in enumerate(rings):
        if r <= 0:
            idx.append([len(Vs)])
            Vs.append(V(base) + V((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), z)))
            continue
        row = []
        for i in range(seg):
            a = TAU * i / seg + rng.uniform(-0.25, 0.25)
            rr = r * rng.uniform(0.75, 1.2)
            row.append(len(Vs))
            Vs.append(V(base) + V((math.cos(a) * rr, math.sin(a) * rr, z + rng.uniform(-0.04, 0.04))))
        idx.append(row)
    for k in range(len(idx) - 1):
        A, B = idx[k], idx[k + 1]
        col = color_fn(k)
        for i in range(seg):
            if len(B) == 1:
                ch.add((Vs, [(A[i], A[(i + 1) % seg], B[0])]), col, smooth=False)
            else:
                ch.add((Vs, [(A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i])]), col, smooth=False)


def peak():
    ch = Char('peak', 'Peak')
    jag_cone(ch, (0, 0, 0), [(0, 1.0), (0.3, 0.78), (0.58, 0.5), (0.82, 0.22), (1.0, 0)],
             lambda k: ['mtn_m', 'mtn_m', 'mtn_v', 'snow_v'][k], seed=3)
    for i in range(4):  # glowing lava fissures
        a = TAU * i / 4 + 0.4
        p0 = V((math.cos(a) * 0.93, math.sin(a) * 0.93, 0.02))
        p1 = V((math.cos(a + 0.15) * 0.62, math.sin(a + 0.15) * 0.62, 0.42))
        ch.ribbon([p0, p0.lerp(p1, 0.5) + V((0.03, 0, 0)), p1], [0.05, 0.035, 0.0], V((-math.sin(a), math.cos(a), 0)), 'lava', thick=0.012)
    return ch


def temple():
    ch = Char('temple', 'Temple')
    ch.box((0, 0, 0.5), (5, 5, 1), 'stone_dk')
    ch.box((0, 0, 1.0 + 1.3), (3.6, 3.6, 2.6), 'stone')
    for side in range(4):
        a = TAU * side / 4
        n = V((math.cos(a), math.sin(a), 0))
        t = V((-math.sin(a), math.cos(a), 0))
        for k in (-1, 0, 1):
            c = n * 1.82 + t * k * 1.0 + V((0, 0, 2.2))
            rot = Matrix.Rotation(a, 3, 'Z')
            ch.box(c, (0.06, 0.42, 0.9 if k == 0 else 0.7), 'window', rot=rot)
    # shikhara: stepped curvilinear tower
    prof = []
    for i in range(9):
        t = i / 8
        prof.append((3.6 + t * 6.4, 1.75 * (1 - t) ** 0.8 + 0.25))
    prof.append((10.0, 0.0))
    ch.lathe((0, 0, 0), prof, 'stone', seg=8)
    for i in (1, 3, 5):  # glowing niches up the tower
        t = i / 8
        z = 3.6 + t * 6.4
        r = 1.75 * (1 - t) ** 0.8 + 0.25
        for side in range(4):
            a = TAU * side / 4 + math.pi / 8
            c = V((math.cos(a) * r, math.sin(a) * r, z))
            ch.box(c, (0.05, 0.3, 0.45), 'window', rot=Matrix.Rotation(a, 3, 'Z'))
    ch.ell((0, 0, 10.05), (0.55, 0.55, 0.22), 'gold_dk', seg=10, rings=4)
    ch.lathe((0, 0, 10.2), [(0, 0.22), (0.25, 0.28), (0.5, 0.12), (0.75, 0.0)], 'gold', seg=8)
    ch.limb(V((0, 0, 10.9)), V((0, 0, 11.9)), 0.03, 0.03, 'gold_dk', seg=4, joint=False)
    ch.ribbon([V((0, 0, 11.85)), V((0.5, -0.1, 11.7)), V((0.95, -0.15, 11.45))], [0.5, 0.42, 0.2], (0, 0, 1), 'saffron', thick=0.02)
    return ch


def island():
    ch = Char('island', 'Island')
    jag_cone(ch, (0, 0, 0), [(0, 4.2), (-1.4, 3.3), (-3.0, 2.0), (-4.6, 0.9), (-6.0, 0)],
             lambda k: ['stone', 'mtn_m', 'mtn_v', 'mtn_v'][k], seg=9, seed=7)
    ch.lathe((0, 0, -0.05), [(0, 4.3), (0.25, 4.1)], 'moss', seg=12)
    # shrine
    ch.box((0, 0, 0.6), (2.0, 2.0, 0.8), 'stone_dk')
    ch.box((0, 0, 1.5), (1.4, 1.4, 1.2), 'stone')
    ch.box((0, -0.71, 1.45), (0.5, 0.04, 0.8), 'window')
    ch.lathe((0, 0, 2.1), [(0, 0.95), (0.6, 0.7), (1.2, 0.3), (1.5, 0.0)], 'gold_dk', seg=8)
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        p = V((math.cos(a) * 3.3, math.sin(a) * 3.3, 0.2))
        ch.limb(p, p + V((0, 0, 1.6)), 0.07, 0.06, 'stone_dk', seg=5, joint=False)
        ch.lathe(p + V((0, 0, 1.6)), [(0, 0.12), (0.15, 0.2)], 'gold_dk', seg=6)
        ch.cone(p + V((0, 0, 1.72)), p + V((0, 0, 2.3)), 0.14, 'flame', seg=5)
    for i in range(6):  # dangling roots
        a = TAU * i / 6 + 0.2
        p = V((math.cos(a) * 2.6, math.sin(a) * 2.6, -1.6))
        ch.tube([p, p + V((0.1, 0, -1.2)), p + V((-0.1, 0.1, -2.4))], [0.08, 0.05, 0.0], 'moss', seg=4)
    return ch


def pillar():
    ch = Char('pillar', 'Pillar')
    ch.box((0, 0, 0.3), (1.2, 1.2, 0.6), 'stone_dk')
    ch.lathe((0, 0, 0.6), [(0, 0.48), (6.3, 0.4)], 'stone', seg=8)
    for z in (1.0, 2.6, 4.4, 6.2):
        ch.lathe((0, 0, z), [(-0.08, 0.5), (0.08, 0.52)], 'gold_dk', seg=8)
    ch.lathe((0, 0, 6.9), [(0, 0.42), (0.3, 0.62), (0.5, 0.66)], 'stone_dk', seg=8)
    ch.box((0, 0, 7.5), (1.3, 1.3, 0.2), 'gold_dk')
    ch.lathe((0, 0, 7.6), [(0, 0.2), (0.25, 0.45), (0.38, 0.5)], 'gold', seg=8)
    ch.ell((0, 0, 7.95), (0.4, 0.4, 0.12), 'coal', seg=8, rings=3)
    for i in range(3):
        a = TAU * i / 3
        ch.cone((math.cos(a) * 0.12, math.sin(a) * 0.12, 7.95), (math.cos(a) * 0.05, math.sin(a) * 0.05, 8.75 - i * 0.12), 0.2, 'flame', seg=5)
    # hanging bell-lamp on the front
    ch.limb(V((0, -0.55, 6.6)), V((0, -0.55, 6.1)), 0.015, 0.015, 'gold_dk', seg=3, joint=False)
    ch.lathe((0, -0.55, 5.8), [(0, 0.0), (0.12, 0.16), (0.3, 0.12), (0.32, 0.0)], 'window', seg=6)
    return ch


def statue():
    ch = Char('statue', 'Yali')
    ch.box((0, 0, 0.35), (1.4, 2.0, 0.7), 'stone_dk')
    ch.ell((0, 0.25, 1.25), (0.5, 0.7, 0.55), 'stone')           # haunch
    ch.ell((0, -0.25, 1.55), (0.45, 0.45, 0.7), 'stone')         # chest
    for s in (-1, 1):
        ch.limb(V((s * 0.28, -0.45, 1.3)), V((s * 0.3, -0.7, 0.72)), 0.14, 0.12, 'stone', seg=6)
        ch.ell(V((s * 0.3, -0.8, 0.75)), (0.15, 0.2, 0.08), 'stone', seg=6, rings=3)
        ch.ell(V((s * 0.38, 0.45, 0.85)), (0.18, 0.4, 0.15), 'stone', seg=6, rings=4)
    hc = V((0, -0.45, 2.25))
    ch.ell(hc, (0.38, 0.38, 0.36), 'stone')
    ch.ell(hc + V((0, -0.32, -0.08)), (0.22, 0.2, 0.17), 'stone', seg=8, rings=4)
    for i in range(16):  # mane
        a = TAU * i / 16
        d = V((math.cos(a), 0.35, math.sin(a))).normalized()
        ch.cone(hc + V((math.cos(a) * 0.3, 0.05, math.sin(a) * 0.3)), hc + d * 0.72, 0.12, 'gold_dk', seg=4)
    for s in (-1, 1):
        ch.ell(hc + V((s * 0.15, -0.33, 0.1)), 0.05, 'window', seg=5, rings=3)
        ch.cone(hc + V((s * 0.07, -0.47, -0.12)), hc + V((s * 0.07, -0.48, -0.26)), 0.03, 'bone', seg=3)
        ch.tube(bez(hc + V((s * 0.18, 0, 0.3)), hc + V((s * 0.35, 0.1, 0.65)), hc + V((s * 0.25, 0.25, 0.85)), 4), [0.06, 0.05, 0.03, 0.0], 'gold', seg=4)
    ch.tube(bez(V((0, 0.85, 1.0)), V((0, 1.2, 1.8)), V((0, 0.8, 2.4)), 5), [0.08, 0.07, 0.06, 0.05, 0.0], 'stone', seg=5)
    ch.lathe((0, -0.3, 1.95), [(0, 0.32), (0.06, 0.34)], 'gold', seg=10)  # collar
    return ch


def brazier():
    ch = Char('brazier', 'Brazier')
    for i in range(3):
        a = TAU * i / 3
        ch.limb(V((math.cos(a) * 0.45, math.sin(a) * 0.45, 0)), V((math.cos(a) * 0.2, math.sin(a) * 0.2, 1.05)), 0.04, 0.04, 'gold_dk', seg=4, joint=False)
    ch.lathe((0, 0, 0.95), [(0, 0.12), (0.12, 0.42), (0.35, 0.58), (0.42, 0.6)], 'gold', seg=10)
    ch.ell((0, 0, 1.33), (0.5, 0.5, 0.1), 'coal', seg=10, rings=3)
    ch.lathe((0, 0, 0.0), [(0, 0.5), (0.08, 0.45)], 'stone_dk', seg=8)
    return ch


def palette_material():
    n = G * PX
    imgs = {}
    for kind in ('base', 'mr', 'emit'):
        name = 'scenery_pal_' + kind
        img = bpy.data.images.get(name)
        if img:
            bpy.data.images.remove(img)
        img = bpy.data.images.new(name, n, n, alpha=False)
        if kind == 'mr':
            img.colorspace_settings.name = 'Non-Color'
        px = [0.0] * (n * n * 4)
        for nm in PAL_NAMES:
            idx, rgb, metal, rough, emit = PAL[nm]
            c = rgb if kind == 'base' else (0.0, rough, metal) if kind == 'mr' else tuple(v * emit for v in rgb)
            gx, gy = idx % G, idx // G
            for y in range(gy * PX, gy * PX + PX):
                for x in range(gx * PX, gx * PX + PX):
                    o = (y * n + x) * 4
                    px[o:o + 4] = [c[0], c[1], c[2], 1.0]
        img.pixels.foreach_set(px)
        img.pack()
        imgs[kind] = img
    mat = bpy.data.materials.get('scenery_palette') or bpy.data.materials.new('scenery_palette')
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    tex = {}
    for kind in imgs:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = imgs[kind]
        t.interpolation = 'Closest'
        tex[kind] = t
    nt.links.new(tex['base'].outputs['Color'], bsdf.inputs['Base Color'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(tex['mr'].outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    nt.links.new(tex['emit'].outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = 4.0
    return mat


def export(ch, mat, scene):
    me = bpy.data.meshes.new('SC_' + ch.key)
    V_, F_, C_, S_ = [], [], [], []
    for p in ch.parts.values():
        o = len(V_)
        V_ += p['v']
        F_ += [tuple(i + o for i in f) for f in p['f']]
        C_ += p['c']
        S_ += p['s']
    me.from_pydata(V_, [], F_)
    me.update(calc_edges=True)
    me.materials.append(mat)
    uv = me.uv_layers.new(name='UVMap')
    for poly, ci, sm in zip(me.polygons, C_, S_):
        poly.use_smooth = sm
        for li in poly.loop_indices:
            uv.data[li].uv = (((ci % G) + 0.5) / G, ((ci // G) + 0.5) / G)
    me.validate()
    old = bpy.data.objects.get('SC_' + ch.key)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    ob = bpy.data.objects.new('SC_' + ch.key, me)
    scene.collection.objects.link(ob)
    # the exporter may read another scene's selection: clear every view layer first
    for sc_ in bpy.data.scenes:
        for vl in sc_.view_layers:
            for o in list(vl.objects):
                if o is not None and o.name in bpy.data.objects:
                    o.select_set(False, view_layer=vl)
    ob.select_set(True, view_layer=scene.view_layers[0])
    bpy.context.view_layer.objects.active = ob
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, ch.key + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
                              export_cameras=False, export_lights=False, export_animations=False, export_yup=True)
    xs = [v[0] for v in V_]; ys = [v[1] for v in V_]; zs = [v[2] for v in V_]
    return {'tris': sum(len(f.vertices) - 2 for f in me.polygons), 'bytes': os.path.getsize(path),
            'size': [round(max(xs) - min(xs), 2), round(max(zs) - min(zs), 2), round(max(ys) - min(ys), 2)],
            'zmin': round(min(zs), 2), 'zmax': round(max(zs), 2)}


def main():
    scene = bpy.data.scenes.get('Scenery') or bpy.data.scenes.new('Scenery')
    if bpy.context.window:
        bpy.context.window.scene = scene
    builds = [peak(), temple(), island(), pillar(), statue(), brazier()]
    mat = palette_material()
    return {ch.key: export(ch, mat, scene) for ch in builds}


result = main()
