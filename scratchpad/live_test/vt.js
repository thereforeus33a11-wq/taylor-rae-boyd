const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const pg = await (await b.newContext()).newPage();
  pg.on('console', m => console.log('[console]', m.text().slice(0, 300)));
  pg.on('pageerror', e => console.log('[pageerror]', e.message));
  await pg.goto('http://localhost:8765/tests/voice-test.html');
  await pg.waitForFunction(() => window.__done, null, { timeout: 240000 }).catch(e => console.log('timeout'));
  console.log(await pg.textContent('#o'));
  const wav = await pg.evaluate(() => { const r = window.__last; return r ? { sr: r.sr, data: Array.from(r.audio) } : null; });
  if (wav) require('fs').writeFileSync('phone_voice.json', JSON.stringify(wav));
  await b.close();
})();
