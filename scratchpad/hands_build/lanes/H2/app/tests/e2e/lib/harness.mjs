// e2e harness: serve.py on a free port with scratch --data and --persona under LIVE2/testdata/e2e/ (never live/data),
// Chromium with a fake camera and mic at phone size, cloud speech mocked with a short WAV per phrase, the brain mocked.
import { createRequire } from 'node:module';
import { spawn, spawnSync } from 'node:child_process';
import { mkdirSync, copyFileSync, existsSync, writeFileSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import net from 'node:net';
import crypto from 'node:crypto';

const require = createRequire(import.meta.url);
export const LIVE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
export const LIVE2 = process.env.TAYLOR_LIVE2 || '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2';
export const SHOTS = path.join(LIVE2, 'shots');
export const DOC_SRC = path.join(LIVE, 'persona', 'Taylor_ID.txt');
// the sha the page pins for him (config.js) and the earlier Taylor's era as it stood on a phone (D16 fixture)
export const HIS_SHA = readFileSync(path.join(LIVE, 'js', 'config.js'), 'utf8').match(/expectedSha256:\s*'([0-9a-f]{64})'/)[1];
export const HER_ERA = JSON.parse(readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), 'her_era.json'), 'utf8'));
// write the her-era records into a scratch data folder (before the server starts)
export function seedHerEra(sc) {
  for (const [rel, text] of Object.entries(HER_ERA.files)) {
    const p = path.join(sc.data, ...rel.split('/'));
    mkdirSync(path.dirname(p), { recursive: true });
    writeFileSync(p, text);
  }
}
export const FENCED = ['/api/chat', '/api/memory', '/api/self', '/api/autobiography', '/api/diary', '/api/events', '/api/people', '/api/appearance', '/api/glance'];
// (A1) one mind at a time: these also carry the lease's epoch (X-Taylor-Mind), as the page and the runner do. The tests'
// own calls act as the mind that holds him now (the epoch on record), or pass extra headers to act as another
export const LEASE_FENCED = [...FENCED, '/api/fetch', '/api/notify', '/api/inbox/ack', '/api/hand', '/api/speak-closed', '/api/phone/clip'];
// his hands' routes are fenced by prefix (serve.py and js/store.js carry the same three lists), matched by path segment
// (/api/stylex is not under /api/style); a prefixed path is stale-fenced and lease-fenced. Stop his screen and the
// owner's own routes work from any tab
export const FENCED_PREFIXES = ['/api/screen', '/api/style', '/api/addons', '/api/phoneset', '/api/meter'];
export const FENCE_EXEMPT = ['/api/screen/close', '/api/style/owner', '/api/addons/owner', '/api/phoneset/owner'];
const underPrefix = (p) => !FENCE_EXEMPT.includes(p) && FENCED_PREFIXES.some(x => p === x || p.startsWith(x + '/'));
export const isFenced = (p) => FENCED.includes(p) || underPrefix(p);
export const isLeaseFenced = (p) => LEASE_FENCED.includes(p) || underPrefix(p);
export const STUBS = path.join(LIVE, 'tests', 'stubs', 'bin');
// the build the page runs (js/config.js BUILD_ID): fenced POSTs carry it, as main.js does
const BUILD_ID = /export const BUILD_ID = '([^']+)';/.exec(readFileSync(path.join(LIVE, 'js', 'config.js'), 'utf8'))[1];
export const { MockBrain, sleep } = require('./mockbrain.js');
let chromium = null;
try { ({ chromium } = require('playwright')); } catch (e) { try { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); } catch (e2) { chromium = null; } }
export { chromium };
export const sha256 = (b) => crypto.createHash('sha256').update(b).digest('hex');

export function freePort() {
  return new Promise((res, rej) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); s.on('error', rej); });
}

let runId = `${Date.now().toString(36)}-${process.pid}`;
export const GRANTS = { camera: true, microphone: true, notifications: false };
export const HOUSE = { quietHours: { on: false, start: '23:00', end: '07:00' }, privacy: 'light', notifications: { enabled: false } };

// the owner's pairing (hands/pair.py): six words from hands/pairwords.txt. A code is used up by one pairing, so each
// pairing gets its own: the server's start takes TAYLOR_PAIR_CODE as the live code, and `serve.py --pair` with the
// knob writes the next one beside the running server (the way the owner runs it in Termux, with nothing printed)
const PAIR_WORDS = readFileSync(path.join(LIVE, 'hands', 'pairwords.txt'), 'utf8').split('\n').map(w => w.trim()).filter(Boolean);
export const pairCode = () => Array.from({ length: 6 }, () => PAIR_WORDS[crypto.randomInt(PAIR_WORDS.length)]).join(' ');

// a scratch home for one test: <LIVE2>/testdata/e2e/<run>/<name>/{data,persona}
export function scratch(name) {
  const dir = path.join(LIVE2, 'testdata', 'e2e', runId, name);
  mkdirSync(path.join(dir, 'data'), { recursive: true });
  mkdirSync(path.join(dir, 'persona'), { recursive: true });
  const persona = path.join(dir, 'persona', 'Taylor_ID.txt');
  if (!existsSync(persona)) copyFileSync(DOC_SRC, persona);
  return { dir, data: path.join(dir, 'data'), persona };
}

// the key a test's serve.py sees is the test's own, never the app folder's venice_key.txt (on the phone that file is
// the owner's real key, and a test that passes with no key must pass with one there too): serve.py reads
// TAYLOR_TEST_KEY_FILE in its place. NO_KEY is never written; dummyKey() writes a scratch key for the tests that need
// one (the runner won't start without a key: lib/venice.mjs aliveEnv)
export const NO_KEY = path.join(LIVE2, 'testdata', 'e2e', 'no_key', 'absent.txt');
export function dummyKey() {
  const p = path.join(LIVE2, 'testdata', 'e2e', 'dummy_key', 'key.txt');
  if (!existsSync(p)) { mkdirSync(path.dirname(p), { recursive: true }); writeFileSync(p, 'dummy-not-a-real-key-0000\n'); }
  return p;
}

// args: more serve.py options, or (sc) => options (e.g. ['--rig', folder] for another rig folder)
// env: more for serve.py's environment (a null value removes a name), e.g. the stubs on PATH or the runner turned on
// pair: true (default) pairs srv.api with the owner before setup (srv.cookie rides on every srv.api call; extra
// { Cookie: null } sends a call without it), and open() pairs each page; false leaves both unpaired
export async function startServer(name, { setup = true, grants = GRANTS, house = HOUSE, switches = null, before = null, seed = null, args = [], env: more = null, pair = true } = {}) {
  const sc = scratch(name);
  if (seed) seed(sc);
  if (before) before(sc);
  const port = await freePort();
  const env = { ...process.env, PYTHONPYCACHEPREFIX: path.join(LIVE2, 'pycache') };
  delete env.VENICE_API_KEY;
  if (existsSync(NO_KEY)) throw new Error('NO_KEY must not exist: ' + NO_KEY);
  env.TAYLOR_TEST_KEY_FILE = NO_KEY;
  // (A1) no runner unless a test asks for one (env: { TAYLOR_NO_RUNNER: null })
  env.TAYLOR_NO_RUNNER = '1';
  let liveCode = pairCode();
  env.TAYLOR_PAIR_CODE = liveCode;
  for (const [k, v] of Object.entries(more || {})) { if (v == null) delete env[k]; else env[k] = String(v); }
  const moreArgs = typeof args === 'function' ? args(sc) : args;
  const proc = spawn('python3', ['-B', path.join(LIVE, 'serve.py'), '--port', String(port), '--data', sc.data, '--persona', sc.persona, ...moreArgs],
    { env, stdio: ['ignore', 'ignore', 'pipe'] });
  let err = '';
  proc.stderr.on('data', d => { err += d; if (err.length > 20000) err = err.slice(-10000); });
  const url = `http://127.0.0.1:${port}`;
  // like the page: fenced POSTs carry the identity this "page" runs (srv.sha, set once he is accepted)
  const api = async (p, body, method, extra = null) => {
    const m = method || (body === undefined ? 'GET' : 'POST');
    const headers = { 'Content-Type': 'application/json' };
    if (srv && srv.cookie) headers.Cookie = srv.cookie;
    if (m === 'POST' && isLeaseFenced(p.split('?')[0])) {
      try {
        const st = await (await fetch(url + '/api/mind/state')).json();
        if (st && st.holder) headers['X-Taylor-Mind'] = String(st.epoch);
      } catch (e) { /* no lease route: nothing to add */ }
    }
    if (m === 'POST' && isFenced(p.split('?')[0])) {
      // a fresh page runs whatever identity is on record (srv.sha pins one, e.g. to act as a stale tab)
      let sha = srv && srv.sha;
      if (!sha) { try { sha = (((await (await fetch(url + '/api/boot')).json()).identity || {}).recorded || {}).sha256; } catch (e) { sha = null; } }
      if (sha) headers['X-Taylor-Identity'] = sha;
      headers['X-Taylor-Build'] = (srv && srv.build) || BUILD_ID;
    }
    for (const [k, v] of Object.entries(extra || {})) { if (v == null) delete headers[k]; else headers[k] = String(v); }
    const r = await fetch(url + p, m === 'GET' ? { headers: headers.Cookie ? { Cookie: headers.Cookie } : {} } : { method: m, headers, body: JSON.stringify(body) });
    const t = await r.text();
    let data = t; try { data = JSON.parse(t); } catch (e) { /* text */ }
    return { status: r.status, ok: r.ok, data, headers: r.headers };
  };
  let srv = null;
  for (let i = 0; i < 100; i++) {
    try { const r = await api('/api/boot'); if (r.ok) break; } catch (e) { /* not up yet */ }
    await sleep(100);
    if (i === 99) throw new Error('serve.py did not start: ' + err);
  }
  // the next live code: the one the server started with, then one `serve.py --pair` writes for each further pairing
  const nextCode = () => {
    if (liveCode) { const c = liveCode; liveCode = null; return c; }
    const c = pairCode();
    const r = spawnSync('python3', ['-B', path.join(LIVE, 'serve.py'), '--pair', '--data', sc.data],
      { env: { ...env, TAYLOR_PAIR_CODE: c }, encoding: 'utf8', timeout: 20000 });
    if (r.status !== 0) throw new Error('serve.py --pair failed: ' + (r.stdout || '') + (r.stderr || ''));
    return c;
  };
  srv = { ...sc, port, url, proc, api, stderr: () => err, sha: null, cookie: null, pairs: pair, nextCode,
    stop: () => new Promise(res => { if (proc.exitCode !== null) return res(); proc.once('exit', res); proc.kill('SIGTERM'); setTimeout(res, 2000); }) };
  // the owner's pairing for srv.api (node's fetch keeps no cookies: srv.cookie is sent by hand)
  srv.pairApi = async () => {
    const r = await fetch(url + '/api/pair', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code: nextCode() }) });
    const set = r.headers.get('set-cookie') || '';
    const m = /taylor_owner=([0-9a-f]{64})/.exec(set);
    if (r.status !== 200 || !m) throw new Error('pairing failed: ' + r.status + ' ' + (await r.text()));
    srv.cookie = 'taylor_owner=' + m[1];
    return srv.cookie;
  };
  // the owner's pairing for a page: the page posts the six words itself (the cookie lands in its own context)
  srv.pair = async (page) => {
    const code = nextCode();
    const st = await page.evaluate(async (c) => (await fetch('/api/pair', { method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code: c }) })).status, code);
    if (st !== 200) throw new Error('page pairing failed: ' + st);
  };
  // (H2) the owner's pairing the way the owner does it: Settings, His hands, Pair this page, the six words typed in. For
  // the tests of the pairing screen itself; everything else pairs through the API (srv.pair, srv.pairApi). The page must
  // be awake (Settings opens from the HUD) and not paired yet
  srv.pairUi = async (page) => {
    if (await page.isHidden('#settings')) await page.click('#menu');
    await page.waitForSelector('#his-pair:not([hidden])', { timeout: 10000 });
    await page.fill('#hisPairCode', nextCode());
    await page.click('#hisPairGo');
    await page.waitForSelector('#his-pair[hidden]', { state: 'attached', timeout: 10000 });
    const st = await page.evaluate(async () => (await (await fetch('/api/pair', { credentials: 'same-origin' })).json()).paired);
    if (st !== true) throw new Error('page pairing through Settings failed');
  };
  if (pair) await srv.pairApi();
  if (setup) {
    const boot = (await api('/api/boot')).data;
    const a = await api('/api/identity/accept', { sha256: boot.identity.current.sha256 });
    if (!a.ok) throw new Error('accept failed ' + JSON.stringify(a.data));
    srv.sha = a.data.identity.recorded.sha256;
    const s = await api('/api/setup', { grants, house: { ...house, ...(switches ? { switches } : {}) }, manifest: {} });
    if (!s.ok) throw new Error('setup failed ' + JSON.stringify(s.data));
  }
  return srv;
}

// a zone where the real clock reads mid-afternoon now (14:00 to 14:59): for a page that must run on the real clock (the
// server stamps what it does) but must not meet a house's quiet hours (23:00 to 07:00 by default) whenever the suite runs
export function afternoonZone(now = Date.now()) {
  const off = ((14 - new Date(now).getUTCHours() + 36) % 24) - 12;   // -12 to +11 hours from UTC
  return off === 0 ? 'Etc/UTC' : off > 0 ? `Etc/GMT-${off}` : `Etc/GMT+${-off}`;
}

// a tiny silent-ish WAV so cloud speech plays for a believable time (about 55 ms a character)
export function wav(seconds, rate = 16000) {
  const n = Math.max(1, Math.round(seconds * rate));
  const b = Buffer.alloc(44 + n * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + n * 2, 4); b.write('WAVE', 8); b.write('fmt ', 12);
  b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(rate, 24); b.writeUInt32LE(rate * 2, 28);
  b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) b.writeInt16LE(Math.round(Math.sin(i / rate * 2 * Math.PI * 180) * 2500), 44 + i * 2);
  return b;
}

export function silentMic() {
  const p = path.join(LIVE2, 'testdata', 'e2e', 'silence.wav');
  if (!existsSync(p)) { mkdirSync(path.dirname(p), { recursive: true }); writeFileSync(p, wav(4, 16000).fill(0, 44)); }
  return p;
}

export async function launch() {
  if (!chromium) throw new Error('no playwright');
  return chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
    `--use-file-for-fake-audio-capture=${silentMic()}%noloop`, '--autoplay-policy=no-user-gesture-required',
    '--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
}

// open the app: phone size, cloud speech mocked, the brain mocked, every request recorded
// pair: the page is the owner's paired page (the default when the server was started paired), so the owner's moves away
// from safe from Settings go through
export async function open(browser, srv, { brain = new MockBrain(), settings = {}, timezoneId, permissions = ['microphone', 'camera'],
  clock = null, speechPerChar = 0.055, routeSpeech = true, pair = srv.pairs !== false } = {}) {
  const context = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: 1, permissions,
    ...(timezoneId ? { timezoneId } : {}) });
  await context.addInitScript((s) => { try { localStorage.setItem('taylor.settings', JSON.stringify(s)); } catch (e) { /* fine */ } },
    { engine: 'cloud', ears: 'cloud', captions: true, ...settings });
  const page = await context.newPage();
  const T = { page, context, brain, requests: [], errors: [], consoleErrors: [], speech: [] };
  context.on('request', r => T.requests.push({ at: Date.now(), url: r.url(), method: r.method() }));   // the page and its workers
  page.on('pageerror', e => T.errors.push(String(e && e.stack || e)));
  page.on('console', m => { if (m.type() === 'error') T.consoleErrors.push(m.text()); });
  if (clock) await page.clock.install(clock);
  if (routeSpeech) {
    await page.route('**/api/speech', async (route) => {
      let b = {}; try { b = JSON.parse(route.request().postData() || '{}'); } catch (e) { /* fine */ }
      const text = String(b.input || b.text || '');
      T.speech.push({ at: Date.now(), text });
      route.fulfill({ status: 200, contentType: 'audio/wav', body: wav(Math.min(8, Math.max(0.4, text.length * speechPerChar))) });
    });
  }
  if (brain) await brain.attach(page);   // null: the real brain (live smoke only)
  await page.goto(srv.url + '/');
  if (pair) await srv.pair(page);
  return T;
}

// (H2) pair a page through Settings, His hands, Pair this page (see srv.pairUi)
export const pairUi = (srv, page) => srv.pairUi(page);

export async function wake(page, { timeout = 90000 } = {}) {
  await page.click('#wake');
  await page.waitForFunction(() => window.__taylor && window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout });
}

export const shot = (page, name) => page.screenshot({ path: path.join(SHOTS, name + '.png') });

// wait until fn() is truthy (polling in node)
export async function until(fn, { timeout = 10000, every = 25, what = 'condition' } = {}) {
  const t0 = Date.now();
  for (;;) {
    const v = await fn();
    if (v) return v;
    if (Date.now() - t0 > timeout) throw new Error('timed out waiting for ' + what);
    await sleep(every);
  }
}

export function diary(srv) {
  const p = path.join(srv.data, 'diary.jsonl');
  if (!existsSync(p)) return [];
  return readFileSync(p, 'utf8').split('\n').filter(Boolean).map(l => { try { return JSON.parse(l); } catch (e) { return null; } }).filter(Boolean);
}
