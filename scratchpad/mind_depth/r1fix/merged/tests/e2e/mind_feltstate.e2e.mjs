// (MIND1) how he feels lives with his life, through the runner and back: the runner hears them (a reply from his
// notification), it puts him out, and IN YOU on the runner's own brain call says so; it's on disk at once (memory.json);
// the runner killed outright (SIGKILL: no handoff, no goodbye) loses none of it; the page opens, takes his saved life
// in place (not its own stale one written back over it), and IN YOU on the page's brain call is the same feeling.
// The brain is tests/e2e/lib/venice.mjs behind serve.py's own proxy; the phone is the stub Termux:API set (tests/stubs/bin
// first on PATH, from tests/run.sh). No network, no key.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { startServer, launch, open, wake, until, sleep, chromium, LIVE, LIVE2, HOUSE } from './lib/harness.mjs';
import { startVenice, aliveEnv, SAY } from './lib/venice.mjs';

const skip = (!chromium && 'no playwright') || (!(process.env.PATH || '').includes('tests/stubs/bin') && 'the stub Termux:API set is not on PATH (tests/run.sh puts it there)');
let browser;
const servers = [], venices = [];
before(async () => { if (chromium && !skip) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); for (const v of venices) await v.close(); });

function stubDir(name) {
  const d = path.join(LIVE2, 'testdata', 'stubs-e2e', `${name}-${Date.now().toString(36)}-${process.pid}`);
  fs.mkdirSync(d, { recursive: true });
  return d;
}
const mindState = async (srv) => (await srv.api('/api/mind/state')).data;
const replyFromNotification = (srv, text) => spawnSync('sh', [path.join(LIVE, 'tools', 'taylor-reply.sh')],
  { input: `"${text.replace(/"/g, '\\"')}"\n`, env: { ...process.env, TAYLOR_DATA: srv.data }, timeout: 15000 });
function runners(port) {
  const out = [];
  for (const pid of fs.readdirSync('/proc').filter(x => /^\d+$/.test(x))) {
    try {
      const cmd = fs.readFileSync(`/proc/${pid}/cmdline`, 'utf8').split('\0');
      if (cmd.some(a => a.endsWith('runner/runner.mjs')) && cmd.includes('--port') && cmd[cmd.indexOf('--port') + 1] === String(port)) out.push(pid);
    } catch (e) { /* gone */ }
  }
  return out;
}
const savedLife = (srv) => { try { return JSON.parse(fs.readFileSync(path.join(srv.data, 'memory.json'), 'utf8')).life || null; } catch (e) { return null; } };
const PUT_OUT = /\[In you: [^\]\n]*put out \("tone it down"\)/;

test('the runner feels it, says so to its own brain, saves it at once; killed outright it loses nothing; the page takes it back and feels the same', { skip, timeout: 240000 }, async () => {
  const V = await startVenice({ reply: (b) => /tone it down/.test((b.messages || []).filter(m => m.role === 'user').at(-1)?.content || '')
    ? { text: SAY('fine. whatever.') } : null });
  venices.push(V);
  const stubs = stubDir('feltstate');
  const srv = await startServer('feltstate', { house: HOUSE, env: aliveEnv(V, stubs) }); servers.push(srv);
  await until(async () => (await mindState(srv)).holder === 'runner', { timeout: 20000, what: 'the runner to hold him' });
  const log = () => { try { return fs.readFileSync(path.join(srv.data, 'runner.log'), 'utf8'); } catch (e) { return ''; } };
  await until(() => /"kind":"start"/.test(log()), { timeout: 20000, what: 'the runner to start his life' });

  // 1. their reply orders him about: the runner's brain call carries IN YOU, right after the head
  const r = replyFromNotification(srv, 'ok tone it down a little');
  assert.equal(r.status, 0, String(r.stderr));
  await until(() => V.calls.some(c => c.stream && c.host === 'runner' && /tone it down/.test(c.user)), { timeout: 30000, what: 'the runner\'s brain call' });
  const rc = V.calls.find(c => c.stream && c.host === 'runner' && /tone it down/.test(c.user));
  assert.match(rc.user, PUT_OUT, rc.user);
  assert.equal(rc.user.split('\n').findIndex(l => l.startsWith('[In you:')), 1, 'right after the head');
  assert.ok(!rc.system.includes('[In you:'), 'never in the system message');

  // 2. on disk at once, with his life
  await until(() => { const l = savedLife(srv); return !!(l && l.fam && l.fam.sulk && l.fam.sulk.x > 0.25); }, { timeout: 15000, what: 'his feel in memory.json' });
  const disk = savedLife(srv);
  assert.equal(disk.fam.sulk.about, '"tone it down"');
  // never their words in history beyond what they said: IN YOU stays out of it
  const hist = JSON.parse(fs.readFileSync(path.join(srv.data, 'memory.json'), 'utf8')).history || [];
  assert.ok(!JSON.stringify(hist).includes('[In you:'));

  // 3. the runner killed outright: no save on the way out, no handoff
  for (const pid of runners(srv.port)) process.kill(Number(pid), 'SIGKILL');
  await until(() => runners(srv.port).length === 0 || savedLife(srv), { timeout: 10000, what: 'the runner gone' });
  await sleep(500);
  const afterKill = savedLife(srv);
  assert.ok(afterKill.fam.sulk.x > 0.25 && afterKill.fam.sulk.about === '"tone it down"', 'nothing of it lost');

  // 4. the page opens and takes his saved life in place
  const T = await open(browser, srv, { brain: null });
  await wake(T.page);
  await until(async () => (await mindState(srv)).holder === 'page', { timeout: 15000, what: 'the page to hold him' });
  const pg = await T.page.evaluate(() => {
    const t = window.__taylor;
    return { same: t.store.data.life === t.life.s, sulk: t.life.s.fam.sulk, line: t.mind._inYou(Date.now()) };
  });
  assert.ok(pg.same, 'the store saves the Life the page runs');
  assert.ok(pg.sulk.x > 0.25 && pg.sulk.about === '"tone it down"', JSON.stringify(pg.sulk));
  assert.match(pg.line, PUT_OUT);
  // the page's own save keeps it (not a stale life written back over it)
  await T.page.evaluate(() => window.__taylor.store.save(true));
  await sleep(1500);
  assert.ok(savedLife(srv).fam.sulk.x > 0.25);
  // and the page's next brain call carries it
  await T.page.evaluate(() => window.__taylor.mind.hear('you there?', 'type'));
  await until(() => V.calls.some(c => c.stream && c.host === 'page' && /you there\?/.test(c.user)), { timeout: 30000, what: 'the page\'s brain call' });
  const pc = V.calls.find(c => c.stream && c.host === 'page' && /you there\?/.test(c.user));
  assert.match(pc.user, PUT_OUT, pc.user);
  assert.deepEqual(T.errors, []);
  await T.context.close();
});
