import { MessageBus } from '@dcl/sdk/message-bus'
import { getPlayer } from '@dcl/sdk/players'
import { S } from './state'

/**
 * Leaderboard.
 *  - "Live" board: scores of everyone playing in the scene right now are shared over the scene's message bus
 *    (kept for this session only - Decentraland scenes have no free built-in database).
 *  - Optional global board: put the URL of your own JSON endpoint in LEADERBOARD_URL (and add
 *    "requiredPermissions": ["USE_FETCH"] to scene.json). GET -> [{name,score,time,rank,hard}], POST same object.
 */
export const LEADERBOARD_URL = ''

export interface Entry { name: string; score: number; time: number; rank: string; hard: boolean; legend?: boolean }

// mythic champions to chase - clearly NOT real players
const LEGENDS: Entry[] = [
  { name: 'Arjuna (Legend)', score: 27500, time: 262, rank: 'S', hard: false, legend: true },
  { name: 'Abhimanyu (Legend)', score: 21800, time: 301, rank: 'A', hard: false, legend: true },
  { name: 'Karna (Legend)', score: 16200, time: 344, rank: 'B', hard: false, legend: true }
]

export const board: Entry[] = [...LEGENDS]
export let myBest: Entry | undefined
let bus: MessageBus | undefined

const key = (e: Entry) => `${e.name}|${e.score}|${e.hard ? 1 : 0}`

function merge(e: Entry) {
  if (!e || typeof e.score !== 'number' || !e.name) return
  if (board.some((b) => key(b) === key(e))) return
  board.push({ name: String(e.name).slice(0, 18), score: Math.round(e.score), time: Math.round(e.time || 0), rank: String(e.rank || 'C').slice(0, 1), hard: !!e.hard })
  board.sort((a, b) => b.score - a.score)
  if (board.length > 12) board.length = 12
}

export function playerName(): string {
  try {
    const p = getPlayer()
    if (p && p.name) return p.name.replace(/#.*/, '')
  } catch (e) {}
  return 'Warrior'
}

export function initLeaderboard() {
  try {
    bus = new MessageBus()
    bus.on('cv_score', (v: Entry) => merge(v))
    bus.on('cv_hello', () => {
      if (myBest) bus!.emit('cv_score', myBest as any)
    })
    bus.emit('cv_hello', { t: 1 })
  } catch (e) {
    bus = undefined
  }
  if (LEADERBOARD_URL) fetchBoard()
}

async function fetchBoard() {
  try {
    const r = await fetch(LEADERBOARD_URL)
    const j = await r.json()
    if (Array.isArray(j)) j.forEach((e: Entry) => merge(e))
  } catch (e) {}
}

export function submitScore() {
  const e: Entry = { name: playerName(), score: S.finalScore, time: Math.round(S.finalTime), rank: S.rankLetter, hard: S.hard }
  S.newBest = !myBest || e.score > myBest.score
  if (S.newBest) myBest = e
  merge(e)
  try {
    bus?.emit('cv_score', e as any)
  } catch (err) {}
  if (LEADERBOARD_URL) {
    fetch(LEADERBOARD_URL, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(e) }).catch(() => {})
  }
}
