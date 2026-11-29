"""Build all 25 guardians in Blender and export one GLB each.

Run in Blender (MCP or `blender --background --python tools/blender/build_chars.py`).
Set ONLY = ['A', 'C'] before exec to rebuild a subset.
"""
import json
import os

import bpy
from mathutils import Matrix

HERE = globals().get('CHARS_DIR') or os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'Models', 'monsters')
for f in ('chars_lib.py', 'chars_defs.py'):
    exec(compile(open(os.path.join(HERE, f), encoding='utf8').read(), f, 'exec'), globals())

ONLY = globals().get('ONLY')
EXPORT = globals().get('EXPORT', True)
SPACING = 4.5


def build_all():
    chars = [b() for b in BUILDERS if ONLY is None or b.__name__[-1] in ONLY]
    return chars


def make_palette():
    n = G * PX
    imgs = {}
    for kind in ('base', 'mr', 'emit'):
        name = 'guardian_pal_' + kind
        img = bpy.data.images.get(name)
        if img is None or img.size[0] != n:
            if img:
                bpy.data.images.remove(img)
            img = bpy.data.images.new(name, n, n, alpha=False)
        if kind == 'mr':
            img.colorspace_settings.name = 'Non-Color'
        px = [0.0] * (n * n * 4)
        for nm in PAL_NAMES:
            idx, rgb, metal, rough, emit = PAL[nm]
            gx, gy = idx % G, idx // G
            if kind == 'base':
                c = rgb
            elif kind == 'mr':
                c = (0.0, rough, metal)
            else:
                c = tuple(v * emit for v in rgb)
            for y in range(gy * PX, gy * PX + PX):
                for x in range(gx * PX, gx * PX + PX):
                    o = (y * n + x) * 4
                    px[o:o + 4] = [c[0], c[1], c[2], 1.0]
        img.pixels.foreach_set(px)
        img.update()
        img.filepath_raw = os.path.join(HERE, name + '.png')  # source copy; the GLBs embed their own
        img.file_format = 'PNG'
        os.makedirs(OUT, exist_ok=True)
        img.save()
        imgs[kind] = img
    return imgs


def make_material(imgs):
    mat = bpy.data.materials.get('guardian_palette') or bpy.data.materials.new('guardian_palette')
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    def tex(img, y):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = img
        t.interpolation = 'Closest'
        t.location = (-500, y)
        return t
    tb, tm, te = tex(imgs['base'], 300), tex(imgs['mr'], 0), tex(imgs['emit'], -300)
    nt.links.new(tb.outputs['Color'], bsdf.inputs['Base Color'])
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    sep.location = (-250, 0)
    nt.links.new(tm.outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    nt.links.new(te.outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = EMIT_STRENGTH
    return mat


def clear_char(key):
    col = bpy.data.collections.get('G_' + key)
    if col:
        for o in list(col.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(col)


def to_objects(ch, mat, idx):
    clear_char(ch.key)
    col = bpy.data.collections.new('G_' + ch.key)
    parent_col = bpy.data.collections.get('Guardians') or bpy.data.collections.new('Guardians')
    if parent_col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(parent_col)
    parent_col.children.link(col)
    root = bpy.data.objects.new(ch.key + '_' + ch.name, None)
    root.empty_display_size = 0.4
    col.objects.link(root)
    tris = 0
    objs = {}
    for g, p in ch.parts.items():
        piv = ch.pivots.get(g, ch.pivots['body'])
        me = bpy.data.meshes.new(ch.key + '_' + g)
        me.from_pydata([v - piv for v in p['v']], [], p['f'])
        me.update(calc_edges=True)
        me.materials.append(mat)
        uv = me.uv_layers.new(name='UVMap')
        for poly, ci, sm in zip(me.polygons, p['c'], p['s']):
            poly.use_smooth = sm
            u = ((ci % G) + 0.5) / G
            v = ((ci // G) + 0.5) / G
            for li in poly.loop_indices:
                uv.data[li].uv = (u, v)
        me.validate()
        ob = bpy.data.objects.new(ch.key + '_' + g, me)
        ob['part'] = g
        objs[g] = ob
        col.objects.link(ob)
        tris += sum(len(f.vertices) - 2 for f in me.polygons)
    for g, ob in objs.items():
        par = ch.parents.get(g)
        piv = ch.pivots.get(g, ch.pivots['body'])
        if par in objs:
            ob.parent = objs[par]
            ob.location = piv - ch.pivots.get(par, ch.pivots['body'])
        else:
            ob.parent = root
            ob.location = piv
    # 5 x 5 grid like the reference sheet (A top-left), characters face -Y (toward a front camera)
    r, c = divmod(idx, 5)
    root.location = ((c - 2) * SPACING, 0, -(r - 2) * SPACING * 1.05 + 0)
    root['tris'] = tris
    # name label (Blender only, never exported)
    txt = bpy.data.curves.new(ch.key + '_label', 'FONT')
    txt.body = ch.key + '  ' + ch.name
    txt.size = 0.32
    txt.align_x = 'CENTER'
    lab = bpy.data.objects.new(ch.key + '_label', txt)
    lab.location = (0, -0.6, -0.45)
    lab.rotation_euler = (1.5708, 0, 0)
    lab.parent = root
    col.objects.link(lab)
    return root, tris


def export(ch, root):
    """One GLB per moving part, each with its origin at its joint: assets/Models/monsters/<K>/<part>.glb"""
    d = os.path.join(OUT, ch.key)
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith('.glb'):
            os.remove(os.path.join(d, f))
    total = 0
    for ob in [o for o in root.children_recursive if o.type == 'MESH']:
        par, mw = ob.parent, ob.matrix_world.copy()
        kids = list(ob.children)
        for k in kids:
            k['_mw'] = list(map(list, k.matrix_world))
            k.parent = None
            k.matrix_world = Matrix(k['_mw'])
        ob.parent = None
        ob.matrix_world = Matrix.Identity(4)
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        path = os.path.join(d, ob['part'] + '.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
                                  export_cameras=False, export_lights=False, export_animations=False,
                                  export_yup=True, export_texcoords=True, export_normals=True)
        total += os.path.getsize(path)
        ob.parent = par
        ob.matrix_world = mw
        for k in kids:
            k.parent = ob
            k.matrix_world = Matrix(k['_mw'])
            del k['_mw']
    return total


def bounds(ch):
    """Bounding box of all geometry in DCL axes (x = -bx, y = bz, z = -by)."""
    xs, ys, zs = [], [], []
    for g, p in ch.parts.items():
        for v in p['v']:
            xs.append(-v.x); ys.append(v.z); zs.append(-v.y)
    return [min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)]


def dcl(v):
    return [round(-v.x, 3), round(v.z, 3), round(-v.y, 3)]


def main():
    for o in ('Cube', 'Light', 'Camera'):
        ob = bpy.data.objects.get(o)
        if ob and ob.get('guardian_keep') is None and o == 'Cube':
            bpy.data.objects.remove(ob, do_unlink=True)
    # always build every character so palette indices stay identical across runs
    chars = [b() for b in BUILDERS]
    imgs = make_palette()
    mat = make_material(imgs)
    report = {}
    order = 'ABCDEFGHIJKLMNOPQRSTUVWXY'
    for ch in chars:
        if ONLY and ch.key not in ONLY:
            continue
        root, tris = to_objects(ch, mat, order.index(ch.key))
        lo, hi = bounds(ch)
        parts = []
        for g in ch.parts:
            piv = ch.pivots.get(g, ch.pivots['body'])
            par = ch.parents.get(g)
            rel = piv - ch.pivots.get(par, ch.pivots['body']) if par in ch.parts else piv
            parts.append({'part': g, 'parent': par if par in ch.parts else None, 'pos': dcl(rel)})
        info = {'name': ch.name, 'tris': tris, 'parts': parts,
                'height': round(hi[1], 2), 'size': [round(hi[0] - lo[0], 2), round(hi[1], 2), round(hi[2] - lo[2], 2)]}
        if EXPORT:
            info['bytes'] = export(ch, root)
        report[ch.key] = info
    man = os.path.join(HERE, 'manifest.json')
    old = json.load(open(man)) if os.path.exists(man) else {}
    old.update(report)
    json.dump(old, open(man, 'w'), indent=1)
    write_ts(old)
    return {k: (v['tris'], v.get('bytes')) for k, v in report.items()}


def write_ts(man):
    """src/generated/models.ts: what spawnMonster needs to assemble each guardian from its part GLBs."""
    lines = ['// GENERATED by tools/blender/build_chars.py: do not edit by hand.',
             '// Each guardian is assembled from part GLBs in assets/Models/monsters/<letter>/<part>.glb.',
             '// pos = the part\'s joint in its parent\'s space (metres, +Z forward, feet at y = 0).',
             'export interface ModelPart { part: string; parent: string | null; pos: [number, number, number] }',
             'export interface ModelDef { height: number; size: [number, number, number]; parts: ModelPart[] }',
             'export const MODELS: { [letter: string]: ModelDef } = {']
    for k in sorted(man):
        v = man[k]
        ps = ', '.join("{ part: '%s', parent: %s, pos: [%s] }" % (p['part'], ("'%s'" % p['parent']) if p['parent'] else 'null',
                                                                    ', '.join(str(c) for c in p['pos'])) for p in v['parts'])
        lines.append("  %s: { height: %s, size: [%s], parts: [%s] }," % (k, v['height'], ', '.join(str(c) for c in v['size']), ps))
    lines.append('}')
    open(os.path.join(ROOT, 'src', 'generated', 'models.ts'), 'w', encoding='utf8').write('\n'.join(lines) + '\n')


result = main()
