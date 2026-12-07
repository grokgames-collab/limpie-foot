// Audio pacing / underrun test in headless Chrome: file:// and http://, normal and 4x/6x CPU throttling.
const puppeteer = require('puppeteer-core');
const path = require('path'), http = require('http'), fs = require('fs');
(async () => {
  const html = fs.readFileSync(path.resolve(__dirname, '../release/limpie_foot.html'));
  const srv = http.createServer((q, r) => { r.writeHead(200, { 'content-type': 'text/html' }); r.end(html); }).listen(8766, '127.0.0.1');
  const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
  const wait = ms => new Promise(r => setTimeout(r, ms));
  for (const [url, thr] of [['file://' + path.resolve(__dirname, '../release/limpie_foot.html'), 1], ['http://127.0.0.1:8766/', 1], ['http://127.0.0.1:8766/', 4], ['file://' + path.resolve(__dirname, '../release/limpie_foot.html'), 4]]) {
    const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    const cdp = await p.target().createCDPSession(); await cdp.send('Emulation.setCPUThrottlingRate', { rate: thr });
    await p.goto(url); await wait(400); await p.keyboard.press('KeyQ'); await wait(2500);
    const a = await p.evaluate(() => window.__audioDebug());
    const f0 = await p.evaluate(() => nes.cpu.mem[0x303] | 0); const t0 = Date.now();
    await wait(6000);
    const z = await p.evaluate(() => window.__audioDebug());
    const f1 = await p.evaluate(() => nes.cpu.mem[0x303] | 0);
    console.log((url.startsWith('file') ? 'file' : 'http') + ' cpu x' + thr, '| mode', z.mode, 'pacing', z.pacing, '| fps', z.fps, '| buffered', z.buffered, '| underruns during 6s', z.underruns - a.underruns, '| rms', z.rms.toFixed(3), errs.length ? 'ERR ' + errs : '');
    await p.close();
  }
  await b.close(); srv.close();
})();
