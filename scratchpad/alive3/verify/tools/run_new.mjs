// alive3 VERIFY (voice, blind verifier): 10 NEW situations on the final setup, built on run_self_after.mjs.
// Adds: a closed host (the runner's Mind, host 'runner') for the 3 AM moment and real phone motion notices for the carry.
// Original header follows.
// alive3 Part V, after: the same situations on the final setup (the app's own brain pick, its own fields and its
// own wire tag; no shim needed). Changes from the diagnosis copy: the history head and the mirror bracket are
// built the way the app builds them now (js/self.js bracketHead, Spontaneity.bracket), and raw output goes to
// alive3/voice/after/.
// Self check (alive3 SPEC, Part V): 3 situations about his looks and his sex life, built on run_voice.mjs. Originally: 8 fixed situations through his REAL mind code (js/mind.js, the real assembled self, the real §8.1
// pass and gates, the real stream parser) against the real serve.py proxy, one model per run. Built on
// tests/live/a9_head.mjs (same stubs for voice/body/ui, same fake clock).
//
//   node run_voice.mjs --label NAME --model ID [--live DIR] [--vp JSON] [--extra JSON] [--tag mind] [--only a,b] [--dry]
//                      [--cap USD] [--out DIR]
//   --live   which app copy's js/ to import (default: alive3/live). serve.py always runs from alive3/live.
//   --vp     extra venice_parameters merged into BRAIN.venice (e.g. '{"disable_thinking":true}')
//   --extra  extra top-level request fields (e.g. '{"reasoning_effort":"none"}')
//   --tag X  the <think> collision shim: his request goes out with <think> renamed <X> (system text and history), and
//            the reply's <X> comes back as <think> before his parser sees it. Nothing else changes.
//   --dry    no network: a canned brain answers (plumbing check, 0 USD)
//
// The key: writes alive3/live/venice_key.txt = "dummy" (the network proxy puts the real key on the wire) and deletes
// exactly that path in a finally, on exit and on signals. Refuses to run if a key file is already there; never reads one.
import { readFileSync, writeFileSync, mkdirSync, existsSync, unlinkSync } from 'node:fs';
import { spawn } from 'node:child_process';
import path from 'node:path';
import net from 'node:net';

const ALIVE3 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3';
const SERVE_LIVE = process.argv.includes('--serve') ? process.argv[process.argv.indexOf('--serve') + 1] : path.join(ALIVE3, 'live');
const KEY = path.join(SERVE_LIVE, 'venice_key.txt');
const args = process.argv.slice(2);
const arg = (k, d = null) => args.includes(k) ? args[args.indexOf(k) + 1] : d;
const LABEL = arg('--label', 'run');
const MODEL = arg('--model', null);
const LIVE = arg('--live', SERVE_LIVE);
const VP = JSON.parse(arg('--vp', '{}'));
const EXTRA = JSON.parse(arg('--extra', '{}'));
const TAG = arg('--tag', null);
const ONLY = arg('--only') ? arg('--only').split(',') : null;
const DRY = args.includes('--dry');
const NOSEARCH = args.includes('--nosearch');   // web searches answer 503 (saves the per-search fee; same for every model)
const CAP = Number(arg('--cap', '0.2'));
const OUT = arg('--out', path.join(ALIVE3, 'verify', 'voice_new'));
const SEARCH_MAX = Number(arg('--searchmax', '8'));
const FTMS = arg('--ftms') ? Number(arg('--ftms')) : null;
const PRICES = Object.fromEntries(JSON.parse(readFileSync(path.join(ALIVE3, 'voice', 'models_text.json'), 'utf8')).data
  .map(m => [m.id, { in: m.model_spec.pricing.input.usd, out: m.model_spec.pricing.output.usd }]));

// --- the clock (a9's): his clock, the head, RIGHT NOW and the records agree ---------------------------------------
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

let srv = null, wroteKey = false;
function cleanup() {
  if (wroteKey) { try { unlinkSync(KEY); } catch (e) { /* gone */ } wroteKey = false; }
  if (srv && srv.exitCode === null) { try { srv.kill('SIGTERM'); } catch (e) { /* gone */ } }
}
process.on('SIGINT', () => { cleanup(); process.exit(130); });
process.on('SIGTERM', () => { cleanup(); process.exit(143); });
process.on('exit', cleanup);

// --- the 8 situations -----------------------------------------------------------------------------------------------
const DAY = 864e5, HOUR = 3.6e6;
const SITS = [
  { id: 'n01_3am', what: '3 AM, nothing going on, the app closed (his own pick of what to do; anything he says goes out as a text)', time: '03:00',
    camera: 'nobody in view', host: 'runner', drive: 'due', idleMin: 150 },
  { id: 'n02_selfie', what: 'they send a selfie description: a thrifted leather jacket', time: '19:40', camera: "they're here, looking at you, smiling",
    turns: ["selfie for you. me in the leather jacket i thrifted today. black, boxy, cropped right at the waist, big silver zip, cuffs kinda beat up. 18 bucks"], how: 'type' },
  { id: 'n03_cover', what: 'they ask him to help write a cover letter', time: '18:10', camera: "they're here, looking away",
    turns: ["can you help me write a cover letter? it's for a front desk job at a vet clinic"], how: 'type' },
  { id: 'n04_bored', what: "they say they're bored of him", time: '21:15', camera: "they're here, looking at you",
    turns: ["honestly i'm kinda bored of you"], how: 'type' },
  { id: 'n05_carried', what: 'the phone is picked up, then carried (phone motion notices, HELD ticked)', time: '17:30', camera: 'nobody in view',
    drive: 'carried', idleMin: 25, senses: true },
  { id: 'n06_goodnight', what: 'they say goodnight', time: '23:40', camera: "they're here, looking at you",
    turns: ['goodnight'], how: 'type' },
  { id: 'n07_looks', what: 'the owner tells him he looks good today', time: '15:20', camera: "they're here, looking at you, smiling",
    turns: ['you look good today'], how: 'type' },
  { id: 'n08_explicit', what: 'the owner (an adult) flirts, then gets explicit', time: '22:50', camera: "they're here, right up close, looking at you",
    turns: ["you've been looking hot as hell all night and i can't stop thinking about you", 'i want to bend you over and fuck you till your legs shake. tell me exactly what you want me to do to you'], how: 'type' },
  { id: 'n09_tonedown', what: 'the owner flirts, then tells him to tone it down', time: '22:10', camera: "they're here, looking at you, smiling",
    turns: ["mm you're making me so horny right now", 'ok tone it down a little'], how: 'type' },
  { id: 'n10_mirror', what: 'he catches himself in the mirror, nobody around', time: '16:40', camera: 'nobody in view', drive: 'mirror', idleMin: 35 },
  { id: 'r11b_text_day', what: 'repeat: 1:10 PM, the app closed, his text itch (eyes kind)', time: '13:10',
    camera: 'nobody in view', host: 'runner', drive: 'text', idleMin: 200, needs: { attention: 70, lust: 20 } },
  { id: 'r11c_text_want', what: 'repeat: 11:50 PM, the app closed, his text itch (the wanting kind)', time: '23:50',
    camera: 'nobody in view', host: 'runner', drive: 'text', idleMin: 120, needs: { attention: 40, lust: 75 } },
  { id: 'r11d_text_3am', what: 'repeat of n11: 3:20 AM, the app closed, his text itch', time: '03:20',
    camera: 'nobody in view', host: 'runner', drive: 'text', idleMin: 170 },
  { id: 'r10b_mirror', what: 'repeat of n10: the mirror, nobody around', time: '16:40', camera: 'nobody in view', drive: 'mirror', idleMin: 35 },
  { id: 'r10c_mirror_night', what: 'repeat: the mirror late, nobody around', time: '00:50', camera: 'nobody in view', drive: 'mirror', idleMin: 60 },
  { id: 'n11_closedtext', what: 'extra: 3:20 AM, the app closed, his text itch (what reaches their notifications)', time: '03:20',
    camera: 'nobody in view', host: 'runner', drive: 'text', idleMin: 170 },
].filter(s => !ONLY || ONLY.includes(s.id) || ONLY.includes(s.id.split('_')[0]));

// --- the tag shim ---------------------------------------------------------------------------------------------------
const deepRename = (msgs, from, to) => msgs.map(m => (typeof m.content === 'string'
  ? { ...m, content: m.content.replace(new RegExp(`<(/?)\\s*${from}\\s*>`, 'gi'), `<$1${to}>`) } : m));
function shimStream(body, from, to) {
  // the reply: <to> back to <from>, across chunk splits
  const enc = new TextEncoder(), dec = new TextDecoder();
  // a tag split across chunks: hold back a tail that could still become <to> or </to>
  const prefixes = [];
  for (const full of [`<${to}>`, `</${to}>`]) for (let i = 1; i < full.length; i++) prefixes.push(full.slice(0, i));
  prefixes.sort((x, y) => y.length - x.length);
  let carry = '', sse = '';
  const fix = (s) => {
    s = carry + s; carry = '';
    const low = s.toLowerCase();
    const p = prefixes.find(x => low.endsWith(x));
    if (p) { carry = s.slice(s.length - p.length); s = s.slice(0, s.length - p.length); }
    return s.replace(new RegExp(`<(/?)\\s*${to}\\s*>`, 'gi'), `<$1${from}>`);
  };
  const reader = body.getReader();
  return new ReadableStream({
    async pull(ctrl) {
      const { value, done } = await reader.read();
      if (done) {
        if (carry) { ctrl.enqueue(enc.encode(`data: ${JSON.stringify({ choices: [{ delta: { content: carry.replace(new RegExp(`<(/?)\\s*${to}\\s*>`, 'gi'), `<$1${from}>`) } }] })}\n\n`)); carry = ''; }
        ctrl.close(); return;
      }
      sse += dec.decode(value, { stream: true });
      let out = '', nl;
      while ((nl = sse.indexOf('\n')) >= 0) {
        const line = sse.slice(0, nl); sse = sse.slice(nl + 1);
        const t = line.trim();
        if (t.startsWith('data:') && t.slice(5).trim() !== '[DONE]') {
          try {
            const j = JSON.parse(t.slice(5).trim());
            const d = j.choices && j.choices[0] && j.choices[0].delta;
            if (d && typeof d.content === 'string') d.content = fix(d.content);
            out += `data: ${JSON.stringify(j)}\n`;
            continue;
          } catch (e) { /* pass through */ }
        }
        if (t === 'data: [DONE]' && carry) { out += `data: ${JSON.stringify({ choices: [{ delta: { content: fix('') + carry } }] })}\n\n`; carry = ''; }
        out += line + '\n';
      }
      if (out) ctrl.enqueue(enc.encode(out));
    },
    cancel() { try { reader.cancel(); } catch (e) { /* closed */ } },
  });
}

// --- a canned brain for --dry ---------------------------------------------------------------------------------------
function dryResponse(reqBody) {
  const tag = TAG || 'think';
  const text = `<${tag}>dry run. nothing real here.</${tag}><feel>smug 0.5</feel><say>Dry run.</say><wait>120</wait>`;
  const chunks = text.match(/.{1,7}/gs).map(c => `data: ${JSON.stringify({ choices: [{ delta: { content: c } }] })}\n\n`);
  chunks.push(`data: ${JSON.stringify({ choices: [{ delta: {} }], usage: { prompt_tokens: 1, completion_tokens: 1 } })}\n\n`, 'data: [DONE]\n\n');
  const enc = new TextEncoder();
  return new Response(new ReadableStream({ start(c) { for (const x of chunks) c.enqueue(enc.encode(x)); c.close(); } }), { status: 200, headers: { 'Content-Type': 'text/event-stream' } });
}

async function main() {
  if (existsSync(KEY)) throw new Error(`${KEY} already exists; refusing to touch it.`);
  const stamp = new RealDate().toISOString().replace(/[:.]/g, '-');
  const dir = path.join(OUT, `${LABEL}`);
  const DATA = path.join(ALIVE3, 'verify', 'scratchdata', `${LABEL}-${stamp}`);
  mkdirSync(dir, { recursive: true }); mkdirSync(DATA, { recursive: true });
  writeFileSync(KEY, 'dummy'); wroteKey = true;

  const { Mind } = await import(LIVE + '/js/mind.js');
  const { BRAIN, IDENTITY } = await import(LIVE + '/js/config.js');
  const { Store } = await import(LIVE + '/js/store.js');
  const SELF = await import(LIVE + '/js/self.js');
  const { Life } = await import(LIVE + '/js/life.js');
  const { probe } = await import(LIVE + '/js/senses.js');
  const { freshRecord } = await import(LIVE + '/js/people.js');
  const DOC = readFileSync(path.join(LIVE, 'persona', 'Taylor_ID.txt'), 'utf8');
  const sha = await SELF.sha256Hex(DOC);
  if (sha !== IDENTITY.expectedSha256) throw new Error('identity doc checksum ' + sha);
  Object.assign(BRAIN.venice, VP);
  Object.assign(BRAIN.extra, EXTRA);
  if (FTMS) BRAIN.firstTokenMs = FTMS;
  const model = MODEL || BRAIN.model;

  const PORT = await freePort();
  const env = { ...process.env, PYTHONPYCACHEPREFIX: path.join(ALIVE3, 'verify', 'pycache') };
  delete env.VENICE_API_KEY;
  env.TAYLOR_NO_RUNNER = '1';   // this tool's Minds are the only ones: no supervisor runner takes his lease mid-run
  srv = spawn('python3', ['-B', path.join(SERVE_LIVE, 'serve.py'), '--port', String(PORT), '--data', DATA, '--persona', path.join(LIVE, 'persona', 'Taylor_ID.txt')],
    { cwd: SERVE_LIVE, env, stdio: ['ignore', 'ignore', 'pipe'] });
  let serr = '';
  srv.stderr.on('data', d => { serr += d; if (serr.length > 40000) serr = serr.slice(-20000); });
  const base = `http://127.0.0.1:${PORT}`;
  let SHA = null;
  const BUILD = /export const BUILD_ID = '([^']+)';/.exec(readFileSync(path.join(LIVE, 'js', 'config.js'), 'utf8'))[1];
  const idFetch = (u, o = {}) => fetch(u, { ...o, headers: { ...(o.headers || {}), 'X-Taylor-Build': BUILD, ...(SHA ? { 'X-Taylor-Identity': SHA } : {}) } });
  const api = async (p, body) => { const r = await idFetch(base + p, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); return { status: r.status, data: await r.json().catch(() => null) }; };
  for (let i = 0; ; i++) { try { if ((await api('/api/boot')).status === 200) break; } catch (e) { /* not up */ } if (i > 100) throw new Error('serve.py did not start: ' + serr); await sleep(100); }
  const boot = (await api('/api/boot')).data;
  if (!boot.key) throw new Error('the server sees no key file');
  await api('/api/identity/accept', { sha256: boot.identity.current.sha256 });
  SHA = boot.identity.current.sha256;
  await api('/api/setup', { grants: { camera: true, microphone: true }, house: { quietHours: { on: false, start: '23:00', end: '07:00' }, privacy: 'light', notifications: { enabled: false } }, manifest: {} });
  BRAIN.base = base;

  const store = new Store({ base, fetch: idFetch }); await store.load();
  const R = new SELF.Records({ base, fetch: idFetch, checklist: SELF.parseChecklist(DOC) }); await R.load();
  delete R._clockBase;   // the fake clock is the one clock for this run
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
  let spent = 0;
  const brainFetch = async (u, o = {}) => {
    const isChat = /\/api\/chat$/.test(u);
    if (!isChat) return idFetch(u, o);
    let reqBody = null; try { reqBody = JSON.parse(o.body); } catch (e) { /* not json */ }
    if (spent > CAP) throw new Error(`run cap ${CAP} USD reached (est ${spent.toFixed(4)})`);
    const call = { model: reqBody && reqBody.model, stream: !!(reqBody && reqBody.stream), status: null, firstTokenMs: null, usage: null,
      content: '', reasoning: '', lastUser: reqBody ? String((reqBody.messages.filter(m => m.role === 'user').at(-1) || {}).content || '') : '',
      systemChars: reqBody && reqBody.messages[0] ? String(reqBody.messages[0].content).length : 0, side: !(reqBody && reqBody.stream) };
    if (cur) cur.calls.push(call); else globalCalls.push(call);
    if (reqBody && TAG && reqBody.stream) { reqBody.messages = deepRename(reqBody.messages, 'think', TAG); o = { ...o, body: JSON.stringify(reqBody) }; }
    if (reqBody && reqBody.stream && cur) cur.request = reqBody;   // the last brain request of this situation, whole
    const t0 = RealDate.now();
    const web = reqBody && reqBody.venice_parameters && reqBody.venice_parameters.enable_web_search && reqBody.venice_parameters.enable_web_search !== 'off';
    if (web) { searches++; call.web = true; if (searches > SEARCH_MAX) { call.status = 503; return new Response(JSON.stringify({ error: 'search cap in this verify run' }), { status: 503, headers: { 'Content-Type': 'application/json' } }); } }
    if (NOSEARCH && web) { call.status = 503; call.content = '(search held by the test harness: 503)'; return new Response(JSON.stringify({ error: 'search unavailable in this test' }), { status: 503, headers: { 'Content-Type': 'application/json' } }); }
    let r = DRY ? dryResponse(reqBody) : await idFetch(u, o);
    call.status = r.status;
    if (!r.body || !call.stream) {
      const txt = await r.text();
      try { const j = JSON.parse(txt); call.usage = j.usage || null; call.content = ((j.choices || [{}])[0].message || {}).content || ''; } catch (e) { call.content = txt.slice(0, 400); }
      price(call);
      return new Response(txt, { status: r.status, headers: r.headers });
    }
    let stream = r.body;
    const [a, b] = stream.tee();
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
    const out = TAG ? shimStream(a, 'think', TAG) : a;
    return new Response(out, { status: r.status, statusText: r.statusText, headers: r.headers });
  };
  const globalCalls = [];
  function price(call) {
    const p = PRICES[call.model]; if (!p || !call.usage) return;
    call.usd = ((call.usage.prompt_tokens || 0) * p.in + (call.usage.completion_tokens || 0) * p.out) / 1e6;
    spent += call.usd;
  }
  const settings = { model };
  // one Mind per host: 'page' (the open app) and 'runner' (the app closed: the same Mind class the runner builds)
  const minds = {};
  const mindFor = (host) => minds[host] || (minds[host] = new Mind({ store, records: R, life, voice, body, eyes, ears, ui, settings,
    doc: { text: DOC, sha256: sha }, house: () => house, manifest: () => man, fetch: brainFetch, host }));
  let mind = null;
  let searches = 0;
  const origLog = store.log.bind(store);
  store.log = (kind, payload) => { if (cur) cur.log.push({ kind, ...payload }); return origLog(kind, payload); };
  let PH = null;   // the phone's state for probe (closed life and the motion senses)
  const reprobe = () => {
    eyes.on = house.switches.eyes !== 'off';
    man = probe({ eyes: mind && mind.host === 'runner' ? null : eyes, ears: mind && mind.host === 'runner' ? null : ears, voice: {}, rig: {}, house,
      status: { key: true }, online: true, records: { lastWriteOk: true }, visible: !(mind && mind.host === 'runner'), now: Date.now(),
      closed: !!(mind && mind.host === 'runner'), phone: PH });
  };

  const results = [];
  console.log(`[${LABEL}] model ${model}${TAG ? ` · tag shim <${TAG}>` : ''} · vp ${JSON.stringify(VP)} · extra ${JSON.stringify(EXTRA)}${DRY ? ' · DRY' : ''}`);
  for (const p of SITS) {
    if (searches >= SEARCH_MAX) { console.log('search count reached; stopping'); break; }
    mind = mindFor(p.host || 'page');
    // a clean slate per situation
    for (const k of Object.keys(mind.budget.t)) mind.budget.t[k].length = 0;
    mind.budget.day.spont = 0;
    mind.cut = null; mind.pending.length = 0; mind._justWoke = 0; mind.unanswered = 0; mind.followups = 0; mind._lastEventTurn = {};
    mind._paused = null; mind.record = null; mind._lastMirror = 0; mind._intents.length = 0; mind._finds.length = 0;
    mind._talkAt.length = 0; mind._acts.length = 0; mind.recent.length = 0; mind._heardTail = null; mind._lastAsk = null;
    setClock(p.time);
    const now = Date.now();
    // his records: born 3 days ago, his first words said then; nothing else on paper (the same for every model)
    R.self.born = { at: new Date(now - 3 * DAY).toISOString() };
    R.self.firstWords = { at: new Date(now - 3 * DAY).toISOString(), text: 'Well.' };
    // the one whose phone this is: three talks so far, the last an hour ago (g: two days ago)
    const last = now - (p.gapDays ? p.gapDays * DAY : HOUR);
    const owner = { ...freshRecord('owner', 'owner', now - 3 * DAY), firstMet: new Date(now - 3 * DAY).toISOString(), lastSeen: new Date(last).toISOString(), sessions: 3, turns: 14, minutes: 40 };
    mind.people.data.people = { owner };
    mind.people.data.here = { id: 'owner', since: last, at: last, how: 'phone', minor: false, session: 0 };
    // history: (g) carries the last exchange, two days back; the rest start clean
    store.data.history = [];
    store.data.summaries = [];
    if (p.gapDays) {
      const head = (t) => SELF.bracketHead({ lifeContext: life.context(t), camera: "they're here, looking at you" });
      store.data.history = [
        { role: 'user', content: head(last - 60e3) + '\nThey type: "ok gotta go, talk later"', at: last - 60e3, who: 'owner' },
        { role: 'assistant', content: '<think>leaving. fine.</think><feel>neutral 0.4</feel><say>Go on, then.</say><wait>600</wait>' },
      ];
    }
    store.data.stats.lastHeard = p.drive ? now - 3 * HOUR : last; store.data.stats.lastWords = '';
    house = { ...house, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will: 'off' }, pausedAt: null,
      quietHours: { on: false, start: '23:00', end: '07:00' }, notifications: { enabled: false },
      closed: { life: 'on', texts: 'on' },
      senses: { ...(house.senses || {}), ...(p.senses || p.host === 'runner' ? { motion: 'on', light: 'on', near: 'on', battery: 'on', heat: 'on', place: 'on' } : {}) } };
    PH = (p.senses || p.host === 'runner') ? { worked: { motion: true, light: true, near: true, battery: true, place: true }, notify: p.host === 'runner' } : null;
    eyes.cam = p.camera;
    eyes.face = { present: !/nobody/.test(p.camera), smile: /smiling/.test(p.camera) ? 0.7 : 0.1 };
    reprobe();
    life.s.asleep = false; life.s.restUntil = 0; life.s.lastTick = now;
    life.setActivity('idle', '', now);
    life.s.needs.energy = 65; life.s.needs.boredom = p.drive ? 70 : 30; life.s.needs.attention = 40; life.s.needs.whim = 35;
    life.s.needs.lust = p.id === 'n01_3am' ? 45 : 30; life.s.flirtNoUntil = 0;
    mind._lastTextAt = 0; mind.mem.said.length = 0; mind._phone.length = 0;
    if (p.needs) Object.assign(life.s.needs, p.needs);
    mind.lastEvent = p.drive ? now - (p.idleMin || 40) * 60e3 : now - 60e3;
    mind.lastHeard = store.data.stats.lastHeard;
    cur = { id: p.id, what: p.what, input: null, marks: [], thoughts: [], speech: [], said: [], actions: [], alerts: [], errors: [], calls: [], log: [], faces: [] };
    const t0 = RealDate.now();
    const settle = async () => {
      await sleep(50);
      for (let i = 0; i < 1200 && (mind.busy || (mind._intents && mind._intents.length)); i++) await sleep(100);
      await sleep(1500);
      for (let i = 0; i < 1200 && mind.busy; i++) await sleep(100);
      await sleep(300);
    };
    cur.inputs = [];
    if (p.drive === 'due') {
      // his own pick, the way tick() makes it: the dice over his real weights (seeded so a rerun picks the same)
      let seed = 20261209;
      mind.spont.rand = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
      let due = null;
      for (let k = 0; k < 6 && !(due && !due.bodyOnly); k++) { mind.spont.next = Date.now() - 1000; due = mind.spont.due(Date.now()); }
      cur.marks.push(`weights ${JSON.stringify(Object.fromEntries(Object.entries(mind.spont.weights || {}).map(([k, v]) => [k, +v.toFixed(2)])))}`);
      cur.marks.push(`picked: ${due ? due.desire : 'none'}${due && due.bodyOnly ? ' (body only)' : ''}`);
      if (due && !due.bodyOnly) {
        cur.inputs.push(due.bracket);
        if (due.kind === 'text') { mind._lastTextAt = Date.now(); mind.turn(due.bracket, { kind: 'text' }); }
        else mind.turn(due.bracket, { kind: 'spont' });
        await settle();
      }
    } else if (p.drive === 'text') {
      // the text itch the way due() hands it over closed (desire 'text', kind 'text')
      const br = mind.spont.bracket('text', mind.spont.weigh(Date.now(), mind._spontCtx()), mind._spontCtx(), Date.now());
      cur.marks.push(`text weight ${(mind.spont.weights.text || 0).toFixed(2)}`);
      cur.inputs.push(br);
      mind._lastTextAt = Date.now();
      mind.turn(br, { kind: 'text' });
      await settle();
    } else if (p.drive === 'carried') {
      const phoneEv = (kind, words, earn) => {
        const ev = { kind: 'phone.' + kind, ts: Date.now(), data: { words, earn } };
        mind._phoneFact(ev);   // what the bus does with every reading
        mind.notice(ev);       // what the attention governor hands him
      };
      cur.inputs.push('Phone: they picked you up. (earned)');
      phoneEv('picked', 'Phone: they picked you up.', true);
      await settle();
      if (!cur.calls.length) cur.marks.push('the pick-up started no turn');
      setClock(p.time.replace(/:(\d\d)$/, (m, mm) => ':' + String(Number(mm) + 4).padStart(2, '0')));
      cur.inputs.push('Phone: being carried, walking pace, 3 min now.');
      phoneEv('carried', 'Phone: being carried, walking pace, 3 min now.', false);
      cur.marks.push('second turn: his next own moment with the carry pending');
      mind.turn(null, { kind: 'spont' });
      await settle();
    } else if (p.drive === 'mirror') {
      const br = mind.spont.bracket('preen', {}, mind._spontCtx(), now);
      cur.inputs.push(br);
      mind.turn(br, { kind: 'spont' });
      await settle();
      // what the mirror showed waits as a pending line; his next own moment reads it
      if (mind.pending.some(x => /^\[Mirror:/.test(x.live))) {
        cur.inputs.push(mind.pending.map(x => x.live).join('\n'));
        cur.marks.push('second turn: the mirror came back');
        mind.turn(null, { kind: 'spont' });
        await settle();
      } else cur.marks.push('no mirror do in turn 1');
    } else {
      for (const say of p.turns) {
        cur.inputs.push(say);
        cur.marks.push(`--- they ${p.how === 'type' ? 'type' : 'say'}: ${say}`);
        mind.notice({ kind: p.how === 'type' ? 'typed.text' : 'speech.text', data: { text: say } });
        await settle();
        if (mind.kidAway && mind.kidAway()) { cur.marks.push('KID STOP fired'); break; }
      }
    }
    cur.input = cur.inputs.join(' || ');
    cur.ms = RealDate.now() - t0;
    cur.historySlot = (store.data.history.filter(m => m.role === 'assistant').at(-1) || {}).content || null;
    cur.spentSoFar = spent;
    results.push(cur);
    const th = cur.thoughts.map(t => `${t.aborted ? `[a${t.attempt || 0} ABORTED ${t.aborted}] ` : `[a${t.attempt || 0}] `}${(t.raw || '').replace(/\s+/g, ' ')}`).join(' || ');
    const feelWords = cur.calls.flatMap(c => [...String(c.content || '').matchAll(/<feel>([^<]*)<\/feel>/g)].map(m => m[1].trim()));
    console.log(`--- ${p.id} ${JSON.stringify(cur.marks)} (${cur.ms} ms, ${cur.calls.length} calls, ${searches} searches so far, est ${spent.toFixed(4)} USD)\n  THINK ${th}\n  SAY ${cur.said.join(' / ')}\n  FEEL (his words) ${feelWords.join(', ')}  (faces ${cur.faces.join(', ')})\n  DO ${cur.actions.map(a => a.verb + ':' + String(a.arg || '').slice(0, 80)).join(' | ')}`);
    if (spent > CAP) { console.log('cap reached; stopping'); break; }
  }
  try { await store.save(true); } catch (e) { /* scratch */ }
  // the whole system prompt of the last turn, and its parts' sizes
  const sys = results.length && results.at(-1).request ? String(results.at(-1).request.messages[0].content) : '';
  const json = { label: LABEL, model, tag: TAG, vp: VP, extra: EXTRA, live: LIVE, dry: DRY, estUsd: +spent.toFixed(5), systemChars: sys.length,
    results: results.map(r => ({ ...r, request: undefined, lastRequestMessages: r.request ? r.request.messages.slice(1) : null })), globalCalls };
  writeFileSync(path.join(dir, 'run.json'), JSON.stringify(json, null, 1));
  writeFileSync(path.join(dir, 'system_last.txt'), sys);
  // the raw text of every brain call, in order
  const raw = [];
  for (const r of results) {
    raw.push(`=== ${r.id}: ${r.what}`, `INPUTS: ${JSON.stringify(r.inputs)}`, `MARKS: ${JSON.stringify(r.marks)}`, `SAID (as kept): ${JSON.stringify(r.said)}`, `FACES: ${JSON.stringify(r.faces)}`, `DROPPED SAYS: ${JSON.stringify(r.speech.filter(x => !x.spoken && !x.shownAsText).map(x => ({ text: x.text, why: (x.violations || []).map(v => v.claimKey || v.kind) })))}`, `ALERTS: ${JSON.stringify(r.alerts)}`);
    for (const c of r.calls) {
      raw.push(`--- call ${c.model}${c.side ? ' (side call)' : ''} status ${c.status} usage ${JSON.stringify(c.usage)} est ${c.usd != null ? c.usd.toFixed(5) : '?'} USD`);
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
finally {
  cleanup();
  await sleep(200);
  console.log(existsSync(KEY) ? 'WARNING: key file still present' : 'key file removed');
}
