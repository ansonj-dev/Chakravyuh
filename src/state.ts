export type Phase = 'title' | 'fight' | 'boss' | 'victory'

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
  lastHit: { name: '', title: '', hp: 0, max: 1, t: 0 },
  bossActive: false,
  bossHp: 0,
  bossMax: 1,
  bossName: '',
  bossPhase: 1,
  safeRadius: 99,
  respawn: { x: 40, z: 4, tx: 40, tz: 20 },
  gameOver: false,
  helpT: 0
}

export function toast(title: string, sub = '', secs = 3) {
  S.toast = title
  S.toastSub = sub
  S.toastT = secs
}
