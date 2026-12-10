// Load test of HIS rig in a scratch copy of the backup app, served by `python3 -m http.server`.
// node apptest_him.mjs <base url> <out dir>
//  1. the real index.html (records what happens without serve.py's /api)
//  2. rigtest.html: the app's own js/rig.js + js/body.js loading rig/ (his), live body motion, then exact states
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }
const [BASE, OUT] = process.argv.slice(2);
mkdirSync(OUT, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const report = { index: {}, rigtest: {} };

const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
const ctx = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: 2 });

function watch(page, bucket) {
  bucket.console = []; bucket.failed = []; bucket.requests = [];
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') bucket.console.push(`${m.type()}: ${m.text()}`); });
  page.on('pageerror', e => bucket.console.push('pageerror: ' + e.message));
  page.on('requestfailed', r => bucket.failed.push(r.url() + ' ' + (r.failure() && r.failure().errorText)));
  page.on('response', r => { bucket.requests.push(`${r.status()} ${r.url().replace(BASE, '')}`); });
}

// 1. the real app page
{
  const page = await ctx.newPage();
  watch(page, report.index);
  await page.goto(BASE + '/index.html', { waitUntil: 'load' });
  await sleep(5000);
  await page.screenshot({ path: OUT + '/app_index.png' });
  report.index.visibleText = (await page.evaluate(() => document.body.innerText)).slice(0, 600);
  report.index.rigRequests = report.index.requests.filter(s => s.includes('/rig/'));
  // press "Wake": the backup app asks serve.py's /api/boot first; plain http.server has no /api
  const n0 = report.index.console.length;
  try { await page.click('#wake', { timeout: 3000 }); } catch (e) { report.index.wakeClick = String(e.message || e).slice(0, 200); }
  await sleep(4000);
  await page.screenshot({ path: OUT + '/app_index_after_wake.png' });
  report.index.afterWakeText = (await page.evaluate(() => document.body.innerText)).slice(0, 600);
  report.index.afterWakeConsole = report.index.console.slice(n0);
  report.index.rigRequests = report.index.requests.filter(s => s.includes('/rig/'));
  report.index.apiRequests = report.index.requests.filter(s => s.includes('/api/'));
  await page.close();
}

// 2. the rig through the app's own modules
const page = await ctx.newPage();
const R = report.rigtest;
watch(page, R);
await page.goto(BASE + '/rigtest.html', { waitUntil: 'load' });
for (let i = 0; i < 200; i++) {
  const st = await page.evaluate(() => ({ ready: !!(window.T && T.ready), failed: !!(window.T && T.failed) }));
  if (st.ready || st.failed) break;
  await sleep(100);
}
Object.assign(R, await page.evaluate(() => ({ ready: !!T.ready, failed: !!T.failed, subject: T.subject, pageErrors: T.errors,
  size: T.rig.M.size, plate_box: T.rig.M.plate_box, plates: Object.keys(T.rig.M.plates).length,
  closed: Object.keys(T.rig.M.closed).length, eyes: Object.keys(T.rig.M.eyes), mouths: Object.keys(T.rig.M.mouths),
  images: Object.keys(T.rig.img).length,
  regions: Object.fromEntries([['navel', [838, 985]], ['stomach', [760, 940]], ['face', [845, 420]], ['chest', [845, 700]],
    ['arm', [555, 900]], ['hand', [350, 1180]], ['hair', [884, 120]], ['hips', [700, 1150]], ['leg', [700, 1800]],
    ['air', [150, 300]]].map(([k, [x, y]]) => [k, T.regionAt(x, y)])) })));
R.rigRequests404 = R.requests.filter(s => s.includes('/rig/') && !s.startsWith('200') && !s.startsWith('304'));
R.rigRequestsOK = R.requests.filter(s => s.includes('/rig/') && (s.startsWith('200') || s.startsWith('304'))).length;

const shot = async (name) => { await sleep(120); await page.screenshot({ path: `${OUT}/${name}.png` }); };
const view = (v) => page.evaluate(v => T.rig.setView(T.VIEWS[v], true), v);

// live: the body animates itself (breathing, blinks, eye moves, hair sway)
await view('bust'); await sleep(3500); await shot('live_bust_idle');
for (const e of ['smile', 'grin', 'laugh', 'angry', 'surprised', 'shy']) {
  await page.evaluate(e => T.body.feel(e, 1), e); await sleep(1600); await shot('live_bust_' + e);
}
await page.evaluate(() => { T.body.feel('neutral', 1); T.mouth = { vis: 'A', amt: 0.9 }; }); await sleep(700); await shot('live_bust_talk_A');
await page.evaluate(() => { T.mouth = { vis: 'O', amt: 0.9 }; }); await sleep(500); await shot('live_bust_talk_O');
await page.evaluate(() => { T.mouth = null; }); await sleep(400);
await view('full'); await sleep(900); await shot('live_full');
await view('face'); await sleep(900); await shot('live_face');

// exact states: hold still and set the params the face composer reads
await page.evaluate(() => { T.live = false; const p = T.rig.params;
  Object.assign(p, { roll: 0, headT: [0, 0], turn: [0, 0], breath: 0, sway: [0, 0], body: 0, pitch: 0, blink: 0, gaze: [0, 0],
    mouth: null, prevMouth: null, mouthAmt: 0, mouthT: 1, smileHold: 0, lids: 'open', exprT: 1 }); });
const setp = (o) => page.evaluate(o => { const p = T.rig.params; Object.assign(p, o); if (o.expr) p.prevExpr = o.expr; }, o);
await view('face');
const exprs = await page.evaluate(() => Object.keys(T.rig.M.plates));
for (const e of exprs) { await setp({ expr: e, blink: 0, gaze: [0, 0.6] }); await shot('exact_' + e); }
for (const e of ['neutral', 'angry', 'sad', 'surprised']) { await setp({ expr: e, blink: 1 }); await shot('exact_blink_' + e); }
await setp({ blink: 0 });
for (const l of ['half', 'wide', 'closed']) { await setp({ expr: 'neutral', lids: l }); await shot('exact_lids_' + l); }
await setp({ lids: 'open' });
for (const [n, g] of [['left', [-5.5, 0.3]], ['right', [5.5, 0.3]], ['up', [0, -2.8]], ['down', [0, 3.6]]]) {
  await setp({ expr: 'neutral', gaze: g }); await shot('exact_gaze_' + n);
}
for (const m of await page.evaluate(() => Object.keys(T.rig.M.mouths))) {
  await setp({ expr: 'neutral', gaze: [0, 0.6], mouth: m, prevMouth: null, mouthAmt: 1, mouthT: 1 }); await shot('exact_mouth_' + m);
}
await setp({ mouth: null, mouthAmt: 0 });
// deformation: head roll / turn / breath / sway through the weight map
await view('bust');
await setp({ expr: 'neutral', roll: 0.06, turn: [10, 0], breath: 1, sway: [3, 0] }); await shot('exact_deform_a');
await setp({ roll: -0.06, turn: [-10, 4], breath: 0, sway: [-3, 0], pitch: 8 }); await shot('exact_deform_b');
await setp({ roll: 0, turn: [0, 0], sway: [0, 0], pitch: 0 });

R.pageErrorsAfter = await page.evaluate(() => T.errors);
writeFileSync(OUT + '/report.json', JSON.stringify(report, null, 1));
await browser.close();
console.log(JSON.stringify({ index_console: report.index.console, index_api: report.index.apiRequests,
  index_after_wake: report.index.afterWakeText, index_rig: report.index.rigRequests.length,
  rig_console: R.console, rig_404: R.rigRequests404, rig_ok: R.rigRequestsOK, ready: R.ready, subject: R.subject,
  regions: R.regions, pageErrors: R.pageErrorsAfter }, null, 1));
