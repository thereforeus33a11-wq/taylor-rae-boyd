# R4 request from live sight (L0): `aim` on the back camera

From: live sight package L0 (`scratchpad/livesight_build`).
To: R4, `js/rig2/gaze.js` (and R6 for `gazeNow()`).
Authority: lead ruling DECISIONS FZ, "R4 request (b)": backAngles returns `aim`, the pre-push
angles, and gazeNow() reports it on the back camera. Filed as a request to the core build.
Live sight does not edit `gaze.js` (LIVE_SIGHT_SPEC §12).

## Why

LIVE_SIGHT_SPEC §5.2 and §16 fix 10, ARTICULATION_SPEC §12.12: on the back camera his drawn eyes
are pushed out to 4° when a thing is within 4° of straight ahead (4° down when it is dead centre),
so he never seems to make eye contact through the back. The push is for the drawn eyes only. The
centre of his gaze (§8 step 3) uses the aim before the push, so a thing dead ahead is still what he
is looking at.

A drawn angle of exactly 4° can't be inverted: every aim inside the 4° circle maps onto it, and dead
centre maps to "4° down", which is also the drawn angle of a real thing 4° below centre. So
`fromDrawn` needs the aim itself, carried with the angles.

## The contract (exact text)

1. `backAngles(dir, dist) → { yaw, pitch, verg, pushed, aim: { yaw, pitch } }`
   - `dir`: unit vector, screen frame (LIVE_SIGHT_SPEC §4.2), behind the glass (z < 0).
   - `aim.yaw = atan2(dir[0], -dir[2])`, `aim.pitch = atan2(-dir[1], hypot(dir[0], dir[2]))`:
     the mirror-side angles before the push, radians, +yaw screen-right (his left), +pitch up.
   - `yaw`, `pitch`: the drawn angles after the push. When hypot(aim.yaw, aim.pitch) < 4°, they are
     the aim scaled out to 4° along its own direction; within 0.25° of dead centre they are
     `{ yaw: 0, pitch: -4° }`. Otherwise they equal the aim.
   - `pushed`: true exactly when the push moved the drawn angles.
   - `verg = atan(32 mm / dist)` per eye.
   - `aim` is always present on the back camera, pushed or not.
2. `fromDrawn(angles, S, O, cam)` with `cam === 'back'` (or `{ name: 'back' }`) uses `angles.aim`
   when it is present, and the drawn `yaw`/`pitch` only when it is not. It returns the direction
   in the camera frame (image x right, y down, z along the lens); a bare `[x, y, z]` or
   `{ dir: [x, y, z], ... }` are both accepted by live sight.
3. `gazeNow() → { yaw, pitch, verg, moving, aim? }` (R6, both bodies): on the back camera it
   carries `aim: { yaw, pitch }`, the aim before the push of the target his eyes are on now
   (during a saccade, the aim of the target being jumped to). On the front camera `aim` is left
   out (there is no push there). Live sight hands `gazeNow()` straight to `fromDrawn`, so the
   centre of his gaze is found from `aim`.

## One test (for R4's suite)

```js
// back camera, dead centre and near centre: drawn at least 4° out, yet fromDrawn lands on the thing
import assert from 'node:assert/strict';
import { backAngles, fromDrawn } from '../../js/rig2/gaze.js';
const DEG = Math.PI / 180;
const dirOf = (r) => (Array.isArray(r) ? r : r.dir);
for (const [yawDeg, pitchDeg] of [[0, 0], [1, 0.5], [-2, -1], [0, 3.9], [10, 5]]) {
  const y = yawDeg * DEG, p = pitchDeg * DEG;
  // the thing's direction in the screen frame, behind the glass
  const dir = [Math.sin(y) * Math.cos(p), -Math.sin(p), -Math.cos(y) * Math.cos(p)];
  const a = backAngles(dir, 1500);
  assert.ok(a.aim, 'backAngles returns aim');
  assert.ok(Math.abs(a.aim.yaw - y) < 1e-9 && Math.abs(a.aim.pitch - p) < 1e-9, 'aim is the angles before the push');
  assert.ok(Math.hypot(a.yaw, a.pitch) >= 4 * DEG - 1e-9, 'drawn at least 4° out');
  assert.equal(a.pushed, Math.hypot(y, p) < 4 * DEG);
  // what he is looking at: the camera frame is the screen frame with z flipped on the back
  const seen = dirOf(fromDrawn(a, [32, 60, 0], [32, 60, 350], 'back'));
  const thing = [dir[0], dir[1], -dir[2]];
  const cos = (seen[0] * thing[0] + seen[1] * thing[1] + seen[2] * thing[2]) / Math.hypot(...seen);
  assert.ok(Math.acos(Math.min(1, cos)) < 0.01 * DEG, `centre of gaze on the thing at (${yawDeg}°, ${pitchDeg}°)`);
}
```

Live sight already runs the same check (`tests/unit/livesight/owner_back.test.mjs`, "dead centre
is drawn at least 4° off straight out, yet stays at the centre of his gaze", and "R4 aim
contract"), against its test double now and against `rig2_build/js/rig2/gaze.js` as soon as that
file exists (`run.sh` makes the second pass by itself). Without `aim` the dead-centre case fails,
and the failure message says whether `aim` was given.
