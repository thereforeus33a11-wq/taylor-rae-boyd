// 2 (cont.): an extra runner started by hand with the right token (stdin kept open), while the runner holds and while a
// page holds; and a house whose identity is accepted but whose first setup isn't done (does the supervisor churn?).
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import * as C from './common.mjs';
const { say, check } = C;
const V = await C.startVenice();
const stubs = C.stubDir('v2b');
const ENV = C.aliveEnv(V, stubs, { VENICE_API_KEY: 'dummy' });
const servers = [];
function extraRunner(srv) {
  const tok = fs.readFileSync(path.join(srv.data, 'runner.token'), 'utf8').trim();
  return new Promise(res => {
    const p = spawn('node', [path.join(C.L, 'runner', 'runner.mjs'), '--port', String(srv.port)], { env: { PATH: process.env.PATH, HOME: process.env.HOME, TZ: 'America/Chicago', TAYLOR_RUNNER_TOKEN: tok, TAYLOR_DATA: srv.data }, stdio: ['pipe', 'ignore', 'pipe'] });
    const t = setTimeout(() => { p.kill('SIGKILL'); res({ code: 'timeout' }); }, 30000);
    p.on('exit', (code) => { clearTimeout(t); res({ code }); });
  });
}
try {
  const srv = await C.startServer('v2b', { house: C.HOUSE, env: ENV }); servers.push(srv);
  await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 30000, what: 'runner' });
  const e0 = (await C.mindState(srv)).epoch;
  const r1 = await extraRunner(srv);
  const why1 = C.runlog(srv).split('\n').filter(Boolean).slice(-1)[0];
  check(r1.code === 0 && /not granted/.test(why1), 'a second runner (right token) while the runner holds: refused, exits 0', `${r1.code} ${why1}`);
  check((await C.mindState(srv)).epoch === e0 && C.runners(srv.port).length === 1, 'the first runner keeps the same epoch; one runner process');
  const P = C.page(srv, 'pg'); await P.claim(true); P.startBeat();
  const r2 = await extraRunner(srv);
  const why2 = C.runlog(srv).split('\n').filter(Boolean).slice(-1)[0];
  check(r2.code === 0 && /not granted/.test(why2), 'a runner while a page holds: refused, exits 0', `${r2.code} ${why2}`);
  P.close();

  // identity accepted, first setup not done
  const s2 = await C.startServer('v2b2', { setup: false, house: C.HOUSE, env: ENV }); servers.push(s2);
  const boot = (await s2.api('/api/boot')).data;
  const a = await s2.api('/api/identity/accept', { sha256: boot.identity.current.sha256 });
  say('accept:', a.status, 'setupDone:', (await s2.api('/api/boot')).data.setupDone);
  await C.sleep(15000);
  const starts = C.diaryOf(s2).filter(d => d.kind === 'runner' && d.what === 'start').length;
  const logExits = (C.runlog(s2).match(/"kind":"exit"/g) || []).length;
  say('identity accepted, setup not done: runner starts in 15 s =', starts, 'exits =', logExits, '(supervise every 0.3 s here; 5 s on the phone)');
  check(starts <= 1, 'no runner churn before the first setup is done', `${starts} starts in 15 s`);
} catch (e) {
  say('ERROR', String(e && e.stack || e).slice(0, 800));
} finally {
  for (const s of servers) { try { await s.stop(); } catch (e) { /* */ } }
  await V.close();
  fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'v2b.out'), C.out.join('\n') + '\n');
  setTimeout(() => process.exit(0), 300);
}
