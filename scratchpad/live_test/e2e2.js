// the phone package, fresh: first wake, her own voice made on the device, a typed question, an interruption
const { chromium } = require('playwright');
(async () => {
  const mic = process.argv[2];
  const b = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
    `--use-file-for-fake-audio-capture=${mic}%noloop`, '--autoplay-policy=no-user-gesture-required', '--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
  const ctx = await b.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: 1, permissions: ['microphone', 'camera'] });
  const pg = await ctx.newPage(); const logs = [];
  pg.on('console', m => { if (/error|fail|warn/i.test(m.type()) && !/GL Driver|xnnpack|OpenGL|TensorFlow/i.test(m.text())) logs.push(`[${m.type()}] ${m.text().slice(0, 200)}`); });
  pg.on('pageerror', e => logs.push(`[pageerror] ${e.message}`));
  pg.on('request', r => { const u = r.url(); if (u.includes('/api/') && !u.includes('memory') && !u.includes('diary')) logs.push(`-> ${u.replace(/^.*\/api/, '/api')}`); });
  await pg.goto('http://localhost:8765/', { waitUntil: 'load' });
  await pg.click('#wake');
  await pg.waitForSelector('#hud:not([hidden])', { timeout: 90000 }).catch(e => logs.push('HUD never showed'));
  await pg.waitForTimeout(15000);
  await pg.click('#menu'); await pg.waitForTimeout(1500);
  logs.push('VOICE ' + await pg.textContent('#sVoiceState'));
  await pg.screenshot({ path: 'pkg_settings.png' }); await pg.click('#sClose');
  await pg.fill('#text', 'what do you do for work?'); await pg.press('#text', 'Enter');
  await pg.waitForTimeout(9000);
  await pg.fill('#text', 'wait, hold on'); await pg.press('#text', 'Enter');
  await pg.waitForTimeout(12000);
  await pg.screenshot({ path: 'pkg_talk.png' });
  await pg.click('#menu'); await pg.waitForTimeout(1200); logs.push('VOICE ' + await pg.textContent('#sVoiceState'));
  console.log(logs.join('\n')); await b.close();
})();
