// Plays full matches with a scripted "novice" P1 and reports the score.
const mode = process.argv[2] || 'novice';
let seed = Number(process.argv[3] || 1);
Math.random = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x80000000; };
const h = require('./harness.cjs');
const { run, tap, until, G, gs, peek } = h;
h.gotoPlay();
let goals = [], lastGs = gs(), held = [], hold = 0, frames = 0, fights = 0;
while (frames < 40000) {
  const s = gs();
  if (s !== lastGs) {
    if (s === G.GOAL) goals.push(frames);
    if (s === G.FIGHT) fights++;
    lastGs = s;
  }
  if (s === G.VICTORY || s === G.TITLE) break;
  if (s === G.HALF || s === G.SHOOT) { tap('START'); frames += 8; continue; }
  if (s === G.FIGHT) { run(2, Math.random() < 0.5 ? ['A'] : ['B']); run(2); frames += 4; continue; }
  if (hold-- <= 0) {
    hold = 10 + Math.floor(Math.random() * 30);
    if (mode === 'idle') held = [];
    else {
      const dirs = [[], ['UP'], ['DOWN'], ['LEFT'], ['RIGHT'], ['UP', 'LEFT'], ['UP', 'RIGHT'], ['UP'], ['UP']];
      held = dirs[Math.floor(Math.random() * dirs.length)].slice();
      const r = Math.random();
      if (r < 0.15) held.push('B'); else if (r < 0.25) held.push('A');
    }
  }
  run(1, held); frames++;
}
const sc = [peek('_score'), h.mem()[h.labels['_score'] + 1]];
console.log(mode, 'seed', process.argv[3] || 1, 'score RED(human)', sc[0], '- BLUE(cpu)', sc[1], 'fights', fights, 'goal frames', goals.join(','), 'lag', h.peek16('_lagtotal'), '/', h.peek16('_playframes'), 'end gstate', gs());
