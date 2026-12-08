# Limpie Foot

A 2-on-2 (plus keepers) chain-link-fence soccer game for the **NES**: a real iNES ROM (MMC1), plus a single-file HTML version that runs that exact ROM in your browser on PC or phone.

## NEW: Limpie Foot HD v5.0 (Neo Geo-style pixel art)

A full pixel-art rebuild in the style of 16-bit arcade soccer games. The game draws into a low-resolution buffer (about 320x224, following your screen shape) that is scaled up by whole numbers with sharp nearest-neighbour pixels. Every player is a hand-cleaned sprite with dark outlines and 4-tone shading: 8 directions, 6-frame runs with a real arm swing, kicks, slides, keeper dives, celebrations, falls and the bridge dive. All 7 characters have their own heads and hair, and team kits swap by palette. The select screen has three-quarter front portraits. The court, fence, painted goals, town, bridge and river, and the title tower are painted pixel backgrounds, and the UI uses a pixel font. Gameplay, controls (keyboard, gamepad and touch), the announcer, music and every scene are carried over from v4.

**Play HD v5.0 in the browser:** https://grokgames-collab.github.io/limpie-foot/hd/
**Download HD v5.0 (one offline HTML file):** [limpie_foot_hd.html](https://github.com/grokgames-collab/limpie-foot/releases/download/v5.0-hd/limpie_foot_hd.html)
**Previous HD v4.0 is still playable:** https://grokgames-collab.github.io/limpie-foot/hd-v40/ ([v4.0 download](https://github.com/grokgames-collab/limpie-foot/releases/download/v4.0-hd/limpie_foot_hd.html))

## Limpie Foot HD v4.0 (2.5D sprites, blazing fast)

Complete graphics overhaul: pre-rendered 2.5D court, town and sky backgrounds plus hand-drawn 2D sprite characters, all drawn by one tiny batched WebGL renderer (no 3D engine at runtime). It keeps the camera pans and zooms, the depth and the ball arc, plus every v3 feature: gameplay, brawls, shootouts, the bridge dive, the announcer and music.

**Play HD v4.0 in the browser:** https://grokgames-collab.github.io/limpie-foot/hd-v40/
**Download HD v4.0 (one offline HTML file):** [limpie_foot_hd.html](https://github.com/grokgames-collab/limpie-foot/releases/download/v4.0-hd/limpie_foot_hd.html)
**Previous HD v3.2 is still playable:** https://grokgames-collab.github.io/limpie-foot/hd-v32/ ([v3.2 download](https://github.com/grokgames-collab/limpie-foot/releases/download/v3.2-hd/limpie_foot_hd.html))

## Limpie Foot HD v3.2 (PHONE mode)

A new **PHONE** graphics mode for mid-range Android phones such as the Moto G Stylus 2022 (Snapdragon 680 / Adreno 610). It renders at full native resolution (up to 2x device pixels, never below 1.5x) and gets its speed by making each pixel cheap rather than by lowering the resolution. The court and ground have their sunlight, shadows and ambient occlusion baked into textures at each kickoff. Buildings, trees and props are lit per vertex. The sky is pre-rendered into a cube map. The chain-link fence is a mip-mapped texture, and the river uses a two-texture shader. Players keep their full detail but use a cheap shader with a faked highlight and rim light, plus soft blob shadows. There is no post-processing pass. The HUD only touches the page when a value changes. Phones (and software-rendered browsers) now start in PHONE mode automatically. Options > Graphics offers AUTO / PHONE / LOW / MEDIUM / HIGH. The FPS COUNTER option now shows a diagnostic overlay with FPS, CPU ms, GPU ms (where the browser supports GPU timers), draw calls, triangles, render size, DPR, tier and GPU name. Gameplay and characters are unchanged.

**Play HD v3.2 in the browser:** https://grokgames-collab.github.io/limpie-foot/hd-v32/
**Download HD v3.2 (one offline HTML file):** [limpie_foot_hd.html](https://github.com/grokgames-collab/limpie-foot/releases/download/v3.2-hd/limpie_foot_hd.html)
**Previous HD v3.1 is still playable:** https://grokgames-collab.github.io/limpie-foot/hd-v31/ ([v3.1 download](https://github.com/grokgames-collab/limpie-foot/releases/download/v3.1-hd/limpie_foot_hd.html))

## Limpie Foot HD v3.1 (phone performance update)

Built to run smoothly on mid-range Android phones such as the Moto G Stylus 2022 (Snapdragon 680 / Adreno 610). Phones now start on Low or Medium automatically, based on the browser, touch screen, CPU cores, memory and GPU name. Render resolution on phones is capped at 1.0x–1.25x. On a 6x-throttled emulated phone, the scene went from 5.4M triangles and 158 draw calls to about 0.2M triangles and 80 draw calls. Low/Medium bake the court into a texture, use lighter trees, skip grass, use cheaper sky and water noise, use a single-pass (or no) post chain, use fewer and smaller shadows, and use cheaper audio panning. Per-frame garbage was removed. Adaptive quality reacts faster and can go further. Shaders are precompiled before kickoff. Options has a new FPS COUNTER toggle. Also: lighter dusk haze, and players that look less like mannequins: sloped shoulders, bent elbows and a natural arm swing, idle weight shifts, blinking, eyes that glance around, moving brows, and faces for effort, shouting, smiling and sadness. The stray steel "rods" along the middle of the court (mis-rotated fence rails) are fixed. Nothing was removed.

**Play HD v3.1 in the browser:** https://grokgames-collab.github.io/limpie-foot/hd-v31/
**Download HD v3.1 (one offline HTML file):** [limpie_foot_hd.html](https://github.com/grokgames-collab/limpie-foot/releases/download/v3.1-hd/limpie_foot_hd.html)
**Previous HD v3.0 is still playable:** https://grokgames-collab.github.io/limpie-foot/hd-v3/ ([v3.0 download](https://github.com/grokgames-collab/limpie-foot/releases/download/v3.0-hd/limpie_foot_hd.html))

## Limpie Foot HD v3.0

A big graphics and sound upgrade over HD v2. Players are sculpted from signed-distance-field math into skinned, physically shaded people: fair skin, real hairstyles, eyes that blink and follow the ball, and leg IK. The tennis-court complex is twice as long and twice as wide, and a dynamic-zoom broadcast camera follows the play. The sky is a Rayleigh/Mie scattering model that runs from day to night. On top of that: image-based lighting, soft shadows, ambient occlusion (GTAO), light shafts, wind-blown instanced grass and trees, a chain-link fence anti-aliased in the shader, a river of Gerstner waves, and AgX tone mapping. Effects: SMAA/FXAA anti-aliasing, lens flare and bloom. Sound: positional (HRTF) audio with convolution reverb, foley kicks and modal fence rattles, a mastered synthesized score, and a small-town ambience in place of the crowd. The new announcer says "Lim-pee Foot". Easy mode is now actually easy, and passes reach your teammate unless someone cuts them out. Graphics quality is set in Options: Auto, High, Medium or Low.

**Play HD v3.0 in the browser:** https://grokgames-collab.github.io/limpie-foot/hd-v3/
**Download HD v3.0:** [limpie_foot_hd.html](https://github.com/grokgames-collab/limpie-foot/releases/download/v3.0-hd/limpie_foot_hd.html)
**Previous HD v2.0 (toon look) is still playable:** https://grokgames-collab.github.io/limpie-foot/hd-v2/ ([v2.0 download](https://github.com/grokgames-collab/limpie-foot/releases/download/v2.0-hd/limpie_foot_hd.html))

## Limpie Foot HD v2.0

A full 3D remake of the same game: toon-shaded chibi players, a broadcast camera, bloom and depth of field, an autumn Barkhamsted with a church steeple, a river and a steel bridge, day-to-night lighting, a crowd, a synthesized soundtrack and an announcer. Same rules, nothing removed. It runs on phone (touch joystick + A/B) or PC (keyboard or gamepad).

**Play HD v2 in the browser:** https://grokgames-collab.github.io/limpie-foot/hd-v2/
**Download HD (one offline HTML file):** [limpie_foot_hd.html](https://github.com/grokgames-collab/limpie-foot/releases/download/v2.0-hd/limpie_foot_hd.html)

![HD title kick](screenshots/hd/title_kick.gif)

![HD title](screenshots/hd/01_title.jpg) ![HD select](screenshots/hd/02_select.jpg) ![HD gameplay](screenshots/hd/03_play.jpg) ![HD brawl](screenshots/hd/04_brawl.jpg) ![HD goal](screenshots/hd/05_goal.jpg) ![HD victory](screenshots/hd/06_winner.jpg) ![HD penalty box](screenshots/hd/07_penalty.jpg) ![HD shootout](screenshots/hd/08_shootout.jpg)

**HD controls:** P1 uses the arrows, Z = A (pass / slide tackle), X = B (shoot, hold for a power shot / steal), Enter = start. P2 uses WASD, F = A, G = B, T = start. Gamepads work and rumble. On a phone, play in landscape with the on-screen stick and the A/B buttons. To unlock Michelle on the select screen, type MICHELLE or tap Mike 10 times.

---

### Original NES version

**Play in the browser:** https://grokgames-collab.github.io/limpie-foot/

**Downloads (v1.4):**
- [limpie_foot.nes](https://github.com/grokgames-collab/limpie-foot/releases/download/v1.4/limpie_foot.nes): play it in any NES emulator (FCEUX, Mesen, Nestopia…) or on a flash cart
- [limpie_foot.html](https://github.com/grokgames-collab/limpie-foot/releases/download/v1.4/limpie_foot.html): one offline file. Open it in a browser and play (the ROM is embedded byte-for-byte)

![title intro](screenshots/title_kick_sequence.png)

![title](screenshots/03_title_logo.png) ![select](screenshots/07_select_done.png) ![gameplay](screenshots/10_play_dribble.png) ![goal](screenshots/20_goal_scene.png)

![sprites](screenshots/sprite_closeup.png)
![dribbling](screenshots/dribble_frames.png)
![in game](screenshots/ingame_closeup.png)

## The game
- Two-on-two on a green tennis court. Each side picks **three** characters: the first two play the field and the **third pick is the goalie**, who wears a white keeper jersey with team-coloured shorts. When a player is in the penalty box, that team plays with one field player in Barkhamsted, Connecticut. The net is gone but the posts are still there, and a chain-link fence runs all the way round. The goals are taped on the fence at the top and bottom, and the field scrolls vertically. There's no out of bounds: the ball rattles off the fence.
- Characters: Mike, Bryan, Nate, Mark, Jaimie and Chris, plus a secret character, **Michelle**.
- Two halves. A tie goes to a shootout. Too much rough play starts an Ice Hockey-style brawl, and the loser is walked to the penalty box.
- 1 player vs CPU, or 2 players.

## Controls
| | With the ball | On defense |
|---|---|---|
| **A** | Pass | Slide tackle |
| **B** | Shoot (hold to charge a power shot, release to fire; left/right aims) | Steal |

In a brawl, mash A and B.

**Keyboard (HTML):**
- P1: arrows, X = A, Z = B, Enter = Start, Right Shift = Select
- P2: WASD, G = A, F = B, T = Start, R = Select

**Gamepads:** the first pad is P1 and the second is P2.

**Phones:** an on-screen joystick plus A/B/Start/Select.

## Sound
Browsers only allow sound after you tap or press a key. The HTML turns sound on with your first tap, click, or key press. The yellow **TAP FOR SOUND** button at the top blinks until audio is running; after that it's a **SOUND ON / MUTED** toggle. On an iPhone, also check that the ringer switch isn't on silent.

## Secret: Michelle
On the character select screen:
- type **MICHELLE** (HTML), or
- tap **Mike** 10 times (phone), or
- on any emulator, put the P1 cursor on Mike and press **SELECT 10 times**.

## Building
Requires cc65, Python 3 (numpy, Pillow) and espeak-ng. Run `src/build.sh` to produce `release/limpie_foot.nes` and `release/limpie_foot.html`. The build checks that the ROM embedded in the HTML matches the .nes (SHA-256).

The HTML uses the [jsnes](https://github.com/bfirsh/jsnes) emulator (Apache-2.0) with the FCEUX default NES palette.

## Changes
- **v1.4:**
  - Sound:
    - Music, SFX and voice requests are now queued and handled inside the NMI, so the engine updates exactly once per frame.
    - The browser version locks the emulator to the audio clock with a prebuffered AudioWorklet: no stutter or slowdown on 60/120/144 Hz screens or slow phones.
    - The AudioWorklet now also works when the HTML file is opened locally.
  - No more missing pixels:
    - Head and body sprites never share a scanline.
    - A sprite page is shown only once it is finished (no half-built frames on lag frames).
    - Players are drawn front-to-back, and the order rotates only when more than 8 sprites share a line.
    - The HUD is split (score top-left, clock bottom-right) and drawn last.
    - Select-screen cursors no longer overlap the portraits.
  - Hair: Mark and Jaimie are golden blonde; everyone else has black hair with a white shine.
  - Title: the hero on the roof kicks the ball at the camera; it grows 8 → 16 → 32 → 48 px, the screen flashes and the logo appears.
- **v1.3:**
  - Proper kits: team-coloured jersey with a black waistband, then **white shorts**, two 3px legs with a gap, skin knees, white socks and black cleats, in every view and frame.
  - How it works: the body is now 16x16, and its bottom tiles use a separate sprite palette from the jersey tiles.
  - Keepers swap the two palettes, so they wear a white jersey with shorts in their team colour.
  - The dribbled ball keeps a 1–3px gap in front of the feet in every direction.
  - Mark was pale blonde in this version (fixed in v1.4).
- **v1.2:**
  - 2v2, with the 3rd pick as the goalie.
  - New players with shorts and separate legs.
  - Clean round ball with a shadow. When dribbling, it sits in front of the player's feet.
  - Green striped character-select background.
  - Sound fixes in the HTML: unlocks on every gesture and gamepad, iOS silent-switch handling, AudioWorklet, and a sound/mute button.
  - Easier goalie clearances.
- **v1.1:**
  - FCEUX NES palette.
  - Technos-style players.
  - Slower game with an easier CPU.
  - New goal scene.
