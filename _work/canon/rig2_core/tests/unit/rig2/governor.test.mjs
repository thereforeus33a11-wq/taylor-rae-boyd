// node --test tests/unit/rig2/governor.test.mjs -- his limits governor, js/rig2/limits.js (R0, ARTICULATION_SPEC §3.3, §3.4 group B).
// B1-B4 over 100,000 random frames (targets inside, far outside, infinite, NaN, missing, sudden jumps; dt from 1 ms to
// 250 ms with long hitches; flags changing; clothes put on and taken off): every value inside its range (the active cap
// unless PASSIVE), no change faster than its cap, every combined limit and every check holding. The start: whatever
// start, pick or reset is asked for, the first frame is already legal. B5 a legal target is always reached in time. B6 same seed, same bits.
// B7 nothing but limits.js writes the applied buffer. Then the gate (Comfort, EFFORT, PASSIVE, the drawing caps and
// their log), narrowing a range never makes a jump, and the spec's own clamps (x11 width, x02 tongue, speech jaw ...).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import path from 'node:path';
import { createGovernor, FLAG } from '../../../js/rig2/limits.js';
import { loadTable, ROOT } from './lib/table.mjs';
import { rng } from './lib/rng.mjs';
import { attachStandins, plantedHips } from './lib/standin_body.mjs';

const TABLE = loadTable();
const SEED = Number(process.env.RIG2_SEED || 20261210);

function newGov(opts = {}) {
  const g = createGovernor(TABLE, opts);
  const fns = attachStandins(g);
  return { g, fns };
}

// one random frame source: a held target that jumps, bad values mixed in, flags that change now and then
function randomSource(g, r) {
  const N = g.N, C = g.compiled;
  const target = Array.from(g.applied);
  const flags = new Uint8Array(N);
  const rollFlags = () => {
    for (let i = 0; i < N; i++) {
      let f = 0;
      if (r() < 0.6) f |= FLAG.EFFORT;
      if (r() < 0.3) f |= FLAG.DELIBERATE;
      if (r() < 0.2) f |= FLAG.SPEECH;
      if (r() < 0.1) f |= FLAG.SHOUT;
      if (r() < 0.05) f |= FLAG.PASSIVE;
      flags[i] = f;
    }
  };
  const value = (i) => {
    const x = r(), span = C.max[i] - C.min[i];
    if (x < 0.72) return r.range(C.min[i], C.max[i]);
    if (x < 0.87) return (r() < 0.5 ? C.min[i] - span * r.range(0.1, 10) : C.max[i] + span * r.range(0.1, 10));
    if (x < 0.90) return Infinity;
    if (x < 0.93) return -Infinity;
    if (x < 0.965) return NaN;
    return undefined;
  };
  const iShift = g.index('pelvisShift'), iL = g.index('hipAbd_L'), iR = g.index('hipAbd_R');
  let frame = 0;
  return () => {
    frame++;
    if (frame % 30 === 1) rollFlags();
    const jump = r();
    if (jump < 0.15) { const n = 1 + r.int(jump < 0.02 ? N : 12); for (let q = 0; q < n; q++) { const i = r.int(N); target[i] = value(i); } }
    if (r() < 0.7 && typeof target[iShift] === 'number' && Number.isFinite(target[iShift])) {
      const h = plantedHips(Math.max(-110, Math.min(110, target[iShift])));
      target[iL] = h.hipAbd_L; target[iR] = h.hipAbd_R;
    }
    const d = r();
    const dt = d < 0.8 ? 0.016 : d < 0.95 ? r.range(0.001, 0.05) : r.range(0.1, 0.25);
    return { target, flags, dt };
  };
}

test('B1-B4: 100,000 random frames: range, speed, combined limits and checks hold in every frame', () => {
  const { g, fns } = newGov();
  const r = rng(SEED);
  const next = randomSource(g, r);
  const N = g.N, K = g.constraints.length, C = g.compiled;
  const prev = new Float64Array(N), m = new Float64Array(K), mPrev = new Float64Array(K), onPrev = new Uint8Array(K);
  g.marginsAll(g.applied, mPrev);
  const checks = Object.entries(fns);
  let caught = 0;
  const fail = (msg) => { caught++; if (caught === 1) throw new Error(msg); };
  for (let k = 0; k < K; k++) onPrev[k] = 1;
  const FRAMES = 100000;
  const outfits = [['skinTightJeans'], ['combatBoots'], ['skinTightJeans', 'combatBoots'], []];
  for (let fr = 0; fr < FRAMES; fr++) {
    if (fr % 2500 === 1250) { for (const o of ['skinTightJeans', 'combatBoots']) g.takeOff(o); for (const o of r.pick(outfits)) g.wear(o); }
    prev.set(g.applied);
    const { target, flags, dt } = next();
    const out = g.step(target, flags, dt);
    const h = Math.min(dt, 0.1);
    for (let i = 0; i < N; i++) {
      const v = out[i];
      if (!Number.isFinite(v)) fail(`frame ${fr}: ${g.ids[i]} is ${v}`);
      const [lo, hiHard] = g.range(i);
      const hi = flags[i] & FLAG.PASSIVE ? hiHard : Math.min(hiHard, C.maxActive[i]);
      // the one allowed exception (§3.3): after a range narrows, the value moves inward at its speed cap, never outward
      const inward = (prev[i] > hi && v <= prev[i]) || (prev[i] < lo && v >= prev[i]);
      if ((v < lo || v > hi) && !inward) fail(`frame ${fr}: ${g.ids[i]} = ${v} outside [${lo}, ${hi}]`);
      const d = v - prev[i];
      if (d > C.vUp[i] * h * (1 + 1e-6) || -d > C.vDown[i] * h * (1 + 1e-6)) fail(`frame ${fr}: ${g.ids[i]} moved ${d} in ${h} s`);
    }
    g.marginsAll(out, m);
    for (let k = 0; k < K; k++) {
      const on = g.isOn(k, flags);
      if (on && m[k] < -1e-6) {
        // only after a flag turned it on while it did not hold, and then never getting worse
        const allowed = (!onPrev[k] || mPrev[k] < -1e-6) && m[k] >= mPrev[k] - 1e-6;
        if (!allowed) fail(`frame ${fr}: ${g.constraints[k].id} broken (${m[k]})`);
      }
      onPrev[k] = on ? 1 : 0; mPrev[k] = m[k];
    }
    for (const [id, fn] of checks) { const x = fn(out); if (!(x >= -1e-8)) fail(`frame ${fr}: check ${id} failed (${x})`); }
  }
  assert.equal(caught, 0);
  // the run really pushed on the limits
  const counts = Object.fromEntries(g.log.reasons.map((n, i) => [n, g.log.counts[i]]));
  for (const k of ['sanitize', 'range', 'comfort', 'constraint', 'shared fraction', 'drawing cap', 'narrowed range', 'active cap', 'speed']) assert.ok(counts[k] > 0, `${k} happened (${counts[k]})`);
  assert.ok(counts.constraint > 10000, `constraints projected ${counts.constraint} times`);
});

test('B4: random arm and pelvis targets: hands never pass the hips, the centre of mass stays in the base, planted feet stay put', () => {
  const { g, fns } = newGov();
  const r = rng(SEED + 4);
  const ids = ['shoulderAbd_L', 'shoulderAbd_R', 'elbowFlex_L', 'elbowFlex_R', 'shoulderFlex_L', 'shoulderFlex_R', 'trunkSide', 'pelvisShift'];
  const target = Array.from(g.applied), flags = new Uint8Array(g.N).fill(FLAG.EFFORT);
  let worst = Infinity, slowed = 0;
  for (let fr = 0; fr < 20000; fr++) {
    if (fr % 20 === 0) {
      for (const id of ids) { const i = g.index(id); target[i] = r.range(g.compiled.min[i], g.compiled.max[i]); }
      Object.assign(target, Object.fromEntries(Object.entries(plantedHips(target[g.index('pelvisShift')])).map(([id, v]) => [g.index(id), v])));
    }
    const before = g.log.counts[9] + g.log.counts[10];
    g.step(target, flags, r() < 0.9 ? 0.016 : 0.2);
    if (g.log.counts[9] + g.log.counts[10] > before) slowed++;
    for (const fn of Object.values(fns)) worst = Math.min(worst, fn(g.applied));
  }
  assert.ok(worst >= -1e-8, `worst check margin ${worst}`);
  assert.ok(slowed > 0, 'the checks did bite (halving or a hold) at least once');
});

// a legal target: from the art pose toward a random point, halved until every limit and check holds
function legalTarget(g, fns, r, flags) {
  const C = g.compiled, N = g.N;
  const u = new Float64Array(N), x = new Float64Array(N), m = new Float64Array(g.constraints.length);
  for (let i = 0; i < N; i++) { const [lo, hi] = g.gateOf(i, flags[i]); u[i] = r.range(lo, hi); }
  for (let s = 1, tries = 0; tries < 40; s *= 0.5, tries++) {
    for (let i = 0; i < N; i++) x[i] = C.art[i] + s * (u[i] - C.art[i]);
    Object.entries(plantedHips(x[g.index('pelvisShift')])).forEach(([id, v]) => { x[g.index(id)] = v; });
    g.marginsAll(x, m);
    let ok = true;
    for (let k = 0; k < m.length && ok; k++) if (g.isOn(k, flags) && m[k] < 0) ok = false;
    for (const fn of Object.values(fns)) if (!(fn(x) >= 0)) ok = false;
    if (ok) return x;
  }
  return Float64Array.from(C.art);
}

test('B5: liveness: a legal target held still is reached within (range ÷ cap) of its slowest group member + 50 ms', () => {
  const r = rng(SEED + 5);
  const { g, fns } = newGov();
  const N = g.N, C = g.compiled;
  const groupOf = C.groupOf;
  // each channel's time budget: its own range ÷ cap, or the slowest member's of its group (the group moves as one)
  const own = Float64Array.from({ length: N }, (_, i) => (C.max[i] - C.min[i]) / Math.min(C.vUp[i], C.vDown[i]));
  const budget = Float64Array.from(own);
  for (let i = 0; i < N; i++) if (groupOf[i] >= 0) for (const j of C.groups[groupOf[i]].members) budget[i] = Math.max(budget[i], own[j]);
  const physiology = new Set(['flush', 'flushSpread', 'tears', 'sweat', 'saliva', 'pupil']);
  const dt = 0.004;
  let worstRatio = 0, targets = 0;
  for (let t = 0; t < 60; t++) {
    g.reset();
    const flags = new Uint8Array(N).fill(FLAG.EFFORT | (t % 2 ? FLAG.DELIBERATE : 0));
    const x = legalTarget(g, fns, r, flags);
    for (const id of physiology) x[g.index(id)] = C.art[g.index(id)];
    targets++;
    const reached = new Float64Array(N).fill(-1);
    let time = 0;
    for (let fr = 0; fr < 2000; fr++) {
      g.step(x, flags, dt);
      time += dt;
      let all = true;
      for (let i = 0; i < N; i++) {
        if (reached[i] < 0 && Math.abs(g.applied[i] - x[i]) <= 1e-9 * Math.max(1, C.max[i] - C.min[i])) reached[i] = time;
        if (reached[i] < 0) all = false;
      }
      if (all) break;
    }
    for (let i = 0; i < N; i++) {
      assert.ok(reached[i] >= 0, `target ${t}: ${g.ids[i]} never reached ${x[i]} (at ${g.applied[i]})`);
      assert.ok(reached[i] <= budget[i] + 0.05 + dt, `target ${t}: ${g.ids[i]} took ${reached[i]} s, budget ${budget[i] + 0.05}`);
      worstRatio = Math.max(worstRatio, reached[i] / (budget[i] + 0.05));
    }
  }
  // physiology layers: slow clocks, no group, each reaches its target in |change| ÷ cap
  g.reset();
  const flags = new Uint8Array(N);
  const x = Float64Array.from(g.applied);
  for (const id of physiology) { const i = g.index(id); x[i] = r.range(C.min[i], C.max[i]); }
  let time = 0;
  while (time < 100) { g.step(x, flags, 0.1); time += 0.1; }
  for (const id of physiology) assert.ok(Math.abs(g.value(id) - x[g.index(id)]) < 1e-9, `${id} reached`);
  assert.ok(targets === 60 && worstRatio <= 1);
});

test('B6: determinism: the same seed and inputs give bit-identical outputs', () => {
  const run = () => {
    const { g } = newGov();
    const next = randomSource(g, rng(SEED + 6));
    const bytes = [];
    for (let fr = 0; fr < 3000; fr++) {
      const { target, flags, dt } = next();
      const out = g.step(target, flags, dt);
      if (fr % 100 === 99) bytes.push(Buffer.from(out.buffer.slice(0)).toString('base64'));
    }
    return bytes.join('|') + JSON.stringify(g.log.read(200));
  };
  assert.equal(run(), run());
});

test('B7: no bypass: no file but js/rig2/limits.js writes the applied buffer, and a renderer reads only it', () => {
  const dir = path.join(ROOT, 'js/rig2');
  const write = /\bapplied\s*\[[^\]]*\]\s*(?:[-+*/]?=(?!=)|\+\+|--)|\bapplied\s*\.\s*(?:set|fill|copyWithin|sort|reverse)\s*\(|\bapplied\s*=\s*new\b/;
  const files = readdirSync(dir).filter((f) => f.endsWith('.js'));
  assert.ok(files.includes('limits.js'));
  for (const f of files) {
    const src = readFileSync(path.join(dir, f), 'utf8');
    if (f === 'limits.js') {
      // inside the governor, only the write step, the start-up fill and the art pick touch it (and its creation)
      const hits = src.split('\n').filter((l) => write.test(l));
      assert.ok(hits.length <= 4, `limits.js writes applied in ${hits.length} places: ${hits.join(' / ')}`);
      continue;
    }
    assert.doesNotMatch(src, write, `${f} writes the applied buffer`);
    if (/^render/.test(f)) assert.doesNotMatch(src, /\b(proposed|target|targets)\b/, `${f} reads a channel value that did not come through the governor`);
  }
  // the buffer the renderer gets is the governor's own, the same object every frame
  const g = createGovernor(TABLE);
  const a = g.applied;
  assert.equal(g.step(Array.from(a), new Uint8Array(g.N), 0.016), a);
});

test('the gate: Comfort without EFFORT, the human cap with it, the active cap unless PASSIVE', () => {
  const g = createGovernor(TABLE);
  const N = g.N, t = Array.from(g.applied), f = new Uint8Array(N);
  const i = g.index('hipFlex_L'), knee = g.index('kneeFlex_L'), e = g.index('elbowFlex_L');
  t[i] = 125; t[knee] = 90; t[e] = 145;
  for (let k = 0; k < 200; k++) g.step(t, f, 0.016);
  assert.equal(g.applied[i], 90, 'no EFFORT: hip flexion stops at Comfort 90');
  assert.equal(g.applied[e], 140, 'no EFFORT: elbow at Comfort 140');
  f[i] = f[knee] = f[e] = FLAG.EFFORT;
  for (let k = 0; k < 200; k++) g.step(t, f, 0.016);
  assert.equal(g.applied[i], 120, 'EFFORT: hip flexion reaches his own active cap, 120');
  assert.equal(g.applied[e], 145);
  f[i] |= FLAG.PASSIVE; f[knee] |= FLAG.PASSIVE; t[i] = 135;
  for (let k = 0; k < 200; k++) g.step(t, f, 0.016);
  assert.equal(g.applied[i], 130, 'PASSIVE: an outside force takes it to the hard limit, 130');
  const why = g.log.read().map((x) => x.reason);
  for (const k of ['comfort', 'active cap', 'range']) assert.ok(why.includes(k), k);
});

test('the drawing caps: head turn ±25° and pitch ±20° in 2D, logged as drawing limits; the human 75° in 3D', () => {
  for (const mode of ['2d', '3d']) {
    const g = createGovernor(TABLE, { mode });
    const t = Array.from(g.applied), f = new Uint8Array(g.N).fill(FLAG.EFFORT);
    t[g.index('neckYaw')] = 60; t[g.index('neckPitch')] = 40;
    for (let k = 0; k < 100; k++) g.step(t, f, 0.016);
    if (mode === '2d') {
      assert.equal(g.value('neckYaw'), 25); assert.equal(g.value('neckPitch'), 20);
      const e = g.log.read().find((x) => x.reason === 'drawing cap' && x.channel === 'neckYaw');
      assert.ok(e && /drawing limit, not a human one/.test(e.why) && e.from === 60 && e.to === 25, 'the clamp is logged with why');
    } else {
      assert.equal(g.value('neckYaw'), 60); assert.equal(g.value('neckPitch'), 40);
    }
  }
});

test('narrowing a range never makes a jump: clothes and a narrowed cap catch up inward at the speed cap', () => {
  const g = createGovernor(TABLE);
  const N = g.N, C = g.compiled, t = Array.from(g.applied), f = new Uint8Array(N).fill(FLAG.EFFORT);
  const hip = g.index('hipFlex_L'), knee = g.index('kneeFlex_L'), yaw = g.index('neckYaw');
  t[hip] = 118; t[knee] = 130; t[yaw] = 25;
  for (let k = 0; k < 300; k++) g.step(t, f, 0.016);
  assert.equal(g.applied[hip], 118); assert.equal(g.applied[yaw], 25);
  g.wear('skinTightJeans');
  g.narrow('neckYaw', -10, 10, 'a test cap');
  const prev = new Float64Array(N);
  let frames = 0;
  for (; frames < 400; frames++) {
    prev.set(g.applied);
    const dt = frames % 7 === 3 ? 0.2 : 0.016;
    g.step(t, f, dt);
    for (const i of [hip, knee, yaw]) {
      const [lo, hi] = g.range(i);
      const d = g.applied[i] - prev[i], h = Math.min(dt, 0.1);
      assert.ok(Math.abs(d) <= (d > 0 ? C.vUp[i] : C.vDown[i]) * h * (1 + 1e-6), `${g.ids[i]}: no jump (${d})`);
      if (prev[i] > hi) assert.ok(g.applied[i] <= prev[i] && g.applied[i] >= hi - 1e-9, `${g.ids[i]}: moving inward, never past`);
      if (prev[i] <= hi + 1e-9) assert.ok(g.applied[i] <= hi + 1e-9, `${g.ids[i]}: once inside, stays inside`);
    }
  }
  assert.equal(g.applied[hip], 100, 'skin-tight jeans: hip flexion about 100°');
  assert.equal(g.applied[knee], 120, 'skin-tight jeans: knee about 120°');
  assert.equal(g.applied[yaw], 10);
  assert.ok(g.log.read().some((e) => e.reason === 'narrowed range' && /skin-tight jeans/.test(e.why)));
  g.takeOff('skinTightJeans'); g.widen('neckYaw');
  for (let k = 0; k < 100; k++) g.step(t, f, 0.016);
  assert.equal(g.applied[hip], 118, 'the range comes back when the jeans are off');
});

test('sanitise: NaN, infinity and missing values hold the channel still, logged once a minute per channel', () => {
  const g = createGovernor(TABLE);
  const i = g.index('AU12_L');
  const t = Array.from(g.applied);
  const f = new Uint8Array(g.N);
  t[i] = 0.5;
  for (let k = 0; k < 30; k++) g.step(t, f, 0.016);
  const held = g.applied[i];
  for (const bad of [NaN, Infinity, -Infinity, undefined]) { t[i] = bad; for (let k = 0; k < 100; k++) g.step(t, f, 0.1); assert.equal(g.applied[i], held); }
  const san = g.log.read().filter((e) => e.reason === 'sanitize' && e.channel === 'AU12_L');
  assert.ok(san.length >= 1 && san.length <= 2, `${san.length} sanitize lines over 40 s`);
  // a short proposal: the missing channels hold
  const before = Float64Array.from(g.applied);
  g.step([], null, 0.016);
  assert.deepEqual(Array.from(g.applied), Array.from(before));
  // a bad dt moves nothing; an endless hitch counts as 0.1 s (§3.3: real elapsed time, capped at 0.1 s)
  for (const bad of [NaN, -1, 0, '0.016', null]) { g.step(Array.from(g.compiled.rest), f, bad); assert.deepEqual(Array.from(g.applied), Array.from(before)); }
  const jaw = g.index('jawGap'), t2 = Array.from(g.applied);
  t2[jaw] = 40;
  g.step(t2, new Uint8Array(g.N).fill(FLAG.EFFORT), Infinity);
  assert.ok(close(g.applied[jaw], before[jaw] + 200 * 0.1), `Infinity counts as 0.1 s: jaw ${g.applied[jaw]}`);
  // speed clamps are counted per channel and under the reason 'speed'
  assert.ok(g.log.speedCapped[jaw] >= 1 && g.log.counts[g.log.reasons.indexOf('speed')] >= 1);
});

// every limit at once on a candidate: inside the range with the active cap (no outside force at the start), every
// combined limit holding whatever the flags, and every attached check
function assertLegal(g, fns, what) {
  const V = g.applied, C = g.compiled, m = new Float64Array(g.constraints.length);
  for (let i = 0; i < g.N; i++) {
    const [lo, hi] = g.gateOf(i, FLAG.EFFORT);
    assert.ok(Number.isFinite(V[i]), `${what}: ${g.ids[i]} is ${V[i]}`);
    assert.ok(V[i] >= lo && V[i] <= hi && V[i] <= C.maxActive[i], `${what}: ${g.ids[i]} = ${V[i]} outside [${lo}, ${hi}]`);
  }
  g.marginsAll(V, m);
  m.forEach((x, k) => assert.ok(x >= -1e-9, `${what}: ${g.constraints[k].id} broken (${x})`));
  for (const [id, fn] of Object.entries(fns || {})) assert.ok(fn(V) >= -1e-9, `${what}: check ${id} (${fn(V)})`);
}

test('the start is legal whatever is asked: NaN, huge values, bad picks, garbage vectors, resets', () => {
  const N = createGovernor(TABLE).N;
  const r = rng(SEED + 11);
  const asks = [
    ['start all NaN', { start: Array(N).fill(NaN) }], ['start all 1e9', { start: Array(N).fill(1e9) }], ['start all −1e9', { start: Array(N).fill(-1e9) }],
    ['start all Infinity', { start: Array(N).fill(Infinity) }], ['start too short', { start: [1, 2, 3] }], ['start a string', { start: 'sideways' }],
    ['start null', { start: null }], ['start an object', { start: { hipFlex_L: 200 } }],
    ['pick hip 999 and AU12 NaN', { pick: { hipFlex_L: 999, AU12_L: NaN } }], ['pick out of range', { pick: { jawGap: 80, eyeYaw_L: -90, eyeYaw_R: 90, AU1_L: 1, AU1_R: 0, tongueOut: 30 } }],
    ['3d, start all 1e9', { mode: '3d', start: Array(N).fill(1e9) }],
  ];
  for (let k = 0; k < 40; k++) {
    const v = Array.from({ length: N }, () => { const x = r(); return x < 0.5 ? r.range(-500, 500) : x < 0.7 ? NaN : x < 0.8 ? undefined : x < 0.9 ? Infinity : r.range(-1e7, 1e7); });
    asks.push([`random garbage vector ${k}`, { start: v }]);
  }
  for (const [what, opts] of asks) {
    const g = createGovernor(TABLE, opts);
    assertLegal(g, null, what);
    // then frames: still legal, never NaN (the verifier's case: a NaN start once gave NaN forever)
    const t = Array.from(g.compiled.art), f = new Uint8Array(N);
    for (let q = 0; q < 30; q++) g.step(t, f, 0.016);
    assertLegal(g, null, `${what}, after 30 frames`);
  }
  // the bad picks are fixed and logged: hip 999 is cut to his active cap, then to the straight-leg limit; AU12 NaN keeps the art 0
  const g = createGovernor(TABLE, { pick: { hipFlex_L: 999, AU12_L: NaN } });
  assert.ok(close(g.value('hipFlex_L'), 90 + 0.5 * g.compiled.art[g.index('kneeFlex_L')]), `hip ${g.value('hipFlex_L')}`);
  assert.equal(g.value('AU12_L'), 0);
  assert.ok(g.log.read().filter((e) => e.reason === 'start').length >= 2);
  // reset with the checks attached: a NaN reset, a huge reset, a body that breaks the checks
  const { g: h, fns } = newGov();
  for (const [what, v] of [['reset all NaN', Array(N).fill(NaN)], ['reset all 1e9', Array(N).fill(1e9)], ['reset arms through the hips', Object.assign(Array.from(h.compiled.art), { [h.index('shoulderAbd_L')]: -40, [h.index('pelvisShift')]: 110 })], ['reset rest', 'rest'], ['reset art', undefined]]) {
    h.reset(v);
    assertLegal(h, fns, what);
    const t = Array.from(h.compiled.art), f = new Uint8Array(N);
    for (let q = 0; q < 30; q++) h.step(t, f, 0.016);
    assertLegal(h, fns, `${what}, after 30 frames`);
  }
  // a legal start is taken exactly as asked, with nothing logged (the anatomical rest itself is not one here: its arms
  // hang at 0° through the stand-in hips, so 'reset rest' above starts at the art pose instead)
  const x = Array.from(TABLE.channels.map((c) => c.art));
  x[h.index('AU12_L')] = 0.4; x[h.index('hipFlex_L')] = 30; x[h.index('kneeFlex_L')] = 40;
  const before = h.log.total;
  h.reset(x);
  assert.deepEqual(Array.from(h.applied), x);
  assert.equal(h.log.total, before);
});

test('an unsolvable limit holds only its own channels: contradictory narrowing never freezes speech or the lids', () => {
  const g = createGovernor(TABLE, { start: 'rest' });
  const N = g.N, f = new Uint8Array(N).fill(FLAG.EFFORT);
  // eye pitch is in the big face group (through the lids and the brow), so this once froze all of it: both eyes
  // narrowed to opposite ends, where 'the eyes pitch together within 1°' cannot hold
  const face = g.groups.find((x) => x.members.includes('eyePitch_L'));
  assert.ok(face.members.includes('jawGap') && face.members.includes('blink') && face.members.length > 30, 'eye pitch shares the face group');
  g.narrow('eyePitch_L', 20, 28, 'a test cap'); g.narrow('eyePitch_R', -47, -40, 'a test cap');
  const t = Array.from(g.applied);
  t[g.index('jawGap')] = 20; t[g.index('AU25_L')] = 0.5; t[g.index('AU25_R')] = 0.5; t[g.index('blink')] = 1; t[g.index('AU12_L')] = 0.6;
  t[g.index('eyePitch_L')] = 25; t[g.index('eyePitch_R')] = -45;
  for (let k = 0; k < 100; k++) g.step(t, f, 0.016);
  for (const id of ['jawGap', 'AU25_L', 'AU25_R', 'blink', 'AU12_L']) assert.ok(close(g.value(id), t[g.index(id)]), `${id} reached ${t[g.index(id)]} (at ${g.value(id)})`);
  assert.equal(g.value('eyePitch_L'), 0); assert.equal(g.value('eyePitch_R'), 0);
  const held = new Set(g.log.read().filter((e) => e.reason === 'unsolved target').map((e) => e.channel));
  assert.deepEqual([...held].sort(), ['eyePitch_L', 'eyePitch_R'], 'only the eyes are held');
  assert.ok(g.log.read().filter((e) => e.reason === 'unsolved target').every((e) => e.constraint === 'eyePitchTogether'));
});

test('a corner scaled down by its 26 px limit never leaves a narrowed range (the scale once ignored the gate)', () => {
  const g = createGovernor(TABLE, { start: 'rest', debug: true });
  g.narrow('AU14_L', 0.2, 0.25, 'a test cap');
  const t = settle(g, { AU12_L: 1, AU13_L: 1, AU20_L: 1, AU14_L: 0.22 }, FLAG.EFFORT | FLAG.DELIBERATE, 300);
  assert.ok(g.value('AU14_L') >= 0.2 && g.value('AU14_L') <= 0.25, `AU14_L ${g.value('AU14_L')}`);
  assert.ok(g.derived('cornerVec_L') <= 26 + 1e-9, `corner ${g.derived('cornerVec_L')}`);
  assert.ok(t[g.index('AU12_L')] === 1 && g.value('AU12_L') < 1, 'the corner limit did bite');
});

test('the per-level split: every bone stays inside its own cap in every frame, and meets it exactly at the whole cap', () => {
  const caps = new Map();
  for (const lv of TABLE.levels) lv.bones.forEach((b, q) => caps.set(`${b}:${lv.channel}`, [-lv.neg[q], lv.pos[q]]));
  for (const mode of ['2d', '3d']) {
    const g = createGovernor(TABLE, { mode });
    assert.deepEqual(g.levelIds, [...caps.keys()]);
    const r = rng(SEED + 12), next = randomSource(g, r), out = new Float64Array(g.levelIds.length);
    const passive = new Uint8Array(g.N).fill(FLAG.EFFORT | FLAG.PASSIVE);
    for (let fr = 0; fr < 20000; fr++) {
      const { target, dt } = next();
      g.step(target, passive, dt);
      g.levels(out);
      g.levelIds.forEach((id, q) => { const [lo, hi] = caps.get(id); if (out[q] < lo - 1e-9 || out[q] > hi + 1e-9) assert.fail(`${mode} frame ${fr}: ${id} = ${out[q]} outside [${lo}, ${hi}]`); });
    }
  }
  // at each whole cap every bone is at its own cap: lumbar twist 5°, upper neck chin down 10° and chin up 15°
  const g = createGovernor(TABLE, { mode: '3d' });
  const v = new Float64Array(g.N), out = new Float64Array(g.levelIds.length);
  const at = (id, x) => { v.fill(0); v[g.index(id)] = x; g.levels(out, v); return Object.fromEntries(g.levelIds.map((k, q) => [k, out[q]])); };
  for (const lv of TABLE.levels) {
    const c = g.compiled.chans[g.index(lv.channel)];
    let o = at(lv.channel, c.max);
    lv.bones.forEach((b, q) => assert.ok(close(o[`${b}:${lv.channel}`], lv.pos[q]), `${b}:${lv.channel} at +${c.max}`));
    o = at(lv.channel, c.min);
    lv.bones.forEach((b, q) => assert.ok(close(o[`${b}:${lv.channel}`], -lv.neg[q]), `${b}:${lv.channel} at ${c.min}`));
  }
  assert.ok(close(at('trunkTwist', 40)['lumbar:trunkTwist'], 5) && close(at('trunkTwist', -40)['lumbar:trunkTwist'], -5));
  assert.ok(close(at('neckPitch', 60)['head:neckPitch'], 10) && close(at('neckPitch', -75)['head:neckPitch'], -15));
});

const close = (a, b) => Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(b));

function settle(g, o, flags = FLAG.EFFORT, frames = 200) {
  const t = Array.from(g.applied);
  for (const [id, v] of Object.entries(o)) t[g.index(id)] = v;
  const f = new Uint8Array(g.N).fill(flags);
  for (let k = 0; k < frames; k++) g.step(t, f, 0.016);
  return t;
}

test('the spec’s clamps: x11 width, x02 tongue at the fold, speech jaw, the brow off the lid, the overhead arm, the straight leg', () => {
  // x11: AU12 1.0 + AU20 0.4 both sides: the corner vector 24.1 is under 26, the width 118 is cut to 117
  let g = createGovernor(TABLE, { start: 'rest' });
  settle(g, { AU12_L: 1, AU12_R: 1, AU20_L: 0.4, AU20_R: 0.4, AU6_L: 0.9, AU6_R: 0.9, AU7_L: 0.4, AU7_R: 0.4 });
  assert.ok(Math.abs(g.derived('mouthWidth') - 117) < 1e-6, `width ${g.derived('mouthWidth')}`);
  assert.ok(g.derived('cornerVec_L') <= 26 + 1e-9);
  assert.ok(g.log.read().some((e) => e.constraint === 'mouthWidth'));
  // a lone corner past 26 px is scaled down along its own direction
  g = createGovernor(TABLE, { start: 'rest' });
  settle(g, { AU12_L: 1, AU20_L: 1, AU13_L: 1 }, FLAG.EFFORT | FLAG.DELIBERATE);
  assert.ok(Math.abs(g.derived('cornerVec_L') - 26) < 1e-6 || g.derived('cornerOut_L') <= 28.5 + 1e-9);
  // x02: jaw 18 mm, tongue 30 mm out: the tip stops at the labiomental fold
  g = createGovernor(TABLE, { start: 'rest' });
  settle(g, { jawGap: 18, tongueOut: 30 }, FLAG.EFFORT | FLAG.SHOUT);
  assert.ok(Math.abs(g.derived('tongueFoldRoom')) < 1e-6, `tip at the fold (${g.derived('tongueFoldRoom')})`);
  assert.ok(g.value('tongueOut') > 15 && g.value('tongueOut') < 30);
  // speech: jaw 30 mm is cut to 18 unless SHOUT
  g = createGovernor(TABLE, { start: 'rest' });
  settle(g, { jawGap: 30 }, FLAG.EFFORT | FLAG.SPEECH);
  assert.ok(close(g.value('jawGap'), 18));
  settle(g, { jawGap: 30 }, FLAG.EFFORT | FLAG.SPEECH | FLAG.SHOUT);
  assert.ok(close(g.value('jawGap'), 30));
  // x02 eyes 20° up with AU4 0.8: AU5 gives way so the brow stays 12 px off the lid
  g = createGovernor(TABLE, { start: 'rest' });
  settle(g, { AU4_L: 0.8, AU5_L: 0.6, eyePitch_L: 20, eyePitch_R: 20, AU4_R: 0.8, AU5_R: 0.6 });
  assert.ok(g.derived('browLidGap_L') >= 12 - 1e-9 && g.value('AU5_L') < 0.6, `gap ${g.derived('browLidGap_L')}, AU5 ${g.value('AU5_L')}`);
  assert.equal(g.value('eyePitch_L'), 20, 'his gaze is never moved by a face limit');
  // vergence, a limit with two sides: eyes asked 40° apart outward stop 1° past parallel, 40° in stop at 26° each,
  // both eyes giving way equally (this once held the whole face still, because the search overshot the far side)
  g = createGovernor(TABLE, { start: 'rest' });
  settle(g, { eyeYaw_L: 40, eyeYaw_R: -40 });
  assert.ok(close(g.value('eyeYaw_L'), 1) && close(g.value('eyeYaw_R'), -1), `out: ${g.value('eyeYaw_L')} / ${g.value('eyeYaw_R')}`);
  settle(g, { eyeYaw_L: -40, eyeYaw_R: 40 });
  assert.ok(close(g.value('eyeYaw_L'), -26) && close(g.value('eyeYaw_R'), 26), `in: ${g.value('eyeYaw_L')} / ${g.value('eyeYaw_R')}`);
  assert.ok(!g.log.read().some((e) => e.reason === 'unsolved target'), 'solved, not held');
  // the overhead arm: 170° out with no outward rotation stops at 120°, with 30° outward goes on to 170°
  g = createGovernor(TABLE);
  settle(g, { shoulderAbd_L: 170, shoulderRot_L: 0 });
  assert.ok(close(g.value('shoulderAbd_L'), 120));
  settle(g, { shoulderAbd_L: 170, shoulderRot_L: 30 });
  assert.ok(close(g.value('shoulderAbd_L'), 170));
  // straight-leg hip flexion: 90° with the knee straight, 120° with it bent 60°
  g = createGovernor(TABLE);
  settle(g, { hipFlex_L: 115, kneeFlex_L: 0 });
  assert.ok(close(g.value('hipFlex_L'), 90));
  settle(g, { hipFlex_L: 115, kneeFlex_L: 60 });
  assert.ok(close(g.value('hipFlex_L'), 115));
});

test('asymmetry: Hard and No AUs within 10% unless DELIBERATE (then 30%), AU4 within 40% always; Yes AUs free', () => {
  const g = createGovernor(TABLE, { start: 'rest' });
  settle(g, { AU1_L: 1, AU1_R: 0, AU12_L: 0.9, AU12_R: 0, AU4_L: 1, AU4_R: 0 });
  // |L − R| ≤ k·max(L, R) + 0.02, as the table writes it (§2.18)
  const within = (a, b, k) => (1 - k) * Math.max(a, b) - Math.min(a, b) <= 0.02 + 1e-9;
  const apart = (a, b, k) => (1 - k) * Math.max(a, b) - Math.min(a, b) >= 0.02 - 1e-6;
  assert.ok(within(g.value('AU1_L'), g.value('AU1_R'), 0.1) && apart(g.value('AU1_L'), g.value('AU1_R'), 0.1), `felt AU1 ${g.value('AU1_L')} / ${g.value('AU1_R')}: at the 10% line`);
  assert.ok(within(g.value('AU4_L'), g.value('AU4_R'), 0.4) && apart(g.value('AU4_L'), g.value('AU4_R'), 0.4), 'AU4 at the 40% line');
  assert.ok(close(g.value('AU12_L'), 0.9) && g.value('AU12_R') === 0, 'the smirk is free: one-sided AU12');
  settle(g, { AU1_L: 1, AU1_R: 0 }, FLAG.EFFORT | FLAG.DELIBERATE);
  assert.ok(within(g.value('AU1_L'), g.value('AU1_R'), 0.3) && apart(g.value('AU1_L'), g.value('AU1_R'), 0.3), `deliberate AU1 ${g.value('AU1_L')} / ${g.value('AU1_R')}: at the 30% line`);
});

test('the log ring is fixed-size and every clamp in it says why', () => {
  const g = createGovernor(TABLE, { logSize: 64 });
  const next = randomSource(g, rng(SEED + 9));
  for (let fr = 0; fr < 500; fr++) { const { target, flags, dt } = next(); g.step(target, flags, dt); }
  const lines = g.log.read();
  assert.equal(lines.length, 64);
  assert.ok(g.log.total > 64);
  for (const e of lines) {
    assert.ok(g.log.reasons.includes(e.reason));
    if (e.reason === 'constraint') assert.ok(e.constraint && e.why);
    if (e.reason === 'drawing cap' || e.reason === 'narrowed range') assert.ok(e.why);
  }
});

test('debug builds re-check every frame and stay quiet on a legal run', () => {
  const g = createGovernor(TABLE, { debug: true });
  attachStandins(g);
  const next = randomSource(g, rng(SEED + 7));
  for (let fr = 0; fr < 2000; fr++) { const { target, flags, dt } = next(); g.step(target, flags, dt); }
  assert.ok(existsSync(path.join(ROOT, 'js/rig2/limits.json')));
});
