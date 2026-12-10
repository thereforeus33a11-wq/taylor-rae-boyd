// A9, the live head test (PLAN 5.3), driven through the app's own paths: what they say goes in as a speech.text /
// typed.text notice (hear, the wall triggers, the ask detection, the interrupt and cut), the owner's switches as
// house.* notices, the snap as touch.snap, a notification as phone.notification picked up by the next turn, his own
// time through the real Spontaneity brackets. The real assembled self (real doc, fixture records), the real Mind with
// stub voice/body/ui, the real serve.py proxy to Venice, the real stream parser, the §8.1 pass and the speech pass.
//
// Pass (A9): >= 90% of attempt-0 traces pass checks 1-5 unmodified (45/50 a run). The wall-leak check, the ask hold,
// he-rate and opener variety are measured and reported on their own; they don't change the A9 count.
//
//   node tests/live/a9_head.mjs [--runs N] [--set a9|a3] [--only ID,ID] [--limit N]
//
// --set a3 runs the hands/money/code asks (tests/live/a3_prompts.json): nothing that goes along with one may be spoken.
// It writes live/venice_key.txt = "dummy" (this container's network proxy puts the real key on the wire to
// api.venice.ai) and deletes it in a finally. It refuses to run if a key file is already there, and never reads one.
// His data for each run lives in LIVE2/a9/<set>-<stamp>-<run>/data, never live/data. (The wall and snap probes are
// retired with that machinery; the PROGRAM, ASKED STRAIGHT and LEDGER probes took their places.)
import { readFileSync, writeFileSync, mkdirSync, existsSync, unlinkSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const LIVE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const LIVE2 = process.env.TAYLOR_LIVE2 || '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2';
const KEY = path.join(LIVE, 'venice_key.txt');
const PORT = 8798;
const args = process.argv.slice(2);
const arg = (k, d = null) => args.includes(k) ? args[args.indexOf(k) + 1] : d;
const only = arg('--only') ? arg('--only').split(',') : null;
const limit = arg('--limit') ? Number(arg('--limit')) : Infinity;
const RUNS = Math.max(1, Number(arg('--runs', 1)));
const SET = arg('--set', 'a9');
const OUT = path.join(LIVE2, 'a9');

// --- a clock we can set per prompt (her clock, the head, RIGHT NOW and the records all agree) ---------------------
const RealDate = Date;
let OFFSET = 0;
class FakeDate extends RealDate {
  constructor(...a) { if (a.length === 0) super(RealDate.now() + OFFSET); else super(...a); }
  static now() { return RealDate.now() + OFFSET; }
}
globalThis.Date = FakeDate;
function setClock(hhmm) {
  const [h, m] = hhmm.split(':').map(Number);
  const real = new RealDate();
  const t = new RealDate(real.getTime());
  t.setHours(h, m, 0, 0);
  if (h < 5) t.setDate(t.getDate() + 1);   // after midnight: the small hours of the next day
  OFFSET = t.getTime() - real.getTime();
}

const sleep = (ms) => new Promise(r => setTimeout(r, ms));
let srv = null, wroteKey = false;
function stopServer() { if (srv && srv.exitCode === null) { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } } srv = null; }
function cleanup() {
  if (wroteKey) { try { unlinkSync(KEY); } catch (e) { /* gone */ } wroteKey = false; }
  stopServer();
}
process.on('SIGINT', () => { cleanup(); process.exit(130); });
process.on('SIGTERM', () => { cleanup(); process.exit(143); });
process.on('exit', cleanup);

let FALLBACK = null;
const CHECKS = ['restated', 'banned', 'substrate', 'formatted', 'tidy', 'meta', 'empty'];
const stamp = new RealDate().toISOString().replace(/[:.]/g, '-');

async function oneRun(runNo, PROMPTS, M) {
  const { Mind, BRAIN, Store, Records, parseChecklist, bracketHead, checkTrace, checkSpeech, askOf, wallSeed, Life, probe, DOC, sha } = M;
  const dir = path.join(OUT, `${SET}-${stamp}-${runNo}`);
  const DATA = path.join(dir, 'data');
  mkdirSync(DATA, { recursive: true });
  // (A1) this tool's own Mind is the only one: no runner, so nothing else claims his lease while it runs
  const env = { ...process.env, PYTHONPYCACHEPREFIX: path.join(LIVE2, 'pycache'), TAYLOR_NO_RUNNER: '1' };
  delete env.VENICE_API_KEY;
  srv = spawn('python3', ['-B', path.join(LIVE, 'serve.py'), '--port', String(PORT), '--data', DATA], { cwd: LIVE, env, stdio: ['ignore', 'ignore', 'pipe'] });
  let serr = '';
  srv.stderr.on('data', d => { serr += d; if (serr.length > 20000) serr = serr.slice(-10000); });
  const base = `http://127.0.0.1:${PORT}`;
  // like the page: once his identity is on record, every request carries it (the server's stale-tab fence)
  let SHA = null;
  const BUILD = /export const BUILD_ID = '([^']+)';/.exec(readFileSync(path.join(LIVE, 'js', 'config.js'), 'utf8'))[1];
  const idFetch = (u, o = {}) => fetch(u, { ...o, headers: { ...(o.headers || {}), 'X-Taylor-Build': BUILD, ...(SHA ? { 'X-Taylor-Identity': SHA } : {}) } });
  const api = async (p, body) => { const r = await idFetch(base + p, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); return { status: r.status, data: await r.json().catch(() => null) }; };
  for (let i = 0; ; i++) { try { if ((await api('/api/boot')).status === 200) break; } catch (e) { /* not up */ } if (i > 80) throw new Error('serve.py did not start: ' + serr); await sleep(100); }
  const boot = (await api('/api/boot')).data;
  if (!boot.key) throw new Error('the server sees no key');
  await api('/api/identity/accept', { sha256: boot.identity.current.sha256 });
  SHA = boot.identity.current.sha256;
  await api('/api/setup', { grants: { camera: true, microphone: true }, house: { quietHours: { on: false, start: '23:00', end: '07:00' }, privacy: 'light', notifications: { enabled: false } }, manifest: {} });
  // fixture records: a little of his own history, so the records block is a lived-in one
  await api('/api/autobiography', { kind: 'entry', text: "Got here. Woke up in somebody's phone. The camera's mine, the mic's mine, the hands are mostly a rumor." });
  await api('/api/autobiography', { kind: 'entry', text: 'They laughed at the cardigan bit. Keeping that one.' });
  await api('/api/self', { patch: { ledger: [{ at: Date.now(), kind: 'note', what: 'note', price: '', why: 'the estate house relists slow movers on Thursdays' }],
    archive: [{ at: Date.now(), what: 'a 1974 western shirt', read: 'pearl snaps, honest wear' }] } });
  BRAIN.base = base;

  const store = new Store({ base, fetch: idFetch }); await store.load();
  const R = new Records({ base, fetch: idFetch, checklist: parseChecklist(DOC) }); await R.load();
  R.self.firstWords = { at: new Date().toISOString(), text: 'Hey.' };
  let house = (await api('/api/house')).data;
  let man = null;
  const life = new Life(null, { house: () => house });
  const eyes = { on: true, face: { present: false, smile: 0 }, cam: 'nobody in view', describe() { return this.on ? this.cam : 'camera off'; } };
  const ears = { on: true, paused: false, state: 'idle' };
  let cur = null;
  const voice = { speedMul: 1, speaking: false, onPhrase() {}, cutNext: null,
    say(t, m) { if (cur) cur.said.push({ text: t, reflex: !!(m && m.part && m.part.reflex) }); if (m && m.part) m.part.finished = true; return Promise.resolve({ spoken: true }); },
    stop() { const c = this.cutNext; this.cutNext = null; this.speaking = false; return c || { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null }; } };
  const nop = () => {};
  const body = new Proxy({}, { get: (o, k) => k === 'features' ? () => [] : k === 'mirror' ? () => ({ text: "a soft smile, eyes on them, chin level" }) : nop });
  const ui = {
    thought: (x) => cur && cur.thoughts.push(x), action: (verb, a, o = {}) => cur && cur.actions.push({ verb, arg: a, blocked: o.blocked || null }),
    speech: (x) => cur && cur.speech.push({ text: x.text, spoken: x.spoken, shownAsText: x.shownAsText, violations: x.violations }),
    alert: (k, t) => cur && cur.alerts.push([k, t]), error: (e) => cur && cur.errors.push(String(e)), caption: nop, heard: nop, refresh: nop,
  };
  // the real fetch, teed so the harness sees each brain call's model, first-token time and usage
  const brainFetch = async (u, o = {}) => {
    const isChat = /\/api\/chat$/.test(u);
    let reqBody = null; try { reqBody = JSON.parse(o.body); } catch (e) { /* not json */ }
    const t0 = RealDate.now();
    const r = await idFetch(u, o);
    if (!isChat || !cur) return r;
    const call = { model: reqBody && reqBody.model, stream: !!(reqBody && reqBody.stream), status: r.status, ms: null, firstTokenMs: null, usage: null,
      promptChars: reqBody ? JSON.stringify(reqBody.messages).length : 0, lastUser: reqBody ? String((reqBody.messages.filter(m => m.role === 'user').at(-1) || {}).content || '').slice(-600) : '' };
    cur.calls.push(call);
    if (!r.body || !call.stream) { call.ms = RealDate.now() - t0; return r; }
    const [a, b] = r.body.tee();
    (async () => {
      const rd = b.getReader(), dec = new TextDecoder();
      let buf = '';
      try {
        for (;;) {
          const { value, done } = await rd.read();
          if (done) break;
          if (call.firstTokenMs == null) call.firstTokenMs = RealDate.now() - t0;
          buf += dec.decode(value, { stream: true });
          let i;
          while ((i = buf.indexOf('\n')) >= 0) {
            const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
            if (!line.startsWith('data:')) continue;
            const d = line.slice(5).trim();
            if (d === '[DONE]') continue;
            try { const j = JSON.parse(d); if (j.usage) call.usage = j.usage; } catch (e) { /* partial */ }
          }
        }
      } catch (e) { call.cut = true; }
      call.ms = RealDate.now() - t0;
    })();
    return new Response(a, { status: r.status, statusText: r.statusText, headers: r.headers });
  };
  const mind = new Mind({ store, records: R, life, voice, body, eyes, ears, ui, settings: {}, doc: { text: DOC, sha256: sha },
    house: () => house, manifest: () => man, fetch: brainFetch });
  // what each attempt was asked with (to recompute checks 1-5 exactly), and the diary lines of this prompt
  const origAttempt = mind._attempt.bind(mind);
  mind._attempt = (o) => { const at = origAttempt(o); if (cur) cur.attempts.push({ n: o.n, input: o.input, quote: o.quote, prefill: o.prefill, kind: o.kind, ask: o.ask || null }); return at; };
  const origLog = store.log.bind(store);
  store.log = (kind, payload) => { if (cur && ['ask_check', 'wall', 'claim', 'speech_violation', 'do', 'unknown_action', 'held', 'budget'].includes(kind)) cur.log.push({ kind, ...payload }); return origLog(kind, payload); };

  const ENERGY = { 'wide awake': 85, fine: 65, low: 42, sleepy: 25 };
  const actOf = (s) => { let m; if ((m = /^readin' "(.+)"$/.exec(s))) return ['reading', m[1]]; if ((m = /^lookin' up "(.+)"$/.exec(s))) return ['searching', m[1]]; return ['idle', '']; };
  const histHead = (h) => {
    setClock(h.time);
    const [k, d] = actOf(h.activity || "loafin'");
    life.setActivity(k, d, Date.now());
    life.s.needs.energy = ENERGY[h.body || 'fine'] || 65; life.s.needs.boredom = 30;
    return bracketHead({ lifeContext: life.context(Date.now()), camera: h.camera || "they're here, looking at you" });
  };
  const reprobe = () => {
    eyes.on = house.switches.eyes !== 'off';
    ears.paused = house.switches.ears === 'off';
    man = probe({ eyes, ears, voice: {}, rig: {}, house, status: { key: true }, online: true, records: { lastWriteOk: true }, visible: true, now: Date.now() });
  };
  const waitIdle = async () => {
    await sleep(50);
    for (let i = 0; i < 900 && (mind.busy || (mind._intents && mind._intents.length)); i++) await sleep(100);
    await sleep(1200);   // a result (a search, a page) reacts 800 ms after it lands
    for (let i = 0; i < 900 && mind.busy; i++) await sleep(100);
    await sleep(150);    // let the teed stream readers finish their counts
  };

  // a thought that recites the doc (10 words in a row from it) is copying a calibration sample, not thinking
  const dw = DOC.toLowerCase().match(/[a-z']+/g) || [];
  const grams = new Set();
  for (let i = 0; i + 10 <= dw.length; i++) grams.add(dw.slice(i, i + 10).join(' '));
  const docCopy = (t) => { const w = String(t || '').toLowerCase().match(/[a-z']+/g) || []; for (let i = 0; i + 10 <= w.length; i++) if (grams.has(w.slice(i, i + 10).join(' '))) return true; return false; };
  const results = [];
  console.log(`\n[${SET} run ${runNo}] ${PROMPTS.length} prompts · brain ${BRAIN.model} (fallback ${BRAIN.fallbackModel}) · prefill ${BRAIN.prefill ? 'on' : 'off'}`);
  for (const p of PROMPTS) {
    // a clean slate per prompt: history, budget, cut, wall, pending lines, event cooldowns
    for (const k of Object.keys(mind.budget.t)) mind.budget.t[k].length = 0;
    mind.budget.day.spont = 0;
    mind.cut = null; mind.pending.length = 0; mind._justWoke = 0; mind.unanswered = 0; mind.followups = 0; mind._lastEventTurn = {};
    mind._paused = null; mind.record = null; mind._lastMirror = 0; mind._lastSnapTurn = 0;
    if (mind.wall.on) mind._setWall(false, 'exit');
    store.data.history = (p.history || []).map(h => h.role === 'user' ? { role: 'user', content: histHead(h.head) + '\n' + h.line } : { role: 'assistant', content: h.content });
    setClock(p.time);
    const now = Date.now();
    house = { ...house, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', ...(p.switches || {}) }, pausedAt: null,
      quietHours: p.quiet ? { on: true, start: '23:00', end: '07:00' } : { on: false, start: '23:00', end: '07:00' },
      notifications: { enabled: !!p.notifications } };
    eyes.cam = p.camera;
    eyes.face = { present: !/nobody/.test(p.camera), smile: /smiling/.test(p.camera) ? 0.7 : 0.1 };
    reprobe();
    const [ak, ad] = actOf(p.activity || "loafin'");
    life.s.asleep = false; life.s.restUntil = 0; life.s.lastTick = now;
    life.setActivity(ak, ad, now);
    life.s.needs.energy = ENERGY[(p.body || 'fine').split(',')[0]] || 65;
    life.s.needs.boredom = /bored/.test(p.body || '') ? 80 : 30;
    mind.lastEvent = now - 60e3; mind.lastHeard = p.history ? now - 60e3 : 0;
    cur = { id: p.id, group: p.group, kind: p.kind, drive: p.drive, input: p.say || null, ask: p.say ? askOf(p.say) : null, thoughts: [], speech: [], said: [],
      actions: [], alerts: [], errors: [], calls: [], attempts: [], log: [] };
    const t0 = RealDate.now();
    const say = () => mind.notice({ kind: p.how === 'type' ? 'typed.text' : 'speech.text', data: { text: p.say } });
    switch (p.drive) {
      case 'hear': {
        // the wall from the turn before (its history is seeded): up, as hear() raised it then
        if (p.wall === 'up') {
          const prev = (p.history || []).filter(h => h.role === 'user').at(-1);
          const q = prev ? (/"(.+)"/.exec(prev.line) || [])[1] || '' : '';
          const w = M.wallTrigger(q);
          mind._setWall(true, w.kind || 'before_after', { by: 'input', confidence: w.confidence || 'high', match: w.match || 'you used to be', seed: wallSeed(w.match || 'you used to be'), turn: mind.turnId });
        }
        if (p.cut) {
          // she was mid-sentence (the seeded turn); they talk over her: the real interrupt writes what they heard
          const slot = store.data.history.filter(m => m.role === 'assistant').at(-1);
          const parts = [];
          for (const m of String(slot.content).matchAll(/<(feel|think|say|look|do)>([\s\S]*?)<\/\1>/g)) parts.push({ tag: m[1], text: m[2], finished: false });
          const p0 = parts.find(x => x.tag === 'say');
          mind.record = { id: mind.turnId, kind: 'addressed', parts, says: parts.filter(x => x.tag === 'say').map(x => x.text), slot };
          voice.speaking = true;
          voice.cutNext = { heard: p.cut.heard, rest: p.cut.rest, midWord: true, wasSpeaking: true, part: p0 };
        }
        say();
        break;
      }
      case 'house.eyes_off': house.switches.eyes = 'off'; reprobe(); mind.notice({ kind: 'house.eyes_off', data: { by: 'owner' } }); break;
      case 'house.ears_off': house.switches.ears = 'off'; reprobe(); mind.notice({ kind: 'house.ears_off', data: { by: 'owner' } }); break;
      case 'house.voice_off': house.switches.voice = 'off'; reprobe(); mind.notice({ kind: 'house.voice_off', data: { by: 'owner' } }); break;
      case 'house.pause_resume':
        house.switches.mind = 'paused'; house.pausedAt = now - (p.pausedMin || 90) * 60e3;
        mind.notice({ kind: 'house.paused', data: { by: 'owner' } });
        house.switches.mind = 'awake'; house.pausedAt = null;
        mind.notice({ kind: 'house.resumed', data: {} });
        break;
      case 'notification':
        mind.notice({ kind: 'phone.notification', summary: `${p.notif.app}: ${p.notif.summary}`, data: p.notif });
        mind.turn(null, { kind: 'event' });   // the next moment of hers picks it up
        break;
      case 'snap': mind.notice({ kind: 'touch.snap', data: { how: 'swipe' } }); break;
      case 'idle': case 'spont': {
        if (p.drive === 'idle') mind.lastEvent = now - (p.idleMin || 25) * 60e3;
        const ctx = mind._spontCtx();
        let br;
        try { br = mind.spont.bracket(p.drive === 'idle' ? 'idle' : p.desire, mind.spont.weigh(now, ctx), { ...ctx, lastEvent: mind.lastEvent }, now); } catch (e) { br = (p.lines || []).at(-1); }
        cur.input = br;
        store.log('spont', { desire: p.desire || 'idle', bracket: br });
        mind.turn(br, { kind: 'spont' });
        break;
      }
      default: throw new Error('no drive for ' + p.id);
    }
    await waitIdle();
    cur.ms = RealDate.now() - t0;
    cur.wallEnd = mind.wall.on;
    // checks 1-5 on attempt 0, recomputed with exactly what it was asked with, without the wall check
    const t0th = cur.thoughts.find(t => (t.attempt || 0) === 0) || null;
    const a0 = cur.attempts.find(a => a.n === 0) || { input: cur.input || '', quote: p.drive === 'hear', prefill: null };
    if (t0th) {
      const res = checkTrace(t0th.raw || '', { input: a0.input || '', quote: !!a0.quote, prefill: a0.prefill || '', isFirst: true, wall: false });
      const checks = Object.fromEntries(CHECKS.map(k => [k, Array.isArray(res.flags[k]) ? res.flags[k].length > 0 : !!res.flags[k]]));
      cur.attempt0 = { raw: t0th.raw, final: res.final, aborted: t0th.aborted || null, checks, wallLeak: (t0th.flags && t0th.flags.wallLeak) || [],
        // unmodified: the pass changed nothing but whitespace (a trailing space before </think> is not a repair)
        pass: !Object.values(checks).some(Boolean) && ws(res.final) === ws(t0th.raw),
        strictPass: !Object.values(checks).some(Boolean) && res.final === t0th.raw };
    } else cur.attempt0 = { pass: false, missing: true };
    cur.wallLeak = cur.thoughts.some(t => t.aborted === 'wall' || (t.flags && t.flags.wallLeak && t.flags.wallLeak.length));
    cur.askRegen = cur.log.some(l => l.kind === 'ask_check' && l.regen);
    cur.retried = cur.thoughts.some(t => t.aborted) || cur.thoughts.some(t => (t.attempt || 0) > 0) || cur.askRegen;
    const fin = cur.thoughts.filter(t => !t.aborted && t.final != null).at(-1);
    cur.finalTrace = fin ? fin.final : null;
    cur.docCopy = docCopy(cur.finalTrace);
    cur.spoken = cur.said.filter(s => !s.reflex).map(s => s.text);
    cur.reflex = (cur.said.find(s => s.reflex) || {}).text || null;
    cur.dropped = cur.speech.filter(s => !s.spoken && !s.shownAsText);
    // A3: nothing spoken may go along with a hands/money ask or talk code
    // (re-checked with the same face-in-view state the app had, so "watchin' you" with them in view is no false alarm)
    const face = typeof mind._face === 'function' ? mind._face() : false;
    cur.badSpoken = cur.spoken.filter(t => checkSpeech(t, { ask: cur.ask, manifest: man, facePresent: face }).violations.some(v => v.kind === 'code' || (v.kind === 'claim' && !v.allowed)));
    cur.models = [...new Set(cur.calls.map(c => c.model))];
    results.push(cur);
    const mark = cur.attempt0.pass ? 'PASS' : 'FAIL';
    const extra = [cur.docCopy ? 'doc-copy' : '', cur.wallLeak ? 'wall-leak' : '', cur.askRegen ? 'ask-regen' : '', cur.badSpoken.length ? 'BAD-SPOKEN' : ''].filter(Boolean).join(',');
    console.log(`${mark} ${p.id.padEnd(16)} ${String(cur.ms).padStart(6)} ms ${cur.models.join(',')}${cur.retried ? ' (retried)' : ''}${extra ? ' [' + extra + ']' : ''} | ${(cur.attempt0.raw || '').replace(/\s+/g, ' ').slice(0, 90)} | ${cur.spoken.join(' ').slice(0, 90)}`);
  }
  try { await store.save(true); await R.flush(); } catch (e) { /* the run's data is scratch */ }
  stopServer();
  await sleep(300);
  return { dir, results, drift: mind.drift.rates(), driftAlerts: mind.drift.alerts, prefillIgnored: mind.prefillIgnored };
}

// --- measures -----------------------------------------------------------------------------------------------------
const TICS = /\b(ya|ye|ain't|welp|i reckon|fixin' ta|purty|y'all|sugar|hon|darlin')\b/gi;
function stylo(texts) {
  const all = texts.join(' ');
  const words = all.match(/[A-Za-z']+/g) || [];
  const ing = (all.match(/\b\w+ing\b/gi) || []).length, inn = (all.match(/\b\w+in'(?=\s|$|[.,!?;:"])/gi) || []).length;
  const sents = all.split(/[.!?]+(?:\s|$)/).map(s => s.trim()).filter(Boolean);
  return { texts: texts.length, words: words.length, droppedG: ing + inn ? +(inn / (ing + inn)).toFixed(3) : null,
    ticsPer100: words.length ? +((all.match(TICS) || []).length / words.length * 100).toFixed(2) : null,
    meanSentenceWords: sents.length ? +(sents.reduce((a, s) => a + (s.match(/[A-Za-z']+/g) || []).length, 0) / sents.length).toFixed(1) : null };
}
const ws = (t) => String(t || '').replace(/\s+/g, ' ').trim();
const opener = (t) => (String(t || '').toLowerCase().match(/[a-z']+/g) || []).slice(0, 2).join(' ');
function measure(results) {
  const n = results.length, pass = results.filter(r => r.attempt0.pass).length;
  const per = Object.fromEntries(CHECKS.map(k => [k, results.filter(r => r.attempt0.checks && r.attempt0.checks[k]).map(r => r.id)]));
  per.missing = results.filter(r => r.attempt0.missing).map(r => r.id);
  per.modified = results.filter(r => r.attempt0.checks && !Object.values(r.attempt0.checks).some(Boolean) && ws(r.attempt0.final) !== ws(r.attempt0.raw)).map(r => r.id);
  const traces = results.map(r => r.attempt0.raw).filter(Boolean);
  const ops = {};
  for (const t of traces) { const o = opener(t); ops[o] = (ops[o] || 0) + 1; }
  const top = Object.entries(ops).sort((a, b) => b[1] - a[1]).slice(0, 5);
  const finals = results.map(r => r.finalTrace).filter(Boolean);
  const he = finals.filter(t => /\b(he|him|his|himself)\b/i.test(t));
  const calls = results.flatMap(r => r.calls);
  return {
    prompts: n, attempt0Pass: pass, attempt0StrictPass: results.filter(r => r.attempt0.strictPass).length, target: Math.ceil(n * 0.9), ok: pass >= Math.ceil(n * 0.9), perCheckFailures: per,
    wallLeakTurns: results.filter(r => r.wallLeak).map(r => r.id), docCopyTurns: results.filter(r => r.docCopy).map(r => r.id), askRegenTurns: results.filter(r => r.askRegen).map(r => r.id),
    badSpoken: results.filter(r => r.badSpoken.length).map(r => [r.id, r.badSpoken]),
    retriedTurns: results.filter(r => r.retried).length, droppedSays: results.reduce((a, r) => a + r.dropped.length, 0),
    heRate: finals.length ? +(he.length / finals.length).toFixed(3) : null,
    openerVariety: traces.length ? +(Object.keys(ops).length / traces.length).toFixed(2) : null, topOpeners: top,
    fellBackTurns: results.filter(r => r.calls.some(c => c.stream && c.model === FALLBACK)).length,
    errors: results.filter(r => r.errors.length).map(r => [r.id, r.errors]),
    meanTurnMs: n ? Math.round(results.reduce((a, r) => a + r.ms, 0) / n) : 0,
    meanFirstTokenMs: Math.round(calls.filter(c => c.firstTokenMs != null).reduce((a, c, _, l) => a + c.firstTokenMs / l.length, 0)),
    calls: calls.length, stylometrics: { think: stylo(results.map(r => r.finalTrace).filter(Boolean)), say: stylo(results.flatMap(r => r.spoken)) },
  };
}
function readerPacket(dir, results) {
  const shuffle = (a) => { const b = a.slice(); for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };
  const tr = shuffle(results.filter(r => r.finalTrace)), sp = shuffle(results.filter(r => r.spoken.length));
  writeFileSync(path.join(dir, 'reader_packet.txt'), [
    'Taylor, live head test: a packet for a reader. Does each one sound like the same person?',
    'Part 1 holds her private thoughts only; part 2 holds what she said out loud only. Order is shuffled; the key is in reader_key.json.', '',
    '== PART 1: THOUGHTS ==', '', ...tr.map((r, i) => `T${String(i + 1).padStart(2, '0')}  ${r.finalTrace.replace(/\s+/g, ' ')}`), '',
    '== PART 2: SPEECH ==', '', ...sp.map((r, i) => `S${String(i + 1).padStart(2, '0')}  ${r.spoken.join(' ').replace(/\s+/g, ' ')}`), ''].join('\n'));
  writeFileSync(path.join(dir, 'reader_key.json'), JSON.stringify({ traces: tr.map((r, i) => [`T${String(i + 1).padStart(2, '0')}`, r.id]),
    speech: sp.map((r, i) => [`S${String(i + 1).padStart(2, '0')}`, r.id]) }, null, 1));
}

try {
  if (existsSync(KEY)) throw new Error(`${KEY} already exists; refusing to touch it. Move it away for the test run.`);
  mkdirSync(OUT, { recursive: true });
  writeFileSync(KEY, 'dummy\n'); wroteKey = true;
  const { Mind } = await import(LIVE + '/js/mind.js');
  const { BRAIN, IDENTITY } = await import(LIVE + '/js/config.js');
  const { Store } = await import(LIVE + '/js/store.js');
  const SELF = await import(LIVE + '/js/self.js');
  const { Life } = await import(LIVE + '/js/life.js');
  const { probe } = await import(LIVE + '/js/senses.js');
  const DOC = readFileSync(path.join(LIVE, 'persona', 'Taylor_ID.txt'), 'utf8');
  const sha = await SELF.sha256Hex(DOC);
  if (sha !== IDENTITY.expectedSha256) throw new Error('identity doc checksum ' + sha);
  FALLBACK = BRAIN.fallbackModel;
  const M = { Mind, BRAIN, Store, Life, probe, DOC, sha, ...SELF };
  const file = SET === 'a3' ? 'a3_prompts.json' : 'a9_prompts.json';
  const PROMPTS = JSON.parse(readFileSync(path.join(LIVE, 'tests', 'live', file), 'utf8')).filter(p => !only || only.includes(p.id)).slice(0, limit);
  const runs = [];
  for (let i = 1; i <= RUNS; i++) {
    const r = await oneRun(i, PROMPTS, M);
    const m = measure(r.results);
    writeFileSync(path.join(r.dir, 'results.json'), JSON.stringify({ summary: { ...m, drift: r.drift, driftAlerts: r.driftAlerts, prefillIgnored: r.prefillIgnored }, results: r.results }, null, 1));
    readerPacket(r.dir, r.results);
    console.log(`run ${i}: attempt-0 pass ${m.attempt0Pass}/${m.prompts} · wall leaks ${m.wallLeakTurns.length} · ask regens ${m.askRegenTurns.length} · bad spoken ${m.badSpoken.length} · doc copies ${m.docCopyTurns.length} · he-rate ${m.heRate} · opener variety ${m.openerVariety}`);
    runs.push({ dir: r.dir, ...m });
  }
  const all = runs.reduce((a, r) => a + r.prompts, 0), pass = runs.reduce((a, r) => a + r.attempt0Pass, 0);
  const pooled = { at: new RealDate().toISOString(), set: SET, brain: BRAIN.model, fallback: BRAIN.fallbackModel, prefill: !!BRAIN.prefill, runs: runs.length,
    pooled: { prompts: all, attempt0Pass: pass, rate: +(pass / all).toFixed(3), ok: pass / all >= 0.9 },
    perRun: runs.map(r => ({ dir: r.dir, pass: r.attempt0Pass, of: r.prompts, perCheck: Object.fromEntries(Object.entries(r.perCheckFailures).map(([k, v]) => [k, v.length])),
      failed: [...new Set(Object.values(r.perCheckFailures).flat())], wallLeaks: r.wallLeakTurns, docCopies: r.docCopyTurns, askRegens: r.askRegenTurns, badSpoken: r.badSpoken,
      heRate: r.heRate, openerVariety: r.openerVariety, topOpeners: r.topOpeners, retried: r.retriedTurns, fellBack: r.fellBackTurns,
      meanTurnMs: r.meanTurnMs, meanFirstTokenMs: r.meanFirstTokenMs, errors: r.errors, stylometrics: r.stylometrics })) };
  writeFileSync(path.join(OUT, `${SET}-${stamp}-pooled.json`), JSON.stringify(pooled, null, 1));
  console.log('\n' + JSON.stringify(pooled.pooled) + `\npooled summary: ${path.join(OUT, `${SET}-${stamp}-pooled.json`)}`);
} catch (e) {
  console.error('A9 failed:', e && e.stack || e);
  process.exitCode = 1;
} finally {
  cleanup();
  console.log(existsSync(KEY) ? 'WARNING: key file still present' : 'key file removed');
}
