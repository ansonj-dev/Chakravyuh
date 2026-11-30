import { RGB } from './util'

export type WeaponId = 'dhanush' | 'gada' | 'trishul' | 'chakra'

export interface Weapon {
  id: WeaponId
  name: string
  deva: string
  /** one-line description for HUD / pedestal / tutorial */
  desc: string
  model: string
  /** display scale of the floating model */
  scale: number
  /** multipliers on Astra damage and cooldown */
  dmg: number
  cd: number
  /** max click distance (m) */
  range: number
  col: RGB
  /** Gada: radius + share of damage dealt to foes around the target */
  splash?: { r: number; k: number }
  /** Trishul: extra foes behind the target on the same line */
  pierce?: { n: number; width: number; k: number }
  /** Sudarshan Chakra: jumps to nearby foes, each hit k x the last */
  bounce?: { n: number; r: number; k: number }
}

export const WEAPONS: Weapon[] = [
  {
    id: 'dhanush', name: 'Dhanush', deva: 'धनुष', desc: 'Bow · very fast, low damage, longest range',
    model: 'assets/Models/weapons/dhanush.glb', scale: 1.0, dmg: 0.7, cd: 0.6, range: 42, col: [0.55, 1, 0.45]
  },
  {
    id: 'gada', name: 'Gada', deva: 'गदा', desc: 'Mace · slow, huge damage, short range, splash',
    model: 'assets/Models/weapons/gada.glb', scale: 1.1, dmg: 1.9, cd: 1.65, range: 16, col: [1, 0.55, 0.15], splash: { r: 3.2, k: 0.6 }
  },
  {
    id: 'trishul', name: 'Trishul', deva: 'त्रिशूल', desc: 'Trident · medium speed, pierces through a line of foes',
    model: 'assets/Models/weapons/trishul.glb', scale: 0.95, dmg: 1.05, cd: 1.0, range: 32, col: [0.45, 0.8, 1], pierce: { n: 2, width: 1.4, k: 0.75 }
  },
  {
    id: 'chakra', name: 'Sudarshan Chakra', deva: 'सुदर्शन', desc: 'Discus · bounces between up to 3 nearby foes',
    model: 'assets/Models/glyphs/chakra.glb', scale: 0.9, dmg: 0.85, cd: 1.1, range: 30, col: [1, 0.8, 0.25], bounce: { n: 3, r: 7.5, k: 0.75 }
  }
]

export const weaponById = (id: string): Weapon | undefined => WEAPONS.find((w) => w.id === id)
