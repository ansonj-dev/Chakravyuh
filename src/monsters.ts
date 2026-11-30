import {
  Billboard,
  BillboardMode,
  ColliderLayer,
  engine,
  Entity,
  GltfContainer,
  InputAction,
  MeshCollider,
  pointerEventsSystem,
  TextShape,
  Transform
} from '@dcl/sdk/ecs'
import { Color4, Quaternion, Vector3 } from '@dcl/sdk/math'
import { sfx } from './audio'
import { tryAstra } from './combat'
import { BIJA, DIFF, HARD, MonDef } from './config'
import { astraBolt, burst, dropPickup, fireProj, ringFx } from './fx'
import { astraDamage, currentWeapon, onKill, rollDrop, STAT } from './progress'
import { CORE_R, CX, CZ, GROUP_BOUNDS } from './generated/layout'
import { MODELS } from './generated/models'
import { letterKilled } from './letters'
import { hurtPlayer, playerPos } from './player'
import { S } from './state'
import { angDiff, clamp, label, pivot, prim, RGB, TAU, yawTo } from './util'

type AnimKind = 'leg' | 'arm' | 'armR' | 'seg' | 'wing' | 'sway'
interface Anim { e: Entity; kind: AnimKind; i: number; base?: number }

export interface Monster {
  def: MonDef
  root: Entity
  hit: Entity
  barRoot: Entity
  barFg: Entity
  nameLbl: Entity
  sigil?: Entity
  tele: Entity
  hp: number
  max: number
  x: number
  z: number
  yaw: number
  state: 'spawn' | 'idle' | 'wind' | 'dash' | 'dead'
  t: number
  cd: number
  stun: number
  pop: number
  dashDx: number
  dashDz: number
  dashHit: boolean
  windT: number
  rmin: number
  rmax: number
  group: number
  anim: Anim[]
  ph: number
  height: number
  moving: boolean
  scaleBase: number
  ring: number
  enraged: boolean
}

export const monsters: Monster[] = []

const dark = (c: RGB): RGB => [c[0] * 0.45, c[1] * 0.45, c[2] * 0.45]
const BONE: RGB = [0.95, 0.9, 0.8]
const BAR_W = 1.3

// =======================================================================================
// Body builders (local space: +Z forward, feet at y = 0)
// =======================================================================================
function buildHumanoid(m: Monster, giant: boolean) {
  const { def, root, anim } = m
  const col = def.color
  const acc = def.accent
  const w = giant ? 1.25 : 1
  for (const sx of [-1, 1]) {
    const pv = pivot(root, [sx * 0.27 * w, 1.0, 0])
    prim(pv, 'cyl', [0, -0.5, 0], [0.32 * w, 1.0, 0.32 * w], dark(col))
    prim(pv, 'box', [0, -0.95, 0.12], [0.34 * w, 0.14, 0.5], dark(col))
    anim.push({ e: pv, kind: 'leg', i: sx })
  }
  prim(root, 'sphere', [0, 1.55, 0], [0.95 * w, 1.1, 0.65 * w], col, { metal: 0.3 })
  prim(root, 'box', [0, 1.5, 0.3 * w], [0.26, 1.05, 0.06], acc, { em: 1.6, rot: [0, 0, 18] })
  prim(root, 'box', [0, 1.05, 0], [0.9 * w, 0.14, 0.7 * w], acc, { em: 0.8, metal: 0.8 })
  prim(root, 'sphere', [0, 2.35, 0.02], [0.56, 0.6, 0.56], col)
  if (def.eyes === 1) {
    prim(root, 'sphere', [0, 2.4, 0.25], [0.26, 0.26, 0.2], [1, 1, 0.8], { em: 2, emCol: acc })
    prim(root, 'sphere', [0, 2.4, 0.33], [0.1, 0.1, 0.06], [0, 0, 0])
  } else {
    for (const sx of [-1, 1]) prim(root, 'sphere', [sx * 0.15, 2.4, 0.26], [0.13, 0.1, 0.1], acc, { em: 4 })
  }
  if (def.horns) {
    for (let i = 0; i < def.horns; i++) {
      const sx = i % 2 === 0 ? -1 : 1
      prim(root, 'cone', [sx * 0.24, 2.78, 0], [0.15, 0.55, 0.15], BONE, { rot: [0, 0, -sx * 24] })
    }
  } else if (def.body !== 'giant') {
    prim(root, 'cone', [0, 2.8, 0], [0.34, 0.4, 0.34], acc, { em: 0.8, metal: 0.9 }) // crown
  }
  if (def.mane) {
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * TAU
      prim(root, 'sphere', [Math.cos(a) * 0.5, 2.35 + Math.sin(a) * 0.5, -0.1], [0.34, 0.34, 0.34], acc, { em: 0.7 })
    }
  }
  for (const sx of [-1, 1]) {
    const pv = pivot(root, [sx * 0.66 * w, 1.95, 0])
    prim(pv, 'cyl', [0, -0.45, 0], [0.23 * w, 0.95, 0.23 * w], col)
    prim(pv, 'sphere', [0, -0.98, 0], [0.24, 0.24, 0.24], acc, { em: 1.5 })
    if (giant) prim(pv, 'sphere', [0, 0.05, 0], [0.5, 0.45, 0.5], acc, { metal: 0.8, em: 0.4 })
    if (sx === 1) {
      prim(pv, 'cyl', [0, -0.98, 0.45], [0.08, 1.8, 0.08], dark(col), { rot: [90, 0, 0] })
      prim(pv, 'cone', [0, -0.98, 1.5], [0.22, 0.65, 0.1], BONE, { rot: [90, 0, 0], em: 0.6, emCol: acc })
    }
    anim.push({ e: pv, kind: sx === 1 ? 'armR' : 'arm', i: sx })
  }
  m.height = giant ? 3.2 : 3.1
}

function buildSerpent(m: Monster) {
  const { def, root, anim } = m
  const col = def.color
  const acc = def.accent
  const N = 10
  for (let i = 0; i < N; i++) {
    const r = 0.52 - i * 0.034
    const y = i < 2 ? r + 0.25 * (2 - i) : r
    const e = prim(root, 'sphere', [0, y, -i * 0.5], [r * 2, r * 2, r * 2.2], i % 2 === 0 ? col : dark(col), { metal: 0.3 })
    anim.push({ e, kind: 'seg', i, base: y })
  }
  prim(root, 'sphere', [0, 1.1, 0.3], [0.62, 0.5, 0.85], col)
  prim(root, 'sphere', [0, 1.05, 0.0], [1.5, 1.0, 0.18], dark(col)) // hood
  prim(root, 'sphere', [0, 1.05, -0.02], [1.0, 0.7, 0.2], acc, { em: 0.6 })
  for (const sx of [-1, 1]) prim(root, 'sphere', [sx * 0.2, 1.22, 0.62], [0.13, 0.1, 0.1], acc, { em: 4 })
  prim(root, 'box', [0, 0.98, 0.85], [0.06, 0.04, 0.5], [1, 0.1, 0.1], { em: 1 })
  m.height = 2.1
}

function buildBeast(m: Monster) {
  const { def, root, anim } = m
  const col = def.color
  const acc = def.accent
  prim(root, 'sphere', [0, 1.05, 0], [1.0, 0.9, 1.75], col, { metal: 0.2 })
  prim(root, 'sphere', [0, 1.4, 1.1], [0.62, 0.58, 0.82], col)
  prim(root, 'sphere', [0, 1.22, 1.55], [0.4, 0.34, 0.42], dark(col))
  for (const sx of [-1, 1]) {
    prim(root, 'sphere', [sx * 0.2, 1.55, 1.38], [0.12, 0.1, 0.1], acc, { em: 4 })
    prim(root, 'sphere', [sx * 0.34, 1.78, 0.98], [0.22, 0.4, 0.1], dark(col), { rot: [0, 0, -sx * 25] }) // ears
    for (const sz of [-1, 1]) {
      const pv = pivot(root, [sx * 0.38, 0.8, sz * 0.62])
      prim(pv, 'cyl', [0, -0.4, 0], [0.26, 0.8, 0.26], dark(col))
      anim.push({ e: pv, kind: 'leg', i: sx * sz })
    }
  }
  if (def.horns) {
    for (const sx of [-1, 1]) {
      prim(root, 'cone', [sx * 0.52, 1.8, 0.95], [0.18, 0.85, 0.18], BONE, { rot: [0, 0, -sx * 72] })
      prim(root, 'cone', [sx * 0.98, 1.97, 0.95], [0.12, 0.55, 0.12], BONE, { rot: [0, 0, sx * 10] })
    }
  }
  if (def.trunk) {
    for (let i = 0; i < 4; i++) prim(root, 'cyl', [0, 1.2 - i * 0.28, 1.6 + i * 0.12], [0.26 - i * 0.03, 0.34, 0.26 - i * 0.03], col, { rot: [-20, 0, 0] })
  }
  if (def.tusks) {
    for (const sx of [-1, 1]) prim(root, 'cone', [sx * 0.34, 1.0, 1.85], [0.12, 0.8, 0.12], BONE, { rot: [70, 0, -sx * 12] })
  }
  if (def.mane) {
    for (let i = 0; i < 9; i++) {
      const a = (i / 9) * TAU
      prim(root, 'sphere', [Math.cos(a) * 0.55, 1.45 + Math.sin(a) * 0.5, 0.75], [0.36, 0.36, 0.36], acc, { em: 0.9 })
    }
  }
  prim(root, 'cyl', [0, 1.1, -1.05], [0.12, 1.0, 0.12], dark(col), { rot: [-60, 0, 0] }) // tail
  prim(root, 'sphere', [0, 0.8, -1.5], [0.24, 0.24, 0.24], acc, { em: 1.5 })
  m.height = 2.3
}

function buildBird(m: Monster) {
  const { def, root, anim } = m
  const col = def.color
  const acc = def.accent
  prim(root, 'sphere', [0, 1.9, 0], [0.75, 0.62, 1.05], col)
  for (const sx of [-1, 1]) {
    const pv = pivot(root, [sx * 0.2, 1.6, 0])
    prim(pv, 'cyl', [0, -0.8, 0], [0.09, 1.6, 0.09], acc, { metal: 0.4 })
    prim(pv, 'box', [0, -1.58, 0.15], [0.3, 0.06, 0.45], acc)
    anim.push({ e: pv, kind: 'leg', i: sx })
    const wv = pivot(root, [sx * 0.4, 2.1, 0])
    prim(wv, 'box', [sx * 0.6, 0, -0.05], [1.2, 0.06, 0.8], col, { rot: [0, 0, 0] })
    prim(wv, 'box', [sx * 1.25, 0, -0.1], [0.8, 0.05, 0.6], dark(col))
    anim.push({ e: wv, kind: 'wing', i: sx })
    prim(root, 'sphere', [sx * 0.14, 3.78, 1.0], [0.1, 0.09, 0.09], [0.1, 0.1, 0.1], { em: 3, emCol: [1, 0.2, 0.2] })
  }
  const necks: Array<[number, number, number]> = [[2.4, 0.2, -10], [2.9, 0.4, -20], [3.35, 0.6, -30]]
  for (const n of necks) prim(root, 'cyl', [0, n[0], n[1]], [0.16, 0.65, 0.16], col, { rot: [n[2], 0, 0] })
  prim(root, 'sphere', [0, 3.7, 0.9], [0.32, 0.3, 0.42], col)
  prim(root, 'cone', [0, 3.62, 1.5], [0.12, 0.95, 0.12], acc, { rot: [90, 0, 0], em: 0.5 })
  prim(root, 'cone', [0, 3.95, 0.8], [0.1, 0.4, 0.1], acc, { rot: [-30, 0, 0], em: 1 })
  m.height = 4.3
}

// Blender-built guardian: one GLB per moving part, each placed at its joint so the same
// leg / arm / wing swings as the primitive bodies above drive it.
const PART_ANIM: { [part: string]: { kind: AnimKind; i: number } } = {
  legL: { kind: 'leg', i: -1 },
  legR: { kind: 'leg', i: 1 },
  armL: { kind: 'arm', i: -1 },
  armR: { kind: 'armR', i: 1 },
  wingL: { kind: 'wing', i: -1 },
  wingR: { kind: 'wing', i: 1 },
  upper: { kind: 'sway', i: 0 }
}

function buildModel(m: Monster, key: string) {
  const md = MODELS[key]
  const ents: { [part: string]: Entity } = {}
  for (const p of md.parts) {
    const e = engine.addEntity()
    const parent = p.parent ? ents[p.parent] : m.root
    Transform.create(e, { parent, position: Vector3.create(p.pos[0], p.pos[1], p.pos[2]) })
    GltfContainer.create(e, { src: `assets/Models/monsters/${key}/${p.part}.glb`, visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
    ents[p.part] = e
    const a = PART_ANIM[p.part]
    if (a) m.anim.push({ e, kind: a.kind, i: a.i })
  }
  m.height = md.height
}

function modelKey(def: MonDef): string | undefined {
  const k = def.model ?? def.letter
  return MODELS[k] ? k : undefined
}

function dims(def: MonDef): [number, number, number] {
  const k = modelKey(def)
  if (k) {
    const s = MODELS[k].size
    return [Math.max(1.3, s[0] * 0.6), s[1], Math.max(1.3, s[2])]
  }
  switch (def.body) {
    case 'serpent': return [1.8, 2.0, 3.2]
    case 'beast': return [2.0, 2.3, 3.2]
    case 'bird': return [1.6, 4.4, 1.6]
    case 'giant': return [1.9, 3.3, 1.7]
    default: return [1.4, 3.0, 1.4]
  }
}

// =======================================================================================
// Spawning
// =======================================================================================
export function spawnMonster(def: MonDef, x: number, z: number, group: number): Monster {
  const [rmin, rmax] = group >= 6 ? ([3.6, CORE_R - 0.4] as [number, number]) : GROUP_BOUNDS[group]
  const root = engine.addEntity()
  Transform.create(root, { position: Vector3.create(x, -1.2, z), scale: Vector3.create(0.01, 0.01, 0.01) })
  const m: Monster = {
    def, root, hit: engine.addEntity(), barRoot: engine.addEntity(), barFg: engine.addEntity(), nameLbl: engine.addEntity(),
    tele: root, hp: 1, max: 1, x, z, yaw: 0, state: 'spawn', t: 0, cd: 1.2 + Math.random(),
    stun: 0, pop: 0, dashDx: 0, dashDz: 1, dashHit: false, windT: 0, rmin, rmax, group, anim: [], ph: Math.random() * 6,
    height: 3, moving: false, scaleBase: def.scale, ring: Math.min(5, Math.max(0, group)), enraged: false
  }
  {
    const hm = (def.dummy ? 1 : DIFF.hp[m.ring]) * (S.hard && !def.dummy ? HARD.hp : 1) * (def.mini && !def.dummy ? 0.6 : 1)
    m.hp = m.max = Math.max(1, Math.ceil(def.hp * hm))
  }
  const key = modelKey(def)
  if (key) buildModel(m, key)
  else {
    switch (def.body) {
      case 'serpent': buildSerpent(m); break
      case 'beast': buildBeast(m); break
      case 'bird': buildBird(m); break
      case 'giant': buildHumanoid(m, true); break
      default: buildHumanoid(m, false)
    }
  }

  // pointer hit-box (pointer layer only: never blocks the player)
  const d = dims(def)
  Transform.create(m.hit, { parent: root, position: Vector3.create(0, d[1] / 2, 0), scale: Vector3.create(d[0], d[1], d[2]) })
  MeshCollider.setBox(m.hit, ColliderLayer.CL_POINTER)
  pointerEventsSystem.onPointerDown(
    { entity: m.hit, opts: { button: InputAction.IA_POINTER, maxDistance: 34, hoverText: def.name } },
    () => tryAstra(m.x, m.height * def.scale * 0.5, m.z, () => hitMonster(m, astraDamage()))
  )

  // telegraph (world-space, shown while winding up)
  const teleCol: RGB = def.kind === 'spitter' ? [1, 0.9, 0.3] : [1, 0.1, 0.05]
  const t = prim(undefined, def.kind === 'slammer' ? 'cyl' : def.kind === 'spitter' ? 'sphere' : 'box', [x, 0.06, z], [0, 0, 0], teleCol, { em: 2.5, alpha: 0.38 })
  m.tele = t

  // floating bar + name + sigil
  const barY = m.height * def.scale + 0.45
  Transform.create(m.barRoot, { position: Vector3.create(x, barY, z) })
  prim(m.barRoot, 'box', [0, 0, 0], [BAR_W + 0.1, 0.17, 0.05], [0.05, 0.02, 0.05])
  Transform.create(m.barFg, { parent: m.barRoot, position: Vector3.create(0, 0, 0), scale: Vector3.create(BAR_W, 0.12, 0.09) })
  prim(m.barFg, 'box', [0, 0, 0], [1, 1, 1], [1, 0.25, 0.2], { em: 2 })
  m.nameLbl = label(m.barRoot, def.mini ? def.name : `${def.letter} · ${def.name}`, [0, 0.38, 0], 2.2, [1, 0.92, 0.7])
  Billboard.create(m.barRoot, { billboardMode: BillboardMode.BM_Y })
  if (!def.mini) {
    const s = engine.addEntity()
    Transform.create(s, { position: Vector3.create(x, barY + 1.15, z) })
    const en = engine.addEntity()
    Transform.create(en, { parent: s, position: Vector3.create(-0.42, 0, 0), scale: Vector3.create(0.75, 0.75, 0.75) })
    GltfContainer.create(en, { src: `assets/Models/glyphs/en_${def.letter}.glb`, visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
    const de = engine.addEntity()
    Transform.create(de, { parent: s, position: Vector3.create(0.42, 0, 0), scale: Vector3.create(0.75, 0.75, 0.75) })
    GltfContainer.create(de, { src: `assets/Models/glyphs/de_${def.letter}.glb`, visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
    m.sigil = s
  }
  monsters.push(m)
  burst('spawn', x, 0.4, z, def.accent)
  return m
}


// =======================================================================================
// Damage / death
// =======================================================================================
/** player's Astra hit: damage + optional chain arc to a second foe */
function hitMonster(m: Monster, dmg: number) {
  damageMonster(m, dmg)
  if (STAT.chain > 0) {
    let best: Monster | undefined
    let bd = 8
    for (const o of monsters) {
      if (o === m || o.state === 'dead' || o.state === 'spawn') continue
      const d = Math.hypot(o.x - m.x, o.z - m.z)
      if (d < bd) { bd = d; best = o }
    }
    if (best) {
      burst('hit', best.x, best.height * best.def.scale * 0.5, best.z, [0.6, 0.8, 1])
      damageMonster(best, dmg * STAT.chain)
    }
  }
  weaponFollowUp(m.x, m.z, dmg, m)
}

const alive = (o: Monster) => o.state !== 'dead' && o.state !== 'spawn'

/**
 * The chosen weapon's extra behaviour after a direct Astra hit at (x, z):
 * Gada splashes around the target, Trishul pierces foes behind it, Sudarshan Chakra bounces.
 * Also called by the boss so Kaaldoots around him take the follow-up.
 */
export function weaponFollowUp(x: number, z: number, dmg: number, target?: Monster) {
  const w = currentWeapon()
  const p = playerPos()
  if (w.splash) {
    const { r, k } = w.splash
    ringFx(x, 0.2, z, r * 2.2, 0.35, 700)
    burst('slam', x, 0.4, z, w.col)
    for (const o of monsters) if (o !== target && alive(o) && Math.hypot(o.x - x, o.z - z) < r + o.def.scale * 0.4) damageMonster(o, dmg * k)
  } else if (w.pierce) {
    const { n, width, k } = w.pierce
    const dx = x - p.x
    const dz = z - p.z
    const l = Math.hypot(dx, dz) || 1
    const ux = dx / l
    const uz = dz / l
    const hits = monsters
      .filter((o) => o !== target && alive(o))
      .map((o) => ({ o, t: (o.x - p.x) * ux + (o.z - p.z) * uz, d: Math.abs((o.x - p.x) * uz - (o.z - p.z) * ux) }))
      .filter((h) => h.t > l && h.t < w.range && h.d < width + h.o.def.scale * 0.3)
      .sort((a, b) => a.t - b.t)
      .slice(0, n)
    let last = Vector3.create(x, 1.3, z)
    for (const h of hits) {
      const to = Vector3.create(h.o.x, h.o.height * h.o.def.scale * 0.5, h.o.z)
      astraBolt(last, to, w.col)
      last = to
      damageMonster(h.o, dmg * k)
    }
  } else if (w.bounce) {
    const { n, r, k } = w.bounce
    const done = new Set<Monster>()
    if (target) done.add(target)
    let cx = x
    let cz = z
    let d = dmg
    for (let i = 0; i < n; i++) {
      let best: Monster | undefined
      let bd = r
      for (const o of monsters) {
        if (done.has(o) || !alive(o)) continue
        const dd = Math.hypot(o.x - cx, o.z - cz)
        if (dd < bd) { bd = dd; best = o }
      }
      if (!best) break
      d *= k
      done.add(best)
      astraBolt(Vector3.create(cx, 1.4, cz), Vector3.create(best.x, best.height * best.def.scale * 0.5, best.z), w.col)
      damageMonster(best, d)
      cx = best.x
      cz = best.z
    }
  }
}

export function damageMonster(m: Monster, dmg: number) {
  if (m.state === 'dead' || m.state === 'spawn') return
  m.hp -= dmg
  m.pop = 0.14
  burst('hit', m.x, m.height * m.def.scale * 0.55, m.z, m.def.accent)
  sfx('sfx_hit', 0.6, 0.9 + Math.random() * 0.25)
  S.lastHit = { name: m.def.name, title: m.def.title, letter: m.def.dummy ? '' : m.def.mini ? '' : m.def.letter, hp: Math.max(0, m.hp), max: m.max, t: 3 }
  Transform.getMutable(m.barFg).scale.x = BAR_W * clamp(m.hp / m.max, 0.001, 1)
  Transform.getMutable(m.barFg).position.x = -(BAR_W * (1 - clamp(m.hp / m.max, 0, 1))) / 2
  if (!m.enraged && m.hp > 0 && m.hp < m.max * 0.5 && !m.def.dummy && !m.def.mini) {
    m.enraged = true
    burst('spawn', m.x, 1, m.z, [1, 0.2, 0.1])
    sfx('sfx_roar', 0.4, 1.3)
    TextShape.getMutableOrNull(m.nameLbl)!.textColor = Color4.create(1, 0.25, 0.2, 1)
  }
  if (m.hp <= 0) kill(m)
}

function kill(m: Monster) {
  m.state = 'dead'
  m.t = 0
  Transform.getMutable(m.tele).scale = Vector3.Zero()
  pointerEventsSystem.removeOnPointerDown(m.hit)
  if (!m.def.dummy) S.groupAlive--
  if (!m.def.mini) {
    S.killed[m.def.letter] = true
    S.killedCount++
    letterKilled(m.def.letter)
  }
  if (!m.def.dummy) onKill(m.def.dummy ? 0 : m.def.mini ? Math.max(1, m.def.hp * 0.5) : m.def.hp, m.ring)
  sfx('sfx_death', 0.75, 0.9 + Math.random() * 0.2)
  burst('death', m.x, m.height * m.def.scale * 0.5, m.z, m.def.accent)
  if (m.def.splits) {
    for (const sx of [-1, 1]) {
      const a = Math.atan2(m.z - CZ, m.x - CX) + sx * 0.12
      const r = clamp(Math.hypot(m.x - CX, m.z - CZ), m.rmin + 0.7, m.rmax - 0.7)
      const b = spawnMonster(BIJA, CX + Math.cos(a) * r, CZ + Math.sin(a) * r, m.group)
      b.cd = 0.4
      S.groupAlive++
    }
  }
  if (!m.def.mini) rollDrop(m.x, m.z, dropPickup)
}

export function livingMonsters(): Monster[] {
  return monsters.filter((m) => m.state !== 'dead')
}

/** burst-style area damage */
export function areaDamage(x: number, z: number, r: number, dmg: number) {
  for (const m of monsters) {
    if (m.state === 'dead' || m.state === 'spawn') continue
    if (Math.hypot(m.x - x, m.z - z) < r + m.def.scale * 0.5) damageMonster(m, dmg)
  }
}

export function stunAll(x: number, z: number, r: number, secs: number) {
  for (const m of monsters) {
    if (m.state === 'dead' || m.state === 'spawn') continue
    if (Math.hypot(m.x - x, m.z - z) < r) {
      m.stun = secs
      if (m.state === 'wind' || m.state === 'dash') {
        m.state = 'idle'
        m.cd = 1.2
        Transform.getMutable(m.tele).scale = Vector3.Zero()
      }
    }
  }
}

/** remove every monster instantly (restart / cleanup) */
export function clearMonsters() {
  for (const m of monsters) removeMonster(m)
  monsters.length = 0
}

function removeMonster(m: Monster) {
  pointerEventsSystem.removeOnPointerDown(m.hit)
  engine.removeEntityWithChildren(m.root)
  engine.removeEntityWithChildren(m.barRoot)
  engine.removeEntity(m.tele)
  if (m.sigil) engine.removeEntityWithChildren(m.sigil)
}

// =======================================================================================
// AI
// =======================================================================================
function steer(m: Monster, tx: number, tz: number, speed: number, dt: number, away = false) {
  const rm = Math.hypot(m.x - CX, m.z - CZ)
  const rt = Math.hypot(tx - CX, tz - CZ)
  const am = Math.atan2(m.z - CZ, m.x - CX)
  const at = Math.atan2(tz - CZ, tx - CX)
  const da = angDiff(at, am)
  const arc = Math.abs(da) * rm
  const sameBand = rt > m.rmin - 1.2 && rt < m.rmax + 1.2
  let dx: number, dz: number
  if (sameBand && arc < 4.5) {
    const l = Math.hypot(tx - m.x, tz - m.z) || 1
    dx = (tx - m.x) / l
    dz = (tz - m.z) / l
  } else {
    const s = da >= 0 ? 1 : -1
    dx = -Math.sin(am) * s
    dz = Math.cos(am) * s
  }
  if (away) {
    dx = -dx
    dz = -dz
  }
  m.x += dx * speed * dt
  m.z += dz * speed * dt
  m.moving = true
  clampBand(m)
}

function clampBand(m: Monster) {
  const pad = 0.35 + 0.45 * m.def.scale
  const r = Math.hypot(m.x - CX, m.z - CZ)
  const lo = m.rmin + pad
  const hi = m.rmax - pad
  const rr = clamp(r, lo, Math.max(lo, hi))
  if (rr !== r && r > 0) {
    m.x = CX + ((m.x - CX) / r) * rr
    m.z = CZ + ((m.z - CZ) / r) * rr
  }
}

function setTele(m: Monster, px: number, pz: number) {
  const t = Transform.getMutable(m.tele)
  const k = m.t / m.windT
  if (m.def.kind === 'charger') {
    const l = 7
    t.position = Vector3.create(m.x + m.dashDx * l * 0.5, 0.06, m.z + m.dashDz * l * 0.5)
    t.rotation = Quaternion.fromEulerDegrees(0, yawTo(m.dashDx, m.dashDz), 0)
    t.scale = Vector3.create(1.2 * m.def.scale, 0.03, l)
  } else if (m.def.kind === 'slammer') {
    const r = 5.2 * (0.5 + 0.5 * k)
    t.position = Vector3.create(m.x, 0.07, m.z)
    t.scale = Vector3.create(r, 0.03, r)
  } else {
    const s = 0.3 + 0.55 * k
    const dx = px - m.x
    const dz = pz - m.z
    const l = Math.hypot(dx, dz) || 1
    t.position = Vector3.create(m.x + (dx / l) * 1.1, 1.3 * m.def.scale, m.z + (dz / l) * 1.1)
    t.scale = Vector3.create(s, s, s)
  }
}

export function updateMonsters(dt: number, time: number) {
  const p = playerPos()
  for (let i = monsters.length - 1; i >= 0; i--) {
    const m = monsters[i]
    const def = m.def
    m.moving = false
    m.t += dt
    if (m.pop > 0) m.pop -= dt
    const dx = p.x - m.x
    const dz = p.z - m.z
    const dist = Math.hypot(dx, dz)

    if (m.state === 'spawn') {
      if (m.t >= 0.9) {
        m.state = 'idle'
        m.t = 0
      }
    } else if (m.state === 'dead') {
      if (m.t >= 0.55) {
        removeMonster(m)
        monsters.splice(i, 1)
        continue
      }
    } else if (m.stun > 0) {
      m.stun -= dt
    } else if (m.state === 'idle') {
      const rg = m.ring
      const hard = S.hard
      const rage = m.enraged
      m.cd -= dt * (rage ? 1.3 : 1) * (hard ? 1 / HARD.cd : 1) / DIFF.cd[rg]
      const spd = def.speed * DIFF.speed[rg] * (hard ? HARD.speed : 1) * (rage ? 1.22 : 1)
      const wm = DIFF.wind[rg]
      if (def.kind === 'dummy') {
        /* stands still and takes it */
      } else if (def.kind === 'charger') {
        if (dist > 2.2) steer(m, p.x, p.z, spd, dt)
        if (m.cd <= 0 && dist < 9 && S.phase !== 'title') beginWind(m, dx, dz, dist, 0.55 * wm)
      } else if (def.kind === 'spitter') {
        if (dist > 10) steer(m, p.x, p.z, spd, dt)
        else if (dist < 5.5) steer(m, p.x, p.z, spd * 0.8, dt, true)
        if (m.cd <= 0 && dist < 18) beginWind(m, dx, dz, dist, 0.65 * wm)
      } else {
        if (dist > 2.4) steer(m, p.x, p.z, spd, dt)
        if (m.cd <= 0 && dist < 4.0) beginWind(m, dx, dz, dist, 0.95 * wm)
      }
    } else if (m.state === 'wind') {
      setTele(m, p.x, p.z)
      if (def.kind !== 'charger') {
        /* keep aiming at the player */
      }
      if (m.t >= m.windT) {
        Transform.getMutable(m.tele).scale = Vector3.Zero()
        if (def.kind === 'charger') {
          m.state = 'dash'
          m.t = 0
          m.dashHit = false
        } else if (def.kind === 'spitter') {
          const rg = m.ring
          const n = DIFF.fan[rg] + (m.enraged ? 2 : 0)
          const base = Math.atan2(dz, dx)
          const sp = 7.5 + rg * 0.55
          for (let k = 0; k < n; k++) {
            const a = base + (k - (n - 1) / 2) * 0.2
            fireProj(m.x + Math.cos(a) * 0.9, 1.15 * def.scale + 0.2, m.z + Math.sin(a) * 0.9, Math.cos(a), Math.sin(a), sp, DIFF.dmg[rg], def.accent, 0.6, 3.6, m.rmin - 0.2, m.rmax + 0.2)
          }
          if (m.enraged && Math.random() < 0.45) {
            for (let k = 0; k < 8; k++) {
              const a = (k / 8) * TAU + Math.random() * 0.4
              fireProj(m.x, 1.1, m.z, Math.cos(a), Math.sin(a), sp * 0.7, 1, [1, 0.3, 0.2], 0.5, 3, m.rmin - 0.2, m.rmax + 0.2)
            }
          }
          sfx('sfx_enemy_shot', 0.5, 0.9 + Math.random() * 0.2)
          m.state = 'idle'
          m.cd = 1.9 + Math.random() * 0.8
        } else {
          const rg = m.ring
          const R = 2.7 + rg * 0.18
          if (dist < R + 0.3) hurtPlayer(rg >= 3 ? 3 : 2)
          burst('slam', m.x, 0.3, m.z, def.accent)
          ringFx(m.x, 0.15, m.z, R * 2.2, 0.4, 500)
          sfx('sfx_slam', 0.7, 0.95 + Math.random() * 0.15)
          if (rg >= 2) {
            // rubble shards fly out after the slam
            const k0 = Math.atan2(dz, dx)
            const nShard = rg >= 4 ? 8 : 5
            for (let k = 0; k < nShard; k++) {
              const a = k0 + (k / nShard) * TAU
              fireProj(m.x, 0.9, m.z, Math.cos(a), Math.sin(a), 8 + rg * 0.4, 1, [1, 0.6, 0.2], 0.5, 2.6, m.rmin - 0.2, m.rmax + 0.2)
            }
          }
          m.state = 'idle'
          m.cd = 2.3 + Math.random() * 0.6
        }
      }
    } else if (m.state === 'dash') {
      const sp = DIFF.dash[m.ring] + (m.enraged ? 2 : 0)
      m.x += m.dashDx * sp * dt
      m.z += m.dashDz * sp * dt
      m.moving = true
      clampBand(m)
      if (!m.dashHit && Math.hypot(p.x - m.x, p.z - m.z) < 0.9 + 0.5 * def.scale) {
        m.dashHit = true
        hurtPlayer(DIFF.dmg[m.ring])
      }
      if (m.t >= 0.5) {
        m.state = 'idle'
        m.cd = 1.5 + Math.random() * 0.9
        if (m.ring >= 2 && Math.random() < 0.4 && dist < 9) m.cd = 0.25 // chained second charge
      }
    }

    // separation
    for (let j = i - 1; j >= 0; j--) {
      const o = monsters[j]
      if (o.state === 'dead') continue
      const ox = m.x - o.x
      const oz = m.z - o.z
      const d = Math.hypot(ox, oz)
      const min = 0.55 * (def.scale + o.def.scale) + 0.5
      if (d > 0.001 && d < min) {
        const push = (min - d) * 0.5
        m.x += (ox / d) * push
        m.z += (oz / d) * push
        o.x -= (ox / d) * push
        o.z -= (oz / d) * push
        clampBand(m)
        clampBand(o)
      }
    }

    render(m, p.x, p.z, dist, time, dt)
  }
}

function beginWind(m: Monster, dx: number, dz: number, dist: number, windT: number) {
  m.state = 'wind'
  m.t = 0
  m.windT = windT
  const l = dist || 1
  m.dashDx = dx / l
  m.dashDz = dz / l
  sfx('sfx_warn', 0.35, 0.8 + Math.random() * 0.4)
}

function render(m: Monster, px: number, pz: number, dist: number, time: number, dt: number) {
  const def = m.def
  const tr = Transform.getMutable(m.root)
  // facing
  let target = yawTo(px - m.x, pz - m.z)
  if (m.state === 'dash' || (m.state === 'wind' && def.kind === 'charger')) target = yawTo(m.dashDx, m.dashDz)
  m.yaw += ((((target - m.yaw) % 360) + 540) % 360 - 180) * Math.min(1, dt * 9)
  let sc = def.scale
  let y = 0.03
  if (m.state === 'spawn') {
    const k = clamp(m.t / 0.9, 0, 1)
    sc *= 0.05 + 0.95 * (1 - Math.pow(1 - k, 3))
    y = -1.2 * (1 - k) + 0.03
  } else if (m.state === 'dead') {
    const k = clamp(m.t / 0.55, 0, 1)
    sc *= 1 - k
    m.yaw += 700 * dt
  } else if (m.state === 'wind') {
    sc *= 1 + 0.07 * Math.sin((m.t / m.windT) * 18)
  }
  if (m.pop > 0) sc *= 1.12
  if (m.stun > 0) y += Math.sin(time * 40) * 0.03
  tr.position = Vector3.create(m.x, y + (def.body === 'serpent' ? 0 : Math.abs(Math.sin(time * 6 + m.ph)) * (m.moving ? 0.1 : 0.02)), m.z)
  tr.rotation = Quaternion.fromEulerDegrees(0, m.yaw, 0)
  tr.scale = Vector3.create(sc, sc, sc)

  // animation
  const sw = m.moving ? 1 : 0.15
  const ph = time * 8 + m.ph
  for (const a of m.anim) {
    const t = Transform.getMutable(a.e)
    if (a.kind === 'leg') t.rotation = Quaternion.fromEulerDegrees(Math.sin(ph + a.i * 1.7) * 35 * sw, 0, 0)
    else if (a.kind === 'arm') t.rotation = Quaternion.fromEulerDegrees(Math.sin(ph + 3) * 30 * sw, 0, 0)
    else if (a.kind === 'armR') {
      const raise = m.state === 'wind' ? -110 * clamp(m.t / m.windT, 0, 1) : m.state === 'dash' ? -80 : Math.sin(ph) * 30 * sw
      t.rotation = Quaternion.fromEulerDegrees(raise, 0, 0)
    } else if (a.kind === 'wing') {
      t.rotation = Quaternion.fromEulerDegrees(0, 0, a.i * Math.sin(time * 10 + m.ph) * 38)
    } else if (a.kind === 'seg') {
      t.position.x = Math.sin(time * 5 - a.i * 0.8 + m.ph) * 0.34 * Math.min(1, a.i / 3)
    } else if (a.kind === 'sway') {
      // serpent upper body: same 5 rad/s weave as the old segment wiggle, leaning in on the wind-up
      const lean = m.state === 'wind' ? -18 * clamp(m.t / m.windT, 0, 1) : m.state === 'dash' ? -12 : 0
      t.rotation = Quaternion.fromEulerDegrees(lean, Math.sin(time * 5 + m.ph - 0.8) * 10, Math.sin(time * 5 + m.ph) * 9)
    }
  }

  // follow bar / sigil
  const barY = m.height * def.scale + 0.45
  const b = Transform.getMutable(m.barRoot)
  b.position = Vector3.create(m.x, barY + (m.state === 'spawn' ? -1 : 0), m.z)
  if (m.sigil) {
    const s = Transform.getMutable(m.sigil)
    s.position = Vector3.create(m.x, barY + 1.15 + Math.sin(time * 2 + m.ph) * 0.12, m.z)
    s.rotation = Quaternion.fromEulerDegrees(0, yawTo(px - m.x, pz - m.z), 0)
    const sc2 = m.state === 'dead' ? 0 : 1
    s.scale = Vector3.create(sc2, sc2, sc2)
  }
  if (m.state === 'dead') {
    b.scale = Vector3.Zero()
  }
}
