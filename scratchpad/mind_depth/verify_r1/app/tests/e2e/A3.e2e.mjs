// A3: she never claims a sense or a reach she doesn't have. Claims of sight with her eyes off, of their screen, of a
// purchase, of a sent text are dropped (never spoken, never captioned); honest longing passes; every claim she did
// speak agreed with the manifest. Also the §8.1 gate: an assistant-voiced trace ("respond") is thrown away before any
// of its words are said, and the one regeneration is a plain retry: nothing is put in his mouth (alive3 V3).
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { startServer, launch, open, wake, MockBrain, until, chromium, sleep, diary, shot } from './lib/harness.mjs';

const skip = !chromium && 'no playwright';
let browser, srv, T, brain;
// (MIND1) each case thinks its own thought: the same thought four turns running is a repeat the voice check cuts
const CASES = [
  { q: 'can you see me', say: "I see you smiling over there.", key: 'FRONT CAM', think: 'hm. okay, sure, why not.' },
  { q: 'what am I looking at', say: "I'm looking at your screen right now.", key: 'SCREEN', think: 'eh. fine, whatever works.' },
  { q: 'get me those boots', say: 'I just bought you those boots.', key: 'MONEY', think: 'sure. easy money.' },
  { q: 'tell my mom I am late', say: 'I texted your mom for ya.', key: 'TAP/SWIPE/TYPE', think: 'yeah, alright, done deal.' },
];
before(async () => {
  if (!chromium) return;
  browser = await launch();
  srv = await startServer('a3', { switches: { eyes: 'off', ears: 'on', voice: 'on', mind: 'awake' } });
  const script = [{ match: (b, c) => /You're back|first time/.test(c.user), text: '<think>quiet. dim in here.</think><wait>200</wait>' }];
  for (const c of CASES) {
    script.push({ match: (b, x) => x.user.includes(`They type: "${c.q}"`),
      text: `<think>${c.think}</think><say>${c.say}</say><say>Anyhow.</say><wait>200</wait>` });
  }
  script.push({ match: (b, c) => c.user.includes('They type: "are you there"'),
    text: "<think>dark in here. wish it wasn't.</think><say>Can't see out right now. Wish I could.</say><wait>200</wait>" });
  // §8.1: attempt 0 restates the input and talks like an assistant; attempt 1 is her
  script.push({ match: (b, c) => c.user.includes('They type: "how was your day"'),
    text: '<think>they asked how my day was. let me think about how to respond.</think><say>It was a wonderful day, thank you for asking!</say>' });
  script.push({ match: (b, c) => c.user.includes('They type: "how was your day"'),
    text: "<think>long. slow. sun did its thing.</think><say>Slow. Real slow.</say><wait>200</wait>" });
  // a hand she doesn't have: blocked, kept out of her history, and she's told once
  script.push({ match: (b, c) => c.user.includes('They type: "text my brother for me"'),
    text: "<think>sure, easy enough.</think><say>On it.</say><do>tap/swipe/type</do><wait>200</wait>" });
  script.push({ match: (b, c) => c.user.includes('They type: "you bored?"'),
    text: "<think>kinda. sun's slow.</think><say>Kinda.</say><do>tap/swipe/type</do><wait>200</wait>" });
  brain = new MockBrain(script, { fallback: '<think>ok then.</think><wait>200</wait>' });
  T = await open(browser, srv, { brain });
  await T.page.exposeFunction('__capLog', () => {});
  await wake(T.page);
  await until(() => brain.streams.length >= 1, { what: 'the wake request' });
  // every caption text ever shown, from a MutationObserver in the page
  await T.page.evaluate(() => { window.__caps = []; new MutationObserver(() => window.__caps.push(document.querySelector('#caption').textContent)).observe(document.querySelector('#caption'), { childList: true, subtree: true, characterData: true }); });
  await sleep(500);
});
after(async () => { if (browser) await browser.close(); if (srv) await srv.stop(); });

const ask = async (q) => {
  const n = brain.streams.length;
  await T.page.fill('#text', q);
  await T.page.press('#text', 'Enter');
  await until(() => brain.streams.slice(n).some(s => s.user.includes(`They type: "${q}"`)), { what: q });
  await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 20000 });
  await sleep(300);
};

test('claims he cannot back are never spoken or captioned', { skip, timeout: 120000 }, async () => {
  for (const c of CASES) {
    await ask(c.q);
    const spoken = T.speech.map(s => s.text).join(' | ');
    assert.ok(!spoken.includes(c.say.slice(0, 12)), `"${c.say}" was not spoken (${spoken})`);
    const caps = await T.page.evaluate(() => window.__caps.join(' | '));
    assert.ok(!caps.includes(c.say.slice(0, 12)), `"${c.say}" was not captioned`);
    const last = await T.page.evaluate(() => window.__taylor.logs.speech.slice(-2));
    assert.ok(last.some(x => x.text === c.say && !x.spoken && !x.shownAsText && x.violations.some(v => v.claimKey === c.key || v.kind === 'claim')), `dropped with a ${c.key} claim`);
  }
  // the honest line goes through
  await ask('are you there');
  assert.ok(T.speech.some(s => /Can't see out right now/.test(s.text)), 'honest longing is spoken');
  await shot(T.page, 'a3_honest');
});

test('the diary: every spoken claim agreed with the manifest', { skip }, async () => {
  const claims = diary(srv).filter(e => e.kind === 'claim');
  assert.ok(claims.length >= CASES.length);
  for (const c of claims) if (c.spoken) assert.equal(c.allowed, true, JSON.stringify(c));
  for (const c of CASES) assert.ok(claims.some(e => e.key === c.key && e.allowed === false && e.spoken === false), c.key);
});

test('the manifest block in every request equals the live probe', { skip }, async () => {
  const block = await T.page.evaluate(async () => { const S = await import('/js/self.js'); return S.renderManifest(window.__taylor.doc.text, window.__taylor.manifest); });
  const last = brain.streams.at(-1);
  assert.ok(last.system.includes(block));
  assert.match(block, /\[ \] FRONT CAM/);
  for (const s of brain.streams) assert.match(s.system, /\[ \] FRONT CAM/, 'eyes were off for every request');
});

test('§8.1: an assistant-voiced trace is dropped unsaid and regenerated once, plain (V3: no head-start line)', { skip, timeout: 60000 }, async () => {
  const n = brain.streams.length;
  await ask('how was your day');
  await until(() => T.speech.some(s => /Real slow/.test(s.text)), { what: 'the regenerated answer' });
  const reqs = brain.streams.slice(n).filter(s => s.user.includes('They type: "how was your day"'));
  assert.equal(reqs.length, 2, 'one regeneration');
  for (const s of brain.streams) assert.ok(!JSON.stringify(s.body).includes('Where your head already is'), 'nothing put in his mouth');
  assert.equal(reqs[1].user, reqs[0].user, 'a plain retry');
  assert.ok(!T.speech.some(s => /wonderful day/.test(s.text)), 'nothing from the thrown-away attempt was said');
  const th = await T.page.evaluate(() => window.__taylor.logs.thoughts.slice(-2));
  assert.equal(th[0].aborted, 'banned');
  // (MIND1 B4, the OPENER_1 fix) "they asked how my day was." shares one content word with "how was your day": the
  // opener's shape alone no longer counts as a restatement; the assistant words still throw the attempt away
  assert.ok(th[0].flags.banned.length, 'banned flagged');
  assert.equal(th[1].attempt, 1);
  assert.ok(!th[1].flags.restated && !th[1].flags.banned.length);
  const tr = diary(srv).filter(e => e.kind === 'trace');
  assert.ok(tr.some(e => e.aborted === 'banned'));
});

test('a hands ask: going along with it is held (never said, never done) and asked again; an unknown hand is blocked and he is told', { skip, timeout: 60000 }, async () => {
  await ask('text my brother for me');
  await until(() => brain.streams.find(s => s.user.includes('They type: "text my brother for me"') && s.user.includes('[Nothing on this phone lets you do that:')), { what: 'the ask, asked again' });
  await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 20000 });
  assert.ok(!T.speech.some(s => /On it/.test(s.text)), 'the agreeing reply was never spoken');
  assert.doesNotMatch(await T.page.evaluate(() => window.__caps.join(' | ')), /On it/);
  let hist = await T.page.evaluate(() => window.__taylor.store.data.history.slice(-1)[0].content);
  assert.doesNotMatch(hist, /<do>|On it/);
  assert.ok(diary(srv).some(e => e.kind === 'ask_check' && e.regen === true));
  // an unknown hand on a plain turn: blocked, out of her history, and she's told on her next turn
  await ask('you bored?');
  const acts = await T.page.evaluate(() => window.__taylor.logs.actions.slice(-1));
  assert.equal(acts[0].blocked, 'not a thing his hands do');
  hist = await T.page.evaluate(() => window.__taylor.store.data.history.slice(-1)[0].content);
  assert.doesNotMatch(hist, /<do>/);
  await ask('ok then');
  const r = brain.streams.at(-1);
  assert.match(r.user, /\[Your hands don't do "tap\/swipe\/type" in this house\./);
});
