// Runtime verifier: on the halt sheet before Accept, "Restore" puts her file back. What runs then in this build?
// API only on a copy of the unzipped-but-not-accepted install; plus forget('all') keeps data/set_aside on the
// post-accept put-back copy. Outbound blocked, no key.
import { spawn } from 'node:child_process';
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const PS = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/phone_swap';
const OUT = path.join(PS, 'verify_rt');
const HOME = path.join(PS, 'sim/restore_copy/taylor-live');
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const HER = 'e03b7d94dbb44bb8cd8855ea05c020f8e34badb6920f3f8619a42fb4d18b8114';
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
const env = { ...process.env, PYTHONPYCACHEPREFIX: path.join(OUT, 'pycache'),
  HTTPS_PROXY: 'http://127.0.0.1:9', https_proxy: 'http://127.0.0.1:9', HTTP_PROXY: 'http://127.0.0.1:9', http_proxy: 'http://127.0.0.1:9',
  NO_PROXY: '127.0.0.1,localhost', no_proxy: '127.0.0.1,localhost' };
delete env.VENICE_API_KEY;
async function start(root) {
  const port = 43000 + Math.floor(Math.random() * 1000);
  const proc = spawn('python3', ['-B', path.join(root, 'serve.py'), '--port', String(port)], { env, stdio: ['ignore', 'pipe', 'pipe'] });
  const url = `http://127.0.0.1:${port}`;
  const api = async (p, body, headers = {}) => {
    const r = await fetch(url + p, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json', ...headers }, body: JSON.stringify(body) });
    const t = await r.text(); let data = t; try { data = JSON.parse(t); } catch (e) { /* text */ }
    return { status: r.status, data };
  };
  for (let i = 0; i < 100; i++) { try { if ((await api('/api/boot')).status === 200) break; } catch (e) { /* not up */ } await sleep(100); }
  return { api, stop: () => new Promise(res => { proc.once('exit', res); proc.kill('SIGTERM'); setTimeout(res, 2000); }) };
}
let S = await start(HOME);
const b0 = (await S.api('/api/boot')).data;
console.log('before: status', b0.identity.status, 'pending', b0.pendingSetAside, 'saved', (b0.identity.saved || []).map(x => x.sha256.slice(0, 8)));
const r = await S.api('/api/identity/restore', { sha256: HER });
console.log('restore her (before accept):', r.status, JSON.stringify(r.data).slice(0, 120));
const b1 = (await S.api('/api/boot')).data;
console.log('after: status', b1.identity.status, 'recorded', b1.identity.recorded.sha256.slice(0, 8), 'pending', b1.pendingSetAside);
const doc = await fetch((await S.api('/api/boot')) && '', {}).catch(() => null);
const d = await S.api('/api/identity/doc');
console.log('/api/identity/doc now serves sha', sha(Buffer.from(String(d.data))).slice(0, 8), 'is her:', sha(Buffer.from(String(d.data))) === HER);
console.log('her records still in data/:', ['autobiography.jsonl', 'project.jsonl', 'memory.json'].map(f => f + '=' + existsSync(path.join(HOME, 'data', f))).join(' '));
console.log('his file now in persona/archive:', readdirSync(path.join(HOME, 'persona/archive')).join(', '));
await S.stop();

// forget('all') on the post-accept copy keeps data/set_aside byte-identical
const PB = path.join(PS, 'sim/home/taylor-live');
const before = {};
const walk = (dir) => { for (const n of readdirSync(dir, { withFileTypes: true })) { const p = path.join(dir, n.name); if (n.isDirectory()) walk(p); else before[p] = sha(readFileSync(p)); } };
walk(path.join(PB, 'data/set_aside'));
S = await start(PB);
const f = await S.api('/api/forget', { scope: 'all' });
console.log('forget all:', f.status);
let same = true;
for (const [p, h] of Object.entries(before)) if (!existsSync(p) || sha(readFileSync(p)) !== h) { same = false; console.log('CHANGED', p); }
const self = (await S.api('/api/self')).data;
console.log('set_aside byte-identical after forget all:', same, '; self.setAside kept:', Array.isArray(self.setAside) && self.setAside.length);
await S.stop();
