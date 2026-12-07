// Checks that sound actually reaches the Web Audio output in the HTML build (default autoplay policy).
const puppeteer = require('puppeteer-core');
const path = require('path');
(async () => {
  const file = 'file://' + path.resolve(__dirname, '../release/limpie_foot.html');
  const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox'] });
  const wait = ms => new Promise(r => setTimeout(r, ms));
  for (const dev of ['desktop-key', 'desktop-click', 'iphone-tap', 'gamepad-start-then-tap']) {
    const p = await b.newPage();
    if (dev.startsWith('iphone')) await p.emulate(puppeteer.KnownDevices['iPhone 13']);
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto(file); await wait(500);
    if (dev === 'desktop-key') await p.keyboard.press('KeyQ');
    else if (dev === 'desktop-click') await p.click('#overlay');
    else if (dev === 'iphone-tap') await p.tap('#overlay');
    else await p.evaluate(() => begin());          // no user activation, like a gamepad press
    await wait(1500);
    const before = await p.evaluate(() => window.__audioDebug());
    if (dev === 'gamepad-start-then-tap') { await p.click('#screen'); await wait(800); }
    let maxRms = 0, st;
    for (let i = 0; i < 25; i++) { st = await p.evaluate(() => window.__audioDebug()); maxRms = Math.max(maxRms, st.rms); await wait(120); }
    const btn = await p.$eval('#bSound', e => e.textContent);
    await p.click('#bSound'); await wait(300);
    const mutedState = await p.evaluate(() => window.__audioDebug());
    console.log(dev.padEnd(24), 'before:', before.state, '| after:', st.state, st.mode, st.rate + 'Hz', 'max output RMS', maxRms.toFixed(4), '| button:', btn, '| mute toggle ->', mutedState.muted, errs.length ? 'ERR ' + errs : '');
    await p.close();
  }
  await b.close();
})();
