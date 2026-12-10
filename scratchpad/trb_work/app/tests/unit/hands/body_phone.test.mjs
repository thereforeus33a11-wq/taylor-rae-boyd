// His body's phone posture (H10): setPhone through Presence, the posture under a `hands` beat, the lookUp beat, the
// body calls, snapshot's guards in Node, and today's frames unchanged while he isn't on his phone.
//   node --test tests/unit/hands/body_phone.test.mjs
// HANDS_BODY_FRAMES_WRITE=1 rewrites fixtures/body_frames_before.json from the js/body.js in the tree (done once, on
// the body.js before H10; rewrite it only when a change to his idle motion is meant).
import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Body } from '../../../js/body.js';
import { DEFAULT_REGIONS } from '../../../js/rig.js';
import { BODY_CALLS, missingCalls } from '../../../js/bodies/api.js';
import { Body2D } from '../../../js/bodies/body2d.js';
import { Presence } from '../../../js/bodies/presence.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const RIG_JSON = JSON.parse(readFileSync(path.resolve(HERE, '../../../rig/rig.json'), 'utf8'));
const FRAMES = path.join(HERE, 'fixtures', 'body_frames_before.json');

function seed(s = 1) {
  let a = s >>> 0;
  Math.random = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function stubRig() {
  return {
    params: { expr: 'neutral', prevExpr: 'neutral', exprT: 1, lids: 'open', blink: 0, gaze: [0, 0], mouth: null, prevMouth: null,
      mouthT: 1, mouthAmt: 0, roll: 0, headT: [0, 0], turn: [0, 0], breath: 0, sway: [0, 0], body: 0, smileHold: 0, pitch: 0, still: 0 },
    regions: DEFAULT_REGIONS,
    M: { plates: RIG_JSON.plates, mouths: RIG_JSON.mouths },
    cv: { hidden: false },
    setLook() { return Promise.resolve(true); },
    art() { return null; },
    draw() { this.drawn = (this.drawn || 0) + 1; },
    on() { return () => {}; },
  };
}
const FPS = 60;
const run = (body, secs, o = {}) => { for (let i = 0, n = Math.round(secs * FPS); i < n; i++) body.update(1 / FPS, typeof o === 'function' ? o(i) : o); };
const near = (a, b, eps) => Math.abs(a - b) <= eps;

// --- today's frames ----------------------------------------------------------------------------------------------
// One scripted stretch of his life (idle, every beat, the mirror, the wall, his voice, a face, thinking, listening,
// asleep), every frame's params hashed. `phoneCalls` adds setPhone(false) and beat('lookUp') calls along the way.
function frames(s, phoneCalls) {
  seed(s);
  const rig = stubRig(), p = rig.params;
  const body = new Body(rig, { bus: { emit: e => e } });
  const h = createHash('sha256');
  const q = (x) => (typeof x === 'number' ? Number(x.toFixed(9)) : Array.isArray(x) ? x.map(q) : x);
  const rec = () => h.update(JSON.stringify(Object.keys(p).sort().map(k => [k, q(p[k])])) + '\n');
  const face = { present: true, x: 0.1, y: -0.05 };
  let mt = 0;
  const voice = () => { mt += 1 / FPS; return { amt: 0.4 + 0.3 * Math.abs(Math.sin(mt * 7)), vis: ['A', 'E', 'O', 'talk'][Math.floor(mt / 0.11) % 4], level: 0.5 }; };
  const step = (secs, o = {}) => { for (let i = 0, n = Math.round(secs * FPS); i < n; i++) { body.update(1 / FPS, typeof o === 'function' ? o() : o); rec(); } };
  const ph = (fn) => { if (phoneCalls) fn(); };
  ph(() => body.setPhone(false));
  step(1.5, { face });
  for (const kind of ['sigh', 'stretch', 'glance', 'hum', 'hands']) {
    ph(() => body.beat('lookUp'));
    body.beat(kind); step(3.6, { face });
    ph(() => body.setPhone(false));
  }
  body.mirror('grin'); step(3, { face });
  body.feel('smug', 0.8); body.setState({ emotion: 'smug', valence: 0.4 }); step(2, { face });
  ph(() => body.setPhone(false));
  body.setWall(true, { reason: 'frames' }); step(2, { face }); body.setWall(false); step(2, { face });
  step(3, () => ({ face, mouth: voice() }));
  body.setThinking(true); step(3.5); body.setThinking(false);
  ph(() => body.beat('lookUp'));
  body.setListening(true); step(4, { face }); body.setListening(false);
  body.look('down', 1.2); step(2);
  body.setTired(true); step(2); body.setTired(false);
  body.setAsleep(true); step(3); body.setAsleep(false);
  ph(() => body.setPhone(false));
  step(3, { face });
  return h.digest('hex');
}
const SEEDS = [1, 2, 3, 4];

if (process.env.HANDS_BODY_FRAMES_WRITE === '1') {
  const out = { _note: 'sha256 of every frame of tests/unit/hands/body_phone.test.mjs frames(seed), from js/body.js before H10 (his phone posture). He is never on his phone here, so these never change with H10.' };
  for (const s of SEEDS) out[s] = frames(s, false);
  writeFileSync(FRAMES, JSON.stringify(out, null, 2) + '\n');
}

test('his frames off his phone are today\'s, frame for frame, with setPhone(false) and lookUp called along the way', () => {
  const want = JSON.parse(readFileSync(FRAMES, 'utf8'));
  for (const s of SEEDS) {
    assert.equal(frames(s, false), want[s], `seed ${s}: plain`);
    assert.equal(frames(s, true), want[s], `seed ${s}: with setPhone(false) and lookUp off his phone`);
  }
});

// --- the posture -------------------------------------------------------------------------------------------------
function make(s = 1) {
  seed(s);
  const rig = stubRig();
  const body = new Body(rig, { bus: { emit: e => e } });
  return { rig, body, p: rig.params, b2: new Body2D({ rig, body }) };
}

test('the body calls gain setPhone and snapshot; the 2D body answers every one', () => {
  assert.ok(BODY_CALLS.includes('setPhone'));
  assert.ok(BODY_CALLS.includes('snapshot'));
  const { b2 } = make();
  assert.deepEqual(missingCalls(b2), []);
});

test('setPhone through Presence: head tipped, eyes down toward the card; off brings him back; the next body keeps it', () => {
  const P = new Presence();
  assert.doesNotThrow(() => P.body.setPhone(true), 'no body yet: nothing, and no throw');
  assert.equal(P.body.snapshot(200), null, 'no body yet: no picture');
  P.body.setPhone(false);
  const a = make(5), b = make(6);
  P.use(a.b2);
  run(a.body, 1, { face: { present: true, x: 0, y: 0 } });
  const g0 = a.p.gaze[1];
  assert.equal(P.body.setPhone(true), true);
  assert.equal(a.body.phone, true);
  run(a.body, 1.5);
  assert.ok(a.p.pitch > 6, `head tipped (pitch ${a.p.pitch})`);
  assert.ok(a.p.gaze[1] > 2.5 && a.p.gaze[1] > g0 + 1.5, `eyes down (${a.p.gaze[1]} from ${g0})`);
  assert.ok(a.p.gaze[0] > 0.5, `toward the card on the lower right (gaze x ${a.p.gaze[0]})`);
  const m = P.body.mirror();
  assert.match(m.text, /eyes on your phone/);
  assert.match(m.text, /head tipped down/);
  assert.equal(m.phone, true);
  // the next body he's in is on his phone too
  P.use(b.b2);
  assert.equal(b.body.phone, true);
  assert.equal(a.b2.setPhone(false), false, 'the body he left does nothing');
  P.body.setPhone(false);
  assert.equal(b.body.phone, false);
  run(b.body, 1.5);
  assert.ok(near(b.p.pitch, 0, 1e-6), `chin back (${b.p.pitch})`);
  assert.doesNotMatch(P.body.mirror().text, /phone/);
  assert.equal(P.body.mirror().phone, false);
});

test('the posture holds under a hands beat and the beat goes on; setPhone mid-beat doesn\'t cancel it', () => {
  const { body, p } = make(7);
  body.setPhone(true);
  run(body, 1.5);
  const pitch = p.pitch;
  assert.equal(body.beat('hands'), true);
  run(body, 1);
  assert.equal(body.phone, true, 'still on his phone');
  assert.equal(body._beat && body._beat.kind, 'hands', 'the beat is running');
  assert.ok(near(p.pitch, pitch, 0.01), `head stays tipped under the beat (${p.pitch} vs ${pitch})`);
  assert.ok(p.gaze[1] > 2, `eyes down on the change (${p.gaze[1]})`);
  run(body, 2.5);
  assert.equal(body._beat, null, 'the beat ended');
  assert.equal(body.attn.kind, 'at');
  assert.ok(p.gaze[1] > 2.5 && near(p.pitch, pitch, 0.01), 'back on the phone after it');
  // the other way round: a hands beat first, then his phone; the beat isn't cancelled
  const o = make(8);
  run(o.body, 0.5);
  assert.equal(o.body.beat('hands'), true);
  run(o.body, 0.3);
  o.body.setPhone(true);
  assert.equal(o.body._beat && o.body._beat.kind, 'hands');
  run(o.body, 0.5);
  assert.equal(o.body._beat && o.body._beat.kind, 'hands', 'still the hands beat');
  assert.equal(o.body.attn.kind, 'down');
});

test('lookUp: only on his phone; he looks up at them, then back to the posture', () => {
  const { body, p } = make(9);
  assert.equal(body.beat('lookUp'), false, 'nothing to look up from');
  body.setPhone(true);
  run(body, 1.5, { face: { present: true, x: 0, y: 0 } });
  const pitch = p.pitch, gy = p.gaze[1];
  assert.equal(body.beat('lookUp'), true);
  assert.equal(body.beat('lookUp'), false, 'one beat at a time');
  run(body, 1, { face: { present: true, x: 0, y: 0 } });
  assert.ok(p.pitch < pitch * 0.25, `chin up off the phone (${p.pitch})`);
  assert.ok(p.gaze[1] < gy - 1.5, `eyes up on them (${p.gaze[1]} from ${gy})`);
  assert.doesNotMatch(body.mirror().text, /eyes on your phone/);
  run(body, 2.5, { face: { present: true, x: 0, y: 0 } });
  assert.equal(body._beat, null);
  assert.ok(near(p.pitch, pitch, 0.01), `back to the posture (${p.pitch})`);
  assert.ok(p.gaze[1] > 2.5);
});

test('the wall and sleep win over the posture; it comes back after', () => {
  const { body, p } = make(10);
  body.setPhone(true);
  run(body, 1.5);
  const pitch = p.pitch;
  body.setWall(true, { reason: 'test' });
  run(body, 1.5);
  assert.ok(near(p.pitch, 10, 0.05), `the wall's chin, not the phone's on top (${p.pitch})`);
  body.setWall(false);
  run(body, 2);
  assert.ok(near(p.pitch, pitch, 0.05), `back on the phone (${p.pitch})`);
  body.setAsleep(true);
  run(body, 1.5);
  assert.ok(p.pitch < 0.5, `asleep, no phone posture (${p.pitch})`);
  assert.match(body.mirror().text, /eyes shut/);
});

test('snapshot in Node: no page, no picture; away, nothing', () => {
  const { b2 } = make();
  assert.equal(b2.snapshot(), null);
  b2.away();
  assert.equal(b2.snapshot(), null);
  assert.equal(b2.setPhone(true), false);
});
