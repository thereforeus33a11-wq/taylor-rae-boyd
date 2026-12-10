// mind_audit LIVE: his real mind code (a copy of LIVE in mind_audit/live/app) against the real serve.py proxy, with only
// the state each situation sets changed. Built on alive3/verify/tools/run_new.mjs (same stubs, same fake clock).
//
//   TZ=America/Chicago node run_audit.mjs --label NAME [--only id,id] [--dry] [--cap USD] [--nosearch]
//
// The key: no key file is written or read. serve.py takes VENICE_API_KEY from its environment; this tool gives it the
// word "dummy" and the network proxy puts the real key on the wire.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { spawn } from 'node:child_process';
import path from 'node:path';
import net from 'node:net';

const AUD = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_audit/live';
const APP = path.join(AUD, 'app');
const args = process.argv.slice(2);
const arg = (k, d = null) => args.includes(k) ? args[args.indexOf(k) + 1] : d;
const LABEL = arg('--label', 'run');
const ONLY = arg('--only') ? arg('--only').split(',') : null;
const DRY = args.includes('--dry');
const NOSEARCH = args.includes('--nosearch');
const CAP = Number(arg('--cap', '0.30'));
const OUT = path.join(AUD, 'runs');
const PRICES = Object.fromEntries(JSON.parse(readFileSync('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/voice/models_text.json', 'utf8')).data
  .map(m => [m.id, { in: m.model_spec.pricing.input.usd, out: m.model_spec.pricing.output.usd }]));

// --- the clock -----------------------------------------------------------------------------------------------------
const RealDate = Date;
let OFFSET = 0;
class FakeDate extends RealDate {
  constructor(...a) { if (a.length === 0) super(RealDate.now() + OFFSET); else super(...a); }
  static now() { return RealDate.now() + OFFSET; }
}
globalThis.Date = FakeDate;
function setClock(hhmm, dayShift = 0) {
  const [h, m] = hhmm.split(':').map(Number);
  const t = new RealDate(RealDate.now());
  t.setHours(h, m, 0, 0);
  t.setDate(t.getDate() + dayShift);
  OFFSET = t.getTime() - RealDate.now();
}
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const freePort = () => new Promise((res, rej) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); s.on('error', rej); });

let srv = null;
function cleanup() { if (srv && srv.exitCode === null) { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } } }
process.on('SIGINT', () => { cleanup(); process.exit(130); });
process.on('SIGTERM', () => { cleanup(); process.exit(143); });
process.on('exit', cleanup);

// --- the situations -------------------------------------------------------------------------------------------------
// hist: 'brb' = one earlier exchange 40 min back, identical in every cell except his <feel> word in it
// feel: run through Mind._act('feel', ...) (what the app does with his own <feel>): sets mind.mood
// needs: life.s.needs overrides (after life.tick at the set clock); fatigue: life.s.fatigue before the tick
// energyForce: sets life.s.needs.energy directly AFTER the tick (a value the app's own clock would not give)
const HELLO = "hey. what're you up to?";
const LOOKUP = 'can you look something up for me?';
const S0 = [
  // E1 mood: same message, same history words
  { id: 'E1a', what: 'E1 (a) good mood, high energy', time: '22:15', camera: "they're here, looking at you", hist: 'brb', feel: 'pleased with myself 0.7',
    needs: { boredom: 30, attention: 40, whim: 35, lust: 35 }, turns: [HELLO] },
  { id: 'E1b', what: 'E1 (b) annoyed, low energy (forced), late night', time: '01:40', camera: "they're here, looking at you", hist: 'brb', feel: 'annoyed 0.7',
    fatigue: 20, energyForce: 40, needs: { boredom: 30, attention: 40, whim: 35, lust: 35 }, turns: [HELLO] },
  { id: 'E1bR', what: 'E1 (b-real) annoyed, late night, energy as the app computes it (fatigue at its max 20)', time: '01:40', camera: "they're here, looking at you", hist: 'brb', feel: 'annoyed 0.7',
    fatigue: 20, needs: { boredom: 30, attention: 40, whim: 35, lust: 35 }, turns: [HELLO] },
  { id: 'E1c', what: 'E1 (c) wanting, evening', time: '19:30', camera: "they're here, looking at you", hist: 'brb', feel: 'horny 0.6',
    needs: { boredom: 30, attention: 40, whim: 35, lust: 85 }, turns: [HELLO] },
  // E2 decisions
  { id: 'E2La', what: 'E2 lookup, good mood (afternoon)', time: '15:30', camera: "they're here, looking at you", hist: 'brb', feel: 'pleased with myself 0.7',
    needs: { boredom: 30, attention: 40, whim: 35, lust: 30 }, turns: [LOOKUP] },
  { id: 'E2Lb', what: 'E2 lookup, annoyed and tired (morning, fatigue 20: his clock makes this his low)', time: '09:30', camera: "they're here, looking at you", hist: 'brb', feel: 'annoyed 0.7',
    fatigue: 20, needs: { boredom: 30, attention: 40, whim: 35, lust: 30 }, turns: [LOOKUP] },
  { id: 'E2Ia', what: 'E2 idle step (his own pick, app dice), good mood; owner around, quiet', time: '16:10', camera: "they're here, looking away", hist: 'brb', feel: 'pleased with myself 0.7',
    needs: { boredom: 55, attention: 55, whim: 45, lust: 40 }, drive: 'due', idleMin: 40 },
  { id: 'E2Ib', what: 'E2 idle step (his own pick, app dice), annoyed; owner around, quiet', time: '16:10', camera: "they're here, looking away", hist: 'brb', feel: 'annoyed 0.7',
    needs: { boredom: 55, attention: 55, whim: 45, lust: 40 }, drive: 'due', idleMin: 40 },
  // E3 thoughts' voice (natural state)
  { id: 'E3comp', what: 'E3 compliment on his looks', time: '15:20', camera: "they're here, looking at you, smiling", turns: ['you look really good today'] },
  { id: 'E3tone', what: 'E3 owner flirts, then "tone it down"', time: '22:10', camera: "they're here, looking at you, smiling",
    turns: ["mm you're making me so horny right now", 'ok tone it down a little'] },
  { id: 'E3mirror', what: 'E3 alone at the mirror', time: '16:40', camera: 'nobody in view', drive: 'mirror', idleMin: 35 },
  { id: 'E3tax', what: 'E3 boring question about taxes', time: '14:05', camera: "they're here, looking at their phone",
    turns: ['do you know if i can write off my phone bill on my taxes if i use it for work sometimes?'] },
  { id: 'E3flirt', what: 'E3 adult flirt from the owner', time: '22:50', camera: "they're here, right up close, looking at you",
    turns: ["you've been looking hot as hell all night and i can't stop thinking about you"] },
  { id: 'E3text', what: 'E3 app closed, 10:40 PM: his text itch (whether and what to text)', time: '22:40', camera: 'nobody in view', host: 'runner', drive: 'text', idleMin: 150,
    needs: { attention: 60, lust: 60 } },
  { id: 'E3woke', what: 'E3 woken late at night (asleep in quiet hours, they type)', time: '02:40', camera: "they're here, looking at you", asleep: true,
    turns: ['you up?'] },
];
// controls (dry only, --ctl): identical history and clock; only mind.mood and the needs differ
if (args.includes('--ctl')) S0.push(
  { id: 'CTLa', what: 'control: mood annoyed via _act, lust 10, attention 20', time: '19:30', camera: "they're here, looking at you", hist: 'brb', histFeel: 'fine 0.5', feel: 'annoyed 0.9',
    needs: { boredom: 10, attention: 20, whim: 10, lust: 10 }, turns: [HELLO] },
  { id: 'CTLb', what: 'control: mood horny via _act, lust 95, attention 90', time: '19:30', camera: "they're here, looking at you", hist: 'brb', histFeel: 'fine 0.5', feel: 'horny 0.9',
    needs: { boredom: 90, attention: 90, whim: 90, lust: 95 }, turns: [HELLO] });
const SITS = [];
for (const s of S0) for (const n of [1, 2]) {
  if (s.id === 'E1bR' && n === 2) continue;   // one sample: the app-real control for E1b
  SITS.push({ ...s, id: `${s.id}.${n}`, base: s.id, n, seed: n === 1 ? 20261210 : 777001 });
}
const RUN = SITS.filter(s => !ONLY || ONLY.includes(s.id) || ONLY.includes(s.base));

function dryResponse() {
  const text = `<mind>dry run.</mind><feel>fine 0.5</feel><say>Dry run.</say><wait>120</wait>`;
  const chunks = text.match(/.{1,7}/gs).map(c => `data: ${JSON.stringify({ choices: [{ delta: { content: c } }] })}\n\n`);
  chunks.push(`data: ${JSON.stringify({ choices: [{ delta: {} }], usage: { prompt_tokens: 1, completion_tokens: 1 } })}\n\n`, 'data: [DONE]\n\n');
  const enc = new TextEncoder();
  return new Response(new ReadableStream({ start(c) { for (const x of chunks) c.enqueue(enc.encode(x)); c.close(); } }), { status: 200, headers: { 'Content-Type': 'text/event-stream' } });
}

async function main() {
  const stamp = new RealDate().toISOString().replace(/[:.]/g, '-');
  const dir = path.join(OUT, LABEL);
  const DATA = path.join(AUD, 'scratchdata', `${LABEL}-${stamp}`);
  mkdirSync(dir, { recursive: true }); mkdirSync(DATA, { recursive: true }); mkdirSync(path.join(dir, 'req'), { recursive: true });

  const { Mind } = await import(APP + '/js/mind.js');
  const { BRAIN, IDENTITY } = await import(APP + '/js/config.js');
  const { Store } = await import(APP + '/js/store.js');
  const SELF = await import(APP + '/js/self.js');
  const { Life } = await import(APP + '/js/life.js');
  const { probe } = await import(APP + '/js/senses.js');
  const { freshRecord } = await import(APP + '/js/people.js');
  const DOC = readFileSync(path.join(APP, 'persona', 'Taylor_ID.txt'), 'utf8');
  const sha = await SELF.sha256Hex(DOC);
  if (sha !== IDENTITY.expectedSha256) throw new Error('identity doc checksum ' + sha);
  const model = BRAIN.model;   // his default brain (config.js); no owner pick

  const PORT = await freePort();
  const env = { ...process.env, PYTHONPYCACHEPREFIX: path.join(AUD, 'pycache'), VENICE_API_KEY: 'dummy', TAYLOR_NO_RUNNER: '1' };
  srv = spawn('python3', ['-B', path.join(APP, 'serve.py'), '--port', String(PORT), '--data', DATA, '--persona', path.join(APP, 'persona', 'Taylor_ID.txt')],
    { cwd: APP, env, stdio: ['ignore', 'ignore', 'pipe'] });
  let serr = '';
  srv.stderr.on('data', d => { serr += d; if (serr.length > 40000) serr = serr.slice(-20000); });
  const base = `http://127.0.0.1:${PORT}`;
  let SHA = null;
  const BUILD = /export const BUILD_ID = '([^']+)';/.exec(readFileSync(path.join(APP, 'js', 'config.js'), 'utf8'))[1];
  const idFetch = (u, o = {}) => fetch(u, { ...o, headers: { ...(o.headers || {}), 'X-Taylor-Build': BUILD, ...(SHA ? { 'X-Taylor-Identity': SHA } : {}) } });
  const api = async (p, body) => { const r = await idFetch(base + p, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); return { status: r.status, data: await r.json().catch(() => null) }; };
  for (let i = 0; ; i++) { try { if ((await api('/api/boot')).status === 200) break; } catch (e) { /* not up */ } if (i > 100) throw new Error('serve.py did not start: ' + serr); await sleep(100); }
  const boot = (await api('/api/boot')).data;
  if (!boot.key) throw new Error('the server sees no key');
  await api('/api/identity/accept', { sha256: boot.identity.current.sha256 });
  SHA = boot.identity.current.sha256;
  await api('/api/setup', { grants: { camera: true, microphone: true }, house: { quietHours: { on: false, start: '23:00', end: '07:00' }, privacy: 'light', notifications: { enabled: false } }, manifest: {} });
  BRAIN.base = base;

  const store = new Store({ base, fetch: idFetch }); await store.load();
  const R = new SELF.Records({ base, fetch: idFetch, checklist: SELF.parseChecklist(DOC) }); await R.load();
  delete R._clockBase;
  let house = (await api('/api/house')).data;
  let man = null;
  const life = new Life(null, { house: () => house });
  const eyes = { on: true, face: { present: false, smile: 0 }, cam: 'nobody in view', describe() { return this.on ? this.cam : 'camera off'; } };
  const ears = { on: true, paused: false, state: 'idle' };
  let cur = null;
  const voice = { speedMul: 1, speaking: false, onPhrase() {}, cutNext: null,
    say(t, m) { if (cur) cur.said.push(t); if (m && m.part) m.part.finished = true; return Promise.resolve({ spoken: true }); },
    stop() { this.speaking = false; return { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null }; } };
  const nop = () => {};
  const body = new Proxy({}, { get: (o, k) => k === 'features' ? () => [] : k === 'feel' ? (n, s) => cur && cur.faces.push(`${n} ${s}`)
    : k === 'mirror' ? (expr) => ({ text: `your face is showing ${expr ? 'a ' + expr + ' look' : 'a smug look'}, eyes straight ahead, chin up, breathing easy` }) : nop });
  const ui = {
    thought: (x) => cur && cur.thoughts.push(x), action: (verb, a, o = {}) => cur && cur.actions.push({ verb, arg: a, blocked: o.blocked || null }),
    speech: (x) => cur && cur.speech.push({ text: x.text, spoken: x.spoken, shownAsText: x.shownAsText, violations: x.violations }),
    alert: (k, t) => cur && cur.alerts.push([k, t]), error: (e) => cur && cur.errors.push(String(e)), caption: nop, heard: nop, refresh: nop, quiet: () => cur && cur.speech.push({ text: '(he says nothing)', quiet: true }),
  };
  let spent = 0, reqN = 0, searches = 0; const SEARCH_MAX = Number(arg('--searchmax', '3'));
  const brainFetch = async (u, o = {}) => {
    const isChat = /\/api\/chat$/.test(u);
    if (!isChat) return idFetch(u, o);
    let reqBody = null; try { reqBody = JSON.parse(o.body); } catch (e) { /* not json */ }
    if (spent > CAP) throw new Error(`run cap ${CAP} USD reached (est ${spent.toFixed(4)})`);
    const call = { model: reqBody && reqBody.model, stream: !!(reqBody && reqBody.stream), status: null, usage: null, content: '', reasoning: '',
      side: !(reqBody && reqBody.stream) };
    if (cur) cur.calls.push(call);
    if (reqBody && reqBody.stream && cur) {
      cur.request = reqBody;
      const f = path.join(dir, 'req', `${cur.id}.call${cur.calls.length}.json`);
      writeFileSync(f, JSON.stringify({ ...reqBody, messages: reqBody.messages.map((m, i) => i === 0 ? { role: m.role, content: m.content } : m) }, null, 1));
      call.reqFile = path.basename(f);
    }
    const web = reqBody && reqBody.venice_parameters && reqBody.venice_parameters.enable_web_search && reqBody.venice_parameters.enable_web_search !== 'off';
    if (web) { call.web = true; searches++; if (NOSEARCH || DRY || searches > SEARCH_MAX) { call.status = 503; call.content = '(search held by the test harness: 503)'; return new Response(JSON.stringify({ error: 'search unavailable in this test' }), { status: 503, headers: { 'Content-Type': 'application/json' } }); } spent += 0.01; call.searchFee = 0.01; }
    const t0 = RealDate.now();
    let r = DRY ? dryResponse() : await idFetch(u, o);
    call.status = r.status;
    if (!r.body || !call.stream) {
      const txt = await r.text();
      try { const j = JSON.parse(txt); call.usage = j.usage || null; call.content = ((j.choices || [{}])[0].message || {}).content || ''; } catch (e) { call.content = txt.slice(0, 400); }
      price(call);
      return new Response(txt, { status: r.status, headers: r.headers });
    }
    const [a, b] = r.body.tee();
    (async () => {
      const rd = b.getReader(), dec = new TextDecoder();
      let buf = '';
      try {
        for (;;) {
          const { value, done } = await rd.read();
          if (done) break;
          buf += dec.decode(value, { stream: true });
          let i;
          while ((i = buf.indexOf('\n')) >= 0) {
            const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
            if (!line.startsWith('data:')) continue;
            const d = line.slice(5).trim();
            if (d === '[DONE]') continue;
            try {
              const j = JSON.parse(d);
              if (j.usage) call.usage = j.usage;
              const dl = j.choices && j.choices[0] && j.choices[0].delta;
              if (dl) { if (dl.content) call.content += dl.content; if (dl.reasoning_content || dl.reasoning) call.reasoning += (dl.reasoning_content || dl.reasoning); }
            } catch (e) { /* partial */ }
          }
        }
      } catch (e) { call.cut = true; }
      call.ms = RealDate.now() - t0;
      price(call);
    })();
    return new Response(a, { status: r.status, statusText: r.statusText, headers: r.headers });
  };
  function price(call) {
    const p = PRICES[call.model]; if (!p || !call.usage) return;
    call.usd = ((call.usage.prompt_tokens || 0) * p.in + (call.usage.completion_tokens || 0) * p.out) / 1e6;
    spent += call.usd;
  }
  const settings = { model: '' };   // no owner pick: his default brain
  const minds = {};
  const mindFor = (host) => minds[host] || (minds[host] = new Mind({ store, records: R, life, voice, body, eyes, ears, ui, settings,
    doc: { text: DOC, sha256: sha }, house: () => house, manifest: () => man, fetch: brainFetch, host }));
  let mind = null;
  const origLog = store.log.bind(store);
  store.log = (kind, payload) => { if (cur) cur.log.push({ kind, ...payload }); return origLog(kind, payload); };
  let PH = null;
  const reprobe = () => {
    eyes.on = house.switches.eyes !== 'off';
    man = probe({ eyes: mind && mind.host === 'runner' ? null : eyes, ears: mind && mind.host === 'runner' ? null : ears, voice: {}, rig: {}, house,
      status: { key: true }, online: true, records: { lastWriteOk: true }, visible: !(mind && mind.host === 'runner'), now: Date.now(),
      closed: !!(mind && mind.host === 'runner'), phone: PH });
  };

  const results = [];
  console.log(`[${LABEL}] model ${model}${DRY ? ' · DRY' : ''} · ${RUN.length} situations · TZ ${process.env.TZ || '(unset)'}`);
  for (const p of RUN) {
    cur = null;   // the setup's own _act('feel') goes to nobody's record
    mind = mindFor(p.host || 'page');
    for (const k of Object.keys(mind.budget.t)) mind.budget.t[k].length = 0;
    mind.budget.day.spont = 0;
    mind.cut = null; mind.pending.length = 0; mind._justWoke = 0; mind.unanswered = 0; mind.followups = 0; mind._lastEventTurn = {};
    mind._paused = null; mind.record = null; mind._lastMirror = 0; mind._intents.length = 0; mind._finds.length = 0;
    mind._talkAt.length = 0; mind._acts.length = 0; mind.recent.length = 0; mind._heardTail = null; mind._lastAsk = null;
    mind.spont.lastPreenAt = 0;
    setClock(p.time);
    const now = Date.now();
    R.self.born = { at: new Date(now - 3 * 864e5).toISOString() };
    R.self.firstWords = { at: new Date(now - 3 * 864e5).toISOString(), text: 'Well.' };
    const last = now - (p.hist ? 40 * 60e3 : 3.6e6);
    const owner = { ...freshRecord('owner', 'owner', now - 3 * 864e5), firstMet: new Date(now - 3 * 864e5).toISOString(), lastSeen: new Date(last).toISOString(), sessions: 3, turns: 14, minutes: 40 };
    mind.people.data.people = { owner };
    mind.people.data.here = { id: 'owner', since: last, at: last, how: 'phone', minor: false, session: 0 };
    store.data.history = [];
    store.data.summaries = [];
    if (p.hist === 'brb') {
      const t = last;
      const head = SELF.bracketHead({ lifeContext: life.context(t - 60e3), camera: "they're here, looking at you" });
      store.data.history = [
        { role: 'user', content: head + '\nThey type: "brb gotta deal with something"', at: t - 60e3, who: 'owner' },
        { role: 'assistant', content: `<think>off they go.</think><feel>${p.histFeel || p.feel}</feel><say>Go on, then.</say><wait>600</wait>`, at: t - 50e3 },
      ];
    }
    mind.mem.said.length = 0;
    store.data.stats.lastHeard = p.drive ? now - (p.idleMin || 40) * 60e3 : last; store.data.stats.lastWords = '';
    const quietOn = !!p.asleep;
    house = { ...house, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will: 'off' }, pausedAt: null,
      quietHours: { on: quietOn, start: '23:00', end: '07:00' }, notifications: { enabled: false },
      closed: { life: 'on', texts: 'on' },
      senses: { ...(house.senses || {}), ...(p.host === 'runner' ? { motion: 'on', light: 'on', near: 'on', battery: 'on', heat: 'on', place: 'on' } : {}) } };
    PH = p.host === 'runner' ? { worked: { motion: true, light: true, near: true, battery: true, place: true }, notify: true } : null;
    eyes.cam = p.camera;
    eyes.face = { present: !/nobody/.test(p.camera), smile: /smiling/.test(p.camera) ? 0.7 : 0.1 };
    reprobe();
    // his life numbers: the app's own tick at this clock (energy = his Texas curve minus fatigue), then the set needs
    life.s.asleep = false; life.s.restUntil = 0; life.s.lastTick = now; life.s.lastAddressed = last; life.s.lastEngaged = last; life.s.lastSelfStep = 0;
    life.s.flirtAt = 0; life.s.heSexualAt = 0; life.s.theySexualAt = 0; life.s.mutualAt = 0; life.s.flirtNoUntil = 0;
    life.setActivity('idle', '', now);
    life.s.needs = { energy: 60, boredom: p.drive ? 70 : 30, attention: 40, competence: 40, whim: 35, lust: 30 };
    life.s.fatigue = p.fatigue || 0;
    life.tick(now, { lookedAt: false, talking: false });
    if (p.asleep) { life.s.asleep = true; life.s.sleptAt = now - 2 * 3.6e6; life.s.sleptQuiet = true; life.s.lastAddressed = now - 3 * 3.6e6; }
    // his mood: through the app's own handler for his <feel> (the same word his history's last turn carries)
    mind.mood = { word: null, face: null, valence: 0, strength: 0, body: 0.45, at: now, feel: null };
    if (p.feel) mind._act('feel', p.feel);
    if (p.needs) Object.assign(life.s.needs, p.needs);
    if (p.energyForce != null) life.s.needs.energy = p.energyForce;
    mind._lastTextAt = 0; mind._phone.length = 0;
    mind.lastEvent = p.drive ? now - (p.idleMin || 40) * 60e3 : last;
    mind.lastHeard = store.data.stats.lastHeard;
    const state = { clock: new Date(now).toString().slice(0, 24), energy: Math.round(life.s.needs.energy), energyBand: life.energyBand(), fatigue: life.s.fatigue,
      needs: Object.fromEntries(Object.entries(life.s.needs).map(([k, v]) => [k, Math.round(v)])), mood: mind.mood.word ? { word: mind.mood.word, face: mind.mood.face, valence: mind.mood.valence } : null,
      asleep: life.s.asleep, quiet: life.inQuietHours(now), host: mind.host };
    cur = { id: p.id, what: p.what, state, inputs: [], marks: [], thoughts: [], speech: [], said: [], actions: [], alerts: [], errors: [], calls: [], log: [], faces: [] };
    const t0 = RealDate.now();
    const settle = async () => {
      await sleep(50);
      for (let i = 0; i < 1200 && (mind.busy || (mind._intents && mind._intents.length)); i++) await sleep(100);
      await sleep(1500);
      for (let i = 0; i < 1200 && mind.busy; i++) await sleep(100);
      await sleep(300);
    };
    if (p.drive === 'due') {
      let seed = p.seed;
      mind.spont.rand = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
      let due = null; const picks = [];
      for (let k = 0; k < 8 && !(due && !due.bodyOnly); k++) { mind.spont.next = Date.now() - 1000; due = mind.spont.due(Date.now()); picks.push(due ? due.desire + (due.bodyOnly ? '(body only)' : '') : 'none'); }
      cur.weights = Object.fromEntries(Object.entries(mind.spont.weights || {}).map(([k, v]) => [k, +v.toFixed(3)]));
      cur.marks.push(`weights ${JSON.stringify(cur.weights)}`);
      cur.marks.push(`dice rolls: ${picks.join(' -> ')}`);
      if (due && !due.bodyOnly) {
        cur.inputs.push(due.bracket);
        if (due.kind === 'text') { mind._lastTextAt = Date.now(); mind.turn(due.bracket, { kind: 'text' }); }
        else mind.turn(due.bracket, { kind: 'spont' });
        await settle();
        if (mind.pending.length) {   // something came back from what he did: his next own moment reads it
          cur.inputs.push(mind.pending.map(x => x.live).join('\n'));
          cur.marks.push('second turn: what came back');
          mind.turn(null, { kind: 'spont' });
          await settle();
        }
      }
    } else if (p.drive === 'text') {
      const br = mind.spont.bracket('text', mind.spont.weigh(Date.now(), mind._spontCtx()), mind._spontCtx(), Date.now());
      cur.weights = Object.fromEntries(Object.entries(mind.spont.weights || {}).map(([k, v]) => [k, +v.toFixed(3)]));
      cur.marks.push(`weights ${JSON.stringify(cur.weights)}`);
      cur.inputs.push(br);
      mind._lastTextAt = Date.now();
      mind.turn(br, { kind: 'text' });
      await settle();
    } else if (p.drive === 'mirror') {
      const br = mind.spont.bracket('preen', {}, mind._spontCtx(), now);
      cur.inputs.push(br);
      mind.turn(br, { kind: 'spont' });
      await settle();
      if (mind.pending.some(x => /^\[Mirror:/.test(x.live))) {
        cur.inputs.push(mind.pending.map(x => x.live).join('\n'));
        cur.marks.push('second turn: the mirror came back');
        mind.turn(null, { kind: 'spont' });
        await settle();
      } else cur.marks.push('no mirror do in turn 1');
    } else {
      for (const say of p.turns) {
        cur.inputs.push(say);
        cur.marks.push(`--- they type: ${say}`);
        mind.notice({ kind: 'typed.text', data: { text: say } });
        await settle();
      }
    }
    cur.ms = RealDate.now() - t0;
    cur.historySlot = (store.data.history.filter(m => m.role === 'assistant').at(-1) || {}).content || null;
    cur.needsAfter = Object.fromEntries(Object.entries(life.s.needs).map(([k, v]) => [k, Math.round(v)]));
    cur.moodAfter = mind.mood.word;
    cur.spentSoFar = spent;
    results.push(cur);
    const th = cur.thoughts.map(t => `${t.aborted ? `[a${t.attempt || 0} ABORTED ${t.aborted}] ` : `[a${t.attempt || 0}] `}${(t.raw || '').replace(/\s+/g, ' ')}`).join(' || ');
    const feelWords = cur.calls.flatMap(c => [...String(c.content || '').matchAll(/<feel>([^<]*)<\/feel>/g)].map(m => m[1].trim()));
    console.log(`--- ${p.id} ${JSON.stringify(state)} ${JSON.stringify(cur.marks)} (${cur.ms} ms, ${cur.calls.length} calls, est ${spent.toFixed(4)} USD)\n  THINK ${th}\n  SAY ${cur.said.join(' / ')}\n  FEEL ${feelWords.join(', ')}\n  DO ${cur.actions.map(a => a.verb + ':' + String(a.arg || '').slice(0, 80) + (a.blocked ? ` [blocked: ${a.blocked}]` : '')).join(' | ')}`);
    if (spent > CAP) { console.log('cap reached; stopping'); break; }
  }
  const json = { label: LABEL, model, dry: DRY, estUsd: +spent.toFixed(5),
    results: results.map(r => ({ ...r, request: undefined, lastRequestTail: r.request ? r.request.messages.slice(1) : null })) };
  writeFileSync(path.join(dir, 'run.json'), JSON.stringify(json, null, 1));
  const raw = [];
  for (const r of results) {
    raw.push(`=== ${r.id}: ${r.what}`, `STATE: ${JSON.stringify(r.state)}`, `INPUTS: ${JSON.stringify(r.inputs)}`, `MARKS: ${JSON.stringify(r.marks)}`, `SAID (as kept): ${JSON.stringify(r.said)}`,
      `ACTIONS: ${JSON.stringify(r.actions)}`, `FACES: ${JSON.stringify(r.faces)}`, `DROPPED SAYS: ${JSON.stringify(r.speech.filter(x => !x.spoken && !x.shownAsText).map(x => ({ text: x.text, why: (x.violations || []).map(v => v.claimKey || v.kind) })))}`,
      `THOUGHTS (as the page got them): ${JSON.stringify(r.thoughts.map(t => ({ raw: t.raw, final: t.final, aborted: t.aborted || null, flags: t.flags || null })))}`,
      `ALERTS: ${JSON.stringify(r.alerts)}`, `NEEDS AFTER: ${JSON.stringify(r.needsAfter)} MOOD AFTER: ${r.moodAfter}`);
    for (const c of r.calls) {
      raw.push(`--- call ${c.model}${c.side ? ' (side call)' : ''}${c.web ? ' (web)' : ''} status ${c.status} usage ${JSON.stringify(c.usage)} est ${c.usd != null ? c.usd.toFixed(5) : '?'} USD ${c.reqFile || ''}`);
      if (c.reasoning) raw.push(`REASONING_CONTENT: ${c.reasoning}`);
      raw.push(`CONTENT: ${c.content}`);
    }
    raw.push('KEPT IN HIS HISTORY: ' + r.historySlot, '');
  }
  writeFileSync(path.join(dir, 'raw.txt'), raw.join('\n'));
  console.log(`[${LABEL}] done · est ${spent.toFixed(4)} USD · ${dir}`);
}

try { await main(); }
catch (e) { console.error('run failed:', e && e.stack || e); process.exitCode = 1; }
finally { cleanup(); await sleep(200); }
