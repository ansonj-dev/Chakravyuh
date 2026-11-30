import { RGB } from './util'

export type Kind = 'charger' | 'spitter' | 'slammer' | 'dummy'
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
  dummy?: boolean
  /** Blender model letter (assets/Models/monsters/<model>/); defaults to letter */
  model?: string
}

// 25 guardians (A-Y), one per letter-seal. Z is the final boss (see boss.ts).
// Names marked (*) are invented guardians for letters that have no canonical asura of their own.
export const MONSTERS: MonDef[] = [
  // ---- Ring I (the outer yard) -------------------------------------------------
  { letter: 'A', name: 'Aghasura', title: 'The Serpent Demon', body: 'serpent', kind: 'charger', hp: 3, speed: 3.6, scale: 1.1, color: [0.07, 0.25, 0.1], accent: [0.35, 1, 0.2], eyes: 2 },
  { letter: 'B', name: 'Bakasura', title: 'The Crane Demon', body: 'bird', kind: 'spitter', hp: 3, speed: 3.0, scale: 1.0, color: [0.85, 0.85, 0.88], accent: [0.75, 0.15, 0.12] },
  { letter: 'C', name: 'Chanda', title: 'General of the Twin Blades', body: 'humanoid', kind: 'charger', hp: 4, speed: 3.8, scale: 1.0, color: [0.55, 0.12, 0.1], accent: [1, 0.35, 0.05], horns: 2, eyes: 2 },
  { letter: 'D', name: 'Dhenukasura', title: 'The Ass Demon', body: 'beast', kind: 'charger', hp: 4, speed: 4.0, scale: 1.0, color: [0.35, 0.3, 0.27], accent: [1, 0.74, 0.32], eyes: 2 },
  { letter: 'E', name: 'Ekaaksha*', title: 'The One-Eyed Watcher', body: 'humanoid', kind: 'spitter', hp: 3, speed: 3.2, scale: 1.0, color: [0.38, 0.22, 0.55], accent: [0.75, 0.3, 1], eyes: 1 },
  // ---- Ring II -----------------------------------------------------------------
  { letter: 'F', name: 'Phenasura*', title: 'The Foam Demon', body: 'beast', kind: 'slammer', hp: 5, speed: 3.0, scale: 1.1, color: [0.15, 0.45, 0.8], accent: [0.88, 0.94, 1], eyes: 2 },
  { letter: 'G', name: 'Gajasura', title: 'The Elephant Demon', body: 'beast', kind: 'slammer', hp: 6, speed: 3.0, scale: 1.4, color: [0.3, 0.3, 0.32], accent: [1, 0.74, 0.32], trunk: true, tusks: true, eyes: 2 },
  { letter: 'H', name: 'Hiranyakashipu', title: 'The Boon-Proud King', body: 'giant', kind: 'charger', hp: 6, speed: 3.6, scale: 1.3, color: [0.75, 0.55, 0.25], accent: [1, 0.8, 0.2], horns: 2, mane: true, eyes: 2 },
  { letter: 'I', name: 'Indrajit', title: 'Conqueror of Indra', body: 'humanoid', kind: 'spitter', hp: 4, speed: 4.2, scale: 1.0, color: [0.25, 0.3, 0.6], accent: [0.3, 0.8, 1], eyes: 2 },
  { letter: 'J', name: 'Jalandhara', title: 'Lord of the Ocean-Born', body: 'humanoid', kind: 'spitter', hp: 5, speed: 3.2, scale: 1.15, color: [0.15, 0.5, 0.5], accent: [0.4, 1, 0.9], horns: 2, eyes: 2 },
  // ---- Ring III ----------------------------------------------------------------
  { letter: 'K', name: 'Kumbhakarna', title: 'The Sleeping Giant', body: 'giant', kind: 'slammer', hp: 8, speed: 2.8, scale: 1.7, color: [0.38, 0.33, 0.3], accent: [1, 0.74, 0.32], horns: 2, eyes: 2 },
  { letter: 'L', name: 'Lavanasura', title: 'The Trident Bearer', body: 'humanoid', kind: 'charger', hp: 5, speed: 4.0, scale: 1.1, color: [0.5, 0.35, 0.65], accent: [0.8, 0.4, 1], eyes: 2 },
  { letter: 'M', name: 'Mahishasura', title: 'The Buffalo Demon', body: 'beast', kind: 'charger', hp: 6, speed: 4.2, scale: 1.4, color: [0.12, 0.1, 0.1], accent: [1, 0.25, 0.1], horns: 2, eyes: 2 },
  { letter: 'N', name: 'Narakasura', title: 'Lord of Pragjyotisha', body: 'humanoid', kind: 'spitter', hp: 5, speed: 3.4, scale: 1.2, color: [0.6, 0.15, 0.1], accent: [1, 0.3, 0.7], horns: 2, eyes: 2 },
  // ---- Ring IV -----------------------------------------------------------------
  { letter: 'O', name: 'Oghasura*', title: 'The Flood Demon', body: 'beast', kind: 'slammer', hp: 6, speed: 3.2, scale: 1.2, color: [0.1, 0.55, 0.7], accent: [0.4, 0.95, 1], eyes: 2 },
  { letter: 'P', name: 'Putana', title: 'The Poisoned Nurse', body: 'humanoid', kind: 'spitter', hp: 6, speed: 3.4, scale: 1.1, color: [0.55, 0.57, 0.5], accent: [0.6, 1, 0.1], eyes: 2 },
  { letter: 'Q', name: 'Qalasura*', title: 'Devourer of Hours', body: 'humanoid', kind: 'charger', hp: 6, speed: 4.4, scale: 1.1, color: [0.2, 0.1, 0.32], accent: [0.75, 0.5, 1], eyes: 2 },
  { letter: 'R', name: 'Raktabija', title: 'The Blood-Seed', body: 'humanoid', kind: 'charger', hp: 6, speed: 4.0, scale: 1.2, color: [0.6, 0.04, 0.05], accent: [0.85, 0.02, 0.03], splits: true, eyes: 2 },
  // ---- Ring V ------------------------------------------------------------------
  { letter: 'S', name: 'Shumbha', title: 'Brother of Nishumbha', body: 'humanoid', kind: 'spitter', hp: 7, speed: 3.6, scale: 1.25, color: [0.62, 0.42, 0.25], accent: [1, 0.8, 0.2], horns: 2, eyes: 2 },
  { letter: 'T', name: 'Tadaka', title: 'The Forest Ogress', body: 'giant', kind: 'slammer', hp: 8, speed: 3.0, scale: 1.5, color: [0.32, 0.45, 0.25], accent: [1, 0.8, 0.2], eyes: 2 },
  { letter: 'U', name: 'Upasunda', title: 'The Unbreakable Brother', body: 'humanoid', kind: 'charger', hp: 7, speed: 4.4, scale: 1.2, color: [0.48, 0.3, 0.2], accent: [1, 0.74, 0.32], eyes: 2 },
  { letter: 'V', name: 'Vritra', title: 'The Drought Dragon', body: 'serpent', kind: 'spitter', hp: 8, speed: 3.2, scale: 1.6, color: [0.08, 0.17, 0.42], accent: [0.5, 0.7, 1], eyes: 2 },
  // ---- Ring VI -----------------------------------------------------------------
  { letter: 'W', name: 'Wyala', title: 'The Lion-Serpent Beast', body: 'beast', kind: 'charger', hp: 8, speed: 4.6, scale: 1.3, color: [0.8, 0.55, 0.2], accent: [0.95, 0.68, 0.15], mane: true, eyes: 2 },
  { letter: 'X', name: 'Akshasura', title: 'Son of the Ten-Headed King', body: 'humanoid', kind: 'spitter', hp: 8, speed: 4.0, scale: 1.2, color: [0.45, 0.52, 0.68], accent: [0.6, 0.8, 1], horns: 2, eyes: 2 },
  { letter: 'Y', name: 'Yatudhana', title: 'Night-Walking Rakshasa', body: 'humanoid', kind: 'charger', hp: 8, speed: 4.8, scale: 1.25, color: [0.16, 0.08, 0.2], accent: [0.7, 0.25, 1], horns: 2, eyes: 2 }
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
  color: [0.6, 0.04, 0.05], accent: [0.85, 0.02, 0.03], eyes: 2, mini: true, model: 'R'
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
  hp: 240,
  radius: 3.2
}

// ---- difficulty per ring (index 0-5) ----------------------------------------------------
export const DIFF = {
  hp: [1.6, 2.1, 2.7, 3.3, 4.0, 4.8],
  speed: [1.0, 1.08, 1.16, 1.24, 1.32, 1.4],
  cd: [1.0, 0.92, 0.84, 0.76, 0.68, 0.6], // attack-cooldown multiplier
  wind: [1.0, 0.95, 0.9, 0.85, 0.8, 0.74], // telegraph time multiplier
  dmg: [1, 1, 1, 2, 2, 2],
  fan: [1, 1, 3, 3, 5, 5], // spitter volley width
  dash: [11, 12, 13, 14, 15, 16]
}
export const HARD = { hp: 1.7, speed: 1.15, cd: 0.85 }

// harmless sparring partner for the tutorial
export const DUMMY: MonDef = {
  letter: '*', name: 'Training Dhenuka', title: 'Practice Target', body: 'beast', kind: 'dummy', hp: 6, speed: 0, scale: 1.0,
  color: [0.45, 0.35, 0.28], accent: [1, 0.85, 0.3], eyes: 2, mini: true, dummy: true, model: 'D'
}
// reinforcements that burst out of the walls mid-fight
export const PRETA: MonDef = {
  letter: '*', name: 'Preta', title: 'Hungry Ghost', body: 'humanoid', kind: 'charger', hp: 3, speed: 5.2, scale: 0.85,
  color: [0.3, 0.1, 0.4], accent: [0.9, 0.4, 1], eyes: 2, mini: true
}
