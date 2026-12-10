import { startServer, launch, open, wake, MockBrain, sleep, shot, until } from '/home/user/kyoko-agent/taylor/live/tests/e2e/lib/harness.mjs';
const srv = await startServer('smoke1');
const browser = await launch();
const brain = new MockBrain([{ text: "<feel>smile 0.6</feel><think>oh. there's a face on the screen. ok.</think><say>Well hey.</say><wait>90</wait>" }]);
const T = await open(browser, srv, { brain });
const t0 = Date.now();
try {
  await wake(T.page);
  console.log('woke in', Date.now() - t0, 'ms');
  await until(() => brain.streams.length > 0, { timeout: 15000, what: 'first request' });
  console.log('first user:', brain.streams[0].user.slice(0, 400));
  await sleep(3000);
  const st = await T.page.evaluate(() => ({ kill: __taylor.metrics.kill, wake: __taylor.metrics.wake, state: document.querySelector('#state').textContent, man: Object.entries(__taylor.manifest.lines).filter(([k,v])=>v.on).map(([k])=>k), speech: __taylor.voice.speaking }));
  console.log(JSON.stringify(st));
  await T.page.fill('#text', 'hey you');
  await T.page.press('#text', 'Enter');
  await until(() => brain.streams.length > 1, { timeout: 15000, what: 'second request' });
  console.log('second user:', brain.streams[1].user.slice(0, 400));
  await sleep(1500);
  await shot(T.page, 'smoke_hud');
} catch (e) { console.error('FAIL', e.message); }
console.log('errors', T.errors, T.consoleErrors.slice(0, 10));
console.log('speech', T.speech);
await browser.close(); await srv.stop();
console.log(srv.stderr().slice(-2000));
