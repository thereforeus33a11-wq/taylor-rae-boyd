// The owner-control review fixes in real Chromium: a fast eyes off/on/off leaves no live camera track; a kill switch
// flipped while the server is down holds on the page and reaches the server once it is back (its stale echo never
// undoes it); a UTF-8 file with a BOM installs; any earlier identity with a saved copy can be restored from the halt.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, appendFileSync } from 'node:fs';
import { spawn } from 'node:child_process';
import path from 'node:path';
import { LIVE, LIVE2, startServer, launch, open, wake, MockBrain, shot, until, sha256, chromium, sleep } from './lib/harness.mjs';

const skip = !chromium && 'no playwright';
let browser;
const servers = [];
before(async () => { if (chromium) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

const quiet = () => new MockBrain([], { fallback: '<think>quiet in here.</think><wait>300</wait>' });
// every camera/mic stream the page ever got, so a stray live track can't hide
const TRACK_STREAMS = () => {
  const md = navigator.mediaDevices, gum = md.getUserMedia.bind(md);
  window.__streams = [];
  md.getUserMedia = async (c) => { const s = await gum(c); window.__streams.push(s); return s; };
};
const liveVideo = (page) => page.evaluate(() => window.__streams.flatMap(s => s.getVideoTracks()).filter(t => t.readyState === 'live').length);
const openSettings = async (page) => { if (await page.isHidden('#settings')) await page.click('#menu'); await page.waitForSelector('#settings:not([hidden])'); };

test('eyes off, on, off inside 50 ms: no live camera track is left, and the switch reads off everywhere', { skip, timeout: 90000 }, async () => {
  const srv = await startServer('rv_eyes'); servers.push(srv);
  const T = await open(browser, srv, { brain: quiet() });
  await T.context.addInitScript(TRACK_STREAMS);
  await T.page.reload();
  await wake(T.page);
  await T.page.waitForFunction(() => window.__taylor.eyes && window.__taylor.eyes.on, null, { timeout: 60000 });
  await openSettings(T.page);
  for (const gap of [0, 10, 25]) {
    await T.page.evaluate(async (gap) => {
      const b = document.querySelector('#swEyes'), w = (ms) => new Promise(r => setTimeout(r, ms));
      b.click(); await w(gap); b.click(); await w(gap); b.click();
    }, gap);
    await sleep(2500);   // long enough for any camera start in flight to land
    assert.equal(await liveVideo(T.page), 0, `a live camera track after off/on/off with ${gap} ms gaps`);
    const st = await T.page.evaluate(() => ({ on: window.__taylor.eyes.on, sw: window.__taylor.house.switches.eyes,
      aria: document.querySelector('#swEyes').getAttribute('aria-checked'), cam: !!document.querySelector('#cam').srcObject }));
    assert.deepEqual(st, { on: false, sw: 'off', aria: 'false', cam: false });
    await until(async () => (await srv.api('/api/house')).data.switches.eyes === 'off', { what: 'the server has it off' });
    // back on for the next round
    await T.page.click('#swEyes');
    await T.page.waitForFunction(() => window.__taylor.eyes.on, null, { timeout: 15000 });
  }
  await T.context.close();
});

test('eyes off at wake, then on and off again before the camera has even started: no live track', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('rv_eyes_wake', { switches: { eyes: 'off', ears: 'on', voice: 'on', mind: 'awake' } }); servers.push(srv);
  const T = await open(browser, srv, { brain: quiet() });
  await T.context.addInitScript(TRACK_STREAMS);
  await T.page.reload();
  await wake(T.page);
  for (const gap of [0, 2, 10]) {
    await T.page.evaluate(async (gap) => {
      document.querySelector('#camBtn').click();                     // on
      if (gap) await new Promise(r => setTimeout(r, gap)); else await Promise.resolve();
      document.querySelector('#camBtn').click();                     // off again
    }, gap);
    await sleep(6000);   // the camera start that was in flight has long landed
    const st = await T.page.evaluate(() => ({ sw: window.__taylor.house.switches.eyes, on: !!(window.__taylor.eyes && window.__taylor.eyes.on),
      cam: window.__taylor.manifest.lines['FRONT CAM'].on }));
    assert.deepEqual(st, { sw: 'off', on: false, cam: false }, `gap ${gap} ms`);
    assert.equal(await liveVideo(T.page), 0, `a live camera track after on/off with a ${gap} ms gap`);
  }
  assert.equal((await srv.api('/api/house')).data.switches.eyes, 'off');
  await T.context.close();
});

test('a kill switch flipped while the server is down holds, and the server gets it once it is back', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('rv_down'); servers.push(srv);
  const T = await open(browser, srv, { brain: quiet() });
  await wake(T.page);
  await T.page.waitForFunction(() => window.__taylor.eyes && window.__taylor.eyes.on, null, { timeout: 60000 });
  await openSettings(T.page);
  await srv.stop();
  const ms = await T.page.evaluate(async () => {
    const t0 = performance.now();
    document.querySelector('#swEyes').click();
    while (window.__taylor.eyes.on || window.__taylor.house.switches.eyes !== 'off') {
      if (performance.now() - t0 > 3000) return -1;
      await new Promise(r => setTimeout(r, 1));
    }
    return performance.now() - t0;
  });
  assert.ok(ms >= 0 && ms < 500, `eyes off on the page with the server down took ${ms} ms`);
  await until(async () => /sent again once the server is back/.test(await T.page.textContent('#toast')), { what: 'the toast' });
  await shot(T.page, 'switch_server_down');
  // the server comes back on the same port and data, still holding the old "eyes on" (and pushes it on reconnect)
  const proc = spawn('python3', ['-B', path.join(LIVE, 'serve.py'), '--port', String(srv.port), '--data', srv.data, '--persona', srv.persona],
    { env: { ...process.env, PYTHONPYCACHEPREFIX: path.join(LIVE2, 'pycache') }, stdio: 'ignore' });
  servers.push({ stop: () => new Promise(res => { if (proc.exitCode !== null) return res(); proc.once('exit', res); proc.kill('SIGTERM'); setTimeout(res, 2000); }) });
  const samples = [];
  const t1 = Date.now();
  let got = false;
  while (Date.now() - t1 < 20000) {
    samples.push(await T.page.evaluate(() => window.__taylor.eyes.on || window.__taylor.house.switches.eyes !== 'off'));
    try { got = (await srv.api('/api/house')).data.switches.eyes === 'off'; } catch (e) { /* not up yet */ }
    if (got) break;
    await sleep(100);
  }
  assert.ok(got, 'the server got the eyes-off switch after it came back');
  await sleep(1500);   // the reconnect snapshot and any echo have landed
  samples.push(await T.page.evaluate(() => window.__taylor.eyes.on || window.__taylor.house.switches.eyes !== 'off'));
  assert.ok(samples.every(x => x === false), 'the eyes never came back on by themselves');
  assert.equal(await liveVideo2(T.page), 0);
  await T.context.close();
});
const liveVideo2 = (page) => page.evaluate(() => { const s = document.querySelector('#cam').srcObject; return s ? s.getVideoTracks().filter(t => t.readyState === 'live').length : 0; });

test('a UTF-8 file with a BOM halts once, installs as an upgrade, and she wakes on it', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('rv_bom'); servers.push(srv);
  const doc = readFileSync(srv.persona);
  const bom = Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), doc]);
  writeFileSync(srv.persona, bom);
  const brain = quiet();
  const T = await open(browser, srv, { brain });
  await T.page.click('#wake');
  await T.page.waitForSelector('#halt:not([hidden])', { timeout: 20000 });
  assert.equal(await T.page.textContent('#haltTitle'), 'Her identity file changed');
  await T.page.click('#haltAccept');
  await T.page.waitForFunction(() => window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 60000 });
  assert.equal((await srv.api('/api/self')).data.identity.sha256, sha256(bom));
  const r = await until(() => brain.streams[0], { what: 'her first request' });
  assert.ok(r.system.includes(doc.toString('utf8').slice(0, 200)), 'the doc reaches her brain');
  assert.ok(!r.system.startsWith('﻿'), 'the BOM is not text');
  await T.context.close();
});

test('not plain UTF-8: Accept is refused with a plain answer and nothing is recorded', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('rv_latin'); servers.push(srv);
  appendFileSync(srv.persona, Buffer.from('\ncaf\xe9\n', 'latin1'));
  const brain = quiet();
  const T = await open(browser, srv, { brain });
  await T.page.click('#wake');
  await T.page.waitForSelector('#halt:not([hidden])', { timeout: 20000 });
  await T.page.click('#haltAccept');
  await until(async () => /UTF-8/.test(await T.page.textContent('#haltFine')), { what: 'the plain answer' });
  await shot(T.page, 'identity_not_utf8');
  assert.match(await T.page.textContent('#haltFine'), /isn't plain UTF-8 text; save it as UTF-8 and try again/);
  const r = await srv.api('/api/identity/accept', { sha256: sha256(readFileSync(srv.persona)) });
  assert.equal(r.status, 409);
  assert.notEqual((await srv.api('/api/self')).data.identity.sha256, sha256(readFileSync(srv.persona)));
  assert.equal(await T.page.evaluate(() => !!window.__taylor.mind), false);
  assert.equal(brain.requests.length, 0);
  await T.context.close();
});

test('the halt offers every earlier identity with a saved copy, and restoring one wakes her on it', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('rv_earlier'); servers.push(srv);
  const v1 = readFileSync(srv.persona);
  const v2 = Buffer.concat([v1, Buffer.from('\n(house note, v2)\n')]);
  writeFileSync(srv.persona, v2);
  assert.equal((await srv.api('/api/identity/accept', { sha256: sha256(v2) })).status, 200);
  const v3 = Buffer.concat([v1, Buffer.from('\n(house note, v3)\n')]);
  writeFileSync(srv.persona, v3);
  const brain = quiet();
  const T = await open(browser, srv, { brain });
  await T.page.click('#wake');
  await T.page.waitForSelector('#halt:not([hidden])', { timeout: 20000 });
  await T.page.waitForSelector('#haltEarlier:not([hidden]) button');
  const labels = await T.page.$$eval('#haltEarlier button', bs => bs.map(b => b.textContent));
  assert.equal(labels.length, 1, labels.join(' | '));
  assert.ok(labels[0].includes(sha256(v1).slice(0, 8)), labels[0]);
  await shot(T.page, 'identity_halt_earlier');
  await T.page.click('#haltEarlier button');
  await T.page.waitForFunction(() => window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 60000 });
  assert.deepEqual(readFileSync(srv.persona), v1);
  assert.equal((await srv.api('/api/self')).data.identity.sha256, sha256(v1));
  await T.context.close();
});
