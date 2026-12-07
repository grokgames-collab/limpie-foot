# Limpie Foot

A 3-on-3 chain-link-fence soccer game for the **NES**: a real iNES ROM (MMC1), plus a single-file HTML version that runs that exact ROM in your browser on PC or phone.

**Play in the browser:** https://grokgames-collab.github.io/limpie-foot/

**Downloads (v1.1):**
- [limpie_foot.nes](https://github.com/grokgames-collab/limpie-foot/releases/download/v1.1/limpie_foot.nes): play it in any NES emulator (FCEUX, Mesen, Nestopia…) or on a flash cart
- [limpie_foot.html](https://github.com/grokgames-collab/limpie-foot/releases/download/v1.1/limpie_foot.html): one offline file. Open it in a browser and play (the ROM is embedded byte-for-byte)

![title](screenshots/03_title_logo.png) ![gameplay](screenshots/10_play_dribble.png) ![goal](screenshots/20_goal_scene.png)

## The game
- Three-on-three plus goalies on a green tennis court in Barkhamsted, Connecticut. The net is gone but the posts are still there, and a chain-link fence runs all the way round. The goals are taped on the fence at the top and bottom, and the field scrolls vertically. There's no out of bounds: the ball rattles off the fence.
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

## Secret: Michelle
On the character select screen:
- type **MICHELLE** (HTML), or
- tap **Mike** 10 times (phone), or
- on any emulator, put the P1 cursor on Mike and press **SELECT 10 times**.

## Building
Requires cc65, Python 3 (numpy, Pillow) and espeak-ng. Run `src/build.sh` to produce `release/limpie_foot.nes` and `release/limpie_foot.html`. The build checks that the ROM embedded in the HTML matches the .nes (SHA-256).

The HTML uses the [jsnes](https://github.com/bfirsh/jsnes) emulator (Apache-2.0) with the FCEUX default NES palette.
