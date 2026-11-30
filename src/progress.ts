import { sfx } from './audio'
import { PLAYER } from './config'
import { S, toast } from './state'
import { weaponById } from './weapons'

/** Live player stats (base values in config.PLAYER, modified by level-ups and boons). */
export const STAT = {
  maxHp: PLAYER.maxHp,
  astraDmg: PLAYER.astraDmg,
  cdMul: 1,
  burstDmg: PLAYER.burstDmg,
  burstRadius: PLAYER.burstRadius,
  burstCdMul: 1,
  conchCdMul: 1,
  conchStun: PLAYER.conchStun,
  invuln: PLAYER.invuln,
  dropBonus: 0,
  vamp: 0, // HP healed per 6 kills
  chain: 0 // fraction of damage that arcs to a second target
}
const BASE = { ...STAT }

export function resetStats(keepBuild: boolean) {
  if (!keepBuild) {
    Object.assign(STAT, BASE)
    S.weapon = ''
    S.boons = []
    S.level = 1
    S.xp = 0
    S.xpNeed = xpFor(1)
  }
  S.maxHp = STAT.maxHp
  S.hp = S.maxHp
  S.score = 0
  S.combo = 0
  S.comboT = 0
  S.bestCombo = 0
  S.kills = 0
  S.perfectRings = 0
  S.ringHit = false
  S.vajra = S.kavacha = S.surya = S.mantra = 0
  S.mantraHits = 0
  S.sealWord = 0
  S.reinforced = false
  S.boonOpen = false
  S.boonChoices = []
  S.floaters = []
}

const xpFor = (lvl: number) => Math.round(110 + lvl * lvl * 22)

// ---------------------------------------------------------------------------------------
export interface Boon { id: string; name: string; desc: string; icon: string; max: number; apply: () => void }
export const BOONS: Boon[] = [
  { id: 'agni', name: 'Agni Astra', desc: '+30% Astra damage', icon: 'b_agni', max: 4, apply: () => (STAT.astraDmg *= 1.3) },
  { id: 'vayu', name: 'Vayu Speed', desc: 'Astra & Burst recharge 15% faster', icon: 'b_vayu', max: 3, apply: () => { STAT.cdMul *= 0.85; STAT.burstCdMul *= 0.85 } },
  { id: 'prana', name: 'Prana Boon', desc: '+3 max Prana and heal 4', icon: 'b_prana', max: 4, apply: () => { STAT.maxHp += 3; S.maxHp = STAT.maxHp; S.hp = Math.min(S.maxHp, S.hp + 4) } },
  { id: 'naga', name: 'Naga Pasha', desc: 'Chakra Burst +40% radius, +2 damage', icon: 'b_naga', max: 3, apply: () => { STAT.burstRadius *= 1.4; STAT.burstDmg += 2 } },
  { id: 'shankh', name: 'Shankh Mastery', desc: 'Conch recharges 30% faster, stuns +1s', icon: 'b_shankh', max: 2, apply: () => { STAT.conchCdMul *= 0.7; STAT.conchStun += 1 } },
  { id: 'kavach', name: 'Kavach Blessing', desc: '+0.6s safety after being hit', icon: 'b_kavach', max: 2, apply: () => (STAT.invuln += 0.6) },
  { id: 'lakshmi', name: 'Lakshmi Grace', desc: 'Pickups drop far more often', icon: 'b_lakshmi', max: 2, apply: () => (STAT.dropBonus += 0.18) },
  { id: 'rakta', name: 'Rakta Pipasa', desc: 'Heal 1 Prana every 6 kills', icon: 'b_rakta', max: 1, apply: () => (STAT.vamp = 1) },
  { id: 'bana', name: 'Bana Chain', desc: 'Astra arcs 60% damage to a second foe', icon: 'b_bana', max: 1, apply: () => (STAT.chain = 0.6) }
]
export const boonById = (id: string) => BOONS.find((b) => b.id === id)!

const owned = (id: string) => S.boons.filter((b) => b === id).length

export function rollBoons() {
  const pool = BOONS.filter((b) => owned(b.id) < b.max).map((b) => b.id)
  const out: string[] = []
  while (out.length < 3 && pool.length) out.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0])
  S.boonChoices = out
  S.boonOpen = out.length > 0
}

export function pickBoon(i: number) {
  if (!S.boonOpen) return
  const id = S.boonChoices[i]
  if (!id) return
  boonById(id).apply()
  S.boons.push(id)
  S.boonOpen = false
  S.boonChoices = []
  sfx('sfx_gate', 0.7, 1.4)
  toast('BOON GAINED — ' + boonById(id).name.toUpperCase(), boonById(id).desc, 2.6)
}

// ---------------------------------------------------------------------------------------
export function comboMult() {
  return 1 + Math.min(S.combo, 12) * 0.25
}

export function floater(text: string, col = 0) {
  S.floaters.push({ text, t: 1.6, col })
  if (S.floaters.length > 4) S.floaters.shift()
}

export function addScore(n: number, why = '') {
  S.score += Math.round(n * (S.hard ? 1.5 : 1))
  void why
}

export function addXp(n: number) {
  S.xp += n
  while (S.xp >= S.xpNeed && S.level < 15) {
    S.xp -= S.xpNeed
    S.level++
    S.xpNeed = xpFor(S.level)
    if (S.level % 2 === 0) STAT.astraDmg += 0.12
    else {
      STAT.maxHp += 1
      S.maxHp = STAT.maxHp
    }
    S.hp = Math.min(S.maxHp, S.hp + 3)
    sfx('sfx_pickup', 0.9, 1.5)
    toast(`LEVEL ${S.level}!`, S.level % 2 === 0 ? 'Your Astra grows stronger' : '+1 max Prana', 2.2)
  }
}

export function onKill(baseHp: number, ring: number) {
  S.kills++
  S.combo++
  S.comboT = 4.5
  S.bestCombo = Math.max(S.bestCombo, S.combo)
  const pts = Math.round(baseHp * 25 * (1 + 0.3 * ring) * comboMult())
  addScore(pts)
  addXp(Math.round(baseHp * (6 + ring)))
  floater(`+${pts}${S.combo > 1 ? '  x' + S.combo : ''}`, S.combo >= 5 ? 2 : 1)
  if (STAT.vamp && S.kills % 6 === 0) S.hp = Math.min(S.maxHp, S.hp + STAT.vamp)
}

export function onPlayerHit() {
  S.ringHit = true
  S.combo = 0
  S.comboT = 0
}

export type PowerKind = 'amrit' | 'vajra' | 'kavacha' | 'surya'
export function usePower(k: PowerKind) {
  if (k === 'amrit') {
    S.hp = Math.min(S.maxHp, S.hp + 3)
    floater('AMRIT  +3 Prana', 3)
  } else if (k === 'vajra') {
    S.vajra = 14
    toast('VAJRA!', 'Double damage for 14s', 2)
  } else if (k === 'kavacha') {
    S.kavacha = 9
    toast('KAVACHA!', 'A divine shield blocks all hits for 9s', 2)
  } else {
    S.surya = 11
    toast('SURYA ASTRA!', 'Rapid fire for 11s', 2)
  }
  sfx('sfx_pickup', 0.85, k === 'amrit' ? 1 : 1.25)
}

/** the Armoury weapon (Dhanush if none: the tutorial dummy can be hit before choosing) */
export const currentWeapon = () => weaponById(S.weapon) ?? weaponById('dhanush')!
export const astraDamage = () => STAT.astraDmg * currentWeapon().dmg * (S.vajra > 0 ? 2 : 1) * (S.mantra > 0 ? 1.25 : 1)
export const astraCooldown = () => PLAYER.astraCd * STAT.cdMul * currentWeapon().cd * (S.surya > 0 ? 0.4 : 1)
export const astraRange = () => currentWeapon().range

export function tickProgress(dt: number) {
  if (S.comboT > 0) {
    S.comboT -= dt
    if (S.comboT <= 0) S.combo = 0
  }
  if (S.vajra > 0) S.vajra -= dt
  if (S.kavacha > 0) S.kavacha -= dt
  if (S.surya > 0) S.surya -= dt
  if (S.mantra > 0) S.mantra -= dt
  for (const f of S.floaters) f.t -= dt
  S.floaters = S.floaters.filter((f) => f.t > 0)
}

// ---------------------------------------------------------------------------------------
export function rollDrop(x: number, z: number, drop: (x: number, z: number, k: PowerKind) => void) {
  const lowHp = S.hp < S.maxHp * 0.6
  const r = Math.random()
  const a = (lowHp ? 0.5 : 0.24) + STAT.dropBonus
  const p = 0.16 + STAT.dropBonus * 0.6
  if (r < a) drop(x, z, 'amrit')
  else if (r < a + p) drop(x, z, (['vajra', 'kavacha', 'surya'] as PowerKind[])[Math.floor(Math.random() * 3)])
}

// ---------------------------------------------------------------------------------------
export function finishRun() {
  const t = S.finalTime
  const b = S.bonus
  b.time = Math.max(0, Math.round((480 - t) * 8))
  b.hp = Math.round(S.hp * 150)
  b.flawless = S.deaths === 0 ? 2000 : 0
  b.combo = S.bestCombo * 60
  b.perfect = S.perfectRings * 400
  b.falls = -S.deaths * 250
  const total = S.score + b.time + b.hp + b.flawless + b.combo + b.perfect + b.falls
  S.finalScore = Math.max(0, total)
  const sc = S.finalScore / (S.hard ? 1.5 : 1)
  if (sc >= 26000) { S.rankLetter = 'S'; S.rankTitle = 'Chakravyuh Conqueror' }
  else if (sc >= 19000) { S.rankLetter = 'A'; S.rankTitle = 'Mahayoddha' }
  else if (sc >= 12000) { S.rankLetter = 'B'; S.rankTitle = 'Veer' }
  else { S.rankLetter = 'C'; S.rankTitle = 'Sainik' }
  if (S.hard) S.rankTitle = 'Kaal ' + S.rankTitle
}
