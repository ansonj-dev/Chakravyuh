import { ColliderLayer, engine, Entity, GltfContainer, Name, MeshCollider, MeshRenderer, Transform } from '@dcl/sdk/ecs'
import { Quaternion, Vector3 } from '@dcl/sdk/math'
import { CORE_R, CX, CZ, GATE_DEG, GATE_W, LEDGE, SEAL_WORD, SEG_LEN, SIZE, WALL_H, WALL_R, WALL_T } from './generated/layout'

/**
 * The Chakravyuh itself, built in code from src/generated/layout.ts:
 * six letter walls (physics + pointer colliders, invisible anti-glide ledge on top), the six gate seals,
 * the boss dais and an invisible barrier along the scene boundary.
 * Each wall segment carries one English letter on its inner face and the paired Devanagari letter on its
 * outer face, so the wall you face from inside any corridor ("its inner wall") shows Sanskrit.
 */

export interface WallLetter {
  letter: string
  ring: number
  en: Entity
  dev: Entity
  enBase: { p: Vector3; r: Quaternion; s: Vector3 }
  devBase: { p: Vector3; r: Quaternion; s: Vector3 }
  /** outward normal of the segment (x, z) */
  nx: number
  nz: number
}
export const wallLetters: WallLetter[] = []
export const sealRoots: Entity[] = []
/** how far a seal sinks when it opens */
export const SEAL_DROP = Math.max(...WALL_H) + LEDGE + 0.8

// wall colour per ring: blood crimson -> burning orange -> gold
const RING_COL: Array<[number, number, number]> = [
  [0.95, 0.1, 0.18], [1.0, 0.25, 0.1], [1.0, 0.45, 0.08], [1.0, 0.62, 0.1], [1.0, 0.78, 0.22], [1.0, 0.92, 0.55]
]
const LETTER_SCALE = 2.6
const LETTER_Y = 2.45
const PHYS_PTR = ColliderLayer.CL_PHYSICS | ColliderLayer.CL_POINTER
const W = 'assets/Models/walls/'

const yawQ = (deg: number) => Quaternion.fromEulerDegrees(0, deg, 0)

/** GLB box with baked material + physics+pointer collider. The GLB is a unit cube scaled to size. */
function colorBox(parent: Entity | undefined, name: string, p: Vector3, s: Vector3, r: Quaternion | undefined, glb: string, solid = true): Entity {
  const e = engine.addEntity()
  Transform.create(e, { position: p, scale: s, rotation: r ?? Quaternion.Identity(), parent })
  GltfContainer.create(e, { src: glb, visibleMeshesCollisionMask: solid ? ColliderLayer.CL_PHYSICS | ColliderLayer.CL_POINTER : 0, invisibleMeshesCollisionMask: 0 })
  Name.create(e, { value: name })
  return e
}

function box(parent: Entity | undefined, name: string, p: Vector3, s: Vector3, r?: Quaternion, visible = true, mask?: number): Entity {
  const e = engine.addEntity()
  Transform.create(e, { position: p, scale: s, rotation: r ?? Quaternion.Identity(), parent })
  if (visible) MeshRenderer.setBox(e)
  if (mask !== undefined) MeshCollider.setBox(e, mask)
  Name.create(e, { value: name })
  return e
}

function glyph(parent: Entity | undefined, src: string, p: Vector3, r: Quaternion, s: number, name: string): Entity {
  const e = engine.addEntity()
  Transform.create(e, { position: p, rotation: r, scale: Vector3.create(s, s, 1), parent })
  GltfContainer.create(e, { src, visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
  Name.create(e, { value: name })
  return e
}

/** wall segments of ring k: [theta, chord] skipping the gate (mirrors tools/layout.py segments()) */
export function segments(k: number): Array<[number, number]> {
  const r = WALL_R[k]
  const g = (GATE_DEG[k] * Math.PI) / 180
  const half = GATE_W / 2 / r
  const avail = 2 * Math.PI - 2 * half
  const n = Math.ceil((avail * r) / SEG_LEN)
  const step = avail / n
  const out: Array<[number, number]> = []
  for (let i = 0; i < n; i++) out.push([g + half + (i + 0.5) * step, 2 * r * Math.sin(step / 2)])
  return out
}

function buildWalls() {
  const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
  WALL_R.forEach((R, k) => {
    const H = WALL_H[k]
    const col = RING_COL[k]
    const group = engine.addEntity()
    Transform.create(group)
    Name.create(group, { value: `Wall Ring ${k + 1}` })
    segments(k).forEach(([th, chord], i) => {
      const nx = Math.cos(th)
      const nz = Math.sin(th)
      const x = CX + R * nx
      const z = CZ + R * nz
      const yaw = 90 - (th * 180) / Math.PI // local +Z = outward
      const q = yawQ(yaw)
      const slab = colorBox(group, `R${k + 1} S${i} Slab`, Vector3.create(x, H / 2, z), Vector3.create(chord * 1.04, H, WALL_T), q, W + `slab_${k}.glb`)
      const crown = colorBox(group, `R${k + 1} S${i} Crown`, Vector3.create(x, H + 0.08, z), Vector3.create(chord * 1.04, 0.16, WALL_T + 0.22), q, W + `crown_${k}.glb`, false)
      // anti jump-and-glide: invisible physics-only ledge stacked on the wall
      box(group, `R${k + 1} S${i} Ledge`, Vector3.create(x, H + LEDGE / 2, z), Vector3.create(chord * 1.08, LEDGE, WALL_T), q, false, ColliderLayer.CL_PHYSICS)

      const L = letters[(i + 5 * k) % 26]
      const off = WALL_T / 2 + 0.16
      const devP = Vector3.create(x + nx * off, LETTER_Y, z + nz * off)
      const enP = Vector3.create(x - nx * off, LETTER_Y, z - nz * off)
      const devR = q
      const enR = yawQ(yaw + 180)
      const s = LETTER_SCALE
      const dev = glyph(group, `assets/Models/glyphs/de_${L}.glb`, devP, devR, s, `R${k + 1} S${i} Letter ${L} (DEV)`)
      const en = glyph(group, `assets/Models/glyphs/en_${L}.glb`, enP, enR, s, `R${k + 1} S${i} Letter ${L} (EN)`)
      const sv = Vector3.create(s, s, 1)
      wallLetters.push({
        letter: L, ring: k, en, dev, nx, nz,
        enBase: { p: enP, r: enR, s: sv },
        devBase: { p: devP, r: devR, s: sv }
      })
    })
  })
}

function buildSeals() {
  WALL_R.forEach((R, k) => {
    const H = WALL_H[k]
    const th = (GATE_DEG[k] * Math.PI) / 180
    const yaw = 90 - GATE_DEG[k]
    const root = engine.addEntity()
    Transform.create(root, { position: Vector3.create(CX + R * Math.cos(th), 0, CZ + R * Math.sin(th)), rotation: yawQ(yaw) })
    Name.create(root, { value: `GateSeal_${k}` })
    const w = GATE_W + 0.25
    const slab = colorBox(root, 'Seal Slab', Vector3.create(0, H / 2, 0), Vector3.create(w, H, WALL_T), undefined, W + 'seal_slab.glb')
    const crown = colorBox(root, 'Seal Crown', Vector3.create(0, H + 0.12, 0), Vector3.create(w, 0.24, WALL_T + 0.3), undefined, W + 'seal_crown.glb', false)
    box(root, 'Seal Ledge', Vector3.create(0, H + LEDGE / 2, 0), Vector3.create(w, LEDGE, WALL_T), undefined, false, ColliderLayer.CL_PHYSICS)
    const L = SEAL_WORD[k]
    // Latin on the outside (you read the word as you approach each seal), Devanagari on the inside
    glyph(root, `assets/Models/glyphs/en_${L}.glb`, Vector3.create(0, LETTER_Y, WALL_T / 2 + 0.2), Quaternion.Identity(), 3.0, `Seal Glyph ${L} (EN)`)
    glyph(root, `assets/Models/glyphs/de_${L}.glb`, Vector3.create(0, LETTER_Y, -(WALL_T / 2 + 0.2)), yawQ(180), 3.0, `Seal Glyph ${L} (DEV)`)
    sealRoots.push(root)
  })
}

function buildCore() {
  const g = engine.addEntity()
  Transform.create(g)
  Name.create(g, { value: 'Boss Arena' })
  const dais = engine.addEntity()
  Transform.create(dais, { parent: g, position: Vector3.create(CX, 0.2, CZ), scale: Vector3.create(6.8, 0.36, 6.8) })
  GltfContainer.create(dais, { src: W + 'dais.glb', visibleMeshesCollisionMask: ColliderLayer.CL_PHYSICS, invisibleMeshesCollisionMask: 0 })
  for (let i = 0; i < 6; i++) {
    const a = ((30 + 60 * i) * Math.PI) / 180
    const r = CORE_R - 0.7
    const x = CX + r * Math.cos(a)
    const z = CZ + r * Math.sin(a)
    const pil = engine.addEntity()
    Transform.create(pil, { parent: g, position: Vector3.create(x, 2.6, z), scale: Vector3.create(0.55, 5.2, 0.55) })
    GltfContainer.create(pil, { src: W + 'core_pillar.glb', visibleMeshesCollisionMask: ColliderLayer.CL_PHYSICS, invisibleMeshesCollisionMask: 0 })
    const cap = engine.addEntity()
    Transform.create(cap, { parent: g, position: Vector3.create(x, 5.55, z), scale: Vector3.create(0.5, 0.8, 0.5) })
    GltfContainer.create(cap, { src: W + 'core_flame.glb', visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
    Name.create(cap, { value: `CoreFlame_${i}` })
  }
}

/** invisible, very tall barrier just inside the parcel edges so nobody can leave the arena */
function buildBoundary() {
  const h = 60
  const t = 1
  const sides: Array<[number, number, number, number]> = [
    [t / 2, SIZE / 2, t, SIZE], [SIZE - t / 2, SIZE / 2, t, SIZE], [SIZE / 2, t / 2, SIZE, t], [SIZE / 2, SIZE - t / 2, SIZE, t]
  ]
  sides.forEach(([x, z, sx, sz], i) => box(undefined, `Barrier ${i}`, Vector3.create(x, h / 2, z), Vector3.create(sx, h, sz), undefined, false, ColliderLayer.CL_PHYSICS))
}

export function buildArena() {
  buildWalls()
  buildSeals()
  buildCore()
  buildBoundary()
}
