// node --test tests/unit/rig2/r0b.browser.mjs -- R0b in real Chromium: the body-life rows (on opt-in), the MINOR hold
// and softDepth through a check give the same bits there as in node, from the same module and table, no build step.
// Serves the build tree with `python3 -m http.server` on a free port bound to 127.0.0.1 (static files only, no app
// server, no key, no network). Skips cleanly when Playwright is not installed.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import net from 'node:net';
import { ROOT, loadTable } from './lib/table.mjs';
import * as limits from '../../../js/rig2/limits.js';

const require = createRequire(import.meta.url);
let chromium = null;
try { ({ chromium } = require('playwright')); } catch (e) { try { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); } catch (e2) { chromium = null; } }
const skip = chromium ? false : 'playwright not installed';

// runs in both places: body life on, MINOR now and then, a softDepth source and a check that reads it; returns its bits
function drive(m, table) {
  let a = 4711;
  const r = () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const g = m.createGovernor(table, { bodyLife: true, softDepth: (region, at) => (r() < 0.1 ? NaN : r() * 40) });
  // a plain stand-in for the hand-on-hip check: room left from the hand to the hip, shortened by the dent there
  g.attachCheck('armHip_L', (V, index, soft) => 60 + V[index.get('shoulderAbd_L')] * 2 + soft('hip_L', null));
  const C = g.compiled, N = g.N, N0 = table.channels.length;
  const target = Array.from(g.applied), flags = new Uint8Array(N);
  for (let fr = 0; fr < 3000; fr++) {
    if (fr % 25 === 0) for (let i = 0; i < N; i++) flags[i] = (r() < 0.6 ? m.FLAG.EFFORT : 0) | (fr > 1500 && fr < 2200 ? m.FLAG.MINOR : 0);
    if (r() < 0.3) for (let q = 0; q < 8; q++) { const i = N0 + Math.floor(r() * (N - N0)); const x = r(); target[i] = x < 0.85 ? C.min[i] + (C.max[i] - C.min[i]) * r() : x < 0.95 ? C.max[i] * 5 : NaN; }
    if (r() < 0.05) target[g.index('shoulderAbd_L')] = -40 + 80 * r();
    g.step(target, flags, r() < 0.9 ? 0.016 : 0.2);
  }
  const out = [];
  for (let i = 0; i < N; i++) out.push(g.applied[i].toString());
  return out.join(',') + '|' + g.log.total + '|' + g.softMended + '|' + g.log.counts[g.log.reasons.indexOf('minor')];
}

let srv, browser, base;
test.before(async () => {
  if (skip) return;
  const port = await new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
  srv = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: ROOT, stdio: 'ignore', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  base = `http://127.0.0.1:${port}`;
  for (let i = 0; i < 100; i++) {
    try { const r = await fetch(`${base}/js/rig2/limits.json`); if (r.ok) break; } catch (e) { /* not up yet */ }
    await new Promise((r) => setTimeout(r, 100));
  }
  browser = await chromium.launch();
});
test.after(async () => { if (browser) await browser.close(); if (srv) srv.kill(); });

test('body life, MINOR and softDepth run in Chromium and give the same bits as in node', { skip }, async () => {
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(`${base}/js/rig2/limits.json`);
  const there = await page.evaluate(async (src) => {
    const m = await import('/js/rig2/limits.js');
    const table = await (await fetch('/js/rig2/limits.json')).json();
    const run = (0, eval)(`(${src})`);
    return run(m, table);
  }, drive.toString());
  const here = drive(limits, loadTable());
  assert.deepEqual(errors, []);
  assert.equal(there, here);
  assert.ok(Number(here.split('|')[2]) > 0 && Number(here.split('|')[3]) > 0, 'softDepth was mended and MINOR refused rises');
});
