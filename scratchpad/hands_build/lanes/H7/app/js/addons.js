// His add-ons on the app page (H7; H19 adds api.fetch): the frames, the port, the checks, and his corner.
//
// Each add-on runs in its own sandboxed frame (/addon/host.html: an opaque origin, no network, QuickJS inside). This
// page never runs anything an add-on returns: a widget's or tool's view tree passes the whitelist (space/viewtree.js)
// and then KidGuard, all its texts joined into one text (kidJoin) and checked whole by kidPage and the kept-line check,
// before anything of it is drawn on this page's own canvas. A theme's output goes to /api/style/apply as
// `by: 'theme:<id>'`, where the server checks it like any change of his style.
//
//   up to 3 widget frames, each drawing on a canvas in #his-corner; one hidden frame for the theme he wears; one Try
//   frame for his workshop (tryRun / tapTry)
//   a draw that misses 200 ms removes the frame (addon_froze); three deadline hits in an hour hold it for the hour
//   Hands off or Add-ons off removes every frame in the same tick; His mind paused removes the Try frame and stops the
//   theme (his widgets keep drawing)
//
// The page tells him things only as facts ({key, fills} for js/hands_words.js) through onFact, and tells the owner
// through onOwner; it names no owner route.
import '../space/viewtree.js';
import * as KG from './kidguard.js';

const VT = globalThis.HisViewTree;

export const FRAME_SRC = '/addon/host.html';
export const LIMITS = Object.freeze({
  corner: 3, drawMs: 200, loadMs: 8000, hits: 3, hitWindowMs: 3600e3, holdMs: 3600e3, msgMax: 256 * 1024,
  stateMax: 8 * 1024, proposals: 50, tellChars: 80, tellGapMs: 3600e3, tellAfterTapMs: 60e3, tappedGapMs: 3600e3,
  themeGapMs: 60e3,
});
// what a frame may send; anything else is dropped and counted
export const FROM_FRAME = Object.freeze(['loaded', 'draw', 'state', 'proposal', 'tell', 'error']);
const ANSWERS = ['loaded', 'draw', 'error'];
const LIMIT_HITS = ['slow', 'memory', 'stack'];
const CTRL = /[\u0000-\u001f\u007f-\u009f​-‏‪-‮⁦-⁩﻿]/g;
const PLAIN_STYLE = Object.freeze({ ...VT.PLAIN_COLORS, font: 'phone' });

export function cleanText(s, n) {
  return String(s == null ? '' : s).replace(CTRL, ' ').replace(/\s+/g, ' ').trim().slice(0, n);
}

// every string in a JSON value, keys too (a proposal or a theme's output, for KidGuard)
export function stringsOf(v, out = [], depth = 0) {
  if (depth > 32 || out.length > 5000) return out;
  if (typeof v === 'string') out.push(v);
  else if (Array.isArray(v)) for (const x of v) stringsOf(x, out, depth + 1);
  else if (v && typeof v === 'object') for (const [k, x] of Object.entries(v)) { out.push(k); stringsOf(x, out, depth + 1); }
  return out;
}

// KidGuard's one question for anything of an add-on's: every text joined into one (KID_JOIN), the whole through
// kidPage, and the kept-line check while a flag is held. -> 'stop' | 'flag' | null. Until kidPage is there, anything
// with words in it reads as 'flag' (nothing of it draws).
export function kidVerdict(texts, { kidPage, keptLine, now, minor = false, flagged = false } = {}) {
  const joined = KG.kidJoin((texts || []).map(t => String(t == null ? '' : t)));
  if (!joined) return null;
  const page = kidPage || KG.kidPage;
  if (typeof page !== 'function') return 'flag';
  const r = page(joined, now, !!minor);
  if (r === 'stop') return 'stop';
  const kept = keptLine || KG.keptLine;
  if (flagged && typeof kept === 'function' && !kept(joined, true)) return 'stop';
  return r === 'flag' ? 'flag' : null;
}

// his Texas time, the only clock an add-on gets
const DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
export function texasNow(ms) {
  const parts = {};
  try {
    for (const p of new Intl.DateTimeFormat('en-US', { timeZone: 'America/Chicago', hourCycle: 'h23', year: 'numeric',
      month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', weekday: 'short' })
      .formatToParts(new Date(ms))) parts[p.type] = p.value;
  } catch (e) { /* no zone data: the phone's own clock below */ }
  const d = new Date(ms);
  const h = parts.hour != null ? +parts.hour % 24 : d.getHours();
  const m = parts.minute != null ? +parts.minute : d.getMinutes();
  const s = parts.second != null ? +parts.second : d.getSeconds();
  const date = parts.year ? `${parts.year}-${parts.month}-${parts.day}` : d.toISOString().slice(0, 10);
  const wd = parts.weekday ? DAYS.findIndex(x => x.startsWith(parts.weekday)) : d.getDay();
  const daypart = h < 5 ? 'night' : h < 12 ? 'morning' : h < 17 ? 'afternoon' : h < 21 ? 'evening' : 'night';
  return { h, m, s, day: DAYS[wd] || DAYS[d.getDay()], date, daypart };
}

const sw = (house, key) => (((house || {}).switches) || {})[key];

// one add-on's frame
class Frame {
  constructor(host, spec) {
    Object.assign(this, spec);       // key, id, v, kind, name, code, role ('widget' | 'theme' | 'try'), input
    this.host = host;
    this.dead = false;
    this.el = null;
    this.port = null;
    this.canvas = null;
    this.list = null;
    this.size = null;
    this.every = 60;
    this.pending = null;        // {resolve, timer}
    this.tick = null;
    this.tappedAt = 0;
    this.toldAt = 0;
    this.appliedAt = 0;
    this.ready = new Promise((res) => { this._ready = res; });
  }

  start() {
    const h = this.host;
    const el = h.doc.createElement('iframe');
    el.setAttribute('sandbox', 'allow-scripts');
    el.setAttribute('allow', '');
    el.setAttribute('referrerpolicy', 'no-referrer');
    el.setAttribute('title', 'add-on');
    el.hidden = true;
    el.className = 'his-addon-frame';
    el.dataset.addon = this.id;
    el.addEventListener('load', () => this._wire(), { once: true });
    el.src = FRAME_SRC;
    this.el = el;
    h.doc.body.appendChild(el);
  }

  _wire() {
    if (this.dead) return;
    const ch = new MessageChannel();
    this.port = ch.port1;
    this.port.onmessage = (e) => this._msg(e.data);
    this.el.contentWindow.postMessage({ type: 'init' }, '*', [ch.port2]);
    this.ask('load', { code: this.code, kind: this.kind, size: null, state: null, api: this.host.apiValues(this) }, LIMITS.loadMs)
      .then((m) => this._loaded(m));
  }

  _loaded(m) {
    if (this.dead) return;
    const h = this.host;
    if (!m || m.type !== 'loaded') {
      this._ready({ error: m && m.type === 'error' ? errorOf(m) : { line: null, msg: 'it did not load', why: 'other' } });
      if (m && m.type === 'error') h.addonError(this, m);
      if (this.role !== 'try') h.remove(this.key);
      return;
    }
    this.size = Array.isArray(m.size) ? m.size : null;
    this.every = Math.max(this.kind === 'theme' ? 60 : 1, Math.min(3600, Math.floor(+m.every || 60)));
    if (this.role === 'widget') this._canvas();
    if (this.role === 'try') {
      this.draw().then((r) => this._ready(r));
      return;
    }
    this._ready({ ok: true });
    this.draw();
    this.tick = h.timers.every(() => this.draw(), this.every * 1000);
  }

  _canvas() {
    const h = this.host;
    const corner = h.cornerEl();
    if (!corner || !this.size) return;
    const c = h.doc.createElement('canvas');
    c.className = 'his-addon';
    c.dataset.addon = this.id;
    const dpr = h.dpr();
    c.width = Math.round(this.size[0] * dpr);
    c.height = Math.round(this.size[1] * dpr);
    c.style.width = this.size[0] + 'px';        // CSSOM, not a style attribute
    c.style.height = this.size[1] + 'px';
    c.addEventListener('click', (ev) => this._click(ev));
    this.canvas = c;
    corner.appendChild(c);
  }

  _click(ev) {
    if (this.dead || !this.list) return;
    const r = this.canvas.getBoundingClientRect();
    const part = VT.hit(this.list, ev.clientX - r.left, ev.clientY - r.top);
    if (!part) return;
    this.host.ownerTapped(this);
    this.draw('tap', part);
  }

  // a message from the frame: only the fixed vocabulary, only within the size, answers only when one is awaited
  _msg(m) {
    const h = this.host;
    if (this.dead) return;
    if (!m || typeof m !== 'object' || Array.isArray(m) || !FROM_FRAME.includes(m.type)) { h.dropped++; return; }
    let len = 0;
    try { len = JSON.stringify(m).length; } catch (e) { len = Infinity; }
    if (len > LIMITS.msgMax) { h.dropped++; if (this.pending && ANSWERS.includes(m.type)) this._answer({ type: 'error', msg: 'what it sent is too big', why: 'size' }); return; }
    if (m.type === 'state') return h.stateOut(this, m);
    if (m.type === 'proposal') return h.proposalOut(this, m);
    if (m.type === 'tell') return h.tellOut(this, m);
    if (!this.pending) { h.dropped++; return; }
    this._answer(m);
  }

  _answer(m) {
    const p = this.pending;
    this.pending = null;
    this.host.timers.clear(p.timer);
    p.resolve(m);
  }

  // one call at a time; -> the frame's answer, or null when it missed the deadline (the frame is gone then)
  ask(type, body, ms) {
    if (this.dead || !this.port) return Promise.resolve(null);
    if (this.pending) return Promise.resolve(null);
    return new Promise((resolve) => {
      const timer = this.host.timers.set(() => {
        if (this.pending && this.pending.timer === timer) { this.pending = null; resolve(null); this.host.froze(this); }
      }, ms);
      this.pending = { resolve, timer };
      try { this.port.postMessage({ type, ...body }); } catch (e) { this.pending = null; this.host.timers.clear(timer); resolve(null); }
    });
  }

  // draw (or tap, then draw): -> {list, size, parts} | {style} | {error} | null
  async draw(op = 'draw', part = null) {
    const h = this.host;
    if (this.dead) return null;
    if (this.role === 'theme' && !h.themeMayApply()) return null;
    const m = await this.ask(op, { part, api: h.apiValues(this) }, LIMITS.drawMs);
    if (!m || this.dead) return null;
    if (m.type === 'error') { h.addonError(this, m); return { error: errorOf(m) }; }
    if (m.type !== 'draw') { h.dropped++; return null; }
    if (this.kind === 'theme') return h.themeOut(this, m.style);
    const r = h.checkTree(this, m.tree);
    if (!r || r.error) return r;
    this.list = r.list;
    if (this.canvas) h.render(this, r.list);
    return { list: r.list, size: this.size, parts: r.parts };
  }

  kill() {
    if (this.dead) return;
    this.dead = true;
    const h = this.host;
    if (this.tick != null) h.timers.stop(this.tick);
    if (this.pending) { h.timers.clear(this.pending.timer); const p = this.pending; this.pending = null; p.resolve(null); }
    try { if (this.port) { this.port.postMessage({ type: 'stop' }); this.port.close(); } } catch (e) { /* gone */ }
    if (this.el) this.el.remove();
    if (this.canvas) this.canvas.remove();
    this._ready({ error: { line: null, msg: 'it was taken down', why: 'gone' } });
  }
}

function errorOf(m) {
  return { line: Number.isInteger(m.line) ? m.line : null, msg: cleanText(m.msg, 200), why: cleanText(m.why, 12) || 'other' };
}

export class AddonHost {
  constructor(o = {}) {
    this.doc = o.doc || globalThis.document;
    this.house = o.house || (() => ({}));
    this.cornerEl = o.corner || (() => this.doc.getElementById('his-corner'));
    this.fetch = o.fetch || ((u, init) => fetch(u, init));
    this.load = o.load || (async () => {
      const r = await this.fetch('/api/addons');
      return r.ok ? ((await r.json()) || {}).index || {} : {};
    });
    this.source = o.source || (async (id, v) => {
      const r = await this.fetch(`/api/addons/source?id=${encodeURIComponent(id)}&v=${encodeURIComponent(v)}`);
      return r.ok ? ((await r.json()) || {}).code : null;
    });
    this.apply = o.apply || (async (body) => {
      const r = await this.fetch('/api/style/apply', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
      let b = null;
      try { b = await r.json(); } catch (e) { b = null; }
      return { status: r.status, body: b };
    });
    this.values = o.values || (() => ({}));          // {face, style: {wall ... line, font}, colors, families}
    this.kidOpts = { kidPage: o.kidPage, keptLine: o.keptLine };
    this.minor = o.minor || (() => false);
    this.now = o.now || (() => Date.now());
    this.dpr = o.dpr || (() => (globalThis.devicePixelRatio || 1));
    this.timers = o.timers || {
      set: (f, ms) => setTimeout(f, ms), clear: (t) => clearTimeout(t),
      every: (f, ms) => setInterval(f, ms), stop: (t) => clearInterval(t),
    };
    const nop = () => {};
    this.onFact = o.onFact || nop;            // {key, fills}: a fact for him (js/hands_words.js renders it)
    this.onOwner = o.onOwner || nop;          // {kind, id, name, category?}: for the owner's toast
    this.onKid = o.onKid || ((x) => this._kidPost(x));
    this.onError = o.onError || nop;          // (id, {line, msg, why}): for his bench
    this.onProposal = o.onProposal || nop;    // {type: 'proposal', kind, from, def}
    this.onState = o.onState || nop;          // (id, json)
    this.onTell = o.onTell || nop;            // {id, kind, name, text}
    this.frames = new Map();
    this.held = new Map();          // id -> until (three deadline hits in an hour)
    this.hits = new Map();          // id -> [at]
    this.stopped = new Map();       // id -> 'stop' | 'flag', for this page's life
    this.states = new Map();        // id -> json
    this.tapped = new Map();        // id -> at (the owner's tap fact, once an hour)
    this.proposalList = [];
    this.flagged = false;
    this.dropped = 0;
    this.index = {};
    this.gen = 0;
    this._sw = (e) => this._onSwitch(e);
    this._sse = (e) => this._onSse(e);
  }

  // --- the house ------------------------------------------------------------------------------------------------
  on() { const h = this.house(); return sw(h, 'hands') === 'on' && sw(h, 'addons') === 'on'; }
  paused() { return sw(this.house(), 'mind') === 'paused'; }
  themeMayApply() { return this.on() && !this.paused() && sw(this.house(), 'style') === 'on'; }

  listen() {
    this.doc.addEventListener('his:switch', this._sw);
    this.doc.addEventListener('his:sse', this._sse);
    return this;
  }

  unlisten() {
    this.doc.removeEventListener('his:switch', this._sw);
    this.doc.removeEventListener('his:sse', this._sse);
  }

  _onSwitch(e) {
    const { key, value } = (e && e.detail) || {};
    if ((key === 'hands' || key === 'addons') && value !== 'on') { this.removeAll(); return; }
    if (!this.on()) { this.removeAll(); return; }
    if (key === 'mind' && value === 'paused') { this.remove('try'); this.remove('theme'); return; }
    if (key === 'hands' || key === 'addons' || key === 'mind' || key === 'style') this.refresh();
  }

  _onSse(e) {
    const { event, data } = (e && e.detail) || {};
    if (event !== 'addons' || !data || typeof data !== 'object') return;
    if (data.fact && typeof data.fact === 'object' && typeof data.fact.key === 'string') this.onFact(data.fact);
    this.refresh(data.index && typeof data.index === 'object' ? data.index : undefined);
  }

  // --- frames ---------------------------------------------------------------------------------------------------
  removeAll() {
    this.gen++;
    for (const f of this.frames.values()) f.kill();
    this.frames.clear();
  }

  remove(key) {
    const f = this.frames.get(key);
    if (!f) return;
    this.frames.delete(key);
    f.kill();
  }

  wanted() {
    const now = this.now();
    const ok = (id, e) => e && !e.removed && e.live && !this.stopped.has(id) && !((this.held.get(id) || 0) > now);
    const out = new Map();
    const entries = Object.entries(this.index || {});
    if (this.cornerEl()) {
      entries.filter(([id, e]) => e && e.kind === 'widget' && ok(id, e))
        .sort((a, b) => (a[1].slot || 9) - (b[1].slot || 9) || (a[1].changed || 0) - (b[1].changed || 0))
        .slice(0, LIMITS.corner)
        .forEach(([id, e]) => out.set('w:' + id, { id, e, role: 'widget' }));
    }
    if (!this.paused()) {
      const t = entries.find(([id, e]) => e && e.kind === 'theme' && ok(id, e));
      if (t) out.set('theme', { id: t[0], e: t[1], role: 'theme' });
    }
    return out;
  }

  // the index changed (or a switch came back on): mount what should run, take down what shouldn't
  async refresh(index) {
    const g = ++this.gen;
    if (!this.on()) { this.removeAll(); return; }
    if (index === undefined) {
      try { index = await this.load(); } catch (e) { return; }
    }
    if (g !== this.gen || !this.on()) return;
    this.index = index && typeof index === 'object' ? index : {};
    const want = this.wanted();
    for (const [key, f] of [...this.frames]) {
      if (key === 'try') continue;
      const w = want.get(key);
      if (!w || w.id !== f.id || w.e.v !== f.v) this.remove(key);
    }
    for (const [key, w] of want) {
      if (this.frames.has(key)) continue;
      let code = null;
      try { code = await this.source(w.id, w.e.v); } catch (e) { code = null; }
      if (g !== this.gen || !this.on() || this.frames.has(key) || typeof code !== 'string') continue;
      if (key === 'theme' && this.paused()) continue;
      const spec = { key, id: w.id, v: w.e.v, kind: w.e.kind, name: cleanText(w.e.name, 40), code, role: w.role, input: null };
      const v = kidVerdict([spec.name, code], this._kid());
      if (v) { this.kidOutcome(v, spec); continue; }
      const f = new Frame(this, spec);
      this.frames.set(key, f);
      f.start();
    }
  }

  // his workshop's Try: a fresh frame for this code; -> {list, size, parts} | {style} | {error} | {refused}
  async tryRun({ code, kind, name = 'try', id = 'try', input = null } = {}) {
    if (!this.on()) return { refused: 'off' };
    if (this.paused()) return { refused: 'paused' };
    if (typeof code !== 'string') return { refused: 'code' };
    this.remove('try');
    const spec = { key: 'try', id: String(id), v: null, kind, name: cleanText(name, 40), code, role: 'try', input };
    const v = kidVerdict([spec.name, code], this._kid());
    if (v) { this.kidOutcome(v, spec); return { refused: 'kid' }; }
    const f = new Frame(this, spec);
    this.frames.set('try', f);
    f.start();
    const r = await f.ready;
    return r || { error: { line: null, msg: 'it did not draw', why: 'other' } };
  }

  // a tap on his Try view (his own tap on his own screen)
  async tapTry(part) {
    const f = this.frames.get('try');
    if (!f || !this.on() || this.paused()) return null;
    return f.draw('tap', cleanText(part, 24));
  }

  // --- what a frame sends ---------------------------------------------------------------------------------------
  _kid() {
    return { ...this.kidOpts, now: this.now(), minor: !!this.minor(), flagged: this.flagged };
  }

  // -> the checked list, {error} when the whitelist refuses it, or null when KidGuard stopped it
  checkTree(f, tree) {
    const r = VT.check(tree, f.size || [1, 1]);
    if (!r.ok) {
      const m = { type: 'error', line: null, msg: 'the house won\'t draw it: ' + r.why, why: 'view' };
      this.addonError(f, m);
      return { error: errorOf(m) };
    }
    const v = kidVerdict(r.texts, this._kid());
    if (v) { this.kidOutcome(v, f); return null; }
    return r;
  }

  render(f, list) {
    const g = f.canvas.getContext('2d');
    if (!g) return;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, f.canvas.width, f.canvas.height);
    const vals = this.values() || {};
    VT.draw(g, list, { colors: vals.colors || vals.style || null, families: vals.families || null, scale: this.dpr() });
  }

  apiValues(f) {
    const vals = this.values() || {};
    let state = null;
    try { state = this.states.has(f.id) ? JSON.parse(this.states.get(f.id)) : null; } catch (e) { state = null; }
    const style = { ...PLAIN_STYLE };
    for (const k of Object.keys(PLAIN_STYLE)) if (vals.style && typeof vals.style[k] === 'string') style[k] = vals.style[k];
    return { now: texasNow(this.now()), face: vals.face == null ? null : cleanText(vals.face, 24), style, state,
      input: f.role === 'try' ? f.input : null };
  }

  stateOut(f, m) {
    if (typeof m.json !== 'string' || m.json.length > LIMITS.stateMax) { this.dropped++; return; }
    let parsed;
    try { parsed = JSON.parse(m.json); } catch (e) { this.dropped++; return; }
    const v = kidVerdict(stringsOf(parsed), this._kid());
    if (v) { this.kidOutcome(v, f); return; }
    this.states.set(f.id, m.json);
    this.onState(f.id, m.json);
  }

  proposalOut(f, m) {
    if (!this.on() || this.paused() || (m.kind !== 'garment' && m.kind !== 'print')) { this.dropped++; return; }
    if (!m.def || typeof m.def !== 'object') { this.dropped++; return; }
    const v = kidVerdict(stringsOf(m.def), this._kid());
    if (v) { this.kidOutcome(v, f); return; }
    const p = { type: 'proposal', kind: m.kind, from: f.id, def: JSON.parse(JSON.stringify(m.def)) };
    this.proposalList.push({ pid: `${f.id}:${cleanText(m.id, 24)}`, at: this.now(), ...p });
    while (this.proposalList.length > LIMITS.proposals) this.proposalList.shift();
    this.onProposal(p);
  }

  // what his add-ons proposed and he hasn't kept or dropped yet (the sewing table reads them, after slice 1)
  proposals() { return this.proposalList.map(p => JSON.parse(JSON.stringify(p))); }
  dropProposal(pid) {
    const n = this.proposalList.length;
    this.proposalList = this.proposalList.filter(p => p.pid !== pid);
    return this.proposalList.length !== n;
  }

  tellOut(f, m) {
    const now = this.now();
    if (f.role !== 'widget' || now - f.tappedAt > LIMITS.tellAfterTapMs || now - f.toldAt < LIMITS.tellGapMs) { this.dropped++; return; }
    const text = cleanText(m.text, LIMITS.tellChars);
    if (!text) return;
    const v = kidVerdict([text], this._kid());
    if (v) { this.kidOutcome(v, f); return; }
    f.toldAt = now;
    this.onTell({ id: f.id, kind: f.kind, name: f.name, text });
  }

  ownerTapped(f) {
    const now = this.now();
    f.tappedAt = now;
    if (now - (this.tapped.get(f.id) || 0) < LIMITS.tappedGapMs) return;
    this.tapped.set(f.id, now);
    this.onFact({ key: 'addon_tapped', fills: { kind: f.kind, name: f.name } });
  }

  async themeOut(f, style) {
    if (!this.themeMayApply()) return null;
    if (!style || typeof style !== 'object' || Array.isArray(style)) {
      this.addonError(f, { type: 'error', line: null, msg: 'a theme gives back his style values', why: 'style' });
      return { error: { line: null, msg: 'a theme gives back his style values', why: 'style' } };
    }
    const v = kidVerdict(stringsOf(style), this._kid());
    if (v) { this.kidOutcome(v, f); return null; }
    if (f.role === 'try') return { style };
    const now = this.now();
    if (now - f.appliedAt < LIMITS.themeGapMs) return { style };
    f.appliedAt = now;
    let r = null;
    try { r = await this.apply({ change: style, by: 'theme:' + f.id, theme: f.id }); } catch (e) { r = null; }
    const b = r && r.body;
    if (!r || r.status !== 200 || (b && b.refused)) {
      const reason = b && (b.reason && b.reason.key ? b.reason.key : b.reason || b.error);
      this.onError(f.id, { line: null, msg: cleanText(typeof reason === 'string' ? reason : 'not taken', 80), why: 'style' });
    }
    return { style };
  }

  addonError(f, m) {
    const e = errorOf(m);
    this.onError(f.id, e);
    if (LIMIT_HITS.includes(e.why)) this.hit(f);
  }

  // a deadline or limit hit; three in an hour hold it for the hour
  hit(f) {
    const now = this.now();
    const list = (this.hits.get(f.id) || []).filter(t => now - t < LIMITS.hitWindowMs);
    list.push(now);
    this.hits.set(f.id, list);
    if (list.length >= LIMITS.hits && f.role !== 'try') {
      this.held.set(f.id, now + LIMITS.holdMs);
      this.remove(f.key);
    }
  }

  // a draw that missed 200 ms: the frame goes at once; it comes back on its next turn unless it's held
  froze(f) {
    if (f.dead) return;
    this.remove(f.key);
    this.onFact({ key: 'addon_froze', fills: { kind: f.kind, name: f.name } });
    this.hit(f);
    if (f.role !== 'try' && !this.held.has(f.id)) {
      this.timers.set(() => { if (this.on()) this.refresh(this.index); }, Math.max(1, f.every || 60) * 1000);
    }
  }

  // KidGuard said stop or flag: nothing of it is drawn, the add-on stops for this page's life; a stop is the Safety
  // build's own outcome (he steps away), a flag tells the owner the category
  kidOutcome(verdict, f) {
    if (f.key) this.remove(f.key);
    this.stopped.set(f.id, verdict);
    this.flagged = true;
    if (verdict === 'stop') this.onKid({ outcome: 'stop', where: 'addon', id: f.id });
    else this.onOwner({ kind: 'kid_flag', id: f.id, name: f.name, category: 'minor' });
  }

  _kidPost({ where }) {
    try {
      Promise.resolve(this.fetch('/api/kid', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ where }) })).catch(() => {});
    } catch (e) { /* the page's own outcome is the mind's */ }
  }

  stats() {
    return { frames: [...this.frames.keys()], dropped: this.dropped, held: [...this.held.keys()],
      stopped: [...this.stopped.entries()], proposals: this.proposalList.length };
  }
}

// mountAddons({house, doc, corner, values, onFact, onOwner, onKid, ...}) -> the host, listening to his:switch and
// his:sse; call refresh() once at boot
export function mountAddons(opts = {}) {
  return new AddonHost(opts).listen();
}
