import {
  ColliderLayer,
  EasingFunction,
  engine,
  Entity,
  GltfContainer,
  Material,
  MaterialTransparencyMode,
  MeshRenderer,
  Name,
  ParticleSystem,
  PBParticleSystem_BlendMode,
  PBParticleSystem_SimulationSpace,
  Transform,
  Tween,
  TweenLoop,
  TweenSequence
} from '@dcl/sdk/ecs'
import { Color3, Color4, Quaternion, Vector3 } from '@dcl/sdk/math'
import { CX, CZ, GATE_DEG, GATE_W, GATES, SIZE, WALL_H, WALL_R } from './generated/layout'

/**
 * Background scenery, all outside the playable bands (r > 40 in the parcel corners, above the walls
 * or high in the sky) and without colliders that could block a player (only the corner peaks and temples
 * are solid). Models: assets/Models/scenery (tools/blender/build_scenery.py); textures: assets/Images/scenery.
 */
const M = 'assets/Models/scenery/'
const T = 'assets/Images/scenery/'
const q = (x: number, y: number, z: number) => Quaternion.fromEulerDegrees(x, y, z)
const yawTo = (dx: number, dz: number) => (Math.atan2(dx, dz) * 180) / Math.PI

function model(src: string, p: Vector3, s: Vector3, r: Quaternion, solid = false, parent?: Entity, name?: string): Entity {
  const e = engine.addEntity()
  Transform.create(e, { position: p, scale: s, rotation: r, parent })
  GltfContainer.create(e, { src, visibleMeshesCollisionMask: solid ? ColliderLayer.CL_PHYSICS : 0, invisibleMeshesCollisionMask: 0 })
  if (name) Name.create(e, { value: name })
  return e
}

function sway(e: Entity, base: Quaternion, axis: 'x' | 'z', deg: number, ms: number, phase: number) {
  const a = axis === 'x' ? q(deg, 0, 0) : q(0, 0, deg)
  const b = axis === 'x' ? q(-deg, 0, 0) : q(0, 0, -deg)
  Tween.create(e, {
    mode: Tween.Mode.Rotate({ start: Quaternion.multiply(base, a), end: Quaternion.multiply(base, b) }),
    duration: ms,
    easingFunction: EasingFunction.EF_EASESINE,
    currentTime: phase
  })
  TweenSequence.create(e, { sequence: [], loop: TweenLoop.TL_YOYO })
}

// ---------------------------------------------------------------------------------------------
// distant mountains + temple silhouettes in the four parcel corners
// ---------------------------------------------------------------------------------------------
// (u, v) = metres from the corner along x / z, r = base radius, h = height
const PEAKS: Array<[number, number, number, number]> = [
  [2.6, 9.5, 1.8, 13], [9.5, 2.6, 1.8, 12], [4, 15, 2.2, 10], [15, 4, 2.2, 10.5],
  [12.5, 7, 1.8, 8], [7, 12.5, 1.8, 8.5], [2.4, 19.5, 1.6, 7], [19.5, 2.4, 1.6, 7.5]
]
function corners() {
  const cs: Array<[number, number]> = [[0, 0], [SIZE, 0], [0, SIZE], [SIZE, SIZE]]
  cs.forEach(([x0, z0], ci) => {
    const sx = x0 === 0 ? 1 : -1
    const sz = z0 === 0 ? 1 : -1
    PEAKS.forEach(([u, v, r, h], i) => {
      const k = 0.85 + ((ci * 7 + i * 3) % 5) * 0.08
      model(M + 'peak.glb', Vector3.create(x0 + sx * u, 0, z0 + sz * v), Vector3.create(r, h * k, r), q(0, (ci * 97 + i * 53) % 360, 0), true)
    })
    const tx = x0 + sx * 5.2
    const tz = z0 + sz * 5.2
    model(M + 'temple.glb', Vector3.create(tx, 0, tz), Vector3.create(1, 1, 1), q(0, yawTo(CX - tx, CZ - tz) + 45, 0), true)
  })
}

// ---------------------------------------------------------------------------------------------
// floating stone islands with torches: slow spin + bob
// ---------------------------------------------------------------------------------------------
const ISLANDS: Array<[number, number, number, number]> = [
  [13, 30, 13, 0.8], [67, 26, 14, 0.75], [13, 23, 66, 0.7], [67, 33, 66, 0.85], [40, 47, 40, 0.6]
]
function islands() {
  ISLANDS.forEach(([x, y, z, s], i) => {
    const pivot = engine.addEntity()
    Transform.create(pivot, { position: Vector3.create(x, y, z) })
    Tween.create(pivot, {
      mode: Tween.Mode.Move({ start: Vector3.create(x, y - 0.8, z), end: Vector3.create(x, y + 0.8, z) }),
      duration: 5200 + i * 700,
      easingFunction: EasingFunction.EF_EASESINE
    })
    TweenSequence.create(pivot, { sequence: [], loop: TweenLoop.TL_YOYO })
    const isl = model(M + 'island.glb', Vector3.Zero(), Vector3.create(s, s, s), q(0, i * 70, 0), false, pivot)
    Tween.setRotateContinuous(isl, q(0, 90, 0), 4 + i * 1.5)
  })
}

// ---------------------------------------------------------------------------------------------
// gates: twin pillars with flame bowls, prayer flags strung between them, yali lions at the entrance
// and the boss gate
// ---------------------------------------------------------------------------------------------
const FLAG_COL: Array<[number, number, number]> = [[0.15, 0.35, 0.95], [0.95, 0.95, 0.92], [0.92, 0.12, 0.1], [0.1, 0.7, 0.3], [1, 0.82, 0.15]]
function gates() {
  WALL_R.forEach((R, k) => {
    const th = (GATE_DEG[k] * Math.PI) / 180
    const nx = Math.cos(th)
    const nz = Math.sin(th)
    const tx = -nz
    const tz = nx
    const g = GATES[k]
    const H = WALL_H[k]
    const sy = (H + 2.5) / 8.75
    const half = GATE_W / 2 + 0.55
    const tops: Vector3[] = []
    for (const s of [-1, 1]) {
      const x = g.x + tx * half * s
      const z = g.z + tz * half * s
      model(M + 'pillar.glb', Vector3.create(x, 0, z), Vector3.create(1, sy, 1), q(0, yawTo(nx, nz), 0))
      tops.push(Vector3.create(x, 7.4 * sy, z))
    }
    // prayer flags on a sagging cord between the pillar tops
    const n = 9
    const yawFlag = yawTo(nx, nz)
    for (let i = 0; i < n; i++) {
      const t = (i + 1) / (n + 1)
      const p = Vector3.lerp(tops[0], tops[1], t)
      p.y -= Math.sin(Math.PI * t) * 0.9 + 0.3
      const e = engine.addEntity()
      const base = q(0, yawFlag, 0)
      Transform.create(e, { position: p, rotation: base, scale: Vector3.create(0.46, 0.58, 1) })
      MeshRenderer.setPlane(e)
      const c = FLAG_COL[i % FLAG_COL.length]
      Material.setPbrMaterial(e, { albedoColor: Color4.create(c[0], c[1], c[2], 1), emissiveColor: Color3.create(c[0], c[1], c[2]), emissiveIntensity: 0.35, roughness: 0.9, metallic: 0 })
      sway(e, base, 'x', 14, 1300 + i * 90, (i * 0.13) % 1)
    }
    if (k === 0 || k === 5) {
      // yali lions on the wall crown beside the gate, looking out at whoever approaches
      for (const s of [-1, 1]) {
        const off = GATE_W / 2 + 2.1
        const th2 = th + (s * off) / R
        const x = CX + R * Math.cos(th2)
        const z = CZ + R * Math.sin(th2)
        model(M + 'statue.glb', Vector3.create(x, H + 0.16, z), Vector3.create(0.9, 0.9, 0.9), q(0, yawTo(Math.cos(th2), Math.sin(th2)), 0))
      }
    }
  })
}

// ---------------------------------------------------------------------------------------------
// braziers (flame particles) + war banners along the yard's outer edge and in the corners
// ---------------------------------------------------------------------------------------------
function flameFx(x: number, y: number, z: number) {
  const e = engine.addEntity()
  Transform.create(e, { position: Vector3.create(x, y, z) })
  ParticleSystem.create(e, {
    active: true,
    rate: 14,
    maxParticles: 22,
    lifetime: 0.8,
    gravity: -0.7,
    initialSize: { start: 0.38, end: 0.5 },
    sizeOverTime: { start: 1, end: 0.1 },
    initialColor: { start: Color4.create(1, 0.75, 0.3, 1), end: Color4.create(1, 0.55, 0.15, 1) },
    colorOverTime: { start: Color4.create(1, 0.6, 0.2, 1), end: Color4.create(1, 0.1, 0.02, 0) },
    initialVelocitySpeed: { start: 0.2, end: 0.6 },
    texture: { src: 'assets/Images/spark.png' },
    blendMode: PBParticleSystem_BlendMode.PSB_ADD,
    billboard: true,
    loop: true,
    prewarm: true,
    simulationSpace: PBParticleSystem_SimulationSpace.PSS_WORLD,
    shape: { $case: 'sphere', sphere: { radius: 0.22 } }
  })
}

function braziersAndBanners() {
  const spots: Array<[number, number]> = []
  for (let k = 0; k < 8; k++) {
    const a = ((22.5 + 45 * k) * Math.PI) / 180
    spots.push([CX + 40.3 * Math.cos(a), CZ + 40.3 * Math.sin(a)])
  }
  for (const [x0, z0] of [[0, 0], [SIZE, 0], [0, SIZE], [SIZE, SIZE]]) {
    spots.push([x0 + (x0 === 0 ? 10.6 : -10.6), z0 + (z0 === 0 ? 10.6 : -10.6)])
  }
  spots.forEach(([x, z], i) => {
    model(M + 'brazier.glb', Vector3.create(x, 0, z), Vector3.create(1.2, 1.2, 1.2), q(0, i * 40, 0))
    const fl = engine.addEntity()
    Transform.create(fl, { position: Vector3.create(x, 2.0, z), scale: Vector3.create(0.55, 1.1, 0.55) })
    MeshRenderer.setCylinder(fl, 0.5, 0)
    Material.setPbrMaterial(fl, { albedoColor: Color4.create(1, 0.5, 0.1, 0.85), emissiveColor: Color3.create(1, 0.45, 0.05), emissiveIntensity: 4, transparencyMode: MaterialTransparencyMode.MTM_ALPHA_BLEND })
    Name.create(fl, { value: `Flame_${i}` }) // flickered by game.ts ambientAnim
    flameFx(x, 1.75, z)
  })
  // war banners just beside the eight edge braziers
  for (let k = 0; k < 8; k++) {
    // offset toward the nearer diagonal, where the square leaves room beyond the yard
    const a = ((22.5 + 45 * k + (k % 2 === 0 ? 5 : -5)) * Math.PI) / 180
    const x = CX + 40.5 * Math.cos(a)
    const z = CZ + 40.5 * Math.sin(a)
    const pole = engine.addEntity()
    Transform.create(pole, { position: Vector3.create(x, 4.5, z), scale: Vector3.create(0.14, 9, 0.14) })
    MeshRenderer.setCylinder(pole, 0.5, 0.5)
    Material.setPbrMaterial(pole, { albedoColor: Color4.create(0.3, 0.2, 0.08, 1), metallic: 0.8, roughness: 0.4 })
    const tx = -Math.sin(a)
    const tz = Math.cos(a)
    const hinge = engine.addEntity()
    const base = q(0, yawTo(Math.cos(a), Math.sin(a)), 0)
    Transform.create(hinge, { position: Vector3.create(x + tx * 0.05, 8.7, z + tz * 0.05), rotation: base })
    const cloth = engine.addEntity()
    Transform.create(cloth, { parent: hinge, position: Vector3.create(0.95, -1.35, 0), scale: Vector3.create(1.8, 2.7, 1) })
    MeshRenderer.setPlane(cloth)
    Material.setPbrMaterial(cloth, { albedoColor: Color4.create(0.55, 0.06, 0.08, 1), emissiveColor: Color3.create(0.9, 0.2, 0.08), emissiveIntensity: 0.9, roughness: 0.9, metallic: 0 })
    sway(hinge, base, 'z', 7, 2100 + k * 170, k * 0.11)
  }
}

// ---------------------------------------------------------------------------------------------
// sky: giant backdrop chakras, a slowly turning mandala overhead, horizon haze, god-rays, petals
// ---------------------------------------------------------------------------------------------
function sky() {
  const chakras: Array<[string, number, number, number, number]> = [
    ['GiantChakra', 40, 27, SIZE - 3.5, 42], ['ChakraSatellite_1', 11, 25, SIZE - 3.5, 17], ['ChakraSatellite_2', SIZE - 11, 25, SIZE - 3.5, 17]
  ]
  for (const [nm, x, y, z, s] of chakras) model('assets/Models/glyphs/chakra.glb', Vector3.create(x, y, z), Vector3.create(s, s, 5), Quaternion.Identity(), false, undefined, nm)

  const spin = engine.addEntity()
  Transform.create(spin, { position: Vector3.create(CX, 72, CZ) })
  Tween.setRotateContinuous(spin, q(0, 90, 0), 3)
  const mandala = engine.addEntity()
  Transform.create(mandala, { parent: spin, rotation: q(90, 0, 0), scale: Vector3.create(76, 76, 1) })
  MeshRenderer.setPlane(mandala)
  Material.setPbrMaterial(mandala, {
    texture: Material.Texture.Common({ src: T + 'mandala.png' }),
    emissiveTexture: Material.Texture.Common({ src: T + 'mandala.png' }),
    emissiveColor: Color3.create(1, 0.8, 0.5),
    emissiveIntensity: 1.6,
    albedoColor: Color4.create(1, 1, 1, 1),
    transparencyMode: MaterialTransparencyMode.MTM_ALPHA_BLEND,
    metallic: 0,
    roughness: 1
  })

  // layered haze along the four edges (outside the barrier line, behind the corner peaks)
  const edges: Array<[number, number, number]> = [[CX, 0.6, 0], [CX, SIZE - 0.6, 180], [0.6, CZ, 90], [SIZE - 0.6, CZ, -90]]
  for (const [x, z, yaw] of edges) {
    for (const [y, h, a] of [[7, 12, 0.75], [15, 22, 0.5]] as Array<[number, number, number]>) {
      const e = engine.addEntity()
      Transform.create(e, { position: Vector3.create(x, y, z), rotation: q(0, yaw, 0), scale: Vector3.create(SIZE, h, 1) })
      MeshRenderer.setPlane(e)
      Material.setPbrMaterial(e, {
        texture: Material.Texture.Common({ src: T + 'fog.png' }),
        albedoColor: Color4.create(1, 1, 1, a),
        emissiveColor: Color3.create(0.45, 0.25, 0.35),
        emissiveIntensity: 0.6,
        transparencyMode: MaterialTransparencyMode.MTM_ALPHA_BLEND,
        metallic: 0,
        roughness: 1
      })
    }
  }
  // god-rays falling from behind the giant chakra
  for (let i = 0; i < 5; i++) {
    const e = engine.addEntity()
    Transform.create(e, { position: Vector3.create(16 + i * 12, 30, SIZE - 1.4), rotation: q(0, 180, (i - 2) * 9), scale: Vector3.create(12, 42, 1) })
    MeshRenderer.setPlane(e)
    Material.setPbrMaterial(e, {
      texture: Material.Texture.Common({ src: T + 'rays.png' }),
      emissiveTexture: Material.Texture.Common({ src: T + 'rays.png' }),
      emissiveColor: Color3.create(1, 0.75, 0.45),
      emissiveIntensity: 1.2,
      albedoColor: Color4.create(1, 1, 1, 0.8),
      transparencyMode: MaterialTransparencyMode.MTM_ALPHA_BLEND,
      metallic: 0,
      roughness: 1
    })
  }

  // drifting petals over the whole vyuha
  const pet = engine.addEntity()
  Transform.create(pet, { position: Vector3.create(CX, 18, CZ) })
  ParticleSystem.create(pet, {
    active: true,
    rate: 8,
    maxParticles: 110,
    lifetime: 14,
    gravity: 0.04,
    additionalForce: Vector3.create(0.35, 0, 0.15),
    initialSize: { start: 0.16, end: 0.3 },
    sizeOverTime: { start: 1, end: 0.8 },
    initialColor: { start: Color4.create(1, 0.7, 0.75, 1), end: Color4.create(1, 0.55, 0.25, 1) },
    colorOverTime: { start: Color4.create(1, 1, 1, 1), end: Color4.create(1, 1, 1, 0) },
    initialVelocitySpeed: { start: 0.1, end: 0.4 },
    texture: { src: T + 'petal.png' },
    blendMode: PBParticleSystem_BlendMode.PSB_ALPHA,
    billboard: true,
    loop: true,
    prewarm: true,
    simulationSpace: PBParticleSystem_SimulationSpace.PSS_WORLD,
    shape: { $case: 'box', box: { size: Vector3.create(74, 1, 74) } }
  })
}

export function buildScenery() {
  corners()
  islands()
  gates()
  braziersAndBanners()
  sky()
}
