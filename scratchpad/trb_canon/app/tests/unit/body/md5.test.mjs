// js/md5.js against Node's own MD5: the RFC 1321 vectors, every length across the 64-byte block edges, body.jpg.
//   node --test tests/unit/body/md5.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { md5 } from '../../../js/md5.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ref = b => createHash('md5').update(b).digest('hex');
const bytes = s => new TextEncoder().encode(s);

test('RFC 1321 test suite', () => {
  const v = {
    '': 'd41d8cd98f00b204e9800998ecf8427e', a: '0cc175b9c0f1b6a831c399e269772661', abc: '900150983cd24fb0d6963f7d28e17f72',
    'message digest': 'f96b697d7cb7938d525a2f31aaf161d0', abcdefghijklmnopqrstuvwxyz: 'c3fcd3d76192e4007dfb496cca67e13b',
    ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789: 'd174ab98d277d9f5a5611c2c9f419d9f',
    '12345678901234567890123456789012345678901234567890123456789012345678901234567890': '57edf4a22be3c955ac49da2e2107b67a',
  };
  for (const [s, h] of Object.entries(v)) assert.equal(md5(bytes(s)), h, JSON.stringify(s));
});

test('every length from 0 to 300 bytes, and an ArrayBuffer', () => {
  const b = new Uint8Array(300);
  for (let i = 0; i < b.length; i++) b[i] = (i * 167 + 13) & 255;
  for (let n = 0; n <= 300; n++) assert.equal(md5(b.subarray(0, n)), ref(b.subarray(0, n)), 'length ' + n);
  assert.equal(md5(b.buffer), ref(b));
});

test('body.jpg, as rig.js checks it', () => {
  const b = readFileSync(path.resolve(HERE, '../../../rig/body.jpg'));
  assert.equal(md5(new Uint8Array(b.buffer, b.byteOffset, b.length)), ref(b));
});
