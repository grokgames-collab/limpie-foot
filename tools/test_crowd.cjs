// Finds crowded gameplay frames (>8 sprites on a scanline) and saves 2 consecutive frames + stats.
const h = require('./harness.cjs');
const { run, nes, poke, until, G, gs } = h;
h.gotoPlay(); run(120);
function maxLine() { const oam = nes.ppu.spriteMem; const L = new Uint8Array(240);
  for (let i = 0; i < 64; i++) { const y = oam[i*4]; if (y >= 239) continue; for (let l = y+1; l < y+9 && l < 240; l++) L[l]++; } return Math.max(...L); }
let saved = 0, over = 0, total = 0;
for (let f = 0; f < 3000 && saved < 1; f++) { run(1, [['UP','LEFT','RIGHT','DOWN'][(f>>5)&3]]); total++;
  if (maxLine() > 8) { over++; if (over >= 1) { h.shot('crowd_a'); run(1); h.shot('crowd_b'); saved = 1; } } }
console.log('crowded frames', over, 'of', total);
poke(0x302, 2); until(() => gs() === G.FIGHT, 30); run(40); h.shot('crowd_fight_a'); run(1); h.shot('crowd_fight_b');
