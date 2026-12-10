// The body calls (js/bodies/api.js), his 2D body behind them (js/bodies/body2d.js), one body at a time
// (js/bodies/presence.js), and what js/body.js does with his look. Node only, stub rig, no browser.
//   node --test tests/unit/body/api.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Body } from '../../../js/body.js';
import { DEFAULT_REGIONS } from '../../../js/rig.js';
import { BODY_CALLS, missingCalls } from '../../../js/bodies/api.js';
import { Body2D } from '../../../js/bodies/body2d.js';
import { Presence } from '../../../js/bodies/presence.js';
import { initial, withChange } from '../../../js/appearance.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const RIG_JSON = JSON.parse(readFileSync(path.resolve(HERE, '../../../rig/rig.json'), 'utf8'));

function stubRig() {
  const looks = [];
  return {
    looks,
    params: { expr: 'neutral', prevExpr: 'neutral', exprT: 1, lids: 'open', blink: 0, gaze: [0, 0], mouth: null, prevMouth: null,
      mouthT: 1, mouthAmt: 0, roll: 0, headT: [0, 0], turn: [0, 0], breath: 0, sway: [0, 0], body: 0, smileHold: 0, pitch: 0, still: 0 },
    regions: DEFAULT_REGIONS,
    M: { plates: RIG_JSON.plates, mouths: RIG_JSON.mouths },
    cv: { hidden: false },
    setLook(d) { looks.push(d); return Promise.resolve(true); },
    art() { return null; },
    draw() { this.drawn = (this.drawn || 0) + 1; },
    on() { return () => {}; },
  };
}
const T = [[0, 0, 0, 0, 0]];
const ART = { order: ['bg', 'neck_u', 'choker'], parts: { bg: { tiles: T }, neck_u: { tiles: T }, choker: { tiles: T } },
  items: { choker_plain: { parts: ['choker'], reveals: ['neck_under'] } }, under: { neck_under: { parts: ['neck_u'], status: 'passed' } } };

test('the 2D body answers every body call', () => {
  const rig = stubRig();
  const b = new Body2D({ rig, body: new Body(rig) });
  assert.deepEqual(missingCalls(b), []);
  assert.deepEqual(missingCalls({}), BODY_CALLS);
  // the names his mind already uses go through as they are
  b.setExpression('smile', 0.8);
  assert.equal(b.body.expr.name, 'smile');
  b.gaze('down');
  assert.equal(b.body.attn.kind, 'down');
});

test('one body at a time: the one he leaves goes away, the next is present and dressed in what he has on', async () => {
  const P = new Presence();
  const r1 = stubRig(), r2 = stubRig();
  const b1 = new Body2D({ rig: r1, body: new Body(r1) }), b2 = new Body2D({ rig: r2, body: new Body(r2) });
  P.use(b1);
  const view = { state: withChange(initial(), { op: 'off', id: 'choker_plain' }), art: ART, hold: false };
  await P.body.dress(view);
  assert.deepEqual(r1.looks.at(-1).parts, ['bg', 'neck_u']);
  P.use(b2);
  assert.equal(b1.here, false); assert.equal(r1.cv.hidden, true);
  assert.equal(b2.here, true); assert.equal(r2.cv.hidden, false);
  assert.deepEqual(r2.looks.at(-1).parts, ['bg', 'neck_u'], 'the next body wears what he has on');
  // the handle follows him; the body he left does nothing
  P.body.draw(0);
  assert.equal(r2.drawn, 1); assert.equal(r1.drawn, undefined);
  b1.draw(0); b1.update(0.016, {});
  assert.equal(r1.drawn, undefined);
  assert.equal(b1.beat('sigh'), false); assert.deepEqual(b1.features(), []); assert.equal(b1.mirror(), null);
  // a call the body doesn't have is nothing (his mind checks before it calls)
  assert.equal(P.body.noSuchThing, undefined);
  assert.equal(typeof P.body.feel, 'function');
});

test('his look on the 2D body: drawn through the rig; the mirror says what the screen shows; a dress feature (and one per piece that comes off) only with art that can change', async () => {
  const rig = stubRig();
  const body = new Body(rig);
  const before = body.mirror().text;
  assert.doesNotMatch(before, /you've got on/, 'no look set: the mirror as before');
  assert.deepEqual(body.features().map(f => f.id), ['face-2d', 'lipsync', 'mirror']);
  const off = withChange(initial(), { op: 'off', id: 'choker_plain' });
  await body.setLook({ state: off, art: ART, hold: false });
  assert.deepEqual(rig.looks.at(-1).parts, ['bg', 'neck_u']);
  assert.doesNotMatch(body.mirror().text, /choker/);
  assert.match(body.mirror().text, /; you've got on the ERASE crop tee/);
  assert.deepEqual(body.features().map(f => f.id), ['face-2d', 'lipsync', 'mirror', 'dress', 'off:choker_plain']);
  assert.equal(body.features().at(-1).label, 'your choker comes off');
  // somebody under 18 here: the screen shows his usual, and so does the mirror; nothing is offered as coming off
  await body.setLook({ state: off, art: ART, hold: true });
  assert.deepEqual(rig.looks.at(-1).parts, ['bg', 'choker']);
  assert.match(body.mirror().text, /you've got on plain black choker/);
  assert.deepEqual(body.features().map(f => f.id), ['face-2d', 'lipsync', 'mirror']);
  // no layers: one picture, nothing to compose, no dress feature
  await body.setLook({ state: initial(), art: null, hold: false });
  assert.deepEqual(body.features().map(f => f.id), ['face-2d', 'lipsync', 'mirror']);
});

test("the 'hands' beat: eyes down on it a moment, every number the rig gets stays a number", () => {
  const rig = stubRig();
  const body = new Body(rig);
  const finite = (o, at = 'params') => {
    for (const [k, v] of Object.entries(o)) {
      if (typeof v === 'number') assert.ok(Number.isFinite(v), `${at}.${k} = ${v}`);
      else if (Array.isArray(v)) v.forEach((x, i) => typeof x === 'number' && assert.ok(Number.isFinite(x), `${at}.${k}[${i}] = ${x}`));
    }
  };
  for (let n = 0; n < 6; n++) {
    assert.equal(body.beat('hands'), true);
    assert.equal(body.attn.kind, 'down');
    let gy = 0;
    for (let i = 0; i < 180; i++) { body.update(1 / 60, {}); finite(rig.params); if (i === 50) gy = rig.params.gaze[1]; }
    assert.ok(gy > 0.5, `eyes down (${gy})`);
    assert.notEqual(body._beat && body._beat.kind, 'hands');
    for (let i = 0; i < 60; i++) body.update(1 / 60, {});
  }
});
