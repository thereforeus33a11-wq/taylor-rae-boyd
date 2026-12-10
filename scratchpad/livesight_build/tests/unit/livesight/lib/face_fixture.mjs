// Number-only face fixtures for the live sight tests: a simple 3D head (eyes, irises, eye corners,
// mouth, an outline) placed in the screen frame and projected through a pinhole into landmark
// arrays shaped like the Face Landmarker's (478 points, 0..1 of the frame), with blendshape scores
// and a transform matrix. No pictures anywhere. Written from the spec's conventions on its own,
// without importing the code under test.

const DEG = Math.PI / 180;
export { DEG };

// seeded random numbers (mulberry32) and a normal draw
export function rng(seed) {
  let a = seed >>> 0;
  const next = () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  next.normal = () => {
    let u = 0; while (u === 0) u = next();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * next());
  };
  return next;
}

const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (a) => { const n = Math.hypot(...a); return [a[0] / n, a[1] / n, a[2] / n]; };
export const vec = { add, sub, mul, dot, cross, unit };

// a camera for fixtures: the field of view across the long side, the lens spot C in screen mm
export function camera({ w = 640, h = 480, fovDeg = 72, C = [32, -8, 0], cam = 'front' } = {}) {
  const f = (Math.max(w, h) / 2) / Math.tan((fovDeg * DEG) / 2);
  return { w, h, f, cx: w / 2, cy: h / 2, C, cam, fovDeg };
}

// screen point -> image pixel
export function project(cm, p) {
  const v = sub(p, cm.C);
  if (cm.cam === 'back') return [cm.cx + (cm.f * v[0]) / -v[2], cm.cy + (cm.f * v[1]) / -v[2]];
  return [cm.cx - (cm.f * v[0]) / v[2], cm.cy + (cm.f * v[1]) / v[2]];
}

// head axes in the screen frame: yaw > 0 toward the owner's right (+x), pitch > 0 up
export function axes(yaw, pitch) {
  const fwd = [Math.sin(yaw) * Math.cos(pitch), -Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)];
  const e = [Math.cos(yaw), 0, Math.sin(yaw)];          // toward the owner's right
  const up = cross(fwd, e);
  return { fwd, e, up };
}

export const ANAT = { irisR: 11.7 / 2, eyeIrisR: 10, cornerFwd: 3, halfW: 14, mouthDown: 70, mouthFwd: 10, noseDown: 40, noseFwd: 30 };

// The face. mid = midpoint between the eyes' turning centres. look: 'head' (eyes straight ahead in
// the head), a point [x, y, z] both eyes fix, or { h, v } eye-in-head angles in radians.
// side: 'own' (blendshape Left = the owner's left eye) or 'image' (Left = the image's left eye).
// mirror: 'x' or 'y' builds the transform matrix with that axis the other way round (a library
// whose axes differ from the assumed ones), for the run-time head-pose sign check.
export function makeFace({ cm, mid, yaw = 0, pitch = 0, ipd = 63, look = 'head', sigma = 0, r = null,
  side = 'own', kh = 30, kv = 25, blink = 0, score, mirror = null }) {
  const { fwd, e, up } = axes(yaw, pitch);
  const centres = { L: add(mid, mul(e, -ipd / 2)), R: add(mid, mul(e, ipd / 2)) };
  const eyeDir = (c) => {
    if (look === 'head') return fwd;
    if (Array.isArray(look)) return unit(sub(look, c));
    // eye-in-head angles -> direction
    const hx = Math.sin(look.h) * Math.cos(look.v), hy = Math.sin(look.v), hz = Math.cos(look.h) * Math.cos(look.v);
    return unit(add(add(mul(e, hx), mul(up, hy)), mul(fwd, hz)));
  };
  const pts = new Array(478);
  const truth = {};
  const ringIdx = { L: [473, 474, 475, 476, 477], R: [468, 469, 470, 471, 472] };   // as the library has them
  const cornerIdx = { L: [362, 263], R: [33, 133] };
  const inHead = {};
  for (const k of ['L', 'R']) {
    const c = centres[k], g = eyeDir(c);
    const iris = add(c, mul(g, ANAT.eyeIrisR));
    truth[k] = iris;
    const a1 = unit(cross(g, up)), a2 = unit(cross(a1, g));
    const ring = [iris, add(iris, mul(a1, ANAT.irisR)), add(iris, mul(a2, ANAT.irisR)),
      add(iris, mul(a1, -ANAT.irisR)), add(iris, mul(a2, -ANAT.irisR))];
    ringIdx[k].forEach((idx, j) => { pts[idx] = ring[j]; });
    const cf = add(c, mul(fwd, ANAT.cornerFwd));
    pts[cornerIdx[k][0]] = add(cf, mul(e, ANAT.halfW));     // 362 inner (left eye), 33 outer (right eye)
    pts[cornerIdx[k][1]] = add(cf, mul(e, -ANAT.halfW));    // 263 outer (left eye), 133 inner (right eye)
    inHead[k] = { h: Math.atan2(dot(g, e), dot(g, fwd)), v: Math.atan2(dot(g, up), Math.hypot(dot(g, e), dot(g, fwd))) };
  }
  truth.mid = mul(add(truth.L, truth.R), 0.5);
  const mouth = add(add(mid, mul(up, -ANAT.mouthDown)), mul(fwd, ANAT.mouthFwd));
  truth.mouth = mouth;
  pts[13] = add(mouth, mul(up, 3)); pts[14] = add(mouth, mul(up, -3));
  // the nose tip (landmark 1), in front of the eyes and below them
  pts[1] = add(add(mid, mul(up, -ANAT.noseDown)), mul(fwd, ANAT.noseFwd));
  truth.nose = pts[1];
  // an outline for the face box, the rest at the face centre
  const centre = add(mid, mul(up, -25));
  for (let i = 0; i < 478; i++) {
    if (pts[i]) continue;
    if (i < 36) {
      const th = (i / 36) * 2 * Math.PI;
      pts[i] = add(add(centre, mul(e, 75 * Math.cos(th))), mul(up, 100 * Math.sin(th)));
    } else pts[i] = centre;
  }
  const landmarks = pts.map((p) => {
    const [u, v] = project(cm, p);
    const nu = r ? r.normal() * sigma : 0, nv = r ? r.normal() * sigma : 0;
    return { x: (u + nu) / cm.w, y: (v + nv) / cm.h, z: 0 };
  });
  // blendshapes from the eye-in-head angles (both eyes), in the chosen naming
  const hU = ((inHead.L.h + inHead.R.h) / 2) / (kh * DEG), vU = ((inHead.L.v + inHead.R.v) / 2) / (kv * DEG);
  const own = { eyeLookInLeft: 0, eyeLookOutLeft: 0, eyeLookInRight: 0, eyeLookOutRight: 0,
    eyeLookUpLeft: 0, eyeLookUpRight: 0, eyeLookDownLeft: 0, eyeLookDownRight: 0,
    eyeBlinkLeft: blink, eyeBlinkRight: blink, mouthSmileLeft: 0, mouthSmileRight: 0, jawOpen: 0 };
  if (hU > 0) { own.eyeLookOutRight = hU; own.eyeLookInLeft = hU; } else { own.eyeLookInRight = -hU; own.eyeLookOutLeft = -hU; }
  if (vU > 0) { own.eyeLookUpLeft = vU; own.eyeLookUpRight = vU; } else { own.eyeLookDownLeft = -vU; own.eyeLookDownRight = -vU; }
  const named = side === 'own' ? own : swapSides(own);
  const blendshapes = Object.entries(named).map(([categoryName, score]) => ({ categoryName, score: Math.min(1, Math.max(0, score)) }));
  // transform matrix (column-major), library camera space (x image-right, y up, z toward the viewer):
  // its third column is the out-of-face axis, which is minus the screen-frame forward direction
  const data = new Array(16).fill(0);
  data[0] = 1; data[5] = 1; data[15] = 1;
  data[8] = -fwd[0]; data[9] = -fwd[1]; data[10] = -fwd[2];
  if (mirror === 'x') data[8] = -data[8];
  if (mirror === 'y') data[9] = -data[9];
  return { face: { landmarks, blendshapes, matrix: { data }, score }, truth, inHead };
}

export function swapSides(bs) {
  const out = {};
  for (const [k, v] of Object.entries(bs)) {
    const k2 = k.endsWith('Left') ? k.slice(0, -4) + 'Right' : k.endsWith('Right') ? k.slice(0, -5) + 'Left' : k;
    out[k2] = v;
  }
  return out;
}

export const relErr = (a, b) => Math.abs(a - b) / Math.abs(b);
export const dist3 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const pct = (xs, p) => { const s = [...xs].sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; };

// A face whose iris midpoint lands exactly on O (the eyes' turning centres sit a little behind the
// irises, so the turning-centre midpoint is found by a few corrections). Noise is added only on the
// final call.
export function faceAt(O, opts) {
  let mid = [O[0], O[1], O[2] + ANAT.eyeIrisR];
  for (let i = 0; i < 6; i++) {
    const { truth } = makeFace({ ...opts, mid, sigma: 0, r: null });
    mid = add(mid, sub(O, truth.mid));
  }
  return makeFace({ ...opts, mid });
}

// the layout the gaze tests use, in screen mm (page origin top-left): the glass, his drawn face box,
// and the camera 5 mm below the phone's top edge, centred
export const PHONE = Object.freeze({
  pageTopMm: 12.7,
  glass: [0, -12.7, 65.4, 145],
  face: [18, 20, 48, 62],
  C: [32.7, -7.7, 0],
  his: { L: [40, 38, 0], R: [26, 38, 0] },   // his drawn eye centres S (his left eye is screen-right)
});
