// The app-facing JS API: validate() is synchronous and needs nothing from Node.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import url from 'node:url';
import { validate } from '../validate_rig2.mjs';
import { evaluate } from '../formula.mjs';
import { BODY, BREATH } from '../skeleton.mjs';

const here = path.dirname(url.fileURLToPath(import.meta.url));
const schema = JSON.parse(fs.readFileSync(path.join(here, '..', 'rig2.schema.json'), 'utf8'));

test('an empty object fails on shape only', () => {
  const f = validate({}, schema);
  assert.ok(f.length > 0);
  assert.ok(f.every((x) => x.code === 'E_SHAPE'));
  assert.deepEqual(f.map((x) => x.path), [...f.map((x) => x.path)].sort());
});

test('validate returns an array synchronously', () => {
  const f = validate({ format: 'rig2' }, schema);
  assert.ok(Array.isArray(f));
});

test('skeleton', () => {
  assert.equal(Object.keys(BODY).length, 53);
  assert.equal(BODY.pelvis, null);
  assert.equal(BODY.ring1_L, 'palmArch_L');
  assert.equal(BREATH.length, 4);
});

test('formula', () => {
  assert.equal(evaluate('clamp(e / 145, 0, 1)', { e: 72.5 }), 0.5);
});

test('non-finite numbers are E_SHAPE at their path; strict text parse refuses NaN', async () => {
  const { parseRig } = await import('../validate_rig2.mjs');
  const f = validate({ format: 'rig2', version: 1, stage: 'test', tile: 32, pageSize: 2048, scales: { bodyPxPerMm: NaN, facePxPerMm: 1, D: Infinity } }, schema);
  const paths = f.filter((x) => x.code === 'E_SHAPE').map((x) => x.path);
  assert.ok(paths.includes('scales.bodyPxPerMm') && paths.includes('scales.D'));
  const r = parseRig('{"a": NaN}');
  assert.equal(r.rig, null);
  assert.deepEqual(r.findings.map((x) => [x.code, x.path]), [['E_SHAPE', '']]);
});

test('formula caps and conditions', async () => {
  const { check, value } = await import('../formula.mjs');
  assert.match(check('('.repeat(5000) + 'a' + ')'.repeat(5000)), /longer than 512/);
  assert.match(check('('.repeat(40) + 'a' + ')'.repeat(40)), /nested deeper than 32/);
  assert.equal(check('-'.repeat(400) + 'a'), 'nested deeper than 32');
  assert.equal(value('a > 0.4 or (b > 0.6 and c > 0)', { b: 0.7, c: 0.1 }), 1);
  assert.equal(value('not a', {}), 1);
  assert.equal(value('1 / 0', {}), 0);
});

test('true and false are constants, never channels', async () => {
  const { value, channels, RESERVED } = await import('../formula.mjs');
  assert.equal(value('true', {}), 1);
  assert.equal(value('false or true', { true: 0 }), 1);
  assert.deepEqual(channels('true and a > false'), ['a']);
  assert.deepEqual(channels('true'), []);
  for (const w of ['true', 'false', 'and', 'or', 'not']) assert.ok(RESERVED.has(w));
});

test('landmark forms and the switch forms in memory', async () => {
  const fs = await import('node:fs');
  const { schemaCheck } = await import('../validate_rig2.mjs');
  const check = (x, def) => { const out = []; schemaCheck(x, { $ref: '#/$defs/' + def }, 'p', schema, out); return out.map((e) => e[0]); };
  assert.deepEqual(check([1, 2], 'landmark'), []);
  assert.deepEqual(check([[1, 2], [3, 4], [5, 6]], 'landmark'), []);
  assert.deepEqual(check({ L: [1, 2], R: [[1, 2], [3, 4]] }, 'landmark'), []);
  for (const bad of [[], [[1, 2]], {}, { X: [1, 2] }, { L: [[1, NaN], [3, 4]] }, [Infinity, 2]]) assert.deepEqual(check(bad, 'landmark'), ['E_SHAPE']);
  assert.deepEqual(check({ z: 5, when: 'a > 1' }, 'zSwitch'), []);
  assert.deepEqual(check({ z: 5, channel: 'a', at: 1, hysteresis: 1 }, 'zSwitch'), []);
  const both = []; schemaCheck({ z: 5, when: 'a > 1', at: 1 }, { $ref: '#/$defs/zSwitch' }, 'p', schema, both);
  assert.match(both[0][2], /exclusive/);
  void fs;
});
