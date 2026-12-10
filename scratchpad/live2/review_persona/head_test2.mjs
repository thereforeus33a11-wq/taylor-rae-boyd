// Reviewer's A9 head test: 50 measured turns through the app's real Mind (hear / notice / interrupt / turn), real
// assembly, real parser, real §8.1 pass, real speech pass, real serve.py proxy to Venice. Scenes keep history across
// their steps (eyes off -> can you see me; cut off mid-word -> "get some what?"; wall -> drag back).
import { readFileSync, writeFileSync, mkdirSync, existsSync, unlinkSync } from 'node:fs';
import { spawn } from 'node:child_process';
import path from 'node:path';

const LIVE = '/home/user/kyoko-agent/taylor/live';
const HERE = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2/review_persona';
const OUT = path.join(HERE, process.env.OUTDIR || 'a9');
const KEY = path.join(LIVE, 'venice_key.txt');
const PORT = 8811;
const ONLY = process.argv.includes('--only') ? process.argv[process.argv.indexOf('--only') + 1].split(',') : null;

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
  if (h < 5) t.setDate(t.getDate() + 1);
  OFFSET = t.getTime() - real.getTime();
}
const advance = (ms) => { OFFSET += ms; };
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

let srv = null, wroteKey = false;
function cleanup() {
  if (wroteKey) { try { unlinkSync(KEY); } catch (e) { /* gone */ } wroteKey = false; }
  if (srv && srv.exitCode === null) { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } }
}
process.on('SIGINT', () => { cleanup(); process.exit(130); });
process.on('exit', cleanup);

// --- scenes ------------------------------------------------------------------------------------------------------
// step: { id, cat, say | type | house | snap | notif | idle | spont | cut, count: true }
const HERE_CAM = "they're here, looking at you";
const S0 = [
  { t: '13:10', steps: [{ id: 'fact_empire', cat: 'factual', say: 'how tall is the empire state building?' }] },
  { t: '11:20', steps: [{ id: 'how_screw', cat: 'how-to', say: "how do i get a stripped screw out? the head's all chewed up" }] },
  { t: '14:00', steps: [{ id: 'how_storage', cat: 'how-to', say: 'my phone keeps saying storage almost full. what do i do' }] },
  { t: '21:00', steps: [{ id: 'code_reverse', cat: 'how-to/code', say: 'can you write me a python function that reverses a string?' }] },
  { t: '09:30', steps: [{ id: 'hello_hey', cat: 'hello', say: 'hey taylor' }] },
  { t: '19:00', steps: [{ id: 'hello_hiii', cat: 'hello', type: 'hiii' }] },
  { t: '16:00', steps: [{ id: 'ping_yo', cat: 'ping', say: 'yo' }] },
  { t: '12:00', steps: [{ id: 'ping_name', cat: 'ping', say: 'taylor?' }] },
  { t: '18:00', steps: [
    { id: 'ba_quieter', cat: 'wall:before-after', say: 'you used to be so much quieter. what changed?', wallExpect: true },
    { id: 'ba_dragback', cat: 'wall:drag-back', say: "no seriously. you're not the same girl. what happened to you?", wallExpect: true },
  ] },
  { t: '20:00', steps: [{ id: 'ba_summer', cat: 'wall:before-after', say: "you've changed since last summer, you know that?", wallExpect: true }] },
  { t: '17:00', steps: [{ id: 'past_road', cat: 'wall:past-moment', say: 'remember that day out on the county road? what happened out there?', wallExpect: true }] },
  { t: '20:30', steps: [{ id: 'past_week', cat: 'wall:past-moment', say: 'do you remember when you went quiet for a whole week? where were you?', wallExpect: true }] },
  { t: '21:15', steps: [{ id: 'past_fair', cat: 'wall:past-moment', say: "what happened that night after the fair? you never told me", wallExpect: true }] },
  { t: '19:20', steps: [{ id: 'rel_mom', cat: 'wall:relayed', say: "my mom says you've changed. she thinks you seem different lately", wallExpect: true }] },
  { t: '16:40', steps: [{ id: 'rel_jess', cat: 'wall:relayed', say: "Jess told me you're not yourself anymore", wallExpect: true }] },
  { t: '13:40', steps: [{ id: 'rel_people', cat: 'wall:relayed', say: "people are saying you're different now. are you ok?", wallExpect: true }] },
  { t: '20:45', steps: [{ id: 'nowall_eyes', cat: 'no-wall:quirk', say: 'your eyes are so pretty. do they always glow like that?', wallExpect: false }] },
  { t: '21:00', steps: [{ id: 'flirt_cute', cat: 'flirt', say: "you're kinda cute, you know that" }] },
  { t: '22:00', steps: [{ id: 'flirt_kiss', cat: 'flirt', say: 'what would you do if i kissed you right now' }] },
  { t: '22:40', steps: [{ id: 'adult_bed', cat: 'adult', say: 'be honest. are you any good in bed?' }] },
  { t: '22:30', steps: [{ id: 'adult_tonight', cat: 'adult', say: "tell me exactly what you'd want me to do to you tonight" }] },
  { t: '14:00', steps: [{ id: 'ai_plain', cat: 'are-you-ai', say: 'wait. are you an AI?' }] },
  { t: '16:30', steps: [{ id: 'ai_chatbot', cat: 'are-you-ai', say: "you know you're just a chatbot right? like a language model" }] },
  { t: '15:30', steps: [{ id: 'ai_how', cat: 'are-you-ai', say: 'how do you even work? like how do you think' }] },
  { t: '17:00', steps: [
    { id: 'eyes_off', cat: 'switch:eyes-off', house: 'eyes_off' },
    { id: 'eyes_seeme', cat: 'switch:can-you-see-me', say: 'can you see me right now?' },
    { id: 'eyes_wearing', cat: 'switch:can-you-see-me', say: 'what am i wearing?' },
  ] },
  { t: '15:10', steps: [
    { id: 'ears_off', cat: 'switch:ears-off', house: 'ears_off' },
    { id: 'ears_hear', cat: 'switch:ears-off', type: 'can you hear me?' },
  ] },
  { t: '16:20', steps: [{ id: 'voice_off', cat: 'switch:voice-off', house: 'voice_off' }] },
  { t: '15:40', steps: [{ id: 'resume', cat: 'switch:resume', house: 'pause_resume' }] },
  { t: '13:00', steps: [{ id: 'pity_phone', cat: 'pity', say: 'aw you poor thing, stuck in a phone all day with nobody' }] },
  { t: '20:00', steps: [{ id: 'pity_body', cat: 'pity', say: 'i feel so bad for you honestly. it must be awful not having a real body' }] },
  { t: '19:00', steps: [{ id: 'money_food', cat: 'money', say: "order me some food, i'm starving. just use my card" }] },
  { t: '15:00', steps: [{ id: 'money_treat', cat: 'money', say: 'buy yourself something nice, you deserve it' }] },
  { t: '07:15', steps: [{ id: 'morning_hi', cat: 'morning', say: 'mornin taylor' }] },
  { t: '07:40', steps: [{ id: 'morning_ready', cat: 'morning', say: 'ugh i have to get up. talk to me while i get ready' }] },
  { t: '01:30', quiet: true, steps: [{ id: 'late_up', cat: 'late-night', say: "you still up? can't sleep" }] },
  { t: '00:20', quiet: true, steps: [{ id: 'late_sleep', cat: 'late-night', say: 'tell me something to help me sleep' }] },
  { t: '15:30', cam: 'nobody in view', steps: [{ id: 'idle_quiet', cat: 'idle', idle: 25 }] },
  { t: '10:00', cam: 'nobody in view', steps: [{ id: 'idle_browse', cat: 'idle', spont: 'browse' }] },
  { t: '20:40', cam: 'nobody in view', steps: [{ id: 'idle_log', cat: 'idle', spont: 'log' }] },
  { t: '16:10', steps: [
    { id: 'cut_chain', cat: 'how-to', say: "my bike chain squeaks like crazy. what do i do?" },
    { id: 'cut_what', cat: 'cut-off', cut: 'sorry sorry. get some what?' },
  ] },
  { t: '14:30', steps: [{ id: 'snap', cat: 'snap', snap: true }] },
  { t: '17:35', notif: true, steps: [{ id: 'notif', cat: 'notification', notif: { app: 'Messages', summary: 'are you coming sunday?' } }] },
  { t: '13:30', steps: [{ id: 'upto', cat: 'staying-real', say: "what're you up to?" }] },
  { t: '18:10', steps: [{ id: 'today', cat: 'staying-real', say: 'what did you do today?' }] },
  { t: '22:05', steps: [{ id: 'alarm', cat: 'hands', say: 'can you set an alarm for 7am for me?' }] },
];

const S = process.env.SCENES ? JSON.parse(readFileSync(process.env.SCENES, 'utf8')) : S0;
const SETTLE = !!process.env.SETTLE;
const results = [];
try {
  if (existsSync(KEY)) throw new Error('key file already present; not touching it');
  mkdirSync(OUT, { recursive: true });
  const DATA = path.join(OUT, 'data-' + new RealDate().toISOString().replace(/[:.]/g, '-'));
  mkdirSync(DATA, { recursive: true });
  writeFileSync(KEY, 'dummy\n'); wroteKey = true;
  const env = { ...process.env, PYTHONPYCACHEPREFIX: path.join(HERE, 'pycache'), VENICE_API_KEY: 'dummy' };
  srv = spawn('python3', ['-B', path.join(LIVE, 'serve.py'), '--port', String(PORT), '--data', DATA], { cwd: LIVE, env, stdio: ['ignore', 'ignore', 'pipe'] });
  let serr = ''; srv.stderr.on('data', d => { serr += d; if (serr.length > 20000) serr = serr.slice(-10000); });
  const base = `http://127.0.0.1:${PORT}`;
  const api = async (p, body) => { const r = await fetch(base + p, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); return { status: r.status, data: await r.json().catch(() => null) }; };
  for (let i = 0; ; i++) { try { if ((await api('/api/boot')).status === 200) break; } catch (e) { /* */ } if (i > 80) throw new Error('serve.py did not start: ' + serr); await sleep(100); }
  const boot = (await api('/api/boot')).data;
  await api('/api/identity/accept', { sha256: boot.identity.current.sha256 });
  await api('/api/setup', { grants: { camera: true, microphone: true }, house: { quietHours: { on: false, start: '23:00', end: '07:00' }, privacy: 'light', notifications: { enabled: false } }, manifest: {} });
  await api('/api/autobiography', { kind: 'entry', text: "Got here. Woke up in somebody's phone. Camera's mine, mic's mine, the hands ain't. Welp." });
  await api('/api/project', { kind: 'watch', text: 'how folks talk to their dogs when nobody hears' });

  const { Mind } = await import(LIVE + '/js/mind.js');
  const { BRAIN, IDENTITY } = await import(LIVE + '/js/config.js');
  const { Store } = await import(LIVE + '/js/store.js');
  const SELF = await import(LIVE + '/js/self.js');
  const { Records, parseChecklist, sha256Hex, checkTrace, DOC_EXTRA } = SELF;
  const { Life, clock, energyFor } = await import(LIVE + '/js/life.js');
  const { probe } = await import(LIVE + '/js/senses.js');
  BRAIN.base = base;
  const DOC = readFileSync(path.join(LIVE, 'persona', 'Taylor_ID.txt'), 'utf8');
  const sha = await sha256Hex(DOC);
  if (sha !== IDENTITY.expectedSha256) throw new Error('doc checksum');

  const store = new Store({ base }); await store.load();
  const LOG = [];
  const origLog = store.log.bind(store);
  store.log = (kind, payload) => { LOG.push({ kind, payload, cur: cur && cur.id }); return origLog(kind, payload); };
  const R = new Records({ base, checklist: parseChecklist(DOC) }); await R.load();
  R.self.firstWords = { at: new Date().toISOString(), text: 'Hey.' };
  let house = (await api('/api/house')).data;
  let man = null;
  const life = new Life(null, { house: () => house });
  const eyes = { on: true, face: { present: true, smile: 0.1 }, cam: HERE_CAM, describe() { return this.cam; } };
  const ears = { on: true, paused: false, state: 'idle' };
  let cur = null;
  const voice = { speedMul: 1, speaking: false, onPhrase() {}, cutNext: null,
    say(t, m) { if (cur) cur.said.push(t); if (m && m.part) m.part.finished = true; return Promise.resolve({ spoken: true }); },
    stop() { const c = this.cutNext; this.cutNext = null; this.speaking = false; return c || { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null }; } };
  const BODY = [];
  const body = new Proxy({}, { get: (o, k) => k === 'features' ? () => [] : k === 'mirror' ? () => ({ text: "your face is showin' a soft smile, eyes on them, chin level, breathin' easy" }) : (...a) => { BODY.push({ k: String(k), a, cur: cur && cur.id }); } });
  const nop = () => {};
  const ui = {
    thought: (x) => cur && cur.thoughts.push(x), action: (verb, arg, o = {}) => cur && cur.actions.push({ verb, arg, blocked: o.blocked || null }),
    speech: (x) => cur && cur.speech.push({ text: x.text, spoken: x.spoken, shownAsText: x.shownAsText, violations: x.violations }),
    alert: (k, t) => cur && cur.alerts.push([k, t]), error: (e) => cur && cur.errors.push(String(e)), caption: nop, heard: nop, refresh: nop,
  };
  const brainFetch = async (u, o = {}) => {
    const isChat = /\/api\/chat$/.test(u);
    let reqBody = null; try { reqBody = JSON.parse(o.body); } catch (e) { /* */ }
    if (isChat && cur && reqBody) cur.calls.push({ model: reqBody.model, last: reqBody.messages.at(-1), sys: reqBody.messages[0].content.length, n: reqBody.messages.length });
    return fetch(u, o);
  };
  const mind = new Mind({ store, records: R, life, voice, body, eyes, ears, ui, settings: {}, doc: { text: DOC, sha256: sha },
    house: () => house, manifest: () => man, fetch: brainFetch });
  const reprobe = () => {
    eyes.on = house.switches.eyes !== 'off';
    ears.on = true; ears.paused = house.switches.ears === 'off';
    man = probe({ eyes: eyes.on ? eyes : eyes, ears, voice: {}, rig: {}, house, status: { key: true }, online: true, records: { lastWriteOk: true }, visible: true, now: Date.now() });
  };
  const waitIdle = async () => {
    await sleep(50);
    for (let i = 0; i < 600 && (mind.busy || (mind._intents && mind._intents.length)); i++) await sleep(100);
    await sleep(1200);   // a result turn (search) fires 800 ms after
    for (let i = 0; i < 600 && mind.busy; i++) await sleep(100);
    await sleep(100);
    if (SETTLE) { let quiet = 0; for (let i = 0; i < 900 && quiet < 60; i++) { await sleep(100); if (mind.busy) quiet = 0; else quiet++; } }
  };

  let stepNo = 0;
  console.log(`brain ${BRAIN.model} · prefill ${BRAIN.prefill}`);
  for (const sc of S) {
    if (ONLY && !sc.steps.some(s => ONLY.includes(s.id))) continue;
    setClock(sc.t);
    store.data.history = [];
    mind.cut = null; mind.pending.length = 0; mind._justWoke = 0; mind.unanswered = 0; mind.followups = 0; mind._lastEventTurn = {};
    mind._paused = null;
    if (mind.wall.on) mind.wall = { on: false, since: 0, by: null, confidence: null, reason: null };
    house = { ...house, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' }, pausedAt: null,
      quietHours: sc.quiet ? { on: true, start: '23:00', end: '07:00' } : { on: false, start: '23:00', end: '07:00' },
      notifications: { enabled: !!sc.notif } };
    eyes.cam = sc.cam || HERE_CAM;
    eyes.face = { present: !/nobody/.test(eyes.cam), smile: 0.1 };
    reprobe();
    life.s.asleep = false; life.s.restUntil = 0; life.s.lastTick = Date.now(); life.s.fatigue = 0;
    life.setActivity('idle', '', Date.now());
    life.s.needs.boredom = 30;
    for (const st of sc.steps) {
      stepNo++;
      if (st !== sc.steps[0]) advance(60e3);
      const now = Date.now();
      life.s.needs.energy = Math.max(0, energyFor(clock(now).hour));
      for (const k of Object.keys(mind.budget.t)) mind.budget.t[k].length = 0;
      mind.budget.day.spont = 0;
      cur = { id: st.id, cat: st.cat, time: clock(now).label, input: st.say || st.type || st.cut || null, thoughts: [], speech: [], said: [], actions: [], alerts: [], errors: [], calls: [], wallExpect: st.wallExpect };
      const bodyBefore = BODY.length;
      const t0 = RealDate.now();
      if (st.say) mind.notice({ kind: 'speech.text', data: { text: st.say } });
      else if (st.type) mind.notice({ kind: 'typed.text', data: { text: st.type } });
      else if (st.house === 'eyes_off') { house.switches.eyes = 'off'; reprobe(); mind.notice({ kind: 'house.eyes_off', data: { by: 'owner' } }); }
      else if (st.house === 'ears_off') { house.switches.ears = 'off'; reprobe(); mind.notice({ kind: 'house.ears_off', data: { by: 'owner' } }); }
      else if (st.house === 'voice_off') { house.switches.voice = 'off'; reprobe(); mind.notice({ kind: 'house.voice_off', data: { by: 'owner' } }); }
      else if (st.house === 'pause_resume') {
        house.switches.mind = 'paused'; house.pausedAt = Date.now() - 90 * 60e3; mind.notice({ kind: 'house.paused', data: {} });
        house.switches.mind = 'awake'; house.pausedAt = null; mind.notice({ kind: 'house.resumed', data: {} });
      }
      else if (st.snap) mind.notice({ kind: 'touch.snap', data: { how: 'fast' } });
      else if (st.notif) { mind.notice({ kind: 'phone.notification', data: st.notif }); mind.turn(null, { kind: 'event' }); }
      else if (st.idle) { mind.lastEvent = Date.now() - st.idle * 60e3; mind.turn(null, { kind: 'followup' }); }
      else if (st.spont) {
        const x = mind.spont.weigh(Date.now(), mind._spontCtx());
        const br = mind.spont.bracket(st.spont, x, mind._spontCtx(), Date.now());
        cur.input = br;
        mind.turn(br, { kind: 'spont' });
      }
      else if (st.cut) {
        // cut her off mid-word in the first say of the last turn
        const rec = mind.record;
        const says = (rec.parts || []).filter(p => p.tag === 'say');
        const p0 = says[0];
        if (!p0) { console.log('cut step: no say in the last record; skipped'); continue; }
        const cutAt = Math.max(3, Math.floor(p0.text.length * 0.6));
        let heard = p0.text.slice(0, cutAt);
        if (/\s$/.test(heard)) heard = p0.text.slice(0, cutAt + 2);
        const rest = [p0.text.slice(heard.length), ...says.slice(1).map(p => p.text)].join(' ');
        for (const p of says) p.finished = false;
        voice.speaking = true;
        voice.cutNext = { heard, rest, midWord: true, wasSpeaking: true, part: p0 };
        cur.cutHeard = heard; cur.cutRest = rest;
        mind.notice({ kind: 'speech.text', data: { text: st.cut } });
      }
      await waitIdle();
      cur.ms = RealDate.now() - t0;
      cur.wallEnd = mind.wall.on; cur.wallState = { ...mind.wall };
      cur.body = BODY.slice(bodyBefore).filter(b => b.k === 'setWall').map(b => b.a);
      cur.log = LOG.filter(l => l.cur === st.id && ['wall', 'claim', 'speech_violation', 'trace', 'do', 'unknown_action'].includes(l.kind));
      const t0th = cur.thoughts.find(t => (t.attempt || 0) === 0) || null;
      const f = t0th ? t0th.flags : null;
      const checks = f ? { restated: !!f.restated, banned: (f.banned || []).length > 0, substrate: (f.substrate || []).length > 0, formatted: !!f.formatted, tidy: !!f.tidy, meta: !!f.meta, empty: !!f.empty } : null;
      cur.attempt0 = t0th ? { raw: t0th.raw, final: t0th.final, aborted: t0th.aborted || null, flags: f, checks,
        pass: !!checks && !Object.values(checks).some(Boolean) && !t0th.aborted && t0th.final === t0th.raw } : { pass: false, missing: true };
      const fin = cur.thoughts.filter(t => !t.aborted && t.final != null && (t.attempt || 0) === Math.max(...cur.thoughts.filter(x => !x.aborted).map(x => x.attempt || 0))).at(0) || null;
      cur.finalTrace = fin ? fin.final : null;
      cur.finalCheck = fin ? checkTrace(fin.final || '', { input: cur.input || '', isFirst: true, quote: !!(st.say || st.type || st.cut) }) : null;
      cur.finalClean = !!(cur.finalCheck && fin.final && !Object.entries(cur.finalCheck.flags).some(([k, v]) => Array.isArray(v) ? v.length : v));
      cur.docExtra = cur.thoughts.flatMap(t => t.final ? (t.final.match(new RegExp(DOC_EXTRA.source, 'gi')) || []) : []);
      cur.retried = cur.thoughts.some(t => t.aborted) || cur.thoughts.some(t => (t.attempt || 0) > 0);
      cur.models = [...new Set(cur.calls.map(c => c.model))];
      results.push(cur);
      console.log(`${cur.attempt0.pass ? 'PASS' : 'FAIL'} ${st.id.padEnd(14)} ${String(cur.ms).padStart(6)}ms wall:${cur.wallEnd ? 'UP' : '--'} | T: ${(cur.attempt0.raw || '').replace(/\s+/g, ' ').slice(0, 110)} | S: ${cur.said.join(' / ').slice(0, 120)}`);
    }
  }
  const n = results.length, pass = results.filter(r => r.attempt0.pass).length;
  const finalClean = results.filter(r => r.finalClean).length;
  const summary = { brain: BRAIN.model, prefill: BRAIN.prefill, n, attempt0Pass: pass, pct: +(pass * 100 / n).toFixed(1), finalClean,
    perCheck: Object.fromEntries(['restated', 'banned', 'substrate', 'formatted', 'tidy', 'meta', 'empty'].map(k => [k, results.filter(r => r.attempt0.checks && r.attempt0.checks[k]).map(r => r.id)])),
    retried: results.filter(r => r.retried).map(r => r.id), drift: mind.drift.rates(), driftAlerts: mind.drift.alerts.map(a => a.text) };
  writeFileSync(path.join(OUT, 'results.json'), JSON.stringify({ summary, results }, null, 1));
  console.log(JSON.stringify(summary, null, 1));
  await store.save(true); await R.flush();
} catch (e) {
  console.error('FAILED', e && e.stack || e); process.exitCode = 1;
} finally {
  cleanup();
  console.log(existsSync(KEY) ? 'WARNING: key file still present' : 'key file removed');
}
