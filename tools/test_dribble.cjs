// Consecutive-frame dribble capture: shots/dribble/<dir>_<n>.png plus positions (json) for overlap checks.
const h = require('./harness.cjs');
const fs = require('fs'), path = require('path');
const { run, until, peek, peek16, G, gs, labels, mem } = h;
const dir = path.join(__dirname, '../shots/dribble'); fs.mkdirSync(dir, { recursive: true });
h.gotoPlay(); run(100);
const owner = () => peek('_owner');
until(() => owner() < 3, 600, ['UP']);
const log = [];
const rd = (n, i) => mem()[labels[n] + i];
const pyOf = e => rd('_py', e * 2) | (rd('_py', e * 2 + 1) << 8);
for (const d of ['LEFT', 'RIGHT', 'DOWN', 'UP']) {
  run(20, [d]);
  for (let i = 0; i < 12; i++) {
    run(1, [d]);
    const o = owner(); if (o > 5) { console.log('lost ball during', d); break; }
    const s16 = v => v > 32767 ? v - 65536 : v;
    const e = { d, i, frame: h.frame, owner: o, px: rd('_px', o), py: pyOf(o), bpx: peek('_bpx'), bpy: peek16('_bpy'), bz: s16(peek16('_bz')), cam: s16(peek16('_cam_y')) };
    log.push(e); h.shot('dribble/' + d.toLowerCase() + '_' + String(i).padStart(2, '0'));
  }
}
fs.writeFileSync(path.join(dir, 'log.json'), JSON.stringify(log));
console.log('frames', log.length);
