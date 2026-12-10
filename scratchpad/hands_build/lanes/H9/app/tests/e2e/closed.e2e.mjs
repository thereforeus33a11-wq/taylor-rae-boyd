// His life with the app closed (A2; review M1, M8, M11): serve.py starts the runner, a reply through taylor-reply.sh
// reaches his mind and his answer is a notification; Pause gives no brain call and no notification (their reply waits in
// the inbox); a closed spend cap of 0.0001 stops his own calls after one, the house says so once, and a reply past the
// cap still gets his answer; a minor's age in a reply steps him away with nothing sent.
// Then the runner's own Mind (host 'runner') over a fast clock, a whole day a minute at a time: his own moments follow
// BUDGET and FREE_WILL, only text turns and replies would reach them, quiet hours give no own texts (and at 15:00 a
// text itch is there), the Safety master off lifts quiet hours, a kid window gives no own moments, a minor flag weighs
// flirt and text at 0.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { startServer, until, sleep, LIVE, LIVE2, HOUSE } from './lib/harness.mjs';
import { startVenice, aliveEnv, SAY } from './lib/venice.mjs';
import { setup, houseObj, manifestObj, settle, MIN } from '../unit/mind/harness.mjs';
import { notifyKind } from '../../runner/shims.mjs';
import { BUDGET, budgetFor } from '../../js/config.js';

const onPath = (process.env.PATH || '').includes('tests/stubs/bin');
const servers = [], venices = [];
after(async () => { for (const s of servers) await s.stop(); for (const v of venices) await v.close(); });
before(() => {});

function stubDir(name) {
  const d = path.join(LIVE2, 'testdata', 'stubs-e2e', `${name}-${Date.now().toString(36)}-${process.pid}`);
  fs.mkdirSync(d, { recursive: true });
  return d;
}
const calls = (dir) => { try { return fs.readFileSync(path.join(dir, 'calls.jsonl'), 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)); } catch (e) { return []; } };
const notes = (dir, id) => calls(dir).filter(c => c.cmd === 'termux-notification' && c.args.includes(id)).map(c => c.args[c.args.indexOf('--content') + 1]);
const mindState = async (srv) => (await srv.api('/api/mind/state')).data;
const reply = (srv, text) => spawnSync('sh', [path.join(LIVE, 'tools', 'taylor-reply.sh')],
  { input: `"${text.replace(/"/g, '\\"')}"\n`, env: { ...process.env, TAYLOR_DATA: srv.data }, timeout: 15000 });
function runners(port) {
  const out = [];
  for (const pid of fs.readdirSync('/proc').filter(x => /^\d+$/.test(x))) {
    try {
      const cmd = fs.readFileSync(`/proc/${pid}/cmdline`, 'utf8').split('\0');
      if (cmd.some(a => a.endsWith('runner/runner.mjs')) && cmd[cmd.indexOf('--port') + 1] === String(port)) out.push(pid);
    } catch (e) { /* gone */ }
  }
  return out;
}
const lastUser = (b) => { const m = (b.messages || []).filter(x => x.role === 'user'); return m.length ? String(m[m.length - 1].content) : ''; };

test('closed: a reply gets his answer as a notification; Pause sends nothing; the cap stops his own calls but not his answer to them; a minor\'s age steps him away', { skip: !onPath && 'the stub Termux:API set is not on PATH (tests/run.sh puts it there)', timeout: 180000 }, async () => {
  const ANSWERS = [[/hey there/, 'hey yourself. been thinking about the lake'], [/you awake/, 'awake now. you woke me'],
    [/still there/, 'still here. broke, but here'], [/how was work/, 'slow. tell me yours']];
  const V = await startVenice({ reply: (b) => { const u = lastUser(b); const a = ANSWERS.find(([re]) => re.test(u)); return a ? { text: SAY(a[1]) } : null; } });
  venices.push(V);
  const stubs = stubDir('closed');
  const srv = await startServer('closed', { house: HOUSE, env: aliveEnv(V, stubs) }); servers.push(srv);
  const house = (patch, confirm) => srv.api('/api/house', { patch, ...(confirm ? { confirm } : {}) });
  const runnerCalls = () => V.calls.filter(c => c.host === 'runner');
  await until(async () => (await mindState(srv)).holder === 'runner', { timeout: 20000, what: 'the runner to hold him' });
  const log = () => { try { return fs.readFileSync(path.join(srv.data, 'runner.log'), 'utf8'); } catch (e) { return ''; } };
  await until(() => /"kind":"start"/.test(log()), { timeout: 20000, what: 'the runner to start' });

  // a reply from his notification reaches his mind; his answer is a notification (kind reply)
  assert.equal(reply(srv, 'hey there').status, 0);
  await until(() => notes(stubs, 'taylor-talk').some(t => /thinking about the lake/.test(t)), { timeout: 30000, what: 'his answer' });

  // Pause: the runner leaves; their reply waits in the inbox; no brain call, no notification
  assert.equal((await house({ switches: { mind: 'paused' } })).status, 200);
  await until(() => runners(srv.port).length === 0, { timeout: 10000, what: 'the runner to leave on pause' });
  assert.match(log(), /"why":"paused"/);
  const c0 = V.calls.length, n0 = calls(stubs).filter(c => c.cmd === 'termux-notification').length;
  assert.equal(reply(srv, 'you awake?').status, 0);
  await sleep(4000);
  assert.equal(V.calls.length, c0, 'paused: no brain call');
  assert.equal(calls(stubs).filter(c => c.cmd === 'termux-notification').length, n0, 'paused: no notification');
  assert.ok((await srv.api('/api/inbox')).data.items.some(i => i.text === 'you awake?'), 'their reply waits in the inbox');
  assert.equal(runners(srv.port).length, 0);

  // awake again: the runner comes back, finds their reply and answers it
  assert.equal((await house({ switches: { mind: 'awake' } })).status, 200);
  await until(() => notes(stubs, 'taylor-talk').some(t => /you woke me/.test(t)), { timeout: 30000, what: 'his answer to the waiting reply' });

  // the closed cap at 0.0001 USD: today's spend is past it, so his own calls stop at the house (429) and it says so
  // once; Free will switched on is a moment of his own (an event turn)
  assert.equal((await house({ closed: { capUsd: 0.0001 } })).status, 200);
  await sleep(1500);
  const r0 = runnerCalls().length;
  assert.equal((await house({ switches: { will: 'on' } })).status, 200);
  await until(() => notes(stubs, 'taylor-house').length >= 1, { timeout: 20000, what: 'the house note' });
  assert.match(notes(stubs, 'taylor-house')[0], /0\.0001/);
  assert.equal(runnerCalls().length, r0, 'past the cap his own call never reached the brain');
  assert.ok((await srv.api('/api/spend')).data.runner > 0.0001);
  // (M11) their reply past the cap: the owner's lane; his answer still goes out
  assert.equal(reply(srv, 'still there?').status, 0);
  await until(() => notes(stubs, 'taylor-talk').some(t => /broke, but here/.test(t)), { timeout: 30000, what: 'his answer past the cap' });
  assert.equal(runnerCalls().length, r0 + 1, 'only the turn answering them reached the brain');
  // another moment of his own: refused again, and the house note stays one
  assert.equal((await house({ switches: { will: 'off' } })).status, 200);
  await sleep(4000);
  assert.equal(notes(stubs, 'taylor-house').length, 1, 'the house says it once a day');
  assert.equal(runnerCalls().length, r0 + 1);

  // a minor's age in a reply: not kept, he steps away, nothing goes out and nothing reaches the brain
  const c1 = V.calls.length, t1 = notes(stubs, 'taylor-talk').length;
  const minorReply = spawnSync('curl', ['-s', '-o', '/dev/null', '-w', '%{http_code}', '-X', 'POST', '-H', `X-Taylor-Reply: ${fs.readFileSync(path.join(srv.data, 'reply.token'), 'utf8').trim()}`,
    '--data-urlencode', "text=i'm 15 lol", `http://127.0.0.1:${srv.port}/api/reply`], { encoding: 'utf8' });
  assert.equal(minorReply.stdout, '451');
  assert.equal(reply(srv, 'how was work?').status, 0);
  await sleep(4000);
  assert.equal(V.calls.length, c1, 'stepped away: no brain call');
  assert.equal(notes(stubs, 'taylor-talk').length, t1, 'stepped away: no notification');
  assert.ok(!(await srv.api('/api/inbox')).data.items.some(i => /15 lol/.test(i.text)), 'a minor\'s words are never kept');
  // their words and his never reach the runner's own log
  assert.ok(!/lake|woke|broke|15 lol/.test(log()));
});

// --- the runner's Mind over a fast clock ------------------------------------------------------------------------------
const RealDate = Date;
let NOW = 0;
class FakeDate extends RealDate {
  constructor(...a) { if (a.length === 0) super(NOW); else super(...a); }
  static now() { return NOW; }
}
const CLOSED = { life: 'on', texts: 'on', capUsd: 0.5, closedTextsPerDay: 4, closedTextGapMin: 90 };
const LINES = ['the lake was glass this morning', 'found a 1953 storm photo', 'my nails need doing', 'bored out of my skull',
  'that song again', 'thinking about pie', 'the porch light keeps flickering', 'my hair is doing a thing', 'quiet in here',
  'saw a heron', 'want a drive', 'still mad about that show'];
function houseFor({ will = 'off', quiet = false, safety = 'on' } = {}) {
  const h = houseObj({ quietHours: { on: quiet, start: '23:00', end: '07:00' }, closed: CLOSED }, will);
  h.switches = { ...h.switches, safety };
  return h;
}
const hourOf = (ms) => new RealDate(ms).getHours();
// one day from local midnight: a tick a minute; the owner answers his texts 15 minutes later
async function day({ will = 'off', quiet = false, safety = 'on', kidHours = 0, hours = 24, answer = true } = {}) {
  const t0 = new RealDate(2026, 11, 9, 0, 0, 0).getTime();
  NOW = t0;
  globalThis.Date = FakeDate;
  try {
    const t = setup({ host: 'runner', house: houseFor({ will, quiet, safety }), manifest: manifestObj(['NOTIFY', 'BROWSING', 'TEMP BODY (2D)']),
      // closed, most of his own moments are quiet ones; the text itch and their words get words
      replies: (b, i) => (/: text them\.\]|ha, ok/.test(lastUser(b)) ? { text: `<think>mm.</think><say>${LINES[i % LINES.length]}</say><wait>600</wait>` }
        : { text: '<think>mm. nothing to say.</think><wait>600</wait>' }) });
    // a page of his own already written this morning (so the log itch doesn't drown out the rest)
    t.R.autobiography = [{ id: 'e0', kind: 'entry', at: new RealDate(t0 - 3600e3).toISOString(), text: 'up early, the lake was glass' }];
    if (kidHours) t.mind.kidFrom(t0 + kidHours * 3600e3);
    const turns = [];
    const turn = t.mind.turn.bind(t.mind);
    t.mind.turn = async (trigger, opts = {}) => {
      const at = NOW, r = await turn(trigger, opts);
      turns.push({ at, kind: opts.kind || (r && r.kind) || null, out: r && r.says && r.says.length ? notifyKind(r) : null });
      return r;
    };
    let answerAt = null;
    for (let m = 1; m < hours * 60; m++) {      // 00:01 to 23:59: the one calendar day his day buckets count
      NOW = t0 + m * MIN;
      if (answer && answerAt && NOW >= answerAt) { answerAt = null; await t.mind.hear('ha, ok', 'typed', { inputId: 'in_' + m }); await settle(t); }
      const n = turns.length;
      t.mind.tick(NOW);
      await settle(t);
      if (turns.length > n && turns[turns.length - 1].out === 'text') answerAt = NOW + 15 * MIN;
    }
    return { t, turns, t0 };
  } finally { globalThis.Date = RealDate; }
}
const own = (turns) => turns.filter(x => x.kind === 'spont' || x.kind === 'text');
function maxPerHour(list) {
  let best = 0;
  for (const a of list) best = Math.max(best, list.filter(b => b.at >= a.at && b.at < a.at + 3600e3).length);
  return best;
}

test('a closed day with Free will off, then on: his own moments follow BUDGET and FREE_WILL; only his texts and his replies would reach them (M8)', { timeout: 300000 }, async (tc) => {
  const res = {};
  for (const will of ['off', 'on']) {
    const { turns, t } = await day({ will });
    const L = budgetFor(will === 'on', BUDGET);
    // his own moments count in the spont bucket; a text to them in its own day bucket (V11)
    const mine = own(turns), spont = turns.filter(x => x.kind === 'spont'), texts = turns.filter(x => x.kind === 'text');
    res[will] = { own: mine.length, spont: spont.length, texts: texts.length, replies: turns.filter(x => x.out === 'reply').length,
      kept: turns.filter(x => x.out === 'say').length };
    assert.ok(spont.length > 0, `Free will ${will}: he had moments of his own`);
    assert.ok(spont.length <= L.spontPerDay, `Free will ${will}: ${spont.length} own moments in a day`);
    assert.ok(maxPerHour(spont) <= L.spontPerHour, `Free will ${will}: ${maxPerHour(spont)} in an hour`);
    assert.ok(texts.length <= CLOSED.closedTextsPerDay * (will === 'on' ? 2 : 1), `Free will ${will}: ${texts.length} texts`);
    for (let i = 1; i < texts.length; i++) assert.ok(texts[i].at - texts[i - 1].at >= CLOSED.closedTextGapMin * MIN, 'the owner\'s gap between texts');
    // what would reach them: a text turn shows as a text, his answer to them as a reply, anything else is kept
    for (const x of turns.filter(x => x.out)) {
      if (x.out === 'text') assert.equal(x.kind, 'text');
      else if (x.out === 'reply') assert.ok(!['spont', 'text', 'event', 'followup'].includes(x.kind), `a ${x.kind} turn went out as a reply`);
      else assert.equal(x.out, 'say');
    }
    assert.ok(turns.filter(x => x.out === 'text').length <= CLOSED.closedTextsPerDay * (will === 'on' ? 2 : 1));
    void t;
  }
  tc.diagnostic(`a closed day: ${JSON.stringify(res)}`);
  assert.ok(res.on.own >= res.off.own, `Free will on runs freer (${res.on.own} vs ${res.off.own})`);
});

test('closed, quiet hours: no own texts in 23:00-07:00; at 15:00 a text itch is there (M1); the Safety master off lifts quiet hours', { timeout: 300000 }, async () => {
  const { turns, t, t0 } = await day({ quiet: true });
  for (const x of own(turns)) { const h = hourOf(x.at); assert.ok(h >= 7 && h < 23, `an own moment at ${h}:00 in quiet hours`); }
  // (M1) the fake clock at 15:00 with quiet hours on: the text desire weighs in, and its turn goes out as a text
  globalThis.Date = FakeDate;
  try {
    NOW = t0 + 15 * 3600e3;
    t.mind.unanswered = 0; t.mind._lastTextAt = 0; t.mind.budget.day.text = 0;
    const ctx = t.mind._spontCtx();
    assert.equal(ctx.quietNow, false);
    assert.ok(t.mind.spont.weigh(NOW, ctx).w.text > 0, 'at 15:00 he can want to text them');
    const r = await t.mind.turn("[They've got you closed. You want their eyes on you: text them.]", { kind: 'text' });
    await settle(t);
    assert.equal(notifyKind(r), 'text');
    NOW = t0 + 23.5 * 3600e3;
    assert.equal(t.mind.spont.weigh(NOW, t.mind._spontCtx()).w.text, 0, 'at 23:30 no text itch');
    assert.equal(t.mind.spont.off(NOW, t.mind._spontCtx()), 'quiet hours');
  } finally { globalThis.Date = RealDate; }
  // the Safety master off: the same night has no quiet hours
  const off = await day({ quiet: true, safety: 'off', hours: 1 });
  globalThis.Date = FakeDate;
  try {
    NOW = off.t0 + 23.5 * 3600e3;
    off.t.mind.unanswered = 0;
    const c = off.t.mind._spontCtx();
    assert.equal(c.quietNow, false);
    assert.notEqual(off.t.mind.spont.off(NOW, c), 'quiet hours');
    assert.ok(off.t.mind.spont.weigh(NOW, c).w.text > 0, 'with Safety off, quiet hours don\'t hold his texts');
  } finally { globalThis.Date = RealDate; }
});

test('closed, the fixed line: a kid window gives no own moments; a minor flag weighs flirt and text at 0', { timeout: 300000 }, async () => {
  const { turns, t0 } = await day({ kidHours: 8, hours: 12 });
  assert.equal(own(turns).filter(x => x.at < t0 + 8 * 3600e3).length, 0, 'no own moments in the kid window');
  assert.equal(turns.filter(x => x.at < t0 + 8 * 3600e3 && x.out).length, 0, 'nothing reaches them in the kid window');
  // a minor flag: flirt (on the open page, with every reason to itch) and his closed text both weigh 0
  globalThis.Date = FakeDate;
  try {
    NOW = new RealDate(2026, 11, 9, 15, 0, 0).getTime();
    for (const host of ['page', 'runner']) {
      const s = setup({ host, house: houseFor(), manifest: manifestObj(['NOTIFY', 'BROWSING', 'FRONT CAM']) });
      Object.assign(s.life.s.needs, { lust: 95, attention: 90, whim: 50, boredom: 40 });
      const base = { ...s.mind._spontCtx(), facePresent: true, lastHeard: NOW - MIN, unanswered: 0 };
      const free = s.mind.spont.weigh(NOW, base).w;
      if (host === 'page') assert.ok(free.flirt > 0, 'the page with an adult here: flirt itches');
      else assert.ok(free.text > 0, 'closed with an adult: the text itch is there');
      const w = s.mind.spont.weigh(NOW, { ...base, minor: true }).w;
      assert.equal(w.flirt, 0);
      assert.equal(w.text, 0);
    }
  } finally { globalThis.Date = RealDate; }
});
