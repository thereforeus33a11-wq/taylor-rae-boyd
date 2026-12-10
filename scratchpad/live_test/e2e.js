const { chromium } = require('playwright');
(async () => {
  const mic = process.argv[2];
  const b = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
    `--use-file-for-fake-audio-capture=${mic}%noloop`, '--autoplay-policy=no-user-gesture-required', '--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
  const ctx = await b.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: 1, permissions: ['microphone', 'camera'] });
  const pg = await ctx.newPage();
  const logs = [];
  pg.on('console', m => logs.push(`[${m.type()}] ${m.text()}`));
  pg.on('pageerror', e => logs.push(`[pageerror] ${e.message}`));
  pg.on('request', r => { if (r.url().includes('/api/')) logs.push(`-> ${r.method()} ${r.url().replace(/^.*\/api/, '/api')}`); });
  await pg.goto('http://localhost:8765/', { waitUntil: 'load' });
  await pg.screenshot({ path: 'shot_start.png' });
  await pg.click('#wake');
  await pg.waitForSelector('#hud:not([hidden])', { timeout: 60000 }).catch(e => logs.push('HUD never showed: ' + e.message));
  await pg.evaluate(() => { const s = JSON.parse(localStorage.getItem('taylor.settings') || '{}'); }) ;
  for (let i = 0; i < 6; i++) { await pg.waitForTimeout(3000); await pg.screenshot({ path: `shot_${i}.png` }); }
  // type to her
  await pg.fill('#text', 'whats wrong with the bike today?');
  await pg.press('#text', 'Enter');
  for (let i = 6; i < 12; i++) { await pg.waitForTimeout(2500); await pg.screenshot({ path: `shot_${i}.png` }); }
  const st = await pg.evaluate(() => ({ state: document.querySelector('#state').textContent, cap: document.querySelector('#caption').textContent, heard: document.querySelector('#heard').textContent }));
  logs.push('STATE ' + JSON.stringify(st));
  console.log(logs.join('\n'));
  await b.close();
})();
