import ReactEcs, { Label, UiEntity } from '@dcl/sdk/react-ecs'
import { Color4 } from '@dcl/sdk/math'
import { engine, Transform } from '@dcl/sdk/ecs'
import { BOSS, RING_NAMES, RING_TITLES } from './config'
import { CX, CZ, GATES, SEAL_WORD, SIZE, WALL_R } from './generated/layout'
import { chooseBoon, kaalMode, openTutorial, playAgain, startBattle, toggleBoard, TUT_PAGES, tutBack, tutNext } from './game'
import { board, myBest } from './leaderboard'
import { livingMonsters } from './monsters'
import { boonById, comboMult, STAT } from './progress'
import { S } from './state'
import { nearbyWeapon } from './armoury'
import { weaponById, WEAPONS } from './weapons'

// ------------------------------------------------------------------------------------------------
// style kit
// ------------------------------------------------------------------------------------------------
const DISPLAY = 'assets/fonts/YatraOne_400Regular.ttf'
const BODY = 'assets/fonts/Rajdhani_700Bold.ttf'
const UI = 'assets/Images/ui/'
const col = (r: number, g: number, b: number, a = 1) => Color4.create(r / 255, g / 255, b / 255, a)
// ancient palette: antique bronze / brown-gold on deep maroon, dark brown shadows
const BRONZE = col(184, 134, 43) // #B8862B
const SHADOW = col(42, 22, 8) // #2A1608
const GOLD = col(226, 182, 96)
const CREAM = col(246, 228, 196)
const HEAD_HI = col(240, 206, 140)
const MUTED = col(196, 166, 124)
const INK = col(30, 12, 6)
const RING_COL = [col(255, 90, 100), col(255, 175, 60), col(80, 235, 140), col(70, 205, 255), col(165, 125, 255), col(255, 100, 210), col(255, 214, 110)]
const RAINBOW = [col(255, 90, 100), col(255, 150, 60), col(255, 214, 80), col(110, 235, 130), col(80, 205, 255), col(160, 125, 255), col(255, 100, 210)]
const phase = () => Math.floor(Date.now() / 140)

const Txt = (p: { v: string; size: number; c?: Color4; display?: boolean; ow?: number; oc?: Color4; align?: 'middle-center' | 'middle-left' | 'middle-right'; w?: number; h?: number; wrap?: boolean }) => (
  <Label
    value={p.v}
    fontSize={p.size}
    color={p.c || CREAM}
    fontSrc={p.display ? DISPLAY : BODY}
    textAlign={p.align || 'middle-center'}
    textWrap={p.wrap ? 'wrap' : 'nowrap'}
    uiTransform={p.w ? { width: p.w, height: p.h } : p.h ? { height: p.h } : undefined}
  />
)

/** every letter its own colour, cycling over time */
const Rainbow = (p: { text: string; size: number; shift?: number; display?: boolean }) => {
  const ph = phase() + (p.shift || 0)
  return (
    <UiEntity uiTransform={{ flexDirection: 'row', justifyContent: 'center', alignItems: 'center' }}>
      {p.text.split('').map((ch, i) => (
        <UiEntity key={i} uiTransform={{ width: ch === ' ' ? p.size * 0.34 : undefined, margin: { left: 1, right: 1 } }}>
          {ch !== ' ' && <Txt v={ch} size={p.size} c={RAINBOW[(i + ph) % RAINBOW.length]} display={p.display !== false} ow={0.3} />}
        </UiEntity>
      ))}
    </UiEntity>
  )
}

/**
 * One solid colour with a faked outline: Label has no outline in this SDK version, so the same text is
 * stacked several times at small offsets in the shadow colour behind the main label.
 */
const Solid = (p: { text: string; size: number; c?: Color4; shadow?: Color4; w?: number; display?: boolean; off?: number }) => {
  const w = p.w ?? 720
  const h = Math.round(p.size * 1.3)
  const o = p.off ?? 2
  const font = p.display === false ? BODY : DISPLAY
  const layer = (dx: number, dy: number, c: Color4, key: string) => (
    <UiEntity key={key} uiTransform={{ positionType: 'absolute', position: { left: dx, top: dy }, width: w, height: h }}>
      <Label value={p.text} fontSize={p.size} color={c} fontSrc={font} textAlign="middle-center" uiTransform={{ width: w, height: h }} />
    </UiEntity>
  )
  const sh = p.shadow ?? SHADOW
  return (
    <UiEntity uiTransform={{ width: w, height: h }}>
      {layer(-o, 0, sh, 'l')}
      {layer(o, 0, sh, 'r')}
      {layer(0, -o, sh, 'u')}
      {layer(0, o, sh, 'd')}
      {layer(o + 1, o + 2, sh, 's')}
      {layer(0, 0, p.c ?? BRONZE, 'm')}
    </UiEntity>
  )
}

const slices = { top: 0.2, bottom: 0.2, left: 0.2, right: 0.2 }
const Panel = (p: { key?: any; w: any; h?: any; children?: any; hi?: boolean; pos?: any; pad?: number; col?: 'row' | 'column'; align?: any; just?: any; onClick?: () => void; margin?: any }) => (
  <UiEntity
    uiTransform={{
      width: p.w, height: p.h, flexDirection: p.col || 'column', alignItems: p.align || 'center', justifyContent: p.just || 'flex-start',
      padding: p.pad ?? 12, positionType: p.pos ? 'absolute' : 'relative', position: p.pos, margin: p.margin
    }}
    uiBackground={{ texture: { src: UI + (p.hi ? 'panel_hi.png' : 'panel.png') }, textureMode: 'nine-slices', textureSlices: slices }}
    onMouseDown={p.onClick}
  >
    {p.children}
  </UiEntity>
)

const Bar = (p: { w: number; h: number; v: number; c: Color4; bg?: Color4 }) => (
  <UiEntity uiTransform={{ width: p.w, height: p.h }} uiBackground={{ color: p.bg || col(0, 0, 0, 0.65) }}>
    <UiEntity uiTransform={{ width: Math.max(0, Math.min(1, p.v)) * p.w, height: p.h }} uiBackground={{ color: p.c }} />
  </UiEntity>
)

const Icon = (p: { name: string; size: number; dim?: boolean }) => (
  <UiEntity
    uiTransform={{ width: p.size, height: p.size }}
    uiBackground={{ texture: { src: UI + 'icon_' + p.name + '.png' }, textureMode: 'stretch', color: p.dim ? col(120, 120, 120, 0.85) : Color4.White() }}
  />
)

const fmt = (t: number) => `${Math.floor(t / 60)}:${Math.floor(t % 60) < 10 ? '0' : ''}${Math.floor(t % 60)}`
const num = (n: number) => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
const rankCol = (r: string) => (r === 'S' ? GOLD : r === 'A' ? col(190, 150, 255) : r === 'B' ? col(90, 220, 220) : col(210, 210, 220))

// ------------------------------------------------------------------------------------------------
// HUD
// ------------------------------------------------------------------------------------------------
function Seals() {
  const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('')
  const ringOf = (i: number) => (i < 5 ? 0 : i < 10 ? 1 : i < 14 ? 2 : i < 18 ? 3 : i < 22 ? 4 : i < 25 ? 5 : 6)
  return (
    <UiEntity uiTransform={{ width: 13 * 28, height: 56, flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'center' }}>
      {letters.map((L, i) => {
        const done = S.killed[L]
        const c = RING_COL[ringOf(i)]
        return (
          <UiEntity
            key={L}
            uiTransform={{ width: 26, height: 26, margin: 1 }}
            uiBackground={{ color: done ? c : col(255, 255, 255, 0.07) }}
          >
            <Txt v={L} size={16} c={done ? INK : col(c.r * 255, c.g * 255, c.b * 255, 0.75)} ow={done ? 0 : 0.1} w={26} h={26} />
          </UiEntity>
        )
      })}
    </UiEntity>
  )
}

function Radar() {
  const R = 64
  const pt = Transform.getOrNull(engine.PlayerEntity)
  const px = pt ? pt.position.x : CX
  const pz = pt ? pt.position.z : CZ
  const sc = R / (SIZE / 2) // metres -> px: the radar edge is the parcel edge
  const dot = (x: number, z: number, size: number, c: Color4, key: string) => (
    <UiEntity
      key={key}
      uiTransform={{ positionType: 'absolute', width: size, height: size, position: { left: R + (x - CX) * sc - size / 2, top: R - (z - CZ) * sc - size / 2 } }}
      uiBackground={{ color: c }}
    />
  )
  const ms = livingMonsters()
  return (
    <Panel w={R * 2 + 24} h={R * 2 + 24} pos={{ left: 10, top: 190 }} pad={12}>
      <UiEntity uiTransform={{ width: R * 2, height: R * 2 }}>
        {WALL_R.map((w) => w / (SIZE / 2)).map((k, i) => (
          <UiEntity
            key={'r' + i}
            uiTransform={{ positionType: 'absolute', width: R * 2 * k, height: R * 2 * k, position: { left: R * (1 - k), top: R * (1 - k) } }}
            uiBackground={{ color: col(255, 255, 255, 0.05) }}
          />
        ))}
        {GATES.map((g, i) => dot(g.x, g.z, 6, col(255, 214, 110, 0.8), 'g' + i))}
        {S.bossActive && dot(CX, CZ, 16, col(190, 60, 255), 'boss')}
        {ms.filter((m) => !m.def.dummy).map((m, i) => dot(m.x, m.z, m.def.mini ? 5 : 8, RING_COL[Math.min(m.ring, 5)], 'm' + i))}
        {dot(px, pz, 9, col(255, 255, 255), 'me')}
      </UiEntity>
    </Panel>
  )
}

function Hud() {
  const ring = S.group >= 0 && S.group < 6 ? S.group : S.group === 6 ? 6 : -1
  const ringName = ring >= 0 && ring < 6 ? `RING ${RING_NAMES[ring]} · ${RING_TITLES[ring].toUpperCase()}` : ring === 6 ? 'THE CORE · KAALCHAKRA' : ''
  const lh = S.lastHit
  const showTarget = lh.t > 0 && !S.bossActive
  const portrait = (L: string) => (L === 'Z' ? UI + 'icon_amrit.png' : UI + 'portraits/' + L + '.jpg')
  const cdFrac = (cd: number, max: number) => (cd > 0 ? Math.min(1, cd / max) : 0)
  const burstMax = 5 * STAT.burstCdMul
  const conchMax = 14 * STAT.conchCdMul
  return (
    <UiEntity uiTransform={{ width: '100%', height: '100%', positionType: 'absolute' }}>
      {/* ring + seals */}
      <Panel w={400} pos={{ top: 6, left: '50%' }} margin={{ left: -200 }} pad={8}>
        <Solid text={ringName} size={21} c={GOLD} w={380} off={1} />
        <Seals />
        {S.phase !== 'tutorial' && (
          <UiEntity uiTransform={{ flexDirection: 'row', margin: { top: 2 } }}>
            {SEAL_WORD.map((L, i) => (
              <UiEntity key={'w' + i} uiTransform={{ width: 22, height: 22, margin: { left: i === 2 ? 10 : 1, right: 1 } }}>
                <Txt v={L} size={19} c={i < S.sealWord ? GOLD : col(120, 90, 60, 0.7)} display w={22} h={22} />
              </UiEntity>
            ))}
            <Txt v="  seal word" size={13} c={MUTED} />
          </UiEntity>
        )}
        {ring >= 0 && ring < 6 && <Txt v={`GUARDIANS LEFT  ${S.groupAlive}`} size={15} c={CREAM} />}
      </Panel>

      {/* target / boss */}
      {S.bossActive && (
        <Panel w={470} pos={{ top: 128, left: '50%' }} margin={{ left: -235 }} pad={8}>
          <Solid text={`${BOSS.name}   ·   PHASE ${S.bossPhase}/3`} size={21} c={GOLD} w={440} off={1} />
          <Bar w={440} h={16} v={S.bossHp / S.bossMax} c={col(190, 70, 255)} />
        </Panel>
      )}
      {showTarget && (
        <Panel w={340} h={92} pos={{ top: 128, left: '50%' }} margin={{ left: -170 }} pad={8} col="row" align="center">
          {lh.letter !== '' && (
            <UiEntity uiTransform={{ width: 64, height: 64, margin: { right: 10 } }} uiBackground={{ texture: { src: portrait(lh.letter) }, textureMode: 'stretch' }} />
          )}
          <UiEntity uiTransform={{ flexDirection: 'column', alignItems: 'flex-start' }}>
            <Txt v={lh.name} size={20} c={GOLD} display ow={0.22} />
            <Txt v={lh.title} size={14} c={MUTED} />
            <Bar w={230} h={10} v={lh.hp / lh.max} c={col(255, 70, 80)} />
          </UiEntity>
        </Panel>
      )}

      {/* score / level / timer */}
      <Panel w={230} pos={{ top: 6, right: 8 }} pad={10}>
        <Txt v={S.hard ? 'KAAL MODE' : 'SCORE'} size={13} c={S.hard ? col(255, 90, 90) : MUTED} />
        <Txt v={num(S.score)} size={34} c={GOLD} display ow={0.3} />
        <UiEntity uiTransform={{ flexDirection: 'row', alignItems: 'center', margin: { top: 2 } }}>
          <Txt v={`LV ${S.level}`} size={18} c={col(120, 235, 160)} display />
          <UiEntity uiTransform={{ margin: { left: 8 } }}>
            <Bar w={130} h={9} v={S.xp / S.xpNeed} c={col(110, 230, 150)} />
          </UiEntity>
        </UiEntity>
        <Txt v={`${fmt(S.time)}    FALLS ${S.deaths}`} size={15} c={CREAM} />
        {S.combo > 1 && (
          <UiEntity uiTransform={{ flexDirection: 'column', alignItems: 'center', margin: { top: 4 } }}>
            <Rainbow text={`COMBO x${S.combo}`} size={22} />
            <Bar w={150} h={6} v={S.comboT / 4.5} c={RAINBOW[phase() % 7]} />
            <Txt v={`score x${comboMult().toFixed(2)}`} size={12} c={MUTED} />
          </UiEntity>
        )}
      </Panel>

      {/* radar */}
      {(S.phase === 'fight' || S.phase === 'boss') && <Radar />}

      {/* score popups */}
      <UiEntity uiTransform={{ positionType: 'absolute', position: { left: '56%', top: '34%' }, flexDirection: 'column' }}>
        {S.floaters.map((f, i) => (
          <UiEntity key={i} uiTransform={{ margin: { bottom: 2 }, opacity: Math.min(1, f.t * 1.4) }}>
            <Txt v={f.text} size={f.col === 3 ? 24 : 22} c={f.col === 2 ? RAINBOW[(phase() + i) % 7] : f.col === 3 ? col(120, 255, 190) : GOLD} display ow={0.3} />
          </UiEntity>
        ))}
      </UiEntity>

      {/* power-up chips */}
      <UiEntity uiTransform={{ positionType: 'absolute', position: { bottom: 128, left: '50%' }, margin: { left: -150 }, flexDirection: 'row', width: 300, justifyContent: 'center' }}>
        {S.vajra > 0 && <Chip name="vajra" t={S.vajra} c={col(255, 230, 90)} />}
        {S.kavacha > 0 && <Chip name="kavacha" t={S.kavacha} c={col(90, 255, 180)} />}
        {S.surya > 0 && <Chip name="surya" t={S.surya} c={col(255, 150, 80)} />}
      </UiEntity>

      {/* prana + abilities */}
      <UiEntity uiTransform={{ positionType: 'absolute', position: { bottom: 14, left: '50%' }, margin: { left: -230 }, width: 460, flexDirection: 'column', alignItems: 'center' }}>
        <UiEntity uiTransform={{ margin: { bottom: 4 } }}>
          <Txt v={`PRANA   ${Math.max(0, Math.ceil(S.hp))} / ${S.maxHp}`} size={18} c={S.hp / S.maxHp > 0.35 ? CREAM : col(255, 120, 120)} display ow={0.25} />
        </UiEntity>
        <Bar w={340} h={16} v={S.hp / S.maxHp} c={S.kavacha > 0 ? col(90, 255, 180) : S.hp / S.maxHp > 0.35 ? col(255, 170, 50) : col(240, 50, 60)} />
        <UiEntity uiTransform={{ flexDirection: 'row', margin: { top: 8 } }}>
          <WeaponSlot />
          <Ability name="burst" label="E  CHAKRA BURST" cd={S.burstCd} frac={cdFrac(S.burstCd, burstMax)} />
          <Ability name="conch" label="F  SHANKHNAAD" cd={S.conchCd} frac={cdFrac(S.conchCd, conchMax)} />
        </UiEntity>
      </UiEntity>

      {/* toast */}
      {S.toastT > 0 && (
        <UiEntity uiTransform={{ positionType: 'absolute', position: { top: '24%', left: '50%' }, width: 760, margin: { left: -380 }, flexDirection: 'column', alignItems: 'center', opacity: Math.min(1, S.toastT * 1.5) }}>
          <Solid text={S.toast} size={38} c={GOLD} w={760} />
          <Txt v={S.toastSub} size={20} c={CREAM} />
        </UiEntity>
      )}

      {/* help */}
      {S.helpT > 0 && S.phase === 'fight' && (
        <Panel w={620} pos={{ bottom: 150, left: '50%' }} margin={{ left: -310 }} pad={8}>
          <Txt v="CLICK an asura to strike · E Chakra Burst · F Shankhnaad · shoot the PULSING Sanskrit letters for a blessing" size={16} />
        </Panel>
      )}

      {S.boonOpen && <Boons />}
    </UiEntity>
  )
}

const Chip = (p: { name: string; t: number; c: Color4 }) => (
  <UiEntity uiTransform={{ flexDirection: 'row', alignItems: 'center', margin: { left: 6, right: 6 } }}>
    <Icon name={p.name} size={34} />
    <Txt v={`${Math.ceil(p.t)}s`} size={20} c={p.c} display />
  </UiEntity>
)

const Ability = (p: { name: string; label: string; cd: number; frac: number }) => (
  <UiEntity uiTransform={{ flexDirection: 'row', alignItems: 'center', margin: { left: 10, right: 10 } }}>
    <UiEntity uiTransform={{ width: 52, height: 52 }}>
      <Icon name={p.name} size={52} dim={p.cd > 0} />
      {p.cd > 0 && (
        <UiEntity uiTransform={{ positionType: 'absolute', width: 52, height: 52 * p.frac, position: { top: 0, left: 0 } }} uiBackground={{ color: col(0, 0, 0, 0.55) }} />
      )}
    </UiEntity>
    <UiEntity uiTransform={{ flexDirection: 'column', margin: { left: 8 }, alignItems: 'flex-start' }}>
      <Txt v={p.label} size={15} c={CREAM} />
      <Txt v={p.cd > 0 ? `${Math.ceil(p.cd)}s` : 'READY'} size={15} c={p.cd > 0 ? GOLD : col(110, 255, 160)} />
    </UiEntity>
  </UiEntity>
)

function Boons() {
  return (
    <UiEntity uiTransform={{ positionType: 'absolute', position: { top: '34%', left: '50%' }, width: 760, margin: { left: -380 }, flexDirection: 'column', alignItems: 'center' }}>
      <Rainbow text="CHOOSE YOUR BOON" size={30} shift={2} />
      <UiEntity uiTransform={{ flexDirection: 'row', margin: { top: 4 } }}>
        {S.boonChoices.map((id, i) => {
          const b = boonById(id)
          return (
            <Panel key={id} w={228} h={200} hi pad={10} margin={{ left: 6, right: 6 }} onClick={() => chooseBoon(i)}>
              <Icon name={b.icon} size={64} />
              <Txt v={b.name} size={20} c={GOLD} display ow={0.22} />
              <Txt v={b.desc} size={15} w={200} h={52} wrap />
              <Txt v={`[ ${i + 1} ]  or tap`} size={15} c={HEAD_HI} />
            </Panel>
          )
        })}
      </UiEntity>
    </UiEntity>
  )
}

// ------------------------------------------------------------------------------------------------
// screens
// ------------------------------------------------------------------------------------------------
const Btn = (p: { label: string; key_: string; onClick: () => void; w?: number; hi?: boolean; disabled?: string }) =>
  p.disabled ? (
    <UiEntity
      uiTransform={{ width: p.w || 300, height: 56, margin: { top: 6 }, flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}
      uiBackground={{ texture: { src: UI + 'panel.png' }, textureMode: 'nine-slices', textureSlices: slices, color: col(120, 110, 100, 0.75) }}
      onMouseDown={p.onClick}
    >
      <Txt v={`[ ${p.key_} ]   ${p.label}`} size={19} c={col(150, 140, 125)} display />
      <Txt v={p.disabled} size={14} c={col(230, 170, 110)} />
    </UiEntity>
  ) : (
    <Panel w={p.w || 300} h={56} hi={p.hi} pad={6} just="center" onClick={p.onClick} margin={{ top: 6 }}>
      <Txt v={`[ ${p.key_} ]   ${p.label}`} size={22} c={p.hi ? HEAD_HI : GOLD} display ow={0.25} />
    </Panel>
  )

const noWeapon = () => (S.weapon ? undefined : 'Pick a weapon first')

/** chosen weapon slot shown beside the abilities */
function WeaponSlot() {
  const w = weaponById(S.weapon)
  if (!w) return null
  return (
    <UiEntity uiTransform={{ flexDirection: 'row', alignItems: 'center', margin: { left: 10, right: 10 } }}>
      <Icon name={'w_' + w.id} size={52} dim={S.astraCd > 0} />
      <UiEntity uiTransform={{ flexDirection: 'column', margin: { left: 8 }, alignItems: 'flex-start' }}>
        <Txt v={`CLICK  ${w.name.toUpperCase()}`} size={15} c={CREAM} />
        <Txt v={S.mantra > 0 ? `MANTRA +25%  ${Math.ceil(S.mantra)}s` : `range ${w.range} m`} size={15} c={S.mantra > 0 ? col(255, 220, 120) : col(200, 180, 150)} />
      </UiEntity>
    </UiEntity>
  )
}

/** "press E" prompt next to a pedestal, before the battle */
function ArmouryPrompt() {
  const w = nearbyWeapon()
  if (!w) {
    if (S.weapon) return null
    return (
      <Panel w={560} pos={{ bottom: 40, left: '50%' }} margin={{ left: -280 }} pad={8}>
        <Txt v="THE ARMOURY · walk to a glowing pedestal and take a weapon before the battle" size={17} c={GOLD} />
      </Panel>
    )
  }
  const mine = S.weapon === w.id
  return (
    <Panel w={560} pos={{ bottom: 40, left: '50%' }} margin={{ left: -280 }} pad={8}>
      <Txt v={mine ? `${w.name.toUpperCase()} · in your hands` : `[ E ] or click  ·  TAKE THE ${w.name.toUpperCase()}`} size={22} c={GOLD} display ow={0.25} />
      <Txt v={w.desc} size={16} c={CREAM} />
    </Panel>
  )
}

function Title() {
  return (
    <UiEntity uiTransform={{ positionType: 'absolute', position: { top: '8%', left: '50%' }, width: 720, margin: { left: -360 }, flexDirection: 'column', alignItems: 'center' }}>
      <Solid text="CHAKRAVYUH" size={90} off={3} />
      <Solid text="चक्रव्यूह" size={56} off={2} />
      <Solid text="THE FINAL BOSS" size={28} c={GOLD} />
      <Txt v="26 living letters · 25 asuras · one Lord of Time" size={19} c={MUTED} />
      {S.hard && <Txt v="KAAL MODE — everything is stronger, score x1.5" size={20} c={col(255, 100, 100)} display />}
      <UiEntity uiTransform={{ margin: { top: 14 }, flexDirection: 'column', alignItems: 'center' }}>
        <Btn label={S.hard ? 'ENTER KAAL MODE' : 'BEGIN BATTLE'} key_="1" onClick={startBattle} disabled={noWeapon()} />
        <Btn label="TUTORIAL" key_="2" onClick={openTutorial} hi />
        <Btn label="LEADERBOARD" key_="3" onClick={toggleBoard} hi />
      </UiEntity>
    </UiEntity>
  )
}

const TUT: Array<{ title: string; lines: string[]; icons?: string[] }> = [
  { title: 'WELCOME, WARRIOR', lines: ['Abhimanyu entered the Chakravyuh and never came out.', 'Six rings of living letters guard its heart. Defeat the 25 asura guardians (A to Y), break every seal, then face Kaalchakra, Lord of Time (Z · ॐ).', 'This is a short, fierce fight: about 6 to 10 minutes.'] },
  { title: 'MOVE & STRIKE', lines: ['WASD to move · mouse to look · SPACE to jump. The walls are too tall to jump or glide over: every ring is entered through its gate.', 'THE ARMOURY: beside the entrance stand four glowing pedestals. Walk up and press E (or click) to take a weapon. The battle cannot begin without one, and Kaal Mode remembers your choice.', 'DHANUSH bow: fast, light, longest range · GADA mace: slow, heavy, splash · TRISHUL: pierces a line of foes · SUDARSHAN CHAKRA: bounces between foes.', 'CLICK (or TAP) an asura to strike. Try it on the Training Dhenuka in the yard to your right: he is harmless and comes back.'], icons: ['w_dhanush', 'w_gada', 'w_trishul', 'w_chakra'] },
  { title: 'YOUR POWERS', lines: ['E  ·  CHAKRA BURST: a heavy blast around you that also wipes enemy shots. Ready every 5s.', 'F  ·  SHANKHNAAD: the conch freezes every foe nearby for a few seconds. Ready every 14s.', 'On touch screens use the E and F buttons.'], icons: ['burst', 'conch'] },
  { title: 'THE SIX RINGS', lines: ['Each ring is sealed. Kill every guardian to break the seal, pick a boon, then walk through the opened gate. Halfway through a fight, REINFORCEMENTS burst from the walls.', 'LIVING LETTERS: every English letter on the walls belongs to the guardian of that letter. Slay it and all its letters, and the Sanskrit letter beside each one, stop moving and glow gold.', 'BEEJ MANTRA: in every ring three Sanskrit letters on the inner wall pulse brightly. Strike one with your weapon for a blessing: +25% damage, an Amrit, or an instant Shankh.', 'The six seals spell OM KAAL. Free them all and the word assembles over the core as the last gate opens. Red patches on the floor are attacks: move out!'] },
  { title: 'POWER & GLORY', lines: ['Kills give SCORE and XP. Chain kills quickly for a COMBO multiplier. Levels give permanent strength.', 'Break a seal to choose a BOON with keys 1, 2, 3 or by tapping a card. A ring without a single hit earns a PERFECT bonus.', 'Pickups: AMRIT heals · VAJRA double damage · KAVACHA shield · SURYA rapid fire.'], icons: ['amrit', 'vajra', 'kavacha', 'surya'] },
  { title: 'THE FINAL BOSS', lines: ['Kaalchakra fights in three phases: spiral volleys, slam zones with summoned Kaaldoots, and finally a closing circle of fire.', 'Burst clears his volleys. Conch buys you time. Stay inside the circle.', 'Win to earn a RANK, a place on the leaderboard and Kaal Mode, a harder run that lets you keep every boon.'] },
  { title: 'THE GUARDIANS', lines: [] }
]

function Tutorial() {
  const pg = TUT[S.tutPage]
  const last = S.tutPage === TUT_PAGES - 1
  return (
    <UiEntity uiTransform={{ positionType: 'absolute', position: { top: '6%', left: '50%' }, width: 700, margin: { left: -350 }, flexDirection: 'column', alignItems: 'center' }}>
      <Panel w={700} pad={16}>
        <Txt v={`TUTORIAL  ${S.tutPage + 1} / ${TUT_PAGES}`} size={15} c={MUTED} />
        <Solid text={pg.title} size={36} w={660} />
        {pg.icons && (
          <UiEntity uiTransform={{ flexDirection: 'row', margin: { top: 4, bottom: 4 } }}>
            {pg.icons.map((n) => (
              <UiEntity key={n} uiTransform={{ margin: { left: 8, right: 8 } }}>
                <Icon name={n} size={56} />
              </UiEntity>
            ))}
          </UiEntity>
        )}
        {pg.lines.map((l, i) => (
          <UiEntity key={i} uiTransform={{ margin: { top: 6 } }}>
            <Txt v={l} size={19} w={650} h={Math.max(1, Math.ceil(l.length / 66)) * 25 + 3} wrap />
          </UiEntity>
        ))}
        {last && (
          <UiEntity uiTransform={{ width: 600, height: 548, margin: { top: 6 } }} uiBackground={{ texture: { src: UI + 'roster.jpg' }, textureMode: 'stretch' }} />
        )}
        <UiEntity uiTransform={{ flexDirection: 'row', margin: { top: 10 } }}>
          <Btn label={S.tutPage === 0 ? 'MENU' : 'BACK'} key_="2" onClick={tutBack} w={200} hi />
          <UiEntity uiTransform={{ width: 20 }} />
          <Btn label={last ? 'BEGIN BATTLE' : 'NEXT'} key_="1" onClick={tutNext} w={last ? 280 : 200} disabled={last ? noWeapon() : undefined} />
        </UiEntity>
      </Panel>
    </UiEntity>
  )
}

function Board() {
  const me = myBest
  return (
    <UiEntity uiTransform={{ positionType: 'absolute', position: { top: '10%', left: '50%' }, width: 620, margin: { left: -310 } }}>
      <Panel w={620} pad={16}>
        <Solid text="LEADERBOARD" size={36} w={580} />
        <Txt v="live scores of warriors in this scene · legends are mythic bots" size={14} c={MUTED} />
        <UiEntity uiTransform={{ flexDirection: 'column', margin: { top: 8 } }}>
          {board.slice(0, 10).map((e, i) => {
            const mine = !!me && e.name === me.name && e.score === me.score
            return (
              <UiEntity key={i} uiTransform={{ flexDirection: 'row', width: 580, height: 30, alignItems: 'center' }} uiBackground={{ color: mine ? col(226, 182, 96, 0.2) : i % 2 ? col(255, 255, 255, 0.04) : col(0, 0, 0, 0) }}>
                <Txt v={`${i + 1}`} size={19} c={GOLD} w={40} h={30} display />
                <Txt v={e.name + (e.hard ? '  [KAAL]' : '')} size={19} c={e.legend ? MUTED : CREAM} w={290} h={30} align="middle-left" />
                <Txt v={num(e.score)} size={20} c={GOLD} w={110} h={30} align="middle-right" display />
                <Txt v={fmt(e.time)} size={16} c={MUTED} w={70} h={30} />
                <Txt v={e.rank} size={20} c={rankCol(e.rank)} w={40} h={30} display />
              </UiEntity>
            )
          })}
        </UiEntity>
        <Btn label="CLOSE" key_="3" onClick={toggleBoard} w={220} hi />
      </Panel>
    </UiEntity>
  )
}

function Victory() {
  const b = S.bonus
  const rows: Array<[string, number]> = [
    ['Kills & combos', S.score], ['Speed bonus', b.time], ['Prana left', b.hp], ['Flawless (no falls)', b.flawless],
    ['Best combo x' + S.bestCombo, b.combo], ['Perfect rings x' + S.perfectRings, b.perfect], ['Falls x' + S.deaths, b.falls]
  ]
  const rank = board.findIndex((e) => e.score === S.finalScore && !e.legend) + 1
  return (
    <UiEntity uiTransform={{ positionType: 'absolute', position: { top: '5%', left: '50%' }, width: 640, margin: { left: -320 } }}>
      <Panel w={640} pad={16}>
        <Rainbow text="VICTORY" size={56} />
        <Txt v="The Chakravyuh is broken. All 26 seals are free." size={19} c={CREAM} />
        <UiEntity uiTransform={{ flexDirection: 'row', alignItems: 'center', margin: { top: 6 } }}>
          <Txt v={S.rankLetter} size={84} c={rankCol(S.rankLetter)} display ow={0.4} />
          <UiEntity uiTransform={{ flexDirection: 'column', margin: { left: 16 }, alignItems: 'flex-start' }}>
            <Txt v={S.rankTitle.toUpperCase()} size={26} c={rankCol(S.rankLetter)} display ow={0.3} />
            <Txt v={`TIME ${fmt(S.finalTime)}   LEVEL ${S.level}`} size={17} />
            {S.newBest && <Txt v="NEW PERSONAL BEST!" size={17} c={col(120, 255, 190)} display />}
            {rank > 0 && <Txt v={`Leaderboard place #${rank}`} size={17} c={GOLD} />}
          </UiEntity>
        </UiEntity>
        <UiEntity uiTransform={{ flexDirection: 'column', margin: { top: 6 }, width: 420 }}>
          {rows.map(([k, v], i) => (
            <UiEntity key={i} uiTransform={{ flexDirection: 'row', justifyContent: 'space-between', width: 420, height: 24 }}>
              <Txt v={k} size={17} align="middle-left" />
              <Txt v={(v >= 0 ? '+' : '') + num(v)} size={17} c={v >= 0 ? GOLD : col(255, 120, 120)} align="middle-right" />
            </UiEntity>
          ))}
        </UiEntity>
        <Txt v={`FINAL SCORE  ${num(S.finalScore)}`} size={32} c={GOLD} display ow={0.3} />
        <Txt v="REWARD UNLOCKED: Kaal Mode, a harder run where you keep every boon and level." size={16} c={col(255, 190, 150)} />
        <Btn label="PLAY AGAIN" key_="1" onClick={playAgain} />
        <Btn label="KAAL MODE (keep boons)" key_="2" onClick={kaalMode} w={380} hi />
        <Btn label="LEADERBOARD" key_="3" onClick={toggleBoard} w={300} hi />
      </Panel>
    </UiEntity>
  )
}

// ------------------------------------------------------------------------------------------------
export function uiComponent() {
  const hurt = S.hurtFlash > 0 ? Math.min(0.5, S.hurtFlash * 0.7) : 0
  const edge = (c: Color4, a: number) => (
    <UiEntity uiTransform={{ width: '100%', height: '100%', positionType: 'absolute' }} uiBackground={{ texture: { src: UI + 'vignette.png' }, textureMode: 'stretch', color: Color4.create(c.r, c.g, c.b, a) }} />
  )
  return (
    <UiEntity uiTransform={{ width: '100%', height: '100%', positionType: 'absolute' }}>
      {edge(Color4.create(0.45, 0.16, 0.08, 1), 0.7)}
      {hurt > 0 && edge(Color4.create(1, 0.05, 0.05, 1), Math.min(1, hurt * 2.4))}
      {S.kavacha > 0 && edge(Color4.create(0.2, 1, 0.6, 1), 0.55)}
      {S.vajra > 0 && edge(Color4.create(1, 0.85, 0.2, 1), 0.45)}
      {(S.phase === 'fight' || S.phase === 'boss') && <Hud />}
      {S.phase === 'tutorial' && !S.boardOpen && <Hud />}
      {S.phase === 'title' && !S.boardOpen && <Title />}
      {(S.phase === 'title' || S.phase === 'tutorial') && !S.boardOpen && <ArmouryPrompt />}
      {S.phase === 'tutorial' && <Tutorial />}
      {S.phase === 'victory' && !S.boardOpen && <Victory />}
      {S.phase === 'victory' && <Score />}
      {S.boardOpen && <Board />}
    </UiEntity>
  )
}

// small always-visible score strip on the victory screen is part of Victory; keep component for layout symmetry
function Score() {
  return null
}
