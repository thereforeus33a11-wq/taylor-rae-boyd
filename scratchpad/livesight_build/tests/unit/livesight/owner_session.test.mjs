// Who is who, at any tracker rate (LIVE_SIGHT_SPEC §4.1 / §16 fix 19, §4.5, §10.2 tiers, §20.2.3).
// With only the owner in view, quick moves, a turn of the phone and the frame turning between
// portrait and landscape never make the owner "somebody else", never fire a false leaving or
// arrival, and never list a stray frame as a new person. Number-only fixtures.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { OwnerTracker, CONTINUE, reachAngle, reachSize, presenceCounts } from '../../../js/livesight/owner.js';
import { camera, faceAt, rng, DEG } from './lib/face_fixture.mjs';

const calibOf = (cm) => ({ mmPerPx: 25.4 / 160, pageTopMm: 12.7, cam: [cm.C[0], cm.C[1]], fovH: cm.fovDeg, f: null });
const C = [32.7, -7.7, 0];

// One person in view: still until they arrive (at least 3 s, so their eye spacing settles at the
// higher rates), then the path. They are announced only once their distance is trackable (lead
// ruling FZ), which takes more frames at a low rate: up to 12 s is allowed for that here (L2 runs
// the Active rate while a face is in view, §10.2, so this is the slow case).
// path(tS) -> { O: [x, y, z] (iris midpoint), yaw (radians) }. Every frame after arrival must be
// the owner: no miss, nobody else listed, no leaving, no second arrival.
function follow({ hz, path, seconds, w = 640, h = 480, size = null, seed = 1, ipd = 62 }) {
  const r = rng(seed), tr = new OwnerTracker({ rateHz: hz, bsSide: 'own' });
  const step = 1000 / hz;
  let t = 0, st, arrivals = 0;
  const look = [C[0], C[1], 0];
  const frame = (p, ww, hh) => {
    const cm = camera({ w: ww, h: hh, C });
    const { face } = faceAt(p.O, { cm, ipd, look, yaw: p.yaw || 0, sigma: 1, r });
    st = tr.update({ t, w: ww, h: hh, faces: [face], calib: calibOf(cm) });
    t += step;
    if (st.arrived) arrivals++;
    return st;
  };
  const p0 = path(0);
  for (let i = 0; i < Math.ceil(12 * hz) && (i < Math.ceil(3 * hz) || !st.present); i++) frame(p0, w, h);
  assert.equal(st.present, true, 'arrived while still');
  assert.equal(arrivals, 1);
  const bad = [];
  const n = Math.round(seconds * hz);
  for (let i = 1; i <= n; i++) {
    const [ww, hh] = size ? size(i * step / 1000) : [w, h];
    frame(path((i * step) / 1000), ww, hh);
    if (st.miss || st.others.length || st.left || st.arrived) bad.push(`${(i * step / 1000).toFixed(2)} s: miss ${st.miss}, others ${st.others.length}, left ${st.left}, arrived ${st.arrived}`);
  }
  return { bad, tr };
}

// side to side at a steady speed (a triangle wave across ±span mm), at distance z
const sideways = (z, speed, span = 0.45 * z) => (tS) => {
  const period = (4 * span) / speed;
  const ph = ((tS % period) + period) % period;
  const x = ph < period / 2 ? -span + speed * ph : span - speed * (ph - period / 2);
  return { O: [C[0] + x, 60, z], yaw: Math.atan2(-x, z) };
};

test('§4.1: the owner moving sideways is never "somebody else", at 1, 2, 4 and 12 Hz', () => {
  // the reviewer's cases: 2 Hz at 20 cm/s (35 and 60 cm), 4 Hz at 50 cm/s, 1 Hz at 15 cm/s,
  // 12 Hz at 90 cm/s; and each rate at 50 cm/s at 35 cm
  const cases = [
    { hz: 2, z: 350, v: 200 }, { hz: 2, z: 600, v: 200 }, { hz: 4, z: 350, v: 500 }, { hz: 1, z: 350, v: 150 },
    { hz: 12, z: 350, v: 900 }, { hz: 1, z: 350, v: 500 }, { hz: 2, z: 350, v: 500 }, { hz: 12, z: 350, v: 500 },
    { hz: 4, z: 600, v: 500 },
  ];
  for (const c of cases) for (const seed of [1, 2, 3]) {
    const { bad } = follow({ hz: c.hz, path: sideways(c.z, c.v), seconds: 8, seed });
    assert.deepEqual(bad, [], `${c.hz} Hz, ${c.v / 10} cm/s at ${c.z / 10} cm, seed ${seed}`);
  }
});

test('§4.1: a quick turn of the phone (the face sweeping across the view at 30 and 90°/s) keeps the owner', () => {
  for (const [hz, degS] of [[1, 30], [2, 30], [4, 30], [12, 30], [4, 90], [12, 90]]) {
    for (const z of [350, 600]) {
      // the face swings ±25° around the lens, turned toward it as the phone turns
      const path = (tS) => {
        const period = 4 * 25 / degS, ph = ((tS % period) + period) % period;
        const a = (ph < period / 2 ? -25 + degS * ph : 25 - degS * (ph - period / 2)) * DEG;
        return { O: [C[0] + z * Math.sin(a), 60, z * Math.cos(a)], yaw: -a };
      };
      const { bad } = follow({ hz, path, seconds: 8 });
      assert.deepEqual(bad, [], `${hz} Hz, ${degS}°/s at ${z / 10} cm`);
    }
  }
});

test('§4.1: the frame turning between portrait and landscape keeps the owner, centred or not', () => {
  for (const hz of [12, 4, 2]) for (const x of [0, 60]) {
    const path = () => ({ O: [C[0] + x, 60, 350], yaw: Math.atan2(-x, 350) });
    // portrait 480 x 640 for 2 s, then landscape 640 x 480, then portrait again
    const size = (tS) => (tS < 2 || tS >= 4 ? [480, 640] : [640, 480]);
    const { bad } = follow({ hz, path, seconds: 6, w: 480, h: 640, size });
    assert.deepEqual(bad, [], `${hz} Hz, ${x} mm off centre`);
  }
});

test('§4.1: after the frame turns, two people are still told apart by size', () => {
  const r = rng(5), tr = new OwnerTracker({ bsSide: 'own' });
  const look = [C[0], C[1], 0];
  let t = 0, st;
  const go = (w, h, both = true) => {
    const cm = camera({ w, h, C });
    const owner = faceAt([C[0] - 40, 60, 500], { cm, ipd: 62, look, sigma: 0.5, r }).face;
    const other = faceAt([C[0] + 80, 80, 300], { cm, ipd: 63, look, sigma: 0.5, r }).face;
    st = tr.update({ t, w, h, faces: both ? [other, owner] : [owner], calib: calibOf(cm) });
    t += 1000 / 12;
  };
  for (let i = 0; i < 30; i++) go(480, 640, false);
  for (let i = 0; i < 20; i++) go(480, 640);
  assert.equal(st.others.length, 1);
  assert.ok(Math.abs(st.owner.Z - 500) < 30);
  for (let i = 0; i < 24; i++) {
    go(640, 480);
    assert.equal(st.miss, false, `frame ${i} after the turn`);
    assert.ok(Math.abs(st.owner.Z - 500) < 40, `owner at ${st.owner.Z} on frame ${i}`);
    assert.equal(st.others.length, 1);
    assert.ok(Math.abs(st.others[0].pos[2] - 300) < 40, `somebody at ${st.others[0].pos[2]}`);
  }
});

test('§4.1 / §20.2.3: one stray frame of a face is never listed as somebody new', () => {
  for (const hz of [12, 4, 2, 1]) {
    const r = rng(hz), tr = new OwnerTracker({ rateHz: hz, bsSide: 'own' });
    const cm = camera({ C }), look = [C[0], C[1], 0];
    let t = 0, st;
    const owner = () => faceAt([C[0], 60, 400], { cm, ipd: 62, look, sigma: 0.5, r }).face;
    const stray = () => faceAt([C[0] + 150, 40, 700], { cm, ipd: 63, look, sigma: 0.5, r }).face;
    for (let i = 0; i < 4 * hz; i++) { st = tr.update({ t, w: 640, h: 480, faces: [owner()], calib: calibOf(cm) }); t += 1000 / hz; }
    st = tr.update({ t, w: 640, h: 480, faces: [owner(), stray()], calib: calibOf(cm) }); t += 1000 / hz;
    assert.equal(st.others.length, 0, `${hz} Hz: a single frame is not an arrival`);
    // somebody who stays is listed after the hold (the arrive count at this rate, at least 2 frames)
    let firstListed = -1;
    for (let i = 0; i < 8; i++) {
      st = tr.update({ t, w: 640, h: 480, faces: [owner(), stray()], calib: calibOf(cm) }); t += 1000 / hz;
      if (firstListed < 0 && st.others.length) firstListed = i + 2;
    }
    assert.equal(firstListed, Math.max(2, presenceCounts(hz).arrive), `${hz} Hz: listed on frame ${firstListed}`);
    assert.equal(st.others.length, 1);
    assert.ok(st.others[0].id > 0);
  }
});

test('§4.1: the reach grows with time, not a fixed cap', () => {
  assert.ok(reachAngle(1000) > reachAngle(83) * 5);
  assert.ok(reachSize(1000) > reachSize(83) * 3);
  // a quick phone turn (150°/s) is inside one frame's reach at 12 Hz
  assert.ok(reachAngle(1000 / 12) >= 150 * DEG / 12);
  assert.ok(CONTINUE.matchRho0 > CONTINUE.rho0);
});
