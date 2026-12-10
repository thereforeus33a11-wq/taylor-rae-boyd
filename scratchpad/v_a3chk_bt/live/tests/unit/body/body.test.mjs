// BODY unit tests (Node, no DOM): the wall state machine, the snap timeline, touch detection math, the mirror,
// features, beats, the state vector, and bindTouch against a fake canvas.
//   node --test tests/unit/body/body.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Body, TouchTracker, regionAt, WALL, SNAP, TOUCH } from '../../../js/body.js';
import { DEFAULT_REGIONS, PITCH } from '../../../js/rig.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const RIG_JSON = JSON.parse(readFileSync(path.resolve(HERE, '../../../rig/rig.json'), 'utf8'));
const FACES = Object.keys(RIG_JSON.plates);

// deterministic Math.random for every test (the body is full of jitter)
function seed(s = 1) {
  let a = (s + Number(process.env.BODY_SEED || 0) * 7919) >>> 0;     // BODY_SEED=n varies every test's dice
  Math.random = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

function stubRig() {
  return {
    params: { expr: 'neutral', prevExpr: 'neutral', exprT: 1, lids: 'open', blink: 0, gaze: [0, 0], mouth: null, prevMouth: null,
      mouthT: 1, mouthAmt: 0, roll: 0, headT: [0, 0], turn: [0, 0], breath: 0, sway: [0, 0], body: 0, smileHold: 0, pitch: 0, still: 0 },
    regions: DEFAULT_REGIONS,
    M: { plates: RIG_JSON.plates, mouths: RIG_JSON.mouths },
  };
}

function make(s = 1) {
  seed(s);
  const events = [];
  const rig = stubRig();
  const body = new Body(rig, { bus: { emit: (e) => { events.push(e); return e; } } });
  return { body, p: rig.params, events, rig };
}

const FPS = 60;
function run(body, secs, opts = {}, each = null) {
  const n = Math.round(secs * FPS);
  for (let i = 0; i < n; i++) { body.update(1 / FPS, typeof opts === 'function' ? opts(i) : opts); if (each) each(i); }
}
const dominant = (p) => (p.exprT >= 0.5 ? p.expr : p.prevExpr);
const near = (a, b, eps = 1e-6) => Math.abs(a - b) <= eps;
// how much the head moves: summed absolute frame-to-frame change of all head/body channels
function motion(body, p, secs, opts = {}) {
  let last = null, sum = 0;
  run(body, secs, opts, () => {
    const v = [p.headT[0], p.headT[1], p.turn[0], p.turn[1], p.roll * 100, p.body, p.sway[0], p.sway[1]];
    if (last) sum += v.reduce((s, x, i) => s + Math.abs(x - last[i]), 0);
    last = v;
  });
  return sum;
}

// ---------------------------------------------------------------------------------------------------------------
test('rig.json regions match the rig defaults (his rig); pitch calibration constants are sane', () => {
  const { _note, ...json } = RIG_JSON.regions;
  assert.ok(_note);
  assert.deepEqual(json, DEFAULT_REGIONS);
  assert.equal(RIG_JSON.subject, 'taylor-him');
  assert.deepEqual(RIG_JSON.size, [1664, 2496]);
  assert.deepEqual(RIG_JSON.plate_box, [720, 224, 976, 512]);
  assert.deepEqual(RIG_JSON.mouth_box, [779, 423, 900, 498]);
  assert.deepEqual(DEFAULT_REGIONS.navel, { x: 838, y: 985, r: 55 });
  assert.deepEqual(DEFAULT_REGIONS.stomach, [692, 848, 998, 1030]);
  assert.deepEqual(DEFAULT_REGIONS.face, [700, 315, 1010, 506]);
  // his face touch box (the body step's, not the plate box) holds both eyes and the mouth
  const F = DEFAULT_REGIONS.face, mb = RIG_JSON.mouth_box, { L, R } = RIG_JSON.iris.rest;
  for (const [x, y] of [L, R, [(mb[0] + mb[2]) / 2, (mb[1] + mb[3]) / 2]]) assert.ok(x >= F[0] && x <= F[2] && y >= F[1] && y <= F[3], `${x},${y}`);
  // the nod's falloff sits between his irises, so a chin-down tilt keeps the eye line level
  assert.ok(Math.hypot(PITCH.center[0] - (L[0] + R[0]) / 2, PITCH.center[1] - (L[1] + R[1]) / 2) < 3, String(PITCH.center));
  assert.ok(PITCH.px * 10 > 14 && PITCH.px * 10 < 20, 'ten degrees moves the eyes ~16 px');
  assert.equal(FACES.length, 13);
});

test('wall from a resting face: smile rises to mid-width and freezes, chin down 10, still, smileHold 1', () => {
  const { body, p, events } = make(2);
  run(body, 1);
  assert.equal(body.wall, false);
  body.setWall(true, { reason: 'before_after' });
  assert.equal(body.wall, true);
  assert.deepEqual(events.filter(e => e.kind === 'body.wall').map(e => e.data), [{ on: true, reason: 'before_after' }]);
  assert.equal(events.at(-1).source, 'body');
  run(body, 1 / FPS);
  assert.equal(p.expr, 'smile'); assert.equal(p.prevExpr, 'neutral');
  run(body, 0.6);
  assert.ok(near(p.exprT, WALL.width), `exprT held at ${WALL.width}, got ${p.exprT}`);
  assert.ok(near(p.pitch, WALL.pitch, 1e-3), `pitch 10, got ${p.pitch}`);
  assert.equal(p.smileHold, 1);
  assert.equal(p.still, 1);
  run(body, 5);                                              // nothing moves the held face
  assert.equal(p.expr, 'smile'); assert.ok(near(p.exprT, WALL.width));
});

test('wall: pitch eases in over ~400 ms', () => {
  const { body, p } = make(3);
  run(body, 0.5);
  body.setWall(true);
  run(body, 0.1); const a = p.pitch;
  run(body, 0.1); const b = p.pitch;
  run(body, 0.25); const c = p.pitch;
  assert.ok(a > 0 && a < 4, `early ${a}`);
  assert.ok(b > a && b < 10, `mid ${b}`);
  assert.ok(near(c, 10, 1e-3), `end ${c}`);
});

test('wall: feel is queued (last wins), look honours only "at", nods/asides/beats are off', () => {
  const { body, p } = make(4);
  run(body, 0.5);
  body.setWall(true, { reason: 'relayed' });
  run(body, 0.5);
  body.feel('worried', 0.8);
  body.feel('grin', 0.9);
  run(body, 0.5);
  assert.equal(p.expr, 'smile'); assert.ok(near(p.exprT, WALL.width));
  assert.deepEqual(body._wall.queued, { name: 'grin', s: 0.9 });
  body.look('away', 2);
  assert.equal(body.attn.kind, 'at');
  body.look('at');
  assert.equal(body.attn.kind, 'at');
  const v = body.hy.v; body.nod(1); assert.equal(body.hy.v, v, 'no nods');
  body.setThinking(true); assert.equal(body.attn.kind, 'at', 'no thinking glance');
  body.phrase('you sure about that?'); assert.equal(body.question, false, 'no question tilt');
  assert.equal(body.beat('sigh'), false);
  body.setListening(true);
  run(body, 10);
  assert.equal(body.attn.kind, 'at');
  assert.notEqual(body.expr.name, 'think', 'the long-think face never shows through the wall');
});

test('wall: perfectly still (head/body motion x0.1 or less), blinks rarer, breath shallower, lips live', () => {
  const a = make(5);
  run(a.body, 1);
  const normal = motion(a.body, a.p, 6);
  const b = make(5);
  run(b.body, 1);
  b.body.setWall(true);
  run(b.body, 0.6);
  const held = motion(b.body, b.p, 6);
  assert.ok(held < normal * 0.2, `still: ${held.toFixed(2)} vs ${normal.toFixed(2)}`);

  const blinks = (body, p, secs) => { let n = 0, was = 0; run(body, secs, {}, () => { if (p.blink > 0.9 && was <= 0.9) n++; was = p.blink; }); return n; };
  const breathMax = (body, p, secs) => { let m = 0; run(body, secs, {}, () => { m = Math.max(m, p.breath); }); return m; };
  const c = make(6); run(c.body, 1);
  const nb = blinks(c.body, c.p, 120), nbr = breathMax(c.body, c.p, 10);
  const d = make(6); run(d.body, 1); d.body.setWall(true); run(d.body, 0.6);
  const wb = blinks(d.body, d.p, 120), wbr = breathMax(d.body, d.p, 10);
  assert.ok(wb > 0, 'she still blinks');
  assert.ok(wb < nb * 0.8, `blinks rarer: ${wb} vs ${nb}`);
  assert.ok(near(wbr, nbr * WALL.breath, 0.05), `breath depth x0.6: ${wbr.toFixed(2)} vs ${nbr.toFixed(2)}`);

  // lip sync draws over the held smile
  run(d.body, 0.5, (i) => ({ mouth: { amt: 0.6, vis: i % 12 < 6 ? 'A' : 'O' } }));
  assert.ok(d.p.mouthAmt > 0.5); assert.ok(['A', 'O'].includes(d.p.mouth));
  assert.equal(d.p.expr, 'smile'); assert.equal(d.p.smileHold, 1);
  // her eyes still follow their face
  run(d.body, 0.5, { face: { present: true, x: 0.8, y: 0 } });
  assert.ok(d.p.gaze[0] > 2.5, `eyes track: ${d.p.gaze[0]}`);
});

test('wall release: ~300 ms ramp, then the queued feel lands', () => {
  const { body, p, events } = make(7);
  run(body, 0.5);
  body.setWall(true, { reason: 'past_moment' });
  run(body, 0.6);
  body.feel('laugh', 0.9);
  body.setWall(false, { reason: 'exit' });
  assert.equal(body.wall, false);
  assert.deepEqual(events.filter(e => e.kind === 'body.wall').map(e => e.data.on), [true, false]);
  assert.equal(events.at(-1).data.reason, 'exit');
  run(body, 0.15);
  assert.equal(p.expr, 'smile', 'still held while releasing');
  assert.ok(p.pitch > 0.5 && p.pitch < 9.5, `pitch easing out: ${p.pitch}`);
  run(body, 0.25);
  assert.equal(body.expr.name, 'laugh');
  run(body, 0.3);
  assert.equal(p.expr, 'laugh'); assert.equal(p.exprT, 1);
  assert.ok(near(p.pitch, 0, 1e-3)); assert.equal(p.smileHold, 0); assert.equal(p.still, 0);
});

test('wall release with nothing queued: the smile finishes widening (warm again)', () => {
  const { body, p } = make(8);
  run(body, 0.5); body.setWall(true); run(body, 0.6);
  body.setWall(false); run(body, 0.6);
  assert.equal(p.expr, 'smile'); assert.equal(p.exprT, 1);
});

test('wall pins: grin stays, laugh holds an open-eyed grin, think pins the full smile, mid-blends stop where they are', () => {
  const cases = [
    [{ expr: 'grin', prevExpr: 'grin', exprT: 1 }, 'grin', 1],
    [{ expr: 'laugh', prevExpr: 'laugh', exprT: 1 }, 'grin', 1],
    [{ expr: 'think', prevExpr: 'think', exprT: 1 }, 'smile', 1],
    [{ expr: 'smile', prevExpr: 'neutral', exprT: 0.62 }, 'smile', 0.62],        // rising smile: stops right there
    [{ expr: 'neutral', prevExpr: 'smile', exprT: 0.3 }, 'smile', 0.7],          // fading smile: same blend, held
    [{ expr: 'smile', prevExpr: 'think', exprT: 0.6 }, 'smile', 1],              // smile over another face: finish it
    [{ expr: 'neutral', prevExpr: 'neutral', exprT: 1 }, 'smile', WALL.width],
  ];
  for (const [state, face, cap] of cases) {
    const { body, p } = make(9);
    run(body, 0.2);
    body.expr = { name: state.expr, s: 1, at: body.t, hold: 1e9 };
    Object.assign(p, state);
    body.setWall(true);
    run(body, 0.5);
    assert.equal(p.expr, face, JSON.stringify(state));
    assert.ok(near(p.exprT, cap, 1e-9), `${JSON.stringify(state)} -> exprT ${p.exprT}, want ${cap}`);
  }
});

test('wall: idempotent events; asleep drops it at once; re-raise during the release ramp keeps the face', () => {
  const { body, p, events } = make(10);
  run(body, 0.3);
  body.setWall(true, { reason: 'a' }); body.setWall(true, { reason: 'b' });
  body.setWall(false); body.setWall(false);
  assert.equal(events.filter(e => e.kind === 'body.wall').length, 2);
  run(body, 0.1);
  body.setWall(true, { reason: 'drag-back' });                 // inside the 300 ms ramp
  run(body, 0.6);
  assert.equal(p.expr, 'smile'); assert.ok(near(p.exprT, WALL.width)); assert.ok(near(p.pitch, 10, 1e-3));
  body.setAsleep(true);
  assert.equal(body.wall, false);
  assert.deepEqual(events.at(-1).data, { on: false, reason: 'asleep' });
  assert.equal(body._wall.show, false);
});

test('setState: valence moves the baseline and liveliness; emotion feels; wall toggles; speaking hint', () => {
  const { body, p, events } = make(11);
  run(body, 0.3);
  body.setState({ valence: 0.8 });
  assert.equal(body.baseline, 'smile');
  run(body, 0.5);
  assert.equal(p.expr, 'smile');
  assert.ok(body.live > 1);
  body.setState({ valence: -0.6 });
  assert.equal(body.baseline, 'neutral'); assert.ok(body.live < 0.85);
  body.setState({ emotion: { name: 'surprised', s: 0.9 } });
  assert.equal(body.expr.name, 'surprised');
  body.setState({ emotion: 'mad' });
  assert.equal(body.expr.name, 'angry');
  body.setState({ wall: true });
  assert.equal(body.wall, true);
  assert.equal(events.at(-1).data.reason, 'state');
  body.setState({ wall: false });
  assert.equal(body.wall, false);
  body.setState({ speaking: true }); run(body, 0.1);
  assert.equal(body.speaking, true);
  body.setState({ speaking: null }); run(body, 0.1);
  assert.equal(body.speaking, false);
});

// ---------------------------------------------------------------------------------------------------------------
test('snap: hard cut to cold on the call, head back/up, eyes on the hand, breath held, still; warm by 2.0 s', () => {
  const { body, p, events } = make(12);
  run(body, 1);
  const b0 = p.breath;
  assert.equal(body.snap({ x: 838, y: 990 }), true);
  assert.equal(p.expr, 'annoyed'); assert.equal(p.prevExpr, 'annoyed'); assert.equal(p.exprT, 1);   // no crossfade
  assert.ok(p.gaze[1] > 3, 'eyes down at the hand');
  run(body, 1 / FPS);
  assert.equal(dominant(p), 'annoyed', 'cold within one update');
  run(body, 0.1);
  assert.ok(p.headT[1] < -3, `head jerked up: ${p.headT[1]}`);
  assert.ok(p.pitch < -2, `chin up: ${p.pitch}`);
  assert.ok(p.breath > b0 || p.breath > 0.6, 'sharp intake');
  const held = p.breath;
  let maxBlink = 0, breathDrift = 0;
  run(body, 0.6, {}, () => { breathDrift = Math.max(breathDrift, Math.abs(p.breath - held)); });   // to ~0.8 s
  assert.ok(breathDrift < 0.15, `breath held: drift ${breathDrift}`);
  const still = motion(body, p, 0.5);                                                                 // 0.8 .. 1.3 s
  run(body, 0.0);
  assert.ok(still < 3, `still: ${still}`);
  run(body, 0.1, {}, () => { maxBlink = Math.max(maxBlink, p.blink); });
  assert.equal(maxBlink, 0, 'no blink while cold');
  assert.equal(dominant(p), 'annoyed', 'still cold at 1.4 s');
  run(body, 2.0 - body.t + body._snap.t0);
  assert.ok(['grin', 'laugh'].includes(dominant(p)), `warm by 2.0 s: ${dominant(p)}`);
  assert.equal(p.exprT, 1, 'crossfade done');
  run(body, 0.5);
  assert.ok(Math.abs(p.pitch) < 0.05);
  assert.equal(body._snap, null);
  assert.equal(events.filter(e => e.kind !== 'body.wall').length, 0, 'snap() itself emits nothing; bindTouch does');
});

test('snap: 1.2 s cooldown; cancels the wall; a wall raised mid-reflex waits; a feel mid-reflex lands at the warm reset', () => {
  const { body, p, events } = make(13);
  run(body, 0.5);
  body.setWall(true, { reason: 'before_after' });
  run(body, 0.5);
  assert.equal(body.snap(), true);
  assert.equal(body.wall, false);
  assert.deepEqual(events.at(-1).data, { on: false, reason: 'snap' });
  assert.equal(p.smileHold, 0);
  run(body, 0.5);
  assert.equal(body.snap(), false, 'cooldown');
  body.feel('laugh', 0.8);
  run(body, 0.8);
  assert.equal(body.snap(), true, 'cooldown over at 1.3 s');                  // restarts the reflex, keeps the feel
  body.setWall(true, { reason: 'relayed' });
  assert.equal(body.wall, true, 'pending wall reads as on');
  assert.equal(events.filter(e => e.kind === 'body.wall').length, 2, 'no event until it shows');
  run(body, 1.9);
  assert.equal(body.expr.name, 'laugh', 'queued feel at the warm reset');
  run(body, 0.6);
  assert.equal(body._snap, null);
  assert.equal(events.filter(e => e.kind === 'body.wall').at(-1).data.on, true);
  run(body, 0.5);
  assert.ok(near(p.pitch, 10, 1e-3), 'the pending wall shows after the reflex');
});

test('snap while asleep: eyes open for the reflex, back to sleep after if nobody woke him', () => {
  const { body, p } = make(14);
  body.setAsleep(true); run(body, 1);
  assert.ok(p.blink > 0.9);
  body.snap({ x: 838, y: 985 });
  run(body, 0.05);
  assert.equal(p.blink, 0);
  run(body, 3);
  assert.equal(body._snap, null);
  run(body, 1);
  assert.ok(p.blink > 0.9); assert.equal(p.expr, 'neutral');
});

// ---------------------------------------------------------------------------------------------------------------
// the snap is retired, but its "eyes on the hand" aims from between his eyes (about (835, 370) on his rig)
test('snap (retired machinery): eyes go to the hand, measured from between his eyes', () => {
  const at = (x, y) => { const { body, p } = make(17); run(body, 0.3); body.snap({ x, y }); return p.gaze.slice(); };
  const c = at(835, 370);
  assert.ok(Math.abs(c[0]) < 0.05 && Math.abs(c[1] - 0.4) < 0.05, `a hand between his eyes: straight ahead ${c}`);
  const left = at(1320, 1180), right = at(350, 1180), up = at(838, 120);
  assert.ok(left[0] > 3 && left[1] > 3, `his left hand (image right, low): ${left}`);
  assert.ok(right[0] < -3 && right[1] > 3, `his right hand (image left, low): ${right}`);
  assert.ok(Math.abs(up[0]) < 0.2 && up[1] < -1, `his hair: eyes up ${up}`);
});

test('regionAt: every part of him', () => {
  const R = DEFAULT_REGIONS;
  const cases = [[838, 985, 'navel'], [720, 880, 'stomach'], [980, 1000, 'stomach'], [830, 400, 'face'], [800, 600, 'chest'],
    [1000, 700, 'chest'], [500, 980, 'arm'], [1117, 900, 'arm'], [300, 1150, 'arm'], [1300, 1150, 'arm'], [620, 100, 'hair'],
    [650, 450, 'hair'], [1040, 400, 'hair'], [800, 1100, 'hips'], [700, 1800, 'leg'], [100, 100, null], [1600, 2400, null]];
  for (const [x, y, want] of cases) assert.equal(regionAt(R, x, y), want, `${x},${y}`);
  assert.equal(regionAt(null, 1, 1), null);
});

// identity mapping: CSS px == image px. The snap is retired for him (TOUCH.snap false): a navel or stomach touch is a
// poke like any other. The pure snap math stays tested with the switch turned on (ttSnap) so the machinery is honest.
const tt = () => new TouchTracker({ regions: DEFAULT_REGIONS });
const ttSnap = () => new TouchTracker({ regions: DEFAULT_REGIONS, opts: { snap: true } });
function swipe(tr, from, to, { pxPerSec, stepMs = 16, id = 1, up = true }) {
  const out = [];
  const dist = Math.hypot(to[0] - from[0], to[1] - from[1]), dur = dist / pxPerSec * 1000, n = Math.max(1, Math.ceil(dur / stepMs));
  let t = 1000;
  out.push(...tr.down({ id, x: from[0], y: from[1], t }));
  for (let i = 1; i <= n; i++) {
    const k = i / n; t = 1000 + dur * k;
    out.push(...tr.move({ id, x: from[0] + (to[0] - from[0]) * k, y: from[1] + (to[1] - from[1]) * k, t }));
  }
  if (up) out.push(...tr.up({ id, x: to[0], y: to[1], t: t + 5 }));
  return out;
}

test('touch: the snap is off for him; a navel tap is a poke on pointerup', () => {
  assert.equal(TOUCH.snap, false);
  const off = tt();
  assert.deepEqual(off.down({ id: 1, x: 845, y: 990, t: 0 }), []);
  assert.deepEqual(off.up({ id: 1, x: 845, y: 990, t: 50 }), [{ type: 'poke', region: 'navel', x: 845, y: 990, slow: false }]);
});

test('touch (snap switched on): a tap in the navel circle fires on pointerdown', () => {
  const tr = ttSnap();
  const a = tr.down({ id: 1, x: 845, y: 990, t: 0 });
  assert.equal(a.length, 1); assert.equal(a[0].type, 'snap'); assert.equal(a[0].how, 'tap');
  assert.deepEqual(tr.up({ id: 1, x: 845, y: 990, t: 50 }), [], 'one snap per touch');
});

test('touch (snap switched on): a quick tap on the stomach fires on pointerup; a lingering one is a poke', () => {
  const off = tt();
  off.down({ id: 1, x: 720, y: 880, t: 0 });
  assert.deepEqual(off.up({ id: 1, x: 720, y: 880, t: TOUCH.tapMs }), [{ type: 'poke', region: 'stomach', x: 720, y: 880, slow: false }],
    'snap off: a quick stomach tap is a poke');
  let tr = ttSnap();
  assert.deepEqual(tr.down({ id: 1, x: 720, y: 880, t: 0 }), []);
  const a = tr.up({ id: 1, x: 720, y: 880, t: TOUCH.tapMs });
  assert.equal(a[0].type, 'snap'); assert.equal(a[0].how, 'tap');
  tr = ttSnap();
  tr.down({ id: 2, x: 720, y: 880, t: 0 });
  assert.deepEqual(tr.up({ id: 2, x: 720, y: 880, t: 300 }), [{ type: 'poke', region: 'stomach', x: 720, y: 880, slow: true }]);
});

test('touch: a slow drag across the stomach toward the navel is a poke, not a snap', () => {
  const a = swipe(tt(), [700, 870], [800, 960], { pxPerSec: 250 });
  assert.equal(a.length, 1); assert.equal(a[0].type, 'poke'); assert.equal(a[0].region, 'stomach'); assert.equal(a[0].slow, true);
});

test('touch (snap switched on): a fast swipe at the navel fires mid-move (from the side, and from the face downward)', () => {
  const off = swipe(tt(), [450, 985], [800, 985], { pxPerSec: 1500 });
  assert.ok(off.every(x => x.type !== 'snap'), 'snap off: no snap from a swipe');
  let a = swipe(ttSnap(), [450, 985], [800, 985], { pxPerSec: 1500 });
  assert.equal(a.length, 1); assert.equal(a[0].type, 'snap'); assert.equal(a[0].how, 'swipe');
  assert.ok(a[0].speed >= TOUCH.swipeSpeed); assert.ok(a[0].x < 700, `fired before arriving: x ${a[0].x}`);
  a = swipe(ttSnap(), [830, 400], [835, 960], { pxPerSec: 2000 });
  assert.equal(a[0].type, 'snap'); assert.equal(a[0].how, 'swipe');
  assert.ok(Math.hypot(a[0].x - 838, a[0].y - 985) <= TOUCH.nearPx + 1, 'fired once within 300 px');
});

test('touch (snap switched on): fast swipes away from the navel, or aimed elsewhere, or still far off, do not fire', () => {
  let a = swipe(ttSnap(), [1010, 1015], [1300, 1015], { pxPerSec: 2500 });     // away (from his hip, outward)
  assert.ok(a.every(x => x.type !== 'snap'), JSON.stringify(a));
  assert.equal(a.at(-1).type, 'poke'); assert.equal(a.at(-1).region, 'hips');
  a = swipe(ttSnap(), [680, 860], [530, 740], { pxPerSec: 2500 });                // near, but aimed up-left
  assert.ok(a.every(x => x.type !== 'snap'), JSON.stringify(a));
  a = swipe(ttSnap(), [838, 200], [838, 600], { pxPerSec: 2500 });                // toward it, but stops > 300 px away
  assert.ok(a.every(x => x.type !== 'snap'), JSON.stringify(a));
  a = swipe(ttSnap(), [450, 985], [700, 985], { pxPerSec: 500 });                 // toward it, too slow
  assert.ok(a.every(x => x.type !== 'snap'), JSON.stringify(a));
});

test('touch: pokes elsewhere carry the region and whether they were slow', () => {
  const tr = tt();
  tr.down({ id: 1, x: 830, y: 400, t: 0 });
  assert.deepEqual(tr.up({ id: 1, x: 830, y: 400, t: 90 }), [{ type: 'poke', region: 'face', x: 830, y: 400, slow: false }]);
  tr.down({ id: 2, x: 620, y: 100, t: 0 });
  assert.equal(tr.up({ id: 2, x: 620, y: 100, t: 900 })[0].region, 'hair');
  tr.down({ id: 3, x: 100, y: 100, t: 0 });
  assert.deepEqual(tr.up({ id: 3, x: 100, y: 100, t: 50 }), [], 'background: nothing');
  tr.down({ id: 4, x: 830, y: 400, t: 0 });
  assert.deepEqual(tr.cancel({ id: 4 }), []);
  assert.deepEqual(tr.up({ id: 4, x: 830, y: 400, t: 50 }), [], 'cancelled pointers say nothing');
});

test('bindTouch: a navel tap is a plain touch.poke (no reflex, no touch.snap); face pokes; foreign pointers ignored', () => {
  const { body, p, events } = make(15);
  const handlers = {};
  const canvas = { addEventListener: (k, f) => { handlers[k] = f; }, removeEventListener: (k) => { delete handlers[k]; }, setPointerCapture() {} };
  body.rig.screenToImage = (x, y) => [x * 2, y * 2];                     // CSS px -> image px
  const unbind = body.bindTouch(canvas);
  run(body, 0.5);
  const ev = (x, y, t, extra = {}) => ({ pointerId: 1, pointerType: 'touch', button: 0, clientX: x, clientY: y, timeStamp: t, ...extra });
  const before = p.expr;
  handlers.pointerdown(ev(419, 493, 100));                               // -> image (838, 986): navel
  assert.equal(p.expr, before, 'no reflex');
  handlers.pointerup(ev(419, 493, 140));
  assert.deepEqual(events.at(-1), { source: 'touch', kind: 'touch.poke', data: { region: 'navel', x: 838, y: 986, slow: false } });
  run(body, 0.3);
  handlers.pointerdown(ev(419, 493, 500, { pointerId: 2 }));
  handlers.pointerup(ev(419, 493, 520, { pointerId: 2 }));
  assert.equal(events.filter(e => e.kind === 'touch.poke' && e.data.region === 'navel').length, 2);
  assert.equal(events.filter(e => e.kind === 'touch.snap').length, 0, 'the snap is retired');
  handlers.pointerdown(ev(415, 200, 900, { pointerId: 3 }));            // face
  handlers.pointerup(ev(415, 200, 950, { pointerId: 3 }));
  assert.deepEqual(events.at(-1), { source: 'touch', kind: 'touch.poke', data: { region: 'face', x: 830, y: 400, slow: false } });
  handlers.pointermove(ev(400, 400, 960, { pointerId: 9 }));            // hover / foreign pointer: ignored
  unbind();
  assert.equal(Object.keys(handlers).length, 0);
});

// ---------------------------------------------------------------------------------------------------------------
test('mirror: honest text, shows a face for ~2.5 s, the wall face for ~3 s without raising the real wall', () => {
  const { body, p, events } = make(16);
  run(body, 0.5, { face: { present: true, x: 0, y: 0 } });
  let m = body.mirror('grin');
  assert.equal(m.expr, 'grin');
  assert.equal(m.text, 'your face is showing a grin, eyes on them, chin level, breathing easy');
  for (const k of ['expr', 'strength', 'gaze', 'head', 'wall', 'asleep', 'speaking', 'text']) assert.ok(k in m, k);
  run(body, 1, { face: { present: true, x: 0, y: 0 } });
  assert.equal(p.expr, 'grin');
  run(body, 2, { face: { present: true, x: 0, y: 0 } });
  assert.equal(body.expr.name, 'neutral', 'back to normal');
  m = body.mirror('happy');                                               // aliases work
  assert.equal(m.expr, 'smile');
  run(body, 3);
  m = body.mirror('wall');
  assert.equal(m.wall, true); assert.equal(m.expr, 'wall');
  assert.match(m.text, /^your face is showing a smile held still at half-width, .*chin down a touch, gone still$/);
  assert.equal(body.wall, false, 'practice is not the real wall');
  run(body, 0.6);
  assert.ok(near(p.pitch, 10, 1e-3));
  run(body, 3);
  assert.ok(near(p.pitch, 0, 1e-3), 'released after ~3 s');
  assert.equal(events.filter(e => e.kind === 'body.wall').length, 0, 'no wall events from the mirror');
  m = body.mirror();
  assert.match(m.text, /^your face is showing /);
  m = body.mirror('nonsense');
  assert.ok(m.text);
  m = body.mirror('sneer');                                              // his sneer and smirk are the smug plate
  assert.equal(m.expr, 'smug');
  assert.equal(body.mirror('smirk').expr, 'smug');
  run(body, 3);
  m = body.mirror('laugh');                                              // his laugh keeps its eyes open, narrowed
  assert.equal(m.expr, 'laugh');
  assert.match(m.text, /^your face is showing a laugh, eyes narrowed, /);
  assert.doesNotMatch(m.text, /shut|squeezed|closed/);
  // a body that isn't drawn (another rig's art) has no mirror to look in
  assert.equal(new Body(stubRig(), { drawn: false }).mirror('grin'), null);
});

test('features: the three body features, no wall face, no snap; beats are body-only and refuse when held', () => {
  const { body, p } = make(17);
  const f = body.features();
  assert.deepEqual(f.map(x => x.id), ['face-2d', 'lipsync', 'mirror']);
  assert.equal(f[0].label, `a live 2D face and body: breathing, blinking, ${f[0].label.match(/blinking, (\w+) faces/)[1]} faces`);
  assert.match(f[0].label, /^a live 2D face and body: breathing, blinking, \w+ faces$/);
  assert.doesNotMatch(JSON.stringify(f), /snap|reflex|ticklish|navel|stomach|wall|say that/i);
  assert.deepEqual(new Body({ params: stubRig().params }).features(), [], 'no rig loaded, nothing claimed');
  assert.deepEqual(new Body(stubRig(), { drawn: false }).features(), [], 'a body not drawn yet claims nothing');

  run(body, 0.5);
  assert.equal(body.beat('sigh'), true);
  let peak = 0; run(body, 2.7, {}, () => { peak = Math.max(peak, p.breath); });
  assert.ok(peak > 1.4, `deep breath ${peak}`);
  assert.equal(body.beat('glance'), true);
  assert.notEqual(body.attn.kind, 'at');
  run(body, 2);
  assert.equal(body.beat('stretch'), true);
  run(body, 1);
  assert.ok(p.pitch < -3, 'chin up in the stretch'); assert.ok(p.blink > 0.9, 'eyes shut in the stretch');
  run(body, 2);
  assert.equal(body.beat('hum'), true);
  run(body, 3.5);
  assert.equal(body.beat('dance'), false);
  body.setWall(true);
  assert.equal(body.beat('hum'), false);
  body.setWall(false); run(body, 0.5);
  body.setAsleep(true);
  assert.equal(body.beat('sigh'), false);
});

test('everything that worked keeps working: aliases, faint feelings, asleep, tired lids, visemes, thinking face', () => {
  const { body, p } = make(18);
  body.feel('flustered', 0.8); run(body, 0.3); assert.equal(p.expr, 'shy');
  body.feel('grin', 0.2); assert.equal(body.expr.name, 'neutral');
  body.feel('whatever', 0.9); assert.equal(body.expr.name, 'neutral');
  body.setTired(true); run(body, 0.3); assert.equal(p.lids, 'half');
  body.setThinking(true); run(body, 3); assert.equal(body.expr.name, 'think');
  body.setThinking(false);
  run(body, 0.3, { mouth: { amt: 0.5, vis: 'E' } }); assert.equal(p.mouth, 'E'); assert.ok(p.mouthAmt > 0.3);
  run(body, 0.5); assert.equal(p.mouth, null);
  body.setAsleep(true); run(body, 1); assert.ok(p.blink > 0.9); assert.ok(p.headT[1] > 2);
  body.setAsleep(false); let open = 1; run(body, 1, {}, () => { open = Math.min(open, p.blink); }); assert.ok(open < 0.05, 'eyes open after waking');
  for (const k of ['roll', 'body', 'breath', 'pitch', 'still', 'smileHold']) assert.ok(Number.isFinite(p[k]), k);
});
