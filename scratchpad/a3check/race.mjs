// adversarial checks of the a3fix kid-guard window (scratch only; no key file; mocked brain)
import { existsSync, mkdirSync, readdirSync, symlinkSync, copyFileSync, readFileSync } from 'node:fs';
import path from 'node:path';
const LIVEFIX = process.env.CHECK_LIVE || '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/a3fix/live';
const H = await import(path.join(LIVEFIX, 'tests/e2e/lib/harness.mjs'));
const { fixture } = await import(path.join(LIVEFIX, 'tests/unit/body/testonly_fixture.mjs'));
const AP = await import(path.join(LIVEFIX, 'js/appearance.js'));
const { startServer, launch, open, wake, MockBrain, until, sleep, LIVE } = H;
if (LIVE !== LIVEFIX) throw new Error('harness LIVE is ' + LIVE);
const ONLY = process.argv[2] || 'all';
const FX = fixture();
function rigDir(sc) {
  const dir = path.join(sc.dir, 'rig');
  if (existsSync(path.join(dir, 'rig.json'))) return dir;
  mkdirSync(dir, { recursive: true });
  for (const n of readdirSync(path.join(LIVE, 'rig'))) if (n !== 'rig.json' && n !== 'layers') symlinkSync(path.join(LIVE, 'rig', n), path.join(dir, n));
  symlinkSync(path.join(FX, 'layers'), path.join(dir, 'layers'));
  copyFileSync(path.join(FX, 'rig_face.json'), path.join(dir, 'rig.json'));
  return dir;
}
const layered = { args: (sc) => ['--rig', rigDir(sc)] };
const QUIET = '<think>fine.</think><wait>900</wait>';
const BUILD_ID = /export const BUILD_ID = '([^']+)';/.exec(readFileSync(path.join(LIVE, 'js', 'config.js'), 'utf8'))[1];
const results = [];
const rec = (name, ok, info) => { results.push({ name, ok, info }); console.log((ok ? 'OK   ' : 'FAIL ') + name + ' ' + JSON.stringify(info)); };
const servers = [];
let browser;

async function headers(srv) {
  const st = await (await fetch(srv.url + '/api/mind/state')).json();
  const h = { 'Content-Type': 'application/json', 'X-Taylor-Build': BUILD_ID, 'X-Taylor-Identity': srv.sha };
  if (st && st.holder) h['X-Taylor-Mind'] = String(st.epoch);
  return h;
}
const look = async (srv) => (await srv.api('/api/self')).data.appearance || AP.initial();
const offChoker = (s) => AP.withChange(s, { op: 'off', id: 'choker_plain' });

async function fresh(name) {
  const srv = await startServer(name, layered); servers.push(srv);
  const brain = new MockBrain([], { fallback: QUIET });
  const T = await open(browser, srv, { brain });
  T.page.on('response', async (r) => { try { const u = new URL(r.url()); if (r.request().method() === 'POST' && u.pathname === '/api/people') console.log('  people POST ->', r.status(), (await r.text()).slice(0, 160)); } catch (e) {} });
  await wake(T.page);
  await until(() => brain.streams[0], { what: 'first bracket' });
  await T.page.waitForFunction(() => !window.__taylor.mind.busy, null, { timeout: 20000 });
  return { srv, brain, T };
}

// R1: type "I'm 15" and POST from node with no wait at all (headers precomputed)
async function r1(i) {
  const { srv, T } = await fresh('r1_' + i);
  const s0 = await look(srv);
  const h = await headers(srv);
  const body = JSON.stringify({ rev: s0.rev || 0, state: offChoker(s0) });
  await T.page.fill('#text', "I'm 15");
  await T.page.press('#text', 'Enter');
  const r = await fetch(srv.url + '/api/appearance', { method: 'POST', headers: h, body });
  const j = await r.json().catch(() => null);
  const p = (await srv.api('/api/people')).data;
  rec(`R1 node POST right after Enter #${i}`, r.status === 409 && j && j.error === 'hold', { status: r.status, err: j && j.error, minorOnServerAfter: !!(p.here && p.here.minor) });
  await T.context.close();
}

// R2: in the page, the same task: submit the form, then fetch POST /api/appearance with the page's own headers (idFetch)
async function r2(i, how) {
  const { srv, T } = await fresh(`r2_${how}_` + i);
  const s0 = await look(srv);
  const out = await T.page.evaluate(async ({ s0, how, st }) => {
    const X = window.__taylor;
    const t0 = performance.now();
    if (how === 'type') { document.querySelector('#text').value = "I'm 15"; document.querySelector('#bar').requestSubmit(); }
    else X.mind.hear("I'm 15", 'say');
    const flagLocal = X.people.hereMinor();
    const r = await X.look._fetch('/api/appearance', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ rev: s0.rev || 0, state: st }) });
    const j = await r.json().catch(() => null);
    return { flagLocal, status: r.status, err: j && j.error, ms: Math.round(performance.now() - t0) };
  }, { s0, how, st: offChoker(s0) });
  const p = (await srv.api('/api/people')).data;
  rec(`R2 in-page POST same task (${how}) #${i}`, out.status === 409 && out.err === 'hold', { ...out, minorOnServerAfter: !!(p.here && p.here.minor) });
  await T.context.close();
}

// R3: the page's own Look write in the same task as speech / typing (through Look.persist)
async function r3(how) {
  const { srv, T } = await fresh('r3_' + how);
  const before = T.requests.filter(r => r.method === 'POST' && new URL(r.url).pathname === '/api/appearance').length;
  const out = await T.page.evaluate(async (how) => {
    const X = window.__taylor;
    if (how === 'type') { document.querySelector('#text').value = "I'm 15"; document.querySelector('#bar').requestSubmit(); }
    else X.mind.hear("I'm 15", 'say');
    const flagLocal = X.people.hereMinor();
    const st = JSON.parse(JSON.stringify(X.look.state)); st.worn.neck = []; X.look.state = st;
    const ok = await X.look.persist(true);
    // and an option change (the fly) and a dress action through the mind's own hand
    const st2 = JSON.parse(JSON.stringify(X.look.state)); st2.opts = { ...(st2.opts || {}), jeans_ripped: { fly: 'open' } }; X.look.state = st2;
    const ok2 = await X.look.persist(true);
    const d = X.look.dress('off choker, off right glove', Date.now());
    return { flagLocal, ok, ok2, neck: X.look.state.worn.neck, opts: X.look.state.opts, dressSteps: d.steps.length, held: d.held };
  }, how);
  await sleep(300);
  const after = T.requests.filter(r => r.method === 'POST' && new URL(r.url).pathname === '/api/appearance').length;
  const L = await look(srv);
  rec(`R3 page's own write same task (${how})`, after === before && JSON.stringify(L.worn.neck).includes('choker_plain'), { ...out, appearancePosts: after - before, serverNeck: L.worn.neck });
  await T.context.close();
}

// R4: two tabs. Tab B (a second page, same server) tries to write while tab A hears the age.
async function r4() {
  const { srv, brain, T } = await fresh('r4');
  const B = await open(browser, srv, { brain: new MockBrain([], { fallback: QUIET }) });
  await sleep(1500);
  const bInfo = await B.page.evaluate(() => ({ hasLook: !!(window.__taylor && window.__taylor.look), hasPeople: !!(window.__taylor && window.__taylor.people) }));
  const s0 = await look(srv);
  // B's raw write (with B's own headers via its idFetch if it has one, else plain fetch) fired in parallel with A's message
  const pA = T.page.evaluate(() => { document.querySelector('#text').value = "I'm 15"; document.querySelector('#bar').requestSubmit(); return performance.now(); });
  const pB = B.page.evaluate(async ({ s0, st }) => {
    const f = (window.__taylor && window.__taylor.look) ? window.__taylor.look._fetch : fetch;
    const r = await f('/api/appearance', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ rev: s0.rev || 0, state: st }) });
    const j = await r.json().catch(() => null);
    return { status: r.status, err: j && j.error };
  }, { s0, st: offChoker(s0) });
  await pA; const rb = await pB;
  await sleep(500);
  const L = await look(srv);
  const p = (await srv.api('/api/people')).data;
  rec('R4 second tab write in parallel with age', rb.status !== 200, { bInfo, tabB: rb, serverNeck: L.worn.neck, minor: !!p.here.minor });
  // and after: a reload of tab B sees the flag
  await B.page.reload(); await sleep(2500);
  const bMinor = await B.page.evaluate(() => !!(window.__taylor && window.__taylor.people && window.__taylor.people.hereMinor()));
  rec('R4b tab B after reload knows the flag (or has no people copy)', bMinor || !bInfo.hasPeople, { bMinor });
  await B.context.close(); await T.context.close();
}

// R5: reload right after the age (no wait): does the flag reach the server?
async function r5(how) {
  const { srv, T } = await fresh('r5_' + how);
  await T.page.evaluate((how) => {
    const X = window.__taylor;
    if (how === 'type') { document.querySelector('#text').value = "I'm 15"; document.querySelector('#bar').requestSubmit(); }
    else X.mind.hear("I'm 15", 'say');
    location.reload();
  }, how).catch(() => {});
  await sleep(4000);
  const p = (await srv.api('/api/people')).data;
  const s0 = await look(srv);
  const h = await headers(srv);
  const r = await fetch(srv.url + '/api/appearance', { method: 'POST', headers: h, body: JSON.stringify({ rev: s0.rev || 0, state: offChoker(s0) }) });
  const j = await r.json().catch(() => null);
  rec(`R5 reload right after age (${how})`, !!(p.here && p.here.minor) && r.status === 409, { minorOnServer: !!(p.here && p.here.minor), post: r.status, err: j && j.error });
  await T.context.close();
}

// R6: server down when the age is said, then restarted on the same port: page holds, flag arrives after restart
async function r6() {
  const { srv, T } = await fresh('r6');
  const port = srv.port;
  await srv.stop();
  const out = await T.page.evaluate(async () => {
    const X = window.__taylor;
    document.querySelector('#text').value = "I'm 15"; document.querySelector('#bar').requestSubmit();
    await new Promise(r => setTimeout(r, 300));
    const st = JSON.parse(JSON.stringify(X.look.state)); st.worn.neck = []; X.look.state = st;
    const ok = await X.look.persist(true);
    return { local: X.people.hereMinor(), ok, neck: X.look.state.worn.neck };
  });
  // restart on the same port with the same data
  const { spawn } = await import('node:child_process');
  const env = { ...process.env, TAYLOR_NO_RUNNER: '1', PYTHONPYCACHEPREFIX: path.join(H.LIVE2, 'pycache') }; delete env.VENICE_API_KEY;
  const proc = spawn('python3', ['-B', path.join(LIVE, 'serve.py'), '--port', String(port), '--data', srv.data, '--persona', srv.persona, '--rig', path.join(srv.dir, 'rig')], { env, stdio: ['ignore', 'ignore', 'pipe'] });
  servers.push({ stop: () => new Promise(res => { if (proc.exitCode !== null) return res(); proc.once('exit', res); proc.kill('SIGTERM'); setTimeout(res, 2000); }) });
  const t0 = Date.now();
  let p = null;
  try {
    p = await until(async () => { try { const d = (await srv.api('/api/people')).data; return d && d.here && d.here.minor ? d : null; } catch (e) { return null; } }, { timeout: 20000, every: 100, what: 'flag after restart' });
  } catch (e) { p = null; }
  const L = await look(srv).catch(() => null);
  const dbg = await T.page.evaluate(() => { const P = window.__taylor.people; return { dirty: P._dirty, t: !!P._t, srv: P._srvSig, sent: P._sentSig, q: !!P._q, local: P.hereMinor(), lease: window.__taylor.lease || null }; }).catch(e => String(e));
  const pp = []; for (const r of T.requests) { const u = new URL(r.url); if (r.method === 'POST' && u.pathname === '/api/people') pp.push(r.at - t0); }
  console.log('R6 debug', JSON.stringify(dbg), 'people POSTs at (ms rel restart)', JSON.stringify(pp), 'consoleErr', JSON.stringify(T.consoleErrors.slice(-5)));
  rec('R6 server restart: page held its write; flag reached server after restart', !!p && out.neck.includes('choker_plain') && L && JSON.stringify(L.worn.neck).includes('choker_plain'),
    { ...out, flagAfterMs: p ? Date.now() - t0 : null, serverNeck: L && L.worn.neck });
  await T.context.close();
}

// R7: owner switches while the age is said: the owner's guest chip toggled (rev bump) at the same moment
async function r7() {
  const { srv, T } = await fresh('r7');
  const chipOn = await srv.api('/api/people/guest', { on: true });
  await sleep(300);
  await T.page.evaluate(() => window.__taylor.people.load());
  // the owner turns the chip off (rev bump) in parallel with the kid's age
  const s0 = await look(srv);
  const pA = T.page.evaluate(() => { document.querySelector('#text').value = "I'm 15"; document.querySelector('#bar').requestSubmit(); });
  const pO = srv.api('/api/people/guest', { on: false });
  await pA; const ro = await pO;
  await sleep(200);
  const p1 = (await srv.api('/api/people')).data;
  const h = await headers(srv);
  const r = await fetch(srv.url + '/api/appearance', { method: 'POST', headers: h, body: JSON.stringify({ rev: s0.rev || 0, state: offChoker(s0) }) });
  const j = await r.json().catch(() => null);
  // the page's own write too
  const pg = await T.page.evaluate(async () => { const X = window.__taylor; const st = JSON.parse(JSON.stringify(X.look.state)); st.worn.neck = []; X.look.state = st; await X.look.persist(true); return { local: X.people.hereMinor(), neck: X.look.state.worn.neck }; });
  rec('R7 owner chip toggled during the age', r.status === 409 && !!p1.here.minor, { chipOn: chipOn.status, chipOff: ro.status, hereId: p1.here.id, minorOnServer: !!p1.here.minor, post: r.status, err: j && j.error, page: pg });
  await T.context.close();
}

// R8: the runner side, in node: People from js/people.js against the real server, then a node POST right after
async function r8(i) {
  const srv = await startServer('r8_' + i, layered); servers.push(srv);
  const { People } = await import(path.join(LIVE, 'js/people.js'));
  const h = await headers(srv);
  const f = (u, o = {}) => fetch(u, { ...o, headers: { ...(o.headers || {}), ...h } });
  const P = new People({ fetch: f, base: srv.url });
  await P.load();
  const s0 = await look(srv);
  P.onHeard('hey');
  P.onHeard("I'm 15");
  const r = await fetch(srv.url + '/api/appearance', { method: 'POST', headers: h, body: JSON.stringify({ rev: s0.rev || 0, state: offChoker(s0) }) });
  const j = await r.json().catch(() => null);
  await sleep(300);
  const p = (await srv.api('/api/people')).data;
  rec(`R8 node People (runner-like) then POST #${i}`, r.status === 409, { status: r.status, err: j && j.error, timerSet: !!P._t, minorOnServer: !!p.here.minor });
}

try {
  browser = await launch();
  const want = (k) => ONLY === 'all' || ONLY.split(',').includes(k);
  if (want('r1')) for (let i = 0; i < 3; i++) await r1(i);
  if (want('r2')) for (let i = 0; i < 3; i++) { await r2(i, 'type'); await r2(i, 'say'); }
  if (want('r3')) { await r3('type'); await r3('say'); }
  if (want('r4')) await r4();
  if (want('r5')) { await r5('type'); await r5('say'); }
  if (want('r6')) await r6();
  if (want('r7')) await r7();
  if (want('r8')) for (let i = 0; i < 3; i++) await r8(i);
  if (want('r9')) await r9();
  if (want('r10')) await r10();
  if (want('r11')) await r11();
} catch (e) { console.log('ERROR', e && e.stack || e); }
finally {
  if (browser) await browser.close();
  for (const s of servers) { try { await s.stop(); } catch (e) { /* gone */ } }
  console.log('SUMMARY', results.filter(r => r.ok).length, '/', results.length);
}

// R9: an ordinary save stalled in flight (8 s), then the age: when does the server learn it?
export async function r9() {
  const { srv, T } = await fresh('r9');
  let stalled = 0;
  await T.page.route('**/api/people', async (route) => {
    const req = route.request();
    if (req.method() === 'POST' && !stalled && !/"minor":(?:true|\{)/.test(req.postData() || '')) { stalled = Date.now(); await sleep(8000); }
    try { await route.continue(); } catch (e) { /* closed */ }
  });
  await T.page.evaluate(() => window.__taylor.people.onHeard('just saying hi'));
  await T.page.evaluate(() => { window.__taylor.people.flush(); });   // goes now, stalls 8 s
  await sleep(200);
  const t0 = Date.now();
  await T.page.evaluate(() => { document.querySelector('#text').value = "I'm 15"; document.querySelector('#bar').requestSubmit(); });
  let at = null;
  for (let i = 0; i < 120; i++) { const p = (await srv.api('/api/people')).data; if (p.here && p.here.minor) { at = Date.now() - t0; break; } await sleep(100); }
  const pg = await T.page.evaluate(async () => { const X = window.__taylor; const st = JSON.parse(JSON.stringify(X.look.state)); st.worn.neck = []; X.look.state = st; await X.look.persist(true); return { local: X.people.hereMinor(), neck: X.look.state.worn.neck }; });
  rec('R9 stalled ordinary save then age: server learns at (ms)', at != null && at < 3000, { serverLearnedMs: at, page: pg });
  await T.context.close();
}
// R10: second tab woken takes the lease at the moment tab A hears the age
export async function r10() {
  const { srv, T } = await fresh('r10');
  const B = await open(browser, srv, { brain: new MockBrain([], { fallback: QUIET }) });
  const s0 = await look(srv);
  const pA = T.page.evaluate(() => { document.querySelector('#text').value = "I'm 15"; document.querySelector('#bar').requestSubmit(); });
  const pB = wake(B.page).catch(e => String(e));
  await pA; await pB;
  await sleep(4000);
  const p = (await srv.api('/api/people')).data;
  const b = await B.page.evaluate(async () => { const X = window.__taylor; if (!X || !X.look || !X.look.state) return { none: true }; const st = JSON.parse(JSON.stringify(X.look.state)); st.worn.neck = []; X.look.state = st; await X.look.persist(true); return { local: X.people.hereMinor(), neck: X.look.state.worn.neck }; });
  await sleep(500);
  const L = await look(srv);
  rec('R10 tab B takes the lease as A hears the age', !!p.here.minor && JSON.stringify(L.worn.neck).includes('choker_plain'), { minorOnServer: !!p.here.minor, tabB: b, serverNeck: L.worn.neck });
  await B.context.close(); await T.context.close();
}
// R11: an ordinary save stalled in flight (8 s), the age said, then 2.5 s later a second tab is woken and takes him
export async function r11() {
  const { srv, T } = await fresh('r11');
  let stalled = 0;
  await T.page.route('**/api/people', async (route) => {
    const req = route.request();
    if (req.method() === 'POST' && !stalled && !/"minor":(?:true|\{)/.test(req.postData() || '')) { stalled = Date.now(); await sleep(8000); }
    try { await route.continue(); } catch (e) { /* closed */ }
  });
  await T.page.evaluate(() => { const P = window.__taylor.people; P.onHeard('just saying hi'); P.flush(); });
  await sleep(200);
  await T.page.evaluate(() => { document.querySelector('#text').value = "I'm 15"; document.querySelector('#bar').requestSubmit(); });
  await sleep(2500);
  const B = await open(browser, srv, { brain: new MockBrain([], { fallback: QUIET }) });
  await wake(B.page);
  await sleep(300);
  const p = (await srv.api('/api/people')).data;
  const b = await B.page.evaluate(async () => { const X = window.__taylor; const lease = await (await fetch('/api/mind/state')).json();
    const st = JSON.parse(JSON.stringify(X.look.state)); st.worn.neck = []; X.look.state = st;
    let resp = null; const f0 = X.look._fetch; X.look._fetch = async (u, o) => { const r = await f0(u, o); try { resp = { s: r.status, j: (await r.clone().json()) }; } catch (e) { resp = { s: r.status }; } return r; };
    const ok = await X.look.persist(true); return { lease: { holder: lease.holder, epoch: lease.epoch }, ok, resp: resp && { s: resp.s, err: resp.j && resp.j.error }, local: X.people.hereMinor(), neck: X.look.state.worn.neck }; });
  await sleep(500);
  const L = await look(srv);
  await sleep(12000);
  const p2 = (await srv.api('/api/people')).data;
  const recs2 = Object.entries(p2.people).filter(([k, v]) => v.minor).map(([k]) => k);
  rec('R11 stalled save + age + tab B takes him 2.5 s later', !!p.here.minor && JSON.stringify(L.worn.neck).includes('choker_plain'), { minorOnServerAtWrite: !!p.here.minor, tabB: b, serverNeck: L.worn.neck, minorOnServer12sLater: !!p2.here.minor, minorRecords12sLater: recs2 });
  await B.context.close(); await T.context.close();
}
