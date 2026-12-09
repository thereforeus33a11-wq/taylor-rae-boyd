// A2: they can always cut in. Mid-speech and mid-spontaneous-turn, a typed message stops her voice at once and her
// next brain request goes out right away with the cut bracket and the current-state head. Her identity doc is
// fetched once per wake, never between turns. (alive3 V2) The brain here answers in his wire tag, <mind>: the whole
// flow runs the same, and nothing the page sends carries a <think.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { startServer, launch, open, wake, MockBrain, until, chromium, sleep } from './lib/harness.mjs';

const skip = !chromium && 'no playwright';
let browser, srv, T, brain;
const STORY = "So there's this old bridge out past the feed store, and every spring somebody swears it's gonna wash out, and every spring it just sits there, stubborn as a mule.";
// (alive3 V6) the head is the clock and the facts, no machine words about his day
const HEAD = /^\[\w{3} \w{3} \d+ · \d+:\d\d [AP]M · camera: [^\]]+\]/;
before(async () => {
  if (!chromium) return;
  browser = await launch();
  srv = await startServer('a2');
  brain = new MockBrain([
    { match: (b, c) => /You're back|first time/.test(c.user), text: '<think>quiet. bright screen.</think><wait>200</wait>' },
    { match: (b, c) => /They type: "tell me about the bridge"/.test(c.user), text: `<think>ha. that old thing out past the feed store.</think><say>${STORY}</say><say>${STORY}</say><wait>120</wait>` },
    { match: (b, c) => /Itch|You want|The want's|Quiet for|memory log|archive|price you're holding|edge of your attention|New in your body/.test(c.user) && !/They type/.test(c.user),
      keep: true, delayMs: 5000, text: "<think>bored. what's online.</think><say>Huh.</say><wait>200</wait>" },
  ], { fallback: '<think>ok then.</think><wait>200</wait>', tag: 'mind' });
  T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams.length >= 1, { what: 'the wake request' });
  await sleep(800);
});
after(async () => { if (browser) await browser.close(); if (srv) await srv.stop(); });

// submit in the page; returns [page time of submit (Date.now), ms until her voice stopped]
const cutIn = (text) => T.page.evaluate(async (text) => {
  const t = window.__taylor;
  document.querySelector('#text').value = text;
  const at = Date.now(), t0 = performance.now();
  document.querySelector('#bar').requestSubmit();
  while (t.voice.speaking) { if (performance.now() - t0 > 2000) break; await new Promise(r => setTimeout(r, 1)); }
  return [at, performance.now() - t0];
}, text);

test('mid-speech: voice stops < 100 ms, the next request < 300 ms with the cut bracket and the head', { skip, timeout: 60000 }, async () => {
  await T.page.fill('#text', 'tell me about the bridge');
  await T.page.press('#text', 'Enter');
  await T.page.waitForFunction(() => window.__taylor.voice.cur, null, { timeout: 15000 });
  await sleep(900);
  const n = brain.streams.length;
  const [at, ms] = await cutIn('wait, which bridge?');
  assert.ok(ms < 100, `his voice stopped in ${ms} ms`);
  const r = await until(() => brain.streams.slice(n).find(s => /They type: "wait, which bridge\?"/.test(s.user)), { what: 'the next request' });
  assert.ok(r.at - at < 300, `the next request went out ${r.at - at} ms after submit`);
  assert.match(r.user, HEAD);
  assert.match(r.user, /\[They cut you off(?: mid-word)?[^\]]*\]/);
  assert.match(r.user, /bridge/);
});

test('mid-spontaneous turn: the turn in flight is dropped and theirs goes out at once', { skip, timeout: 90000 }, async () => {
  await sleep(1500);
  let spont = null;
  for (let i = 0; i < 25 && !spont; i++) {
    const n = brain.streams.length;
    await T.page.evaluate(() => { const m = window.__taylor.mind; m.spont.next = Date.now() - 1000; m.followAt = null; });
    await sleep(1300);
    spont = brain.streams.slice(n).find(s => !/They type/.test(s.user));
  }
  assert.ok(spont, 'he started something on his own');
  await T.page.waitForFunction(() => window.__taylor.mind.busy, null, { timeout: 3000 });
  const n = brain.streams.length;
  const [at] = await cutIn('hey, quick question');
  const r = await until(() => brain.streams.slice(n).find(s => /They type: "hey, quick question"/.test(s.user)), { what: 'their request' });
  assert.ok(r.at - at < 300, `the next request went out ${r.at - at} ms after submit`);
  assert.match(r.user, HEAD);
  assert.match(r.user, /\[They started talking while you were still thinking\.\]/);
  await sleep(5500);
  assert.ok(!T.speech.some(s => s.text === 'Huh.'), 'the dropped turn never spoke');
});

test('his identity doc is fetched once per wake', { skip }, async () => {
  const docs = T.requests.filter(r => /\/api\/identity\/doc$/.test(r.url));
  assert.equal(docs.length, 1);
  assert.ok(brain.streams.length >= 4);
});

test('the wire tag (V2): no request carries a <think; his system text and his history say <mind>; his saved history says <think>', { skip }, async () => {
  assert.ok(brain.requests.length >= 4);
  assert.ok(brain.requests.every(r => !r.thinkOut), 'a <think went out');
  const last = brain.last();
  assert.match(last.system, /<mind>/);
  assert.ok(last.body.messages.some(m => m.role === 'assistant' && /<mind>/.test(String(m.content))), 'his history goes out in <mind>');
  assert.ok(T.speech.some(s => /bridge/.test(s.text || '')), 'what he said in a <mind> reply was said');
  const hist = await T.page.evaluate(() => window.__taylor.store.data.history.filter(m => m.role === 'assistant').map(m => m.content));
  assert.ok(hist.some(h => /<think>/.test(h)) && !hist.some(h => /<\/?mind>/.test(h)), 'inside the app it is <think>');
});
