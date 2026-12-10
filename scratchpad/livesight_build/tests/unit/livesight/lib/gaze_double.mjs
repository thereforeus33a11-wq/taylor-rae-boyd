// Test-only stand-in for js/rig2/gaze.js (rig2 R4). Never shipped.
// Signatures: LIVE_SIGHT_SPEC §12. Formulas: ARTICULATION_SPEC §5.12 as amended by §12.12:
//   - everything in the screen frame (mm: x toward the screen's right as the owner sees it, y down,
//     z out of the glass toward the owner);
//   - drawn angle = direction(T - S) - direction(O - S), per eye;
//   - vergence per eye = atan(32 mm / distance);
//   - back camera: the mirror-side rule, with a 4 degree push away from straight out for the drawn
//     eyes only; fromDrawn inverts the aim before the push.
// Angles are radians. Drawn yaw > 0 = toward the screen's right as the owner sees it (his left);
// pitch > 0 = up (ARTICULATION_SPEC §5.3: "+yaw = to his left, +pitch = up").

const DEG = Math.PI / 180;
export const HALF_IPD_MM = 32;
export const PUSH_RAD = 4 * DEG;
export const DEAD_CENTRE_RAD = 0.25 * DEG;

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const len = (a) => Math.hypot(a[0], a[1], a[2]);

// yaw and pitch of a direction that points out of the glass (z > 0) or behind it (z < 0, mirrored)
export function dirAngles(v) {
  return { yaw: Math.atan2(v[0], v[2]), pitch: Math.atan2(-v[1], Math.hypot(v[0], v[2])) };
}

// his drawn eye centres S in screen mm, from their position in the art.
// art: { L: [x, y], R: [x, y] } in art pixels (L = his left eye, screen-right);
// layout: { x, y, scale } the art's top-left in CSS px and art px -> CSS px; calib: { mmPerPx }.
export function eyesOnScreen(art, layout, calib) {
  const k = calib.mmPerPx;
  const at = (p) => [(layout.x + p[0] * layout.scale) * k, (layout.y + p[1] * layout.scale) * k, 0];
  return { Lmm: at(art.L), Rmm: at(art.R) };
}

export function frontAngles(S, O, T) {
  const a = dirAngles(sub(T, S)), b = dirAngles(sub(O, S));
  return { yaw: a.yaw - b.yaw, pitch: a.pitch - b.pitch, verg: Math.atan(HALF_IPD_MM / len(sub(T, S))) };
}

// dir: unit, screen frame, behind the glass (z < 0). The thing on the owner's right (+x) makes him
// look screen-right; a thing above makes him look up. Returns the drawn angles (pushed) and `aim`
// (before the push), which is what the centre of his gaze uses.
export function backAngles(dir, dist) {
  const yaw = Math.atan2(dir[0], -dir[2]);
  const pitch = Math.atan2(-dir[1], Math.hypot(dir[0], dir[2]));
  const verg = Math.atan(HALF_IPD_MM / dist);
  const off = Math.hypot(yaw, pitch);
  let dy = yaw, dp = pitch, pushed = false;
  if (off < PUSH_RAD) {
    pushed = true;
    if (off < DEAD_CENTRE_RAD) { dy = 0; dp = -PUSH_RAD; }
    else { dy = (yaw / off) * PUSH_RAD; dp = (pitch / off) * PUSH_RAD; }
  }
  return { yaw: dy, pitch: dp, verg, pushed, aim: { yaw, pitch } };
}

// Drawn angles back to a direction. cam: 'front' | 'back', or { name, C: [x, y, 0] } (the camera's
// spot in screen mm; needed on the front to turn a point into a direction from the lens).
// Returns { dir (unit, camera frame: image x right, y down, z along the lens), point (front, screen mm),
//           fromS (unit, screen frame, from his eye) }.
export function fromDrawn(angles, S, O, cam) {
  const name = typeof cam === 'string' ? cam : cam && cam.name;
  const C = (cam && cam.C) || null;
  if (name === 'back') {
    const a = angles.aim || angles;              // the aim before the push
    const d = [Math.sin(a.yaw) * Math.cos(a.pitch), -Math.sin(a.pitch), -Math.cos(a.yaw) * Math.cos(a.pitch)];
    return { dir: [d[0], d[1], -d[2]], point: null, fromS: d };
  }
  const b = dirAngles(sub(O, S));
  const Y = angles.yaw + b.yaw, P = angles.pitch + b.pitch;
  const d = [Math.sin(Y) * Math.cos(P), -Math.sin(P), Math.cos(Y) * Math.cos(P)];
  const dist = HALF_IPD_MM / Math.tan(Math.max(angles.verg, 1e-4));
  const point = [S[0] + d[0] * dist, S[1] + d[1] * dist, S[2] + d[2] * dist];
  let dir = null;
  if (C) {
    const v = sub(point, [C[0], C[1], C[2] || 0]), n = len(v) || 1;
    dir = [-v[0] / n, v[1] / n, v[2] / n];
  }
  return { dir, point, fromS: d };
}
