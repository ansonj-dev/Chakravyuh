import { RGB } from './util'

export type Kind = 'charger' | 'spitter' | 'slammer'
export type Body = 'humanoid' | 'serpent' | 'beast' | 'bird' | 'giant'

export interface MonDef {
  letter: string
  name: string
  title: string
  body: Body
  kind: Kind
  hp: number
  speed: number
  scale: number
  color: RGB
  accent: RGB
  horns?: number
  eyes?: number
  tusks?: boolean
  trunk?: boolean
  mane?: boolean
  splits?: boolean
  mini?: boolean
}

// 25 guardians (A-Y), one per letter-seal. Z is the final boss (see boss.ts).
// Names marked (*) are invented guardians for letters that have no canonical asura of their own.
export const MONSTERS: MonDef[] = [
  // ---- Ring I (the outer yard) -------------------------------------------------
  { letter: 'A', name: 'Aghasura', title: 'The Serpent Demon', body: 'serpent', kind: 'charger', hp: 3, speed: 3.6, scale: 1.1, color: [0.1, 0.55, 0.2], accent: [0.9, 1, 0.2], eyes: 2 },
  { letter: 'B', name: 'Bakasura', title: 'The Crane Demon', body: 'bird', kind: 'spitter', hp: 3, speed: 3.0, scale: 1.0, color: [0.92, 0.92, 0.95], accent: [1, 0.3, 0.2] },
  { letter: 'C', name: 'Chanda', title: 'General of the Twin Blades', body: 'humanoid', kind: 'charger', hp: 4, speed: 3.8, scale: 1.0, color: [0.55, 0.08, 0.12], accent: [1, 0.75, 0.2], horns: 2, eyes: 2 },
  { letter: 'D', name: 'Dhenukasura', title: 'The Ass Demon', body: 'beast', kind: 'charger', hp: 4, speed: 4.0, scale: 1.0, color: [0.4, 0.33, 0.3], accent: [1, 0.5, 0.1], eyes: 2 },
  { letter: 'E', name: 'Ekaaksha*', title: 'The One-Eyed Watcher', body: 'humanoid', kind: 'spitter', hp: 3, speed: 3.2, scale: 1.0, color: [0.3, 0.1, 0.45], accent: [1, 0.15, 0.15], eyes: 1 },
  // ---- Ring II -----------------------------------------------------------------
  { letter: 'F', name: 'Phenasura*', title: 'The Foam Demon', body: 'beast', kind: 'slammer', hp: 5, speed: 3.0, scale: 1.1, color: [0.85, 0.95, 1], accent: [0.3, 0.8, 1], eyes: 2 },
  { letter: 'G', name: 'Gajasura', title: 'The Elephant Demon', body: 'beast', kind: 'slammer', hp: 6, speed: 3.0, scale: 1.4, color: [0.35, 0.35, 0.42], accent: [1, 0.85, 0.4], trunk: true, tusks: true, eyes: 2 },
  { letter: 'H', name: 'Hiranyakashipu', title: 'The Boon-Proud King', body: 'giant', kind: 'charger', hp: 6, speed: 3.6, scale: 1.3, color: [0.75, 0.5, 0.1], accent: [1, 0.85, 0.2], horns: 2, mane: true, eyes: 2 },
  { letter: 'I', name: 'Indrajit', title: 'Conqueror of Indra', body: 'humanoid', kind: 'spitter', hp: 4, speed: 4.2, scale: 1.0, color: [0.1, 0.15, 0.5], accent: [0.4, 0.8, 1], eyes: 2 },
  { letter: 'J', name: 'Jalandhara', title: 'Lord of the Ocean-Born', body: 'humanoid', kind: 'spitter', hp: 5, speed: 3.2, scale: 1.15, color: [0.05, 0.4, 0.55], accent: [0.5, 1, 0.9], horns: 2, eyes: 2 },
  // ---- Ring III ----------------------------------------------------------------
  { letter: 'K', name: 'Kumbhakarna', title: 'The Sleeping Giant', body: 'giant', kind: 'slammer', hp: 8, speed: 2.8, scale: 1.7, color: [0.45, 0.3, 0.2], accent: [1, 0.6, 0.2], horns: 2, eyes: 2 },
  { letter: 'L', name: 'Lavanasura', title: 'The Trident Bearer', body: 'humanoid', kind: 'charger', hp: 5, speed: 4.0, scale: 1.1, color: [0.5, 0.15, 0.35], accent: [1, 0.4, 0.8], eyes: 2 },
  { letter: 'M', name: 'Mahishasura', title: 'The Buffalo Demon', body: 'beast', kind: 'charger', hp: 6, speed: 4.2, scale: 1.4, color: [0.18, 0.1, 0.12], accent: [1, 0.2, 0.1], horns: 2, eyes: 2 },
  { letter: 'N', name: 'Narakasura', title: 'Lord of Pragjyotisha', body: 'humanoid', kind: 'spitter', hp: 5, speed: 3.4, scale: 1.2, color: [0.3, 0.05, 0.05], accent: [1, 0.5, 0.1], horns: 2, eyes: 2 },
  // ---- Ring IV -----------------------------------------------------------------
  { letter: 'O', name: 'Oghasura*', title: 'The Flood Demon', body: 'beast', kind: 'slammer', hp: 6, speed: 3.2, scale: 1.2, color: [0.1, 0.3, 0.6], accent: [0.5, 0.9, 1], eyes: 2 },
  { letter: 'P', name: 'Putana', title: 'The Poisoned Nurse', body: 'humanoid', kind: 'spitter', hp: 6, speed: 3.4, scale: 1.1, color: [0.4, 0.1, 0.55], accent: [0.6, 1, 0.3], eyes: 2 },
  { letter: 'Q', name: 'Qalasura*', title: 'Devourer of Hours', body: 'humanoid', kind: 'charger', hp: 6, speed: 4.4, scale: 1.1, color: [0.15, 0.15, 0.2], accent: [0.8, 0.6, 1], eyes: 2 },
  { letter: 'R', name: 'Raktabija', title: 'The Blood-Seed', body: 'humanoid', kind: 'charger', hp: 6, speed: 4.0, scale: 1.2, color: [0.7, 0.03, 0.05], accent: [1, 0.2, 0.2], splits: true, eyes: 2 },
  // ---- Ring V ------------------------------------------------------------------
  { letter: 'S', name: 'Shumbha', title: 'Brother of Nishumbha', body: 'humanoid', kind: 'spitter', hp: 7, speed: 3.6, scale: 1.25, color: [0.5, 0.35, 0.05], accent: [1, 0.9, 0.3], horns: 2, eyes: 2 },
  { letter: 'T', name: 'Tadaka', title: 'The Forest Ogress', body: 'giant', kind: 'slammer', hp: 8, speed: 3.0, scale: 1.5, color: [0.2, 0.4, 0.2], accent: [1, 0.8, 0.3], eyes: 2 },
  { letter: 'U', name: 'Upasunda', title: 'The Unbreakable Brother', body: 'humanoid', kind: 'charger', hp: 7, speed: 4.4, scale: 1.2, color: [0.35, 0.2, 0.1], accent: [1, 0.6, 0.1], eyes: 2 },
  { letter: 'V', name: 'Vritra', title: 'The Drought Dragon', body: 'serpent', kind: 'spitter', hp: 8, speed: 3.2, scale: 1.6, color: [0.12, 0.2, 0.4], accent: [0.5, 0.8, 1], eyes: 2 },
  // ---- Ring VI -----------------------------------------------------------------
  { letter: 'W', name: 'Wyala', title: 'The Lion-Serpent Beast', body: 'beast', kind: 'charger', hp: 8, speed: 4.6, scale: 1.3, color: [0.75, 0.45, 0.1], accent: [1, 0.3, 0.1], mane: true, eyes: 2 },
  { letter: 'X', name: 'Akshasura', title: 'Son of the Ten-Headed King', body: 'humanoid', kind: 'spitter', hp: 8, speed: 4.0, scale: 1.2, color: [0.12, 0.12, 0.3], accent: [0.9, 0.9, 1], horns: 2, eyes: 2 },
  { letter: 'Y', name: 'Yatudhana', title: 'Night-Walking Rakshasa', body: 'humanoid', kind: 'charger', hp: 8, speed: 4.8, scale: 1.25, color: [0.08, 0.02, 0.1], accent: [0.8, 0.2, 1], horns: 2, eyes: 2 }
]

export const MON_BY_LETTER: { [k: string]: MonDef } = {}
MONSTERS.forEach((m) => (MON_BY_LETTER[m.letter] = m))

export const RING_NAMES = ['I', 'II', 'III', 'IV', 'V', 'VI']
export const RING_TITLES = ['Outer Gate', 'Ring of Embers', 'Ring of Echoes', 'Ring of Blood', 'Ring of Storms', 'Last Ring']

// the lesser spirit Kaalchakra summons
export const KAALDOOT: MonDef = {
  letter: '*', name: 'Kaaldoot', title: 'Messenger of Time', body: 'humanoid', kind: 'charger', hp: 4, speed: 4.6, scale: 0.8,
  color: [0.2, 0.05, 0.3], accent: [1, 0.6, 0.1], eyes: 2, mini: true
}
export const BIJA: MonDef = {
  letter: '*', name: 'Bija', title: 'Blood-Seed', body: 'humanoid', kind: 'charger', hp: 2, speed: 5.0, scale: 0.65,
  color: [0.8, 0.05, 0.05], accent: [1, 0.3, 0.3], eyes: 2, mini: true
}

// ---- Player tuning ---------------------------------------------------------------------
export const PLAYER = {
  maxHp: 10,
  astraDmg: 1,
  astraCd: 0.28,
  astraRange: 30,
  burstDmg: 3,
  burstRadius: 6.2,
  burstCd: 5,
  conchRadius: 11,
  conchStun: 2.6,
  conchCd: 14,
  invuln: 1.0
}

export const BOSS = {
  name: 'Kaalchakra',
  title: 'Z · ॐ — Lord of the Time-Wheel',
  hp: 80,
  radius: 3.2
}
