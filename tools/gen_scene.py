#!/usr/bin/env python3
"""Generate assets/scene/main.composite (all static scenery) + src/generated/layout.ts (shared constants).

Static entities live in the composite (Creator Hub friendly, grouped under named parents);
src/ only holds behaviour, runtime-spawned entities and UI.
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout as L  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLYPHS = json.load(open(os.path.join(ROOT, "tools", "out", "glyph_manifest.json")))
rnd = random.Random(7)

NAME_SCHEMA = {"type": "object", "properties": {"value": {"type": "string", "serializationType": "utf8-string"}}, "serializationType": "map"}

comps = {}   # component name -> {entityId: json}
_next = [512]
count = {"entities": 0}


def put(cname, eid, data):
    comps.setdefault(cname, {})[str(eid)] = {"json": data}


def quat_yaw(deg):
    h = math.radians(deg) / 2
    return {"x": 0, "y": math.sin(h), "z": 0, "w": math.cos(h)}


def quat_euler(x, y, z):
    """Unity-style ZXY euler (degrees) -> quaternion"""
    hx, hy, hz = [math.radians(v) / 2 for v in (x, y, z)]
    cx, sx, cy, sy, cz, sz = math.cos(hx), math.sin(hx), math.cos(hy), math.sin(hy), math.cos(hz), math.sin(hz)
    return {
        "x": sx * cy * cz + cx * sy * sz,
        "y": cx * sy * cz - sx * cy * sz,
        "z": cx * cy * sz - sx * sy * cz,
        "w": cx * cy * cz + sx * sy * sz,
    }


def ent(name, pos=(0, 0, 0), rot=None, scale=(1, 1, 1), parent=0):
    eid = _next[0]
    _next[0] += 1
    count["entities"] += 1
    put("core::Transform", eid, {
        "position": {"x": round(pos[0], 4), "y": round(pos[1], 4), "z": round(pos[2], 4)},
        "scale": {"x": scale[0], "y": scale[1], "z": scale[2]},
        "rotation": rot or {"x": 0, "y": 0, "z": 0, "w": 1},
        "parent": parent,
    })
    put("core-schema::Name", eid, {"value": name})
    return eid


def mesh(eid, kind, collider=None, cyl=None):
    if kind == "box":
        m = {"$case": "box", "box": {"uvs": []}}
        c = {"$case": "box", "box": {}}
    elif kind == "plane":
        m = {"$case": "plane", "plane": {"uvs": []}}
        c = {"$case": "plane", "plane": {}}
    elif kind == "sphere":
        m = {"$case": "sphere", "sphere": {}}
        c = {"$case": "sphere", "sphere": {}}
    else:
        cy = cyl or {}
        m = {"$case": "cylinder", "cylinder": cy}
        c = {"$case": "cylinder", "cylinder": cy}
    if kind is not None:
        put("core::MeshRenderer", eid, {"mesh": m})
    if collider is not None:
        put("core::MeshCollider", eid, {"collisionMask": collider, "mesh": c})


def pbr(eid, albedo=(0.1, 0.1, 0.1), emissive=None, intensity=1.0, metallic=0.2, rough=0.7, tex=None, etex=None, alpha=1.0):
    p = {"albedoColor": {"r": albedo[0], "g": albedo[1], "b": albedo[2], "a": alpha}, "metallic": metallic, "roughness": rough}
    if emissive is not None:
        p["emissiveColor"] = {"r": emissive[0], "g": emissive[1], "b": emissive[2]}
        p["emissiveIntensity"] = intensity
    if tex:
        p["texture"] = {"tex": {"$case": "texture", "texture": {"src": tex, "wrapMode": 0, "filterMode": 2}}}
    if etex:
        p["emissiveTexture"] = {"tex": {"$case": "texture", "texture": {"src": etex, "wrapMode": 0, "filterMode": 2}}}
    if alpha < 1.0:
        p["transparencyMode"] = 2
    put("core::Material", eid, {"material": {"$case": "pbr", "pbr": p}})


def gltf(eid, src, vis=0, invis=0):
    put("core::GltfContainer", eid, {"src": src, "visibleMeshesCollisionMask": vis, "invisibleMeshesCollisionMask": invis})


def rgb(h, s, v):
    import colorsys
    return colorsys.hsv_to_rgb(h % 1, s, v)


# --------------------------------------------------------------------------------------------
# colours per ring: blood crimson -> burning orange -> gold
# --------------------------------------------------------------------------------------------
RING_COL = [(0.95, 0.10, 0.18), (1.0, 0.25, 0.10), (1.0, 0.45, 0.08), (1.0, 0.62, 0.10), (1.0, 0.78, 0.22), (1.0, 0.92, 0.55)]


def main():
    # ---- Floor ---------------------------------------------------------------------------
    g_env = ent("Environment")
    fl = ent("Chakravyuh Floor", (L.CX, 0.02, L.CZ), quat_euler(90, 0, 0), (L.SIZE, L.SIZE, 1), g_env)
    mesh(fl, "plane", collider=2)
    pbr(fl, (1, 1, 1), emissive=(1, 1, 1), intensity=1.6, metallic=0.0, rough=0.95,
        tex="assets/Images/floor.jpg", etex="assets/Images/floor_emissive.jpg")

    # boundary colliders (invisible) so nobody wanders off the edge of the arena
    for nm, p, s in [("N", (L.SIZE - 0.5, 6, L.SIZE / 2), (1, 12, L.SIZE)), ("S", (0.5, 6, L.SIZE / 2), (1, 12, L.SIZE)),
                     ("E", (L.SIZE / 2, 6, L.SIZE - 0.5), (L.SIZE, 12, 1)), ("W", (L.SIZE / 2, 6, 0.5), (L.SIZE, 12, 1))]:
        e = ent(f"Boundary {nm}", p, scale=s, parent=g_env)
        mesh(e, None, collider=2)
        put("core::MeshCollider", e, {"collisionMask": 2, "mesh": {"$case": "box", "box": {}}})

    # ---- Giant backdrop chakras (rotated from code) -------------------------------------
    g_bd = ent("Backdrop")
    for nm, p, s in [("GiantChakra", (L.CX, 27, L.SIZE - 3.5), 42), ("ChakraSatellite_1", (11, 17, L.SIZE - 3.5), 17), ("ChakraSatellite_2", (L.SIZE - 11, 17, L.SIZE - 3.5), 17)]:
        e = ent(nm, p, scale=(s, s, 5), parent=g_bd)
        gltf(e, "assets/Models/glyphs/chakra.glb")

    # ---- Rock peaks outside the vyuha ------------------------------------------------------
    g_pk = ent("Rock Peaks")
    n_pk = 0
    for i in range(160):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(43, 60)
        x, z = L.CX + r * math.cos(a), L.CZ + r * math.sin(a)
        h = rnd.uniform(5, 15) * (1.0 + (r - 43) / 40)
        w = rnd.uniform(1.8, 4.2) * (h / 9)
        if x - w < 1.2 or x + w > L.SIZE - 1.2 or z - w < 1.2 or z + w > L.SIZE - 1.2:
            continue
        e = ent(f"Peak {n_pk}", (x, h / 2, z), scale=(w, h, w), parent=g_pk)
        mesh(e, "cylinder", collider=None, cyl={"radiusTop": 0.0, "radiusBottom": 1.0})
        put("core::MeshCollider", e, {"collisionMask": 2, "mesh": {"$case": "cylinder", "cylinder": {"radiusTop": 0.0, "radiusBottom": 1.0}}})
        pbr(e, (0.07 + rnd.random() * 0.03, 0.03, 0.05), emissive=(0.5, 0.08, 0.05), intensity=0.25 * rnd.random(), metallic=0.0, rough=1.0)
        n_pk += 1
        if n_pk >= 34:
            break

    # ---- Walls ------------------------------------------------------------------------------
    letters = [chr(65 + i) for i in range(26)]
    seal_letter = [g[-1] for g in L.GROUPS]   # E J N R V Y
    wall_meta = []
    for k, rw in enumerate(L.WALL_R):
        n, _, th0 = L.gate_snapped(k)
        step = 2 * math.pi / n
        chord = 2 * rw * math.sin(step / 2)
        col = RING_COL[k]
        g = ent(f"Wall Ring {k + 1}")
        for i in range(n):
            th = th0 + i * step
            x, z = L.pol(rw, th)
            yaw = 90 - math.degrees(th)
            q = quat_yaw(yaw)
            nx, nz = math.cos(th), math.sin(th)
            if i == 0:
                continue  # the gate gap (filled by the GateSeal)
            L_idx = (i + 5 * k) % 26
            let = letters[L_idx]
            slab = ent(f"R{k + 1} S{i:03d} Slab", (x, L.WALL_H / 2, z), q, (chord * 1.05, L.WALL_H, L.WALL_T), g)
            mesh(slab, "box", collider=3)
            pbr(slab, (0.07, 0.03, 0.06), emissive=col, intensity=0.06, metallic=0.5, rough=0.55)
            # top glow strip
            st = ent(f"R{k + 1} S{i:03d} Crown", (x, L.WALL_H + 0.08, z), q, (chord * 1.05, 0.16, L.WALL_T + 0.24), g)
            mesh(st, "box")
            pbr(st, col, emissive=col, intensity=2.2, metallic=0.0, rough=0.3)
            # English letter facing outward
            S = 2.25
            e1 = ent(f"R{k + 1} S{i:03d} Letter {let} (EN)", (x + nx * (L.WALL_T / 2 + 0.16), 1.95, z + nz * (L.WALL_T / 2 + 0.16)), q, (S, S, 1), g)
            gltf(e1, f"assets/Models/glyphs/en_{let}.glb")
            # Devanagari letter facing inward
            e2 = ent(f"R{k + 1} S{i:03d} Letter {let} (DEV)", (x - nx * (L.WALL_T / 2 + 0.16), 1.95, z - nz * (L.WALL_T / 2 + 0.16)), quat_yaw(yaw + 180), (S, S, 1), g)
            gltf(e2, f"assets/Models/glyphs/de_{let}.glb")
        # gate seal (door) - root named GateSeal_k so code can lower it
        gx, gz = L.pol(rw, th0)
        gyaw = 90 - math.degrees(th0)
        door = ent(f"GateSeal_{k}", (gx, 0, gz), quat_yaw(gyaw), (1, 1, 1))
        dslab = ent("Seal Slab", (0, L.WALL_H / 2, 0), None, (chord * 1.05, L.WALL_H, L.WALL_T), door)
        mesh(dslab, "box", collider=3)
        pbr(dslab, (0.25, 0.02, 0.04), emissive=(1.0, 0.1, 0.1), intensity=0.9, metallic=0.2, rough=0.35)
        dcrown = ent("Seal Crown", (0, L.WALL_H + 0.12, 0), None, (chord * 1.05, 0.24, L.WALL_T + 0.3), door)
        mesh(dcrown, "box")
        pbr(dcrown, (1, 0.8, 0.3), emissive=(1, 0.75, 0.25), intensity=3.0, metallic=0.0, rough=0.2)
        sl = seal_letter[k]
        d1 = ent(f"Seal Glyph {sl} (EN)", (0, 1.9, L.WALL_T / 2 + 0.2), None, (2.7, 2.7, 1.3), door)
        gltf(d1, f"assets/Models/glyphs/en_{sl}.glb")
        d2 = ent(f"Seal Glyph {sl} (DEV)", (0, 1.9, -(L.WALL_T / 2 + 0.2)), quat_yaw(180), (2.7, 2.7, 1.3), door)
        gltf(d2, f"assets/Models/glyphs/de_{sl}.glb")
        wall_meta.append({"x": round(gx, 3), "z": round(gz, 3), "deg": L.GATE_DEG[k], "n": n})

    # ---- Braziers + banners in the yard ---------------------------------------------------
    g_br = ent("Braziers")
    for i in range(14):
        a = math.radians(-90 + 360 * (i + 0.5) / 14)
        if abs(((math.degrees(a) + 90 + 180) % 360) - 180) < 14:
            continue
        r = L.YARD_OUT + 0.6
        x, z = L.pol(r, a)
        ped = ent(f"Brazier {i} Pedestal", (x, 0.6, z), scale=(0.5, 1.2, 0.5), parent=g_br)
        mesh(ped, "cylinder", collider=2, cyl={"radiusTop": 1.0, "radiusBottom": 1.4})
        pbr(ped, (0.1, 0.05, 0.06), emissive=(1, 0.3, 0.05), intensity=0.15, metallic=0.6, rough=0.4)
        bowl = ent(f"Brazier {i} Bowl", (x, 1.3, z), scale=(0.95, 0.35, 0.95), parent=g_br)
        mesh(bowl, "cylinder", cyl={"radiusTop": 1.0, "radiusBottom": 0.55})
        pbr(bowl, (0.9, 0.55, 0.1), emissive=(1, 0.5, 0.1), intensity=0.6, metallic=0.9, rough=0.3)
        fl_ = ent(f"Flame_{i}", (x, 2.0, z), scale=(0.7, 1.5, 0.7), parent=g_br)
        mesh(fl_, "cylinder", cyl={"radiusTop": 0.0, "radiusBottom": 1.0})
        pbr(fl_, (1, 0.5, 0.1), emissive=(1, 0.45, 0.05), intensity=4.0, metallic=0.0, rough=1.0, alpha=0.85)

    g_bn = ent("War Banners")
    for i in range(12):
        a = math.radians(-90 + 360 * i / 12 + 5)
        r = L.YARD_OUT + 2.2
        x, z = L.pol(r, a)
        if x < 2.5 or x > L.SIZE - 2.5 or z < 2.5 or z > L.SIZE - 2.5:
            continue
        pole = ent(f"Banner {i} Pole", (x, 4.2, z), scale=(0.14, 8.4, 0.14), parent=g_bn)
        mesh(pole, "cylinder", cyl={"radiusTop": 1.0, "radiusBottom": 1.0})
        pbr(pole, (0.15, 0.1, 0.05), metallic=0.8, rough=0.4)
        yaw = 90 - math.degrees(a) + 90
        q = quat_yaw(yaw)
        fx, fz = x + math.cos(math.radians(yaw)) * 0.9, z - math.sin(math.radians(yaw)) * 0.9
        # flag cloth: a plane hanging from the pole top
        flag = ent(f"Banner {i} Cloth", (x, 6.9, z), q, (1.8, 2.6, 1), g_bn)
        # offset cloth sideways along its local x
        t = comps["core::Transform"][str(flag)]["json"]
        t["position"]["x"] = round(x + math.cos(math.radians(yaw)) * 0.95, 4)
        t["position"]["z"] = round(z - math.sin(math.radians(yaw)) * 0.95, 4)
        mesh(flag, "plane")
        pbr(flag, (0.7, 0.05, 0.1), emissive=(1, 0.15, 0.15), intensity=1.1, metallic=0.0, rough=0.9)

    # ---- Core arena: dais + pillars ---------------------------------------------------------
    g_core = ent("Boss Arena")
    dais = ent("BossDais", (L.CX, 0.22, L.CZ), scale=(4.2, 0.4, 4.2), parent=g_core)
    mesh(dais, "cylinder", collider=2, cyl={"radiusTop": 1.0, "radiusBottom": 1.05})
    pbr(dais, (0.12, 0.05, 0.06), emissive=(1, 0.55, 0.1), intensity=0.9, metallic=0.7, rough=0.3)
    for i in range(6):
        a = math.radians(30 + 60 * i)
        x, z = L.pol(L.CORE_R - 1.6, a)
        pil = ent(f"Core Pillar {i}", (x, 2.6, z), scale=(0.7, 5.2, 0.7), parent=g_core)
        mesh(pil, "cylinder", collider=2, cyl={"radiusTop": 0.85, "radiusBottom": 1.0})
        pbr(pil, (0.1, 0.04, 0.06), emissive=(1, 0.35, 0.1), intensity=0.2, metallic=0.6, rough=0.4)
        cap = ent(f"Core Pillar {i} Flame", (x, 5.6, z), scale=(0.55, 0.9, 0.55), parent=g_core)
        mesh(cap, "sphere")
        pbr(cap, (1, 0.7, 0.2), emissive=(1, 0.6, 0.15), intensity=5.0, metallic=0.0, rough=1.0)

    # ---- write composite ---------------------------------------------------------------------
    out = {"version": 1, "components": []}
    order = ["core::Transform", "core-schema::Name", "core::MeshRenderer", "core::MeshCollider", "core::Material", "core::GltfContainer"]
    for cname in order:
        if cname not in comps:
            continue
        c = {"name": cname, "data": comps[cname]}
        if cname == "core-schema::Name":
            c["jsonSchema"] = NAME_SCHEMA
        out["components"].append(c)
    os.makedirs(os.path.join(ROOT, "assets", "scene"), exist_ok=True)
    with open(os.path.join(ROOT, "assets", "scene", "main.composite"), "w") as f:
        json.dump(out, f, separators=(",", ":"))
    print("composite entities:", count["entities"], " next id:", _next[0])

    # ---- shared TS constants -----------------------------------------------------------------
    bounds = [L.corridor_bounds(g) for g in range(6)]
    ts = []
    ts.append("// AUTO-GENERATED by tools/gen_scene.py - do not edit by hand.")
    ts.append(f"export const CX = {L.CX}\nexport const CZ = {L.CZ}\nexport const SIZE = {L.SIZE}")
    ts.append(f"export const WALL_R = {json.dumps(L.WALL_R)}")
    ts.append(f"export const WALL_T = {L.WALL_T}\nexport const WALL_H = {L.WALL_H}\nexport const YARD_OUT = {L.YARD_OUT}\nexport const CORE_R = {round(L.CORE_R, 3)}")
    ts.append(f"export const GROUPS: string[][] = {json.dumps(L.GROUPS)}")
    ts.append(f"export const GROUP_BOUNDS: Array<[number, number]> = {json.dumps([[round(a, 3), round(b, 3)] for a, b in bounds])}")
    ts.append(f"export const GATES: Array<{{ x: number; z: number; deg: number }}> = {json.dumps([{k: v for k, v in w.items() if k != 'n'} for w in wall_meta])}")
    os.makedirs(os.path.join(ROOT, "src", "generated"), exist_ok=True)
    with open(os.path.join(ROOT, "src", "generated", "layout.ts"), "w") as f:
        f.write("\n".join(ts) + "\n")


if __name__ == "__main__":
    main()
