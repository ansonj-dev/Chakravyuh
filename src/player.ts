import { engine, Transform } from '@dcl/sdk/ecs'
import { Vector3 } from '@dcl/sdk/math'
import { movePlayerTo } from '~system/RestrictedActions'
import { sfx } from './audio'
import { PLAYER } from './config'
import { clearProjectiles } from './fx'
import { S, toast } from './state'
import { onPlayerHit, STAT } from './progress'
import { burst } from './fx'

export function playerPos(): Vector3 {
  const t = Transform.getOrNull(engine.PlayerEntity)
  return t ? t.position : Vector3.create(40, 0, 4)
}

export function hurtPlayer(dmg: number) {
  if (S.invuln > 0 || S.phase === 'victory' || S.phase === 'title' || S.phase === 'tutorial') return
  if (S.kavacha > 0) {
    S.invuln = 0.35
    sfx('sfx_close', 0.6, 1.6)
    const pp = playerPos()
    burst('gate', pp.x, 1.2, pp.z, [0.3, 1, 0.65])
    return
  }
  S.hp -= dmg
  onPlayerHit()
  S.invuln = STAT.invuln
  S.hurtFlash = 0.55
  sfx('sfx_hurt', 0.8)
  if (S.hp <= 0) fall()
}

export function healPlayer(n: number) {
  S.hp = Math.min(S.maxHp, S.hp + n)
  sfx('sfx_pickup', 0.7)
}

function fall() {
  S.deaths++
  S.score = Math.max(0, S.score - 250)
  S.hp = S.maxHp
  S.invuln = 2.5
  S.hurtFlash = 1
  clearProjectiles()
  sfx('sfx_defeat', 0.6)
  toast('YOU FALL', 'The Chakravyuh grants you another chance...', 2.8)
  const r = S.respawn
  movePlayerTo({
    newRelativePosition: Vector3.create(r.x, 0.3, r.z),
    cameraTarget: Vector3.create(r.tx, 1.5, r.tz)
  })
}

export function teleportTo(x: number, z: number, tx: number, tz: number) {
  movePlayerTo({ newRelativePosition: Vector3.create(x, 0.3, z), cameraTarget: Vector3.create(tx, 1.5, tz) })
}
