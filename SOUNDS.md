# Sounds

All game audio in `assets/Audio/` comes from real recordings on [Freesound](https://freesound.org). Every one is **CC0 (public domain)**: no attribution is required, and credits are listed below as a courtesy. Each licence was checked on the sound's Freesound page on 2026-11-29.

| Game file | Freesound sound | Author | Licence |
|---|---|---|---|
| `music_main.mp3` | [Eastern Vibe Instrumental Loop](https://freesound.org/people/mooncubedesign/sounds/411661) | mooncubedesign | CC0 1.0 |
| `music_boss.mp3` | [Tribal Drums Jungle Beat Fast Ethno Cinematic Surround](https://freesound.org/people/szegvari/sounds/608808) | szegvari | CC0 1.0 |
| `sfx_astra.ogg` | [Longbow Release 1](https://freesound.org/people/saturdaysoundguy/sounds/394178) | saturdaysoundguy | CC0 1.0 |
| `sfx_hit.ogg` | [Hit Impact Sword](https://freesound.org/people/Eponn/sounds/547035) | Eponn | CC0 1.0 |
| `sfx_death.ogg` | [Die.wav](https://freesound.org/people/89o/sounds/434129) | 89o | CC0 1.0 |
| `sfx_burst.ogg` | [Energy impact 1](https://freesound.org/people/ihitokage/sounds/413219) | ihitokage | CC0 1.0 |
| `sfx_conch.ogg` | [Conch.wav](https://freesound.org/people/RoofDog/sounds/78974) | RoofDog | CC0 1.0 |
| `sfx_hurt.ogg` | [Male Grunting In Pain](https://freesound.org/people/elynch0901/sounds/464486) | elynch0901 | CC0 1.0 |
| `sfx_gate.ogg` | [Hidden Wall Opening](https://freesound.org/people/ertfelda/sounds/243699) | ertfelda | CC0 1.0 |
| `sfx_close.ogg` | [Heavy wooden door close mansion](https://freesound.org/people/elliott.klein/sounds/367221) | elliott.klein | CC0 1.0 |
| `sfx_pickup.ogg` | [Fantasy_ui_Button_3](https://freesound.org/people/ZenithInfinitiveStudios/sounds/376745) | ZenithInfinitiveStudios | CC0 1.0 |
| `sfx_roar.ogg` | [Scary Monster Roar #2](https://freesound.org/people/NicknameLarry/sounds/489901) | NicknameLarry | CC0 1.0 |
| `sfx_victory.ogg` | [fanfare.mp3](https://freesound.org/people/Wagna/sounds/242207) | Wagna | CC0 1.0 |
| `sfx_defeat.ogg` | [Gong](https://freesound.org/people/qubodup/sounds/157432) | qubodup | CC0 1.0 |
| `sfx_spawn.ogg` | [Spawn sound](https://freesound.org/people/Contant_aghony/sounds/478179) | Contant_aghony | CC0 1.0 |
| `sfx_warn.ogg` | [Laser Charge Up (Stronger)](https://freesound.org/people/magnuswaker/sounds/592573) | magnuswaker | CC0 1.0 |
| `sfx_enemy_shot.ogg` | [Fire Burst Flash](https://freesound.org/people/Za-Games/sounds/539972) | Za-Games | CC0 1.0 |
| `sfx_slam.ogg` | [single big impact, large creature jumping down](https://freesound.org/people/vestibule-door/sounds/669714) | vestibule-door | CC0 1.0 |
| `sfx_ui.ogg` | [SFX UI Button Click](https://freesound.org/people/suntemple/sounds/253168) | suntemple | CC0 1.0 |

## How the clips were made

1. `python tools/freesound_search.py` searches Freesound's CC0 sounds through the keyless [Openverse](https://openverse.org) API and writes `sound-design/candidates.json`.
2. `python tools/freesound_fetch.py` downloads the chosen HQ previews to `sound-design/src/freesound/` and confirms each licence on its Freesound page (`sound-design/picks.json`). Change a pick in `PICKS` to swap a sound.
3. `python tools/process_audio.py [slot ...]` makes the game files. Sound effects are trimmed, faded out, turned to mono, peak-limited to about -2 dBFS and saved as Ogg Vorbis. The music skips its intro, crossfades its tail into its head so it loops without a seam, is normalised to about -16 LUFS and saved as 128 kbps MP3.

`sound-design/` holds the raw downloads and `synth-backup/` (the earlier synthesised clips from `tools/gen_audio.py`). It is listed in `.dclignore`, so it is never deployed.
