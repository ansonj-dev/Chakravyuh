# Requirements Document

## Introduction

"KALKI: LAST PROTOCOL" is a Decentraland SDK7 scene (SDK 7.35.0) built for the GAME OVER 2026 competition: a 3-5 minute Indian-mythology-meets-cyberpunk boss fight against KALI.exe. Milestone 1 delivered a greybox arena in `assets/scene/main.composite`. Milestone 2 delivered the full playable encounter (state machine IDLE to VICTORY, three Dharma seals, three boss HP, one telegraphed ground attack, the Brahmastra altar, and replay), verified in-world.

This milestone is the visual and narrative overhaul. It replaces every greybox primitive with finished art sourced from the Creator Hub catalog and authored in Blender, expands the plot to a 2x2 parcel block, establishes a bright fantasy visual direction with a fixed golden-hour skybox, re-tunes every gameplay-critical visual so it stays legible against a bright background, fixes the current material budget overage, and ships both repository lore documents and three in-world storytelling surfaces.

The milestone adds no gameplay mechanics. Every collider, trigger, and hitbox keeps its exact position and size, so the encounter plays identically before and after the overhaul.

## Glossary

- **Scene**: The Decentraland SDK7 project at `c:\Users\Administrator\Decentraland\Scenes\KALKI_LAST_PROTOCOL`.
- **Scene_Config**: The scene metadata in `scene.json`, edited through the Creator Hub MCP `set_scene_settings` tool. Covers `layout`, `spawnPoints`, `skyboxConfig`, `hideLandscapeTerrain`, and `requiredPermissions`.
- **Arena_Composite**: The authored static scene graph in `assets/scene/main.composite`, edited exclusively through the Creator Hub MCP entity and component tools.
- **Greybox_Primitive**: Any placeholder entity in Arena_Composite that uses an SDK primitive MeshRenderer instead of a GLTF model: `Arena_Floor`, `Spawn_Pad`, `Boss_Platform`, `Pillar_N`, `Pillar_S`, `Pillar_E`, `Pillar_W`, `Dharma_Seal_1`, `Dharma_Seal_2`, `Dharma_Seal_3`, and every `Wall_*` entity.
- **Collider_Set**: The entities whose transform and collision volume define gameplay geometry: `Seal_Hitbox_A`, `Seal_Hitbox_B`, `Seal_Hitbox_C`, every `Boundary_Collider_*`, `Brahmastra_Activation_Hitbox`, and `KALI_WeakPoint`.
- **Asset_Pipeline**: The Blender MCP authoring and GLB export path that produces custom models into `assets/Models/`.
- **Catalog_Asset**: A 3D model or Smart Item obtained through the Creator Hub MCP `search_catalog` and `place_smart_item` tools.
- **Visual_Language**: The bright fantasy palette and material rules: saturated and luminous, teal / magenta / gold / violet hues, bright stone, colourful floating decorative elements.
- **Gameplay_Visual**: Any runtime visual that communicates encounter state to the player: the KALI.exe boss body, the telegraphed danger zone, the strike column, the three seal light columns, the Brahmastra beam, and the `KALI_WeakPoint` indicator.
- **Budget_Ledger**: The table in `ART_DIRECTION.md` recording measured triangles, materials, textures, and entities against the per-parcel limits of the final parcel count.
- **Scene_Metrics**: The live measurement returned by the Creator Hub MCP `get_scene_metrics` tool.
- **Performance_Stats**: The runtime measurement returned by the Explorer MCP `get_performance_stats` tool against the preview launched with `npm run start -- --mcp` on port 8123.
- **Lore_Documentation**: The repository files `LORE.md` and `ART_DIRECTION.md`.
- **In_World_Narrative**: The three in-scene storytelling surfaces: the spawn intro text panel, the engraved pillar signage, and the per-seal lore line.
- **Build_Check**: The result of `npm run build`.
- **Owner_Confirmation**: An explicit statement from the scene owner that they hold deploy rights on all four target parcels and approve publishing to them.

## Open Decisions

### OD-1: Parcel count (contradiction between the original request and the clarify answer)

- The verbatim feature request says "the world is 16*16", which describes the current single parcel (16 m x 16 m, parcels `["0,0"]`, base `0,0`).
- The clarify Q&A answer selected expansion to a 2x2 block: parcels `0,0`, `1,0`, `0,1`, `1,1`, base `0,0`, 32 m x 32 m.

**Resolution for planning:** the later clarify answer is authoritative. Design and task planning target the 2x2 block and its budgets (approximately 40,000 triangles, 80 materials, 40 textures, 800 entities).

**Recommendation:** proceed with the 2x2 expansion for authoring, but gate the deploy on Owner_Confirmation (Requirement 1). Expansion changes which LAND the scene publishes to, and the owner must hold deploy rights on all four parcels.

**Fallback if the owner meant "keep 16x16":** the art pass fits the existing single parcel, the single-parcel limits apply (10,000 triangles, 20 materials, 10 textures, 200 entities), and the material and triangle reductions in Requirement 9 become mandatory rather than advisable. All other requirements in this document apply unchanged.

### OD-2: Pre-existing material budget defect

Scene_Metrics measured during clarify on the single parcel: 9,242/10,000 triangles, **24/20 materials (over limit)**, 29/200 entities, 53/300 bodies, 1/10 textures, zero entities out of bounds. The material overage is a defect this milestone fixes regardless of how OD-1 resolves (Requirement 9).

## Requirements

### Requirement 1: Parcel layout and spawn placement

**User Story:** As the scene owner, I want the arena to occupy a 2x2 parcel block with the spawn and camera updated to match, so that the finished art has room to breathe without the player spawning in the wrong place.

#### Acceptance Criteria

1. THE Scene_Config SHALL define `layout.parcels` as the four parcels `0,0`, `1,0`, `0,1`, and `1,1` with `layout.base` set to `0,0`.
2. WHEN the layout change is applied, THE Scene_Config SHALL define exactly one default spawn point whose position lies inside the 32 m x 32 m plot and at least 2 m from every `Boundary_Collider_*` volume.
3. WHEN the layout change is applied, THE Scene_Config SHALL set the spawn `cameraTarget` to the world position of the `Boss_Platform` centre, so that the player faces the boss on arrival.
4. THE Scene_Config SHALL retain the `ALLOW_TO_TRIGGER_AVATAR_EMOTE` and `ALLOW_TO_MOVE_PLAYER_INSIDE_SCENE` entries in `requiredPermissions`.
5. IF Owner_Confirmation for the four target parcels is absent, THEN THE Scene SHALL remain unpublished and the layout change SHALL stay local to the workspace.
6. WHERE the owner selects the single-parcel fallback described in OD-1, THE Scene_Config SHALL retain `layout.parcels` as `["0,0"]` with base `0,0` and THE Arena_Composite SHALL place all content inside the 16 m x 16 m plot.
7. THE Arena_Composite SHALL keep every entity inside the scene bounds of the final parcel count, measured as zero out-of-bounds entities in Scene_Metrics.

### Requirement 2: Full replacement of greybox primitives

**User Story:** As a player, I want a finished fantasy temple arena instead of grey blocks, so that the encounter looks like a competition entry rather than a prototype.

#### Acceptance Criteria

1. THE Arena_Composite SHALL replace every Greybox_Primitive with either a Catalog_Asset or a GLB produced by the Asset_Pipeline, such that zero entities in Arena_Composite render a placeholder SDK primitive mesh as their visible surface.
2. THE Arena_Composite SHALL render the arena floor as an ornate temple floor model.
3. THE Arena_Composite SHALL render each of the four pillars at (4,8), (12,8), (8,4), and (8,12) as a carved pillar model.
4. THE Arena_Composite SHALL render the boss platform as a cracked-tech dais model.
5. THE Arena_Composite SHALL render each of the three Dharma seal markers as a glowing seal ring model.
6. THE Arena_Composite SHALL render the spawn pad and the arena perimeter as finished art consistent with the Visual_Language.
7. WHERE a Greybox_Primitive carried a collider used by gameplay, THE Arena_Composite SHALL keep that collider as specified in Requirement 3 while replacing only the visible mesh.

### Requirement 3: Collider and gameplay geometry preservation

**User Story:** As a player who already learned the fight, I want the arena to play exactly as before, so that the visual overhaul changes nothing about hitboxes, triggers, or movement limits.

#### Acceptance Criteria

1. THE Collider_Set SHALL retain, for every member entity, the same world position, rotation, and collision volume size recorded before the art pass, within a tolerance of 0.01 m per axis.
2. THE Arena_Composite SHALL retain the entity names `Seal_Hitbox_A`, `Seal_Hitbox_B`, `Seal_Hitbox_C`, `Brahmastra_Activation_Hitbox`, `KALI_WeakPoint`, and every `Boundary_Collider_*`, so that code in `src/game/gameplay.ts` and `src/game/state.ts` resolves them unchanged.
3. THE Arena_Composite SHALL keep the four invisible 3 m boundary colliders enclosing the playable area.
4. WHEN a replacement art asset carries its own collider, THE Arena_Composite SHALL configure that asset's collision mask so that the asset adds no collision volume that blocks a path the greybox version left open.
5. WHEN the Brahmastra altar art is placed, THE Arena_Composite SHALL align the altar model origin with the Brahmastra beam origin used by `src/game/gameplay.ts`, so that the beam emits from the altar's emitter point.
6. THE Scene SHALL keep the encounter state machine, seal count, boss hit points, attack timings, and replay trigger of Milestone 2 unchanged.

### Requirement 4: Asset sourcing and custom Blender models

**User Story:** As a creator, I want the arena built from catalog assets where they fit and from custom Blender models where they do not, so that the arena reads as a single authored place instead of a pile of stock props.

#### Acceptance Criteria

1. THE Scene SHALL source each replacement asset either from the Creator Hub catalog through `search_catalog` or from the Asset_Pipeline as a GLB stored under `assets/Models/`.
2. THE Asset_Pipeline SHALL produce custom GLB models for the arena elements that have no suitable catalog match, including the cracked-tech boss dais and the glowing Dharma seal rings.
3. THE Asset_Pipeline SHALL export each custom GLB with its origin at the model's intended placement point, so that placing the asset at the greybox transform needs no corrective offset.
4. THE Scene SHALL name every custom asset file according to the naming convention recorded in `ART_DIRECTION.md`.
5. THE Scene SHALL author all static arena content into Arena_Composite through the Creator Hub MCP tools.
6. WHERE a visual is already created at runtime by Milestone 2 code, including the danger zone, strike column, Brahmastra beam, and seal light columns, THE Scene SHALL keep that visual code-created and SHALL restyle it in place.

### Requirement 5: Environment, background, and skybox

**User Story:** As a player, I want a bright magical environment with a stable sky, so that the arena looks colourful at any time of day and the scene never goes dark mid-fight.

#### Acceptance Criteria

1. THE Scene_Config SHALL set `skyboxConfig.fixedTime` to a golden-hour value, so that the scene lighting stays constant for the whole session and the night-time darkening defect is resolved.
2. THE Scene SHALL present a background whose hues fall within the Visual_Language range of teal, magenta, gold, and violet.
3. THE Arena_Composite SHALL include colourful floating decorative elements placed above the playable area and outside every Collider_Set volume.
4. THE Arena_Composite SHALL place decorative environment dressing around the arena perimeter within the final parcel bounds.
5. THE Scene_Config SHALL record an explicit value for `hideLandscapeTerrain` chosen to suit the finished background.
6. WHEN the preview loads the Scene, THE Scene SHALL render the arena floor, boss platform, pillars, and seals as lit and readable without the player adjusting any client setting.

### Requirement 6: Gameplay legibility against a bright background

**User Story:** As a player, I want every danger signal to stay instantly readable on a bright colourful stage, so that the fight is as fair as it was against the old dark background.

#### Acceptance Criteria

1. WHILE the WARNING phase is active, THE Gameplay_Visual for the telegraphed danger zone SHALL render with a relative luminance that differs from the arena floor material by at least 0.3 on the 0.0 to 1.0 scale.
2. WHILE the STRIKE phase is active, THE Gameplay_Visual for the strike column SHALL render with a colour and emissive intensity distinguishable from the background in a captured in-world screenshot.
3. WHILE the encounter is in the IDLE state, THE Gameplay_Visual for the dormant KALI.exe boss SHALL render as visible against the bright background, resolving the current near-invisible dormant boss defect.
4. WHILE the VULNERABLE state is active, THE Gameplay_Visual for `KALI_WeakPoint` SHALL render with a distinct highlight that separates the weak point from the boss body.
5. WHEN a Dharma seal is intact, THE Gameplay_Visual for that seal SHALL render differently from the same seal after it breaks, so that remaining objectives are countable at a glance.
6. WHEN the Brahmastra beam fires, THE Gameplay_Visual for the beam SHALL render as the brightest element in the frame.
7. THE Visual_Language SHALL reserve the danger signal hue for Gameplay_Visual elements, so that decorative art uses other hues from the palette.
8. THE Scene SHALL keep the gameplay readability established in Milestone 2, verified by the screenshot review in Requirement 10.

### Requirement 7: Repository lore and art direction documents

**User Story:** As a collaborator and as a competition judge, I want the fiction and the art rules written down, so that the world makes sense and the visual decisions are reproducible.

#### Acceptance Criteria

1. THE Lore_Documentation SHALL include a `LORE.md` file at the repository root covering the KALKI versus KALI.exe fiction, the world backstory, the meaning of the three Dharma seals, and the meaning of the Brahmastra.
2. THE Lore_Documentation SHALL include an `ART_DIRECTION.md` file at the repository root covering the palette hex values, the material and emissive rules, the asset naming conventions, and the Budget_Ledger.
3. THE `ART_DIRECTION.md` palette section SHALL state a hex value for each Visual_Language hue and for each reserved Gameplay_Visual signal colour.
4. THE Lore_Documentation SHALL use the same seal names, boss name, and location names as the In_World_Narrative text and the source code.
5. THE Scene SHALL keep the existing `README.md`, `KALKI_HUD_DESIGN.md`, `AGENTS.md`, and `CLAUDE.md` files, and SHALL add a reference from `README.md` to both new documents.

### Requirement 8: In-world storytelling surfaces

**User Story:** As a player, I want the story told inside the arena, so that I understand why I am fighting without reading the repository.

#### Acceptance Criteria

1. WHEN the player spawns, THE In_World_Narrative SHALL display an intro text panel readable from the spawn point that states the premise of the encounter.
2. THE In_World_Narrative SHALL display engraved signage on each of the four pillars.
3. WHEN a Dharma seal breaks, THE In_World_Narrative SHALL display one lore line associated with that seal.
4. THE In_World_Narrative SHALL render its text at a size legible in a 1280 x 720 in-world screenshot taken from the player's eye height.
5. WHEN a lore line is displayed, THE In_World_Narrative SHALL leave the existing HUD elements in `src/ui/KalkiHud.tsx` readable and unobstructed.

### Requirement 9: Budget, performance, and the measured ledger

**User Story:** As the scene owner, I want the finished arena inside Decentraland's limits with the current overage fixed, so that the scene deploys and runs smoothly.

#### Acceptance Criteria

1. WHEN the art pass is complete, THE Scene_Metrics for the 2x2 layout SHALL report at most 40,000 triangles, at most 80 materials, at most 40 textures, and at most 800 entities.
2. WHERE the single-parcel fallback of OD-1 applies, THE Scene_Metrics SHALL report at most 10,000 triangles, at most 20 materials, at most 10 textures, and at most 200 entities.
3. THE Scene SHALL resolve the measured material overage of 24 materials against the single-parcel limit of 20, so that the material count sits within the limit of the final parcel count.
4. THE Scene SHALL share one material across visually identical assets wherever the Visual_Language permits, so that the material count stays within budget.
5. WHEN the Scene runs in the preview, THE Performance_Stats SHALL report an average frame rate of at least 30 frames per second measured during the STRIKE phase.
6. THE Budget_Ledger SHALL record the measured triangle, material, texture, and entity counts taken from Scene_Metrics after the art pass, alongside the limit for the final parcel count.
7. IF a measured count exceeds its limit, THEN THE Scene SHALL reduce asset complexity or merge materials until the count sits within the limit, and THE Budget_Ledger SHALL record the corrected measurement.

### Requirement 10: Verification and acceptance

**User Story:** As the scene owner, I want the milestone proven rather than asserted, so that the overhaul is known to build, run, and still be winnable.

#### Acceptance Criteria

1. WHEN the milestone is submitted as complete, THE Build_Check SHALL report zero type errors.
2. WHEN the milestone is submitted as complete, THE Scene SHALL have been loaded in the Explorer preview launched with `npm run start -- --mcp` on port 8123.
3. THE Scene SHALL produce one captured in-world screenshot for each encounter state in the sequence IDLE, AWAKENING, WARNING, STRIKE, RECOVERY, VULNERABLE, HIT_REACT, and VICTORY.
4. THE Scene SHALL produce one captured Performance_Stats measurement recording the average frame rate reported in Requirement 9.
5. WHEN a tester plays the Scene, THE Scene SHALL allow the full encounter to be completed: three Dharma seals broken, three boss hit points removed, and the VICTORY state reached.
6. WHEN the tester presses the F key or activates the HUD REPLAY control after VICTORY, THE Scene SHALL restart the encounter in the IDLE state.
7. WHEN the milestone is submitted as complete, THE Scene_Metrics SHALL report zero entities out of bounds.
8. THE Scene SHALL record the verification results from criteria 1 through 7 so that the milestone outcome is auditable.

### Requirement 11: Scope guard

**User Story:** As the scene owner, I want this milestone limited to visuals, environment, and narrative, so that the tested encounter stays intact and the competition deadline stays reachable.

#### Acceptance Criteria

1. THE Scene SHALL keep the Milestone 2 gameplay mechanics as implemented, adding no new attack, objective, enemy, or player ability.
2. THE Scene SHALL author static scene content into Arena_Composite through the Creator Hub MCP tools rather than through `engine.addEntity()` calls in scene code.
3. WHERE scene code changes are needed to restyle a runtime-created Gameplay_Visual or to display In_World_Narrative text, THE Scene SHALL limit those changes to visual properties and narrative text.
4. THE Scene SHALL keep `src/index.ts` as the entry point with all scene code reachable from the exported `main()` function.
