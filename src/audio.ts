import { AudioSource, engine, Entity, Transform } from '@dcl/sdk/ecs'

const DIR = 'assets/Audio/'
const POOL = 3
const pools: { [name: string]: { ents: Entity[]; i: number } } = {}
let music: Entity | undefined
let musicName = ''

function ensure(name: string) {
  if (!pools[name]) {
    const ents: Entity[] = []
    // the Unity Explorer only plays AudioSources on entities that have a Transform (even global ones)
    for (let i = 0; i < POOL; i++) {
      const e = engine.addEntity()
      Transform.create(e)
      ents.push(e)
    }
    pools[name] = { ents, i: 0 }
  }
  return pools[name]
}

/** one-shot sound effect (non-spatial). name is the file stem, e.g. 'sfx_hit' */
export function sfx(name: string, volume = 0.7, pitch = 1) {
  const ext = name.startsWith('sfx_mantra') || name.startsWith('sfx_weapon') ? '.mp3' : '.ogg'
  const p = ensure(name)
  const e = p.ents[p.i++ % POOL]
  AudioSource.createOrReplace(e, {
    audioClipUrl: DIR + name + ext,
    playing: true,
    loop: false,
    volume,
    pitch,
    global: true
  })
}

/** looping background music; switching tracks replaces the clip */
export function playMusic(name: string, volume = 0.4) {
  if (musicName === name) return
  musicName = name
  if (!music) {
    music = engine.addEntity()
    Transform.create(music)
  }
  AudioSource.createOrReplace(music, {
    audioClipUrl: DIR + name + '.mp3',
    playing: true,
    loop: true,
    volume,
    global: true
  })
}

export function stopMusic() {
  musicName = ''
  if (music) AudioSource.deleteFrom(music)
}
