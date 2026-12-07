const puppeteer = require('puppeteer-core');
const path = require('path');
(async () => {
  const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.setViewport({ width: 1280, height: 800 });
  await p.goto('file://' + path.resolve(__dirname, '../release/limpie_foot.html'));
  const shaTxt = async () => p.$eval('#sha', e => e.textContent);
  await p.keyboard.press('KeyQ'); // start overlay
  const gs = () => p.evaluate(() => nes.cpu.mem[0x301]);
  const wait = ms => new Promise(r => setTimeout(r, ms));
  await wait(6000);
  console.log('after 6s gstate', await gs());
  await p.screenshot({ path: '../shots/html_desktop_title.png' });
  for (let i = 0; i < 3 && (await gs()) !== 2; i++) { await p.keyboard.press('Enter', { delay: 80 }); await wait(1200); }
  console.log('gstate (expect 2 select)', await gs());
  await p.keyboard.type('michelle', { delay: 60 }); await wait(500);
  console.log('unlock flag', await p.evaluate(() => nes.cpu.mem[0x300]));
  await p.screenshot({ path: '../shots/html_desktop_select.png' });
  for (let i = 0; i < 3; i++) { await p.keyboard.press('KeyX', { delay: 80 }); await wait(400); await p.keyboard.press('ArrowRight', { delay: 80 }); await wait(300); }
  await wait(1000); await p.keyboard.press('Enter', { delay: 80 }); await wait(9000);
  console.log('gstate (expect 3/4)', await gs());
  await p.keyboard.press('Enter', { delay: 80 }); await wait(9000); await p.keyboard.down('ArrowUp'); await wait(1500); await p.keyboard.up('ArrowUp'); console.log('in play gstate', await gs());
  await p.screenshot({ path: '../shots/html_desktop_play.png' });
  console.log('audio buffered', await p.evaluate(() => [audioCtx && audioCtx.state, abCount()]));
  console.log('sha', await shaTxt());
  // phone
  const m = await b.newPage(); m.on('pageerror', e => errs.push('m:' + e.message));
  await m.emulate(puppeteer.KnownDevices['iPhone 13']);
  await m.goto('file://' + path.resolve(__dirname, '../release/limpie_foot.html'));
  await m.tap('#overlay'); await wait(6000);
  const g2 = () => m.evaluate(() => nes.cpu.mem[0x301]);
  for (let i = 0; i < 4 && (await g2()) !== 2; i++) { await m.tap('#bSta'); await wait(1300); }
  console.log('phone gstate', await g2());
  const r = await m.$eval('#screen', e => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; });
  for (let i = 0; i < 10; i++) { await m.touchscreen.tap(r[0] + r[2] * 32 / 256, r[1] + r[3] * 70 / 240); await wait(120); }
  await wait(400);
  console.log('phone unlock', await m.evaluate(() => nes.cpu.mem[0x300]));
  await m.screenshot({ path: '../shots/html_phone_select.png' });
  await m.setViewport({ width: 844, height: 390, isMobile: true, hasTouch: true, deviceScaleFactor: 2, isLandscape: true });
  await wait(800);
  await m.screenshot({ path: '../shots/html_phone_landscape.png' });
  console.log('errors', errs);
  await b.close();
})();
