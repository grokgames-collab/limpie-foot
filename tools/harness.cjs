// Headless test harness for Limpie Foot (jsnes)
const fs = require('fs'), path = require('path');
const vm = require('vm');
const ctx = { console }; ctx.globalThis = ctx; ctx.window = ctx; ctx.self = ctx; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'node_modules/jsnes/dist/jsnes.min.js'), 'utf8'), ctx);
const jsnes = ctx.jsnes;
const { PNG } = require('pngjs');
const ROOT = path.resolve(__dirname, '..');
const romPath = process.env.ROM || path.join(ROOT, 'release/limpie_foot.nes');
const rom = fs.readFileSync(romPath);
const labels = {};
for (const l of fs.readFileSync(path.join(ROOT, 'work/labels.txt'), 'utf8').split('\n')) {
  const m = l.match(/^al ([0-9A-F]+) \.(\S+)/); if (m) labels[m[2]] = parseInt(m[1], 16);
}
let frameBuf = null; const audio = []; let recording = false;
const nes = new jsnes.NES({
  onFrame: b => { frameBuf = b; },
  onAudioSample: (l, r) => { if (recording) audio.push(l); },
  sampleRate: 44100, emulateSound: true,
});
nes.loadROM(rom.toString('binary'));
// use the same accurate NES palette as the HTML build (FCEUX default)
const PAL = JSON.parse(fs.readFileSync(path.join(__dirname, 'fceux_palette.json'), 'utf8'));
(function applyPal() { const pt = nes.ppu.palTable; pt.curTable = Uint32Array.from(PAL); pt.makeTables(); pt.currentEmph = -1; pt.setEmphasis(0); })();
const B = { A: 0, B: 1, SELECT: 2, START: 3, UP: 4, DOWN: 5, LEFT: 6, RIGHT: 7 };
const held = { 1: new Set(), 2: new Set() };
let frame = 0;
function setHeld(p, list) {
  for (const k of held[p]) if (!list.includes(k)) { nes.buttonUp(p, B[k]); held[p].delete(k); }
  for (const k of list) if (!held[p].has(k)) { nes.buttonDown(p, B[k]); held[p].add(k); }
}
function run(n, p1 = [], p2 = []) { setHeld(1, p1); setHeld(2, p2); for (let i = 0; i < n; i++) { nes.frame(); frame++; } }
function tap(btn, p = 1, gap = 6) { run(2, p === 1 ? [btn] : [], p === 2 ? [btn] : []); run(gap); }
const mem = () => nes.cpu.mem;
function peek(name) { const a = labels[name]; if (a === undefined) throw new Error('no label ' + name); return mem()[a]; }
function peek16(name) { const a = labels[name]; return mem()[a] | (mem()[a + 1] << 8); }
function poke(addr, v) { mem()[addr] = v; }
const shotsDir = path.join(ROOT, 'shots'); fs.mkdirSync(shotsDir, { recursive: true });
function shot(name) {
  const png = new PNG({ width: 512, height: 480 });
  for (let y = 0; y < 240; y++) for (let x = 0; x < 256; x++) {
    const c = frameBuf[y * 256 + x];
    for (let dy = 0; dy < 2; dy++) for (let dx = 0; dx < 2; dx++) {
      const o = ((y * 2 + dy) * 512 + x * 2 + dx) * 4;
      png.data[o] = c & 255; png.data[o + 1] = (c >> 8) & 255; png.data[o + 2] = (c >> 16) & 255; png.data[o + 3] = 255;
    }
  }
  const f = path.join(shotsDir, name + '.png'); fs.writeFileSync(f, PNG.sync.write(png));
  console.log('shot', name, 'frame', frame, 'gstate', mem()[0x301]);
}
function saveWav(name) {
  const n = audio.length, buf = Buffer.alloc(44 + n * 2);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * 2, 4); buf.write('WAVEfmt ', 8); buf.writeUInt32LE(16, 16);
  buf.writeUInt16LE(1, 20); buf.writeUInt16LE(1, 22); buf.writeUInt32LE(44100, 24); buf.writeUInt32LE(88200, 28);
  buf.writeUInt16LE(2, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(n * 2, 40);
  let peak = 0, mean = 0, ss = 0;
  for (let i = 0; i < n; i++) mean += audio[i]; mean /= Math.max(1, n);
  for (let i = 0; i < n; i++) { const v = Math.max(-1, Math.min(1, audio[i])); peak = Math.max(peak, Math.abs(v)); ss += (audio[i] - mean) ** 2; buf.writeInt16LE(Math.round(v * 32000), 44 + i * 2); }
  const rms = Math.sqrt(ss / Math.max(1, n));
  fs.writeFileSync(path.join(shotsDir, name + '.wav'), buf); console.log('wav', name, (n / 44100).toFixed(2) + 's', 'peak', peak.toFixed(3), 'rms(AC)', rms.toFixed(4), 'dBFS', (20 * Math.log10(rms + 1e-9)).toFixed(1));
  module.exports.lastRms = rms;
  audio.length = 0;
}
function until(cond, max = 3000, p1 = [], p2 = []) { for (let i = 0; i < max; i++) { if (cond()) return true; run(1, p1, p2); } console.log('TIMEOUT waiting at frame', frame, 'gstate', mem()[0x301]); return false; }
const G = { TITLE: 1, SELECT: 2, INTRO: 3, PLAY: 4, GOAL: 5, FIGHT: 6, HALF: 7, SHOOT: 8, VICTORY: 9 };
const gs = () => mem()[0x301];
module.exports = { nes, run, tap, peek, peek16, poke, shot, saveWav, until, G, gs, labels, mem, setRec: v => { recording = v; }, get frame() { return frame; } };
module.exports.gotoPlay = function (picks = ['A', 'RIGHT', 'A', 'RIGHT', 'A']) {
  const { run, tap, until, G, gs, peek } = module.exports;
  run(330); tap('START'); run(20); tap('START'); run(20); tap('START');
  until(() => gs() === G.SELECT, 300); run(20);
  for (const p of picks) tap(p);
  run(120); tap('START');
  return until(() => gs() === G.PLAY, 900);
};
