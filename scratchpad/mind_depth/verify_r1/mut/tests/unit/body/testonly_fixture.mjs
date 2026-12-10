// The test-only stand-in layer set (tests/unit/body/testonly_layers.py), built into LIVE2/layers_testonly (or
// TAYLOR_LAYERS_FIXTURE) and rebuilt when what it was cut from changed. Used by tests/unit/body/layers.browser.mjs and
// tests/e2e/look.e2e.mjs.
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const LIVE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
export const LIVE2 = process.env.TAYLOR_LIVE2 || '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2';
export const FX = process.env.TAYLOR_LAYERS_FIXTURE || path.join(LIVE2, 'layers_testonly');
export const md5f = (f) => createHash('md5').update(readFileSync(f)).digest('hex');

export function fixture() {
  const src = ['rig/rig.json', 'rig/body.jpg', 'tests/unit/body/testonly_layers.py', 'tools/atlas.py'].map(f => md5f(path.join(LIVE, f))).join(' ');
  const stampF = path.join(FX, 'stamp.txt');
  if (existsSync(stampF) && readFileSync(stampF, 'utf8') === src && existsSync(path.join(FX, 'rig_face.json'))) return FX;
  mkdirSync(FX, { recursive: true });
  const r = spawnSync('python3', [path.join(LIVE, 'tests/unit/body/testonly_layers.py'), '--rig', path.join(LIVE, 'rig/rig.json'),
    '--body', path.join(LIVE, 'rig/body.jpg'), '--out', FX], { encoding: 'utf8', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  if (r.status !== 0) throw new Error('testonly_layers.py: ' + r.stderr);
  writeFileSync(stampF, src);
  return FX;
}
