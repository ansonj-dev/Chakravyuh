export type Phase = 'title' | 'tutorial' | 'fight' | 'boss' | 'victory'

export const S = {
  phase: 'title' as Phase,
  introT: 0,
  group: -1, // current ring being fought (0-5), 6 = boss
  hp: 10,
  maxHp: 10,
  invuln: 0,
  hurtFlash: 0,
  killed: {} as { [letter: string]: boolean },
  killedCount: 0,
  groupAlive: 0,
  groupTotal: 0,
  timerOn: false,
  time: 0,
  finalTime: 0,
  deaths: 0,
  astraCd: 0,
  burstCd: 0,
  conchCd: 0,
  toast: '',
  toastSub: '',
  toastT: 0,
  lastHit: { name: '', title: '', letter: '', hp: 0, max: 1, t: 0 },
  bossActive: false,
  bossHp: 0,
  bossMax: 1,
  bossName: '',
  bossPhase: 1,
  safeRadius: 99,
  respawn: { x: 40, z: 4, tx: 40, tz: 20 },
  gameOver: false,
  helpT: 0,
  // ---- progression ----
  score: 0,
  xp: 0,
  level: 1,
  xpNeed: 110,
  combo: 0,
  comboT: 0,
  bestCombo: 0,
  kills: 0,
  ringHit: false, // took damage during the current ring
  perfectRings: 0,
  floaters: [] as Array<{ text: string; t: number; col: number }>,
  // timed power-ups (seconds left)
  vajra: 0,
  kavacha: 0,
  surya: 0,
  // boons
  boons: [] as string[],
  boonOpen: false,
  boonChoices: [] as string[],
  // menus / tutorial
  tutPage: 0,
  boardOpen: false,
  hard: false, // Kaal Mode (new game+)
  weapon: '' as string, // chosen in the Armoury ('' = none yet); kept for Kaal Mode
  mantra: 0, // seconds left of the +25% damage mantra blessing
  mantraHits: 0,
  sealWord: 0, // how many OM KAAL seal letters are free (0-6)
  reinforced: false,
  // end of run
  finalScore: 0,
  rankLetter: '',
  rankTitle: '',
  bonus: { time: 0, hp: 0, flawless: 0, combo: 0, perfect: 0, falls: 0 },
  newBest: false
}

export function toast(title: string, sub = '', secs = 3) {
  S.toast = title
  S.toastSub = sub
  S.toastT = secs
}
