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
