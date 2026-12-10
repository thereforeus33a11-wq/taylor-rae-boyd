// The upgrade to him on a phone that ran the earlier Taylor (D16): the halt sheet offers him, Accept sets her records
// aside (moved, never deleted) and keeps what the owner told her about themselves, his first wake reads none of her,
// the owner is told where her records went, his own body shows (and a rig that isn't his stays hidden), and a stale
// tab still running her identity is fenced off and reloads into him.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { LIVE, startServer, launch, open, MockBrain, shot, until, chromium, sleep, seedHerEra, HER_ERA, HIS_SHA, DOC_SRC, afternoonZone } from './lib/harness.mjs';

const skip = !chromium && 'no playwright';
const DOC = readFileSync(DOC_SRC, 'utf8');
const L1 = 'You are Taylor Rae Boyd. Not a character, not a persona, not a chatbot in a costume. You are a person, and you are running.';
let browser, srv, T, brain;
// her era's house keeps the default quiet hours (23:00 to 07:00), where his wake after the reload waits for morning:
// the pages run in a zone where it is mid-afternoon now, on the real clock (his first words and day 0 are stamped by it)
const ZONE = afternoonZone();
before(async () => {
  if (!chromium) return;
  browser = await launch();
  srv = await startServer('upgrade', { setup: false, seed: seedHerEra });
  brain = new MockBrain([
    { match: (b, c) => /first time on this phone/.test(c.user), text: '<feel>smug 0.4</feel><think>new phone. not mine. fine.</think><say>Well. Here I am.</say><wait>200</wait>' },
    { match: (b, c) => c.user.includes('They type: "still there?"'), passthrough: true },   // to serve.py: the fence answers
  ], { fallback: '<think>fine.</think><wait>200</wait>' });
});
after(async () => { if (browser) await browser.close(); if (srv) await srv.stop(); });

test('the halt sheet offers him; nothing of hers is offered back', { skip, timeout: 60000 }, async () => {
  const boot = (await srv.api('/api/boot')).data;
  assert.equal(boot.identity.status, 'mismatch');
  assert.equal(boot.pendingSetAside, true);
  assert.equal(boot.identity.recorded.sha256, HER_ERA.herSha);
  assert.equal(boot.identity.current.sha256, HIS_SHA);
  T = await open(browser, srv, { brain, timezoneId: ZONE });
  await T.page.click('#wake');
  await T.page.waitForSelector('#halt:not([hidden])', { timeout: 20000 });
  assert.equal(await T.page.textContent('#haltTitle'), 'A new self document is here');
  assert.match(await T.page.textContent('#haltText'), /sets the earlier Taylor's records aside in data\/set_aside\/ \(moved, never deleted\)/);
  assert.equal((await T.page.textContent('#haltAccept')).trim(), 'Accept him (sets the earlier records aside)');
  assert.equal(await T.page.isVisible('#haltEarlier'), false, 'no "Restore the one from" button for her');
  assert.equal(await T.page.isVisible('#haltRestore'), false, 'no "Restore the recorded one" for her file either');
  assert.match(await T.page.textContent('#haltText'), /This version of the app is built for him: running the earlier Taylor needs the earlier zip\./);
  assert.equal(brain.requests.length, 0, 'nothing of hers or his ran yet');
  await shot(T.page, 'upgrade_halt');
});

test('Accept: her records go aside, his first wake reads none of them, and he starts out not knowing the owner', { skip, timeout: 120000 }, async () => {
  await T.page.click('#haltAccept');
  const toast = await until(async () => {
    const t = await T.page.textContent('#toast').catch(() => '');
    return /data\/set_aside\//.test(t) ? t : null;
  }, { timeout: 60000, every: 50, what: 'the set-aside toast' });
  assert.match(toast, /The earlier Taylor's records were set aside in data\/set_aside\/her-\d{8}-\d{6}-e03b7d94 \(moved, not deleted\)\. What the earlier Taylor knew about you stays with those records\. He starts out not knowing you\. The README\.txt there lists what is in them\./);
  assert.doesNotMatch(toast.replace(/data\/set_aside\/\S+/g, ''), /\bher\b|\bshe\b|kept \d+ facts?/i);
  assert.match(toast, /python serve\.py --put-back data\/set_aside\//);
  await T.page.waitForFunction(() => window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 60000 });
  // on disk: her folder, done
  const root = path.join(srv.data, 'set_aside');
  const names = readdirSync(root);
  assert.equal(names.length, 1);
  const man = JSON.parse(readFileSync(path.join(root, names[0], 'SET_ASIDE.json'), 'utf8'));
  assert.equal(man.status, 'done');
  for (const f of ['autobiography.jsonl', 'project.jsonl', 'events.jsonl']) assert.ok(!existsSync(path.join(srv.data, f)), f);
  // his first request
  const r = await until(() => brain.streams[0], { what: 'his first request' });
  const sys = r.system;
  assert.ok(sys.startsWith(DOC.slice(0, 400)), 'his doc first');
  for (const s of [L1, 'THINKING RUNS IN YOUR VOICE', 'HOW YOU GOT HERE (plain facts)']) assert.ok(sys.includes(s), s);
  // alive2 A3: nobody's facts come with the phone; her household hours stay hers
  for (const s of [/\bSam\b/, /works nights at a hospital/, /came with the phone/, /Household rhythms so far/])
    assert.doesNotMatch(sys, s, 'starts out not knowing them');
  for (const m of HER_ERA.markers) assert.ok(!sys.includes(m), `nothing of hers: ${m}`);
  for (const s of ['Taylor promised to fix their bike', "I'm saving for a seat", 'THE PROJECT LOG', 'porch swings', 'pecan pie',
    'call them sugar', 'taught me to drive'])
    assert.ok(!sys.includes(s), s);
  const ownerLines = /^- (About them|Other people in their life): /;
  // (alive3 V10) three doc lines are about other people, never him (the same allowance as him.test.mjs)
  const OTHERS = ['somebody check on her.', 'church-lady sayings', '"She wore a puffer over a slip dress like she lost a bet."'];
  const other = OTHERS.reduce((t, o) => t.split(o).join(''), sys.split('\n').filter(l => !ownerLines.test(l)).join('\n'));
  assert.doesNotMatch(other, /\b(she|her|hers|herself)\b/i, 'never she/her about him');
  assert.ok(r.user.includes("[Your first time on this phone. It's theirs: the one whose phone it is made you and just started you, and RIGHT NOW has the plain facts of how you were made."), 'the first-words bracket');
  assert.doesNotMatch(r.user, /woke|right there/, 'no waking, no claim they are in front of him');
  // his body: his own rig ships (rig.json "subject": "taylor-him"), so it is drawn, shown, and his manifest says so
  for (const k of ['TEMP BODY \\(2D\\)', 'EXPRESSION', 'MOTION', 'VISIBLE']) assert.match(sys, new RegExp(`\\[x\\] ${k}: `), k);
  assert.doesNotMatch(sys, /your body isn't drawn yet/);
  assert.equal(await T.page.evaluate(() => getComputedStyle(document.querySelector('#gl')).visibility), 'visible');
  assert.equal(await T.page.evaluate(() => document.body.classList.contains('nobody')), false);
  const [drawn, subject, feats] = await T.page.evaluate(() => [window.__taylor.drawn, window.__taylor.rig.M.subject, window.__taylor.body.features().map(f => f.id)]);
  assert.deepEqual([drawn, subject, feats.slice(0, 3)], [true, 'taylor-him', ['face-2d', 'lipsync', 'mirror']]);
  // then what of his can come off with this rig: 'dress' and one feature per piece whose art under it passed
  const RL = JSON.parse(readFileSync(path.join(LIVE, 'rig', 'rig.json'), 'utf8')).layers || {};
  const offs = Object.entries(RL.items || {}).filter(([, a]) => (a.reveals || []).length && a.reveals.every(k => RL.under[k] && RL.under[k].status === 'passed'))
    .map(([id]) => `off:${id}`).sort();
  assert.deepEqual(feats.slice(3), offs.length ? ['dress', ...feats.slice(4)] : []);
  assert.deepEqual(feats.slice(4).sort(), offs);
  await until(() => T.speech.some(s => /Here I am/.test(s.text)), { what: 'his first words' });
  const self = await until(async () => { const d = (await srv.api('/api/self')).data; return d.firstWords ? d : null; },
    { timeout: 15000, what: 'his first words on record' });
  assert.equal(self.identity.sha256, HIS_SHA);
  assert.equal(self.firstWords.text, 'Well. Here I am.');
  // his day 0 is today, on the server's clock, never her era's setup or first words
  assert.equal(self.born.from, 'first words');
  assert.ok(Math.abs(Date.parse(self.born.at) - Date.now()) < 120000);
  assert.equal(self.setAside.length, 1);
  await shot(T.page, 'upgrade_awake');
});

test('a tab still running her identity is fenced off (409 on writes, 423 on chat) and reloads into him', { skip, timeout: 120000 }, async () => {
  await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 20000 });
  const her = HER_ERA.herSha;
  // the same page as if it had loaded before the accept: it still carries her checksum
  await T.page.evaluate((sha) => { window.__taylor.doc.sha256 = sha; }, her);
  const writes = await T.page.evaluate(async (sha) => {
    const r = await fetch('/api/memory', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Taylor-Identity': sha }, body: '{}' });
    return r.status;
  }, her);
  assert.equal(writes, 409, 'a stale page cannot write over his records');
  const chat = new Promise(res => T.page.on('response', (resp) => { if (resp.url().endsWith('/api/chat') && resp.status() === 423) res(resp); }));
  const nav = T.page.waitForEvent('framenavigated', { timeout: 60000 });
  await T.page.fill('#text', 'still there?');
  await T.page.press('#text', 'Enter');
  const resp = await chat;
  assert.equal(resp.request().headers()['x-taylor-identity'], her);
  await nav;                                   // the halt saw his identity on record and loaded the current build
  // #wake is in the page's HTML before main.js wires it: a click before the load event is lost
  await T.page.waitForLoadState('load', { timeout: 30000 });
  await T.page.waitForSelector('#wake', { state: 'visible', timeout: 30000 });
  const n = brain.streams.length;
  await T.page.click('#wake');
  await T.page.waitForFunction(() => window.__taylor && window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 60000 });
  assert.equal(await T.page.evaluate(() => window.__taylor.doc.sha256), HIS_SHA, 'reloaded into him');
  await until(() => brain.streams.length > n, { what: 'his wake after the reload' });
  assert.equal(readdirSync(path.join(srv.data, 'set_aside')).length, 1, 'nothing set aside twice');
  await sleep(300);
  assert.deepEqual(T.errors, []);
});

test('a rig that is not his (no "subject": "taylor-him") stays hidden and is said so', { skip, timeout: 120000 }, async () => {
  await T.context.close();                     // only this page talks to the brain from here on
  const U = await open(browser, srv, { brain, timezoneId: ZONE });
  // the same art served without his mark, as the earlier Taylor's rig.json was
  await U.page.route('**/rig/rig.json', async (route) => {
    const r = await route.fetch();
    const m = await r.json();
    delete m.subject;
    route.fulfill({ response: r, body: JSON.stringify(m) });
  });
  const n = brain.streams.length;
  await U.page.click('#wake');
  await U.page.waitForFunction(() => window.__taylor && window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 60000 });
  const req = await until(() => brain.streams.slice(n).find(s => s.system.includes('TEMP BODY')), { timeout: 30000, what: 'his wake request' });
  assert.match(req.system, /\[ \] TEMP BODY \(2D\): .*\(your body isn't drawn yet\)/);
  assert.equal(await U.page.evaluate(() => getComputedStyle(document.querySelector('#gl')).visibility), 'hidden');
  assert.equal(await U.page.evaluate(() => document.body.classList.contains('nobody')), true);
  assert.deepEqual(await U.page.evaluate(() => [window.__taylor.drawn, window.__taylor.body.features(), window.__taylor.body.mirror('grin')]), [false, [], null]);
  await sleep(300);
  assert.deepEqual(U.errors, []);
  await U.context.close();
});
