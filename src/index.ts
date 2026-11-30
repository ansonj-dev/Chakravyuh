import { engine, EnvironmentFog, Skybox, SkyboxTime, Sun } from '@dcl/sdk/ecs'
import { Color4, Vector3 } from '@dcl/sdk/math'
import ReactEcs, { ReactEcsRenderer } from '@dcl/sdk/react-ecs'
import { buildArena } from './arena'
import { buildArmoury } from './armoury'
import { buildScenery } from './scenery'
import { bindHurt, bindPickup, initFx } from './fx'
import { initGame } from './game'
import { initLetters } from './letters'
import { hurtPlayer } from './player'
import { usePower } from './progress'
import { uiComponent } from './ui'

const key = (time: number, r: number, g: number, b: number) => ({ time, color: Color4.create(r, g, b, 1) })

export function main() {
  const root = engine.RootEntity
  Skybox.createOrReplace(root, {
    skyboxTexture: 'assets/Images/sky.jpg',
    skyColors: {
      zenith: { keys: [key(0, 0.1, 0.05, 0.32), key(1, 0.1, 0.05, 0.32)] },
      horizon: { keys: [key(0, 0.95, 0.4, 0.6), key(1, 0.95, 0.4, 0.6)] }
    }
  })
  Sun.createOrReplace(root, {
    color: { keys: [key(0, 1, 0.8, 0.65), key(1, 1, 0.8, 0.65)] },
    intensity: 1.3,
    direction: Vector3.create(-0.4, -0.55, 0.5)
  })
  // light violet haze only; the old density 0.35 swallowed the whole scene in red
  EnvironmentFog.createOrReplace(root, {
    color: { keys: [key(0, 0.35, 0.22, 0.6), key(1, 0.35, 0.22, 0.6)] },
    density: 0.006
  })
  SkyboxTime.createOrReplace(root, { fixedTime: 64800 })

  buildArena()
  buildArmoury()
  buildScenery()
  initFx()
  bindHurt((d) => hurtPlayer(d))
  bindPickup((kind) => usePower(kind as any))
  initLetters()
  initGame()
  ReactEcsRenderer.setUiRenderer(uiComponent)
}
