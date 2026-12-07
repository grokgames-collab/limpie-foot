#!/usr/bin/env python3
"""Builds release/limpie_foot.html: a single offline file that embeds the exact
release/limpie_foot.nes bytes (base64) plus the jsnes emulator."""
import base64, hashlib, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = open(os.path.join(ROOT, 'release/limpie_foot.nes'), 'rb').read()
sha = hashlib.sha256(rom).hexdigest()
jsnes = open(os.path.join(ROOT, 'tools/node_modules/jsnes/dist/jsnes.min.js')).read()
jsnes = jsnes.replace('//# sourceMappingURL=jsnes.min.js.map', '')
b64 = base64.b64encode(rom).decode()
# Accurate NES palette: FCEUX default palette (FCEUX.pal), stored as jsnes 0xBBGGRR words
_pal = open('/usr/share/fceux/palettes/FCEUX.pal', 'rb').read()[:192] if os.path.exists('/usr/share/fceux/palettes/FCEUX.pal') else open(os.path.join(ROOT, 'src/FCEUX.pal'), 'rb').read()[:192]
NESPAL = ','.join('0x%06X' % ((_pal[i*3+2] << 16) | (_pal[i*3+1] << 8) | _pal[i*3]) for i in range(64))
html = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<title>Limpie Foot (NES)</title>
<style>
  :root { --btn: #c8102e; --btn2: #1e3a8a; --ui: #f5f5f5; }
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  html, body { margin: 0; height: 100%; background: #0b0b14; color: var(--ui); font-family: "Press Start 2P", ui-monospace, Menlo, Consolas, monospace; overflow: hidden; touch-action: none; -webkit-user-select: none; user-select: none; }
  #app { position: fixed; inset: 0; display: flex; flex-direction: column; align-items: center; }
  #bar { width: 100%; display: flex; gap: 6px; align-items: center; justify-content: center; padding: 6px; font-size: 11px; flex-wrap: wrap; }
  #bar button.warn { background: #ffd84a; color: #000; border-color: #fff; animation: blink 1.2s steps(2) infinite; }
  #bar button, #bar a { background: #222a44; color: #fff; border: 1px solid #44507a; border-radius: 6px; padding: 6px 9px; font: inherit; font-size: 11px; text-decoration: none; cursor: pointer; }
  #stage { flex: 1 1 auto; width: 100%; display: flex; align-items: center; justify-content: center; min-height: 0; position: relative; }
  canvas#screen { image-rendering: pixelated; image-rendering: crisp-edges; background: #000; box-shadow: 0 0 0 3px #222a44, 0 10px 40px #000; }
  #pad { width: 100%; height: 0; position: relative; display: none; }
  body.touch #pad { display: block; height: 38vh; min-height: 190px; }
  body.touch.landscape #pad { position: fixed; inset: 0; height: auto; pointer-events: none; }
  body.touch.landscape #pad > * { pointer-events: auto; }
  #stick { position: absolute; left: 6%; top: 50%; width: 150px; height: 150px; margin-top: -75px; border-radius: 50%; background: radial-gradient(circle, #2a3358 0%, #161b30 70%); border: 3px solid #3d4875; }
  body.landscape #stick { left: 3%; top: auto; bottom: 8%; margin-top: 0; }
  #knob { position: absolute; left: 50%; top: 50%; width: 64px; height: 64px; margin: -32px 0 0 -32px; border-radius: 50%; background: radial-gradient(circle at 35% 30%, #8d9ad0, #4a5694); box-shadow: 0 4px 10px #0008; }
  .btn { position: absolute; border-radius: 50%; width: 78px; height: 78px; display: flex; align-items: center; justify-content: center; font-size: 22px; color: #fff; background: radial-gradient(circle at 35% 30%, #ff5a6e, var(--btn)); border: 3px solid #7a0a1c; box-shadow: 0 5px 0 #50050f; }
  .btn.on { transform: translateY(3px); box-shadow: 0 2px 0 #50050f; filter: brightness(1.25); }
  #bA { right: 5%; top: 50%; margin-top: -70px; }
  #bB { right: calc(5% + 92px); top: 50%; margin-top: -20px; }
  body.landscape #bA { top: auto; bottom: 22%; margin-top: 0; }
  body.landscape #bB { top: auto; bottom: 8%; margin-top: 0; }
  .pill { position: absolute; bottom: 6%; width: 74px; height: 30px; border-radius: 16px; background: #39405e; border: 2px solid #59628a; font-size: 10px; display: flex; align-items: center; justify-content: center; color: #ddd; }
  .pill.on { filter: brightness(1.4); }
  #bSel { left: calc(50% - 82px); }
  #bSta { left: calc(50% + 8px); }
  body.landscape #bSel { left: auto; right: 3%; top: 56px; bottom: auto; }
  body.landscape #bSta { left: auto; right: calc(3% + 84px); top: 56px; bottom: auto; }
  #overlay { position: fixed; inset: 0; background: #000c; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; gap: 14px; z-index: 10; cursor: pointer; padding: 20px; }
  #overlay h1 { margin: 0; font-size: 34px; letter-spacing: 3px; color: #7fb2ff; text-shadow: 3px 3px 0 #1e3a8a, 6px 6px 0 #000; }
  #overlay p { margin: 0; font-size: 13px; line-height: 1.7; max-width: 560px; color: #ddd; }
  #overlay .go { font-size: 18px; color: #ffd84a; animation: blink 1s steps(2) infinite; }
  @keyframes blink { 50% { opacity: 0; } }
  #help { position: fixed; inset: 0; background: #000e; display: none; z-index: 11; overflow: auto; padding: 22px; font-size: 12px; line-height: 1.8; }
  #help.show { display: block; }
  #help table { border-collapse: collapse; margin: 8px 0 14px; }
  #help td { border: 1px solid #333a5a; padding: 4px 10px; }
  #help h2 { color: #ffd84a; font-size: 15px; margin: 14px 0 4px; }
  #toast { position: fixed; left: 50%; top: 18%; transform: translateX(-50%); background: #ffd84a; color: #000; padding: 10px 16px; border-radius: 8px; font-size: 13px; display: none; z-index: 12; box-shadow: 0 6px 20px #000a; }
  #pads { font-size: 10px; color: #9aa4c8; }
</style>
</head>
<body>
<div id="app">
  <div id="bar">
    <button id="bHelp">? CONTROLS</button>
    <button id="bSound" class="warn">&#x1F508; TAP FOR SOUND</button>
    <button id="bPause">PAUSE</button>
    <button id="bReset">RESET</button>
    <button id="bFull">FULLSCREEN</button>
    <button id="bTouch">TOUCH PAD</button>
    <a id="dl" download="limpie_foot.nes" href="#">DOWNLOAD .NES</a>
    <span id="pads"></span>
  </div>
  <div id="stage"><canvas id="screen" width="256" height="240"></canvas></div>
  <div id="pad">
    <div id="stick"><div id="knob"></div></div>
    <div class="btn" id="bB">B</div>
    <div class="btn" id="bA">A</div>
    <div class="pill" id="bSel">SELECT</div>
    <div class="pill" id="bSta">START</div>
  </div>
</div>
<div id="overlay">
  <h1>LIMPIE FOOT</h1>
  <p>3-on-3 chain-link soccer in Barkhamsted, Connecticut.<br>A real NES ROM running in your browser.</p>
  <p class="go">TAP OR PRESS ANY KEY TO START</p>
  <p style="font-size:11px;color:#ffd84a">&#x1F50A; Sound starts with your first tap / key. On iPhone, also check the ringer switch and volume.</p>
  <p style="font-size:10px;color:#888">Keyboard, gamepads (1 or 2) and touch controls supported</p>
</div>
<div id="help">
  <h2>LIMPIE FOOT - CONTROLS</h2>
  <table>
    <tr><td></td><td>Player 1</td><td>Player 2</td></tr>
    <tr><td>Move</td><td>Arrow keys</td><td>W A S D</td></tr>
    <tr><td>A</td><td>X</td><td>G</td></tr>
    <tr><td>B</td><td>Z</td><td>F</td></tr>
    <tr><td>Start</td><td>Enter</td><td>T</td></tr>
    <tr><td>Select</td><td>Right Shift / Tab</td><td>R</td></tr>
  </table>
  <p>Gamepads: first pad = Player 1, second pad = Player 2. D-pad or left stick moves, south/west face buttons = B, east/north = A, Start, Back/Select.</p>
  <p>Phones: on-screen joystick + A/B + Start/Select drive Player 1.</p>
  <h2>HOW TO PLAY</h2>
  <p>With the ball: A = pass, B = shoot (hold B to charge a POWER SHOT, release to fire; left/right aims).<br>
  On defense: A = hard slide tackle, B = steal.<br>
  Too many slide tackles and the players start a brawl - mash A and B as fast as you can! The losing side has one player escorted by the referee to the penalty box against the side fence.<br>
  Ties after two halves go to a shootout: aim with left/right, B to shoot. When you are the keeper, hold left/right to choose a dive.</p>
  <h2>SECRET</h2>
  <p>On the character select screen type <b>MICHELLE</b> on the keyboard, tap MIKE ten times on a phone, or (on any NES/emulator) put the P1 cursor on MIKE and press SELECT ten times.</p>
  <p style="font-size:10px;color:#888">ROM SHA-256: <span id="sha">@SHA@</span></p>
  <p><button onclick="document.getElementById('help').classList.remove('show')" style="font:inherit;padding:8px 14px">CLOSE</button></p>
</div>
<div id="toast"></div>
<script>@JSNES@</script>
<script>
"use strict";
const ROM_B64 = "@ROM@";
const ROM_SHA256 = "@SHA@";
const romBin = atob(ROM_B64);
const romBytes = new Uint8Array(romBin.length);
for (let i = 0; i < romBin.length; i++) romBytes[i] = romBin.charCodeAt(i);
document.getElementById('dl').href = URL.createObjectURL(new Blob([romBytes], { type: 'application/octet-stream' }));

const canvas = document.getElementById('screen');
const ctx2d = canvas.getContext('2d');
const img = ctx2d.createImageData(256, 240);
const buf32 = new Uint32Array(img.data.buffer);
let audioCtx = null, node = null;
const AB = new Float32Array(32768); let abR = 0, abW = 0;
function abCount() { return (abW - abR + AB.length) % AB.length; }
let nes = null, running = false, paused = false;

function makeNES(sampleRate) {
  nes = new jsnes.NES({
    onFrame: fb => { for (let i = 0; i < 61440; i++) buf32[i] = 0xFF000000 | fb[i]; },
    onAudioSample: (l, r) => {
      const v = (l + r) * 0.5;
      if (audioMode === 'worklet') { if (chunkN < chunk.length) chunk[chunkN++] = v; }
      else { AB[abW] = v; abW = (abW + 1) % AB.length; if (abCount() > 24000) abR = (abR + 1) % AB.length; }
      produced++;
    },
    sampleRate: sampleRate || 44100, emulateSound: !!sampleRate,
  });
  nes.loadROM(romBin);
  applyPalette();
}
const NES_PALETTE = [@NESPAL@];
function applyPalette() {
  const pt = nes.ppu.palTable;
  pt.curTable = Uint32Array.from(NES_PALETTE); pt.makeTables(); pt.currentEmph = -1; pt.setEmphasis(0);
}
// ---------------------------------------------------------------- audio
// The AudioContext is created (suspended is fine) before the NES so the APU runs at the device rate,
// then resumed on EVERY user gesture until it is actually running (iOS needs touchend/click; a gamepad
// press is not a user activation, so a game started from a pad stays silent until a tap/key).
let audioMode = 'none', gainNode = null, analyser = null, muted = false, silentEl = null;
const chunk = new Float32Array(8192); let chunkN = 0;
// audio-clock pacing state: the emulator runs exactly as fast as the sound card consumes samples
let produced = 0, wkBuf = 0, wkAt = 0, wkPosted = 0, underruns = 0, framesRun = 0, fpsT0 = 0, fps = 0;
const WORKLET_SRC = `class NesOut extends AudioWorkletProcessor {
  constructor() { super(); this.N = 32768; this.b = new Float32Array(this.N); this.r = 0; this.w = 0; this.last = 0;
    this.pre = 2048; this.fill = true; this.under = 0; this.n = 0;
    this.port.onmessage = e => { const d = e.data; if (d.cfg) { this.pre = d.cfg; return; }
      for (let i = 0; i < d.length; i++) { this.b[this.w] = d[i]; this.w = (this.w + 1) % this.N; }
      if (this.count() > 24000) this.r = (this.w - 4096 + this.N) % this.N; };   // way too far ahead (tab was frozen): jump close to live
  }
  count() { return (this.w - this.r + this.N) % this.N; }
  process(inputs, outputs) { const out = outputs[0]; const o = out[0];
    if (this.fill && this.count() >= this.pre) this.fill = false;              // prefill before playing: no stutter at start
    for (let i = 0; i < o.length; i++) {
      if (!this.fill && this.r !== this.w) { this.last = this.b[this.r]; this.r = (this.r + 1) % this.N; }
      else { if (!this.fill) { this.fill = true; this.under++; } this.last *= 0.995; }
      o[i] = this.last; }
    for (let c = 1; c < out.length; c++) out[c].set(o);
    if ((++this.n & 15) === 0) this.port.postMessage({ buf: this.count(), under: this.under });
    return true; } }
registerProcessor('nes-out', NesOut);`;
const SILENT_WAV = 'data:audio/wav;base64,@SILENT@';
function createAudio() {
  if (audioCtx) return audioCtx.sampleRate;
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return 0;
  try { audioCtx = new AC({ latencyHint: 'interactive' }); } catch (e) { try { audioCtx = new AC(); } catch (e2) { return 0; } }
  try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) {}
  gainNode = audioCtx.createGain(); gainNode.gain.value = muted ? 0 : 1;
  analyser = audioCtx.createAnalyser(); analyser.fftSize = 2048;
  gainNode.connect(analyser); analyser.connect(audioCtx.destination);
  startScriptProcessor();               // works immediately; upgraded to an AudioWorklet below if available
  if (audioCtx.audioWorklet) {
    // Blob URL first; file:// pages (opaque origin) may refuse it, so try a data: URL next, else keep ScriptProcessor
    const urls = [];
    try { urls.push(URL.createObjectURL(new Blob([WORKLET_SRC], { type: 'application/javascript' }))); } catch (e) {}
    urls.push('data:application/javascript;base64,' + btoa(WORKLET_SRC));
    const tryLoad = k => {
      if (k >= urls.length) { console.warn('AudioWorklet unavailable, using ScriptProcessor'); return; }
      audioCtx.audioWorklet.addModule(urls[k]).then(() => {

      const wn = new AudioWorkletNode(audioCtx, 'nes-out', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [2] });
      wn.connect(gainNode);
      wn.port.onmessage = e => { wkBuf = e.data.buf; underruns = e.data.under; wkAt = performance.now(); wkPosted = 0; };
      wn.port.postMessage({ cfg: TARGET_WK - 800 }); wkAt = performance.now(); wkBuf = 0; wkPosted = 0;
      if (node) { try { node.disconnect(); } catch (e) {} node.onaudioprocess = null; node = null; }
      node = wn; audioMode = 'worklet'; chunkN = 0;
      }).catch(() => tryLoad(k + 1));
    };
    tryLoad(0);
  }
  return audioCtx.sampleRate;
}
function startScriptProcessor() {
  const sp = audioCtx.createScriptProcessor(4096, 1, 1);   // 1 input channel: WebKit skips onaudioprocess with 0 inputs
  let last = 0;
  sp.onaudioprocess = e => {
    const out = e.outputBuffer.getChannelData(0);
    for (let i = 0; i < out.length; i++) {
      if (abR !== abW && !paused) { last = AB[abR]; abR = (abR + 1) % AB.length; }
      else { last *= 0.98; if (i === 0 && running && !paused) underruns++; }
      out[i] = last;
    }
  };
  sp.connect(gainNode);
  node = sp; audioMode = 'script';
}
function flushAudio() {
  if (audioMode === 'worklet' && chunkN) { node.port.postMessage(chunk.slice(0, chunkN)); wkPosted += chunkN; produced += chunkN; chunkN = 0; }
}
function unlockAudio() {
  if (!audioCtx) return;
  if (audioCtx.state !== 'running') {
    audioCtx.resume().then(updateSoundBtn, () => {});
    try { const b = audioCtx.createBuffer(1, 1, 22050), src = audioCtx.createBufferSource(); src.buffer = b; src.connect(audioCtx.destination); src.start(0); } catch (e) {}
  }
  // iOS: a playing <audio> element moves the page to the "playback" audio session so the ringer switch doesn't mute Web Audio
  if (!silentEl && /iP(hone|ad|od)|Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 0) {
    silentEl = new Audio(SILENT_WAV); silentEl.loop = true; silentEl.setAttribute('playsinline', ''); silentEl.play().catch(() => { silentEl = null; });
  }
  updateSoundBtn();
}
function updateSoundBtn() {
  const b = document.getElementById('bSound'); if (!b) return;
  if (!audioCtx || audioCtx.state !== 'running') { b.textContent = '\u{1F508} TAP FOR SOUND'; b.classList.add('warn'); }
  else { b.textContent = muted ? '\u{1F507} MUTED' : '\u{1F50A} SOUND ON'; b.classList.remove('warn'); }
}
for (const ev of ['pointerdown', 'pointerup', 'touchstart', 'touchend', 'mousedown', 'click', 'keydown'])
  window.addEventListener(ev, unlockAudio, { capture: true, passive: true });
window.__audioDebug = () => {
  let rms = 0;
  if (analyser) { const d = new Float32Array(analyser.fftSize); analyser.getFloatTimeDomainData(d); for (const v of d) rms += v * v; rms = Math.sqrt(rms / d.length); }
  return { state: audioCtx ? audioCtx.state : 'none', rate: audioCtx ? audioCtx.sampleRate : 0, mode: audioMode, muted, rms, buffered: Math.round(audioBuffered()), underruns, fps, pacing: audioPaced() ? 'audio' : 'time' };
};

// ---------------------------------------------------------------- input
const BTN = { A: 0, B: 1, SELECT: 2, START: 3, UP: 4, DOWN: 5, LEFT: 6, RIGHT: 7 };
const src = { 1: { key: new Set(), pad: new Set(), touch: new Set() }, 2: { key: new Set(), pad: new Set(), touch: new Set() } };
const cur = { 1: new Set(), 2: new Set() };
const KEYS = {
  ArrowUp: [1, 'UP'], ArrowDown: [1, 'DOWN'], ArrowLeft: [1, 'LEFT'], ArrowRight: [1, 'RIGHT'],
  KeyX: [1, 'A'], KeyZ: [1, 'B'], Enter: [1, 'START'], ShiftRight: [1, 'SELECT'], Tab: [1, 'SELECT'], Space: [1, 'START'],
  KeyW: [2, 'UP'], KeyS: [2, 'DOWN'], KeyA: [2, 'LEFT'], KeyD: [2, 'RIGHT'],
  KeyG: [2, 'A'], KeyF: [2, 'B'], KeyT: [2, 'START'], KeyR: [2, 'SELECT'],
};
function syncButtons() {
  if (!nes) return;
  for (const p of [1, 2]) {
    const want = new Set([...src[p].key, ...src[p].pad, ...src[p].touch]);
    for (const b of cur[p]) if (!want.has(b)) { nes.buttonUp(p, BTN[b]); cur[p].delete(b); }
    for (const b of want) if (!cur[p].has(b)) { nes.buttonDown(p, BTN[b]); cur[p].add(b); }
  }
}
// Michelle secret: typed on the keyboard while on the character select screen
let typed = '';
const GSTATE = 0x0301, UNLOCK = 0x0300, G_SELECT = 2;
function onSelectScreen() { return nes && nes.cpu.mem[GSTATE] === G_SELECT; }
function unlockMichelle(how) {
  if (!nes || nes.cpu.mem[UNLOCK]) return;
  nes.cpu.mem[UNLOCK] = 1;
  toast('MICHELLE UNLOCKED! (' + how + ')');
}
function toast(t) { const el = document.getElementById('toast'); el.textContent = t; el.style.display = 'block'; clearTimeout(toast.t); toast.t = setTimeout(() => el.style.display = 'none', 2500); }
window.addEventListener('keydown', e => {
  if (e.key && e.key.length === 1) {
    typed = (typed + e.key.toLowerCase()).slice(-8);
    if (typed === 'michelle' && onSelectScreen()) unlockMichelle('typed');
  }
  const m = KEYS[e.code];
  if (m) { src[m[0]].key.add(m[1]); e.preventDefault(); syncButtons(); }
  if (!running) begin();
});
window.addEventListener('keyup', e => { const m = KEYS[e.code]; if (m) { src[m[0]].key.delete(m[1]); e.preventDefault(); syncButtons(); } });
window.addEventListener('blur', () => { for (const p of [1, 2]) src[p].key.clear(); syncButtons(); });

function pollGamepads() {
  const gps = navigator.getGamepads ? navigator.getGamepads() : [];
  const list = []; for (const g of gps) if (g && g.connected) list.push(g);
  document.getElementById('pads').textContent = list.length ? ('GAMEPADS: ' + list.length) : '';
  for (const p of [1, 2]) {
    const s = src[p].pad; s.clear();
    const g = list[p - 1]; if (!g) continue;
    const b = i => g.buttons[i] && (g.buttons[i].pressed || g.buttons[i].value > 0.5);
    const ax = g.axes[0] || 0, ay = g.axes[1] || 0;
    if (b(12) || ay < -0.45) s.add('UP');
    if (b(13) || ay > 0.45) s.add('DOWN');
    if (b(14) || ax < -0.45) s.add('LEFT');
    if (b(15) || ax > 0.45) s.add('RIGHT');
    if (b(1) || b(3)) s.add('A');
    if (b(0) || b(2)) s.add('B');
    if (b(9)) s.add('START');
    if (b(8)) s.add('SELECT');
    if (s.size && !running) begin();
  }
}

// ---------------------------------------------------------------- touch
const isTouch = ('ontouchstart' in window) || navigator.maxTouchPoints > 0;
if (isTouch) document.body.classList.add('touch');
document.getElementById('bTouch').onclick = () => { document.body.classList.toggle('touch'); layout(); };
const stick = document.getElementById('stick'), knob = document.getElementById('knob');
const btnEls = { A: document.getElementById('bA'), B: document.getElementById('bB'), START: document.getElementById('bSta'), SELECT: document.getElementById('bSel') };
const ptr = new Map(); // pointerId -> {type:'stick'|'btn', ...}
function stickDirs(cx, cy, x, y, r) {
  const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy), out = [];
  const k = Math.min(1, d / r);
  knob.style.transform = `translate(${dx / Math.max(d, 1) * k * r * 0.6}px, ${dy / Math.max(d, 1) * k * r * 0.6}px)`;
  if (d < r * 0.22) return out;
  const a = Math.atan2(dy, dx) * 180 / Math.PI; // -180..180, 0 = right
  if (a > -67.5 && a < 67.5) out.push('RIGHT');
  if (a > 112.5 || a < -112.5) out.push('LEFT');
  if (a > 22.5 && a < 157.5) out.push('DOWN');
  if (a < -22.5 && a > -157.5) out.push('UP');
  return out;
}
function btnsAt(x, y) {
  const out = [];
  for (const [k, el] of Object.entries(btnEls)) {
    const r = el.getBoundingClientRect(); const pad = 14;
    if (x >= r.left - pad && x <= r.right + pad && y >= r.top - pad && y <= r.bottom + pad) out.push(k);
  }
  return out;
}
function recomputeTouch() {
  const s = src[1].touch; s.clear();
  for (const v of ptr.values()) for (const b of v.btns) s.add(b);
  for (const [k, el] of Object.entries(btnEls)) el.classList.toggle('on', s.has(k));
  syncButtons();
}
function onPtr(e) {
  if (e.pointerType === 'mouse' && !document.body.classList.contains('touch')) return;
  const id = e.pointerId;
  if (e.type === 'pointerdown') {
    if (!running) begin();
    const sr = stick.getBoundingClientRect();
    const cx = sr.left + sr.width / 2, cy = sr.top + sr.height / 2;
    if (Math.hypot(e.clientX - cx, e.clientY - cy) < sr.width * 0.75) ptr.set(id, { type: 'stick', cx, cy, r: sr.width / 2, btns: stickDirs(cx, cy, e.clientX, e.clientY, sr.width / 2) });
    else { const b = btnsAt(e.clientX, e.clientY); if (!b.length) return; ptr.set(id, { type: 'btn', btns: b }); }
    e.preventDefault();
  } else if (e.type === 'pointermove') {
    const p = ptr.get(id); if (!p) return;
    p.btns = p.type === 'stick' ? stickDirs(p.cx, p.cy, e.clientX, e.clientY, p.r) : btnsAt(e.clientX, e.clientY);
    e.preventDefault();
  } else {
    const p = ptr.get(id); if (!p) return;
    if (p.type === 'stick') knob.style.transform = '';
    ptr.delete(id);
  }
  recomputeTouch();
}
const padEl = document.getElementById('pad');
for (const t of ['pointerdown', 'pointermove', 'pointerup', 'pointercancel']) padEl.addEventListener(t, onPtr, { passive: false });
// Michelle secret on phones: tap the MIKE portrait on the select screen 10 times
let mikeTaps = 0;
canvas.addEventListener('pointerdown', e => {
  if (!running) { begin(); return; }
  if (!onSelectScreen()) { mikeTaps = 0; return; }
  const r = canvas.getBoundingClientRect();
  const x = (e.clientX - r.left) / r.width * 256, y = (e.clientY - r.top) / r.height * 240;
  if (x >= 2 && x <= 62 && y >= 30 && y <= 110) {
    mikeTaps++;
    if (mikeTaps < 10) toast('MIKE x' + mikeTaps); else unlockMichelle('10 taps');
  }
});
document.addEventListener('touchmove', e => e.preventDefault(), { passive: false });

// ---------------------------------------------------------------- layout & loop
function layout() {
  const land = window.innerWidth > window.innerHeight;
  document.body.classList.toggle('landscape', land);
  const stage = document.getElementById('stage').getBoundingClientRect();
  let w = stage.width - 8, h = stage.height - 8;
  const s = Math.max(1, Math.min(w / 256, h / 240));
  const sc = s >= 2 ? Math.floor(s) : s;
  canvas.style.width = Math.floor(256 * sc) + 'px';
  canvas.style.height = Math.floor(240 * sc) + 'px';
}
window.addEventListener('resize', layout); window.addEventListener('orientationchange', () => setTimeout(layout, 200));
layout();

let lastT = 0, acc = 0; const FRAME_MS = 1000 / 60.0988;
// Sample-accurate pacing: when sound is running, run NES frames only while the audio queue is below its
// target (about 3 frames), so the game is locked to the audio clock (60.1 fps on 60/120/144 Hz screens,
// no underruns from rAF jitter). Without running audio, fall back to wall-clock pacing.
const TARGET_WK = 3200, TARGET_SP = 6144;
function audioPaced() { return audioCtx && audioCtx.state === 'running' && (audioMode === 'worklet' || audioMode === 'script'); }
function audioBuffered() {
  if (audioMode === 'script') return abCount();
  if (audioMode === 'worklet') return wkBuf + wkPosted + chunkN - (performance.now() - wkAt) * (audioCtx ? audioCtx.sampleRate : 48000) / 1000;
  return 0;
}
function loop(t) {
  requestAnimationFrame(loop);
  pollGamepads(); syncButtons();
  if (!running || paused) { lastT = t; return; }
  let dt = t - lastT; lastT = t; if (dt > 100) dt = FRAME_MS;
  let n = 0;
  if (audioPaced()) {
    const target = audioMode === 'worklet' ? TARGET_WK : TARGET_SP;
    acc = 0;
    while (audioBuffered() < target && n < 5) { nes.frame(); n++; flushAudio(); }
  } else {
    acc += dt;
    while (acc >= FRAME_MS && n < 4) { nes.frame(); acc -= FRAME_MS; n++; }
    flushAudio();
  }
  framesRun += n;
  if (t - fpsT0 >= 1000) { fps = Math.round(framesRun * 1000 / (t - fpsT0)); framesRun = 0; fpsT0 = t; }
  if (n) ctx2d.putImageData(img, 0, 0);
}
function begin() {
  if (running) return;
  document.getElementById('overlay').style.display = 'none';
  const sr = createAudio();
  makeNES(sr);
  unlockAudio();
  running = true; lastT = performance.now();
}
document.getElementById('overlay').addEventListener('pointerdown', e => { e.preventDefault(); begin(); });
document.getElementById('bSound').onclick = () => {
  if (!audioCtx || audioCtx.state !== 'running') { if (!running) begin(); unlockAudio(); return; }
  muted = !muted; if (gainNode) gainNode.gain.value = muted ? 0 : 1; updateSoundBtn();
};
updateSoundBtn();
document.getElementById('bPause').onclick = () => { paused = !paused; document.getElementById('bPause').textContent = paused ? 'RESUME' : 'PAUSE'; };
document.getElementById('bReset').onclick = () => { if (nes) { nes.reloadROM(); applyPalette(); } };
document.getElementById('bHelp').onclick = () => document.getElementById('help').classList.add('show');
document.getElementById('bFull').onclick = () => { const d = document.documentElement; (d.requestFullscreen || d.webkitRequestFullscreen || (() => {})).call(d); setTimeout(layout, 300); };
document.addEventListener('visibilitychange', () => { if (document.hidden && running && !paused) document.getElementById('bPause').click(); });
ctx2d.fillStyle = '#000'; ctx2d.fillRect(0, 0, 256, 240);
requestAnimationFrame(loop);
// integrity check shown in the help panel
if (window.crypto && crypto.subtle) crypto.subtle.digest('SHA-256', romBytes).then(h => {
  const hex = [...new Uint8Array(h)].map(b => b.toString(16).padStart(2, '0')).join('');
  document.getElementById('sha').textContent = hex + (hex === ROM_SHA256 ? ' (verified)' : ' (MISMATCH)');
}).catch(() => {});
</script>
</body>
</html>
'''
import io, wave as _wave
_b = io.BytesIO(); _w = _wave.open(_b, 'wb'); _w.setnchannels(1); _w.setsampwidth(1); _w.setframerate(8000); _w.writeframes(bytes([128]) * 4000); _w.close()
SILENT = base64.b64encode(_b.getvalue()).decode()
html = html.replace('@SILENT@', SILENT).replace('@NESPAL@', NESPAL).replace('@JSNES@', jsnes).replace('@ROM@', b64).replace('@SHA@', sha)
out = os.path.join(ROOT, 'release/limpie_foot.html')
open(out, 'w').write(html)
# verify embedded ROM is byte-identical
m = re.search(r'const ROM_B64 = "([A-Za-z0-9+/=]+)"', open(out).read())
emb = base64.b64decode(m.group(1))
assert hashlib.sha256(emb).hexdigest() == sha, 'embedded ROM mismatch'
print('html ok', os.path.getsize(out), 'bytes; embedded ROM sha256', sha)
