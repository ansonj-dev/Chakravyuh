# Requirements Document

## Introduction

This document defines completion requirements for **KALKI: DHARMA RUSH — THE FINAL DEMON**, the existing Decentraland SDK7 scene at `c:\Users\Administrator\Decentraland\Scenes\KALKI`.

The requirements reconcile the current project with `Kalki_Dharma_Rush_Build_Pack/KALKI_DHARMA_RUSH_MASTER_PROMPT.md`, the build-pack README, the asset manifest, and the Decentraland integration notes. The completion target is a polished, single-player, three-lane army-builder runner that leads to a readable multi-phase boss encounter and a reliable victory or defeat/retry result.

The current baseline is one 16 m × 16 m parcel at `(0,0)`, SDK7 with a reported 7.35.0 baseline, 18 Blender GLBs under `assets/scene/models`, 16 static Creator Hub entities, and live metrics of 7,930/10,000 triangles, 16/200 entities, 47/300 bodies, 11/20 materials, and 0/10 textures. The baseline build passes. Explorer MCP runtime verification previously failed because the Explorer endpoint did not answer; runtime behavior therefore remains unverified until an actual Explorer run produces evidence.

Requirements 11–14 define the clarified visual-polish expansion. Those requirements supersede vague visual-polish wording elsewhere in this document while preserving the existing gameplay contract, one-parcel boundary, asset set, and evidence separation.

This artifact supersedes `.kiro/specs/fantasy-arena-visual-overhaul` for the current KALKI project. The superseded artifact's 2×2 parcel expansion, KALI.exe boss, Dharma-seal encounter, and visual-overhaul-only scope do not apply to this feature. This feature does not authorize parcel expansion, a different boss, or a different scene identity.

## Glossary

- **Scene**: The SDK7 project rooted at `c:\Users\Administrator\Decentraland\Scenes\KALKI`.
- **Scene_Config**: The parcel, base, spawn, permission, and feature metadata in `scene.json`.
- **Game_Runtime**: The TypeScript gameplay modules reachable from `src/index.ts`, including state, input, gates, army, enemies, boss, reset, and runtime visual systems.
- **HUD**: The React-ECS screen-space interface in `src/ui` and its state bridge in `src/ui-behaviors.ts`.
- **Master_Prompt**: `Kalki_Dharma_Rush_Build_Pack/KALKI_DHARMA_RUSH_MASTER_PROMPT.md`.
- **Build_Pack**: The documentation, reference images, concept art, Blender source, previews, manifest, and integration notes in `Kalki_Dharma_Rush_Build_Pack`.
- **Runtime_Asset**: A GLB, material, audio file, or other resource imported by the Scene for gameplay or presentation at runtime.
- **Runtime_Asset_Set**: The bounded collection of Runtime_Asset resources actually referenced by the Scene or Build_Output.
- **Build_Pack_Non_Runtime_File**: A Build_Pack file that is documentation, a reference image, concept art, Blender source, preview render, manifest, or integration note rather than a Runtime_Asset.
- **Build_Output**: The generated scene bundle and deployment payload produced from the Scene.
- **Gate_Checkpoint**: One gameplay decision point with two readable gate alternatives and a one-time selection outcome.
- **Gate_System**: The Game_Runtime subsystem that creates, labels, selects, consumes, and resets Gate_Checkpoint instances.
- **Gate_Effect**: A supported gate outcome: `+2`, `×2`, `+5`, `DMG +`, `SHIELD`, `RATE +`, or `−3`.
- **Logical_Army_Count**: The gameplay count used by damage, survival, and HUD calculations.
- **Visible_Formation**: The capped set of rendered Dharma Guardian instances representing the Logical_Army_Count.
- **Auto_Fire**: The automatic squad attack that damages an eligible enemy or boss target without a separate fire button.
- **Auto_Fire_System**: The Game_Runtime subsystem that selects Auto_Fire targets, applies deterministic damage, and manages bounded tracer feedback.
- **Enemy_Wave**: The short Asura encounter before the Boss_Encounter.
- **Boss_Encounter**: The Kalyuga Asura, the Adharma Titan, encounter with three health phases and telegraphed attacks.
- **Boss_Telegraph**: A visible warning that identifies an attack and its dangerous lane or region before impact.
- **Divine_Strike**: The player-triggered finishing action available during the boss core-exposed phase.
- **Result_State**: The `victory` or `defeat` state shown after the Boss_Encounter.
- **Scene_Metrics**: Live Creator Hub metrics for triangles, entities, bodies, materials, textures, and out-of-bounds entities.
- **Hard_Parcel_Budget**: The one-parcel limits of 10,000 triangles, 200 entities, 300 bodies, 20 materials, and 10 textures.
- **Headroom_Budget**: The completion target of at most 8,500 triangles, 120 active entities, 150 bodies, 18 materials, and 1 texture.
- **Build_Check**: The result of running `npm run build` from the Scene root.
- **Project_Configuration**: The Scene package, lockfile, TypeScript configuration, and installed SDK7 dependency set.
- **Explorer_MCP**: The connected Decentraland Explorer automation endpoint used to load, play, inspect, screenshot, log, and measure the running Scene.
- **Runtime_Verification**: Evidence collected from an actual Explorer_MCP run, including screenshots, runtime logs, gameplay actions, and performance statistics.
- **Code_Build_Evidence**: Evidence from source inspection, `Build_Check`, static asset inspection, and Scene_Metrics without an in-world run.
- **Visual_Art_Direction**: The runtime presentation rules for palette, silhouettes, contrast, readable gameplay signals, and visual priority.
- **Completion_Scope**: The authoritative game identity, feature boundaries, parcel boundary, and excluded legacy scope for this feature.
- **Completion_Record**: The final record that separately reports Code_Build_Evidence and Runtime_Verification and states any unavailable evidence.
- **Static_Composite_Content**: Scene-load content authored in `assets/scene/main.composite`, including fixed models, primitives, lights, text anchors, gate frames, portal, Titan, core, commander, initial Guardians, and background props.
- **Animation_Beat**: One named, bounded presentation transition with a defined trigger, duration, affected authored or pooled entities, and completion state.
- **Animation_Coverage**: The set of eight named Animation_Beats required by Requirement 11 and the evidence that each beat is observable.
- **Visual_Runway**: The mythic-tech neon sky, road, rails, lane markers, gate sequence, and Nexus presentation contained inside the existing one-parcel causeway route.
- **Typography_System**: Supported SDK7 HUD, React-ECS UI, and TextShape presentation using the installed SDK7 font support or an already shipped local font, without a new external font asset or URL.
- **Motion_Safety_Budget**: The presentation limits of no full-screen white flash, no repeated pulse faster than 2 cycles per second, and no single pulse transition shorter than 150 milliseconds.
- **Visual_Polish_Scope**: Presentation-only changes to animation, atmosphere, materials, typography, composition, and feedback that do not add gameplay mechanics, gameplay entities, objectives, inputs, or progression systems.
- **Desktop_Viewport**: The desktop Explorer_MCP viewport used for Runtime_Verification, with a minimum evidence size of 1,280 × 720 pixels.
- **Mobile_Viewport**: The supported mobile Explorer_MCP viewport used for Runtime_Verification with touch controls enabled.
- **Emissive_PBR_Material**: A supported SDK7 or existing Scene material that combines physically based surface properties with self-lit color for localized neon accents.

## Requirements

### Requirement 1: Preserve the current scene boundary and identity

**User Story:** As the scene owner, I want the completion work to fit the existing parcel, so that the deployment footprint and authored scene remain under my control.

#### Acceptance Criteria

1. THE Scene_Config SHALL retain exactly one parcel `"0,0"` with base `"0,0"`.
2. IF completion work proposes a parcel, base, or scene-layout change, THEN THE Completion_Record SHALL show explicit owner approval before the change is applied.
3. THE Scene SHALL keep every gameplay-critical visual, trigger, collider, and runtime spawn position within the current 16 m × 16 m scene bounds.
4. WHEN Scene_Metrics are captured, THE Scene SHALL report zero entities outside the current parcel bounds.
5. THE Completion_Scope SHALL identify KALKI: DHARMA RUSH, Dharma Guardians, Asura enemies, and Kalyuga Asura, the Adharma Titan as the authoritative game identity.
6. THE Completion_Scope SHALL exclude the superseded fantasy-arena visual-overhaul scope, the KALI.exe boss, Dharma-seal objectives, and any 2×2 parcel expansion.

### Requirement 2: Integrate the existing visual package without shipping authoring material

**User Story:** As a player, I want a distinct mythic-tech causeway, readable gates, recognizable Guardians, Asuras, and a memorable Titan, so that the game feels authored and competition-ready.

#### Acceptance Criteria

1. THE Runtime_Asset_Set SHALL select only the existing GLBs under `assets/scene/models` needed for the causeway, rails, Nexus arena, gate frame, commander, reusable Guardian, Asura grunt, optional brute, Titan, portal, props, telegraphs, tracers, gate rings, and separate boss core, and SHALL exclude any selection that would exceed the Headroom_Budget.
2. THE Runtime_Asset_Set SHALL reuse one Guardian model for repeated Visible_Formation instances and one Asura grunt model for repeated Enemy_Wave instances.
3. WHERE a runtime visual does not require a distinct GLB, THE Game_Runtime SHALL use a low-poly primitive, emissive material, or pooled visual effect that remains inside the current parcel bounds.
4. THE Gate_System SHALL render live gate values and effect labels through supported runtime text or HUD elements instead of baked gate-number textures.
5. THE Visual_Art_Direction SHALL present cobalt and gold Dharma Guardians, rust-red Asuras, an obsidian and molten-orange Titan, high-contrast gate colors, a dark readable road, and turquoise environmental accents.
6. THE Visual_Art_Direction SHALL give the Titan a silhouette visibly larger than a Guardian and a separately controllable glowing chest core.
7. THE Build_Output SHALL exclude every Build_Pack_Non_Runtime_File from the runtime asset set and deployment payload unless a file is explicitly converted into a Runtime_Asset.
8. THE Scene SHALL preserve the Build_Pack documentation and source files as authoring references without treating Blender preview cameras, preview lights, reference images, concept art, or documentation as runtime scene content.

### Requirement 3: Provide a coherent start, lane, and gate-run loop

**User Story:** As a first-time player, I want an immediate and understandable lane-choice run, so that the game teaches the core decision without a long tutorial.

#### Acceptance Criteria

1. THE Game_Runtime SHALL represent exactly three logical lanes and SHALL clamp every lane selection to the left, centre, or right lane.
2. WHEN the player activates the start action, THE Game_Runtime SHALL enter the running phase immediately and THE HUD SHALL show the lane objective and automatic-fire instruction.
3. WHEN the player uses supported desktop left/right input, THE Game_Runtime SHALL move the current lane by one adjacent lane and SHALL preserve the lane bounds.
4. WHEN the player activates the HUD left or right control, THE Game_Runtime SHALL perform the same lane change as the corresponding supported desktop input.
5. THE Game_Runtime SHALL provide three Gate_Checkpoints with two readable alternatives at each checkpoint, using at least the pairings `+2` versus `DMG +`, `×2` versus `SHIELD`, and `+5` versus `RATE +`.
6. WHEN a Gate_Checkpoint is selected, THE Game_Runtime SHALL apply one Gate_Effect, update the Logical_Army_Count or upgrade state, show immediate visual and HUD feedback, and mark the Gate_Checkpoint consumed.
7. IF a Gate_Checkpoint is missed, THEN THE Game_Runtime SHALL continue the run with a neutral outcome and SHALL avoid a softlock.
8. THE Game_Runtime SHALL support the Gate_Effects `+2`, `×2` capped at 24, `+5`, `DMG +` adding 25 percent damage, `SHIELD` granting one protected hit, `RATE +` adding 20 percent fire rate, and `−3` reducing the Logical_Army_Count without crossing below 1.
9. THE Game_Runtime SHALL prevent a consumed Gate_Checkpoint from applying a second Gate_Effect during the same run.

### Requirement 4: Make army growth and the Enemy_Wave affect combat

**User Story:** As a player, I want gate choices to change the visible squad and combat strength, so that route decisions have immediate mechanical and visual meaning.

#### Acceptance Criteria

1. WHEN a new run begins, THE Game_Runtime SHALL initialize the Logical_Army_Count to 3 Dharma Guardians and SHALL display the count in the HUD.
2. THE Visible_Formation SHALL cap rendered Guardian instances at 5 or 6 while retaining the full Logical_Army_Count for combat and HUD calculations.
3. WHEN a positive Gate_Effect is applied, THE Game_Runtime SHALL update the Logical_Army_Count, visibly add or reveal Guardian instances up to the Visible_Formation cap, animate the army counter, and present a positive feedback cue.
4. THE Auto_Fire_System SHALL automatically damage the nearest eligible Enemy_Wave or Boss_Encounter target without requiring a separate fire action.
5. WHEN the Logical_Army_Count exceeds the Visible_Formation cap, THE Auto_Fire_System SHALL represent additional combat strength through deterministic damage or tracer intensity without spawning an unbounded number of projectile entities.
6. WHEN the Enemy_Wave begins, THE Game_Runtime SHALL present three Asura grunts in the first wave and SHALL support a second short wave containing two grunts and an optional brute or barricade.
7. WHEN an enemy reaches the army, THE Game_Runtime SHALL apply the defined contact damage, remove the enemy, and update the HUD without allowing the Logical_Army_Count to become negative.
8. WHEN the Enemy_Wave is cleared, THE Game_Runtime SHALL enter the Boss_Encounter without requiring a manual transition.
9. THE Game_Runtime SHALL use bounded enemy and effect entity lifetimes and SHALL remove or reuse runtime entities after defeat, reset, or completion.

### Requirement 5: Deliver the three-phase Titan encounter and Divine Strike

**User Story:** As a player, I want a large, readable boss fight with fair warnings and a satisfying finisher, so that the final encounter tests lane choices instead of hidden timing.

#### Acceptance Criteria

1. WHEN the Enemy_Wave is cleared, THE Boss_Encounter SHALL present Kalyuga Asura, the Adharma Titan with a visible health bar, a readable silhouette, and a visible chest core.
2. THE Boss_Encounter SHALL define Phase I from 100 percent through 65 percent health, Phase II below 65 percent through above 25 percent health, and Phase III at or below 25 percent health through defeat.
3. WHILE Phase I is active, THE Boss_Encounter SHALL use Titan Stomp with a marked danger lane or region and a measurable reaction window of at least 1.0 seconds before impact.
4. WHILE Phase II is active, THE Boss_Encounter SHALL use Ember Lane Sweep with one or two marked danger lanes and a visible safe lane before impact.
5. WHILE Phase II or Phase III is active, THE Boss_Encounter SHALL use Asura Summon to present two or three short-lived Asura targets while preserving the boss health state.
6. WHEN a Boss_Telegraph is active, THE HUD and world visual SHALL identify the attack and the dangerous lane or region without relying on color alone.
7. WHEN the player changes to a safe lane before a telegraphed impact, THE Boss_Encounter SHALL avoid applying the corresponding attack damage and SHALL show a dodge feedback cue.
8. IF a telegraphed attack hits the player lane, THEN THE Boss_Encounter SHALL consume the available shield before reducing the Logical_Army_Count and SHALL interrupt Auto_Fire for a bounded duration.
9. WHEN the Titan reaches Phase III, THE HUD SHALL show `DIVINE STRIKE READY`, THE Boss_Encounter SHALL expose the chest core, and THE Game_Runtime SHALL accept the supported primary or touch action as Divine_Strike.
10. WHEN Divine_Strike is activated during Phase III, THE Game_Runtime SHALL apply one finishing sequence that damages the exposed core, prevents duplicate activation, transitions to victory, and shows the Titan collapse or dissolve feedback.
11. WHILE Phase III is active and Divine_Strike is not activated, THE Boss_Encounter SHALL keep the Titan in the core-exposed state and SHALL prevent an alternate damage path from bypassing Divine_Strike.
12. WHEN the victory sequence completes, THE Scene SHALL shift the corruption presentation toward gold and cyan, activate the portal or victory backdrop, and present `DHARMA RESTORED`.

### Requirement 6: Keep the HUD and Result_State coherent

**User Story:** As a player, I want the HUD to explain the current decision, threat, and result, so that the game remains readable during a fast run.

#### Acceptance Criteria

1. THE HUD SHALL provide a start screen with `KALKI: DHARMA RUSH`, `THE FINAL DEMON`, a short onboarding instruction, and `BEGIN RUN`.
2. WHILE the running phase is active, THE HUD SHALL show Logical_Army_Count, current lane, gate or combat objective, upgrade indicators, and left/right lane controls.
3. WHILE the Boss_Encounter is active, THE HUD SHALL show the Titan name, current health percentage, phase label, active objective, and shield or upgrade state.
4. WHEN Divine_Strike is available, THE HUD SHALL show a large `DIVINE STRIKE READY` action control and SHALL hide the control when the action is unavailable.
5. WHEN the Game_Runtime enters victory, THE HUD SHALL show `DHARMA RESTORED`, completion time, remaining army, and `PLAY AGAIN`.
6. WHEN the Game_Runtime enters defeat, THE HUD SHALL show `THE PATH IS CORRUPTED`, remaining army, and `RETRY`.
7. WHEN the player activates retry from victory, defeat, or idle, THE Game_Runtime SHALL reset phase, lane, Logical_Army_Count, upgrades, Gate_Checkpoint state, Enemy_Wave state, Titan health and phase, telegraphs, cooldowns, pooled effects, and HUD state before starting another run.
8. THE HUD SHALL preserve gameplay readability when audio is disabled and SHALL not require audio to understand gate effects, telegraphs, Divine_Strike availability, victory, or defeat.

### Requirement 7: Stay within the one-parcel budget with headroom

**User Story:** As the scene owner, I want the finished game to remain performant and deployable, so that visual polish does not consume the entire one-parcel budget.

#### Acceptance Criteria

1. WHEN Scene_Metrics are captured after static integration and representative runtime content are measured, THE Scene SHALL remain at or below the Headroom_Budget of 8,500 triangles, 120 active entities, 150 bodies, 18 materials, and 1 texture.
2. WHEN Scene_Metrics are captured during static integration or Runtime_Verification, THE Scene SHALL remain at or below the Hard_Parcel_Budget of 10,000 triangles, 200 entities, 300 bodies, 20 materials, and 10 textures.
3. THE Runtime_Asset_Set SHALL cap visible Guardians at 5 or 6, visible ordinary Asuras at 3 or 4, and the visible Titan at 1.
4. THE Game_Runtime SHALL pool or reuse tracer, telegraph, hit, gate-ring, and victory-effect entities instead of allocating an unbounded entity per frame or per shot.
5. WHEN a measured Scene_Metrics value exceeds the Headroom_Budget, THEN THE Completion_Record SHALL mark the visual or gameplay change incomplete until the measured value returns within headroom.
6. THE Scene_Metrics SHALL record the final triangles, entities, bodies, materials, textures, and out-of-bounds count as Code_Build_Evidence.

### Requirement 8: Preserve SDK7 project integrity and build evidence

**User Story:** As a project maintainer, I want completion changes to remain compatible with the existing SDK7 project, so that the scene can be rebuilt from the repository.

#### Acceptance Criteria

1. THE Game_Runtime SHALL remain reachable from the exported `main()` function in `src/index.ts`.
2. THE Project_Configuration SHALL retain the installed SDK7 baseline unless the owner explicitly approves a dependency upgrade.
3. WHEN `npm run build` is executed from the Scene root, THE Build_Check SHALL complete with zero type errors and zero bundling errors.
4. THE Build_Check SHALL include all Runtime_Asset references required by the completed game and SHALL not require Build_Pack_Non_Runtime_File resources at runtime.
5. THE Code_Build_Evidence SHALL distinguish a successful Build_Check and static Scene_Metrics from claims about in-world appearance, controls, timing, or runtime behavior.
6. THE Completion_Record SHALL identify unsupported or unverified SDK, renderer, input, animation, audio, or effect capabilities instead of presenting unsupported capabilities as complete.

### Requirement 9: Require actual Explorer verification before claiming completion

**User Story:** As the scene owner, I want completion claims backed by a running Decentraland scene, so that a passing build is not mistaken for a playable game.

#### Acceptance Criteria

1. WHERE Explorer_MCP is available, THE Runtime_Verification SHALL load the actual Scene in Explorer and SHALL wait for the Scene to finish loading before gameplay actions are evaluated.
2. WHERE Explorer_MCP is available, THE Runtime_Verification SHALL capture screenshots for the start screen, gate choice, grown squad, Enemy_Wave, Titan reveal, each Boss_Telegraph, Phase II, Phase III core exposure, Divine_Strike, victory, defeat, and retry.
3. WHERE Explorer_MCP is available, THE Runtime_Verification SHALL capture runtime logs for one complete run and SHALL record every unhandled error, failed asset load, failed input action, and reset anomaly.
4. WHERE Explorer_MCP is available, THE Runtime_Verification SHALL capture performance statistics during the Enemy_Wave, Boss_Encounter, Divine_Strike, and victory sequence and SHALL record an average frame rate of at least 30 frames per second during active combat.
5. WHERE Explorer_MCP is available, WHEN a tester starts a run, THE Runtime_Verification SHALL demonstrate a complete successful run in five minutes or less, at least one deliberate lane dodge, all three Gate_Checkpoints, all three Titan phases, Divine_Strike, victory, defeat, and retry.
6. WHERE Explorer_MCP is available, WHEN a tester activates a Gate_Checkpoint twice, THE Runtime_Verification SHALL show that the second activation does not change the Logical_Army_Count, upgrade state, or gate result.
7. IF Explorer_MCP is unavailable or the Explorer endpoint does not answer, THEN THE Completion_Record SHALL label runtime behavior, screenshots, logs, and performance as unverified and SHALL not claim the game is complete.
8. THE Completion_Record SHALL keep Code_Build_Evidence and Runtime_Verification in separate sections with separate pass, fail, and unavailable statuses.
9. THE Completion_Record SHALL require both a passing Build_Check and successful Runtime_Verification before the feature is labeled complete.

### Requirement 10: Meet the competition-ready player experience

**User Story:** As a competition judge and first-time player, I want a short, memorable, and fair boss rush, so that the game's identity and quality are clear in one run.

#### Acceptance Criteria

1. THE Game_Runtime SHALL provide a normal successful run duration of four to five minutes and SHALL keep the full run at or below five minutes under the accepted balance configuration.
2. THE Scene SHALL communicate the player objective, lane controls, gate effects, Auto_Fire behavior, Boss_Telegraph response, Divine_Strike action, and Result_State without a long tutorial or external explanation.
3. THE Visual_Art_Direction SHALL keep the player squad, gate values, Enemy_Wave, Boss_Telegraph, Titan silhouette, and health bar above secondary ornament in visual priority.
4. THE Game_Runtime SHALL preserve single-player scope and SHALL exclude multiplayer, inventory, persistent progression, leaderboard, and sprawling quest-chain requirements from the completion label.
5. WHEN a new tester begins a run, THE Runtime_Verification SHALL record whether the tester can identify the start action, lane choice, gate effect, squad growth, boss warning, Divine_Strike action, victory state, and retry action without coaching.
6. THE Completion_Record SHALL state the remaining known limitations, unavailable runtime evidence, and any deferred P2 polish before submission or deployment.

### Requirement 11: Cover the complete bounded visual animation language

**User Story:** As a player, I want every major KALKI story beat to have readable motion, so that the causeway run and Titan finale feel authored without adding new mechanics.

#### Acceptance Criteria

1. THE Visual_Polish_Scope SHALL define the following eight Animation_Beats: `Causeway_Intro`, `Gate_Frame_Ring`, `Guardian_Formation`, `Asura_Advance_Defeat`, `Titan_Core_Telegraph`, `Divine_Strike`, `Portal_Activation`, and `Victory_Transition`.
2. WHEN the running phase begins or the player changes lane, THE Causeway_Intro SHALL provide one bounded forward or lane-transition cue across the Visual_Runway with a duration from 300 milliseconds through 1,500 milliseconds.
3. WHEN a Gate_Checkpoint becomes active, is selected, expires, or is consumed, THE Gate_Frame_Ring SHALL provide a distinct frame or ring state for the corresponding event with a duration from 200 milliseconds through 1,200 milliseconds.
4. WHEN the Logical_Army_Count changes or the current lane changes, THE Guardian_Formation SHALL move, reveal, hide, or pulse the authored commander and pooled Guardian visuals within 800 milliseconds while preserving the Visible_Formation cap.
5. WHEN an Enemy_Wave advances or an Asura is defeated, THE Asura_Advance_Defeat SHALL show bounded forward motion and a bounded defeat response, with each enemy visual released or hidden within 2 seconds after defeat.
6. WHEN the Boss_Encounter begins, the boss phase changes, or a Boss_Telegraph starts, THE Titan_Core_Telegraph SHALL animate the authored Titan silhouette, separate core, and danger marker so that the attack state is observable before impact and the core is visually exposed only during Phase III.
7. WHEN Divine_Strike is accepted, THE Divine_Strike SHALL show one bounded impact and Titan collapse or dissolve sequence lasting no longer than 3 seconds before the Result_State transition.
8. WHEN the Game_Runtime enters victory, THE Portal_Activation and Victory_Transition SHALL activate the authored portal or victory backdrop and complete the gold/cyan presentation shift within 4 seconds while showing `DHARMA RESTORED`.
9. THE Animation_Coverage SHALL use authored Static_Composite_Content and fixed runtime pools, and SHALL not allocate an entity per frame, per shot, per pulse, or per animation event.
10. THE Visual_Polish_Scope SHALL preserve the existing Gate_Checkpoint, Enemy_Wave, Boss_Encounter, Divine_Strike, Result_State, input, and reset rules while adding presentation coverage only.

### Requirement 12: Present an epic but restrained mythic-tech neon runway

**User Story:** As a player and judge, I want the existing one-parcel causeway to read as a mythic-tech sky runway, so that KALKI has a memorable identity without importing new content.

#### Acceptance Criteria

1. THE Visual_Runway SHALL present the existing causeway and Nexus route as a dark cobalt or indigo runway with gold and cyan lane guidance, readable rails, gate silhouettes, and a visible sky or horizon relationship inside the current 16 m × 16 m bounds.
2. THE Visual_Art_Direction SHALL assign cobalt or indigo to the base environment, cyan or turquoise to guidance and energy accents, gold to Dharma and victory accents, rust-red to Asura threats, and molten orange to the Titan core without changing gameplay meaning.
3. THE Visual_Art_Direction SHALL limit simultaneous background atmosphere to the existing GLBs, supported skybox, sun, fog, and environment settings, low-poly primitives, and Emissive_PBR_Material resources already available in the Scene or SDK7 baseline.
4. THE Runtime_Asset_Set SHALL remain a subset of the existing GLBs under `assets/scene/models` plus supported primitives and materials, and SHALL add no downloaded model, image, texture, audio file, video, font asset, or external URL.
5. THE Visual_Runway SHALL keep fixed architecture, rails, gate frames, portal, Titan, core, commander, initial Guardians, and background props within `x/z ∈ [0,16]`, and SHALL preserve zero out-of-bounds entities.
6. THE Visual_Art_Direction SHALL use no more than four simultaneous non-gameplay accent colors in the background atmosphere and SHALL reserve the gold/cyan transition for the victory presentation.
7. THE Visual_Polish_Scope SHALL preserve the KALKI: DHARMA RUSH identity, the Dharma Guardians, the Asuras, Kalyuga Asura, the Adharma Titan, and the existing one-parcel deployment footprint.

### Requirement 13: Make typography, motion, and contrast readable on desktop and mobile

**User Story:** As a desktop or mobile player, I want the visual hierarchy and controls to remain readable and comfortable, so that presentation polish never hides a gameplay decision.

#### Acceptance Criteria

1. THE Typography_System SHALL use supported SDK7 built-in font faces, existing local font resources, React-ECS HUD patterns, or supported TextShape patterns, and SHALL not require a new external font asset, font download, or external font URL.
2. THE Typography_System SHALL render the title, gate values, gate effects, lane objective, Auto_Fire instruction, Boss_Telegraph label, Titan health and phase, `DIVINE STRIKE READY`, `DHARMA RESTORED`, `THE PATH IS CORRUPTED`, `PLAY AGAIN`, and `RETRY` as readable live text rather than baked gate-number or result textures.
3. WHEN the HUD is rendered in the Desktop_Viewport and Mobile_Viewport configurations, THE Typography_System SHALL keep every primary action, gate value, telegraph label, health or phase label, and Result_State label visible without clipping, overlap, or occlusion by scene content.
4. THE HUD SHALL communicate each gate effect, dangerous lane or region, Divine_Strike availability, victory, and defeat through text or shape in addition to color, and SHALL preserve the same information when audio is disabled.
5. THE Visual_Art_Direction SHALL maintain a minimum 4.5:1 luminance contrast between primary HUD or world text and its immediate background in desktop and mobile evidence captures.
6. THE Motion_Safety_Budget SHALL cap repeated emissive, scale, or opacity pulses at 2 cycles per second, SHALL give each pulse transition a duration of at least 150 milliseconds, and SHALL use no full-screen white flash.
7. IF a visual effect changes scene-wide luminance, THEN THE Visual_Art_Direction SHALL limit the effect to a localized world region or a dark-to-color transition and SHALL preserve the visibility of the current lane, gate, telegraph, and HUD text.
8. THE Visual_Polish_Scope SHALL preserve the existing three-lane controls, gate choices, Auto_Fire readability, Boss_Telegraph response, Divine_Strike action, victory state, defeat state, and retry action on desktop and mobile.

### Requirement 14: Keep visual polish composite-first, budgeted, and evidence-backed

**User Story:** As the scene owner, I want visual polish to remain editable, performant, and verifiable, so that a passing build does not conceal a broken or unreadable in-world result.

#### Acceptance Criteria

1. THE Static_Composite_Content SHALL own every fixed causeway, rail, pillar, Nexus, gate frame, portal, Titan, boss core, commander, initial Guardian, banner, brazier, crate, light, and background prop present at scene load.
2. THE Game_Runtime SHALL reference Static_Composite_Content by authored name and SHALL reserve TypeScript-created entities for bounded runtime pools whose count or visibility depends on gameplay state.
3. IF a new fixed visual is required for visual polish, THEN THE Static_Composite_Content SHALL receive the visual before the Build_Check is evaluated, and THE Game_Runtime SHALL not recreate the fixed visual through an unbounded `engine.addEntity()` path.
4. WHEN representative maximum runtime content is measured, THE Scene SHALL remain at or below the Headroom_Budget of 8,500 triangles, 120 active entities, 150 bodies, 18 materials, and 1 texture, including Animation_Coverage effects.
5. IF visual-polish integration exceeds any Headroom_Budget value, THEN THE Completion_Record SHALL mark the visual-polish change incomplete and SHALL identify the measured excess before any completion claim.
6. WHERE Explorer_MCP is available, THE Runtime_Verification SHALL capture evidence for Causeway_Intro, Gate_Frame_Ring, Guardian_Formation, Asura_Advance_Defeat, Titan_Core_Telegraph, Divine_Strike, Portal_Activation, and Victory_Transition.
7. WHERE Explorer_MCP is available, THE Runtime_Verification SHALL capture desktop and supported mobile evidence for the Visual_Runway, background atmosphere, Typography_System, motion-safety behavior, and HUD contrast.
8. WHERE Explorer_MCP is available, WHEN a tester performs lane movement, all three gate choices, an Enemy_Wave, a deliberate telegraph dodge, Divine_Strike, victory, defeat, and retry, THE Runtime_Verification SHALL show no gameplay-readability regression and SHALL record any unhandled error, failed input, failed asset load, or reset anomaly.
9. THE Code_Build_Evidence SHALL contain the Build_Check result, static composite and asset-reference inspection, and Scene_Metrics, while THE Runtime_Verification SHALL contain Explorer screenshots, runtime logs, gameplay actions, and runtime performance data.
10. IF Explorer_MCP is unavailable, THEN THE Completion_Record SHALL mark Animation_Coverage, Visual_Runway, Typography_System, motion safety, accessibility, and gameplay-readability evidence as unverified, even when THE Build_Check and static Scene_Metrics pass.
11. THE Completion_Record SHALL require a passing Build_Check, headroom-compliant static evidence, and successful Runtime_Verification before labeling the visual-polish expansion complete.
