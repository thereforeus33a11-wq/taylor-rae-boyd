// His limits governor (ARTICULATION_SPEC §3). Every source of movement only proposes targets; this module turns a
// proposal into the frame's values, and its output buffer is the only one the renderer reads. Every frame, for every
// channel: the value is inside its range, the combined limits hold, the change is no faster than the channel's speed
// cap, and no NaN, infinity or missing value gets through.
//
// It reads the table in js/rig2/limits.json (passed in as a plain object, so it runs the same in node and in the
// browser), and keeps no clock and no randomness of its own: time only moves by the dt it is given. The table is never
// written: habit can change how likely or strong a move is, never how far he can move. The governor works from its own
// copy of the table and keeps its values in a private array: the buffer it hands out is a copy, and a write into it is
// undone (and logged) before the next frame starts.
//
// One frame (§3.3): sanitise -> gate (Comfort unless EFFORT) -> project the target into the legal set (fixed order,
// twice through, and a few more passes only while a limit still fails) -> speed step per channel -> keep each linked
// group legal (one shared fraction; where a curved limit makes the straight path leave the legal set, the path is bent
// back onto the limit through its own yielders; then halving; then each member alone as far as it can) -> write. Each
// clamp is logged with its reason in a fixed-size ring.
//
// After a range narrows (clothes, a drawing cap, the active cap when an outside force lets go), a value left outside
// its new range takes its own full-speed step inward every frame, not the group's shared fraction, so it is outside
// only for the time its speed cap needs. When even that step would break one of the group's limits, it is held for
// that frame and the hold is logged against the channel.
//
// Forward-only channels (§12.13; AGING_SPEC §6.1): an aging amount only ever grows. Such a channel is marked
// `forwardOnly` in group `aging`, with vDown 0 and vUp > 0. The governor refuses any decrease of it, at the gate, in the
// projection, in the speed step and at every reset after the first start, and logs each refusal as 'forward only'. In
// the group step it moves by its own capped step, so a slow aging catch-up never sets the pace for the face or body.
//
// R0b (body life, BODY_LIFE_SPEC §5, §2.8, §2.15): the table's `bodyLife.channels` (sweat, flush, goosebumps, nipples,
// his genital state, skin warmth, tension, shiver, tremor, body condition) join only when asked, createGovernor(table,
// { bodyLife: true }), after R0's channels, so R0's indices never move. Rows marked minor 'rest' cannot rise while their
// flag byte carries MINOR (their drivers bring them to rest; the governor refuses any rise and logs it as 'minor'). The collision checks may shorten
// their stop distance by softDepth(region, at), injected as an option (the physics lane's flesh): each check gets its
// own copy as a third argument, 0 for a region not in its `soft` list and otherwise kept finite and inside [0, the
// region's dentCapMm]. Without the option it is 0 everywhere, and every frame is exactly what R0 gave.

export const FLAG = Object.freeze({ EFFORT: 1, DELIBERATE: 2, SPEECH: 4, SHOUT: 8, PASSIVE: 16, MINOR: 32 });

export const REASONS = Object.freeze(['sanitize', 'range', 'comfort', 'active cap', 'drawing cap', 'narrowed range', 'constraint',
  'unsolved target', 'shared fraction', 'check', 'hold', 'speed', 'start', 'forward only', 'bent path', 'output overwritten', 'minor']);
const R_SAN = 0, R_RANGE = 1, R_COMFORT = 2, R_ACTIVE = 3, R_DRAWING = 4, R_NARROW = 5, R_CONS = 6, R_UNSOLVED = 7, R_SHARED = 8,
  R_CHECK = 9, R_HOLD = 10, R_SPEED = 11, R_START = 12, R_FORWARD = 13, R_BENT = 14, R_WRITTEN = 15, R_MINOR = 16;

const DT_CAP = 0.1; // seconds: real elapsed time, capped (§3.3)
const HALVINGS = 6; // the shared fraction is halved at most this many times (§3.3 step 5)
const BISECT = 52;
const MEMBER_HALVINGS = 8; // step 5's last resort: how finely one member's own step is halved to find its legal part
const REFINE = 12; // a curved 'project' limit: at most this many re-aims toward the nearest legal point
const PASSES = 8; // step 3: twice through always, then more passes (up to this many in all) only while a limit is still broken

// ------------------------------------------------------------------------------------------------ compiling the table

// Turn the JSON table into flat arrays and small node objects, once. Nothing here runs per frame.
export function compileLimits(table, { mode = '2d', bodyLife = false } = {}) {
  if (!table || !Array.isArray(table.channels)) throw new Error('limits: no channel list');
  // R0b: the body-life rows join after R0's channels only when asked, so R0's indices and frames never change
  if (bodyLife && !(table.bodyLife && Array.isArray(table.bodyLife.channels))) throw new Error('limits: this table has no body-life rows');
  const chans = bodyLife ? table.channels.concat(table.bodyLife.channels) : table.channels;
  const N = chans.length;
  const ids = chans.map((c) => c.id);
  const index = new Map(ids.map((id, i) => [id, i]));
  if (index.size !== N) throw new Error('limits: two channels share an id');
  const f64 = () => new Float64Array(N);
  const min = f64(), max = f64(), maxActive = f64(), min2d = f64(), max2d = f64(), cLo = f64(), cHi = f64(), vUp = f64(), vDown = f64(),
    rest = f64(), art = f64();
  const fwd = new Uint8Array(N); // 1 = forward only: this channel never moves down (§12.13)
  const minorRest = new Uint8Array(N); // 1 = held at rest and cannot rise under the MINOR flag (BODY_LIFE §1.5)
  chans.forEach((c, i) => {
    min[i] = c.min; max[i] = c.max;
    maxActive[i] = c.maxActive ?? c.max;
    min2d[i] = mode === '2d' && c.min2d !== undefined ? c.min2d : -Infinity;
    max2d[i] = mode === '2d' && c.max2d !== undefined ? c.max2d : Infinity;
    cLo[i] = c.comfort ? c.comfort[0] : c.min; cHi[i] = c.comfort ? c.comfort[1] : c.max;
    vUp[i] = c.vUp; vDown[i] = c.vDown; rest[i] = c.rest; art[i] = c.art;
    for (const [k, v] of Object.entries({ min: c.min, max: c.max, vUp: c.vUp, vDown: c.vDown, rest: c.rest, art: c.art })) {
      if (typeof v !== 'number' || !Number.isFinite(v)) throw new Error(`limits: ${c.id}.${k} is not a number`);
    }
    if (c.forwardOnly !== undefined && typeof c.forwardOnly !== 'boolean') throw new Error(`limits: ${c.id}.forwardOnly is not true or false`);
    if (c.forwardOnly) {
      // an aging amount: it only grows, so it has no speed down at all (vDown 0) and a real speed up. Nothing that is a
      // pose limit may hold it below its range: no Comfort band, no active cap, no drawing cap. Aging is a body change,
      // not a habit or a pose (§12.14).
      if (c.group !== 'aging') throw new Error(`limits: ${c.id} is forward only but not in the aging group`);
      if (!(c.vUp > 0) || c.vDown !== 0) throw new Error(`limits: ${c.id} is forward only: it needs vUp > 0 and vDown 0`);
      if (c.maxActive !== undefined || c.min2d !== undefined || c.max2d !== undefined) throw new Error(`limits: ${c.id} is forward only: no active or drawing cap`);
      if (c.comfort && (c.comfort[0] !== c.min || c.comfort[1] !== c.max)) throw new Error(`limits: ${c.id} is forward only: Comfort must be its whole range`);
      fwd[i] = 1;
    } else {
      if (c.group === 'aging') throw new Error(`limits: ${c.id} is in the aging group but not marked forward only`);
      if (!(c.vUp > 0 && c.vDown > 0)) throw new Error(`limits: ${c.id} has no speed cap`);
    }
    if (c.minor !== undefined) {
      // held at rest under MINOR: its rest must be the bottom of its range, so "at rest" and "cannot rise" agree
      if (c.minor !== 'rest') throw new Error(`limits: ${c.id}.minor must be 'rest'`);
      if (c.rest !== c.min) throw new Error(`limits: ${c.id} is held at rest under MINOR, so its rest must be its minimum`);
      minorRest[i] = 1;
    }
  });

  // derived quantities: each is a slot after the channels in one scratch vector
  const derived = table.derived || [];
  const slotOf = new Map(index);
  derived.forEach((d, j) => {
    if (slotOf.has(d.id)) throw new Error(`limits: derived ${d.id} reuses a name`);
    slotOf.set(d.id, N + j);
  });
  const slot = (name, where) => {
    const s = slotOf.get(name);
    if (s === undefined) throw new Error(`limits: ${where} names ${name}, which is not in the table`);
    return s;
  };
  const nodes = derived.map((d, j) => {
    const n = { id: d.id, slot: N + j, op: d.op, c: d.c || 0, k: d.k ?? 1, at: d.at ?? 0, a: -1, b: -1, t: -1, srcs: null, ks: null };
    if (d.op === 'linear') {
      const e = Object.entries(d.terms || {});
      n.srcs = Int32Array.from(e.map(([name]) => slot(name, d.id)));
      n.ks = Float64Array.from(e.map(([, k]) => k));
    } else if (d.op === 'sinDeg' || d.op === 'hinge') {
      n.a = slot(d.of, d.id);
    } else if (d.op === 'max' || d.op === 'min' || d.op === 'orProd' || d.op === 'norm') {
      n.srcs = Int32Array.from(d.of.map((name) => slot(name, d.id)));
    } else if (d.op === 'lerp') {
      n.a = slot(d.a, d.id); n.b = slot(d.b, d.id); n.t = slot(d.t, d.id);
    } else throw new Error(`limits: derived ${d.id} has an unknown op ${d.op}`);
    return n;
  });
  const nodeAt = (s) => (s >= N ? nodes[s - N] : null);
  const inputsOf = (n) => {
    const out = [];
    if (n.srcs) out.push(...n.srcs);
    for (const s of [n.a, n.b, n.t]) if (s >= 0) out.push(s);
    return out;
  };
  // the nodes a slot needs, in an order where each comes after its inputs, and the channels under them
  const chainOf = (s0) => {
    const seen = new Set(), order = [], chs = new Set();
    const visit = (s, depth) => {
      if (depth > 64) throw new Error('limits: derived quantities loop');
      if (s < N) { chs.add(s); return; }
      if (seen.has(s)) return;
      seen.add(s);
      const n = nodeAt(s);
      for (const i of inputsOf(n)) visit(i, depth + 1);
      order.push(n);
    };
    visit(s0, 0);
    return { order, chs: [...chs].sort((x, y) => x - y) };
  };

  const flags = (table.meta && table.meta.flags) || FLAG;
  const mask = (names) => (names || []).reduce((m, nm) => m | (flags[nm] ?? FLAG[nm] ?? 0), 0);
  const constraints = (table.constraints || []).map((c, k) => {
    const of = slot(c.of, c.id);
    const { order, chs } = chainOf(of);
    const yIdx = Int32Array.from((c.yield || []).map((y) => {
      const i = index.get(y.ch);
      if (i === undefined) throw new Error(`limits: constraint ${c.id} yields ${y.ch}, which is not a channel`);
      return i;
    }));
    if (!yIdx.length) throw new Error(`limits: constraint ${c.id} names no channel that yields`);
    const yDir = Int8Array.from((c.yield || []).map((y) => y.dir || 0));
    const deps = [...new Set([...chs, ...yIdx])].sort((x, y) => x - y);
    return {
      k, id: c.id, kind: c.kind, why: c.why || c.id, of, lo: c.lo ?? -Infinity, hi: c.hi ?? Infinity,
      method: c.method || 'project', yIdx, yDir, chain: order, deps: Int32Array.from(deps),
      anyMask: mask(c.when && c.when.any), noneMask: mask(c.when && c.when.none), drawing: !!c.drawing,
      mode: c.mode || 'both',
    };
  }).filter((c) => c.mode === 'both' || c.mode === mode);

  // R0b: the soft regions (BODY_LIFE §2.2) and the deepest dent a collision check may allow in each
  const softCap = new Map((table.softRegions || []).map((r) => [r.id, r.dentCapMm]));
  for (const [id, cap] of softCap) if (!(typeof cap === 'number' && cap >= 0 && Number.isFinite(cap))) throw new Error(`limits: soft region ${id} has no dent cap`);
  const checks = (table.checks || []).map((c, k) => {
    const softRegions = (c.soft && c.soft.regions) || [];
    for (const r of softRegions) if (!softCap.has(r)) throw new Error(`limits: check ${c.id} sinks into ${r}, which is not a soft region`);
    return {
      k, id: c.id, why: c.why || c.id, chans: Int32Array.from(c.channels.map((id) => slot(id, c.id)).filter((s) => s < N)), fn: null,
      softRegions, soft: null,
    };
  });

  // groups: every set of channels linked through any constraint or check (union-find)
  const parent = Int32Array.from({ length: N }, (_, i) => i);
  const find = (i) => { while (parent[i] !== i) { parent[i] = parent[parent[i]]; i = parent[i]; } return i; };
  const join = (list) => { for (let q = 1; q < list.length; q++) { const a = find(list[0]), b = find(list[q]); if (a !== b) parent[b] = a; } };
  for (const c of constraints) join(c.deps);
  for (const c of checks) join(c.chans);
  const byRoot = new Map();
  for (const c of constraints) for (const i of c.deps) byRoot.set(find(i), true);
  for (const c of checks) for (const i of c.chans) byRoot.set(find(i), true);
  const groups = [];
  const groupOf = new Int32Array(N).fill(-1);
  for (const root of byRoot.keys()) {
    const members = [];
    for (let i = 0; i < N; i++) if (find(i) === root) members.push(i);
    const g = { members: Int32Array.from(members), cons: [], checks: [], hasForward: members.some((i) => fwd[i] === 1) };
    for (const i of members) groupOf[i] = groups.length;
    groups.push(g);
  }
  for (const c of constraints) groups[groupOf[c.deps[0]]].cons.push(c);
  for (const c of checks) if (c.chans.length) groups[groupOf[c.chans[0]]].checks.push(c);

  // the per-level split (§2.15): each whole neck or trunk channel is shared between its two bones in proportion to their
  // caps on that side, so each bone reaches its own cap exactly when the whole channel reaches its cap, and never passes it
  const levels = (table.levels || []).map((lv) => {
    const ch = index.get(lv.channel);
    if (ch === undefined) throw new Error(`limits: level split names ${lv.channel}, which is not a channel`);
    if (lv.rule !== 'proportional') throw new Error(`limits: level split ${lv.channel} has an unknown rule ${lv.rule}`);
    const pos = lv.pos, neg = lv.neg;
    if (!(lv.bones.length === 2 && pos.length === 2 && neg.length === 2)) throw new Error(`limits: level split ${lv.channel} needs two bones`);
    const pSum = pos[0] + pos[1], nSum = neg[0] + neg[1];
    if (!(pSum > 0 && nSum > 0)) throw new Error(`limits: level split ${lv.channel} has no caps`);
    return { ch, channel: lv.channel, bones: lv.bones, pos, neg, pShare: [pos[0] / pSum, pos[1] / pSum], nShare: [neg[0] / nSum, neg[1] / nSum] };
  });
  const levelIds = levels.flatMap((lv) => lv.bones.map((b) => `${b}:${lv.channel}`));

  return { N, ids, index, chans, min, max, maxActive, min2d, max2d, cLo, cHi, vUp, vDown, rest, art, fwd, nodes, slotOf, constraints, checks,
    groups, groupOf, levels, levelIds, mode, table, bodyLife: !!bodyLife, minorRest, softCap };
}

// ------------------------------------------------------------------------------------------------ evaluating

function evalNode(n, V) {
  switch (n.op) {
    case 'linear': {
      let s = n.c;
      const src = n.srcs, ks = n.ks;
      for (let q = 0; q < src.length; q++) s += ks[q] * V[src[q]];
      V[n.slot] = s; return;
    }
    case 'sinDeg': V[n.slot] = n.k * Math.sin((V[n.a] * Math.PI) / 180); return;
    case 'hinge': V[n.slot] = n.k * Math.max(0, V[n.a] - n.at); return;
    case 'max': {
      let m = -Infinity;
      for (let q = 0; q < n.srcs.length; q++) if (V[n.srcs[q]] > m) m = V[n.srcs[q]];
      V[n.slot] = m; return;
    }
    case 'min': {
      let m = Infinity;
      for (let q = 0; q < n.srcs.length; q++) if (V[n.srcs[q]] < m) m = V[n.srcs[q]];
      V[n.slot] = m; return;
    }
    case 'orProd': {
      let p = 1;
      for (let q = 0; q < n.srcs.length; q++) p *= 1 - V[n.srcs[q]];
      V[n.slot] = 1 - p; return;
    }
    case 'norm': {
      let s = 0;
      for (let q = 0; q < n.srcs.length; q++) s += V[n.srcs[q]] * V[n.srcs[q]];
      V[n.slot] = Math.sqrt(s); return;
    }
    case 'lerp': V[n.slot] = V[n.a] + (V[n.b] - V[n.a]) * V[n.t]; return;
    default: throw new Error(`limits: unknown op ${n.op}`);
  }
}

// how far inside its bounds a constraint is (negative = broken), at the channel values in V[0..N)
function marginOf(c, V) {
  const ch = c.chain;
  for (let q = 0; q < ch.length; q++) evalNode(ch[q], V);
  const v = V[c.of];
  return Math.min(v - c.lo, c.hi - v);
}

function valueOf(c, V) {
  const ch = c.chain;
  for (let q = 0; q < ch.length; q++) evalNode(ch[q], V);
  return V[c.of];
}

// each bone's share of the whole neck and trunk channels (degrees, signed as the channel), into out in the order of
// compiled.levelIds. The skeleton (R2) poses head/neckLow and lumbar/chest from this, never by its own split.
export function levelAngles(compiled, values, out) {
  const lv = compiled.levels;
  const o = out || new Float64Array(2 * lv.length);
  for (let q = 0; q < lv.length; q++) {
    const L = lv[q], v = values[L.ch], share = v >= 0 ? L.pShare : L.nShare;
    o[2 * q] = v * share[0]; o[2 * q + 1] = v * share[1];
  }
  return o;
}

// ------------------------------------------------------------------------------------------------ the governor

export function createGovernor(tableIn, opts = {}) {
  // the governor works from its own copy of the table and its own compiled arrays, so nothing the caller still holds
  // (the table object, or api.compiled) can change a range, a speed cap or a limit after it starts
  if (!tableIn || !Array.isArray(tableIn.channels)) throw new Error('limits: no channel list');
  const table = structuredClone(tableIn);
  const L = compileLimits(table, { mode: opts.mode || '2d', bodyLife: !!opts.bodyLife });
  const { N, min, max, maxActive, min2d, max2d, cLo, cHi, vUp, vDown, fwd, constraints, checks, groups, nodes, minorRest } = L;
  const EPS = (table.meta && table.meta.eps) || 1e-6;
  const debug = !!opts.debug;
  const onClamp = typeof opts.onClamp === 'function' ? opts.onClamp : null;

  // softDepth(region, at): how far the flesh there may give (mm), from the physics lane (BODY_LIFE §2.8). Whatever it
  // returns is made finite and kept inside [0, the region's dent cap], so a bone never passes through a bone; a throw,
  // NaN or a negative value counts as 0. Without the option it is 0 everywhere. Each check gets a copy that answers 0
  // for every region not in its own soft list (a hand on his hip never sinks into his cheek).
  const softFn = typeof opts.softDepth === 'function' ? opts.softDepth : null;
  let softBad = 0;
  const softOf = (region, at) => {
    const cap = L.softCap.get(region);
    if (cap === undefined || !softFn) return 0;
    let v;
    try { v = softFn(region, at); } catch (e) { softBad++; return 0; }
    if (typeof v !== 'number' || !(v >= 0)) { if (v !== 0) softBad++; return 0; }
    if (v > cap) { softBad++; return cap; }
    return v;
  };
  const noSoft = () => 0;
  for (const c of checks) {
    const allowed = new Set(c.softRegions);
    c.soft = softFn && allowed.size ? (region, at) => (allowed.has(region) ? softOf(region, at) : 0) : noSoft;
  }

  const S = N + nodes.length; // scratch vector length: channels, then derived quantities
  // the frame's values. The governor keeps them in its own private array (state) and copies them into the one buffer it
  // hands out (applied) at the end of every frame. Nothing outside can write state: a write into applied is found and
  // undone at the start of the next frame, and logged ('output overwritten'), so the next frame never starts from it.
  const state = new Float64Array(N);
  const applied = new Float64Array(N); // the only buffer the renderer reads; a copy of state, the same object every frame
  const T = new Float64Array(S); // working target
  const W = new Float64Array(S); // scratch for checks
  const X = new Float64Array(S); // candidate
  const lo = new Float64Array(N), hi = new Float64Array(N); // this frame's gate
  const hardLo = new Float64Array(N), hardHi = new Float64Array(N); // range in this mode, with clothes
  const narrowLo = new Float64Array(N).fill(-Infinity), narrowHi = new Float64Array(N).fill(Infinity);
  const narrowWhy = new Array(N).fill('');
  const flagsNow = new Uint8Array(N);
  const step4 = new Float64Array(N); // the per-channel speed step result
  const dir = new Float64Array(N); // the direction a 'project' limit mends along, over its yielding channels
  const gateLo = new Float64Array(N), gateHi = new Float64Array(N); // this frame's gate, kept while step 5 narrows lo/hi
  const outside = new Uint8Array(N); // 1 = the last value is outside this frame's gate (a range narrowed under it)
  const projected = T.subarray(0, N); // this frame's projected target, read-only for tests and tools
  const consLast = new Float64Array(constraints.length); // each constraint's margin at the last applied values
  const consOn = new Uint8Array(constraints.length);
  const consUnsolved = new Uint8Array(constraints.length); // this frame: the limit was still broken after step 3's passes
  const checkLast = new Float64Array(checks.length);
  const lastSan = new Float64Array(N).fill(-Infinity);
  const before = new Float64Array(N);
  const best = new Float64Array(N); // the nearest legal point found so far, while a curved limit is projected
  let time = 0;
  let started = false; // after the first start, a forward-only channel's current value is its floor

  // the log: a fixed ring, so logging never allocates
  const LOGN = Math.max(64, opts.logSize | 0 || 8192);
  const logT = new Float64Array(LOGN), logCh = new Int32Array(LOGN), logWhy = new Uint8Array(LOGN), logCons = new Int32Array(LOGN),
    logFrom = new Float64Array(LOGN), logTo = new Float64Array(LOGN);
  let logHead = 0, logTotal = 0;
  const counts = new Uint32Array(REASONS.length);
  const speedCapped = new Uint32Array(N);
  const note = (ch, why, cons, from, to) => {
    logT[logHead] = time; logCh[logHead] = ch; logWhy[logHead] = why; logCons[logHead] = cons; logFrom[logHead] = from; logTo[logHead] = to;
    logHead = (logHead + 1) % LOGN; logTotal++; counts[why]++;
    if (onClamp) onClamp(ch, why, cons, from, to);
  };

  const worn = new Set();
  const manual = new Map(); // channel -> [lo, hi, why]
  const refreshRanges = () => {
    narrowLo.fill(-Infinity); narrowHi.fill(Infinity); narrowWhy.fill('');
    const cut = (i, a, b, why) => {
      if (a !== null && a !== undefined && a > narrowLo[i]) { narrowLo[i] = a; narrowWhy[i] = why; }
      if (b !== null && b !== undefined && b < narrowHi[i]) { narrowHi[i] = b; narrowWhy[i] = why; }
    };
    for (const name of worn) {
      const item = table.clothes[name];
      for (const [id, [a, b]] of Object.entries(item.ranges)) cut(L.index.get(id), a, b, item.why);
    }
    for (const [i, [a, b, why]] of manual) cut(i, a, b, why);
    for (let i = 0; i < N; i++) {
      hardLo[i] = Math.max(min[i], min2d[i], narrowLo[i]);
      hardHi[i] = Math.min(max[i], max2d[i], narrowHi[i]);
      if (hardLo[i] > hardHi[i]) { const m = Math.min(Math.max(narrowLo[i], min[i]), max[i]); hardLo[i] = m; hardHi[i] = m; }
    }
  };
  refreshRanges();

  // this frame's gate for one channel: the human cap (active cap unless PASSIVE), the 2D drawing cap, clothes, and
  // Comfort unless EFFORT. Returns which bound is the binding one on each side, for the log.
  let whyLo = R_RANGE, whyHi = R_RANGE;
  const gate = (i, f) => {
    let a = min[i], wa = R_RANGE, b = (f & FLAG.PASSIVE) ? max[i] : maxActive[i], wb = b < max[i] ? R_ACTIVE : R_RANGE;
    if (min2d[i] > a) { a = min2d[i]; wa = R_DRAWING; }
    if (max2d[i] < b) { b = max2d[i]; wb = R_DRAWING; }
    if (narrowLo[i] > a) { a = narrowLo[i]; wa = R_NARROW; }
    if (narrowHi[i] < b) { b = narrowHi[i]; wb = R_NARROW; }
    if (!(f & FLAG.EFFORT)) {
      if (cLo[i] > a) { a = cLo[i]; wa = R_COMFORT; }
      if (cHi[i] < b) { b = cHi[i]; wb = R_COMFORT; }
    }
    if (a > b) { a = b = Math.min(Math.max(a, hardLo[i]), hardHi[i]); }
    lo[i] = a; hi[i] = b; whyLo = wa; whyHi = wb;
  };

  // MINOR (BODY_LIFE §1.5): a row marked minor 'rest' cannot rise. This frame's gate tops out where it is now (or lower,
  // if a range is already lower), so it only ever falls, as its driver brings it to rest along its own curve, never
  // faster than its fall cap. If a narrowed range sits above it, MINOR wins and it holds where it is.
  const holdMinor = (i, f) => {
    if (!minorRest[i] || !(f & FLAG.MINOR)) return false;
    const top = Math.min(hi[i], state[i]);
    if (hi[i] > top) hi[i] = top;
    if (lo[i] > top) lo[i] = top;
    return true;
  };

  // a forward-only channel may not go below its current value: raise this frame's gate to it (from the first start on).
  // If the gate's top is below the current value (a range narrowed under it), the value holds: he never gets younger.
  const floorForward = (i) => {
    if (!fwd[i] || !started) return;
    const a = state[i];
    if (lo[i] < a) lo[i] = a;
    if (hi[i] < a) hi[i] = a;
  };

  const active = (c) => {
    if (!c.anyMask && !c.noneMask) return true;
    let or = 0;
    const d = c.deps;
    for (let q = 0; q < d.length; q++) or |= flagsNow[d[q]];
    if (c.anyMask && !(or & c.anyMask)) return false;
    if (or & c.noneMask) return false;
    return true;
  };

  // ---- step 3: move the yielding channels the least distance onto the boundary (in V, inside this frame's gate)
  const project = (c, V) => {
    let m = marginOf(c, V);
    if (m >= 0) return true;
    const ys = c.yIdx;
    if (c.method === 'ordered') {
      for (let q = 0; q < ys.length; q++) {
        const y = ys[q], orig = V[y], ext = c.yDir[q] > 0 ? hi[y] : lo[y];
        V[y] = ext;
        const m1 = marginOf(c, V);
        if (m1 < 0) { if (m1 <= m) V[y] = orig; else m = m1; continue; }
        let bad = orig, good = ext;
        for (let it = 0; it < BISECT; it++) {
          const mid = 0.5 * (bad + good);
          V[y] = mid;
          if (marginOf(c, V) >= 0) good = mid; else bad = mid;
        }
        V[y] = good;
        return true;
      }
      return marginOf(c, V) >= 0;
    }
    if (c.method === 'scale') {
      // scale the yielding channels toward their rest along their own direction, never past this frame's gate (a
      // narrowed range can keep a channel off its rest; then the scaled point stops at the narrowed edge)
      for (let q = 0; q < ys.length; q++) before[ys[q]] = V[ys[q]];
      const at = (s) => { for (let q = 0; q < ys.length; q++) { const y = ys[q]; V[y] = Math.min(hi[y], Math.max(lo[y], L.rest[y] + s * (before[y] - L.rest[y]))); } };
      at(0);
      if (marginOf(c, V) < 0) { for (let q = 0; q < ys.length; q++) V[ys[q]] = before[ys[q]]; return false; }
      let good = 0, bad = 1;
      for (let it = 0; it < BISECT; it++) {
        const mid = 0.5 * (good + bad);
        at(mid);
        if (marginOf(c, V) >= 0) good = mid; else bad = mid;
      }
      at(good);
      return marginOf(c, V) >= 0;
    }
    // 'project': along the gradient over the yielding channels (exact for a linear limit), clamped to the gate
    const v0 = valueOf(c, V);
    const down = v0 > c.hi; // too high: push the value down
    const need = down ? v0 - c.hi : c.lo - v0;
    for (let q = 0; q < ys.length; q++) before[ys[q]] = V[ys[q]];
    const g2 = gradient(c, V, down);
    if (!(g2 > 0)) return false;
    const lam = need / g2;
    if (c.kind !== 'nonlinear') {
      rayAt(ys, V, lam);
      if (marginOf(c, V) >= 0) return true;
      return rayCross(c, V, down, lam);
    }
    // a curved limit (the lids): the straight step along the first gradient is not the nearest legal point. Land on
    // the boundary, then aim again from the original target along the gradient where it landed, keeping each new
    // point only while it is nearer. At the nearest point the gradient there points straight back at the target, so
    // this settles on it: each channel gives way only as far as it must.
    if (!rayCross(c, V, down, lam)) return false;
    for (let it = 0; it < REFINE; it++) {
      let d0 = 0;
      for (let q = 0; q < ys.length; q++) { const y = ys[q]; best[y] = V[y]; d0 += (V[y] - before[y]) ** 2; }
      const g = gradient(c, V, down);
      let d1 = Infinity;
      if (g > 0) {
        // the step from the original target that reaches the tangent of the boundary here
        let lam1 = 0;
        for (let q = 0; q < ys.length; q++) { const y = ys[q]; lam1 += dir[y] * (best[y] - before[y]); }
        lam1 /= g;
        if (lam1 > 0 && rayCross(c, V, down, lam1)) { d1 = 0; for (let q = 0; q < ys.length; q++) { const y = ys[q]; d1 += (V[y] - before[y]) ** 2; } }
      }
      if (!(d1 < d0 - 1e-15)) { for (let q = 0; q < ys.length; q++) V[ys[q]] = best[ys[q]]; break; }
    }
    return marginOf(c, V) >= 0;
  };

  // the direction that mends a 'project' limit at V, over its yielding channels, into dir (its own scratch: step 5
  // projects too, while step4 still holds the speed steps); returns its length squared
  const gradient = (c, V, down) => {
    const ys = c.yIdx, v0 = valueOf(c, V);
    let g2 = 0;
    for (let q = 0; q < ys.length; q++) {
      const y = ys[q], orig = V[y], h = 1e-4 * Math.max(1, max[y] - min[y]);
      V[y] = orig + h;
      const g = (valueOf(c, V) - v0) / h;
      V[y] = orig;
      dir[y] = down ? -g : g;
      g2 += g * g;
    }
    return g2;
  };
  // the point lam along that direction from the original target, each channel kept inside this frame's gate
  const rayAt = (ys, V, lam) => { for (let q = 0; q < ys.length; q++) { const y = ys[q]; V[y] = Math.min(hi[y], Math.max(lo[y], before[y] + lam * dir[y])); } };
  // search the step length for the first point past the broken side only (testing the whole margin here would fail on
  // a two-sided limit, whose far end overshoots the other side), starting from the guess lam
  const rayCross = (c, V, down, lam) => {
    const ys = c.yIdx;
    const crossed = () => { const v = valueOf(c, V); return down ? v <= c.hi : v >= c.lo; };
    let lamMax = lam;
    for (let q = 0; q < ys.length; q++) {
      const y = ys[q], d = dir[y];
      if (d > 0) lamMax = Math.max(lamMax, (hi[y] - before[y]) / d);
      else if (d < 0) lamMax = Math.max(lamMax, (lo[y] - before[y]) / d);
    }
    rayAt(ys, V, lam);
    let bad = lam, good = lamMax;
    if (crossed()) { bad = 0; good = lam; } else { rayAt(ys, V, lamMax); if (!crossed()) return false; }
    for (let it = 0; it < BISECT; it++) {
      const mid = 0.5 * (bad + good);
      rayAt(ys, V, mid);
      if (crossed()) good = mid; else bad = mid;
    }
    rayAt(ys, V, good);
    return marginOf(c, V) >= 0;
  };

  // is a candidate legal for a group: each active constraint and each check holds (to within rounding, EPS) if it held
  // at the last applied frame, and is no worse than then if it did not (that only happens after a range or flag
  // change). The tolerance never adds up: a value a hair under the line becomes the line the next frame must keep.
  const OK = 0, BROKEN_LIMIT = 1, BROKEN_CHECK = 2;
  // which kind of rule a candidate breaks first, as legal() asks: OK, a limit of the table, or an attached check
  const failing = (g, V) => {
    for (let q = 0; q < g.cons.length; q++) {
      const c = g.cons[q];
      if (!consOn[c.k]) continue;
      const last = consLast[c.k];
      if (marginOf(c, V) < (last >= 0 ? -EPS : last)) return BROKEN_LIMIT;
    }
    for (let q = 0; q < g.checks.length; q++) {
      const c = g.checks[q];
      if (!c.fn) continue;
      const last = checkLast[c.k];
      if (!(c.fn(V, L.index, c.soft) >= (last >= 0 ? -EPS : last))) return BROKEN_CHECK;
    }
    return OK;
  };
  const legal = (g, V) => {
    for (let q = 0; q < g.cons.length; q++) {
      const c = g.cons[q];
      if (!consOn[c.k]) continue;
      const last = consLast[c.k];
      if (marginOf(c, V) < (last >= 0 ? -EPS : last)) return false;
    }
    for (let q = 0; q < g.checks.length; q++) {
      const c = g.checks[q];
      if (!c.fn) continue;
      const last = checkLast[c.k];
      if (!(c.fn(V, L.index, c.soft) >= (last >= 0 ? -EPS : last))) return false;
    }
    return true;
  };

  // ---- the start (and every reset): the first frame must already be legal, because every later frame only keeps it
  // so (§3.3). Whatever is asked for is made legal before it is written: a missing, NaN or infinite value takes the art
  // value; every value is clamped to its range (the human cap with the active cap, the 2D drawing cap, clothes and
  // narrowed ranges); every combined limit is projected, with all of them on, as if every flag could come next. A group
  // that still breaks a limit or an attached check starts at the art pose instead, then at the anatomical rest (both
  // legal by test A1). Each change is logged with the reason 'start'.
  const isVector = (v) => v !== null && typeof v === 'object' && typeof v.length === 'number';
  const startBroken = (g, V) => {
    for (let q = 0; q < g.cons.length; q++) if (marginOf(g.cons[q], V) < -EPS) return g.cons[q].k;
    for (let q = 0; q < g.checks.length; q++) { const c = g.checks[q]; if (c.fn && !(c.fn(V, L.index, c.soft) >= -EPS)) return -1; }
    return -2;
  };
  // at a reset: a row held at rest under MINOR (the last frame's flags carried it) keeps this gate's top where it is now
  const keepMinor = (i) => started && holdMinor(i, flagsNow[i]);
  const startAt = (start) => {
    const useRest = start === 'rest', given = isVector(start) ? start : null;
    for (let i = 0; i < N; i++) {
      const v = useRest ? L.rest[i] : given ? given[i] : L.art[i];
      T[i] = typeof v === 'number' && Number.isFinite(v) ? v : L.art[i];
      if (T[i] !== v) note(i, R_START, -1, NaN, T[i]);
    }
    if (opts.pick && !useRest && !given) {
      for (const [id, v] of Object.entries(opts.pick)) {
        const i = L.index.get(id);
        if (i === undefined) continue;
        if (typeof v === 'number' && Number.isFinite(v)) T[i] = v; else note(i, R_START, -1, NaN, T[i]);
      }
    }
    for (let i = 0; i < N; i++) {
      gate(i, FLAG.EFFORT); // the range without Comfort; the active cap holds (no outside force at the start)
      // a reset never takes a forward-only channel below where it is now (the first start has no 'now', and takes any
      // legal value: the page-load start of AGING_SPEC §6.1)
      if (fwd[i] && started && T[i] < state[i]) { note(i, R_FORWARD, -1, T[i], state[i]); T[i] = state[i]; }
      floorForward(i);
      // nor does it lift a row held at rest under MINOR above where it is now, while the last frame's flags carried
      // MINOR (BODY_LIFE §1.5). The first start has no frame yet: the record follows its own fall there.
      if (keepMinor(i) && T[i] > state[i]) { note(i, R_MINOR, -1, T[i], state[i]); T[i] = state[i]; }
      if (T[i] < lo[i] || T[i] > hi[i]) { const v = Math.min(hi[i], Math.max(lo[i], T[i])); note(i, R_START, -1, T[i], v); T[i] = v; }
    }
    for (let pass = 0; pass < PASSES; pass++) {
      let dirty = false;
      for (let k = 0; k < constraints.length; k++) {
        const c = constraints[k], ys = c.yIdx;
        for (let q = 0; q < ys.length; q++) X[ys[q]] = T[ys[q]];
        if (!project(c, T)) dirty = true;
        for (let q = 0; q < ys.length; q++) { const y = ys[q]; if (T[y] !== X[y]) { note(y, R_START, k, X[y], T[y]); dirty = true; } }
      }
      if (pass >= 1 && !dirty) break;
    }
    for (let gi = 0; gi < groups.length; gi++) {
      const g = groups[gi], ms = g.members;
      for (const fallback of [L.art, L.rest]) {
        if (startBroken(g, T) === -2) break;
        for (let q = 0; q < ms.length; q++) { const i = ms[q]; gate(i, FLAG.EFFORT); floorForward(i); keepMinor(i); const v = Math.min(hi[i], Math.max(lo[i], fallback[i])); if (T[i] !== v) note(i, R_START, -1, T[i], v); T[i] = v; }
      }
      const k = startBroken(g, T);
      if (k !== -2) note(-1, R_UNSOLVED, k, NaN, gi); // only with contradictory narrowing: the frames after keep it no worse
    }
    // last word on MINOR: nothing above (a projection, a fall-back pose) may have lifted a held row
    for (let i = 0; i < N; i++) if (started && minorRest[i] && (flagsNow[i] & FLAG.MINOR) && T[i] > state[i]) { note(i, R_MINOR, -1, T[i], state[i]); T[i] = state[i]; }
    for (let i = 0; i < N; i++) { state[i] = T[i]; applied[i] = T[i]; }
    started = true;
  };
  startAt(opts.start);

  const stepOne = (i, target, dt) => {
    const a = state[i];
    let d = target - a;
    const up = vUp[i] * dt, dn = vDown[i] * dt;
    if (d > up) { d = up; speedCapped[i]++; counts[R_SPEED]++; } else if (d < -dn) { d = -dn; speedCapped[i]++; counts[R_SPEED]++; }
    let v = a + d;
    // stay between the last value and the target, whatever the rounding
    if (target >= a) { if (v > target) v = target; if (v < a) v = a; } else { if (v < target) v = target; if (v > a) v = a; }
    if (fwd[i] && v < a) v = a; // forward only: vDown is 0, so never down (the gate already refused it)
    return v;
  };

  function step(proposed, flags, dtIn) {
    // a bad dt (NaN, negative, not a number) moves nothing; a long hitch, even an endless one, counts as 0.1 s
    const dt = typeof dtIn === 'number' && dtIn > 0 ? Math.min(dtIn, DT_CAP) : 0;
    time += dt;
    const P = proposed || [];
    const F = flags || [];

    // 0: the handed-out buffer must still be the last frame. A write into it (NaN, a huge value, anything) is undone
    // here and logged by channel; the frame goes on from the governor's own copy, never from the written value.
    for (let i = 0; i < N; i++) {
      if (applied[i] !== state[i]) { note(i, R_WRITTEN, -1, applied[i], state[i]); applied[i] = state[i]; }
    }

    // 1, 2: sanitise and gate
    for (let i = 0; i < N; i++) {
      const f = (F[i] | 0) & 255;
      flagsNow[i] = f;
      let p = P[i];
      if (typeof p !== 'number' || !Number.isFinite(p)) {
        if (time - lastSan[i] >= 60 || lastSan[i] === -Infinity) { note(i, R_SAN, -1, NaN, state[i]); lastSan[i] = time; }
        p = state[i];
      }
      gate(i, f);
      if (holdMinor(i, f) && p > hi[i]) { note(i, R_MINOR, -1, p, hi[i]); p = hi[i]; } // a rise asked under MINOR: refused
      outside[i] = state[i] < lo[i] || state[i] > hi[i] ? 1 : 0;
      if (fwd[i]) {
        // forward only: a proposed decrease is refused (a bug somewhere upstream), and the projection below may not
        // push it down either
        if (p < state[i]) { note(i, R_FORWARD, -1, p, state[i]); p = state[i]; }
        floorForward(i);
      }
      if (p < lo[i]) { note(i, whyLo, -1, p, lo[i]); p = lo[i]; } else if (p > hi[i]) { note(i, whyHi, -1, p, hi[i]); p = hi[i]; }
      T[i] = p;
    }

    // 3: project the target into the legal set, the constraints in a fixed order, twice through. If a limit is still
    // broken after that (two limits that share a channel and push it opposite ways, such as the brow pressing the upper
    // lid down onto the lower one while the lids give way upward), a few more passes in the same order settle it.
    for (let k = 0; k < constraints.length; k++) consOn[k] = active(constraints[k]) ? 1 : 0;
    // A pass that moves nothing and solves every limit it meets leaves them all holding, so the passes stop there.
    for (let pass = 0; pass < PASSES; pass++) {
      let dirty = false;
      for (let k = 0; k < constraints.length; k++) {
        if (!consOn[k]) continue;
        const c = constraints[k];
        const ys = c.yIdx;
        for (let q = 0; q < ys.length; q++) X[ys[q]] = T[ys[q]];
        if (!project(c, T)) dirty = true;
        for (let q = 0; q < ys.length; q++) { const y = ys[q]; if (T[y] !== X[y]) { note(y, R_CONS, k, X[y], T[y]); dirty = true; } }
      }
      if (pass >= 1 && !dirty) break;
    }
    // margins at the last applied values (for the relative rule), and the target's final check per group
    for (let i = 0; i < N; i++) W[i] = state[i];
    for (let k = 0; k < constraints.length; k++) consLast[k] = consOn[k] ? marginOf(constraints[k], W) : 0;
    for (let k = 0; k < checks.length; k++) checkLast[k] = checks[k].fn ? checks[k].fn(W, L.index, checks[k].soft) : 0;
    // a limit still broken after two passes holds only the channels that give way to it (its yielders), at their last
    // values brought inside this frame's gate, then the group is checked again (holding them can break another limit
    // that shares them), until nothing more changes. Nothing else is held here: a lid limit never holds his gaze or his
    // blink, and one stuck limit never freezes the rest of the face or body. The target may then still break the limit;
    // step 5 keeps the frame legal all the same (it only ever accepts a legal frame). With the table's own ranges every
    // limit can be solved, so this needs contradictory narrowing.
    consUnsolved.fill(0);
    for (let gi = 0; gi < groups.length; gi++) {
      const g = groups[gi];
      for (let changed = true; changed;) {
        changed = false;
        for (let q = 0; q < g.cons.length; q++) {
          const c = g.cons[q];
          if (!consOn[c.k] || marginOf(c, T) >= -EPS) continue;
          const ys = c.yIdx, first = !consUnsolved[c.k];
          consUnsolved[c.k] = 1;
          for (let r = 0; r < ys.length; r++) {
            const i = ys[r], v = Math.min(hi[i], Math.max(lo[i], state[i]));
            // each yielder is logged once a frame for this limit, even when it already sits where it is held
            if (first || T[i] !== v) note(i, R_UNSOLVED, c.k, T[i], v);
            if (T[i] !== v) { T[i] = v; changed = true; }
          }
        }
      }
    }

    // 4: speed step per channel
    for (let i = 0; i < N; i++) step4[i] = stepOne(i, T[i], dt);

    // 5: keep each group legal
    for (let i = 0; i < N; i++) X[i] = step4[i];
    for (let gi = 0; gi < groups.length; gi++) {
      const g = groups[gi], ms = g.members;
      if (legal(g, X)) continue;
      // one shared fraction of the way to the projected target, set by the slowest member. Two kinds of member take
      // their own capped step instead and are not counted for the pace: a forward-only member (§12.13; upward only, so
      // it neither freezes the group, having no speed down, nor sets its pace, catching up over about a minute), and a
      // member left outside a range that just narrowed (it moves inward at its full speed, §3.3, not at the pace of
      // whatever else the group is doing). With neither, this is exactly the straight path of §3.3.
      let ownAny = false;
      for (let q = 0; q < ms.length; q++) if (fwd[ms[q]] || outside[ms[q]]) { ownAny = true; break; }
      let done = tryFraction(g, gi, sharedFraction(ms, dt, FR_OWN), FR_OWN, dt);
      if (!done && ownAny) {
        // their own steps break a limit this frame: hold the forward-only ones while the others move (the out-of-range
        // ones join the shared fraction), and if that is not legal either, take the plain straight path for every
        // member (legal by convexity, and never 0 for a forward-only member, whose target is never below it)
        done = tryFraction(g, gi, sharedFraction(ms, dt, FR_HELD), FR_HELD, dt) || tryFraction(g, gi, sharedFraction(ms, dt, FR_LINE), FR_LINE, dt);
      }
      if (!done) {
        // fraction 0 always passes; before standing still, let each member that can move on its own take as much of
        // its step as keeps the group legal (all of it, or the largest part found by halving), the ones outside their
        // range first. Two rounds, so two members tied to each other (the two brows within 10%) can take turns: each
        // goes as far as the other allows, then the other follows. A frame where nothing at all can move is logged
        // as a hold of the whole group.
        for (let q = 0; q < ms.length; q++) X[ms[q]] = state[ms[q]];
        let moved = 0;
        for (let round = 0; round < 2; round++) {
          let more = false;
          for (let pass = 1; pass >= 0; pass--) {
            for (let q = 0; q < ms.length; q++) {
              const i = ms[q], from = X[i], to = step4[i];
              if (outside[i] !== pass || to === from) continue;
              X[i] = to;
              if (legal(g, X)) { moved++; continue; }
              let good = 0, bad = 1;
              for (let it = 0; it < MEMBER_HALVINGS; it++) {
                const mid = 0.5 * (good + bad);
                X[i] = from + mid * (to - from);
                if (legal(g, X)) good = mid; else bad = mid;
              }
              X[i] = good > 0 ? from + good * (to - from) : from;
              if (good > 0) { moved++; more = true; continue; }
              // not even a sliver of its step on its own: take the whole step and bend the limits it breaks back
              // through their own yielders (inside their speed steps), or put everything back
              for (let r = 0; r < ms.length; r++) keep2[ms[r]] = X[ms[r]];
              X[i] = to;
              if (failing(g, X) === BROKEN_LIMIT && mendPath(g, dt) && legal(g, X)) { moved++; more = true; continue; }
              for (let r = 0; r < ms.length; r++) X[ms[r]] = keep2[ms[r]];
            }
          }
          if (!more) break;
        }
        note(-1, R_HOLD, gi, 0, moved);
      }
      // a value outside its range that did not get its full step inward this frame is logged by name, with the step it
      // was owed and the one it took
      for (let q = 0; q < ms.length; q++) { const i = ms[q]; if (outside[i] && X[i] !== step4[i]) note(i, R_HOLD, gi, step4[i], X[i]); }
    }

    // 6: write
    if (debug) assertFrame(X, dt);
    for (let i = 0; i < N; i++) { state[i] = X[i]; applied[i] = X[i]; }
    return applied;
  }

  // the slowest member's fraction of the way to its target this frame. The members that take their own step in this
  // mode are left out: forward-only ones unless on the straight line, out-of-range ones only with their own step.
  const sharedFraction = (ms, dt, how) => {
    let f = 1;
    for (let q = 0; q < ms.length; q++) {
      const i = ms[q], d = T[i] - state[i];
      if (fwd[i] && how !== FR_LINE) continue;
      if (outside[i] && how === FR_OWN) continue;
      if (d > 0) f = Math.min(f, (vUp[i] * dt) / d); else if (d < 0) f = Math.min(f, (vDown[i] * dt) / -d);
    }
    return f;
  };
  // move the group by fraction f, halved up to HALVINGS times, until it is legal. A forward-only member takes its own
  // step (FR_OWN), holds (FR_HELD), or follows the shared fraction like the rest (FR_LINE). An out-of-range member
  // takes its own step with FR_OWN, and follows the shared fraction otherwise.
  const FR_OWN = 0, FR_HELD = 1, FR_LINE = 2;
  //
  // A straight path between two legal frames can leave the legal set when a limit is curved (the lids' crossing line):
  // with the face resting on that line, every point on the way to a new legal target can break it by a hair, at
  // every halving, and the whole face would stand still for as long as the target is held. So when a fraction breaks
  // one of the group's limits (not a check), the point is bent back onto the limit first: the limit's own yielding
  // channels give way, the least they must, each inside its speed step from the last frame and inside this frame's
  // gate (see mendPath). Only if that is not legal either is the fraction halved.
  const tryFraction = (g, gi, f, how, dt) => {
    const ms = g.members;
    for (let h = 0; h <= HALVINGS; h++) {
      for (let q = 0; q < ms.length; q++) {
        const i = ms[q];
        if (how === FR_LINE) X[i] = fracStep(state[i], T[i], f);
        else if (fwd[i]) X[i] = how === FR_OWN ? step4[i] : state[i];
        else X[i] = outside[i] && how === FR_OWN ? step4[i] : fracStep(state[i], T[i], f);
      }
      const bad = failing(g, X);
      if (bad === OK) { note(-1, h ? R_CHECK : R_SHARED, gi, 1, f); return true; }
      if (bad === BROKEN_LIMIT && mendPath(g, dt) && legal(g, X)) { note(-1, R_BENT, gi, h, f); return true; }
      f *= 0.5;
    }
    return false;
  };

  // bend the candidate X back onto the group's broken limits. Each limit's yielding channels give way by its own method
  // (the least change for 'project'), held for this call inside a window: this frame's gate, cut to the speed step
  // from the last frame. A forward-only member and one outside its range keep exactly their place in X. A limit whose
  // repair makes it worse is put back. Returns whether every limit now holds as legal() asks.
  const keep = new Float64Array(N), keep2 = new Float64Array(N);
  const mendPath = (g, dt) => {
    const ms = g.members;
    for (let q = 0; q < ms.length; q++) {
      const i = ms[q];
      gateLo[i] = lo[i]; gateHi[i] = hi[i];
      if (fwd[i] || outside[i]) { lo[i] = hi[i] = X[i]; continue; }
      const a = state[i];
      lo[i] = Math.max(lo[i], a - vDown[i] * dt);
      hi[i] = Math.min(hi[i], a + vUp[i] * dt);
      if (!(lo[i] <= X[i] && X[i] <= hi[i])) { lo[i] = Math.min(lo[i], X[i]); hi[i] = Math.max(hi[i], X[i]); }
    }
    let ok = false;
    for (let pass = 0; pass < PASSES; pass++) {
      let dirty = false;
      ok = true;
      for (let q = 0; q < g.cons.length; q++) {
        const c = g.cons[q];
        if (!consOn[c.k]) continue;
        const need = consLast[c.k] >= 0 ? -EPS : consLast[c.k];
        const m0 = marginOf(c, X);
        if (m0 >= need) continue;
        const ys = c.yIdx;
        for (let r = 0; r < ys.length; r++) keep[ys[r]] = X[ys[r]];
        project(c, X);
        const m1 = marginOf(c, X);
        if (!(m1 > m0)) { for (let r = 0; r < ys.length; r++) X[ys[r]] = keep[ys[r]]; ok = false; continue; }
        if (m1 < need) ok = false;
        dirty = true;
      }
      if (ok || !dirty) break;
    }
    for (let q = 0; q < ms.length; q++) { const i = ms[q]; lo[i] = gateLo[i]; hi[i] = gateHi[i]; }
    return ok;
  };

  const fracStep = (a, t, f) => {
    let v = a + f * (t - a);
    if (t >= a) { if (v > t) v = t; if (v < a) v = a; } else { if (v < t) v = t; if (v > a) v = a; }
    return v;
  };

  function assertFrame(V, dt) {
    for (let i = 0; i < N; i++) {
      const v = V[i], a = state[i];
      if (!Number.isFinite(v)) throw new Error(`limits: ${L.ids[i]} is not finite`);
      if (fwd[i] && v < a) throw new Error(`limits: ${L.ids[i]} is forward only and moved down`);
      if (minorRest[i] && (flagsNow[i] & FLAG.MINOR) && v > a) throw new Error(`limits: ${L.ids[i]} rose under MINOR`);
      const inward = (a < hardLo[i] && v >= a) || (a > hardHi[i] && v <= a);
      if ((v < hardLo[i] - EPS || v > hardHi[i] + EPS) && !inward) throw new Error(`limits: ${L.ids[i]} = ${v} is outside its range`);
      const d = v - a;
      if (d > vUp[i] * dt * (1 + 1e-9) + 1e-12 || -d > vDown[i] * dt * (1 + 1e-9) + 1e-12) throw new Error(`limits: ${L.ids[i]} moved faster than its cap`);
    }
    for (const g of groups) if (!legal(g, V)) throw new Error('limits: a group broke its limits');
  }

  // ---- what other modules and the tests may ask
  const api = {
    N, ids: L.ids.slice(),
    // the compiled table for reading (ranges, caps, groups ...): a separate copy, so a write into it changes nothing here
    compiled: compileLimits(structuredClone(table), { mode: L.mode, bodyLife: L.bodyLife }),
    index: (id) => { const i = L.index.get(id); return i === undefined ? -1 : i; },
    get applied() { return applied; },
    // the last frame's projected target (after the gate and step 3), which the applied values move toward. Read only.
    get projected() { return projected; },
    get time() { return time; },
    value: (id) => state[L.index.get(id)],
    step,
    // a derived quantity (lid margin, corner position, tongue tip ...) at the applied values, or at the given ones
    derived(id, values) {
      const s = L.slotOf.get(id);
      if (s === undefined) throw new Error(`limits: no derived ${id}`);
      for (let i = 0; i < N; i++) W[i] = values ? values[i] : state[i];
      if (s < N) return W[s];
      const c = { chain: chainFor(s), of: s, lo: -Infinity, hi: Infinity };
      return valueOf(c, W);
    },
    // a constraint's margin (negative = broken) at the given values, and whether it is on for these flags
    margin(k, values) {
      for (let i = 0; i < N; i++) W[i] = values[i];
      return marginOf(constraints[k], W);
    },
    // every constraint's margin at once, into out (one copy of the values; for checks over many frames)
    marginsAll(values, out) {
      for (let i = 0; i < N; i++) W[i] = values[i];
      for (let k = 0; k < constraints.length; k++) out[k] = marginOf(constraints[k], W);
      return out;
    },
    isOn(k, flags) {
      const c = constraints[k];
      let or = 0;
      for (const i of c.deps) or |= (flags && flags[i]) | 0;
      if (c.anyMask && !(or & c.anyMask)) return false;
      return !(or & c.noneMask);
    },
    constraints: constraints.map((c) => ({ id: c.id, why: c.why, kind: c.kind, deps: [...c.deps].map((i) => L.ids[i]), yields: [...c.yIdx].map((i) => L.ids[i]) })),
    groups: groups.map((g) => ({ members: [...g.members].map((i) => L.ids[i]), constraints: g.cons.map((c) => c.id), checks: g.checks.map((c) => c.id) })),
    // the range in this mode with clothes on (the human cap, cut by the 2D cap and clothes), without Comfort
    range: (i) => [hardLo[i], hardHi[i]],
    // this frame's gate for one channel and flag byte
    gateOf(i, f) { gate(i, f | 0); floorForward(i); holdMinor(i, f | 0); return [lo[i], hi[i]]; },
    // whether a channel only ever grows (an aging amount, §12.13)
    forwardOnly: (i) => fwd[i] === 1,
    // R0b: whether the body-life rows are in, whether a channel is held at rest under MINOR, and softDepth as the checks
    // get it (made finite, inside [0, the region's dent cap]; 0 without the option) with a count of values it had to mend
    bodyLife: L.bodyLife,
    minorRest: (i) => minorRest[i] === 1,
    softDepth: (region, at) => softOf(region, at),
    get softMended() { return softBad; },
    attachCheck(id, fn) {
      const c = checks.find((x) => x.id === id);
      if (!c) throw new Error(`limits: no check ${id} in the table`);
      c.fn = typeof fn === 'function' ? fn : null;
    },
    // clothes narrow real joints while worn; the value moves inside at its speed cap, never jumps
    wear(name) { if (!table.clothes || !table.clothes[name]) throw new Error(`limits: no clothes ${name}`); worn.add(name); refreshRanges(); },
    takeOff(name) { worn.delete(name); refreshRanges(); },
    // narrow() is for body changes only: clothes (through wear), the drawing caps and aging. Habit never calls it: habit
    // sets likelihood, intensity, speed and masking, never how far he can move (§5.5). A forward-only channel narrowed
    // below its current value holds where it is.
    narrow(id, a, b, why) { const i = L.index.get(id); if (i === undefined) throw new Error(`limits: no channel ${id}`); manual.set(i, [a, b, why || 'narrowed']); refreshRanges(); },
    widen(id) { manual.delete(L.index.get(id)); refreshRanges(); },
    narrowedWhy: (i) => narrowWhy[i],
    // start again at the art pose, the rest ('rest') or a given vector, made legal first (see startAt). Like the
    // frames, a reset never takes a forward-only row down, nor lifts a row held at rest while MINOR holds
    reset(values) { startAt(values || 'art'); },
    // each bone's share of the whole neck and trunk channels at the applied values (or the given ones), into out
    levelIds: L.levelIds,
    levels: (out, values) => levelAngles(L, values || state, out),
    log: {
      get total() { return logTotal; },
      counts, speedCapped, reasons: REASONS,
      // the last n entries, oldest first, in plain words (allocates: for debugging and tests, not per frame)
      read(n = LOGN) {
        const k = Math.min(n, logTotal, LOGN), out = [];
        for (let q = k; q > 0; q--) {
          const at = (logHead - q + LOGN) % LOGN, ch = logCh[at], why = logWhy[at], ci = logCons[at];
          const e = { t: logT[at], channel: ch >= 0 ? L.ids[ch] : null, reason: REASONS[why], from: logFrom[at], to: logTo[at] };
          if ((why === R_CONS || why === R_UNSOLVED) && ci >= 0) { e.constraint = constraints[ci].id; e.why = constraints[ci].why; }
          if ((why === R_SHARED || why === R_CHECK || why === R_HOLD) && ci >= 0) e.group = ci;
          if (why === R_DRAWING && ch >= 0) e.why = L.chans[ch].drawing || 'drawing limit';
          if (why === R_NARROW && ch >= 0) e.why = narrowWhy[ch];
          out.push(e);
        }
        return out;
      },
    },
  };
  const chainCache = new Map();
  const chainFor = (s) => {
    if (!chainCache.has(s)) {
      const order = [], seen = new Set();
      const visit = (x) => {
        if (x < N || seen.has(x)) return;
        seen.add(x);
        const n = nodes[x - N];
        if (n.srcs) for (const y of n.srcs) visit(y);
        for (const y of [n.a, n.b, n.t]) if (y >= 0) visit(y);
        order.push(n);
      };
      visit(s);
      chainCache.set(s, order);
    }
    return chainCache.get(s);
  };
  return api;
}
