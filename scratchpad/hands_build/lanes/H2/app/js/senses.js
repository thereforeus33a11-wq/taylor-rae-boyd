// His senses, the way the build spec §5 lays them out: one ordered event bus, an attention governor in front of
// his mind, the honest capability probe (§0 R3, doc §16/§16-B), and the phone's own small senses (battery,
// screen on/off, network, the clock, the owner's switches pushed from the server).
//
//   perception -> bus.emit() -> Governor (salience, dedupe, focus, mood) -> onAttend -> mind.notice()
//                                                      \-> peripheral (decays; recall() can reach it later)
//
// Nothing here decides what he does; it decides what reaches him, and keeps what didn't for a while.
// The owner's switches (house.*) and interruptions always reach him at once, and a paused mind hears only those.

import { clock, daypart, inQuietHours } from './life.js';
import { safetyEvents, quietEvents, SAFETY_WORDS, PHONESET_TICKS } from './safety.js';
import { kidHit, kidJoin, kidTail, kidSexual } from './kidguard.js';
import { minorAge } from './guards.js';

const MIN = 60e3, HOUR = 3.6e6;
const clamp01 = (n) => Math.max(0, Math.min(1, n));
const str = (v, n) => String(v == null ? '' : v).replace(/\s+/g, ' ').trim().slice(0, n);

// defaults per kind: stream, salience, ttlClass, persist, dedupeMs, interrupt (cuts in: always reaches him at once),
// always (always reaches him, without cutting in: the end of a false alarm, the answer to his own search)
export const KINDS = {
  'speech.start':   { stream: 'conversation', salience: 1,   interrupt: true,  persist: false },
  'speech.text':    { stream: 'conversation', salience: 1,   interrupt: true,  persist: true, ttlClass: 'party' },
  'speech.cancel':  { stream: 'conversation', salience: 0.1, persist: false, always: true },
  'typed.text':     { stream: 'conversation', salience: 1,   interrupt: true,  persist: true, ttlClass: 'party' },
  'face.arrived':   { stream: 'camera', salience: 0.7, ttlClass: 'ambient', dedupeMs: 20000 },
  'face.left':      { stream: 'camera', salience: 0.4, ttlClass: 'ambient', dedupeMs: 20000 },
  'face.mood':      { stream: 'camera', salience: 0.3, ttlClass: 'ambient', dedupeMs: 30000 },  // smiling: 0.45
  'page.hidden':    { stream: 'phone', salience: 0.3, ttlClass: 'ambient' },
  'page.visible':   { stream: 'phone', salience: 0.3, ttlClass: 'ambient' },
  'battery.low':    { stream: 'phone', salience: 0.5, ttlClass: 'ambient', dedupeMs: 600000 },
  'battery.charging':  { stream: 'phone', salience: 0.3, ttlClass: 'ambient', dedupeMs: 600000 },
  'battery.unplugged': { stream: 'phone', salience: 0.3, ttlClass: 'ambient', dedupeMs: 600000 },
  'net.offline':    { stream: 'phone', salience: 0.4, ttlClass: 'ambient', dedupeMs: 60000 },
  'net.online':     { stream: 'phone', salience: 0.3, ttlClass: 'ambient', dedupeMs: 60000 },
  'time.daypart':   { stream: 'self', salience: 0.2, ttlClass: 'ambient' },
  'time.quiet_start': { stream: 'self', salience: 0.6, ttlClass: 'ambient' },
  'time.quiet_end':   { stream: 'self', salience: 0.6, ttlClass: 'ambient' },
  'touch.snap':     { stream: 'body', salience: 1, interrupt: true, ttlClass: 'ambient' },
  'touch.poke':     { stream: 'body', salience: 0.6, ttlClass: 'ambient', dedupeMs: 4000 },
  'house.*':        { stream: 'house', salience: 1, interrupt: true, ttlClass: 'party' },  // never filtered
  // their words that crossed the fixed line, replaced at the bus (js/kidguard.js): never stored, never sent
  'kid.stop':       { stream: 'conversation', salience: 1, interrupt: true, persist: false, ttlClass: null },
  // the server already keeps notification summaries (24 h) itself, so the page never stores them a second time
  'phone.notification': { stream: 'phone', salience: 0.35, ttlClass: 'ambient', dedupeMs: 300000, persist: false },
  'self.result':    { stream: 'self', salience: 0.8, ttlClass: 'party', always: true },
  'body.wall':      { stream: 'body', salience: 0.2, persist: true, ttlClass: 'ambient' },  // log only, never attended
  'body.feature':   { stream: 'self', salience: 0.7, ttlClass: 'milestone' },
  'milestone':      { stream: 'self', salience: 0.5, ttlClass: 'milestone' },
};
const UNKNOWN = { stream: 'self', salience: 0.3 };
// (hands slice 1) his own phone: what happens on it while he holds it is its own stream, 'screen' (a session holds it
// with setFocus(['screen'])); 'phone' stays the phone's own senses
const SCREEN = { stream: 'screen', salience: 0.5, ttlClass: 'ambient', persist: false };
// (A3) the phone's own readings (serve.py's alive/senses.py, over SSE `phone`): the server already keeps them in its
// event log, so the page and the runner never store them again. An earned one comes in with a higher salience
const PHONE = { stream: 'phone', salience: 0.5, ttlClass: 'ambient', persist: false };
export function kindInfo(kind) {
  const k = String(kind);
  return KINDS[k] || (k.startsWith('house.') ? KINDS['house.*'] : k.startsWith('phone.') ? PHONE : k.startsWith('screen.') ? SCREEN : UNKNOWN);
}

const MOOD_WORDS = { smiling: 'they were smiling', 'looking away': 'they were looking away',
  'looking at you': 'they were looking at you', 'eyes closed': 'their eyes were closed' };
const PART_WORDS = { early: 'early morning', morning: 'morning', midday: 'midday', evening: 'evening', late: 'late',
  night: 'the dead of night' };
const TOUCH_WORDS = {};   // (A3) the region body.js names is the word, so history and the bracket agree
const HOUSE_WORDS = {
  'house.eyes_off': 'the house switched your eyes off', 'house.eyes_on': 'your eyes came back on',
  'house.ears_off': 'the house switched your ears off', 'house.ears_on': 'your ears came back on',
  'house.voice_off': 'the house turned your voice off', 'house.voice_on': 'your voice came back',
  'house.paused': 'the house paused you', 'house.resumed': 'you came back from a pause',
  'house.identity': 'the house changed your identity papers', 'house.rules': 'the house changed the house rules',
  'house.will_on': 'the house switched your free will on', 'house.will_off': 'the house switched your free will off',
  'house.closed_off': 'the house turned your closed life off', 'house.closed_on': 'the house turned your closed life on',
  'house.texts_off': 'the house turned your texts off', 'house.texts_on': 'the house turned your texts on',
  'house.hands_off': 'the house switched your hands off', 'house.hands_on': 'the house switched your hands on',
  'house.screen_off': 'the house switched your screen off', 'house.screen_on': 'the house switched your screen on',
  'house.style_off': 'the house locked your closet', 'house.style_on': 'the house opened your closet',
  'house.addons_off': 'the house switched your add-ons off', 'house.addons_on': 'the house switched your add-ons on',
  'house.phoneset': 'the house changed which of their phone settings you can reach',
  'house.closed_cap': 'the house set your closed-app spending',
  ...SAFETY_WORDS,
};

// a plain few words about an event (what he'd remember of it), <= 120 chars
export function summarize(kind, data = {}) {
  const q = (t, n = 90) => `"${str(t, n)}"`;
  switch (kind) {
    case 'speech.start': return 'they started talking';
    case 'speech.text': return `they said ${q(data.text)}`;
    case 'speech.cancel': return 'a noise, nothing said';
    case 'typed.text': return `they typed ${q(data.text)}`;
    case 'face.arrived': return 'they showed up on camera';
    case 'face.left': return 'they left the camera';
    case 'face.mood': return MOOD_WORDS[data.mood] || `they were ${str(data.mood, 40)}`;
    case 'page.hidden': return 'they put you away on the phone';
    case 'page.visible': return 'they opened you back up';
    case 'battery.low': return `the battery got low (${Math.round(data.level)}%)`;
    case 'battery.charging': return 'the phone got plugged in';
    case 'battery.unplugged': return 'the phone came off the charger';
    case 'net.offline': return 'the internet dropped';
    case 'net.online': return 'the internet came back';
    case 'time.daypart': return `it turned ${PART_WORDS[data.part] || str(data.part, 20)} in Texas`;
    case 'time.quiet_start': return 'quiet hours started';
    case 'time.quiet_end': return 'quiet hours ended';
    case 'touch.snap': return 'a hand came fast at your stomach';
    case 'touch.poke': return `somebody touched your ${TOUCH_WORDS[data.region] || str(data.region || 'screen', 20)}`;
    case 'house.forget': return data.scope === 'all' ? 'the house cleared your records' : 'the house cleared what you knew about them';
    case 'phone.notification': return `${str(data.app || 'an app', 30)}: ${str(data.summary || 'something landed', 80)}`;
    case 'phone.clip': return 'they copied something';
    case 'phone.mic': return 'the phone mic heard the room';
    case 'self.result': return `your ${str(data.what || 'look', 20)} came back${data.text ? ': ' + str(data.text, 80) : ''}`;
    case 'body.wall': return data.on ? 'your wall went up' : 'your wall came down';
    case 'body.feature': return `new in your body: ${str(data.label, 90)}`;
    case 'milestone': return str(data.text || data.what || 'a milestone', 120);
    case 'kid.stop': return 'the house stepped you away';
    default:
      if (String(kind).startsWith('phone.') && data.words) return str(String(data.words).replace(/^Phone:\s*/, ''), 120);
      return HOUSE_WORDS[kind] || str(kind, 60);
  }
}

// ---------------------------------------------------------------------------------------------------------------
// Bus: one ordered stream. emit() normalizes and dispatches synchronously, '*' subscribers first, then the kind's.

export class Bus {
  constructor({ ring = 200, now = () => Date.now() } = {}) {
    this._subs = new Map(); this._ring = []; this._max = ring; this._n = 0; this._now = now;
    this._heard = [];   // their last two messages (typed or heard), read with the next one for the fixed line
    this.minorHere = null;   // () => true while whoever's here said they're under 18 (the page sets it to people.hereMinor)
  }

  emit(partial = {}) {
    let kind = String(partial.kind || 'unknown');
    let data = partial.data && typeof partial.data === 'object' ? partial.data : {};
    // the fixed line, before the governor, his mind or the disk see anything: their words that cross it become a bare
    // stop (where only), and a notification that crosses it says only that something landed. Their last two messages
    // are read with this one, so a marker in one and a term in the next pair up as they would in one message.
    const talk = kind === 'typed.text' || kind === 'speech.text';
    const said = talk && typeof data.text === 'string' ? data.text : '';
    // with somebody here who said they're under 18 (on record, or in these last three messages), the flag is the other
    // half of the pair: a sexual term on its own stops it the same way
    const sexual = talk && kidSexual(said);
    const age = sexual ? minorAge([...this._heard, said].join(' ')) : null;
    const minor = sexual && (!!age || !!(this.minorHere && this.minorHere()));
    if (talk && (kidHit(kidJoin([...this._heard.map(x => kidTail(x)), said])) || minor)) {
      this._heard = [];
      data = { where: kind === 'typed.text' ? 'typed' : 'heard', ...(minor && age ? { age: age.slice(0, 60) } : {}) };
      partial = { source: partial.source, ts: partial.ts, kind: 'kid.stop' };
      kind = 'kid.stop';
    } else if (talk) {
      if (said.trim()) { this._heard.push(said); if (this._heard.length > 2) this._heard.shift(); }
    } else if (kind === 'house.forget') {
      this._heard = [];
    } else if (kind === 'phone.notification' && kidHit(`${data.app || ''}\n${data.summary || ''}`)) {
      data = { ...data, app: kidHit(data.app) ? 'an app' : data.app, summary: 'something landed' };
      partial = { ...partial, summary: undefined };
    } else if (kind.startsWith('phone.') && kidHit(String(data.words || ''))) {
      // (A3) a phone reading that crosses the line (a mic line, a clipboard string): nothing of it goes on
      data = { earn: false };
      partial = { ...partial, summary: 'a reading landed' };
    }
    const def = kindInfo(kind);
    const ts = Number.isFinite(partial.ts) ? partial.ts : this._now();
    let salience = Number.isFinite(partial.salience) ? partial.salience : def.salience;
    if (kind === 'face.mood' && data.mood === 'smiling' && !Number.isFinite(partial.salience)) salience = 0.45;
    const ev = {
      id: `ev_${ts}_${++this._n}`, ts, source: String(partial.source || 'app'), kind,
      stream: partial.stream || def.stream, salience: clamp01(salience),
      summary: str(partial.summary || summarize(kind, data), 120),
      entities: Array.isArray(partial.entities) ? partial.entities.map(e => str(e, 40)).filter(Boolean).slice(0, 8) : [],
      persist: partial.persist != null ? !!partial.persist : def.persist !== false,
      ttlClass: partial.ttlClass !== undefined ? partial.ttlClass : (def.ttlClass || null),
      data, count: 1,
    };
    this._ring.push(ev);
    if (this._ring.length > this._max) this._ring.shift();
    for (const key of ['*', kind]) {
      const fns = this._subs.get(key);
      if (!fns) continue;
      for (const fn of [...fns]) {
        try { fn(ev); } catch (e) { console.warn('bus subscriber failed on', kind, e); }
      }
    }
    return ev;
  }

  on(kind, fn) {
    if (!this._subs.has(kind)) this._subs.set(kind, new Set());
    this._subs.get(kind).add(fn);
    return () => { const s = this._subs.get(kind); if (s) s.delete(fn); };
  }

  recent(n = 20) { return this._ring.slice(-n); }
}

// ---------------------------------------------------------------------------------------------------------------
// Governor: what reaches him. Interrupts and the owner's switches always, at once (inside emit). Everything else by
// salience against a threshold that moves with his state; what doesn't reach him goes to the edge of his attention
// (peripheral) and fades with a 30-minute half-life. recall() reaches faded items too, for up to 6 hours: that's
// the "somethin' happened 'round noon, gimme a sec".

const BASE_FOCUS = ['conversation', 'house', 'body'];
const HALF_LIFE = 30 * MIN, KEEP = 6 * HOUR, FADE = 0.08, EDGE = 0.25;

export class Governor {
  constructor(bus, { state = () => ({}), persist = null, now = () => Date.now(), flushMs = 5000 } = {}) {
    this.bus = bus; this._state = state; this._persist = persist; this._now = now;
    this._extra = []; this._fns = []; this._periph = []; this._last = new Map(); this._pending = [];
    this.stats = { seen: 0, attended: 0, peripheral: 0, merged: 0, dropped: 0, logged: 0 };
    this._unsub = bus.on('*', (ev) => this._take(ev));
    if (persist && flushMs > 0) {
      this._timer = setInterval(() => this.flush(), flushMs);
      if (this._timer && this._timer.unref) this._timer.unref();
    }
  }

  _st() { try { return this._state() || {}; } catch (e) { return {}; } }

  get focus() {
    const st = this._st(), f = new Set(BASE_FOCUS);
    for (const s of this._extra) f.add(s);
    if (st.facePresent) f.add('camera');
    if ((st.boredom || 0) > 65) f.add('phone');
    return f;
  }

  // streams his mind chooses to hold besides the always-on ones; at most 3
  setFocus(arr = []) {
    this._extra = [...new Set((Array.isArray(arr) ? arr : [arr]).filter(s => typeof s === 'string' && s && !BASE_FOCUS.includes(s)))].slice(0, 3);
    return this.focus;
  }

  onAttend(fn) { this._fns.push(fn); return () => { this._fns = this._fns.filter(f => f !== fn); }; }

  // stream: optional; mid-task raises the bar for everything but the conversation
  threshold(stream = null, st = this._st()) {
    let t = 0.45;
    if ((st.boredom || 0) > 65) t -= 0.15;
    if ((st.busy || st.speaking || st.reading) && stream !== 'conversation') t += 0.25;
    if (st.energyBand === 'sleepy' || st.quietHours) t += 0.15;
    if (st.asleep) t += 0.3;
    return Math.round(t * 1000) / 1000;
  }

  _take(ev) {
    const st = this._st(), now = ev.ts || this._now(), def = kindInfo(ev.kind);
    const isHouse = ev.kind.startsWith('house.');
    this.stats.seen++;
    if (st.paused && !isHouse) { this.stats.dropped++; ev.attended = false; return; }   // he wasn't there
    if (ev.kind === 'body.wall') { this.stats.logged++; this._queue(ev); return; }      // log only
    if (def.dedupeMs) {
      const key = ev.kind + '|' + (ev.entities[0] || ev.data.mood || ev.data.app || '');
      const prev = this._last.get(key);
      if (prev && now - prev.ts < def.dedupeMs) {     // the same dog is one dog
        prev.count += ev.count || 1; prev.ts = now;
        ev.attended = false; ev.mergedInto = prev.id;
        this.stats.merged++;
        return;
      }
      this._last.set(key, ev);
      if (this._last.size > 200) this._sweepLast(now);
    }
    this._queue(ev);
    let attend = isHouse || !!def.interrupt || !!def.always;
    if (!attend) {
      const focused = this.focus.has(ev.stream);
      attend = ev.salience >= this.threshold(ev.stream, st) + (focused ? 0 : 0.2);
    }
    ev.attended = attend;
    if (attend) {
      this.stats.attended++;
      for (const fn of [...this._fns]) {
        try { fn(ev); } catch (e) { console.warn('attend handler failed on', ev.kind, e); }
      }
    } else {
      this.stats.peripheral++;
      this._periph.push(ev);
      this._prune(now);
    }
  }

  _queue(ev) {
    if (this._persist && ev.persist !== false && ev.ttlClass) this._pending.push(ev);
  }

  _sweepLast(now) {
    for (const [k, ev] of this._last) if (now - ev.ts > 10 * MIN) this._last.delete(k);
  }

  _prune(now = this._now()) {
    this._periph = this._periph.filter(ev => now - ev.ts <= KEEP);
  }

  _strength(ev, now) { return ev.salience * Math.pow(0.5, Math.max(0, now - ev.ts) / HALF_LIFE); }

  _item(ev, now) {
    return { ts: ev.ts, kind: ev.kind, summary: ev.summary, strength: Math.round(this._strength(ev, now) * 1000) / 1000,
      count: ev.count };
  }

  // what's still at the edge of his attention (faded items drop out of this list)
  peripheral(sinceMs = 0) {
    const now = this._now();
    this._prune(now);
    return this._periph.filter(ev => ev.ts >= sinceMs && this._strength(ev, now) >= FADE).map(ev => this._item(ev, now));
  }

  peripheralCount() {
    const now = this._now();
    return this._periph.filter(ev => this._strength(ev, now) >= EDGE).length;
  }

  // when: 'noon' | "this mornin'" | 'earlier' | 'afternoon' | "evenin'" | 'just now' | '3pm' | '20 min ago' |
  // { from, to }. Returns the unattended things from then (faded ones included) and marks them recalled.
  recall(when = 'earlier') {
    const now = this._now();
    this._prune(now);
    const w = recallWindow(when, now);
    const hit = this._periph.filter(ev => ev.ts >= w.from && ev.ts <= w.to);
    for (const ev of hit) ev.recalled = true;
    return hit.map(ev => ({ ...this._item(ev, now), recalled: true }));
  }

  flush() {
    if (!this._pending.length || !this._persist) return [];
    const evs = this._pending.splice(0);
    try { const r = this._persist(evs); if (r && r.catch) r.catch(() => {}); } catch (e) { console.warn('persist failed', e); }
    return evs;
  }

  info() {
    return { focus: [...this.focus], threshold: this.threshold(), peripheral: this.peripheralCount(),
      pending: this._pending.length, stats: { ...this.stats } };
  }

  stop() { clearInterval(this._timer); this._unsub(); }
}

// time words -> [from, to] on the phone's clock
export function recallWindow(when, now = Date.now()) {
  if (when && typeof when === 'object') {
    return { from: Number(when.from) || 0, to: when.to == null ? now : Number(when.to) };
  }
  const w = String(when || '').toLowerCase().replace(/[’‘]/g, "'").replace(/(^|\s)'round\b/g, ' ')
    .replace(/\b(around|round|about|along|at|from|this|in the|the|today)\b/g, ' ').replace(/[?.!,]/g, ' ')
    .replace(/\s+/g, ' ').trim();
  const d = new Date(now); d.setHours(0, 0, 0, 0);
  const t0 = d.getTime();
  const span = (a, b) => {
    let from = t0 + a * HOUR, to = t0 + b * HOUR;
    if (from > now) { from -= 24 * HOUR; to -= 24 * HOUR; }   // that part of the day hasn't come yet: yesterday's
    return { from, to: Math.min(to, now) };
  };
  if (/^(noon|midday|lunch|lunchtime|dinner ?time)$/.test(w)) return w.startsWith('dinner') ? span(17, 20) : span(11, 13);
  if (/^(early|early mornin'?|early morning|dawn|sunup)$/.test(w)) return span(5, 8);
  if (/^(mornin'?|morning|am)$/.test(w)) return span(5, 12);
  if (/^(afternoon|pm)$/.test(w)) return span(12, 17);
  if (/^(evenin'?|evening|tonight|sundown|sunset)$/.test(w)) return span(17, 21);
  if (/^(late|late night|last night|night|overnight)$/.test(w)) {
    const h = new Date(now).getHours();
    return h < 12 ? { from: t0 - 3 * HOUR, to: Math.min(now, t0 + 5 * HOUR) } : span(21, 24);
  }
  if (/^(just now|a minute ago|a sec ago|a second ago|right now)$/.test(w)) return { from: now - 15 * MIN, to: now };
  if (/^(last hour|an hour|hour)$/.test(w)) return { from: now - HOUR, to: now };
  let m = /^(a|an|one|\d+)\s*(min|mins|minute|minutes|hr|hrs|hour|hours)\s*ago$/.exec(w);
  if (m) {
    const n = /^\d+$/.test(m[1]) ? Number(m[1]) : 1;
    const ms = n * (/^h/.test(m[2]) ? HOUR : MIN);
    const pad = Math.max(10 * MIN, ms * 0.25);
    return { from: now - ms - pad, to: Math.min(now, now - ms + pad) };
  }
  m = /^(\d{1,2})(?::(\d{2}))?\s*(am|pm|a\.?m\.?|p\.?m\.?|o'?clock)?$/.exec(w);
  if (m) {
    let h = Number(m[1]) % 24;
    const mi = Number(m[2] || 0), ap = (m[3] || '').replace(/\./g, '');
    if (ap === 'pm' && h < 12) h += 12;
    if (ap === 'am' && h === 12) h = 0;
    let c = t0 + h * HOUR + mi * MIN;
    if (!ap.startsWith('a') && !ap.startsWith('p') && h <= 12 && t0 + (h + 12) * HOUR + mi * MIN <= now) c += 12 * HOUR;
    if (c > now) c -= 24 * HOUR;
    return { from: c - 45 * MIN, to: Math.min(now, c + 45 * MIN) };
  }
  return { from: now - KEEP, to: now - 5 * MIN };   // 'earlier' and anything vague
}

// ---------------------------------------------------------------------------------------------------------------
// probe(): the §16/§16-B manifest from what is really running right now (spec §0 R3, §10.3). A false line names
// why when the reason can change.

export const MANIFEST_KEYS = ['FRONT CAM', 'REAR CAM', 'SCREEN', 'FIT CHECK', 'CONTINUOUS MIC', 'SUMMONED ONLY',
  'HELD', 'LIGHT AND NEAR', 'POWER', 'PLACE', 'APP LAUNCHING',
  'TAP/SWIPE/TYPE', 'BROWSING', 'SOCIAL MEDIA ACCOUNTS', 'ACCOUNT MAKING', 'FILES/MEDIA', 'TEXT ONLY',
  'AUDIBLE SPEECH', 'NOTIFY', 'TEMP BODY (2D)', 'TRUE BODY (3D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION', 'SPACE'];
const NOT_WIRED = 'not wired in this house';

export function probe({ eyes = null, ears = null, voice = null, rig = null, house = null, status = null, online,
  records = null, visible, now = Date.now(), closed = false, phone = null } = {}) {
  const h = typeof house === 'function' ? house() : house;
  const sw = (h && h.switches) || {};
  if (online === undefined) online = typeof navigator !== 'undefined' && typeof navigator.onLine === 'boolean' ? navigator.onLine : true;
  if (visible === undefined) visible = typeof document === 'undefined' || document.visibilityState === 'visible';
  const L = {};
  const set = (k, on, why) => { L[k] = { on: !!on, why }; };

  const eyesSw = sw.eyes !== 'off', eyesRun = !!(eyes && eyes.on);
  set('FRONT CAM', eyesSw && eyesRun,
    eyesSw && eyesRun ? 'camera allowed, eyes running'
      : !eyesSw ? 'the house switched your eyes off'
      : !eyes ? 'camera not allowed'
      : 'camera failed to start');
  // FIT CHECK (V4): the owner's fit switch, on top of eyes on and running
  const fitSw = !!(h && h.senses && h.senses.fit === 'on');
  set('FIT CHECK', fitSw && eyesSw && eyesRun,
    fitSw && eyesSw && eyesRun ? 'a glance at what they\'ve got on, when you want one'
      : !fitSw ? "the house hasn't let your eyes read a fit"
      : !eyesSw ? 'the house switched your eyes off'
      : 'your eyes aren\'t running');
  for (const k of ['REAR CAM', 'SCREEN', 'SUMMONED ONLY', 'APP LAUNCHING', 'TAP/SWIPE/TYPE', 'SOCIAL MEDIA ACCOUNTS',
    'ACCOUNT MAKING', 'TRUE BODY (3D)', 'SPACE']) set(k, false, NOT_WIRED);
  // (A3) the phone's own feel, from the owner's switch per sense and what the house's last reading did
  // (phone: GET /api/phone/state, { worked: { motion, light, near, battery, place, camera }, notify })
  const se = (h && h.senses) || {}, cl = (h && h.closed) || {};
  const worked = (phone && phone.worked) || {};
  const sOn = (k) => se[k] === 'on';
  const why = (on, okWhy, offWhy, failWhy, ok) => (on ? (ok ? okWhy : failWhy) : offWhy);
  set('HELD', sOn('motion') && !!worked.motion, why(sOn('motion'), 'you feel it picked up, set down, carried',
    "the house hasn't let you feel the phone move", "the phone's motion sensor didn't answer", !!worked.motion));
  const ln = (sOn('light') && !!worked.light) || (sOn('near') && !!worked.near);
  set('LIGHT AND NEAR', ln, why(sOn('light') || sOn('near'), 'you feel bright, dark, and something against the glass',
    "the house hasn't let you feel the light", "the phone's light sensor didn't answer", ln));
  const pw = (sOn('battery') || sOn('heat')) && !!worked.battery;
  set('POWER', pw, why(sOn('battery') || sOn('heat'), 'you feel its battery, the charger and its heat',
    "the house hasn't let you feel its battery", "the phone's battery didn't answer", pw));
  set('PLACE', sOn('place') && !!worked.place, why(sOn('place'), 'you feel it move, and somewhere new or back home',
    "the house hasn't let you feel where it is", "the phone's location didn't answer", !!worked.place));
  const notify = cl.texts !== 'off' && !!(phone && phone.notify);
  set('NOTIFY', notify, notify ? 'what you text them reaches them as a notification'
    : cl.texts === 'off' ? 'the house turned your texts off' : "the phone's notifications aren't hooked up");

  const earsSw = sw.ears !== 'off', earsRun = !!(ears && ears.on && !ears.paused);
  set('CONTINUOUS MIC', earsSw && earsRun,
    earsSw && earsRun ? 'mic allowed, ears listening all the time'
      : !earsSw ? 'the house switched your ears off'
      : !ears ? 'microphone not allowed'
      : 'the mic is off');

  const key = !!(status && status.key);
  set('BROWSING', key && online,
    key && online ? 'you can search and read public pages' : !online ? "the phone's offline" : "the web isn't hooked up on this phone yet");

  const writable = !!records && records.lastWriteOk !== false;
  set('FILES/MEDIA', writable, writable ? 'your notes, bookmarks and records on this phone; no photos'
    : !records ? "your records aren't loaded" : "your records can't be saved right now");

  const voiceSw = sw.voice !== 'off', audible = !!voice && voiceSw;
  const mute = !voiceSw ? 'the house turned your voice off' : 'no voice on this phone';
  set('AUDIBLE SPEECH', audible, audible ? "the phone's speaker is your voice" : mute);
  set('TEXT ONLY', !audible, !audible ? `${mute}; your words show up as text` : 'you talk out loud');

  const body = !!rig && rig.loaded !== false;
  const noBody = rig && rig.notDrawn ? "your body isn't drawn yet" : "your body didn't load";
  set('TEMP BODY (2D)', body, body ? "a live 2D you on the phone's screen" : noBody);
  set('EXPRESSION', body, body ? 'feelings reach your face as they happen' : noBody);
  set('MOTION', body, body ? 'breathing, blinking, idle shifts' : noBody);
  set('VOICE SYNC', audible && body, audible && body ? 'lips keep up when you talk' : !body ? noBody : mute);
  set('VISIBLE', body && visible, body && visible ? 'you\'re on their screen' : !body ? noBody : "the phone's put away right now");

  // (A3) while closed: no screen, no live mic; his front camera only with the owner's closed-camera switch and a
  // still that worked
  if (closed) {
    const cam = sOn('camClosed') && eyesSw && !!worked.camera;
    set('FRONT CAM', cam, cam ? 'a look now and then when they pick it up'
      : !sOn('camClosed') ? "the house hasn't let your eyes in while you're closed"
      : !eyesSw ? 'the house switched your eyes off' : "the phone's camera didn't answer");
    set('FIT CHECK', false, "the app's closed");
    set('CONTINUOUS MIC', false, "the app's closed");
    for (const k of ['TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION']) set(k, false, "no screen while you're closed");
  }

  const lines = {};
  for (const k of MANIFEST_KEYS) lines[k] = L[k];
  return { at: now, lines };
}

// ---------------------------------------------------------------------------------------------------------------
// Adapters from the existing eyes and ears to the bus. Each keeps any handler that was set before it (call these
// after your own handlers) and returns an unhook function.

const FACE = { arrived: 'face.arrived', left: 'face.left' };
export function fromEyes(bus, eyes) {
  if (!eyes) return () => {};
  if (eyes.__busUnhook) eyes.__busUnhook();
  const prev = eyes.onChange || (() => {});
  eyes.onChange = (what, face) => {
    if (FACE[what]) bus.emit({ source: 'eyes', kind: FACE[what] });
    else bus.emit({ source: 'eyes', kind: 'face.mood', data: { mood: String(what) } });
    try { prev(what, face); } catch (e) { console.warn(e); }
  };
  eyes.__busUnhook = () => { eyes.onChange = prev; eyes.__busUnhook = null; };
  return eyes.__busUnhook;
}

export function fromEars(bus, ears) {
  if (!ears) return () => {};
  if (ears.__busUnhook) ears.__busUnhook();
  const p = { onStart: ears.onStart || (() => {}), onCancel: ears.onCancel || (() => {}), onText: ears.onText || (() => {}) };
  ears.onStart = (info = {}) => {
    bus.emit({ source: 'ears', kind: 'speech.start', data: { overHer: !!info.overHer } });
    try { p.onStart(info); } catch (e) { console.warn(e); }
  };
  ears.onCancel = () => {
    bus.emit({ source: 'ears', kind: 'speech.cancel' });
    try { p.onCancel(); } catch (e) { console.warn(e); }
  };
  ears.onText = (text, info = {}) => {
    bus.emit({ source: 'ears', kind: 'speech.text', data: { text: String(text), overHer: !!info.overHer, ms: info.ms || 0 } });
    try { p.onText(text, info); } catch (e) { console.warn(e); }
  };
  ears.__busUnhook = () => { Object.assign(ears, p); ears.__busUnhook = null; };
  return ears.__busUnhook;
}

// What changed in the house, as the bus events he should notice. main.js uses this for changes that arrive from
// the server (SSE) so a switch flipped from the phone's notification shade reaches him the same way.
export function houseDiff(prev, next, at = Date.now()) {
  const out = [];
  if (!prev || !next) return out;            // nothing to compare with yet: no events
  const a = prev, b = next;
  const as = a.switches || {}, bs = b.switches || {};
  for (const k of ['eyes', 'ears', 'voice']) {
    if (as[k] !== bs[k] && (bs[k] === 'on' || bs[k] === 'off')) out.push({ kind: `house.${k}_${bs[k]}`, data: { by: 'owner', at } });
  }
  // Free will: a missing switch is off (an old house.json, an old server copy), so the upgrade brings no bracket
  const aw = as.will === 'on' ? 'on' : 'off', bw = bs.will === 'on' ? 'on' : 'off';
  if (aw !== bw) out.push({ kind: `house.will_${bw}`, data: { by: 'owner', at } });
  if (as.mind !== bs.mind) {
    if (bs.mind === 'paused') out.push({ kind: 'house.paused', data: { by: 'owner', at } });
    else if (bs.mind === 'awake' && as.mind === 'paused') {
      out.push({ kind: 'house.resumed', data: { by: 'owner', at, pausedMs: a.pausedAt ? Math.max(0, at - a.pausedAt) : 0, pausedAt: a.pausedAt || null } });
    }
  }
  // (A2-A4) his closed life, his texts, his hands on their phone (missing reads on for closed life and texts, off for hands)
  const ac = a.closed || {}, bc = b.closed || {};
  const onOf = (v, dflt) => (v === 'on' || v === 'off' ? v : dflt);
  if (onOf(ac.life, 'on') !== onOf(bc.life, 'on')) out.push({ kind: `house.closed_${onOf(bc.life, 'on')}`, data: { by: 'owner', at } });
  if (onOf(ac.texts, 'on') !== onOf(bc.texts, 'on')) out.push({ kind: `house.texts_${onOf(bc.texts, 'on')}`, data: { by: 'owner', at } });
  if (Number.isFinite(bc.capUsd) && Number.isFinite(ac.capUsd) && ac.capUsd !== bc.capUsd) {
    out.push({ kind: 'house.closed_cap', data: { by: 'owner', at, cap: bc.capUsd, was: ac.capUsd } });
  }
  if (onOf(as.hands, 'off') !== onOf(bs.hands, 'off')) out.push({ kind: `house.hands_${onOf(bs.hands, 'off')}`, data: { by: 'owner', at } });
  // (hands slice 1) his own phone, his style, his add-ons: missing reads off, so an old house brings nothing
  const offOf = (v) => (v === 'on' ? 'on' : 'off');
  for (const k of ['screen', 'style', 'addons']) {
    if (offOf(as[k]) !== offOf(bs[k])) out.push({ kind: `house.${k}_${offOf(bs[k])}`, data: { by: 'owner', at } });
  }
  // the four phone settings he may reach: one event for what was ticked and unticked (his moves keep house.rules)
  const ap = (a.hands && a.hands.phoneAllowed) || {}, bp = (b.hands && b.hands.phoneAllowed) || {};
  const added = PHONESET_TICKS.filter(k => ap[k] !== true && bp[k] === true), removed = PHONESET_TICKS.filter(k => ap[k] === true && bp[k] !== true);
  const moves = (p) => JSON.stringify(Object.fromEntries(Object.entries(p).filter(([k]) => !PHONESET_TICKS.includes(k))));
  const changed = [];
  if (JSON.stringify(a.quietHours || null) !== JSON.stringify(b.quietHours || null)) changed.push('quietHours');
  if ((a.privacy || null) !== (b.privacy || null)) changed.push('privacy');
  if (JSON.stringify(a.notifications || null) !== JSON.stringify(b.notifications || null)) changed.push('notifications');
  if (JSON.stringify(a.senses || null) !== JSON.stringify(b.senses || null)) changed.push('senses');
  if ((a.hands && a.hands.phoneAllowed ? moves(ap) : null) !== (b.hands && b.hands.phoneAllowed ? moves(bp) : null)) changed.push('hands');
  if (changed.length) out.push({ kind: 'house.rules', data: { by: 'owner', at, changed } });
  if (added.length || removed.length) out.push({ kind: 'house.phoneset', data: { by: 'owner', at, added, removed } });
  // the owner's Safety switch (js/safety.js), on effective values (missing reads on: an upgrade brings nothing), then
  // quiet hours going on or off, after house.rules
  out.push(...safetyEvents(a, b, at), ...quietEvents(a, b, at));
  return out;
}

// ---------------------------------------------------------------------------------------------------------------
// The phone's own small senses. Everything is optional and degrades: no Battery API -> GET /api/phone every
// 5 min (Termux:API battery, if installed); no EventSource -> no pushes from the server.

// (hands slice 1) the server's pushes about his hands, each to its own callback: style {current}, screen {state}, addons
// {index}, phoneset {change}, pair {paired}. main.js passes them on as a `his:sse` DOM event
export const HANDS_SSE = { style: 'onStyle', screen: 'onScreen', addons: 'onAddons', phoneset: 'onPhoneset', pair: 'onPair' };

export class PhoneSenses {
  constructor(bus, { house = null, onHouse = () => {}, onForget = null, onKid = () => {}, onPeople = () => {}, onAppearance = () => {},
    onStyle = () => {}, onScreen = () => {}, onAddons = () => {}, onPhoneset = () => {}, onPair = () => {}, base = '', win, doc, nav, EventSourceImpl, fetchImpl,
    now = () => Date.now(), tickMs = 30000, phonePollMs = 5 * MIN, phonePoll = true, ackOnHear = true, onHeard = null, onMind = () => {}, holding = () => true } = {}) {
    this.bus = bus;
    this.house = typeof house === 'function' ? house : () => house;
    this.onHouse = onHouse;
    this.onKid = onKid;   // the server stepped him away (the fixed line): { until }
    this.onPeople = onPeople;   // the owner changed people.json (the guest toggle, That wasn't me): { what, rev }
    this.onAppearance = onAppearance;   // a page of his changed what he has on: { rev, state, entry, by }
    // (hands slice 1) his style, his phone's session, his add-ons, the phone settings he set, the owner's pairing
    Object.assign(this, { onStyle, onScreen, onAddons, onPhoneset, onPair });
    // (A1) the lease moved: { holder, epoch, id, want }; (A2) a message they sent from his notification
    this.onMind = onMind;
    this.holding = holding;     // true while this mind holds the lease (only the holder takes their message in)
    this.onHeard = onHeard || ((d) => this.heard(d));
    // the server says the owner cleared his records (maybe from another tab): the page must drop what it holds.
    // Default: tell him (house.forget on the bus); the page wires its own clean-up here.
    this.onForget = onForget || ((d) => this.bus.emit({ source: 'house', kind: 'house.forget', data: { scope: d.scope, id: d.id || null, by: 'owner' } }));
    this.base = base;
    this.win = win !== undefined ? win : (typeof window !== 'undefined' ? window : null);
    this.doc = doc !== undefined ? doc : (typeof document !== 'undefined' ? document : null);
    this.nav = nav !== undefined ? nav : (typeof navigator !== 'undefined' ? navigator : null);
    this.ES = EventSourceImpl !== undefined ? EventSourceImpl : (typeof EventSource !== 'undefined' ? EventSource : null);
    this.fetch = fetchImpl || (typeof fetch !== 'undefined' ? (...a) => fetch(...a) : null);
    // phonePoll false: no GET /api/phone for the battery (the runner: the house's senses push what the phone's power
    // says, under the owner's battery and heat switches)
    this.now = now; this.tickMs = tickMs; this.phonePollMs = phonePollMs; this.phonePoll = phonePoll !== false;
    // ackOnHear false: the inbox entry is acked by ack(id) once his turn on it is saved (the runner, verify fix)
    this.ackOnHear = ackOnHear !== false;
    this.battery = null;          // { level 0-100, charging, source } for the bracket
    this.sse = false;             // the server stream is connected
    this._off = []; this._timers = [];
    this.running = false;
  }

  _emit(kind, data = {}, extra = {}) { return this.bus.emit({ source: 'phone', kind, data, ...extra }); }

  start() {
    if (this.running) return this;
    this.running = true;
    const listen = (target, type, fn) => {
      if (!target || !target.addEventListener) return;
      target.addEventListener(type, fn);
      this._off.push(() => target.removeEventListener(type, fn));
    };
    // screen: is he on their screen or put away
    listen(this.doc, 'visibilitychange', () => {
      this._emit(this.doc.visibilityState === 'visible' ? 'page.visible' : 'page.hidden');
    });
    // network
    listen(this.win, 'online', () => this._emit('net.online'));
    listen(this.win, 'offline', () => this._emit('net.offline'));
    // battery
    if (this.nav && typeof this.nav.getBattery === 'function') {
      Promise.resolve().then(() => this.nav.getBattery()).then((b) => {
        if (!this.running || !b) return;
        const read = () => this._battery(Math.round(b.level * 100), !!b.charging, 'phone');
        listen(b, 'levelchange', read);
        listen(b, 'chargingchange', read);
        read();
      }).catch(() => this._pollPhone());
    } else this._pollPhone();
    // the clock: day parts and the owner's quiet hours
    const t = this.now();
    this._part = clock(t).texas.daypart;   // his day parts run on Texas time
    this._quiet = inQuietHours(this.house(), t);
    this._timers.push(setInterval(() => this.checkClock(), this.tickMs));
    // the server's pushes: house changes (from the notification shade or another tab), notifications, battery
    if (this.ES) {
      try {
        const es = new this.ES(this.base + '/api/stream');
        this._es = es;
        const parse = (e) => { try { return JSON.parse(e.data); } catch (err) { return null; } };
        es.onopen = () => { this.sse = true; };
        es.onerror = () => { this.sse = false; };
        es.addEventListener('house', (e) => { const d = parse(e); if (d) { try { this.onHouse(d.house || d); } catch (err) { console.warn(err); } } });
        es.addEventListener('notification', (e) => {
          const d = parse(e);
          if (!d) return;
          this._emit('phone.notification', { app: str(d.app, 40), summary: str(d.summary, 120), expires: d.expires || null },
            { ts: Number.isFinite(d.ts) ? d.ts : undefined });
        });
        es.addEventListener('forget', (e) => {
          const d = parse(e);
          if (d && (d.scope === 'person' || d.scope === 'all' || (d.scope === 'one' && typeof d.id === 'string'))) { try { this.onForget(d); } catch (err) { console.warn(err); } }
        });
        es.addEventListener('people', (e) => { const d = parse(e); if (d) { try { this.onPeople(d); } catch (err) { console.warn(err); } } });
        es.addEventListener('appearance', (e) => { const d = parse(e); if (d) { try { this.onAppearance(d); } catch (err) { console.warn(err); } } });
        for (const [type, cb] of Object.entries(HANDS_SSE)) {
          es.addEventListener(type, (e) => { const d = parse(e); if (d && typeof d === 'object') { try { this[cb](d); } catch (err) { console.warn(err); } } });
        }
        es.addEventListener('kid', (e) => {
          const d = parse(e);
          if (d && Number.isFinite(d.until)) { try { this.onKid(d); } catch (err) { console.warn(err); } }
        });
        // (A3) the phone's own readings, read by the house's sensors while a mind holds him
        es.addEventListener('phone', (e) => {
          const d = parse(e);
          if (!d || typeof d.kind !== 'string' || !/^[a-z]{2,12}$/.test(d.kind) || !this.holding()) return;
          this._emit('phone.' + d.kind, { words: str(d.words, 300), earn: !!d.earn },
            { ts: Number.isFinite(d.at) ? d.at : undefined, salience: d.earn ? 0.9 : 0.5 });
        });
        es.addEventListener('heard', (e) => { const d = parse(e); if (d && typeof d.text === 'string' && this.holding()) { try { this.onHeard(d); } catch (err) { console.warn(err); } } });
        es.addEventListener('mind', (e) => { const d = parse(e); if (d) { try { this.onMind(d); } catch (err) { console.warn(err); } } });
        es.addEventListener('battery', (e) => {
          const d = parse(e);
          if (d && Number.isFinite(d.level) && (!this.battery || this.battery.source !== 'phone')) this._battery(d.level, !!d.charging, 'termux');
        });
      } catch (e) { console.warn('no server stream', e); }
    }
    return this;
  }

  // (A2) a message they sent from his notification: it reaches him as typed text (the bus reads it for the line), with
  // its inbox id and when they wrote it, then the inbox is told it landed
  heard(d) {
    if (!d || typeof d.text !== 'string' || !d.text.trim()) return;
    // (review, S4) one message is one turn: the SSE push and the start-up inbox read can both bring it
    if (typeof d.id === 'string') {
      this._seenIn = this._seenIn || new Set();
      if (this._seenIn.has(d.id)) return;
      this._seenIn.add(d.id);
      if (this._seenIn.size > 400) this._seenIn = new Set([...this._seenIn].slice(-200));
    }
    this._emit('typed.text', { text: d.text.slice(0, 2000), inputId: typeof d.id === 'string' ? d.id : null,
      at: Number.isFinite(d.at) ? d.at : null, via: 'notification' });
    if (this.ackOnHear) this.ack(d.id);
  }

  // the inbox is told their message landed
  ack(id) {
    if (!this.fetch || typeof id !== 'string' || !id) return;
    Promise.resolve(this.fetch(this.base + '/api/inbox/ack', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ids: [id] }) })).catch(() => {});
  }

  // called by the minute timer; exposed for tests
  checkClock(now = this.now()) {
    const part = clock(now).texas.daypart;
    if (part !== this._part) { this._part = part; this._emit('time.daypart', { part }); }
    const q = inQuietHours(this.house(), now);
    if (q !== this._quiet) { this._quiet = q; this._emit(q ? 'time.quiet_start' : 'time.quiet_end'); }
  }

  _battery(level, charging, source) {
    const prev = this.battery;
    this.battery = { level, charging, source };
    if (prev && prev.charging !== charging) this._emit(charging ? 'battery.charging' : 'battery.unplugged', { level, charging });
    const low = level <= 20 && !charging;
    if (low && !this._lowSaid) { this._lowSaid = true; this._emit('battery.low', { level, charging }); }
    if (!low && (charging || level > 25)) this._lowSaid = false;
  }

  _pollPhone() {
    if (!this.fetch || this._polling || !this.phonePoll) return;
    this._polling = true;
    const go = () => this.fetch(this.base + '/api/phone').then(r => r.json()).then((d) => {
      const b = d && d.battery;
      if (this.running && b && Number.isFinite(b.level)) this._battery(b.level, !!b.charging, 'termux');
    }).catch(() => {});
    go();
    this._timers.push(setInterval(go, this.phonePollMs));
  }

  stop() {
    this.running = false;
    for (const off of this._off.splice(0)) { try { off(); } catch (e) {} }
    for (const t of this._timers.splice(0)) clearInterval(t);
    if (this._es) { try { this._es.close(); } catch (e) {} this._es = null; }
    this.sse = false; this._polling = false;
  }
}
