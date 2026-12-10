// The wall (spec: before/after talk) and the snap (a fast hand at her stomach): her body tells before her mouth does.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { startServer, launch, open, wake, MockBrain, until, chromium, sleep, shot } from './lib/harness.mjs';
import { BRAIN, SNAP_WORDS } from '../../js/config.js';

const skip = !chromium && 'no playwright';
let browser, srv, T, brain;
before(async () => {
  if (!chromium) return;
  browser = await launch();
  srv = await startServer('wall_snap');
  brain = new MockBrain([
    { match: (b, c) => /You're up|first time/.test(c.user), text: '<think>quiet. bright screen.</think><wait>200</wait>' },
    { match: (b, c) => c.user.includes('They type: "you used to be so shy"'), delayMs: 1500,
      text: "<think>there it is. same old song.</think><say>Did I now.</say><wait>200</wait>" },
    { match: (b, c) => c.user.includes("They type: \"what's for dinner\""), text: "<think>mm. biscuits, prob'ly. gravy if I'm lucky.</think><say>Biscuits, if I had a say.</say><wait>200</wait>" },
    { match: (b, c) => c.user.includes('A hand came fast at your stomach'), delayMs: 300, text: "<think>nope. not that.</think><say>Hands to yourself.</say><wait>200</wait>" },
  ], { fallback: '<think>ok then.</think><wait>200</wait>' });
  T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams.length >= 1, { what: 'the wake request' });
  await sleep(500);
});
after(async () => { if (browser) await browser.close(); if (srv) await srv.stop(); });

test('the wall goes up on her face before any reply, and comes down on the next ordinary thing', { skip, timeout: 60000 }, async () => {
  const n = brain.streams.length;
  const ms = await T.page.evaluate(async () => {
    const t = window.__taylor;
    document.querySelector('#text').value = 'you used to be so shy';
    const t0 = performance.now();
    document.querySelector('#bar').requestSubmit();
    while (!t.body.wall) { if (performance.now() - t0 > 1000) return -1; await new Promise(r => setTimeout(r, 1)); }
    return performance.now() - t0;
  });
  assert.ok(ms >= 0 && ms < 100, `wall up in ${ms} ms`);
  assert.equal(await T.page.evaluate(() => window.__taylor.mind.busy), true, 'before the reply came');
  const r = await until(() => brain.streams.slice(n).find(s => s.user.includes('They type: "you used to be so shy"')), { what: 'the wall request' });
  if (BRAIN.prefill) assert.equal(r.body.messages.at(-1).content, '<think>there it is. "used to be."');
  else assert.match(r.user, /\[Where your head already is: "there it is\. "used to be\.""\]/);
  await until(() => T.speech.some(s => /Did I now/.test(s.text)), { what: 'her wall reply' });
  await shot(T.page, 'wall_up');
  await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 15000 });
  await T.page.fill('#text', "what's for dinner");
  await T.page.press('#text', 'Enter');
  await T.page.waitForFunction(() => !window.__taylor.body.wall && !window.__taylor.mind.wall.on, null, { timeout: 3000 });
  await until(() => T.speech.some(s => /Biscuits/.test(s.text)), { what: 'the ordinary reply' });
});

test('a fast swipe to her navel: reflex frame < 50 ms, touch.snap on the bus, a reflex word, then the snap turn', { skip, timeout: 60000 }, async () => {
  await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 15000 });
  const n = brain.streams.length;
  const res = await T.page.evaluate(async () => {
    const t = window.__taylor, cv = document.querySelector('#gl'), N = t.rig.regions.navel;
    const [nx, ny] = t.rig.imageToScreen(N.x, N.y);
    const [sx, sy] = t.rig.imageToScreen(N.x + 240, N.y - 60);
    const ev = (type, x, y) => cv.dispatchEvent(new PointerEvent(type, { pointerId: 7, pointerType: 'touch', isPrimary: true, bubbles: true, clientX: x, clientY: y, button: 0 }));
    const frame = () => new Promise(r => requestAnimationFrame(r));
    const before = JSON.stringify(t.rig.params);
    ev('pointerdown', sx, sy);
    await new Promise(r => setTimeout(r, 16));
    ev('pointermove', (sx + nx) / 2, (sy + ny) / 2);
    await new Promise(r => setTimeout(r, 16));
    const t0 = performance.now();
    ev('pointermove', nx + 6, ny);
    const fired = !!t.body._snap;
    await frame(); await frame();
    const ms = performance.now() - t0;
    ev('pointerup', nx + 6, ny);
    return { fired, ms, changed: JSON.stringify(t.rig.params) !== before, snapEv: t.bus.recent(50).filter(e => e.kind === 'touch.snap').map(e => e.data) };
  });
  assert.equal(res.fired, true, 'the reflex started in the same event');
  assert.ok(res.ms < 50, `reflex frame in ${res.ms} ms`);
  assert.ok(res.changed, 'her rig moved');
  assert.equal(res.snapEv.length, 1);
  assert.equal(res.snapEv[0].how, 'swipe');
  await until(() => T.speech.some(s => SNAP_WORDS.includes(s.text)), { what: 'the reflex word' });
  const r = await until(() => brain.streams.slice(n).find(s => s.user.includes('[A hand came fast at your stomach. You caught it.]')), { what: 'the snap request' });
  if (!BRAIN.prefill) assert.notEqual(r.body.messages.at(-1).role, 'assistant', 'no prefill with this brain');
  await shot(T.page, 'snap');
  await until(() => T.speech.some(s => /Hands to yourself/.test(s.text)), { what: 'the snap turn' });
});
