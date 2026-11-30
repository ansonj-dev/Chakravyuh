import {
  Billboard,
  BillboardMode,
  ColliderLayer,
  EasingFunction,
  engine,
  Entity,
  GltfContainer,
  InputAction,
  Material,
  MeshCollider,
  MeshRenderer,
  Name,
  pointerEventsSystem,
  TextShape,
  Transform,
  Tween,
  TweenLoop,
  TweenSequence
} from '@dcl/sdk/ecs'
import { Color3, Color4, Quaternion, Vector3 } from '@dcl/sdk/math'
import { sfx } from './audio'
import { burst, ringFx } from './fx'
import { playerPos } from './player'
import { S, toast } from './state'
import { Weapon, WEAPONS } from './weapons'

/**
 * Pre-battle Armoury: four pedestals in the south yard flanking the spawn. Walk up and press E
 * (or click the pedestal) to take a weapon. The battle cannot begin without one.
 * The pedestals sink into the floor when the battle starts so the yard guardians have room.
 */
interface Pedestal { w: Weapon; root: Entity; base: Entity; item: Entity; halo: Entity; label: Entity; x: number; z: number }
const pedestals: Pedestal[] = []
const PICK_DIST = 2.6
let shown = true
let sinkK = 0 // 0 = up, 1 = fully sunk

// in the yard band (r ~37.6 around the vyuha centre), two each side of the spawn
const SPOTS: Array<[number, number]> = [[31.0, 3.5], [35.0, 2.73], [45.0, 2.73], [49.0, 3.5]]

export function buildArmoury() {
  WEAPONS.forEach((w, i) => {
    const [x, z] = SPOTS[i]
    const root = engine.addEntity()
    Transform.create(root, { position: Vector3.create(x, 0, z) })
    Name.create(root, { value: `Armoury ${w.name}` })

    const base = engine.addEntity()
    Transform.create(base, { parent: root, position: Vector3.create(0, 0.55, 0), scale: Vector3.create(1.2, 1.1, 1.2) })
    MeshRenderer.setCylinder(base, 0.42, 0.5)
    MeshCollider.setCylinder(base, 0.42, 0.5, ColliderLayer.CL_PHYSICS | ColliderLayer.CL_POINTER)
    Material.setPbrMaterial(base, { albedoColor: Color4.create(0.16, 0.07, 0.05, 1), emissiveColor: Color3.create(0.7, 0.4, 0.1), emissiveIntensity: 0.25, metallic: 0.6, roughness: 0.4 })

    const top = engine.addEntity()
    Transform.create(top, { parent: root, position: Vector3.create(0, 1.13, 0), scale: Vector3.create(1.05, 0.06, 1.05) })
    MeshRenderer.setCylinder(top, 0.5, 0.5)
    Material.setPbrMaterial(top, { albedoColor: Color4.create(w.col[0], w.col[1], w.col[2], 1), emissiveColor: Color3.create(w.col[0], w.col[1], w.col[2]), emissiveIntensity: 2.2, metallic: 0, roughness: 0.3 })

    // soft glow column
    const halo = engine.addEntity()
    Transform.create(halo, { parent: root, position: Vector3.create(0, 2.1, 0), scale: Vector3.create(1.0, 2.0, 1.0) })
    MeshRenderer.setCylinder(halo, 0.35, 0.5)
    Material.setPbrMaterial(halo, { albedoColor: Color4.create(w.col[0], w.col[1], w.col[2], 0.16), emissiveColor: Color3.create(w.col[0], w.col[1], w.col[2]), emissiveIntensity: 1.4, transparencyMode: 2 })

    // floating, spinning, bobbing weapon
    const bob = engine.addEntity()
    Transform.create(bob, { parent: root, position: Vector3.create(0, 2.05, 0) })
    Tween.create(bob, {
      mode: Tween.Mode.Move({ start: Vector3.create(0, 1.95, 0), end: Vector3.create(0, 2.25, 0) }),
      duration: 1400 + i * 150,
      easingFunction: EasingFunction.EF_EASESINE
    })
    TweenSequence.create(bob, { sequence: [], loop: TweenLoop.TL_YOYO })
    const item = engine.addEntity()
    const s = w.scale
    // the chakra glyph is a disc in its XY plane: stand it upright; the others are modelled upright
    Transform.create(item, { parent: bob, scale: Vector3.create(s, s, s), rotation: Quaternion.Identity() })
    GltfContainer.create(item, { src: w.model, visibleMeshesCollisionMask: 0, invisibleMeshesCollisionMask: 0 })
    Tween.setRotateContinuous(item, Quaternion.fromEulerDegrees(0, 90, 0), 55)

    const label = engine.addEntity()
    Transform.create(label, { parent: root, position: Vector3.create(0, 3.55, 0) })
    TextShape.create(label, {
      text: `${w.name.toUpperCase()}\n${w.desc}`,
      fontSize: 1.6,
      textColor: Color4.create(1, 0.86, 0.5, 1),
      outlineColor: Color4.create(0.16, 0.08, 0.03, 1),
      outlineWidth: 0.18,
      width: 9,
      textWrapping: true
    })
    Billboard.create(label, { billboardMode: BillboardMode.BM_Y })

    pointerEventsSystem.onPointerDown(
      { entity: base, opts: { button: InputAction.IA_ANY, maxDistance: 9, hoverText: `Take the ${w.name}` } },
      () => takeWeapon(w)
    )
    pedestals.push({ w, root, base, item, halo, label, x, z })
  })
  refresh()
  engine.addSystem(armourySystem, 9, 'armoury')
}

function refresh() {
  for (const p of pedestals) {
    const taken = S.weapon === p.w.id
    // the taken weapon leaves its pedestal (it is in your hands now)
    Transform.getMutable(p.item).scale = taken ? Vector3.Zero() : Vector3.create(p.w.scale, p.w.scale, p.w.scale)
    TextShape.getMutable(p.label).text = taken ? `${p.w.name.toUpperCase()}\nIN YOUR HANDS` : `${p.w.name.toUpperCase()}\n${p.w.desc}`
    Transform.getMutable(p.halo).scale = taken ? Vector3.create(1.6, 3.4, 1.6) : Vector3.create(1.0, 2.0, 1.0)
  }
}

export function takeWeapon(w: Weapon) {
  if (S.phase !== 'title' && S.phase !== 'tutorial') return
  if (S.weapon === w.id) return
  S.weapon = w.id
  refresh()
  const p = pedestals.find((q) => q.w.id === w.id)
  if (p) {
    burst('heal', p.x, 2, p.z, w.col)
    ringFx(p.x, 0.2, p.z, 5, 0.6, 400)
  }
  sfx('sfx_pickup', 0.9, 0.9)
  sfx('sfx_gate', 0.5, 1.6)
  sfx('sfx_weapon_take', 0.8)
  toast(`${w.name.toUpperCase()} TAKEN`, w.desc, 2.8)
}

/** E near a pedestal takes its weapon; returns true when the key press was used */
export function tryTakeNearby(): boolean {
  if (S.phase !== 'title' && S.phase !== 'tutorial') return false
  const pp = playerPos()
  let best: Pedestal | undefined
  let bd = PICK_DIST
  for (const p of pedestals) {
    const d = Math.hypot(pp.x - p.x, pp.z - p.z)
    if (d < bd) { bd = d; best = p }
  }
  if (!best) return false
  takeWeapon(best.w)
  return true
}

/** the pedestal the player stands next to (for the HUD prompt) */
export function nearbyWeapon(): Weapon | undefined {
  const pp = playerPos()
  return pedestals.find((p) => Math.hypot(pp.x - p.x, pp.z - p.z) < PICK_DIST)?.w
}

export function showArmoury(on: boolean) {
  shown = on
  if (on) refresh()
}

function armourySystem(dt: number) {
  const target = shown ? 0 : 1
  if (sinkK === target) return
  sinkK = target > sinkK ? Math.min(1, sinkK + dt * 0.8) : Math.max(0, sinkK - dt * 0.8)
  const e = sinkK * sinkK * (3 - 2 * sinkK)
  for (const p of pedestals) {
    Transform.getMutable(p.root).position.y = -4.2 * e
    pointerEventsSystem.removeOnPointerDown(p.base)
    if (sinkK === 0) {
      const w = p.w
      pointerEventsSystem.onPointerDown(
        { entity: p.base, opts: { button: InputAction.IA_ANY, maxDistance: 9, hoverText: `Take the ${w.name}` } },
        () => takeWeapon(w)
      )
    }
  }
}
