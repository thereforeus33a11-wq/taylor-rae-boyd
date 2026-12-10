// LIVE_SIGHT_SPEC §13.1 test 4 (back camera), §5.1, §5.2 with §16 fixes 4, 10 and 13.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  camModel, backDirection, backThing, backFace, makeSightFrame, toCamFrame, angleBetween, THING_DIST_MM,
} from '../../../js/livesight/owner.js';
import { motionBlobs, MOTION } from '../../../js/livesight/filter.js';
import { gaze, gazeSource, dirOf } from './lib/gaze.mjs';
import { camera, makeFace, rng, DEG, PHONE } from './lib/face_fixture.mjs';

const RAD = 180 / Math.PI;
const W = 640, H = 480;
const calib = { mmPerPx: 25.4 / 160, pageTopMm: 12.7, cam: [PHONE.C[0], PHONE.C[1]], fovH: 66, f: null };
const cmm = camModel(calib, 'back', W, H);
const S = PHONE.his.L, O = [S[0], S[1], 350];

test(`4: a thing at image-right makes him look screen-right; a thing above makes him look up (${gazeSource})`, () => {
  const right = backDirection(cmm, 560, 240);
  assert.ok(right.beta > 0 && right.dir[0] > 0 && right.dir[2] < 0);
  assert.ok(gaze.backAngles(right.dir, 1000).yaw > 0, 'screen-right (his left)');
  const left = backDirection(cmm, 80, 240);
  assert.ok(gaze.backAngles(left.dir, 1000).yaw < 0);
  const above = backDirection(cmm, 320, 60);
  assert.ok(above.gamma > 0 && above.dir[1] < 0);
  assert.ok(gaze.backAngles(above.dir, 1000).pitch > 0, 'up');
  const below = backDirection(cmm, 320, 420);
  assert.ok(gaze.backAngles(below.dir, 1000).pitch < 0);
});

test('4: vergence per eye is atan(32 mm / distance): about 1.8° at 1 m, 0.6° at 3 m', () => {
  const d = backDirection(cmm, 500, 200).dir;
  assert.ok(Math.abs(gaze.backAngles(d, 1000).verg * RAD - 1.833) < 0.01);
  assert.ok(Math.abs(gaze.backAngles(d, 3000).verg * RAD - 0.611) < 0.01);
});

test('4: dead centre is drawn at least 4° off straight out, yet stays at the centre of his gaze', () => {
  for (const [u, v] of [[320, 240], [330, 236], [300, 250]]) {         // dead centre, and just off it
    const { dir } = backDirection(cmm, u, v);
    const a = gaze.backAngles(dir, 1500);
    assert.ok(Math.hypot(a.yaw, a.pitch) * RAD >= 4 - 1e-9, `drawn ${Math.hypot(a.yaw, a.pitch) * RAD}°`);
    const seen = dirOf(gaze.fromDrawn(a, S, O, 'back'));                // camera frame
    const thing = toCamFrame(dir, 'back');
    // §12 / §16 fix 10: fromDrawn inverts the aim before the push. The double reads it from the
    // `aim` that backAngles returns (notes/L0.md, for R4 (b)); a real gaze.js without a way to
    // recover the aim fails here, and that is a contract gap for R4, not a live sight bug.
    assert.ok(angleBetween(seen, thing) * RAD <= 3,
      `centre of gaze ${angleBetween(seen, thing) * RAD}° away (${gazeSource}; backAngles gives aim: ${!!a.aim})`);
  }
  // far off centre nothing is pushed, and the inverse lands on the thing
  const { dir } = backDirection(cmm, 600, 100);
  const a = gaze.backAngles(dir, 1500);
  assert.ok(angleBetween(dirOf(gaze.fromDrawn(a, S, O, 'back')), toCamFrame(dir, 'back')) * RAD < 0.01);
});

// The R4 request (rig2/requests/R4_livesight_aim.md, lead ruling FZ "R4 request (b)"): backAngles
// returns `aim`, the angles before the push, always on the back camera, and fromDrawn uses it.
test(`R4 aim contract: backAngles gives aim (the angles before the push) and fromDrawn lands on it (${gazeSource})`, () => {
  for (const [yawDeg, pitchDeg] of [[0, 0], [1, 0.5], [-2, -1], [0, 3.9], [10, 5]]) {
    const y = yawDeg * DEG, p = pitchDeg * DEG;
    const dir = [Math.sin(y) * Math.cos(p), -Math.sin(p), -Math.cos(y) * Math.cos(p)];
    const a = gaze.backAngles(dir, 1500);
    assert.ok(a.aim, `backAngles gives aim (${gazeSource})`);
    assert.ok(Math.abs(a.aim.yaw - y) < 1e-9 && Math.abs(a.aim.pitch - p) < 1e-9, 'aim is before the push');
    assert.ok(Math.hypot(a.yaw, a.pitch) >= 4 * DEG - 1e-9, 'drawn at least 4° out');
    assert.equal(a.pushed, Math.hypot(y, p) < 4 * DEG);
    const seen = dirOf(gaze.fromDrawn(a, S, O, 'back'));
    assert.ok(angleBetween(seen, toCamFrame(dir, 'back')) < 0.01 * DEG, `centre of gaze on the thing at (${yawDeg}°, ${pitchDeg}°)`);
  }
});

test('4: a whole-frame change (the phone moving) makes no movement candidate; a hand does', () => {
  const n = MOTION.w * MOTION.h;
  const prev = new Uint8Array(n).fill(100);
  const pan = new Uint8Array(n).fill(170);
  const moved = motionBlobs(prev, pan);
  assert.equal(moved.phoneMoved, true);
  assert.equal(moved.blobs.length, 0);
  // a hand-sized patch at the right edge: 30 x 30 px of 160 x 120 is 4.7% of the frame
  const hand = new Uint8Array(prev);
  for (let y = 40; y < 70; y++) for (let x = 125; x < 155; x++) hand[y * MOTION.w + x] = 200;
  const m = motionBlobs(prev, hand);
  assert.equal(m.phoneMoved, false);
  assert.equal(m.blobs.length, 1);
  assert.ok(m.blobs[0].x > 0.8 && m.blobs[0].strength > 0);
  // the same patch inside the owner's face box is not "something moving"
  assert.equal(motionBlobs(prev, hand, { skipBox: [0.7, 0.25, 1, 0.65] }).blobs.length, 0);
  // under 2% of the frame is too small
  const speck = new Uint8Array(prev);
  for (let y = 10; y < 22; y++) for (let x = 10; x < 22; x++) speck[y * MOTION.w + x] = 200;
  assert.equal(motionBlobs(prev, speck).blobs.length, 0);
});

test('4: no SightFrame from the back camera ever carries the owner', () => {
  const r = rng(4);
  const owner = { L: [20, 40, 350], R: [44, 40, 350], mouth: [32, 110, 360], conf: 0.9, gaze: 'screen', gazeDir: null };
  const kinds = ['owner', 'face', 'thing', 'motion', 'screen', 'inner'];
  for (let i = 0; i < 200; i++) {
    const cam = r() < 0.5 ? 'back' : 'front';
    const kind = kinds[Math.floor(r() * kinds.length)];
    const sf = makeSightFrame({ cam, t: i * 83, lagMs: 90, owner, target: { id: `x${i}`, kind, conf: 0.8, onset: false }, calib });
    if (cam === 'back') {
      assert.equal(sf.owner, null);
      assert.ok(!sf.target || sf.target.kind !== 'owner');
    } else {
      // a frame whose distance isn't marked trustworthy is carried as low (lead ruling FZ, AT_1M)
      assert.deepEqual(sf.owner, { ...owner, distLow: true });
    }
  }
  assert.equal(makeSightFrame({ cam: 'front', t: 0, owner: { ...owner, distLow: false }, calib }).owner.distLow, false);
  assert.equal(makeSightFrame({ cam: null, t: 0, owner, target: { kind: 'thing' } }).owner, null);
  assert.equal(makeSightFrame({ cam: null, t: 0, owner, target: { kind: 'thing' } }).target, null);
});

test('§5.1: distances on the back camera: faces from 63 mm, things from a typical size, rough', () => {
  // a face 1.2 m out behind the phone, looking at it
  const cm = camera({ w: W, h: H, fovDeg: 66, cam: 'back', C: [0, 0, 0] });
  const { face } = makeFace({ cm, mid: [150, 80, -1200], yaw: Math.PI, ipd: 63 });
  const f = backFace(face, cmm);
  assert.ok(Math.abs(f.dist - 1190) / 1190 < 0.05, `face at ${f.dist}`);
  assert.ok(f.dir[0] > 0 && f.dir[2] < 0, 'on the owner\'s right, behind the glass');
  // a person 1.7 m tall filling 300 px of height
  const fpx = cmm.f;
  const person = backThing({ originX: 250, originY: 90, width: 120, height: 300 }, 'person', cmm);
  const expect = 1700 / (300 / fpx);
  assert.ok(Math.abs(person.dist - expect) / expect < 0.05, `person ${person.dist} vs ${expect}`);
  assert.equal(person.rough, true);
  assert.equal(backThing({ originX: 0, originY: 0, width: 4, height: 4 }, 'couch', cmm).dist, THING_DIST_MM.max);
  assert.equal(backThing({ originX: 0, originY: 0, width: 600, height: 470 }, 'cup', cmm).dist, THING_DIST_MM.min);
  assert.equal(backThing({ originX: 100, originY: 100, width: 50, height: 50 }, 'kettle', cmm).dist, THING_DIST_MM.none);
});
