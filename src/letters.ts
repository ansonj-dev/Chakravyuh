import {
  ColliderLayer,
  EasingFunction,
  engine,
  Entity,
  GltfContainer,
  GltfNodeModifiers,
  InputAction,
  MeshCollider,
  pointerEventsSystem,
  Transform,
  Tween,
  TweenLoop,
  TweenSequence
} from '@dcl/sdk/ecs'
import { Color3, Color4, Quaternion, Vector3 } from '@dcl/sdk/math'
import { WallLetter, wallLetters } from './arena'
import { sfx } from './audio'
import { tryAstra } from './combat'
import { burst, dropPickup, ringFx } from './fx'
import { CX, CZ, GATES, SEAL_WORD, WALL_H } from './generated/layout'
import { playerPos } from './player'
import { addScore, floater } from './progress'
import { S, toast } from './state'

/**
 * Letters as gameplay:
 *  - every wall letter breathes (engine-side tweens); when its guardian dies it freezes and glows gold,
 *    with the paired Devanagari letter on the other face;
 *  - each ring, 3 Devanagari letters on the ring's inner wall pulse: strike one with your Astra for a blessing;
 *  - the six seals spell OM KAAL; when the last one breaks the letters fly to the core and assemble.
 */

// ------------------------------------------------------------------------------------------
// breathing / golden letters
// ------------------------------------------------------------------------------------------
const GOLD_MAT = {
  material: {
    $case: 'pbr' as const,
    pbr: {
      albedoColor: Color4.create(1, 0.78, 0.3, 1),
      emissiveColor: Color3.create(1, 0.68, 0.18),
      emissiveIntensity: 2.4,
      metallic: 0.9,
      roughness: 0.25
    }
  }
}
const MANTRA_MAT = {
  material: {
    $case: 'pbr' as const,
    pbr: {
      albedoColor: Color4.create(1, 0.95, 0.75, 1),
      emissiveColor: Color3.create(1, 0.9, 0.55),
      emissiveIntensity: 6,
      metallic: 0,
      roughness: 0.2
    }
  }
}

function rnd01(i: number) {
  const r = Math.sin(i * 12.9898) * 43758.5453
  return r - Math.floor(r)
}

function breathe(e: Entity, base: { p: Vector3; r: Quaternion; s: Vector3 }, dev: boolean, i: number) {
  const rnd = rnd01(i)
  const bob = 0.14 + rnd * 0.16
  const sway = 5 + rnd * 7
  const grow = 1.05 + rnd * 0.06
  const lo = Vector3.create(base.p.x, base.p.y - bob * 0.5, base.p.z)
  const hi = Vector3.create(base.p.x, base.p.y + bob, base.p.z)
  const q = (deg: number) => Quaternion.multiply(base.r, Quaternion.fromEulerDegrees(0, deg, 0))
  const s0 = base.s
  const s1 = Vector3.create(base.s.x * grow, base.s.y * grow, base.s.z)
  Tween.createOrReplace(e, {
    mode: Tween.Mode.MoveRotateScale({
      position: dev ? { start: hi, end: lo } : { start: lo, end: hi },
      rotation: { start: q(dev ? sway : -sway), end: q(dev ? -sway : sway) },
      scale: dev ? { start: s1, end: s0 } : { start: s0, end: s1 }
    }),
    duration: 1500 + Math.floor(rnd * 1800),
    easingFunction: EasingFunction.EF_EASESINE,
    currentTime: rnd
  })
  TweenSequence.createOrReplace(e, { sequence: [], loop: TweenLoop.TL_YOYO })
}

function freeze(e: Entity, base: { p: Vector3; r: Quaternion; s: Vector3 }) {
  Tween.deleteFrom(e)
  TweenSequence.deleteFrom(e)
  const t = Transform.getMutable(e)
  t.position = base.p
  t.rotation = base.r
  t.scale = base.s
}

function restyle(w: WallLetter, i: number) {
  const gold = !!S.killed[w.letter]
  for (const dev of [false, true]) {
    const e = dev ? w.dev : w.en
    const base = dev ? w.devBase : w.enBase
    if (gold) {
      freeze(e, base)
      GltfNodeModifiers.createOrReplace(e, { modifiers: [{ path: '', material: GOLD_MAT }] })
    } else {
      GltfNodeModifiers.deleteFrom(e)
      breathe(e, base, dev, i * 2 + (dev ? 1 : 0))
    }
  }
}

export function animateLetters() {
  wallLetters.forEach((w, i) => restyle(w, i))
}

/** a guardian died: its letters on every wall stop breathing and glow gold */
export function letterKilled(letter: string) {
  wallLetters.forEach((w, i) => {
    if (w.letter === letter && !mantra.some((m) => m.w === w)) restyle(w, i)
  })
}

// ------------------------------------------------------------------------------------------
// Beej Mantra: 3 pulsing Devanagari letters per ring
// ------------------------------------------------------------------------------------------
interface Mantra { w: WallLetter; idx: number; hit: Entity }
const mantra: Mantra[] = []

export function startMantra(ring: number) {
  clearMantra()
  if (ring < 0 || ring > 5) return
  const pool = wallLetters.map((w, idx) => ({ w, idx })).filter((o) => o.w.ring === ring)
  for (let k = 0; k < 3 && pool.length; k++) {
    const { w, idx } = pool.splice(Math.floor(Math.random() * pool.length), 1)[0]
    // pulse the Devanagari glyph
    Tween.deleteFrom(w.dev)
    TweenSequence.deleteFrom(w.dev)
    const b = w.devBase
    const tr = Transform.getMutable(w.dev)
    tr.position = b.p
    tr.rotation = b.r
    tr.scale = b.s
    Tween.createOrReplace(w.dev, {
      mode: Tween.Mode.Scale({ start: b.s, end: Vector3.create(b.s.x * 1.35, b.s.y * 1.35, b.s.z) }),
      duration: 380,
      easingFunction: EasingFunction.EF_EASESINE
    })
    TweenSequence.createOrReplace(w.dev, { sequence: [], loop: TweenLoop.TL_YOYO })
    GltfNodeModifiers.createOrReplace(w.dev, { modifiers: [{ path: '', material: MANTRA_MAT }] })
    // invisible pointer box in front of the glyph (one listener per mantra letter)
    const hit = engine.addEntity()
    Transform.create(hit, {
      position: Vector3.create(b.p.x + w.nx * 0.3, b.p.y, b.p.z + w.nz * 0.3),
      rotation: b.r,
      scale: Vector3.create(2.4, 2.8, 0.5)
    })
    MeshCollider.setBox(hit, ColliderLayer.CL_POINTER)
    const m: Mantra = { w, idx, hit }
    pointerEventsSystem.onPointerDown(
      { entity: hit, opts: { button: InputAction.IA_POINTER, maxDistance: 34, hoverText: 'Strike the Beej Mantra' } },
      () => tryAstra(b.p.x, b.p.y, b.p.z, () => strike(m))
    )
    mantra.push(m)
  }
}

function release(m: Mantra) {
  pointerEventsSystem.removeOnPointerDown(m.hit)
  engine.removeEntity(m.hit)
  const i = mantra.indexOf(m)
  if (i >= 0) mantra.splice(i, 1)
  restyle(m.w, m.idx)
}

export function clearMantra() {
  while (mantra.length) release(mantra[0])
}

function strike(m: Mantra) {
  const b = m.w.devBase
  release(m)
  S.mantraHits++
  addScore(250)
  burst('gate', b.p.x, b.p.y, b.p.z, [1, 0.85, 0.4])
  ringFx(b.p.x, 0.2, b.p.z, 4, 0.5, 300)
  sfx('sfx_pickup', 0.8, 1.9)
  sfx('sfx_ui', 0.7, 1.4)
  const roll = Math.random()
  let what: string
  if (roll < 0.4) {
    S.mantra = 10
    what = '+25% DAMAGE 10s'
  } else if (roll < 0.7) {
    // the Amrit falls at the foot of the struck letter, inside the corridor
    dropPickup(b.p.x + m.w.nx * 1.4, b.p.z + m.w.nz * 1.4, 'amrit')
    what = 'AMRIT'
  } else {
    S.conchCd = 0
    what = 'SHANKH READY'
  }
  floater(`MANTRA STRUCK  +250 · ${what}`, 2)
}

// ------------------------------------------------------------------------------------------
// OM KAAL: the six seal letters assemble over the core
// ------------------------------------------------------------------------------------------
const word: Entity[] = []
let wheel: Entity | undefined
let om: Entity | undefined
let cineT = -1
let cineDone: (() => void) | undefined
const WORD_Y = 11.5

function glyph(src: string, p: Vector3, r: Quaternion, s: number) {
  const e = engine.addEntity()
  Transform.create(e, { position: p, rotation: r, scale: Vector3.create(s, s, 1) })
  GltfContainer.create(e, { src, visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
  return e
}

/** cinematic when the sixth seal breaks; `onDone` opens the boss gate */
export function playOmKaal(onDone: () => void) {
  clearOmKaal()
  const p = playerPos()
  const yaw = (Math.atan2(p.x - CX, p.z - CZ) * 180) / Math.PI // local +Z faces the player
  const rot = Quaternion.fromEulerDegrees(0, yaw, 0)
  const rx = Math.cos((yaw * Math.PI) / 180) // local +X in world
  const rz = -Math.sin((yaw * Math.PI) / 180)
  // reading left -> right for the viewer = local +X -> -X;  "OM  KAAL"
  const offs = [3.6, 2.4, 0.6, -0.6, -1.8, -3.0]
  SEAL_WORD.forEach((L, k) => {
    const g = GATES[k]
    const from = Vector3.create(g.x, WALL_H[k] + 1, g.z)
    const to = Vector3.create(CX + rx * offs[k], WORD_Y, CZ + rz * offs[k])
    const e = glyph(`assets/Models/glyphs/en_${L}.glb`, from, rot, 1.7)
    Tween.create(e, { mode: Tween.Mode.Move({ start: from, end: to }), duration: 2000 + k * 120, easingFunction: EasingFunction.EF_EASEOUTQUAD })
    word.push(e)
  })
  wheel = engine.addEntity()
  Transform.create(wheel, { position: Vector3.create(CX, WORD_Y, CZ), rotation: rot, scale: Vector3.Zero() })
  GltfContainer.create(wheel, { src: 'assets/Models/glyphs/chakra.glb', visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
  om = glyph('assets/Models/glyphs/de_Z.glb', Vector3.create(CX, WORD_Y + 2.6, CZ), rot, 0.01)
  cineT = 0
  cineDone = onDone
  sfx('sfx_conch', 1, 0.8)
  toast('ॐ  KAAL', 'The six seals spell the name of Time...', 3.2)
}

export function clearOmKaal() {
  for (const e of word) engine.removeEntity(e)
  word.length = 0
  if (wheel) engine.removeEntity(wheel)
  if (om) engine.removeEntity(om)
  wheel = om = undefined
  cineT = -1
  cineDone = undefined
}

function lettersSystem(dt: number) {
  if (cineT < 0) return
  const before = cineT
  cineT += dt
  if (wheel) {
    // the wheel grows in behind the word as the letters arrive, then keeps turning
    const k = Math.min(1, Math.max(0, (cineT - 1.2) / 1.2))
    const s = 6.5 * k * k * (3 - 2 * k)
    const t = Transform.getMutable(wheel)
    t.scale = Vector3.create(s, s, 2)
    const base = Transform.get(word[0] ?? wheel).rotation
    t.rotation = Quaternion.multiply(base, Quaternion.fromEulerDegrees(0, 0, cineT * 40))
  }
  if (om) {
    const k = Math.min(1, Math.max(0, (cineT - 2.0) / 0.6))
    const s = 2.8 * k
    Transform.getMutable(om).scale = Vector3.create(s, s, 1.2)
  }
  if (before < 2.6 && cineT >= 2.6) {
    burst('boom', CX, WORD_Y, CZ, [1, 0.8, 0.35])
    ringFx(CX, 0.3, CZ, 18, 1.0, 200)
    sfx('sfx_gate', 1, 0.8)
    const f = cineDone
    cineDone = undefined
    if (f) f()
  }
}

export function initLetters() {
  animateLetters()
  engine.addSystem(lettersSystem, 8, 'letters')
}
