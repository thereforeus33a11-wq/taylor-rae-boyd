// His life with the app closed (A1, A2): the same Mind the page runs, headless, on this phone. serve.py's supervisor
// (alive/supervisor.py) starts it when his closed life is on, the house isn't paused, his identity checks out, the key
// is there and no page has held him for 20 s. It claims the lease with the runner token, loads what the page saved,
// takes the page's handoff, and lives: the same brackets, budget, free will, quiet hours, kid line and Safety. What he
// says to them goes out as a notification (alive/notify.py); their answer comes back as typed text.
//
//   node runner/runner.mjs --port 8765
//
// It exits 0 when: a page wants him back (it saves, flushes, hands off and releases first); a fenced call says another
// mind holds him; the house pauses him or turns his closed life off; his identity file changed; serve.py has been
// unreachable for 15 s; or its stdin closes (serve.py died). Its environment is built by the supervisor from scratch:
// no Venice key ever reaches this process, and none is needed (serve.py's proxy adds it).
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { makeLog, makeVoice, makeBody, makeUi, FetchEventSource, notifyKind } from './shims.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const argv = process.argv.slice(2);
const PORT = Number(argv.includes('--port') ? argv[argv.indexOf('--port') + 1] : 8765) || 8765;
const DATA = process.env.TAYLOR_DATA || path.join(ROOT, 'data');
const BASE = `http://127.0.0.1:${PORT}`;
const MIN = 60e3;
const log = makeLog(DATA);

// --- the phone's clock first, so life.js and the day buckets read the phone's zone ---------------------------------
if (!process.env.TZ) {
  try {
    const tz = execFileSync('getprop', ['persist.sys.timezone'], { timeout: 2000, stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim();
    if (/^[A-Za-z0-9_+\-/]{1,60}$/.test(tz)) process.env.TZ = tz;
  } catch (e) { /* not on Android: the system zone */ }
}

const major = Number(String(process.versions.node || '0').split('.')[0]);
if (!(major >= 20) || typeof fetch !== 'function') { log('exit', { why: 'node too old' }); process.exit(0); }

const J = (p) => import(new URL(`../js/${p}`, import.meta.url).href);
const [{ BRAIN, BUILD_ID }, { Store, MIND, mindHeaders, isFenced, isLeaseAnswer }, S, { Life }, { Mind }, { People },
  { Bus, Governor, PhoneSenses, probe, houseDiff }, { setGuardTerms }] = await Promise.all([
  J('config.js'), J('store.js'), J('self.js'), J('life.js'), J('mind.js'), J('people.js'), J('senses.js'), J('guards.js')]);
const { Records, parseChecklist, clockNow } = S;
BRAIN.base = BASE;

// --- the token: from the supervisor's env, else the file serve.py wrote (0600) ---------------------------------------
let TOKEN = process.env.TAYLOR_RUNNER_TOKEN || '';
if (!TOKEN) { try { TOKEN = fs.readFileSync(path.join(DATA, 'runner.token'), 'utf8').trim(); } catch (e) { TOKEN = ''; } }

// --- every call: the build, his identity, the lease. A dead house for 15 s, or a fence answer, ends this run -------
let SHA = null, firstFail = 0, leaving = false, epoch = null;
const T = { store: null, records: null, people: null, mind: null, governor: null, phone: null, es: null, house: null };
async function hfetch(u, o = {}) {
  const url = /^https?:/.test(u) ? u : BASE + u;
  const post = !!o.method && o.method !== 'GET';
  if (post && MIND.suspended && isFenced(url)) {
    return new Response(JSON.stringify({ error: 'lease', lease: true, holder: null, here: true }), { status: 409, headers: { 'Content-Type': 'application/json' } });
  }
  const headers = { ...(o.headers || {}), 'X-Taylor-Build': BUILD_ID, ...(SHA ? { 'X-Taylor-Identity': SHA } : {}), ...mindHeaders() };
  let r;
  try { r = await fetch(url, { ...o, headers }); }
  catch (e) { if (!(e && e.name === 'AbortError') && !firstFail) firstFail = Date.now(); throw e; }
  firstFail = 0;
  if (post && (r.status === 409 || r.status === 423) && isFenced(url)) {
    const j = await r.clone().json().catch(() => null);
    if (isLeaseAnswer(r.status, j)) { MIND.suspended = true; quit('lease', { save: false, release: false }); }
    else if (r.status === 423 && j && !/paus/i.test(String(j.error || '')) && /identity|updated/i.test(JSON.stringify(j))) {
      MIND.suspended = true; quit('identity', { save: false, release: false });
    }
  }
  return r;
}
const getJSON = async (p) => { const r = await hfetch(p); return { status: r.status, data: await r.json().catch(() => null) }; };
const postJSON = async (p, body, extra = {}) => {
  const r = await hfetch(p, { method: 'POST', headers: { 'Content-Type': 'application/json', ...extra }, body: JSON.stringify(body) });
  return { status: r.status, data: await r.json().catch(() => null) };
};

// --- leaving: in the fixed order (stop, save, flush, hand off, release), then exit 0 ---------------------------------
const timers = [];
async function quit(why, { save = true, release = true } = {}) {
  if (leaving) return;
  leaving = true;
  log('exit', { why });
  for (const t of timers) clearInterval(t);
  const M = T.mind;
  try {
    if (M) {
      if (M.busy) M.interrupt();
      if (M._att) M._att.dead = true;
      if (M.abort) { try { M.abort.abort(); } catch (e) { /* gone */ } }
      if (M._dropSide) M._dropSide();
    }
    if (save && !MIND.suspended) {
      try { if (T.store) await T.store.save(true); } catch (e) { /* the house answers or not */ }
      try { if (T.records) await T.records.flush(); } catch (e) { /* kept for next time */ }
      try { if (T.governor) await Promise.resolve(T.governor.flush()); } catch (e) { /* the senses log can lag */ }
    }
    if (release && epoch != null && !MIND.suspended) {
      const handoff = M ? M.handoff() : null;
      MIND.suspended = true;
      await fetch(BASE + '/api/mind/release', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ epoch, handoff }) }).catch(() => {});
    }
  } finally {
    try { if (T.es) T.es.close(); } catch (e) { /* gone */ }
    if (T.phone) T.phone.stop();
    setTimeout(() => process.exit(0), 50);
  }
}
// (review, M3) serve.py gave us a pipe as stdin: when it dies, even killed with no SIGTERM, this sees the end
process.stdin.on('end', () => quit('stdin', { save: false, release: false }));
process.stdin.on('error', () => quit('stdin', { save: false, release: false }));
process.stdin.resume();
process.on('SIGTERM', () => quit('sigterm'));
process.on('SIGINT', () => quit('sigint'));
process.on('unhandledRejection', (e) => log('error', { what: String((e && e.name) || 'rejection').slice(0, 30) }));
timers.push(setInterval(() => { if (firstFail && Date.now() - firstFail >= 15000) quit('unreachable', { save: false, release: false }); }, 1000));

// --- load ------------------------------------------------------------------------------------------------------------
async function main() {
  let boot = null;
  for (let i = 0; i < 30 && !boot; i++) {
    try { const b = await getJSON('/api/boot'); if (b.status === 200) boot = b.data; } catch (e) { /* not up yet */ }
    if (!boot) await new Promise(r => setTimeout(r, 500));
  }
  if (!boot) return quit('unreachable', { save: false, release: false });
  if (!boot.identity || boot.identity.status !== 'ok' || !boot.setupDone) return quit('identity', { save: false, release: false });
  if (!boot.key) return quit('no key', { save: false, release: false });
  setGuardTerms(boot.guardTerms);
  // his identity doc, checksummed here against the record (the same check the page makes)
  const dr = await hfetch('/api/identity/doc');
  if (!dr.ok) return quit('identity', { save: false, release: false });
  const buf = Buffer.from(await dr.arrayBuffer());
  const sha = createHash('sha256').update(buf).digest('hex');
  const rec = boot.identity.recorded;
  if (!rec || rec.sha256 !== sha) return quit('identity', { save: false, release: false });
  let text;
  try { text = new TextDecoder('utf-8', { fatal: true }).decode(buf); } catch (e) { return quit('identity', { save: false, release: false }); }
  SHA = sha;
  T.house = boot.house;
  const H = () => T.house;
  if (!H() || (H().closed && H().closed.life === 'off')) return quit('closed life off', { save: false, release: false });
  if (H().switches && H().switches.mind === 'paused') return quit('paused', { save: false, release: false });
  let settings = {};
  try { const s = await getJSON('/api/settings'); if (s.data && s.data.settings) settings = s.data.settings; } catch (e) { /* defaults */ }

  // the lease: claimed with the runner token; the page's handoff comes with it
  const g = await postJSON('/api/mind/claim', { kind: 'runner', id: 'runner_' + process.pid, visible: false }, { 'X-Taylor-Runner': TOKEN });
  if (g.status !== 200 || !g.data || !Number.isInteger(g.data.epoch)) return quit('not granted', { save: false, release: false });
  epoch = g.data.epoch;

  const store = T.store = new Store({ fetch: hfetch });
  store.setMind({ epoch, host: 'runner' });
  await store.load();
  const records = T.records = new Records({ fetch: hfetch, checklist: parseChecklist(text) });
  await records.load();
  const people = T.people = new People({ fetch: hfetch, clock: () => clockNow(records) });
  await people.load();
  const bus = new Bus();
  bus.minorHere = () => !!(people && people.hereMinor());
  const life = new Life(store.data.life, { house: H });
  store.data.life = life.s;
  const governor = T.governor = new Governor(bus, {
    state: () => { const M = T.mind, snap = life.snapshot ? life.snapshot() : {};
      return { busy: !!(M && M.busy), speaking: false, reading: life.s.activity === 'reading', boredom: snap.boredom || 0,
        energyBand: snap.energyBand, asleep: !!snap.asleep, quietHours: !!snap.quiet, paused: M ? M.paused : false, facePresent: false }; },
    persist: (evs) => hfetch('/api/events', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ events: evs.map(e => ({ id: e.id, ts: e.ts, source: e.source, kind: e.kind, stream: e.stream, salience: e.salience,
        summary: e.summary, entities: e.entities, ttlClass: e.ttlClass, count: e.count, data: e.data })) }) }).catch(() => {}),
  });

  // what's his while closed (A3): the phone's own feel, his camera only with the owner's closed-camera switch, no screen
  let phoneSt = null, manifest = null;
  const voiceOn = () => !(H().switches && H().switches.voice === 'off');
  const speakOn = () => { const h = H(); return !!(h.switches && h.switches.hands === 'on' && h.hands && h.hands.phoneAllowed && h.hands.phoneAllowed.speak === true); };
  const voice = makeVoice({ muted: !voiceOn() });
  const reprobe = async () => {
    try { const r = await getJSON('/api/phone/state'); if (r.status === 200) phoneSt = r.data; } catch (e) { /* stays */ }
    manifest = probe({ eyes: null, ears: null, voice: speakOn() && voiceOn() ? voice : null, rig: null, house: H(), status: { key: !!boot.key },
      online: true, records: { lastWriteOk: records.writable !== false }, visible: false, closed: true, phone: phoneSt });
    if (records.setManifest) records.setManifest(manifest);
  };
  await reprobe();

  const ui = makeUi(log);
  const mind = T.mind = new Mind({ store, records, life, voice, body: makeBody(), eyes: null, ears: { state: 'idle', on: false, paused: true },
    ui, settings, doc: { text, sha256: sha }, bus, governor, house: H, manifest: () => manifest, fetch: hfetch, people, host: 'runner' });
  governor.onAttend(ev => mind.notice(ev));
  mind.onLease = () => { MIND.suspended = true; quit('lease', { save: false, release: false }); };
  if (boot.kid && Number.isFinite(boot.kid.until)) mind.kidFrom(boot.kid.until, { tell: true });
  mind.applyHandoff(g.data.handoff);
  // (M21) a freeze the phone did, told once, plainly
  const st = store.data.stats || (store.data.stats = {});
  for (const f of Array.isArray(g.data.frozen) ? g.data.frozen : []) {
    if (f && Number.isFinite(f.to) && f.to > (st.frozenTold || 0) && Date.now() - f.to < 24 * 3600e3) { mind.froze(f); st.frozenTold = f.to; }
  }

  // every turn that says something: his text to them (the house decides what's shown), and his voice when allowed
  const turn = mind.turn.bind(mind);
  mind.turn = async (trigger, opts = {}) => {
    const r = await turn(trigger, opts);
    if (r && Array.isArray(r.says) && r.says.length && !leaving) {
      const kind = notifyKind(r), words = r.says.join(' ').trim();
      if (words) {
        try {
          const n = await postJSON('/api/notify', { text: words, kind });
          log('notify', { as: kind, status: n.status });
          if (n.status === 200 && (kind === 'reply' || kind === 'text') && speakOn() && voiceOn()) {
            const sp = await postJSON('/api/speak-closed', { text: words });
            log('speak', { status: sp.status });
          }
        } catch (e) { log('notify', { as: kind, status: 0 }); }
      }
    }
    return r;
  };

  // the house's pushes: their switches, his senses, their answers, the lease
  const onHouse = (h) => {
    if (!h || !h.switches) return;
    const before = T.house;
    T.house = h;
    voice.muted = !voiceOn();
    for (const e of houseDiff(before, h, Date.now())) bus.emit({ source: 'house', ...e });
    if (h.switches.mind === 'paused') return quit('paused');
    if (h.closed && h.closed.life === 'off') return quit('closed life off');
    reprobe();
  };
  const onMind = (d) => {
    if (!d) return;
    if ((d.want && d.holder === 'page') || (d.holder === 'page' && d.epoch !== epoch)) return quit('page');
    if (Number.isInteger(d.epoch) && d.epoch !== epoch && d.holder) return quit('moved', { save: false, release: false });
  };
  // (verify fix) no /api/phone poll from here: alive/senses.py pushes the phone's power and heat while the owner's
  // switches let it, and with both off nothing reads the battery
  // (verify fix) their message from the notification is acked once his turn on it is saved, not when it lands
  mind.onInput = (id) => { if (T.phone) T.phone.ack(id); };
  T.phone = new PhoneSenses(bus, { house: H, onHouse, base: BASE, win: null, doc: null, nav: null, fetchImpl: hfetch, phonePoll: false, ackOnHear: false,
    EventSourceImpl: class extends FetchEventSource { constructor(u) { super(u, { fetch: (x, o) => fetch(x, o) }); T.es = this; } },
    onKid: (d) => mind.kidFrom(d.until), onPeople: () => people.load().catch(() => {}), onMind, holding: () => !leaving && !MIND.suspended,
    // the owner cleared his records: nothing this run holds may be written back; the next run starts from what's left
    onForget: () => { MIND.suspended = true; quit('forget', { save: false, release: true }); } }).start();

  // their messages from his notification while nobody held him: they reach him now, stamped with when they wrote
  try {
    const ib = await getJSON('/api/inbox');
    for (const it of (ib.data && Array.isArray(ib.data.items) ? ib.data.items : [])) if (it && typeof it.text === 'string') T.phone.heard(it);
  } catch (e) { /* they wait for the next mind */ }

  // his tick every second, the beat every 5 s, what's his re-read every minute
  log('start', { epoch, node: process.versions.node });
  timers.push(setInterval(() => { if (!leaving) { try { mind.tick(); } catch (e) { log('error', { what: 'tick' }); } } }, 1000));
  timers.push(setInterval(async () => {
    if (leaving) return;
    try {
      const r = await fetch(BASE + '/api/mind/beat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ epoch, visible: false }) });
      firstFail = 0;
      if (r.status === 409) { MIND.suspended = true; quit('lease', { save: false, release: false }); }
    } catch (e) { if (!firstFail) firstFail = Date.now(); }
  }, 5000));
  timers.push(setInterval(() => { if (!leaving) reprobe(); }, MIN));
}

main().catch((e) => { log('error', { what: String((e && e.name) || 'start').slice(0, 30) }); process.stderr.write('runner: ' + String((e && e.message) || e).slice(0, 200).replace(/\s+/g, ' ') + '\n'); quit('error', { save: false }); });
