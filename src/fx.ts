import {
  engine,
  Entity,
  GltfContainer,
  GltfNodeModifiers,
  Material,
  MeshRenderer,
  ParticleSystem,
  PBParticleSystem_BlendMode,
  PBParticleSystem_SimulationSpace,
  Transform,
  TextShape
} from '@dcl/sdk/ecs'
import { Color3, Color4, Quaternion, Vector3 } from '@dcl/sdk/math'
import { CX, CZ } from './generated/layout'
import { c3, c4, label, RGB, TAU } from './util'

/**
 * Pooled effect orbs use an 80-triangle GLB instead of the primitive sphere: ~84 pooled spheres were the
 * single largest triangle cost of the scene even while hidden. Colour is applied with GltfNodeModifiers.
 */
const ORB = 'assets/Models/fx/orb.glb'
function orb(e: Entity) {
  GltfContainer.create(e, { src: ORB, visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
}
function tint(e: Entity, col: RGB, intensity: number) {
  GltfNodeModifiers.createOrReplace(e, {
    modifiers: [{ path: '', material: { material: { $case: 'pbr', pbr: { albedoColor: c4(col), emissiveColor: c3(col), emissiveIntensity: intensity, metallic: 0, roughness: 0.5 } } } }]
  })
}

// ------------------------------------------------------------------------------------------
// Burst particle pool (<= 6 emitters, small maxParticles so the whole scene stays under budget)
// ------------------------------------------------------------------------------------------
export type FxKind = 'hit' | 'death' | 'gate' | 'burst' | 'spawn' | 'slam' | 'heal' | 'boom'

interface Preset {
  count: number
  life: number
  speed: [number, number]
  size: [number, number]
  c0: RGB
  c1: RGB
  gravity: number
  radius: number
}

const PRESETS: { [k in FxKind]: Preset } = {
  hit: { count: 10, life: 0.45, speed: [2, 5], size: [0.18, 0.05], c0: [1, 0.9, 0.5], c1: [1, 0.3, 0.1], gravity: 0.3, radius: 0.2 },
  death: { count: 46, life: 1.0, speed: [2, 7], size: [0.4, 0.05], c0: [1, 0.5, 0.15], c1: [0.6, 0.05, 0.3], gravity: 0.2, radius: 0.5 },
  gate: { count: 70, life: 1.6, speed: [2, 8], size: [0.35, 0.05], c0: [1, 0.9, 0.4], c1: [1, 0.3, 0.05], gravity: -0.15, radius: 1.2 },
  burst: { count: 70, life: 0.8, speed: [8, 14], size: [0.45, 0.05], c0: [1, 0.85, 0.35], c1: [1, 0.35, 0.05], gravity: 0, radius: 0.4 },
  spawn: { count: 34, life: 0.9, speed: [1, 4], size: [0.35, 0.05], c0: [0.8, 0.4, 1], c1: [0.3, 0.05, 0.5], gravity: -0.3, radius: 0.8 },
  slam: { count: 50, life: 0.7, speed: [4, 9], size: [0.4, 0.05], c0: [1, 0.55, 0.2], c1: [0.5, 0.05, 0.05], gravity: 0.1, radius: 0.5 },
  heal: { count: 22, life: 0.9, speed: [1, 3], size: [0.25, 0.04], c0: [0.6, 1, 0.5], c1: [1, 0.9, 0.3], gravity: -0.4, radius: 0.5 },
  boom: { count: 90, life: 1.6, speed: [4, 16], size: [0.7, 0.05], c0: [1, 0.95, 0.6], c1: [1, 0.2, 0.05], gravity: 0.05, radius: 1.5 }
}

const EMITTERS = 6
const emitters: Entity[] = []
let emitterI = 0
const pending: Array<{ e: Entity; kind: FxKind; tint?: RGB }> = []

/** `tint` recolours the preset (e.g. a guardian's accent colour): bright core -> darker tail */
export function burst(kind: FxKind, x: number, y: number, z: number, tint?: RGB) {
  const e = emitters[emitterI++ % EMITTERS]
  if (ParticleSystem.has(e)) ParticleSystem.deleteFrom(e)
  Transform.createOrReplace(e, { position: Vector3.create(x, y, z) })
  pending.push({ e, kind, tint })
}

function startPending() {
  while (pending.length) {
    const { e, kind, tint } = pending.pop()!
    const base = PRESETS[kind]
    const p: Preset = tint
      ? {
          ...base,
          c0: [tint[0] * 0.75 + 0.25, tint[1] * 0.75 + 0.25, tint[2] * 0.75 + 0.25],
          c1: [tint[0] * 0.5, tint[1] * 0.5, tint[2] * 0.5]
        }
      : base
    ParticleSystem.createOrReplace(e, {
      active: true,
      rate: 0,
      maxParticles: 100,
      lifetime: p.life,
      gravity: p.gravity,
      initialSize: { start: p.size[0], end: p.size[0] },
      sizeOverTime: { start: 1, end: 0.1 },
      initialColor: { start: c4(p.c0), end: c4(p.c0) },
      colorOverTime: { start: c4(p.c0), end: Color4.create(p.c1[0], p.c1[1], p.c1[2], 0) },
      initialVelocitySpeed: { start: p.speed[0], end: p.speed[1] },
      texture: { src: 'assets/Images/spark.png' },
      blendMode: PBParticleSystem_BlendMode.PSB_ADD,
      billboard: true,
      loop: false,
      simulationSpace: PBParticleSystem_SimulationSpace.PSS_WORLD,
      shape: { $case: 'sphere', sphere: { radius: p.radius } },
      bursts: { values: [{ time: 0, count: p.count }] }
    })
  }
}

// ------------------------------------------------------------------------------------------
// Projectiles (pooled)
// ------------------------------------------------------------------------------------------
interface Proj {
  e: Entity
  on: boolean
  x: number
  y: number
  z: number
  vx: number
  vz: number
  life: number
  dmg: number
  hr: number
  rmin: number
  rmax: number
}
const PROJ_N = 70
const projs: Proj[] = []
let hurtFn: (d: number) => void = () => {}
export const bindHurt = (fn: (d: number) => void) => (hurtFn = fn)

export function fireProj(
  x: number, y: number, z: number, dx: number, dz: number, speed: number, dmg: number,
  col: RGB = [1, 0.35, 0.1], size = 0.55, life = 4, rmin = 0, rmax = 999
) {
  const p = projs.find((q) => !q.on)
  if (!p) return
  const l = Math.hypot(dx, dz) || 1
  p.on = true
  p.x = x
  p.y = y
  p.z = z
  p.vx = (dx / l) * speed
  p.vz = (dz / l) * speed
  p.life = life
  p.dmg = dmg
  p.hr = size * 0.5 + 0.35
  p.rmin = rmin
  p.rmax = rmax
  tint(p.e, col, 4)
  const t = Transform.getMutable(p.e)
  t.position = Vector3.create(x, y, z)
  t.scale = Vector3.create(size, size, size)
}

export function clearProjectiles() {
  for (const p of projs) kill(p)
}

/** remove enemy projectiles within r of (x,z); returns how many */
export function clearProjectilesNear(x: number, z: number, r: number): number {
  let n = 0
  for (const p of projs) {
    if (p.on && Math.hypot(p.x - x, p.z - z) < r) {
      burst('hit', p.x, p.y, p.z)
      kill(p)
      n++
    }
  }
  return n
}

function kill(p: Proj) {
  p.on = false
  const t = Transform.getMutable(p.e)
  t.scale = Vector3.Zero()
  t.position = Vector3.create(0, -60, 0)
}

function updateProjectiles(dt: number, px: number, py: number, pz: number) {
  for (const p of projs) {
    if (!p.on) continue
    p.x += p.vx * dt
    p.z += p.vz * dt
    p.life -= dt
    const r = Math.hypot(p.x - CX, p.z - CZ)
    if (p.life <= 0 || r < p.rmin || r > p.rmax) {
      kill(p)
      continue
    }
    const t = Transform.getMutable(p.e)
    t.position.x = p.x
    t.position.z = p.z
    if (Math.hypot(p.x - px, p.z - pz) < p.hr && Math.abs(p.y - (py + 1.0)) < 1.4) {
      burst('hit', p.x, p.y, p.z)
      kill(p)
      hurtFn(p.dmg)
    }
  }
}

// ------------------------------------------------------------------------------------------
// Astra bolts (cosmetic hit-scan trail)
// ------------------------------------------------------------------------------------------
interface Bolt { e: Entity; t: number; dur: number; a: Vector3; b: Vector3 }
const bolts: Bolt[] = []
let boltI = 0

export function astraBolt(from: Vector3, to: Vector3, col?: RGB) {
  const b = bolts[boltI++ % bolts.length]
  if (col) tint(b.e, col, 6)
  b.t = 0
  b.dur = 0.12
  b.a = Vector3.clone(from)
  b.b = Vector3.clone(to)
  const t = Transform.getMutable(b.e)
  t.position = from
  t.scale = Vector3.create(0.3, 0.3, 0.9)
}

// ------------------------------------------------------------------------------------------
// Expanding chakra rings (Chakra Burst / Shankhnaad / slam shockwaves)
// ------------------------------------------------------------------------------------------
interface Ring { e: Entity; t: number; dur: number; max: number; on: boolean; spin: number }
const rings: Ring[] = []
let ringI = 0

export function ringFx(x: number, y: number, z: number, maxScale: number, dur = 0.5, spin = 900) {
  const r = rings[ringI++ % rings.length]
  r.on = true
  r.t = 0
  r.dur = dur
  r.max = maxScale
  r.spin = spin
  const t = Transform.getMutable(r.e)
  t.position = Vector3.create(x, y, z)
}

// ------------------------------------------------------------------------------------------
// Pickups (Amrit drops)
// ------------------------------------------------------------------------------------------
interface Pickup { root: Entity; on: boolean; x: number; z: number; t: number; kind: string; lbl: Entity }
const pickups: Pickup[] = []
let pickFn: (k: string) => void = () => {}
export const bindPickup = (fn: (k: string) => void) => (pickFn = fn)
const PICK_COL: { [k: string]: [number, number, number] } = {
  amrit: [1, 0.45, 0.85], vajra: [1, 0.95, 0.3], kavacha: [0.3, 1, 0.65], surya: [1, 0.5, 0.2]
}

export function dropPickup(x: number, z: number, kind: string = 'amrit') {
  const p = pickups.find((q) => !q.on)
  if (!p) return
  p.kind = kind
  const tx = TextShape.getMutable(p.lbl)
  tx.text = ({ amrit: 'AMRIT', vajra: 'VAJRA x2', kavacha: 'KAVACHA', surya: 'SURYA' } as { [k: string]: string })[kind] || kind
  const c = PICK_COL[kind] || PICK_COL.amrit
  tint(p.root, c, 5)
  p.on = true
  p.x = x
  p.z = z
  p.t = 18
  const t = Transform.getMutable(p.root)
  t.position = Vector3.create(x, 1.0, z)
  t.scale = Vector3.create(0.55, 0.55, 0.55)
  burst('heal', x, 0.8, z, PICK_COL[kind] || PICK_COL.amrit)
}

function updatePickups(dt: number, px: number, pz: number, time: number) {
  for (const p of pickups) {
    if (!p.on) continue
    p.t -= dt
    const t = Transform.getMutable(p.root)
    t.position.y = 1.0 + Math.sin(time * 3 + p.x) * 0.18
    t.rotation = Quaternion.fromEulerDegrees(0, time * 160, 0)
    if (p.t <= 0) {
      p.on = false
      t.scale = Vector3.Zero()
    } else if (Math.hypot(p.x - px, p.z - pz) < 1.9) {
      p.on = false
      t.scale = Vector3.Zero()
      burst('heal', p.x, 1, p.z)
      pickFn(p.kind)
    }
  }
}

// ------------------------------------------------------------------------------------------
// Ambient embers drifting across the whole vyuha
// ------------------------------------------------------------------------------------------
function createEmbers() {
  const e = engine.addEntity()
  Transform.create(e, { position: Vector3.create(CX, 0.3, CZ) })
  ParticleSystem.create(e, {
    active: true,
    rate: 38,
    maxParticles: 300,
    lifetime: 9,
    gravity: -0.05,
    additionalForce: Vector3.create(0.7, 0, 0.25),
    initialSize: { start: 0.09, end: 0.18 },
    sizeOverTime: { start: 1, end: 0.2 },
    initialColor: { start: Color4.create(1, 0.7, 0.25, 1), end: Color4.create(1, 0.45, 0.1, 1) },
    colorOverTime: { start: Color4.create(1, 0.6, 0.2, 1), end: Color4.create(1, 0.15, 0.05, 0) },
    initialVelocitySpeed: { start: 0.3, end: 1.0 },
    texture: { src: 'assets/Images/spark.png' },
    blendMode: PBParticleSystem_BlendMode.PSB_ADD,
    billboard: true,
    loop: true,
    prewarm: true,
    simulationSpace: PBParticleSystem_SimulationSpace.PSS_WORLD,
    shape: { $case: 'box', box: { size: Vector3.create(74, 1, 74) } }
  })
}

// ------------------------------------------------------------------------------------------
export function initFx() {
  for (let i = 0; i < EMITTERS; i++) emitters.push(engine.addEntity())

  for (let i = 0; i < PROJ_N; i++) {
    const e = engine.addEntity()
    Transform.create(e, { position: Vector3.create(0, -60, 0), scale: Vector3.Zero() })
    orb(e)
    tint(e, [1, 0.4, 0.1], 4)
    projs.push({ e, on: false, x: 0, y: 1, z: 0, vx: 0, vz: 0, life: 0, dmg: 1, hr: 0.6, rmin: 0, rmax: 999 })
  }

  for (let i = 0; i < 8; i++) {
    const e = engine.addEntity()
    Transform.create(e, { position: Vector3.create(0, -60, 0), scale: Vector3.Zero() })
    orb(e)
    tint(e, [1, 0.85, 0.4], 6)
    bolts.push({ e, t: 99, dur: 0.12, a: Vector3.Zero(), b: Vector3.Zero() })
  }

  for (let i = 0; i < 5; i++) {
    const e = engine.addEntity()
    Transform.create(e, { position: Vector3.create(0, -60, 0), scale: Vector3.Zero() })
    GltfContainer.create(e, { src: 'assets/Models/glyphs/chakra.glb', visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
    rings.push({ e, t: 99, dur: 0.5, max: 8, on: false, spin: 900 })
  }

  for (let i = 0; i < 6; i++) {
    const root = engine.addEntity()
    Transform.create(root, { position: Vector3.create(0, -60, 0), scale: Vector3.Zero() })
    orb(root)
    tint(root, [1, 0.8, 0.25], 5)
    const ring = engine.addEntity()
    Transform.create(ring, { parent: root, scale: Vector3.create(1.8, 1.8, 1.8), rotation: Quaternion.fromEulerDegrees(90, 0, 0) })
    GltfContainer.create(ring, { src: 'assets/Models/glyphs/chakra.glb', visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
    // root scale is applied as a uniform 0.55 orb; "scale 0" marks it inactive
    const lb = label(root, '', [0, 2.2, 0], 6, [1, 1, 1])
    pickups.push({ root, on: false, x: 0, z: 0, t: 0, kind: 'amrit', lbl: lb })
  }

  createEmbers()

  let time = 0
  engine.addSystem((dt: number) => {
    time += dt
    startPending()
    const pt = Transform.getOrNull(engine.PlayerEntity)
    const px = pt ? pt.position.x : 0
    const py = pt ? pt.position.y : 0
    const pz = pt ? pt.position.z : 0
    updateProjectiles(dt, px, py, pz)
    updatePickups(dt, px, pz, time)
    for (const b of bolts) {
      if (b.t > b.dur) continue
      b.t += dt
      const k = Math.min(1, b.t / b.dur)
      const t = Transform.getMutable(b.e)
      t.position = Vector3.lerp(b.a, b.b, k)
      if (b.t > b.dur) {
        t.scale = Vector3.Zero()
        t.position = Vector3.create(0, -60, 0)
      }
    }
    for (const r of rings) {
      if (!r.on) continue
      r.t += dt
      const k = Math.min(1, r.t / r.dur)
      const e = 1 - (1 - k) * (1 - k)
      const t = Transform.getMutable(r.e)
      const s = r.max * (0.15 + 0.85 * e)
      t.scale = Vector3.create(s, s, s * 0.3)
      t.rotation = Quaternion.fromEulerDegrees(90, 0, r.t * r.spin)
      if (k >= 1) {
        r.on = false
        t.scale = Vector3.Zero()
        t.position = Vector3.create(0, -60, 0)
      }
    }
  }, 5, 'fx')
}

export const TWO_PI = TAU
