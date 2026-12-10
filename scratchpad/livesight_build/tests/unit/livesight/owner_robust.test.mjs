// Bad frames, bad clocks and two people: the owner tracker never swaps people on a dropout, never
// freezes on a bad time, never crashes on bad numbers and never makes up a place (LIVE_SIGHT_SPEC
// §4.1, §4.2 step 4, §4.5, §8, §16 fix 19). Number-only fixtures.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  OwnerTracker, presenceCounts, camModel, defaultCalib, backFace, backThing, makeSightFrame,
  ownerForFrame, THING_DIST_MM, BASE_RATE_HZ, THING_SCORE,
} from '../../../js/livesight/owner.js';
import { OneEuro, BACK_TOLERANCE_MS, motionBlobs } from '../../../js/livesight/filter.js';
import { camera, makeFace, faceAt, rng, PHONE } from './lib/face_fixture.mjs';

const W = 480, H = 640;
const cm = camera({ w: W, h: H, C: PHONE.C });
const calib = { mmPerPx: 25.4 / 160, pageTopMm: PHONE.pageTopMm, cam: [PHONE.C[0], PHONE.C[1]], fovH: cm.fovDeg, f: null };
const layout = { glass: PHONE.glass, face: PHONE.face };
const STEP = 1000 / 12;
const look = [PHONE.C[0], PHONE.C[1], 0];
const finite3 = (p) => Array.isArray(p) && p.length === 3 && p.every(Number.isFinite);

// a tracker fed one face at a time; `at(z)` gives a face whose iris midpoint is at that distance
function rig({ seed = 1, ipd = 62, x = PHONE.C[0], y = 60, opts = {} } = {}) {
  const r = rng(seed), tr = new OwnerTracker({ bsSide: 'own', ...opts });
  const at = (z, more = {}) => faceAt([x, y, z], { cm, ipd, look, sigma: 0.5, r, ...more }).face;
  const feed = (t, faces, extra = {}) => tr.update({ t, w: W, h: H, faces, calib, layout, ...extra });
  return { tr, at, feed, r };
}

// ---- two people, and the owner missed for a frame (§4.1, §16 fix 19, §4.2 step 4) ----------------

test('§4.1: the owner missed for one frame while somebody else is in view: no swap, nothing handed over', () => {
  const r = rng(21), tr = new OwnerTracker({ bsSide: 'own' });
  const owner = () => faceAt([PHONE.C[0] - 40, 60, 500], { cm, ipd: 62, look, sigma: 0.5, r }).face;
  const other = () => faceAt([PHONE.C[0] + 110, 80, 300], { cm, ipd: 68, look, sigma: 0.5, r }).face;
  let t = 0, st;
  const go = (faces) => { st = tr.update({ t, w: W, h: H, faces, calib, layout }); t += STEP; return st; };
  for (let i = 0; i < 60; i++) go([owner()]);
  assert.ok(Math.abs(st.owner.Z - 500) < 25);
  assert.equal(st.ipd.settled, true);
  const learned = st.ipd.mm, nBefore = st.ipd.n;
  for (let i = 0; i < 10; i++) go([other(), owner()]);
  // one frame with only the other face: an owner miss, and the other face stays somebody
  go([other()]);
  assert.equal(st.miss, true, 'the frame with only the other face is an owner miss');
  assert.equal(st.owner, null);
  assert.equal(st.present, true, 'one miss is not leaving');
  assert.equal(st.others.length, 1);
  assert.ok(Math.abs(st.others[0].pos[2] - 300) < 30);
  assert.equal(st.ipd.n, nBefore + 10, 'nothing learned from the other face');
  // and every later frame still follows the owner
  for (let i = 0; i < 40; i++) {
    go(i % 2 ? [owner(), other()] : [other(), owner()]);
    assert.ok(Math.abs(st.owner.Z - 500) < 30, `owner jumped to ${st.owner.Z} on frame ${i}`);
    assert.equal(st.others.length, 1);
  }
  assert.ok(Math.abs(st.ipd.mm - learned) < 1.5, `the owner's learned spacing moved from ${learned} to ${st.ipd.mm}`);
  assert.ok(Math.abs(st.ipd.mm - 62) < 2, `learned ${st.ipd.mm}`);
});

test('§4.1: a longer dropout with only somebody else in view: still misses, then the owner is picked up again', () => {
  const r = rng(22), tr = new OwnerTracker({ bsSide: 'own' });
  const owner = () => faceAt([PHONE.C[0] - 40, 60, 500], { cm, ipd: 62, look, sigma: 0.5, r }).face;
  const other = () => faceAt([PHONE.C[0] + 110, 80, 300], { cm, ipd: 68, look, sigma: 0.5, r }).face;
  let t = 0, st;
  const go = (faces) => { st = tr.update({ t, w: W, h: H, faces, calib, layout }); t += STEP; return st; };
  for (let i = 0; i < 60; i++) go([owner()]);
  const learned = st.ipd.mm;
  for (let i = 0; i < 15; i++) {                       // 1.25 s: under the 20-miss leave count
    go([other()]);
    assert.equal(st.miss, true);
    // somebody new, listed once seen on the hold count
    assert.equal(st.others.length, i >= tr.otherHold - 1 ? 1 : 0);
  }
  assert.equal(st.present, true);
  go([other(), owner()]);
  assert.equal(st.miss, false, 'the owner is picked up where they were');
  assert.ok(Math.abs(st.owner.Z - 500) < 30, `took ${st.owner.Z}`);
  assert.ok(Math.abs(st.ipd.mm - learned) < 0.5);
  // the owner really goes: after the leave count only the other face is left, and starts fresh
  for (let i = 0; i < 20; i++) go([other()]);
  assert.equal(st.present, false);
  assert.equal(st.ipd.n, 0, 'nothing of the owner is carried over');
  for (let i = 0; i < 8; i++) go([other()]);
  assert.ok(st.owner && Math.abs(st.owner.Z - 300) < 30, 'a fresh arrival: the face in view');
});

test('§4.1: a face moving at an everyday speed stays the owner (the allowance is not too tight)', () => {
  const { tr, feed, r } = rig({ seed: 23 });
  let t = 0, st;
  // 35 cm, sideways at 30 cm/s and back, and in to 25 cm and out to 60 cm
  const path = [];
  for (let i = 0; i <= 24; i++) path.push([PHONE.C[0] - 60 + 120 * (i / 24), 60, 350]);
  for (let i = 0; i <= 24; i++) path.push([PHONE.C[0] + 60, 60, 350 - 100 * (i / 24)]);
  for (let i = 0; i <= 36; i++) path.push([PHONE.C[0] + 60, 60, 250 + 350 * (i / 36)]);
  for (let i = 0; i < 30; i++) { st = feed(t, [faceAt(path[0], { cm, ipd: 62, look, sigma: 0.5, r }).face]); t += STEP; }
  for (const p of path) {
    st = feed(t, [faceAt(p, { cm, ipd: 62, look, sigma: 0.5, r }).face]); t += STEP;
    assert.equal(st.miss, false, `lost at ${p}`);
  }
  assert.ok(tr.present);
});

// ---- times (§4.1: each result carries the frame's capture time) ---------------------------------

test('time: a first frame with no usable time is dropped; tracking then works and follows the face', () => {
  for (const bad of [NaN, undefined, null, Infinity, '12']) {
    const { tr, at, feed } = rig({ seed: 31 });
    const d = feed(bad, [at(350)]);
    assert.equal(d.dropped, true);
    assert.equal(tr._lastT, null, 'no bad time stored');
    let t = 1000, st;
    for (let i = 0; i < 40; i++) { st = feed(t, [at(350)]); t += STEP; }
    assert.ok(Math.abs(st.owner.Z - 350) < 15, `${bad}: ${st.owner && st.owner.Z}`);
    for (let i = 0; i < 36; i++) { st = feed(t, [at(600)]); t += STEP; }
    assert.ok(Math.abs(st.owner.Z - 600) < 30, `${bad}: Z ${st.owner.Z} while the face is at 600`);
    // a bad time in the middle changes nothing and counts nothing
    const before = { seen: tr._seen, n: tr.ipd.n, Z: st.owner.Z };
    const mid = feed(NaN, [at(300)]);
    assert.equal(mid.dropped, true);
    assert.equal(mid.arrived, false);
    assert.equal(mid.owner.Z, before.Z, 'the last result again');
    assert.equal(tr._seen, before.seen);
    assert.equal(tr.ipd.n, before.n);
  }
});

test('time: a big backward clock jump starts the smoothing over instead of freezing it', () => {
  const { tr, at, feed } = rig({ seed: 32 });
  let t = 100000, st;
  for (let i = 0; i < 40; i++) { st = feed(t, [at(340)]); t += STEP; }
  assert.ok(Math.abs(st.owner.Z - 340) < 15);
  const learned = st.ipd.mm;
  t -= 10000;                                            // the clock goes back 10 s
  const Zs = [];
  for (let i = 0; i < 36; i++) { st = feed(t, [at(600)]); t += STEP; Zs.push(st.owner && st.owner.Z); }
  assert.ok(Zs.every((z) => Number.isFinite(z)), 'the owner stays tracked');
  assert.ok(Math.abs(Zs[Zs.length - 1] - 600) < 30, `Z ${Zs[Zs.length - 1]} while the face is at 600`);
  assert.ok(Math.abs(Zs[0] - 600) < 60, `the first frame after the jump already reads ${Zs[0]}`);
  // the face session (and what it learned) is kept, and goes on refining
  assert.equal(tr.ipd.settled, true);
  assert.ok(tr.ipd.n > 40);
  assert.ok(Math.abs(tr.ipd.mm - learned) < 1, `${learned} -> ${tr.ipd.mm}`);
  assert.equal(tr.present, true);
});

test('time: a small step back (a late frame) and a repeated time are dropped before anything counts', () => {
  const { tr, at, feed } = rig({ seed: 33 });
  let t = 0, st;
  for (let i = 0; i < 10; i++) { st = feed(t, [at(350)]); t += STEP; }
  const seen = tr._seen, n = tr.ipd.n;
  const late = feed(t - STEP - BACK_TOLERANCE_MS / 2, [at(350)]);
  assert.equal(late.dropped, true);
  assert.equal(tr._seen, seen);
  // 30 copies of one frame neither settle the eye spacing nor count toward arrival
  const fresh = rig({ seed: 34 });
  const face = fresh.at(350);
  let first = fresh.feed(5000, [face]);
  assert.equal(first.dropped, false);
  for (let i = 0; i < 30; i++) first = fresh.feed(5000, [face]);
  assert.equal(first.dropped, true);
  assert.equal(fresh.tr.ipd.n, 1);
  assert.equal(fresh.tr.ipd.settled, false);
  assert.equal(fresh.tr.present, false);
  assert.equal(fresh.tr._seen, 1);
  assert.equal(n, 10, 'the 10 good frames before were all learned from');
});

test('time: the 300 ms gaze hold works across a backward jump (no negative elapsed time)', () => {
  const { tr, at, feed } = rig({ seed: 35 });
  let t = 50000, st;
  for (let i = 0; i < 12; i++) { st = feed(t, [at(350)]); t += STEP; }
  assert.equal(st.owner.mutual, true);
  t -= 20000;
  st = feed(t, [at(350)]); t += STEP;
  assert.equal(st.owner.mutual, false, 'the hold starts over');
  for (let i = 0; i < 4; i++) { st = feed(t, [at(350)]); t += STEP; }
  assert.equal(st.owner.mutual, true, 'and comes true again after 300 ms');
});

// ---- blind gaps: a stretch with no frames is not a miss (lead ruling FZ, the frame-gap "left") ----
// "Left" comes only after the leave count of processed frames with no owner (§4.5). A stretch with
// no frames at all (a main-thread stall, or L2 dropping frames while his lids are shut or his eyes
// jump, §20.5.3) shows nothing either way, so nobody is told anyone left or came back.

// every result over a run, with the counts of left and arrived
const tally = (rs) => ({ left: rs.filter((x) => x.left).length, arrived: rs.filter((x) => x.arrived).length });

test('blind gap: a 2 s stretch with no frames, the owner there before and after, gives no "left" and no "arrived"', () => {
  for (const seed of [41, 42, 43]) {
    const { tr, at, feed } = rig({ seed });
    let t = 0;
    const rs = [];
    for (let i = 0; i < 40; i++) { rs.push(feed(t, [at(350)])); t += STEP; }
    assert.equal(tr.present, true);
    const before = tally(rs);
    assert.deepEqual(before, { left: 0, arrived: 1 });
    t += 2000;                                             // 2 s with no frames (over the 1.67 s leave time)
    const after = [];
    for (let i = 0; i < 40; i++) { after.push(feed(t, [at(350)])); t += STEP; }
    assert.equal(after[0].blindGap, true, 'the first frame after the gap says so');
    assert.equal(after[0].left, false, 'the owner is in view: nobody left');
    assert.equal(after[0].miss, false);
    assert.ok(after[0].owner, 'still the owner on the frame after the gap');
    assert.deepEqual(tally(after), { left: 0, arrived: 0 }, 'no "left" and no "arrived" after the gap');
    assert.ok(after.every((x) => x.present && x.owner && !x.miss));
    // the eye spacing was dropped quietly and is learned again (whoever is there is measured afresh)
    assert.equal(after[0].ipd.n, 1);
    assert.equal(after.at(-1).ipd.settled, true);
    assert.ok(Math.abs(after.at(-1).owner.Z - 350) < 20);
  }
});

test('blind gap: his eyes shut for 3 s (L2 drops every frame while his lids are shut) gives no "left"/"arrived" pair', () => {
  const { tr, at, feed } = rig({ seed: 44 });
  let t = 0;
  const rs = [];
  for (let i = 0; i < 40; i++) { rs.push(feed(t, [at(350)])); t += STEP; }
  // a few ordinary blinks first: each drops 1-2 frames, far under the leave time
  for (let b = 0; b < 3; b++) { t += 2 * STEP; for (let i = 0; i < 12; i++) { rs.push(feed(t, [at(350)])); t += STEP; } }
  // then his eyes stay shut for 3 s: no frame is processed at all
  t += 3000;
  for (let i = 0; i < 40; i++) { rs.push(feed(t, [at(350)])); t += STEP; }
  assert.deepEqual(tally(rs), { left: 0, arrived: 1 }, 'one arrival at the start, and nothing else');
  assert.equal(tr.present, true);
});

test('blind gap: the owner\'s own eyes shut for 3 s (frames keep coming) is "closed", never "left"/"arrived"', () => {
  const { tr, at, feed } = rig({ seed: 45 });
  let t = 0;
  const rs = [];
  for (let i = 0; i < 40; i++) { rs.push(feed(t, [at(350)])); t += STEP; }
  for (let i = 0; i < 36; i++) {
    const st = feed(t, [at(350, { blink: 1 })]); t += STEP;
    rs.push(st);
    assert.equal(st.miss, false);
    assert.equal(st.owner.gaze, 'closed');
  }
  for (let i = 0; i < 12; i++) { rs.push(feed(t, [at(350)])); t += STEP; }
  assert.deepEqual(tally(rs), { left: 0, arrived: 1 });
  assert.equal(tr.present, true);
});

test('blind gap: an hour with no frames, the owner still there: no "left", no "arrived"; their spacing is learned afresh', () => {
  const { tr, at, feed } = rig({ seed: 36, ipd: 70 });
  let t = 0, st;
  for (let i = 0; i < 40; i++) { st = feed(t, [at(350)]); t += STEP; }
  assert.equal(st.ipd.settled, true);
  assert.equal(st.present, true);
  t += 3600 * 1000;                                       // an hour with no frames at all
  st = feed(t, [at(350)]); t += STEP;
  assert.equal(st.left, false, 'nothing showed that they left');
  assert.equal(st.arrived, false);
  assert.equal(st.present, true);
  assert.ok(st.owner);
  assert.equal(st.ipd.settled, false, 'what was learned about the face is dropped, quietly');
  assert.equal(st.ipd.n, 1, 'only this frame is learned from');
  // a short gap (under the leave time) keeps the session and what it learned
  const b = rig({ seed: 37 });
  let t2 = 0, s2;
  for (let i = 0; i < 40; i++) { s2 = b.feed(t2, [b.at(350)]); t2 += STEP; }
  t2 += b.tr.leaveMs - 2 * STEP;
  s2 = b.feed(t2, [b.at(350)]);
  assert.equal(s2.left, false);
  assert.equal(s2.blindGap, false);
  assert.equal(s2.ipd.settled, true);
});

test('blind gap: an hour with no frames and then nobody: "left" only after the leave count of processed misses', () => {
  for (const hz of [12, 4, 1]) {
    const r = rng(46), tr = new OwnerTracker({ bsSide: 'own', rateHz: hz });
    const step = 1000 / hz;
    let t = 0, st;
    for (let i = 0; i < 12 * hz; i++) { st = tr.update({ t, w: W, h: H, faces: [faceAt([PHONE.C[0], 60, 350], { cm, ipd: 62, look, sigma: 0.5, r }).face], calib, layout }); t += step; }
    assert.equal(st.present, true, `${hz} Hz: arrived`);
    t += 3600 * 1000;
    const leave = presenceCounts(hz).leave;
    for (let i = 1; i <= leave; i++) {
      st = tr.update({ t, w: W, h: H, faces: [], calib, layout }); t += step;
      assert.equal(st.left, i === leave, `${hz} Hz: "left" on processed miss ${i} of ${leave}`);
    }
    assert.equal(st.present, false);
    assert.equal(st.ipd.n, 0, 'everything about them dropped when they left');
  }
});

test('blind gap: misses either side of a gap add up only by processed frames', () => {
  const { tr, at, feed } = rig({ seed: 47 });
  let t = 0, st;
  for (let i = 0; i < 40; i++) { st = feed(t, [at(350)]); t += STEP; }
  for (let i = 0; i < 12; i++) { st = feed(t, []); t += STEP; assert.equal(st.left, false); }
  t += 5000;                                              // no frames
  for (let i = 0; i < 7; i++) { st = feed(t, []); t += STEP; assert.equal(st.left, false, `miss ${13 + i}`); }
  st = feed(t, []);
  assert.equal(st.left, true, 'the 20th processed miss');
  assert.equal(tr.present, false);
});

test('blind gap: somebody else in view keeps the same id across it, and is not listed as new again', () => {
  const r = rng(48), tr = new OwnerTracker({ bsSide: 'own' });
  const owner = () => faceAt([PHONE.C[0] - 40, 60, 450], { cm, ipd: 62, look, sigma: 0.5, r }).face;
  const other = () => faceAt([PHONE.C[0] + 110, 80, 300], { cm, ipd: 68, look, sigma: 0.5, r }).face;
  let t = 0, st;
  const go = (faces) => { st = tr.update({ t, w: W, h: H, faces, calib, layout }); t += STEP; return st; };
  for (let i = 0; i < 40; i++) go([owner()]);            // the owner arrives alone
  for (let i = 0; i < 20; i++) go([owner(), other()]);   // then somebody else comes into view
  assert.equal(st.others.length, 1);
  assert.ok(Math.abs(st.owner.Z - 450) < 40);
  const id = st.others[0].id;
  t += 3000;
  for (let i = 0; i < 30; i++) {
    go([owner(), other()]);
    assert.equal(st.left, false); assert.equal(st.arrived, false);
    assert.equal(st.others.length, 1, `frame ${i} after the gap`);
    assert.equal(st.others[0].id, id, 'the same person, not a new arrival');
    assert.ok(Math.abs(st.owner.Z - 450) < 40, `the owner stays the owner (${st.owner.Z})`);
  }
  // they leave by processed frames, not by time: 19 misses keep them, the 20th lets them go
  for (let i = 0; i < 19; i++) { go([owner()]); }
  assert.equal(tr.otherTracks.length, 1);
  go([owner()]);
  assert.equal(tr.otherTracks.length, 0);
});

test('blind gap: an arrival still being counted starts over after a gap (no arrival on fewer frames)', () => {
  const { tr, at, feed } = rig({ seed: 49 });
  let t = 0, st;
  for (let i = 0; i < 3; i++) { st = feed(t, [at(350)]); t += STEP; }
  t += 2500;
  const rs = [];
  for (let i = 0; i < 4; i++) { rs.push(feed(t, [at(350)])); t += STEP; }
  assert.ok(rs.every((x) => !x.arrived && !x.present), '3 + 4 frames across a gap are not an arrival');
  st = feed(t, [at(350)]);
  assert.equal(st.arrived, true, 'the 5th frame after the gap');
  assert.equal(tr.present, true);
});

test('reset(): camera stop, flip or page hide drops everything, silently', () => {
  const { tr, at, feed } = rig({ seed: 38 });
  let t = 0, st;
  for (let i = 0; i < 40; i++) { st = feed(t, [at(350)]); t += STEP; }
  assert.equal(st.ipd.settled, true);
  tr.reset();
  assert.equal(tr.present, false);
  assert.equal(tr.ipd.n, 0);
  assert.equal(tr.lastMid, null);
  assert.equal(tr._lastT, null);
  st = feed(0, [at(350)]);                               // an earlier time is fine after a reset
  assert.equal(st.dropped, false);
  assert.equal(st.left, false, 'a reset never says the owner left');
  assert.equal(st.ipd.n, 1);
});

test('rate: setRate with no usable number keeps the old rate; presence counts never go NaN', () => {
  for (const bad of [NaN, undefined, null, 0, -4, Infinity, 'x']) {
    const c = presenceCounts(bad);
    assert.deepEqual(c, presenceCounts(BASE_RATE_HZ), `${bad}`);
    const tr = new OwnerTracker({ rateHz: bad });
    assert.equal(tr.rateHz, BASE_RATE_HZ);
    tr.setRate(4);
    tr.setRate(bad);
    assert.equal(tr.rateHz, 4);
    assert.deepEqual(tr.counts, presenceCounts(4));
    assert.ok(Number.isFinite(tr.leaveMs));
  }
  // and the owner still arrives and leaves
  const { tr, at, feed } = rig({ seed: 39 });
  tr.setRate(NaN);
  let t = 0, st;
  for (let i = 0; i < 6; i++) { st = feed(t, [at(350)]); t += STEP; }
  assert.equal(st.present, true);
  for (let i = 0; i < 20; i++) { st = feed(t, []); t += STEP; }
  assert.equal(st.present, false);
  assert.equal(st.ipd.n, 0);
});

// ---- bad numbers: never a crash, never a made-up place ------------------------------------------

function goodOwner(seed = 41) {
  const { tr, at, feed } = rig({ seed });
  let t = 0, st;
  for (let i = 0; i < 40; i++) { st = feed(t, [at(350)]); t += STEP; }
  return { tr, at, feed, t, st };
}
const nanAt = (face, idx, v = NaN) => {
  const lm = face.landmarks.map((p) => ({ ...p }));
  for (const i of idx) lm[i] = v === undefined ? undefined : { x: v, y: v, z: 0 };
  return { ...face, landmarks: lm };
};

test('bad landmarks are a miss: all NaN, one missing, NaN mouth, NaN corner, NaN iris', () => {
  const cases = {
    'all NaN': (f) => nanAt(f, [...Array(478).keys()]),
    'one landmark missing': (f) => nanAt(f, [470], undefined),
    'NaN mouth': (f) => nanAt(f, [13, 14]),
    'NaN corner': (f) => nanAt(f, [133]),
    'NaN iris centre': (f) => nanAt(f, [473]),
    'Infinity iris edge': (f) => nanAt(f, [475], Infinity),
    'not an array': () => ({ landmarks: 'x' }),
    'null face': () => null,
  };
  for (const [name, spoil] of Object.entries(cases)) {
    const g = goodOwner();
    let t = g.t, st;
    assert.doesNotThrow(() => { st = g.feed(t, [spoil(g.at(350))]); }, name);
    t += STEP;
    assert.equal(st.miss, true, name);
    assert.equal(st.owner, null, name);
    assert.equal(st.others.length, 0, name);
    // a bad face next to a good one doesn't spoil the good one
    st = g.feed(t, [spoil(g.at(350)), g.at(350)]);
    assert.equal(st.miss, false, name);
    for (const k of ['L', 'R', 'mouth', 'mid']) assert.ok(finite3(st.owner[k]), `${name}: owner.${k}`);
    const sf = makeSightFrame({ cam: 'front', t, owner: st.owner, calib });
    for (const k of ['L', 'R', 'mouth']) assert.ok(finite3(sf.owner[k]), `${name}: SightFrame owner.${k}`);
  }
});

test('bad landmarks on the first frame of a session never seed a filter with nothing', () => {
  const { at, feed } = rig({ seed: 42 });
  let t = 0, st;
  st = feed(t, [nanAt(at(350), [13, 14])]); t += STEP;
  assert.equal(st.miss, true);
  for (let i = 0; i < 10; i++) { st = feed(t, [at(350)]); t += STEP; }
  for (const k of ['L', 'R', 'mouth', 'mid']) assert.ok(finite3(st.owner[k]), k);
});

test('a calibration with a lens spot that is not two numbers falls back to the default, never to the page corner', () => {
  const g0 = goodOwner(43);
  const ref = g0.st.owner.mid;
  for (const bad of [[NaN, NaN], [null, null], [1], 'x', undefined]) {
    const { tr, at } = rig({ seed: 43 });
    let t = 0, st;
    for (let i = 0; i < 40; i++) { st = tr.update({ t, w: W, h: H, faces: [at(350)], calib: { ...calib, cam: bad }, layout }); t += STEP; }
    assert.equal(st.miss, false);
    assert.equal(st.cm.calibOk, false);
    for (const k of ['L', 'R', 'mouth', 'mid']) assert.ok(finite3(st.owner[k]), `${bad}: ${k}`);
    // placed from the default lens spot (top centre of a 412 px page), not from [0, 0]
    const d = defaultCalib({ cam: 'front' });
    const cmD = camModel(null, 'front', W, H);
    assert.deepEqual(cmD.C, [d.cam[0], d.cam[1], 0]);
    assert.ok(Math.abs(st.owner.mid[0] - ref[0] - (d.cam[0] - calib.cam[0])) < 5, `${bad}: x ${st.owner.mid[0]}`);
    assert.ok(Math.abs(st.owner.mid[2] - ref[2]) < 15, `${bad}: z ${st.owner.mid[2]}`);
  }
  // a field of view or f that is no use falls back on its own
  for (const fovH of [NaN, 0, 180, -3]) assert.ok(camModel({ ...calib, fovH }, 'front', W, H).f > 0);
  assert.ok(camModel({ ...calib, f: NaN }, 'front', W, H).f > 0);
});

test('a frame size that is not two positive numbers is a miss', () => {
  for (const [w, h] of [[NaN, 640], [0, 0], [undefined, undefined], [-480, 640]]) {
    const g = goodOwner(44);
    let st;
    assert.doesNotThrow(() => { st = g.tr.update({ t: g.t, w, h, faces: [g.at(350)], calib, layout }); });
    assert.equal(st.miss, true);
    assert.equal(st.owner, null);
  }
});

test('two iris centres on one spot (no eye-pair angle) is a miss, not a face at infinity', () => {
  const g = goodOwner(45);
  const f = g.at(350);
  const lm = f.landmarks.map((p) => ({ ...p }));
  for (let j = 0; j < 5; j++) lm[473 + j] = { ...lm[468 + j] };   // both rings on top of each other
  const st = g.feed(g.t, [{ ...f, landmarks: lm }]);
  assert.equal(st.miss, true);
  assert.equal(st.owner, null);
});

test('ownerForFrame gives null for anything with a non-finite eye or mouth', () => {
  const ok = { L: [1, 2, 3], R: [4, 5, 6], mouth: [7, 8, 9], conf: 1, gaze: 'screen', gazeDir: null };
  assert.ok(ownerForFrame(ok));
  assert.equal(ownerForFrame({ ...ok, mouth: [null, null, 3] }), null);
  assert.equal(ownerForFrame({ ...ok, L: [NaN, 0, 0] }), null);
  assert.equal(ownerForFrame({ ...ok, R: undefined }), null);
});

// ---- the back camera and the SightFrame ------------------------------------------------------------

test('§5.1: back-camera labels and boxes that are no use', () => {
  const bcm = camModel(null, 'back', W, H);
  for (const label of ['constructor', '__proto__', 'toString', 'hasOwnProperty']) {
    const th = backThing({ originX: 100, originY: 100, width: 50, height: 50 }, label, bcm);
    assert.equal(th.dist, THING_DIST_MM.none, label);
  }
  for (const box of [{ originX: NaN, originY: 0, width: 10, height: 10 }, { originX: 0, originY: 0, width: undefined, height: 3 },
    { originX: 0, originY: 0, width: 0, height: 0 }, { originX: 5, originY: 5, width: 0, height: 40 }, null]) {
    assert.equal(backThing(box, 'cup', bcm), null);
  }
});

test('§5.1: a back-camera face with coincident irises is not read; a very far one is clamped and rough', () => {
  const bcm0 = camera({ w: W, h: H, fovDeg: 66, cam: 'back', C: [0, 0, 0] });
  const bcm = camModel(null, 'back', W, H);
  const { face } = makeFace({ cm: bcm0, mid: [0, 0, -1200], yaw: Math.PI, ipd: 63 });
  const lm = face.landmarks.map((p) => ({ ...p }));
  for (let j = 0; j < 5; j++) lm[473 + j] = { ...lm[468 + j] };
  assert.equal(backFace({ ...face, landmarks: lm }, bcm), null);
  const far = makeFace({ cm: bcm0, mid: [0, 0, -20000], yaw: Math.PI, ipd: 63 }).face;
  const f = backFace(far, bcm);
  assert.ok(f, 'read');
  assert.ok(f.dist <= 5000 && f.rough === true, `${f.dist}`);
  assert.equal(backFace(nanAt(face, [...Array(478).keys()]), bcm), null);
});

test('§8: with no camera (eyes off) his inner and screen targets go on; nothing seen is carried', () => {
  const owner = { L: [20, 40, 350], R: [44, 40, 350], mouth: [32, 110, 360], conf: 0.9, gaze: 'screen', gazeDir: null };
  for (const kind of ['inner', 'screen']) {
    const sf = makeSightFrame({ cam: null, t: 0, owner, target: { id: 'a', kind, conf: 1, onset: false } });
    assert.equal(sf.cam, null);
    assert.equal(sf.owner, null);
    assert.equal(sf.target.kind, kind);
  }
  for (const kind of ['owner', 'face', 'thing', 'motion']) {
    assert.equal(makeSightFrame({ cam: null, t: 0, owner, target: { id: 'a', kind } }).target, null, kind);
  }
  // the back camera keeps them too, and still drops the owner
  assert.equal(makeSightFrame({ cam: 'back', t: 0, target: { kind: 'inner' } }).target.kind, 'inner');
  assert.equal(makeSightFrame({ cam: 'back', t: 0, target: { kind: 'owner' } }).target, null);
});

// ---- the One Euro filter's own clock rules ---------------------------------------------------------

test('One Euro: a time that is not a number is ignored and never stored; a big step back re-seeds', () => {
  const f = new OneEuro();
  assert.equal(f.filter(10, NaN), null, 'nothing yet');
  assert.equal(f.t, null);
  assert.equal(f.filter(10, 0), 10);
  assert.equal(f.filter(50, undefined), 10);
  assert.equal(f.t, 0);
  const a = f.filter(20, 100);
  assert.equal(f.filter(500, 100 - BACK_TOLERANCE_MS + 1), a, 'a late frame changes nothing');
  assert.equal(f.filter(500, 100 - BACK_TOLERANCE_MS - 1000), 500, 'a clock jump back starts over');
  assert.ok(f.filter(510, 100 - BACK_TOLERANCE_MS - 1000 + 83) > 500);
  assert.equal(new OneEuro().filter(NaN, 0), null);
});

test('One Euro: numbers so large the arithmetic overflows start the filter over, never stick at NaN', () => {
  const f = new OneEuro();
  f.filter(0, 0);
  f.filter(1e308, 1);
  const x = f.filter(-1e308, 2);
  assert.ok(Number.isFinite(x), `${x}`);
  assert.ok(Number.isFinite(f.x) && Number.isFinite(f.dx));
  assert.equal(f.filter(5, 100), f.x);
  assert.ok(Number.isFinite(f.filter(6, 183)));
});

test('frame difference: a size that is not a positive whole number gives no blobs, never a throw', () => {
  const a = new Uint8Array(160 * 120), b = new Uint8Array(160 * 120).fill(200);
  for (const [w, h] of [[-1, 120], [160, -5], [0, 120], [1.5, 120], [NaN, 120], [1e9, 1e9], ['160', 120]]) {
    const out = motionBlobs(a, b, { w, h });
    assert.deepEqual(out, { changed: 0, phoneMoved: false, blobs: [] }, `${w} x ${h}`);
  }
  assert.equal(motionBlobs(a, b).phoneMoved, true, 'the default size still works');
});

test('§5.1: a back-camera thing carries the detector score: a candidate from 0.5, a word from 0.6', () => {
  const bcm = camModel(null, 'back', W, H);
  const box = { originX: 100, originY: 100, width: 50, height: 50 };
  assert.deepEqual(THING_SCORE, { candidate: 0.5, word: 0.6 });
  const cases = [[0.45, false, false], [0.5, true, false], [0.59, true, false], [0.6, true, true], [0.9, true, true]];
  for (const [score, cand, word] of cases) {
    const th = backThing(box, 'cup', bcm, score);
    assert.equal(th.conf, score);
    assert.equal(th.candidate, cand, `${score}`);
    assert.equal(th.word, word, `${score}`);
  }
  for (const score of [undefined, NaN, null, 'high']) {
    const th = backThing(box, 'cup', bcm, score);
    assert.equal(th.conf, null);
    assert.equal(th.candidate, false);
    assert.equal(th.word, false);
  }
});

test('§4.3: a face box that is not four finite numbers never makes "at him"', () => {
  const tr = new OwnerTracker({ bsSide: 'own', gaze: { kh: 30, kv: 25, bh: 0, bv: 0, missMm: 10 } });
  const r = rng(51);
  let t = 0, st;
  for (let i = 0; i < 18; i++) {
    const { face } = makeFace({ cm, mid: [PHONE.C[0], 60, 350], look: [33, 41, 0], sigma: 0.3, r });
    st = tr.update({ t, w: W, h: H, faces: [face], calib, layout: { glass: PHONE.glass, face: [NaN, 20, 48, 62] } });
    t += STEP;
  }
  assert.equal(st.owner.gaze, 'screen');
});
