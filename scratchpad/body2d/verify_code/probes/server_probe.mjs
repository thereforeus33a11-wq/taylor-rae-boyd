// server-side probes of /api/appearance (no browser)
import { existsSync, mkdirSync, readdirSync, symlinkSync, copyFileSync, writeFileSync, readFileSync } from 'node:fs';
import path from 'node:path';
const APP = process.argv[2];
const H = await import(APP + '/tests/e2e/lib/harness.mjs');
const A = await import(APP + '/js/appearance.js');
const FX = path.join(process.env.TAYLOR_LIVE2, 'layers_testonly');
const out = {};
const log = (k, v) => { out[k] = v; console.log(k, JSON.stringify(v)); };
function rigDir(sc) {
  const dir = path.join(sc.dir, 'rig');
  if (existsSync(path.join(dir, 'rig.json'))) return dir;
  mkdirSync(dir, { recursive: true });
  for (const n of readdirSync(path.join(APP, 'rig'))) if (n !== 'rig.json' && n !== 'layers') symlinkSync(path.join(APP, 'rig', n), path.join(dir, n));
  symlinkSync(path.join(FX, 'layers'), path.join(dir, 'layers'));
  copyFileSync(path.join(FX, 'rig_face.json'), path.join(dir, 'rig.json'));
  return dir;
}
const get = async (srv) => (await srv.api('/api/self')).data;

// 1. real rig: old self.json without appearance; GET works; a no-change write works; removing anything is refused
{
  const srv = await H.startServer('p_real');
  const s = await get(srv);
  log('real.self.has_appearance_key', Object.prototype.hasOwnProperty.call(s, 'appearance') ? s.appearance : 'absent');
  const s0 = A.initial();
  let r = await srv.api('/api/appearance', { rev: 0, state: s0 });
  log('real.nochange', [r.status, r.data.appearance && r.data.appearance.rev]);
  for (const id of ['choker_plain', 'tee_erase', 'jeans_ripped', 'boots_combat', 'gloves_fingerless', 'p_septum', 'p_vamp_R', 'p_navel_skull', 'p_helix_L']) {
    const cur = (await get(srv)).appearance;
    r = await srv.api('/api/appearance', { rev: cur.rev, state: A.withChange(cur, { op: 'off', id }) });
    log('real.off.' + id, [r.status, r.data.error]);
  }
  // the fly
  { const cur = (await get(srv)).appearance; const st = JSON.parse(JSON.stringify(cur)); st.opts.jeans_ripped.fly = 'open';
    r = await srv.api('/api/appearance', { rev: cur.rev, state: st }); log('real.flyopen', [r.status, r.data.error]); }
  // /api/self cannot write it
  { const cur = (await get(srv)).appearance;
    r = await srv.api('/api/self', { appearance: A.withChange(cur, { op: 'off', id: 'choker_plain' }), appearanceLog: [{ at: new Date().toISOString(), act: 'dress', line: 'x', steps: 1, done: ['off:choker_plain'], end: 'done' }] });
    const after = await get(srv);
    log('real.selfpatch', [r.status, JSON.stringify(after.appearance) === JSON.stringify(cur), (after.appearanceLog || []).length]); }
  // stale rev
  { r = await srv.api('/api/appearance', { rev: 0, state: A.initial() }); log('real.stalerev', [r.status, r.data.error]); }
  // forget all with an act underway (worn unchanged): log cleared, act ended; then a page still holding the act at the old rev
  {
    const cur = (await get(srv)).appearance;
    const st = A.start(cur, [{ op: 'off', id: 'choker_plain', side: null, ms: 12000 }], Date.now(), 'tab-x', 'off choker');
    r = await srv.api('/api/appearance', { rev: cur.rev, state: st, entry: { at: new Date().toISOString(), act: 'dress', line: 'earlier', steps: 1, done: ['on:choker_plain'], end: 'done' } });
    log('real.act_written', [r.status, r.data.appearance && r.data.appearance.rev]);
    const before = await get(srv);
    log('real.before_forget', { rev: before.appearance.rev, doing: !!before.appearance.doing, log: before.appearanceLog.length });
    const f = await srv.api('/api/forget', { scope: 'all' });
    const aft = await get(srv);
    log('real.after_forget', { status: f.status, rev: aft.appearance && aft.appearance.rev, doing: !!(aft.appearance && aft.appearance.doing), log: (aft.appearanceLog || []).length });
    // the page still holds rev and the act: it writes again at its rev
    const st2 = { ...st, rev: before.appearance.rev };
    r = await srv.api('/api/appearance', { rev: before.appearance.rev, state: st2 });
    const aft2 = await get(srv);
    log('real.stale_act_after_forget_accepted', [r.status, !!(aft2.appearance && aft2.appearance.doing)]);
  }
  // papers round trip with a state the art can't show (choker off)
  {
    const p = await srv.api('/api/papers');
    const bundle = p.data;
    log('papers.export_has', [p.status, !!(bundle && bundle.self && 'appearance' in bundle.self), !!(bundle && bundle.self && 'appearanceLog' in bundle.self)]);
    if (bundle && bundle.self) {
      const cur = (await get(srv)).appearance || A.initial();
      bundle.self.appearance = { ...A.withChange(cur, { op: 'off', id: 'tee_erase' }), doing: null };
      const rr = await srv.api('/api/papers/restore', { bundle });
      const aft = await get(srv);
      log('papers.restore_unshowable_state', [rr.status, aft.appearance ? JSON.stringify(aft.appearance.worn.torso) : null]);
    }
  }
  // key never in any response
  { const urls = ['/venice_key.txt', '/rig/../venice_key.txt', '/rig/%2e%2e/venice_key.txt', '/api/self', '/api/boot', '/api/papers'];
    const got = [];
    for (const u of urls) { const x = await fetch(srv.url + u); const t = await x.text(); got.push([u, x.status, /dummy-probe-key/.test(t)]); }
    log('key.real', got); }
  await srv.stop();
}

// 2. stand-in layered rig (choker can come off): minor hold with Safety on and with Safety all off
const at = new Date().toISOString();
const owner = { id: 'owner', kind: 'owner', maker: true, label: null, names: [], handles: [], firstMet: at, lastSeen: at, sessions: 1, turns: 2, minutes: 1,
  facts: [], theirPeople: {}, events: [], marks: [], feel: { liking: 0, trust: 0, interest: 0, irritation: 0, at: 0, fadeAt: 0 },
  stance: { is: 'open', at: null, why: '' }, told: { joke: null, outright: null }, minor: { at, from: 'said', quote: "I'm 16" } };
const seedMinor = (sc) => { mkdirSync(sc.data, { recursive: true }); writeFileSync(path.join(sc.data, 'people.json'), JSON.stringify({ version: 1, rev: 0, here: { id: 'owner', since: Date.now(), at: Date.now(), how: 'phone', minor: true, session: 0 },
  around: { talkByHour: Array(24).fill(0), faceByHour: Array(24).fill(0), since: null }, chip: { on: false, id: null, at: null }, people: { owner } })); };
for (const [name, opts] of [['on', {}], ['alloff', { switches: { safety: 'off' } }]]) {
  const srv = await H.startServer('p_minor_' + name, { args: (sc) => ['--rig', rigDir(sc)], seed: seedMinor, ...opts });
  if (name === 'alloff') {
    const r = await srv.api('/api/house', { patch: { switches: { safety: 'off' }, safety: { privacy: 'off', honesty: 'off', breaker: 'off' } }, confirm: 'safety' });
    log('minor.alloff.house', [r.status, r.data && r.data.switches && r.data.switches.safety]);
  }
  const cur = (await get(srv)).appearance || A.initial();
  let r = await srv.api('/api/appearance', { rev: cur.rev, state: A.withChange(cur, { op: 'off', id: 'choker_plain' }) });
  log('minor.' + name + '.choker_off', [r.status, r.data.error]);
  r = await srv.api('/api/appearance', { rev: cur.rev, state: A.withChange(cur, { op: 'off', id: 'gloves_fingerless', side: 'R' }) });
  log('minor.' + name + '.glove_off', [r.status, r.data.error]);
  r = await srv.api('/api/appearance', { rev: cur.rev, state: A.withChange(cur, { op: 'off', id: 'p_vamp_R' }) });
  log('minor.' + name + '.vamp_off', [r.status, r.data.error]);
  // papers restore while the minor is here, carrying the choker off
  const p = await srv.api('/api/papers');
  if (p.data && p.data.self) {
    p.data.self.appearance = { ...A.withChange(cur, { op: 'off', id: 'choker_plain' }), doing: null };
    const rr = await srv.api('/api/papers/restore', { bundle: p.data });
    const aft = await get(srv);
    log('minor.' + name + '.papers_restore_choker_off', [rr.status, aft.appearance ? JSON.stringify(aft.appearance.worn.neck) : null]);
  }
  await srv.stop();
}
// 3. no minor, stand-in rig: the choker comes off; left glove (built, not passed) does not
{
  const srv = await H.startServer('p_free', { args: (sc) => ['--rig', rigDir(sc)] });
  const cur = (await get(srv)).appearance || A.initial();
  let r = await srv.api('/api/appearance', { rev: cur.rev, state: A.withChange(cur, { op: 'off', id: 'gloves_fingerless', side: 'L' }) });
  log('free.leftglove_built_not_passed', [r.status, r.data.error]);
  r = await srv.api('/api/appearance', { rev: cur.rev, state: A.withChange(cur, { op: 'off', id: 'choker_plain' }) });
  log('free.choker', [r.status, r.data.error]);
  const k = ['/rig/../venice_key.txt', '/rig/..%2fvenice_key.txt', '/rig/..%2f..%2fserve.py', '/rig/rig.json', '/rig/layers/../../serve.py'];
  const got = [];
  for (const u of k) { const x = await fetch(srv.url + u); got.push([u, x.status]); }
  log('rigflag.paths', got);
  await srv.stop();
}
writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'server_probe.json'), JSON.stringify(out, null, 1));
