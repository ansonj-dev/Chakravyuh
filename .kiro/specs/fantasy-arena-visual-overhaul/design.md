# Design Document

## Overview

This milestone replaces the greybox arena with finished art, expands the plot to a 2x2 parcel block, fixes the pre-existing material overage, and adds three in-world narrative surfaces — without moving a single collider or changing a single gameplay constant.

The design is organised around one load-bearing decision: **the arena stays at its current coordinates and the new parcels become an apron around it.** Every other choice follows from that, because it is the only expansion shape that satisfies Requirement 3.1 (`Collider_Set` world positions preserved within 0.01 m) without rewriting and re-verifying the tested encounter.

Three mechanical rules govern the whole pass:

1. **Decouple colliders from art.** Collision lives on invisible, collider-only entities; art entities carry `collisionMask: 0`. Art can then be swapped freely.
2. **Runtime visuals stay runtime.** `makeEffect()` entities, the seal glow discs, and the KALI body/crown/weak point keep their primitives and are restyled through the existing `glow()` / `setBossLook()` / `setSealLook()` seams (Requirement 4.6). Static art goes into `main.composite` through Creator Hub MCP (Requirement 11.2).
3. **Measure, then record.** Every budget number in this document is a target. The ledger in `ART_DIRECTION.md` carries measurements from `get_scene_metrics`, not estimates.

### Language and tooling

- Scene code: TypeScript, SDK7 7.35.0, existing module layout.
- Static authoring: Creator Hub MCP (`set_component`, `create_entity`, `search_catalog`, `place_smart_item`, `set_scene_settings`).
- Custom models: Blender MCP (`mcp_blender_execute_blender_code`, `bpy`), exported to `assets/Models/`.
- Verification: `npm run build`, then `npm run start -- --mcp --skip-auth-screen true` with Explorer MCP on port 8123. The Creator Hub's own `launch_preview` is broken in this environment and is not used.

### Source-of-truth correction

The brief for this phase stated that `gameplay.ts` holds a stale `ALTAR_FIRE_POINT = Vector3.create(5, 1.3, 1.6)`. It does not. The current code already derives the beam origin from the altar's live `Transform`:

```ts
const ALTAR_ORB_LOCAL = Vector3.create(0, 1.12, 0.62)

function altarFirePoint(): Vector3 {
  const t = Transform.get(refs.altar)
  return Vector3.add(t.position, Vector3.rotate(ALTAR_ORB_LOCAL, t.rotation))
}
```

Requirement 3.5 is therefore already satisfied structurally: moving or rotating the altar keeps the beam attached to the orb. This design adds no fix, only Property 9 to keep it true. Section 11 records this.

---

## 1. Parcel expansion

### Decision: keep the arena at 8,8 and treat the new parcels as an apron

`layout.parcels = ["0,0","1,0","0,1","1,1"]`, `layout.base = "0,0"`. The scene's local space becomes x ∈ [0,32], z ∈ [0,32]. The arena stays exactly where it is, occupying x ∈ [0,16], z ∈ [0,16] (the `0,0` parcel). The remaining 768 m² becomes the **Approach Court**: an L-shaped apron on the +x and +z sides used for perimeter dressing (Requirement 5.4) and the backdrop silhouette.

**Why not re-centre to 16,16.** Re-centring is the aesthetically tidier option — 8 m of dressing on all four sides instead of 16 m on two. It costs:

- a +8/+8 shift on all ~29 composite entities, including every member of `Collider_Set`, which **directly contradicts Requirement 3.1's** "same world position recorded before the art pass, within 0.01 m";
- a rewrite of eight hard-coded constants in `gameplay.ts`, each a chance to desynchronise the danger-zone clamp from the real arena and silently change where the telegraph can land;
- re-verification of the whole encounter, which Requirement 11 exists to avoid.

Keeping the arena at 8,8 costs one thing: the arena is not centred in the plot, so the minimap and the scene thumbnail read off-centre and the `1,1` diagonal parcel is far from play. The design turns that into intent — the court becomes the approach the temple sits at the end of, not dead space.

### Consequences — complete list

**`src/game/gameplay.ts` hard-coded coordinates**

| Constant / site | Current | After | Reason |
|---|---|---|---|
| `SPAWN` | `(2, 0.1, 2)` | `(3, 0.1, 3)` | **Changes.** Requirement 1.2 demands ≥2 m clearance from every `Boundary_Collider_*`. With the colliders on the wall line (inner face ≈ x=0.5 / z=0.5), `(2,2)` clears by only ~1.5 m. `(3,3)` clears by ~2.5 m. Nominal value; the baseline capture (section 4) confirms the real faces, and if any face sits further in, the spawn moves to `(3.5, 0.1, 3.5)`. |
| `ARENA_MIN` / `ARENA_MAX` | `1.5` / `14.5` | unchanged | The danger-zone clamp must keep the telegraph inside the 16x16 arena, not the 32x32 plot. Widening it would let the zone spawn in the court where the player cannot be. |
| `bossBase` | read from `Transform.get(boss)` at setup | unchanged | Already derived, not hard-coded. The literal `(8, 0.34, 8)` initialiser is overwritten in `setupGame()`. |
| `zoneCenter` initialiser | `(8, 0, 8)` | unchanged | Arena centre, still correct. |
| `ZONE_Y` | `0.1` / `0.36` | unchanged | Depends on the dais top staying at y=0.34 — a constraint on the art (section 2), not a code change. |
| platform half-extent `2` in the WARNING `px`/`pz` test | `2` | unchanged | Depends on the dais keeping a 4 m square footprint (section 2). |
| `sendToEntrance()` `cameraTarget` | `(8, 1.5, 8)` | unchanged | Already the boss column at torso height; matches the new `scene.json` `cameraTarget`. |
| `makeEffect()` parking position | `(8, -5, 8)` | unchanged | Below the floor, inside bounds on x/z. |
| seal column `y: 3.1`, `scale (0.7, 6, 0.7)` | — | unchanged | Derived from each seal's `Transform`; seals do not move. |
| `fireBeam()` target `bossBase.y + 3.8` | — | unchanged | Derived; matches `KALI_WeakPoint` local y. |
| `ALTAR_ORB_LOCAL` | `(0, 1.12, 0.62)` | unchanged | Model-local, transform-composed. Correct for the altar at `(5, 0.04, 2.5)` with -90° Y. |

Net code change in `gameplay.ts` for the expansion: **one line** (`SPAWN`).

**`scene.json` (via `set_scene_settings`)**

| Field | Value | Requirement |
|---|---|---|
| `layout.base` | `{x:0, y:0}` | 1.1 |
| `layout.parcels` | `(0,0) (1,0) (0,1) (1,1)` | 1.1 |
| `spawnPoints` | exactly one, `default: true`, `name: "spawn"`, `position: {x:3, y:0.1, z:3}` | 1.2 |
| `spawnPoints[0].cameraTarget` | `{x:8, y:1.5, z:8}` | 1.3, with the y deviation recorded in section 11 |
| `requiredPermissions` | retains `ALLOW_TO_TRIGGER_AVATAR_EMOTE`, `ALLOW_TO_MOVE_PLAYER_INSIDE_SCENE` | 1.4 |
| `skyboxConfig` | `{ fixedTime: 62400, transitionMode: 0 }` | 5.1 |
| `hideLandscapeTerrain` | `true` | 5.5 |

**Composite transforms that must move**

Only two, and neither is in `Collider_Set`:

| Entity | From | To | Reason |
|---|---|---|---|
| `Spawn_Pad` → `Spawn_Pad_Art` | `(2, 0.06, 2)` | `(3, 0.02, 3)` | Follows the spawn point so the player lands on the mandala. The new y is the GLB's resting plane (origin at footprint centre on the floor). |
| `Intro_Stele` (new) | — | `(3, 0, 5.2)` facing −z | Placed so its face is readable from the spawn without blocking the view to the dais. Mask 0, no collider. |

Everything else — `Arena_Floor`, `Boss_Platform`, all four `Pillar_*`, all three `Dharma_Seal_*`, all `Wall_*`, all `Boundary_Collider_*`, all `Seal_Hitbox_*`, `Brahmastra_Altar`, `Brahmastra_Activation_Hitbox`, `KALI_Boss` and its children — **keeps its exact transform.** Art replacement happens by adding a sibling `*_Art` GltfContainer entity at the identical transform and stripping the renderer from the original, not by moving anything.

**Height ceiling.** Scene height limit is `log2(parcels + 1) * 20`: **46.4 m** for the 2x2 block, 20 m for a single parcel. Floating decor is authored in the band y ∈ [9, 18] so it clears the 9 m strike column and stays inside either ceiling.

### Single-parcel fallback (OD-1)

If the owner meant "keep 16x16": `layout.parcels = ["0,0"]`, base `0,0`, nothing in the composite moves at all, `SPAWN` still becomes `(3, 0.1, 3)` (Requirement 1.2 applies regardless), and:

- the Approach Court is cut entirely — no catalog perimeter dressing;
- floating decor drops to 4 elements in the band y ∈ [9, 14] (20 m ceiling);
- the material plan tightens from 34 to exactly 20 (section 9), which costs the in-world `TextShape` signage — pillar engravings move into the UI narrative panel. Requirement 8.2's in-world surface is then unmet as written. This is the strongest argument for confirming the 2x2 expansion.

**Deploy gate (Requirement 1.5):** the layout change is applied locally and `npm run deploy` is **not** part of this milestone's definition of done. Publishing waits on `Owner_Confirmation` for all four parcels.

---

## 2. Asset inventory

Legend: **Catalog** = `search_catalog` with the listed term, best visual match placed with `place_smart_item` then re-parented and re-transformed. **Blender** = authored via Blender MCP, exported to `assets/Models/`. Triangle and material figures are per-model targets; a model reused N times contributes its triangles N times but its materials **once**.

| Greybox entity | Replacement | Source | Search term / filename | Tris (each) | Materials | Notes |
|---|---|---|---|---|---|---|
| `Arena_Floor` | `Arena_Floor_Art` | Blender | `arena_floor_temple.glb` | 1,400 | `M_STONE_BRIGHT`, `M_INLAY_TEAL` | 16x16 ornate slab, origin at footprint centre on y=0. Centre 6 m kept visually quiet so the danger zone reads (section 6). |
| — | `Floor_Collider` (new) | primitive | — | 0 visible | 0 | Collider-only box, inherits the old `Arena_Floor` collider verbatim. |
| `Spawn_Pad` | `Spawn_Pad_Art` | Blender | `spawn_mandala.glb` | 420 | `M_INLAY_TEAL` (shared) | 3 m mandala at `(3, 0.02, 3)`. |
| `Boss_Platform` | `Boss_Dais_Art` | Blender | `boss_dais_cracked.glb` | 2,200 | `M_STONE_BRIGHT` (shared), `M_TECH_CRACK` | **Must keep a 4 m square top at y=0.34** (ZONE_Y and `bossBase` depend on it). Requirement 4.2 names this as a custom model. |
| — | `Boss_Platform_Collider` (new) | primitive | — | 0 visible | 0 | Box collider, 4 x 0.3 x 4 at `(8, 0.19, 8)`. |
| `Pillar_West/East/South/North` | `Pillar_*_Art` x4 | Blender | `pillar_carved.glb` | 780 | `M_STONE_BRIGHT` (shared), `M_TRIM_GOLD` | One GLB, four instances at (4,8), (12,8), (8,4), (8,12). Origin at base centre, 4 m tall to match the 1x4x1 greybox. |
| — | `Pillar_Sign_*` x4 (new) | `TextShape` | — | 0 | font atlas | Engraved signage (section 7). |
| `Dharma_Seal_1/2/3` | `Seal_Ring_1/2/3` (new art) + the existing disc kept as the glow inlay | Blender | `dharma_seal_ring.glb` | 520 | `M_SEAL_STONE` (shared), `M_SEAL_GLOW` (shared) | Requirement 4.2 names this as a custom model. Ring is concentric with the disc, mask 0, scale 1. |
| `Dharma_Seal_1/2/3` (retained) | glow inlay, primitive cylinder | runtime | — | ~190 | 1 each (runtime) | **Kept as a primitive on purpose:** `setSealLook()` calls `Material.setPbrMaterial` on these entities and the pulse animation writes `scale (s, 0.06, s)`. Converting them to GltfContainers breaks both. Restyled, not replaced (Requirement 4.6). |
| `Wall_South/North/West/East` | `Wall_*_Art` x4 | Blender | `balustrade_rail.glb` | 600 | `M_STONE_BRIGHT` (shared), `M_TRIM_GOLD` (shared) | 16 m rail strip, origin at the strip's centre on y=0, matching the 0.6 m visual rails inset 0.5 m. |
| `Boundary_Collider_*` x4 | unchanged | — | — | 0 visible | 0 | Invisible, collider-only. Untouched. |
| `Brahmastra_Altar` | unchanged GLB | existing | `assets/Models/brahmastra_altar.glb` | ~1,500 | 3 | Already finished art. Transform and `ALTAR_ORB_LOCAL` both unchanged. |
| `KALI_Body` / `KALI_Crown` / `KALI_WeakPoint` | retained primitives, restyled | runtime | — | 1,900 / 12 / 1,900 | 1 each | `setBossLook()` writes `Material.setPbrMaterial` per phase and `update()` writes `scale`. Not in the `Greybox_Primitive` list; exempt per Requirement 4.6 (section 11). |
| — | `KALI_Aureole` (new) | Blender | `kali_aureole.glb` | 640 | `M_TRIM_GOLD` (shared) | Spiked halo ring child of `KALI_Boss`, mask 0, no runtime material writes. Carries the "finished art" read for the boss without touching the mutable primitives. |
| — | `Decor_Floating` x8 (new) | Blender | `float_lotus_shard.glb`, `float_cloud_tile.glb` | 240 | `M_DECOR_MAGENTA`, `M_DECOR_VIOLET`, `M_CLOUD` | Requirement 5.3. Band y ∈ [9,18], mask 0, outside every `Collider_Set` volume. |
| — | `Decor_Court` x12 (new) | Catalog | `brazier`, `banner`, `rock`, `tree`, `arch`, `lantern` | ~400 | ≤6 combined | Requirement 5.4. Approach Court only; cut under the fallback. |
| — | `Intro_Stele` (new) | Blender | `lore_stele.glb` | 700 | `M_STONE_BRIGHT` (shared) | Physical anchor for the intro narrative (section 7). |
| — | runtime effects: `zone`, `zoneFill`, `strikeColumn`, `beam`, 3 seal columns | runtime | — | ~1,150 total | 7 (runtime) | Created by `makeEffect()`. Restyled only (Requirement 4.6). |

**Planned totals (2x2):** ~26,200 triangles, ~34 materials, ~2 textures (font atlas + any catalog texture), ~55 entities, well inside 40,000 / 80 / 40 / 800. Headroom is deliberate: catalog assets routinely exceed their apparent complexity and the ledger is measured, not predicted.

**Catalog-versus-Blender rule.** Catalog first for anything generic and peripheral (court dressing). Blender for everything the player stands on, aims at, or reads, because those need an exact origin (Requirement 4.3), an exact footprint, and a shared material. The two models Requirement 4.2 names explicitly — the cracked-tech dais and the seal rings — are Blender, as are all nine other arena-proper models, so the arena reads as one authored place.

---

## 3. Blender authoring and export conventions

### Scene setup (applied by every authoring script)

```python
import bpy
bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.scale_length = 1.0
```

### Rules

1. **Units.** 1 Blender unit = 1 metre. No object-level scale at export; apply all transforms (`bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)`).
2. **Origin = placement point** (Requirement 4.3). For anything resting on a surface: origin at the footprint centre, geometry entirely at y ≥ 0 in DCL terms (z ≥ 0 in Blender). For rings and discs: origin at the ring centre on the resting plane. For the aureole: origin at the `KALI_Boss` pivot so the local offset in the composite is the authored one. The test: placing the GLB at the recorded greybox transform with `scale (1,1,1)` needs **no corrective offset** (Property 6).
3. **Axes.** Blender is Z-up; the glTF exporter's `+Y up` conversion handles it. Models face −Y in Blender (= +z in DCL) so a composite rotation of 0 faces the arena's +z.
4. **Materials.** Principled BSDF only, base colour + emission, **no image textures** — the texture budget is reserved for the font atlas and catalog assets. Colour variation comes from vertex colours on a single material where needed. Hard caps: **≤2 materials and ≤2,500 triangles per model.** Material datablock names are the `M_*` names from section 9 and are reused across .blend files verbatim so the exported names match and consolidation is auditable.
5. **Node naming.** One root node named for the model's role, children PascalCase with underscores, so `GltfNodeModifiers` paths stay addressable in the same style as the existing `'Brahmastra_Altar/Brahmastra_Activation'`.
6. **File naming** (Requirement 4.4): `assets/Models/<role>_<descriptor>.glb`, snake_case, matching `^[a-z][a-z0-9]*(_[a-z0-9]+)+\.glb$`. Recorded in `ART_DIRECTION.md`; enforced by Property 10.
7. **No** armatures, cameras, lights, animations, or shape keys in exported GLBs. Motion, if any, is a composite-authored `Tween`.

### Export call

```python
bpy.ops.export_scene.gltf(
    filepath=r"c:\Users\Administrator\Decentraland\Scenes\KALKI_LAST_PROTOCOL\assets\Models\boss_dais_cracked.glb",
    export_format='GLB',
    use_selection=True,
    export_yup=True,
    export_apply=True,          # bake modifiers
    export_materials='EXPORT',
    export_cameras=False,
    export_lights=False,
    export_animations=False,
    export_skins=False,
    export_morph=False,
    export_tangents=False,
    export_normals=True,
    export_texcoords=True,
)
result = {"tris": sum(len(o.data.loop_triangles) for o in bpy.context.selected_objects if o.type == 'MESH')}
```

Every authoring script returns its triangle and material count in `result` so the inventory table in section 2 is replaced by measured values before the ledger is written.

---

## 4. Collider preservation

The method is **capture, decouple, re-verify**, in that order, and nothing in the art pass starts before the capture exists.

### Step 1 — Baseline capture (before any edit)

Run `entity_detail` on every member of `Collider_Set` *and* on every greybox entity that carries a `MeshCollider` (`Arena_Floor`, `Boss_Platform`, the `Pillar_*` and `Wall_*` entities if they collide). Compose world transforms by walking parents. Write the result to:

```
.kiro/specs/fantasy-arena-visual-overhaul/collider-baseline.json
```

Shape, one record per entity:

```json
{
  "name": "Seal_Hitbox_A",
  "worldPosition": { "x": 2.5, "y": 0.9, "z": 13.5 },
  "worldRotation": { "x": 0, "y": 0, "z": 0, "w": 1 },
  "worldScale": { "x": 2, "y": 1.8, "z": 2 },
  "collider": { "case": "cylinder", "collisionMask": 1 },
  "visible": false
}
```

This file is committed. It is the only record of the pre-art state and the sole input to the parity check.

### Step 2 — Decouple

For each greybox entity that carried a collider:

1. Create an invisible collider-only sibling named `<Original>_Collider` with the baseline world transform and the baseline `MeshCollider` and `collisionMask`. **No `MeshRenderer`** — which also sidesteps the MCP box-renderer requirement for a non-empty 48-float `uvs` array, since colliders need only `{"$case":"box","box":{}}`.
2. Remove `MeshRenderer` and `Material` from the original entity, keeping its name and `Transform` (names in `Collider_Set` must survive for `engine.getEntityOrNullByName`, Requirement 3.2).
3. Create `<Original>_Art` with the GltfContainer, same transform, and **`visibleMeshesCollisionMask: 0`, `invisibleMeshesCollisionMask: 0`** (Requirement 3.4 — art never collides).

Entities already collider-only (`Boundary_Collider_*`, `Seal_Hitbox_*`, `Brahmastra_Activation_Hitbox`) are not touched at all. `KALI_WeakPoint` keeps its primitive and its pointer-free state.

### Step 3 — Re-verify: the **Collider Parity Check**

```
node scripts/collider-parity.mjs
```

The script parses `assets/scene/main.composite`, composes world transforms for the whole graph, and for every record in `collider-baseline.json` asserts:

- per-axis world position delta ≤ 0.01 m;
- quaternion components within 0.001;
- per-axis collision-volume size delta ≤ 0.01 m;
- identical collider `$case` and `collisionMask`;
- and, in the other direction, that **every** `MeshCollider` in the post-pass composite appears in the baseline — so the art pass cannot add collision anywhere.

Non-zero exit on any failure. The check is run after every authoring session, not just at the end, and its output is pasted into the verification record (Requirement 10.8). `get_scene_metrics` bodies count is recorded alongside as an independent sanity signal.

---

## 5. Environment

| Setting | Value | Reasoning |
|---|---|---|
| `skyboxConfig.fixedTime` | **62400** (17:20) | Late-afternoon golden hour: warm key light, long shadows, a sky already in the gold-to-violet part of the palette. Fixing the time resolves the night-darkening defect outright (Requirement 5.1). |
| `skyboxConfig.transitionMode` | `0` (forward) | Irrelevant while time is fixed; set explicitly so the value is not left to a default. |
| `hideLandscapeTerrain` | **`true`** | The default Genesis City terrain is desaturated green-grey and reads as a different art direction two metres past the rail. Hiding it lets the arena read as a floating temple platform against sky, and the Approach Court plus the cloud ring supply the horizon the terrain used to. The player cannot leave the arena (boundary colliders), so the exposed plot edge is never walked to. |

**Lighting.** The scene is lit by the fixed skybox plus authored emission. No scene-level light components are relied on: whether `LightSource`-style components are available and affordable at 7.35.0 is not something this design will stake legibility on. Depth and form come from (a) a two-tone stone palette (`M_STONE_BRIGHT` for upward faces, `M_STONE_SHADOW` for recesses, baked as vertex colour on one material), and (b) emissive inlays that outline silhouettes. If point lights turn out to be available, at most two are added as polish — never as a prerequisite for Requirement 5.6.

**Fog.** SDK7 exposes no scene fog control. Atmospheric separation is faked by value instead: the Approach Court dressing uses lower-saturation, higher-value variants of the palette (`M_CLOUD` at ~0.15 saturation) so the distance reads as haze, and the floating cloud tiles sit between the arena and the skybox to break the horizon line. Recorded in section 11.

**Floating decorative elements (Requirement 5.3).** Eight elements under a `Decor_Floating` parent: four `float_lotus_shard.glb` (magenta and violet, 2–3 m) in a loose ring at radius 9–12 m from the arena centre, and four `float_cloud_tile.glb` (near-white) higher and wider. Band **y ∈ [9, 18]**, which clears the 9 m strike column, every `Collider_Set` volume (all of which top out at 3 m), and the 46.4 m ceiling. All `collisionMask: 0`. Optional polish: a slow composite-authored `Tween` bob on up to six of them, gated on the budget ledger — static is the default.

**Perimeter dressing (Requirement 5.4).** Catalog braziers and banners along the rail inside the arena, and in the Approach Court an arch gateway on the +z edge with rocks and foliage receding toward the plot boundary — so the first thing in frame behind the boss is authored, not empty terrain.

---

## 6. Legibility re-tuning

### Palette (the hex values `ART_DIRECTION.md` must state)

**Visual_Language — decorative use only**

| Name | Hex | Max emissive |
|---|---|---|
| `TEAL` | `#19D3C5` | 0.6 |
| `MAGENTA` | `#FF3FA4` | 0.8 |
| `GOLD` | `#FFC83C` | **0.3** (capped so the Brahmastra beam always wins, Requirement 6.6) |
| `VIOLET` | `#8A4BFF` | 0.8 |
| `STONE_BRIGHT` | `#F2E6CF` | 0 |
| `STONE_SHADOW` | `#B9A78A` | 0 |
| `CLOUD` | `#FBF4EA` | 0.2 |

**Reserved Gameplay_Visual signals — decorative art may not use these**

| Signal | Hex | Emissive | Alpha |
|---|---|---|---|
| `DANGER` (zone ring, strike column) | `#FF2A1A` | 1.4 ring / 4.0 column | 0.80 ring / 0.70 column |
| `STRIKE_CORE` (zone fill at impact) | `#FFF2D0` | 4.0 | 0.90 |
| `SEAL_INTACT` | `#5A6CFF` | 0.9 | 1.0 |
| `SEAL_BROKEN` | `#FFC83C` | 2.4 | 1.0 |
| `WEAKPOINT` | `#BFFBFF` | 6.0 | 1.0 |
| `BEAM` | `#FFF6D5` | **8.0** | 0.85 |
| `BOSS_DORMANT` | `#4A3F6B` | 0.35 | 1.0 |
| `BOSS_AWAKE` / `BOSS_WARNING` | `#D9081A` | 1.1 / 2.2 | 1.0 |
| `BOSS_VULNERABLE` | `#1A73FF` | 1.8 | 1.0 |

**The reserved danger hue (Requirement 6.7):** hue ∈ [345°, 20°] at saturation > 0.55 and value > 0.5 is reserved for `DANGER` and `BOSS_*` red states. No decorative material — composite or GLB — may fall in that band. `MAGENTA` at 326° sits outside it with 19° of margin. Property 15 enforces this over every authored colour.

### Per-visual changes

| Gameplay_Visual | Now | After | Why |
|---|---|---|---|
| **Dormant boss** (6.3) | `albedoColor (0.15,0.15,0.17)`, no emission — reads as a grey smudge on bright stone | `glow(body, VIOLET_DEEP #4A3F6B, 0.35, { metallic: 0.5, roughness: 0.45 })`, albedo at full value, plus the `KALI_Aureole` gold silhouette | A dark, unlit sphere against `#F2E6CF` loses its edge. A saturated violet body at low emission holds its silhouette and keeps the "dormant, not dead" read. Luminance delta vs floor: 0.80 − 0.06 = **0.74**. |
| **Danger zone** (6.1) | crimson ring at alpha 0.35, fill at 0.6 | ring `glow(zone, DANGER, 1.4, { alpha: 0.80, dark: true })`, fill `glow(zoneFill, DANGER, 2.2, { alpha: 0.80, dark: true })` | `dark: true` drops albedo to 0.2× (≈`#330806`), so the zone is a near-black red hole in a bright floor instead of a pink tint. Computed delta vs `STONE_BRIGHT` (Y=0.80): **0.57** at full crimson, higher with `dark`. Clears the 0.3 bar with margin. The floor model keeps its central 6 m low-contrast so nothing competes. |
| **Strike column** (6.2) | crimson, emissive 4, alpha 0.7 | unchanged crimson/intensity; zone fill flips to `STRIKE_CORE #FFF2D0` at 4.0 / alpha 0.90 | White-hot core inside a crimson column gives a value contrast that survives any background, and the 0.6 s window reads in `capture_sequence`. |
| **Seal intact vs broken** (6.5) | intact `#0833E6` emissive 0.6, broken gold 2.2 | intact `SEAL_INTACT #5A6CFF` at 0.9; broken `SEAL_BROKEN #FFC83C` at 2.4 **plus** the light column | Hue delta ~170°, emissive delta 1.5, plus a 6 m column — countable at a glance from anywhere in the arena. Intact lifted to `#5A6CFF` because deep blue at 0.6 vanishes against warm stone. |
| **Weak point** (6.4) | inherits composite material, no highlight | `WEAKPOINT #BFFBFF` at emissive **6.0**, set once in the composite (no runtime writes needed), pulse animation unchanged | Near-white cyan at 6.0 against a `BOSS_VULNERABLE` blue body at 1.8: separated by value, not hue, so it stays distinct even in the HIT_REACT white flash frame. |
| **Brahmastra beam** (6.6) | gold, emissive 5 | `BEAM #FFF6D5` at emissive **8.0**, alpha 0.85 | Strictly the highest emissive in the scene, and the decorative `GOLD` cap of 0.3 guarantees nothing else approaches it. Property 14 asserts the maximality. |

All of these are edits to the colour constants and the `glow()` call arguments in `gameplay.ts`. No control flow, no timings, no new entities (Requirement 11.3).

---

## 7. Narrative implementation

### Surface choice

| Surface | Mechanism | Why |
|---|---|---|
| Pillar signage (8.2) | **In-world `TextShape`**, one child entity per pillar, authored in the composite, **no `Billboard`** | Engravings are architecture: they should be fixed to the stone and readable as you approach, not swivel to face you. Four children, each facing the arena centre, `fontSize 3`, `textColor` = `GOLD`, `outlineWidth 0.15` with `STONE_SHADOW` outline so the text holds against bright stone. Static content, authored through MCP (Requirement 11.2). |
| Spawn intro panel (8.1) | **UI** (`src/ui/LorePanel.tsx`) + an in-world `lore_stele.glb` as the physical anchor, no text on the stele | The intro is *timed* (show on spawn, dismiss), and timing is driver logic. UI also guarantees legibility at any resolution (Requirement 8.4) and costs zero triangles and zero materials — which matters under the fallback budget. The stele gives the panel a place to come from. |
| Per-seal lore line (8.3) | **The same `LorePanel`**, driven off a state change | One component, one layout, one legibility problem solved once. |

### `gameplay.ts` hook — the only gameplay-file narrative change

`gameplay.ts` remains the sole writer of `game`; the driver remains read-only. Two fields are added to `GameState` in `src/game/state.ts`:

```ts
// state.ts additions
loreKey: string   // '' | 'INTRO' | 'SEAL_1' | 'SEAL_2' | 'SEAL_3'
loreSeq: number   // monotonic; the driver shows a line when this changes
```

```ts
// gameplay.ts — inside activateSeal(index), after setHoverText(...)
game.loreKey = SEAL_LORE_KEYS[index]   // ['SEAL_1','SEAL_2','SEAL_3']
game.loreSeq++
```

`setupGame()` ends with `game.loreKey = 'INTRO'; game.loreSeq++`, and `resetGame()` leaves both untouched so a replay does not re-run the intro. Three added lines in `enterPhase`'s neighbourhood and one constant array: a narrative text trigger, nothing else (Requirement 11.3).

Narrative copy lives in `src/narrative.ts`, imported only by the driver:

```ts
export const SEAL_NAMES = ['Seal of Satya', 'Seal of Ahimsa', 'Seal of Dharma'] as const
export const LORE_LINES: Record<string, string[]> = {
  INTRO: [ /* 6 lines, premise */ ],
  SEAL_1: [ /* 2 lines */ ], SEAL_2: [...], SEAL_3: [...]
}
```

Those same names are the canonical tokens shared by `LORE.md`, the pillar `TextShape` values, and the source (Requirement 7.4, Property 20).

### `src/ui/LorePanel.tsx` — Creator Hub editable-UI contract

One component per file, exported `State` interface plus a state object, only bare `state.x` / `props.x` in style props, explicit `width` and `height` on every `Label`, `textWrap: 'nowrap'` on every single-line label, no emoji, `useInteraction` spread on the small dismiss button only — never on a `100%x100%` wrapper.

```ts
export interface LorePanelState {
  visible: boolean
  panelWidth: number        // 560
  panelHeight: number       // 212
  panelBottom: number       // 190  (clears the HUD hint row)
  panelColor: Color4        // translucent STONE_SHADOW
  borderColor: Color4       // GOLD
  titleText: string
  titleColor: Color4
  titleWidth: number        // 520
  titleHeight: number       // 30
  titleSize: number         // 22
  line1: string ... line6: string   // six fixed single-line rows
  lineColor: Color4
  lineWidth: number         // 520
  lineHeight: number        // 24
  lineSize: number          // 17
  dismissLabel: string      // 'CLOSE'
  dismissWidth: number      // 96
  dismissHeight: number     // 30
}
export const lorePanelState: LorePanelState = { /* defaults */ }
```

Six fixed `line1..line6` rows rather than a wrapped block, because `textWrap: nowrap` plus explicit `height` is the contract; copy is pre-broken in `narrative.ts` to fit 520 px at size 17. Empty rows render as empty strings.

Registered in the generated aggregator `src/ui/index.tsx` alongside `KalkiHud`, after it in render order.

### Driver logic — all of it in `src/ui-behaviors.ts`

A single-slot queue with a countdown, advanced from the existing driver tick:

- `loreSeq` changed → push `LORE_LINES[game.loreKey]`, set `visible = true`, `remaining = 12` for `INTRO`, `6` for seal lines;
- a new line arriving while one is showing → the incoming line replaces the current one and the current one is *not* dropped silently; it is re-queued behind it, so three seals broken in quick succession still show three lines (Property 17);
- `remaining <= 0` or the dismiss button clicked → `visible = false`, pop the next queued line if any;
- `game.phase === Phase.VICTORY` with the victory panel up → lore suppressed, so the two never stack.

**HUD non-obstruction (Requirement 8.5).** The panel is anchored centre-bottom at `panelBottom: 190`, between the HUD hint row and the lower edge, 560x212. The exact anchor is confirmed by reading `KalkiHud.tsx`'s declared rects during implementation and asserted by Property 18; if the rects overlap, the panel moves to centre-left at the same size. Confirmed visually by an Explorer screenshot taken while a seal line is up.

---

## 8. Document structure

### `LORE.md` (repository root)

```
# KALKI: LAST PROTOCOL — Lore
## The World After the Last Protocol      (backstory: the simulation, the fall)
## KALI.exe                                (what the boss is; the canonical name)
## KALKI                                   (who the player is)
## The Three Dharma Seals                  (Satya / Ahimsa / Dharma — one section each,
                                            each ending with the exact in-world lore line)
## The Brahmastra                          (what it is, why it needs the seals)
## The Arena: Shrine of the Last Protocol  (canonical location name)
## Canonical Names                         (the table Property 20 reads)
```

### `ART_DIRECTION.md` (repository root)

```
# KALKI: LAST PROTOCOL — Art Direction
## Visual Language                 (bright fantasy; the one-paragraph brief)
## Palette                         (the two hex tables from section 6, verbatim)
## Reserved Signal Hues            (the danger band, stated as a hue/sat/value range)
## Material and Emissive Rules     (≤2 mats per model, no textures, GOLD capped at 0.3,
                                    emissive ladder: decor ≤0.8 < signals 0.9–6.0 < beam 8.0)
## Asset Naming Convention         (the regex, with examples)
## Blender Export Conventions      (section 3, condensed to a checklist)
## Budget_Ledger                   (section 9's table, with measured values)
## Verification Record             (link to the Requirement 10 record)
```

`README.md` gains a `## Documentation` list linking both (Requirement 7.5). `KALKI_HUD_DESIGN.md`, `AGENTS.md`, and `CLAUDE.md` are untouched.

---

## 9. Material consolidation and the budget ledger

### Why the count is 24 today

The measured 24 materials against 29 entities means the count tracks roughly one material per entity carrying a `Material` component, plus one per distinct material inside each unique GLB. Every greybox primitive got its own `Material` even where two were visually identical — four pillars, four walls, floor, pad, platform are ten entities and ten materials where three would do.

**This assumption drives the entire consolidation plan, so it is the first thing re-measured:** after replacing a single pillar, `get_scene_metrics` is read again to confirm that four instances of one GLB cost one material set, not four. If that is wrong, the plan falls back to fewer, larger merged models (one `arena_shell.glb` carrying floor, walls, and pad) and the ledger records the change.

### The levers, in order of application

1. **Strip `Material` from entities that become art hosts.** Floor, pad, platform, pillars, walls lose their `Material` components entirely; colour now lives inside the GLBs. Removes ~10.
2. **Reuse one GLB across instances.** Four pillars, four wall strips, three seal rings: three GLB material sets instead of eleven entity materials.
3. **Share `M_*` datablocks across .blend files.** `M_STONE_BRIGHT` is one material used by the floor, dais, pillars, walls, and stele; `M_TRIM_GOLD` by pillars, walls, and the aureole; `M_INLAY_TEAL` by the floor and the mandala.
4. **Vertex colour instead of a second material** wherever a model wants two tones (bright/shadow stone).
5. **Accept the runtime materials.** The 13 runtime `Material.setPbrMaterial` targets (3 seal discs, boss body, crown, weak point, zone, zone fill, strike column, beam, 3 seal columns) cannot be shared — `Material` is per-entity and these are mutated per phase. They are the irreducible floor of the budget.

### Budget ledger (planned; `ART_DIRECTION.md` carries the measured version)

| Metric | Measured before | Planned after | 2x2 limit | Single-parcel limit |
|---|---|---|---|---|
| Triangles | 9,242 | ~26,200 | 40,000 | 10,000 |
| Materials | **24 (over)** | ~34 | 80 | 20 |
| Textures | 1 | ~2 | 40 | 10 |
| Entities | 29 | ~55 | 800 | 200 |
| Bodies | 53 | ~70 | — | 300 |
| Out of bounds | 0 | **0** | 0 | 0 |

Requirement 9.3 is satisfied the moment the layout becomes 2x2: 34 ≤ 80. The consolidation above is still applied in full, because the overage is a defect in how the scene is authored and not only a number against a ceiling.

**Under the single-parcel fallback,** 20 materials is reachable only at real cost: 5 shared GLB materials + 2 (altar, reduced) + 13 runtime = **20/20, with zero headroom**, which requires dropping the in-world `TextShape` signage (its font material) and all catalog court dressing, and leaves no room for a single future decorative material. Triangles must also come down from 26,200 to under 10,000, which means cutting the court, halving the floating decor, and reducing the KALI primitives. Section 11 records the consequence: **Requirement 8.2's in-world pillar signage cannot be met under the fallback.**

---

## 10. Verification plan

Launch once, verify everything in one session:

```powershell
npm run build
npm run start -- --mcp --skip-auth-screen true    # background; Explorer MCP on :8123
```

| Req 10 criterion | Exact tool call | Pass condition |
|---|---|---|
| **10.1** zero type errors | `execute_pwsh: npm run build` | exit code 0, no TS diagnostics in output |
| **10.2** loaded in preview | `control_pwsh_process start: npm run start -- --mcp --skip-auth-screen true`, then `explorer_call get_scene_state` polled until ready | `isReady: true` |
| **10.3** IDLE | `explorer_call move_to {x:3,y:0.1,z:3}` → `look_at {x:8,y:1.5,z:8}` → `screenshot` | file saved; `get_scene_logs` shows `[kalki] phase IDLE` |
| **10.3** AWAKENING | `click_entity Seal_Hitbox_A`, `_B`, `_C` (walk within 8 m first), then `capture_sequence` over 2.2 s | frames span the scale-up; log shows `phase AWAKENING` |
| **10.3** WARNING | `screenshot` during the 2.4 s telegraph | zone ring and fill visible; log `phase WARNING` |
| **10.3** STRIKE | `capture_sequence` across the WARNING→STRIKE boundary (0.6 s window — a single `screenshot` will miss it) | a frame contains the white-core column; log `phase STRIKE` |
| **10.3** RECOVERY | `screenshot` within 0.9 s of the strike | zone cleared, boss staggered; log `phase RECOVERY` |
| **10.3** VULNERABLE | `screenshot` (10 s window, ample) | weak point visible and highlighted, altar gold; log `phase VULNERABLE` |
| **10.3** HIT_REACT | `click_entity Brahmastra_Activation_Hitbox` then `capture_sequence` 1.8 s | a frame shows the beam leaving the altar orb (also confirms Requirement 3.5); log `phase HIT_REACT` |
| **10.3** VICTORY | repeat the vulnerable→fire loop three times, then `screenshot` | log `phase VICTORY hp=0/3` |
| **10.4** performance | `explorer_call get_performance_stats` sampled across a STRIKE window | average FPS recorded; ≥30 is the target |
| **10.5** full encounter | the scripted sequence above, then `get_scene_logs` | log contains `seals=3`, three `BRAHMASTRA HIT` banners, `phase VICTORY` |
| **10.6** replay | `explorer_call press_input` (secondary / F) after VICTORY; on a second pass `ui_list` then `ui_click` the REPLAY control | `get_scene_logs` shows `[kalki] phase IDLE hp=3/3 seals=0` after each |
| **10.7** bounds | `mcp_creator_hub_get_scene_metrics` | entities-out-of-bounds = 0; all four counts recorded |
| **10.8** auditable record | write `.kiro/specs/fantasy-arena-visual-overhaul/verification.md` | one row per criterion 10.1–10.7 with result and artefact path |

Supporting checks run in the same session: `explorer_call list_scene_entities` and `get_entity_details` to confirm the `Collider_Set` names resolve in the running scene; `get_scene_content_stats` as a second opinion on the ledger; `node scripts/collider-parity.mjs` for Requirement 3.1; `get_scene_logs` checked for the absence of `required scene entities are missing`.

Screenshots land in `.kiro/specs/fantasy-arena-visual-overhaul/verification/<PHASE>.png`, named for the phase so Property 22 can enumerate them.

---

## 11. Requirements that cannot be met as written

| # | Requirement | Why not | What the design does instead |
|---|---|---|---|
| 1 | **3.5** — "align the altar model origin with the beam origin" | Already satisfied. The brief for this phase described a stale `ALTAR_FIRE_POINT = (5, 1.3, 1.6)` constant; `gameplay.ts` has no such constant and derives the fire point from the altar `Transform` plus `ALTAR_ORB_LOCAL`. | No change. Property 9 locks the behaviour so a future altar move cannot break it. |
| 2 | **1.3** — `cameraTarget` = "the world position of the `Boss_Platform` centre" | The platform centre is `(8, 0.19, 8)`. Aiming the camera there from eye height 1.6 m pitches it at the floor, which defeats the stated purpose ("so the player faces the boss"). | `cameraTarget = (8, 1.5, 8)`: the platform centre in x and z, raised to boss torso height. Matches the existing `sendToEntrance()` target, so arrival and respawn frame the boss identically. |
| 3 | **2.1** — "zero entities render a placeholder SDK primitive as their visible surface" | Requirement 4.6 requires runtime Gameplay_Visuals to stay code-created and restyled in place, and those are primitives. `setSealLook()` writes `Material.setPbrMaterial` to the seal discs and the pulse writes `scale (s, 0.06, s)`; `setBossLook()` writes materials to `KALI_Body` and `KALI_Crown`. Converting any of them to a GltfContainer breaks the material writes and the scale maths. | A closed exemption list, pinned by Property 7 so it cannot grow: `Dharma_Seal_1/2/3` (glow inlays), `KALI_Body`, `KALI_Crown`, `KALI_WeakPoint`, and the seven `makeEffect()` entities. Each is restyled into a saturated emissive light form — a magenta glow disc is not a grey placeholder — and each gains a GLB art companion (`Seal_Ring_*`, `KALI_Aureole`) so nothing in the frame reads as greybox. |
| 4 | **5.x** — fog | SDK7 exposes no scene fog control. | Distance is read by value instead: low-saturation, high-value Approach Court dressing and cloud tiles between the arena and the skybox. |
| 5 | **5.1** — "a golden-hour value" | `fixedTime` is seconds since midnight, not a named band. | `62400` (17:20), stated explicitly in `ART_DIRECTION.md` so the choice is reproducible. |
| 6 | **5.6** — "lit and readable" | No guarantee that scene light components are available or affordable at 7.35.0. | Legibility is carried by the fixed skybox plus authored emission and a two-tone stone palette. Point lights, if available, are polish only, never a prerequisite. |
| 7 | **1.2** — spawn ≥2 m from every boundary collider | The current spawn `(2, 0.1, 2)` clears the west and south colliders by only ~1.5 m, so it is already non-compliant. | `SPAWN` and `scene.json` both move to `(3, 0.1, 3)`; `Spawn_Pad` art follows to `(3, 0.02, 3)`. This is the one gameplay-file coordinate change in the milestone and it changes no mechanic — the hit respawn still returns the player to the entrance. |
| 8 | **6.1** — "relative luminance ... differs by at least 0.3" | No tool samples rendered pixels. The rendered value also depends on exposure and the skybox. | The 0.3 test is evaluated on **authored albedo** (WCAG relative luminance of the material colour, computed in `scripts/palette-check.mjs`). Measured: floor `#F2E6CF` → Y=0.80, danger `#FF2A1A` → Y=0.23, delta **0.57**. The rendered result is confirmed by the Requirement 10.3 screenshots, not asserted numerically. |
| 9 | **9.5** — ≥30 FPS average | Frame rate is a property of the host machine, not of the scene. | The measurement is taken and recorded as measured. If it lands under 30 on the authoring machine, the design responds by cutting floating decor and court props (the cheapest content to lose) and re-measuring, and the ledger records both passes. |
| 10 | **9.2 / 8.2** — fallback budget vs in-world signage | 20 materials under the single-parcel fallback is only reachable by dropping the `TextShape` font material and all catalog dressing. | Under the fallback, pillar engravings move into the UI narrative panel and **Requirement 8.2's in-world signage is not met.** This is stated up front as the reason to confirm the 2x2 expansion. |
| 11 | **1.5** — publishing | `Owner_Confirmation` is a human act. | Deploy is excluded from this milestone's definition of done. The layout change stays local; `npm run deploy` is never run by the implementation. |
| 12 | Executable properties | The project has no test framework, and adding one (plus a PBT library) is scope this milestone cannot absorb. | The properties below are implemented as Node check scripts under `scripts/` that enumerate the authored sets **exhaustively** rather than sampling randomly. For finite authored domains — every composite entity, every palette entry, every collider record — exhaustive enumeration is strictly stronger than random generation. The two properties over genuinely infinite domains (Property 9, arbitrary altar transforms; Property 17, arbitrary seal orderings and delays) are checked over a documented grid of inputs, and that limitation is recorded in the verification record. |

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Every entity stays inside the plot

For any entity in `main.composite`, its world-space axis-aligned bounding box is contained in the plot bounding box derived from `layout.parcels`, and its height is below `log2(parcels + 1) * 20`.

**Validates: Requirements 1.6, 1.7, 5.3, 5.4, 10.7**

### Property 2: Spawn clearance

For any `Boundary_Collider_*` volume in the composite, the distance from the single default spawn point to that volume is at least 2 m, and the spawn point lies inside the plot.

**Validates: Requirements 1.2**

### Property 3: Collider parity

For any entity recorded in `collider-baseline.json`, the post-art-pass composite contains an entity whose world position and collision-volume size differ by at most 0.01 m per axis, whose rotation differs by at most 0.001 per quaternion component, and whose collider case and collision mask are identical.

**Validates: Requirements 2.7, 3.1**

### Property 4: The boundary ring has no gap

For any point on the perimeter of the playable area, that point lies inside the footprint of at least one `Boundary_Collider_*` volume, and every such volume is 3 m tall and invisible.

**Validates: Requirements 3.3**

### Property 5: Art carries no collision

For any `GltfContainer` entity added by the art pass, both `visibleMeshesCollisionMask` and `invisibleMeshesCollisionMask` are 0; and for any `MeshCollider` present in the post-pass composite, an entity with that collider exists in the baseline snapshot.

**Validates: Requirements 2.7, 3.4**

### Property 6: No corrective offset

For any art entity replacing a greybox primitive, its world position equals the baseline greybox world position within 0.01 m per axis, and its scale is exactly `(1, 1, 1)` unless the model is listed in `ART_DIRECTION.md` as a tiling instance.

**Validates: Requirements 4.3**

### Property 7: The primitive exemption set is exactly as documented

For any entity in the composite that has a `MeshRenderer` and is not hidden by a `VisibilityComponent`, that entity's name is a member of the documented runtime-visual exemption set; and the exemption set is exactly `{Dharma_Seal_1, Dharma_Seal_2, Dharma_Seal_3, KALI_Body, KALI_Crown, KALI_WeakPoint}` plus the seven `makeEffect()` entities, with no composite entity bearing a `makeEffect()` name.

**Validates: Requirements 2.1, 2.6, 4.6**

### Property 8: Mechanics invariance

For any key in the Milestone 2 `CONFIG` baseline, the current value is identical; the `Phase` enum has exactly the eight recorded members; and the set of `pointerEventsSystem.onPointerDown` registrations and `inputSystem` checks equals the recorded Milestone 2 baseline.

**Validates: Requirements 3.6, 11.1**

### Property 9: The beam origin follows the altar

For any altar position and any Y rotation, `altarFirePoint()` equals that position plus `ALTAR_ORB_LOCAL` rotated by that rotation.

**Validates: Requirements 3.5**

### Property 10: Asset reference integrity

For any `GltfContainer` src in the composite, the referenced file exists on disk under `assets/Models/` or the catalog asset root; and for any `.glb` in `assets/Models/`, its filename matches the naming pattern documented in `ART_DIRECTION.md`.

**Validates: Requirements 4.1, 4.2, 4.4**

### Property 11: Signal luminance separation

For any entry in the authored Gameplay_Visual signal palette, the absolute difference between its WCAG relative luminance and that of the arena floor material is at least 0.3.

**Validates: Requirements 6.1, 6.3**

### Property 12: Weak point separation

For any phase in which `KALI_WeakPoint` is visible, the weak point's style differs from the boss body's style for that phase by at least the documented luminance margin.

**Validates: Requirements 6.4**

### Property 13: Intact and broken seals differ

For any seal index, the intact style and the broken style differ by at least the documented hue and emissive-intensity margins, and the broken state additionally enables that seal's light column.

**Validates: Requirements 6.5**

### Property 14: The beam is the brightest element

For any entry in the authored Gameplay_Visual and decorative style tables other than the beam, the beam's emissive intensity is strictly greater.

**Validates: Requirements 6.6**

### Property 15: The danger hue is reserved

For any colour authored in the composite or in a custom GLB material table, either the owning entity is a Gameplay_Visual, or the colour's hue lies outside the reserved danger band at the documented saturation and value thresholds.

**Validates: Requirements 5.2, 6.7**

### Property 16: No duplicate materials

For any two authored material records in the composite or in the custom GLB material table whose value tuples are identical, both reference the same material identity; equivalently, the number of distinct material identities equals the number of distinct value tuples.

**Validates: Requirements 9.3, 9.4**

### Property 17: The narrative queue shows every line exactly once

For any order in which the three seals are activated and any delays between activations, each activation enqueues its own lore line exactly once, every enqueued line is eventually displayed, and the panel returns to hidden once the queue empties.

**Validates: Requirements 8.1, 8.3**

### Property 18: The lore panel never covers the HUD

For any declared HUD element rect in `KalkiHud`'s state and the lore panel rect, the two rects do not intersect at the reference resolution.

**Validates: Requirements 8.5**

### Property 19: Every pillar is engraved

For any of the four pillars, a signage child exists whose `TextShape` text is non-empty and whose font size is at or above the documented minimum.

**Validates: Requirements 8.2**

### Property 20: Canonical names are consistent everywhere

For any entry in the canonical name table (boss name, three seal names, location name), that exact token appears in `LORE.md`, in `src/narrative.ts`, and in the composite's pillar `TextShape` values.

**Validates: Requirements 7.4**

### Property 21: The palette documentation matches the source

For any Visual_Language hue and any reserved signal colour used by the scene, `ART_DIRECTION.md` states a hex value for it, and that hex equals the value used in the palette source of truth.

**Validates: Requirements 7.3**

### Property 22: The records are complete

For any metric in {triangles, materials, textures, entities}, the Budget_Ledger row states both a measured value and the limit for the final parcel count, with measured at or under the limit; and for any criterion in 10.1 through 10.7 and any `Phase` member, the verification record contains a result row and a screenshot artefact respectively.

**Validates: Requirements 9.6, 10.3, 10.8**

### Property 23: Static content is not created in code

For any `engine.addEntity()` call site in `src/`, the call occurs inside the `makeEffect()` factory.

**Validates: Requirements 4.5, 11.2**

---

## Testing Strategy

**Dual approach.** The properties above are the universal layer; the example and smoke checks in the prework (config values, file existence, single src assertions) are the specific layer. Both are needed: the properties catch classes of mistake that recur as decor is added, the examples catch the one-off wiring.

**Where the properties execute.** No test framework and no PBT dependency is added. Each property becomes a check in one of four Node scripts, run from `npm` scripts and in the verification session:

| Script | Properties | Inputs |
|---|---|---|
| `scripts/collider-parity.mjs` | 3, 4, 5, 6, 8, 23 | `collider-baseline.json`, `main.composite`, `src/` |
| `scripts/bounds-check.mjs` | 1, 2, 10 | `main.composite`, `scene.json`, `assets/Models/` |
| `scripts/palette-check.mjs` | 11, 12, 13, 14, 15, 16, 21 | palette source of truth, `main.composite`, `ART_DIRECTION.md` |
| `scripts/docs-check.mjs` | 19, 20, 22 | `LORE.md`, `ART_DIRECTION.md`, `README.md`, `narrative.ts`, `main.composite`, `verification/` |

Properties 9, 17, and 18 are pure functions of code the scene already owns; each is checked by a small `--run` style assertion block in `scripts/logic-check.mjs` over a documented input grid (Property 9: 8 positions x 8 Y rotations; Property 17: all 6 seal orderings x 3 delay regimes including zero delay; Property 18: the declared rects at 1280x720 and 1920x1080).

**Iteration counts.** The conventional 100-iteration minimum does not apply here: 20 of the 23 properties quantify over finite authored sets and are enumerated **exhaustively**, which is a stronger guarantee than sampling. The three grid-checked properties run 64, 18, and 2 cases respectively, and the grids are documented alongside the checks so the coverage is auditable.

**Tagging.** Each check carries the comment tag `Feature: fantasy-arena-visual-overhaul, Property {number}: {property text}` so a failure points straight back at this document.

**What stays manual.** Requirements 5.6, 6.2, 6.8, 8.4, 9.5, 10.5, and 11.3 are screenshot, playthrough, performance, or diff judgements. They are recorded in `verification.md` with the artefact that supports them, not asserted by a script.
