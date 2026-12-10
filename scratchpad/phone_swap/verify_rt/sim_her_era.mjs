// Runtime verifier, phase 1: run the OLD (her) app from the backup on a simulated phone install, set her identity up,
// and let her old code write a real era of records (mocked brain; outbound network blocked; no key).
import { spawn } from 'node:child_process';
import { readdirSync, statSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const PS = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/phone_swap';
const HOME = path.join(PS, 'sim/home/taylor-live');
const OUT = path.join(PS, 'verify_rt');
const H = await import(path.join(HOME, 'tests/e2e/lib/harness.mjs'));   // the OLD harness (open, MockBrain, wake)
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

const env = { ...process.env, PYTHONPYCACHEPREFIX: path.join(OUT, 'pycache'),
  HTTPS_PROXY: 'http://127.0.0.1:9', https_proxy: 'http://127.0.0.1:9', HTTP_PROXY: 'http://127.0.0.1:9', http_proxy: 'http://127.0.0.1:9',
  NO_PROXY: '127.0.0.1,localhost', no_proxy: '127.0.0.1,localhost' };
delete env.VENICE_API_KEY;
const port = await H.freePort();
const proc = spawn('python3', ['-B', path.join(HOME, 'serve.py'), '--port', String(port)], { env, stdio: ['ignore', 'pipe', 'pipe'] });
let err = ''; proc.stderr.on('data', d => { err += d; }); proc.stdout.on('data', d => { err += d; });
const url = `http://127.0.0.1:${port}`;
const api = async (p, body) => {
  const r = await fetch(url + p, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const t = await r.text(); let data = t; try { data = JSON.parse(t); } catch (e) { /* text */ }
  return { status: r.status, data };
};
for (let i = 0; i < 100; i++) { try { if ((await api('/api/boot')).status === 200) break; } catch (e) { /* not up */ } await sleep(100); }
const boot = (await api('/api/boot')).data;
console.log('old boot status', boot.identity.status, boot.identity.current && boot.identity.current.sha256);
const acc = await api('/api/identity/accept', { sha256: boot.identity.current.sha256 });
console.log('old accept', acc.status);
const st = await api('/api/setup', { grants: { camera: true, microphone: true, notifications: false },
  house: { quietHours: { on: false, start: '23:00', end: '07:00' }, privacy: 'light', notifications: { enabled: false } }, manifest: {} });
console.log('old setup', st.status, JSON.stringify(st.data).slice(0, 200));

const brain = new H.MockBrain([
  { match: (b, c) => /for the first time/.test(c.user),
    text: '<feel>happy 0.5</feel><think>new phone, new porch. OLDSIM-THINK1</think><say>Well hey there, sugar. OLDSIM-FIRST</say>'
      + '<do>notebook: porch light is out again OLDSIM-NOTE</do><do>me: like: pecan pie OLDSIM-PREF</do><wait>400</wait>' },
  { match: (b, c) => /Sam/.test(c.user),
    text: '<feel>happy 0.6</feel><think>a night-shift one. OLDSIM-THINK2</think><say>Nights at the hospital, huh. OLDSIM-HIST</say>'
      + '<do>remember: their name is Sam</do><do>remember: works nights at the hospital</do><do>remember: Mia - their sister</do>'
      + '<do>remember: likes it when I call them sugar OLDSIM-MIDFACT</do><do>remember: I\'m saving for a porch swing OLDSIM-IFACT</do>'
      + '<do>remember: Mia - loves my pecan pie OLDSIM-PEOPLEFACT</do><do>gossip: Mia | painted the porch pink OLDSIM-GOSSIP</do>'
      + '<do>log: Met Sam tonight on the porch. OLDSIM-LOG</do><do>manual: Be sweet first, sass second. OLDSIM-MANUAL</do>'
      + '<do>project: question: why do fireflies quit at ten OLDSIM-PROJ</do><wait>400</wait>' },
], { fallback: '<feel>neutral 0.3</feel><think>quiet. OLDSIM-THINKX</think><wait>400</wait>' });

const browser = await H.launch();
const T = await H.open(browser, { url }, { brain });
await H.wake(T.page);
await H.until(() => T.speech.some(s => /OLDSIM-FIRST/.test(s.text)), { timeout: 30000, what: 'her first words' });
await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 30000 });
await T.page.fill('#text', "hey, I'm Sam. I work nights at the hospital.");
await T.page.press('#text', 'Enter');
await H.until(() => T.speech.some(s => /OLDSIM-HIST/.test(s.text)), { timeout: 30000, what: 'her reply' });
await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 30000 });
await sleep(3500);   // memory save debounce (2 s) and the record writes
// her era events the old page posts on its own, plus one milestone through the old API (as her page would)
const ev = await api('/api/events', { events: [{ kind: 'milestone', type: 'touch.poke', text: 'OLDSIM-EVENT a milestone of hers', at: Date.now() }] });
console.log('old events post', ev.status, JSON.stringify(ev.data));
await T.context.close();
await browser.close();
proc.kill('SIGTERM');
await sleep(800);
console.log('page errors', JSON.stringify(T.errors));
console.log('brain streams', brain.streams.length);

function walk(dir, base = dir, out = {}) {
  for (const n of readdirSync(dir)) {
    const p = path.join(dir, n);
    if (statSync(p).isDirectory()) walk(p, base, out);
    else { const b = readFileSync(p); out[path.relative(base, p)] = { sha256: crypto.createHash('sha256').update(b).digest('hex'), bytes: b.length }; }
  }
  return out;
}
const inv = walk(path.join(HOME, 'data'));
writeFileSync(path.join(OUT, 'inventory_her_era.json'), JSON.stringify(inv, null, 1));
console.log(JSON.stringify(inv, null, 1));
if (err.trim()) console.log('server stderr tail:\n' + err.slice(-1500));
