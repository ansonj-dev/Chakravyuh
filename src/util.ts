import {
  engine,
  Entity,
  Transform,
  MeshRenderer,
  Material,
  MaterialTransparencyMode,
  TextShape,
  Billboard,
  BillboardMode,
  TextAlignMode
} from '@dcl/sdk/ecs'
import { Color3, Color4, Quaternion, Vector3 } from '@dcl/sdk/math'

export type RGB = [number, number, number]
export const c4 = (c: RGB, a = 1) => Color4.create(c[0], c[1], c[2], a)
export const c3 = (c: RGB) => Color3.create(c[0], c[1], c[2])

export const rand = (a: number, b: number) => a + Math.random() * (b - a)
export const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v))
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t
export const TAU = Math.PI * 2

/** shortest signed angle from a to b (radians) */
export function angDiff(b: number, a: number): number {
  let d = (b - a) % TAU
  if (d > Math.PI) d -= TAU
  if (d < -Math.PI) d += TAU
  return d
}

/** yaw (degrees, DCL/Unity convention: forward = (sin yaw, cos yaw)) pointing from (0,0) to (dx,dz) */
export const yawTo = (dx: number, dz: number) => (Math.atan2(dx, dz) * 180) / Math.PI

export type Shape = 'sphere' | 'box' | 'cyl' | 'cone'

export interface PrimOpts {
  em?: number // emissive intensity
  emCol?: RGB
  metal?: number
  rough?: number
  rot?: [number, number, number]
  alpha?: number
  name?: string
}

/** create a coloured primitive as a child of `parent` */
export function prim(
  parent: Entity | undefined,
  shape: Shape,
  pos: [number, number, number],
  scale: [number, number, number],
  col: RGB,
  o: PrimOpts = {}
): Entity {
  const e = engine.addEntity()
  Transform.create(e, {
    position: Vector3.create(pos[0], pos[1], pos[2]),
    scale: Vector3.create(scale[0], scale[1], scale[2]),
    rotation: o.rot ? Quaternion.fromEulerDegrees(o.rot[0], o.rot[1], o.rot[2]) : Quaternion.Identity(),
    parent
  })
  if (shape === 'sphere') MeshRenderer.setSphere(e)
  else if (shape === 'box') MeshRenderer.setBox(e)
  else if (shape === 'cyl') MeshRenderer.setCylinder(e, 0.5, 0.5) // diameter 1 => scale.x/z is the diameter
  else MeshRenderer.setCylinder(e, 0.5, 0) // cone, apex up
  const em = o.em ?? 0
  Material.setPbrMaterial(e, {
    albedoColor: c4(col, o.alpha ?? 1),
    emissiveColor: em > 0 ? c3(o.emCol ?? col) : undefined,
    emissiveIntensity: em > 0 ? em : undefined,
    metallic: o.metal ?? 0.2,
    roughness: o.rough ?? 0.7,
    transparencyMode: (o.alpha ?? 1) < 1 ? MaterialTransparencyMode.MTM_ALPHA_BLEND : undefined
  })
  return e
}

/** empty pivot entity */
export function pivot(parent: Entity | undefined, pos: [number, number, number], rot?: [number, number, number]): Entity {
  const e = engine.addEntity()
  Transform.create(e, {
    position: Vector3.create(pos[0], pos[1], pos[2]),
    rotation: rot ? Quaternion.fromEulerDegrees(rot[0], rot[1], rot[2]) : Quaternion.Identity(),
    parent
  })
  return e
}

/** floating text that always faces the camera */
export function label(parent: Entity, text: string, pos: [number, number, number], size: number, col: RGB): Entity {
  const e = engine.addEntity()
  Transform.create(e, { position: Vector3.create(pos[0], pos[1], pos[2]), parent })
  TextShape.create(e, {
    text,
    fontSize: size,
    textColor: c4(col),
    outlineColor: Color3.create(0, 0, 0),
    outlineWidth: 0.22,
    textAlign: TextAlignMode.TAM_MIDDLE_CENTER
  })
  Billboard.create(e, { billboardMode: BillboardMode.BM_Y })
  return e
}

export function setScale(e: Entity, s: number) {
  Transform.getMutable(e).scale = Vector3.create(s, s, s)
}
