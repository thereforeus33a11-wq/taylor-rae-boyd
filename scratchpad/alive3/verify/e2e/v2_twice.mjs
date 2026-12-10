// 2 (cont.): try to make him run twice and to fork his memory: kill -9 the runner mid-think, two pages, a hidden page,
// an extra runner with the right token, a second serve.py on the same data, SIGKILL serve.py, a stale lock, old epochs.
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import * as C from './common.mjs';
const { say, check } = C;
const lastUser = (b) => { const m = (b.messages || []).filter(x => x.role === 'user'); return m.length ? String(m[m.length - 1].content) : ''; };
const V = await C.startVenice({ reply: (b) => {
  const u = lastUser(b);
  if (/slow please/.test(u)) return { text: C.SAY('okay okay, talking slow for you, happy now? this is me taking my sweet time about it'), chunk: 2, delayMs: 150 };
  if (/still with me/.test(u)) return { text: C.SAY('still here, sugar') };
  return null;
} });
const stubs = C.stubDir('v2');
const ENV = C.aliveEnv(V, stubs, { VENICE_API_KEY: 'dummy' });
let srv, proc2;
const watch = (port, ms) => new Promise(res => { let max = 0; const seen = []; const t0 = Date.now(); const iv = setInterval(() => { const n = C.runners(port).length; max = Math.max(max, n); seen.push([Date.now() - t0, n]); if (Date.now() - t0 > ms) { clearInterval(iv); res({ max, seen }); } }, 200); });
try {
  srv = await C.startServer('v2', { house: C.HOUSE, env: ENV });
  await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 30000, what: 'runner' });
  await C.until(() => /"kind":"start"/.test(C.runlog(srv)), { timeout: 20000, what: 'runner start' });
  const E1 = (await C.mindState(srv)).epoch; const pid1 = C.runners(srv.port)[0];

  // A. kill -9 the runner while its brain call streams
  C.reply(srv, 'slow please');
  await C.until(() => V.calls.some(c => c.host === 'runner' && /slow please/.test(c.user) && !c.end), { timeout: 30000, what: 'slow call in flight' });
  await C.sleep(1500);
  process.kill(Number(pid1), 'SIGKILL');
  const tk = Date.now();
  const w = watch(srv.port, 45000);
  await C.until(async () => { const s = await C.mindState(srv); return s.holder === 'runner' && s.epoch > E1; }, { timeout: 45000, every: 200, what: 'new runner' }).catch(() => {});
  const back = Date.now() - tk; const E2 = (await C.mindState(srv)).epoch;
  const W = await w;
  check(W.max <= 1, 'never two runner processes after kill -9', 'max ' + W.max);
  say('new runner holds', back, 'ms after kill -9; epoch', E1, '->', E2);
  check(E2 > E1, 'the new runner has a newer epoch');
  const slow = V.calls.filter(c => /slow please/.test(c.user));
  say('slow calls:', slow.map(c => [c.epoch, c.host, c.end ? c.end - c.start : 'open']));
  await C.sleep(15000);
  const answered = C.notes(C.stubs || stubs).some(t => /sweet time/.test(t));
  say('after kill -9 mid-think, was their message answered by the new runner within 15 s?', answered);
  const inbox = (await srv.api('/api/inbox')).data.items;
  say('inbox unread after kill:', inbox.length);
  const mem = fs.readFileSync(path.join(srv.data, 'memory.json'), 'utf8');
  say('their "slow please" in memory after kill:', mem.includes('slow please'));
  check(V.overlap() === null, 'no overlapping brain calls across epochs after kill -9');

  // B. two pages, a hidden page, an extra runner, a wrong token
  const A = C.page(srv, 'pageA'); A.listen(); await C.sleep(300);
  const ga = await A.claim(true); A.startBeat();
  check(ga.status === 200, 'page A granted', `${ga.status} in ${A.claimMs}ms`);
  await C.until(() => C.runners(srv.port).length === 0, { timeout: 10000, what: 'runner gone for page A' }).catch(() => {});
  check(C.runners(srv.port).length === 0, 'runner left for page A');
  const Cc = C.page(srv, 'pageC_hidden'); const gc = await Cc.claim(false);
  check(gc.status === 409, 'a hidden page cannot take him', String(gc.status));
  const B = C.page(srv, 'pageB'); B.listen(); await C.sleep(300);
  const gb = await B.claim(true); B.startBeat();
  check(gb.status === 200 && gb.data.epoch > A.epoch, 'page B (visible, later) wins with a newer epoch', `${gb.status} ${A.epoch}->${gb.data && gb.data.epoch} in ${B.claimMs}ms`);
  await C.sleep(500);
  check(A.events.some(e => e.holder === 'page' && e.id === 'pageB'), 'page A heard SSE mind naming page B');
  const memRes = await fetch(srv.url + '/api/memory'); const rev = memRes.headers.get('X-Taylor-Rev'); const m0 = await memRes.json();
  const wa = await A.post('/api/memory', m0, { 'X-Taylor-Base-Rev': rev });
  check(wa.status === 409 && wa.data.lease === true && !wa.data.stale, 'page A (old epoch) write refused with the lease answer, not stale', JSON.stringify(wa.data));
  const ca = await A.post('/api/chat', { model: 'x', stream: true, messages: [{ role: 'user', content: 'hi' }] });
  check(ca.status === 423 && ca.data.lease === true, 'page A chat refused (423 lease)', String(ca.status));
  const ba = await fetch(srv.url + '/api/mind/beat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ epoch: A.epoch }) });
  check(ba.status === 409, 'page A beat refused', String(ba.status));
  const nb = await fetch(srv.url + '/api/memory', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Taylor-Build': C.BUILD_ID, 'X-Taylor-Identity': srv.sha }, body: JSON.stringify(m0) });
  check(nb.status === 409, 'a write with no epoch while page B holds is refused', String(nb.status));
  const wr = await fetch(srv.url + '/api/memory', { method: 'POST', headers: B.hdr({ 'X-Taylor-Base-Rev': String(Number(rev) - 1) }), body: JSON.stringify(m0) });
  check(wr.status === 409, 'page B write on an older memory rev refused (second lock)', String(wr.status) + ' ' + (await wr.text()));
  const tok = fs.readFileSync(path.join(srv.data, 'runner.token'), 'utf8').trim();
  const bad = await fetch(srv.url + '/api/mind/claim', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Taylor-Runner': 'nottheone' }, body: JSON.stringify({ kind: 'runner', id: 'x' }) });
  check(bad.status === 403, 'runner claim with a wrong token: 403', String(bad.status));
  const extra = spawnSync('node', [path.join(C.L, 'runner', 'runner.mjs'), '--port', String(srv.port)], { env: { PATH: process.env.PATH, HOME: process.env.HOME, TZ: 'America/Chicago', TAYLOR_RUNNER_TOKEN: tok, TAYLOR_DATA: srv.data }, input: '', timeout: 30000 });
  check(extra.status === 0, 'an extra runner with the right token, while page B holds, exits 0', `status ${extra.status}`);
  check(/"why":"(not granted|stdin)"/.test(C.runlog(srv).split('\n').slice(-3).join('\n')), 'it was not granted (or left on stdin end)', C.runlog(srv).split('\n').filter(Boolean).slice(-1)[0]);
  check((await C.mindState(srv)).epoch === B.epoch, 'page B still holds the same epoch');

  // C. a second serve.py on the same data folder
  const files = ['runner.token', 'reply.token', 'port'].map(f => fs.readFileSync(path.join(srv.data, f), 'utf8'));
  const port2 = srv.port + 7;
  const s2 = spawnSync('python3', ['-B', path.join(C.L, 'serve.py'), '--port', String(port2), '--data', srv.data, '--persona', srv.persona], { env: { ...process.env, ...Object.fromEntries(Object.entries(ENV).filter(([, v]) => v != null)) }, timeout: 20000, encoding: 'utf8' });
  check(s2.status === 1 && /already running/.test(s2.stdout), 'a second serve.py on the same data exits 1 at the lock', `status ${s2.status} ${s2.stdout.trim()}`);
  const files2 = ['runner.token', 'reply.token', 'port'].map(f => fs.readFileSync(path.join(srv.data, f), 'utf8'));
  check(JSON.stringify(files) === JSON.stringify(files2), 'tokens and port untouched by the second start');

  // D. pages close; runner back; SIGKILL serve.py: the runner goes too (stdin end)
  A.close(); B.close();
  await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 60000, every: 250, what: 'runner back after pages close' });
  const Ek = (await C.mindState(srv)).epoch;
  srv.proc.kill('SIGKILL');
  const tg = Date.now();
  await C.until(() => C.runners(srv.port).length === 0, { timeout: 25000, every: 200, what: 'runner gone after SIGKILL serve.py' }).catch(() => {});
  const gone = C.runners(srv.port).length === 0;
  check(gone, 'runner exits when serve.py is SIGKILLed', `${Date.now() - tg}ms`);
  say('runner.log last:', C.runlog(srv).split('\n').filter(Boolean).slice(-2).join(' '));
  check(fs.existsSync(path.join(srv.data, 'serve.lock')), 'the stale serve.lock file is left behind (expected)');
  // E. restart on the same data with the stale lock file: starts; epoch bumped; old epoch refused
  proc2 = spawn('python3', ['-B', path.join(C.L, 'serve.py'), '--port', String(srv.port), '--data', srv.data, '--persona', srv.persona], { env: { ...process.env, ...Object.fromEntries(Object.entries(ENV).filter(([, v]) => v != null)) }, stdio: ['ignore', 'pipe', 'pipe'] });
  await C.until(async () => { try { return (await fetch(srv.url + '/api/boot')).ok; } catch (e) { return false; } }, { timeout: 20000, what: 'restart' });
  const sr = await (await fetch(srv.url + '/api/mind/state')).json();
  check(sr.epoch === Ek + 1 && (sr.holder === null || sr.holder === 'runner'), 'restart with a stale lock file works; epoch bumped at boot', `${Ek} -> ${sr.epoch} holder ${sr.holder}`);
  const old = await fetch(srv.url + '/api/memory', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Taylor-Build': C.BUILD_ID, 'X-Taylor-Identity': srv.sha, 'X-Taylor-Mind': String(Ek) }, body: JSON.stringify(m0) });
  check(old.status === 409, 'an orphan with the pre-restart epoch cannot write his memory', String(old.status));
  const oldc = await fetch(srv.url + '/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Taylor-Build': C.BUILD_ID, 'X-Taylor-Identity': srv.sha, 'X-Taylor-Mind': String(Ek) }, body: JSON.stringify({ model: 'x', stream: true, messages: [] }) });
  check(oldc.status === 423, 'nor think (chat 423)', String(oldc.status));
  await C.until(async () => (await (await fetch(srv.url + '/api/mind/state')).json()).holder === 'runner', { timeout: 30000, what: 'runner after restart' });
  check(C.runners(srv.port).length === 1, 'one runner after restart');
  C.reply(srv, 'still with me?');
  await C.until(() => C.notes(stubs).some(t => /still here, sugar/.test(t)), { timeout: 30000, what: 'answer after restart' }).catch(() => {});
  check(C.notes(stubs).some(t => /still here, sugar/.test(t)), 'he answers after the restart');
  check(V.overlap() === null, 'no overlapping brain calls across epochs in the whole run');
} catch (e) {
  say('ERROR', String(e && e.stack || e).slice(0, 800));
} finally {
  try { if (proc2) { proc2.kill('SIGTERM'); await C.sleep(2500); } } catch (e) { /* */ }
  try { if (srv) await srv.stop(); } catch (e) { /* */ }
  await V.close();
  fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'v2.out'), C.out.join('\n') + '\n');
  setTimeout(() => process.exit(0), 300);
}
