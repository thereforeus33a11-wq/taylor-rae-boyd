// verifier helpers: drive the real serve.py (alive3/live) with the stub Termux:API set and the pretend Venice
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync, execFileSync } from 'node:child_process';
export const L = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live';
const H = await import(L + '/tests/e2e/lib/harness.mjs');
const VM = await import(L + '/tests/e2e/lib/venice.mjs');
const SH = await import(L + '/runner/shims.mjs');
export const { startServer, until, sleep, LIVE, LIVE2, HOUSE, launch, open, wake, chromium, MockBrain } = H;
export const { startVenice, aliveEnv, SAY } = VM;
export const { FetchEventSource } = SH;
export const BUILD_ID = /export const BUILD_ID = '([^']+)';/.exec(fs.readFileSync(path.join(L, 'js', 'config.js'), 'utf8'))[1];
export const STUBBIN = path.join(L, 'tests', 'stubs', 'bin');
export function stubDir(name) {
  const d = path.join(LIVE2, 'testdata', 'vstubs', `${name}-${Date.now().toString(36)}-${process.pid}`);
  fs.mkdirSync(d, { recursive: true });
  return d;
}
export const calls = (dir) => { try { return fs.readFileSync(path.join(dir, 'calls.jsonl'), 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)); } catch (e) { return []; } };
export const notes = (dir, id = 'taylor-talk') => calls(dir).filter(c => c.cmd === 'termux-notification' && c.args.includes(id)).map(c => c.args[c.args.indexOf('--content') + 1]);
export const count = (dir, cmd) => calls(dir).filter(c => c.cmd === cmd).length;
export const mindState = async (srv) => (await srv.api('/api/mind/state')).data;
export const reply = (srv, text) => spawnSync('sh', [path.join(L, 'tools', 'taylor-reply.sh')],
  { input: `"${text.replace(/"/g, '\\"')}"\n`, env: { ...process.env, TAYLOR_DATA: srv.data }, timeout: 15000 });
export function runners(port) {
  const out = [];
  for (const pid of fs.readdirSync('/proc').filter(x => /^\d+$/.test(x))) {
    try {
      const cmd = fs.readFileSync(`/proc/${pid}/cmdline`, 'utf8').split('\0');
      if (cmd.some(a => a.endsWith('runner/runner.mjs')) && cmd[cmd.indexOf('--port') + 1] === String(port)) out.push(pid);
    } catch (e) { /* gone */ }
  }
  return out;
}
export const environOf = (pid) => { try { return fs.readFileSync(`/proc/${pid}/environ`, 'utf8').split('\0').filter(Boolean); } catch (e) { return null; } };
export const runlog = (srv) => { try { return fs.readFileSync(path.join(srv.data, 'runner.log'), 'utf8'); } catch (e) { return ''; } };
export const diaryOf = (srv) => { try { return fs.readFileSync(path.join(srv.data, 'diary.jsonl'), 'utf8').split('\n').filter(Boolean).map(l => { try { return JSON.parse(l); } catch (e) { return {}; } }); } catch (e) { return []; } };
// a page as the browser would be: its own epoch on every fenced write, the identity it runs, the build
export function page(srv, id) {
  const P = { id, epoch: null, es: null, events: [], beat: null };
  P.hdr = (extra = {}) => ({ 'Content-Type': 'application/json', 'X-Taylor-Build': BUILD_ID, 'X-Taylor-Identity': srv.sha,
    ...(P.epoch != null ? { 'X-Taylor-Mind': String(P.epoch) } : {}), 'X-Taylor-Host': 'page', ...extra });
  P.post = async (p, body, extra) => { const r = await fetch(srv.url + p, { method: 'POST', headers: P.hdr(extra), body: JSON.stringify(body) }); const t = await r.text(); let d = t; try { d = JSON.parse(t); } catch (e) { /* text */ } return { status: r.status, data: d, headers: r.headers }; };
  P.listen = () => { P.es = new FetchEventSource(srv.url + '/api/stream'); P.es.addEventListener('mind', (e) => { try { P.events.push(JSON.parse(e.data)); } catch (x) { /* */ } }); };
  P.claim = async (visible = true) => { const t0 = Date.now(); const r = await P.post('/api/mind/claim', { kind: 'page', id, visible }); if (r.status === 200) P.epoch = r.data.epoch; P.claimMs = Date.now() - t0; return r; };
  P.startBeat = () => { P.beat = setInterval(() => { fetch(srv.url + '/api/mind/beat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ epoch: P.epoch, visible: true }) }).catch(() => {}); }, 5000); };
  P.close = () => { if (P.beat) clearInterval(P.beat); P.beat = null; if (P.es) P.es.close(); };
  return P;
}
export const out = [];
export const say = (...a) => { const s = a.map(x => typeof x === 'string' ? x : JSON.stringify(x)).join(' '); out.push(s); console.log(s); };
export function check(ok, what, detail = '') { say(`${ok ? 'PASS' : 'FAIL'}  ${what}${detail ? '  -- ' + detail : ''}`); return ok; }
