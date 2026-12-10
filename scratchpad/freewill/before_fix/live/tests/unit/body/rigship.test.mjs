// The rig that ships is his: rig/rig.json says "subject": "taylor-him" (the mark main.js checks before it shows a body),
// every file it names (the ones js/rig.js loads) is there at the size the rig says, its boxes and touch regions sit
// inside his picture, and the home-screen icons are the sizes the manifest lists. Node only, no browser.
//   node --test tests/unit/body/rigship.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { RIG_SUBJECT } from '../../../js/config.js';
import { DEFAULT_REGIONS } from '../../../js/rig.js';

const LIVE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const RIG = path.join(LIVE, 'rig');
const M = JSON.parse(readFileSync(path.join(RIG, 'rig.json'), 'utf8'));

// image size from the file header (PNG IHDR, or a JPEG SOFn marker)
function imageSize(file) {
  const b = readFileSync(file);
  if (b.slice(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]))) return [b.readUInt32BE(16), b.readUInt32BE(20)];
  assert.ok(b[0] === 0xff && b[1] === 0xd8, `${file}: not a PNG or JPEG`);
  for (let i = 2; i + 9 < b.length;) {
    if (b[i] !== 0xff) { i++; continue; }
    const m = b[i + 1];
    if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)];
    if (m === 0xd8 || m === 0x01 || (m >= 0xd0 && m <= 0xd7)) { i += 2; continue; }
    i += 2 + b.readUInt16BE(i + 2);
  }
  throw new Error(`${file}: no JPEG frame header`);
}

// exactly the list js/rig.js load() fetches
function named() {
  const out = [];
  for (const k of Object.keys(M.plates)) out.push(`plates/${k}.png`, `plates/${k}_open.png`);
  for (const k of Object.keys(M.eyes)) out.push(`plates/eye_${k}.png`, `plates/eye_${k}_open.png`);
  for (const k of Object.keys(M.closed)) out.push(`plates/closed_${k}.png`);
  for (const k of Object.keys(M.mouths)) out.push(`mouths/${k}.png`);
  out.push('iris_L.png', 'iris_R.png', 'hair_front.png', M.weights.file, M.body || 'body.jpg');
  if (M.image) out.push(M.image);
  return [...new Set(out)];
}

const inside = (b, [x0, y0, x1, y1]) => b[0] >= x0 && b[1] >= y0 && b[2] <= x1 && b[3] <= y1 && b[0] < b[2] && b[1] < b[3];

test('the shipped rig is his: subject taylor-him, the mark main.js checks before it draws a body', () => {
  assert.equal(RIG_SUBJECT, 'taylor-him');
  assert.equal(M.subject, RIG_SUBJECT);
});

test('every file rig.json names is there, at the size the rig says', () => {
  const files = named();
  assert.equal(files.length, 54, 'body, weights, hair, two irises, 13 plates and 3 eye states (each with its opening mask), 11 blinks, 6 mouths');
  const missing = files.filter(f => !existsSync(path.join(RIG, f)));
  assert.deepEqual(missing, []);
  const [W, H] = M.size;
  assert.deepEqual(imageSize(path.join(RIG, M.body || 'body.jpg')), [W, H], 'body');
  const pb = [M.plate_box[2] - M.plate_box[0], M.plate_box[3] - M.plate_box[1]];
  const mb = [M.mouth_box[2] - M.mouth_box[0], M.mouth_box[3] - M.mouth_box[1]];
  for (const f of files) {
    if (/^plates\//.test(f) || f === 'hair_front.png') assert.deepEqual(imageSize(path.join(RIG, f)), pb, f);
    else if (/^mouths\//.test(f)) assert.deepEqual(imageSize(path.join(RIG, f)), mb, f);
    else if (/^iris_/.test(f)) assert.deepEqual(imageSize(path.join(RIG, f)), [M.iris.size, M.iris.size], f);
  }
  const [ww, wh] = imageSize(path.join(RIG, M.weights.file));
  assert.deepEqual([ww * M.weights.scale, wh * M.weights.scale], [W, H], 'weights cover the body');
  // nothing else in rig/ but what it names, plus the builder's by-products beside the plates (the blinks' opening masks
  // and the eye-region mask), which rig.js never loads
  const all = [];
  const walk = (d, rel = '') => { for (const n of readdirSync(d)) { const p = path.join(d, n), r = rel ? `${rel}/${n}` : n;
    if (statSync(p).isDirectory()) walk(p, r); else all.push(r); } };
  walk(RIG);
  const extra = all.filter(f => f !== 'rig.json' && !files.includes(f)).sort();
  assert.deepEqual(extra, ['plates/eye_region.png', ...Object.keys(M.closed).map(k => `plates/closed_${k}_open.png`)].sort());
});

test('the faces, blinks and mouths body.js asks for are all there', () => {
  const FACES = ['neutral', 'smile', 'grin', 'laugh', 'angry', 'annoyed', 'sad', 'shy', 'smug', 'surprised', 'think', 'worried', 'pout'];
  assert.deepEqual(Object.keys(M.plates).sort(), FACES.slice().sort());
  for (const k of Object.keys(M.closed)) assert.ok(M.plates[k], `closed_${k} belongs to a face`);
  assert.ok(!M.closed.laugh, 'his laugh never blinks (no closed laugh plate; rig.js skips it)');
  assert.deepEqual(Object.keys(M.eyes).sort(), ['closed', 'half', 'wide']);
  assert.deepEqual(Object.keys(M.mouths).sort(), ['A', 'E', 'F', 'O', 'U', 'talk']);
});

test('his boxes and touch regions sit inside his picture; the rig defaults are his regions', () => {
  const img = [0, 0, M.size[0], M.size[1]];
  assert.ok(inside(M.plate_box, img), 'plate_box');
  assert.ok(inside(M.mouth_box, M.plate_box), 'the mouth is inside the face plate');
  for (const k of ['L', 'R']) {
    const [x, y] = M.iris.rest[k];
    assert.ok(x > M.plate_box[0] && x < M.plate_box[2] && y > M.plate_box[1] && y < M.mouth_box[1], `iris ${k} rests above the mouth`);
  }
  assert.ok(M.iris.rest.L[0] < M.iris.rest.R[0], 'iris L is image-left (his right eye)');
  const R = M.regions;
  for (const k of ['navel', 'stomach', 'face', 'chest', 'arm', 'hair', 'hairSides', 'hips', 'leg']) assert.ok(R[k], k);
  for (const k of ['stomach', 'face', 'chest', 'hair', 'hips', 'leg']) assert.ok(inside(R[k], img), k);
  for (const b of [...R.hairSides, ...R.arm.hands]) assert.ok(inside(b, img), JSON.stringify(b));
  for (const l of R.arm.lines) for (const [x, y] of l) assert.ok(x >= 0 && y >= 0 && x <= M.size[0] && y <= M.size[1], `${x},${y}`);
  assert.ok(inside([R.navel.x - R.navel.r, R.navel.y - R.navel.r, R.navel.x + R.navel.r, R.navel.y + R.navel.r], img), 'navel');
  const { _note, ...regions } = R;
  assert.deepEqual(regions, DEFAULT_REGIONS, 'js/rig.js DEFAULT_REGIONS are his');
});

test('the home-screen icons are the sizes the manifest lists', () => {
  const man = JSON.parse(readFileSync(path.join(LIVE, 'manifest.webmanifest'), 'utf8'));
  assert.ok(man.icons.length >= 2);
  for (const ic of man.icons) {
    const [w, h] = ic.sizes.split('x').map(Number);
    assert.deepEqual(imageSize(path.join(LIVE, ic.src)), [w, h], ic.src);
  }
});
