// LIVE_SIGHT_SPEC §13.1 test 3 (looking at something else). The expected angles are worked by hand,
// not by the code's own function (§16 fix 30):
//   direction(v) = (yaw, pitch) with yaw = atan(v.x / v.z), pitch = atan(-v.y / sqrt(v.x^2 + v.z^2))
//   drawn = direction(T - S) - direction(O - S)
// Case A: S = (35, 60, 0), O = (35, 60, 350), T = (235, 60, 350)
//   O - S = (0, 0, 350): (0, 0).   T - S = (200, 0, 350): yaw = atan(200/350) = 29.7449°.
//   drawn yaw 29.7449°, pitch 0.
// Case B: S = (35, 60, 0), O = (135, 60, 350), T = (335, 60, 350)
//   O - S = (100, 0, 350): yaw = atan(100/350) = 15.9454°.  T - S = (300, 0, 350): atan(300/350) = 40.6013°.
//   drawn yaw 24.6559°, pitch 0.
// Case C: S = (35, 60, 0), O = (35, -40, 300), T = (235, -40, 300)   (y down: -40 is above S)
//   O - S = (0, -100, 300): yaw 0, pitch = atan(100/300) = 18.4349°.
//   T - S = (200, -100, 300): yaw = atan(200/300) = 33.6901°, pitch = atan(100/360.5551) = 15.5014°.
//   drawn yaw 33.6901°, pitch -2.9336°.
// T is another face 20 cm to the owner's right (+x); he turns screen-right (his left): yaw > 0.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { OwnerTracker } from '../../../js/livesight/owner.js';
import { gaze, gazeSource } from './lib/gaze.mjs';
import { camera, faceAt, rng, DEG } from './lib/face_fixture.mjs';

const RAD = 180 / Math.PI;
const S = [35, 60, 0];
const CASES = [
  { name: 'A', O: [35, 60, 350], T: [235, 60, 350], yaw: 29.7449, pitch: 0 },
  { name: 'B', O: [135, 60, 350], T: [335, 60, 350], yaw: 24.6559, pitch: 0 },
  { name: 'C', O: [35, -40, 300], T: [235, -40, 300], yaw: 33.6901, pitch: -2.9336 },
];

test(`3: the hand-worked angles, straight from frontAngles (${gazeSource})`, () => {
  for (const c of CASES) {
    const a = gaze.frontAngles(S, c.O, c.T);
    assert.ok(Math.abs(a.yaw * RAD - c.yaw) < 0.01, `${c.name} yaw ${a.yaw * RAD}`);
    assert.ok(Math.abs(a.pitch * RAD - c.pitch) < 0.01, `${c.name} pitch ${a.pitch * RAD}`);
    assert.ok(a.yaw > 0, `${c.name}: a face on the owner's right turns him screen-right`);
  }
});

test('3: the same cases through the tracker (owner and a second face from landmarks), within 0.5°', () => {
  const W = 640, H = 480;
  const cm = camera({ w: W, h: H, fovDeg: 78, C: [35, -8, 0] });     // wide enough to hold both faces
  const calib = { mmPerPx: 25.4 / 160, pageTopMm: 12.7, cam: [cm.C[0], cm.C[1]], fovH: cm.fovDeg, f: null };
  for (const c of CASES) {
    for (const seed of [1, 2, 3]) {
      const r = rng(seed * 31), tr = new OwnerTracker({ bsSide: 'own' });
      let st, t = 0;
      const look = [cm.C[0], cm.C[1], 0];
      for (let i = 0; i < 70; i++) {
        // the owner (eye spacing 61 mm, learned) and somebody else (63 mm, the fixed value for others)
        const owner = faceAt(c.O, { cm, ipd: 61, look, sigma: 0.5, r });
        const other = faceAt(c.T, { cm, ipd: 63, look, sigma: 0.5, r });
        st = tr.update({ t, w: W, h: H, faces: i < 10 ? [owner.face] : [other.face, owner.face], calib });
        t += 1000 / 12;
      }
      assert.ok(st.owner, 'owner tracked');
      assert.equal(st.others.length, 1);
      const O = st.owner.mid, T = st.others[0].pos;
      const a = gaze.frontAngles(S, O, T);
      assert.ok(Math.abs(a.yaw * RAD - c.yaw) <= 0.5, `${c.name} yaw ${a.yaw * RAD} vs ${c.yaw}`);
      assert.ok(Math.abs(a.pitch * RAD - c.pitch) <= 0.5, `${c.name} pitch ${a.pitch * RAD} vs ${c.pitch}`);
    }
  }
});
