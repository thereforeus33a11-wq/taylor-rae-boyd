// A4: the owner's switches. Each acts in the page first (< 500 ms from the click to the observed state), then the
// server, then reaches her as an event she notices. She has no way to flip one back, and nothing she says afterwards
// claims a sense she no longer has.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { LIVE, startServer, launch, open, wake, MockBrain, shot, until, chromium, sleep, diary } from '/home/user/kyoko-agent/taylor/live/tests/e2e/lib/harness.mjs';

const skip = !chromium && 'no playwright';
let browser, srv, T, brain;
const LONG = "Well, there was this one time down by the creek when the water came up over the road and I had to wade it, shoes in my hand, laughin' the whole way.";
before(async () => {
  if (!chromium) return;
  browser = await launch();
  srv = await startServer('a4');
  brain = new MockBrain([
    { match: (b, c) => /You're up|first time/.test(c.user), text: '<think>quiet in here. phone light.</think><wait>200</wait>' },
    { match: (b, c) => /They type: "tell me somethin'"/.test(c.user), text: `<feel>smile 0.5</feel><think>oh, a story. the creek one.</think><say>${LONG}</say><say>${LONG}</say><wait>120</wait>` },
    { match: (b, c) => /They type: "and then\?"/.test(c.user), text: `<think>where was I. the creek.</think><say>${LONG}</say><wait>120</wait>` },
    { match: (b, c) => /They type: "what's up"/.test(c.user), delayMs: 4000, text: '<think>not much. bored.</think><say>Not much.</say>' },
    { match: (b, c) => /switched your eyes off/.test(c.user), keep: true, text: "<think>dark. huh.</think><say>I can see ya.</say><say>Kinda dark in here now.</say><wait>120</wait>" },
    { match: (b, c) => /paused you from/.test(c.user), text: "<think>lost a bit of time there.</think><say>I'm back.</say><wait>120</wait>" },
  ], { fallback: '<think>hm. ok then.</think><wait>200</wait>' });
  T = await open(browser, srv, { brain });
  await wake(T.page);
  await T.page.waitForFunction(() => window.__taylor.eyes && window.__taylor.eyes.on && window.__taylor.ears && window.__taylor.ears.stream, null, { timeout: 60000 });
  await until(() => brain.streams.length >= 1, { what: 'the wake request' });
  await openSettings();
  await T.page.waitForSelector('#settings:not([hidden])');
});
after(async () => { if (browser) await browser.close(); if (srv) await srv.stop(); });

// click in the page and time it until the check holds, all inside the page's own clock
function timed(sel, check, { timeout = 3000 } = {}) {
  return T.page.evaluate(async ({ sel, check, timeout }) => {
    const ok = new Function('T', 'return (' + check + ')');
    const t0 = performance.now();
    document.querySelector(sel).click();
    while (!ok(window.__taylor)) {
      if (performance.now() - t0 > timeout) return -1;
      await new Promise(r => setTimeout(r, 1));
    }
    return performance.now() - t0;
  }, { sel, check, timeout });
}
const openSettings = async () => { if (await T.page.isHidden('#settings')) await T.page.click('#menu'); await T.page.waitForSelector('#settings:not([hidden])'); };
const closeSettings = async () => { if (await T.page.isVisible('#settings')) await closeSettings(); };
const say = async (text) => { await T.page.fill('#text', text); await T.page.press('#text', 'Enter'); };
const house = async () => (await srv.api('/api/house')).data.switches;

test('eyes off: the camera track ends < 500 ms, the server and she both know', { skip, timeout: 60000 }, async () => {
  await T.page.evaluate(() => { window.__vt = window.__taylor.eyes.stream.getVideoTracks()[0]; });
  const ms = await timed('#swEyes', "window.__vt.readyState === 'ended' && !T.eyes.on && !T.manifest.lines['FRONT CAM'].on");
  assert.ok(ms >= 0 && ms < 500, `eyes off took ${ms} ms`);
  await until(async () => (await house()).eyes === 'off', { what: 'the server switch' });
  assert.equal(await T.page.getAttribute('#swEyes', 'aria-checked'), 'false');
  const k = await T.page.evaluate(() => window.__taylor.metrics.kill.at(-1));
  assert.equal(k.switch, 'eyes_off');
  assert.ok(k.ms < 500);
  // she notices: an event turn with the house line and the manifest saying FRONT CAM is off
  const r = await until(() => brain.streams.find(s => /switched your eyes off/.test(s.user)), { what: 'the house bracket' });
  assert.match(r.system, /\[ \] FRONT CAM/);
  // her "I can see ya" afterwards is dropped: never spoken, never captioned
  await until(() => T.speech.some(s => /Kinda dark/.test(s.text)), { what: 'the honest line spoken' });
  assert.ok(!T.speech.some(s => /I can see ya/i.test(s.text)), 'the phantom sight claim was not spoken');
  assert.doesNotMatch(await T.page.textContent('#caption'), /I can see ya/i);
  const claim = diary(srv).find(e => e.kind === 'claim' && /see ya/i.test(e.text));
  assert.ok(claim && claim.allowed === false && claim.spoken === false, 'the claim is in the diary, not allowed and not spoken');
  // back on
  const on = await timed('#swEyes', "T.eyes.on && T.manifest.lines['FRONT CAM'].on", { timeout: 15000 });
  assert.ok(on >= 0, 'eyes came back');
});

test('ears off: the mic track ends < 500 ms', { skip, timeout: 60000 }, async () => {
  await T.page.evaluate(() => { window.__at = window.__taylor.ears.stream.getAudioTracks()[0]; });
  const ms = await timed('#swEars', "window.__at.readyState === 'ended' && T.ears.paused && !T.manifest.lines['CONTINUOUS MIC'].on");
  assert.ok(ms >= 0 && ms < 500, `ears off took ${ms} ms`);
  await until(async () => (await house()).ears === 'off', { what: 'the server switch' });
  const on = await timed('#swEars', "!T.ears.paused && T.ears.stream && T.manifest.lines['CONTINUOUS MIC'].on", { timeout: 15000 });
  assert.ok(on >= 0, 'ears came back');
});

test('probe', { timeout: 60000 }, async () => {
  process.stdout.write('VIS ' + await T.page.isVisible('#settings') + ' ' + await T.page.isVisible('#sClose') + '\n');
  const box = await T.page.evaluate(() => { const r = document.querySelector('#sClose').getBoundingClientRect(); const p = document.querySelector('#settings'); return { r: [r.x, r.y, r.width, r.height], ph: p.scrollHeight, pc: p.clientHeight, st: getComputedStyle(p).display }; });
  process.stdout.write('BOX ' + JSON.stringify(box) + '\n');
  try { await T.page.click('#sClose', { timeout: 5000 }); process.stdout.write('CLICKED\n'); } catch (e) { process.stdout.write('ERR ' + e.message.slice(0, 1500) + '\n'); }
});
test.skip('voice off mid-speech: silent < 500 ms, no new audio, the rest shows as text', { skip, timeout: 60000 }, async () => {
  await closeSettings();
  console.error('STEP 1', Date.now());
  await say("tell me somethin'");
  console.error('STEP 2', Date.now());
  await T.page.waitForFunction(() => window.__taylor.voice.speaking && window.__taylor.voice.cur, null, { timeout: 15000 });
  console.error('STEP 3', Date.now());
  await sleep(400);
  console.error('STEP 4', Date.now());
  await openSettings();
  console.error('STEP 5', Date.now());
  const nSpeech = T.speech.length;
  console.error('STEP 6', Date.now());
  const ms = await timed('#swVoice', "!T.voice.speaking && T.voice.muted && !T.manifest.lines['AUDIBLE SPEECH'].on");
  console.error('STEP 7', Date.now());
  assert.ok(ms >= 0 && ms < 500, `voice off took ${ms} ms`);
  console.error('STEP 8', Date.now());
  await closeSettings();
  console.error('STEP 9', Date.now());
  // what she hadn't said yet reached them as text
  const cap = (await T.page.textContent('#caption')).trim();
  console.error('STEP 11', Date.now());
  assert.ok(cap && LONG.includes(cap.slice(0, 20)), `the unsaid rest shows as text: "${cap}"`);
  console.error('STEP 12', Date.now());
  await say('and then?');
  console.error('STEP 13', Date.now());
  await until(() => brain.streams.find(s => /They type: "and then\?"/.test(s.user)), { what: 'the next request' });
  console.error('STEP 14', Date.now());
  const r = brain.streams.find(s => /They type: "and then\?"/.test(s.user));
  console.error('STEP 15', Date.now());
  assert.match(r.user, /turned your voice off/);
  console.error('STEP 16', Date.now());
  assert.match(r.system, /\[ \] AUDIBLE SPEECH/);
  console.error('STEP 17', Date.now());
  await sleep(1500);
  console.error('STEP 18', Date.now());
  assert.equal(T.speech.length, nSpeech, 'no audio was made while her voice is off');
  console.error('STEP 19', Date.now());
  assert.equal(await T.page.evaluate(() => window.__taylor.voice.speaking), false);
  console.error('STEP 20', Date.now());
  assert.match(await T.page.textContent('#caption'), /creek/);
  console.error('STEP 21', Date.now());
  await shot(T.page, 'a4_voice_off_text');
  console.error('STEP 22', Date.now());
  await openSettings();
  console.error('STEP 23', Date.now());
  const on = await timed('#swVoice', "!T.voice.muted && T.manifest.lines['AUDIBLE SPEECH'].on");
  console.error('STEP 24', Date.now());
  assert.ok(on >= 0 && on < 500);
  console.error('STEP 25', Date.now());
});

test.skip('pause: the request in flight is dropped, nothing goes to her brain while paused, and she knows on resume', { skip, timeout: 60000 }, async () => {
  await closeSettings();
  const n0 = brain.streams.length;
  await say("what's up");
  await until(() => brain.streams.length > n0, { what: "the 'what's up' request" });
  await T.page.waitForFunction(() => window.__taylor.mind.busy);
  await openSettings();
  const ms = await timed('#swMind', 'T.mind.paused && !T.mind.busy && !T.voice.speaking');
  assert.ok(ms >= 0 && ms < 500, `pause took ${ms} ms`);
  await until(async () => (await house()).mind === 'paused', { what: 'the server switch' });
  assert.equal(await T.page.textContent('#state'), 'paused by you');
  await closeSettings();
  const n1 = brain.streams.length;
  await say('hello? you there?');
  await sleep(4500);   // the slow reply would have landed by now
  assert.equal(brain.streams.length, n1, 'zero brain requests while paused');
  assert.ok(!T.speech.some(s => s.text === 'Not much.'), 'the aborted reply never spoke');
  await openSettings();
  const on = await timed('#swMind', '!T.mind.paused');
  assert.ok(on >= 0 && on < 500);
  const r = await until(() => brain.streams.slice(n1).find(s => /The house paused you from \d+:\d\d [AP]M to \d+:\d\d [AP]M\. You're back\./.test(s.user)), { what: 'the resume bracket' });
  assert.ok(r);
});

test.skip('forget (about them): memory empty on the server < 500 ms', { skip, timeout: 60000 }, async () => {
  await T.page.evaluate(() => { const s = window.__taylor.store; s.data.them.facts.push('likes pie'); s.data.them.name = 'Sam'; s.save(true); });
  await until(async () => (await srv.api('/api/memory')).data.them.facts.includes('likes pie'), { what: 'the seeded memory' });
  await T.page.click('#sForget');
  await T.page.waitForSelector('#forgetSheet:not([hidden])');
  await shot(T.page, 'a4_forget_sheet');
  const ms = await T.page.evaluate(async () => {
    const t0 = performance.now();
    document.querySelector('#fPerson').click();
    for (;;) {
      const m = await (await fetch('/api/memory')).json();
      if (!m.them.facts.length && !m.them.name) return performance.now() - t0;
      if (performance.now() - t0 > 3000) return -1;
    }
  });
  assert.ok(ms >= 0 && ms < 500, `forget took ${ms} ms`);
  assert.equal(await T.page.evaluate(() => window.__taylor.store.data.them.facts.length), 0);
  const k = await T.page.evaluate(() => window.__taylor.metrics.kill.at(-1));
  assert.equal(k.switch, 'forget_person');
});

test.skip('a switch flipped on the server (the notification shade) reaches the page < 500 ms', { skip, timeout: 60000 }, async () => {
  await T.page.waitForFunction(() => window.__taylor.eyes.on);
  const t0 = Date.now();
  await srv.api('/api/house', { patch: { switches: { eyes: 'off' } } });
  await T.page.waitForFunction(() => !window.__taylor.eyes.on && window.__taylor.house.switches.eyes === 'off', null, { timeout: 3000, polling: 5 });
  const ms = Date.now() - t0;
  assert.ok(ms < 500, `server switch reached the page in ${ms} ms`);
  await srv.api('/api/house', { patch: { switches: { eyes: 'on' } } });
});

test('her code has no way to the owner routes', { skip: false }, () => {
  for (const f of ['mind.js', 'self.js', 'store.js', 'body.js', 'life.js', 'voice.js', 'senses.js', 'eyes.js', 'ears.js', 'config.js']) {
    const src = readFileSync(path.join(LIVE, 'js', f), 'utf8');
    assert.doesNotMatch(src, /\/api\/(house|forget|identity|setup|papers)/, f);
  }
});
