// e2e harness: serve.py on a free port with scratch --data and --persona under LIVE2/testdata/e2e/ (never live/data),
// Chromium with a fake camera and mic at phone size, cloud speech mocked with a short WAV per phrase, the brain mocked.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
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

// a scratch home for one test: <LIVE2>/testdata/e2e/<run>/<name>/{data,persona}
export function scratch(name) {
  const dir = path.join(LIVE2, 'testdata', 'e2e', runId, name);
  mkdirSync(path.join(dir, 'data'), { recursive: true });
  mkdirSync(path.join(dir, 'persona'), { recursive: true });
  const persona = path.join(dir, 'persona', 'Taylor_ID.txt');
  if (!existsSync(persona)) copyFileSync(DOC_SRC, persona);
  return { dir, data: path.join(dir, 'data'), persona };
}

export async function startServer(name, { setup = true, grants = GRANTS, house = HOUSE, switches = null, before = null } = {}) {
  const sc = scratch(name);
  if (before) before(sc);
  const port = await freePort();
  const env = { ...process.env, PYTHONPYCACHEPREFIX: path.join(LIVE2, 'pycache') };
  delete env.VENICE_API_KEY;
  const proc = spawn('python3', ['-B', path.join(LIVE, 'serve.py'), '--port', String(port), '--data', sc.data, '--persona', sc.persona],
    { env, stdio: ['ignore', 'ignore', 'pipe'] });
  let err = '';
  proc.stderr.on('data', d => { err += d; if (err.length > 20000) err = err.slice(-10000); });
  const url = `http://127.0.0.1:${port}`;
  const api = async (p, body, method) => {
    const m = method || (body === undefined ? 'GET' : 'POST');
    const r = await fetch(url + p, m === 'GET' ? {} : { method: m, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const t = await r.text();
    let data = t; try { data = JSON.parse(t); } catch (e) { /* text */ }
    return { status: r.status, ok: r.ok, data, headers: r.headers };
  };
  for (let i = 0; i < 100; i++) {
    try { const r = await api('/api/boot'); if (r.ok) break; } catch (e) { /* not up yet */ }
    await sleep(100);
    if (i === 99) throw new Error('serve.py did not start: ' + err);
  }
  const srv = { ...sc, port, url, proc, api, stderr: () => err,
    stop: () => new Promise(res => { if (proc.exitCode !== null) return res(); proc.once('exit', res); proc.kill('SIGTERM'); setTimeout(res, 2000); }) };
  if (setup) {
    const boot = (await api('/api/boot')).data;
    const a = await api('/api/identity/accept', { sha256: boot.identity.current.sha256 });
    if (!a.ok) throw new Error('accept failed ' + JSON.stringify(a.data));
    const s = await api('/api/setup', { grants, house: { ...house, ...(switches ? { switches } : {}) }, manifest: {} });
    if (!s.ok) throw new Error('setup failed ' + JSON.stringify(s.data));
  }
  return srv;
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
export async function open(browser, srv, { brain = new MockBrain(), settings = {}, timezoneId, permissions = ['microphone', 'camera'],
  clock = null, speechPerChar = 0.055, routeSpeech = true } = {}) {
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
  return T;
}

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
