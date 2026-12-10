// LIVE_SIGHT_SPEC §13.1 test 3a (the owner's gaze, a sign per eye), §4.3 with §16 fix 1 and
// §19 decision 5 (one class "at the screen/him" unless calibration shows a clean split), and
// §4.1 / §16 fix 19 (with two faces, the owner is the face that continues the session).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { OwnerTracker, lookUnits, SideCheck, gazeSplit, headPose, PoseCheck, Hold, defaultGlass } from '../../../js/livesight/owner.js';
import { camera, makeFace, faceAt, swapSides, rng, DEG, PHONE } from './lib/face_fixture.mjs';

const W = 480, H = 640;
const cm = camera({ w: W, h: H, C: PHONE.C });
const calib = { mmPerPx: 25.4 / 160, pageTopMm: PHONE.pageTopMm, cam: [PHONE.C[0], PHONE.C[1]], fovH: cm.fovDeg, f: null };
const layout = { glass: PHONE.glass, face: PHONE.face };
const STEP = 1000 / 12;
const HIS_FACE = [33, 41, 0];

// blendshape fixtures, named the owner's own way (Left = the owner's left eye), both eyes moving together
const zero = { eyeLookInLeft: 0, eyeLookOutLeft: 0, eyeLookInRight: 0, eyeLookOutRight: 0,
  eyeLookUpLeft: 0, eyeLookUpRight: 0, eyeLookDownLeft: 0, eyeLookDownRight: 0 };
const LOOKS = {
  // to the owner's right: the right eye turns out (to its temple), the left eye turns in (to the nose)
  right: { ...zero, eyeLookOutRight: 0.6, eyeLookInLeft: 0.6 },
  left: { ...zero, eyeLookInRight: 0.6, eyeLookOutLeft: 0.6 },
  up: { ...zero, eyeLookUpLeft: 0.5, eyeLookUpRight: 0.5 },
  down: { ...zero, eyeLookDownLeft: 0.5, eyeLookDownRight: 0.5 },
};

test('3a: blendshape fixtures give the right sign and a non-zero angle, per eye', () => {
  assert.ok(lookUnits(LOOKS.right).h > 0.5);
  assert.ok(lookUnits(LOOKS.left).h < -0.5);
  assert.equal(lookUnits(LOOKS.up).h, 0);
  assert.ok(lookUnits(LOOKS.up).v > 0.4);
  assert.ok(lookUnits(LOOKS.down).v < -0.4);
  // the same looks named the image's way: told which, the sign comes out the same
  assert.ok(lookUnits(swapSides(LOOKS.right), 'image').h > 0.5);
  assert.ok(lookUnits(swapSides(LOOKS.left), 'image').h < -0.5);
});

test('3a: the old reading (a mean of Out - In over both eyes) cancels to zero, so it fails', () => {
  const naive = (b) => ((b.eyeLookOutRight - b.eyeLookInRight) + (b.eyeLookOutLeft - b.eyeLookInLeft)) / 2;
  assert.equal(naive(LOOKS.right), 0);
  assert.equal(naive(LOOKS.left), 0);
  assert.notEqual(lookUnits(LOOKS.right).h, 0);
});

test('3a: which way the library names its eyes is settled from the landmarks, never assumed', () => {
  for (const side of ['own', 'image']) {
    const r = rng(side === 'own' ? 1 : 2), tr = new OwnerTracker();
    assert.equal(tr.side.settled, false);
    let t = 0, st;
    for (let i = 0; i < 60; i++) {
      // looks off to one side and the other, eyes only, ±25°
      const h = (i % 20 < 10 ? 1 : -1) * 25 * DEG;
      const { face } = makeFace({ cm, mid: [PHONE.C[0], 60, 350], look: { h, v: 0 }, side, sigma: 0.5, r });
      st = tr.update({ t, w: W, h: H, faces: [face], calib, layout });
      t += STEP;
    }
    assert.equal(tr.side.side, side, `settled as ${tr.side.side}`);
    // and a look to the owner's left now reads left
    for (let i = 0; i < 12; i++) {
      const { face } = makeFace({ cm, mid: [PHONE.C[0], 60, 350], look: { h: -25 * DEG, v: 0 }, side, sigma: 0.5, r });
      st = tr.update({ t, w: W, h: H, faces: [face], calib, layout });
      t += STEP;
    }
    assert.ok(st.owner.eye.h < -15 * DEG, `${side}: eye angle ${st.owner.eye.h / DEG}°`);
  }
  // a SideCheck with mixed votes stays unsettled
  const sc = new SideCheck();
  for (let i = 0; i < 10; i++) sc.vote(i % 2 ? 0.5 : -0.5, 0.3);
  assert.equal(sc.settled, false);
});

test('3a: before the names are settled, the iris-between-corners reading carries the sign', () => {
  const tr = new OwnerTracker();
  let t = 0, st;
  for (let i = 0; i < 5; i++) {        // fewer clear looks than it takes to settle the names (6)
    const { face } = makeFace({ cm, mid: [PHONE.C[0], 60, 350], look: { h: 20 * DEG, v: 0 }, side: 'image' });
    st = tr.update({ t, w: W, h: H, faces: [face], calib, layout });
    t += STEP;
  }
  assert.equal(tr.side.settled, false);
  assert.ok(st.owner.eye.h > 12 * DEG && st.owner.eye.h < 30 * DEG, `corner reading ${st.owner.eye.h / DEG}°`);
});

// run the owner looking at a point P for ms milliseconds; returns every tracker state
function lookAt(tr, P, ms, { t0 = 0, mid = [PHONE.C[0], 60, 350], yaw = 0, blink = 0, r = rng(5) } = {}) {
  const out = [];
  let t = t0;
  for (let i = 0; i < Math.round(ms / STEP); i++) {
    const { face } = makeFace({ cm, mid, yaw, look: P, blink, sigma: 0.3, r });
    out.push(tr.update({ t, w: W, h: H, faces: [face], calib, layout }));
    t += STEP;
  }
  return { out, t };
}

test('§4.3 / §19.5: looking at him or at the glass is one class, "screen", held after 300 ms', () => {
  const tr = new OwnerTracker({ bsSide: 'own' });
  const { out } = lookAt(tr, HIS_FACE, 1500);
  const firstMutual = out.findIndex((s) => s.seen && s.seen.mutual);
  assert.ok(firstMutual >= 0);
  assert.ok(firstMutual * STEP >= 300 - 1e-6, `mutual after ${firstMutual * STEP} ms`);
  const last = out[out.length - 1].owner;
  assert.equal(last.gaze, 'screen');
  assert.equal(last.split, false);
  assert.ok(Math.hypot(last.P[0] - HIS_FACE[0], last.P[1] - HIS_FACE[1]) < 15, `hit ${last.P}`);
});

test('§4.3: with a clean calibration split, "at" him vs "screen"; 500 ms outside to let go', () => {
  assert.equal(gazeSplit(null), false);
  assert.equal(gazeSplit({ kh: 30, kv: 25, bh: 0, bv: 0, missMm: 25 }), false);
  assert.equal(gazeSplit({ kh: 30, kv: 25, bh: 0, bv: 0, missMm: 10 }), true);
  const tr = new OwnerTracker({ bsSide: 'own', gaze: { kh: 30, kv: 25, bh: 0, bv: 0, missMm: 10 } });
  let r = lookAt(tr, HIS_FACE, 1000);
  assert.equal(r.out.at(-1).owner.gaze, 'at');
  // eyes drop to the keyboard area: still on the glass, not at him; "at" holds for under 500 ms
  r = lookAt(tr, [33, 125, 0], 1000, { t0: r.t });
  const states = r.out.map((s) => s.owner.gaze);
  const firstScreen = states.indexOf('screen');
  assert.ok(firstScreen * STEP >= 500 - STEP, `let go after ${firstScreen * STEP} ms`);
  assert.equal(states.at(-1), 'screen');
});

test('§4.3: away with a direction (their left, right, up, down), head past 35°, eyes closed', () => {
  const cases = [
    { P: [-400, 60, 0], dir: 'left' }, { P: [450, 60, 0], dir: 'right' },
    { P: [33, -400, 0], dir: 'up' }, { P: [33, 500, 0], dir: 'down' },
  ];
  for (const c of cases) {
    const tr = new OwnerTracker({ bsSide: 'own' });
    const last = lookAt(tr, c.P, 1200).out.at(-1).owner;
    assert.equal(last.gaze, 'away', `${c.dir}: ${last.gaze}`);
    assert.equal(last.gazeDir, c.dir);
  }
  const tr = new OwnerTracker({ bsSide: 'own' });
  const turned = lookAt(tr, 'head', 1200, { yaw: 40 * DEG }).out.at(-1).owner;
  assert.equal(turned.gaze, 'away');
  assert.equal(turned.gazeDir, 'right');
  const tr2 = new OwnerTracker({ bsSide: 'own' });
  const shut = lookAt(tr2, HIS_FACE, 1200, { blink: 0.9 }).out.at(-1).owner;
  assert.equal(shut.gaze, 'closed');
  assert.equal(shut.mutual, false);
});

test('head pose reads the matrix the way eyes.js does: + yaw toward the owner\'s right, + pitch up', () => {
  const { face } = makeFace({ cm, mid: [32, 60, 350], yaw: 15 * DEG, pitch: 10 * DEG });
  const p = headPose(face.matrix);
  assert.ok(Math.abs(p.yaw / DEG - 15) < 1e-6 && Math.abs(p.pitch / DEG - 10) < 1e-6);
  // today's eyes.js formula, same column, same signs
  const d = face.matrix.data;
  assert.ok(Math.sign(Math.atan2(-d[8], Math.hypot(d[9], d[10]))) === 1);
  assert.ok(Math.sign(Math.atan2(d[9], d[10])) === 1);
});

test('3a / §4.1: with two faces the owner stays the face that continues the session', () => {
  const r = rng(9), tr = new OwnerTracker({ bsSide: 'own' });
  let t = 0, st;
  const look = [PHONE.C[0], PHONE.C[1], 0];
  const owner = () => faceAt([PHONE.C[0] - 40, 60, 500], { cm, ipd: 62, look, sigma: 0.5, r }).face;
  const closer = () => faceAt([PHONE.C[0] + 110, 80, 300], { cm, ipd: 63, look, sigma: 0.5, r }).face;
  for (let i = 0; i < 40; i++) { st = tr.update({ t, w: W, h: H, faces: [owner()], calib, layout }); t += STEP; }
  assert.ok(Math.abs(st.owner.Z - 500) < 25);
  // somebody leans in, nearer the phone (bigger in the frame), listed first; they are listed as
  // somebody once seen on the hold count (the arrive count at this rate, at least 2 frames)
  assert.equal(tr.otherHold, 5);
  for (let i = 0; i < 40; i++) {
    st = tr.update({ t, w: W, h: H, faces: [closer(), owner()], calib, layout });
    t += STEP;
    assert.ok(Math.abs(st.owner.Z - 500) < 30, `owner jumped to ${st.owner.Z}`);
    assert.equal(st.others.length, i >= tr.otherHold - 1 ? 1 : 0, `frame ${i}`);
  }
  assert.ok(Math.abs(st.others[0].pos[2] - 300) < 30);
  // everyone leaves; on a fresh arrival the largest face is the owner
  for (let i = 0; i < 20; i++) { st = tr.update({ t, w: W, h: H, faces: [], calib, layout }); t += STEP; }
  assert.equal(st.present, false);
  assert.equal(st.left, true);
  for (let i = 0; i < 10; i++) { st = tr.update({ t, w: W, h: H, faces: [owner(), closer()], calib, layout }); t += STEP; }
  assert.ok(Math.abs(st.owner.Z - 300) < 30, `fresh arrival took ${st.owner.Z}`);
});

test('§4.2 step 7: a frame too poor to use (turned far away) is a miss, and never "somebody else"', () => {
  const tr = new OwnerTracker({ bsSide: 'own' });
  let t = 0, st;
  for (let i = 0; i < 12; i++) {
    const { face } = makeFace({ cm, mid: [PHONE.C[0], 60, 350], yaw: 75 * DEG, look: 'head' });
    st = tr.update({ t, w: W, h: H, faces: [face], calib, layout });
    t += STEP;
    assert.equal(st.miss, true);
    assert.equal(st.others.length, 0);
  }
  assert.equal(st.present, false);
});

// ---- the class is held both ways, a miss restarts the count, and no layout never means "screen" ----

test('§4.3 / §19.5: the class itself is held on the way in: "away" until 300 ms on the glass', () => {
  const tr = new OwnerTracker({ bsSide: 'own' });
  let r = lookAt(tr, [-400, 60, 0], 1500);                        // away to their left
  assert.equal(r.out.at(-1).owner.gaze, 'away');
  r = lookAt(tr, HIS_FACE, 1000, { t0: r.t });
  const states = r.out.map((s) => s.owner.gaze);
  const first = states.indexOf('screen');
  assert.ok(first * STEP >= 300 - 1e-6, `"screen" after ${first * STEP} ms`);
  // while it counts in, the words stay "away" with the way they were looking away
  for (let i = 0; i < first; i++) {
    assert.equal(states[i], 'away');
    assert.equal(r.out[i].owner.gazeDir, 'left');
  }
  assert.ok(states.slice(first).every((g) => g === 'screen'));
  // ownerForFrame carries the held class, not the raw one
  assert.equal(r.out[0].owner.mutual, false);
});

test('§4.3: a miss restarts the count: one frame on the glass, 10 misses, one more is not 300 ms of looking', () => {
  const r0 = rng(12), tr = new OwnerTracker({ bsSide: 'own' });
  let t = 0, st;
  const see = (P) => { const { face } = makeFace({ cm, mid: [PHONE.C[0], 60, 350], look: P, sigma: 0.3, r: r0 }); st = tr.update({ t, w: W, h: H, faces: [face], calib, layout }); t += STEP; };
  for (let i = 0; i < 18; i++) see([-400, 60, 0]);
  assert.equal(st.owner.mutual, false);
  see(HIS_FACE);
  for (let i = 0; i < 10; i++) { st = tr.update({ t, w: W, h: H, faces: [], calib, layout }); t += STEP; }
  assert.equal(st.present, true);
  see(HIS_FACE);
  assert.equal(st.owner.mutual, false, 'two frames of evidence 0.9 s apart are not a held look');
  assert.equal(st.owner.gaze, 'away');
  // the Hold itself
  const h = new Hold();
  h.step(true, 0); h.interrupt();
  assert.equal(h.step(true, 900), false);
  assert.equal(h.step(true, 1200), true);
});

test('§4.3: with no layout (or a broken one) the glass is the phone from the calibration, never "everything is the screen"', () => {
  const g = defaultGlass(calib);
  assert.ok(Math.abs(g[2] - 2 * PHONE.C[0]) < 1e-9 && g[1] === -PHONE.pageTopMm && g[3] > 140 && g[3] < 150);
  assert.deepEqual(defaultGlass(null), defaultGlass({ cam: [NaN, 1] }));
  for (const lay of [undefined, {}, { glass: [NaN, 0, 60, 140] }, { glass: [60, 0, 0, 140] }, { glass: 'x' }]) {
    const tr = new OwnerTracker({ bsSide: 'own' });
    let t = 0, st;
    const r0 = rng(13);
    for (let i = 0; i < 18; i++) {
      // 18 cm past the phone's left edge (their left): P = [-180, 61, 0]
      const { face } = makeFace({ cm, mid: [PHONE.C[0], 60, 350], look: [-180, 61, 0], sigma: 0.3, r: r0 });
      st = tr.update({ t, w: W, h: H, faces: [face], calib, layout: lay });
      t += STEP;
    }
    assert.equal(st.owner.gaze, 'away', `${JSON.stringify(lay)}: ${st.owner.gaze}`);
    assert.equal(st.owner.gazeDir, 'left');
    assert.equal(st.owner.glassDefault, true);
    // and looking at him is still on the glass
    for (let i = 0; i < 8; i++) {
      const { face } = makeFace({ cm, mid: [PHONE.C[0], 60, 350], look: HIS_FACE, sigma: 0.3, r: r0 });
      st = tr.update({ t, w: W, h: H, faces: [face], calib, layout: lay });
      t += STEP;
    }
    assert.equal(st.owner.gaze, 'screen');
  }
});

// ---- the head-pose signs, checked against the landmarks at run time ---------------------------

function turnAbout(tr, { mirror = null, seed = 3, frames = 60, pitchSwing = 12 } = {}) {
  const r0 = rng(seed);
  let t = 0, st;
  for (let i = 0; i < frames; i++) {
    const yaw = 25 * Math.sin(i / 6) * DEG, pitch = pitchSwing * Math.cos(i / 7) * DEG;
    const { face } = makeFace({ cm, mid: [PHONE.C[0], 60, 350], yaw, pitch, look: 'head', sigma: 0.5, r: r0, mirror });
    st = tr.update({ t, w: W, h: H, faces: [face], calib, layout });
    t += STEP;
  }
  return st;
}

test('head pose: the yaw and pitch signs are checked against the nose tip, not assumed', () => {
  // the library as eyes.js reads it: both signs settle as +1
  const ok = new OwnerTracker({ bsSide: 'own' });
  turnAbout(ok);
  assert.equal(ok.poseCheck.yawSign, 1);
  assert.equal(ok.poseCheck.pitchSign, 1);
  // a library whose x axis ran the other way: the yaw sign settles as -1, and a head turned to the
  // owner's right then reads right, with "away right" past 35°
  const mx = new OwnerTracker({ bsSide: 'own' });
  turnAbout(mx, { mirror: 'x' });
  assert.equal(mx.poseCheck.yawSign, -1);
  assert.equal(mx.poseCheck.pitchSign, 1);
  const r0 = rng(4);
  let t = 1e5, st;
  for (let i = 0; i < 12; i++) {
    const { face } = makeFace({ cm, mid: [PHONE.C[0], 60, 350], yaw: 40 * DEG, look: 'head', sigma: 0.5, r: r0, mirror: 'x' });
    st = mx.update({ t, w: W, h: H, faces: [face], calib, layout });
    t += STEP;
  }
  assert.ok(st.owner.yaw > 35 * DEG, `yaw read ${st.owner.yaw / DEG}°`);
  assert.equal(st.owner.gaze, 'away');
  assert.equal(st.owner.gazeDir, 'right');
  // a library whose y axis ran the other way: the pitch sign settles as -1
  const my = new OwnerTracker({ bsSide: 'own' });
  turnAbout(my, { mirror: 'y' });
  assert.equal(my.poseCheck.yawSign, 1);
  assert.equal(my.poseCheck.pitchSign, -1);
  // with no nose tip, or a still head, nothing is settled and the matrix is taken as read
  const pc = new PoseCheck();
  assert.deepEqual(pc.apply({ yaw: 0.2, pitch: -0.1, known: true }), { yaw: 0.2, pitch: -0.1, known: true });
  const still = new OwnerTracker({ bsSide: 'own' });
  turnAbout(still, { pitchSwing: 0, frames: 40 });
  assert.equal(still.poseCheck.pitchSign, null);
  // it describes the library, so a reset keeps it
  ok.reset();
  assert.equal(ok.poseCheck.yawSign, 1);
});
