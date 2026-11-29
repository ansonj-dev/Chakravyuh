import ReactEcs, { Button, Label, UiEntity } from '@dcl/sdk/react-ecs'
import { Color4 } from '@dcl/sdk/math'
import { BOSS, KAALDOOT, MON_BY_LETTER, PLAYER, RING_NAMES, RING_TITLES } from './config'
import { resetGame } from './game'
import { S } from './state'

const GOLD = Color4.create(1, 0.82, 0.35, 1)
const WHITE = Color4.White()
const DIM = Color4.create(0, 0, 0, 0.55)
const LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('')
void KAALDOOT

const fmt = (t: number) => {
  const m = Math.floor(t / 60)
  const s = Math.floor(t % 60)
  return `${m}:${s < 10 ? '0' : ''}${s}`
}

const Bar = (p: { w: number; h: number; v: number; col: Color4 }) => (
  <UiEntity uiTransform={{ width: p.w, height: p.h }} uiBackground={{ color: Color4.create(0, 0, 0, 0.7) }}>
    <UiEntity
      uiTransform={{ width: Math.max(0, Math.min(1, p.v)) * p.w, height: p.h }}
      uiBackground={{ color: p.col }}
    />
  </UiEntity>
)

const Cool = (p: { key_: string; name: string; cd: number; max: number }) => (
  <UiEntity
    uiTransform={{ width: 150, height: 44, margin: { right: 8 }, flexDirection: 'column', justifyContent: 'center' }}
    uiBackground={{ color: p.cd > 0 ? Color4.create(0.25, 0.1, 0.1, 0.75) : Color4.create(0.1, 0.35, 0.15, 0.8) }}
  >
    <Label value={`[${p.key_}] ${p.name}`} fontSize={13} color={WHITE} textAlign="middle-center" />
    <Label value={p.cd > 0 ? `${Math.ceil(p.cd)}s` : 'READY'} fontSize={12} color={p.cd > 0 ? GOLD : Color4.Green()} textAlign="middle-center" />
  </UiEntity>
)

function Seals() {
  return (
    <UiEntity uiTransform={{ width: 520, height: 46, flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'center' }}>
      {LETTERS.map((L) => (
        <UiEntity
          key={L}
          uiTransform={{ width: 19, height: 21, margin: 1 }}
          uiBackground={{
            color: S.killed[L] ? Color4.create(0.9, 0.7, 0.2, 0.95) : Color4.create(0.1, 0.05, 0.1, 0.7)
          }}
        >
          <Label value={L} fontSize={12} color={S.killed[L] ? Color4.Black() : Color4.create(1, 1, 1, 0.45)} textAlign="middle-center" />
        </UiEntity>
      ))}
    </UiEntity>
  )
}

export function uiComponent() {
  const ringName = S.group >= 0 && S.group < 6 ? `RING ${RING_NAMES[S.group]} · ${RING_TITLES[S.group]}` : S.group === 6 ? 'THE CORE · Z' : ''
  const lh = S.lastHit
  const showTarget = lh.t > 0 && !S.bossActive
  return (
    <UiEntity uiTransform={{ width: '100%', height: '100%', positionType: 'absolute' }}>
      {/* hurt flash */}
      {S.hurtFlash > 0 && (
        <UiEntity
          uiTransform={{ width: '100%', height: '100%', positionType: 'absolute' }}
          uiBackground={{ color: Color4.create(0.9, 0, 0, Math.min(0.4, S.hurtFlash * 0.5)) }}
        />
      )}

      {/* top-centre: seals + ring */}
      {S.phase !== 'title' && S.phase !== 'victory' && (
        <UiEntity
          uiTransform={{ positionType: 'absolute', position: { top: 8, left: '50%' }, width: 540, margin: { left: -270 }, flexDirection: 'column', alignItems: 'center' }}
          uiBackground={{ color: DIM }}
        >
          <Label value={ringName} fontSize={16} color={GOLD} textAlign="middle-center" />
          <Seals />
          {S.group >= 0 && S.group < 6 && (
            <Label value={`Guardians left: ${S.groupAlive}`} fontSize={13} color={WHITE} textAlign="middle-center" />
          )}
        </UiEntity>
      )}

      {/* top-right: timer + deaths */}
      {S.phase !== 'title' && (
        <UiEntity
          uiTransform={{ positionType: 'absolute', position: { top: 8, right: 12 }, width: 130, height: 52, flexDirection: 'column' }}
          uiBackground={{ color: DIM }}
        >
          <Label value={fmt(S.phase === 'victory' ? S.finalTime : S.time)} fontSize={22} color={WHITE} textAlign="middle-center" />
          <Label value={`Falls: ${S.deaths}`} fontSize={12} color={GOLD} textAlign="middle-center" />
        </UiEntity>
      )}

      {/* bottom-centre: HP + abilities */}
      {S.phase !== 'title' && S.phase !== 'victory' && (
        <UiEntity
          uiTransform={{ positionType: 'absolute', position: { bottom: 18, left: '50%' }, width: 420, margin: { left: -210 }, flexDirection: 'column', alignItems: 'center' }}
        >
          <Label value={`PRANA  ${Math.max(0, Math.ceil(S.hp))} / ${S.maxHp}`} fontSize={14} color={WHITE} textAlign="middle-center" />
          <Bar w={300} h={14} v={S.hp / S.maxHp} col={S.hp / S.maxHp > 0.35 ? Color4.create(0.95, 0.65, 0.15, 1) : Color4.create(0.95, 0.15, 0.1, 1)} />
          <UiEntity uiTransform={{ flexDirection: 'row', margin: { top: 8 } }}>
            <Cool key_="E" name="Chakra Burst" cd={S.burstCd} max={PLAYER.burstCd} />
            <Cool key_="F" name="Shankhnaad" cd={S.conchCd} max={PLAYER.conchCd} />
          </UiEntity>
        </UiEntity>
      )}

      {/* target / boss bar */}
      {S.bossActive && (
        <UiEntity
          uiTransform={{ positionType: 'absolute', position: { top: 98, left: '50%' }, width: 480, margin: { left: -240 }, flexDirection: 'column', alignItems: 'center' }}
          uiBackground={{ color: DIM }}
        >
          <Label value={`${BOSS.name} — ${BOSS.title}   ·  Phase ${S.bossPhase}/3`} fontSize={15} color={GOLD} textAlign="middle-center" />
          <Bar w={460} h={16} v={S.bossHp / S.bossMax} col={Color4.create(0.7, 0.1, 0.9, 1)} />
        </UiEntity>
      )}
      {showTarget && (
        <UiEntity
          uiTransform={{ positionType: 'absolute', position: { top: 98, left: '50%' }, width: 320, margin: { left: -160 }, flexDirection: 'column', alignItems: 'center' }}
          uiBackground={{ color: DIM }}
        >
          <Label value={`${lh.name}`} fontSize={15} color={GOLD} textAlign="middle-center" />
          <Label value={lh.title} fontSize={11} color={WHITE} textAlign="middle-center" />
          <Bar w={300} h={10} v={lh.hp / lh.max} col={Color4.create(0.9, 0.15, 0.15, 1)} />
        </UiEntity>
      )}

      {/* toast */}
      {S.toastT > 0 && (
        <UiEntity
          uiTransform={{ positionType: 'absolute', position: { top: '28%', left: '50%' }, width: 640, margin: { left: -320 }, flexDirection: 'column', alignItems: 'center' }}
        >
          <Label value={S.toast} fontSize={34} color={GOLD} textAlign="middle-center" />
          <Label value={S.toastSub} fontSize={17} color={WHITE} textAlign="middle-center" />
        </UiEntity>
      )}

      {/* help */}
      {S.helpT > 0 && S.phase === 'fight' && (
        <UiEntity
          uiTransform={{ positionType: 'absolute', position: { bottom: 130, left: '50%' }, width: 560, margin: { left: -280 }, padding: 8 }}
          uiBackground={{ color: DIM }}
        >
          <Label value="CLICK a monster to fire your Astra · E = Chakra Burst · F = Shankhnaad (stun) · avoid red zones · collect glowing Amrit to heal" fontSize={13} color={WHITE} textAlign="middle-center" />
        </UiEntity>
      )}

      {/* title card */}
      {S.phase === 'title' && (
        <UiEntity
          uiTransform={{ positionType: 'absolute', position: { top: '18%', left: '50%' }, width: 680, margin: { left: -340 }, flexDirection: 'column', alignItems: 'center', padding: 14 }}
          uiBackground={{ color: Color4.create(0.05, 0.0, 0.05, 0.7) }}
        >
          <Label value="CHAKRAVYUH" fontSize={52} color={GOLD} textAlign="middle-center" />
          <Label value="चक्रव्यूह · The Final Boss" fontSize={22} color={WHITE} textAlign="middle-center" />
          <Label value="26 seals of living letters. 25 asuras. One Lord of Time." fontSize={16} color={Color4.create(1, 0.7, 0.5, 1)} textAlign="middle-center" />
          <Label value={`The battle begins in ${Math.max(0, Math.ceil(5 - S.introT))}...`} fontSize={16} color={WHITE} textAlign="middle-center" />
        </UiEntity>
      )}

      {/* victory */}
      {S.phase === 'victory' && (
        <UiEntity
          uiTransform={{ positionType: 'absolute', position: { top: '20%', left: '50%' }, width: 620, margin: { left: -310 }, flexDirection: 'column', alignItems: 'center', padding: 16 }}
          uiBackground={{ color: Color4.create(0.05, 0.0, 0.05, 0.8) }}
        >
          <Label value="VICTORY" fontSize={50} color={GOLD} textAlign="middle-center" />
          <Label value="The Chakravyuh is broken. All 26 seals are free." fontSize={18} color={WHITE} textAlign="middle-center" />
          <Label value={`Time ${fmt(S.finalTime)}   ·   Falls ${S.deaths}`} fontSize={22} color={GOLD} textAlign="middle-center" />
          <UiEntity uiTransform={{ width: 200, height: 46, margin: { top: 12 } }}>
            <Button value="PLAY AGAIN" variant="primary" fontSize={18} uiTransform={{ width: 200, height: 46 }} onMouseDown={() => resetGame()} />
          </UiEntity>
        </UiEntity>
      )}
    </UiEntity>
  )
}
void MON_BY_LETTER
