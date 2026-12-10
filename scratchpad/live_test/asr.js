const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const pg = await (await b.newContext()).newPage();
  pg.on('pageerror', e => console.log('[pageerror]', e.message));
  pg.on('console', m => { if (m.type() === 'error') console.log('[err]', m.text().slice(0, 300)); });
  await pg.addInitScript(() => { window.__clips = ['clips/user1.wav', 'clips/mic.wav', 'clips/piper_browser.wav', 'clips/taylor_voice_sample.wav']; window.__models = ['moonshine-tiny', 'moonshine-base']; });
  await pg.goto('http://localhost:8765/tests/asr-test.html');
  await pg.waitForFunction(() => window.__done, null, { timeout: 600000, polling: 2000 });
  console.log(await pg.textContent('#o')); await b.close();
})();
