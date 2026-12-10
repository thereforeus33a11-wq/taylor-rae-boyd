// Real app check for his body (phone_swap, "put his body on the phone"):
//   serve.py exactly as the phone runs it (python serve.py in live/: port 8765, data/ and persona/ defaults) with
//   live/venice_key.txt = "dummy" (the proxy puts the real key on the wire; nothing here reads one), Chromium at phone
//   size with phone defaults (on-phone voice and ears), through the gate (first-time setup; Accept him if asked),
//   his real brain, and screenshots into phone_swap/final_shots/.
// The key file is written only if absent and is removed in finally, on exit and on signals. Chat requests are capped.
//   node app_check.mjs
import { createRequire } from 'node:module';
import { spawn, execFileSync } from 'node:child_process';
import { writeFileSync, existsSync, unlinkSync, mkdirSync, readdirSync, createWriteStream } from 'node:fs';
import path from 'node:path';
import { modelLabel } from '/home/user/kyoko-agent/taylor/live/js/config.js';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }

const LIVE = '/home/user/kyoko-agent/taylor/live';
const KEY = path.join(LIVE, 'venice_key.txt');
const SP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad';
const OUT = path.join(SP, 'phone_swap', 'final_shots');
const WORK = path.join(SP, 'phone_swap', 'body_work');
const BAL = path.join(SP, 'voice5', 'e5', 'tools', 'balance.py');
const URL0 = 'http://localhost:8765';
const MAX_CHAT = 8, FLOOR = 6.0;
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

let wrote = false, srv = null, browser = null;
const cleanup = () => { if (wrote) { try { unlinkSync(KEY); } catch (e) { /* gone */ } wrote = false; } };
process.on('exit', cleanup);
process.on('SIGINT', () => { cleanup(); process.exit(130); });
process.on('SIGTERM', () => { cleanup(); process.exit(143); });

const balance = () => {
  const out = execFileSync('python3', ['-I', BAL], { timeout: 90000 }).toString();
  const m = out.match(/USD balance:\s*([0-9.]+)/);
  if (!m) throw new Error('no balance');
  return Number(m[1]);
};
async function until(fn, { timeout = 30000, every = 100, what = 'condition' } = {}) {
  const t0 = Date.now();
  for (;;) { const v = await fn(); if (v) return v; if (Date.now() - t0 > timeout) throw new Error('timed out: ' + what); await sleep(every); }
}

const R = { checks: [], shots: [], chat: 0, refused: 0, errors: [], consoleErrors: [], outside: [], rigFiles: [], feels: [], notes: [] };
const check = (name, pass, detail = '') => { R.checks.push({ name, pass: !!pass, detail: String(detail).slice(0, 400) }); console.log((pass ? 'PASS ' : 'FAIL ') + name + (detail ? ' :: ' + String(detail).slice(0, 200) : '')); };

let before = null, after = null;
try {
  if (existsSync(KEY)) throw new Error('a key file is already there; refusing to touch it');
  const dataBefore = readdirSync(path.join(LIVE, 'data'));
  if (dataBefore.length) throw new Error('live/data is not empty: ' + dataBefore.join(','));
  mkdirSync(OUT, { recursive: true });
  before = balance();
  console.log('balance before', before.toFixed(4));
  if (before < FLOOR) throw new Error('balance under floor');
  writeFileSync(KEY, 'dummy\n'); wrote = true;

  // 1. serve.py exactly as the phone runs it
  const env = { ...process.env }; delete env.VENICE_API_KEY;
  const log = createWriteStream(path.join(WORK, 'app_check_serve.log'));
  srv = spawn('python3', ['serve.py'], { cwd: LIVE, env, stdio: ['ignore', 'pipe', 'pipe'] });
  srv.stdout.pipe(log); srv.stderr.pipe(log);
  await until(async () => { try { return (await fetch(URL0 + '/api/boot')).ok; } catch (e) { return false; } }, { what: 'serve.py up' });

  // 2. Chromium at phone size, phone defaults (no settings preset)
  const silence = path.join(WORK, 'silence.wav');
  if (!existsSync(silence)) {
    const n = 16000 * 4, b = Buffer.alloc(44 + n * 2);
    b.write('RIFF', 0); b.writeUInt32LE(36 + n * 2, 4); b.write('WAVE', 8); b.write('fmt ', 12); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20);
    b.writeUInt16LE(1, 22); b.writeUInt32LE(16000, 24); b.writeUInt32LE(32000, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * 2, 40);
    writeFileSync(silence, b);
  }
  browser = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
    `--use-file-for-fake-audio-capture=${silence}%noloop`, '--autoplay-policy=no-user-gesture-required', '--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
  const ctx = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true,
    permissions: ['camera', 'microphone'],
    userAgent: 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36' });
  const page = await ctx.newPage();
  page.on('pageerror', e => R.errors.push(String(e && e.message || e)));
  page.on('console', m => { if (m.type() === 'error') R.consoleErrors.push(m.text().slice(0, 300)); });
  ctx.on('request', r => { const u = r.url(); if (!u.startsWith(URL0 + '/') && !/^(data|blob):/.test(u)) R.outside.push(u); if (/\/rig\//.test(u)) R.rigFiles.push(u.replace(URL0, '')); });
  let firstSystem = '';
  await ctx.route('**/api/chat', async (route) => {
    R.chat++;
    if (R.chat > MAX_CHAT) { R.refused++; return route.abort(); }
    if (!firstSystem) { try { const b = JSON.parse(route.request().postData() || '{}'); if (b.stream === true) firstSystem = String(b.messages[0].content); } catch (e) { /* fine */ } }
    return route.continue();
  });
  const shot = async (name, what) => { const p = path.join(OUT, name + '.png'); await page.screenshot({ path: p }); R.shots.push({ name, what }); return p; };
  await page.goto(URL0 + '/');
  await page.waitForSelector('#wake');
  await shot('00_start', 'the start card');

  // 3. the gate: first-time setup on a fresh phone (and Accept him if the halt sheet asks)
  await page.click('#wake');
  const gate = await until(async () => {
    if (await page.isVisible('#setup .step[data-step=grants]')) return 'setup';
    if (await page.isVisible('#halt')) return 'halt';
    if (await page.evaluate(() => !!(window.__taylor && window.__taylor.mind))) return 'awake';
    return null;
  }, { timeout: 60000, what: 'the gate' });
  R.gate = gate;
  if (gate === 'setup') {
    await page.click('#gCamera [data-allow]');
    await page.waitForFunction(() => /Allowed/.test(document.querySelector('#gCamera .result').textContent));
    await page.click('#gMic [data-allow]');
    await page.waitForFunction(() => /Allowed/.test(document.querySelector('#gMic .result').textContent));
    await page.click('#gNext');
    await page.waitForFunction(() => /^[0-9a-f]{64}$/.test(document.querySelector('#idSha').textContent));
    await shot('01_setup_identity', 'setup: his identity file, checksum matches');
    await page.click('#idInstall');
    await page.waitForFunction(() => /Installed/.test(document.querySelector('#idResult').textContent));
    await page.click('#idInstall');
    await page.waitForSelector('.step[data-step=manifest]:not([hidden]) #manList li[data-key="FRONT CAM"]');
    const man = await page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#manList li[data-key]')].map(li => [li.dataset.key, li.className])));
    R.setupManifest = man;
    for (const k of ['TEMP BODY (2D)', 'EXPRESSION', 'MOTION', 'VISIBLE']) check(`setup manifest: ${k} on`, man[k] === 'on', man[k]);
    await shot('02_setup_manifest', 'setup: what he has (body lines on)');
    await page.click('#manNext');
    await page.waitForSelector('.step[data-step=house]:not([hidden]) #setupRules fieldset');
    await page.click('#houseSave');
    await page.waitForSelector('.step[data-step=wake]:not([hidden])');
    await page.click('#setupWake');
    await sleep(1500);
    if (await page.isVisible('#halt')) { R.notes.push('halt sheet after setup: Accept him'); await page.click('#haltAccept'); }
  } else if (gate === 'halt') {
    R.notes.push('halt: ' + await page.textContent('#haltTitle'));
    await page.click('#haltAccept');
  }
  await page.waitForFunction(() => window.__taylor && window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 120000 });

  // 4. his body is on: drawn, not hidden, manifest lines on; frame capture hook (exact frames of a blink / a viseme)
  const st = await page.evaluate(() => {
    const T = window.__taylor, rig = T.rig, cv = document.querySelector('#gl');
    window.__cap = { want: null, got: {} };
    window.__feels = [];
    const d0 = rig.draw.bind(rig);
    window.__hold = false;
    rig.draw = (dt) => {
      if (window.__hold) return;                 // the captured frame stays on screen for the page screenshot
      d0(dt);
      const c = window.__cap, p = rig.params;
      if (c.want && !c.got[c.want.name] && c.want.test(p)) {
        c.got[c.want.name] = { url: cv.toDataURL('image/png'), params: JSON.parse(JSON.stringify(p)), view: rig.view.map(v => Math.round(v)) };
        if (c.want.hold) window.__hold = true;
        c.want = null;
      }
    };
    const f0 = T.body.feel.bind(T.body);
    T.body.feel = (n, s) => { window.__feels.push({ n, s, at: Date.now() }); return f0(n, s); };
    window.__feelTags = [];                      // <feel> tags from his replies (mind._act), with the face they resolved to
    const a0 = T.mind ? T.mind._act.bind(T.mind) : null;
    if (a0) T.mind._act = (tag, b) => { const r = a0(tag, b); if (tag === 'feel') window.__feelTags.push({ tag: String(b), face: T.body.expr.name, at: Date.now() }); return r; };
    const m = T.manifest.lines;
    return { subject: rig.M.subject, drawn: T.drawn, nobody: document.body.classList.contains('nobody'), vis: getComputedStyle(cv).visibility,
      size: rig.M.size, body5: ['TEMP BODY (2D)', 'EXPRESSION', 'MOTION', 'VOICE SYNC', 'VISIBLE'].map(k => [k, m[k].on, m[k].why]),
      features: T.body.features().map(f => f.id), framing: JSON.parse(localStorage.getItem('taylor.settings') || '{}').framing || 'bust(default)' };
  });
  R.state = st;
  check('rig.json subject is taylor-him', st.subject === 'taylor-him', st.subject);
  check('T.drawn true, no "nobody" class, canvas visible', st.drawn && !st.nobody && st.vis === 'visible', JSON.stringify([st.drawn, st.nobody, st.vis]));
  check('his size 1664x2496', JSON.stringify(st.size) === '[1664,2496]', JSON.stringify(st.size));
  check('manifest: the five body lines on', st.body5.filter(x => x[0] !== 'VOICE SYNC').every(x => x[1]), JSON.stringify(st.body5));
  check('features list his face (mirror duty)', st.features.includes('face-2d') && st.features.includes('mirror'), st.features.join(','));

  // capture a talking frame while his first words are spoken (the phone voice drives the lips)
  const want = (name, src, hold = true) => page.evaluate(([name, src, hold]) => { window.__cap.want = { name, hold, test: new Function('p', 'return ' + src) }; }, [name, src, hold]);
  const release = () => page.evaluate(() => { window.__hold = false; });
  const got = (name) => page.evaluate((name) => window.__cap.got[name] || null, name);
  const saveCap = (name, cap) => { const p = path.join(OUT, name + '.png'); writeFileSync(p, Buffer.from(cap.url.split(',')[1], 'base64')); R.shots.push({ name, what: 'canvas frame', params: cap.params, view: cap.view }); };
  await want('talk', 'p.mouth && p.mouthAmt > 0.35');
  await until(() => page.evaluate(() => window.__taylor.logs.thoughts.length > 0), { timeout: 120000, what: 'his first thought' });
  // the RIGHT NOW block only (the doc's own section 16 lists the same keys as plain text with [ ] boxes)
  const rightNow = (firstSystem.match(/-{69}\n## RIGHT NOW[\s\S]*?(?=-{69}\n## 20\. )/) || [''])[0];
  writeFileSync(path.join(WORK, 'app_check_right_now.txt'), rightNow);
  R.rightNowBody = (rightNow.match(/^\[[x ]\] (TEMP BODY \(2D\)|EXPRESSION|MOTION|VOICE SYNC|VISIBLE):.*$/gm) || []).map(l => l.slice(0, 90));
  check('RIGHT NOW in his first system message: the five body lines ticked', R.rightNowBody.length === 5 && R.rightNowBody.every(l => l.startsWith('[x]')), R.rightNowBody.join(' | '));
  const settle = async (what, ms = 120000) => {
    await sleep(800);
    await page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: ms }).catch(() => R.notes.push('settle timeout: ' + what));
    await sleep(500);
  };
  // his first words: the exact frame with his mouth open, held on screen for the page shot
  const talk = await until(() => got('talk'), { timeout: 120000, every: 40, what: 'him talking' }).catch(() => null);
  if (talk) { saveCap('05_talking_frame', talk); await shot('05_talking_page', `bust while he speaks: viseme ${talk.params.mouth} at ${talk.params.mouthAmt.toFixed(2)}`); await release(); }
  else R.notes.push('no talking frame captured during first words');
  await settle('first words');
  R.firstWords = await page.evaluate(() => window.__taylor.logs.speech.map(s => ({ text: s.text, spoken: s.spoken, shown: s.shownAsText })));

  // 5. bust idle (the default framing)
  await sleep(1500);
  await shot('10_bust_idle', 'bust (default framing), idle');
  const setFrame = async (v) => {
    await page.click('#menu'); await page.waitForSelector('#settings:not([hidden])');
    await page.selectOption('#sFrame', v); await page.click('#sClose'); await sleep(3000);
  };
  // 6. full and face
  await setFrame('full');
  await shot('11_full', 'full body view');
  await setFrame('face');
  await shot('12_face', 'face view');
  // 7. a blink (natural; the exact frame at blink > 0.9, plus a page shot right after)
  await want('blink', 'p.blink > 0.9');
  const bl = await until(() => got('blink'), { timeout: 30000, every: 40, what: 'a blink' }).catch(() => null);
  if (bl) { saveCap('13_blink_frame', bl); await shot('13_blink_page', `face view mid-blink (blink ${bl.params.blink.toFixed(2)})`); await release(); }
  else R.notes.push('no natural blink in 30 s');
  // 8. a gaze: the same body.look call his <look> tag makes
  await page.evaluate(() => window.__taylor.body.look('aside', 4));
  await want('gaze', 'Math.abs(p.gaze[0]) > 3 || Math.abs(p.gaze[1]) > 2');
  const gz = await until(() => got('gaze'), { timeout: 8000, every: 40, what: 'a gaze' }).catch(() => null);
  if (gz) { saveCap('14_gaze_frame', gz); await shot('14_gaze_page', `face view, eyes off to the side (gaze ${gz.params.gaze.map(v => v.toFixed(1))})`); await release(); }
  else await shot('14_gaze_page', 'face view after look aside (no frame caught)');
  R.gazeParams = gz && gz.params.gaze;
  // 9. one live reply: the face his <feel> sets
  const nTh = await page.evaluate(() => window.__taylor.logs.thoughts.length);
  const nFeel = await page.evaluate(() => window.__feelTags.length);
  await page.fill('#text', 'I just walked face-first into a glass door at the mall. Full speed. People saw.');
  await page.press('#text', 'Enter');
  await until(() => page.evaluate((n) => window.__taylor.logs.thoughts.length > n, nTh), { timeout: 120000, what: 'his reply' });
  const feel = await until(() => page.evaluate((n) => window.__feelTags[n] || null, nFeel), { timeout: 30000, what: 'a <feel> tag in his reply' }).catch(() => null);
  R.replyFeel = feel;
  if (feel) {
    const shown = await until(() => page.evaluate((face) => { const p = window.__taylor.rig.params; return p.exprT > 0.95 && p.expr === face ? p.expr : null; }, feel.face), { timeout: 20000, every: 40, what: 'the expression on his face' }).catch(() => null);
    R.replyExpr = shown;
    await shot('15_expression_' + (shown || 'none'), `face view: the face his live reply set (<feel>${feel.tag}</feel> -> ${feel.face})`);
  } else {
    await shot('15_expression_none', 'face view after his reply (no feel tag)');
  }
  await want('talk2', 'p.mouth && p.mouthAmt > 0.35');
  const t2 = await until(() => got('talk2'), { timeout: 120000, every: 40, what: 'him talking (face view)' }).catch(() => null);
  if (t2) { saveCap('16_talking_face_frame', t2); await shot('16_talking_face_page', `face view while he speaks: viseme ${t2.params.mouth} at ${t2.params.mouthAmt.toFixed(2)}, face ${t2.params.expr}`); await release(); }
  else R.notes.push('no talking frame in face view during the reply');
  await settle('reply');
  R.reply = await page.evaluate((n) => window.__taylor.logs.thoughts.slice(n).map(t => ({ final: t.final, flags: t.flags })), nTh);
  R.speech = await page.evaluate(() => window.__taylor.logs.speech.map(s => ({ text: s.text, spoken: s.spoken, shown: s.shownAsText })));
  R.feelTags = await page.evaluate(() => window.__feelTags);
  R.bodyFeels = await page.evaluate(() => window.__feels);
  // back to bust with the expression, for the owner's usual view
  await setFrame('bust');
  await shot('17_bust_after', 'bust after the reply');
  R.final = await page.evaluate(() => ({ expr: window.__taylor.rig.params.expr, mood: window.__taylor.mind.mood, model: window.__taylor.mind.state().model }));
  R.final.brain = modelLabel(R.final.model); delete R.final.model;     // the label only, no identifier in the notes
  check('no page errors', R.errors.length === 0, R.errors.join(' | '));
  check('no request left the page origin', R.outside.length === 0, R.outside.join(' | '));
  check('chat requests under the cap', R.chat <= MAX_CHAT, `${R.chat} (refused ${R.refused})`);
} catch (e) {
  console.error('app check failed:', e && e.stack || e);
  check('the run completed', false, e && e.message);
} finally {
  if (browser) await browser.close().catch(() => {});
  if (srv && srv.exitCode === null) { srv.kill('SIGTERM'); await new Promise(r => { srv.once('exit', r); setTimeout(r, 4000); }); }
  cleanup();
  R.keyGone = !existsSync(KEY);
  console.log(R.keyGone ? 'key file removed' : 'WARNING: key file still present');
}
try { after = balance(); } catch (e) { after = null; }
R.balance = { before, after, spend: before != null && after != null ? +(before - after).toFixed(4) : null };
console.log('balance after', after, 'spend', R.balance.spend);
writeFileSync(path.join(OUT, 'app_check.json'), JSON.stringify(R, null, 2));
console.log(R.checks.every(c => c.pass) ? 'ALL CHECKS PASSED' : 'SOME CHECKS FAILED');
