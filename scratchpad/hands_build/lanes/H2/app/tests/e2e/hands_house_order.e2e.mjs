// (H2) The owner's last click wins on the server too: the page sends its house posts in click order. Here the first
// POST to /api/house is held back on its way (route interception), so without the order the second click's patch
// reaches the server first and the first one lands after it. With the order, the second waits for the first.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { startServer, launch, open, wake, MockBrain, until, chromium, sleep } from './lib/harness.mjs';

const skip = !chromium && 'no playwright';
let browser;
const servers = [];
before(async () => { if (chromium) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

const quiet = () => new MockBrain([], { fallback: '<think>quiet in here.</think><wait>300</wait>' });
const TRACK_STREAMS = () => {
  const md = navigator.mediaDevices, gum = md.getUserMedia.bind(md);
  window.__streams = [];
  md.getUserMedia = async (c) => { const s = await gum(c); window.__streams.push(s); return s; };
};
const liveVideo = (page) => page.evaluate(() => window.__streams.flatMap(s => s.getVideoTracks()).filter(t => t.readyState === 'live').length);

// hold the first house POST after arm() for `ms` before it goes on to the server; record the order each one went
async function holdFirst(T, ms) {
  const sent = [];
  let armed = false, held = false;
  await T.page.route('**/api/house', async (route) => {
    const req = route.request();
    if (req.method() !== 'POST' || !armed) return route.continue();
    const body = req.postData() || '';
    if (!held) { held = true; await sleep(ms); }
    sent.push(body);
    return route.continue();
  });
  return { sent, arm: () => { armed = true; } };
}

test('eyes on then off at once, the first post held back 800 ms: the server ends on off, the page too, no live camera', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('ho_eyes', { switches: { eyes: 'off', ears: 'on', voice: 'on', mind: 'awake' } }); servers.push(srv);
  const T = await open(browser, srv, { brain: quiet() });
  await T.context.addInitScript(TRACK_STREAMS);
  await T.page.reload();
  await wake(T.page);
  const h = await holdFirst(T, 800);
  h.arm();
  await T.page.evaluate(() => {
    document.querySelector('#camBtn').click();   // on
    document.querySelector('#camBtn').click();   // off: the owner's last click
  });
  // the page acted on the last click at once
  assert.equal(await T.page.evaluate(() => window.__taylor.house.switches.eyes), 'off');
  await until(() => h.sent.length >= 2, { timeout: 10000, what: 'both posts' });
  assert.match(h.sent[0], /"eyes":"on"/, 'the first click went first');
  assert.match(h.sent[1], /"eyes":"off"/, 'the last click went last');
  await sleep(3000);   // the echo of both, and any camera start, have long landed
  assert.equal((await srv.api('/api/house')).data.switches.eyes, 'off', 'the server holds the last click');
  const st = await T.page.evaluate(() => ({ sw: window.__taylor.house.switches.eyes, on: !!(window.__taylor.eyes && window.__taylor.eyes.on) }));
  assert.deepEqual(st, { sw: 'off', on: false });
  assert.equal(await liveVideo(T.page), 0, 'no live camera track');
  await T.context.close();
});

test('three quick flips of His mind with the first post held back: the server ends paused, as the last click', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('ho_mind'); servers.push(srv);
  const T = await open(browser, srv, { brain: quiet() });
  await wake(T.page);
  await T.page.click('#menu');
  await T.page.waitForSelector('#settings:not([hidden])');
  const h = await holdFirst(T, 800);
  h.arm();
  await T.page.evaluate(() => {
    const b = document.querySelector('#swMind');
    b.click(); b.click(); b.click();   // paused, awake, paused
  });
  assert.equal(await T.page.evaluate(() => window.__taylor.house.switches.mind), 'paused');
  await until(() => h.sent.length >= 3, { timeout: 15000, what: 'three posts' });
  assert.deepEqual(h.sent.map(b => JSON.parse(b).patch.switches.mind), ['paused', 'awake', 'paused'], 'in click order');
  await sleep(2000);
  assert.equal((await srv.api('/api/house')).data.switches.mind, 'paused');
  assert.equal(await T.page.evaluate(() => window.__taylor.house.switches.mind), 'paused');
  await T.context.close();
});
