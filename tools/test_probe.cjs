// Per-scene probe: lag frames ($0304), sprites per scanline (from PPU OAM after each frame), OAM changes.
const h = require('./harness.cjs');
const { run, tap, until, G, gs, poke, mem, nes } = h;
const names = { 1: 'title', 2: 'select', 3: 'intro', 4: 'play', 5: 'goal', 6: 'fight', 7: 'half', 8: 'shoot', 9: 'victory' };
const st = {};
function frameStat() {
  const oam = nes.ppu.spriteMem;
  const tall = (nes.ppu.f_spriteSize === 1) ? 16 : 8;
  const lines = new Uint8Array(240);
  for (let i = 0; i < 64; i++) { const y = oam[i * 4]; if (y >= 239) continue; for (let l = y + 1; l < y + 1 + tall && l < 240; l++) lines[l]++; }
  let mx = 0, over = 0; for (let l = 0; l < 240; l++) { if (lines[l] > mx) mx = lines[l]; if (lines[l] > 8) over++; }
  const g = names[gs()] || gs(); const s = st[g] || (st[g] = { frames: 0, lag0: mem()[0x304], lag: 0, maxPerLine: 0, overFrames: 0, overLines: 0 });
  s.frames++; s.maxPerLine = Math.max(s.maxPerLine, mx); if (over) { s.overFrames++; s.overLines += over; }
  s.lag = (mem()[0x304] - s.lag0 + 256) % 256 + (s.lagwrap || 0);
}
const origRun = h.run;
function prun(n, p1 = [], p2 = []) { for (let i = 0; i < n; i++) { origRun(1, p1, p2); frameStat(); } }
function puntil(c, max = 3000, p1 = []) { for (let i = 0; i < max; i++) { if (c()) return true; prun(1, p1); } return false; }
function ptap(b) { prun(2, [b]); prun(6); }
prun(700);                       // title pan + idle
ptap('START'); prun(30); ptap('START'); prun(30); ptap('START'); puntil(() => gs() === G.SELECT, 300); prun(60);
['A', 'RIGHT', 'A', 'RIGHT', 'RIGHT', 'A'].forEach(ptap); prun(200); ptap('START');
puntil(() => gs() === G.PLAY, 900);
for (let k = 0; k < 30; k++) { const d = ['UP', 'LEFT', 'RIGHT', 'DOWN'][k % 4]; prun(40, [d]); ptap(k % 2 ? 'A' : 'B'); }
poke(0x302, 3); puntil(() => gs() === G.GOAL, 60); puntil(() => gs() !== G.GOAL, 600);
prun(300);
poke(0x302, 4); puntil(() => gs() === G.VICTORY || gs() === G.SHOOT, 4000);
puntil(() => gs() === G.VICTORY, 6000, []); prun(600);
for (const [k, v] of Object.entries(st)) console.log(k.padEnd(8), 'frames', String(v.frames).padStart(5), 'lag', String(v.lag).padStart(4), 'maxSprPerLine', v.maxPerLine, 'framesOver8', v.overFrames);
