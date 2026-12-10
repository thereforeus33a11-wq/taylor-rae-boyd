// LIVE_SIGHT_SPEC §13.1 test 2 (eye contact anywhere), through the whole chain: landmarks -> owner.js
// -> the owner's eyes O in screen mm -> gaze.js frontAngles (the double, or rig2's real file).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { OwnerTracker } from '../../../js/livesight/owner.js';
import { gaze, gazeSource } from './lib/gaze.mjs';
import { camera, makeFace, rng, DEG, PHONE } from './lib/face_fixture.mjs';

const W = 480, H = 640;                       // the phone held upright: a portrait stream
const cm = camera({ w: W, h: H, C: PHONE.C });
const calib = { mmPerPx: 25.4 / 160, pageTopMm: PHONE.pageTopMm, cam: [PHONE.C[0], PHONE.C[1]], fovH: cm.fovDeg, f: null };
const STEP = 1000 / 12;
const RAD = 180 / Math.PI;
const len = (v) => Math.hypot(...v);
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];

// every grid point whose face fits in the frame (with a margin for the head around the eyes)
function visible(mid) {
  const v = sub(mid, cm.C);
  const u = cm.cx - (cm.f * v[0]) / v[2], vv = cm.cy + (cm.f * v[1]) / v[2];
  const m = (cm.f * 90) / v[2];
  return u - m > 0 && u + m < W && vv - m > 0 && vv + m < H;
}

const GRID = [];
for (const x of [-150, -75, 0, 75, 150]) for (const y of [-50, 25, 100, 175, 250]) for (const z of [200, 350, 500, 650, 800]) {
  const mid = [PHONE.C[0] + x, y, z];
  if (visible(mid)) GRID.push(mid);
}

// Walk one face session over the grid: learn at 35 cm in front, then move to each point in turn
// (2 s, smoothly, as a person would; the tracker never lets a face jump into the session) and hold
// it for 1 s.
function walk({ sigma, seed }) {
  const r = rng(seed), tr = new OwnerTracker();
  let t = 0;
  const look = [PHONE.C[0], PHONE.C[1], 0];
  const show = (mid) => {
    const { face, truth } = makeFace({ cm, mid, ipd: 64, look, sigma, r, yaw: Math.atan2(PHONE.C[0] - mid[0], mid[2]) * 0.5 });
    const st = tr.update({ t, w: W, h: H, faces: [face], calib });
    t += STEP;
    return { st, truth };
  };
  let at = [PHONE.C[0], 60, 350];
  for (let i = 0; i < 40; i++) show(at);
  const out = [];
  for (const mid of GRID) {
    for (let i = 1; i <= 24; i++) {
      const k = (1 - Math.cos((Math.PI * i) / 24)) / 2;
      show([at[0] + (mid[0] - at[0]) * k, at[1] + (mid[1] - at[1]) * k, at[2] + (mid[2] - at[2]) * k]);
    }
    at = mid;
    let last;
    for (let i = 0; i < 12; i++) last = show(mid);
    out.push({ mid, O: last.st.owner && last.st.owner.mid, truth: last.truth.mid });
  }
  return out;
}

test(`2: eye contact anywhere on the grid (gaze from ${gazeSource})`, () => {
  assert.ok(GRID.length >= 40, `only ${GRID.length} grid points in view`);
  let worstYP = 0, worstV = 0, worstAim = 0;
  for (const p of walk({ sigma: 0, seed: 1 })) {
    assert.ok(p.O, `owner tracked at ${p.mid}`);
    for (const S of [PHONE.his.L, PHONE.his.R]) {
      const a = gaze.frontAngles(S, p.O, p.O);                 // T = the owner's eyes
      worstYP = Math.max(worstYP, Math.abs(a.yaw), Math.abs(a.pitch));
      // the part that can fail: aiming at the tracked eyes must also be aiming at the real ones.
      // With O the tracked eyes, the drawn angle toward the true eyes is how far off he looks.
      const miss = gaze.frontAngles(S, p.O, p.truth);
      worstAim = Math.max(worstAim, Math.abs(miss.yaw), Math.abs(miss.pitch));
      const want = Math.atan(32 / len(sub(p.truth, S)));
      worstV = Math.max(worstV, Math.abs(a.verg - want));
    }
  }
  console.log(`  ${GRID.length} grid points: worst drawn angle ${(worstYP * RAD).toFixed(3)}°, tracked vs true eyes ${(worstAim * RAD).toFixed(3)}°, worst vergence error ${(worstV * RAD).toFixed(3)}°`);
  assert.ok(worstYP * RAD <= 1, `drawn angle ${worstYP * RAD}° off straight out`);
  assert.ok(worstAim * RAD <= 1, `the tracked eyes are ${worstAim * RAD}° from the true eyes, seen from his eye`);
  assert.ok(worstV * RAD <= 0.2, `vergence off by ${worstV * RAD}°`);
});

test('2: vergence is atan(32 mm / distance): 5.2° at 35 cm', () => {
  const S = PHONE.his.L;
  const O = [S[0], S[1], 350];
  assert.ok(Math.abs(gaze.frontAngles(S, O, O).verg * RAD - 5.224) < 0.01);
});

test('2: with 1 px landmark noise, vergence held within 0.2° and every frame aimed within 1°, at 20, 35 and 60 cm', () => {
  for (const z of [200, 350, 600]) {
    const r = rng(z), tr = new OwnerTracker();
    let t = 0, sum = 0, n = 0, truth;
    const look = [PHONE.C[0], PHONE.C[1], 0];
    for (let i = 0; i < 40 + 36; i++) {
      // they move there smoothly over half a second, then hold
      const at = i < 40 ? 350 : 350 + (z - 350) * (1 - Math.cos(Math.PI * Math.min(1, (i - 39) / 6))) / 2;
      const f = makeFace({ cm, mid: [PHONE.C[0], 60, at], ipd: 60, look, sigma: 1, r });
      const st = tr.update({ t, w: W, h: H, faces: [f.face], calib });
      t += STEP;
      if (i >= 40 + 12) {
        sum += gaze.frontAngles(PHONE.his.L, st.owner.mid, st.owner.mid).verg; n++; truth = f.truth.mid;
        // every noisy frame: the tracked eyes within 1° of the true ones, seen from either of his eyes
        for (const S of [PHONE.his.L, PHONE.his.R]) {
          const miss = gaze.frontAngles(S, st.owner.mid, f.truth.mid);
          assert.ok(Math.max(Math.abs(miss.yaw), Math.abs(miss.pitch)) * RAD <= 1, `${z}: aim off by ${miss.yaw * RAD}°, ${miss.pitch * RAD}°`);
        }
      }
    }
    const want = Math.atan(32 / len(sub(truth, PHONE.his.L)));
    assert.ok(Math.abs(sum / n - want) * RAD <= 0.2, `${z}: ${(sum / n) * RAD} vs ${want * RAD}`);
  }
});

test('2: regression: the old face.x × 4.5 path looks beside them, and fails this test', () => {
  // today's body.js: irises move by face.x * 4.5 px (face.x from the face box centre, -1..1), which at
  // the old art's 0.25 px per degree (LIVE_SIGHT_SPEC §8) is face.x * 18 degrees
  let worst = 0, off = 0;
  for (const mid of GRID) {
    const { face } = makeFace({ cm, mid, look: [PHONE.C[0], PHONE.C[1], 0] });
    let x0 = 1, x1 = 0;
    for (const p of face.landmarks) { if (p.x < x0) x0 = p.x; if (p.x > x1) x1 = p.x; }
    const fx = Math.max(-1, Math.min(1, (0.5 - (x0 + x1) / 2) * 2));
    const oldYawDeg = Math.max(-5.5, Math.min(5.5, fx * 4.5)) / 0.25;
    worst = Math.max(worst, Math.abs(oldYawDeg));
    if (Math.abs(oldYawDeg) > 1) off++;
  }
  assert.ok(worst > 1, 'the old path stays within 1°, which it should not');
  assert.ok(off >= GRID.length / 2, `old path off by more than 1° at ${off} of ${GRID.length} points`);
  console.log(`  old path: worst ${worst.toFixed(1)}° off straight out; ${off} of ${GRID.length} grid points past 1°`);
});
