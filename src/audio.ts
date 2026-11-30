import { AudioSource, engine, Entity, Transform } from '@dcl/sdk/ecs'

const DIR = 'assets/Audio/'
const POOL = 3
const pools: { [name: string]: { ents: Entity[]; i: number } } = {}

/** Primary music track (looping) */
let music: Entity | undefined
let musicName = ''

/** Secondary music layer (looping, plays simultaneously with the primary track) */
let music2: Entity | undefined
let music2Name = ''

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

/** looping background music (primary track); switching tracks replaces the clip */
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

/** looping secondary music layer that plays at the same time as the primary track */
export function playMusicLayer(name: string, volume = 0.3) {
  if (music2Name === name) return
  music2Name = name
  if (!music2) {
    music2 = engine.addEntity()
    Transform.create(music2)
  }
  AudioSource.createOrReplace(music2, {
    audioClipUrl: DIR + name + '.mp3',
    playing: true,
    loop: true,
    volume,
    global: true
  })
}

export function stopMusicLayer() {
  music2Name = ''
  if (music2) AudioSource.deleteFrom(music2)
}

export function stopMusic() {
  musicName = ''
  if (music) AudioSource.deleteFrom(music)
  stopMusicLayer()
}
