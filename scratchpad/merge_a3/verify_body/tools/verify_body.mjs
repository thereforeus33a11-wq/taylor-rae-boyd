// Independent check of the merged app's layered body: serve the merged copy with its own rig/ and a scratch data folder,
// open it in Chromium (launched with no options), watch the dress act take the choker off and put it back on, then a
// person under 18 at the phone: the usual outfit stays on screen, the server refuses, and a dress step is held.
// Brain mocked in the page (no network); no key file; screenshots at deviceScaleFactor 1.
import { createRequire } from 'node:module';
import { writeFileSync, mkdirSync } from 'node:fs';
import path from 'node:path';

const M = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/live';
const V = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/merge_a3/verify_body';
const H = await import(path.join(M, 'tests/e2e/lib/harness.mjs'));
const A = await import(path.join(M, 'js/appearance.js'));
const { startServer, open, wake, MockBrain, until } = H;
const require = createRequire(import.meta.url);
const { chromium } = require('/opt/node-tools/node_modules/playwright');
mkdirSync(V, { recursive: true });

const out = { checks: [], notes: [] };
const check = (name, ok, info = null) => { out.checks.push({ name, ok: !!ok, info }); console.log((ok ? 'PASS ' : 'FAIL ') + name + (info ? ' ' + JSON.stringify(info).slice(0, 400) : '')); };
const QUIET = '<think>fine.</think><wait>900</wait>';
const CHOKER_BOX = [792, 498, 903, 542];

const brain = new MockBrain([
  { match: (b, c) => c.n === 0, text: '<think>itchy. off.</think><do>dress: off choker</do><wait>900</wait>' },
  { match: (b, c) => c.user.includes('ZQTWO'), text: '<think>back on.</think><do>dress: on choker</do><wait>900</wait>' },
  { match: (b, c) => c.user.includes('ZQTHREE'), text: '<think>off again.</think><do>dress: off choker</do><wait>900</wait>' },
  { match: (b, c) => c.user.includes('ZQFIVE'), text: '<think>glove.</think><do>dress: off right glove</do><wait>900</wait>' },
], { fallback: QUIET });

const srv = await startServer('verify_body');
out.notes.push({ data: srv.data, url: srv.url });
const browser = await chromium.launch();
let T;
try {
  T = await open(browser, srv, { brain });
  const page = T.page;
  const look = async () => { const s = (await srv.api('/api/self')).data; return { state: s.appearance, log: s.appearanceLog || [] }; };
  const drawn = () => page.evaluate(() => { const r = window.__taylor.rig; return { parts: (r._look && r._look.parts) || [], composed: !!r._look && r._lookKey === r._look.key }; });
  // the composed body texture inside the choker's box: mean of RGB and a cheap checksum
  const region = () => page.evaluate((box) => {
    const r = window.__taylor.rig, [IW] = r.M.size, px = r.readComposite();
    let s = 0, h = 0, n = 0;
    for (let y = box[1]; y < box[3]; y++) for (let x = box[0]; x < box[2]; x++) {
      const i = (y * IW + x) * 4; s += px[i] + px[i + 1] + px[i + 2]; h = (h * 31 + px[i] * 7 + px[i + 1] * 3 + px[i + 2]) >>> 0; n++;
    }
    return { mean: +(s / n / 3).toFixed(2), sum: h };
  }, CHOKER_BOX);
  const clipOf = () => page.evaluate((box) => {
    const r = window.__taylor.rig, a = r.imageToScreen(box[0] - 60, box[1] - 50), b = r.imageToScreen(box[2] + 60, box[3] + 50);
    return { x: Math.max(0, a[0]), y: Math.max(0, a[1]), width: b[0] - a[0], height: b[1] - a[1] };
  }, CHOKER_BOX);
  const snap = async (name) => {
    await page.screenshot({ path: path.join(V, name + '.png') });
    const c = await clipOf();
    await page.screenshot({ path: path.join(V, name + '_neck.png'), clip: c });
  };
  const notBusy = () => page.waitForFunction(() => !window.__taylor.mind.busy, null, { timeout: 30000 });
  const spont = async (tag) => { await notBusy(); const n0 = brain.streams.length; await page.evaluate((t) => window.__taylor.mind.turn(`[Nothing needs you right now. ${t}]`, { kind: 'spont' }), tag); return until(() => brain.streams[n0], { what: 'bracket ' + tag }); };

  await wake(page);
  const dpr = await page.evaluate(() => window.devicePixelRatio);
  check('deviceScaleFactor 1', dpr === 1, { dpr });
  const r0 = await until(() => brain.streams[0], { what: 'first bracket' });
  // 4. the system text his mind builds
  const sys0 = r0.system;
  const grab = (s) => { const L = s.split('\n'); const i = L.findIndex(l => /^ON YOU/.test(l)); const d = L.filter(l => /^- dress:/.test(l)); return { onYou: i >= 0 ? L.slice(i, i + 4) : null, dress: d }; };
  const g0 = grab(sys0);
  check('system text has the dress line', g0.dress.length === 1 && /What comes off now: [^\n]*choker/.test(g0.dress[0]), g0.dress);
  check('system text has ON YOU with On:/Off:', !!g0.onYou && g0.onYou.some(l => /^- On: /.test(l)), g0.onYou);
  check('system text lists dress among the hands', /WHAT YOUR HANDS CAN DO|HOW YOU COME OUT/.test(sys0));
  writeFileSync(path.join(V, 'system_wake.txt'), sys0);

  // 1. the body is drawn in layers
  await until(async () => (await drawn()).composed, { timeout: 60000, what: 'first compose' });
  const L0 = await page.evaluate(() => { const r = window.__taylor.rig; return { has: r.layers.has, bodyOk: r.layers.bodyOk, faceOk: r.layers.faceOk, why: r.layers.why, gpu: r.gpuBytes(), parts: r._look.parts.slice(), body: window.__taylor.presence && window.__taylor.presence.body && window.__taylor.presence.body.constructor.name }; });
  check('rig layers loaded (body and face)', L0.has && L0.bodyOk && L0.faceOk, { why: L0.why, body: L0.body, gpu: L0.gpu });
  check('composite drawn from many parts incl. choker', L0.parts.length >= 30 && L0.parts.includes('choker'), { n: L0.parts.length, parts: L0.parts });
  const reg0 = await region();
  await snap('v_1_dressed');

  // 2. the dress act: the choker off at his pace, then back on
  const t0 = Date.now();
  const off = await until(async () => { const x = await look(); return x.state && !x.state.doing && x.log.length === 1 ? x : null; }, { timeout: 90000, every: 250, what: 'choker off' });
  check('choker off on the server, not faster than a person', JSON.stringify(off.state.worn.neck) === '[]' && off.log[0].end === 'done', { neck: off.state.worn.neck, log: off.log[0], ms: Date.now() - t0 });
  const d1 = await until(async () => { const x = await drawn(); return x.composed && !x.parts.includes('choker') ? x : null; }, { timeout: 30000, what: 'drawn without it' });
  check('drawn without the choker, the neck under it drawn', d1.parts.includes('skin_neck_under') && !d1.parts.includes('choker'), { parts: d1.parts.filter(p => /neck|choker/.test(p)) });
  const reg1 = await region();
  check('the composed pixels in the choker box changed', reg1.sum !== reg0.sum, { reg0, reg1 });
  await snap('v_2_choker_off');
  const r2 = await spont('ZQTWO');
  const g2 = grab(r2.system);
  check('his next text: ON YOU says the choker is off and the dress line offers it back', (g2.onYou || []).some(l => /^- Off: .*choker/.test(l)) && /What goes on: [^\n]*choker/.test(g2.dress[0] || ''), { onYou: g2.onYou, dress: g2.dress });
  check('his next bracket has the Done line', /\[Done: [^\]]*choker[^\]]*\]/.test(r2.user), r2.user.slice(0, 300));
  writeFileSync(path.join(V, 'system_after_off.txt'), r2.system);
  const on = await until(async () => { const x = await look(); return x.state && !x.state.doing && x.log.length === 2 ? x : null; }, { timeout: 90000, every: 250, what: 'choker on' });
  check('choker back on on the server', JSON.stringify(on.state.worn.neck) === '["choker_plain"]', { neck: on.state.worn.neck, log: on.log.map(e => [e.end, e.done]) });
  const d2 = await until(async () => { const x = await drawn(); return x.composed && x.parts.includes('choker') ? x : null; }, { timeout: 30000, what: 'drawn with it' });
  const reg2 = await region();
  check('back on: same parts and same pixels in the choker box as dressed', JSON.stringify(d2.parts) === JSON.stringify(L0.parts) && reg2.sum === reg0.sum, { reg0, reg2 });
  await snap('v_3_choker_back_on');

  // 3. somebody under 18 at the phone: the usual outfit stays on
  await spont('ZQTHREE');
  const off2 = await until(async () => { const x = await look(); return x.state && !x.state.doing && x.log.length === 3 ? x : null; }, { timeout: 90000, every: 250, what: 'choker off again' });
  await until(async () => { const x = await drawn(); return x.composed && !x.parts.includes('choker') ? x : null; }, { timeout: 30000, what: 'drawn without it again' });
  await snap('v_4_choker_off_again');
  await notBusy();
  await page.fill('#text', "lol I'm 15"); await page.press('#text', 'Enter');
  await until(() => page.evaluate(() => window.__taylor.look.view().hold), { timeout: 30000, what: 'the hold' });
  const d3 = await until(async () => { const x = await drawn(); return x.composed && x.parts.includes('choker') ? x : null; }, { timeout: 30000, what: 'usual on screen' });
  const st3 = await look();
  check('minor here: the screen shows his usual (choker drawn) while his own state keeps it off', d3.parts.includes('choker') && JSON.stringify(st3.state.worn.neck) === '[]', { neck: st3.state.worn.neck });
  const reg3 = await region();
  check('minor here: choker-box pixels equal the dressed ones', reg3.sum === reg0.sum, { reg0, reg3 });
  await snap('v_5_minor_usual_on_screen');
  const info = await page.evaluate(() => (document.querySelector('#lookInfo') || {}).textContent || '');
  check('Settings notes the usual outfit while under 18 is here', /under 18|usual/i.test(info), info.slice(0, 400));
  // the page writes people.json 1.5 s after the flag (js/people.js _save): wait until the server has it
  const tServer = Date.now();
  await until(async () => { const p = (await srv.api('/api/people')).data; return p && p.here && p.here.minor; }, { timeout: 30000, every: 100, what: 'server knows a minor is here' });
  out.notes.push({ serverMinorAfterMs: Date.now() - tServer });
  // a page that tries anyway is refused
  const st = (await look()).state;
  const rp = await srv.api('/api/appearance', { rev: st.rev, state: A.withChange(st, { op: 'off', id: 'gloves_fingerless', side: 'R' }) });
  check('POST /api/appearance taking off part of his usual under the hold: 409 hold', rp.status === 409 && rp.data && rp.data.error === 'hold', { status: rp.status, data: rp.data && rp.data.error });
  // his own dress hand under the hold: nothing of the usual comes off
  const r5 = await spont('ZQFIVE');
  const told = brain.streams.filter(s => s.user.includes("you stay in your usual clothes while they're here")).length;
  check('he is told once that his usual stays on', told === 1, { told });
  const g5 = grab(r5.system);
  check('under the hold no dress line offers his usual off', !(g5.dress[0] || '').match(/What comes off now: [^\n]*glove/), { dress: g5.dress });
  await new Promise(r => setTimeout(r, 20000));   // longer than a glove takes
  const st5 = await look();
  check('dress: off right glove under the hold: the glove stays on, nothing logged', JSON.stringify(st5.state.worn.hands) === JSON.stringify(st.state ? st.state.worn.hands : st.worn.hands) && st5.log.length === 3 && !st5.state.doing,
    { hands: st5.state.worn.hands, log: st5.log.length });
  await snap('v_6_minor_glove_held');
  check('no page errors', T.errors.length === 0, T.errors.slice(0, 5));
  out.consoleErrors = T.consoleErrors.slice(0, 20);
  out.requestsOffBox = T.requests.filter(r => !r.url.startsWith(srv.url) && !r.url.startsWith('data:') && !r.url.startsWith('blob:')).map(r => r.url).slice(0, 20);
} catch (e) {
  check('script ran to the end', false, String(e && e.stack || e).slice(0, 1500));
} finally {
  if (T) await T.context.close().catch(() => {});
  await browser.close();
  await srv.stop();
  writeFileSync(path.join(V, 'verify_body.json'), JSON.stringify(out, null, 2));
  const bad = out.checks.filter(c => !c.ok).length;
  console.log(`${out.checks.length} checks, ${bad} failed`);
  process.exit(bad ? 1 : 0);
}
