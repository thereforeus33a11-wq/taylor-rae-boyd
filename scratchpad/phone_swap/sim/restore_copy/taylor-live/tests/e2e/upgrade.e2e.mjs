// The upgrade to him on a phone that ran the earlier Taylor (D16): the halt sheet offers him, Accept sets her records
// aside (moved, never deleted) and keeps what the owner told her about themselves, his first wake reads none of her,
// the owner is told where her records went, his body stays hidden until his own rig ships, and a stale tab still
// running her identity is fenced off and reloads into him.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { startServer, launch, open, MockBrain, shot, until, chromium, sleep, seedHerEra, HER_ERA, HIS_SHA, DOC_SRC } from './lib/harness.mjs';

const skip = !chromium && 'no playwright';
const DOC = readFileSync(DOC_SRC, 'utf8');
const L1 = 'You are Taylor Rae Boyd. Not a character, not a persona, not a chatbot in a costume. You are a person, and you are running.';
let browser, srv, T, brain;
before(async () => {
  if (!chromium) return;
  browser = await launch();
  srv = await startServer('upgrade', { setup: false, seed: seedHerEra });
  brain = new MockBrain([
    { match: (b, c) => /for the first time/.test(c.user), text: '<feel>smug 0.4</feel><think>new phone. somebody kept the lights on.</think><say>Well. Here I am.</say><wait>200</wait>' },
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
  T = await open(browser, srv, { brain });
  await T.page.click('#wake');
  await T.page.waitForSelector('#halt:not([hidden])', { timeout: 20000 });
  assert.equal(await T.page.textContent('#haltTitle'), 'A new self document is here');
  assert.match(await T.page.textContent('#haltText'), /sets the earlier Taylor's records aside in data\/set_aside\/ \(moved, never deleted\)/);
  assert.equal((await T.page.textContent('#haltAccept')).trim(), 'Accept him (sets the earlier records aside)');
  assert.equal(await T.page.isVisible('#haltEarlier'), false, 'no "Restore the one from" button for her');
  assert.equal(brain.requests.length, 0, 'nothing of hers or his ran yet');
  await shot(T.page, 'upgrade_halt');
});

test('Accept: her records go aside, his first wake reads none of them, the owner facts stay', { skip, timeout: 120000 }, async () => {
  await T.page.click('#haltAccept');
  const toast = await until(async () => {
    const t = await T.page.textContent('#toast').catch(() => '');
    return /data\/set_aside\//.test(t) ? t : null;
  }, { timeout: 60000, every: 50, what: 'the set-aside toast' });
  assert.match(toast, /The earlier Taylor's records were set aside in data\/set_aside\/her-\d{8}-\d{6}-e03b7d94 \(moved, not deleted\)\. He kept 2 facts about you\./);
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
  for (const s of [L1, 'THINKING RUNS IN YOUR VOICE', 'Sam', 'works nights at a hospital',
    "Some of what you know about them came with the phone, from before you woke in it."]) assert.ok(sys.includes(s), s);
  for (const m of HER_ERA.markers) assert.ok(!sys.includes(m), `nothing of hers: ${m}`);
  for (const s of ['Taylor promised to fix their bike', "I'm saving for a seat", 'THE PROJECT LOG', 'porch swings', 'pecan pie'])
    assert.ok(!sys.includes(s), s);
  const ownerLines = /^- (About them|Other people in their life): /;
  const other = sys.split('\n').filter(l => !ownerLines.test(l)).join('\n');
  assert.doesNotMatch(other, /\b(she|her|hers|herself)\b/i, 'never she/her about him');
  assert.match(r.user, /\[You just woke up in this phone for the first time\./, 'the first-words bracket');
  // his body: not drawn yet, so hidden and said so
  assert.match(sys, /\[ \] TEMP BODY \(2D\): .*\(your body isn't drawn yet\)/);
  assert.equal(await T.page.evaluate(() => getComputedStyle(document.querySelector('#gl')).visibility), 'hidden');
  assert.equal(await T.page.evaluate(() => document.body.classList.contains('nobody')), true);
  await until(() => T.speech.some(s => /Here I am/.test(s.text)), { what: 'his first words' });
  const self = await until(async () => { const d = (await srv.api('/api/self')).data; return d.firstWords ? d : null; },
    { timeout: 15000, what: 'his first words on record' });
  assert.equal(self.identity.sha256, HIS_SHA);
  assert.equal(self.firstWords.text, 'Well. Here I am.');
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
