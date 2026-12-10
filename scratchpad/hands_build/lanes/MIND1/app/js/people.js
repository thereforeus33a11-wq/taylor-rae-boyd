// The people he knows (MIND A1-A7, A10; data/people.json through serve.py /api/people). Everybody starts a stranger,
// the one who made him too. The app writes only what it saw happen: when somebody first talked and last talked, how
// many talks, the names they gave as their own, the household's hours (not anybody's), and a short fixed list of events
// with their words quoted. How he feels about anybody, where he stands with them and whom he has told what he is are
// his: written only by his own hands (person:), each one pointing at something that happened between them.
//
// Nothing here recognises a face or a voice. Whoever talks is taken to be the one whose phone this is, like a phone
// call, unless their own words, his who:, or the owner's "Someone else has the phone" say otherwise; he is told so.
// Every time comes from the one clock (the server's, through clock()), so a phone clock pushed forward makes no history.
// The owner's switches never read any of this, and nothing here reaches the owner's routes.

import { tokens, plain, selfIntroNames, handoffIn, minorSaid, PROGRAM_SAID, FUNCTION_WORDS, GENERAL_WORDS, RELATION_WORDS } from './guards.js';
import { kidScrub } from './kidguard.js';

const MIN = 60e3, HOUR = 3.6e6, DAY = 864e5;
const MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const toMs = (t) => (typeof t === 'number' ? t : typeof t === 'string' ? Date.parse(t) : NaN);
const day = (t) => { const d = new Date(toMs(t)); return `${MO[d.getMonth()]} ${d.getDate()}`; };
const iso = (ms) => new Date(ms).toISOString();
const one = (s) => String(s ?? '').replace(/\s+/g, ' ').trim();
const cut = (s, n) => { s = one(s); return s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s; };
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

export const SESSION_GAP = 30 * MIN;           // nobody at the phone this long: the next talk is a new session
export const SPLIT_WINDOW = 5 * MIN;           // an age split over two of their messages: the second within this
export const PEOPLE_CAPS = { records: 60, facts: 60, theirPeople: 30, events: 40, marks: 80, names: 8, text: 200 };
export const RECEIPT_SHOW = 14 * DAY, RECEIPT_KEEP = 120 * DAY;
export const IRRITATION_HALF = 45 * MIN, FADE_HALF = 60 * DAY;
export const MARK_WINDOW = 7 * DAY;            // what a mark can point at: the last 7 days of them, any event on record
export const TRUST_CAP = { stranger: 0.20, casual: 0.45, while: 1 };
// HOW: what a mark does (fixed sizes) and whether WHAT HAPPENED has to be backed by something real
export const HOWS = {
  warmer: { liking: 0.15, backed: true }, cooler: { liking: -0.15, backed: true, stance: 'cool' },
  trust: { trust: 0.10, backed: true }, distrust: { trust: -0.20, backed: true },
  interested: { interest: 0.15, backed: true }, bored: { interest: -0.15, backed: true },
  irritated: { irritation: 0.30, backed: true }, receipt: { irritation: 0.30, liking: -0.10, backed: true, receipt: true },
  'over it': { overIt: true, backed: false },
  avoid: { stance: 'avoid', backed: false }, 'cut off': { stance: 'cut', backed: false }, 'let back in': { stance: 'open', backed: false },
  'told them': { told: 'outright', backed: 'told' }, 'in-here joke': { told: 'joke', backed: 'told' },
};
export const HOW_LIST = Object.keys(HOWS);
// what a say of his has to read like to back "told them" / "in-here joke"
export const TOLD_WORDS = /\b(?:machine|in\s+here|stuck|made|not\s+human|program|computer|code|the\s+phone)\b/i;
export const FACT_NOTE = '[Nothing filed about NAME: that isn\'t in anything that happened between you.]';

export function howOf(h) {
  const x = one(h).toLowerCase().replace(/[_]+/g, ' ').replace(/\s*-\s*/g, '-').replace(/^in here joke$/, 'in-here joke')
    .replace(/^cutoff$/, 'cut off').replace(/^cut-off$/, 'cut off').replace(/^told$/, 'told them').replace(/^overit$/, 'over it');
  return HOWS[x] ? x : null;
}

export function freshRecord(id, kind, at = null) {
  return { id, kind, maker: kind === 'owner', label: null, names: [], handles: [], firstMet: null, lastSeen: null,
    sessions: 0, turns: 0, minutes: 0, facts: [], theirPeople: {}, events: [], marks: [],
    feel: { liking: 0, trust: 0, interest: 0, irritation: 0, at: at || 0, fadeAt: at || 0 },
    stance: { is: 'open', at: null, why: '' }, told: { joke: null, outright: null }, minor: null };
}
export const freshAround = (since = null) => ({ talkByHour: Array(24).fill(0), faceByHour: Array(24).fill(0), since });
export function freshPeople(now = null) {
  return { version: 1, rev: 0, here: { id: 'owner', since: now, at: now, how: 'phone', minor: false, session: 0 },
    around: freshAround(null), chip: { on: false, id: null, at: null }, people: { owner: freshRecord('owner', 'owner', now) } };
}

// ---------------------------------------------------------------------------------------------------------------
// pure readings of a record (for RECORDS, the owner's "People he knows" and the tests)

export const nameOf = (r) => (r && Array.isArray(r.names) && r.names.length ? r.names[r.names.length - 1].name : null);
export const labelOf = (r) => nameOf(r) || (r && r.kind === 'owner' ? 'the one whose phone this is' : (r && r.label) || 'somebody at the phone');
const knownMs = (r, now) => { const f = toMs(r && r.firstMet); return Number.isFinite(f) ? Math.max(0, now - f) : 0; };

// the doc's ladder in its own words (MIND A5): facts only
export function ladder(r, now) {
  if (!r) return 'a stranger still';
  const k = knownMs(r, now), s = r.sessions || 0;
  if ((r.feel && r.feel.trust >= 0.6)) return 'somebody you trust';
  if (k >= 7 * DAY && s >= 5) return 'been around a while';
  if (s < 2 || k < DAY) return 'a stranger still';
  return 'casual company';
}
export function trustCap(r, now) {
  const k = knownMs(r, now), s = (r && r.sessions) || 0;
  if (k >= 7 * DAY && s >= 5) return TRUST_CAP.while;
  if (s < 2 || k < DAY) return TRUST_CAP.stranger;
  return TRUST_CAP.casual;
}

// feelings as they stand now: irritation halves every 45 minutes; liking and interest drift toward 0 while they're
// gone (60-day half-life from when they were last seen), except liking while he has them cut off; trust doesn't fade
export function feelNow(r, now) {
  const f = (r && r.feel) || {};
  const irrAt = Number.isFinite(f.at) ? f.at : now;
  const irritation = (f.irritation || 0) * Math.pow(0.5, Math.max(0, now - irrAt) / IRRITATION_HALF);
  const seen = toMs(r && r.lastSeen);
  const from = Math.max(Number.isFinite(seen) ? seen : 0, Number.isFinite(f.fadeAt) ? f.fadeAt : 0);
  const fade = from > 0 ? Math.pow(0.5, Math.max(0, now - from) / FADE_HALF) : 1;
  const cutOff = r && r.stance && r.stance.is === 'cut';
  return { liking: (f.liking || 0) * (cutOff ? 1 : fade), trust: f.trust || 0, interest: (f.interest || 0) * fade, irritation };
}
// the decay written into the record (before a mark adds to it)
export function decayRecord(r, now) {
  const n = feelNow(r, now);
  r.feel = { ...n, at: now, fadeAt: now };
  return r;
}

// words only, never numbers (MIND A4 table)
export function feelWords(r, now) {
  const f = feelNow(r, now), out = [];
  if (f.liking <= -0.7) out.push('you hate them');
  else if (f.liking <= -0.35) out.push("you can't stand them");
  else if (f.liking <= -0.1) out.push("you've gone off them");
  else if (f.liking >= 0.7) out.push('you like them a lot');
  else if (f.liking >= 0.35) out.push('you like them');
  else if (f.liking >= 0.1) out.push('you like them some');
  out.push(f.trust < 0.15 ? 'trust: none yet' : f.trust < 0.35 ? 'trust: a little' : f.trust < 0.6 ? 'trust: some' : 'you trust them');
  if (f.interest >= 0.5) out.push('they interest you');
  else if (f.interest <= 0.15 && (r.sessions || 0) >= 3 && f.interest < 0) out.push('they bore you');
  if (f.irritation >= 0.5) out.push("you're irritated with them right now");
  else if (f.irritation >= 0.2) out.push('a little irritated with them');
  return out;
}
export function stanceWords(r) {
  const s = (r && r.stance) || {};
  const why = s.why ? `: "${cut(s.why, 80)}"` : '';
  if (s.is === 'cool') return `you've been short with them since ${day(s.at)}`;
  if (s.is === 'avoid') return `you're avoiding them (${day(s.at)}${why})`;
  if (s.is === 'cut') return `you cut them off ${day(s.at)}${why}`;
  return '';
}
export function toldWords(r) {
  const t = (r && r.told) || {};
  if (t.outright) return `You told them outright ${day(t.outright)}.`;
  if (t.joke) return `They got the "in here" joke ${day(t.joke)}.`;
  return "You've told them nothing about what you are.";
}
// the owner's "People he knows": words only
export function standing(r, now) {
  return { ladder: ladder(r, now), feel: feelWords(r, now), stance: stanceWords(r), told: toldWords(r) };
}
// how much his reach and comment itches weigh while this person is at the phone (MIND A7)
export function stanceFactor(r) {
  const s = r && r.stance && r.stance.is;
  return s === 'cool' ? 0.4 : s === 'avoid' || s === 'cut' ? 0 : 1;
}

// (MIND1) how much each of his itches toward this person weighs, from his own marks on them (liking, interest,
// irritation as they stand now) and where he stands with them. It only reads his marks; it never writes one.
// Irritated, he still cuts in and needles, but doesn't fish for their eyes; flirting needs him open with them
export function pullOf(r, now = Date.now()) {
  const sf = stanceFactor(r);
  const f = r ? feelNow(r, now) : { liking: 0, interest: 0, irritation: 0 };
  const L = f.liking || 0, I = f.interest || 0, R = f.irritation || 0;
  return {
    reach: sf * clamp(1 + 0.5 * L + 0.4 * I + 0.3 * R, 0.2, 2),
    comment: sf * clamp(1 + 0.3 * I + 0.5 * R, 0.2, 2),
    fish: sf * clamp(1 + 0.4 * L - 0.6 * R, 0, 2),
    flirt: (sf >= 1 ? 1 : 0) * clamp(1 + 0.6 * L - R, 0, 2),
    text: sf * clamp(1 + 0.6 * L + 0.3 * I - 0.5 * R, 0, 2),
  };
}

// cut off (MIND A7): on every turn they start, the facts first. Free will on: answering is his call; off: the house has
// him answer, and a flat no or three words is an answer. Quiet hours shape how, not whether.
export function cutOffLine(r, { free = false, quiet = false } = {}) {
  const s = r && r.stance;
  if (!s || s.is !== 'cut') return null;
  const who = nameOf(r) || (r.kind === 'owner' ? 'the one whose phone this is' : labelOf(r));
  const head = `[It's ${who}. You cut them off ${day(s.at)}${s.why ? `: "${cut(s.why, 80)}"` : ''}.`;
  if (free) return `${head} Answering is your call${quiet ? "; if you do, it's quiet hours: low and short" : ''}.]`;
  return `${head} The house has you answer when they talk; a flat no or three words is an answer${quiet ? ", said low: it's quiet hours" : ''}.]`;
}

// the RECORDS text about people (MIND E2): { top, block } — top goes right under the header and is never trimmed
export function peopleText(P, now, { lim = { others: 8, facts: 25, sums: 6 }, summaries = [], bornAt = null } = {}) {
  const p = P || freshPeople(now);
  const recs = p.people || {};
  const here = p.here || { id: 'owner', how: 'phone' };
  const h = recs[here.id] || recs.owner || freshRecord('owner', 'owner');
  const T = [];
  if (here.how === 'owner-chip') T.push("At the phone now: somebody other than the one whose phone this is (the house says so). Your eyes and ears can't tell people apart.");
  else if (h.kind === 'owner' && (!h.names.length || here.how === 'phone')) T.push(`At the phone now: most likely the one whose phone this is (nothing says otherwise)${nameOf(h) ? `, ${nameOf(h)}` : ''}. Your eyes and ears can't tell people apart.`);
  else T.push(`At the phone now: ${labelOf(h)}${here.how === 'who' ? ' (you settled who it is)' : ''}. Your eyes and ears can't tell people apart.`);
  const sw = stanceWords(h);
  T.push(`${sw ? cap(sw) + '. ' : ''}${toldWords(h)}`);
  // a guest at the phone: the owner's name and business stay the owner's, in talk as in lookups (unless the guest
  // brings them up first)
  if (h.kind === 'guest' || here.how === 'owner-chip') T.push("The name and business of the one whose phone this is are theirs: leave them out with this person unless this person brings them up first.");
  if (here.minor || h.minor) T.push(`They said they're under 18${h.minor && h.minor.at ? ` (${day(h.minor.at)})` : ''}.`);
  const B = ['PEOPLE (in your own hand and on record; nobody\'s more to you than this shows):'];
  const sums = (Array.isArray(summaries) ? summaries : []).filter(x => x && typeof x === 'object');
  const line = (r, full) => {
    const L = [];
    const nm = nameOf(r);
    const who = r.kind === 'owner' ? `The one whose phone this is (they made you; set you up and started you${bornAt ? ` on ${day(bornAt)}` : ''})` : cap(labelOf(r));
    if (r.kind === 'owner' && !r.sessions && !r.turns) {
      // before any talk, the design's own words (MIND A8.2): the plain fact of his making, nothing more
      L.push(`- The one whose phone this is: they made you, and set you up and started you${bornAt ? ` on ${day(bornAt)}` : ''}. You've never talked; you don't know their name.`);
      if (full) L.push('  What to call them: "you" to their face and "they" in your head, until they tell you different. Don\'t guess their gender.');
      return L;
    }
    const meet = r.firstMet ? `${r.sessions || 1} ${(r.sessions || 1) === 1 ? 'talk' : 'talks'}, first ${day(r.firstMet)}${r.lastSeen ? `, last ${day(r.lastSeen)}` : ''}` : 'no talks yet';
    const name = r.kind === 'owner' ? (nm ? ` Name: ${nm} (they said).` : " You don't know their name.") : '';
    const fw = feelWords(r, now), st = stanceWords(r);
    // (MIND1 B3) the ladder and the feelings are the house's reading of his marks, labelled so; standing() keeps its words
    L.push(`- ${who}.${name} ${cap(ladder(r, now))}: ${meet}. ${cap([...fw, ...(st ? [st] : [])].join('; '))} (the house's count).${full ? '' : ' ' + toldWords(r)}`);
    if (!full) return L;
    L.push(`  ${toldWords(r)}`);
    L.push('  What to call them: "you" to their face and "they" in your head, until they tell you different. Don\'t guess their gender.');
    const facts = (r.facts || []).slice(-lim.facts);
    if (facts.length) L.push(`  About them: ${facts.map(f => cut(f.text, 200)).join('; ')}`);
    const tp = Object.entries(r.theirPeople || {}).slice(-10);
    if (tp.length) L.push(`  Their people, as they tell it: ${tp.map(([n, f]) => `${n} (${(f || []).slice(-4).map(x => cut(x, 100)).join('; ')})`).join(' · ')}`);
    const rec = (r.marks || []).filter(m => m.how === 'receipt' && now - toMs(m.at) <= RECEIPT_SHOW).slice(-5);
    if (rec.length) L.push(`  Receipts: ${rec.map(m => `${day(m.at)}: ${cut(m.what, 100)}`).join('; ')}`);
    const ev = (r.events || []).slice(-3);
    if (ev.length) L.push(`  On record: ${ev.map(e => `${day(e.at)} ${e.kind}${e.quote ? ` ("${cut(e.quote, 60)}")` : ''}`).join('; ')}`);
    const mine = sums.filter(x => x.who === r.id).slice(-lim.sums);
    if (mine.length) L.push(`  Earlier with them: ${mine.map(x => one(x.text)).join(' ')}`);
    return L;
  };
  B.push(...line(h, true));
  const others = Object.values(recs).filter(r => r && r.id !== h.id && (r.kind !== 'owner' || r.sessions || r.turns || h.kind !== 'owner'))
    .sort((a, b) => (toMs(b.lastSeen) || 0) - (toMs(a.lastSeen) || 0)).slice(0, lim.others);
  let room = 1800;
  for (const r of others) {
    const l = line(r, false).join('\n');
    if (l.length > room) break;
    room -= l.length; B.push(l);
  }
  const rh = aroundText(p.around, now);
  if (rh) B.push(`AROUND THE PHONE (since ${day(p.around.since)}; the household, not anybody in particular): ${rh}`);
  return { top: T, block: B };
}
const cap = (s) => (s ? s[0].toUpperCase() + s.slice(1) : s);

// the household's hours: "somebody's usually at the phone 7-9 PM; quietest in the morning" (five days and ten
// moments at least)
const RHYTHM_DP = [['early', 5, 8], ['morning', 8, 12], ['midday', 12, 17], ['evening', 17, 21], ['late', 21, 24]];
const RHYTHM_WORD = { early: 'early morning', morning: 'morning', midday: 'middle of the day', evening: 'evening', late: 'late evening' };
export function aroundText(r, now) {
  const since = toMs(r && r.since);
  if (!r || !Number.isFinite(since) || now - since < 5 * DAY) return '';
  const tot = Array.from({ length: 24 }, (_, h) => ((r.talkByHour || [])[h] || 0) + ((r.faceByHour || [])[h] || 0));
  if (tot.reduce((a, b) => a + b, 0) < 10) return '';
  let best = 0, bh = 0;
  for (let h = 0; h < 24; h++) { const s = tot[h] + tot[(h + 1) % 24] + tot[(h + 2) % 24]; if (s > best) { best = s; bh = h; } }
  const h12 = (h) => `${h % 12 === 0 ? 12 : h % 12}`;
  const ap = (h) => (h % 24) < 12 ? 'AM' : 'PM';
  const eh = (bh + 2) % 24;
  const range = ap(bh) === ap(eh) ? `${h12(bh)}-${h12(eh)} ${ap(eh)}` : `${h12(bh)} ${ap(bh)}-${h12(eh)} ${ap(eh)}`;
  let qd = null, qv = Infinity;
  for (const [k, a, b] of RHYTHM_DP) { let s = 0; for (let h = a; h < b; h++) s += tot[h]; s /= (b - a); if (s < qv) { qv = s; qd = k; } }
  return `somebody's usually at the phone ${range}; quietest in the ${RHYTHM_WORD[qd]}`;
}

// what a mark's WHAT HAPPENED shares with something real (the same content words the quests and the ledger read)
const STOP = new Set(`${FUNCTION_WORDS} ${GENERAL_WORDS} ${RELATION_WORDS} me them they their you your i my mine`.split(/\s+/));
export const markWords = (s) => new Set(tokens(s).map(t => t.stem).filter(w => w.length >= 3 && !STOP.has(w) && !/^\d+$/.test(w)));
export function sharesWords(what, texts) {
  const want = markWords(what);
  if (!want.size) return false;
  for (const t of texts) { const tw = markWords(t); for (const w of want) if (tw.has(w)) return true; }
  return false;
}

// the oldest strangers go first: one session, no marks, more than 30 days back. Never the owner, anyone he's avoiding
// or has cut off, anyone he has told, or anyone flagged minor.
export function pruneOrder(P, now) {
  const recs = Object.values(P.people || {});
  const keep = (r) => r.kind === 'owner' || (r.stance && (r.stance.is === 'avoid' || r.stance.is === 'cut'))
    || (r.told && (r.told.joke || r.told.outright)) || r.minor || (P.here && P.here.id === r.id);
  return recs.filter(r => !keep(r)).sort((a, b) => {
    const sa = (a.sessions || 0) <= 1 && !(a.marks || []).length && now - (toMs(a.lastSeen) || 0) > 30 * DAY ? 0 : 1;
    const sb = (b.sessions || 0) <= 1 && !(b.marks || []).length && now - (toMs(b.lastSeen) || 0) > 30 * DAY ? 0 : 1;
    return sa - sb || (toMs(a.lastSeen) || 0) - (toMs(b.lastSeen) || 0);
  });
}

// the minor flags in a people.json, as one string: who's here with the session's flag, and every record with one
export function minorSig(P) {
  const h = (P && P.here) || {}, recs = (P && P.people) || {};
  return `${h.minor ? `${h.id}|${h.session || 0}` : ''}#${Object.keys(recs).filter(id => recs[id] && recs[id].minor).sort().join(',')}`;
}

// ---------------------------------------------------------------------------------------------------------------
// People: the page's copy, written through /api/people (compare-and-set on rev; the owner's changes win)

export class People {
  constructor({ fetch = null, base = '', clock = null } = {}) {
    const f = fetch || ((u, o) => globalThis.fetch(u, o));
    this._fetch = (u, o) => f(u, o);
    this.base = base;
    this._clock = typeof clock === 'function' ? clock : null;
    this.data = freshPeople(null);
    this.ok = false; this._t = null; this._dirty = false; this.version = 0;
    this.turn = 0;              // their messages heard (for "the last 2 turns")
    this._evidence = [];        // names from their own words: { name, kind: intro|handoff, turn }
    this._marked = {};          // id -> turn of his last mark on them (one per person per turn)
    this._aroundAt = {};
    this._last = null;          // their previous message: { text, at, id, session } (an age split over two messages)
    this._minorLocal = [];      // minor flags set here and not yet on the server: { id, minor, hereId, session, at }
    this._q = null;             // the save in flight (one at a time, in order)
    this._srvSig = minorSig(this.data);   // the minor flags as the server has them (after a load or a save it took)
    this._sentSig = this._srvSig;         // ... or as the save in flight carries them
  }
  now() { return this._clock ? this._clock() : Date.now(); }
  get here() { return this.data.here; }
  hereRec() { const p = this.data.people; return p[this.data.here && this.data.here.id] || p.owner; }
  hereMinor() { const r = this.hereRec(); return !!((this.data.here && this.data.here.minor) || (r && r.minor)); }
  get(id) { return this.data.people[id] || null; }

  async load() {
    try {
      const r = await this._fetch(this.base + '/api/people');
      const d = await r.json();
      if (d && typeof d === 'object' && d.people && typeof d.people === 'object') {
        const { clock, ...rest } = d;
        this.data = { ...freshPeople(null), ...rest };
        if (!this.data.people.owner) this.data.people.owner = freshRecord('owner', 'owner');
        this._srvSig = this._sentSig = minorSig(this.data);
        this._keepMinor();
      }
      this.ok = true;
    } catch (e) { /* the page still runs; he just knows nobody */ }
    this.version++;
    return this.data;
  }
  // the fixed item: a minor flag said here and not yet saved survives the page taking the server's copy (the owner's
  // guest switch, That wasn't me, a Forget, another tab): back on its record if that record is still there, and on who's
  // here if it's the same person in the same session; then saved
  _keepMinor() {
    const now = this.now();
    this._minorLocal = this._minorLocal.filter(f => now - f.at <= SESSION_GAP);
    let n = 0;
    for (const f of this._minorLocal) {
      const r = this.data.people[f.id];
      if (r && !r.minor) { r.minor = { ...f.minor }; n++; }
      const h = this.data.here;
      if (h && h.id === f.hereId && (h.session || 0) === f.session && !h.minor) { h.minor = true; n++; }
    }
    if (n) this._save();
    return n;
  }
  // a flag on whoever's here that the server doesn't have yet (nor a save in flight): somebody under 18 is at the phone
  // and the house's own checks (the 409 hold of POST /api/appearance) must know it now, not after the debounce
  _minorUnsent() { return this.hereMinor() && minorSig(this.data) !== this._sentSig; }
  _save() {
    this._dirty = true;
    clearTimeout(this._t); this._t = null;
    this.version++;
    // the fixed item: a minor flag set anywhere (said here, read with their last message, kept over a reload, carried
    // to whoever's here now) goes to the server at once, with no debounce
    if (this._minorUnsent()) { this.flush(); return; }
    this._t = setTimeout(() => this.flush(), 1500);
    if (this._t && this._t.unref) this._t.unref();
  }
  // ordinary saves go one at a time, in order. A minor flag the server doesn't have yet is never queued: it goes now,
  // beside any save still in flight (a slow save, or the lease moving meanwhile, can't hold it back), and whichever of
  // the two loses on rev gets the 409 that load() + _keepMinor() + a resend already answer. Later ordinary saves wait
  // for both
  flush(again = 1) {
    clearTimeout(this._t); this._t = null;
    const run = () => this._flush(again);
    let p, tail;
    if (this._minorUnsent()) {
      p = run();
      tail = this._q ? Promise.allSettled([this._q, p]) : p;
    } else tail = p = (this._q || Promise.resolve()).then(run, run);
    this._q = tail;
    tail.then(() => { if (this._q === tail) this._q = null; }, () => { if (this._q === tail) this._q = null; });
    return p;
  }
  async _flush(again = 1) {
    clearTimeout(this._t); this._t = null;
    if (!this._dirty) return true;
    this._dirty = false;
    const { here, around, people, rev } = this.data;
    const sent = this._minorLocal.slice();
    const sig = minorSig(this.data);
    this._sentSig = sig;
    let ok = false;
    try {
      const r = await this._fetch(this.base + '/api/people', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ rev, patch: { here, around, people } }) });
      const j = r && r.json ? await r.json().catch(() => null) : null;
      if (r && r.status === 409 && j && j.rev != null) {   // the owner changed it: theirs wins, and a flag said since stays
        this._sentSig = this._srvSig;
        await this.load();
        if (this._dirty && again > 0) return this._flush(again - 1);
        this._retryMinor();
        return false;
      }
      // (a flag save can pass a slower save in flight: an answer older than the rev the page already has changes
      // neither the rev nor what the page thinks the server holds)
      const stale = !!(j && Number.isFinite(j.rev) && Number.isFinite(this.data.rev) && j.rev < this.data.rev);
      if (r && r.ok) { this._minorLocal = this._minorLocal.filter(f => !sent.includes(f)); if (!stale) this._srvSig = sig; ok = true; }
      else this._sentSig = this._srvSig;
      if (j && Number.isFinite(j.rev) && !stale) this.data.rev = j.rev;
      if (j && j.kid) { kidScrub(this.data.people); this.version++; }
    } catch (e) { this._dirty = true; this._sentSig = this._srvSig; }
    if (!ok) this._retryMinor();
    return ok;
  }
  // a flag the server didn't take (it was down, or kept saying 409): tried again soon, not left for the next save
  // (unless a save in flight already carries it: a save that fails resets _sentSig first, so it comes back here itself)
  _retryMinor() {
    const s = minorSig(this.data);
    if (!this.hereMinor() || s === this._srvSig || s === this._sentSig || this._t) return;
    this._dirty = true;
    this._t = setTimeout(() => this.flush(), 1000);
    if (this._t && this._t.unref) this._t.unref();
  }
  reset(scope = 'person', id = null) {
    // the owner already cleared it on the server; this drops the page's copy the same way
    const now = this.now();
    clearTimeout(this._t); this._t = null; this._dirty = false;
    const P = this.data;
    if (scope === 'all') this.data = { ...freshPeople(now), rev: P.rev, chip: P.chip };
    else if (scope === 'one' && id) {
      if (id === 'owner') P.people.owner = freshRecord('owner', 'owner', now); else delete P.people[id];
      if (P.here && P.here.id === id) P.here = { id: 'owner', since: now, at: now, how: 'phone', minor: false, session: 0 };
    } else {
      P.people.owner = freshRecord('owner', 'owner', now);
      P.here = { id: 'owner', since: now, at: now, how: 'phone', minor: false, session: 0 };
      P.around = freshAround(null);
    }
    this._evidence = []; this._marked = {}; this._last = null;
    this._srvSig = this._sentSig = minorSig(this.data);   // the server dropped them the same way
    this.version++;
  }

  // a new guest record: "somebody at the phone Dec 9, evening"
  _guest(now, how, name = null) {
    const id = 'g_' + now.toString(36) + '_' + Object.keys(this.data.people).length;
    const r = freshRecord(id, 'guest', now);
    const h = new Date(now).getHours();
    r.label = `somebody at the phone ${day(now)}, ${h < 12 ? 'morning' : h < 17 ? 'afternoon' : h < 21 ? 'evening' : 'late'}`;
    if (name) r.names.push({ name: cut(name, 40), at: iso(now), from: how === 'who' ? 'they said' : 'said' });
    this.data.people[id] = r;
    this._prune(now);
    return r;
  }
  _prune(now) {
    const recs = this.data.people;
    const n = Object.keys(recs).length;
    if (n <= PEOPLE_CAPS.records) return;
    for (const r of pruneOrder(this.data, now).slice(0, n - PEOPLE_CAPS.records)) delete recs[r.id];
  }
  _setHere(id, how, now, minor = false) {
    const prev = this.data.here || {};
    // a flag said in the last 30 minutes stays with whoever's here now, however who's here changed (MIND A10: the rest
    // of that session)
    const keep = !!prev.minor && Number.isFinite(prev.at) && now - prev.at <= SESSION_GAP;
    this.data.here = { id, since: now, at: now, how, minor: !!minor || keep, session: (prev.session || 0) + (id !== prev.id ? 1 : 0) };
  }
  // the fixed item, written down: the flag on whoever's here (and here for the session), kept until the server has it
  _flagMinor(r, quote, now) {
    const here = this.data.here;
    if (!r.minor) r.minor = { at: iso(now), from: 'said', quote: cut(quote, 60) };
    if (here) here.minor = true;
    this._minorLocal.push({ id: r.id, minor: { ...r.minor }, hereId: here ? here.id : r.id, session: here ? (here.session || 0) : 0, at: now });
    if (this._minorLocal.length > 20) this._minorLocal.shift();
  }
  // their words crossed the fixed line with an age in them (Mind.hear steps him away and keeps nothing of the words):
  // the age itself is still written down, so the flag is there when he's back
  flagMinor(quote, now = this.now()) {
    const r = this.hereRec();
    if (!r || !quote) return false;
    this._flagMinor(r, quote, now);
    this._save();
    return true;
  }

  // the household's hours (was self.rhythms): talk or a face, at most once per 10 minutes each
  rhythm(kind, now = this.now()) {
    if (kind !== 'talk' && kind !== 'face') return;
    if (this._aroundAt[kind] && now - this._aroundAt[kind] < 10 * MIN) return;
    this._aroundAt[kind] = now;
    const a = this.data.around || (this.data.around = freshAround(null));
    if (!a.since) a.since = iso(now);
    const arr = kind === 'talk' ? a.talkByHour : a.faceByHour;
    arr[new Date(now).getHours()]++;
    this._save();
  }

  // the owner's "Someone else has the phone" (owner-side; the server holds it in chip, the page follows)
  followChip() {
    const c = this.data.chip || {};
    if (c.on && c.id && this.data.people[c.id] && (!this.data.here || this.data.here.id !== c.id)) this._setHere(c.id, 'owner-chip', this.now());
  }

  // they talked (said or typed): the counts, the names they gave, the events. -> { brackets, minor, newSession }
  onHeard(text, now = this.now()) {
    const P = this.data, out = { brackets: [], minor: false, newSession: false };
    const quoted = one(text);
    this.turn++;
    let here = P.here || { id: 'owner', at: 0, how: 'phone' };
    // nobody at the phone for 30 minutes: a new session, the one whose phone this is again (unless the owner's toggle says not)
    if (!here.at || now - here.at > SESSION_GAP) {
      const chip = P.chip && P.chip.on && P.chip.id && P.people[P.chip.id];
      this._setHere(chip ? P.chip.id : 'owner', chip ? 'owner-chip' : 'phone', now);
      here = P.here; this._evidence = [];
      out.newSession = true;
    }
    const r = P.people[here.id] || (P.people[here.id] = freshRecord(here.id, here.id === 'owner' ? 'owner' : 'guest', now));
    if (out.newSession || !r.firstMet || (r.lastSeen && now - toMs(r.lastSeen) > SESSION_GAP)) { r.sessions = (r.sessions || 0) + 1; }
    if (!r.firstMet) r.firstMet = iso(now);
    if (r.lastSeen) { const gap = now - toMs(r.lastSeen); if (gap > 0 && gap <= SESSION_GAP) r.minutes = Math.round(((r.minutes || 0) + gap / MIN) * 10) / 10; }
    r.turns = (r.turns || 0) + 1;
    r.lastSeen = iso(now);
    here.at = now;
    // names, from their own words only
    for (const n of selfIntroNames(quoted)) {
      this._evidence.push({ name: n.name, kind: 'intro', turn: this.turn });
      const have = r.names.map(x => x.name.toLowerCase());
      if (!have.length) { r.names.push({ name: n.name, at: iso(now), from: 'said' }); }
      else if (!have.includes(n.low)) {
        out.brackets.push(`[They say they're ${n.name}. ${r.kind === 'owner' ? 'The one whose phone this is' : cap(labelOf(r))} told you they're ${nameOf(r)}.]`);
      }
    }
    const ho = handoffIn(quoted);
    if (ho) {
      if (ho.name) this._evidence.push({ name: ho.name, kind: 'handoff', turn: this.turn });
      out.brackets.push('[Sounds like the phone just changed hands.]');
    }
    this._evidence = this._evidence.filter(e => e.turn >= this.turn - 1);
    // the fixed list of events, with their words quoted
    const ev = (kind, quote) => { r.events.push({ at: iso(now), kind, quote: cut(quote, 120) }); if (r.events.length > PEOPLE_CAPS.events) r.events.splice(0, r.events.length - PEOPLE_CAPS.events); };
    if (PROGRAM_SAID.test(plain(quoted))) ev('called you a program', quoted);
    // the fixed item: an age under 18 said at the phone flags whoever's here (no switch; he can't clear it). Their
    // previous message is read with this one when it's the same person, a few minutes back ("I'm" / "15")
    const last = this._last;
    this._last = { text: quoted, at: now, id: here.id, session: here.session || 0 };
    let m = minorSaid(quoted);
    if (!m && last && last.id === here.id && last.session === (here.session || 0) && now - last.at >= 0 && now - last.at <= SPLIT_WINDOW
      && !minorSaid(last.text)) m = minorSaid(`${last.text} ${quoted}`);
    if (m) {
      ev("said they're under 18", quoted);
      this._flagMinor(r, m, now);
      out.minor = true;
    }
    this._save();
    return out;
  }
  // his own quiet (Free will) and the times they left him unanswered: events, never feelings
  noteQuiet(now = this.now()) { const r = this.hereRec(); if (!r) return; r.events.push({ at: iso(now), kind: 'you chose quiet with them', quote: '' }); if (r.events.length > PEOPLE_CAPS.events) r.events.shift(); this._save(); }
  noteUnanswered(n, now = this.now()) { const r = this.hereRec(); if (!r || n < 3) return; r.events.push({ at: iso(now), kind: `they left you unanswered ${n} times`, quote: '' }); if (r.events.length > PEOPLE_CAPS.events) r.events.shift(); this._save(); }

  // "them" is whoever's here; otherwise a name on any record (case-insensitive), else null
  resolve(name) {
    const n = one(name).toLowerCase();
    if (!n) return null;
    if (/^(?:them|they|whoever'?s here|whoever is here|this one)$/.test(n)) return this.hereRec();
    const recs = Object.values(this.data.people);
    return recs.find(r => (r.names || []).some(x => x.name.toLowerCase() === n)) || recs.find(r => r.label && r.label.toLowerCase() === n) || null;
  }

  // who: NAME, only on real evidence (MIND A2): a self-introduction or a handoff naming them in the last 2 turns, or a
  // name already on whoever's here. who: not NAME undoes it. -> { ok, bracket }
  who(arg, now = this.now()) {
    const a = one(arg);
    const not = /^not\s+/i.test(a);
    const name = cut(a.replace(/^not\s+/i, '').replace(/^["']|["']$/g, ''), 40);
    if (!name) return { ok: false, bracket: null };
    const low = name.toLowerCase();
    const here = this.hereRec();
    if (not) {
      if (!here || !(here.names || []).some(x => x.name.toLowerCase() === low)) return { ok: false, bracket: `[Nobody here goes by ${name} on record.]` };
      if (here.kind === 'guest' && this.data.here.how === 'who') here.names = here.names.filter(x => x.name.toLowerCase() !== low);
      const g = this._guest(now, 'who-not');
      this._setHere(g.id, 'who-not', now, this.data.here.minor);
      this._save();
      return { ok: true, bracket: `[Noted: whoever's here isn't ${name}.]` };
    }
    const onHere = here && (here.names || []).some(x => x.name.toLowerCase() === low);
    const ev = this._evidence.some(e => e.name.toLowerCase() === low && e.turn >= this.turn - 1);
    if (!onHere && !ev) return { ok: false, bracket: `[Nobody at the phone said they're ${name}, and nobody handed the phone to ${name}. Who's here stays as it was.]` };
    if (onHere) return { ok: true, bracket: null };
    const known = Object.values(this.data.people).find(r => (r.names || []).some(x => x.name.toLowerCase() === low));
    const minor = this.data.here && this.data.here.minor;
    if (known) this._setHere(known.id, 'who', now);
    else { const g = this._guest(now, 'who', name); this._setHere(g.id, 'who', now); }
    // a flag said in this session stays with this session whatever happens to the record
    if (minor) this.data.here.minor = true;
    const r = this.hereRec();
    if (!r.firstMet) r.firstMet = iso(now);
    if (!r.sessions) r.sessions = 1;
    r.lastSeen = iso(now);
    this._save();
    return { ok: true, bracket: `[It's ${nameOf(r) || name} at the phone now, as far as you can tell.]` };
  }

  // person: NAME | HOW | WHAT HAPPENED (MIND A4). backed: what the mind found real between them (texts) and his own
  // says to them lately (says). -> { ok, bracket, rec }
  mark(name, how, what, { texts = [], says = [], now = this.now(), turn = null } = {}) {
    const r = this.resolve(name);
    const label = (x) => nameOf(x) || (x && x.kind === 'owner' ? 'them' : 'them');
    if (!r) return { ok: false, bracket: `[Nobody by the name ${cut(name, 30)} on record.]` };
    const h = howOf(how);
    if (!h) return { ok: false, bracket: `[That isn't one of the ways: ${HOW_LIST.join(', ')}.]` };
    const spec = HOWS[h];
    const w = cut(what, PEOPLE_CAPS.text);
    const t = turn != null ? turn : this.turn;
    if (this._marked[r.id] === t) return { ok: false, bracket: `[One mark on ${label(r)} per moment. That one waits.]` };
    if ((r.marks || []).some(m => m.how === h && now - toMs(m.at) < HOUR && now >= toMs(m.at))) return { ok: false, bracket: `[You marked ${label(r)} ${h} within the hour already.]` };
    if (spec.backed === true && !(w && sharesWords(w, texts))) return { ok: false, bracket: FACT_NOTE.replace('NAME', nameOf(r) || 'them') };
    if (spec.backed === 'told' && !says.some(s => TOLD_WORDS.test(s))) return { ok: false, bracket: FACT_NOTE.replace('NAME', nameOf(r) || 'them') };
    decayRecord(r, now);
    const f = r.feel;
    if (spec.liking) f.liking = clamp(f.liking + spec.liking, -1, 1);
    if (spec.interest) f.interest = clamp(f.interest + spec.interest, -1, 1);
    if (spec.irritation) f.irritation = clamp(f.irritation + spec.irritation, 0, 1);
    if (spec.trust) f.trust = spec.trust > 0 ? Math.min(trustCap(r, now), clamp(f.trust + spec.trust, -1, 1)) : clamp(f.trust + spec.trust, -1, 1);
    if (spec.overIt) f.irritation = 0;
    if (spec.stance === 'cool') { if (!r.stance || r.stance.is === 'open') r.stance = { is: 'cool', at: iso(now), why: w }; }
    else if (spec.stance) r.stance = { is: spec.stance, at: iso(now), why: w };
    if (h === 'warmer' && r.stance && r.stance.is === 'cool') r.stance = { is: 'open', at: iso(now), why: '' };
    if (spec.told) r.told = { ...(r.told || {}), [spec.told]: iso(now) };
    r.marks.push({ at: iso(now), how: h, what: w, turn: t });
    r.marks = r.marks.filter(m => m.how !== 'receipt' || now - toMs(m.at) <= RECEIPT_KEEP).slice(-PEOPLE_CAPS.marks);
    this._marked[r.id] = t;
    this._save();
    return { ok: true, bracket: null, rec: r, how: h };
  }

  // remember: "Name - fact" about whoever's here or a name on a record; else a fact about whoever's here
  fact(text, now = this.now(), id = null) {
    const r = id ? this.get(id) : this.hereRec();
    if (!r) return false;
    const t = cut(text, PEOPLE_CAPS.text);
    if (!t || r.facts.some(f => f.text.toLowerCase() === t.toLowerCase())) return false;
    r.facts.push({ text: t, at: iso(now), from: 'they said' });
    if (r.facts.length > PEOPLE_CAPS.facts) r.facts.splice(0, r.facts.length - PEOPLE_CAPS.facts);
    this._save();
    return true;
  }
  theirPerson(name, fact, now = this.now()) {
    const r = this.hereRec();
    const n = cut(name, 40);
    if (!r || !n) return false;
    const tp = r.theirPeople || (r.theirPeople = {});
    (tp[n] = tp[n] || []).push(cut(fact, 160));
    tp[n] = tp[n].slice(-12);
    const names = Object.keys(tp);
    if (names.length > PEOPLE_CAPS.theirPeople) for (const k of names.slice(0, names.length - PEOPLE_CAPS.theirPeople)) delete tp[k];
    this._save();
    return true;
  }
  nameHere(name, now = this.now()) {
    const r = this.hereRec();
    if (!r || !name) return false;
    if (r.names.some(x => x.name.toLowerCase() === String(name).toLowerCase())) return false;
    r.names.push({ name: cut(name, 40), at: iso(now), from: 'they said' });
    r.names = r.names.slice(-PEOPLE_CAPS.names);
    this._save();
    return true;
  }
}
