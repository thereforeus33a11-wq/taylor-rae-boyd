// parity_run.mjs: run the JS side over a manifest for tests/test_parity.py.
// stdin: {"rigs": [[path, files]], "formulas": [[expr, channels]]}
// stdout: {"rigs": {path: findings}, "formulas": [[check, value|null]], "skeleton": [[id, parent]]}
import fs from 'node:fs';
import path from 'node:path';
import url from 'node:url';
import { validateWithFiles, validate } from '../validate_rig2.mjs';
import { check, evaluate } from '../formula.mjs';
import { bodyBones } from '../skeleton.mjs';

const here = path.dirname(url.fileURLToPath(import.meta.url));
const schema = JSON.parse(fs.readFileSync(path.join(here, '..', 'rig2.schema.json'), 'utf8'));
const man = JSON.parse(fs.readFileSync(0, 'utf8'));
const limits = man.limits ? JSON.parse(fs.readFileSync(man.limits, 'utf8')) : null;
const out = { rigs: {}, rigsNoLimits: {}, formulas: [], skeleton: bodyBones() };
for (const [p, files] of man.rigs) {
  const rig = JSON.parse(fs.readFileSync(p, 'utf8'));
  out.rigs[p] = await validateWithFiles(rig, schema, files ? path.dirname(p) : null, limits);
  out.rigsNoLimits[p] = validate(rig, schema, null);
}
for (const [s, ch] of man.formulas) {
  const c = check(s);
  out.formulas.push([c === null ? null : 'err', c === null ? evaluate(s, ch) : null]);
}
console.log(JSON.stringify(out));
