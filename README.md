# Limpie Foot

A 2-on-2 (plus keepers) chain-link-fence soccer game for the **NES**: a real iNES ROM (MMC1), plus a single-file HTML version that runs that exact ROM in your browser on PC or phone.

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
