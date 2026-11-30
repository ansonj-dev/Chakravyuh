# Chakravyuh — The Final Boss (Decentraland SDK7 scene)
Entry for **Game Over 2026: The Final Boss Fight**. A ~4–5 minute run through a 26-seal Chakravyuh whose walls are built from extruded Sanskrit (Devanagari) and English letters, each in its own font, colour and material.

## How to play
- **Click** a monster / the boss: fire your Astra (range 30, short cooldown).
- **E** Chakra Burst (area damage + clears enemy shots). **F** Shankhnaad conch (stuns nearby enemies, clears shots).
- Six concentric rings. Each ring's gate stays sealed until its guardians (letters A–Y) are dead. Walk inward through the opened gate to wake the next ring.
- After ring VI the core opens: **Z · ॐ Kaalchakra**, a 3-phase boss (spiral volleys, red slam zones, summoned Kaaldoots, shrinking safe circle).
- Glowing Amrit drops heal you. If you fall you respawn at the current ring's entrance (falls are counted).

## Guardians
A Aghasura, B Bakasura, C Chanda, D Dhenukasura, E Ekaaksha*, F Phenasura*, G Gajasura, H Hiranyakashipu, I Indrajit, J Jalandhara, K Kumbhakarna, L Lavanasura, M Mahishasura, N Narakasura, O Oghasura*, P Putana, Q Qalasura*, R Raktabija (splits), S Shumbha, T Tadaka, U Upasunda, V Vritra, W Wyala, X Akshasura, Y Yatudhana, Z Kaalchakra (boss).
`*` = name invented to fill a letter; the rest come from Hindu epics/puranas.

## Run / publish
1. Install Node 18+ and run `npm install` (restores `@dcl/sdk`).
2. Preview: `npx @dcl/sdk-commands start` (or open the folder in the Creator Hub).
3. Publish: Creator Hub → Publish, or `npx @dcl/sdk-commands deploy`. The scene is 5×5 parcels (80×80 m); edit `scene.json` → `scene.parcels` to match the land/World you own. Set `owner`/`contact.email` if you wish.
4. `npx @dcl/sdk-commands build --production` before deploying for a small bundle.

## Regenerating assets (optional)
`tools/` holds the Python generators (glyph meshes, textures, audio, scene composite). Needs fonttools, trimesh, mapbox_earcut, numpy, scipy, pillow, ffmpeg and the `@fontsource` font packages.

## Notes / known limits
- Built and type-checked, but not playtested inside a live Decentraland client. Letter-facing direction and difficulty may need small tuning (if letters read mirrored from outside, flip yaw by 180° in `tools/gen_scene.py`).
- Audio is synthesised (see SOUNDS.md).

## v2 update
- Red fog fixed (density 0.35 -> 0.006, violet haze); new sky, rainbow ring floor, recoloured walls.
- Score, XP/levels, combos, ranks (S/A/B/C), live leaderboard, 7-page tutorial, boons after each ring, pickups (Amrit, Vajra, Kavacha, Surya), Kaal Mode (harder NG+ keeping boons).
- Guardians scale in HP/speed/damage per ring, enrage at low HP, reinforcements mid-fight.
- Wall letters constantly animate (letters.ts). Fonts: Yatra One + Rajdhani.
- Controls: click = Astra, E = Chakra Burst, F = Shankhnaad, 1/2/3 = menu and boon choices.
- Leaderboard is live per session only. To persist, set LEADERBOARD_URL in src/leaderboard.ts and add the USE_FETCH permission to scene.json.
- Difficulty is tunable in src/config.ts (DIFF, HARD).
