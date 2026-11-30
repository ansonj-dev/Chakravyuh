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
  Transform
} from '@dcl/sdk/ecs'
import { Quaternion, Vector3 } from '@dcl/sdk/math'
import { sfx } from './audio'
import { addScore, astraDamage } from './progress'
import { tryAstra } from './combat'
import { weaponFollowUp } from './monsters'
import { BOSS, KAALDOOT } from './config'
import { burst, clearProjectilesNear, fireProj, ringFx } from './fx'
import { CORE_R, CX, CZ } from './generated/layout'
import { hurtPlayer, playerPos } from './player'
import { S } from './state'
import { clamp, label, pivot, prim, RGB, TAU, yawTo } from './util'
import { spawnMonster } from './monsters'

const VIOLET: RGB = [0.12, 0.04, 0.24]
const GOLD: RGB = [1, 0.78, 0.25]

interface Zone { e: Entity; on: boolean; x: number; z: number; t: number; dur: number; r: number }
interface Boss {
  root: Entity
  om: Entity
  hit: Entity
  chakras: Entity[]
  arms: Array<{ e: Entity; i: number }>
  head: Entity
  state: 'rise' | 'fight' | 'dying'
  t: number
  hp: number
  stun: number
  pop: number
  orbit: number
  spiralCd: number
  slamCd: number
  spiral: { on: boolean; t: number; shots: number; angle: number; arms: number; speed: number; next: number }
  warnT: number
  summoned2: boolean
  summoned3: boolean
  boomT: number
  phase: number
  ringEnts: Entity[]
  hurtTick: number
}

let boss: Boss | undefined
const zones: Zone[] = []
let onDefeated: () => void = () => {}
export const bindBossDefeated = (fn: () => void) => (onDefeated = fn)
export const bossAlive = () => !!boss && boss.state !== 'dying'

export function bossPos() {
  return { x: CX, z: CZ }
}

export function spawnBoss() {
  if (boss) return
  const root = engine.addEntity()
  Transform.create(root, { position: Vector3.create(CX, -7, CZ) })

  prim(root, 'cone', [0, 1.7, 0], [3.4, 3.4, 3.4], VIOLET, { rot: [180, 0, 0], em: 0.35, emCol: [0.7, 0.1, 0.9], metal: 0.5 })
  prim(root, 'cone', [0, 1.1, 0], [3.9, 0.5, 3.9], GOLD, { rot: [180, 0, 0], em: 1.0, metal: 0.9 })
  prim(root, 'sphere', [0, 3.9, 0], [2.7, 2.9, 2.3], VIOLET, { em: 0.35, emCol: [0.55, 0.1, 0.8], metal: 0.4 })
  prim(root, 'box', [0, 4.0, 1.12], [2.3, 0.2, 0.2], GOLD, { em: 1.5, rot: [0, 0, 25] })
  prim(root, 'box', [0, 4.0, 1.12], [2.3, 0.2, 0.2], GOLD, { em: 1.5, rot: [0, 0, -25] })
  const head = pivot(root, [0, 5.75, 0])
  prim(head, 'sphere', [0, 0, 0], [1.6, 1.7, 1.5], [0.18, 0.06, 0.3], { metal: 0.3 })
  for (const sx of [-1, 1]) {
    prim(head, 'sphere', [sx * 0.38, 0.12, 0.66], [0.3, 0.14, 0.14], [1, 0.2, 0.1], { em: 6 })
    prim(head, 'cone', [sx * 0.2, -0.55, 0.62], [0.12, 0.34, 0.1], [1, 1, 0.9], { rot: [180, 0, 0] })
  }
  prim(head, 'sphere', [0, 0.45, 0.72], [0.24, 0.24, 0.12], GOLD, { em: 6 })
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * TAU
    prim(head, 'cone', [Math.cos(a) * 0.72, 0.95, Math.sin(a) * 0.72], [0.22, 0.85 + (i % 2) * 0.3, 0.22], GOLD, { em: 1.2, metal: 0.9 })
  }
  // eight arms with weapons
  const arms: Array<{ e: Entity; i: number }> = []
  for (let i = 0; i < 8; i++) {
    const side = i < 4 ? -1 : 1
    const k = i % 4
    const pv = pivot(root, [side * 1.35, 5.0 - k * 0.42, 0.1], [0, 0, side * (35 + k * 18)])
    prim(pv, 'cyl', [0, -0.95, 0], [0.34, 1.9, 0.34], VIOLET, { em: 0.25, emCol: [0.7, 0.1, 0.9] })
    prim(pv, 'sphere', [0, -1.95, 0], [0.42, 0.42, 0.42], GOLD, { em: 1.5 })
    prim(pv, 'cyl', [0, -2.5, 0.15], [0.09, 1.7, 0.09], [0.3, 0.2, 0.15])
    prim(pv, 'cone', [0, -3.5, 0.15], [0.3, 0.9, 0.12], [1, 0.9, 0.8], { rot: [180, 0, 0], em: 1.2, emCol: [1, 0.5, 0.2] })
    arms.push({ e: pv, i })
  }
  // Om emblem on the chest
  const om = engine.addEntity()
  Transform.create(om, { parent: root, position: Vector3.create(0, 3.95, 0), scale: Vector3.create(1.7, 1.7, 1.2) })
  GltfContainer.create(om, { src: 'assets/Models/glyphs/de_Z.glb', visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
  Transform.getMutable(om).position.z = 1.18

  const hit = engine.addEntity()
  Transform.create(hit, { parent: root, position: Vector3.create(0, 3.8, 0), scale: Vector3.create(4.6, 7.6, 4.6) })
  MeshCollider.setBox(hit, ColliderLayer.CL_POINTER)
  pointerEventsSystem.onPointerDown(
    { entity: hit, opts: { button: InputAction.IA_POINTER, maxDistance: 40, hoverText: BOSS.name } },
    () => tryAstra(CX, 3.8, CZ, () => { const d = astraDamage(); damageBoss(d); weaponFollowUp(CX, CZ, d) })
  )
  const nm = label(root, `Z · ${BOSS.name}`, [0, 8.4, 0], 4, [1, 0.85, 0.4])
  Billboard.createOrReplace(nm, { billboardMode: BillboardMode.BM_Y })

  // three orbiting Sudarshan chakras (world space)
  const chakras: Entity[] = []
  for (let i = 0; i < 3; i++) {
    const c = engine.addEntity()
    Transform.create(c, { position: Vector3.create(CX, -9, CZ), scale: Vector3.Zero() })
    GltfContainer.create(c, { src: 'assets/Models/glyphs/chakra.glb', visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
    chakras.push(c)
  }

  boss = {
    root, om, hit, chakras, arms, head, state: 'rise', t: 0, hp: BOSS.hp * (S.hard ? 1.5 : 1), stun: 0, pop: 0, orbit: 0,
    spiralCd: 4, slamCd: 7, spiral: { on: false, t: 0, shots: 0, angle: 0, arms: 2, speed: 5.5, next: 0 },
    warnT: 0, summoned2: false, summoned3: false, boomT: 0, phase: 1, ringEnts: [], hurtTick: 0
  }
  for (let i = 0; i < 6; i++) {
    const e = prim(undefined, 'cyl', [0, -9, 0], [0, 0, 0], [1, 0.1, 0.05], { em: 3, alpha: 0.42 })
    zones.push({ e, on: false, x: 0, z: 0, t: 0, dur: 1.4, r: 2.4 })
  }
  S.bossActive = true
  S.bossHp = BOSS.hp * (S.hard ? 1.5 : 1)
  S.bossMax = S.bossHp
  S.bossName = BOSS.name
  S.bossPhase = 1
  sfx('sfx_roar', 1)
  burst('boom', CX, 0.5, CZ)
}

export function damageBoss(dmg: number) {
  if (!boss || boss.state !== 'fight') return
  boss.hp = Math.max(0, boss.hp - dmg)
  addScore(8)
  boss.pop = 0.1
  S.bossHp = boss.hp
  S.lastHit = { name: BOSS.name, title: BOSS.title, letter: 'Z', hp: boss.hp, max: S.bossMax, t: 3 }
  burst('hit', CX + (Math.random() - 0.5) * 2.5, 3 + Math.random() * 3, CZ + (Math.random() - 0.5) * 2.5)
  sfx('sfx_hit', 0.55, 0.7 + Math.random() * 0.2)
  if (boss.hp <= 0) {
    boss.state = 'dying'
    boss.t = 0
    S.bossActive = false
    pointerEventsSystem.removeOnPointerDown(boss.hit)
    for (const z of zones) endZone(z)
    sfx('sfx_roar', 1, 0.7)
  }
}

export function bossAreaDamage(x: number, z: number, r: number, dmg: number) {
  if (!boss || boss.state !== 'fight') return
  if (Math.hypot(CX - x, CZ - z) < r + BOSS.radius) damageBoss(dmg)
}

export function stunBoss(secs: number) {
  if (boss && boss.state === 'fight') {
    boss.stun = Math.max(boss.stun, secs * 0.7)
    boss.spiral.on = false
  }
}

export function clearBoss() {
  if (!boss) return
  pointerEventsSystem.removeOnPointerDown(boss.hit)
  engine.removeEntityWithChildren(boss.root)
  for (const c of boss.chakras) engine.removeEntity(c)
  for (const e of boss.ringEnts) engine.removeEntity(e)
  for (const z of zones) engine.removeEntity(z.e)
  zones.length = 0
  boss = undefined
  S.bossActive = false
  S.safeRadius = 99
}

// -------------------------------------------------------------------------------------------
function startZone(x: number, z: number, dur: number, r: number) {
  const zn = zones.find((q) => !q.on)
  if (!zn) return
  zn.on = true
  zn.x = x
  zn.z = z
  zn.t = 0
  zn.dur = dur
  zn.r = r
  Transform.getMutable(zn.e).position = Vector3.create(x, 0.08, z)
}

function endZone(z: Zone) {
  z.on = false
  const t = Transform.getMutable(z.e)
  t.scale = Vector3.Zero()
  t.position = Vector3.create(0, -9, 0)
}

function chakraPos(b: Boss, i: number): Vector3 {
  const a = b.orbit + (i * TAU) / 3
  return Vector3.create(CX + Math.cos(a) * 4.6, 4.6 + Math.sin(b.orbit * 2 + i) * 0.6, CZ + Math.sin(a) * 4.6)
}

export function updateBoss(dt: number, time: number) {
  if (!boss) return
  const b = boss
  const p = playerPos()
  b.t += dt
  if (b.pop > 0) b.pop -= dt
  b.orbit += dt * (b.phase === 1 ? 0.9 : b.phase === 2 ? 1.3 : 1.8)

  const rt = Transform.getMutable(b.root)
  const base = b.pop > 0 ? 1.03 : 1
  rt.scale = Vector3.create(base, base, base)
  const faceYaw = yawTo(p.x - CX, p.z - CZ)

  // ---- intro -------------------------------------------------------------------------
  if (b.state === 'rise') {
    const k = clamp(b.t / 3.2, 0, 1)
    rt.position = Vector3.create(CX, -7 * Math.pow(1 - k, 2), CZ)
    if (Math.random() < dt * 14) burst('hit', CX + (Math.random() - 0.5) * 8, 0.3, CZ + (Math.random() - 0.5) * 8)
    if (k >= 1) {
      b.state = 'fight'
      b.t = 0
    }
  } else if (b.state === 'dying') {
    rt.position = Vector3.create(CX + Math.sin(time * 55) * 0.18, Math.max(-3, -b.t * 0.5), CZ + Math.cos(time * 47) * 0.18)
    b.boomT -= dt
    if (b.boomT <= 0) {
      b.boomT = 0.28
      burst('boom', CX + (Math.random() - 0.5) * 5, 1 + Math.random() * 6, CZ + (Math.random() - 0.5) * 5)
      sfx('sfx_death', 0.7, 0.6 + Math.random() * 0.4)
    }
    if (b.t > 3.4) {
      const k = clamp((b.t - 3.4) / 0.6, 0, 1)
      rt.scale = Vector3.create(1 - k, 1 - k, 1 - k)
      if (k >= 1) {
        burst('boom', CX, 3, CZ)
        ringFx(CX, 0.2, CZ, 30, 1.0, 400)
        const done = onDefeated
        clearBoss()
        done()
        return
      }
    }
  }

  // ---- phases ------------------------------------------------------------------------
  if (b.state === 'fight') {
    const ratio = b.hp / S.bossMax
    const ph = ratio > 0.66 ? 1 : ratio > 0.33 ? 2 : 3
    if (ph !== b.phase) {
      b.phase = ph
      S.bossPhase = ph
      sfx('sfx_roar', 1, 0.85 + ph * 0.1)
      burst('boom', CX, 2, CZ)
      ringFx(CX, 0.2, CZ, 24, 0.8, 500)
      clearProjectilesNear(CX, CZ, 99)
    }
    if (ph >= 2 && !b.summoned2) {
      b.summoned2 = true
      summon(2)
    }
    if (ph >= 3 && !b.summoned3) {
      b.summoned3 = true
      summon(3)
    }
    rt.position = Vector3.create(CX, Math.sin(time * 1.6) * 0.25, CZ)

    if (b.stun > 0) {
      b.stun -= dt
      rt.position.x += Math.sin(time * 60) * 0.06
    } else {
      b.spiralCd -= dt
      b.slamCd -= dt
      if (!b.spiral.on && b.warnT <= 0 && b.spiralCd <= 0) {
        b.warnT = 0.7
        sfx('sfx_warn', 0.7, 0.6)
      }
      if (b.warnT > 0) {
        b.warnT -= dt
        if (b.warnT <= 0) {
          b.spiral = {
            on: true,
            t: 0,
            shots: ph === 1 ? 26 : ph === 2 ? 34 : 44,
            angle: Math.random() * TAU,
            arms: ph === 1 ? 2 : ph === 2 ? 3 : 4,
            speed: ph === 1 ? 5.2 : 6.2,
            next: 0
          }
          sfx('sfx_enemy_shot', 0.8, 0.5)
        }
      }
      if (b.spiral.on) {
        const s = b.spiral
        s.t += dt
        while (s.shots > 0 && s.t >= s.next) {
          s.next += ph === 3 ? 0.09 : 0.12
          s.shots--
          s.angle += 0.32
          for (let k = 0; k < s.arms; k++) {
            const a = s.angle + (k * TAU) / s.arms
            const cp = chakraPos(b, k % 3)
            fireProj(cp.x, 1.2, cp.z, Math.cos(a), Math.sin(a), s.speed, 1, [1, 0.45 + 0.4 * (k % 2), 0.1], 0.6, 6, 0, CORE_R + 0.6)
          }
        }
        if (s.shots <= 0) {
          s.on = false
          b.spiralCd = ph === 1 ? 3.4 : ph === 2 ? 2.8 : 2.2
        }
      }
      if (b.slamCd <= 0) {
        const n = ph === 1 ? 1 : ph === 2 ? 3 : 4
        for (let i = 0; i < n; i++) {
          const jx = i === 0 ? 0 : (Math.random() - 0.5) * 9
          const jz = i === 0 ? 0 : (Math.random() - 0.5) * 9
          const x = clamp(p.x + jx, CX - CORE_R + 1, CX + CORE_R - 1)
          const z = clamp(p.z + jz, CZ - CORE_R + 1, CZ + CORE_R - 1)
          startZone(x, z, ph === 3 ? 1.15 : 1.4, 2.4)
        }
        sfx('sfx_warn', 0.7, 1.2)
        b.slamCd = ph === 1 ? 6.5 : ph === 2 ? 4.6 : 3.6
      }
    }

    // closing vyuha in the last phase
    if (ph === 3) {
      const k = clamp((b.t - 0) / 1, 0, 1)
      S.safeRadius = Math.max(5.6, (S.safeRadius > CORE_R ? CORE_R : S.safeRadius) - dt * 0.16)
      if (b.ringEnts.length === 0) {
        for (let i = 0; i < 28; i++) b.ringEnts.push(prim(undefined, 'cyl', [CX, 1.5, CZ], [0.35, 3, 0.35], [1, 0.1, 0.05], { em: 4, alpha: 0.6 }))
      }
      for (let i = 0; i < b.ringEnts.length; i++) {
        const a = (i / b.ringEnts.length) * TAU + time * 0.2
        const t = Transform.getMutable(b.ringEnts[i])
        t.position = Vector3.create(CX + Math.cos(a) * S.safeRadius, 1.5 + Math.sin(time * 4 + i) * 0.2, CZ + Math.sin(a) * S.safeRadius)
      }
      void k
      const pr = Math.hypot(p.x - CX, p.z - CZ)
      b.hurtTick -= dt
      if (pr > S.safeRadius + 0.2 && b.hurtTick <= 0) {
        b.hurtTick = 1.0
        hurtPlayer(1)
      }
    } else {
      S.safeRadius = 99
    }
  }

  // ---- zones --------------------------------------------------------------------------
  for (const z of zones) {
    if (!z.on) continue
    z.t += dt
    const k = clamp(z.t / z.dur, 0, 1)
    const t = Transform.getMutable(z.e)
    const d = z.r * 2 * (0.35 + 0.65 * k)
    t.scale = Vector3.create(d, 0.04, d)
    if (z.t >= z.dur) {
      if (Math.hypot(p.x - z.x, p.z - z.z) < z.r) hurtPlayer(2)
      burst('slam', z.x, 0.3, z.z)
      ringFx(z.x, 0.15, z.z, z.r * 2.4, 0.35, 600)
      sfx('sfx_slam', 0.6, 1.1)
      endZone(z)
    }
  }

  // ---- visuals ------------------------------------------------------------------------
  const rise = b.state === 'rise' ? clamp((b.t - 2.2) / 1.0, 0, 1) : b.state === 'dying' ? clamp(1 - Math.max(0, b.t - 3.2) / 0.8, 0, 1) : 1
  for (let i = 0; i < b.chakras.length; i++) {
    const c = Transform.getMutable(b.chakras[i])
    const pos = chakraPos(b, i)
    const warn = b.warnT > 0 ? 1.25 + Math.sin(time * 40) * 0.1 : 1
    c.position = pos
    const s = 2.3 * rise * warn
    c.scale = Vector3.create(s, s, s * 0.6)
    const a = b.orbit + (i * TAU) / 3
    c.rotation = Quaternion.fromEulerDegrees(0, 90 - (a * 180) / Math.PI + 90, time * 420 * (i % 2 === 0 ? 1 : -1))
  }
  for (const a of b.arms) {
    const t = Transform.getMutable(a.e)
    const side = a.i < 4 ? -1 : 1
    const k = a.i % 4
    const lift = b.warnT > 0 ? 25 : 0
    t.rotation = Quaternion.fromEulerDegrees(Math.sin(time * 2 + a.i) * 14, 0, side * (35 + k * 18 + lift + Math.sin(time * 1.5 + a.i * 0.8) * 8))
  }
  Transform.getMutable(b.head).rotation = Quaternion.fromEulerDegrees(0, 0, 0)
  const rtm = Transform.getMutable(b.root)
  rtm.rotation = Quaternion.fromEulerDegrees(0, b.state === 'dying' ? 0 : faceYaw, 0)
}

function summon(wave: number) {
  const n = wave === 2 ? 2 : 3
  for (let i = 0; i < n; i++) {
    const a = Math.random() * TAU
    const r = 6.5 + Math.random() * 1.5
    spawnMonster(KAALDOOT, CX + Math.cos(a) * r, CZ + Math.sin(a) * r, 6)
    S.groupAlive++
  }
  sfx('sfx_spawn', 0.8)
}
