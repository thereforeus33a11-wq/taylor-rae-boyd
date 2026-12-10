// His look as state: what he has on right now, what he is in the middle of putting on or taking off, and what he did.
// Pure: no clock and no dice of its own (time comes in as an argument), so the page, node tests and the server's port
// (serve.py validate_appearance) all agree. The ids and their words are js/wardrobe.js; what a body can draw of them is
// that body's art (the 2D body: rig.json "layers").
//
//   initial()                         his day 0: the usual outfit, fly shut
//   upgrade(state)                    a state kept before a zone was added to his wardrobe: that zone as his usual
//   valid(state)                      shape, known ids, zones, level order
//   removable(id, art, side)          the art under it exists and passed its gate (otherwise it stays on)
//   wearable(id, art, side)           the art for it exists (its drawn parts; a slot part waits for its art)
//   optOk(art, id, key, value)        an option (the fly) is his usual or its art is there
//   normalize(state, art, hold)       a kept state as this art can show it (what can't come off is back on)
//   plan(state, line, {art, hold})    a dress line -> steps (human pace), or nothing
//   start / tick / stop               one act at a time, counted only while a page of his ticks (lease + gap freeze)
//   drawState(state, art, hold)       the ordered parts to compose, the face pieces to draw, how far down he stands
//   onYouText / mirrorClause / logLine / dressLine / stepWords   the words he reads, from the same state
import { WARDROBE } from './wardrobe.js';

export const LOOK = {
  leaseMs: 30e3,       // another page takes over the act only when the ticker's last tick is older than this
  gapMs: 90e3,         // a ticker that finds a longer gap ends the act where it got to (nothing done while gone)
  creditMs: 3000,      // the most one tick counts (a throttled or late tick never fast-forwards)
  persistMs: 10e3,     // how often a running act's progress is written (each step is written at once)
  logCap: 300,
};
const W = WARDROBE;
export const SIDES = ['L', 'R'];          // his left first, then his right ("left boot off, right boot off")
const SIDE_WORD = { L: 'left', R: 'right' };
const clone = (x) => (x == null ? x : JSON.parse(JSON.stringify(x)));
export const isSided = (zone) => W.sided.includes(zone);
export const itemOf = (id) => (Object.prototype.hasOwnProperty.call(W.items, id) ? W.items[id] : null);
const isMulti = (zone) => W.multi.includes(zone);
const usualRank = (id) => { const i = W.usual.indexOf(id); return i < 0 ? 1e3 : i; };

export function emptyWorn() {
  const w = {};
  for (const z of W.zones) w[z] = isSided(z) ? { L: [], R: [] } : [];
  return w;
}

function sortIds(ids) {
  return ids.slice().sort((a, b) => (W.items[a].level - W.items[b].level) || (usualRank(a) - usualRank(b)) || (a < b ? -1 : a > b ? 1 : 0));
}

function listAt(worn, zone, side) {
  const z = worn && worn[zone];
  if (!z) return [];
  return isSided(zone) ? (side ? z[side] || [] : []) : z;
}

export function initial() {
  const worn = emptyWorn();
  for (const id of W.usual) {
    const it = W.items[id];
    if (isSided(it.zone)) for (const s of SIDES) worn[it.zone][s].push(id);
    else worn[it.zone].push(id);
  }
  for (const z of W.zones) {
    if (isSided(z)) for (const s of SIDES) worn[z][s] = sortIds(worn[z][s]);
    else worn[z] = sortIds(worn[z]);
  }
  return { v: 1, rev: 0, worn, opts: clone(W.usualOpts), doing: null };
}

// a state kept before his wardrobe had one of its zones (his nail polish got its own zone): what he had on there was
// his usual, so a missing zone comes back as the usual items of that zone; anything else is left for valid() to judge
export function upgrade(st) {
  if (!st || typeof st !== 'object' || Array.isArray(st) || !st.worn || typeof st.worn !== 'object' || Array.isArray(st.worn)) return st;
  const miss = W.zones.filter(z => !Object.prototype.hasOwnProperty.call(st.worn, z));
  if (!miss.length) return st;
  const s = clone(st), base = initial().worn;
  for (const z of miss) s.worn[z] = base[z];
  return s;
}

// is it on? (a sided item with no side asked: on at least one side)
export function isWorn(state, id, side = null) {
  const it = itemOf(id);
  if (!it || !state || !state.worn) return false;
  if (isSided(it.zone)) return (side ? [side] : SIDES).some(s => listAt(state.worn, it.zone, s).includes(id));
  return listAt(state.worn, it.zone, null).includes(id);
}
const sidesOf = (id) => (isSided(itemOf(id).zone) ? SIDES : [null]);

// --- validity ------------------------------------------------------------------------------------------------------
export function valid(st) {
  const no = (why) => ({ ok: false, why });
  if (!st || typeof st !== 'object' || Array.isArray(st)) return no('not an object');
  if (st.v !== 1) return no('version');
  if (!Number.isInteger(st.rev) || st.rev < 0) return no('rev');
  const w = st.worn;
  if (!w || typeof w !== 'object' || Array.isArray(w)) return no('worn');
  const zones = Object.keys(w).sort();
  if (zones.join(',') !== W.zones.slice().sort().join(',')) return no('zones');
  for (const z of W.zones) {
    const lists = isSided(z) ? (w[z] && typeof w[z] === 'object' && !Array.isArray(w[z]) && Object.keys(w[z]).sort().join(',') === 'L,R' ? [w[z].L, w[z].R] : null) : [w[z]];
    if (!lists) return no(`sides of ${z}`);
    for (const l of lists) {
      if (!Array.isArray(l)) return no(`list ${z}`);
      const seen = new Set();
      let lastLevel = 0;
      for (const id of l) {
        const it = itemOf(id);
        if (!it) return no(`unknown item ${String(id).slice(0, 40)}`);
        if (it.zone !== z) return no(`${id} is not worn on the ${z}`);
        if (seen.has(id)) return no(`${id} twice`);
        seen.add(id);
        if (it.level < lastLevel || (it.level === lastLevel && !isMulti(z))) return no(`level order in ${z}`);
        lastLevel = it.level;
      }
    }
  }
  if (!st.opts || typeof st.opts !== 'object' || Array.isArray(st.opts)) return no('opts');
  for (const [id, o] of Object.entries(st.opts)) {
    const it = itemOf(id);
    if (!it || !it.opts || !o || typeof o !== 'object') return no(`opts ${id}`);
    for (const [k, v] of Object.entries(o)) if (!it.opts[k] || !it.opts[k].includes(v)) return no(`opt ${id}.${k}`);
  }
  if (st.doing != null) {
    const d = st.doing;
    if (typeof d !== 'object' || !Array.isArray(d.steps) || !d.steps.length || d.steps.length > 60) return no('doing');
    if (!Number.isInteger(d.i) || d.i < 0 || d.i >= d.steps.length) return no('doing.i');
    for (const s of d.steps) {
      const it = itemOf(s && s.id);
      if (!it || !['off', 'on'].includes(s.op) || !(s.ms > 0)) return no('doing.steps');
      if (isSided(it.zone) ? !SIDES.includes(s.side) : s.side != null) return no('doing.side');
    }
    if (!Number.isFinite(d.leftMs) || !Number.isFinite(d.lastTick) || typeof d.tickBy !== 'string') return no('doing.lease');
  }
  return { ok: true };
}

// --- what the art can show -------------------------------------------------------------------------------------------
const artItem = (art, id) => (art && art.items && Object.prototype.hasOwnProperty.call(art.items, id) ? art.items[id] : null);
export function partOk(art, name) {
  const p = art && art.parts && art.parts[name];
  return !!p && !p.slot && Array.isArray(p.tiles) && p.tiles.length > 0;
}
// a part kept as a slot: its place in the order is there, its pixels are not (it is never drawn and never needed)
const partSlot = (art, name) => !!(art && art.parts && art.parts[name] && art.parts[name].slot);
const partThere = (art, name) => partOk(art, name) || partSlot(art, name);
export function partsOf(art, id, side = null) {
  const a = artItem(art, id);
  if (!a) return [];
  if (a.sides) return side ? (a.sides[side] || []).slice() : [...(a.sides.L || []), ...(a.sides.R || [])];
  return (a.parts || []).slice();
}
// what an item's own art needs under it, for one side: {R: [...], L: [...]}, or a list where keys ending _R/_L are that
// side's and the rest are both sides'
export function revealsOf(art, id, side = null) {
  const a = artItem(art, id);
  if (!a || !a.reveals) return [];
  const r = a.reveals;
  if (!Array.isArray(r)) return side ? (r[side] || []).slice() : [...(r.L || []), ...(r.R || [])];
  if (!side) return r.slice();
  return r.filter(k => !/_[RL]$/.test(k) || k.endsWith('_' + side));
}
export function underOk(art, key) {
  const u = art && art.under && art.under[key];
  return !!u && u.status === 'passed' && (u.parts || []).every(n => partOk(art, n));
}
export function removable(id, art, side = null) {
  const it = itemOf(id);
  if (!it || !artItem(art, id)) return false;
  const sides = isSided(it.zone) ? (side ? [side] : SIDES) : [null];
  return sides.every(s => { const rv = revealsOf(art, id, s); return rv.length > 0 && rv.every(k => underOk(art, k)); });
}
// its parts that aren't slots are all drawn, and there is at least one (the choker: its shadow is a slot, the band is drawn)
export function wearable(id, art, side = null) {
  const it = itemOf(id), a = artItem(art, id);
  if (!it || !a) return false;
  if (a.face) return !!(art.face && art.face[id] && art.face[id].sprite);
  const sides = isSided(it.zone) ? (side ? [side] : SIDES) : [null];
  return sides.every(s => { const ps = partsOf(art, id, s).filter(n => !partSlot(art, n)); return ps.length > 0 && ps.every(n => partOk(art, n)); });
}
// an option's value: his usual (drawn as cut), or the art lists the parts for it and every one of them is drawn
export function optOk(art, id, key, value) {
  const u = W.usualOpts && W.usualOpts[id];
  if (u && u[key] === value) return true;
  const a = artItem(art, id), o = a && a.opts && a.opts[key];
  if (!o || !Object.prototype.hasOwnProperty.call(o, value) || !Array.isArray(o[value])) return false;
  return o[value].every(n => partOk(art, n));
}

// --- a dress line -> steps ---------------------------------------------------------------------------------------------
const FILLER = new Set(['my', 'the', 'your', 'his', 'a', 'an', 'both', 'pair', 'of', 'back', 'these', 'those', 'that', 'this', 'them',
  'all', 'whole', 'real', 'quick', 'just', 'now', 'then', 'please', 'again', 'too']);
const sing = (w) => (w.length > 3 && /s$/.test(w) && !/ss$/.test(w) ? w.slice(0, -1) : w);
const norm = (s) => String(s || '').toLowerCase().replace(/[’']/g, '').replace(/[^a-z0-9-]+/g, ' ').split(/\s+/)
  .filter(w => w && !FILLER.has(w)).map(sing).join(' ');
let _words = null;
function wordTable() {
  if (_words) return _words;
  const t = [];
  for (const [id, it] of Object.entries(W.items)) {
    for (const w of it.words || []) t.push({ phrase: norm(w), ids: [id] });
    for (const g of it.group || []) {
      const p = norm(g), row = t.find(r => r.phrase === p && r.group);
      if (row) row.ids.push(id); else t.push({ phrase: p, ids: [id], group: true });
    }
  }
  const pier = Object.keys(W.items).filter(id => W.items[id].piercing);
  for (const g of ['piercings', 'jewelry', 'jewellery', 'metal']) t.push({ phrase: norm(g), ids: pier, group: true });
  t.sort((a, b) => b.phrase.length - a.phrase.length);
  return (_words = t);
}
const OFF_LEAD = /^(?:off|take\s+off|takes\s+off|took\s+off|taking\s+off|pull\s+off|peel\s+off|kick\s+off|unlace|remove|out|take\s+out|undo|strip)\b\s*/;
const ON_LEAD = /^(?:on|put\s+on|put\s+back\s+on|puts\s+on|back\s+on|in|put\s+in|put\s+back\s+in|wear|lace\s+up|pull\s+on|slip\s+on|do\s+up)\b\s*/;
const OFF_TAIL = /\s+(?:off|out)$/, ON_TAIL = /\s+(?:on|in|back\s+on|back\s+in)$/;

// "off boots, off socks, on boots" -> { stop } | { ops: [{op, id, sides}], unknown: [] }
export function parse(line) {
  let s = String(line || '').trim().replace(/^dress\s*:?\s*/i, '');
  if (/^stop\b/i.test(s)) return { stop: true, ops: [], unknown: [] };
  const ops = [], unknown = [];
  let lastOp = null;
  for (let chunk of s.split(/\s*(?:,|;|\band\b|\bthen\b|·|\+)\s*/i)) {
    chunk = chunk.toLowerCase().replace(/[’']/g, '').replace(/[.!?]+$/g, '').trim();
    if (!chunk) continue;
    const fly = chunk.match(/^(?:my\s+|the\s+)?fly\s+(open|shut|closed|up|down)$|^(open|shut|close|zip|unzip)\s+(?:my\s+|the\s+)?fly$/);
    if (fly) { const v = /open|down|unzip/.test(fly[0]) ? 'open' : 'shut'; ops.push({ op: 'opt', id: 'jeans_ripped', opt: 'fly', value: v, sides: [null] }); continue; }
    let op = null;
    if (OFF_LEAD.test(chunk)) { op = 'off'; chunk = chunk.replace(OFF_LEAD, ''); }
    else if (ON_LEAD.test(chunk)) { op = 'on'; chunk = chunk.replace(ON_LEAD, ''); }
    else if (OFF_TAIL.test(chunk)) { op = 'off'; chunk = chunk.replace(OFF_TAIL, ''); }
    else if (ON_TAIL.test(chunk)) { op = 'on'; chunk = chunk.replace(ON_TAIL, ''); }
    op = op || lastOp;
    if (!op) { unknown.push(chunk); continue; }
    lastOp = op;
    const found = matchItems(chunk);
    if (!found) { unknown.push(chunk); continue; }
    for (const f of found) ops.push({ op, id: f.id, sides: f.sides });
  }
  return { stop: false, ops, unknown };
}

function matchItems(chunk) {
  const T = wordTable(), p = norm(chunk);
  if (!p) return null;
  const exact = T.find(r => r.phrase === p);
  if (exact) return exact.ids.map(id => ({ id, sides: sidesOf(id) }));
  // a side word on a sided item: "left boot", "my right glove"
  const m = p.match(/^(?:(left|right)\s+(.+)|(.+?)\s+(left|right))$/);
  if (m) {
    const side = (m[1] || m[4]) === 'left' ? 'L' : 'R', rest = m[2] || m[3];
    // "left hand's polish", "right foot's sock": the hand or foot word says the side again
    const r = T.find(x => x.phrase === rest) || T.find(x => x.phrase === rest.replace(/\b(?:hand|foot|feet)\b\s*/g, '').trim());
    if (r) {
      const ids = r.ids.filter(id => isSided(W.items[id].zone));
      if (ids.length) return ids.map(id => ({ id, sides: [side] }));
    }
  }
  return null;
}

function blockersIn(worn, id, side) {
  const it = W.items[id], out = [];
  for (const o of listAt(worn, it.zone, side)) if (W.items[o].level > it.level) out.push({ id: o, side });
  for (const [z, lv] of it.blockedBy || []) {
    for (const s of isSided(z) ? SIDES : [null]) for (const o of listAt(worn, z, s)) if (W.items[o].level >= lv) out.push({ id: o, side: s });
  }
  return out;
}

function applyChange(worn, { op, id, side }) {
  const it = W.items[id];
  const get = () => (isSided(it.zone) ? worn[it.zone][side] : worn[it.zone]);
  const set = (l) => { if (isSided(it.zone)) worn[it.zone][side] = l; else worn[it.zone] = l; };
  const l = get().filter(x => x !== id);
  if (op === 'on') l.push(id);
  set(sortIds(l));
}

const usualSet = new Set(W.usual);
// { stop, steps: [{op, id, side, ms}], held: [{op, id, side, why}], blocked: [{op, id, side, by}], unknown }
// held why: 'art' (the art under it isn't there, or there's no art of it), 'hold' (somebody under 18 is here: his usual
// stays on), 'unknown' (not a thing he owns). Nothing held or blocked is done for him.
export function plan(state, line, { art = null, hold = false } = {}) {
  const p = parse(line);
  const out = { stop: p.stop, steps: [], held: [], blocked: [], unknown: p.unknown };
  if (p.stop) return out;
  const worn = clone((state && state.worn) || initial().worn);
  for (const u of p.unknown) out.held.push({ op: null, id: null, side: null, why: 'unknown', words: u });
  for (const o of p.ops) {
    if (o.op === 'opt') { out.held.push({ op: 'opt', id: o.id, side: null, why: hold ? 'hold' : 'art', opt: o.opt, value: o.value }); continue; }
    const it = W.items[o.id];
    for (const side of o.sides) {
      const on = isSided(it.zone) ? listAt(worn, it.zone, side).includes(o.id) : listAt(worn, it.zone, null).includes(o.id);
      if (o.op === 'off' && !on) continue;
      if (o.op === 'on' && on) continue;
      if (o.op === 'off' && hold && usualSet.has(o.id)) { out.held.push({ op: o.op, id: o.id, side, why: 'hold' }); continue; }
      if (o.op === 'off' && !removable(o.id, art, side)) { out.held.push({ op: o.op, id: o.id, side, why: 'art' }); continue; }
      if (o.op === 'on' && !wearable(o.id, art, side)) { out.held.push({ op: o.op, id: o.id, side, why: 'art' }); continue; }
      const by = blockersIn(worn, o.id, side);
      if (by.length) { out.blocked.push({ op: o.op, id: o.id, side, by }); continue; }
      const step = { op: o.op, id: o.id, side, ms: it.secs[o.op === 'off' ? 0 : 1] * 1000 };
      out.steps.push(step);
      applyChange(worn, step);
    }
  }
  return out;
}

// --- one act, counted only while a page of his ticks -------------------------------------------------------------
export function start(state, steps, now, tabId, line = '') {
  const s = clone(state);
  if (!steps || !steps.length) return s;
  s.doing = { act: 'dress', line: String(line).slice(0, 200), steps: steps.map(x => ({ op: x.op, id: x.id, side: x.side ?? null, ms: x.ms })),
    i: 0, leftMs: steps[0].ms, startedAt: now, lastTick: now, tickBy: String(tabId), done: [] };
  return s;
}

const changeKey = (st) => `${st.op}:${st.id}${st.side ? ':' + st.side : ''}`;
// end the act where it got to; returns { state, entry } (entry for appearanceLog)
export function stop(state, now, why = 'stopped') {
  const s = clone(state), d = s.doing;
  if (!d) return { state: s, entry: null };
  s.doing = null;
  const entry = { at: new Date(now).toISOString(), act: d.act || 'dress', line: d.line || '', steps: d.steps.length,
    done: (d.done || []).slice(), end: why };
  return { state: s, entry };
}

// { state, changed, applied: [step], ended: null|'done'|'gap'|'hold', entry, mine } (mine: this tab holds the act now).
// hold: somebody under 18 is here; the act ends before anything of his usual would come off.
export function tick(state, now, tabId, { hold = false } = {}) {
  const d = state && state.doing;
  const res = { state, changed: false, applied: [], ended: null, entry: null, mine: false };
  if (!d) return res;
  const s = clone(state), D = s.doing;
  const gap = now - D.lastTick;
  if (D.tickBy !== String(tabId)) {
    if (gap < LOOK.leaseMs) return res;                    // another page holds it and is ticking
    if (gap > LOOK.gapMs) { const r = stop(s, now, 'gap'); return { ...res, state: r.state, changed: true, ended: 'gap', entry: r.entry }; }
    D.tickBy = String(tabId); D.lastTick = now;           // take it over: the time it sat idle counts for nothing
    return { ...res, state: s, changed: true, mine: true };
  }
  if (gap > LOOK.gapMs) { const r = stop(s, now, 'gap'); return { ...res, state: r.state, changed: true, ended: 'gap', entry: r.entry }; }
  res.mine = true;
  const held = (st) => hold && st.op === 'off' && usualSet.has(st.id);
  if (held(D.steps[D.i])) { const r = stop(s, now, 'hold'); return { ...res, state: r.state, changed: true, ended: 'hold', entry: r.entry }; }
  D.leftMs -= Math.max(0, Math.min(gap, LOOK.creditMs));
  D.lastTick = now;
  const applied = [];
  while (D.leftMs <= 0 && D.i < D.steps.length) {
    const st = D.steps[D.i];
    applyChange(s.worn, st);
    D.done.push(changeKey(st));
    applied.push(st);
    D.i++;
    if (D.i < D.steps.length) {
      if (held(D.steps[D.i])) { const r = stop(s, now, 'hold'); return { state: r.state, changed: true, applied, ended: 'hold', entry: r.entry, mine: true }; }
      D.leftMs += D.steps[D.i].ms;
    }
  }
  if (D.i >= D.steps.length) {
    const r = stop(s, now, 'done');
    return { state: r.state, changed: true, applied, ended: 'done', entry: r.entry, mine: true };
  }
  return { state: s, changed: true, applied, ended: null, entry: null, mine: true };
}

// --- what gets drawn -----------------------------------------------------------------------------------------------
// The ordered parts to compose and the face pieces to draw. An item's parts are drawn while it is on; the art under an
// item is drawn when it is off and that art passed, never with a part of an item that is off (its own part included:
// the choker's shadow leaves with the choker; boots and socks both off: the bare foot, no sock); a part with
// "hideWhen" is left out while any item(:side) it names is drawn; a part with "needs" only with every part it names;
// the full lower skin only with underwear over it. Art items this state doesn't know are always drawn. With hold,
// every usual item is drawn. A face piece's sprite goes on the face canvas and its body part (if any) into the body
// picture under it. drop: art.floor = { y, parts: { part: its lowest row } } is where his feet stand dressed; when the
// lowest of those parts drawn ends higher (his platform boots off), the figure is drawn that many px lower, so his feet
// stay on the same floor line (0 while a boot is on, or with no floor in the art).
// null = no layers: the body draws its one picture.
const LOWER = 'skin_lower_full', UNDERWEAR = 'underwear';
export function drawState(state, art, hold = false) {
  if (!art || !art.items) return null;
  if (!art.parts) return faceOnly(state, art, hold);
  const st = state && state.worn ? state : initial();
  const on = (id, side) => (hold && usualSet.has(id)) || isWorn(st, id, side);
  const drawn = new Set();          // "id" or "id:side"
  const P = new Set();
  const referenced = new Set();
  for (const a of Object.values(art.items)) {
    for (const n of a.parts || []) referenced.add(n);
    for (const l of Object.values(a.sides || {})) for (const n of l) referenced.add(n);
  }
  for (const u of Object.values(art.under || {})) for (const n of u.parts || []) referenced.add(n);
  const body = Array.isArray(art.body) ? art.body : Object.keys(art.parts).filter(n => !referenced.has(n));
  for (const n of body) P.add(n);
  const face = [];
  // which items (and sides) are drawn first; then the parts
  const each = [];
  const ownOn = new Set(), ownOff = new Map();   // part -> drawn / the ids of the items that are off and own it
  for (const id of Object.keys(art.items)) {
    const it = itemOf(id);
    const sides = it && isSided(it.zone) ? SIDES : [null];
    for (const side of sides) {
      const known = !!it;
      // off, but the art under it isn't all there (the art changed since): it stays drawn
      const show = !known || on(id, side) || !revealsOf(art, id, side).every(k => underOk(art, k)) || !revealsOf(art, id, side).length;
      each.push([id, side, show]);
      for (const n of partsOf(art, id, side)) {
        if (show) ownOn.add(n);
        else { if (!ownOff.has(n)) ownOff.set(n, new Set()); ownOff.get(n).add(id); }
      }
    }
  }
  for (const [id, side, show] of each) {
    const a = art.items[id];
    if (show) {
      drawn.add(side ? `${id}:${side}` : id); drawn.add(id);
      // a face piece: its sprite on the face canvas, and its own part in the body picture under the face (if it has one)
      if (a.face && art.face && art.face[id] && !face.includes(id)) face.push(id);
      for (const n of partsOf(art, id, side)) P.add(n);
    } else {
      // what was under it; a part that belongs to an item that is off stays off (this item's own part, such as the
      // choker's shadow; another item's, such as the sock with the boot and the sock both off), unless an item that is
      // on draws it
      for (const k of revealsOf(art, id, side)) {
        for (const n of (art.under[k].parts || [])) {
          if (!ownOn.has(n) && ownOff.has(n)) continue;
          P.add(n);
        }
      }
    }
  }
  const out = [];
  for (const n of P) {
    const p = art.parts[n];
    if (!p || !partOk(art, n)) continue;
    if ((p.hideWhen || []).some(k => drawn.has(k))) continue;
    out.push(n);
  }
  let keep = out.filter(n => (art.parts[n].needs || []).every(m => out.includes(m)));
  if (keep.includes(LOWER) && !keep.includes(UNDERWEAR)) keep = keep.filter(n => n !== LOWER);
  const order = Array.isArray(art.order) ? art.order : [];
  const rank = (n) => { const i = order.indexOf(n); return i < 0 ? 1e6 + (art.parts[n].z || 0) * 1e3 : i; };
  keep.sort((a, b) => rank(a) - rank(b) || (art.parts[a].z || 0) - (art.parts[b].z || 0) || (a < b ? -1 : 1));
  face.sort((a, b) => usualRank(a) - usualRank(b));
  return { parts: keep, face, drop: floorDrop(art, keep), key: keep.join(',') + '|' + face.join(',') };
}

// how far down the figure is drawn so his feet stay on the floor line (see drawState)
export function floorDrop(art, parts) {
  const F = art && art.floor;
  if (!F || !F.parts || !Number.isFinite(F.y)) return 0;
  const b = (parts || []).filter(n => Number.isFinite(F.parts[n])).map(n => F.parts[n]);
  return b.length ? Math.max(0, F.y - Math.max(...b)) : 0;
}

// the art has face pieces and no body parts (rig.js art() when the body atlases did not load): the one picture, and
// the face pieces he has in
function faceOnly(state, art, hold) {
  const st = state && state.worn ? state : initial();
  const face = Object.keys(art.items).filter(id => art.items[id].face && art.face && art.face[id] &&
    (!itemOf(id) || (hold && usualSet.has(id)) || isWorn(st, id) || !revealsOf(art, id).every(k => underOk(art, k)) || !revealsOf(art, id).length));
  face.sort((a, b) => usualRank(a) - usualRank(b));
  return { parts: null, face, drop: 0, key: '|' + face.join(',') };
}

// one change made at once (tests, and the server's check of a posted state): a new state
export function withChange(state, { op, id, side = null }) {
  const st = clone(state);
  const it = itemOf(id);
  if (!it) return st;
  for (const s of isSided(it.zone) ? (side ? [side] : SIDES) : [null]) applyChange(st.worn, { op, id, side: s });
  return st;
}

// a kept state as this art can show it (his page's load; serve.py look_normalize on a papers restore): a piece of his
// usual that is off where the art under it isn't there goes back on; something not of his usual that is on with no art
// of it comes off; an option the art can't draw goes back to his usual; an act with a step the art can't do ends.
// hold (somebody under 18 at the phone): his usual goes back on. { state, changed }
export function normalize(state, art, hold = false) {
  let st = clone(state && state.worn ? state : initial());
  let changed = false;
  for (const id of Object.keys(W.items)) {
    for (const side of sidesOf(id)) {
      const on = isWorn(st, id, side);
      if (!on && usualSet.has(id) && (hold || !removable(id, art, side))) { st = withChange(st, { op: 'on', id, side }); changed = true; }
      else if (on && !usualSet.has(id) && !wearable(id, art, side)) { st = withChange(st, { op: 'off', id, side }); changed = true; }
    }
  }
  const opts = clone(st.opts || {});
  for (const [id, o] of Object.entries(opts)) {
    for (const [k, v] of Object.entries(o || {})) {
      if (optOk(art, id, k, v) && !(hold && !(W.usualOpts[id] && W.usualOpts[id][k] === v))) continue;
      const u = W.usualOpts[id] && W.usualOpts[id][k];
      if (u === undefined) delete o[k]; else o[k] = u;
      changed = true;
    }
    if (!Object.keys(o || {}).length) delete opts[id];
  }
  st.opts = opts;
  const d = st.doing;
  if (d && Array.isArray(d.steps) && d.steps.slice(d.i || 0).some(x => (x.op === 'off' ? (!removable(x.id, art, x.side) || (hold && usualSet.has(x.id))) : !wearable(x.id, art, x.side)))) {
    st.doing = null; changed = true;
  }
  return { state: st, changed };
}

// --- the words -----------------------------------------------------------------------------------------------------
const shortOf = (id) => (W.items[id].words || [id])[0];
// one side of a pair, short: "right glove", "left boot"
const sideShort = (id, side) => `${SIDE_WORD[side]} ${(W.items[id].one || shortOf(id)).replace(/^(black|combat|fingerless)\s+/, '')}`;
const nameOne = (id, side) => { const it = W.items[id]; return side ? `your ${SIDE_WORD[side]} ${it.one || it.name}` : it.name; };
// an item on both sides reads as the pair; on one side, which one
function pieces(st, ids) {
  const out = [];
  for (const id of ids) {
    const it = W.items[id];
    if (isSided(it.zone)) {
      const sides = SIDES.filter(s => isWorn(st, id, s));
      if (sides.length === 2) out.push(it.name); else if (sides.length === 1) out.push(nameOne(id, sides[0]));
    } else if (isWorn(st, id)) out.push(it.name);
  }
  return out;
}

export function stepWords(step) {
  const it = itemOf(step && step.id);
  if (!it) return '';
  const w = (it.doing || [])[step.op === 'off' ? 0 : 1] || `${step.op === 'off' ? 'taking off' : 'putting on'} your ${it.name}`;
  return w.replace('$side', step.side ? SIDE_WORD[step.side] : '').replace(/\s+/g, ' ').trim();
}

// "On" list: neck, torso, legs, feet, hands, then the piercings as one phrase
export function onList(state) {
  const st = state && state.worn ? state : initial();
  const L = [];
  const z = (zone) => {
    const all = new Set();
    if (isSided(zone)) for (const s of SIDES) for (const id of listAt(st.worn, zone, s)) all.add(id);
    else for (const id of listAt(st.worn, zone, null)) all.add(id);
    return sortIds([...all]).filter(id => !W.items[id].piercing);
  };
  for (const id of z('neck')) L.push(W.items[id].name);
  const torso = z('torso');
  if (torso.length) L.push(torso.slice().reverse().map(id => W.items[id].name).join(', over a '));
  for (const id of z('legs').slice().reverse()) {
    let n = W.items[id].name;
    if (id === 'jeans_ripped') n += (st.opts && st.opts.jeans_ripped && st.opts.jeans_ripped.fly === 'open') ? ', fly open' : ', zipped';
    L.push(n);
  }
  const feet = z('feet');
  const both = (id) => SIDES.every(s => isWorn(st, id, s));
  if (feet.includes('socks_black') && feet.includes('boots_combat') && both('socks_black') && both('boots_combat')) L.push('black socks under the combat boots');
  else L.push(...pieces(st, feet));
  L.push(...pieces(st, z('hands')));
  L.push(...pieces(st, z('nails')));
  const pier = Object.keys(W.items).filter(id => W.items[id].piercing && usualSet.has(id));
  const inn = pier.filter(id => isWorn(st, id));
  if (inn.length === pier.length) L.push('all your piercings in');
  else if (inn.length) L.push('the rest of your piercings in');
  return L;
}

export function offList(state) {
  const st = state && state.worn ? state : initial();
  const out = [];
  for (const id of W.usual) {
    const it = W.items[id];
    if (isSided(it.zone)) {
      const off = SIDES.filter(s => !isWorn(st, id, s));
      if (off.length === 2) out.push(`your ${it.name}`); else if (off.length === 1) out.push(nameOne(id, off[0]));
    } else if (!isWorn(st, id)) out.push(it.offName || `your ${it.name.replace(/^the /, '')}`);
  }
  return out;
}

// the ON YOU block in RIGHT NOW (only once his look state exists)
export function onYouText(state, { hold = false, art = null } = {}) {
  const st = state && state.worn ? state : initial();
  const L = ["ON YOU (now; §2 is your usual, this is what you've got on today)"];
  const on = onList(st), off = offList(st);
  L.push(`- On: ${on.length ? on.join('; ') : 'nothing'}.`);
  if (off.length) L.push(`- Off: ${off.join('; ')}.`);
  const d = st.doing;
  if (d && d.steps && d.steps[d.i]) L.push(`- Underway: ${stepWords(d.steps[d.i])} (${d.i} of ${d.steps.length} done).`);
  if (hold && art && off.length) L.push("- On the screen: your usual clothes, while somebody under 18 is at the phone.");
  else if (!hold) {
    // what the screen draws of you right now, where that isn't what you have on (the art can't show a change)
    const shown = onList(shownState(st, art, false));
    if (shown.join('|') !== on.join('|')) L.push(`- On the screen: ${shown.length ? shown.join('; ') : 'nothing'}.`);
  }
  return L.join('\n');
}

export function mirrorClause(state) {
  const on = onList(state);
  return on.length ? `you've got on ${on.join(', ')}` : '';
}

// the changes of one act, said short: "boots off, socks off, boots back on"
export function changesWords(done) {
  const parts = (done || []).map(k => { const [op, id, side] = String(k).split(':'); return { op, id, side: side || null }; })
    .filter(x => itemOf(x.id));
  const out = [];
  for (let i = 0; i < parts.length; i++) {
    const a = parts[i], b = parts[i + 1];
    const it = W.items[a.id];
    if (a.side && b && b.id === a.id && b.op === a.op && b.side && b.side !== a.side) {
      out.push(`${shortOf(a.id)} ${a.op === 'off' ? 'off' : 'back on'}`); i++; continue;
    }
    const nm = a.side ? sideShort(a.id, a.side) : shortOf(a.id);
    out.push(`${nm} ${a.op === 'off' ? (it.piercing ? 'out' : 'off') : (it.piercing ? 'back in' : 'back on')}`);
  }
  return out.join(', ');
}

export function logLine(entry) {
  if (!entry) return '';
  const w = changesWords(entry.done) || 'nothing changed';
  return entry.end === 'done' ? w : entry.end === 'gap' ? `${w} (went dark partway)` : `${w} (stopped partway)`;
}

// the verb line in WHAT YOUR HANDS CAN DO: only what can come off or go back on right now; no line when nothing can
export function dressLine(state, art, hold = false) {
  if (!art) return '';
  const st = state && state.worn ? state : initial();
  const offs = [], ons = [];
  // a pair with only one side that can change is said by that side ("right glove")
  const say = (id, sides, all) => (sides.length === all.length ? [shortOf(id)] : sides.map(s => sideShort(id, s)));
  // in the order it'd go: by zone, outer before inner coming off (boots, then socks), inner before outer going on
  const zi = (id) => W.zones.indexOf(W.items[id].zone), ids = Object.keys(W.items);
  const order = (dir) => ids.slice().sort((a, b) => zi(a) - zi(b) || dir * (W.items[a].level - W.items[b].level) || ids.indexOf(a) - ids.indexOf(b));
  const offWords = [];
  for (const id of order(-1)) {
    const it = W.items[id], all = isSided(it.zone) ? SIDES : [null];
    const o = all.filter(side => isWorn(st, id, side) && !(hold && usualSet.has(id)) && removable(id, art, side));
    if (o.length) { const w = say(id, o, all); offs.push(...w); offWords.push(...w.map(x => [x, id])); }
  }
  for (const id of order(1)) {
    const it = W.items[id], all = isSided(it.zone) ? SIDES : [null];
    const n = all.filter(side => !isWorn(st, id, side) && wearable(id, art, side) && (usualSet.has(id) || removableUnder(id, art)));
    if (n.length) ons.push(...say(id, n, all));
  }
  if (!offs.length && !ons.length) return '';
  // the example is two that can come off now, one after the other, as written
  let ex = `dress: on ${ons[0]}`;
  if (offs.length) {
    const firstTwo = [];
    for (const [w] of offWords) {
      const line = [...firstTwo, w].map(x => `off ${x}`).join(', ');
      const p = plan(st, line, { art, hold });
      if (!p.blocked.length && !p.held.length && p.steps.length > 0) firstTwo.push(w);
      if (firstTwo.length === 2) break;
    }
    ex = `dress: ${(firstTwo.length ? firstTwo : [offs[0]]).map(w => `off ${w}`).join(', ')}`;
  }
  return `- dress: off ITEM, on ITEM, ... in the order you'd do it ("${ex}").`
    + (offs.length ? ` What comes off now: ${offs.join(', ')}.` : '')
    + (ons.length ? ` What goes on: ${ons.join(', ')}.` : '')
    + ' dress: stop ... leave it where it is';
}
// a change held up by something on over it: he notices only when that something can come off itself ("Your boots are
// still on over your socks."); when it can't, the change just doesn't happen
export function blockedLine(blocked, art) {
  const out = [], seen = new Set();
  const word = (id) => shortOf(id), be = (w) => (/s$/.test(w) ? 'are' : 'is');
  for (const b of blocked || []) {
    const by = [...new Set((b.by || []).map(x => x.id))];
    if (!by.length || !(b.by || []).every(x => removable(x.id, art, x.side))) continue;
    const k = `${b.op}:${by.join(',')}>${b.id}`;
    if (seen.has(k)) continue;
    seen.add(k);
    const w = by.map(word), top = w.length > 1 ? w.join(' and ') : w[0], verb = w.length > 1 ? 'are' : be(w[0]);
    out.push(b.op === 'on' ? `your ${top} ${verb} still on; your ${word(b.id)} go${/s$/.test(word(b.id)) ? '' : 'es'} under ${w.length > 1 || /s$/.test(w[0]) ? 'them' : 'it'}`
      : `your ${top} ${verb} still on over your ${word(b.id)}`);
  }
  if (!out.length) return '';
  const t = out.join('; ');
  return `[${t.charAt(0).toUpperCase()}${t.slice(1)}.]`;
}

// what the screen shows of his things: his state, with what is drawn anyway put back (his usual under the minor hold;
// everything of his usual when the body draws one picture; an item whose art under it isn't there)
export function shownState(state, art, hold = false) {
  const st = state && state.worn ? state : initial();
  let out = st;
  for (const id of W.usual) {
    for (const side of sidesOf(id)) {
      if (isWorn(out, id, side)) continue;
      // drawn anyway: under the minor hold, with no art, or where this art can't show it off (no art of it, or the art
      // under it isn't there: the body draws one picture, or the layered picture failed and the one picture is drawn)
      if (hold || !art || !art.items || !removable(id, art, side)) out = withChange(out, { op: 'on', id, side });
    }
  }
  // an option the art can't draw shows as his usual (the fly zipped)
  for (const [id, o] of Object.entries(out.opts || {})) {
    for (const [k, v] of Object.entries(o || {})) {
      const u = W.usualOpts[id] && W.usualOpts[id][k];
      if (u !== undefined && v !== u && (hold || !optOk(art, id, k, v))) { if (out === st) out = clone(st); out.opts[id][k] = u; }
    }
  }
  return out;
}

// the art lets something of his come off and go back on (a feature of the body that has this art)
export function changeable(art) {
  if (!art || !art.items) return false;
  return Object.keys(art.items).some(id => itemOf(id) && sidesOf(id).some(s => removable(id, art, s)));
}

// one body feature per piece the art lets come off (MIRROR DUTY reads features(): a piece whose art under it passes
// later is new in his body, and he looks once): [{ id: 'off:choker_plain', label: 'your choker comes off' }]
export function offFeatures(art) {
  if (!art || !art.items) return [];
  const out = [];
  for (const id of Object.keys(W.items)) {
    if (!art.items[id]) continue;
    const all = sidesOf(id), sides = all.filter(s => removable(id, art, s));
    if (!sides.length) continue;
    if (sides.length === all.length) { const w = shortOf(id); out.push({ id: `off:${id}`, label: `your ${w} ${/s$/.test(w) ? 'come' : 'comes'} off` }); }
    else for (const s of sides) out.push({ id: `off:${id}:${s}`, label: `your ${sideShort(id, s)} comes off` });
  }
  return out;
}

// an item that isn't part of his usual goes on only where the art for it is there
const removableUnder = (id, art) => wearable(id, art);

// what his dress hand can really do, for what he says he's about to do (the LOOK honesty key): change = clothes on his
// torso or legs can come off or go on ("get changed", "get undressed"); on = something he wears that is off can go
// back on ("get dressed", "put clothes on"). From his state and art now, and the steps he has underway or reached for
// this turn. hold (somebody under 18 at the phone): nothing of his usual comes off, so nothing of it counts.
const CLOTHES_ZONES = ['torso', 'legs'];
export function dressCan(state, art, { hold = false, steps = [], now = true } = {}) {
  const st = state && state.worn ? state : initial();
  const out = { change: false, on: false };
  const note = (op, id) => {
    const it = itemOf(id);
    if (!it) return;
    if (op === 'off' && hold && usualSet.has(id)) return;
    if (CLOTHES_ZONES.includes(it.zone)) out.change = true;
    if (op === 'on' && !it.piercing) out.on = true;
  };
  for (const x of steps || []) if (x) note(x.op, x.id);
  if (now && art) {
    for (const id of Object.keys(W.items)) {
      for (const side of sidesOf(id)) {
        const w = isWorn(st, id, side);
        if (w && removable(id, art, side)) note('off', id);
        else if (!w && wearable(id, art, side) && (usualSet.has(id) || removableUnder(id, art))) note('on', id);
      }
    }
  }
  return out;
}

// the RIGHT NOW cache key part and the panel's summary
export function lookKey(state) {
  const st = state && state.worn ? state : null;
  if (!st) return '';
  const d = st.doing;
  return JSON.stringify([st.worn, st.opts, d ? [d.i, d.steps.length] : null]);
}

// the minor hold as the house gives it (serve.py look_post): a write from `base` (what the server has) to `next` that
// takes off any piece of his usual, or changes an option (the fly), while somebody under 18 is at the phone. The page
// checks its own writes with this before they go, so its own minor flag holds them even before the server has it.
const onPairs = (st) => {
  const out = new Set();
  const worn = (st && st.worn) || {};
  for (const z of Object.keys(worn)) {
    const v = worn[z];
    if (Array.isArray(v)) for (const id of v) out.add(`${id}|`);
    else if (v && typeof v === 'object') for (const s of SIDES) for (const id of v[s] || []) out.add(`${id}|${s}`);
  }
  return out;
};
const sameJson = (a, b) => {
  if (a === b) return true;
  if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b)) return false;
  const ka = Object.keys(a).sort(), kb = Object.keys(b).sort();
  return ka.length === kb.length && ka.every((k, i) => k === kb[i] && sameJson(a[k], b[k]));
};
export function holdBreak(base, next) {
  const b = base && base.worn ? base : initial();
  const now = onPairs(next);
  for (const k of onPairs(b)) if (!now.has(k) && usualSet.has(k.split('|')[0])) return true;
  return !sameJson((b.opts || {}), ((next && next.opts) || {}));
}

// (V12, M15) what he has on now in his own words, for a bare "cute top" about his own clothes (js/self.js claimAllowed
// `kit`): every piece on, on either side, by its name, the words he'd call it and its group ("shirt", "top", "boots",
// "shoes"); what is off isn't in it
export function kitOf(state) {
  const st = state && state.worn ? state : initial();
  const out = new Set();
  for (const id of Object.keys(W.items)) {
    if (!isWorn(st, id)) continue;
    const it = W.items[id];
    for (const w of [it.name, ...(it.words || []), ...(it.group || [])]) out.add(w);
  }
  return [...out].join(', ');
}
