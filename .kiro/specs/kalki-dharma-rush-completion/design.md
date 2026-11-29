# Design: KALKI: DHARMA RUSH Completion

## 1. Scope and design decisions

This design completes the existing SDK7 scene as a single-player, three-lane army-builder runner that ends in a three-phase **Kalyuga Asura, the Adharma Titan** encounter. It is based on `requirements.md`, the current `src/game` and `src/ui` modules, the existing composite, and the Build Pack's asset manifest and integration notes.

The following decisions are fixed:

- Keep `scene.json` at one parcel, base `0,0`, with world bounds `x/z ∈ [0,16]`. Do not expand parcels or change scene settings.
- Preserve the KALKI: DHARMA RUSH identity, Dharma Guardians, Asuras, and Kalyuga Asura. Do not reuse the stale fantasy-arena, KALI.exe, or Dharma-seal scope.
- Keep static scene content in the composite. TypeScript owns behavior, state, UI synchronization, and entities whose lifetime/count depends on gameplay.
- Keep the current SDK7 baseline and verify the installed typings before using an API. The design assumes the reported 7.35.0 baseline, but implementation must not silently upgrade it.
- Do not add a runtime or development package dependency, external URL, or downloaded asset for this completion scope. The existing package/test tooling must be used; any separately approved dependency change remains outside this feature.
- Treat the current live baseline as a budget constraint: 7,930 triangles, 16 entities, 47 bodies, 11 materials, and 0 textures. The final implementation must remain within both the 8,500/120/150/18/1 headroom target and the hard one-parcel limits.
- Treat an Explorer MCP run as required evidence for completion. The previous endpoint did not answer, so current runtime behavior, visuals, timing, and performance remain unverified.

### Current authored content

The composite already contains the 16 static Creator Hub entities named in `assets/scene/entity-names.ts`: causeway, rails, pillars, Nexus arena, portal, three gate frames, commander, two Guardians, Titan, boss core, banners, braziers, and crates. The existing GLB folder contains 18 files, including the reusable Guardian, Asura grunt, optional brute, Titan, core, telegraph, tracer, and gate-ring assets.

The current gameplay code is a useful skeleton but is not completion-compliant yet. In particular:

- `createInitialState()` starts at 8 rather than 3.
- `GAME_CONFIG` allows 12 visible army entities rather than a 5/6 formation cap.
- The current gates are one effect per lane and are not the required checkpoint pairings.
- The current wave starts with 6 enemies rather than the specified 3-grunt first wave and 2-grunt-plus-optional-brute second wave.
- Boss thresholds are 60/30 and the telegraph is 0.9 seconds, while the contract requires 65/25 and at least 1.0 seconds.
- The current boss uses primitives and can damage the active lane without an explicit safe-lane resolution. The completed design uses authored Titan/core assets and explicit telegraph resolution.
- The existing UI bridge and editable React-ECS HUD are the integration surface, but they need additional gate, telegraph, phase, readiness, and run-time fields.

## 2. Runtime architecture

The runtime has one authoritative state owner and four layers around it:

```text
src/index.ts
  ├── setupUi()                         editable React-ECS renderer
  ├── getGameApi()                      singleton GameRuntime
  ├── registerKalkiHudCallbacks()      UI-to-game commands
  └── subscribe(syncHudFromGame)        game-to-UI snapshot bridge

GameRuntime
  ├── RoundState / phase transitions
  ├── GateSystem
  ├── ArmySystem
  ├── WaveSystem
  ├── AutoFireSystem
  ├── TitanSystem
  ├── RuntimeVisuals / bounded pools
  ├── InputController
  └── ResetCoordinator
```

`GameRuntime` is the only module allowed to mutate the authoritative `GameState`. Controllers receive state and narrow callback interfaces; they do not independently decide victory, defeat, or retry. This prevents a late enemy callback or a repeated UI action from bypassing terminal-state guards.

### Phase state machine

```text
idle
  --BEGIN RUN / primary--> running
running
  --three checkpoints complete + waves clear--> bossIntro
bossIntro
  --intro timer--> boss (phase 1)
boss
  --health <= 65%--> boss phase 2
boss
  --health <= 25%--> boss phase 3 / core exposed
boss phase 3
  --Divine Strike once--> victorySequence --> victory
running or boss
  --armyCount <= 0--> defeat
victory or defeat
  --RETRY / primary--> resetRound() --> idle
```

`bossIntro` may be represented as a substate of `phase: 'boss'` if the public API must remain compatible, but it must have an explicit intro timer so the Titan reveal is observable and the first attack does not fire during the reveal. A terminal phase ignores all combat, gate, and attack callbacks until `retry` resets the round.

## 3. Module responsibilities and exact integration points

### `src/index.ts`

Keep `main()` as the only entry point. Its order remains:

1. `setupUi()`.
2. Acquire the singleton `GameApi` with `getGameApi()`.
3. Register UI callbacks for begin, lane left/right, Divine Strike, and retry.
4. Subscribe one `syncHudFromGame` listener.

The subscriber maps a complete immutable `GameStateSnapshot` to `kalkiHudBridge`. It must not derive gameplay rules, apply damage, or call back into the runtime. The bridge should receive gate labels, objective text, telegraph information, run time, boss phase, core visibility, fire interruption, and result data in addition to the existing army/lane/health fields.

### `src/game/api.ts`

Keep the public commands small and deterministic:

```ts
export interface GameApi {
  getState(): GameStateSnapshot
  subscribe(listener: GameStateListener): () => void
  startGame(): void
  retry(): void
  selectLane(lane: LaneIndex): void
  moveLane(delta: -1 | 1): void
  selectGate(gateId: GateId): void
  divineStrike(): void
}
```

`openGate(lane)` should become an internal compatibility adapter or be removed from the public UI path. Gate selection must identify a `GateId`, not infer an effect only from the current lane. The adapter may select the currently active checkpoint's option for keyboard convenience, but it must still pass through the consumed-gate guard.

### `src/game/state.ts`

Define state as data, not as entity references. The snapshot is the only bridge exposed to UI and tests.

```ts
type GamePhase = 'idle' | 'running' | 'boss' | 'victory' | 'defeat'
type BossPhase = 1 | 2 | 3
type LaneIndex = 0 | 1 | 2
type GateId = 'checkpoint-1' | 'checkpoint-2' | 'checkpoint-3'
type GateEffect = 'add-2' | 'multiply-2' | 'add-5' | 'damage-up' |
  'shield' | 'rate-up' | 'corruption-3' | 'neutral'
type BossAttack = 'stomp' | 'sweep' | 'summon'

interface GateState {
  id: GateId
  left: GateEffect
  right: GateEffect
  active: boolean
  consumed: boolean
  selected: GateEffect | null
  timeRemaining: number
}

interface TelegraphState {
  attack: BossAttack
  dangerLanes: readonly LaneIndex[]
  safeLanes: readonly LaneIndex[]
  timeRemaining: number
  reactionWindow: number
  resolved: boolean
}

interface GameState {
  phase: GamePhase
  currentLane: LaneIndex
  armyCount: number
  visibleGuardianCount: number
  damageMultiplier: number
  fireRateMultiplier: number
  shieldCharges: number
  gates: readonly GateState[]
  activeGateIndex: number
  waveIndex: 0 | 1 | 2
  enemiesAlive: number
  enemiesDefeated: number
  bossPhase: BossPhase
  bossHealth: number
  bossMaxHealth: number
  bossCoreExposed: boolean
  telegraph: TelegraphState | null
  autoFirePausedFor: number
  divineStrikeUsed: boolean
  divineStrikeReady: boolean
  runTime: number
  message: string
  feedback: FeedbackEvent | null
}
```

The initial state is `armyCount: 3`, `currentLane: 1`, no upgrades, one unconsumed shield only when selected, all gates unconsumed, no active enemies, full Titan health, and no Divine Strike readiness. Counts are clamped at every write: army is never below 0 during combat and `-3` is clamped to 1 while the run remains playable.

### `src/game/config.ts`

Make balance and budget values declarative. Required values include:

- `laneX: [4, 8, 12]`, lane count 3, and a bounded player/formation region.
- `initialArmy: 3`, `maxLogicalArmy: 24`, `maxVisibleGuardians: 5` plus the commander, or an explicitly measured total of 6 visible squad actors.
- Gate pairings: `+2` vs `DMG +`, `×2` vs `SHIELD`, and `+5` vs `RATE +`.
- `damageMultiplier += 0.25`, `fireRateMultiplier += 0.20`, `shieldCharges += 1`, `multiply-2` capped at 24, and corruption clamped to 1.
- Wave 1: 3 grunts. Wave 2: 2 grunts and an optional brute/barricade.
- Titan thresholds at 65% and 25%, stomp reaction window at least 1.0 seconds, and explicit safe-lane data for every sweep.
- A four-to-five-minute target with the total run hard-capped at five minutes under the accepted balance configuration.
- Pool capacities for enemies, Guardians, tracers, lane warnings, gate rings, hit flashes, and victory fragments.

The config is the single source for balance, not duplicated literals in controllers or HUD code.

### `src/game/gates.ts`

`GateController` owns the three checkpoint definitions and a checkpoint progression clock. Each checkpoint exposes two options and a live label. A checkpoint is active for a bounded window; the player's current lane selects the corresponding option. On expiry, it marks the checkpoint neutral and advances, so a missed gate cannot softlock the run.

Responsibilities:

- Create or bind exactly three gate visuals/label anchors.
- Track `active`, `consumed`, selected option, and remaining time.
- Apply each effect exactly once through a callback into `GameRuntime`.
- Emit a feedback event for selection, neutral pass, or invalid repeat.
- Keep gate label text/data separate from gate-frame meshes. Values are runtime text/HUD data, never baked label textures.
- Reset labels, rings, checkpoint index, timers, and consumed flags.

A repeated gate command is a no-op after `consumed === true`. A gate selection is accepted only during `running` and only for the active checkpoint.

### `src/game/army.ts`

`ArmyController` separates the logical count from the visible formation.

- Bind the commander and two initial Guardian entities from the composite by name. Do not recreate them in TypeScript.
- Maintain a small pool of extra Guardian entities using the existing `dharma_guardian.glb`, with a measured capacity of at most three extras. If the live headroom cannot support three extras, remove/reduce noncritical static ornament before implementation or use a primitive/emissive proxy for the extra slot; never exceed the measured budget.
- Place visible actors in a compact formation around the current lane and move them with a short `Tween` or a dt-based transform system. Do not move the user's avatar.
- Reveal/hide pooled Guardian slots with `VisibilityComponent` or equivalent verified SDK component rather than creating an entity on every gate.
- Animate positive feedback through bounded scale/color pulses and an army HUD counter, not through unbounded text or projectile creation.
- On reset, return all slots to their authored/pooled positions and hide extras.

The commander remains a distinct authored hero visual. For budget and requirement reporting, `visibleGuardianCount` counts only standard Guardian models and `visibleSquadActors` includes the commander; the maximum must be documented and measured.

### `src/game/enemies.ts`

`EnemyController` owns a bounded pool using `asura_grunt.glb` for all ordinary enemies and `asura_brute.glb` only when the measured budget permits. It supports two short waves and boss summons without allocating per shot or per frame.

Each `EnemyUnit` has a pool slot, lane, health, max health, speed, and active flag. Its update moves the visual toward the army lane, resolves contact exactly once, emits hit/defeat feedback, and releases the slot. A summon uses the same pool and preserves Titan health.

Wave transition is explicit: after wave 2 is empty, the runtime spawns the Titan reveal and never waits for a manual transition. Active enemies are cleared and returned to the pool on victory, defeat, and retry.

### `src/game/boss.ts`

`BossController` binds the composite entities `BOSS_KalyugaAsura` and `VFX_BossCore` by name. It does not create a primitive sphere as the final boss.

Responsibilities:

- Hide or neutralize Titan/core visuals until the boss reveal, then show them at their authored anchors.
- Drive the exact 100–65%, below 65%–above 25%, and <=25% phase thresholds.
- Control core visibility/pulse and Titan material/scale/rotation only through verified components.
- Schedule the three attacks deterministically. Every attack has a `TelegraphState` before impact.
- Phase I schedules Titan Stomp; Phase II schedules Ember Lane Sweep and Asura Summon; Phase III keeps the core exposed and may schedule pressure/summons but cannot finish through ordinary damage.
- Resolve safe-lane dodge before damage. On a hit, consume one shield first, otherwise reduce the logical army and pause auto-fire for a bounded duration.
- Accept Divine Strike only when `phase === 3`, `bossCoreExposed`, and `divineStrikeUsed === false`.
- Run one short collapse/dissolve sequence and call the runtime's terminal victory callback exactly once.

The current 0.9-second telegraph and 60/30 thresholds must be replaced. The current `sweep` behavior, which marks the active lane rather than an explicit danger/safe pattern, must also be replaced.

### `src/game/game.ts`

`GameRuntime` is the orchestration point. Its update order is:

1. Clamp `dt` to a safe maximum.
2. Advance run time and cooldowns only in active phases.
3. Update gate progression and resolve missed checkpoints.
4. Update enemies and contact results.
5. Update the boss telegraph/attack state machine when applicable.
6. Run auto-fire if not paused and there is an eligible target.
7. Apply transitions in one place: wave clear, boss reveal, phase changes, defeat, Divine Strike victory.
8. Sync static authored visuals, pooled runtime visuals, and HUD snapshot.
9. Emit only when state or feedback changed.

The order must make target selection deterministic. Auto-fire should select the nearest eligible target in the forward direction, apply one damage transaction, and release/reuse one tracer slot. It must not require a separate fire input. A target cannot be damaged twice by one tick.

### `src/game/input.ts`

Use verified SDK7 `InputAction` values only:

- `IA_LEFT` / `IA_RIGHT` for desktop convenience.
- `IA_PRIMARY` for start, retry, and context confirmation.
- A contextual primary action for Divine Strike, routed through the phase/readiness guard.
- Optional `IA_ACTION_3`–`IA_ACTION_5` lane shortcuts only if the installed typings and mobile HUD configuration support them; they are not the baseline.

The reliable mobile path is the two large React-ECS lane buttons and the contextual Divine Strike button. UI callbacks call the same `GameApi` methods as keyboard input. If both `uiInputBinding` and a pointer handler can produce the same command, the input adapter must deduplicate the command within one frame/command sequence so a tap cannot open a gate twice or consume Divine Strike twice.

The controller must never mutate `engine.PlayerEntity` or continuously teleport the avatar. It changes the game lane/formation state only.

### `src/game/primitives.ts` and runtime visual registry

Keep primitives for simple lane markers, hit flashes, floor rings, and fallback effects. Add a small `RuntimeVisualRegistry` or equivalent helper that owns all runtime-created entities and their release paths. It must expose `acquire`, `release`, `hideAll`, and `reset` operations so cleanup is centralized.

Use `GltfContainer` for selected existing GLBs, not duplicate files. Every GLB must be checked for embedded colliders and animations. The manifest reports no authored animations and no `_collider` meshes, so the default visual-only masks should remain disabled and gameplay should use simple logical lane/health checks. If the installed renderer rejects a GLB/material feature, log the failure and use a primitive fallback while marking the capability as unverified in the Completion_Record.

### `src/game/reset.ts`

`resetRound` becomes a complete reset coordinator. It must reset, in one guarded operation:

- phase, lane, run time, objective, army count and upgrades;
- gate definitions, selected values, active index, timers, and consumed flags;
- wave index, enemies, summons, health, and pool slots;
- Titan health, phase, shield/core exposure, telegraphs, attack cursor, and collapse state;
- auto-fire cooldown, interruption timer, Divine Strike readiness/used flag;
- pooled tracers, rings, warnings, hit flashes, victory effects;
- static Titan/core/portal visibility and victory material state;
- UI state and mobile contextual controls.

Reset is idempotent. Calling it twice produces the same idle snapshot and does not increase entity count.

## 4. Static-vs-runtime ownership under composite-first authoring

### Composite-owned content

The current 16 authored entities remain the source of truth for every object present at load: causeway, rails, pillars, Nexus arena, portal, three gate frames, commander, initial Guardian visuals, Titan, boss core, banners, braziers, and crates. If implementation needs static label anchors, warning-strip anchors, or an extra authored formation slot, add them through Creator Hub MCP (or the composite fallback only when the Hub is closed and unavailable). Do not create static architecture, lights, or decorative props with `engine.addEntity()`.

Code may find these entities by stable names (`engine.getEntityOrNullByName` or the generated `EntityNames` enum), read their transforms, and mutate runtime presentation components such as visibility, color, scale, or rotation. Code must not continuously overwrite editor-owned transforms after load; any runtime motion should use a dedicated child/runtime entity or a documented transform owner.

### Runtime-owned content

TypeScript may create entities whose identity/count depends on gameplay:

- extra Guardian pool slots beyond the authored commander/initial formation;
- wave and summon enemies;
- pooled tracer, hit, gate-ring, lane-warning, Divine Strike, and victory-fragment visuals;
- optional dynamic gate-label entities only if the UI/text API cannot update authored label anchors and the implementation documents that decision.

All runtime entities must be created once up to a fixed capacity and reused or removed on release. Runtime positions must be scene-local and bounded by the causeway/arena envelope. No dynamic system may create an entity on every frame or shot.

### Static entity lookup contract

The implementation should add a small `sceneEntities.ts` resolver that runs once after `main()` starts, validates every required name, and reports missing names. A missing static entity is a build/integration error, not a reason to silently spawn a duplicate architecture object. A missing optional VFX asset may use a primitive fallback and must be recorded as such.

## 5. Gate and combat behavior

### Gate timing and pairings

The three authored gates correspond to the fixed checkpoint order:

| Checkpoint | Left option | Right option | Selection rule |
|---|---|---|---|
| 1 | `+2` | `DMG +` | active lane at checkpoint pass |
| 2 | `×2` | `SHIELD` | active lane at checkpoint pass |
| 3 | `+5` | `RATE +` | active lane at checkpoint pass |

An optional `−3` hazard may be represented as a clearly marked neutral/side hazard only if it does not replace one of the required pairs and the measured lane layout remains readable. It is not required to complete the three-pair route.

A checkpoint's selected effect is applied once, updates state and HUD, pulses its gate ring, and produces an explicit `FeedbackEvent`. The gate label includes both text and a non-color cue such as an icon/shape or HUD wording. A missed checkpoint advances with `neutral` and does not block the run.

### Auto-fire

Auto-fire is a deterministic timer based on `fireRateMultiplier`. It selects the nearest eligible enemy, then Titan only when no nearer summoned enemy is alive. Damage is derived from logical army count and `damageMultiplier`, with a bounded tracer intensity/count. It is paused during the telegraph-hit interruption window and resumes automatically. It is never bound to a fire button.

### Wave composition

- Wave 1: three ordinary Asura grunts in staggered lanes.
- Wave 2: two ordinary grunts and one brute if the budget ledger allows; otherwise a barricade/primitive resistance target with the same bounded slot budget.
- Boss summons: two or three short-lived ordinary grunts, selected by phase/config and returned to the pool on defeat/contact.

The first wave begins after the start action, the second begins after the first is cleared, and the Titan reveal begins automatically after the second is cleared.

### Titan phases and fair telegraphs

Phase thresholds are based on health ratio, not an attack count. Phase I uses Titan Stomp with one explicit danger lane or region and a reaction window of at least 1.0 seconds. Phase II uses Ember Lane Sweep with one or two danger lanes and at least one explicit safe lane. Phase II and III may summon 2–3 short-lived Asuras without changing Titan health.

Every telegraph exposes:

- attack name in the HUD (`TITAN STOMP`, `EMBER LANE SWEEP`, or `ASURA SUMMON`);
- danger lane/region in world space using the warning GLB or primitive fallback;
- a countdown or progress value;
- a non-color cue, such as stripes, an icon, and the words `SAFE LANE` or `DANGER`.

At impact, resolve the lane before applying damage. A safe-lane move emits a dodge feedback cue and preserves army/shield state. A hit consumes one shield charge before army damage and pauses auto-fire for a bounded interval.

### Divine Strike-only finish

At <=25% Titan health, transition once to Phase III, expose and pulse the separate `VFX_BossCore`, set `divineStrikeReady`, and show the contextual HUD action. Ordinary auto-fire may continue to show pressure but cannot reduce the Titan to victory in Phase III. `divineStrike()` is the only terminal damage path.

The first valid Divine Strike sets `divineStrikeUsed`, disables further input, runs the bounded beam/core-hit/collapse sequence, shifts the portal/arena presentation toward gold/cyan, and enters victory. Repeated calls are ignored. A timer fallback or explicit state completion must guarantee that a missing visual animation cannot wedge the result state.

## 6. HUD/state bridge and mobile baseline

The existing `src/ui/KalkiHud.tsx` remains the editable React-ECS root. Keep clocks, formatting, easing, and derived values in `src/ui-behaviors.ts`, not in `src/ui` components.

Extend `KalkiUiState` with:

- start copy and onboarding;
- army count, current lane, and run timer;
- active gate label/options and checkpoint progress;
- phase, objective, and feedback message;
- damage, shield, and fire-rate indicators;
- Titan name, health width/label, phase, and telegraph name/danger/safe lane;
- Divine Strike display/readiness;
- victory/defeat result values and reset action.

HUD placement must remain readable on the desktop 1920x1080 and mobile 1600x720 virtual canvases. Use explicit boxes for every Label/Button, touch targets of at least approximately 48 px, `nowrap` for counters/titles/buttons, and short combat copy. Keep the root pointer-transparent and attach listeners only to the smallest panels/buttons that need them. Do not place interactive content in the mobile bottom-right native-control slots.

The existing `ScreenInsetArea` aggregator is acceptable for normal scene UI. If the Explorer HUD overlaps the top-left army panel, switch the editable root to the verified `InteractableArea` pattern or move the panel top-center/right below local preview tools. Do not put listeners on a full-screen wrapper.

Mobile requirements:

- Lane buttons call `moveLane(-1)` and `moveLane(1)` directly and optionally bind `IA_LEFT`/`IA_RIGHT` for action parity; they must work without native keyboard actions.
- Start/retry use a visible touch button and the same API method as primary input.
- Divine Strike uses a large visible contextual button and can also accept primary input. The action is hidden unless ready.
- If a modal/result panel hides native touch controls, restore the original/default control set on every close path. Do not write a second `TouchScreenControls.createOrReplace` when Creator Hub MobileHUD owns that component.
- Gameplay must remain understandable with audio muted: every gate effect, warning, phase change, Divine Strike, victory, and defeat has text and/or visual feedback.

## 7. Runtime visual polish and bounded pooling

Use the existing asset set by role:

| Role | Existing asset | Ownership |
|---|---|---|
| Road/rails/Nexus/portal | `causeway_segment`, `causeway_rail_segment`, `nexus_arena`, `portal_ring` | composite static |
| Gates | `gate_frame` | composite static; live labels/effects in runtime state |
| Commander/initial squad | `kalki_commander`, `dharma_guardian` | composite static; extra Guardians from bounded pool |
| Wave enemies | `asura_grunt`, optional `asura_brute` | bounded runtime pool |
| Titan/core | `kalyuga_adharma_titan`, `vfx_boss_core` | composite static, shown/controlled by runtime |
| Telegraph/ring/tracer | `vfx_lane_warning`, `vfx_gate_ring`, `vfx_energy_tracer` | bounded runtime pool or authored anchors |
| Props | banners, braziers, crates | composite static and decorative only |

The visual registry should prefer a small number of pooled GLB slots. Use primitives when an effect is simpler than a GLB and when the measured metrics make another GLB instance unsafe. Reuse source paths rather than creating near-duplicate files. Keep no more than 5 visible standard Guardians, 3–4 ordinary Asuras, one Titan, and the configured tracer/warning/ring pool sizes.

Effects are short and state-driven:

- gate activation: pulse + ring scale + HUD feedback;
- positive gate: formation pop-in and counter animation;
- enemy hit/defeat: one pooled flash/tracer and release;
- telegraph: warning strip/shape plus countdown;
- Divine Strike: one pooled beam/tracer path and core pulse;
- victory: a bounded set of fragments or emissive pulses, then release.

Do not depend on Blender compositor bloom, transparent layers, or animation clips because the manifest reports no authored animations. Use emissive PBR-compatible material fields, simple transforms, and verified `Tween`/dt systems. If a client lacks a visual capability, retain the logical state/HUD path and mark the effect capability as unverified.

### Budget ledger and fallback order

The measured baseline leaves roughly 570 triangles, 104 entities, 103 bodies, 7 materials, and 1 texture before the headroom target. Therefore the implementation must validate each addition rather than assuming the Blender scene estimate is the live renderer cost.

Budget fallback order:

1. Reuse existing static GLBs and runtime primitive effects.
2. Pool and cap dynamic GLB instances.
3. Remove or hide nonessential static crates, braziers, banners, or repeated ornament if a required gameplay asset would exceed headroom.
4. Use an emissive primitive proxy for optional brute, tracer, ring, or extra formation slot.
5. Do not add textures, new external assets, or parcel area without owner approval.

The implementation is incomplete if any captured state exceeds headroom, even if it remains below the hard limit. Record both headroom and hard-limit measurements at static load, wave peak, boss peak, Divine Strike, and victory peak.

### 7.1 Animation_Beat registry and ownership

The visual layer uses one declarative `AnimationBeatSpec` per required beat. A spec contains `id`, `trigger`, `durationMs`, `owner`, `authoredEntities`, `assetRole`, `poolName`, `motionMode`, `visibilityMode`, `materialMode`, `hudFields`, `worldText`, and `completionEvent`. `BeatController` accepts gameplay events from `GameRuntime`, starts a spec once, and emits its completion event. It never creates entities during a beat.

Implementation ownership is split into small runtime modules: `src/game/visuals/beatRegistry.ts` declares the eight specs and dispatches triggers; `src/game/visuals/visualRegistry.ts` creates fixed-capacity pools once and owns acquire/release/reset; `src/game/visuals/motionSafety.ts` validates pulse and transition metadata; `src/game/visuals/materials.ts` owns shared PBR/emissive material values; and `src/game/visuals/sceneEntities.ts` resolves authored composite names once. `src/game/game.ts` remains the only caller that can advance gameplay state. `src/ui-behaviors.ts` owns HUD clock/formatting and React-ECS state transitions, while `TextShape` entities are resolved as authored anchors or optional bounded children, never recreated per label update.

| Animation_Beat | Trigger and completion | Composite-owned entities | Existing GLBs and runtime pool | Motion and presentation owner | HUD / TextShape / React-ECS contract |
|---|---|---|---|---|---|
| `Causeway_Intro` | Start of `running`, then one retrigger on a lane change; complete after 300–1,500 ms or the lane target is reached | `ENV_Causeway`, `ENV_Rails`, `ENV_Pillars`, `GATE_Checkpoint01`–`03`, and the authored lane/floor anchors | `causeway_segment.glb`, `causeway_rail_segment.glb`; no new pool, with one shared runway cue slot if required | `Tween.setMove`/`setRotate` on a dedicated cue child or pooled marker, never on editor-owned architecture; use a small `dt` driver only for a frame-rate-independent emissive ramp | HUD objective updates to the current lane; an optional `TextShape` near the active runway marker says `LANE LEFT`, `LANE CENTER`, or `LANE RIGHT`; React-ECS renders the same objective for audio-off parity |
| `Gate_Frame_Ring` | Gate becomes active, selected, expires, or is consumed; complete after 200–1,200 ms and release the ring slot | `GATE_Checkpoint01`, `GATE_Checkpoint02`, `GATE_Checkpoint03` and their existing gate-frame children | `gate_frame.glb` plus `vfx_gate_ring.glb` in a fixed ring pool; the live value is not baked into the GLB | `Tween.setScale`/`setRotate` for the ring; `VisibilityComponent` controls inactive/consumed state; PBR emissive intensity/color changes are localized to the ring/material or primitive proxy | A live `TextShape` anchor or the HUD shows both options and the selected/neutral result; React-ECS owns the selectable action text and timer, while the frame remains composite-owned |
| `Guardian_Formation` | Logical army or current lane changes; complete within 800 ms, preserving the 5-slot standard Guardian cap and commander lead | `CHAR_KalkiCommander`, `CHAR_DharmaGuardianLeft`, and `CHAR_DharmaGuardianRight`; any fixed extra slot must be added to the composite before implementation | `dharma_guardian.glb` reused for a fixed extra-Guardian pool; `kalki_commander.glb` stays authored | `Tween.setMoveRotateScale`/plain `Tween` for slot transitions; a small `dt` system updates only a bounded pulse value; `VisibilityComponent` reveals/hides slots and `Material` updates provide a restrained positive pulse | React-ECS counter animates from the previous count to the new count; a world `TextShape` is optional for the commander label but is never the only count cue |
| `Asura_Advance_Defeat` | Enemy spawn/advance and each defeat; complete per slot within 2 seconds of defeat and release | `ENV_NexusArena`, `ENV_Causeway`, and the authored enemy approach/impact anchors | `asura_grunt.glb` pool; `asura_brute.glb` only if the measured budget allows; `vfx_energy_tracer.glb` and one hit/defeat slot pool | Plain `Tween.setMove` for lane-bound advance; `tweenSystem.tweenCompleted` or a bounded timer releases the slot; `VisibilityComponent` hides defeated slots; localized emissive/material pulse marks hit/defeat | React-ECS displays wave/objective and defeat feedback; the world warning/impact `TextShape` is optional and short, while the HUD remains the authoritative audio-off cue |
| `Titan_Core_Telegraph` | Boss reveal, phase change, and each telegraph; telegraph completes at impact or cancellation, with core visible only in Phase III | `BOSS_KalyugaAsura`, `VFX_BossCore`, `ENV_NexusArena`, and the authored danger-region anchors | `kalyuga_adharma_titan.glb`, `vfx_boss_core.glb`, `vfx_lane_warning.glb`; warning markers use a fixed pool | Reveal/phase motion uses plain `Tween` on a dedicated presentation child; a `dt` system drives the countdown and bounded emissive pulse; `VisibilityComponent` owns Titan/core/warning visibility; PBR material changes never replace the phase state | React-ECS shows attack, danger/safe lane, countdown, phase, and health; `TextShape` on the danger anchor may repeat `DANGER`/`SAFE LANE` but color is never the sole signal |
| `Divine_Strike` | First valid Phase III Divine Strike; complete in no more than 3 seconds before `victorySequence` | `BOSS_KalyugaAsura`, `VFX_BossCore`, `ENV_NexusArena`, and the portal backdrop anchor | `vfx_energy_tracer.glb` in a single strike pool plus primitive beam/core-hit fallback; no per-frame beam entities | Plain `Tween.setMove`/`setScale` for beam and core hit; `dt` only coordinates a bounded emissive ramp; `VisibilityComponent` releases strike visuals after completion and `Material` shifts the localized core | React-ECS changes to `DIVINE STRIKE EXECUTED` then result state; `TextShape` is limited to the core/impact cue and is not required for the action control |
| `Portal_Activation` | Victory entry; portal activation completes within the 4-second victory presentation window | `ENV_Portal`, `ENTRY_PortalArch`, and the authored portal backdrop | `portal_ring.glb`; reuse the existing portal entity and one bounded portal pulse slot if needed | Plain `Tween.setScale`/`setRotate` on a portal presentation child; `VisibilityComponent` enables it; localized PBR emissive material changes use the gold/cyan victory palette | React-ECS result panel shows `DHARMA RESTORED`; a portal `TextShape` is optional and secondary to the HUD |
| `Victory_Transition` | Starts after Divine Strike collapse and ends at stable `victory`; complete within 4 seconds | Portal, Nexus, Titan/core, commander/formation, and existing accent props | Existing GLBs only; victory fragments/pulses use a fixed primitive/GLB pool and are released before the terminal snapshot | `dt` state machine sequences plain `Tween` transitions; `VisibilityComponent` hides corruption/Titan cues and `Material` updates shift localized surfaces toward gold/cyan; no full-screen white flash | React-ECS owns result copy, completion time, remaining army, and `PLAY AGAIN`; `TextShape` is optional for the portal but `DHARMA RESTORED` must remain in the HUD |

`Animator` is not a dependency for these beats because the current asset inspection reports no authored clips. `TweenSequence` is not used for gameplay-critical motion because mobile support is not guaranteed; chain one plain `Tween` at a time from completion callbacks or a bounded `dt` state machine. Every beat has a timer fallback so a missing visual completion signal cannot wedge the gameplay state.

### 7.2 Visual_Runway composition and palette contract

The one-parcel runway is a compact front-to-back composition, not a new layout: the entry/causeway band establishes the dark road and three lanes, the middle band presents the three gate frames and rails as repeated visual rhythm, and the rear band opens into `ENV_NexusArena` with `BOSS_KalyugaAsura`, `VFX_BossCore`, and `ENV_Portal`. `ENV_Causeway`, `ENV_Rails`, `ENV_Pillars`, `GATE_Checkpoint01`–`03`, `ENV_NexusArena`, `ENV_Portal`, `ENTRY_PortalArch`, `CHAR_KalkiCommander`, the initial Guardians, and existing props remain the composition's fixed anchors. Any fixed light or world-space label required by this composition is also authored in the composite and resolved by name; TypeScript does not create a replacement at runtime. All authored and pooled visual extents must fit `x/z ∈ [0,16]`; the design does not move or expand parcels.

Use the following semantic material tokens:

- `runwayBase`: dark cobalt/indigo for road, rails, and background mass.
- `guidance`: cyan/turquoise for lane markers, energy lines, and gate activation.
- `dharma`: gold for Guardians, gate success, and victory.
- `asuraThreat`: rust-red for enemies and corruption.
- `titanCore`: molten orange for the Titan core and its danger cue.

`runwayBase` is the foundation rather than an accent. At most four non-gameplay atmosphere accents may be active at once; the runtime must not introduce a fifth ambient hue. Rust-red and molten orange remain localized gameplay signals, not background atmosphere. Gold/cyan amplification is reserved for `Portal_Activation`/`Victory_Transition`; normal play keeps the base runway dark with guidance accents so the Titan and warnings retain priority.

Supported atmosphere sources are existing GLBs, low-poly primitives, `SkyboxTime`, and verified SDK7 `Skybox`, `Sun`, and `EnvironmentFog` components on the scene root. No custom sky image, downloaded texture, external URL, new audio/video, or font asset is introduced. Sky, sun, and fog are atmosphere only; because mobile support for some environment overrides is limited, lane geometry, gate markers, emissive accents, and HUD text must remain readable with default sky and no scene light. Emissive surfaces do not illuminate surrounding geometry. Where actual illumination is needed, use only existing supported lights and record the supported quality profile; never make a light or shadow the sole gameplay cue.

All accent surfaces use a shared, small PBR material set. Emissive PBR rules are: dark albedo for glow surfaces, `emissiveColor` from the five semantic tokens, restrained `emissiveIntensity`, no transparent full-screen layers, and no new texture maps. Use `GltfNodeModifiers` only after a real node path is inspected; otherwise apply `Material` to primitive proxies and use visibility/transform controls on existing GLBs. Reuse material instances and texture references; the scene adds no texture.

### 7.3 Typography_System and readable hierarchy

The typography system has one source of truth per label: gameplay state produces strings, `src/ui-behaviors.ts` formats them, and editable React-ECS components render the screen-space HUD. `TextShape` is reserved for short world labels at authored gate, danger, and portal anchors. No gate value, telegraph, result, or action is baked into a new texture. Use SDK7 built-in font faces or an already shipped local font only; do not add `fontSrc`, a font download, or an external font URL without an existing approved local resource.

Use a visual hierarchy of: current lane/objective and gate values first; Titan silhouette/core, telegraph danger/safe lane, and health/phase second; formation count and upgrade state third; rails, pillars, banners, braziers, crates, and sky atmosphere last. Every critical message has text plus a shape/position cue where applicable. Primary text and its immediate background must meet a measured 4.5:1 luminance contrast, with a dark backing panel or outline when the world background varies.

Desktop layout targets the SDK7 1920×1080 virtual canvas. Mobile targets 1600×720 and the device/interactable safe area. Anchor the compact HUD top-center or on the right below local preview tools, give every Label/Button an explicit width and height, keep single-line labels `nowrap`, and keep touch actions at least approximately 48 px. Lane controls, start/retry, and Divine Strike remain visible and usable without a keyboard; no interactive element is placed in the mobile bottom-right native-control slots. World `TextShape` labels use short ASCII copy, explicit contrast outline, and a Billboard only when the label is free-standing. The HUD must preserve every required message with audio disabled.

### 7.4 Motion_Safety_Budget implementation and verification

`MotionSafetyBudget` is a data gate used by `BeatController` and every material/transform pulse helper:

```ts
interface MotionSafetyBudget {
  minPulseTransitionMs: 150
  minRepeatIntervalMs: 500
  fullScreenWhiteFlash: false
  maxActiveSceneWideLuminanceChanges: 1
}
```

Each pulse spec declares `transitionMs`, `repeatIntervalMs`, `scope` (`local-world`, `dark-to-color`, or `hud-panel`), and `colorPath`. The scheduler rejects a pulse with `transitionMs < 150`, rejects repeated cycles faster than 2 Hz, and rejects a full-screen white flash. Scene-wide changes are limited to a localized world region or a dark-to-color transition and are disabled until the current lane, gate, telegraph, and HUD text remain readable. A `dt` system clamps elapsed time and updates only active pulse slots; it does not recreate entities or write every material every frame when the value is unchanged.

Verification has three layers: property tests generate beat pulse schedules and enforce the numeric budget; static inspection confirms no full-screen white effect or unsafe interval is declared; Explorer evidence captures the fastest repeated pulse, a telegraph impact, Divine Strike, and victory with audio off and records that lane/HUD text remain readable. If the Explorer is unavailable, visual comfort and readability remain unverified.

### 7.5 Budget fallback and evidence capture contract

Apply the fallback order at each measured peak, without changing gameplay contracts:

1. Reuse the existing composite GLBs, existing material instances, and primitive effects.
2. Reuse one source GLB per repeated role and reduce pool capacities to the documented visible caps.
3. Remove or hide nonessential decorative instances in this order: crates, braziers, banners, then optional pillar ornament. Do not remove gate frames, rails, runway, Titan/core, portal, commander, or initial Guardians.
4. Replace optional brute, tracer, ring, fragment, or extra formation visuals with an emissive primitive proxy while preserving the HUD/state cue.
5. Reduce pulse complexity and material variants, then disable noncritical atmosphere lights or fog before changing required gameplay visuals.
6. Stop and mark the change incomplete if headroom is still exceeded. Do not add a parcel, external asset, texture, dependency upgrade, or unbounded runtime entity as a workaround.

Capture evidence at static load, wave peak, boss peak, Divine Strike, and victory peak. Each capture records triangles, entities, bodies/meshes, materials, textures, draw calls, active-combat FPS, and out-of-bounds count, with both headroom and hard-limit comparisons. The visual evidence set names screenshots for the runway, each beat, the typography/HUD in desktop and supported mobile viewports, audio-off readability, the deliberate dodge, defeat, retry, and the final result. Logs are paged from the beginning of the run through terminal state and list unhandled errors, asset-load failures, input failures, duplicate-gate attempts, and reset anomalies.

Code_Build_Evidence contains source/composite/asset inspection, `npm run build`, static metrics, fallback decisions, and the exact measured budget table. Runtime_Verification contains Explorer readiness, retail-camera screenshots, state/entity reads, logs, gameplay actions, and runtime performance. If Explorer_MCP is absent or does not answer, mark Animation_Coverage, Visual_Runway, Typography_System, motion safety, accessibility, and gameplay-readability evidence as `unavailable`; never convert source inspection into a visual pass. Completion requires passing build evidence, headroom-compliant measurements, and successful runtime evidence.

## 8. Error handling and invariants

- Clamp all input lanes and numeric counts at the state boundary.
- Ignore commands outside the current phase; log a concise diagnostic only for unexpected internal transitions, not for ordinary duplicate taps.
- Treat gate activation, Divine Strike, enemy contact, boss defeat, and retry as idempotent state transitions.
- Use a capped `dt` so a stalled frame cannot skip a telegraph or apply many contacts at once.
- If a required authored entity cannot be resolved, fail the feature's integration check and show a safe HUD error in development; do not create a duplicate static object.
- If an optional GLB/effect cannot load, release the slot and use a primitive fallback while recording the asset failure.
- Clear all pooled slots and timers on every terminal state and retry.
- Never allow army count below zero, multiply above 24, or gate effects to apply twice.
- Never allow Phase III to finish through auto-fire or a summon target.
- Keep all runtime transforms and visual extents inside the `[0,16] × [0,16]` scene envelope, accounting for model bounds rather than only origins.
- Keep audio optional. A failed or muted audio source must not block state transitions or readability.

## 9. Build, asset, and static checks

Before any runtime claim, implementation validation should run:

1. `npm run build` from the scene root. Require zero TypeScript and bundling errors.
2. Confirm `src/index.ts` still exports `main()` and reaches `setupUi`, `getGameApi`, input registration, and the state subscription.
3. Confirm the installed `@dcl/sdk` and `@dcl/js-runtime` versions remain aligned with the existing lockfile; no dependency upgrade is implied by this feature.
4. Validate all 18 existing GLBs referenced by the design as non-empty binary GLBs, with no missing external texture dependencies, no Draco/meshopt assumption, and no accidental authoring-only file references.
5. Verify every `GltfContainer` source points to `assets/scene/models/<file>.glb` and that collision masks are intentional. The manifest reports no `_collider` meshes, so decorative models should not add physics bodies.
6. Check `.dclignore` still excludes the Build Pack documentation, reference images, concept art, Blender source, preview renders, and manifests unless a file has explicitly become a runtime asset.
7. Re-read `scene.json` and the composite layout. Confirm the one-parcel bounds and zero out-of-bounds entities; do not modify parcel/base settings.
8. Capture live Creator Hub or Explorer content metrics. Blender's 9,654 triangle estimate is not a substitute for renderer metrics.
9. Run representative state assertions for initial army 3, all gate pairings/effects, phase thresholds, Divine Strike-only finish, defeat, retry, and pool cleanup.

Static build evidence must be reported separately from visual/runtime evidence. A passing build proves wiring and syntax, not that gates, telegraphs, timing, mobile controls, or the Titan look correct in-world.

## 10. Explorer MCP verification workflow and evidence rules

### Current failure mode

The previous runtime verification attempt failed because the Explorer endpoint did not answer. No screenshot, scene-state read, runtime log, or performance sample from that attempt is valid evidence. Until a new Explorer run reaches readiness, runtime behavior is **unverified** and the feature must not be labeled complete.

### Verification sequence

When an Explorer MCP run is available:

1. Start/connect to the actual scene preview without changing parcels or scene settings. If the endpoint is absent or refuses connections, follow the Explorer setup/reconnect path; do not substitute source inspection for runtime evidence.
2. Poll scene state until the loading screen is off and `isReady === true`. Record the readiness result and any warnings.
3. Read the player state and recent scene logs before driving the client. Preserve the retail camera mode (`first_person` or `third_person`), never use a free camera as the only visual proof, and restore third-person at the end unless the scene deliberately forces another mode.
4. Capture named screenshots at minimum for: start screen; first gate; each of the three gate decisions; grown squad; wave 1; wave 2/optional brute; Titan reveal; Phase I stomp telegraph; Phase II sweep and safe lane; summon; Phase II HUD; Phase III core exposure; Divine Strike; victory portal; defeat; and retry reset.
5. During the run, record scene logs with sequence paging. Record every unhandled scene error, failed asset load, failed input action, duplicate-gate anomaly, reset anomaly, and unexpected phase transition. Client-only errors must be labeled separately from scene errors.
6. Measure content/performance at the wave peak, boss peak, Divine Strike, and victory sequence. Record triangles, entities, bodies/meshes, materials, textures, draw calls, and active-combat FPS. Require the documented 30 FPS combat average and both headroom and hard-limit checks.
7. Exercise one successful run in five minutes or less, including all three checkpoints, a deliberate safe-lane dodge, all three Titan phases, Divine Strike, victory, and retry. Exercise a separate defeat route and retry. Activate at least one gate twice and compare runtime/HUD state before and after the second activation.
8. Cross-check claims through both pixels and state: screenshots prove visual composition; state/entity reads prove values and phase; logs prove error status; performance stats prove budget/FPS. A single channel is insufficient for a critical claim.
9. End by restoring the intended retail camera mode and record the final player/camera state.

### Evidence status rules

The Completion_Record must contain two separate sections:

- **Code_Build_Evidence:** source inspection, `npm run build`, asset checks, composite/scene bounds, and live static/content metrics.
- **Runtime_Verification:** Explorer readiness, gameplay actions, screenshots, logs, state reads, and performance metrics.

Each section has `pass`, `fail`, or `unavailable`. A source/build pass cannot imply runtime pass. If Explorer remains unavailable, screenshots/logs/performance/timing/control claims are `unavailable`, not `pass`. The feature label can be **complete** only when the build section passes and the runtime section passes. Any deferred P2 polish or unsupported renderer/input/animation/audio/effect capability must be listed explicitly.

## 11. Correctness Properties

*A property is a behavior that must hold for every valid input or runtime state. These properties are the bridge between the requirements and automated tests; integration and visual checks remain complementary.*

### Property 1: Lane state is bounded and input adapters agree

For all numeric lane requests and all valid starting lanes, clamping produces only lanes 0, 1, or 2, an adjacent move changes by at most one lane, and equivalent desktop and HUD lane commands produce the same resulting lane.

**Validates: Requirements 3.1, 3.3, 3.4**

### Property 2: Gate application has correct effect semantics and is idempotent

For any unconsumed checkpoint and any supported gate effect, applying the effect once produces the configured army/upgrade delta within its caps and marks the checkpoint consumed; applying the same checkpoint again leaves army, upgrades, shield, fire rate, and feedback result unchanged.

**Validates: Requirements 3.6, 3.8, 3.9**

### Property 3: Missed checkpoints cannot softlock the run

For any active checkpoint that expires without a valid selection, the runtime records a neutral result, advances to the next checkpoint or wave phase, and leaves the run actionable.

**Validates: Requirements 3.7**

### Property 4: Logical army strength and visible formation remain separated

For all reachable nonnegative logical army counts, the HUD and combat calculations use the full logical count while the number of visible standard Guardian instances never exceeds the configured 5-slot cap, with the commander counted separately as the lead actor.

**Validates: Requirements 4.1, 4.2, 4.3, 7.3**

### Property 5: Auto-fire selects one nearest eligible target

For any nonempty set of eligible enemy or boss targets with deterministic positions, one auto-fire tick damages exactly the nearest eligible target, applies the configured damage transaction once, and requires no fire input.

**Validates: Requirements 4.4, 4.5**

### Property 6: Dynamic entity allocation is bounded and reset-safe

For any sequence of wave spawns, summons, shots, effects, defeats, and retries, active enemies and pooled effects never exceed configured capacities, released slots are reused, and a reset leaves no active stale runtime entity.

**Validates: Requirements 4.9, 7.4**

### Property 7: Enemy contact preserves the army lower bound

For any nonnegative army count and valid enemy contact damage, resolving contact removes the enemy exactly once and leaves the logical army count at or above zero; a zero count enters defeat rather than continuing combat.

**Validates: Requirements 4.7**

### Property 8: Titan health maps to the required phase thresholds

For any Titan health value between zero and maximum health, the phase is Phase I at 100% through 65%, Phase II below 65% and above 25%, and Phase III at or below 25%; crossing a threshold triggers its transition once.

**Validates: Requirements 5.2, 5.9**

### Property 9: Telegraph resolution is fair and shield-first

For any valid stomp or sweep telegraph, the warning remains active for at least 1.0 seconds and identifies danger and safe lanes; resolving before impact in a safe lane causes no army loss, while resolving in a danger lane consumes one shield before reducing the army and pauses auto-fire for only the configured bounded interval.

**Validates: Requirements 5.3, 5.4, 5.7, 5.8**

### Property 10: Phase III is Divine-Strike-only and terminal activation is idempotent

For any Phase III state with the core exposed, non-Divine damage cannot transition to victory, while the first valid Divine Strike sets the used guard and transitions through exactly one finish sequence to victory; repeated Divine Strike calls do not add damage, effects, or additional transitions.

**Validates: Requirements 5.10, 5.11**

### Property 11: Divine Strike visibility matches readiness

For all game snapshots, the HUD Divine Strike action is visible if and only if the runtime is in Phase III with an exposed core and an unused Divine Strike; it is hidden in every other phase or after use.

**Validates: Requirements 5.9, 6.4**

### Property 12: Retry is a complete round reset

For any reachable victory, defeat, or idle state, calling retry/reset twice produces the same idle baseline: lane 1, logical army 3, no upgrades, all gates unconsumed, no enemies/Titan attack/telegraph, full Titan health, cleared pools, reset cooldowns, and start HUD.

**Validates: Requirements 6.7**

### Property 13: Runtime positions remain inside the parcel envelope

For all authored entity extents and all runtime pool transforms, the complete visual/collider bounds remain inside `x/z ∈ [0,16]` with the documented model margin, and no runtime spawn is accepted outside that envelope.

**Validates: Requirements 1.3, 1.4, 7.2**

### Property 14: Gate labels reflect gate state rather than fixed art

For any configured checkpoint and selected effect, the displayed gate label and HUD objective are derived from the current gate state; changing the pairing changes the live text without requiring a new gate mesh or texture.

**Validates: Requirements 2.4, 3.5, 6.2**

### Property 15: Terminal transitions stop active combat

For all victory and defeat snapshots, subsequent combat ticks, gate commands, enemy contacts, auto-fire attempts, and boss attacks do not mutate terminal results until retry is called.

**Validates: Requirements 4.8, 5.12, 6.5, 6.6, 6.7**

### Property 16: Animation beats are bounded, observable, and gameplay-neutral

For all valid Animation_Beat triggers, the beat registry selects the declared composite anchors and fixed pool slots, schedules a duration within the beat's requirement, emits exactly one completion event or timer fallback, and leaves Gate_Checkpoint, Enemy_Wave, Boss_Encounter, Divine_Strike, Result_State, input, and reset outcomes unchanged.

**Validates: Requirements 11.1, 11.2, 11.3, 11.4, 11.5, 11.6, 11.7, 11.8, 11.10**

### Property 17: Fixed visuals and runtime pools have bounded ownership

For any sequence of beat events, wave spawns, summons, shots, pulses, defeats, terminal transitions, and retries, every fixed scene-load visual is resolved from Static_Composite_Content, runtime allocation occurs only during fixed-capacity pool initialization, active pool counts never exceed their configured capacities, and no entity is created per frame, shot, pulse, or animation event.

**Validates: Requirements 11.9, 14.1, 14.2, 14.3**

### Property 18: Runway palette, atmosphere, and bounds remain constrained

For all authored and pooled visual states, complete visual extents remain within `x/z ∈ [0,16]`, every atmosphere accent belongs to the declared semantic palette, no more than four non-gameplay atmosphere accents are active simultaneously, and the gold/cyan amplification is enabled only during victory presentation.

**Validates: Requirements 12.1, 12.2, 12.3, 12.4, 12.5, 12.6, 12.7**

### Property 19: Required labels are live, contrast-safe, and audio-independent

For all reachable gate, lane, wave, telegraph, boss, Divine Strike, victory, defeat, and retry states, every required message is produced as live HUD or TextShape data using an allowed font source, has a non-color text or shape cue, fits the desktop/mobile layout contract, and has at least 4.5:1 relative-luminance contrast against its immediate background.

**Validates: Requirements 13.1, 13.2, 13.3, 13.4, 13.5, 13.8**

### Property 20: Motion effects obey the safety budget

For all declared pulse, emissive, scale, opacity, luminance, and transition effects, each transition lasts at least 150 milliseconds, repeated cycles are no faster than two per second, no effect is a full-screen white flash, and any scene-wide luminance change remains localized or dark-to-color while preserving lane, gate, telegraph, and HUD readability.

**Validates: Requirements 13.6, 13.7**

### Property 21: Completion evidence separates build claims from runtime claims

For all Completion_Record instances, Code_Build_Evidence and Runtime_Verification remain separate; headroom measurements cover representative peak states; runtime claims require Explorer screenshots, state/log/performance evidence; and when Explorer_MCP is unavailable, Animation_Coverage, Visual_Runway, Typography_System, motion safety, accessibility, and gameplay-readability statuses are `unavailable` rather than `pass`.

**Validates: Requirements 14.4, 14.5, 14.6, 14.7, 14.8, 14.9, 14.10, 14.11**

## 12. Test strategy summary

Property tests should cover the pure state transitions, gate arithmetic, lane clamping, phase thresholds, telegraph resolution, target selection, pool bounds, reset idempotence, beat scheduling, palette cardinality, parcel bounds, live-label contracts, luminance contrast, motion-safety limits, and evidence-status rules with at least 100 generated cases per property. Example tests should cover the fixed HUD contracts, exact wave composition, asset/entity resolution, and representative visual feedback. Smoke checks should inspect the composite-first ownership, allowed font/asset/environment sources, one-parcel identity, dependency stability, and absence of external assets. Integration tests should cover the real SDK build, Creator Hub/Explorer content metrics, GLB loading, desktop/mobile layout, audio-off readability, and the end-to-end run. Visual and usability checks require retail-camera Explorer screenshots and an uncoached first-time tester; they are not replaced by property tests.

No code or scene files are changed by this design phase. `tasks.md` is intentionally not generated here; the next workflow phase will derive implementation tasks from this design.
