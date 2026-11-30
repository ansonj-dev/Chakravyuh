import { Vector3 } from '@dcl/sdk/math'
import { sfx } from './audio'
import { astraCooldown, astraRange, currentWeapon, floater } from './progress'
import { astraBolt } from './fx'
import { playerPos } from './player'
import { S } from './state'

let rangeWarnT = 0

/**
 * Player's click attack. `apply` is called when the shot is allowed (cooldown + game phase + the
 * chosen weapon's range). The bolt takes the weapon's colour; the weapon's splash / pierce / bounce
 * is applied by the target (monsters.ts weaponFollowUp).
 */
export function tryAstra(tx: number, ty: number, tz: number, apply: () => void) {
  if (S.astraCd > 0) return
  if (S.phase !== 'fight' && S.phase !== 'boss' && S.phase !== 'tutorial') return
  const p = playerPos()
  if (Math.hypot(tx - p.x, tz - p.z) > astraRange()) {
    const now = Date.now()
    if (now - rangeWarnT > 900) {
      rangeWarnT = now
      floater(`OUT OF ${currentWeapon().name.toUpperCase()} RANGE`, 0)
    }
    return
  }
  S.astraCd = astraCooldown()
  const w = currentWeapon()
  astraBolt(Vector3.create(p.x, p.y + 1.3, p.z), Vector3.create(tx, ty, tz), w.col)
  sfx('sfx_astra', 0.55, (w.id === 'gada' ? 0.7 : w.id === 'dhanush' ? 1.15 : 0.95) + Math.random() * 0.12)
  apply()
}
