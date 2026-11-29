import { engine, EnvironmentFog, Skybox, SkyboxTime, Sun } from '@dcl/sdk/ecs'
import { Color4, Vector3 } from '@dcl/sdk/math'
import ReactEcs, { ReactEcsRenderer } from '@dcl/sdk/react-ecs'
import { bindHeal, bindHurt, initFx } from './fx'
import { initGame } from './game'
import { healPlayer, hurtPlayer } from './player'
import { uiComponent } from './ui'

const key = (time: number, r: number, g: number, b: number) => ({ time, color: Color4.create(r, g, b, 1) })

export function main() {
  const root = engine.RootEntity
  Skybox.createOrReplace(root, {
    skyboxTexture: 'assets/Images/sky.jpg',
    skyColors: {
      zenith: { keys: [key(0, 0.12, 0.02, 0.2), key(1, 0.12, 0.02, 0.2)] },
      horizon: { keys: [key(0, 0.95, 0.35, 0.1), key(1, 0.95, 0.35, 0.1)] }
    }
  })
  Sun.createOrReplace(root, {
    color: { keys: [key(0, 1, 0.55, 0.3), key(1, 1, 0.55, 0.3)] },
    intensity: 1.1,
    direction: Vector3.create(-0.4, -0.55, 0.5)
  })
  EnvironmentFog.createOrReplace(root, {
    color: { keys: [key(0, 0.55, 0.12, 0.12), key(1, 0.55, 0.12, 0.12)] },
    density: 0.35
  })
  SkyboxTime.createOrReplace(root, { fixedTime: 64800 })

  initFx()
  bindHurt((d) => hurtPlayer(d))
  bindHeal(() => healPlayer(2))
  initGame()
  ReactEcsRenderer.setUiRenderer(uiComponent)
}
