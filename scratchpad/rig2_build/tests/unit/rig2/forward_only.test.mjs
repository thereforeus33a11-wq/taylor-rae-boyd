// node --test tests/unit/rig2/forward_only.test.mjs -- forward-only channels in his limits governor (R0, ARTICULATION_SPEC
// §12.13; AGING_SPEC §6.1). An aging amount only ever grows: its row is marked forwardOnly, in group aging, with vDown 0
// and vUp > 0. The table loads such a row (and still refuses a plain row with no speed down); the governor refuses every
// decrease, at the gate, in the projection, in the speed step and at a reset, and logs it; and a forward-only member
// never freezes or slows the rest of its group. The real aging rows come later (AG2), so these tests add two test rows
// to a copy of his table: ageFree (in no group) and ageJaw (linked to the jaw by a test limit, so it sits in the face group).
import test from 'node:test';
import assert from 'node:assert/strict';
import { createGovernor, compileLimits, FLAG, REASONS } from '../../../js/rig2/limits.js';
import { loadTable } from './lib/table.mjs';
import { rng } from './lib/rng.mjs';
import { attachStandins, plantedHips } from './lib/standin_body.mjs';
import { FROZEN, placeAt, holdGroup } from './lib/frozen_faces.mjs';

const TABLE = loadTable();
const SEED = Number(process.env.RIG2_SEED || 20261210);
const FORWARD = REASONS.indexOf('forward only'); // its place in log.counts
const SHARED = REASONS.indexOf('shared fraction'), CHECK = REASONS.indexOf('check');

// one aging row as AGING_SPEC §6.1 gives it: min 0, rest 0, art 0, max from the curve, vDown 0, vUp = max ÷ 60 s
const agingRow = (id, max, extra = {}) => ({
  id, group: 'aging', unit: 'mm', min: 0, max, rest: 0, art: 0, comfort: [0, max], vUp: max / 60, vDown: 0, forwardOnly: true,
  uni: 'one', draw: 'R', name: `test aging amount ${id}`, src: [{ sec: '12.13', row: 'forwardOnly' }], conf: 'E', ...extra,
});

// his table plus two aging rows. ageJaw takes room from the jaw (jaw + 10·ageJaw ≤ 45 mm), so the two are one group;
// with yieldAge the limit first tries to lower ageJaw, which a forward-only channel must refuse. With trade, one more test
// limit (jaw + 40·AU2_L ≤ 42) makes a mouth-and-brow move whose own per-channel steps break a limit every frame, so the
// group must take the shared fraction of step 5 the whole way.
function agingTable({ yieldAge = false, trade = false } = {}) {
  const t = structuredClone(TABLE);
  t.channels.push(agingRow('ageFree', 1), agingRow('ageJaw', 2));
  t.derived.push({ id: 'ageJawRoom', unit: 'mm', op: 'linear', terms: { jawGap: 1, ageJaw: 10 }, formula: 'test only' });
  t.constraints.push({
    id: 'ageJawRoom', kind: 'linear', of: 'ageJawRoom', hi: 45, method: 'ordered', why: 'test: an aging amount takes room from the jaw',
    yield: yieldAge ? [{ ch: 'ageJaw', dir: -1 }, { ch: 'jawGap', dir: -1 }] : [{ ch: 'jawGap', dir: -1 }],
  });
  if (trade) {
    t.derived.push({ id: 'testTrade', unit: 'mm', op: 'linear', terms: { jawGap: 1, AU2_L: 40 }, formula: 'test only' });
    t.constraints.push({ id: 'testTrade', kind: 'linear', of: 'testTrade', hi: 42, method: 'ordered', why: 'test: a trade between jaw and brow',
      yield: [{ ch: 'jawGap', dir: -1 }] });
  }
  return t;
}

const startVector = (g, values) => {
  const v = Float64Array.from(g.compiled.art);
  for (const [id, x] of Object.entries(values)) v[g.index(id)] = x;
  return v;
};
const close = (a, b) => Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b));

test('the table: a forwardOnly row (group aging, vDown 0, vUp > 0) loads; a plain row with vDown 0 still has no speed cap', () => {
  const ok = agingTable();
  const C = compileLimits(ok);
  assert.equal(C.fwd[C.index.get('ageFree')], 1);
  assert.equal(C.fwd[C.index.get('ageJaw')], 1);
  assert.equal(C.fwd[C.index.get('jawGap')], 0);
  assert.equal([...C.fwd].reduce((a, b) => a + b, 0), 2, 'only the two aging rows are forward only');
  assert.ok(C.groups[C.groupOf[C.index.get('ageJaw')]].hasForward, 'ageJaw sits in a group with the jaw');
  assert.equal(C.groupOf[C.index.get('ageFree')], -1, 'ageFree is in no group');
  // his own table has no aging row yet (AG2 adds them) and no forward-only channel
  assert.equal([...compileLimits(TABLE).fwd].reduce((a, b) => a + b, 0), 0);

  const bad = (change, msg) => {
    const t = structuredClone(TABLE);
    t.channels.push(change(agingRow('ageTest', 1)));
    assert.throws(() => compileLimits(t), msg);
  };
  bad((r) => { delete r.forwardOnly; r.group = 'face'; return r; }, /ageTest has no speed cap/); // vDown 0, not marked: refused as before
  bad((r) => { delete r.forwardOnly; return r; }, /aging group but not marked forward only/);
  bad((r) => ({ ...r, forwardOnly: false }), /aging group but not marked forward only/);
  bad((r) => ({ ...r, group: 'face' }), /forward only but not in the aging group/);
  bad((r) => ({ ...r, vDown: 0.01 }), /needs vUp > 0 and vDown 0/);
  bad((r) => ({ ...r, vUp: 0 }), /needs vUp > 0 and vDown 0/);
  bad((r) => ({ ...r, vUp: -1 }), /needs vUp > 0 and vDown 0/);
  bad((r) => ({ ...r, comfort: [0, 0.5] }), /Comfort must be its whole range/);
  bad((r) => ({ ...r, maxActive: 0.8 }), /no active or drawing cap/);
  bad((r) => ({ ...r, max2d: 0.8, min2d: 0 }), /no active or drawing cap/);
  bad((r) => ({ ...r, forwardOnly: 'yes' }), /forwardOnly is not true or false/);
  bad((r) => ({ ...r, vDown: NaN }), /vDown is not a number/);
});

test('the governor refuses any decrease of a forward-only channel, logs it, and lets it grow at its speed cap', () => {
  const T = agingTable();
  const probe = createGovernor(T);
  const g = createGovernor(T, { start: startVector(probe, { ageFree: 0.5, ageJaw: 1 }) });
  const N = g.N, a = g.index('ageFree'), j = g.index('ageJaw'), C = g.compiled;
  assert.equal(g.applied[a], 0.5, 'the first start takes any legal value (the page-load start of AGING_SPEC §6.1)');
  assert.equal(g.applied[j], 1);
  assert.equal(g.forwardOnly(a), true);
  assert.equal(g.forwardOnly(g.index('jawGap')), false);
  const t = Array.from(g.applied);
  for (const flags of [new Uint8Array(N), new Uint8Array(N).fill(FLAG.EFFORT), new Uint8Array(N).fill(255)]) {
    for (const down of [0.2, 0, -5, -Infinity]) {
      t[a] = down; t[j] = down;
      const before = g.log.counts[FORWARD];
      for (let k = 0; k < 20; k++) g.step(t, flags, 0.016);
      assert.equal(g.applied[a], 0.5, `ageFree holds at 0.5 when ${down} is proposed`);
      assert.equal(g.applied[j], 1);
      if (Number.isFinite(down)) assert.equal(g.log.counts[FORWARD] - before, 40, 'each refusal is counted under "forward only"');
    }
  }
  const lines = g.log.read().filter((e) => e.reason === 'forward only');
  assert.ok(lines.length > 0 && lines.every((e) => e.to >= e.from && (e.channel === 'ageFree' || e.channel === 'ageJaw')));
  assert.ok(lines.some((e) => e.channel === 'ageFree' && e.from === 0 && e.to === 0.5), 'the log says what was asked and where it held');
  assert.deepEqual(g.gateOf(a, 0), [0.5, 1], 'this frame\'s gate starts at the current value');

  // up: at vUp exactly, never past the target, and a decrease asked halfway holds where it got to
  t[a] = 1; t[j] = 1;
  const f = new Uint8Array(N);
  g.step(t, f, 0.016);
  assert.ok(close(g.applied[a], 0.5 + C.vUp[a] * 0.016), `ageFree grows at its cap (${g.applied[a]})`);
  for (let k = 0; k < 400; k++) g.step(t, f, 0.05);
  const mid = g.applied[a];
  assert.ok(mid > 0.8 && mid < 1, `ageFree is catching up (${mid})`);
  t[a] = 0.6;
  for (let k = 0; k < 50; k++) g.step(t, f, 0.1);
  assert.equal(g.applied[a], mid, 'a decrease asked mid catch-up holds the value');
  t[a] = 1;
  for (let k = 0; k < 200; k++) g.step(t, f, 0.1);
  assert.equal(g.applied[a], 1, 'and the catch-up finishes at the target');
});

test('the projection never pushes a forward-only channel down: the other channels in the limit yield instead', () => {
  const T = agingTable({ yieldAge: true });
  const probe = createGovernor(T);
  const g = createGovernor(T, { start: startVector(probe, { ageJaw: 2 }) });
  const N = g.N, j = g.index('ageJaw'), jaw = g.index('jawGap');
  const t = Array.from(g.applied), f = new Uint8Array(N).fill(FLAG.EFFORT);
  t[jaw] = 40;
  for (let k = 0; k < 100; k++) g.step(t, f, 0.016);
  assert.equal(g.applied[j], 2, 'ageJaw stays at 2 although the limit names it first to yield');
  assert.ok(close(g.applied[jaw], 25), `the jaw stops at 45 − 10·2 = 25 mm (${g.applied[jaw]})`);
  assert.ok(!g.log.read().some((e) => e.channel === 'ageJaw' && e.reason === 'constraint'), 'the limit never moved ageJaw');
});

test('a reset or a narrowed range never takes a forward-only channel down; the refusal is logged', () => {
  const T = agingTable();
  const probe = createGovernor(T);
  const g = createGovernor(T, { start: startVector(probe, { ageFree: 0.5, ageJaw: 1 }) });
  const a = g.index('ageFree'), j = g.index('ageJaw'), jaw = g.index('jawGap');
  const N = g.N;
  // resets to the art pose, the rest, a lower vector and garbage: the aging values hold, the rest of him resets
  const t = Array.from(g.applied);
  t[jaw] = 20;
  for (let k = 0; k < 50; k++) g.step(t, new Uint8Array(N).fill(FLAG.EFFORT), 0.016);
  for (const to of [undefined, 'rest', startVector(g, { ageFree: 0.1, ageJaw: 0 }), new Float64Array(N).fill(NaN), Array(N).fill(-1e9)]) {
    const before = g.log.counts[FORWARD];
    g.reset(to);
    assert.equal(g.applied[a], 0.5, `reset(${typeof to}): ageFree holds`);
    assert.equal(g.applied[j], 1, `reset(${typeof to}): ageJaw holds`);
    assert.ok(g.log.counts[FORWARD] - before >= 2, 'each refused start is logged as forward only');
    assert.notEqual(g.applied[jaw], 20, 'the rest of him did reset');
  }
  // a reset upward is a real start value and is taken (the page-load start after months away)
  g.reset(startVector(g, { ageFree: 0.9, ageJaw: 1.5 }));
  assert.equal(g.applied[a], 0.9); assert.equal(g.applied[j], 1.5);
  // a range narrowed under the current value holds it there: he never gets younger, whatever the narrowing says
  g.narrow('ageFree', 0, 0.3, 'a test narrowing');
  const t2 = Array.from(g.applied);
  for (const want of [0, 1, 0.3]) {
    t2[a] = want;
    for (let k = 0; k < 30; k++) g.step(t2, new Uint8Array(N), 0.05);
    assert.equal(g.applied[a], 0.9, `narrowed under it, ${want} asked: holds`);
  }
  g.widen('ageFree');
  t2[a] = 1;
  for (let k = 0; k < 200; k++) g.step(t2, new Uint8Array(N), 0.05);
  assert.equal(g.applied[a], 1, 'widened again, it grows on');
});

// a legal target for the whole body and face: from the art pose toward a random point inside this frame's gate,
// halved until every limit and check holds (the B5 recipe), with the given channels fixed first
function legalTarget(g, fns, r, flags, fixed) {
  const C = g.compiled, N = g.N;
  const u = new Float64Array(N), x = new Float64Array(N), m = new Float64Array(g.constraints.length);
  for (let i = 0; i < N; i++) { const [lo, hi] = g.gateOf(i, flags[i]); u[i] = r.range(lo, hi); }
  for (let s = 1, tries = 0; tries < 40; s *= 0.5, tries++) {
    for (let i = 0; i < N; i++) x[i] = g.applied[i] + s * (u[i] - g.applied[i]);
    for (const [id, v] of Object.entries(fixed)) x[g.index(id)] = v;
    Object.entries(plantedHips(x[g.index('pelvisShift')])).forEach(([id, v]) => { x[g.index(id)] = v; });
    g.marginsAll(x, m);
    let ok = true;
    for (let k = 0; k < m.length && ok; k++) if (g.isOn(k, flags) && m[k] < 0) ok = false;
    for (const fn of Object.values(fns)) if (!(fn(x) >= 0)) ok = false;
    if (ok) return x;
  }
  return null;
}

test('step 5: a group move that needs the shared fraction is paced by the face, not by a forward-only member catching up', () => {
  // jaw 40 (or 30) -> 2 mm while the brow goes 0 -> 1: the per-channel steps raise jaw + 40·brow past 42 every frame, so the
  // whole mouth-and-face group moves by one shared fraction. The jaw sets it (38 mm at 250 mm/s, about 0.15 s). If the
  // aging member (2 mm at 2/60 mm/s, a minute) set it, the face would take a minute.
  const T = agingTable({ trade: true });
  const probe = createGovernor(T);
  for (const ageStart of [0, 1.5]) {
    const g = createGovernor(T, { start: startVector(probe, { ageJaw: ageStart }) });
    const N = g.N, j = g.index('ageJaw'), jaw = g.index('jawGap'), brow = g.index('AU2_L');
    const x = Array.from(g.applied), f = new Uint8Array(N).fill(FLAG.EFFORT);
    // open the jaw first (the start keeps every limit, speech jaw included, so it starts closed); at ageJaw 1.5 the
    // test limit leaves it 45 − 15 = 30 mm
    const open = ageStart ? 30 : 40;
    x[jaw] = open; x[brow] = 0;
    for (let k = 0; k < 30; k++) g.step(x, f, 0.016);
    assert.equal(g.applied[jaw], open);
    assert.equal(g.applied[j], ageStart);
    x[jaw] = 2; x[brow] = 1; x[j] = ageStart === 0 ? 2 : 0; // catching up, or a refused decrease
    const before = g.log.counts[SHARED] + g.log.counts[CHECK];
    let time = 0;
    while (time < 5 && !(g.applied[jaw] === 2 && g.applied[brow] === 1)) { g.step(x, f, 0.016); time += 0.016; }
    assert.ok(g.applied[jaw] === 2 && g.applied[brow] === 1, `ageJaw ${ageStart}: the jaw and brow arrive (${g.applied[jaw]}, ${g.applied[brow]})`);
    assert.ok(time <= (open - 2) / 250 + 0.05 + 0.016, `ageJaw ${ageStart}: in ${time.toFixed(3)} s, paced by the jaw`);
    assert.ok(g.log.counts[SHARED] + g.log.counts[CHECK] - before >= 3, 'the shared fraction ran on these frames');
    if (ageStart === 0) assert.ok(g.applied[j] > 0 && g.applied[j] < 0.01, `the aging member kept its own slow pace (${g.applied[j]})`);
    else assert.equal(g.applied[j], 1.5, 'the refused decrease held the aging member, and nothing else');
  }
});

test('step 5: a forward-only member never freezes or slows its group, whether a decrease is asked or it is catching up', () => {
  const r = rng(SEED + 13);
  const T = agingTable();
  const probe = createGovernor(T);
  const N = probe.N, C = probe.compiled, j = probe.index('ageJaw');
  // each channel's budget as in B5, but over the group's members that are not forward only: the aging amount takes
  // a minute (2 mm at 2/60 mm/s) and must not set the pace for the face
  const own = Float64Array.from({ length: N }, (_, i) => (C.fwd[i] ? 0 : (C.max[i] - C.min[i]) / Math.min(C.vUp[i], C.vDown[i])));
  const budget = Float64Array.from(own);
  for (let i = 0; i < N; i++) if (C.groupOf[i] >= 0) for (const k of C.groups[C.groupOf[i]].members) budget[i] = Math.max(budget[i], own[k]);
  assert.ok(budget[probe.index('jawGap')] < 5, `the face budget leaves the aging member out (${budget[probe.index('jawGap')]} s)`);
  const physiology = new Set(['flush', 'flushSpread', 'tears', 'sweat', 'saliva', 'pupil']);
  const dt = 0.004;
  let shared = 0, tried = 0;
  for (let run = 0; run < 24; run++) {
    // half the runs ask for a decrease every frame (refused); half catch up from where it is to its top (a clock jump)
    const catchUp = run % 2 === 0;
    const g = createGovernor(T, { start: startVector(probe, { ageJaw: catchUp ? 0 : 1.5 }) });
    const fns = attachStandins(g);
    const flags = new Uint8Array(N).fill(FLAG.EFFORT | (run % 4 > 1 ? FLAG.DELIBERATE : 0));
    const ageNow = g.applied[j];
    const ageWant = catchUp ? 2 : Math.max(0, ageNow - 0.5);
    const x = legalTarget(g, fns, r, flags, { ageJaw: catchUp ? 2 : ageNow });
    if (!x) continue;
    tried++;
    for (const id of physiology) x[g.index(id)] = g.applied[g.index(id)];
    x[j] = ageWant;
    const before = g.log.counts[SHARED] + g.log.counts[CHECK];
    const reached = new Float64Array(N).fill(-1);
    let time = 0, prevAge = g.applied[j];
    for (let fr = 0; fr < 2000; fr++) {
      g.step(x, flags, dt);
      time += dt;
      assert.ok(g.applied[j] >= prevAge, 'ageJaw never moves down');
      prevAge = g.applied[j];
      let all = true;
      for (let i = 0; i < N; i++) {
        if (C.fwd[i]) continue;
        if (reached[i] < 0 && Math.abs(g.applied[i] - x[i]) <= 1e-9 * Math.max(1, C.max[i] - C.min[i])) reached[i] = time;
        if (reached[i] < 0) all = false;
      }
      if (all) break;
    }
    shared += g.log.counts[SHARED] + g.log.counts[CHECK] - before;
    for (let i = 0; i < N; i++) {
      if (C.fwd[i]) continue;
      assert.ok(reached[i] >= 0, `run ${run}: ${g.ids[i]} never reached ${x[i]} (at ${g.applied[i]})`);
      assert.ok(reached[i] <= budget[i] + 0.05 + dt, `run ${run}: ${g.ids[i]} took ${reached[i]} s, budget ${budget[i] + 0.05}`);
    }
    if (catchUp) assert.ok(g.applied[j] > ageNow && g.applied[j] < 2, 'the aging member was still catching up while the face arrived');
    else assert.equal(g.applied[j], ageNow, 'the refused decrease held the aging member');
  }
  assert.ok(tried >= 20, `${tried} legal targets`);
  assert.ok(shared > 0, 'the shared fraction (step 5) did run in these moves');
});

test('property: random frames with forward-only members: never down, never faster than vUp, everything else still legal', () => {
  const r = rng(SEED + 14);
  const T = agingTable({ yieldAge: true });
  let faceHeld = 0, faceStill = 0, chHeld = 0, faceGroup = -2;
  const HOLD = REASONS.indexOf('hold');
  // a whole-group hold logs how many members still took part of their step; 0 means the face stood still
  const onClamp = (ch, why, gi, from, to) => { if (why === HOLD && gi === faceGroup) { if (ch < 0) { faceHeld++; if (to === 0) faceStill++; } else chHeld++; } };
  // the debug assertion re-checks every range, limit and speed, and that no forward-only value went down
  const g = createGovernor(T, { debug: true, onClamp });
  attachStandins(g);
  const N = g.N, C = g.compiled;
  const ages = [g.index('ageFree'), g.index('ageJaw')];
  const target = Array.from(g.applied), flags = new Uint8Array(N);
  const prev = new Float64Array(N);
  let refused = 0, faceMoved = 0;
  const face = C.groupOf[g.index('jawGap')]; // the face group, which holds ageJaw
  faceGroup = face;
  const FRAMES = 30000;
  for (let fr = 0; fr < FRAMES; fr++) {
    if (fr % 30 === 0) for (let i = 0; i < N; i++) flags[i] = (r() < 0.6 ? FLAG.EFFORT : 0) | (r() < 0.3 ? FLAG.DELIBERATE : 0) | (r() < 0.2 ? FLAG.SPEECH : 0) | (r() < 0.1 ? FLAG.SHOUT : 0);
    if (r() < 0.15) {
      const n = 1 + r.int(12);
      for (let q = 0; q < n; q++) {
        const i = r.int(N), x = r(), span = C.max[i] - C.min[i];
        target[i] = x < 0.75 ? r.range(C.min[i], C.max[i]) : x < 0.9 ? C.min[i] - span * r.range(0.1, 10) : x < 0.95 ? NaN : C.max[i] + span;
      }
    }
    // the aging targets: mostly creeping up, often a bug asking for less, sometimes garbage
    for (const i of ages) {
      const x = r();
      if (x < 0.02) target[i] = r.range(C.min[i], C.max[i]);
      else if (x < 0.04) target[i] = r() < 0.5 ? -Infinity : NaN;
      else if (x < 0.06) target[i] = g.applied[i] - r.range(0, 1);
    }
    const h = plantedHips(Math.max(-110, Math.min(110, Number.isFinite(target[g.index('pelvisShift')]) ? target[g.index('pelvisShift')] : 0)));
    target[g.index('hipAbd_L')] = h.hipAbd_L; target[g.index('hipAbd_R')] = h.hipAbd_R;
    if (fr % 2500 === 1249) g.reset(r.pick([undefined, 'rest', Array(N).fill(NaN), Array.from({ length: N }, () => r.range(-1e3, 1e3))]));
    if (fr % 5000 === 3000) g.narrow('ageFree', 0, r.range(0, 1), 'a test narrowing');
    if (fr % 5000 === 4000) g.widen('ageFree');
    prev.set(g.applied);
    const d = r();
    const dt = d < 0.8 ? 0.016 : d < 0.95 ? r.range(0.001, 0.05) : d < 0.99 ? r.range(0.1, 0.25) : r.pick([0, NaN, Infinity, -1]);
    const before = g.log.counts[FORWARD];
    g.step(target, flags, dt);
    refused += g.log.counts[FORWARD] - before;
    const h2 = typeof dt === 'number' && dt > 0 ? Math.min(dt, 0.1) : 0;
    for (const i of ages) {
      const v = g.applied[i];
      assert.ok(v >= prev[i], `frame ${fr}: ${g.ids[i]} went down ${prev[i]} -> ${v}`);
      assert.ok(v - prev[i] <= C.vUp[i] * h2 * (1 + 1e-6) + 1e-12, `frame ${fr}: ${g.ids[i]} faster than vUp`);
      assert.ok(v >= C.min[i] && v <= C.max[i], `frame ${fr}: ${g.ids[i]} outside its range`);
    }
    for (let i = 0; i < N; i++) if (!C.fwd[i] && C.groupOf[i] === face && g.applied[i] !== prev[i]) { faceMoved++; break; }
  }
  assert.ok(refused > 100, `decreases were asked and refused (${refused})`);
  for (const i of ages) assert.ok(g.applied[i] > 0, `${g.ids[i]} grew (${g.applied[i]})`);
  // the face rests at its target between jumps, so it moves in a share of frames, not all; a frozen group would show
  // here as almost no movement and a hold in most frames
  assert.ok(faceMoved > FRAMES * 0.35, `the face kept moving: in ${faceMoved} of ${FRAMES} frames`);
  assert.ok(faceHeld <= FRAMES * 0.001, `the face group was held in only ${faceHeld} of ${FRAMES} frames (${chHeld} out-of-range steps held)`);
  // and in none of those did the whole face stand still (seed 99991 once froze it for 12 frames in a row, and for
  // good while that target was held: the next test)
  assert.equal(faceStill, 0, `the whole face stood still in ${faceStill} frames`);
});

test('the verifier\'s frozen face at seed 99991: held on the lid limit with the aging rows, the face reaches its target', () => {
  // the state the property run above reached at frame 21125 with RIG2_SEED=99991 on the round-3 governor: the lids on
  // their crossing line, AU1_L 0.60 short of its target, and nothing in the face moved for 600 of 600 frames
  const fx = FROZEN.seed99991;
  const g = createGovernor(agingTable({ yieldAge: true }), { debug: true });
  attachStandins(g);
  const C = g.compiled;
  const { target, flags, exact } = placeAt(g, fx);
  assert.ok(exact, 'the governor sits exactly at the recorded state');
  const members = Array.from(C.groups[C.groupOf[g.index('jawGap')]].members);
  assert.ok(members.includes(g.index('ageJaw')), 'the aging row is in the face group');
  const frozen = g.index(fx.frozen);
  g.step(target, flags, 0);
  const endAt = g.projected[frozen];
  assert.ok(endAt - g.applied[frozen] > 0.5, `${fx.frozen} starts far below its projected target`);
  const res = holdGroup(g, members, target, flags, 600);
  assert.ok(res.reached > 0 && res.reached <= 30, `the face reached its target on frame ${res.reached}`);
  assert.equal(res.still, 0, 'the face never stood still on the way');
  assert.ok(Math.abs(g.applied[frozen] - endAt) < 1e-9);
});
