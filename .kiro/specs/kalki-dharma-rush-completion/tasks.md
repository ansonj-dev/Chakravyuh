# Implementation Plan: KALKI: DHARMA RUSH Completion

## Overview

Complete the existing KALKI SDK7 scene as a single-player, three-lane army-builder runner ending in the Kalyuga Asura, the Adharma Titan encounter. This plan is grounded in the authoritative `requirements.md` and `design.md` in this spec directory and the actual workspace at `C:\Users\Administrator\Decentraland\Scenes\KALKI`.

The plan deliberately excludes the stale `fantasy-arena-visual-overhaul` scope, KALI.exe, Dharma-seal objectives, and any 2×2 parcel expansion. It keeps static authored content composite-owned, keeps runtime behavior in `src/`, and uses only the existing GLBs under `assets/scene/models` unless an explicit owner-approved exception is recorded.

**Implementation language:** TypeScript with the existing Decentraland SDK7 project and React-ECS HUD.

**Parcel constraint:** Keep `scene.json` at exactly one parcel, `"0,0"`, with base `"0,0"`; the usable envelope is `x/z ∈ [0,16]`. No layout change is expected. If any implementation step appears to require a parcel, base, spawn, or layout change, stop that step and obtain explicit owner confirmation before editing scene settings. Do not silently shrink the design or expand the scene.

**Execution rule:** Complete milestones in dependency order. After each checkpoint, run the relevant tests before moving on. Tasks marked `*` are optional test/evidence tasks under the Fast Task workflow; core implementation tasks are not optional.

## Tasks

- [ ] 1. Baseline and integration audit
  - Ownership: `src/game/sceneEntities.ts`, `src/game/index.ts`, `tests/`, `package.json` test scripts, read-only checks of `scene.json` and `assets/scene/main.composite`.
  - Depends on: none.

  - [x] 1.1 Create a one-time static entity resolver for the existing composite
    - Add `src/game/sceneEntities.ts` and export it from `src/game/index.ts`.
    - Resolve the authored names for the causeway, rails, Nexus arena, portal, three gate frames, commander, initial Guardians, Titan, boss core, banners, braziers, and crates through `engine.getEntityOrNullByName` or generated `EntityNames`.
    - Treat missing required authored entities as an integration error; allow optional VFX fallbacks to be reported without spawning duplicate static architecture.
    - Keep the resolver read-only with respect to editor-owned transforms.
    - Requirements: 1.3, 2.1, 2.2, 8.1.

  - [x] 1.2 Add the existing-workspace test harness for deterministic runtime tests
    - Add a test command and property-test support using the existing Node test runner and installed tooling; do not add a runtime or development package dependency, external URL, or downloaded asset.
    - Establish `tests/unit`, `tests/integration`, and a shared test helper location that can exercise pure state/controller logic without requiring an Explorer session.
    - Keep generated test output and evidence outside runtime assets.
    - Files: `package.json`, `package-lock.json` only when the chosen existing package manager requires it, and new `tests/**` files.
    - Requirements: 8.3, 9.8; design section 12.

  - [-] 1.3 Add baseline integration assertions for the actual KALKI project
    - Verify one parcel and base `0,0`, the `[0,16]` scene envelope, the existing KALKI identity, and the presence of the composite-owned entity names and 18 existing GLBs.
    - Assert that the stale fantasy-arena scope is not selected by runtime code or completion metadata.
    - Add an explicit guard that fails if a task implementation attempts to alter parcel/base settings without a separate owner-approved record; the expected completion path makes no layout change.
    - Files: `tests/integration/baseline.test.ts` and test helpers only; do not edit `scene.json` in this task.
    - Requirements: 1.1, 1.2, 1.5, 1.6, 2.1, 8.2.

- [~] Checkpoint A - Ensure baseline tests pass, verify the one-parcel guard, and ask the user if questions arise.

- [x] 2. Reconcile gameplay state and gate system
  - Ownership: `src/game/state.ts`, `src/game/config.ts`, `src/game/api.ts`, `src/game/gates.ts`, `src/game/game.ts`, `src/game/reset.ts`.
  - Depends on: 1.1, 1.2, 1.3.

  - [x] 2.1 Reconcile the authoritative state, API, balance, and reset baseline
    - Set the initial logical army to 3, current lane to centre, no upgrades, no enemies, full Titan health, no active telegraph, and no Divine Strike readiness.
    - Define the exact three-lane bounds, logical army cap of 24, visible formation cap of 5 standard Guardians, gate pairings, effect arithmetic, wave counts, Titan thresholds, telegraph reaction floor, run-time cap, and pool capacities in `GAME_CONFIG` rather than duplicating literals.
    - Expose the narrow `GameApi` commands: start, retry, lane selection/movement, gate selection, and Divine Strike.
    - Make reset state complete and idempotent, while preserving compatibility adapters only where existing callers require them.
    - Requirements: 3.1, 3.2, 3.8, 4.1, 5.2, 6.7, 10.1; design sections 2, 3, 8.

  - [x] 2.2 Implement exactly three checkpoint gates with live option state
    - Replace lane-as-effect behavior with checkpoint IDs and the required pairings: `+2`/`DMG +`, `×2`/`SHIELD`, and `+5`/`RATE +`.
    - Apply an active checkpoint exactly once, mark it consumed, emit feedback, and advance on expiry with a neutral result so a miss cannot softlock the run.
    - Keep live values in state/HUD data rather than baked gate-number textures; reject selections outside the running phase or for an already consumed checkpoint.
    - Requirements: 2.4, 3.5, 3.6, 3.7, 3.9.

  - [x] 2.3 Wire start, gate progression, and reset through the single runtime owner
    - Make `GameRuntime` the only mutator of authoritative `GameState`.
    - Advance gates in the update loop, route gate effects through one state transition path, and ensure terminal phases ignore late gate callbacks.
    - Ensure `retry()` resets gate labels, rings, active index, timers, and consumed flags before returning to the idle start state.
    - Requirements: 3.2, 3.6, 3.7, 6.7, 8.1.

  - [x] 2.4 Write property tests for bounded lane state and adapter parity
    - **Property 1: Lane state is bounded and input adapters agree.**
    - Generate numeric lane requests and valid starting lanes; assert clamping to 0/1/2, one-step movement, and equal results for desktop and HUD lane commands.
    - Files: `tests/unit/lane.property.test.ts`.
    - **Validates:** Requirements 3.1, 3.3, 3.4.

  - [x] 2.5 Write property tests for gate arithmetic and idempotence
    - **Property 2: Gate application has correct effect semantics and is idempotent.**
    - Cover every supported effect, army and upgrade caps, one-time consumption, and repeated activation as a no-op.
    - Files: `tests/unit/gates.property.test.ts`.
    - **Validates:** Requirements 3.6, 3.8, 3.9.

  - [x] 2.6 Write property tests for missed checkpoints
    - **Property 3: Missed checkpoints cannot softlock the run.**
    - Generate active checkpoints that expire without a selection; assert a neutral outcome, progression, and an actionable running state.
    - Files: `tests/unit/gates-miss.property.test.ts`.
    - **Validates:** Requirement 3.7.

  - [x] 2.7 Write property tests for live gate labels
    - **Property 14: Gate labels reflect gate state rather than fixed art.**
    - Change configured pairings and selected effects; assert live labels/objectives change from state data without requiring another gate mesh or texture.
    - Files: `tests/unit/gate-labels.property.test.ts`.
    - **Validates:** Requirements 2.4, 3.5, 6.2.

- [~] Checkpoint B - Ensure state, gate, and property tests pass, and ask the user if questions arise.

- [x] 3. Army, formation, and bounded runtime pools
  - Ownership: `src/game/army.ts`, `src/game/primitives.ts`, new `src/game/runtimeVisuals.ts`, and related unit tests.
  - Depends on: 1.1, 2.1, 2.3.

  - [x] 3.1 Add a centralized bounded runtime visual registry
    - Create `RuntimeVisualRegistry` or an equivalent helper with `acquire`, `release`, `hideAll`, and `reset` operations.
    - Allocate fixed capacities for Guardian extras, enemies, tracers, lane warnings, gate rings, hit flashes, Divine Strike visuals, and victory effects; never allocate per frame or per shot.
    - Reuse the existing `primitives.ts` helpers for low-poly fallback effects and keep all runtime transforms scene-local and bounded.
    - Requirements: 4.9, 7.4; design sections 3, 7, 8.

  - [x] 3.2 Implement the logical-army and visible-formation split
    - Bind the authored commander and initial Guardian entities through `sceneEntities.ts`; do not recreate them in TypeScript.
    - Maintain the full logical army for combat/HUD calculations while revealing no more than five standard Guardian slots, with the commander counted separately as the lead actor.
    - Use a fixed extra-Guardian pool backed by `dharma_guardian.glb`, `VisibilityComponent` or another verified visibility path, and bounded formation movement around the current lane.
    - Reset slots to authored/pooled positions and hide extras without changing editor-owned transforms continuously.
    - Requirements: 4.1, 4.2, 4.3, 7.3.

  - [x] 3.3 Add representative army and pool cleanup example tests
    - Verify a new run starts with three logical Guardians, positive gates reveal slots only up to the cap, and logical damage strength is retained above the visible cap.
    - Verify reset and terminal states release or hide every acquired formation/effect slot.
    - Files: `tests/unit/army.test.ts`, `tests/unit/runtimeVisuals.test.ts`.
    - Requirements: 4.1, 4.2, 4.3, 4.9, 7.4.

  - [x] 3.4 Write property tests for logical versus visible army strength
    - **Property 4: Logical army strength and visible formation remain separated.**
    - Generate reachable nonnegative army counts; assert combat/HUD use the full count while visible standard Guardians never exceed five and the commander remains separate.
    - Files: `tests/unit/army.property.test.ts`.
    - **Validates:** Requirements 4.1, 4.2, 4.3, 7.3.

- [ ] 4. Enemy waves and automatic fire
  - Ownership: `src/game/enemies.ts`, `src/game/game.ts`, `src/game/runtimeVisuals.ts`, and combat tests.
  - Depends on: 2.1, 2.3, 3.1, 3.2.

  - [x] 4.1 Implement the bounded Asura wave controller
    - Use `asura_grunt.glb` for the first wave of three grunts and the second wave of two grunts.
    - Use `asura_brute.glb` only when measured headroom permits; otherwise use the configured barricade/primitive resistance fallback without adding an unbounded slot.
    - Resolve contact once, remove the enemy, clamp army damage at the state boundary, emit feedback, and return the slot to the pool.
    - Clear all wave and summon slots on defeat, victory, and retry.
    - Requirements: 4.6, 4.7, 4.9, 7.3.

  - [x] 4.2 Implement deterministic auto-fire and automatic wave-to-boss progression
    - Select the nearest eligible forward target, apply one damage transaction per tick, and use logical army count, damage upgrade, and fire-rate upgrade without a fire button.
    - Reuse one bounded tracer slot or intensity signal; do not create a projectile entity per shot.
    - Pause auto-fire during the configured hit interruption and resume automatically.
    - Enter the next wave after clear and reveal the Titan automatically after wave two; do not require a manual transition.
    - Requirements: 4.4, 4.5, 4.8, 5.1, 5.8.

  - [x] 4.3 Write property tests for nearest-target auto-fire
    - **Property 5: Auto-fire selects one nearest eligible target.**
    - Generate deterministic target sets and assert exactly one nearest eligible target is damaged per tick without input.
    - Files: `tests/unit/autoFire.property.test.ts`.
    - **Validates:** Requirements 4.4, 4.5.

  - [x] 4.4 Write property tests for contact lower bounds
    - **Property 7: Enemy contact preserves the army lower bound.**
    - Generate nonnegative army counts and valid contacts; assert one-time enemy removal, no negative army, and defeat when the count reaches zero.
    - Files: `tests/unit/enemyContact.property.test.ts`.
    - **Validates:** Requirement 4.7.

- [~] Checkpoint C - Ensure army, wave, auto-fire, and pool tests pass, and ask the user if questions arise.

- [ ] 5. Titan phases, telegraphs, and Divine Strike
  - Ownership: `src/game/boss.ts`, `src/game/game.ts`, `src/game/state.ts`, `src/game/reset.ts`, and boss tests.
  - Depends on: 2.1, 3.1, 4.1, 4.2.

  - [~] 5.1 Bind the authored Titan and implement exact health phases
    - Resolve `BOSS_KalyugaAsura` and `VFX_BossCore` from the composite; do not replace the final boss with a primitive sphere.
    - Keep Titan/core hidden or neutral until the boss intro, then show the authored silhouette and health state.
    - Implement Phase I at 100% through 65%, Phase II below 65% through above 25%, and Phase III at or below 25%.
    - Expose and pulse the separate core only in Phase III.
    - Requirements: 5.1, 5.2, 5.9, 2.6; design section 5.

  - [~] 5.2 Implement fair telegraphs, shield-first damage, summons, and Divine-Strike-only finish
    - Schedule Titan Stomp in Phase I with a reaction window of at least 1.0 seconds and explicit danger-region data.
    - Schedule Ember Lane Sweep in Phase II with one or two danger lanes and at least one explicit safe lane; label every attack with text plus a non-color cue.
    - Schedule two or three short-lived Asura summons in Phase II/III using the bounded enemy pool.
    - Resolve safe-lane dodges before impact; consume a shield before army damage on a hit and pause auto-fire for a bounded interval.
    - In Phase III, block ordinary damage from reaching victory, accept exactly one valid Divine Strike, run a bounded collapse/dissolve sequence, shift the portal/arena presentation toward gold/cyan, and transition once to victory with `DHARMA RESTORED`.
    - Requirements: 5.3–5.12, 6.4–6.6, 4.9.

  - [~] 5.3 Integrate boss transitions and complete reset cleanup
    - Make the runtime update order deterministic: gates, enemies, boss telegraph, auto-fire, transitions, visuals, then HUD snapshot.
    - Reset Titan phase/health/core, telegraphs, attack cursor, collapse state, interruption timers, Divine Strike flags, summons, pooled effects, and portal/victory presentation in one guarded operation.
    - Ignore late combat callbacks after victory/defeat until retry.
    - Requirements: 4.8, 5.2, 5.8, 5.10, 5.11, 6.7, 7.4.

  - [~] 5.4 Write property tests for Titan phase thresholds
    - **Property 8: Titan health maps to the required phase thresholds.**
    - Generate health values from zero through maximum and assert the exact 65%/25% boundaries and one-time transitions.
    - Files: `tests/unit/bossPhases.property.test.ts`.
    - **Validates:** Requirements 5.2, 5.9.

  - [~] 5.5 Write property tests for fair telegraph resolution
    - **Property 9: Telegraph resolution is fair and shield-first.**
    - Generate valid stomp/sweep danger and safe lanes; assert at least a 1.0-second warning, no damage on a safe dodge, shield-first consumption on a hit, and bounded auto-fire interruption.
    - Files: `tests/unit/telegraphs.property.test.ts`.
    - **Validates:** Requirements 5.3, 5.4, 5.7, 5.8.

  - [~] 5.6 Write property tests for Divine-Strike-only completion
    - **Property 10: Phase III is Divine-Strike-only and terminal activation is idempotent.**
    - Assert non-Divine damage cannot win Phase III, the first valid Divine Strike runs exactly one finish sequence, and repeated calls are no-ops.
    - Files: `tests/unit/divineStrike.property.test.ts`.
    - **Validates:** Requirements 5.10, 5.11.

  - [~] 5.7 Write property tests for Divine Strike visibility
    - **Property 11: Divine Strike visibility matches readiness.**
    - Assert the action is visible exactly when Phase III is active, the core is exposed, and the action has not been used.
    - Files: `tests/unit/divineStrikeVisibility.property.test.ts`.
    - **Validates:** Requirements 5.9, 6.4.

  - [~] 5.8 Write property tests for terminal-state combat guards
    - **Property 15: Terminal transitions stop active combat.**
    - Generate victory/defeat snapshots and late combat commands; assert no terminal result mutation until retry.
    - Files: `tests/unit/terminalGuards.property.test.ts`.
    - **Validates:** Requirements 4.8, 5.12, 6.5, 6.6, 6.7.

  - [~] 5.9 Write property tests for bounded allocation and reset safety
    - **Property 6: Dynamic entity allocation is bounded and reset-safe.**
    - Generate wave, summon, shot, effect, defeat, and retry sequences; assert capacities are never exceeded, slots are reused, and reset leaves no stale active entity.
    - Files: `tests/unit/runtimePools.property.test.ts`.
    - **Validates:** Requirements 4.9, 7.4.

- [~] Checkpoint D - Ensure Titan, telegraph, Divine Strike, terminal-state, and reset tests pass, and ask the user if questions arise.

- [ ] 6. HUD, input, and mobile bridge
  - Ownership: `src/ui/KalkiUiState.ts`, `src/ui/KalkiHud.tsx`, `src/ui/index.tsx`, `src/ui-behaviors.ts`, `src/game/input.ts`, `src/index.ts`.
  - Depends on: 2.1, 2.3, 5.2, 5.3.

  - [-] 6.1 Extend the immutable game-to-HUD state bridge
    - Add start copy, onboarding, army/lane/run-time fields, gate options/checkpoint progress, objective/feedback, upgrade indicators, Titan name/health/phase, telegraph danger/safe data, Divine Strike readiness, result values, and reset action to the existing bridge.
    - Keep formatting, clocks, easing, and derived values in `src/ui-behaviors.ts`; keep gameplay decisions in `GameRuntime`.
    - Requirements: 3.2, 3.5, 4.1, 5.3, 5.4, 5.9, 6.1–6.8.

  - [~] 6.2 Update the editable React-ECS HUD for start, run, boss, and result states
    - Render `KALKI: DHARMA RUSH`, `THE FINAL DEMON`, onboarding, `BEGIN RUN`, lane controls, live gate values, army/upgrades, Titan health/phase/objective, telegraph wording, `DIVINE STRIKE READY`, `DHARMA RESTORED`, `THE PATH IS CORRUPTED`, `PLAY AGAIN`, and `RETRY`.
    - Keep the root pointer-transparent, attach listeners only to required buttons/panels, use explicit boxes and approximately 48px touch targets, and avoid native-control slots.
    - Make all essential information understandable when audio is muted.
    - Requirements: 2.4, 5.6, 6.1–6.8, 10.2–10.3.

  - [~] 6.3 Wire verified desktop and mobile commands with per-frame deduplication
    - Use verified `IA_LEFT`, `IA_RIGHT`, and `IA_PRIMARY` values from installed typings; add optional action shortcuts only when typings and mobile configuration support them.
    - Route keyboard, lane buttons, start/retry, and Divine Strike through the same `GameApi` methods.
    - Deduplicate a UI binding plus pointer callback in one command sequence so one tap cannot consume a gate or Divine Strike twice.
    - Restore default/native touch controls on every modal close path without creating a second Creator Hub MobileHUD control component.
    - Requirements: 3.3, 3.4, 5.9, 6.4, 6.7, 10.2.

  - [~] 6.4 Add HUD contract and input parity tests
    - Test start/run/boss/victory/defeat visibility, exact required labels, Divine Strike conditional visibility, lane-button parity with keyboard movement, retry wiring, and muted-audio readability data.
    - Files: `tests/unit/hud.test.ts`, `tests/unit/input.test.ts`.
    - Requirements: 3.2–3.4, 5.6, 5.9, 6.1–6.8, 13.8.

  - [~] 6.5 Implement the Typography_System and live TextShape label contract
    - Keep one state-derived source string per title, gate option, lane objective, Auto_Fire instruction, telegraph, Titan health/phase, Divine Strike, victory, defeat, and retry label.
    - Render screen-space copy through the existing React-ECS HUD and reserve short world labels for authored or bounded TextShape anchors; use only supported built-in or already shipped local fonts and no baked gate/result textures.
    - Keep formatting, clocks, and derived text in `src/ui-behaviors.ts`; do not recreate TextShape entities per label update.
    - Requirements: 2.4, 6.1–6.8, 13.1, 13.2, 13.4, 13.8; design section 7.3.

  - [~] 6.6 Enforce desktop/mobile placement, contrast, and audio-off readability
    - Lay out explicit HUD boxes for the 1920×1080 desktop and 1600×720 mobile virtual canvases, keep required labels un-clipped and non-overlapping, use approximately 48 px touch targets, and avoid mobile native-control slots.
    - Add dark backing/outline or equivalent contrast treatment so primary HUD/world text reaches 4.5:1 against its immediate background; keep gate, telegraph, Divine Strike, victory, defeat, and retry cues understandable without audio or color alone.
    - Route lane/start/retry/Divine Strike controls through the existing API without changing the gameplay contract.
    - Requirements: 13.3–13.5, 13.8, 14.7, 14.8; design sections 6, 7.3.

  - [~] 6.7 Write property tests for live labels, layout, contrast, and audio independence
    - **Property 19: Required labels are live, contrast-safe, and audio-independent.** Generate reachable gate, lane, wave, boss, result, and retry states; assert allowed font/source usage, required live strings, non-color cues, desktop/mobile fit, at least 4.5:1 relative-luminance contrast, and preservation of the existing lane, gate, Auto_Fire, telegraph, Divine_Strike, result, and retry command/readability contract.
    - Files: `tests/unit/typography.property.test.ts`, `tests/unit/hudLayout.property.test.ts`.
    - **Validates:** Requirements 13.1–13.5, 13.8.

- [ ] 7. Runtime visual polish with existing GLBs and composite-first ownership
  - Ownership: `assets/scene/main.composite`, `assets/scene/entity-names.ts`, `src/game/sceneEntities.ts`, `src/game/army.ts`, `src/game/enemies.ts`, `src/game/boss.ts`, `src/game/primitives.ts`, and visual integration tests.
  - Depends on: 1.1, 3.2, 4.1, 5.2, 6.2.

  - [~] 7.1 Reconcile static ownership and existing GLB references
    - Keep causeway, rails, Nexus arena, portal, gate frames, commander, initial Guardians, Titan, boss core, banners, braziers, crates, and any fixed lights present at scene load authored in `assets/scene/main.composite`.
    - Use the Creator Hub MCP for edits when available. If the Hub is closed and unavailable, use the composite fallback only after confirming the scene is not open in the Creator Hub and preserving edit-mode node registration.
    - Do not add static architecture, lights, or decoration through `engine.addEntity()`.
    - Do not alter `scene.json` parcels, base, spawn layout, or bounds. If a layout change appears necessary, stop and obtain explicit owner confirmation; the expected path is to proceed without one.
    - Requirements: 1.1–1.4, 2.1–2.3, 7.2.

  - [~] 7.2 Wire role-based runtime visuals and bounded fallback effects
    - Reuse the existing `dharma_guardian.glb`, `asura_grunt.glb`, optional `asura_brute.glb`, `kalyuga_adharma_titan.glb`, `vfx_boss_core.glb`, `vfx_lane_warning.glb`, `vfx_energy_tracer.glb`, and `vfx_gate_ring.glb` by source path rather than creating duplicate assets.
    - Use cobalt/gold Guardians, rust-red Asuras, an obsidian/molten-orange Titan, high-contrast gate cues, dark road contrast, and turquoise environmental accents through verified material/primitive paths.
    - Prefer primitives or emissive proxies for optional tracer/ring/brute/extra-slot effects when metrics require it; record any unsupported material/animation/effect capability instead of hiding the fallback.
    - Keep Titan visibly larger than a Guardian and keep the chest core separately controllable.
    - Requirements: 2.1–2.6, 5.1, 5.12, 7.3–7.5, 8.6.

  - [~] 7.3 Write property tests for the parcel envelope
    - **Property 13: Runtime positions remain inside the parcel envelope.**
    - Generate authored extents and runtime pool transforms; assert complete visual/collider bounds remain within `[0,16] × [0,16]` and reject out-of-envelope spawns.
    - Files: `tests/integration/parcelBounds.property.test.ts`.
    - **Validates:** Requirements 1.3, 1.4, 7.2.

  - [~] 7.4 Implement the `AnimationBeat` registry and `BeatController`
    - Add `AnimationBeatSpec` data for exactly `Causeway_Intro`, `Gate_Frame_Ring`, `Guardian_Formation`, `Asura_Advance_Defeat`, `Titan_Core_Telegraph`, `Divine_Strike`, `Portal_Activation`, and `Victory_Transition`.
    - Implement `BeatController` dispatch from gameplay events, fixed authored-anchor/pool ownership, one completion event per trigger, and timer fallbacks; do not create entities during a beat.
    - Keep `src/game/visuals/beatRegistry.ts`, `src/game/visuals/visualRegistry.ts`, and `src/game/visuals/sceneEntities.ts` consistent with composite-first ownership and the existing `RuntimeVisualRegistry` contract.
    - Requirements: 11.1, 11.9, 11.10, 14.1–14.3; design sections 4, 7.1.

  - [~] 7.5 Add bounded tween/dt motion and `MotionSafetyBudget` enforcement
    - Implement the declarative `MotionSafetyBudget` gate with minimum 150 ms pulse transitions, minimum 500 ms repeat intervals, no full-screen white flash, and at most one active scene-wide luminance change.
    - Use plain verified `Tween` transitions or capped `dt` drivers only; avoid `Animator` and `TweenSequence` for gameplay-critical motion, and clamp `dt` so stalled frames cannot skip telegraphs or create extra effects.
    - Reject unsafe pulse specs before scheduling, keep luminance changes localized or dark-to-color, and preserve lane, gate, telegraph, and HUD readability.
    - Requirements: 11.2–11.8, 13.6, 13.7; design sections 7.1, 7.4, 8.

  - [~] 7.6 Integrate `Causeway_Intro` and `Gate_Frame_Ring`
    - Drive one 300–1,500 ms causeway/lane-transition cue on start and lane change without moving editor-owned architecture.
    - Drive a distinct 200–1,200 ms ring/frame state for gate activation, selection, expiry, and consumption, using the fixed ring pool and live gate labels rather than baked textures.
    - Keep the existing gate progression and lane-selection mechanics unchanged; release ring slots after completion or reset.
    - Requirements: 11.2, 11.3, 11.9, 12.1–12.5; design table in section 7.1.

  - [~] 7.7 Integrate `Guardian_Formation` and `Asura_Advance_Defeat`
    - Animate commander and pooled Guardian slots within 800 ms on logical-army or lane changes while preserving the five-standard-Guardian cap and commander lead.
    - Animate bounded Asura advance and defeat feedback, release or hide each enemy slot within 2 seconds, and keep the first/second wave composition unchanged.
    - Use existing Guardian/Asura GLBs or primitive proxies selected by the budget fallback order; never allocate per frame or per defeat.
    - Requirements: 11.4, 11.5, 11.9, 12.4, 14.2–14.4; design table in section 7.1.

  - [~] 7.8 Integrate `Titan_Core_Telegraph` and `Divine_Strike`
    - Animate the authored Titan, separate boss core, and danger markers on reveal, phase changes, and telegraph start; keep the core exposed only in Phase III and keep attack labels/safe lanes synchronized with the HUD.
    - Implement one bounded Divine Strike beam/core-hit/collapse sequence of no more than 3 seconds, with a timer fallback that cannot wedge victory or duplicate the finish.
    - Preserve explicit danger/safe resolution, shield-first damage, Divine-Strike-only Phase III completion, and terminal guards.
    - Requirements: 11.6, 11.7, 11.9, 13.2, 14.6, 14.8; design sections 5, 7.1.

  - [~] 7.9 Integrate `Portal_Activation` and `Victory_Transition`
    - Activate the authored portal/backdrop and complete the gold/cyan presentation shift within 4 seconds after Divine Strike while showing `DHARMA RESTORED`.
    - Release victory fragments/pulses before the terminal snapshot, keep the corruption-to-victory shift localized, and preserve `PLAY AGAIN`, defeat, and retry behavior.
    - Requirements: 11.8, 11.9, 12.6, 13.7, 14.6, 14.8; design table in section 7.1.

  - [~] 7.10 Implement the constrained Visual_Runway material and environment contract
    - Apply the existing dark cobalt/indigo runway, cyan/turquoise guidance, gold Dharma/victory, rust-red Asura, and molten-orange Titan-core tokens through shared supported PBR/emissive materials or primitive proxies.
    - Configure only supported existing skybox, sun, fog, environment, light, and GLB resources; add no new model, image, texture, audio, video, font, URL, package, or dependency.
    - Keep fixed architecture and all pooled visual extents inside `x/z ∈ [0,16]`, cap non-gameplay background atmosphere at four simultaneous accent colors, and reserve gold/cyan amplification for victory.
    - Requirements: 12.1–12.7, 14.1–14.5; design sections 7.2, 7.5, 9.

  - [~] 7.11 Add property tests for animation coverage and fixed ownership
    - **Property 16: Animation beats are bounded, observable, and gameplay-neutral.** Generate valid beat triggers and assert declared durations, fixed pool/anchor use, exactly one completion or timer fallback, and unchanged gameplay outcomes.
    - **Property 17: Fixed visuals and runtime pools have bounded ownership.** Generate beat, wave, shot, pulse, terminal, and retry sequences; assert fixed visuals resolve from composite names, capacities are never exceeded, and no entity is created per frame, shot, pulse, or beat.
    - Files: `tests/unit/animationBeats.property.test.ts`, `tests/unit/compositeOwnership.property.test.ts`.
    - **Validates:** Requirements 11.1–11.10, 14.1–14.3.

  - [~] 7.12 Add property tests for runway palette, atmosphere, bounds, and motion safety
    - **Property 18: Runway palette, atmosphere, and bounds remain constrained.** Assert declared semantic colors, at most four non-gameplay atmosphere accents, victory-only gold/cyan amplification, existing-asset-only sources, and in-bounds extents.
    - **Property 20: Motion effects obey the safety budget.** Generate pulse/transition schedules and assert 150 ms minimum transitions, no faster-than-2 Hz repeats, no full-screen white flash, and localized readable luminance changes.
    - Files: `tests/unit/runwayPalette.property.test.ts`, `tests/unit/motionSafety.property.test.ts`.
    - **Validates:** Requirements 12.1–12.7, 13.6, 13.7.

- [ ] 8. Build, asset, and `.dclignore` checks
  - Ownership: new `scripts/validate-kalki-assets.mjs` or equivalent test helper, `tests/integration/build-integrity.test.ts`, `.dclignore` only if a narrowly scoped exclusion correction is required, `package.json` scripts only when needed.
  - Depends on: 1.3, 4.2, 5.3, 6.3, 7.1, 7.2.

  - [x] 8.1 Add an asset and runtime-reference validator for the existing Build Pack
    - Validate all referenced GLBs are non-empty binary GLBs with no missing external texture dependencies, no accidental authoring-only file references, and no unverified Draco/meshopt assumption.
    - Check every `GltfContainer` source points to an existing file under `assets/scene/models`, and check collision masks remain intentional because the manifest has no `_collider` meshes.
    - Confirm Build Pack documentation, reference images, concept art, Blender sources, previews, manifests, and integration notes remain non-runtime inputs.
    - Requirements: 2.7, 2.8, 8.4, 8.6.

  - [x] 8.2 Verify deployment filtering and preserve runtime inputs
    - Assert `.dclignore` excludes `Kalki_Dharma_Rush_Build_Pack`, documentation/source folders, previews, maps, lock/config files, and authoring formats while retaining required runtime assets under `assets/scene/models`.
    - Change `.dclignore` only if the validator finds a real mismatch; do not add broad patterns that hide runtime GLBs.
    - Requirements: 2.7, 2.8, 8.4.

  - [-] 8.3 Add the SDK7 build-integrity check
    - Assert `src/index.ts` exports `main()` and reaches `setupUi`, `getGameApi`, callback registration, and the state subscription.
    - Assert installed `@dcl/sdk`/`@dcl/js-runtime` versions remain aligned with the existing lockfile unless separately owner-approved; do not upgrade dependencies as part of this feature.
    - Run `npm run build` from the scene root and require zero type and bundling errors.
    - Keep build success separate from claims about in-world controls, visuals, timing, and performance.
    - Requirements: 8.1–8.5.

  - [~] 8.4 Add static visual-polish and dependency-scope checks
    - Inspect the BeatController/AnimationBeat registry, MotionSafetyBudget declarations, material/environment tokens, Typography_System font sources, and runtime visual registry for unsupported APIs, unbounded allocations, full-screen white flashes, or unsafe intervals.
    - Assert the registry contains exactly the eight named Animation_Beats, every referenced model remains under `assets/scene/models`, every static fixed visual is composite-owned, no external asset/URL/package/dependency is introduced, and `.dclignore` keeps authoring-only Build Pack files out of runtime output.
    - Run the existing `npm run build` after these static checks; treat its result as compile/bundle evidence only and do not use it to pass runtime-only visual or interaction criteria.
    - Files: `tests/integration/visualPolishStatic.test.ts` and the existing asset validator only; do not modify code or scene assets in this validation task.
    - Requirements: 11.1, 11.9, 12.3–12.4, 13.1, 13.6–13.7, 14.1–14.3, 14.9.

  - [~] 8.5 Add completion-evidence schema checks for build versus runtime claims
    - Validate that Code_Build_Evidence contains build output, static composite/asset inspection, and static metrics, while Runtime_Verification contains only Explorer screenshots, logs, actions, state reads, and performance data.
    - Require `unavailable` rather than `pass` for animation, runway, typography, motion safety, accessibility, and gameplay-readability claims when Explorer is absent.
    - Files: `tests/integration/evidenceSchema.test.ts` and the existing completion-record validator.
    - Requirements: 8.5–8.6, 9.7–9.9, 14.6–14.11.

- [~] Checkpoint E - Ensure HUD/input tests, build checks, asset validation, and `.dclignore` checks pass, and ask the user if questions arise.

- [ ] 9. Creator Hub metrics and budget evidence
  - Ownership: read-only Creator Hub scene state plus generated `verification/creator-hub-metrics.json` or the project’s agreed evidence location; no parcel/layout edits.
  - Depends on: 7.1, 7.2, 8.1, 8.3.

  - [~] 9.1 Capture static and representative live Creator Hub metrics
    - Capture triangles, entities, bodies, materials, textures, and out-of-bounds entities after static integration and at representative wave, boss, Divine Strike, and victory content states where the connected tool exposes them.
    - Require headroom of 8,500 triangles, 120 active entities, 150 bodies, 18 materials, and 1 texture, plus hard limits of 10,000/200/300/20/10 and zero out-of-bounds entities.
    - If the Bevy Creator Hub renderer reports hardcoded zero content metrics, record that limitation and do not interpret zeros as proof of an empty scene; use Explorer content stats for runtime budget evidence when available.
    - Requirements: 1.4, 7.1, 7.2, 7.5, 7.6.

  - [~] 9.2 Add a budget acceptance gate to the validation path
    - Fail the validation output when a captured metric exceeds headroom, even if it remains under the hard limit.
    - Report which required visual or gameplay change must be reduced, pooled, hidden, or replaced with a primitive fallback before proceeding.
    - Files: `scripts/check-kalki-budget.mjs` and `verification/creator-hub-metrics.json`.
    - Requirements: 2.1, 7.1, 7.2, 7.5, 7.6.

  - [~] 9.3 Capture peak-state metrics for Animation_Coverage and visual polish
    - Record Creator Hub metrics, or the documented Explorer content-stat fallback, at static load, wave peak, boss peak, Divine Strike, and victory peak.
    - Include triangles, active entities, bodies/meshes, materials, textures, draw calls, and out-of-bounds count; compare every peak with both 8,500/120/150/18/1 headroom and 10,000/200/300/20/10 hard limits.
    - Include fixed beat pools, runway atmosphere, Typography_System anchors, and victory effects in the measured peak; document any renderer limitation instead of treating hardcoded zeros as proof.
    - Files: `verification/creator-hub-metrics.json` and `verification/peak-state-metrics.json`.
    - Requirements: 7.1–7.6, 11.9, 12.5, 14.4–14.5; design section 7.5.

  - [~] 9.4 Validate budget fallback decisions without changing scene layout
    - Apply and record the design fallback order only when a measured peak exceeds headroom: reuse, pool/cap, hide nonessential crates/braziers/banners/ornament, replace optional effects with emissive primitives, then reduce noncritical atmosphere.
    - Keep the runway, rails, gate frames, Titan/core, portal, commander, initial Guardians, one parcel, zero out-of-bounds entities, and gameplay/readability cues intact; mark the visual-polish change incomplete if headroom remains exceeded.
    - Files: `verification/budget-fallbacks.json` and `scripts/check-kalki-budget.mjs`.
    - Requirements: 1.1–1.4, 7.1, 7.5, 12.5, 14.4–14.5.

- [ ] 10. Explorer MCP runtime verification and evidence
  - Ownership: generated `verification/explorer/**` evidence files only; do not change scene layout or implementation while collecting evidence except for a clearly isolated bug fix that returns to the earlier milestone and reruns its checks.
  - Depends on: 8.3, 9.1, 9.2.

  - [~] 10.1 Establish Explorer readiness and enforce the unavailable-runtime stop condition
    - Launch or connect to the actual scene through Explorer MCP only when the endpoint is available, then poll until the scene reports ready before evaluating gameplay.
    - Read player state and recent scene logs before driving controls; preserve the retail camera mode and never use a free camera as the only proof.
    - **Explicit stop condition:** if Explorer MCP tools are absent, the endpoint refuses connections, or the scene never reaches ready after the documented setup/reconnect path, stop all runtime verification. Do not substitute source inspection, build output, Creator Hub metrics, or screenshots from another run for runtime evidence. Mark runtime behavior, screenshots, logs, performance, timing, controls, and completion as `unavailable` and continue only with the evidence record.
    - Files: `verification/explorer/readiness.json` and `verification/explorer/logs/`.
    - Requirements: 9.1, 9.7–9.9; design section 10.

  - [~] 10.2 Capture a successful retail-camera run and critical gameplay evidence
    - Demonstrate a run of five minutes or less with all three checkpoints, a deliberate safe-lane dodge, wave 1, wave 2/optional brute, Titan reveal, all three phases, Divine Strike, victory, and retry.
    - Capture named screenshots and matching state reads for start, every gate decision, grown squad, both waves, Titan reveal, stomp, sweep/safe lane, summon, Phase II, Phase III core exposure, Divine Strike, victory portal, and retry reset.
    - Capture runtime logs with sequence paging and record every unhandled error, asset-load failure, failed input action, duplicate-gate anomaly, unexpected phase transition, and reset anomaly.
    - Capture content/performance statistics during wave peak, boss peak, Divine Strike, and victory, including active-combat average FPS; require at least 30 FPS and both headroom and hard-limit checks.
    - Files: `verification/explorer/success/`, including screenshots, state snapshots, logs, and performance samples.
    - Requirements: 5.1–5.12, 7.1–7.6, 9.1–9.5, 10.1–10.3.

  - [~] 10.3 Capture defeat, retry, duplicate-gate, and terminal-guard evidence
    - Exercise a deliberate defeat route and retry, and compare the idle baseline after retry with the initial state.
    - Activate a checkpoint twice and show the second activation does not change army count, upgrades, shield, fire rate, feedback result, or gate consumption.
    - Exercise late combat/gate/Divine Strike commands after victory and defeat and record that terminal state remains unchanged until retry.
    - Files: `verification/explorer/defeat-retry.json`, `verification/explorer/duplicate-gate.json`.
    - Requirements: 3.9, 6.5–6.7, 9.6.

  - [~] 10.4 Capture readability and mobile-input evidence
    - Verify lane controls, start/retry, Divine Strike, gate effects, telegraphs, phase changes, victory, defeat, and retry remain understandable with audio disabled.
    - Verify HUD lane buttons produce the same state transitions as supported desktop input and that contextual controls appear only in valid phases.
    - Record whether an uncoached first-time tester can identify the required actions; do not convert an unavailable or unperformed test into a pass.
    - Files: `verification/explorer/readability-mobile.json` and associated screenshots/logs.
    - Requirements: 3.3, 3.4, 5.6, 6.1–6.8, 10.2, 10.5, 13.8.

  - [~] 10.5 Finalize runtime evidence state and restore the retail camera
    - Restore third-person unless the scene deliberately forces another retail mode, and record the final player/camera state.
    - Keep screenshot evidence, state/entity reads, logs, and performance statistics cross-referenced; one evidence channel cannot replace another for a critical claim.
    - Mark every unavailable, failed, unsupported, or unverified capability explicitly.
    - Files: `verification/explorer/final-state.json`.
    - Requirements: 8.5, 8.6, 9.8, 9.9, 10.6.

  - [~] 10.6 Capture Explorer evidence for all Animation_Beats
    - In the retail camera, capture screenshots and matching state/log records for `Causeway_Intro`, `Gate_Frame_Ring`, `Guardian_Formation`, `Asura_Advance_Defeat`, `Titan_Core_Telegraph`, `Divine_Strike`, `Portal_Activation`, and `Victory_Transition`.
    - Cross-check each beat's trigger, duration, completion/timer fallback, fixed anchor or pool usage, and gameplay-neutral outcome; record missing or unsupported visual capability as `unavailable`.
    - Files: `verification/explorer/animation-beats/`.
    - Requirements: 11.1–11.10, 14.6, 14.8, 14.10.

  - [~] 10.7 Capture desktop/mobile runway, typography, contrast, and audio-off evidence
    - Capture the Visual_Runway, sky/environment, gate labels, live TextShape/HUD labels, lane controls, telegraph labels, Divine Strike, victory, defeat, and retry in the minimum desktop 1,280×720 evidence size and the supported mobile viewport.
    - Verify no clipping, overlap, scene occlusion, unsafe native-control placement, color-only cue, or audio dependency; record representative 4.5:1 contrast measurements and whether an uncoached tester can identify the required actions.
    - Files: `verification/explorer/readability/desktop/`, `verification/explorer/readability/mobile/`, and `verification/explorer/readability-summary.json`.
    - Requirements: 13.1–13.8, 14.7–14.8.

  - [~] 10.8 Capture motion-safety and peak performance evidence
    - Capture the fastest repeated pulse, telegraph impact, Divine Strike, and victory transition with audio disabled; confirm no full-screen white flash, no pulse faster than 2 Hz, no transition shorter than 150 ms, and readable lane/gate/telegraph/HUD cues.
    - Capture runtime logs and performance/content statistics at wave peak, boss peak, Divine Strike, and victory; require average active-combat FPS of at least 30 and record triangles, entities, bodies, materials, textures, draw calls, and out-of-bounds count.
    - Files: `verification/explorer/motion-safety/` and `verification/explorer/performance/`.
    - Requirements: 7.1–7.6, 13.6–13.7, 14.4–14.11; design sections 7.4, 7.5, 10.

- [~] Checkpoint F - Ensure runtime evidence is complete or explicitly unavailable, restore the retail camera, and ask the user if questions arise.

- [ ] 11. Final Completion_Record
  - Ownership: generated `verification/Completion_Record.md` (or the repository’s agreed completion-record path) and its linked machine-readable evidence; do not modify runtime code in this milestone.
  - Depends on: 8.3, 9.1, 9.2, 10.1–10.5.

  - [~] 11.1 Generate the separate build and runtime completion record
    - Include `Code_Build_Evidence` with source/integration checks, passing `npm run build`, asset and `.dclignore` checks, composite/scene bounds, and Creator Hub metrics.
    - Include `Runtime_Verification` with Explorer readiness, screenshots, state reads, logs, gameplay actions, content/performance statistics, timing, duplicate-gate behavior, defeat/retry, and camera restoration.
    - Give each section an explicit `pass`, `fail`, or `unavailable` status; list known limitations, unsupported SDK/renderer/input/animation/audio/effect capabilities, and deferred P2 polish.
    - State the one-parcel identity and that no layout change was made. If any layout proposal occurred, link the explicit owner confirmation before treating it as applied.
    - Requirements: 1.1–1.6, 8.5–8.6, 9.7–9.9, 10.4–10.6.

  - [~] 11.2 Enforce the completion label gate
    - Mark the feature complete only when the build section passes, headroom-compliant static evidence is present, and the Explorer runtime section passes. If Explorer MCP is unavailable or runtime evidence is incomplete, keep the feature label unverified/unavailable even when all source, build, and static metric checks pass.
    - Files: `verification/Completion_Record.md` and `scripts/check-completion-record.mjs`.
    - Requirements: 9.7–9.9, 10.6, 14.11.

  - [~] 11.3 Add the Requirements 11–14 evidence matrix to the Completion_Record
    - Link every Animation_Beat, Visual_Runway/material/environment, Typography_System, desktop/mobile readability, MotionSafetyBudget, composite ownership, peak-state budget, and Explorer evidence result to its source test, metric, screenshot, log, or performance sample.
    - Keep Code_Build_Evidence and Runtime_Verification in separate pass/fail/unavailable sections; list any deferred P2 polish, unsupported capability, failed check, or unavailable Explorer evidence without upgrading its status.
    - Require the one-parcel/no-layout-change statement and confirm no new dependency or external asset was used.
    - Files: `verification/Completion_Record.md`, `verification/requirements-11-14-matrix.json`, and `scripts/check-completion-record.mjs`.
    - Requirements: 1.1–1.4, 8.5–8.6, 9.7–9.9, 11.1–11.10, 12.1–12.7, 13.1–13.8, 14.1–14.11.

## Notes

- Tasks marked with `*` are optional test/evidence tasks and can be skipped for a faster MVP, but skipping them does not waive the acceptance criteria they cover when the feature is labeled complete.
- Every task names its file ownership. Do not let parallel workers write the same file in the same dependency wave.
- Static objects already present at scene load belong in `assets/scene/main.composite`; TypeScript owns state, systems, UI synchronization, and fixed-capacity runtime entities only.
- Use the existing 18 GLBs. Do not download new external assets or promote Build Pack authoring files to runtime assets without owner approval and an asset check.
- The one-parcel boundary is fixed. An apparent need for a layout change is a stop condition requiring owner confirmation; the expected implementation must avoid one.
- Build evidence and runtime evidence are separate. A successful build or static metric capture cannot prove in-world visuals, controls, timing, or performance.
- If Explorer MCP is unavailable, stop runtime verification at task 10.1, record `Runtime_Verification: unavailable`, and do not claim completion.

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1", "1.2", "8.1"] },
    { "id": 1, "tasks": ["1.3", "2.1", "3.1", "8.2"] },
    { "id": 2, "tasks": ["2.2", "2.4", "3.2", "8.3"] },
    { "id": 3, "tasks": ["2.3", "2.5", "2.6", "2.7", "3.3", "4.1"] },
    { "id": 4, "tasks": ["3.4", "4.2", "4.3", "4.4", "6.1", "7.1"] },
    { "id": 5, "tasks": ["5.1", "6.2", "6.3"] },
    { "id": 6, "tasks": ["5.2", "5.4", "5.5", "5.6", "5.7", "5.8", "5.9", "6.4", "7.3"] },
    { "id": 7, "tasks": ["5.3", "7.2"] },
    { "id": 8, "tasks": ["6.5", "7.4", "7.10"] },
    { "id": 9, "tasks": ["6.6", "7.5", "8.5"] },
    { "id": 10, "tasks": ["6.7", "7.6", "8.4"] },
    { "id": 11, "tasks": ["7.7"] },
    { "id": 12, "tasks": ["7.8"] },
    { "id": 13, "tasks": ["7.9"] },
    { "id": 14, "tasks": ["7.11", "7.12"] },
    { "id": 15, "tasks": ["9.1"] },
    { "id": 16, "tasks": ["9.2"] },
    { "id": 17, "tasks": ["9.3", "10.1"] },
    { "id": 18, "tasks": ["9.4", "10.2", "10.3", "10.4"] },
    { "id": 19, "tasks": ["10.6", "10.7", "10.8"] },
    { "id": 20, "tasks": ["10.5"] },
    { "id": 21, "tasks": ["11.1"] },
    { "id": 22, "tasks": ["11.2"] },
    { "id": 23, "tasks": ["11.3"] }
  ]
}
```
