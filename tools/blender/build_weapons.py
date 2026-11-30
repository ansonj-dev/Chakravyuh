"""Armoury weapons: Dhanush (bow), Gada (mace), Trishul. One palette material each, < 1500 triangles.
(The Sudarshan Chakra reuses assets/Models/glyphs/chakra.glb.)

Run inside Blender with CHARS_DIR set (MCP) or `blender --background --python tools/blender/build_weapons.py`.
Builds in a separate "Weapons" scene so the guardian scene is untouched. Origin = grip centre,
Blender +Z = weapon "up" (exported Y-up).
"""
import math
import os

import bpy

HERE = globals().get('CHARS_DIR') or os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'Models', 'weapons')
exec(compile(open(os.path.join(HERE, 'chars_lib.py'), encoding='utf8').read(), 'chars_lib.py', 'exec'), globals())

V = Vector
C('wood', (0.36, 0.18, 0.07), 0.0, 0.7)
C('bow_glow', (0.55, 1.0, 0.45), 0.0, 0.3, 1.0)
C('gada_glow', (1.0, 0.55, 0.15), 0.0, 0.3, 1.0)
C('tri_glow', (0.45, 0.8, 1.0), 0.0, 0.3, 1.0)
C('ruby', (1.0, 0.12, 0.2), 0.2, 0.2, 0.8)


def dhanush():
    ch = Char('dhanush', 'Dhanush')
    # recurve bow in the XZ plane (string on +X side)
    arc = []
    for i in range(13):
        t = i / 12 - 0.5
        z = t * 1.7
        x = -0.22 * math.cos(t * math.pi) + 0.12 * (abs(t) > 0.42) * (abs(t) - 0.42) * 12
        arc.append(V((x, 0, z)))
    ch.tube(arc, [0.022, 0.03, 0.036, 0.04, 0.045, 0.05, 0.055, 0.05, 0.045, 0.04, 0.036, 0.03, 0.022], 'gold', seg=6)
    ch.limb(V((-0.22, 0, -0.14)), V((-0.22, 0, 0.14)), 0.06, 0.06, 'leather', seg=8, joint=False)
    for s in (-1, 1):
        ch.cone(arc[0 if s < 0 else -1], arc[0 if s < 0 else -1] + V((0.05, 0, s * 0.14)), 0.03, 'gold_dk', seg=4)
        ch.ell(V((-0.2, 0, s * 0.42)), (0.05, 0.05, 0.07), 'ruby', seg=6, rings=4)
    ch.limb(arc[0], V((0.12, 0, 0)), 0.006, 0.006, 'white', seg=3, joint=False)
    ch.limb(V((0.12, 0, 0)), arc[-1], 0.006, 0.006, 'white', seg=3, joint=False)
    # nocked arrow
    ch.limb(V((0.14, 0, 0)), V((-0.85, 0, 0)), 0.012, 0.012, 'wood', seg=4, joint=False)
    ch.cone(V((-0.85, 0, 0)), V((-1.02, 0, 0)), 0.035, 'bow_glow', seg=4)
    for s in (-1, 1):
        ch.ribbon([V((0.12, 0, 0)), V((0.0, 0, s * 0.06))], [0.05, 0.03], (0, 1, 0), 'red_cloth', thick=0.006)
    return ch


def gada():
    ch = Char('gada', 'Gada')
    ch.limb(V((0, 0, -0.75)), V((0, 0, 0.35)), 0.045, 0.05, 'leather', seg=8, joint=False)
    for z in (-0.72, -0.35, 0.0, 0.3):
        ch.lathe((0, 0, z), [(-0.03, 0.06), (0.03, 0.065)], 'gold', seg=8)
    ch.ell(V((0, 0, -0.8)), 0.07, 'gold', seg=8, rings=4)
    # fluted head
    prof = [(0.32, 0.12), (0.42, 0.24), (0.56, 0.31), (0.72, 0.32), (0.88, 0.27), (1.0, 0.16), (1.06, 0.0)]
    ch.lathe((0, 0, 0), prof, 'gold_dk', seg=12)
    for k in range(8):
        a = TAU * k / 8
        d = V((math.cos(a), math.sin(a), 0))
        ch.tube([d * 0.2 + V((0, 0, 0.42)), d * 0.335 + V((0, 0, 0.64)), d * 0.25 + V((0, 0, 0.95))], [0.035, 0.05, 0.03], 'gold', seg=5)
    ch.lathe((0, 0, 0.62), [(-0.035, 0.335), (0.035, 0.335)], 'gada_glow', seg=12)
    ch.cone(V((0, 0, 1.03)), V((0, 0, 1.25)), 0.06, 'gold', seg=6)
    for k in range(4):
        a = TAU * k / 4 + 0.4
        ch.ell(V((math.cos(a) * 0.3, math.sin(a) * 0.3, 0.72)), 0.04, 'ruby', seg=5, rings=3)
    return ch


def trishul():
    ch = Char('trishul', 'Trishul')
    ch.limb(V((0, 0, -1.0)), V((0, 0, 0.75)), 0.03, 0.03, 'gold_dk', seg=6, joint=False)
    ch.limb(V((0, 0, -0.15)), V((0, 0, 0.15)), 0.045, 0.045, 'leather', seg=8, joint=False)
    ch.cone(V((0, 0, -1.0)), V((0, 0, -1.15)), 0.035, 'gold', seg=5)
    top = V((0, 0, 0.75))
    ch.ell(top, (0.09, 0.07, 0.07), 'gold', seg=8, rings=4)
    side = V((1, 0, 0))
    for s in (-1, 1):
        ch.tube(bez(top, top + side * s * 0.3 + V((0, 0, 0.02)), top + side * s * 0.28 + V((0, 0, 0.32)), 6), [0.035, 0.035, 0.032, 0.028, 0.022, 0.015], 'gold', seg=5)
        ch.cone(top + side * s * 0.28 + V((0, 0, 0.3)), top + side * s * 0.24 + V((0, 0, 0.55)), 0.04, 'tri_glow', seg=4)
    ch.limb(top, top + V((0, 0, 0.35)), 0.035, 0.03, 'gold', seg=5, joint=False)
    ch.cone(top + V((0, 0, 0.33)), top + V((0, 0, 0.7)), 0.055, 'tri_glow', seg=4)
    # damaru (small drum) tied below the head
    dm = top + V((0, 0, -0.22))
    ch.lathe(dm, [(-0.09, 0.08), (0, 0.02), (0.09, 0.08)], 'red_cloth', seg=8, rot=Matrix.Rotation(math.pi / 2, 3, 'Y'))
    ch.ribbon([dm + V((0, 0.03, 0)), dm + V((0.05, 0.04, -0.25))], [0.05, 0.02], (1, 0, 0), 'red_cloth', thick=0.008)
    return ch


def palette_material():
    n = G * PX
    imgs = {}
    for kind in ('base', 'mr', 'emit'):
        name = 'weapon_pal_' + kind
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
    mat = bpy.data.materials.get('weapon_palette') or bpy.data.materials.new('weapon_palette')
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


def export(ch, mat, scene, x):
    me = bpy.data.meshes.new('W_' + ch.key)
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
    ob = bpy.data.objects.get('W_' + ch.key)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
    ob = bpy.data.objects.new('W_' + ch.key, me)
    scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, ch.key + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
                              export_cameras=False, export_lights=False, export_animations=False, export_yup=True)
    ob.location = (x, 0, 1.2)  # lay out for viewing after export
    tris = sum(len(f.vertices) - 2 for f in me.polygons)
    return {'tris': tris, 'bytes': os.path.getsize(path)}


def main():
    prev = bpy.context.window.scene if bpy.context.window else None
    scene = bpy.data.scenes.get('Weapons') or bpy.data.scenes.new('Weapons')
    if bpy.context.window:
        bpy.context.window.scene = scene
    builds = [dhanush(), gada(), trishul()]
    mat = palette_material()
    rep = {ch.key: export(ch, mat, scene, i * 1.6) for i, ch in enumerate(builds)}
    if prev and bpy.context.window:
        bpy.context.window.scene = prev
    return rep


result = main()
