// Rig probes in Chromium (his real layer set): compose race (setLook A then back to the drawn look while A composes),
// atlas decode failure at the first compose, and a failed compose after a change.
//   node rig_probe.mjs APP WORK
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, symlinkSync, writeFileSync } from 'node:fs';
import net from 'node:net';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [APP, WORK] = process.argv.slice(2).map(p => path.resolve(p));
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }
const A = await import(pathToFileURL(path.join(APP, 'js/appearance.js')).href);
mkdirSync(WORK, { recursive: true });
const root = mkdtempSync(path.join(WORK, 'root_'));
symlinkSync(APP, path.join(root, 'live'));
const port = await new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
const srv = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: root, stdio: 'ignore' });
const base = `http://127.0.0.1:${port}`;
for (let i = 0; i < 100; i++) { try { if ((await fetch(`${base}/live/tests/unit/body/rig.html`)).ok) break; } catch (e) { /* */ } await new Promise(r => setTimeout(r, 100)); }
const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
const out = {};

async function open(init = null) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: 1 });
  if (init) await ctx.addInitScript(init);
  const pg = await ctx.newPage();
  const errs = [];
  pg.on('pageerror', e => errs.push(e.message));
  pg.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.type() + ': ' + m.text()); });
  await pg.goto(`${base}/live/tests/unit/body/rig.html?view=full`);
  await pg.waitForFunction(() => window.H && (window.H.ready || window.H.error), null, { timeout: 120000 });
  return { pg, errs, ctx };
}

try {
  // 1. the race: a change starts composing, then the look goes back to what is drawn before it finishes
  {
    const { pg, errs, ctx } = await open();
    await pg.waitForFunction(() => H.rig._lookKey != null && !H.rig._composing, null, { timeout: 120000 });
    const art = await pg.evaluate(() => H.rig.art());
    const dressed = A.drawState(A.initial(), art, false);
    const off = A.drawState(A.withChange(A.initial(), { op: 'off', id: 'gloves_fingerless', side: 'R' }), art, false);
    await pg.evaluate(async (d) => H.rig.setLook(d), dressed);
    const r = await pg.evaluate(async ([a, b]) => {
      const p1 = H.rig.setLook(a);             // the glove comes off: composing
      const p2 = H.rig.setLook(b);             // straight back (a 409, the stream, the minor hold): same key as drawn
      const res = await Promise.all([p1, p2]);
      await new Promise(r => setTimeout(r, 500));
      return { res, drawnKey: H.rig._lookKey, wantKey: b.key, composing: H.rig._composing, dropTarget: H.rig.dropTarget };
    }, [off, dressed]);
    out.race = { ...r, drawnIsWanted: r.drawnKey === r.wantKey, errors: errs };
    // the same with boots: drop
    const boots = A.drawState(A.withChange(A.withChange(A.initial(), { op: 'off', id: 'boots_combat', side: 'R' }), { op: 'off', id: 'boots_combat', side: 'L' }), art, false);
    const r2 = await pg.evaluate(async ([a, b]) => {
      const p1 = H.rig.setLook(a); const p2 = H.rig.setLook(b);
      await Promise.all([p1, p2]); await new Promise(r => setTimeout(r, 500));
      return { drawnKey: H.rig._lookKey === b.key, dropTarget: H.rig.dropTarget, wantDrop: b.drop };
    }, [boots, dressed]);
    out.raceBoots = r2;
    await ctx.close();
  }
  // 2. the atlas will not decode (createImageBitmap with premultiplyAlpha 'none' rejects): the first compose fails
  {
    const init = () => {
      const o = window.createImageBitmap;
      window.__decodeFails = 0;
      window.createImageBitmap = function (src, opts, ...rest) {
        if (opts && opts.premultiplyAlpha === 'none' && src instanceof Blob) { window.__decodeFails++; return Promise.reject(new Error('probe: decode failed')); }
        return o.call(this, src, opts, ...rest);
      };
    };
    const { pg, errs, ctx } = await open(init);
    await pg.waitForTimeout(4000);
    const r = await pg.evaluate(() => {
      const rig = H.rig;
      const c = document.createElement('canvas'); c.width = rig.cv.width; c.height = rig.cv.height;
      c.getContext('2d').drawImage(rig.cv, 0, 0);
      const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
      // pixels that differ from the clear colour (0.79, 0.79, 0.8) in the body's lower half (below the face canvas)
      let n = 0;
      for (let y = Math.floor(c.height * 0.55); y < c.height; y++) for (let x = 0; x < c.width; x++) {
        const i = (y * c.width + x) * 4;
        if (Math.abs(d[i] - 201) > 6 || Math.abs(d[i + 1] - 201) > 6 || Math.abs(d[i + 2] - 204) > 6) n++;
      }
      return { bodyOk: rig.layers.bodyOk, lookKey: rig._lookKey, decodeFails: window.__decodeFails, lowerHalfFigurePx: n, art: !!rig.art(), why: rig.layers.why };
    });
    out.decodeFail = { ...r, errorsSample: errs.slice(0, 3), errorCount: errs.length };
    await ctx.close();
  }
  // 3. composing works first, then a later compose fails (a change): what is drawn vs what was asked
  {
    const { pg, errs, ctx } = await open();
    await pg.waitForFunction(() => H.rig._lookKey != null && !H.rig._composing, null, { timeout: 120000 });
    const art = await pg.evaluate(() => H.rig.art());
    const off = A.drawState(A.withChange(A.initial(), { op: 'off', id: 'choker_plain' }), art, false);
    const r = await pg.evaluate(async (d) => {
      const o = window.createImageBitmap;
      window.createImageBitmap = function (src, opts, ...rest) { if (opts && opts.premultiplyAlpha === 'none') return Promise.reject(new Error('probe')); return o.call(this, src, opts, ...rest); };
      const res = await H.rig.setLook(d);
      await new Promise(r => setTimeout(r, 1000));
      const drawn = H.rig._lookKey === d.key;
      window.createImageBitmap = o;
      return { res, drawnIsAsked: drawn, retried: H.rig._lookKey === d.key };
    }, off);
    out.laterFail = { ...r, errors: errs.length };
    await ctx.close();
  }
} finally {
  await browser.close();
  srv.kill();
}
writeFileSync(path.join(WORK, 'rig_probe.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1));
