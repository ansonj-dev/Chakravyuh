import { engine, Entity, GltfContainer, InputAction, inputSystem, PointerEventType, Transform } from '@dcl/sdk/ecs'
import { Quaternion, Vector3 } from '@dcl/sdk/math'
import { SEAL_DROP, sealRoots } from './arena'
import { showArmoury, tryTakeNearby } from './armoury'
import { animateLetters, clearMantra, clearOmKaal, letterKilled, playOmKaal, startMantra } from './letters'
import { playMusic, playMusicLayer, sfx, stopMusic, stopMusicLayer } from './audio'
import { bindBossDefeated, bossAreaDamage, clearBoss, spawnBoss, stunBoss, updateBoss } from './boss'
import { DUMMY, MON_BY_LETTER, PRETA, RING_NAMES, RING_TITLES } from './config'
import { burst, clearProjectiles, clearProjectilesNear, ringFx } from './fx'
import { CORE_R, CX, CZ, GATES, GROUPS, GROUP_BOUNDS, SEAL_WORD } from './generated/layout'
import { initLeaderboard, submitScore } from './leaderboard'
import { areaDamage, clearMonsters, livingMonsters, spawnMonster, stunAll, updateMonsters } from './monsters'
import { playerPos, teleportTo } from './player'
import { addScore, finishRun, floater, pickBoon, resetStats, rollBoons, STAT, tickProgress } from './progress'
import { S, toast } from './state'
import { clamp, TAU } from './util'

/** player start in the south yard, facing the first gate; the training dummy stands to the east */
export const SPAWN = { x: 40, z: 2.6 }
const DUMMY_POS = { x: 55.8, z: 6.1 }

interface Seal { e?: Entity; baseY: number; open: number; target: number }
const seals: Seal[] = []
for (let i = 0; i < 6; i++) seals.push({ baseY: 0, open: 0, target: 0 })
const cleared: boolean[] = [false, false, false, false, false, false]
const spawned: boolean[] = [false, false, false, false, false, false]
let clock = 0
let dummyT = 0
let fireworkT = 0
let trophy: Entity | undefined
let trophyOm: Entity | undefined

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
    const e = sealRoots[i]
    if (e) {
      s.e = e
      s.baseY = Transform.get(e).position.y
    }
  }
  return s
}
const setSeal = (i: number, open: boolean) => (seals[i].target = open ? 1 : 0)
/** "OM KAAL" with the not-yet-freed letters as dots, e.g. "OM K···" */
export const sealWordText = (freed: number) =>
  SEAL_WORD.map((c, i) => (i <= freed ? c : '·')).join('').replace(/^(..)/, '$1 ')

function respawnFor(g: number) {
  if (g <= 0) {
    S.respawn = { x: SPAWN.x, z: SPAWN.z, tx: 40, tz: 20 }
    return
  }
  const gt = GATES[Math.min(g - 1, 5)]
  const dx = CX - gt.x
  const dz = CZ - gt.z
  const d = Math.hypot(dx, dz) || 1
  const k = g >= 6 ? 3.5 : 2.2
  S.respawn = { x: gt.x + (dx / d) * k, z: gt.z + (dz / d) * k, tx: CX, tz: CZ }
}

// -----------------------------------------------------------------------------------------
// Menus / flow  (all exported functions are also wired to UI buttons)
// -----------------------------------------------------------------------------------------
export function resetGame(keepBuild = false, hard = false) {
  clearMonsters()
  clearBoss()
  clearProjectiles()
  for (let i = 0; i < 6; i++) {
    cleared[i] = false
    spawned[i] = false
    seals[i].target = 0
  }
  if (trophy) { engine.removeEntity(trophy); trophy = undefined }
  if (trophyOm) { engine.removeEntity(trophyOm); trophyOm = undefined }
  S.hard = hard
  S.phase = 'title'
  S.introT = 0
  S.group = -1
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
  S.boardOpen = false
  S.tutPage = 0
  resetStats(keepBuild)
  clearMantra()
  clearOmKaal()
  animateLetters()
  showArmoury(true)
  respawnFor(0)
  playMusic('music_main', 0.35)
  playMusicLayer('music_mantra', 0.3)
  sfx('sfx_mantra_open', 0.85)
  teleportTo(SPAWN.x, SPAWN.z, 40, 20)
}

export const TUT_PAGES = 7

export function openTutorial() {
  if (S.phase !== 'title') return
  S.phase = 'tutorial'
  S.tutPage = 0
  S.boardOpen = false
  dummyT = 0.2
  sfx('sfx_ui', 0.7)
}

export function tutNext() {
  if (S.phase !== 'tutorial') return
  sfx('sfx_ui', 0.7)
  if (S.tutPage >= TUT_PAGES - 1) startBattle()
  else S.tutPage++
}

export function tutBack() {
  if (S.phase !== 'tutorial') return
  sfx('sfx_ui', 0.7)
  if (S.tutPage <= 0) {
    clearMonsters()
    S.phase = 'title'
  } else S.tutPage--
}

export function toggleBoard() {
  S.boardOpen = !S.boardOpen
  sfx('sfx_ui', 0.7)
}

export function startBattle() {
  if (S.phase !== 'title' && S.phase !== 'tutorial') return
  if (!S.weapon) {
    sfx('sfx_ui', 0.7, 0.6)
    toast('PICK A WEAPON FIRST', 'Walk to a glowing pedestal in the Armoury and press E (or click it)', 3)
    return
  }
  showArmoury(false)
  clearMonsters()
  clearProjectiles()
  S.boardOpen = false
  S.phase = 'fight'
  S.timerOn = true
  S.helpT = 12
  S.time = 0
  S.hp = S.maxHp
  teleportTo(SPAWN.x, SPAWN.z, 40, 20)
  sfx('sfx_roar', 0.5, 1.2)
  spawnGroup(0)
}

export const playAgain = () => resetGame(false, false)
export const kaalMode = () => resetGame(true, true)
export const chooseBoon = (i: number) => pickBoon(i)

/** pick a background track per ring so the music evolves as you go deeper */
const RING_MUSIC = ['music_main', 'music_dark', 'music_dark', 'music_epic', 'music_epic', 'music_main']

function spawnGroup(g: number) {
  spawned[g] = true
  S.group = g
  // switch background music per ring (mantra layer keeps playing)
  playMusic(RING_MUSIC[Math.min(g, 5)], 0.35)
  S.reinforced = false
  S.ringHit = false
  const letters = GROUPS[g]
  const [rmin, rmax] = GROUP_BOUNDS[g]
  const p = playerPos()
  const off = Math.random() * TAU
  S.groupAlive = letters.length
  S.groupTotal = letters.length
  letters.forEach((L, i) => {
    let a = off + (i / letters.length) * TAU
    const r = (rmin + rmax) / 2 + (Math.random() - 0.5) * (rmax - rmin) * 0.5
    let x = CX + Math.cos(a) * r
    let z = CZ + Math.sin(a) * r
    if (Math.hypot(x - p.x, z - p.z) < 7) {
      a += 0.6
      x = CX + Math.cos(a) * r
      z = CZ + Math.sin(a) * r
    }
    spawnMonster(MON_BY_LETTER[L], x, z, g)
  })
  startMantra(g)
  sfx('sfx_spawn', 0.8)
  sfx('sfx_conch', 0.5)
  toast(`RING ${RING_NAMES[g]} — ${RING_TITLES[g]}`, `Defeat ${letters.length} guardians to break the seal`, 3.2)
}

function reinforce(g: number) {
  S.reinforced = true
  const [rmin, rmax] = GROUP_BOUNDS[g]
  const p = playerPos()
  const n = g >= 3 ? 3 : 2
  const base = Math.atan2(p.z - CZ, p.x - CX) + Math.PI
  for (let i = 0; i < n; i++) {
    const a = base + (i - (n - 1) / 2) * 0.35
    const r = (rmin + rmax) / 2
    spawnMonster(PRETA, CX + Math.cos(a) * r, CZ + Math.sin(a) * r, g)
    S.groupAlive++
  }
  sfx('sfx_roar', 0.5, 1.5)
  toast('REINFORCEMENTS!', 'Hungry ghosts pour through the walls', 2.4)
}

function enterBoss() {
  clearMantra()
  S.phase = 'boss'
  S.group = 6
  S.ringHit = false
  setSeal(5, false)
  respawnFor(6)
  clearProjectiles()
  stopMusicLayer()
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
  letterKilled('Z')
  addScore(5000)
  clearMonsters()
  clearProjectiles()
  stopMusic()
  sfx('sfx_victory', 0.9)
  for (let i = 0; i < 6; i++) setSeal(i, true)
  finishRun()
  submitScore()
  // the reward: a golden Sudarshan Chakra + Om that hover over the core
  trophy = engine.addEntity()
  Transform.create(trophy, { position: Vector3.create(CX, 3.6, CZ), scale: Vector3.create(3.2, 3.2, 3.2) })
  GltfContainer.create(trophy, { src: 'assets/Models/glyphs/chakra.glb', visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
  trophyOm = engine.addEntity()
  Transform.create(trophyOm, { position: Vector3.create(CX, 3.6, CZ), scale: Vector3.create(1.5, 1.5, 1.5) })
  GltfContainer.create(trophyOm, { src: 'assets/Models/glyphs/de_Z.glb', visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
  fireworkT = 12
  toast('CHAKRAVYUH CONQUERED', 'Time itself bows to you.', 6)
})

// -----------------------------------------------------------------------------------------
function useAbilities() {
  // E next to an Armoury pedestal takes its weapon (before the battle) instead of a Chakra Burst
  if ((S.phase === 'title' || S.phase === 'tutorial') && inputSystem.isTriggered(InputAction.IA_PRIMARY, PointerEventType.PET_DOWN) && tryTakeNearby()) return
  if (S.phase !== 'fight' && S.phase !== 'boss' && S.phase !== 'tutorial') return
  const p = playerPos()
  if (inputSystem.isTriggered(InputAction.IA_PRIMARY, PointerEventType.PET_DOWN) && S.burstCd <= 0) {
    S.burstCd = 5 * STAT.burstCdMul
    areaDamage(p.x, p.z, STAT.burstRadius, STAT.burstDmg)
    bossAreaDamage(p.x, p.z, STAT.burstRadius, STAT.burstDmg)
    clearProjectilesNear(p.x, p.z, STAT.burstRadius)
    burst('burst', p.x, 1, p.z)
    ringFx(p.x, 0.2, p.z, STAT.burstRadius * 2.2, 0.5, 900)
    sfx('sfx_burst', 0.9)
  }
  if (inputSystem.isTriggered(InputAction.IA_SECONDARY, PointerEventType.PET_DOWN) && S.conchCd <= 0) {
    S.conchCd = 14 * STAT.conchCdMul
    const R = 11
    stunAll(p.x, p.z, R, STAT.conchStun)
    if (Math.hypot(CX - p.x, CZ - p.z) < R + 3) stunBoss(STAT.conchStun)
    clearProjectilesNear(p.x, p.z, R)
    ringFx(p.x, 0.2, p.z, R * 2.2, 0.8, 200)
    sfx('sfx_conch', 1)
  }
}

function useKeys() {
  const k1 = inputSystem.isTriggered(InputAction.IA_ACTION_3, PointerEventType.PET_DOWN)
  const k2 = inputSystem.isTriggered(InputAction.IA_ACTION_4, PointerEventType.PET_DOWN)
  const k3 = inputSystem.isTriggered(InputAction.IA_ACTION_5, PointerEventType.PET_DOWN)
  if (!k1 && !k2 && !k3) return
  if (S.boonOpen && (S.phase === 'fight' || S.phase === 'boss')) return chooseBoon(k1 ? 0 : k2 ? 1 : 2)
  if (S.phase === 'title') {
    if (S.boardOpen) return k3 || k1 || k2 ? toggleBoard() : undefined
    if (k1) startBattle()
    else if (k2) openTutorial()
    else if (k3) toggleBoard()
  } else if (S.phase === 'tutorial') {
    if (k1) tutNext()
    else if (k2) tutBack()
  } else if (S.phase === 'victory') {
    if (S.boardOpen) return toggleBoard()
    if (k1) playAgain()
    else if (k2) kaalMode()
    else if (k3) toggleBoard()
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

  if (S.astraCd > 0) S.astraCd -= dt
  if (S.burstCd > 0) S.burstCd -= dt
  if (S.conchCd > 0) S.conchCd -= dt
  if (S.invuln > 0) S.invuln -= dt
  if (S.hurtFlash > 0) S.hurtFlash -= dt
  if (S.toastT > 0) S.toastT -= dt
  if (S.lastHit.t > 0) S.lastHit.t -= dt
  if (S.helpT > 0) S.helpT -= dt
  if (S.timerOn) S.time += dt
  if (S.phase === 'fight' || S.phase === 'boss') tickProgress(dt)

  useKeys()

  // tutorial sparring partner
  if (S.phase === 'tutorial') {
    if (!livingMonsters().some((m) => m.def.dummy)) {
      dummyT -= dt
      if (dummyT <= 0) {
        spawnMonster(DUMMY, DUMMY_POS.x, DUMMY_POS.z, 0)
        dummyT = 1.4
      }
    }
  }

  if (S.phase === 'fight') {
    for (let g = 1; g < 6; g++) {
      if (!spawned[g] && cleared[g - 1] && pr < GROUP_BOUNDS[g][1] + 0.3) spawnGroup(g)
    }
    const g = S.group
    if (g >= 1 && g < 6 && spawned[g] && !cleared[g] && !S.reinforced && S.groupAlive > 0 && S.groupAlive * 2 <= S.groupTotal) reinforce(g)
    if (g >= 0 && g < 6 && spawned[g] && !cleared[g] && S.groupAlive <= 0) {
      cleared[g] = true
      clearMantra()
      S.sealWord = g + 1
      floater(`SEAL LETTER  ${SEAL_WORD[g]}  FREED  ·  ${sealWordText(g)}`, 3)
      // the sixth seal (boss gate) opens after the OM KAAL letters assemble over the core
      if (g === 5) playOmKaal(() => setSeal(5, true))
      else setSeal(g, true)
      burst('gate', GATES[g].x, 1.8, GATES[g].z)
      ringFx(GATES[g].x, 0.2, GATES[g].z, 10, 0.8, 300)
      sfx('sfx_gate', 1)
      if (!S.ringHit) {
        S.perfectRings++
        addScore(400)
        floater('PERFECT RING  +400', 3)
      }
      toast(g === 5 ? 'THE LAST SEAL BREAKS' : `SEAL ${g + 1} BREAKS`, g === 5 ? 'Enter the core... if you dare.' : 'Claim a boon, then step through the gate.', 3)
      rollBoons()
      respawnFor(g + 1)
      if (g === 5) respawnFor(6)
    }
    if (cleared[5] && pr < CORE_R - 1.0) enterBoss()
    if (S.group > 0 && S.group < 6 && !cleared[S.group] && pr < GROUP_BOUNDS[S.group][1] - 0.5) respawnFor(S.group)
  }

  useAbilities()
  updateMonsters(dt, clock)
  updateBoss(dt, clock)

  // victory celebration
  if (S.phase === 'victory') {
    if (trophy) {
      const t = Transform.getMutable(trophy)
      t.rotation = Quaternion.fromEulerDegrees(0, 0, clock * 90)
      t.position.y = 3.6 + Math.sin(clock * 2) * 0.3
    }
    if (trophyOm) {
      const t = Transform.getMutable(trophyOm)
      t.position.y = 3.6 + Math.sin(clock * 2) * 0.3
      t.rotation = Quaternion.fromEulerDegrees(0, clock * 40, 0)
    }
    if (fireworkT > 0) {
      fireworkT -= dt
      if (Math.random() < dt * 3) {
        const a = Math.random() * TAU
        const r = Math.random() * 12
        burst(Math.random() < 0.5 ? 'boom' : 'gate', CX + Math.cos(a) * r, 4 + Math.random() * 6, CZ + Math.sin(a) * r, [Math.random(), Math.random(), Math.random()].map((v) => 0.4 + v * 0.6) as [number, number, number])
      }
    }
  }

  for (let i = 0; i < 6; i++) {
    const s = findSeal(i)
    if (!s.e) continue
    const d = s.target - s.open
    if (Math.abs(d) > 0.0001) {
      s.open = clamp(s.open + Math.sign(d) * dt * 0.7, 0, 1)
      Transform.getMutable(s.e).position.y = s.baseY - SEAL_DROP * (s.open * s.open * (3 - 2 * s.open))
    }
  }
  ambientAnim(clock)
}

export function initGame() {
  respawnFor(0)
  initLeaderboard()
  playMusic('music_main', 0.35)
  playMusicLayer('music_mantra', 0.3)
  engine.addSystem(gameSystem, 10, 'game')
}
