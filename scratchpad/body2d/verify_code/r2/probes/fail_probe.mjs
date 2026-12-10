import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, symlinkSync, writeFileSync } from 'node:fs';
import net from 'node:net';
import path from 'node:path';
const [APP, WORK] = process.argv.slice(2).map(p => path.resolve(p));
const require = createRequire(import.meta.url);
let chromium; try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }
mkdirSync(WORK, { recursive: true });
const root = mkdtempSync(path.join(WORK, 'root_')); symlinkSync(APP, path.join(root, 'live'));
const port = await new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
const srv = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: root, stdio: 'ignore' });
const base = `http://127.0.0.1:${port}`;
for (let i = 0; i < 100; i++) { try { if ((await fetch(`${base}/live/tests/unit/body/rig.html`)).ok) break; } catch (e) {} await new Promise(r => setTimeout(r, 100)); }
const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
const count = () => { const rig = H.rig; H.live = false; rig.draw(0.016);
  const c = document.createElement('canvas'); c.width = rig.cv.width; c.height = rig.cv.height; const x = c.getContext('2d'); x.drawImage(rig.cv, 0, 0);
  const d = x.getImageData(0, 0, c.width, c.height).data; let n = 0;
  for (let y = Math.floor(c.height * 0.55); y < c.height; y++) for (let xx = 0; xx < c.width; xx++) { const i = (y * c.width + xx) * 4; if (Math.abs(d[i] - 201) > 6 || Math.abs(d[i + 1] - 201) > 6 || Math.abs(d[i + 2] - 204) > 6) n++; }
  return { lowerHalfFigurePx: n, lookKey: rig._lookKey != null, bodyOk: rig.layers.bodyOk, art: !!rig.art(), decodeFails: window.__decodeFails || 0 }; };
const out = {};
for (const [name, init] of [['normal', null], ['decodeFails', () => { const o = window.createImageBitmap; window.__decodeFails = 0;
  window.createImageBitmap = function (src, opts, ...r) { if (opts && opts.premultiplyAlpha === 'none' && src instanceof Blob) { window.__decodeFails++; return Promise.reject(new Error('probe')); } return o.call(this, src, opts, ...r); }; }]]) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: 1 });
  if (init) await ctx.addInitScript(init);
  const pg = await ctx.newPage();
  await pg.goto(`${base}/live/tests/unit/body/rig.html?view=full`);
  await pg.waitForFunction(() => window.H && (window.H.ready || window.H.error), null, { timeout: 120000 });
  await pg.waitForTimeout(5000);
  out[name] = await pg.evaluate(count);
  await ctx.close();
}
await browser.close(); srv.kill();
writeFileSync(path.join(WORK, 'fail_probe.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out));
