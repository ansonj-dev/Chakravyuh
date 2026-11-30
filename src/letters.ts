import { EasingFunction, engine, GltfContainer, Name, Transform, Tween, TweenLoop, TweenSequence } from '@dcl/sdk/ecs'
import { Quaternion, Vector3 } from '@dcl/sdk/math'

/**
 * Makes every Sanskrit / English wall letter breathe, sway and bob forever.
 * Uses engine-side Tweens (yoyo loop), so it costs no per-frame script work.
 * English and Devanagari letters move in opposite phase so the walls ripple like a living mantra.
 */
export function animateLetters() {
  let i = 0
  for (const [e, name] of engine.getEntitiesWith(Name, GltfContainer, Transform)) {
    if (!/Letter .* \((EN|DEV)\)/.test(name.value)) continue
    const t = Transform.get(e)
    const dev = name.value.includes('(DEV)')
    const r = Math.sin(i * 12.9898) * 43758.5453
    const rnd = r - Math.floor(r) // deterministic pseudo-random 0..1
    i++
    const bob = 0.14 + rnd * 0.16
    const sway = 5 + rnd * 7
    const grow = 1.05 + rnd * 0.06
    const lo = Vector3.create(t.position.x, t.position.y - bob * 0.5, t.position.z)
    const hi = Vector3.create(t.position.x, t.position.y + bob, t.position.z)
    const q = (deg: number) => Quaternion.multiply(t.rotation, Quaternion.fromEulerDegrees(0, deg, 0))
    const s0 = Vector3.create(t.scale.x, t.scale.y, t.scale.z)
    const s1 = Vector3.create(t.scale.x * grow, t.scale.y * grow, t.scale.z)
    Tween.createOrReplace(e, {
      mode: Tween.Mode.MoveRotateScale({
        position: dev ? { start: hi, end: lo } : { start: lo, end: hi },
        rotation: { start: q(dev ? sway : -sway), end: q(dev ? -sway : sway) },
        scale: dev ? { start: s1, end: s0 } : { start: s0, end: s1 }
      }),
      duration: 1500 + Math.floor(rnd * 1800),
      easingFunction: EasingFunction.EF_EASESINE,
      currentTime: rnd
    })
    TweenSequence.createOrReplace(e, { sequence: [], loop: TweenLoop.TL_YOYO })
  }
}
