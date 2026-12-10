// One mind at a time (A1; review M3, M7): serve.py with his closed life on starts the runner, the runner holds him and
// answers a reply as a notification, the page opens and takes him back within 3 s with what the runner said in his
// history, the page hidden 20 s saves before it lets go and the runner carries on, a quick hide and show or a pagehide
// never lets go, brain calls from two epochs never overlap, a thawed old tab's write gets the lease answer and it stops
// quietly until it is visible again, and killing serve.py leaves no runner behind.
// The brain is tests/e2e/lib/venice.mjs behind serve.py's own proxy (TAYLOR_TEST_VENICE_URL); the phone is the stub
// Termux:API set (tests/stubs/bin first on PATH, from tests/run.sh).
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

export function stubDir(name) {
  const d = path.join(LIVE2, 'testdata', 'stubs-e2e', `${name}-${Date.now().toString(36)}-${process.pid}`);
  fs.mkdirSync(d, { recursive: true });
  return d;
}
const calls = (dir) => { try { return fs.readFileSync(path.join(dir, 'calls.jsonl'), 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)); } catch (e) { return []; } };
const talk = (dir) => calls(dir).filter(c => c.cmd === 'termux-notification' && c.args.includes('taylor-talk')).map(c => c.args[c.args.indexOf('--content') + 1]);
const mindState = async (srv) => (await srv.api('/api/mind/state')).data;
// their answer from his notification, as Termux hands it over: the typed text in quotes on the script's stdin
const replyFromNotification = (srv, text) => spawnSync('sh', [path.join(LIVE, 'tools', 'taylor-reply.sh')],
  { input: `"${text.replace(/"/g, '\\"')}"\n`, env: { ...process.env, TAYLOR_DATA: srv.data }, timeout: 15000 });
// the runner processes this serve.py started (by its --port), from /proc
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
// the page's tab hidden or shown, as Chrome tells it when they switch apps
const setVisible = (page, v) => page.evaluate((v) => {
  Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => v });
  Object.defineProperty(document, 'hidden', { configurable: true, get: () => v === 'hidden' });
  document.dispatchEvent(new Event('visibilitychange'));
}, v);
function netLog(context) {
  const N = [];
  context.on('request', r => N.push({ ev: 'req', at: Date.now(), url: new URL(r.url()).pathname, method: r.method() }));
  context.on('requestfinished', r => N.push({ ev: 'done', at: Date.now(), url: new URL(r.url()).pathname, method: r.method() }));
  context.on('response', r => N.push({ ev: 'res', at: Date.now(), url: new URL(r.url()).pathname, method: r.request().method(), status: r.status() }));
  return N;
}

test('the runner holds him and answers their reply; the page takes him back, hides, lets go after a save, and the runner carries on', { skip, timeout: 240000 }, async () => {
  const V = await startVenice({ reply: (b) => /you up/.test(JSON.stringify(b.messages || [])) && /you up/.test(b.messages.filter(m => m.role === 'user').at(-1).content)
    ? { text: SAY('yeah, up. the rain woke me') } : null });
  venices.push(V);
  const stubs = stubDir('handoff');
  const srv = await startServer('handoff', { house: HOUSE, env: aliveEnv(V, stubs) }); servers.push(srv);

  // 1. nobody's page is open: the runner claims him
  await until(async () => (await mindState(srv)).holder === 'runner', { timeout: 20000, what: 'the runner to hold him' });
  const runnerEpoch = (await mindState(srv)).epoch;
  assert.equal(runners(srv.port).length, 1);
  const log = () => { try { return fs.readFileSync(path.join(srv.data, 'runner.log'), 'utf8'); } catch (e) { return ''; } };
  await until(() => /"kind":"start"/.test(log()), { timeout: 20000, what: 'the runner to start his life' });

  // 2. their answer from his notification reaches the runner's mind; his answer goes out as a notification
  const r = replyFromNotification(srv, 'you up?');
  assert.equal(r.status, 0, String(r.stderr));
  await until(() => talk(stubs).some(t => /the rain woke me/.test(t)), { timeout: 30000, what: 'his answer as a notification' });
  const answered = V.streams().find(c => /you up/.test(c.user));
  assert.ok(answered, 'the reply reached the runner\'s brain call');
  assert.equal(answered.host, 'runner');
  assert.equal(answered.epoch, String(runnerEpoch));
  assert.equal(answered.auth, 'bearer');

  // 3. the page opens: a visible page takes him back; the runner lets go (it saves, hands off, releases) in 3 s or less
  const T = await open(browser, srv, { brain: null });
  const N = netLog(T.context);
  await wake(T.page);
  const claimReq = N.find(x => x.ev === 'req' && x.url === '/api/mind/claim');
  const claimDone = N.find(x => x.ev === 'done' && x.url === '/api/mind/claim');
  assert.ok(claimReq && claimDone);
  assert.ok(claimDone.at - claimReq.at <= 3500, `the runner let go in ${claimDone.at - claimReq.at} ms`);
  const st1 = await mindState(srv);
  assert.equal(st1.holder, 'page');
  assert.ok(st1.epoch > runnerEpoch);
  await until(() => runners(srv.port).length === 0, { timeout: 5000, what: 'the runner to exit' });
  assert.match(log(), /"why":"page"/);
  // what the runner said is in the page's history
  const hist = await T.page.evaluate(() => JSON.stringify(window.__taylor.store.data.history || []));
  assert.match(hist, /the rain woke me/);

  // 4. hidden and shown again within 20 s: never lets go
  const n0 = N.length;
  await setVisible(T.page, 'hidden');
  await sleep(4000);
  await setVisible(T.page, 'visible');
  await sleep(1500);
  assert.ok(!N.slice(n0).some(x => x.url === '/api/mind/release'), 'a quick hide and show never lets him go');
  assert.equal((await mindState(srv)).epoch, st1.epoch);

  // 5. pagehide (the tab going away) saves and flushes, and never sends a release (M7)
  const n1 = N.length;
  await T.page.evaluate(() => window.dispatchEvent(new PageTransitionEvent('pagehide', { persisted: true })));
  await sleep(1500);
  assert.ok(N.slice(n1).some(x => x.ev === 'req' && x.url === '/api/memory' && x.method === 'POST'), 'pagehide saves');
  assert.ok(!N.slice(n1).some(x => x.url === '/api/mind/release'), 'pagehide never lets him go');
  assert.equal((await mindState(srv)).holder, 'page');

  // 6. hidden 20 s: stop, save (its answer first), flush, hand off, then release; the runner carries on
  const n2 = N.length;
  const hidAt = Date.now();
  await setVisible(T.page, 'hidden');
  await until(() => N.slice(n2).some(x => x.ev === 'req' && x.url === '/api/mind/release'), { timeout: 30000, what: 'the page to let go' });
  const tail = N.slice(n2);
  const rel = tail.find(x => x.ev === 'req' && x.url === '/api/mind/release');
  assert.ok(rel.at - hidAt >= 19500, `let go after ${rel.at - hidAt} ms hidden`);
  const saves = tail.filter(x => x.ev === 'req' && x.url === '/api/memory' && x.method === 'POST' && x.at > hidAt + 15000 && x.at <= rel.at);
  assert.ok(saves.length >= 1, 'a save right before the release');
  const saveDone = tail.find(x => x.ev === 'done' && x.url === '/api/memory' && x.at >= saves[saves.length - 1].at);
  assert.ok(saveDone && saveDone.at <= rel.at, 'the release starts only after the save\'s answer');
  await until(async () => (await mindState(srv)).holder === 'runner', { timeout: 15000, what: 'the runner to carry on' });
  const st2 = await mindState(srv);
  assert.ok(st2.epoch > st1.epoch);

  // 7. shown again: the page takes him back from the runner; no halt, no "his identity file changed"
  await setVisible(T.page, 'visible');
  await until(async () => (await mindState(srv)).holder === 'page', { timeout: 10000, what: 'the page to take him back' });
  await until(() => runners(srv.port).length === 0, { timeout: 5000, what: 'the runner to exit again' });
  await sleep(1500);
  assert.equal(await T.page.isHidden('#halt'), true);
  assert.ok(!/identity file changed/i.test(await T.page.evaluate(() => document.body.innerText)), 'nothing on screen says his identity file changed');
  assert.deepEqual(T.errors, []);

  // 8. brain calls from two epochs never overlap in time (the page's own calls went through serve.py too)
  assert.ok(V.calls.some(c => c.host === 'page') && V.calls.some(c => c.host === 'runner'));
  const ov = V.overlap();
  assert.equal(ov, null, ov ? `epoch ${ov[0].epoch} ${ov[0].start}-${ov[0].end} overlaps epoch ${ov[1].epoch} ${ov[1].start}-${ov[1].end}` : '');
  // their words and his never reach the runner's own log
  assert.ok(!/rain woke|you up/.test(log()));

  // 9. (M3) serve.py killed outright: the runner sees its stdin end and is gone within 20 s
  const st3 = await mindState(srv);
  await T.context.close();
  await srv.api('/api/mind/release', { epoch: st3.epoch, handoff: null });
  await until(() => runners(srv.port).length === 1, { timeout: 15000, what: 'the runner to start once more' });
  srv.proc.kill('SIGKILL');
  await until(() => runners(srv.port).length === 0, { timeout: 20000, what: 'no runner left after serve.py was killed' });
});

test('a thawed old tab: its write gets the lease answer, it stops quietly (no halt, no reload), and takes him back when visible', { skip, timeout: 120000 }, async () => {
  const V = await startVenice();
  venices.push(V);
  const stubs = stubDir('thaw');
  // his closed life off: no runner, two pages only
  const srv = await startServer('thaw', { house: { ...HOUSE, closed: { life: 'off' } }, env: aliveEnv(V, stubs, { TAYLOR_NO_RUNNER: '1' }) }); servers.push(srv);
  const T = await open(browser, srv, { brain: null });
  const N = netLog(T.context);
  await wake(T.page);
  const e1 = (await mindState(srv)).epoch;
  assert.equal((await mindState(srv)).holder, 'page');
  await T.page.evaluate(() => { window.__mark = 'still the same page'; });
  await setVisible(T.page, 'hidden');
  // the tab freezes (its script stops dead, as Android does to a background tab)
  const cdp = await T.context.newCDPSession(T.page);
  await cdp.send('Debugger.enable');
  const paused = new Promise(r => cdp.once('Debugger.paused', r));
  await cdp.send('Debugger.pause');
  await paused;
  // meanwhile another tab takes him (the frozen one can't answer; the house grants after 3 s)
  const g = await srv.api('/api/mind/claim', { kind: 'page', id: 'tab_b', visible: true });
  assert.equal(g.status, 200);
  const e2 = g.data.epoch;
  assert.ok(e2 > e1);
  const beatB = setInterval(() => { srv.api('/api/mind/beat', { epoch: e2, visible: true }).catch(() => {}); }, 2000);
  try {
    // thawed: its next write (or beat) carries the old epoch and gets the lease answer
    const n0 = N.length;
    await cdp.send('Debugger.resume');
    await cdp.send('Debugger.disable');
    await T.page.evaluate(() => window.__taylor.store.save(true)).catch(() => {});
    await until(() => N.slice(n0).some(x => x.ev === 'res' && x.status === 409 && x.method === 'POST'), { timeout: 12000, what: 'a 409 on the old tab\'s write' });
    await sleep(6000);
    // it stopped quietly: tab B still holds him, no halt sheet, no reload
    const st = await mindState(srv);
    assert.equal(st.epoch, e2);
    assert.equal(st.holder, 'page');
    assert.equal(await T.page.isHidden('#halt'), true);
    assert.equal(await T.page.evaluate(() => window.__mark), 'still the same page');
    assert.ok(!N.slice(n0).some(x => x.ev === 'req' && x.url === '/api/mind/claim'), 'hidden, it never claims');
    // visible again: it takes him back (tab B can't answer; the house grants after 3 s)
    const claimed = T.page.waitForResponse(r => r.url().endsWith('/api/mind/claim'), { timeout: 15000 });
    await setVisible(T.page, 'visible');
    const res = await claimed;
    const e3 = (await res.json()).epoch;
    assert.ok(e3 > e2);
    assert.equal((await mindState(srv)).epoch, e3);
    assert.equal(await T.page.evaluate(() => window.__mark), 'still the same page');
    assert.deepEqual(T.errors, []);
  } finally {
    clearInterval(beatB);
    await T.context.close();
  }
});
