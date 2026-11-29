import { engine, InputAction, inputSystem, PointerEventType, Transform, Entity } from '@dcl/sdk/ecs'
import { Quaternion, Vector3 } from '@dcl/sdk/math'
import { playMusic, sfx, stopMusic } from './audio'
import { bindBossDefeated, bossAreaDamage, clearBoss, spawnBoss, stunBoss, updateBoss } from './boss'
import { MON_BY_LETTER, PLAYER, RING_NAMES, RING_TITLES } from './config'
import { burst, clearProjectiles, clearProjectilesNear, ringFx } from './fx'
import { CORE_R, CX, CZ, GATES, GROUPS, GROUP_BOUNDS, WALL_R } from './generated/layout'
import { areaDamage, clearMonsters, spawnMonster, stunAll, updateMonsters } from './monsters'
import { playerPos, teleportTo } from './player'
import { S, toast } from './state'
import { clamp, TAU } from './util'

interface Seal { e?: Entity; baseY: number; open: number; target: number }
const seals: Seal[] = []
for (let i = 0; i < 6; i++) seals.push({ baseY: 0, open: 0, target: 0 })
const cleared: boolean[] = [false, false, false, false, false, false]
const spawned: boolean[] = [false, false, false, false, false, false]
let clock = 0
let introDone = false

interface Spin { name: string; e?: Entity; base?: Quaternion; baseScale?: Vector3; speed: number; kind: 'spin' | 'flame' }
const ambient: Spin[] = [
  { name: 'GiantChakra', speed: 12, kind: 'spin' },
  { name: 'ChakraSatellite_1', speed: -30, kind: 'spin' },
  { name: 'ChakraSatellite_2', speed: 30, kind: 'spin' }
]
for (let i = 0; i < 24; i++) ambient.push({ name: 'Flame_' + i, speed: i, kind: 'flame' })

function findSeal(i: number) {
  const s = seals[i]
  if (!s.e) {
    const e = engine.getEntityOrNullByName('GateSeal_' + i)
    if (e) {
      s.e = e
      s.baseY = Transform.get(e).position.y
    }
  }
  return s
}

function setSeal(i: number, open: boolean) {
  seals[i].target = open ? 1 : 0
}

function respawnFor(g: number) {
  if (g <= 0) {
    S.respawn = { x: 40, z: 4, tx: 40, tz: 20 }
    return
  }
  const gt = GATES[Math.min(g - 1, 5)]
  const dx = CX - gt.x
  const dz = CZ - gt.z
  const d = Math.hypot(dx, dz) || 1
  const k = g >= 6 ? 3.5 : 2.2
  S.respawn = { x: gt.x + (dx / d) * k, z: gt.z + (dz / d) * k, tx: CX, tz: CZ }
}

function spawnGroup(g: number) {
  spawned[g] = true
  S.group = g
  const letters = GROUPS[g]
  const [rmin, rmax] = GROUP_BOUNDS[g]
  const p = playerPos()
  const off = Math.random() * TAU
  S.groupAlive = letters.length
  S.groupTotal = letters.length
  letters.forEach((L, i) => {
    let a = off + (i / letters.length) * TAU
    let r = (rmin + rmax) / 2 + (Math.random() - 0.5) * (rmax - rmin) * 0.5
    let x = CX + Math.cos(a) * r
    let z = CZ + Math.sin(a) * r
    if (Math.hypot(x - p.x, z - p.z) < 7) {
      a += 0.6
      x = CX + Math.cos(a) * r
      z = CZ + Math.sin(a) * r
    }
    spawnMonster(MON_BY_LETTER[L], x, z, g)
  })
  sfx('sfx_spawn', 0.8)
  sfx('sfx_conch', 0.5)
  toast(`RING ${RING_NAMES[g]} — ${RING_TITLES[g]}`, `Defeat ${letters.length} guardians to break the seal`, 3.2)
}

export function resetGame() {
  clearMonsters()
  clearBoss()
  clearProjectiles()
  for (let i = 0; i < 6; i++) {
    cleared[i] = false
    spawned[i] = false
    seals[i].target = 0
  }
  S.phase = 'title'
  S.introT = 0
  S.group = -1
  S.hp = S.maxHp
  S.invuln = 0
  S.killed = {}
  S.killedCount = 0
  S.groupAlive = 0
  S.groupTotal = 0
  S.timerOn = false
  S.time = 0
  S.finalTime = 0
  S.deaths = 0
  S.bossActive = false
  S.safeRadius = 99
  S.gameOver = false
  S.astraCd = S.burstCd = S.conchCd = 0
  respawnFor(0)
  introDone = false
  playMusic('music_main', 0.4)
  teleportTo(40, 4, 40, 20)
}

function startFight() {
  introDone = true
  S.phase = 'fight'
  S.timerOn = true
  S.helpT = 12
  spawnGroup(0)
}

function enterBoss() {
  S.phase = 'boss'
  S.group = 6
  setSeal(5, false)
  respawnFor(6)
  clearProjectiles()
  playMusic('music_boss', 0.45)
  sfx('sfx_roar', 0.8, 0.8)
  toast('THE FINAL SEAL — Z · ॐ', 'The gates close behind you. Kaalchakra awakens!', 3.5)
  spawnBoss()
}

bindBossDefeated(() => {
  S.phase = 'victory'
  S.timerOn = false
  S.finalTime = S.time
  S.killed['Z'] = true
  S.killedCount++
  clearMonsters()
  clearProjectiles()
  stopMusic()
  sfx('sfx_victory', 0.9)
  for (let i = 0; i < 6; i++) setSeal(i, true)
  toast('CHAKRAVYUH CONQUERED', 'Time itself bows to you.', 6)
})

function useAbilities() {
  if (S.phase !== 'fight' && S.phase !== 'boss') return
  const p = playerPos()
  if (inputSystem.isTriggered(InputAction.IA_PRIMARY, PointerEventType.PET_DOWN) && S.burstCd <= 0) {
    S.burstCd = PLAYER.burstCd
    areaDamage(p.x, p.z, PLAYER.burstRadius, PLAYER.burstDmg)
    bossAreaDamage(p.x, p.z, PLAYER.burstRadius, PLAYER.burstDmg)
    clearProjectilesNear(p.x, p.z, PLAYER.burstRadius)
    burst('burst', p.x, 1, p.z)
    ringFx(p.x, 0.2, p.z, PLAYER.burstRadius * 2.2, 0.5, 900)
    sfx('sfx_burst', 0.9)
  }
  if (inputSystem.isTriggered(InputAction.IA_SECONDARY, PointerEventType.PET_DOWN) && S.conchCd <= 0) {
    S.conchCd = PLAYER.conchCd
    stunAll(p.x, p.z, PLAYER.conchRadius, PLAYER.conchStun)
    if (Math.hypot(CX - p.x, CZ - p.z) < PLAYER.conchRadius + 3) stunBoss(PLAYER.conchStun)
    clearProjectilesNear(p.x, p.z, PLAYER.conchRadius)
    ringFx(p.x, 0.2, p.z, PLAYER.conchRadius * 2.2, 0.8, 200)
    sfx('sfx_conch', 1)
  }
}

function ambientAnim(time: number) {
  for (const a of ambient) {
    if (!a.e) {
      const e = engine.getEntityOrNullByName(a.name)
      if (!e) continue
      a.e = e
      const t = Transform.get(e)
      a.base = Quaternion.create(t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w)
      a.baseScale = Vector3.create(t.scale.x, t.scale.y, t.scale.z)
    }
    const t = Transform.getMutableOrNull(a.e)
    if (!t || !a.base || !a.baseScale) continue
    if (a.kind === 'spin') {
      t.rotation = Quaternion.multiply(a.base, Quaternion.fromEulerDegrees(0, 0, time * a.speed))
    } else {
      const k = 1 + Math.sin(time * 7 + a.speed * 1.7) * 0.08 + Math.sin(time * 13 + a.speed) * 0.05
      t.scale = Vector3.create(a.baseScale.x * k, a.baseScale.y * (0.94 + (k - 1) * 2.2), a.baseScale.z * k)
    }
  }
}

export function gameSystem(dt: number) {
  dt = Math.min(dt, 0.1)
  clock += dt
  const p = playerPos()
  const pr = Math.hypot(p.x - CX, p.z - CZ)

  // timers
  if (S.astraCd > 0) S.astraCd -= dt
  if (S.burstCd > 0) S.burstCd -= dt
  if (S.conchCd > 0) S.conchCd -= dt
  if (S.invuln > 0) S.invuln -= dt
  if (S.hurtFlash > 0) S.hurtFlash -= dt
  if (S.toastT > 0) S.toastT -= dt
  if (S.lastHit.t > 0) S.lastHit.t -= dt
  if (S.helpT > 0) S.helpT -= dt
  if (S.timerOn) S.time += dt

  // title -> fight
  if (S.phase === 'title') {
    S.introT += dt
    if (!introDone && S.introT > 5) startFight()
  }

  if (S.phase === 'fight') {
    // spawn next ring when the player steps into its band
    for (let g = 1; g < 6; g++) {
      if (!spawned[g] && cleared[g - 1] && pr < GROUP_BOUNDS[g][1] + 0.3) spawnGroup(g)
    }
    if (S.group >= 0 && S.group < 6 && spawned[S.group] && !cleared[S.group] && S.groupAlive <= 0) {
      const g = S.group
      cleared[g] = true
      setSeal(g, true)
      burst('gate', GATES[g].x, 1.8, GATES[g].z)
      ringFx(GATES[g].x, 0.2, GATES[g].z, 10, 0.8, 300)
      sfx('sfx_gate', 1)
      toast(g === 5 ? 'THE LAST SEAL BREAKS' : `SEAL ${g + 1} BREAKS`, g === 5 ? 'Enter the core... if you dare.' : 'The way inward is open.', 3)
      respawnFor(g + 1)
      if (g === 5) respawnFor(6)
    }
    if (cleared[5] && pr < CORE_R - 1.0) enterBoss()
    // keep respawn fresh as player advances into a spawned ring
    if (S.group > 0 && S.group < 6 && !cleared[S.group] && pr < GROUP_BOUNDS[S.group][1] - 0.5) respawnFor(S.group)
  }

  useAbilities()
  updateMonsters(dt, clock)
  updateBoss(dt, clock)

  // seal animation
  for (let i = 0; i < 6; i++) {
    const s = findSeal(i)
    if (!s.e) continue
    const d = s.target - s.open
    if (Math.abs(d) > 0.0001) {
      s.open = clamp(s.open + Math.sign(d) * dt * 0.7, 0, 1)
      Transform.getMutable(s.e).position.y = s.baseY - 4.6 * (s.open * s.open * (3 - 2 * s.open))
    }
  }
  ambientAnim(clock)
  void WALL_R
}

export function initGame() {
  respawnFor(0)
  playMusic('music_main', 0.4)
  engine.addSystem(gameSystem, 10, 'game')
}
