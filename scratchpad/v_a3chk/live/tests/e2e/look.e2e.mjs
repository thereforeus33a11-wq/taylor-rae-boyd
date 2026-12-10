// His look in the app with a layered rig: serve.py --rig points at a scratch rig folder holding the test-only stand-in
// set (tests/unit/body/testonly_fixture.mjs) next to links to rig/. He takes things off at his own pace through the
// dress action; a reload in the middle picks the act up; a second tab watches it through the server; with somebody
// under 18 at the phone his usual stays on and the server refuses it too.
//   node --test tests/e2e/look.e2e.mjs
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync, existsSync, mkdirSync, readdirSync, symlinkSync, writeFileSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { startServer, launch, open, wake, MockBrain, until, chromium, shot, LIVE } from './lib/harness.mjs';
import { fixture } from '../unit/body/testonly_fixture.mjs';
import { initial, withChange } from '../../js/appearance.js';

const skip = !chromium && 'no playwright';
let browser, FX, M;
const servers = [];
before(async () => {
  if (!chromium) return;
  FX = fixture();
  M = JSON.parse(readFileSync(path.join(FX, 'rig_face.json'), 'utf8')).layers;
  browser = await launch();
});
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

// <scratch>/rig: links to everything in rig/ but rig.json and layers/ (his own set), the stand-in set's layers/, and its
// rig.json
function rigDir(sc) {
  const dir = path.join(sc.dir, 'rig');
  if (existsSync(path.join(dir, 'rig.json'))) return dir;
  mkdirSync(dir, { recursive: true });
  for (const n of readdirSync(path.join(LIVE, 'rig'))) if (n !== 'rig.json' && n !== 'layers') symlinkSync(path.join(LIVE, 'rig', n), path.join(dir, n));
  symlinkSync(path.join(FX, 'layers'), path.join(dir, 'layers'));
  copyFileSync(path.join(FX, 'rig_face.json'), path.join(dir, 'rig.json'));
  return dir;
}
const layered = { args: (sc) => ['--rig', rigDir(sc)] };
const look = async (srv) => { const s = (await srv.api('/api/self')).data; return { state: s.appearance, log: s.appearanceLog || [] }; };
const drawn = (page) => page.evaluate(() => { const r = window.__taylor.rig; return { parts: (r._look && r._look.parts) || [], composed: !!r._look && r._lookKey === r._look.key }; });
// his picture as it is on the canvas now: the rig draws a frame and it is copied out in the same task; how much it
// varies (a blank canvas is flat), and whether every pose number the rig was given is a number
const onScreen = (page) => page.evaluate(() => {
  const r = window.__taylor.rig, cv = document.querySelector('#gl');
  r.draw(0);
  const c = document.createElement('canvas'); c.width = 103; c.height = 218;
  const x = c.getContext('2d'); x.drawImage(cv, 0, 0, c.width, c.height);
  const d = x.getImageData(0, 0, c.width, c.height).data;
  let s = 0, s2 = 0, n = 0;
  for (let i = 0; i < d.length; i += 4) { const g = (d[i] + d[i + 1] + d[i + 2]) / 3; s += g; s2 += g * g; n++; }
  const bad = [];
  for (const [k, v] of Object.entries(r.params)) {
    if (typeof v === 'number' && !Number.isFinite(v)) bad.push(k);
    if (Array.isArray(v) && v.some(y => typeof y === 'number' && !Number.isFinite(y))) bad.push(k);
  }
  return { sd: Math.sqrt(Math.max(0, s2 / n - (s / n) ** 2)), bad };
});
const posts = (T) => T.requests.filter(r => r.method === 'POST' && new URL(r.url).pathname === '/api/appearance').length;
const QUIET = '<think>fine.</think><wait>900</wait>';

test('he takes the choker and his right glove off at his own pace; a reload in the middle picks it up', { skip, timeout: 180000 }, async () => {
  const srv = await startServer('look_dress', layered); servers.push(srv);
  const brain = new MockBrain([{ text: '<think>itchy. off.</think><do>dress: off choker, off right glove</do><wait>900</wait>' }], { fallback: QUIET });
  let T = await open(browser, srv, { brain });
  await wake(T.page);
  const r0 = await until(() => brain.streams[0], { what: 'his first bracket' });
  assert.match(r0.system, /\n- dress: off ITEM, on ITEM, \.\.\./, 'the dress hand is listed');
  // what the stand-in set has passed art under: the choker, the right glove, the right lip stud (a face piece)
  assert.match(r0.system, /What comes off now: choker, right glove, right vampire bite\./, 'only what has passed art under it');
  assert.match(r0.system, /ON YOU \(now;[^\n]*\n- On: [^\n]*choker/);
  const art = await T.page.evaluate(() => window.__taylor.look.art && Object.keys(window.__taylor.look.art.items));
  assert.ok(art && art.includes('choker_plain'), 'the page reads what this rig can draw');
  const chokerParts = M.items.choker_plain.parts, neckUnder = M.under.neck_under.parts;
  await until(async () => (await drawn(T.page)).composed, { what: 'the first compose' });
  const pic0 = await onScreen(T.page);
  assert.ok(pic0.sd > 20 && !pic0.bad.length, 'his body is on the screen ' + JSON.stringify(pic0));
  let d = await drawn(T.page);
  for (const n of chokerParts) assert.ok(d.parts.includes(n), 'dressed: ' + n);

  // the act is on the server, his page's tab holds it
  const s1 = await until(async () => { const L = await look(srv); return L.state && L.state.doing ? L.state : null; }, { what: 'the act on the server' });
  const t0 = s1.doing.startedAt, tab1 = s1.doing.tickBy;
  assert.deepEqual(s1.doing.steps.map(x => `${x.op} ${x.id}${x.side ? ':' + x.side : ''}`), ['off choker_plain', 'off gloves_fingerless:R']);
  // the choker comes off (12 s), the glove is still on: reload now
  await until(async () => { const L = await look(srv); return L.state.doing && L.state.doing.i >= 1; }, { timeout: 30000, what: 'the first step' });
  const mid = await look(srv);
  assert.ok(Date.now() - t0 >= 11000, 'not faster than a person');
  assert.ok(!JSON.stringify(mid.state.worn.neck).includes('choker_plain'));
  const pic1 = await onScreen(T.page);
  assert.ok(pic1.sd > 20 && !pic1.bad.length, 'still on the screen mid-change (eyes down on it) ' + JSON.stringify(pic1));
  await shot(T.page, 'look_mid');
  await T.page.reload();
  await wake(T.page);
  // the new page waits out the old one's lease, then finishes the act where it was
  const end = await until(async () => { const L = await look(srv); return L.state.doing ? null : L; }, { timeout: 120000, every: 250, what: 'the act finished' });
  const e = end.log[end.log.length - 1];
  assert.equal(e.end, 'done');
  assert.deepEqual(e.done, ['off:choker_plain', 'off:gloves_fingerless:R']);
  assert.ok(Date.parse(e.at) - t0 >= 27000, 'the two steps took their time (12 s + 15 s)');
  assert.deepEqual(end.state.worn.hands, { L: ['gloves_fingerless'], R: [] });
  const tab2 = await T.page.evaluate(() => window.__taylor.look.tabId);
  assert.notEqual(tab2, tab1, 'the reloaded page took it over');
  // what's drawn follows: the choker's parts gone, the neck under it there
  d = await until(async () => { const x = await drawn(T.page); return x.composed && !x.parts.some(n => chokerParts.includes(n)) ? x : null; }, { what: 'the new compose' });
  for (const n of neckUnder) assert.ok(d.parts.includes(n), 'neck: ' + n);
  const pic2 = await onScreen(T.page);
  assert.ok(pic2.sd > 20 && !pic2.bad.length, 'on the screen after it ' + JSON.stringify(pic2));
  await shot(T.page, 'look_done');
  // Settings shows it, words only
  const info = await T.page.evaluate(() => document.querySelector('#lookInfo').textContent);
  assert.match(info, /Off: [^\n]*choker/);
  assert.match(info, /Lately:/);
  // his next bracket says it's done, and ON YOU has it off
  const n0 = brain.streams.length;
  await T.page.evaluate(() => { window.__taylor.mind.turn('[Nothing needs you right now.]', { kind: 'spont' }); });
  const r1 = await until(() => brain.streams[n0], { what: 'the next bracket' });
  assert.match(r1.user, /\[Done: [^\]]*choker[^\]]*\]/);
  assert.match(r1.system, /ON YOU \(now;[^\n]*\n- On: [^\n]*\n- Off: [^\n]*choker/);
  assert.match(r1.system, /YOUR LOOK, LATELY/);
  // somebody at the phone says they're under 18: the screen shows his usual again while his own state keeps what he
  // changed, and he's told once that his usual stays on
  const n1 = brain.streams.length;
  await T.page.waitForFunction(() => !window.__taylor.mind.busy, null, { timeout: 20000 });
  await T.page.fill('#text', "lol I'm 15"); await T.page.press('#text', 'Enter');
  await until(() => T.page.evaluate(() => window.__taylor.look.view().hold), { what: 'the hold' });
  await until(async () => { const x = await drawn(T.page); return x.composed && chokerParts.every(n => x.parts.includes(n)); }, { what: 'his usual on the screen' });
  assert.ok(!JSON.stringify((await look(srv)).state.worn.neck).includes('choker_plain'), 'his own state keeps it off');
  const pic3 = await onScreen(T.page);
  assert.ok(pic3.sd > 20 && !pic3.bad.length, JSON.stringify(pic3));
  await T.page.waitForFunction(() => !window.__taylor.mind.busy, null, { timeout: 20000 });
  await T.page.evaluate(() => { window.__taylor.mind.turn('[Nothing needs you right now.]', { kind: 'spont' }); });
  await until(() => brain.streams.slice(n1).some(r => r.user.includes("you stay in your usual clothes while they're here")), { what: 'told once' });
  assert.equal(brain.streams.slice(n1).filter(r => r.user.includes("you stay in your usual clothes")).length, 1);
  assert.deepEqual(T.errors, []);
  await T.context.close();
});

test('two tabs: the second watches his act through the server, draws it, and never takes it over', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('look_tabs', layered); servers.push(srv);
  const A = await open(browser, srv, { brain: new MockBrain([{ text: '<think>off.</think><do>dress: off choker</do><wait>900</wait>' }], { fallback: QUIET }) });
  await wake(A.page);
  const s = await until(async () => { const L = await look(srv); return L.state && L.state.doing ? L.state : null; }, { what: 'the act' });
  const B = await open(browser, srv, { brain: new MockBrain([], { fallback: QUIET }) });
  await wake(B.page);
  const bView = () => B.page.evaluate(() => { const v = window.__taylor.look.view(); return { doing: !!v.state.doing, neck: v.state.worn.neck }; });
  // B loaded the act in the middle and holds still while A ticks it
  const tabA = s.doing.tickBy, ticking = new Set();
  const end = await until(async () => { const L = await look(srv); if (L.state.doing) { ticking.add(L.state.doing.tickBy); return null; } return L; },
    { timeout: 60000, every: 250, what: 'the act finished' });
  assert.equal(end.log[end.log.length - 1].end, 'done');
  assert.deepEqual([...ticking], [tabA], 'only the tab that started it ticked it');
  const v = await until(async () => { const x = await bView(); return !x.doing && !JSON.stringify(x.neck).includes('choker_plain') ? x : null; }, { what: 'B hears it' });
  assert.ok(v);
  const chokerParts = M.items.choker_plain.parts;
  await until(async () => { const x = await drawn(B.page); return x.composed && !x.parts.some(n => chokerParts.includes(n)); }, { what: 'B draws it' });
  assert.equal(posts(B), 0, 'the watching tab wrote nothing');
  assert.ok(posts(A) >= 2, 'the tab doing it wrote each step');
  assert.deepEqual(A.errors, []); assert.deepEqual(B.errors, []);
  await A.context.close(); await B.context.close();
});

test('somebody under 18 at the phone: his usual stays on, and the server refuses it too', { skip, timeout: 120000 }, async () => {
  const at = new Date().toISOString();
  const seed = (sc) => {
    mkdirSync(sc.data, { recursive: true });
    const owner = { id: 'owner', kind: 'owner', maker: true, label: null, names: [], handles: [], firstMet: at, lastSeen: at, sessions: 1, turns: 2, minutes: 1,
      facts: [], theirPeople: {}, events: [], marks: [], feel: { liking: 0, trust: 0, interest: 0, irritation: 0, at: 0, fadeAt: 0 },
      stance: { is: 'open', at: null, why: '' }, told: { joke: null, outright: null }, minor: { at, from: 'said', quote: "I'm 16" } };
    writeFileSync(path.join(sc.data, 'people.json'), JSON.stringify({ version: 1, rev: 0, here: { id: 'owner', since: Date.now(), at: Date.now(), how: 'phone', minor: true, session: 0 },
      around: { talkByHour: Array(24).fill(0), faceByHour: Array(24).fill(0), since: null }, chip: { on: false, id: null, at: null }, people: { owner } }));
  };
  const srv = await startServer('look_minor', { ...layered, seed }); servers.push(srv);
  const brain = new MockBrain([{ text: '<think>off.</think><do>dress: off choker</do><wait>900</wait>' }], { fallback: QUIET });
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams[0], { what: 'his first bracket' });
  await T.page.waitForFunction(() => !window.__taylor.mind.busy, null, { timeout: 20000 });
  assert.equal(await T.page.evaluate(() => window.__taylor.look.view().hold), true);
  await new Promise(r => setTimeout(r, 14000));       // longer than the choker would take
  const L = await look(srv);
  assert.ok(!L.state || (!L.state.doing && JSON.stringify(L.state.worn.neck).includes('choker_plain')), 'still on');
  assert.deepEqual(L.log, []);
  const d = await drawn(T.page);
  for (const n of M.items.choker_plain.parts) assert.ok(d.parts.includes(n), 'drawn: ' + n);
  // a page that tries anyway is refused
  const s0 = initial();
  const r = await srv.api('/api/appearance', { rev: L.state ? L.state.rev : s0.rev, state: withChange(L.state || s0, { op: 'off', id: 'choker_plain' }) });
  assert.equal(r.status, 409);
  assert.equal(r.data.error, 'hold');
  assert.deepEqual(T.errors, []);
  await T.context.close();
});

// his own set (rig/rig.json as it ships): the choker's shadow is a slot there, and the choker still goes back on
test('his own set: the choker comes off, then he puts it back on; the dress line offers it back; the picture follows', { skip, timeout: 180000 }, async () => {
  const HIS = JSON.parse(readFileSync(path.join(LIVE, 'rig/rig.json'), 'utf8')).layers;
  if (!HIS) return;
  const srv = await startServer('look_back_on'); servers.push(srv);
  const brain = new MockBrain([{ text: '<think>off.</think><do>dress: off choker</do><wait>900</wait>' },
    { text: '<think>back on.</think><do>dress: on choker</do><wait>900</wait>' }], { fallback: QUIET });
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams[0], { what: 'his first bracket' });
  const off = await until(async () => { const L = await look(srv); return L.state && !L.state.doing && L.log.length === 1 ? L : null; }, { timeout: 60000, every: 250, what: 'the choker off' });
  assert.deepEqual(off.state.worn.neck, []);
  await until(async () => { const x = await drawn(T.page); return x.composed && !x.parts.includes('choker') ? x : null; }, { what: 'drawn without it' });
  await T.page.waitForFunction(() => !window.__taylor.mind.busy, null, { timeout: 20000 });
  const n0 = brain.streams.length;
  await T.page.evaluate(() => { window.__taylor.mind.turn('[Nothing needs you right now.]', { kind: 'spont' }); });
  const r1 = await until(() => brain.streams[n0], { what: 'the next bracket' });
  assert.match(r1.system, /What goes on: choker\./, 'offered back');
  const on = await until(async () => { const L = await look(srv); return L.state && !L.state.doing && L.log.length === 2 ? L : null; }, { timeout: 60000, every: 250, what: 'the choker back on' });
  assert.deepEqual(on.state.worn.neck, ['choker_plain']);
  assert.deepEqual(on.log.map(e => [e.end, e.done]), [['done', ['off:choker_plain']], ['done', ['on:choker_plain']]]);
  const d = await until(async () => { const x = await drawn(T.page); return x.composed && x.parts.includes('choker') ? x : null; }, { what: 'drawn with it' });
  assert.ok(!d.parts.includes('skin_neck_under'));
  const pic = await onScreen(T.page);
  assert.ok(pic.sd > 20 && !pic.bad.length, JSON.stringify(pic));
  assert.deepEqual(T.errors, []);
  await T.context.close();
});
