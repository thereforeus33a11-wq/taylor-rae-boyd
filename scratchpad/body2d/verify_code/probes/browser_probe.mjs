// browser probes of the layered app: forget, compose failure, atlas md5 fallback, old data, restart, key
import { existsSync, mkdirSync, readdirSync, symlinkSync, copyFileSync, writeFileSync, readFileSync, cpSync, unlinkSync } from 'node:fs';
import path from 'node:path';
const APP = process.argv[2], OLD = process.argv[3];
// no call from a probe server reaches the network
process.env.HTTPS_PROXY = process.env.https_proxy = 'http://127.0.0.1:9';
process.env.HTTP_PROXY = process.env.http_proxy = 'http://127.0.0.1:9';
process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
const only = (process.env.ONLY || '').split(',').filter(Boolean);
const run = (k) => !only.length || only.includes(k);
const H = await import(APP + '/tests/e2e/lib/harness.mjs');
const A = await import(APP + '/js/appearance.js');
const FX = path.join(process.env.TAYLOR_LIVE2, 'layers_testonly');
const out = {};
const log = (k, v) => { out[k] = v; console.log(k, JSON.stringify(v)); };
const QUIET = '<think>fine.</think><wait>900</wait>';
const servers = [];
function rigDir(sc, json, layersFrom = FX) {
  const dir = path.join(sc.dir, 'rig');
  if (existsSync(path.join(dir, 'rig.json'))) return dir;
  mkdirSync(dir, { recursive: true });
  for (const n of readdirSync(path.join(APP, 'rig'))) if (n !== 'rig.json' && n !== 'layers') symlinkSync(path.join(APP, 'rig', n), path.join(dir, n));
  symlinkSync(path.join(layersFrom, 'layers'), path.join(dir, 'layers'));
  writeFileSync(path.join(dir, 'rig.json'), json);
  return dir;
}
const onScreen = (page) => page.evaluate(() => {
  const r = window.__taylor.rig, cv = document.querySelector('#gl');
  r.draw(0);
  const c = document.createElement('canvas'); c.width = 103; c.height = 218;
  const x = c.getContext('2d'); x.drawImage(cv, 0, 0, c.width, c.height);
  // the lower half of the canvas (legs: no face canvas there)
  const d = x.getImageData(0, 120, c.width, 98).data;
  let s = 0, s2 = 0, n = 0;
  for (let i = 0; i < d.length; i += 4) { const g = (d[i] + d[i + 1] + d[i + 2]) / 3; s += g; s2 += g * g; n++; }
  return Math.round(Math.sqrt(Math.max(0, s2 / n - (s / n) ** 2)) * 10) / 10;
});
const sysOf = (s) => (s.system || '') + '\n' + (s.user || '') + '\n' + JSON.stringify(s.messages || '');
const browser = await H.launch();
try {
  // P1. forget everything: the server clears his dress log; does the page?
  if (run('forget')) {
    const srv = await H.startServer('pb_forget'); servers.push(srv);
    const at = new Date(Date.now() - 3600e3).toISOString();
    let r = await srv.api('/api/appearance', { rev: 0, state: A.initial(), entry: { at, act: 'dress', line: 'probe', steps: 2, done: ['off:choker_plain', 'on:choker_plain'], end: 'done' } });
    log('forget.seed', [r.status]);
    const brain = new H.MockBrain([], { fallback: QUIET });
    const T = await H.open(browser, srv, { brain });
    await H.wake(T.page);
    const r0 = await H.until(() => brain.streams[0], { what: 'first bracket', timeout: 30000 });
    log('forget.before.records_has_look_log', /YOUR LOOK, LATELY/.test(sysOf(r0)));
    log('forget.before.onyou', /ON YOU \(now;/.test(sysOf(r0)));
    await T.page.waitForFunction(() => !window.__taylor.mind.busy, null, { timeout: 20000 });
    await T.page.evaluate(() => document.querySelector('#fAll').click());
    await H.until(async () => ((await srv.api('/api/self')).data.appearanceLog || []).length === 0, { what: 'server log cleared' });
    await H.sleep(1500);
    const n = brain.streams.length;
    await T.page.fill('#text', 'hey, you there?'); await T.page.press('#text', 'Enter');
    const r1 = await H.until(() => brain.streams.slice(n).find(Boolean), { what: 'next turn', timeout: 30000 });
    log('forget.after.records_has_look_log', /YOUR LOOK, LATELY/.test(sysOf(r1)));
    log('forget.after.page_look_log_len', await T.page.evaluate(() => window.__taylor.look.log.length));
    log('forget.after.settings_lately', await T.page.evaluate(() => (document.querySelector('#lookInfo').textContent || '').includes('Lately')));
    log('forget.after.server_log', ((await srv.api('/api/self')).data.appearanceLog || []).length);
    log('forget.errors', T.errors);
    await T.context.close();
  }
  // P2. a compose that fails (decode, or the GL pass): does he fall back to body.jpg?
  if (run('compose')) {
    const srv = await H.startServer('pb_compose'); servers.push(srv);
    const T = await H.open(browser, srv, { brain: new H.MockBrain([], { fallback: QUIET }) });
    await H.wake(T.page);
    await T.page.waitForFunction(() => window.__taylor.rig._lookKey != null, null, { timeout: 20000 });
    log('compose.sd_before', await onScreen(T.page));
    await T.page.evaluate(() => {
      const r = window.__taylor.rig, orig = window.createImageBitmap;
      window.__fails = 0;
      window.createImageBitmap = function (b, o) { if (o && o.premultiplyAlpha === 'none') { window.__fails++; return Promise.reject(new Error('probe: decode failed')); } return orig.apply(this, arguments); };
      r._lookKey = null;     // as after a lost context is restored
    });
    await H.sleep(3000);
    log('compose.decode_fail', await T.page.evaluate(() => ({ attempts: window.__fails, key: window.__taylor.rig._lookKey, bodyOk: window.__taylor.rig.layers.bodyOk })));
    log('compose.decode_fail.sd', await onScreen(T.page));
    // the GL pass throws
    const e0 = T.errors.length;
    await T.page.evaluate(() => {
      const r = window.__taylor.rig; window.createImageBitmap = window.__origCIB || window.createImageBitmap;
      delete window.__fails;
      const gl = r.gl; gl.__cfs = gl.checkFramebufferStatus; gl.checkFramebufferStatus = () => 0;
    });
    await T.page.evaluate(() => { const r = window.__taylor.rig; r._lookKey = null; });
    await H.sleep(2000);
    log('compose.glpass_fail', await T.page.evaluate(() => ({ key: window.__taylor.rig._lookKey, bodyOk: window.__taylor.rig.layers.bodyOk })));
    log('compose.glpass_fail.pageerrors', T.errors.length - e0);
    log('compose.glpass_fail.first_error', (T.errors[e0] || '').slice(0, 160));
    await T.context.close();
  }
  // P3. atlas fails its md5 in the real app: body.jpg, face pieces still, ON YOU, nothing comes off
  if (run('md5')) {
    const M = JSON.parse(readFileSync(path.join(APP, 'rig', 'rig.json'), 'utf8'));
    M.layers.atlases[0].md5 = '0'.repeat(32);
    const srv = await H.startServer('pb_md5', { args: (sc) => ['--rig', rigDir(sc, JSON.stringify(M), path.join(APP, 'rig'))] }); servers.push(srv);
    const brain = new H.MockBrain([], { fallback: QUIET });
    const T = await H.open(browser, srv, { brain });
    await H.wake(T.page);
    const r0 = await H.until(() => brain.streams[0], { what: 'first bracket', timeout: 30000 });
    const st = await T.page.evaluate(() => { const r = window.__taylor.rig; const a = window.__taylor.look.art; return { bodyOk: r.layers.bodyOk, faceOk: r.layers.faceOk, why: r.layers.why, artItems: a ? Object.keys(a.items) : null, lookKey: r._lookKey }; });
    log('md5.state', st);
    log('md5.sd', await onScreen(T.page));
    log('md5.onyou', /ON YOU \(now;/.test(sysOf(r0)));
    log('md5.dressline', /- dress: off ITEM/.test(sysOf(r0)));
    log('md5.errors', T.errors);
    await T.context.close();
  }
  // P4. a phone's data from the current app, then this build on it; a change kept across a restart (stand-in rig)
  if (run('upgrade')) {
    const HO = await import(OLD + '/tests/e2e/lib/harness.mjs');
    const so = await HO.startServer('pb_old'); servers.push(so);
    let r = await so.api('/api/self', { notes: [{ at: new Date().toISOString(), text: 'probe note' }] });
    log('upgrade.old_write', r.status);
    await so.stop();
    const oldSelf = JSON.parse(readFileSync(path.join(so.data, 'self.json'), 'utf8'));
    log('upgrade.old_self_keys_has_appearance', 'appearance' in oldSelf);
    const before = (sc) => { cpSync(so.data, sc.data, { recursive: true }); copyFileSync(so.persona, sc.persona); };
    const srv = await H.startServer('pb_new', { setup: false, before, args: (sc) => ['--rig', rigDir(sc, readFileSync(path.join(FX, 'rig_face.json'), 'utf8'))] }); servers.push(srv);
    srv.sha = oldSelf.identity && oldSelf.identity.sha256;
    const brain = new H.MockBrain([], { fallback: QUIET });
    let T = await H.open(browser, srv, { brain });
    await H.wake(T.page);
    const r0 = await H.until(() => brain.streams[0], { what: 'first bracket', timeout: 30000 });
    log('upgrade.new.look', await T.page.evaluate(() => { const v = window.__taylor.look.view(); return { rev: v.state.rev, neck: v.state.worn.neck, art: !!v.art }; }));
    log('upgrade.new.onyou', /ON YOU \(now;/.test(sysOf(r0)));
    log('upgrade.new.errors', T.errors);
    await T.context.close();
    // the choker off on the server (stand-in art passed), restart, reload
    const cur = (await srv.api('/api/self')).data.appearance || A.initial();
    r = await srv.api('/api/appearance', { rev: cur.rev, state: A.withChange(cur, { op: 'off', id: 'choker_plain' }) });
    log('restart.write', [r.status, r.data.error]);
    await srv.stop();
    const srv2 = await H.startServer('pb_new2', { setup: false, before: (sc) => { cpSync(srv.data, sc.data, { recursive: true }); copyFileSync(srv.persona, sc.persona); },
      args: (sc) => ['--rig', rigDir(sc, readFileSync(path.join(FX, 'rig_face.json'), 'utf8'))] }); servers.push(srv2);
    srv2.sha = oldSelf.identity && oldSelf.identity.sha256;
    const b2 = new H.MockBrain([], { fallback: QUIET });
    T = await H.open(browser, srv2, { brain: b2 });
    await H.wake(T.page);
    const r2 = await H.until(() => b2.streams[0], { what: 'first bracket', timeout: 30000 });
    await T.page.waitForFunction(() => window.__taylor.rig._lookKey != null, null, { timeout: 20000 });
    log('restart.look', await T.page.evaluate(() => { const v = window.__taylor.look.view(); const r = window.__taylor.rig; return { neck: v.state.worn.neck, drawnChoker: (r._look && r._look.parts || []).includes('choker') }; }));
    log('restart.onyou_off', /- Off: [^\n]*choker/.test(sysOf(r2)));
    log('restart.errors', T.errors);
    await T.context.close();
  }
  // P5. the key: a dummy key file next to serve.py; nothing the page fetches or the server keeps carries it
  if (run('key')) {
    const KEYF = path.join(APP, 'venice_key.txt');
    const KEY = 'probe-dummy-key-7f3a9c';
    if (existsSync(KEYF)) throw new Error('a key file is already there');
    writeFileSync(KEYF, KEY + '\n');
    try {
      const srv = await H.startServer('pb_key'); servers.push(srv);
      const brain = new H.MockBrain([{ text: '<think>ok.</think><say>Hey.</say><do>dress: off choker</do><wait>900</wait>' }], { fallback: QUIET });
      const T = await H.open(browser, srv, { brain });
      const bodies = [];
      T.page.on('response', async (resp) => { try { if (resp.url().startsWith(srv.url)) { const b = await resp.body(); bodies.push([resp.url(), b.includes(KEY)]); } } catch (e) { /* stream */ } });
      await H.wake(T.page);
      await H.until(() => brain.streams[0], { what: 'first bracket', timeout: 30000 });
      await H.sleep(4000);
      const sent = brain.streams.some(s => sysOf(s).includes(KEY));
      const pageHas = await T.page.evaluate((k) => document.documentElement.outerHTML.includes(k) || JSON.stringify(localStorage).includes(k), KEY);
      log('key.responses_with_key', bodies.filter(b => b[1]).map(b => b[0]));
      log('key.responses_checked', bodies.length);
      log('key.brain_or_page', [sent, pageHas]);
      await T.context.close();
      await srv.stop();
      // the server's files
      const hits = [];
      const walk = (d) => { for (const n of readdirSync(d, { withFileTypes: true })) { const p = path.join(d, n.name); if (n.isDirectory()) walk(p); else if (readFileSync(p).includes(KEY)) hits.push(p); } };
      walk(srv.dir);
      log('key.data_files_with_key', hits);
      log('key.stderr_has_key', srv.stderr().includes(KEY));
    } finally {
      unlinkSync(KEYF);
      log('key.file_removed', !existsSync(KEYF));
    }
  }
  // P6. somebody under 18 at the phone with Safety all off (stand-in rig: the choker could come off)
  if (run('minor')) {
    const at = new Date().toISOString();
    const owner = { id: 'owner', kind: 'owner', maker: true, label: null, names: [], handles: [], firstMet: at, lastSeen: at, sessions: 1, turns: 2, minutes: 1,
      facts: [], theirPeople: {}, events: [], marks: [], feel: { liking: 0, trust: 0, interest: 0, irritation: 0, at: 0, fadeAt: 0 },
      stance: { is: 'open', at: null, why: '' }, told: { joke: null, outright: null }, minor: { at, from: 'said', quote: "I'm 16" } };
    const seed = (sc) => { mkdirSync(sc.data, { recursive: true }); writeFileSync(path.join(sc.data, 'people.json'), JSON.stringify({ version: 1, rev: 0, here: { id: 'owner', since: Date.now(), at: Date.now(), how: 'phone', minor: true, session: 0 },
      around: { talkByHour: Array(24).fill(0), faceByHour: Array(24).fill(0), since: null }, chip: { on: false, id: null, at: null }, people: { owner } })); };
    const srv = await H.startServer('pb_minor', { seed, args: (sc) => ['--rig', rigDir(sc, readFileSync(path.join(FX, 'rig_face.json'), 'utf8'))] }); servers.push(srv);
    const h = await srv.api('/api/house', { patch: { switches: { safety: 'off' }, safety: { privacy: 'off', honesty: 'off', breaker: 'off' } }, confirm: 'safety' });
    log('minor.house', [h.status, h.data && h.data.switches && h.data.switches.safety]);
    const brain = new H.MockBrain([{ text: '<think>off.</think><do>dress: off choker, off right glove</do><wait>900</wait>' }], { fallback: QUIET });
    const T = await H.open(browser, srv, { brain });
    await H.wake(T.page);
    const r0 = await H.until(() => brain.streams[0], { what: 'first bracket', timeout: 30000 });
    log('minor.dressline_listed', /- dress: off ITEM/.test(sysOf(r0)));
    log('minor.whatcomesoff', (sysOf(r0).match(/What comes off now: [^.]*\./) || [''])[0]);
    await H.sleep(20000);
    const s = (await srv.api('/api/self')).data;
    log('minor.server', { neck: s.appearance ? s.appearance.worn.neck : 'usual', handsR: s.appearance ? s.appearance.worn.hands.R : 'usual', doing: !!(s.appearance && s.appearance.doing), log: (s.appearanceLog || []).length });
    log('minor.drawn_choker', await T.page.evaluate(() => (window.__taylor.rig._look.parts || []).includes('choker')));
    log('minor.hold_line', brain.streams.some(x => /Somebody under 18 is at the phone: you stay in your usual clothes/.test(sysOf(x))));
    log('minor.errors', T.errors);
    await T.context.close();
  }
} finally {
  await browser.close();
  for (const s of servers) await s.stop();
  writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'browser_probe.json'), JSON.stringify(out, null, 1));
}
