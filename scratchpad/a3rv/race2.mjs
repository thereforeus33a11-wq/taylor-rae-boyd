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

// the people POSTs a page made: [{at, status, minor}]
function watchPosts(T, t0ref) {
  const out = [];
  T.page.on('response', async (r) => { try { const u = new URL(r.url()); if (r.request().method() === 'POST' && u.pathname === '/api/people') { const b = r.request().postData() || ''; out.push({ at: Date.now() - t0ref.t, s: r.status(), minor: /"minor":(?:true|\{)/.test(b) }); } } catch (e) {} });
  return out;
}
async function serverMinor(srv) { const p = (await srv.api('/api/people')).data; return { here: !!(p.here && p.here.minor), recs: Object.entries(p.people).filter(([k, v]) => v.minor).map(([k]) => k), rev: p.rev }; }
async function pageWrite(page) {
  return page.evaluate(async () => { const X = window.__taylor; const st = JSON.parse(JSON.stringify(X.look.state)); st.worn.neck = []; X.look.state = st; const ok = await X.look.persist(true); return { local: X.people.hereMinor(), ok, neck: X.look.state.worn.neck }; });
}
async function pstate(page) { return page.evaluate(() => { const P = window.__taylor.people; return { dirty: P._dirty, t: !!P._t, q: !!P._q, rev: P.data.rev, srv: P._srvSig, sent: P._sentSig, local: P.hereMinor() }; }); }

// mode: 'before' (held before the server sees it), 'after' (server took it, answer held), 'abort' (held then dropped)
async function variant(name, mode, holdMs, tabB) {
  const { srv, T } = await fresh(name);
  const t0 = { t: Date.now() };
  const posts = watchPosts(T, t0);
  let stalled = 0;
  await T.page.route('**/api/people', async (route) => {
    const req = route.request();
    if (req.method() === 'POST' && !stalled && !/"minor":(?:true|\{)/.test(req.postData() || '')) {
      stalled = Date.now();
      if (mode === 'after') { const resp = await route.fetch(); await sleep(holdMs); try { await route.fulfill({ response: resp }); } catch (e) {} return; }
      await sleep(holdMs);
      if (mode === 'abort') { try { await route.abort('connectionreset'); } catch (e) {} return; }
    }
    try { await route.continue(); } catch (e) { /* closed */ }
  });
  await T.page.evaluate(() => { const P = window.__taylor.people; P.onHeard('just saying hi'); P.flush(); });
  await sleep(200);
  const s0 = await look(srv);
  t0.t = Date.now();
  await T.page.evaluate(() => { document.querySelector('#text').value = "I'm 15"; document.querySelector('#bar').requestSubmit(); });
  let at = null;
  for (let i = 0; i < 150; i++) { const m = await serverMinor(srv); if (m.here) { at = Date.now() - t0.t; break; } await sleep(100); }
  // a node write straight after, with the page's headers, while the slow save may still be stuck
  const h = await headers(srv);
  const r = await fetch(srv.url + '/api/appearance', { method: 'POST', headers: h, body: JSON.stringify({ rev: s0.rev || 0, state: offChoker(s0) }) });
  const j = await r.json().catch(() => null);
  let b = null, B = null;
  if (tabB) { await sleep(2500); B = await open(browser, srv, { brain: new MockBrain([], { fallback: QUIET }) }); await wake(B.page); await sleep(300); b = await pageWrite(B.page); }
  await sleep(holdMs + 4000);
  const pg = tabB ? null : await pageWrite(T.page);
  const st = await pstate(T.page).catch(e => String(e));
  const m2 = await serverMinor(srv);
  const L = await look(srv);
  const n0 = posts.length; await sleep(6000); const n1 = posts.length;
  const ok = at != null && at < 1500 && r.status === 409 && m2.here && m2.recs.includes('owner') && JSON.stringify(L.worn.neck).includes('choker_plain') && (!b || b.local) && (n1 - n0) <= 1;
  rec(`${name} mode=${mode} hold=${holdMs} tabB=${!!tabB}`, ok, { serverLearnedMs: at, nodePost: r.status, err: j && j.error, page: pg, tabB: b, after: m2, serverNeck: L.worn.neck, pageState: st, posts, postsLast6s: n1 - n0 });
  if (B) await B.context.close();
  await T.context.close();
}

try {
  browser = await launch();
  const want = (k) => ONLY === 'all' || ONLY.split(',').includes(k);
  if (want('v1')) await variant('V1', 'before', 8000, false);
  if (want('v2')) await variant('V2', 'after', 8000, false);
  if (want('v3')) await variant('V3', 'abort', 8000, false);
  if (want('v4')) await variant('V4', 'after', 8000, true);
  if (want('v5')) await variant('V5', 'abort', 8000, true);
  if (want('v6')) await variant('V6', 'before', 30000, true);
} catch (e) { console.log('ERROR', e && e.stack || e); }
finally {
  if (browser) await browser.close();
  for (const s of servers) { try { await s.stop(); } catch (e) { /* gone */ } }
  console.log('SUMMARY', results.filter(r => r.ok).length, '/', results.length);
}
