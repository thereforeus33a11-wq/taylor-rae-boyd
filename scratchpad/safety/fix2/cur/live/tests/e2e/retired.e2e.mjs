// Retired machinery (MACHINERY.wall false, TOUCH.snap false): the earlier Taylor's wall and snap are not his.
// "You've changed" raises no wall (no wall log, no "there it is." head start, his face stays his own), and a fast
// hand at the navel is an ordinary poke: no reflex, no touch.snap, no reflex word, no snap turn.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { startServer, launch, open, wake, MockBrain, until, chromium, sleep, shot, diary } from './lib/harness.mjs';
import { BRAIN, SNAP_WORDS, MACHINERY } from '../../js/config.js';

const skip = !chromium && 'no playwright';
let browser, srv, T, brain;
before(async () => {
  if (!chromium) return;
  browser = await launch();
  srv = await startServer('retired');
  brain = new MockBrain([
    { match: (b, c) => /You're back|first time/.test(c.user), text: '<think>bright screen. fine.</think><wait>200</wait>' },
    { match: (b, c) => c.user.includes('They type: "you\'ve changed"'), delayMs: 600,
      text: "<feel>smug 0.4</feel><think>from what. nobody asked them to keep score.</think><say>Everybody does. Keep up.</say><wait>200</wait>" },
    { match: (b, c) => /A hand came fast at your stomach/.test(c.user), text: '<think>no.</think><say>Hands to yourself.</say><wait>200</wait>' },
  ], { fallback: '<think>ok then.</think><wait>200</wait>' });
  T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams.length >= 1, { what: 'the wake request' });
  await sleep(500);
});
after(async () => { if (browser) await browser.close(); if (srv) await srv.stop(); });

test('"you\'ve changed" raises no wall: no wall log, no "there it is." head start, the face stays his', { skip, timeout: 60000 }, async () => {
  assert.equal(MACHINERY.wall, false);
  const n = brain.streams.length;
  const up = await T.page.evaluate(async () => {
    const t = window.__taylor;
    document.querySelector('#text').value = "you've changed";
    document.querySelector('#bar').requestSubmit();
    let seen = false;
    const t0 = performance.now();
    while (performance.now() - t0 < 400) { if (t.body.wall || (t.mind.wall && t.mind.wall.on)) seen = true; await new Promise(r => setTimeout(r, 5)); }
    return seen;
  });
  assert.equal(up, false, 'no wall on the body or in the mind');
  const r = await until(() => brain.streams.slice(n).find(s => s.user.includes('They type: "you\'ve changed"')), { what: 'the request' });
  const last = r.body.messages.at(-1);
  if (last.role === 'assistant') assert.doesNotMatch(String(last.content), /there it is/i, 'no wall head start');
  assert.doesNotMatch(r.user, /there it is/i);
  await until(() => T.speech.some(s => /Keep up/.test(s.text)), { what: 'his reply' });
  await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 15000 });
  assert.equal(await T.page.evaluate(() => window.__taylor.body.wall), false);
  assert.equal(diary(srv).filter(e => e.kind === 'wall' || (e.kind === 'trace' && /wall/i.test(String(e.event || '')))).length, 0, 'no wall log');
  await shot(T.page, 'retired_no_wall');
});

test('a fast swipe at the navel is an ordinary poke: no reflex, no touch.snap, no reflex word, no snap turn', { skip, timeout: 60000 }, async () => {
  await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 15000 });
  const n = brain.streams.length, said = T.speech.length;
  const res = await T.page.evaluate(async () => {
    const t = window.__taylor, cv = document.querySelector('#gl'), N = t.rig.regions.navel;
    const [nx, ny] = t.rig.imageToScreen(N.x, N.y);
    const [sx, sy] = t.rig.imageToScreen(N.x + 240, N.y - 60);
    const ev = (type, x, y) => cv.dispatchEvent(new PointerEvent(type, { pointerId: 7, pointerType: 'touch', isPrimary: true, bubbles: true, clientX: x, clientY: y, button: 0 }));
    ev('pointerdown', sx, sy);
    await new Promise(r => setTimeout(r, 16));
    ev('pointermove', (sx + nx) / 2, (sy + ny) / 2);
    await new Promise(r => setTimeout(r, 16));
    ev('pointermove', nx + 6, ny);
    const reflex = !!t.body._snap;
    ev('pointerup', nx + 6, ny);
    await new Promise(r => setTimeout(r, 50));
    return { reflex, kinds: t.bus.recent(50).filter(e => e.kind.startsWith('touch.')).map(e => e.kind) };
  });
  assert.equal(res.reflex, false, 'no reflex');
  assert.ok(!res.kinds.includes('touch.snap'), JSON.stringify(res.kinds));
  assert.ok(res.kinds.every(k => k === 'touch.poke'), JSON.stringify(res.kinds));
  await sleep(2500);
  assert.ok(!T.speech.slice(said).some(s => SNAP_WORDS.includes(s.text)), 'no reflex word');
  assert.ok(!brain.streams.slice(n).some(s => s.user.includes('A hand came fast at your stomach')), 'no snap turn');
  assert.deepEqual(T.errors, []);
});
