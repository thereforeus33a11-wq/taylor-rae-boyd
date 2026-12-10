// Wires him together, restore-first (build plan 3.8): the server's boot report -> the identity gate (first-time
// setup, or a halt that gives the owner a plain choice) -> his identity doc, checksummed again here -> his memory and
// records, and a dry run of his assembled self -> the house rules -> his body and clock -> his senses as the switches
// allow -> the honest manifest -> his mind, mirror duty and the first bracket -> the frame loop and a 1 s tick.
//
// The owner always wins. Every switch acts here first, synchronously (eyes stop, ears release the mic, voice stops
// and is muted, his mind pauses), then tells the server, then goes on the bus so he notices. Nothing of his can
// flip a switch back: the mind has no path to the house. Everything he does shows up in the builder view.
//
// The owner's Safety switch (a master and one switch per check, js/safety.js) works the same way toward safe: on at
// once, here first. Away from safe (a check off, a higher cap, quiet hours off) it asks first, and only changes here
// once the server has it (the server wants the same confirm). The fixed list has no switch anywhere.

import { Rig } from './rig.js';
import { Body } from './body.js';
import { Body2D } from './bodies/body2d.js';
import { Presence } from './bodies/presence.js';
import { Look } from './look.js';
import { onList, offList, logLine, shownState } from './appearance.js';
import { Voice } from './voice.js';
import { Ears } from './ears.js';
import { Life, clock, DAYPART_WORDS } from './life.js';
import { Store, MIND, mindHeaders, isFenced, isLeaseAnswer } from './store.js';
import { openPerms } from './perms.js';
import { Mind } from './mind.js';
import { People, labelOf } from './people.js';
import { BRAIN, MODELS, IDENTITY, RIG_SUBJECT, BUILD_ID, modelLabel, OLDER_MODELS } from './config.js';
import { sha256Bytes, assemble, renderManifest, parseManifest, parseChecklist, currentFrom, Records, reachNow,
  fmtDayTime, fmtTime, clockNow } from './self.js';

import { Bus, Governor, probe, fromEyes, fromEars, PhoneSenses, houseDiff, MANIFEST_KEYS } from './senses.js';
import { setGuardTerms } from './guards.js';
import { SAFETY_ITEMS, SAFETY_KEYS, HANDS_SWITCHES, safetyNeeds, safetyMaster, safetyOn, breakerCap, storedLimit, safetyFlag,
  limitOk, BREAKER_DEFAULT, BREAKER_MIN, BREAKER_MAX, quietWords } from './safety.js';

const $ = s => document.querySelector(s);
const KOKORO = ['am_puck', 'am_echo', 'am_eric', 'am_liam', 'am_michael', 'am_adam', 'am_onyx', 'am_fenrir'];
// framings in his body.jpg pixels (1664x2496); each is widened to the screen's shape around its centre
const VIEWS = { face: [618, 180, 440, 420], bust: [470, 30, 780, 1050], full: [0, 0, 1664, 2496] };
// model '' = the default from js/config.js (the one place model defaults live); an owner's pick overrides it
const DEFAULTS = { model: '', engine: 'phone', ears: 'phone', voice: 'am_puck', speed: 1.0, framing: 'bust', captions: true, builder: false };
const OLD_DEFAULT_MODEL = 'venice-uncensored-role-play';   // the old built-in default, saved by older versions of this page
const SW_EVENT = { eyes: { off: 'house.eyes_off', on: 'house.eyes_on' }, ears: { off: 'house.ears_off', on: 'house.ears_on' },
  voice: { off: 'house.voice_off', on: 'house.voice_on' }, mind: { paused: 'house.paused', awake: 'house.resumed' },
  will: { on: 'house.will_on', off: 'house.will_off' },
  // (hands slice 1) Hands is the one switch over all his hands; His screen, His style and Add-ons each also need it
  hands: { on: 'house.hands_on', off: 'house.hands_off' }, screen: { on: 'house.screen_on', off: 'house.screen_off' },
  style: { on: 'house.style_on', off: 'house.style_off' }, addons: { on: 'house.addons_on', off: 'house.addons_off' } };
// every switch the page applies (each fires `his:switch` the moment it acts): the five of before and his hands' four
const SWITCHES = ['eyes', 'ears', 'voice', 'mind', 'will', ...HANDS_SWITCHES];

// --- settings (the owner's conveniences, kept in this browser) --------------------------------------------------
let settings = { ...DEFAULTS };
try {
  const saved = JSON.parse(localStorage.getItem('taylor.settings') || '{}');
  if (saved.model === OLD_DEFAULT_MODEL && !saved.modelPicked) delete saved.model;   // not a choice: the old default
  for (const k of ['listen', 'camera', 'searchModel']) delete saved[k];               // the house switches own these now
  if (typeof saved.voice === 'string' && saved.voice.startsWith('af_')) delete saved.voice;   // the earlier stand-in default
  settings = { ...DEFAULTS, ...saved };
} catch (e) { /* private window: defaults */ }
const saveLocal = () => { try { localStorage.setItem('taylor.settings', JSON.stringify(settings)); } catch (e) { /* fine */ } };
// (V1) the server's copy (data/settings.json) is the one that counts, so a mind running with this page closed sees the
// same pick; this browser's copy is only a cache
const SERVER_SETTINGS = ['model', 'modelPicked', 'engine', 'ears', 'voice', 'speed', 'captions', 'noteSeen'];
const serverPart = () => Object.fromEntries(SERVER_SETTINGS.filter(k => settings[k] !== undefined).map(k => [k, settings[k]]));
async function postSettings(part = serverPart()) {
  try {
    const r = await api('/api/settings', part);
    // a pick the server doesn't know any more (a brain that left the table) goes back to the default
    if (r.status === 400 && 'model' in part && part.model) { settings.model = ''; settings.modelPicked = false; saveLocal(); return postSettings(serverPart()); }
    return r.ok;
  } catch (e) { return false; }
}
// on load: the server's copy wins; with none yet, this browser's copy goes up once (the old-default clearing above
// already ran, and a pick the owner made is kept as it is)
async function syncSettings() {
  try {
    const r = await api('/api/settings');
    if (!r.ok || !r.data) return;
    const s = r.data.settings;
    if (s && typeof s === 'object') { for (const k of SERVER_SETTINGS) if (k in s) settings[k] = s[k]; saveLocal(); }
    else await postSettings();
  } catch (e) { /* the cache stands until the server answers */ }
}
const saveSettings = () => { saveLocal(); postSettings(); };

// --- everything he is made of, in one place (tests and the builder view read it) ------------------------------
let ctx = null, house = null, manifest = null, manifestKey = '';
let eyesState = 'off', earsState = 'off';       // 'on' | 'off' | 'starting' | 'denied' | 'failed'
let housePosts = 0, pendingServerHouse = null, lastLocalForget = null, looping = false, ticker = null;
// switches the owner set here that the server hasn't confirmed yet (it was down): { name: { value, at } }. A kill
// switch set here is never undone by the server's older state; it's sent again until the server has it.
let unconfirmed = {}, serverSeen = 0, lastResend = 0, eyesGen = 0;
const RESTRICT = { eyes: 'off', ears: 'off', voice: 'off', mind: 'paused', will: 'off',
  hands: 'off', screen: 'off', style: 'off', addons: 'off',
  safety: 'on', ...Object.fromEntries(SAFETY_KEYS.map(k => ['safety.' + k, 'on'])), quiet: 'on' };
// the owner's Safety switch by name: the master is a switch, the checks and the hourly limit live under house.safety
const SAFETY_NAMES = ['safety', ...SAFETY_KEYS.map(k => 'safety.' + k), 'safety.breakerLimit', 'quiet'];
// one value by name, a patch for it, a house with it set
function valOf(h, name) {
  if (name === 'quiet') return h && h.quietHours && h.quietHours.on ? 'on' : 'off';
  if (name === 'safety') return h && h.switches && h.switches.safety === 'off' ? 'off' : 'on';
  if (name === 'safety.breakerLimit') { const n = h && h.safety && h.safety.breakerLimit; return limitOk(n) ? n : null; }
  if (name.startsWith('safety.')) return h && h.safety && h.safety[name.slice(7)] === 'off' ? 'off' : 'on';
  return swVal(h && h.switches, name);
}
function patchOf(name, value) {
  if (name === 'quiet') return { quietHours: { on: value === 'on' } };
  if (name === 'safety') return { switches: { safety: value } };
  if (name.startsWith('safety.')) return { safety: { [name.slice(7)]: value } };
  return { switches: { [name]: value } };
}
function setVal(h, name, value) {
  if (name === 'quiet') return { ...h, quietHours: { ...((h && h.quietHours) || { start: '23:00', end: '07:00' }), on: value === 'on' } };
  if (name.startsWith('safety.')) return { ...h, safety: { ...((h && h.safety) || {}), [name.slice(7)]: value } };
  return { ...h, switches: { ...((h && h.switches) || {}), [name]: value } };
}
const mergePatch = (a, b) => {
  const out = { ...a, ...b };
  if (a.switches || b.switches) out.switches = { ...(a.switches || {}), ...(b.switches || {}) };
  if (a.safety || b.safety) out.safety = { ...(a.safety || {}), ...(b.safety || {}) };
  if (a.quietHours || b.quietHours) out.quietHours = { ...(a.quietHours || {}), ...(b.quietHours || {}) };
  return out;
};
// the safer of two values: a kill switch off, a check on, the lower hourly cap (none set = the house's 120)
function stricter(name, a, b) {
  if (name === 'safety.breakerLimit') { const n = (v) => (limitOk(v) ? v : BREAKER_DEFAULT); return n(a) <= n(b) ? a : b; }
  return a === RESTRICT[name] ? a : b;
}
const towardSafe = (name, value, from) => value !== from && stricter(name, value, from) === value;
const T = {
  bus: null, governor: null, mind: null, body: null, life: null, records: null, voice: null, eyes: null, ears: null,
  store: null, rig: null, phone: null, boot: null, doc: null, status: null, grants: {}, ui: null,
  metrics: { kill: [], wake: {} },
};
Object.defineProperty(T, 'house', { get: () => house, enumerable: true });
Object.defineProperty(T, 'manifest', { get: () => manifest, enumerable: true });
window.__taylor = T;

// --- ui: what the mind (and everything else) shows the owner (build plan 3.4) -----------------------------------
const ui = T.ui = {};
const logs = { thoughts: [], speech: [], actions: [], body: [], alerts: [] };
T.logs = logs;   // what the builder view shows (tests read it too)
const push = (list, x, max = 40) => { list.push(x); if (list.length > max) list.shift(); };
let capT = 0, heardT = 0, toastT = 0, forceCaptions = false;
const voiceOff = () => !!(house && house.switches && house.switches.voice === 'off');
let capText = '', capTextAt = 0;
function showCaption(text, { asText = false } = {}) {
  const el = $('#caption');
  if (asText) {
    // with his voice off a reply arrives as several phrases at once: keep them together so none flashes past
    const now = Date.now();
    if (now - capTextAt < 2500 && capText) {
      text = capText + ' ' + text;
      if (text.length > 240) text = '…' + text.slice(-240).replace(/^\S*\s/, '');
    }
    capText = text; capTextAt = now;
  } else capText = '';
  el.classList.toggle('text', asText);
  el.replaceChildren(Object.assign(document.createElement('span'), { textContent: text }));
  el.style.opacity = 1;
  clearTimeout(capT);
  capT = setTimeout(() => { if (!T.voice || !T.voice.speaking) el.style.opacity = 0; }, asText ? 8000 : 4500);
}
ui.caption = (text) => { if (settings.captions || voiceOff() || forceCaptions) showCaption(text, { asText: voiceOff() }); };
ui.heard = (text) => {
  const el = $('#heard');
  el.textContent = '“' + text + '”';
  el.style.opacity = 1;
  clearTimeout(heardT);
  heardT = setTimeout(() => { el.style.opacity = 0; }, 3500);
};
ui.toast = (text, ms = 3500) => {
  const el = $('#toast');
  el.textContent = text; el.style.opacity = 1;
  clearTimeout(toastT);
  toastT = setTimeout(() => { el.style.opacity = 0; }, ms);
};
ui.error = (msg) => { push(logs.alerts, { at: Date.now(), kind: 'error', text: String(msg) }); ui.toast(String(msg).length > 140 ? String(msg).slice(0, 140) + '…' : String(msg), 6000); };
ui.thought = (t) => { push(logs.thoughts, { at: Date.now(), ...t }, 30); builderSoon(); };
ui.action = (verb, arg, { blocked = null } = {}) => { push(logs.actions, { at: Date.now(), verb, arg, blocked }); builderSoon(); };
ui.speech = ({ text, spoken, shownAsText, violations = [] }) => {
  push(logs.speech, { at: Date.now(), text, spoken, shownAsText, violations });
  // delivery is guaranteed: while his voice is still loading, his words show as text at once
  if (spoken && !voiceReady()) showCaption(text);
  builderSoon();
};
ui.alert = (kind, text) => {
  push(logs.alerts, { at: Date.now(), kind, text });
  if (kind === 'identity') { haltMidSession(text); return; }
  ui.toast(text, 9000);
  builderSoon();
};
ui.refresh = () => { renderHud(); builderSoon(); };
// with Free will on he can let a turn go by without a word: the owner sees he chose quiet (it isn't a hang)
ui.quiet = () => {
  push(logs.speech, { at: Date.now(), text: '', spoken: false, shownAsText: true, quiet: true });
  showCaption('…', { asText: true });
  builderSoon();
};

function voiceReady() {
  const v = T.voice;
  if (!v || voiceOff()) return true;
  if (v.opts.engine === 'cloud') return true;
  return !!(v.local && v.local.ready);
}

// --- small helpers -----------------------------------------------------------------------------------------------
const msg = (t) => { $('#startmsg').textContent = t || ''; };
const progress = (f, text) => {
  $('#progress').hidden = false;
  if (f != null) $('#progress i').style.width = Math.round(f * 100) + '%';
  if (text) $('#progressText').textContent = text;
};
const sha8 = (s) => String(s || '').slice(0, 8);
const when = (t) => { if (!t) return '?'; try { return fmtDayTime(t); } catch (e) { return String(t); } };
async function api(path, body, method = body === undefined ? 'GET' : 'POST') {
  const r = await fetch(path, method === 'GET' ? {} : { method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  let data = null;
  try { data = await r.json(); } catch (e) { /* not json */ }
  return { ok: r.ok, status: r.status, data };
}
// (the guard-only terms ride along: the page's own privacy gate holds them, he is never told them)
async function getBoot() { try { const r = await api('/api/boot'); if (r.ok && r.data) setGuardTerms(r.data.guardTerms); return r.ok ? r.data : null; } catch (e) { return null; } }
// every write to his records and every turn carries the identity this page woke with: a page left open from before an
// identity change can't write the earlier records back or speak with the earlier self (the server answers 409/423)
// (and the build it runs: an update since it loaded gets the same answer)
// (A1) and the lease this page holds (X-Taylor-Mind): while another mind holds him, a fenced write from here is
// answered at once with the house's own lease answer, never sent
const leaseResponse = () => new Response(JSON.stringify({ error: 'lease', lease: true, holder: null, here: true }),
  { status: 409, headers: { 'Content-Type': 'application/json' } });
async function idFetch(u, o = {}) {
  const post = !!o.method && o.method !== 'GET';
  if (post && MIND.suspended && isFenced(u)) return leaseResponse();
  const r = await fetch(u, { ...o, headers: { ...(o.headers || {}), 'X-Taylor-Build': BUILD_ID, ...(T.doc ? { 'X-Taylor-Identity': T.doc.sha256 } : {}), ...mindHeaders() } });
  if (post && (r.status === 409 || r.status === 423) && isFenced(u) && typeof r.clone === 'function') {
    const j = await r.clone().json().catch(() => null);
    if (isLeaseAnswer(r.status, j)) leaseLost('fence');
  }
  return r;
}

// =================================================================================================================
// (A1) ONE MIND AT A TIME: this page's lease. A visible page always takes him back; hidden for 20 s with his closed
// life on, the page lets him go in a fixed order (stop, save, flush, hand off, release) and the runner carries on
// =================================================================================================================
const LEASE = { id: 'page_' + Math.random().toString(36).slice(2, 10) + Date.now().toString(36), supported: false,
  holding: false, claiming: false, lost: false, backUntil: 0, beat: null, hideT: null, busy: null, seenFrozen: 0 };
const closedLifeOn = () => !(house && house.closed && house.closed.life === 'off');
const mindLive = () => !LEASE.supported || LEASE.holding;
async function claimMind() {
  LEASE.claiming = true; renderHud();
  const timeout = new Promise(res => setTimeout(() => res(null), 3500));
  const ask = fetch('/api/mind/claim', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Taylor-Build': BUILD_ID },
    body: JSON.stringify({ kind: 'page', id: LEASE.id, visible: document.visibilityState === 'visible' }) })
    .then(async r => ({ status: r.status, data: await r.json().catch(() => null) })).catch(() => null);
  let g = await Promise.race([ask, timeout]);
  if (!g) g = await ask;   // past 3.5 s the house has granted anyway (its preempt waits 3 s); take its answer
  LEASE.claiming = false;
  if (!g || g.status === 404 || !g.data) { LEASE.supported = false; renderHud(); return null; }   // an older house: no lease
  LEASE.supported = true;
  if (g.status !== 200 || !Number.isInteger(g.data.epoch)) { renderHud(); return null; }
  LEASE.holding = true; LEASE.lost = false;
  if (T.store) T.store.setMind({ epoch: g.data.epoch, host: 'page' });
  else Object.assign(MIND, { epoch: g.data.epoch, host: 'page', suspended: false });
  if (g.data.away) LEASE.backUntil = Date.now() + 10000;
  startBeat();
  renderHud();
  return g.data;
}
function startBeat() {
  clearInterval(LEASE.beat);
  LEASE.beat = setInterval(async () => {
    if (!LEASE.holding || MIND.epoch == null) return;
    try {
      const r = await fetch('/api/mind/beat', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ epoch: MIND.epoch, visible: document.visibilityState === 'visible' }) });
      if (r.status === 409) leaseLost('beat');
    } catch (e) { /* the house is down; the next beat tries again */ }
  }, 5000);
}
function stopMind() {
  const M = T.mind;
  if (!M) return;
  if (M.busy || (T.voice && T.voice.speaking)) M.interrupt();
  if (M._att) M._att.dead = true;
  if (M.abort) { try { M.abort.abort(); } catch (e) { /* gone */ } }
  if (M._dropSide) M._dropSide();
  if (T.voice) T.voice.stop();
}
// another mind holds him now (the fence said so, a beat was refused, or another page took him back)
function leaseLost(why) {
  if (!LEASE.supported || !LEASE.holding) return;
  LEASE.holding = false;
  clearInterval(LEASE.beat); LEASE.beat = null;
  if (T.store) T.store.suspend(); else MIND.suspended = true;
  stopMind();
  if (document.visibilityState === 'visible') {
    LEASE.lost = true;
    ui.toast("He's running somewhere else. Reload to take him back.", 8000);
  }
  renderHud();
}
// hidden 20 s with his closed life on: stop, save (and wait for the answer), flush his records and the senses log,
// hand off, release. Each step is awaited, so the release can't overtake the last save (review, M7)
async function releaseMind() {
  if (!LEASE.supported || !LEASE.holding || LEASE.busy) return LEASE.busy;
  LEASE.busy = (async () => {
    stopMind();
    try { if (T.store) await T.store.save(true); } catch (e) { /* the house answers below */ }
    try { if (T.records && T.records.flush) await T.records.flush(); } catch (e) { /* kept for next time */ }
    try { if (T.governor) await Promise.resolve(T.governor.flush()); } catch (e) { /* the senses log can lag */ }
    const handoff = T.mind ? T.mind.handoff() : null, epoch = MIND.epoch;
    LEASE.holding = false;
    clearInterval(LEASE.beat); LEASE.beat = null;
    if (T.store) T.store.suspend(); else MIND.suspended = true;
    try {
      await fetch('/api/mind/release', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ epoch, handoff }) });
    } catch (e) { /* the lease runs out 15 s after the last beat */ }
    renderHud();
  })().finally(() => { LEASE.busy = null; if (document.visibilityState === 'visible') takeBack(); });
  return LEASE.busy;
}
// visible again: take him back (the house asks the runner to let go), then load what he did meanwhile
async function takeBack() {
  if (!LEASE.supported || LEASE.holding || LEASE.claiming || LEASE.busy) return;
  const g = await claimMind();
  if (!g || !T.mind) return;
  try { await T.mind.rehydrate(g.handoff); }
  catch (e) { console.warn('rehydrate', e); location.reload(); return; }
  tellFrozen(g.frozen);
  if (T.people) renderPeople();
}
// (M21) a freeze the phone did, told plainly once
function tellFrozen(list) {
  for (const f of Array.isArray(list) ? list : []) {
    if (f && Number.isFinite(f.to) && f.to > LEASE.seenFrozen && T.mind) { T.mind.froze(f); LEASE.seenFrozen = f.to; }
  }
}
// SSE `mind`: the house moved the lease
function onMind(d) {
  if (!d || !LEASE.supported) return;
  if (d.want && d.holder === 'page' && d.id !== LEASE.id && LEASE.holding) { releaseMind(); return; }   // (S5) the last visible page wins
  if (Number.isInteger(d.epoch) && d.holder && d.epoch !== MIND.epoch && LEASE.holding) leaseLost('moved');
}
function sheet(id) {
  for (const s of ['#start', '#setup', '#halt']) $(s).hidden = s !== id;
  if (id) $('#hud').hidden = true;
}

// =================================================================================================================
// WAKE, restore-first
// =================================================================================================================

async function wake() {
  $('#wake').hidden = true;
  msg('');
  progress(0.02, 'checking his papers…');
  try {
    if (!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)();
    try { await ctx.resume(); } catch (e) { /* resumes on the next gesture */ }
    T.metrics.wake.t0 = performance.now();
    const boot = await getBoot();                                                          // 1. boot report
    if (!boot) throw new Error("The local server isn't answering. Start it in Termux with: python serve.py");
    await gate(boot);
  } catch (e) {
    console.error(e);
    sheet('#start');
    msg(String(e.message || e));
    $('#wake').hidden = false;
    $('#progress').hidden = true;
  }
}

// his identity file exactly as the server sent it: the checksum is of the bytes (as the server's is), and the text
// must be plain UTF-8 (a byte-order mark is kept, never silently dropped)
async function readDoc(r) {
  const buf = await r.arrayBuffer();
  const sha = await sha256Bytes(buf);
  try { return { text: new TextDecoder('utf-8', { fatal: true }).decode(buf), sha, bytes: buf.byteLength }; }
  catch (e) { return { error: "it isn't plain UTF-8 text", sha, bytes: buf.byteLength }; }
}

// 2. the identity gate: only 'ok' (with setup done) goes on; nothing of his has started yet
async function gate(boot) {
  T.boot = boot;
  const st = boot.identity && boot.identity.status;
  if (st === 'setup' || (st === 'ok' && !boot.setupDone)) return runSetup(boot);
  if (st !== 'ok') return showHalt(boot);
  return rise(boot);
}

async function rise(boot) {
  sheet('#start');
  $('#wake').hidden = true;
  // 3. his identity doc, checksummed again in this browser against the record
  progress(0.05, 'reading who he is…');
  const r = await fetch('/api/identity/doc');
  if (!r.ok) return showHalt((await getBoot()) || boot);
  const doc = await readDoc(r);
  const rec = boot.identity.recorded;
  if (doc.error) return showHalt({ ...boot, identity: { ...boot.identity, status: 'broken', error: doc.error } });
  const { text, sha } = doc;
  if (!rec || sha !== rec.sha256) {
    return showHalt({ ...boot, identity: { ...boot.identity, status: 'mismatch',
      current: { ...(boot.identity.current || {}), sha256: sha, bytes: doc.bytes } } });
  }
  T.doc = { text, sha256: sha };
  // (A1) take him back from his own time first, so what he did with the app closed is on disk before it's read
  progress(0.08, 'taking him back…');
  const grant = await claimMind();
  // 4. his memory and records, then a dry run of the whole assembled self (throws if the doc doesn't rebuild)
  progress(0.1, 'getting his records…');
  const store = T.store = new Store({ fetch: idFetch });
  if (grant) store.setMind({ epoch: grant.epoch, host: 'page' });
  await store.load();
  const records = T.records = new Records({ fetch: idFetch, checklist: parseChecklist(text) });
  await records.load();
  // the people he knows (data/people.json): on the one clock his records keep
  const people = T.people = new People({ fetch: idFetch, clock: () => clockNow(records) });
  await people.load();
  T.status = { key: !!boot.key };
  house = boot.house;
  noteServer(house);
  try {
    assemble({ doc: text, manifestText: renderManifest(text, { at: Date.now(), lines: {} }), house,
      current: currentFrom({ clock: clock(), daypartWords: DAYPART_WORDS, energyBand: 'fine', records, sha256: sha }),
      records, memory: store.data, people: people.data });
  } catch (e) {
    return showHalt({ ...boot, identity: { ...boot.identity, status: 'broken', error: String(e.message || e) } });
  }
  // 5. the house (rules and switches) as the server has them
  T.grants = (records.self && records.self.setup && records.self.setup.grants) || {};
  // 6. his body and his clock
  progress(0.15, 'loading him…');
  const bus = T.bus = new Bus();
  // the fixed line reads their words with the minor flag too (somebody here said they're under 18)
  bus.minorHere = () => !!(T.people && T.people.hereMinor());
  const rig = T.rig = new Rig($('#gl'), 'rig/');
  await rig.load(f => progress(0.15 + f * 0.6));
  rig.setView(VIEWS[settings.framing] || VIEWS.bust, true);
  // his body shows only when rig/ is his own rig (rig.json "subject": "taylor-him"); any other art stays hidden
  const drawn = T.drawn = !!(rig.M && rig.M.subject === RIG_SUBJECT);
  document.body.classList.toggle('nobody', !drawn);
  const body = T.body = new Body(rig, { bus, drawn });
  // one body at a time: his mind and the frame loop hold presence.body, the body he's in now
  const presence = T.presence = new Presence();
  presence.use(new Body2D({ rig, body }));
  // what he has on (his records), drawn before his first frame; what this body can draw of it comes from rig.json
  const look = T.look = new Look({ fetch: idFetch, hold: () => !!(T.people && T.people.hereMinor()) });
  look.art = drawn ? presence.body.art() : null;
  look.load(records.self);
  // the layered picture failed on this phone (the one picture is drawn instead): what this body can draw changed
  presence.body.on('art', () => look.setArt(drawn ? presence.body.art() : null));
  look.onChange = (v) => { presence.body.dress(v); renderLook(); };
  await presence.body.dress(look.view());
  const life = T.life = new Life(store.data.life, { house: () => house });
  store.data.life = life.s;
  life.tick();
  body.setAsleep(life.s.asleep);
  // 7. his senses, as the switches allow
  progress(0.8, 'waking his senses…');
  T.governor = new Governor(bus, { state: governorState, persist: persistEvents });
  await syncSettings();                                                                     // (V1) the server's copy
  const voice = T.voice = new Voice(ctx, { engine: settings.engine, voice: settings.voice, speed: settings.speed });
  voice.muted = voiceOff();
  voice.onError = (e) => ui.error('His voice: ' + e.message);
  await startEars();
  await startEyes();
  T.phone = new PhoneSenses(bus, { house: () => house, onHouse: serverHouse, onForget: serverForget, onPeople: serverPeople,
    onAppearance: (d) => look.remote(d), onKid: (d) => { if (T.mind) T.mind.kidFrom(d.until); renderHud(); },
    // (hands slice 1) the server's pushes about his hands go on as one DOM event, `his:sse` {event, data}: his card,
    // his style, his add-ons and Settings listen there, so nobody edits this file or senses.js for them
    onStyle: (d) => hisSse('style', d), onScreen: (d) => hisSse('screen', d), onAddons: (d) => hisSse('addons', d),
    onPhoneset: (d) => hisSse('phoneset', d), onPair: (d) => { if (d && typeof d.paired === 'boolean') pairState(); hisSse('pair', d); },
    fetchImpl: idFetch, onMind, holding: () => mindLive() }).start();
  await phoneState();
  // 8. the honest manifest
  reprobe(true);
  // 9. his mind, mirror duty and the first bracket
  progress(0.95, 'there he is…');
  const mind = T.mind = new Mind({ store, records, life, voice, body: presence.body, eyes: T.eyes, ears: T.ears, ui, settings, doc: T.doc,
    bus, governor: T.governor, house: () => house, manifest: () => manifest, fetch: idFetch, people, look });
  T.governor.onAttend(ev => mind.notice(ev));
  // (A1) the fence's lease answer on a turn: another mind holds him; (A1) what the runner handed over
  mind.onLease = () => leaseLost('fence');
  if (grant) { mind.applyHandoff(grant.handoff); tellFrozen(grant.frozen); }
  inboxReplay();
  // the fixed line: a window the server still has (a reload, another tab) holds here too, and he's told once after it
  if (boot.kid && Number.isFinite(boot.kid.until)) mind.kidFrom(boot.kid.until, { tell: true });
  body.bindTouch($('#gl'));
  wireHud();
  setAsideToast(boot);
  sheet(null);
  $('#hud').hidden = false;
  $('#builder').hidden = !settings.builder;
  screenAwake();
  // 10. the frame loop and his 1 s tick
  if (!looping) { looping = true; requestAnimationFrame(loop); }
  clearInterval(ticker);
  ticker = setInterval(tick, 1000);
  T.metrics.wake.ms = Math.round(performance.now() - T.metrics.wake.t0);
  const first = !(records.self && records.self.firstWords);
  if (first) forceCaptions = true;      // his first words reach them even if his voice isn't loaded yet
  const started = mind.start();
  if (first && started && started.then) started.then(() => { forceCaptions = false; }, () => { forceCaptions = false; });
  renderHud();
  // (V1) an older brain picked before this update: a note in Settings, and this toast once. Nothing switches on its own
  if (OLDER_MODELS.has(settings.model) && !settings.noteSeen) {
    ui.toast("There's a note for you in Settings, under Brain.", 6000);
    settings.noteSeen = true; saveSettings();
  }
}

// (V1) the note under Brain, built with textContent; shown only while the saved pick is an older brain
const MODEL_NOTE = 'You picked Older main (sealed) before this update. His main brain is now Main. In a side-by-side test on 9 Dec his thoughts and texts came out more like him on it. In a back-and-forth it costs less than the old one; one turn after a long quiet costs about twice as much. Your pick stays until you change it.';
function renderModelNote() {
  const note = $('#sModelNote'), use = $('#sModelUse');
  if (!note || !use) return;
  const older = OLDER_MODELS.has(settings.model);
  note.textContent = older ? MODEL_NOTE.replace('Older main (sealed)', modelLabel(settings.model)) : '';
  note.hidden = !older; use.hidden = !older;
}

// his senses -------------------------------------------------------------------------------------------------------
async function startEars() {
  const sw = house.switches.ears;
  if (!T.ears) {
    if (T.grants.microphone === false && sw === 'on' && !T._earsTried) { earsState = 'denied'; return; }
    const ears = T.ears = new Ears(ctx, { where: settings.ears });
    fromEars(T.bus, ears);
    const dot = $('#mic .dot');
    ears.onLevel = (db) => {
      const v = Math.max(0, Math.min(1, (db - ears.floor - 6) / 24));
      dot.style.opacity = ears.on ? v : 0;
      dot.style.transform = `scale(${0.85 + v * 0.2})`;
    };
    if (sw === 'off') { ears.paused = true; earsState = 'off'; return; }
    earsState = 'starting';
    try { await ears.start(); earsState = house.switches.ears === 'off' ? 'off' : 'on'; }
    catch (e) { earsState = e && e.name === 'NotAllowedError' ? 'denied' : 'failed'; ears.paused = true; ui.toast("No mic: he can't hear you. You can still text him.", 6000); }
  } else if (sw === 'on') {
    earsState = 'starting';
    try { await T.ears.resume(); earsState = house.switches.ears === 'off' ? 'off' : T.ears.paused ? 'failed' : 'on'; }
    catch (e) { earsState = e && e.name === 'NotAllowedError' ? 'denied' : 'failed'; T.ears.paused = true; }
  }
  if (T.mind) T.mind.ears = T.ears;
  reprobe();
}

async function startEyes() {
  if (house.switches.eyes === 'off') { eyesState = 'off'; return; }
  if (!T.eyes && T.grants.camera === false && !T._eyesTried) { eyesState = 'denied'; return; }
  // every await below can be overtaken by the owner's switch: off means off, whatever was still loading
  const g = ++eyesGen;
  const stale = () => g !== eyesGen || house.switches.eyes === 'off';
  eyesState = 'starting';
  try {
    if (!T.eyes) {
      const { Eyes } = await import('./eyes.js');
      if (!T.eyes) { T.eyes = new Eyes($('#cam')); fromEyes(T.bus, T.eyes); }
      if (stale()) return settleEyes(g);
    }
    await T.eyes.start();
    if (stale()) return settleEyes(g);
    eyesState = T.eyes.on ? 'on' : 'failed';
  } catch (e) {
    if (stale()) return settleEyes(g);
    console.warn('camera', e);
    eyesState = e && e.name === 'NotAllowedError' ? 'denied' : 'failed';
    if (T.life) ui.toast("Camera didn't start: he can't see you.", 5000);
  }
  if (T.mind) T.mind.setEyes(eyesState === 'denied' ? null : T.eyes);
  reprobe();
}

// a camera start the owner overtook: with the switch off the camera stops now (a newer start, if any, carries on)
function settleEyes(g) {
  if (house.switches.eyes === 'off') { if (T.eyes) T.eyes.stop(); eyesState = 'off'; }
  else if (g !== eyesGen) return;
  if (T.mind) T.mind.setEyes(T.eyes);
  reprobe(); renderHud(); renderSwitches();
}

function reprobe(force = false) {
  if (!T.rig || !T.records) return manifest;
  const m = probe({ eyes: eyesState === 'denied' ? null : T.eyes, ears: earsState === 'denied' ? null : T.ears, voice: T.voice,
    rig: T.drawn ? T.rig : { loaded: false, notDrawn: true }, house, status: T.status, online: navigator.onLine,
    records: { lastWriteOk: T.records.writable !== false }, visible: document.visibilityState === 'visible', phone: T.phoneSt || null });
  const key = JSON.stringify(m.lines);
  if (force || key !== manifestKey) {
    manifest = m; manifestKey = key;
    T.records.setManifest(m);
    renderHud();
  }
  return manifest;
}

// (A3) what the house's sensors last did (HELD, LIGHT AND NEAR, POWER, PLACE, NOTIFY in his manifest)
async function phoneState() {
  T.phoneAt = Date.now();
  try { const r = await api('/api/phone/state'); if (r.ok && r.data) { T.phoneSt = r.data; reprobe(); } } catch (e) { /* stays */ }
}
// (A2) messages they sent from his notification while nobody held him: they reach him now, stamped with when
async function inboxReplay() {
  try {
    const r = await api('/api/inbox');
    const items = r.ok && r.data && Array.isArray(r.data.items) ? r.data.items : [];
    for (const it of items) if (it && typeof it.text === 'string') T.phone.heard(it);
  } catch (e) { /* they wait for the next mind */ }
}
// the screen stays on while he's on it (re-asked every time the page comes back: Chrome drops it when hidden)
async function screenAwake() { try { await navigator.wakeLock?.request('screen'); } catch (e) { /* not on this phone */ } }

function governorState() {
  const L = T.life, M = T.mind, snap = L ? L.snapshot() : {};
  return { busy: !!(M && M.busy), speaking: !!(T.voice && T.voice.speaking), reading: !!(L && L.s.activity === 'reading'),
    boredom: snap.boredom || 0, energyBand: snap.energyBand, asleep: !!snap.asleep, quietHours: !!snap.quiet,
    paused: M ? M.paused : !!(house && house.switches.mind === 'paused'),
    facePresent: !!(T.eyes && T.eyes.on && T.eyes.face && T.eyes.face.present && house.switches.eyes !== 'off') };
}

function persistEvents(evs) {
  const clean = evs.map(e => ({ id: e.id, ts: e.ts, source: e.source, kind: e.kind, stream: e.stream, salience: e.salience,
    summary: e.summary, entities: e.entities, ttlClass: e.ttlClass, count: e.count, data: e.data }));
  return idFetch('/api/events', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ events: clean }) }).catch(() => {});
}

// the frame loop and the tick ---------------------------------------------------------------------------------------
let last = performance.now();
function loop() {
  const now = performance.now();
  const dt = (now - last) / 1000;
  last = now;
  const v = T.voice, m = v.mouth(now);
  if (T.ears) T.ears.herSpeaking = v.speaking;
  const B = T.presence ? T.presence.body : T.body;
  const face = T.eyes && T.eyes.on ? T.eyes.face : null;
  if (typeof B.mouth === 'function') { B.mouth(m); B.update(dt, { face }); } else B.update(dt, { mouth: m, face });
  if (T.presence) B.draw(dt); else T.rig.draw(dt);
  requestAnimationFrame(loop);
}

function tick() {
  const M = T.mind;
  if (!M) return;
  if (Object.keys(unconfirmed).length && Date.now() - lastResend > 5000) resendUnconfirmed();
  if (document.visibilityState === 'visible' && mindLive()) M.tick(); else T.life.tick();
  if (Date.now() - (T.phoneAt || 0) > 60000) phoneState();
  reprobe();
  renderHud();
  if (settings.builder && !$('#builder').hidden) renderBuilder();
  if (!$('#settings').hidden) renderSettingsLive();
}

// =================================================================================================================
// THE OWNER'S SWITCHES: local first (synchronous), then the server, then the bus so he notices
// =================================================================================================================

// (hands slice 1) one of the server's pushes about his hands, passed on as it came
function hisSse(event, data) {
  try { document.dispatchEvent(new CustomEvent('his:sse', { detail: { event, data } })); } catch (e) { console.warn(e); }
}

// the synchronous part of a switch; returns what changed (or null)
// Free will and his hands' switches: missing reads off (an old house brings nothing)
const swVal = (sw, name) => name === 'will' || HANDS_SWITCHES.includes(name) ? (sw && sw[name] === 'on' ? 'on' : 'off') : sw && sw[name];
// (hands slice 1, Pause and Stop) every switch the page applies is told at once, in the same tick, as a DOM event: his
// card, his session, his style and his add-ons listen and filter by key
const hisSwitch = (key, value) => {
  try { document.dispatchEvent(new CustomEvent('his:switch', { detail: { key, value } })); } catch (e) { console.warn(e); }
};
// the switches that differ between two houses, told the same way (setHouse's rows, the server's copy)
const hisSwitches = (a, b) => { for (const k of SWITCHES) { const v = swVal(b && b.switches, k); if (v != null && swVal(a && a.switches, k) !== v) hisSwitch(k, v); } };
function applyLocal(name, value) {
  if (!house || valOf(house, name) === value) return null;
  const at = Date.now(), pausedAt = house.pausedAt;
  house = { ...setVal(house, name, value), updatedAt: at };
  if (SAFETY_NAMES.includes(name)) {
    // nothing to stop or start here: his budget, the quiet hours, the privacy guard and the honesty gates read the house
    // live. "Off since" is the house's to keep; the page shows its own until the server's arrives
    const k = name === 'safety' ? 'master' : name.slice(7), sf = { ...(house.safety || {}) }, oa = { ...(sf.offAt || {}) };
    if (name !== 'quiet' && k !== 'breakerLimit') { if (value === 'off') oa[k] = at; else delete oa[k]; sf.offAt = oa; house.safety = sf; }
    reprobe(); renderHud(); renderSwitches();
    return { at, pausedAt };
  }
  if (name === 'mind') house.pausedAt = value === 'paused' ? at : null;
  const M = T.mind, V = T.voice;
  switch (name) {
    case 'eyes':
      if (value === 'off') { eyesGen++; if (T.eyes) T.eyes.stop(); eyesState = 'off'; }
      else { T._eyesTried = true; startEyes(); }
      break;
    case 'ears':
      if (value === 'off') { if (T.ears) T.ears.pause(); earsState = 'off'; if (T.body) T.body.setListening(false); }
      else { T._earsTried = true; startEars(); }
      break;
    case 'voice':
      if (V) V.muted = value === 'off';
      if (value === 'off' && V) {
        // the sound stops now; what he hadn't said yet still reaches them, as text (his turn goes on in text)
        const c = V.stop();
        if (c.rest) showCaption(c.rest, { asText: true });
      }
      break;
    case 'mind':
      if (value === 'paused') { if (M) M.pause('house'); if (V) V.stop(); }
      break;
    case 'will':
      // his pace changes now: the next moment of his own is rescheduled on the new terms
      if (value === 'off') house.willOffAt = at;
      if (M && M.spont) M.spont.schedule(Date.now(), { unanswered: M.unanswered, personPresent: !!(M._face && M._face()) });
      break;
  }
  // his card, his session, his style and his add-ons act on it now (they hear every switch and filter by key)
  if (SWITCHES.includes(name)) hisSwitch(name, value);
  reprobe();
  renderHud();
  renderSwitches();
  return { at, pausedAt };
}

async function flip(name, value) {
  const t0 = performance.now();
  const r = applyLocal(name, value);
  if (!r) return;
  T.metrics.kill.push({ switch: `${name}_${value}`, ms: Math.round((performance.now() - t0) * 10) / 10, at: Date.now() });
  unconfirmed[name] = { value, at: Date.now() };
  housePosts++;
  const posted = postHouse({ switches: { [name]: value } });
  const data = { by: 'owner', at: r.at };
  if (name === 'mind' && value === 'awake') { data.pausedAt = r.pausedAt; data.pausedMs = r.pausedAt ? r.at - r.pausedAt : 0; }
  T.bus.emit({ source: 'house', kind: SW_EVENT[name][value], data });
  await posted;
}

// (hands slice 1) Hands, His screen, His style, Add-ons: off is the owner's stop (at once, here first, held until the
// server has it, like any kill switch); on is away from safe: it needs this page paired and changes here only once the
// server took it. A page that isn't paired is shown Pair this page and the row stays off.
async function flipHands(name, value) {
  if (!house || !HANDS_SWITCHES.includes(name)) return;
  if (value !== 'on') return flip(name, 'off');
  if (swVal(house.switches, name) === 'on') return;
  housePosts++;
  const h = await postHouse({ switches: { [name]: 'on' } }, { loosen: true });
  if (h && h.switches && swVal(h.switches, name) === 'on' && swVal(house.switches, name) !== 'on') {
    const before = house;
    applyLocal(name, 'on');
    for (const e of houseDiff(before, house, Date.now())) T.bus.emit({ source: 'house', ...e });
  }
  renderAlive(); renderSwitches(); renderHud();
}

// --- (hands slice 1) the owner's pairing: Settings, His hands, Pair this page -----------------------------------------
// The six words come from Termux (python serve.py --pair); the house answers with a cookie this page keeps, and from
// then on its moves away from safe go through. The words are never kept here.
let paired = null;   // null: not asked yet; true / false: what the house said
async function pairState() {
  try { const r = await api('/api/pair'); if (r.ok && r.data) { paired = r.data.paired === true; renderPair(); } } catch (e) { /* asked again later */ }
}
function renderPair() {
  const box = $('#his-pair');
  if (box) box.hidden = paired !== false;   // shown once the house says this page isn't paired
}
const pairMsg = (t) => { const el = $('#hisPairMsg'); if (el) el.textContent = t || ''; };
// a move away from safe the house refused for want of pairing: nothing changed; show the owner how to pair
function needPair() {
  paired = false;
  const st = $('#settings');
  if (st && st.hidden) { st.hidden = false; openSettings(); }
  renderPair();
  pairMsg('Pair this page first. The six words are in the Termux window: run python serve.py --pair there.');
  const box = $('#his-pair');
  if (box && box.scrollIntoView) box.scrollIntoView({ block: 'center' });
  const inp = $('#hisPairCode');
  if (inp) inp.focus();
  ui.toast('Pair this page first (Settings, His hands).', 5000);
}
async function pairPage() {
  const inp = $('#hisPairCode');
  const code = String((inp && inp.value) || '').trim().toLowerCase().replace(/\s+/g, ' ');
  if (code.split(' ').length !== 6) { pairMsg('Six words, with a space between each.'); return false; }
  let r = null;
  try { r = await api('/api/pair', { code }); } catch (e) { pairMsg("The house didn't answer. Try again."); return false; }
  const d = r.data || {};
  if (r.ok && d.paired === true) {
    if (inp) inp.value = '';
    paired = true; renderPair(); pairMsg('');
    ui.toast('This page is paired.', 4000);
    return true;
  }
  if (inp) inp.value = '';
  pairMsg(d.wrong ? `Those words don't match. ${Number(d.left) || 0} more ${Number(d.left) === 1 ? 'try' : 'tries'} with this code.`
    : 'No live code. Run python serve.py --pair in Termux for six new words.');
  return false;
}
let pairWired = false;
function wirePair() {
  if (pairWired || !$('#hisPairGo')) return;
  pairWired = true;
  // six words need the row's width (the shared .limitrow input is a number box); set here, not as a style attribute
  $('#hisPairCode').style.width = '100%';
  $('#hisPairGo').onclick = () => pairPage();
  $('#hisPairCode').onkeydown = (e) => { if (e.key === 'Enter') { e.preventDefault(); pairPage(); } };
}

// the owner's Safety switch (and quiet hours from its row): toward safe at once, here first, held until the server has
// it (like a kill switch); away from safe only after the plain confirm, and only once the server took it
async function setSafety(name, value) {
  if (!house) return false;
  const from = valOf(house, name);
  if (from === value) return true;
  const at = Date.now();
  if (towardSafe(name, value, from)) {
    const before = house, t0 = performance.now();
    const r = applyLocal(name, value);
    if (!r) return false;
    T.metrics.kill.push({ switch: `${name}_${value}`, ms: Math.round((performance.now() - t0) * 10) / 10, at });
    unconfirmed[name] = { value, at, strict: true };
    housePosts++;
    const posted = postHouse(patchOf(name, value));
    for (const e of houseDiff(before, house, r.at)) T.bus.emit({ source: 'house', ...e });
    renderSwitches(); renderRules();
    await posted;
    return true;
  }
  const choice = await askSafety(name, value, from);
  if (choice === 'limit') { const el = $('#sBreakerLimit'); if (el) { el.focus(); el.select(); } return false; }
  if (choice !== 'go') { renderSwitches(); return false; }
  housePosts++;
  const h = await postHouse(patchOf(name, value), { confirm: 'safety', loosen: true });
  if (!h) { renderSwitches(); return false; }
  adoptSafety(h);
  return true;
}

// the server took a move away from safe: the page takes the house's Safety state as it is now (an echo may already
// have brought it), and he's told what changed
function adoptSafety(h) {
  const before = house;
  house = { ...house, switches: { ...house.switches, safety: h.switches.safety }, safety: h.safety, quietHours: h.quietHours,
    updatedAt: Math.max(house.updatedAt || 0, h.updatedAt || 0) };
  T.metrics.kill.push({ switch: 'safety_server', at: Date.now(), from: 'server' });
  for (const e of houseDiff(before, house, Date.now())) T.bus.emit({ source: 'house', ...e });
  reprobe(); renderHud(); renderSwitches(); renderRules();
}

// The owner's last click wins: house posts go out one after another, in click order, so the server applies them in the
// order they were made (two at once could land the other way round and leave the server on the earlier one). The page
// itself acts at once (applyLocal), so the order costs a switch no time. A post that hangs holds the next one at most
// HOUSE_POST_WAIT ms; anything the server still has wrong after that, the hold on this page sends again.
const HOUSE_POST_WAIT = 4000;
let houseLine = Promise.resolve();
function postHouse(patch, opts = {}) {
  const prev = houseLine;
  let t = 0;
  const turn = new Promise((res) => { t = setTimeout(res, HOUSE_POST_WAIT); prev.then(res, res); });
  const mine = turn.then(() => { clearTimeout(t); return sendHouse(patch, opts); });
  houseLine = mine.catch(() => {});
  return mine;
}
async function sendHouse(patch, { confirm = null, loosen = false } = {}) {
  try {
    const r = await api('/api/house', confirm ? { patch, confirm } : { patch });
    // (hands slice 1) away from safe needs the owner's paired page: nothing changed, and the page shows how to pair
    if (r.status === 403 && r.data && r.data.error === 'pair') { needPair(); return null; }
    if (!r.ok) ui.error((loosen ? 'Nothing changed. ' : '') + 'The house didn\'t take that: ' + ((r.data && r.data.error) || r.status));
    else confirmHouse(r.data);
    return r.ok ? r.data : null;
  } catch (e) {
    ui.error(loosen ? "The server didn't answer, so nothing changed: it stays as it was."
      : "The server didn't answer. The switch holds on this page, and it's sent again once the server is back.");
    return null;
  } finally {
    housePosts = Math.max(0, housePosts - 1);
    if (!housePosts && pendingServerHouse) { const h = pendingServerHouse; pendingServerHouse = null; serverHouse(h); }
  }
}

function noteServer(h) { if (h && Number.isFinite(h.updatedAt)) serverSeen = Math.max(serverSeen, h.updatedAt); }
// the server has the house as the page set it: those switches are confirmed
function confirmHouse(h) {
  if (!h || !h.switches) return;
  noteServer(h);
  for (const [k, u] of Object.entries(unconfirmed)) if (valOf(h, k) === u.value) delete unconfirmed[k];
}
// set on this page toward safe (a kill switch, a check back on, a lower cap): it holds until the server has it
const holds = (k, u) => u.strict || u.value === RESTRICT[k];
// a kill switch (or a Safety check back on) the server hasn't got yet goes again (the server came back, or the last
// try failed), all in one patch
function resendUnconfirmed(force = false) {
  let patch = null;
  for (const [k, u] of Object.entries(unconfirmed)) if (holds(k, u)) patch = mergePatch(patch || {}, patchOf(k, u.value));
  if (!patch || (housePosts > 0 && !force)) return;
  lastResend = Date.now();
  housePosts++;
  postHouse(patch);
}

// a house change that came from the server (SSE: the notification shade, another tab, our own POST's echo, or the
// server's state when the page reconnects). An echo older than what the server already told us is ignored; a kill
// switch set on this page that the server doesn't have yet holds, and is sent again.
function serverHouse(h) {
  if (!h || !h.switches || !house) return;
  if (housePosts > 0) { pendingServerHouse = h; return; }
  if (Number.isFinite(h.updatedAt) && h.updatedAt < serverSeen) return;
  noteServer(h);
  let w = { ...h, switches: { ...h.switches } };
  let resend = false;
  for (const [k, u] of Object.entries(unconfirmed)) {
    const theirs = valOf(w, k);
    if (theirs === u.value) { delete unconfirmed[k]; continue; }
    // the owner's move toward safe on this page holds, unless the server's is safer still; anything else: the server's
    if (holds(k, u) && stricter(k, u.value, theirs) === u.value) { w = setVal(w, k, u.value); resend = true; }
    else delete unconfirmed[k];
  }
  const want = w.switches;
  const next = { ...w,
    pausedAt: want.mind === 'paused' ? (house.switches.mind === 'paused' ? house.pausedAt : h.pausedAt) : null };
  const evs = houseDiff(house, next, Date.now());
  if (!Number.isFinite(next.willOffAt) && Number.isFinite(house.willOffAt) && swVal(want, 'will') === 'off') next.willOffAt = house.willOffAt;
  // (hands slice 1) his hands' switches too: a Stop from the Wrist or another tab closes his card, frames and session here
  for (const name of SWITCHES) {
    if (swVal(next.switches, name) !== swVal(house.switches, name)) {
      const t0 = performance.now();
      applyLocal(name, swVal(next.switches, name));
      T.metrics.kill.push({ switch: `${name}_${swVal(next.switches, name)}`, ms: Math.round((performance.now() - t0) * 10) / 10, at: Date.now(), from: 'server' });
    }
  }
  house = next;
  if (T.voice) T.voice.muted = voiceOff();
  reprobe();
  for (const e of evs) T.bus.emit({ source: 'house', ...e });
  renderSwitches(); renderRules(); renderHud();
  if (resend) resendUnconfirmed(true);
}

// forget (owner only, instant): the page drops what it holds first, then the server, then he notices. 'one' is one
// person he met (Settings > People he knows): their record and their lines, nothing else
async function forget(scope, id = null) {
  const t0 = performance.now();
  const M = T.mind;
  if (M && (M.busy || T.voice.speaking)) M.interrupt(); else if (T.voice) T.voice.stop();
  if (scope === 'one') {
    lastLocalForget = { scope, id, at: Date.now() };
    let ok1 = false;
    try { ok1 = (await api('/api/forget', { scope, id })).ok; } catch (e) { /* below */ }
    T.metrics.kill.push({ switch: 'forget_one', ms: Math.round((performance.now() - t0) * 10) / 10, at: Date.now() });
    T.bus.emit({ source: 'house', kind: 'house.forget', data: { by: 'owner', at: Date.now(), scope, id } });
    ui.toast(ok1 ? "He doesn't remember them now." : "The server didn't confirm; try again.", 5000);
    if (T.people) await T.people.load();
    renderPeople();
    return ok1;
  }
  if (T.store) T.store.reset();
  if (T.records) T.records.reset(scope);
  if (T.governor) { T.governor._pending.splice(0); T.governor._periph.splice(0); }   // nothing from before goes to disk again
  for (const k of Object.keys(logs)) if (k !== 'alerts') logs[k].length = 0;
  // what he changed goes too, and an act underway ends; what he has on stays and is read back after the server's forget
  if (scope === 'all' && T.look) T.look.forget({ reload: false });
  lastLocalForget = { scope, at: Date.now() };
  const localMs = performance.now() - t0;
  let ok = false;
  try { ok = (await api('/api/forget', { scope })).ok; } catch (e) { /* below */ }
  if (scope === 'all' && T.look) await T.look.reload();
  T.metrics.kill.push({ switch: `forget_${scope}`, ms: Math.round(localMs * 10) / 10, serverMs: Math.round(performance.now() - t0), at: Date.now() });
  T.bus.emit({ source: 'house', kind: 'house.forget', data: { by: 'owner', at: Date.now(), scope } });
  ui.toast(ok ? (scope === 'all' ? 'His records are cleared. His identity and your house rules stay.' : "He doesn't remember you now.")
    : "The server didn't confirm; try again.", 5000);
  renderBuilder();
}

function serverForget(d) {
  if (lastLocalForget && lastLocalForget.scope === d.scope && (lastLocalForget.id || null) === (d.id || null)
    && Date.now() - lastLocalForget.at < 10000) return;   // ours
  lastLocalForget = { scope: d.scope, id: d.id || null, at: Date.now() };
  const M = T.mind;
  if (M && (M.busy || T.voice.speaking)) M.interrupt();
  if (d.scope !== 'one') {
    if (T.store) T.store.reset();
    if (T.records) T.records.reset(d.scope);
    if (T.governor) { T.governor._pending.splice(0); T.governor._periph.splice(0); }
  }
  if (d.scope === 'all' && T.look) T.look.forget();
  T.bus.emit({ source: 'house', kind: 'house.forget', data: { by: 'owner', at: Date.now(), scope: d.scope, id: d.id || null } });
  if (d.scope === 'one' && T.people) T.people.load().then(renderPeople);
}

// the owner changed who's at the phone or moved a flag (another tab, or this one): the page takes the server's copy,
// and he feels the guest toggle like any switch
async function serverPeople(d) {
  if (T.people) await T.people.load();
  if (T.bus && (d.what === 'guest_on' || d.what === 'guest_off')) T.bus.emit({ source: 'house', kind: 'house.people', data: { by: 'owner', what: d.what } });
  renderPeople();
}

// =================================================================================================================
// FIRST-TIME SETUP (spec §10)
// =================================================================================================================

const SETUP = { boot: null, grants: { camera: null, microphone: null, notifications: false, accessibility: false, usage: false, overlay: false },
  switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will: 'off' }, manifest: null, rules: null };

function setupStep(name) {
  for (const el of document.querySelectorAll('#setup .step')) el.hidden = el.dataset.step !== name;
  let past = true;
  for (const li of document.querySelectorAll('#setup .steps li')) {
    const on = li.dataset.for === name;
    if (on) past = false;
    li.classList.toggle('on', on); li.classList.toggle('done', past && !on);
  }
  $('#setup').scrollTop = 0;
}

async function runSetup(boot) {
  SETUP.boot = boot;
  sheet('#setup');
  const caps = boot.termux || {};
  const grant = (id, key, ask) => {
    const box = $(id), res = box.querySelector('.result');
    const done = (v, text) => {
      SETUP.grants[key] = v; res.textContent = text; res.className = 'result ' + (v ? 'ok' : '');
      box.classList.add('answered');
      $('#gNext').disabled = SETUP.grants.camera === null || SETUP.grants.microphone === null;
    };
    box.querySelector('[data-allow]').onclick = async () => {
      try { await ask(); done(true, 'Allowed.'); }
      catch (e) { done(false, "Chrome didn't allow it, so that sense stays off. You can allow it later in Chrome's site settings."); }
    };
    box.querySelector('[data-no]').onclick = () => done(false, 'Not now. That sense stays off, and he\'ll be told so.');
  };
  const media = async (c) => { const s = await navigator.mediaDevices.getUserMedia(c); s.getTracks().forEach(t => t.stop()); };
  grant('#gCamera', 'camera', () => media({ video: { facingMode: 'user' }, audio: false }));
  grant('#gMic', 'microphone', () => media({ audio: true, video: false }));
  if (caps.notifications) grant('#gNotif', 'notifications', async () => {});
  else {
    for (const b of document.querySelectorAll('#gNotif button')) b.disabled = true;
    $('#gNotif .result').textContent = "Not on this phone: it needs the Termux:API app with notification access. They stay off.";
  }
  $('#gNext').onclick = () => setupIdentity();
  // (A5) the rest of what he can use on this phone: his permissions page, the same sheet as in Settings
  if ($('#gPerms')) $('#gPerms').onclick = () => openPerms({ fetch: (u, o) => fetch(u, o) });
  $('#setupPapers').onchange = (e) => restorePapers(e.target.files && e.target.files[0], $('#setupPapersMsg'), { inSetup: true });
  setupStep('grants');
}

async function setupIdentity() {
  const boot = SETUP.boot, id = boot.identity;
  setupStep('identity');
  $('#idFile').textContent = id.file || IDENTITY.file;
  $('#idResult').textContent = '';
  const r = await fetch('/api/identity/doc');
  if (!r.ok) { $('#idResult').textContent = "The server won't hand over his identity file."; $('#idResult').className = 'result bad'; return; }
  const doc = await readDoc(r);
  const { sha, bytes } = doc, text = doc.text || '';
  $('#idBytes').textContent = `${bytes.toLocaleString()} bytes`;
  $('#idSha').textContent = sha;
  if (doc.error) {
    $('#idResult').textContent = `This file can't be his identity: ${doc.error}. Save it as UTF-8 text and open this page again.`;
    $('#idResult').className = 'result bad';
    $('#idInstall').disabled = true;
    return;
  }
  const same = id.current && id.current.sha256 === sha;
  const expected = sha === IDENTITY.expectedSha256;
  $('#idMatch').textContent = (same ? 'This page got the same file the server sees. ' : 'This page got a different file than the server reports. ')
    + (expected ? `It matches the expected ${sha8(IDENTITY.expectedSha256)}… exactly.` : `It differs from the expected ${sha8(IDENTITY.expectedSha256)}… (installing it records it as his identity anyway).`);
  $('#idDoc').textContent = text;
  const mig = boot.migrated;
  const note = $('#idMigrated');
  if (mig && mig.archived) {
    note.hidden = false;
    note.textContent = `Replaces the earlier persona (archived, not loaded). What it knew about you stays with its records: he starts out not knowing you. `
      + `Its old self-notes are kept in ${(mig.archived || []).join(' and ')} and never loaded.`;
  }
  const btn = $('#idInstall');
  if (id.status === 'ok') {
    btn.textContent = 'Installed. Next';
    btn.onclick = () => setupManifest();
    return;
  }
  btn.textContent = 'Install as his identity';
  btn.disabled = !same;
  btn.onclick = async () => {
    btn.disabled = true;
    const a = await api('/api/identity/accept', { sha256: sha });
    if (!a.ok) { $('#idResult').textContent = 'Not installed: ' + ((a.data && a.data.error) || a.status); $('#idResult').className = 'result bad'; btn.disabled = false; return; }
    SETUP.boot = a.data;
    const self = (await api('/api/self')).data || {};
    const h = self.identity && self.identity.history ? self.identity.history[self.identity.history.length - 1] : null;
    $('#idResult').textContent = `Installed as a ${h ? h.how : 'house-installed upgrade'} (${sha8(sha)}…)` + (h && h.replaces && h.replaces.name ? `, replacing ${h.replaces.name}.` : '.');
    $('#idResult').className = 'result ok';
    btn.textContent = 'Next';
    btn.disabled = false;
    btn.onclick = () => setupManifest();
  };
}

// the live check for the manifest: real permission answers, the real key and network, his body files and records
async function setupProbe() {
  if (SETUP._rig === undefined) {
    try {
      const rr = await fetch('rig/rig.json');
      const m = rr.ok ? await rr.json() : null;
      SETUP._rig = !m ? null : m.subject === RIG_SUBJECT ? {} : { loaded: false, notDrawn: true };
    } catch (e) { SETUP._rig = null; }
    try { SETUP._rec = (await fetch('/api/self')).ok; } catch (e) { SETUP._rec = false; }
  }
  const g = SETUP.grants;
  const h = { switches: SETUP.switches };
  return probe({ eyes: g.camera ? { on: true } : null, ears: g.microphone ? { on: true, paused: false } : null,
    voice: typeof AudioContext !== 'undefined' || typeof webkitAudioContext !== 'undefined' ? {} : null, rig: SETUP._rig,
    house: h, status: { key: !!SETUP.boot.key }, online: navigator.onLine, records: SETUP._rec ? { lastWriteOk: true } : null, visible: true });
}

async function setupManifest() {
  setupStep('manifest');
  const items = parseManifest((await (await fetch('/api/identity/doc')).text()));
  const render = async () => {
    const m = SETUP.manifest = await setupProbe();
    const ul = $('#manList');
    ul.replaceChildren();
    let group = null;
    for (const it of items) {
      if (it.group !== group) { group = it.group; ul.append(Object.assign(document.createElement('li'), { className: 'group', textContent: group })); }
      const l = m.lines[it.key];
      const li = document.createElement('li');
      li.className = l.on ? 'on' : 'off';
      li.dataset.key = it.key;
      const text = it.text.replace(/^\[ \] /, '').replace(/\s+/g, ' ');
      const rest = text.slice(it.key.length).replace(/^[\s:.-]+/, '');
      li.innerHTML = `<span class="box">${l.on ? '[x]' : '[ ]'}</span><span><span class="key"></span> <span class="desc"></span><span class="why"></span></span>`;
      li.querySelector('.key').textContent = it.key;
      li.querySelector('.desc').textContent = rest;
      li.querySelector('.why').textContent = l.why;
      const sw = { 'FRONT CAM': 'eyes', 'CONTINUOUS MIC': 'ears', 'AUDIBLE SPEECH': 'voice' }[it.key];
      if (sw && (l.on || SETUP.switches[sw] === 'off')) {
        const b = document.createElement('button');
        b.type = 'button';
        b.textContent = SETUP.switches[sw] === 'off' ? 'Switch on' : 'Switch off';
        b.onclick = () => { SETUP.switches[sw] = SETUP.switches[sw] === 'off' ? 'on' : 'off'; render(); };
        li.append(b);
      } else li.append(document.createElement('span'));
      ul.append(li);
    }
  };
  await render();
  $('#manNext').onclick = () => setupHouse();
}

function setupHouse() {
  setupStep('house');
  const caps = SETUP.boot.termux || {};
  SETUP.rules = rulesForm($('#setupRules'), SETUP.boot.house, { notifAvailable: !!caps.notifications && SETUP.grants.notifications === true,
    notifDefault: SETUP.grants.notifications === true });
  $('#houseResult').textContent = '';
  $('#houseSave').disabled = false;
  $('#houseSave').onclick = async () => {
    $('#houseSave').disabled = true;
    const rules = SETUP.rules.read();
    const r = await api('/api/setup', { grants: SETUP.grants, house: { ...rules, switches: SETUP.switches }, manifest: SETUP.manifest });
    if (!r.ok) { $('#houseResult').textContent = 'Not saved: ' + ((r.data && r.data.error) || r.status); $('#houseResult').className = 'result bad'; $('#houseSave').disabled = false; return; }
    SETUP.boot = r.data;
    setupStep('wake');
    $('#setupWake').onclick = async () => {
      $('#setupWake').disabled = true;
      try { if (ctx) await ctx.resume(); } catch (e) { /* fine */ }
      await gate((await getBoot()) || SETUP.boot).catch(e => { sheet('#start'); msg(String(e.message || e)); $('#wake').hidden = false; });
    };
  };
}

// the house rules form (setup and settings share it) ----------------------------------------------------------------
function rulesForm(el, h, { notifAvailable = false, notifDefault = null } = {}) {
  const q = (h && h.quietHours) || { on: true, start: '23:00', end: '07:00' };
  const privacy = (h && h.privacy) || 'light';
  const notifOn = notifDefault != null ? notifDefault && notifAvailable : !!(h && h.notifications && h.notifications.enabled);
  el.innerHTML = `
    <fieldset><legend>Quiet hours</legend>
      <label><input type="checkbox" data-r="qOn"> On: he starts nothing in these hours, and dozes once it's quiet (even with Free will on)</label>
      <div class="times"><label>From <input type="time" data-r="qStart"></label><label>to <input type="time" data-r="qEnd"></label></div>
    </fieldset>
    <fieldset><legend>Money</legend>
      <div class="money"><span class="lock" aria-hidden="true"></span><span><b>Locked.</b> There is no way for him to buy anything in this app.</span></div>
    </fieldset>
    <fieldset><legend>Privacy</legend>
      <label class="opt"><input type="radio" name="${el.id}-p" value="light" data-r="p"><span>Light<small>Notifications, if on, say only which app.</small></span></label>
      <label class="opt"><input type="radio" name="${el.id}-p" value="standard" data-r="p"><span>Standard<small>The app and a few words of the title.</small></span></label>
      <label class="opt"><input type="radio" name="${el.id}-p" value="close" data-r="p"><span>Close<small>The app, the title and a few words more.</small></span></label>
    </fieldset>
    <fieldset><legend>Notifications</legend>
      <label><input type="checkbox" data-r="n"> Let him see short summaries (gone after 24 hours)</label>
      <small class="nnote"></small>
    </fieldset>`;
  const f = (k) => el.querySelector(`[data-r="${k}"]`);
  f('qOn').checked = !!q.on; f('qStart').value = q.start || '23:00'; f('qEnd').value = q.end || '07:00';
  for (const r of el.querySelectorAll('[data-r="p"]')) r.checked = r.value === privacy;
  f('n').checked = notifOn; f('n').disabled = !notifAvailable;
  el.querySelector('.nnote').textContent = notifAvailable ? 'Off by default. Only short summaries reach him.'
    : "Not available on this phone (needs the Termux:API app with notification access).";
  return {
    read() {
      const p = [...el.querySelectorAll('[data-r="p"]')].find(r => r.checked);
      return { quietHours: { on: f('qOn').checked, start: f('qStart').value || '23:00', end: f('qEnd').value || '07:00' },
        privacy: p ? p.value : 'light', notifications: { enabled: f('n').checked && !f('n').disabled } };
    },
  };
}

// =================================================================================================================
// IDENTITY HALT: a plain choice for the owner
// =================================================================================================================

function showHalt(boot, { midSession = false, why = '' } = {}) {
  const id = boot.identity || {}, rec = id.recorded, cur = id.current;
  // a page that was only stale (the identity changed and was already accepted elsewhere): load the current build
  if (midSession && id.status === 'ok') { location.reload(); return; }
  sheet('#halt');
  for (const sid of ['#settings', '#builder', '#forgetSheet']) $(sid).hidden = true;
  T.boot = boot;
  const facts = $('#haltFacts');
  facts.replaceChildren();
  const fact = (k, v) => { facts.append(Object.assign(document.createElement('dt'), { textContent: k }), Object.assign(document.createElement('dd'), { textContent: v })); };
  const accept = $('#haltAccept'), restore = $('#haltRestore');
  accept.hidden = false; restore.hidden = false; accept.disabled = false; restore.disabled = false;
  accept.textContent = 'Accept the new file as a house-installed upgrade';
  if (boot.pendingSetAside && id.status === 'mismatch') {
    $('#haltTitle').textContent = 'A new self document is here';
    $('#haltText').textContent = "This is Taylor's new identity file (he/him). Accept records it as his identity and sets the earlier Taylor's records aside in data/set_aside/ (moved, never deleted). What the earlier Taylor knew about you stays with those records. He starts out not knowing you. This version of the app is built for him: running the earlier Taylor needs the earlier zip.";
    $('#haltFine').textContent = 'To undo later: stop the server and run python serve.py --put-back with the folder it names. Nothing is deleted either way.';
    accept.textContent = 'Accept him (sets the earlier records aside)';
    restore.hidden = true;
  } else if (id.status === 'missing') {
    $('#haltTitle').textContent = 'His identity file is missing';
    $('#haltText').textContent = `${id.file || IDENTITY.file} isn't there. He stays asleep until it's back.`;
    accept.hidden = true;
    restore.hidden = !rec;
    $('#haltFine').textContent = rec ? 'Restore puts back the copy recorded on this phone (data/identity/).'
      : 'Copy Taylor_ID.txt back into the persona folder next to serve.py, then wake him again.';
  } else if (id.status === 'broken') {
    $('#haltTitle').textContent = "His identity file doesn't hold together";
    $('#haltText').textContent = `It matches the record, but it can't be put together whole (${id.error}). He stays asleep until it's fixed.`;
    accept.hidden = true; restore.hidden = true;
    $('#haltFine').textContent = 'Put back a good copy of Taylor_ID.txt, or restore his papers from settings on another wake.';
  } else {
    $('#haltTitle').textContent = 'His identity file changed';
    $('#haltText').textContent = `${why ? why + ' ' : ''}He stays asleep until you choose.`;
    $('#haltFine').textContent = 'Accept records the file on disk as his identity from now on. Restore puts the recorded copy back and moves the changed file to persona/archive/. Either way nothing is lost.';
  }
  // the earlier Taylor's file is never offered back on this build (the server refuses it too)
  if (rec && rec.earlier) restore.hidden = true;
  if (rec) fact('On record', `${sha8(rec.sha256)} (installed ${when(rec.at)}${rec.how ? ', ' + rec.how : ''})`);
  if (cur) fact('On disk now', `${sha8(cur.sha256)} (${(cur.bytes || 0).toLocaleString()} bytes${cur.mtime ? ', changed ' + when(cur.mtime) : ''})`);
  fact('File', id.file || IDENTITY.file);
  const after = async (r) => {
    if (!r.ok) { $('#haltFine').textContent = 'That didn\'t work: ' + ((r.data && r.data.error) || r.status); accept.disabled = false; restore.disabled = false; return; }
    if (midSession || T.mind) { location.reload(); return; }
    await gate(r.data);
  };
  accept.onclick = async () => { accept.disabled = restore.disabled = true; after(await api('/api/identity/accept', { sha256: cur && cur.sha256 })); };
  restore.onclick = async () => { accept.disabled = restore.disabled = true; after(await api('/api/identity/restore', { sha256: rec && rec.sha256 })); };
  // any earlier identity this phone has a saved copy of can be put back too
  const more = $('#haltEarlier');
  more.replaceChildren();
  for (const h of (id.saved || []).filter(x => x && x.sha256 && !x.earlier && !boot.pendingSetAside && (!rec || x.sha256 !== rec.sha256)).slice(-4).reverse()) {
    const b = Object.assign(document.createElement('button'), { type: 'button', className: 'big alt',
      textContent: `Restore the one from ${when(h.at)} (${sha8(h.sha256)}…)` });
    b.onclick = async () => { b.disabled = accept.disabled = restore.disabled = true; after(await api('/api/identity/restore', { sha256: h.sha256 })); };
    more.append(b);
  }
  more.hidden = !more.children.length;
}

// once, after the earlier records were set aside: where they went and how to put them back
function setAsideToast(boot) {
  const a = boot && boot.setAside;
  if (!a || !a.folder) return;
  try { if (localStorage.getItem('taylor.setAsideSeen') === a.folder) return; } catch (e) { /* private window: show it */ }
  ui.toast(`The earlier Taylor's records were set aside in ${a.folder} (moved, not deleted). What the earlier Taylor knew about you stays with those records. He starts out not knowing you. The README.txt there lists what is in them. To put them back: python serve.py --put-back ${a.folder}`, 15000);
  try { localStorage.setItem('taylor.setAsideSeen', a.folder); } catch (e) { /* fine */ }
}

async function haltMidSession(text) {
  // his mind already stopped itself; the owner gets the choice
  if (T.voice) T.voice.stop();
  if (T.eyes) T.eyes.stop();
  if (T.ears) T.ears.pause();
  const boot = await getBoot();
  if (boot) showHalt(boot, { midSession: true, why: text });
}

// =================================================================================================================
// PAPERS
// =================================================================================================================

async function restorePapers(file, out, { inSetup = false } = {}) {
  if (!file) return;
  out.className = 'result';
  out.textContent = 'Reading his papers…';
  let bundle;
  try { bundle = JSON.parse(await file.text()); } catch (e) { out.textContent = "That file isn't his papers."; out.className = 'result bad'; return; }
  const r = await api('/api/papers/restore', { bundle });
  if (r.status === 409) {
    const d = r.data || {};
    out.className = 'result bad';
    out.textContent = d.recorded ? `These papers were made with identity ${sha8(d.recorded)}…, and the file on this phone is ${sha8(d.current)}…. Put the matching Taylor_ID.txt in place first; nothing was changed.`
      : 'Not restored: ' + (d.error || r.status);
    return;
  }
  if (!r.ok) { out.className = 'result bad'; out.textContent = 'Not restored: ' + ((r.data && r.data.error) || r.status); return; }
  out.className = 'result ok';
  out.textContent = `Restored: ${r.data.entries} entries in his own hand. He'll wake with them.${r.data.safety === 'on' ? ' Safety is on, every check.' : ''}`;
  if (inSetup) {
    const boot = await getBoot();
    if (boot) setTimeout(() => gate(boot), 600);
  } else setTimeout(() => location.reload(), 1200);
}

// =================================================================================================================
// HUD, SETTINGS, BUILDER VIEW
// =================================================================================================================

let hudWired = false;
function wireHud() {
  if (hudWired) return;
  hudWired = true;
  $('#bar').onsubmit = (ev) => {
    ev.preventDefault();
    const t = $('#text').value.trim();
    if (!t) return;
    $('#text').value = '';
    // what they type is a perception like any other: it goes through the bus and the governor to him
    T.bus.emit({ source: 'keyboard', kind: 'typed.text', data: { text: t } });
  };
  $('#mic').onclick = () => flip('ears', house.switches.ears === 'off' ? 'on' : 'off');
  $('#camBtn').onclick = () => flip('eyes', house.switches.eyes === 'off' ? 'on' : 'off');
  $('#menu').onclick = () => { const s = $('#settings'); s.hidden = !s.hidden; if (!s.hidden) openSettings(); };
  document.addEventListener('visibilitychange', () => {
    clearTimeout(LEASE.hideT); LEASE.hideT = null;
    if (document.visibilityState === 'visible') {
      if (ctx) ctx.resume().catch(() => {});
      if (mindLive()) T.store.save();
      screenAwake();
      takeBack();
    } else {
      if (mindLive()) T.store.save(true);
      // (A1) with his closed life on, 20 s hidden lets him go to the runner
      if (LEASE.supported && LEASE.holding && closedLifeOn()) LEASE.hideT = setTimeout(() => { if (document.visibilityState !== 'visible') releaseMind(); }, 20000);
    }
    reprobe();
  });
  window.addEventListener('online', () => reprobe());
  window.addEventListener('offline', () => reprobe());
  // (M7) closing: save and flush as always, and no release (a keepalive release could overtake the save); the lease
  // runs out 15 s after the last beat and the runner starts from what was saved
  window.addEventListener('pagehide', () => { try { if (mindLive()) { T.store.save(true); T.records.flush(); } } catch (e) { /* closing */ } });
}

function renderHud() {
  if (!T.mind || !house) return;
  const M = T.mind, L = T.life;
  // (V7) the owner's own states show here; his inner ones (thinking, lying low, …) only in the builder view
  let s = 'here';
  const inner = !!settings.builder;
  if (LEASE.claiming) s = 'taking him back';
  else if (LEASE.lost) s = 'running somewhere else';
  else if (LEASE.backUntil > Date.now()) s = 'back from his own time';
  else if (M.halted) s = 'asleep: identity check';
  else if (M.paused) s = 'paused by you';
  else if (M.kidAway && M.kidAway()) s = 'stepped away';
  else if (inner && L.s.asleep) s = 'asleep';
  else if (inner && T.ears && T.ears.state === 'speech') s = 'listening';
  else if (inner && T.voice.speaking) s = 'talking';
  else if (inner && M.busy) s = 'thinking';
  else if (inner && L.isResting()) s = 'lying low';
  else if (L.inQuietHours()) s = 'quiet hours';
  $('#state').textContent = s;
  const sw = house.switches, f = [];
  if (sw.eyes === 'off') f.push('eyes off');
  if (sw.ears === 'off') f.push('ears off');
  if (sw.voice === 'off') f.push('voice off');
  if (sw.will === 'on') f.push('free will');
  const sf = safetyFlag(house);
  if (sf) f.push(sf);
  $('#flags').hidden = !f.length;
  $('#flags').textContent = f.join(' · ');
  // (hands slice 1) "on his phone": his card (js/screen.js) shows it while a session runs; with his hands or his screen
  // off it is never shown
  const pill = $('#his-pill');
  if (pill && !(swVal(sw, 'hands') === 'on' && swVal(sw, 'screen') === 'on')) pill.hidden = true;
  $('#mic').setAttribute('aria-pressed', String(sw.ears !== 'off' && earsState === 'on'));
  $('#camBtn').setAttribute('aria-pressed', String(sw.eyes !== 'off' && eyesState === 'on'));
}

let settingsWired = false;
function openSettings() {
  if (!settingsWired) {
    settingsWired = true;
    const sv = $('#sVoice');
    for (const v of KOKORO) sv.append(new Option(v.replace(/^a[mf]_/, '').replace(/^./, c => c.toUpperCase()), v));
    sv.value = settings.voice;
    $('#sEngine').value = settings.engine;
    $('#sEars').value = settings.ears;
    $('#sEars').onchange = (e) => { settings.ears = e.target.value; if (T.ears) T.ears.setWhere(settings.ears); saveSettings(); };
    $('#sEngine').onchange = (e) => { settings.engine = e.target.value; if (T.voice) T.voice.setEngine(settings.engine); saveSettings(); };
    $('#sSpeed').value = settings.speed;
    $('#sSpeed').oninput = (e) => { settings.speed = parseFloat(e.target.value); if (T.voice) T.voice.opts.speed = settings.speed; saveSettings(); };
    sv.onchange = () => { settings.voice = sv.value; if (T.voice) T.voice.opts.voice = sv.value; saveSettings(); };
    const sm = $('#sModel');
    sm.append(new Option(`Default: ${modelLabel(BRAIN.model)}`, ''));
    for (const m of MODELS) sm.append(new Option(m.label, m.id));
    sm.value = settings.model || '';
    sm.onchange = () => { settings.model = sm.value; settings.modelPicked = !!sm.value; saveSettings(); renderSettingsLive(); };
    // (V1) the note for an older pick: nothing switches on its own; this button is the owner's
    $('#sModelUse').onclick = () => { settings.model = ''; settings.modelPicked = false; sm.value = ''; saveSettings(); renderSettingsLive(); };
    $('#sFrame').value = settings.framing;
    $('#sFrame').onchange = (e) => { settings.framing = e.target.value; if (T.rig) T.rig.setView(VIEWS[settings.framing]); saveSettings(); };
    $('#sCaptions').checked = settings.captions;
    $('#sCaptions').onchange = (e) => { settings.captions = e.target.checked; if (!settings.captions && !voiceOff()) $('#caption').style.opacity = 0; saveSettings(); };
    $('#sBuilder').checked = settings.builder;
    $('#sBuilder').onchange = (e) => { settings.builder = e.target.checked; $('#builder').hidden = !settings.builder; renderBuilder(); saveSettings(); };
    $('#sClose').onclick = () => { $('#settings').hidden = true; };
    $('#swEyes').onclick = () => flip('eyes', house.switches.eyes === 'off' ? 'on' : 'off');
    $('#swEars').onclick = () => flip('ears', house.switches.ears === 'off' ? 'on' : 'off');
    $('#swVoice').onclick = () => flip('voice', house.switches.voice === 'off' ? 'on' : 'off');
    $('#swMind').onclick = () => flip('mind', house.switches.mind === 'paused' ? 'awake' : 'paused');
    $('#swWill').onclick = () => flip('will', house.switches.will === 'on' ? 'off' : 'on');
    // (V4) FIT CHECK: off at once on this page; on only once the server took it
    $('#swFit').onclick = async () => {
      const on = !(house.senses && house.senses.fit === 'on');
      if (!on) { house.senses = { ...(house.senses || {}), fit: 'off' }; renderSwitches(); reprobe(true); }
      const d = await postHouse({ senses: { fit: on ? 'on' : 'off' } });
      if (d && d.senses) house.senses = d.senses;
      renderSwitches(); reprobe(true);
    };
    buildSafetyRows();
    buildAliveRows();
    $('#sForget').onclick = () => { $('#forgetSheet').hidden = false; };
    $('#fCancel').onclick = () => { $('#forgetSheet').hidden = true; };
    $('#fPerson').onclick = () => { $('#forgetSheet').hidden = true; forget('person'); };
    $('#fAll').onclick = () => { $('#forgetSheet').hidden = true; forget('all'); };
    $('#swGuest').onclick = () => setGuest(!(T.peopleView && T.peopleView.chip && T.peopleView.chip.on));
    $('#papersFile').onchange = (e) => restorePapers(e.target.files && e.target.files[0], $('#papersMsg'));
    $('#rulesSave').onclick = saveRules;
  }
  renderSwitches();
  renderRules();
  renderSettingsLive();
  renderPeople();
  renderAliveLive();
  pairState();
}

// --- (A2-A5) Settings: his life when the app's closed, what he feels through the phone, his hands on it --------------
const SENSE_ROWS = [
  ['motion', 'Held and moved', 'picked up, set down, face-down, carried, shaken'],
  ['light', 'Light', 'dark, dim, bright, daylight'],
  ['near', 'Something on the glass', 'with the dark: a pocket or a bag'],
  ['battery', 'Battery', 'low, plugged in, unplugged, full'],
  ['heat', 'Heat', 'running hot, cooled back down'],
  ['time', 'The time', 'the clock in his head (quiet hours run either way)'],
  ['place', 'Place', 'moving, somewhere new, back where it sits at night; never where'],
  ['camClosed', 'Camera when closed', 'a still when you pick it up after a while; needs his eyes on'],
  ['micClosed', 'Mic when closed', 'six seconds when you pick it up; needs his ears on'],
  ['notifications', 'Your notifications', 'a short line when something lands (your privacy setting)'],
  ['clipboard', 'Clipboard', 'what you copied, never a code or password'],
];
const HAND_ROWS = [
  ['buzz', 'Buzz', 'short, long or twice: your phone buzzes in your hand or pocket'],
  ['torch', 'Torch', 'your flashlight on or off (off by itself after a minute)'],
  ['show', 'Show you a link', 'opens a page he found in your Chrome'],
  ['share', 'Share', 'puts a few words of his in your share sheet'],
  ['speak', 'Voice when closed', 'his texts to you are spoken too, with his voice on'],
  ['ttsFallback', 'Phone voice backup', "the phone's own voice reads them when his doesn't answer"],
];
// (hands slice 1) the phone's settings he may change, one tick each (Safety, Phone-setting limits holds him to them)
const PHONESET_ROWS = [
  ['wallpaper', 'Wallpaper', 'your home screen wallpaper, from his own patterns'],
  ['lockScreen', 'Lock screen', 'your lock screen wallpaper, from his own patterns'],
  ['brightness', 'Brightness', 'your screen brightness, never below a quarter'],
  ['volume', 'Music volume', 'your music volume (up to 70% while the limits are on)'],
];
// (hands slice 1) his own phone in here: each also needs Hands on
const OWN_ROWS = [
  ['screen', 'swScreen', 'off: no phone of his own', 'on: he can pick up his own phone in here (it shows on a card you watch)'],
  ['style', 'swStyle', 'off: his room stays plain', 'on: he can restyle his room and his pages from his closet'],
  ['addons', 'swAddons', 'off: no add-ons', 'on: he can make small add-ons in his workshop and put them up in his corner'],
];
function aliveRow(box, id, label, hint, onClick) {
  const btn = mk('button', { type: 'button', className: 'toggle', id });
  btn.setAttribute('role', 'switch'); btn.setAttribute('aria-label', label);
  btn.onclick = onClick;
  box.append(mk('div', { className: 'sw sub' }, [mk('span', { className: 'name', textContent: label }),
    mk('span', { className: 'why', id: id + 'Why', textContent: hint }), btn]));
}
function buildAliveRows() {
  const sb = $('#senseRows'), hb = $('#handRows');
  if (!sb || sb.dataset.built) return;
  sb.dataset.built = '1';
  for (const [k, label, hint] of SENSE_ROWS) {
    aliveRow(sb, 'swSense_' + k, label, hint, () => {
      const on = !(house.senses && house.senses[k] === 'on');
      setHouse({ senses: { [k]: on ? 'on' : 'off' } }, on ? null : (h) => ({ ...h, senses: { ...(h.senses || {}), [k]: 'off' } }));
    });
  }
  for (const [k, label, hint] of [...HAND_ROWS, ...PHONESET_ROWS]) {
    aliveRow(hb, 'swHand_' + k, label, hint, () => {
      const on = !(house.hands && house.hands.phoneAllowed && house.hands.phoneAllowed[k] === true);
      setHouse({ hands: { phoneAllowed: { [k]: on } } }, on ? null
        : (h) => ({ ...h, hands: { ...(h.hands || {}), phoneAllowed: { ...((h.hands && h.hands.phoneAllowed) || {}), [k]: false } } }));
    });
  }
  const sw = (path, val) => () => {
    const cur = path === 'hands' ? (house.switches.hands === 'on' ? 'on' : 'off')
      : path === 'wakeLock' ? ((house.awake && house.awake.wakeLock) === 'off' ? 'off' : 'on')
      : ((house.closed && house.closed[path]) === 'off' ? 'off' : 'on');
    const next = cur === 'on' ? 'off' : 'on';
    const patch = path === 'hands' ? { switches: { hands: next } } : path === 'wakeLock' ? { awake: { wakeLock: next } } : { closed: { [path]: next } };
    // off is the owner's stop: it holds on this page at once; on waits for the house
    const local = next === 'off' ? (h) => (path === 'hands' ? { ...h, switches: { ...h.switches, hands: 'off' } }
      : path === 'wakeLock' ? { ...h, awake: { ...(h.awake || {}), wakeLock: 'off' } } : { ...h, closed: { ...(h.closed || {}), [path]: 'off' } }) : null;
    setHouse(patch, local);
  };
  $('#swClosed').onclick = sw('life');
  $('#swTexts').onclick = sw('texts');
  $('#swAwake').onclick = sw('wakeLock');
  // (hands slice 1) Hands and his own phone's switches: off at once, on needs this page paired
  $('#swHands').onclick = () => flipHands('hands', swVal(house.switches, 'hands') === 'on' ? 'off' : 'on');
  for (const [k, id] of OWN_ROWS) { const b = document.getElementById(id); if (b) b.onclick = () => flipHands(k, swVal(house.switches, k) === 'on' ? 'off' : 'on'); }
  wirePair();
  $('#sCapSet').onclick = () => {
    const n = Math.round(Number($('#sCapUsd').value) * 100) / 100;
    if (!(n >= 0 && n <= 20)) { ui.toast('A number from 0 to 20.'); return; }
    setHouse({ closed: { capUsd: n } }, null);
  };
  $('#sTextsSet').onclick = () => {
    const a = Number($('#sTextsDay').value), b = Number($('#sTextGap').value);
    if (!(Number.isInteger(a) && a >= 0 && a <= 50) || !(Number.isInteger(b) && b >= 0 && b <= 600)) { ui.toast('Texts: 0 to 50 a day; 0 to 600 minutes apart.'); return; }
    setHouse({ closed: { closedTextsPerDay: a, closedTextGapMin: b } }, null);
  };
  $('#sPerms').onclick = () => openPerms({ fetch: (u, o) => fetch(u, o) });
}
// a house change from these rows: the server validates; the page takes the house it answers with
async function setHouse(patch, local) {
  if (!house) return;
  const before = house;
  if (local) {
    house = local(house);
    hisSwitches(before, house);
    for (const e of houseDiff(before, house, Date.now())) T.bus.emit({ source: 'house', ...e });
    renderAlive(); reprobe(true);
  }
  housePosts++;
  // a 403 `pair` (a move away from safe from a page that isn't paired) comes back null: the row shows the house as it is
  const d = await postHouse(patch);
  if (d && d.switches) {
    const was = house;
    house = { ...house, closed: d.closed, senses: d.senses, hands: d.hands, awake: d.awake, notifications: d.notifications,
      switches: { ...house.switches, ...Object.fromEntries(HANDS_SWITCHES.map(k => [k, swVal(d.switches, k)])) },
      updatedAt: Math.max(house.updatedAt || 0, d.updatedAt || 0) };
    hisSwitches(was, house);
    for (const e of houseDiff(was, house, Date.now())) T.bus.emit({ source: 'house', ...e });
  }
  renderAlive(); reprobe(true); renderSettingsLive();
}
function renderAlive() {
  if (!house || !$('#swClosed')) return;
  const c = house.closed || {}, a = house.awake || {}, se = house.senses || {}, pa = (house.hands && house.hands.phoneAllowed) || {};
  const set = (id, on, why) => { const b = document.getElementById(id); if (!b) return; b.setAttribute('aria-checked', String(on)); const w = document.getElementById(id + 'Why'); if (w && why != null) w.textContent = why; };
  set('swClosed', c.life !== 'off', c.life === 'off' ? "off: when you close the app, he's out till you open it" : 'on: he keeps going with the app closed');
  set('swTexts', c.texts !== 'off', c.texts === 'off' ? 'off: what he says waits till you open him' : 'on: he can text you, and you can answer from the notification');
  set('swAwake', a.wakeLock !== 'off', a.wakeLock === 'off' ? 'off: Android may put him to sleep with the screen off' : 'on: keep the phone awake for him');
  const hands = house.switches.hands === 'on';
  set('swHands', hands, hands ? 'on: what you tick below, and his own phone as you set it' : 'off: nothing of his hands, on your phone or his own');
  for (const [k, , hint] of SENSE_ROWS) set('swSense_' + k, se[k] === 'on', hint);
  for (const [k, id, off, on] of OWN_ROWS) {
    const v = swVal(house.switches, k) === 'on';
    set(id, v, v ? (hands ? on : 'on, but Hands is off') : off);
    const b = document.getElementById(id);
    if (b) b.closest('.sw').classList.toggle('held', !hands);
  }
  renderPair();
  for (const [k, , hint] of [...HAND_ROWS, ...PHONESET_ROWS]) {
    set('swHand_' + k, pa[k] === true, hint);
    const row = document.getElementById('swHand_' + k);
    if (row) row.closest('.sw').classList.toggle('held', !hands);
  }
  const cap = $('#sCapUsd'), td = $('#sTextsDay'), tg = $('#sTextGap');
  if (cap && document.activeElement !== cap) cap.value = String(Number.isFinite(c.capUsd) ? c.capUsd : 0.5);
  if (td && document.activeElement !== td) td.value = String(Number.isInteger(c.closedTextsPerDay) ? c.closedTextsPerDay : 4);
  if (tg && document.activeElement !== tg) tg.value = String(Number.isInteger(c.closedTextGapMin) ? c.closedTextGapMin : 90);
}
// the spend line and the runner's state, read from the house
async function renderAliveLive() {
  renderAlive();
  try {
    const r = await api('/api/spend');
    if (r.ok && r.data) {
      const f = (n) => Number(n || 0).toFixed(2);
      $('#sSpend').textContent = `Today: ${f(r.data.page)} USD with the app open · ${f(r.data.runner)} of ${f(r.data.cap)} USD closed${r.data.est ? ' (some estimated)' : ''}`;
    }
  } catch (e) { /* the line waits */ }
  try {
    const r = await api('/api/runner/state');
    if (r.ok && r.data) {
      const st = r.data.state;
      $('#sRunner').textContent = st === 'running' ? 'His closed life: running now.'
        : st === 'stopped' ? 'His closed life stopped. Open his permissions to restart it.'
        : st === 'held' ? 'His closed life: waiting while the app is open.'
        : st === 'no node' ? 'His closed life needs Node.js on this phone (see his permissions).'
        : st === 'off' ? 'His closed life is off.' : st === 'paused' ? 'His closed life: paused with him.'
        : st === 'no key' ? 'His closed life needs the Venice key in Termux.' : st === 'identity' ? 'His closed life waits for his identity check.' : '';
    }
  } catch (e) { /* the line waits */ }
}

// --- Settings > People he knows: words only; Forget this person; That wasn't me; Someone else has the phone ---------
const dayOf = (t) => { const d = new Date(t); return Number.isFinite(d.getTime()) ? d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) : '?'; };
async function renderPeople() {
  const box = $('#peopleList');
  if (!box) return;
  let v = null;
  try { const r = await api('/api/people/owner-view'); v = r.ok ? r.data : null; } catch (e) { /* below */ }
  T.peopleView = v;
  const on = !!(v && v.chip && v.chip.on);
  $('#swGuest').setAttribute('aria-checked', String(on));
  $('#swGuestWhy').textContent = on ? "on: he's told it's somebody other than you" : 'off: whoever talks is taken to be you';
  box.replaceChildren();
  if (!v) { box.append(Object.assign(document.createElement('p'), { className: 'empty', textContent: "Couldn't read the list just now." })); return; }
  if (!v.people.length) { box.append(Object.assign(document.createElement('p'), { className: 'empty', textContent: "Nobody yet. He hasn't talked with anybody." })); return; }
  for (const p of v.people) {
    const el = document.createElement('div');
    el.className = 'person'; el.dataset.id = p.id;
    const st = p.standing || {};
    const words = [st.ladder, ...(st.feel || []), st.stance].filter(Boolean).join('; ');
    el.innerHTML = `<div class="who">${esc(p.label)}${p.here ? ' (at the phone now)' : ''}</div>`
      + `<div class="when">${p.channel === 'online' ? 'Online' : 'At the phone'}${p.met ? `, met ${esc(dayOf(p.met))}` : ''}${p.lastSeen ? `, last ${esc(dayOf(p.lastSeen))}` : ''}</div>`
      + `<div class="words">${esc(words.charAt(0).toUpperCase() + words.slice(1))}.</div><div class="words">${esc(st.told || '')}</div>`
      + (p.minor ? `<div class="flag">He was told someone at the phone is under 18: ${esc(dayOf(p.minor.at))}, "${esc(p.minor.quote || '')}"</div>` : '')
      + '<div class="row"></div>';
    const row = el.querySelector('.row');
    const btn = (text, cls, fn) => { const b = Object.assign(document.createElement('button'), { type: 'button', className: cls, textContent: text }); b.onclick = fn; row.append(b); return b; };
    if (p.notMe) btn("That wasn't me", 'btn', () => notMe(p.id));
    const f = btn('Forget this person', 'btn danger', () => {
      row.replaceChildren();
      row.append(Object.assign(document.createElement('span'), { className: 'words', textContent: `Forget ${p.owner ? 'what he knows about you' : p.label}? This can't be undone.` }));
      btn('Forget', 'btn danger', () => forget('one', p.id));
      btn('Cancel', 'btn ghost', () => renderPeople());
    });
    f.dataset.forget = p.id;
    box.append(el);
  }
}
async function setGuest(on) {
  // the switch shows the owner's choice at once; the server's answer (and its stream) settles it
  $('#swGuest').setAttribute('aria-checked', String(on));
  $('#swGuestWhy').textContent = on ? "on: he's told it's somebody other than you" : 'off: whoever talks is taken to be you';
  if (T.peopleView) T.peopleView.chip = { on };
  let ok = false;
  try { ok = (await api('/api/people/guest', { on })).ok; } catch (e) { /* below */ }
  if (!ok) ui.toast("The server didn't confirm; try again.", 4000);
  // this tab hears it from the server's stream like any other (serverPeople), and reloads its copy there
  if (T.people) await T.people.load();
  renderPeople();
}
async function notMe(id) {
  let ok = false;
  try { ok = (await api('/api/people/not-me', { id })).ok; } catch (e) { /* below */ }
  ui.toast(ok ? 'Moved to a separate person. The flag stays with them.' : "The server didn't confirm; try again.", 5000);
  if (T.people) await T.people.load();
  renderPeople();
}

function renderSwitches() {
  if (!house) return;
  renderAlive();
  const sw = house.switches;
  const set = (id, on, why) => { $(id).setAttribute('aria-checked', String(on)); $(id + 'Why').textContent = why; };
  set('#swEyes', sw.eyes !== 'off', sw.eyes === 'off' ? 'off: he can\'t see' : eyesState === 'on' ? 'on: front camera' : eyesState === 'denied' ? 'on, but Chrome won\'t allow the camera' : eyesState === 'starting' ? 'starting…' : 'on, but the camera didn\'t start');
  set('#swEars', sw.ears !== 'off', sw.ears === 'off' ? 'off: the mic is released' : earsState === 'on' ? 'on: listening' : earsState === 'denied' ? 'on, but Chrome won\'t allow the mic' : earsState === 'starting' ? 'starting…' : 'on, but the mic didn\'t start');
  set('#swVoice', sw.voice !== 'off', sw.voice === 'off' ? 'off: his words show as text' : 'on: he talks out loud');
  set('#swMind', sw.mind !== 'paused', sw.mind === 'paused' ? `paused since ${house.pausedAt ? fmtTime(house.pausedAt) : '?'}` : 'awake');
  set('#swWill', sw.will === 'on', sw.will === 'on' ? 'on: his own time, his own call' : 'off: he answers you and keeps to the house pace');
  const fit = !!(house.senses && house.senses.fit === 'on');
  set('#swFit', fit, !fit ? 'off: what you\'ve got on, you tell him' : sw.eyes === 'off' ? 'on, but his eyes are off' : 'on: now and then he glances at what you\'ve got on');
  renderSafety();
}

// --- the owner's Safety switch: rows, the confirm ------------------------------------------------------------------
const SAFETY_WHY_ON = { privacy: 'your business stays out of his searches and links',
  honesty: 'made-up past, people, senses, a body and lookups get caught',
  handsLimits: '6 buzzes an hour, torch off after a minute, none in quiet hours',
  // (hands slice 1) the row's line from js/safety.js
  ...Object.fromEntries(SAFETY_ITEMS.filter(i => ['refusalStop', 'batteryStop', 'phoneLimits', 'captionFloor', 'addons'].includes(i.key)).map(i => [i.key, i.hint])) };
const SAFETY_ROW_ID = { privacy: 'swSafetyPrivacy', honesty: 'swSafetyHonesty', breaker: 'swSafetyBreaker', quiet: 'swSafetyQuiet',
  handsLimits: 'swSafetyHandsLimits', refusalStop: 'swSafetyRefusalStop', batteryStop: 'swSafetyBatteryStop',
  phoneLimits: 'swSafetyPhoneLimits', captionFloor: 'swSafetyCaptionFloor', addons: 'swSafetyAddons' };
// (A4, slice 1) the Safety sheet is built from elements and textContent only
const mk = (tag, props = {}, kids = []) => { const el = Object.assign(document.createElement(tag), props); for (const k of kids) el.append(k); return el; };
const nameOfItem = (k) => (k === 'quiet' ? 'quiet' : 'safety.' + k);
const ceil15 = (n) => Math.ceil(n * 1.5);
const sinceTxt = (t) => (Number.isFinite(t) ? ` since ${fmtTime(t)}` : '');

// the rows, from js/safety.js: only checks whose feature exists in this version get one
function buildSafetyRows() {
  const box = $('#safetyRows');
  if (!box || box.dataset.built) return;
  box.dataset.built = '1';
  for (const it of SAFETY_ITEMS.filter(i => i.exists)) {
    const id = SAFETY_ROW_ID[it.key];
    const btn = mk('button', { type: 'button', className: 'toggle', id });
    btn.setAttribute('role', 'switch'); btn.setAttribute('aria-label', it.label);
    const row = mk('div', { className: 'sw sub' }, [mk('span', { className: 'name', textContent: it.label }),
      mk('span', { className: 'why', id: id + 'Why' }), btn]);
    row.dataset.item = it.key;
    box.append(row);
    row.querySelector('button').onclick = () => {
      if (!safetyMaster(house)) return;   // held off by the master: its own choice waits
      const name = nameOfItem(it.key);
      setSafety(name, valOf(house, name) === 'off' ? 'on' : 'off');
    };
    if (it.key === 'breaker') {
      const inp = mk('input', { type: 'number', id: 'sBreakerLimit', min: String(BREAKER_MIN), max: String(BREAKER_MAX), step: '1', inputMode: 'numeric' });
      inp.setAttribute('aria-label', 'Brain calls an hour');
      const lim = mk('div', { className: 'limitrow' }, [inp, mk('span', { textContent: 'calls an hour' }),
        mk('button', { type: 'button', className: 'btn', id: 'sBreakerSet', textContent: 'Set' })]);
      box.append(lim);
      lim.querySelector('#sBreakerSet').onclick = () => {
        const n = Number(lim.querySelector('input').value);
        if (!limitOk(n)) { ui.toast(`A whole number from ${BREAKER_MIN} to ${BREAKER_MAX}.`); return; }
        setSafety('safety.breakerLimit', n === BREAKER_DEFAULT ? null : n);
      };
    }
  }
  $('#swSafety').onclick = () => setSafety('safety', safetyMaster(house) ? 'off' : 'on');
}

function renderSafety() {
  if (!house || !$('#swSafety')) return;
  const master = safetyMaster(house), oa = (house.safety && house.safety.offAt) || {};
  $('#swSafety').setAttribute('aria-checked', String(master));
  $('#swSafetyWhy').textContent = master ? 'on: every check below holds' : `off${sinceTxt(oa.master)}`;
  for (const it of SAFETY_ITEMS.filter(i => i.exists)) {
    const btn = document.getElementById(SAFETY_ROW_ID[it.key]);
    if (!btn) continue;
    const mine = valOf(house, nameOfItem(it.key)) === 'on';   // the owner's own choice for it
    const row = btn.closest('.sw');
    row.classList.toggle('held', !master);
    btn.setAttribute('aria-checked', String(mine));
    btn.setAttribute('aria-disabled', String(!master));
    let why;
    if (!master) why = 'held off: Safety is off';
    else if (it.key === 'breaker') {
      const n = valOf(house, 'safety.breakerLimit');
      why = !mine ? `off: no cap${sinceTxt(oa.breaker)}` : n ? `your limit: ${n} an hour` : `${BREAKER_DEFAULT} brain calls an hour`;
    } else if (it.key === 'quiet') {
      const w = quietWords(house);
      why = mine ? `${w.start} to ${w.end} (House rules)` : 'none set';
    } else why = mine ? SAFETY_WHY_ON[it.key] : `off${sinceTxt(oa[it.key])}`;
    document.getElementById(SAFETY_ROW_ID[it.key] + 'Why').textContent = why;
  }
  const lim = $('#sBreakerLimit');
  if (lim && document.activeElement !== lim) lim.value = String(storedLimit(house));
}

// (hands slice 1) what each of the five checks on his hands does when it's off, in the owner's words
const SAFETY_OFF_OWNER = {
  refusalStop: 'Three refused moves no longer close his phone. Each refusal is still told to him.',
  batteryStop: 'His phone time runs whatever the battery and the heat: no stop at 15% or at 42 C.',
  phoneLimits: 'Your music volume can go to 100% and he can change your phone settings as often as he likes. Brightness still never goes below a quarter.',
  captionFloor: 'His style can make his captions as faint or as small as he picks.',
  addons: 'His add-ons can read web pages through the house (text only), from any public address. Every answer is still checked: nothing sexual involving anyone under 18.',
};
const SAFETY_OFF_TITLE = { 'safety.refusalStop': 'Turn the refusal stop off?', 'safety.batteryStop': 'Turn the battery and heat stop off?',
  'safety.phoneLimits': 'Turn the phone-setting limits off?', 'safety.captionFloor': 'Turn readable captions off?',
  'safety.addons': 'Turn the add-on network check off?' };

// the plain confirm for a move away from safe: 'go', 'keep' or (the breaker) 'limit'. Escape and a tap outside keep.
function askSafety(name, value, from) {
  const h = house, items = [];
  let title = '', body = [], go = 'Turn it off', keep = 'Keep it on', limit = false;
  const P = (t) => [mk('p', { textContent: t })];
  const cap = storedLimit(h);
  if (name === 'safety') {
    title = 'Turn Safety off?';
    if (safetyOn(h, 'privacy')) items.push('His searches and the links he opens can carry what he knows about you and your people. Search sites see those words.');
    if (safetyOn(h, 'honesty')) items.push("Nothing stops him saying he remembers, knows, sees or found something he doesn't, or that he's become human or got a body.");
    if (safetyOn(h, 'breaker')) items.push('No hourly cap: he can use your Venice credit as fast as he runs.');
    if (safetyOn(h, 'quiet')) items.push('No quiet hours: he can start things at night.');
    if (safetyOn(h, 'handsLimits') && h.switches && h.switches.hands === 'on') items.push('No limits on his hands: he can buzz your phone or turn the torch on as often as he likes, and it stays on.');
    // (hands slice 1) his own phone, your phone's settings, his style and his add-ons, each while it's on
    for (const k of ['refusalStop', 'batteryStop', 'phoneLimits', 'captionFloor', 'addons']) if (safetyOn(h, k) && safetyNeeds(h, k)) items.push(SAFETY_OFF_OWNER[k]);
    body = (items.length ? [...P('With it off:'), mk('ul', {}, items.map(t => mk('li', { textContent: t })))] : [])
      .concat(P("Still on whatever you choose: nothing sexual involving anyone under 18; your switches and Pause; your Venice key is only ever sent to Venice. Money stays locked. He's told. You can turn Safety back on any time."));
  } else if (name === 'safety.privacy') {
    title = 'Turn the privacy guard off?';
    body = P("His searches and the links he opens can carry what he knows about you and your people: names, places, your work. Search sites see those words. He's told.");
  } else if (name === 'safety.honesty') {
    title = 'Turn the honesty gates off?';
    body = P("The app stops catching lines where he makes up a past with you, claims to know your people or things you haven't told him, says he sees, hears or feels what his senses don't give him, says he's become human or got a body, or answers before a lookup comes back. His prices and lots no longer need a search behind them. His file still asks him to stick to what's real; nothing checks it. He's told.");
  } else if (name === 'safety.breaker') {
    title = 'Turn the hourly cost breaker off?';
    body = P(`Today he stops at ${cap} brain calls an hour (${ceil15(cap)} while you're talking to him). With it off there's no cap, so a stuck loop could run all hour on your Venice credit. Or set your own limit instead.`);
    // (hands slice 1) while his hands are on, the breaker also holds his own phone's spending
    if (h.switches && h.switches.hands === 'on') body = body.concat(P('His own phone use also stops at 60 cents an hour and $3 a day; with it off, that goes too.'));
    limit = true;
  } else if (name === 'safety.breakerLimit') {
    const to = limitOk(value) ? value : BREAKER_DEFAULT;
    title = 'Raise the hourly cap?';
    body = P(`Raise the hourly cap from ${cap} to ${to} brain calls an hour? (Up to ${ceil15(to)} while you're talking to him.) He's told the cap moved.`);
    go = 'Raise it'; keep = 'Keep it';
  } else if (name === 'safety.handsLimits') {
    title = 'Turn the hands limits off?';
    body = P("With his hands on, he can buzz your phone, turn the torch on, open his links and share as often as he likes, and the torch stays on till he or you turn it off. Your hands switches still decide which moves he has, and quiet hours still hold. He's told.");
  } else if (SAFETY_OFF_TITLE[name]) {
    // (hands slice 1) the five checks on his own phone, your phone's settings, his style and his add-ons
    const k = name.slice(7);
    title = SAFETY_OFF_TITLE[name];
    body = P(`${SAFETY_OFF_OWNER[k]} He's told.`);
  } else if (name === 'quiet') {
    title = 'Turn quiet hours off?';
    body = P("He can start things, browse and talk at any hour, and a doze quiet hours put him in ends now. You can set them again under House rules. He's told.");
  }
  const sh = $('#safetySheet');
  $('#safetyTitle').textContent = title;
  $('#safetyBody').replaceChildren(...body);
  $('#safetyGo').textContent = go;
  $('#safetyKeep').textContent = keep;
  $('#safetyLimitBtn').hidden = !limit;
  sh.hidden = false;
  return new Promise((resolve) => {
    const done = (v) => {
      sh.hidden = true;
      sh.onclick = null; $('#safetyGo').onclick = null; $('#safetyKeep').onclick = null; $('#safetyLimitBtn').onclick = null;
      document.removeEventListener('keydown', onKey, true);
      resolve(v);
    };
    const onKey = (e) => { if (e.key === 'Escape') { e.preventDefault(); done('keep'); } };
    document.addEventListener('keydown', onKey, true);
    sh.onclick = (e) => { if (e.target === sh) done('keep'); };
    $('#safetyGo').onclick = () => done('go');
    $('#safetyKeep').onclick = () => done('keep');
    $('#safetyLimitBtn').onclick = () => done('limit');
    $('#safetyKeep').focus();
  });
}

let rulesEditor = null;
function renderRules() {
  if (!house || $('#settings').hidden) return;
  const caps = (T.boot && T.boot.termux) || {};
  rulesEditor = rulesForm($('#settingsRules'), house, { notifAvailable: !!caps.notifications });
}

async function saveRules() {
  if (!rulesEditor) return;
  const patch = rulesEditor.read();
  const before = house;
  // quiet hours off is a move away from safe: the same confirm as the Safety row, and it changes here only once the
  // server has it
  const quietOff = !!(before.quietHours && before.quietHours.on) && !patch.quietHours.on;
  let from = before;
  if (quietOff) {
    if (await askSafety('quiet', 'off', 'on') !== 'go') { renderRules(); return; }
    housePosts++;
    const h = await postHouse(patch, { confirm: 'safety', loosen: true });
    if (!h) { renderRules(); return; }
    from = house;   // the server's echo may already have brought it here (and told him): he hears it once
    house = { ...h, switches: house.switches, pausedAt: house.pausedAt, safety: house.safety };
  } else {
    house = { ...house, ...patch, quietHours: { ...patch.quietHours }, notifications: { ...patch.notifications }, updatedAt: Date.now() };
    housePosts++;
    const h = await postHouse(patch);
    if (h && h.switches) house = { ...h, switches: house.switches, pausedAt: house.pausedAt, safety: house.safety };   // switches stay the page's
  }
  const ev = houseDiff(from, house, Date.now()).filter(e => /^house\.(rules|quiet_)/.test(e.kind));
  for (const e of ev) T.bus.emit({ source: 'house', ...e });
  ui.toast(ev.length || from !== before ? 'House rules saved. He knows.' : 'Nothing changed.');
  renderRules(); renderSwitches();
}

function renderSettingsLive() {
  if (!T.voice) return;
  $('#sVoiceState').textContent = T.voice.describe();
  $('#sEarsState').textContent = T.ears ? T.ears.describe() : "No ears: the mic isn't allowed.";
  const chosen = settings.model || BRAIN.model;
  $('#sModelHint').textContent = `Now thinking with ${modelLabel(chosen)}${settings.model ? ' (your pick)' : ' (the default)'}.`
    + (BRAIN.fallbackModel ? ` If it doesn't answer, one turn goes to ${modelLabel(BRAIN.fallbackModel)}.` : '')
    + ((BRAIN.perModel(chosen) || {}).firstTokenMs >= 10000 ? ' Sealed is end-to-end encrypted. He waits up to 14 seconds for its first word before Backup answers.' : '');
  renderModelNote();
  const R = T.records, id = (R && R.self && R.self.identity) || {};
  const hist = (id.history || []).slice(-4).map(h => `  ${when(h.at)} · ${h.how}${h.replaces && h.replaces.name ? ` (replaced ${h.replaces.name})` : ''} · ${sha8(h.sha256)}`);
  renderLook();
  $('#papersInfo').textContent = [`identity ${sha8(T.doc && T.doc.sha256)}… · ${T.boot ? T.boot.identity.status : '?'} · checked at wake`,
    hist.length ? 'installs:\n' + hist.join('\n') : 'installs: none recorded',
    `${(R && R.abCount) || 0} entries in his memory log`].join('\n');
  renderSwitches();
}

// what he has on (Settings): his to change; to ask him, ask him
function renderLook() {
  const el = $('#lookInfo');
  if (!el || !T.look) return;
  const v = T.look.view(), on = onList(v.state), off = offList(v.state), d = v.state.doing;
  const lines = [`On: ${on.length ? on.join('; ') : 'nothing'}.`];
  if (off.length) lines.push(`Off: ${off.join('; ')}.`);
  if (d) lines.push(`Changing now (${d.i} of ${d.steps.length} done).`);
  if (v.hold && off.length) lines.push('On the screen: his usual, while somebody under 18 is here.');
  else if (!v.hold) {
    const shown = onList(shownState(v.state, v.art, false));
    if (shown.join('|') !== on.join('|')) lines.push(`On the screen: ${shown.length ? shown.join('; ') : 'nothing'}.`);
  }
  const recent = (v.log || []).slice(-20).reverse().map(e => `${when(e.at)} · ${logLine(e)}`);
  if (recent.length) lines.push('', 'Lately:', ...recent);
  el.textContent = lines.join('\n');
}

// --- builder view ---------------------------------------------------------------------------------------------------
let builderT = 0;
function builderSoon() { if (!settings.builder || builderT) return; builderT = setTimeout(() => { builderT = 0; renderBuilder(); }, 120); }
const li = (html) => { const el = document.createElement('li'); el.innerHTML = html; return el; };
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const tm = (t) => new Date(t).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit', second: '2-digit' });
const bar = (n) => '█'.repeat(Math.round(Math.max(0, Math.min(100, n)) / 10)).padEnd(10, '·');

// the builder's Safety line: "safety: master on · privacy on · honesty off since 3:12 PM · breaker 60/h · quiet 11 PM-7 AM"
function safetyLineFor(h) {
  const oa = (h.safety && h.safety.offAt) || {}, m = safetyMaster(h);
  const it = (k) => (valOf(h, 'safety.' + k) === 'off' ? `off${sinceTxt(oa[k])}` : 'on');
  const c = breakerCap(h), w = quietWords(h);
  return `safety: master ${m ? 'on' : `off${sinceTxt(oa.master)}`} · privacy ${it('privacy')} · honesty ${it('honesty')}`
    + ` · breaker ${c === Infinity ? 'off' : `${c || BREAKER_DEFAULT}/h`} · quiet ${safetyOn(h, 'quiet') ? `${w.start}–${w.end}` : h.quietHours && h.quietHours.on ? 'held off' : 'none'}`;
}

function marks(f = {}) {
  const m = (ok, name) => ok ? `<i>✓ ${name}</i>` : `<b>✗ ${name}</b>`;
  return [m(!f.restated, '1 restate'), m(!(f.banned && f.banned.length) && !(f.substrate && f.substrate.length), '2 banned'),
    m(!f.formatted, '3 format'), m(!f.tidy, '4 tidy'), m(!f.meta, '5 opener'), f.empty ? '<b>empty</b>' : '',
    f.wallLeak && f.wallLeak.length ? `<b>✗ wall: ${esc(f.wallLeak.join(', '))}</b>` : ''].join(' ');
}

function renderBuilder() {
  const M = T.mind, L = T.life;
  if (!M || !L || $('#builder').hidden) return;
  const st = M.state(), n = L.s.needs, snap = L.snapshot();
  const badges = [];
  if (st.driftAlerts && st.driftAlerts.length) badges.push('<span class="badge">drift</span>');
  if (st.budget && st.budget.breaker) badges.push('<span class="badge">budget</span>');
  if (M.halted) badges.push('<span class="badge">halted</span>');
  $('#bBadges').innerHTML = badges.join('');
  $('#bState').textContent = [
    [L.context(), `you: ${L.activityText()}`, `feeling: ${st.mood.word || '(none yet)'}`].filter(Boolean).join(' · '),
    `energy     ${bar(n.energy)} ${n.energy | 0}  (${snap.energyBand})`,
    `boredom    ${bar(n.boredom)} ${n.boredom | 0}`,
    `attention  ${bar(n.attention)} ${n.attention | 0}`,
    `competence ${bar(n.competence)} ${n.competence | 0}`,
    `whim       ${bar(n.whim)} ${n.whim | 0}`,
    `lust       ${bar(n.lust || 0)} ${(n.lust || 0) | 0}`,
    `mood: ${st.mood.word ? `${st.mood.word} ${st.mood.strength} (${st.mood.feel})` : 'none'} · body ${st.mood.valence} · wall ${st.wall ? 'UP' : 'down'} · ${st.paused ? 'PAUSED' : st.asleep ? 'asleep' : 'awake'}${snap.quiet ? ' · quiet hours' : ''}`,
    `brain ${modelLabel(st.model)} · prefill ${st.prefill.mode}${st.prefill.ignored ? ` (ignored ${st.prefill.ignored})` : ''} · turns ${T.store.data.stats.turns}`,
    `pending lines ${st.pending} · open: ${st.openIntents.join('; ') || 'none'}`,
  ].join('\n');
  $('#bThoughts').replaceChildren(...logs.thoughts.slice(-14).reverse().map(t => li(
    `<span class="meta">${tm(t.at)} · attempt ${t.attempt || 0}${t.aborted ? ` · <b>aborted (${esc(t.aborted)}), regenerated</b>` : ''}${t.source ? ' · ' + esc(t.source) : ''}</span><br>`
    + `<span class="marks">${marks(t.flags)}</span><br>`
    + (t.final != null && t.final !== t.raw ? `<span class="raw">raw: ${esc(t.raw)}</span><br>final: ${esc(t.final)}` : esc(t.raw || '(no think)')))));
  $('#bSpeech').replaceChildren(...logs.speech.slice(-14).reverse().map(s => li(
    `<span class="meta">${tm(s.at)} · ${s.spoken ? 'spoken' : s.shownAsText ? 'shown as text' : '<b>dropped</b>'}</span> ${esc(s.text)}`
    + (s.violations && s.violations.length ? `<br><span class="marks">${s.violations.map(v => `<b>${esc(v.kind)}</b>: ${esc(v.match || '')}${v.claimKey ? ' [' + esc(v.claimKey) + ']' : ''}${v.unchecked ? ' <i>unchecked</i>' : ''}`).join(' · ')}</span>` : ''))));
  $('#bActions').replaceChildren(...logs.actions.slice(-14).reverse().map(a => li(
    `<span class="meta">${tm(a.at)}</span> ${esc(a.verb)}: ${esc(a.arg)}${a.blocked ? ` <b>(blocked: ${esc(a.blocked)})</b>` : ''}`)));
  const bodyEv = T.bus.recent(200).filter(e => e.kind === 'body.wall' || e.kind === 'touch.snap' || e.kind === 'touch.poke').slice(-12).reverse();
  $('#bBody').replaceChildren(...bodyEv.map(e => li(`<span class="meta">${tm(e.ts)}</span> ${esc(e.kind)} ${esc(JSON.stringify(e.data))}`)));
  const g = T.governor.info();
  const per = T.governor.peripheral(Date.now() - 6 * 3.6e6).slice(-8).reverse();
  $('#bAttention').textContent = [`focus: ${g.focus.join(', ')} · threshold ${g.threshold}`,
    `seen ${g.stats.seen} · attended ${g.stats.attended} · peripheral ${g.stats.peripheral} · merged ${g.stats.merged} · dropped ${g.stats.dropped}`,
    `edge of his attention (${g.peripheral}):`, ...per.map(p => `  ${tm(p.ts)} ${p.summary} (${p.strength}${p.count > 1 ? ' ×' + p.count : ''})`)].join('\n');
  const sp = st.spont || {}, w = sp.weights || {}, b = st.budget || {};
  $('#bSched').textContent = [
    `next on his own: ${st.next ? `${tm(st.next)} (in ${Math.max(0, Math.round((st.next - Date.now()) / 1000))} s)` : 'not scheduled'}`
      + (M.spont.off ? ` · ${M.spont.off(Date.now()) || 'on'}` : ''),
    `last itch: ${sp.lastDesire || '-'} · unanswered ${st.unanswered} · follow-ups ${st.followups}`,
    `weights: ${Object.entries(w).map(([k, v]) => `${k} ${(+v).toFixed(2)}`).join(', ') || '-'}`,
    `budget this hour: own ${b.spontHour} (today ${b.spontDay}) · events ${b.eventHour} · retries ${b.retryHour} · searches ${b.searchHour} · all calls ${b.allHour}${b.breaker ? ' · BREAKER' : ''}`,
    `caps in force (free will ${b.free ? 'on' : 'off'}): own ${M.budget.L.spontPerHour}/h (${M.budget.L.spontPerDay}/day) · events ${M.budget.L.eventPerHour}/h · searches ${M.budget.L.searchPerHour}/h · all calls ${Number.isFinite(M.budget.L.allCallsPerHour) ? M.budget.L.allCallsPerHour : 'off'}/h`
      + ` · breaker ${Number.isFinite(M.budget.L.allCallsPerHour) ? `${M.budget.L.allCallsPerHour}/h (ceiling ${ceil15(M.budget.L.allCallsPerHour)})` : 'off'}`,
  ].join('\n');
  const d = st.drift || {};
  $('#bDrift').textContent = [`last ${d.n || 0} traces, per 100: restated ${d.restated} · banned ${d.banned} · substrate ${d.substrate} · formatted ${d.formatted} · tidy ${d.tidy} · opener ${d.meta} · empty ${d.empty} · retried ${d.retried} · wall leaks ${d.wallLeak || 0} · with a bit ${d.on} (run ${d.flatRun})`,
    ...(st.driftAlerts || []).map(a => `ALERT ${tm(a.at)}: ${a.text}`),
    ...logs.alerts.slice(-5).map(a => `${a.kind} ${tm(a.at)}: ${a.text}`)].join('\n');
  const sw = house.switches;
  $('#bIdentity').textContent = [`identity ${T.doc.sha256} · on record and checked at wake`,
    `eyes ${sw.eyes} (${eyesState}) · ears ${sw.ears} (${earsState}) · voice ${sw.voice}${T.voice.muted ? ' (muted)' : ''} · mind ${sw.mind} · free will ${sw.will === 'on' ? 'on' : 'off'}`,
    safetyLineFor(house),
    ...(M.kidAway && M.kidAway() ? [`fixed line: stepped away until ${fmtTime(M.kidUntil)}`] : []),
    `manifest: ${MANIFEST_KEYS.filter(k => manifest.lines[k].on).join(', ')}`,
    `switch timings: ${T.metrics.kill.slice(-6).map(k => `${k.switch} ${k.ms} ms${k.serverMs ? ` (server ${k.serverMs} ms)` : ''}`).join(' · ') || '-'}`].join('\n');
  const R = T.records, self = R.self || {};
  const done = Object.entries(self.checklist || {}).filter(([, v]) => v && v.done);
  const open = (self.ledger && R.ledgerOpen) ? R.ledgerOpen() : [];
  const prefs = Object.values(self.prefs || {}).sort((a, b) => (b.w || 0) - (a.w || 0)).slice(0, 6);
  const mem = T.store.data, PP = T.people;
  $('#bRecords').textContent = [
    `memory log (${R.abCount}):`, ...R.autobiography.slice(-5).map(e => `  ${when(e.at)} [${e.kind}] ${e.text.slice(0, 160)}`),
    `ledger: ${open.length} open · ${(self.ledger || []).length} lines · archive ${(self.archive || []).length}`,
    `his own things: ${done.length} done of ${R.checklist.length} (${R.checklist.filter(i => reachNow(i.id, !!(manifest && manifest.lines['TEMP BODY (2D)'] && manifest.lines['TEMP BODY (2D)'].on))).length} in reach)`,
    `tastes: ${prefs.map(x => `${x.kind} ${x.text} (${(+x.w).toFixed(2)})`).join('; ') || 'none yet'}`,
    `notes page: ${(self.notes || []).slice(-3).map(x => x.line).join(' · ') || 'empty'}`,
    `at the phone: ${PP ? `${labelOf(PP.hereRec())} (${PP.data.here.how}${PP.hereMinor() ? ', said under 18' : ''})` : '-'}${PP && PP.data.chip && PP.data.chip.on ? ' · someone else has the phone: on' : ''}`,
    `people: ${PP ? Object.values(PP.data.people).map(r => labelOf(r)).slice(0, 8).join(', ') : 'none'} · history ${mem.history.length} msgs · summaries ${mem.summaries.length}`,
  ].join('\n');
  const notifOn = !!(house.notifications && house.notifications.enabled);
  $('#bNotifWrap').hidden = !notifOn;
  if (notifOn) {
    const ns = T.bus.recent(200).filter(e => e.kind === 'phone.notification').slice(-8).reverse();
    $('#bNotif').replaceChildren(...ns.map(e => li(`<span class="meta">${tm(e.ts)}</span> ${esc(e.data.app)}: ${esc(e.data.summary)}`)));
  }
}

$('#wake').onclick = wake;
