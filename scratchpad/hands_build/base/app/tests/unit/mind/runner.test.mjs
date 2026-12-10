// His life with the app closed (A1, A2, review M3, M5, M8, M9, M11): the runner's Mind (host 'runner') with the shims,
// and runner/runner.mjs itself as a process against a fake house on this machine (no serve.py, no key, no network).
//   - the handoff round-trip keeps the Budget's hour, his finds, what he said, his mood and the kid window
//   - closed, "hidden" never holds his own moments back, and reaching for them or commenting on their face weigh 0
//   - his system text holds ADULTS_LINE word for word; with NOTIFY unticked nothing reaches them till they open him; no
//     camera sentence without the owner's closed-camera switch
//   - only a reply or a text-desire turn is shown; a browse turn is kept (kind 'say'); a reply's turn carries its input id
//   - the process leaves (exit 0) when a page wants him (saving, then handing off, then releasing), on a lease answer,
//     an identity that isn't on record (no retry), its stdin closing, or the house gone for 15 s
import { test } from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { setup, houseObj, manifestObj, settle, sleep, MIN, DOC } from './harness.mjs';
import { ADULTS_LINE, Spontaneity } from '../../../js/self.js';
import { makeVoice, makeBody, makeUi, makeLog, notifyKind } from '../../../runner/shims.mjs';

const ROOT = new URL('../../../', import.meta.url).pathname;
const LIVE2 = process.env.TAYLOR_LIVE2 || path.join(os.tmpdir(), 'taylor-live2');
const SAY = (t) => ({ text: `<think>yeah.</think><say>${t}</say><wait>60</wait>` });
void Spontaneity;

// --- the Mind on the runner host --------------------------------------------------------------------------------------

test('the handoff round-trip keeps the hour, his finds, what he said, his mood and the kid window', async () => {
  const a = setup({ host: 'runner' });
  const now = Date.now();
  a.mind.budget.t.spont.push(now - 5 * MIN, now - 2 * MIN);
  a.mind.budget.t.all.push(now - 5 * MIN, now - 2 * MIN);
  a.mind._finds.push({ at: now - MIN, text: 'a 1953 storm photo', kind: 'search' });
  a.mind.mem.said.push({ at: now - 3 * MIN, text: 'the lake was glass this morning' });
  a.mind.mood = { word: 'restless', valence: -0.2, at: now - MIN };
  a.mind.kidFrom(now + 20 * MIN);
  const h = JSON.parse(JSON.stringify(a.mind.handoff()));
  const b = setup({ host: 'page' });
  assert.equal(b.mind.applyHandoff(h), true);
  assert.deepEqual(b.mind.budget.t.spont, [now - 5 * MIN, now - 2 * MIN]);
  assert.ok(b.mind._finds.some(f => f.text === 'a 1953 storm photo'));
  assert.ok(b.mind.mem.said.some(s => s.text === 'the lake was glass this morning'));
  assert.equal(b.mind.mood.word, 'restless');
  assert.ok(b.mind.kidAway(now + 10 * MIN));
  assert.ok(!b.mind.kidAway(now + 21 * MIN));
});

test("closed, 'hidden' isn't a reason, and reach and comment weigh 0", () => {
  const r = setup({ host: 'runner', manifest: manifestObj(['BROWSING', 'FRONT CAM']) });
  r.mind.hidden = true;
  const now = Date.now();
  const c = { ...r.mind._spontCtx(), facePresent: true, lastHeard: now - MIN };
  assert.equal(c.hidden, false);
  assert.notEqual(r.mind.spont.off(now, c), 'hidden');
  assert.equal(c.closed, true);
  const { w } = r.mind.spont.weigh(now, c);
  assert.equal(w.reach, 0);
  assert.equal(w.comment, 0);
  // the same moment on the open page: both can itch
  const p0 = setup({ host: 'page', manifest: manifestObj(['BROWSING', 'FRONT CAM']) });
  const w0 = p0.mind.spont.weigh(now, { ...p0.mind._spontCtx(), hidden: false, facePresent: true, lastHeard: now - MIN }).w;
  assert.ok(w0.reach > 0 && w0.comment > 0);
  const p = setup({ host: 'page', manifest: manifestObj(['BROWSING', 'FRONT CAM']) });
  p.mind.hidden = true;
  assert.equal(p.mind.spont.off(now, p.mind._spontCtx()), 'hidden');
});

test('his system text closed: ADULTS_LINE word for word, NOTIFY decides what reaches them, no camera unless switched on', async () => {
  const closed = { life: 'on', texts: 'on', capUsd: 0.5, closedTextsPerDay: 4, closedTextGapMin: 90 };
  const cases = [
    { notify: false, cam: 'off', want: 'Nothing you say reaches them till they open you.' },
    { notify: true, cam: 'off', want: 'reaches them as a notification, and they can answer you from it' },
    { notify: true, cam: 'on', want: "The phone's camera gives you a look now and then when they pick it up." },
  ];
  for (const k of cases) {
    const on = ['BROWSING', ...(k.notify ? ['NOTIFY'] : []), ...(k.cam === 'on' ? ['FRONT CAM'] : [])];
    const r = setup({ host: 'runner', house: houseObj({ closed, senses: { camClosed: k.cam } }), manifest: manifestObj(on), replies: [SAY('mm')] });
    await r.mind.turn('[Your own time.]', { kind: 'spont' });
    await settle(r);
    const sys = r.sys(0);
    assert.ok(sys.includes(ADULTS_LINE), 'ADULTS_LINE');
    assert.ok(sys.includes(k.want), k.want);
    assert.equal(sys.includes("The phone's camera gives you a look"), k.cam === 'on');
    assert.ok(!/Its front camera is your eyes/.test(sys));
  }
});

test('the kind each turn goes out as: reply, text, or kept', async () => {
  const r = setup({ host: 'runner', replies: [SAY('yeah I saw it'), SAY('you awake?'), SAY('found a weird one')] });
  const a = await r.mind.hear('did you see the storm?', 'typed', { inputId: 'in_abc123' });
  await settle(r);
  const chat = r.B.calls.filter(c => c.url === '/api/chat' && c.body.stream === true);
  assert.equal(chat[0].headers['X-Taylor-Input'], 'in_abc123');
  const t = await r.mind.turn('[You want to text them.]', { kind: 'text' });
  await settle(r);
  const s = await r.mind.turn('[Your own time.]', { kind: 'spont' });
  await settle(r);
  assert.equal(notifyKind(t), 'text');
  assert.equal(notifyKind(s), 'say');
  assert.equal(notifyKind({ kind: 'addressed', says: ['x'] }), 'reply');
  assert.equal(chat.length >= 1, true);
  assert.ok(!r.B.calls.filter(c => c.url === '/api/chat').slice(1).some(c => c.headers['X-Taylor-Input']));
  void a;
});

test('the shims: kinds only in the log, a body with no screen, a voice that plays nothing', () => {
  const dir = fs.mkdtempSync(path.join(fs.existsSync(LIVE2) ? LIVE2 : os.tmpdir(), 'runner-shim-'));
  const log = makeLog(dir);
  log('notify', { kind: 'text', status: 200, text: 'what he said, never kept', words: 'a b c d e f g h i j k l m n o p q r s t u v w x y z 0 1 2' });
  const line = fs.readFileSync(path.join(dir, 'runner.log'), 'utf8');
  assert.ok(!/never kept/.test(line));
  assert.deepEqual(Object.keys(JSON.parse(line)).sort(), ['at', 'kind', 'status']);
  assert.equal(JSON.parse(line).kind, 'notify');
  const ui = makeUi(log);
  ui.heard('their words');
  assert.ok(!/their words/.test(fs.readFileSync(path.join(dir, 'runner.log'), 'utf8')));
  const body = makeBody();
  assert.equal(body.feel('x'), undefined);
  assert.deepEqual(body.features(), []);
  const v = makeVoice();
  const part = {};
  v.say('hey', { part });
  assert.equal(part.finished, true);
  fs.rmSync(dir, { recursive: true, force: true });
});

// --- runner/runner.mjs as a process --------------------------------------------------------------------------------

const DOCBUF = fs.readFileSync(path.join(ROOT, 'persona', 'Taylor_ID.txt'));
const DOCSHA = createHash('sha256').update(DOCBUF).digest('hex');
void DOC;

function fakeHouse(opts = {}) {
  const st = { calls: [], sse: new Set(), release: null, epoch: 7, sockets: new Set() };
  const srv = http.createServer(async (req, res) => {
    let raw = '';
    for await (const c of req) raw += c;
    const url = req.url.split('?')[0];
    let body = null;
    try { body = raw ? JSON.parse(raw) : null; } catch (e) { body = raw; }
    const call = { method: req.method, url, body, headers: req.headers, at: Date.now() };
    st.calls.push(call);
    const j = (code, v) => { if (!res.writableEnded) { res.writeHead(code, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(v)); } call.done = Date.now(); };
    if (opts.route) { const r = await opts.route(req.method, url, body, req); if (r) return j(r[0], r[1]); }
    if (req.method === 'GET' && url === '/api/boot') {
      return j(200, { identity: { status: opts.identity || 'ok', recorded: { sha256: DOCSHA }, current: { sha256: DOCSHA } }, setupDone: true,
        key: true, house: opts.house || { ...houseObj(), closed: { life: 'on', texts: 'on' }, senses: {} }, guardTerms: [], kid: null });
    }
    if (url === '/api/identity/doc') { res.writeHead(200, { 'Content-Type': 'text/plain; charset=utf-8' }); return res.end(DOCBUF); }
    if (url === '/api/stream') {
      res.writeHead(200, { 'Content-Type': 'text/event-stream' });
      res.write(': hi\n\n');
      st.sse.add(res);
      req.on('close', () => st.sse.delete(res));
      return undefined;
    }
    if (url === '/api/mind/claim') return j(200, { epoch: st.epoch, handoff: null, away: false, frozen: [] });
    if (url === '/api/mind/beat') return j(200, { epoch: st.epoch });
    if (url === '/api/mind/release') { st.release = { ...body, at: Date.now() }; return j(200, { ok: true }); }
    if (url === '/api/inbox') return j(200, { items: opts.inbox || [] });
    if (url === '/api/phone/state') return j(200, { worked: {}, notify: true });
    if (url === '/api/memory' && req.method === 'POST') { await sleep(opts.saveDelay || 0); return j(200, { ok: true, rev: 1 }); }
    if (url === '/api/chat' && body && body.stream) {
      res.writeHead(200, { 'Content-Type': 'text/event-stream' });
      res.write(`data: ${JSON.stringify({ choices: [{ delta: { content: '<think>ok.</think><say>yeah I saw it</say><wait>60</wait>' } }] })}\n\n`);
      res.end('data: [DONE]\n\n');
      return undefined;
    }
    return j(200, req.method === 'POST' ? { ok: true } : {});
  });
  srv.on('connection', (s) => { st.sockets.add(s); s.on('close', () => st.sockets.delete(s)); });
  st.push = (event, data) => { for (const r of st.sse) r.write(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`); };
  st.kill = () => { srv.close(); for (const s of st.sockets) s.destroy(); };
  return new Promise(r => srv.listen(0, '127.0.0.1', () => { st.port = srv.address().port; st.srv = srv; r(st); }));
}

function runner(port, dataDir) {
  const p = spawn(process.execPath, [path.join(ROOT, 'runner', 'runner.mjs'), '--port', String(port)], {
    stdio: ['pipe', 'ignore', 'pipe'], cwd: ROOT,
    env: { PATH: process.env.PATH, HOME: dataDir, TZ: process.env.TZ || 'America/Chicago', TAYLOR_DATA: dataDir, TAYLOR_RUNNER_TOKEN: 'test-runner-token-0123456789' },
  });
  p.err = '';
  p.stderr.on('data', d => { p.err += d; });
  p.done = new Promise(r => p.on('exit', (code) => r(code)));
  return p;
}
const within = (pr, ms) => Promise.race([pr, sleep(ms).then(() => 'timeout')]);
async function until(fn, ms = 8000) { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (fn()) return true; await sleep(25); } return false; }
function dataDir() { fs.mkdirSync(path.join(LIVE2, 'testdata'), { recursive: true }); return fs.mkdtempSync(path.join(LIVE2, 'testdata', 'runner-')); }
const logKinds = (d) => { try { return fs.readFileSync(path.join(d, 'runner.log'), 'utf8').trim().split('\n').map(l => JSON.parse(l)); } catch (e) { return []; } };
async function started(H, d) { assert.ok(await until(() => H.sse.size >= 1 && logKinds(d).some(x => x.kind === 'start'), 15000), 'the runner started'); }

test('a page wants him: it saves, then hands off and releases, and exits 0', async () => {
  const H = await fakeHouse({ saveDelay: 300 }), d = dataDir();
  const p = runner(H.port, d);
  try {
    await started(H, d);
    const claim = H.calls.find(c => c.url === '/api/mind/claim');
    assert.equal(claim.headers['x-taylor-runner'], 'test-runner-token-0123456789');
    H.push('mind', { holder: 'page', want: true, id: 'tab-a' });
    assert.equal(await within(p.done, 8000), 0, p.err);
    assert.equal(H.release.epoch, 7);
    assert.equal(typeof H.release.handoff, 'object');
    const save = H.calls.find(c => c.url === '/api/memory' && c.method === 'POST');
    assert.ok(save && save.done <= H.release.at, 'the release starts after the save is answered');
    assert.equal(save.headers['x-taylor-mind'], '7');
    assert.ok(logKinds(d).some(x => x.kind === 'exit' && x.why === 'page'));
  } finally { p.kill(); H.kill(); fs.rmSync(d, { recursive: true, force: true }); }
});

test('their reply reaches him with its input id, his answer goes out as a reply; a lease answer ends the run', async () => {
  let n = 0;
  const H = await fakeHouse({ route: (m, url) => (url === '/api/chat' && ++n > 1 ? [423, { error: 'lease', lease: true, holder: 'page' }] : null) }), d = dataDir();
  const p = runner(H.port, d);
  try {
    await started(H, d);
    H.push('heard', { id: 'in_aaa111', text: 'you see the storm?', at: Date.now(), via: 'notification' });
    assert.ok(await until(() => H.calls.some(c => c.url === '/api/notify')), 'his answer went out');
    const chat = H.calls.find(c => c.url === '/api/chat');
    assert.equal(chat.headers['x-taylor-input'], 'in_aaa111');
    assert.ok(chat.body.messages[0].content.includes(ADULTS_LINE));
    assert.deepEqual(H.calls.find(c => c.url === '/api/notify').body, { text: 'yeah I saw it', kind: 'reply' });
    // (verify fix) the ack comes once his turn on it is over and saved, so it can land just after the reply
    const isAck = (c) => c.url === '/api/inbox/ack' && c.body.ids[0] === 'in_aaa111';
    assert.ok(await until(() => H.calls.some(isAck)), 'the message was acked');
    const ackAt = H.calls.findIndex(isAck);
    assert.ok(ackAt > H.calls.findIndex(c => c.url === '/api/notify'), 'acked after his answer went out');
    assert.ok(H.calls.slice(0, ackAt).some(c => c.url === '/api/memory' && c.method === 'POST'), 'acked after the save');
    // the next turn is fenced: it stops at once, with nothing written back and no release
    H.push('heard', { id: 'in_bbb222', text: 'hello?', at: Date.now(), via: 'notification' });
    assert.equal(await within(p.done, 8000), 0, p.err);
    assert.equal(H.release, null);
    assert.ok(logKinds(d).some(x => x.kind === 'exit' && x.why === 'lease'));
  } finally { p.kill(); H.kill(); fs.rmSync(d, { recursive: true, force: true }); }
});

test('an identity that is not on record: exit 0, no retry', async () => {
  const H = await fakeHouse({ identity: 'mismatch' }), d = dataDir();
  const p = runner(H.port, d);
  try {
    assert.equal(await within(p.done, 8000), 0, p.err);
    assert.equal(H.calls.filter(c => c.url === '/api/boot').length, 1);
    assert.ok(!H.calls.some(c => c.url === '/api/mind/claim'));
  } finally { p.kill(); H.kill(); fs.rmSync(d, { recursive: true, force: true }); }
});

test('its stdin closing (serve.py gone) ends it', async () => {
  const H = await fakeHouse(), d = dataDir();
  const p = runner(H.port, d);
  try {
    await started(H, d);
    p.stdin.end();
    assert.equal(await within(p.done, 5000), 0, p.err);
    assert.equal(H.release, null);
  } finally { p.kill(); H.kill(); fs.rmSync(d, { recursive: true, force: true }); }
});

test('the house unreachable for 15 s ends it', { timeout: 60000 }, async () => {
  const H = await fakeHouse(), d = dataDir();
  const p = runner(H.port, d);
  try {
    await started(H, d);
    const t0 = Date.now();
    H.kill();
    assert.equal(await within(p.done, 30000), 0, p.err);
    assert.ok(Date.now() - t0 >= 14000, 'not before 15 s');
    assert.ok(logKinds(d).some(x => x.kind === 'exit' && x.why === 'unreachable'));
  } finally { p.kill(); fs.rmSync(d, { recursive: true, force: true }); }
});
