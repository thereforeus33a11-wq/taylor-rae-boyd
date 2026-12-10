// node --test tests/unit/rig2/r0b_governor.test.mjs -- R0b in the governor: the body-life rows (BODY_LIFE_SPEC §5,
// §2.15), the MINOR hold (§1.5) and softDepth in the collision checks (§2.8). Every new channel stays inside its range
// and its speed caps in random runs from new seeds; the condition rows keep their per-day caps over 30,000 frames;
// under MINOR his nipples and genital state never rise; softDepth reaches only a check's own regions and never past
// the dent cap; and without softDepth (or with it 0) every frame of R0's channels is bit for bit what R0's own
// governor gives, so every R0 test result stands.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { createGovernor, FLAG, REASONS } from '../../../js/rig2/limits.js';
import * as R0GOV from './lib/r0_frozen/limits.mjs';
import { loadTable, ROOT } from './lib/table.mjs';
import { rng } from './lib/rng.mjs';
import { attachStandins, standinChecks, plantedHips } from './lib/standin_body.mjs';

const TABLE = loadTable();
const R0TABLE = JSON.parse(readFileSync(path.join(ROOT, 'tests/unit/rig2/lib/r0_frozen/limits.json'), 'utf8'));
const SEED = Number(process.env.RIG2_SEED || 20261210);
const NEW_SEEDS = [SEED + 1001, SEED + 2002, SEED + 3003]; // seeds no R0 test uses
const HOLD = REASONS.indexOf('hold'), UNSOLVED = REASONS.indexOf('unsolved target'), MINORR = REASONS.indexOf('minor');
const LIFE = TABLE.bodyLife.channels;

// as R0's property test: a value outside its range at the last frame (a range just narrowed) must move inward by its
// full capped step unless the log names it as held this frame
function inwardAtSpeed(id, prev, v, lo, hi, vUp, vDown, h, held) {
  const above = prev > hi, below = prev < lo;
  if (!above && !below) return v < lo || v > hi ? `${id} = ${v} left [${lo}, ${hi}]` : '';
  const moved = above ? prev - v : v - prev;
  if (moved < -1e-12) return `${id} moved outward from ${prev} to ${v}`;
  const need = Math.min((above ? vDown : vUp) * h, above ? prev - hi : lo - prev);
  if (moved < need * (1 - 1e-9) - 1e-9 && !held) return `${id} moved inward ${moved} where its full step is ${need}`;
  return '';
}

// targets for every channel (R0's and the body-life rows): inside, far outside, infinite, NaN, missing; flags that
// change now and then, MINOR among them; frame times from 1 ms to 250 ms with long hitches
function lifeSource(g, r) {
  const N = g.N, C = g.compiled, N0 = TABLE.channels.length;
  const target = Array.from(g.applied), flags = new Uint8Array(N);
  let minor = false, frame = 0;
  const roll = () => {
    // MINOR: off for the first 12,000 frames, held for the next 10,000, then on and off every half second or so
    minor = frame >= 12000 && frame < 22000 ? true : frame >= 24000 ? r() < 0.4 : false;
    for (let i = 0; i < N; i++) {
      let f = 0;
      if (r() < 0.6) f |= FLAG.EFFORT;
      if (r() < 0.3) f |= FLAG.DELIBERATE;
      if (r() < 0.2) f |= FLAG.SPEECH;
      if (r() < 0.1) f |= FLAG.SHOUT;
      if (r() < 0.05) f |= FLAG.PASSIVE;
      if (minor) f |= FLAG.MINOR; // the controller stamps MINOR on every channel while it holds
      flags[i] = f;
    }
  };
  const value = (i) => {
    const x = r(), span = C.max[i] - C.min[i];
    if (x < 0.72) return r.range(C.min[i], C.max[i]);
    if (x < 0.87) return r() < 0.5 ? C.min[i] - span * r.range(0.1, 10) : C.max[i] + span * r.range(0.1, 10);
    if (x < 0.90) return Infinity;
    if (x < 0.93) return -Infinity;
    if (x < 0.965) return NaN;
    return undefined;
  };
  const iShift = g.index('pelvisShift'), iL = g.index('hipAbd_L'), iR = g.index('hipAbd_R');
  // a body-life row swings between its high end and its low end, keeping each target a little longer than it takes to
  // get there at its cap (a slow row whose target changed every few seconds would never reach its far end); now and
  // then the target is garbage for a few seconds instead
  const life = LIFE.map((c) => g.index(c.id));
  const up = new Uint8Array(life.length), until = new Float64Array(life.length);
  let lastDt = 0.016, clock = 0;
  return () => {
    if (frame % 30 === 0) roll();
    frame++;
    const jump = r();
    if (jump < 0.15) { const n = 1 + r.int(jump < 0.02 ? N0 : 12); for (let q = 0; q < n; q++) { const i = r.int(N0); target[i] = value(i); } }
    clock += lastDt;
    life.forEach((i, q) => {
      if (clock < until[q]) return;
      const span = C.max[i] - C.min[i];
      if (r() < 0.15) { target[i] = value(i); until[q] = clock + r.range(1, 5); return; }
      up[q] ^= 1;
      target[i] = up[q] ? C.max[i] - span * r.range(-0.2, 0.2) : C.min[i] + span * r.range(-0.2, 0.2);
      until[q] = clock + Math.min(250, r.range(1.1, 1.4) * span / (up[q] ? C.vUp[i] : C.vDown[i]));
    });
    if (r() < 0.7 && typeof target[iShift] === 'number' && Number.isFinite(target[iShift])) {
      const h = plantedHips(Math.max(-110, Math.min(110, target[iShift])));
      target[iL] = h.hipAbd_L; target[iR] = h.hipAbd_R;
    }
    const d = r();
    const dt = d < 0.8 ? 0.016 : d < 0.95 ? r.range(0.001, 0.05) : r.range(0.1, 0.25);
    lastDt = Math.min(dt, 0.1);
    return { target, flags, dt };
  };
}

// a deterministic softDepth for the runs: a few mm, sometimes garbage, sometimes far past the cap
const softGarbage = (r) => (region, at) => { const x = r(); return x < 0.6 ? r.range(0, 15) : x < 0.7 ? NaN : x < 0.8 ? -3 : x < 0.9 ? 1e6 : Infinity; };

for (const seed of NEW_SEEDS) {
  test(`property (seed ${seed}): 30,000 random frames with body life on: every channel in range and inside its caps, MINOR never lets a held row rise, checks hold`, () => {
    let heldNow = null;
    const onClamp = (ch, why) => { if (ch >= 0 && (why === HOLD || why === UNSOLVED)) heldNow[ch] = 1; };
    const r = rng(seed);
    const g = createGovernor(TABLE, { bodyLife: true, softDepth: softGarbage(rng(seed ^ 0x5f5f)), onClamp });
    const fns = attachStandins(g);
    heldNow = new Uint8Array(g.N);
    const next = lifeSource(g, r);
    const N = g.N, C = g.compiled, K = g.constraints.length;
    const prev = new Float64Array(N), m = new Float64Array(K), mPrev = new Float64Array(K), onPrev = new Uint8Array(K).fill(1);
    g.marginsAll(g.applied, mPrev);
    const life = LIFE.map((c) => g.index(c.id));
    const lowSeen = new Uint8Array(N), highSeen = new Uint8Array(N), moved = new Uint32Array(N);
    const regions = TABLE.softRegions, rs = rng(seed ^ 0x3c3c);
    let minorFrames = 0, minorRefused = 0, bad = '';
    const fail = (msg) => { if (!bad) bad = msg; };
    const outfits = [['skinTightJeans'], ['combatBoots'], []];
    for (let fr = 0; fr < 30000 && !bad; fr++) {
      if (fr % 2500 === 1250) { for (const o of ['skinTightJeans', 'combatBoots']) g.takeOff(o); for (const o of r.pick(outfits)) g.wear(o); }
      prev.set(g.applied);
      heldNow.fill(0);
      const { target, flags, dt } = next();
      const before = g.log.counts[MINORR];
      const out = g.step(target, flags, dt);
      minorRefused += g.log.counts[MINORR] - before;
      const h = Math.min(dt, 0.1);
      if (flags[0] & FLAG.MINOR) minorFrames++;
      for (let i = 0; i < N; i++) {
        const v = out[i];
        if (!Number.isFinite(v)) { fail(`frame ${fr}: ${g.ids[i]} is ${v}`); break; }
        const [lo, hiHard] = g.range(i);
        const hi = flags[i] & FLAG.PASSIVE ? hiHard : Math.min(hiHard, C.maxActive[i]);
        const e = inwardAtSpeed(g.ids[i], prev[i], v, lo, hi, C.vUp[i], C.vDown[i], h, heldNow[i]);
        if (e) fail(`frame ${fr}: ${e}`);
        const d = v - prev[i];
        if (d > C.vUp[i] * h * (1 + 1e-9) + 1e-15 || -d > C.vDown[i] * h * (1 + 1e-9) + 1e-15) fail(`frame ${fr}: ${g.ids[i]} moved ${d} in ${h} s`);
        if (g.minorRest(i) && (flags[i] & FLAG.MINOR) && d > 0) fail(`frame ${fr}: ${g.ids[i]} rose by ${d} under MINOR`);
        if (d !== 0) moved[i]++;
        const span = C.max[i] - C.min[i];
        if (v <= C.min[i] + span / 3) lowSeen[i] = 1;
        if (v >= C.max[i] - span / 3) highSeen[i] = 1;
      }
      g.marginsAll(out, m);
      for (let k = 0; k < K; k++) {
        const on = g.isOn(k, flags);
        if (on && m[k] < -1e-6 && !((!onPrev[k] || mPrev[k] < -1e-6) && m[k] >= mPrev[k] - 1e-6)) fail(`frame ${fr}: ${g.constraints[k].id} broken (${m[k]})`);
        onPrev[k] = on ? 1 : 0; mPrev[k] = m[k];
      }
      for (const [id, fn] of Object.entries(fns)) { const x = fn(out); if (!(x >= -1e-8)) fail(`frame ${fr}: check ${id} failed (${x})`); }
      // softDepth as the checks will read it: whatever the flesh source says, finite and inside [0, the dent cap]
      const reg = rs.pick(regions), sd = g.softDepth(reg.id, null);
      if (!(sd >= 0 && sd <= reg.dentCapMm)) fail(`frame ${fr}: softDepth(${reg.id}) = ${sd}`);
    }
    assert.equal(bad, '');
    // the run really drove the new rows: every one moved, and every row that can cross its range in a few minutes
    // visited both its low and its high third (the condition rows move a few millionths in a run, by design)
    for (const i of life) {
      assert.ok(moved[i] > 50, `${g.ids[i]} moved in ${moved[i]} frames`);
      const fullS = (C.max[i] - C.min[i]) / Math.min(C.vUp[i], C.vDown[i]);
      if (fullS < 150) assert.ok(lowSeen[i] && highSeen[i], `${g.ids[i]}: visited both ends of its range`);
    }
    assert.ok(minorFrames > 3000 && minorRefused > 20, `MINOR held in ${minorFrames} frames, ${minorRefused} rises refused`);
    assert.ok(g.softMended > 100, `softDepth garbage was mended ${g.softMended} times`);
  });
}

test('rate caps: the condition rows keep their per-day caps over 30,000 frames, both ways, whatever is asked', () => {
  const g = createGovernor(TABLE, { bodyLife: true, start: 'rest' });
  const C = g.compiled, N = g.N;
  const cond = LIFE.filter((c) => c.group === 'condition').map((c) => g.index(c.id));
  const r = rng(SEED + 4004);
  const target = Array.from(g.applied), flags = new Uint8Array(N);
  const start = Float64Array.from(g.applied), winStart = Float64Array.from(g.applied);
  let elapsed = 0, win = 0, upFrames = 0, downFrames = 0;
  for (let fr = 0; fr < 30000; fr++) {
    // a bug upstream: the whole range in one go (+1e9, −1e9, the far end), NaN, endless frame times
    if (fr % 500 === 0) for (const i of cond) { const x = r(); target[i] = x < 0.3 ? 1e9 : x < 0.6 ? -1e9 : x < 0.8 ? (r() < 0.5 ? C.max[i] : C.min[i]) : NaN; }
    for (let i = 0; i < N; i++) flags[i] = r() < 0.5 ? FLAG.EFFORT | FLAG.PASSIVE : 0;
    const x = r(), dt = x < 0.5 ? 0.1 : x < 0.8 ? Infinity : x < 0.9 ? 1e6 : 0.016;
    const before = Float64Array.from(g.applied);
    g.step(target, flags, dt);
    const h = Math.min(dt, 0.1);
    elapsed += h; win += h;
    for (const i of cond) {
      const d = g.applied[i] - before[i];
      // (1e-15: the rounding of a difference of two numbers near 1; a step here is a few ten-billionths)
      assert.ok(d <= C.vUp[i] * h * (1 + 1e-9) + 1e-15 && -d <= C.vDown[i] * h * (1 + 1e-9) + 1e-15, `${g.ids[i]} moved ${d} in ${h} s`);
      if (d > 0) upFrames++; if (d < 0) downFrames++;
    }
    if (fr % 1000 === 999) {
      // over every window and over the whole run: no more than the per-day cap × the days that passed
      for (const i of cond) {
        const c = LIFE[i - TABLE.channels.length];
        for (const [a, span] of [[winStart[i], win], [start[i], elapsed]]) {
          const d = g.applied[i] - a;
          assert.ok(d <= (c.ratePerDay.up * span) / 86400 * (1 + 1e-9) + 1e-14 && -d <= (c.ratePerDay.down * span) / 86400 * (1 + 1e-9) + 1e-14, `${c.id}: ${d} in ${span} s`);
        }
        winStart[i] = g.applied[i];
      }
      win = 0;
    }
  }
  assert.ok(upFrames > 10000 && downFrames > 10000, `both ways: ${upFrames} up, ${downFrames} down`);
  // a full step at the cap: from rest, 1e9 asked for 1000 frames of 0.1 s moves exactly 100 s worth
  const g2 = createGovernor(TABLE, { bodyLife: true, start: 'rest' });
  const t2 = Array.from(g2.applied), f2 = new Uint8Array(g2.N);
  const fat = g2.index('condFat'), thigh = g2.index('condFat_thigh_L'), mus = g2.index('condMuscle_quad_R');
  t2[fat] = 1e9; t2[thigh] = -1e9; t2[mus] = -1e9;
  for (let fr = 0; fr < 1000; fr++) g2.step(t2, f2, 0.1);
  const c = (id) => LIFE.find((x) => x.id === id);
  assert.ok(Math.abs(g2.value('condFat') - (c('condFat').ratePerDay.up * 100) / 86400) < 1e-12, 'fat rose at its cap');
  assert.ok(Math.abs(g2.value('condFat_thigh_L') + (c('condFat_thigh_L').ratePerDay.down * 100) / 86400) < 1e-12, 'a depot fell at its cap');
  assert.ok(Math.abs(g2.value('condMuscle_quad_R') - (0.2 - (c('condMuscle_quad_R').ratePerDay.down * 100) / 86400)) < 1e-12, 'a muscle group fell at its cap');
  // and a page-load start takes the record's value at once (no catch-up waits on these caps)
  const v = Float64Array.from(g2.applied); v[fat] = -0.4; v[mus] = 0.55;
  g2.reset(v);
  assert.equal(g2.value('condFat'), -0.4); assert.equal(g2.value('condMuscle_quad_R'), 0.55);
});

test('MINOR: nipples and his genital state never rise and come down at their own pace; other body states go on', () => {
  const g = createGovernor(TABLE, { bodyLife: true, start: 'rest' });
  const N = g.N;
  const held = ['nipple_L', 'nipple_R', 'tumesce', 'scrotTight', 'coldShrink'];
  const free = ['flushBody', 'sweatBody_chest', 'pilo', 'tense_abs', 'shiver', 'tintCold'];
  for (let i = 0; i < N; i++) assert.equal(g.minorRest(i), held.includes(g.ids[i]), `${g.ids[i]}: minor rest`);
  const t = Array.from(g.applied), f = new Uint8Array(N);
  for (const id of held) t[g.index(id)] = 0.8;
  for (let fr = 0; fr < 600; fr++) g.step(t, f, 0.1); // 60 s: the adult owner, everything up
  for (const id of held) assert.ok(g.value(id) > 0.79, `${id} up before`);
  // a minor arrives: the drivers bring the rows to rest along their own curves, and a bug keeps asking for 1
  f.fill(FLAG.MINOR);
  for (const id of free) t[g.index(id)] = 1;
  for (const id of held) t[g.index(id)] = 1;
  const top = Object.fromEntries(held.map((id) => [id, g.value(id)]));
  const freeAt = Object.fromEntries(free.map((id) => [id, g.value(id)]));
  const refused0 = g.log.counts[REASONS.indexOf('minor')];
  for (let fr = 0; fr < 100; fr++) {
    const before = held.map((id) => g.value(id));
    g.step(t, f, 0.1);
    held.forEach((id, q) => assert.ok(g.value(id) <= before[q], `${id} rose under MINOR`));
  }
  for (const id of held) assert.equal(g.value(id), top[id], `${id}: a rise asked is refused; it holds`);
  assert.ok(g.log.counts[REASONS.indexOf('minor')] - refused0 >= 500, 'each refused rise is logged as minor');
  const e = g.log.read(20).find((x) => x.reason === 'minor');
  assert.ok(e && held.includes(e.channel) && e.from === 1, 'the log names the row and what was asked');
  const C0 = g.compiled;
  for (const id of free) {
    const i = g.index(id), want = Math.min(1 - freeAt[id], C0.vUp[i] * 10);
    assert.ok(g.value(id) - freeAt[id] > want * 0.99, `${id} still rises at its cap under MINOR (not a sexual state)`);
  }
  // the drivers bring them to rest: each falls no faster than its fall cap, never up
  for (const id of held) t[g.index(id)] = 0;
  const C = g.compiled;
  for (let fr = 0; fr < 3000; fr++) {
    const before = held.map((id) => g.value(id));
    g.step(t, f, 0.1);
    held.forEach((id, q) => { const i = g.index(id), d = before[q] - g.value(id); assert.ok(d >= 0 && d <= C.vDown[i] * 0.1 * (1 + 1e-9), `${id}: fall ${d}`); });
  }
  for (const id of held) assert.equal(g.value(id), 0, `${id} at rest`);
  // the gate says the same: under MINOR the top of the gate is where it is now
  assert.deepEqual(g.gateOf(g.index('tumesce'), FLAG.MINOR), [0, 0]);
  assert.deepEqual(g.gateOf(g.index('tumesce'), 0), [0, 1]);
  // MINOR lifted: they may rise again, at their rise caps
  f.fill(0); for (const id of held) t[g.index(id)] = 1;
  g.step(t, f, 0.1);
  for (const id of held) { const i = g.index(id); assert.ok(Math.abs(g.value(id) - Math.min(1, C.vUp[i] * 0.1)) < 1e-12, `${id} rises at its cap`); }
  // MINOR has no effect on a governor made the R0 way (no row there is marked)
  const r0 = createGovernor(TABLE);
  for (let i = 0; i < r0.N; i++) assert.equal(r0.minorRest(i), false);
});

test('MINOR: a reset while MINOR holds never lifts a held row (BODY_LIFE §1.5); the first start takes the record', () => {
  const held = ['nipple_L', 'nipple_R', 'tumesce', 'scrotTight', 'coldShrink'];
  for (const debug of [false, true]) {
    const g = createGovernor(TABLE, { bodyLife: true, start: 'rest', debug });
    const t = Array.from(g.applied), f = new Uint8Array(g.N);
    // some held rows a little up first (adult owner), then a minor arrives
    t[g.index('nipple_R')] = 0.3; t[g.index('scrotTight')] = 0.2;
    for (let fr = 0; fr < 50; fr++) g.step(t, f, 0.1);
    f.fill(FLAG.MINOR);
    for (let fr = 0; fr < 20; fr++) g.step(t, f, 0.1);
    const now = Object.fromEntries(held.map((id) => [id, g.value(id)]));
    assert.equal(now.tumesce, 0); assert.ok(now.nipple_R > 0.2 && now.scrotTight > 0.1);
    const minor0 = g.log.counts[MINORR];
    // a reset that asks for every held row at 1 (and one lower): none rises, the lower one is taken
    const v = Float64Array.from(g.applied);
    for (const id of held) v[g.index(id)] = 1;
    v[g.index('scrotTight')] = 0.05;
    v[g.index('flushBody')] = 0.5; // not a held row: taken as asked
    g.reset(v);
    for (const id of held.filter((x) => x !== 'scrotTight')) assert.equal(g.value(id), now[id], `${id}: a reset under MINOR holds it`);
    assert.equal(g.value('scrotTight'), 0.05, 'a reset may still bring a held row down');
    assert.equal(g.value('flushBody'), 0.5);
    assert.ok(g.log.counts[MINORR] - minor0 >= 4, 'each refused lift is logged as minor');
    const e = g.log.read(20).find((x) => x.reason === 'minor');
    assert.ok(e && held.includes(e.channel) && e.from === 1, 'the log names the row and what was asked');
    // 'art' and 'rest' resets are the same: never above where they are now
    g.reset('art'); for (const id of held) assert.ok(g.value(id) <= now[id], `${id}: art reset under MINOR`);
    // the next MINOR frames hold it there (and the debug check agrees)
    t.fill(0); for (const id of held) t[g.index(id)] = 1;
    const at = held.map((id) => g.value(id));
    for (let fr = 0; fr < 30; fr++) g.step(t, f, 0.1);
    held.forEach((id, q) => assert.ok(g.value(id) <= at[q], `${id}: held after the reset`));
    // MINOR lifted (a frame without it): a reset takes the record again
    f.fill(0); g.step(Array.from(g.applied), f, 0.016);
    const w = Float64Array.from(g.applied); w[g.index('tumesce')] = 0.7; w[g.index('nipple_L')] = 0.4;
    g.reset(w);
    assert.equal(g.value('tumesce'), 0.7); assert.equal(g.value('nipple_L'), 0.4);
  }
  // the first page-load start has no frame yet: it takes the record (it follows its own fall, §1.5)
  const T0 = TABLE.channels.length + LIFE.length;
  const probe = createGovernor(TABLE, { bodyLife: true, start: 'rest' });
  const s = Float64Array.from(probe.applied); s[probe.index('tumesce')] = 0.6;
  assert.equal(T0, probe.N);
  assert.equal(createGovernor(TABLE, { bodyLife: true, start: s }).value('tumesce'), 0.6);
});

test('softDepth: a hand sinks into his hip by what the flesh gives, never past the dent cap, and only into its own regions', () => {
  // a stand-in armHip check that reads softDepth, as R2's real one will: the stop distance is shortened by the dent
  const AT = Object.freeze({ restMm: [120, -560, 40] });
  const seen = [];
  const build = (softDepth, region = 'hip_L') => {
    const g = createGovernor(TABLE, { softDepth });
    const base = standinChecks(g);
    const fns = { ...base, armHip_L: (V, index, soft) => base.armHip_L(V) + (soft ? soft(region, AT) : 0) };
    for (const [id, fn] of Object.entries(fns)) g.attachCheck(id, fn);
    return { g, base };
  };
  // his left arm swung across into his hip: the target goes deep into it
  const pushIn = (g, base, frames = 400) => {
    const t = Array.from(g.applied), f = new Uint8Array(g.N).fill(FLAG.EFFORT);
    t[g.index('shoulderAbd_L')] = -30; t[g.index('shoulderFlex_L')] = 0; t[g.index('elbowFlex_L')] = 0;
    let deepest = Infinity;
    for (let fr = 0; fr < frames; fr++) { g.step(t, f, 0.016); deepest = Math.min(deepest, base.armHip_L(g.applied)); }
    return deepest;
  };
  const a = build(undefined), d0 = pushIn(a.g, a.base);
  assert.ok(d0 >= -1e-6 && d0 < 1, `no softDepth: the hand stops at the outline (${d0} mm)`);
  const b = build((region, at) => { seen.push([region, at]); return 8; }), d8 = pushIn(b.g, b.base);
  assert.ok(d8 >= -8 - 1e-6 && d8 < -7, `softDepth 8 mm: the hand sinks 8 mm and no more (${d8})`);
  assert.ok(seen.length > 0 && seen.every(([region, at]) => region === 'hip_L' && at === AT), 'the region and the point reach softDepth unchanged');
  for (const [fn, what] of [[() => 1e9, 'far past the cap'], [() => Infinity, 'infinite']]) {
    const c = build(fn), d = pushIn(c.g, c.base);
    // BODY_LIFE §2.4: dent ≤ 0.6 h; the hip's thin end is 25 mm, so its cap is 15 mm
    assert.ok(d >= -15 - 1e-6 && d < -14, `${what}: held at the hip's dent cap, 0.6 × 25 = 15 mm (${d})`);
    assert.ok(c.g.softMended > 0);
  }
  for (const [fn, what] of [[() => NaN, 'NaN'], [() => -5, 'negative'], [() => { throw new Error('flesh not ready'); }, 'a throw'], [() => 'deep', 'not a number']]) {
    const c = build(fn), d = pushIn(c.g, c.base, 200);
    assert.ok(d >= -1e-6, `${what}: counts as 0 (${d})`);
    assert.ok(c.g.softMended > 0, `${what}: counted as mended`);
  }
  // a region outside the check's own list gives 0 whatever softDepth says (a hand on his hip never sinks into his cheek)
  const e = build(() => 10, 'cheek_L'), dc = pushIn(e.g, e.base, 200);
  assert.ok(dc >= -1e-6, `cheek_L is not armHip_L's: 0 (${dc})`);
  // the governor's own view: clamped, per region cap, 0 for an unknown region
  const g = createGovernor(TABLE, { softDepth: (r) => ({ belly: 30, chest_L: 4, genital: 3 }[r] ?? 50) });
  assert.deepEqual(['belly', 'chest_L', 'thigh_R', 'genital', 'elbow'].map((r) => g.softDepth(r, null)), [15, 4, 12, 0, 0]);
  for (const r of TABLE.softRegions) assert.ok(g.softDepth(r.id, null) <= (r.h0Mm ? 0.6 * r.h0Mm[0] : 0), `${r.id}: never past 0.6 h`);
  assert.equal(createGovernor(TABLE).softDepth('belly', null), 0, 'without the option: 0 everywhere');
});

// "softDepth default leaves every R0 result unchanged": R0's own governor (frozen at the passed R0) on R0's own table,
// against this governor on this table, the same seeded drive, R0's stand-in checks attached: bit for bit every frame
function r0Drive(m, table, opts, seed, frames, lifeSeed) {
  const g = m.createGovernor(table, opts);
  for (const [id, fn] of Object.entries(standinChecks(g))) g.attachCheck(id, fn);
  const r = rng(seed), rl = rng(lifeSeed || 1);
  const N0 = R0TABLE.channels.length, N = g.N, C = g.compiled;
  const target = Array.from(g.applied), flags = new Uint8Array(N);
  const frames0 = [];
  for (let fr = 0; fr < frames; fr++) {
    if (fr % 30 === 0) for (let i = 0; i < N0; i++) flags[i] = (r() < 0.6 ? 1 : 0) | (r() < 0.3 ? 2 : 0) | (r() < 0.2 ? 4 : 0) | (r() < 0.1 ? 8 : 0) | (r() < 0.05 ? 16 : 0);
    if (r() < 0.15) for (let q = 0; q < 1 + Math.floor(r() * 12); q++) { const i = Math.floor(r() * N0); const x = r(); target[i] = x < 0.8 ? C.min[i] + (C.max[i] - C.min[i]) * r() : x < 0.9 ? C.max[i] * 4 : NaN; }
    const hips = plantedHips(Math.max(-110, Math.min(110, Number.isFinite(target[g.index('pelvisShift')]) ? target[g.index('pelvisShift')] : 0)));
    if (r() < 0.7) { target[g.index('hipAbd_L')] = hips.hipAbd_L; target[g.index('hipAbd_R')] = hips.hipAbd_R; }
    // the body-life rows (when present) are driven from their own random source, with MINOR now and then
    for (let i = N0; i < N; i++) { if (rl() < 0.05) target[i] = C.min[i] + (C.max[i] - C.min[i]) * rl(); flags[i] = rl() < 0.3 ? 32 : 0; }
    const dt = r() < 0.9 ? 0.016 : 0.2;
    if (fr % 1000 === 500) { g.wear('skinTightJeans'); } else if (fr % 1000 === 900) g.takeOff('skinTightJeans');
    const out = g.step(target, flags, dt);
    frames0.push(Buffer.from(Float64Array.from(out.subarray(0, N0)).buffer).toString('base64'));
  }
  const log = g.log.read(2000).filter((e) => e.channel === null || R0TABLE.channels.some((c) => c.id === e.channel));
  return { frames: frames0, log: JSON.stringify(log.slice(-400)), counts: Array.from(g.log.counts).slice(0, 16) };
}

test('softDepth default leaves every R0 result unchanged: bit for bit against R0’s own governor and table', () => {
  const FR = 12000;
  const ref = r0Drive(R0GOV, R0TABLE, {}, SEED + 5005, FR);
  const cases = [
    ['this governor, this table, the R0 way', TABLE, {}],
    ['softDepth given as 0', TABLE, { softDepth: () => 0 }],
    ['softDepth 12 mm (R0’s checks do not read it)', TABLE, { softDepth: () => 12 }],
    ['R0’s own table under this governor', R0TABLE, {}],
  ];
  for (const [what, table, opts] of cases) {
    const got = r0Drive({ createGovernor }, table, opts, SEED + 5005, FR);
    let first = -1;
    for (let f = 0; f < FR && first < 0; f++) if (got.frames[f] !== ref.frames[f]) first = f;
    assert.equal(first, -1, `${what}: R0's channels differ from frame ${first}`);
    assert.equal(got.log, ref.log, `${what}: the log`);
    assert.deepEqual(got.counts, ref.counts, `${what}: the reason counts`);
  }
  // with the body-life rows in and driven (MINOR included), R0's channels are still the same, frame for frame
  const life = r0Drive({ createGovernor }, TABLE, { bodyLife: true, softDepth: () => 0 }, SEED + 5005, FR, SEED + 6006);
  let first = -1;
  for (let f = 0; f < FR && first < 0; f++) if (life.frames[f] !== ref.frames[f]) first = f;
  assert.equal(first, -1, `body life on: R0's channels differ from frame ${first}`);
  // the R0 test files themselves are R0's, unchanged (their checksums are in notes/R0b.md), and the runner runs them
});

test('determinism and the debug re-check with body life on: same seed, same bits; the debug frame check stays quiet', () => {
  const run = (debug) => {
    const g = createGovernor(TABLE, { bodyLife: true, softDepth: softGarbage(rng(9)), debug });
    attachStandins(g);
    const next = lifeSource(g, rng(SEED + 7007));
    const bytes = [];
    for (let fr = 0; fr < 4000; fr++) {
      const { target, flags, dt } = next();
      const out = g.step(target, flags, dt);
      if (fr % 100 === 99) bytes.push(Buffer.from(out.buffer.slice(0)).toString('base64'));
    }
    return bytes.join('|') + JSON.stringify(g.log.read(300));
  };
  const a = run(false);
  assert.equal(a, run(false));
  assert.equal(a, run(true), 'the debug build re-checks every frame (range, speed, MINOR, limits) and changes nothing');
});
