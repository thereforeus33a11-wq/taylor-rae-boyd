// The rig that ships is his: rig/rig.json says "subject": "taylor-him" (the mark main.js checks before it shows a body),
// every file it names (the ones js/rig.js loads) is there at the size the rig says, its boxes and touch regions sit
// inside his picture, and the home-screen icons are the sizes the manifest lists. Node only, no browser.
//   node --test tests/unit/body/rigship.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { createHash } from 'node:crypto';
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

// the files of rig.json "layers" (body atlases and face pieces), when it has them
function layerFiles() {
  const L = M.layers;
  if (!L) return [];
  return [...(L.atlases || []).map(a => a.file), ...Object.values(L.face || {}).filter(f => f && f.sprite).map(f => f.sprite),
    ...Object.values(L.faceBase || {}).map(f => f.file)];
}
const md5 = (f) => createHash('md5').update(readFileSync(f)).digest('hex');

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
  const lf = layerFiles();
  const extra = all.filter(f => f !== 'rig.json' && !files.includes(f) && !lf.includes(f)).sort();
  assert.deepEqual(extra, ['plates/eye_region.png', ...Object.keys(M.closed).map(k => `plates/closed_${k}_open.png`)].sort());
});

// rig.json "layers" (js/rig.js _loadLayers checks the same in the browser and draws body.jpg when any of it fails)
test('layers, when rig.json has them: cut from this body.jpg, every file there with its md5, tiles inside the frame', () => {
  const L = M.layers;
  if (!L) return;
  assert.equal(L.v, 1);
  assert.deepEqual(L.frame, M.size);
  assert.equal(L.base.md5, md5(path.join(RIG, M.body || 'body.jpg')), 'the layers were cut from this body.jpg');
  for (const a of L.atlases) {
    assert.ok(existsSync(path.join(RIG, a.file)), a.file);
    assert.equal(md5(path.join(RIG, a.file)), a.md5, a.file);
    const sz = imageSize(path.join(RIG, a.file));
    assert.deepEqual(sz, a.size, a.file);
    assert.ok(sz[0] <= 2048 && sz[1] <= 2048, `${a.file}: 2048 at most each way (phones)`);
  }
  const T = L.tile || 32;
  for (const [n, p] of Object.entries(L.parts)) {
    if (p.slot) { assert.equal((p.tiles || []).length, 0, `${n} is a slot`); continue; }
    for (const [ai, ax, ay, fx, fy] of p.tiles) {
      const a = L.atlases[ai];
      assert.ok(a && ax + T <= a.size[0] && ay + T <= a.size[1], `${n}: tile in atlas ${ai}`);
      assert.ok(fx >= 0 && fy >= 0 && fx < M.size[0] && fy < M.size[1] && fx % T === 0 && fy % T === 0, `${n}: tile at ${fx},${fy}`);
    }
  }
  for (const [k, u] of Object.entries(L.under || {})) {
    assert.ok(['slot', 'built', 'passed'].includes(u.status), k);
    for (const n of u.parts || []) assert.ok(L.parts[n], `${k}: ${n}`);
  }
  for (const [id, it] of Object.entries(L.items || {})) {
    for (const n of [...(it.parts || []), ...Object.values(it.sides || {}).flat()]) assert.ok(L.parts[n], `${id}: ${n}`);
    const rv = Array.isArray(it.reveals) ? it.reveals : Object.values(it.reveals || {}).flat();
    for (const k of rv) assert.ok(L.under[k], `${id} reveals ${k}`);
  }
  for (const [id, f] of Object.entries(L.face || {})) {
    assert.ok(existsSync(path.join(RIG, f.sprite)), f.sprite);
    if (f.md5) assert.equal(md5(path.join(RIG, f.sprite)), f.md5, f.sprite);
    for (const k of Object.keys(f.plates || {})) assert.ok(M.plates[k], `${id}: plate ${k}`);
    for (const k of Object.keys(f.mouths || {})) assert.ok(M.mouths[k], `${id}: mouth ${k}`);
  }
  // the plates and mouths the face pieces are drawn over: each stands in for a picture rig.js loads, at its size
  const pb = [M.plate_box[2] - M.plate_box[0], M.plate_box[3] - M.plate_box[1]];
  const mb = [M.mouth_box[2] - M.mouth_box[0], M.mouth_box[3] - M.mouth_box[1]];
  for (const [name, f] of Object.entries(L.faceBase || {})) {
    assert.ok(named().includes(name), `faceBase ${name}`);
    assert.ok(existsSync(path.join(RIG, f.file)), f.file);
    assert.equal(md5(path.join(RIG, f.file)), f.md5, f.file);
    assert.deepEqual(imageSize(path.join(RIG, f.file)), /^mouths\//.test(name) ? mb : pb, f.file);
  }
  if (L.faceBase) assert.ok(Object.keys(L.face || {}).length > 0, 'faceBase goes with the face pieces drawn over it');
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
