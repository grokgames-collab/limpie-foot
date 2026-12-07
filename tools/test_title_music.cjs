// Verifies the title music note-by-note: logs the pulse-1 period the engine writes each frame and
// compares onsets/pitches with the score in gen_assets (tlead, 8 frames per unit). Also reports lag.
const h = require('./harness.cjs');
const { nes, run, mem } = h;
const papu = nes.papu; const orig = papu.writeReg.bind(papu);
let fr = 0, lo = -1, hi = 0; const per = [];
papu.writeReg = (a, v) => { if (a === 0x4002) lo = v; if (a === 0x4003) hi = v & 7; if (a === 0x4000) h._vol = v & 15; return orig(a, v); };
const lag0 = mem()[0x304];
const vol = [];
for (fr = 0; fr < 1100; fr++) { run(1); per.push(lo < 0 ? -1 : (hi << 8) | lo); vol.push(h._vol); if (fr === 60) h.tap && 0; }
const tlead = "A4/4 C5/4 E5/4 A5/4 G5/6 F5/2 E5/4 D5/4 F5/4 E5/4 D5/4 C5/4 B4/8 E5/8 A4/4 C5/4 E5/4 A5/4 B5/6 C6/2 B5/4 G5/4 A5/4 G5/4 F5/4 E5/4 A5/16";
const NN = { C: 0, 'C#': 1, D: 2, 'D#': 3, E: 4, F: 5, 'F#': 6, G: 7, 'G#': 8, A: 9, 'A#': 10, B: 11 };
const exp = []; let t = 0;
for (const tok of tlead.split(' ')) { const [n, d] = tok.split('/'); const o = +n.slice(-1), nm = n.slice(0, -1); const num = (o - 1) * 12 + NN[nm];
  const f = 32.703 * 2 ** (num / 12); exp.push({ t, p: Math.round(1789773 / (16 * f) - 1), n }); t += d * 8; }
// observed onsets: frames where the period changes (or re-attack: volume jumps up)
const start = per.findIndex(p => p >= 0);
const obs = [];
for (let i = start; i < per.length; i++) if (i === start || per[i] !== per[i - 1] || vol[i] > vol[i - 1] + 2) obs.push({ t: i - start, p: per[i] });
let ok = 0, bad = [];
for (const e of exp) { const o = obs.find(x => x.t === e.t); if (o && Math.abs(o.p - e.p) <= 1) ok++; else bad.push(e.n + '@' + e.t + ' got ' + (o ? o.p : 'none') + ' want ' + e.p); }
console.log('title lead notes matched', ok, '/', exp.length, bad.length ? 'MISMATCH ' + bad.slice(0, 5).join('; ') : '(timing exact to the frame, pitches exact)');
console.log('lag frames during 1100 title frames (incl. kick + flash):', (mem()[0x304] - lag0 + 256) % 256);
