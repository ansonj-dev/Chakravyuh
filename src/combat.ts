import { Vector3 } from '@dcl/sdk/math'
import { sfx } from './audio'
import { astraCooldown } from './progress'
import { astraBolt } from './fx'
import { playerPos } from './player'
import { S } from './state'

/** Player's click attack. `apply` is called when the shot is allowed (cooldown + game phase). */
export function tryAstra(tx: number, ty: number, tz: number, apply: () => void) {
  if (S.astraCd > 0) return
  if (S.phase !== 'fight' && S.phase !== 'boss' && S.phase !== 'tutorial') return
  S.astraCd = astraCooldown()
  const p = playerPos()
  astraBolt(Vector3.create(p.x, p.y + 1.3, p.z), Vector3.create(tx, ty, tz))
  sfx('sfx_astra', 0.55, 0.95 + Math.random() * 0.12)
  apply()
}
