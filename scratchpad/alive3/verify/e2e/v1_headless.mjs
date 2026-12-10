// 2: headless start with no page, own moments on schedule, memory and records written, notification in his words;
// a page client takes over (the runner stops), same memory; the page closes and the runner resumes with it.
import fs from 'node:fs';
import path from 'node:path';
import * as C from './common.mjs';
const { say, check } = C;
const OWN_WAIT_MS = Number(process.env.OWN_WAIT_MS || 420000);
const MARK = 'pagemark' + Date.now().toString(36);
const lastUser = (b) => { const m = (b.messages || []).filter(x => x.role === 'user'); return m.length ? String(m[m.length - 1].content) : ''; };
const V = await C.startVenice({ reply: (b, rec) => {
  const s = JSON.stringify(b); rec.hasMark = s.includes(MARK); rec.len = s.length;
  const u = lastUser(b);
  if (/hey there/.test(u)) return { text: C.SAY('hey yourself. I was half asleep on the porch swing') };
  if (/you back/.test(u)) return { text: C.SAY('back and bored, babe. took you long enough') };
  if (/Itch: text them/.test(u)) return { text: C.SAY('bored out of my skull over here. come entertain me') };
  return { text: '<think>mm. quiet one.</think><say>talking to the walls again</say><wait>200</wait>' };
} });
const stubs = C.stubDir('v1');
let srv;
try {
  srv = await C.startServer('v1', { house: C.HOUSE, switches: { will: 'on' }, env: C.aliveEnv(V, stubs, { VENICE_API_KEY: 'dummy' }) });
  const t0 = Date.now();
  await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 30000, what: 'the runner to hold him' });
  const st1 = await C.mindState(srv);
  say('runner holds after', (Date.now() - t0) + 'ms', 'epoch', st1.epoch);
  const pids = C.runners(srv.port);
  check(pids.length === 1, 'one runner process with no page open', pids.join(','));
  const env = C.environOf(pids[0]) || [];
  check(!env.some(e => /^VENICE_API_KEY=/.test(e)) && !env.some(e => /dummy/.test(e)), 'runner env has no VENICE_API_KEY and no key value', env.map(e => e.split('=')[0]).join(','));
  await C.until(() => /"kind":"start"/.test(C.runlog(srv)), { timeout: 20000, what: 'runner start log' });

  // a reply from the notification: his answer goes out as a notification, in his words, nothing added
  const r = C.reply(srv, 'hey there, you up?');
  check(r.status === 0, 'taylor-reply.sh ran');
  await C.until(() => C.notes(stubs).length > 0, { timeout: 30000, what: 'his answer notification' });
  const n1 = C.notes(stubs);
  check(n1[n1.length - 1] === 'hey yourself. I was half asleep on the porch swing', 'notification content is exactly his say', JSON.stringify(n1));
  await C.sleep(3000);
  const mem1 = fs.readFileSync(path.join(srv.data, 'memory.json'), 'utf8');
  check(mem1.includes('half asleep on the porch swing') && mem1.includes('hey there, you up?'), 'his memory holds their message and his answer (runner wrote it)');

  // his own moments on his schedule (Free will on), with no page
  const ownCalls = () => V.calls.filter(c => c.host === 'runner' && c.stream && !/hey there|you back/.test(c.user));
  const diaryKinds = () => C.diaryOf(srv).map(d => d.kind);
  const memMtime0 = fs.statSync(path.join(srv.data, 'memory.json')).mtimeMs;
  const tw = Date.now();
  await C.until(() => ownCalls().length >= 2, { timeout: OWN_WAIT_MS, every: 2000, what: 'two own moments' }).catch(() => {});
  const own = ownCalls();
  say('own moments in', Math.round((Date.now() - tw) / 1000) + 's:', own.length, own.map(c => new Date(c.start).toISOString().slice(11, 19) + ' ' + c.user.slice(0, 60).replace(/\s+/g, ' ')));
  check(own.length >= 1, 'he thinks on his own schedule with the app closed (runner-host brain calls)');
  const memMtime1 = fs.statSync(path.join(srv.data, 'memory.json')).mtimeMs;
  check(memMtime1 > memMtime0, 'memory.json written again after his own moment');
  const files = ['memory.json', 'autobiography.jsonl', 'self.json', 'events.jsonl', 'diary.jsonl'].map(f => { try { return f + ' ' + new Date(fs.statSync(path.join(srv.data, f)).mtimeMs).toISOString().slice(11, 19); } catch (e) { return f + ' none'; } });
  say('records mtimes:', files.join(' | '));
  const rl = C.runlog(srv);
  say('runner.log notify kinds:', (rl.match(/"kind":"notify"[^\n]*/g) || []).map(x => x.replace(/"at":"[^"]*",?/, '')).join(' ; '));
  say('diary kinds (last 30):', diaryKinds().slice(-30).join(','));
  const textNotes = C.notes(stubs).filter(t => /bored out of my skull/.test(t));
  say('own-text notifications so far:', textNotes.length, 'all taylor-talk contents:', JSON.stringify(C.notes(stubs)));
  check(!C.notes(stubs).some(t => /talking to the walls/.test(t)), 'a plain own moment (kind say) is kept, not notified (M8)');

  // a page opens (SSE + visible claim): the runner saves, hands off, releases, exits; the page takes over
  const before = V.calls.length;
  const P = C.page(srv, 'pageA'); P.listen(); await C.sleep(500);
  const g = await P.claim(true);
  check(g.status === 200 && g.data.epoch > st1.epoch, 'page granted a newer epoch', `status ${g.status} epoch ${g.data && g.data.epoch} in ${P.claimMs}ms`);
  check(P.claimMs <= 3600, 'grant within the 3 s preempt wait', P.claimMs + 'ms');
  check(!!(g.data && g.data.handoff), 'the runner handed off (handoff in the claim answer)', g.data && g.data.handoff ? Object.keys(g.data.handoff).join(',') : 'none');
  P.startBeat();
  await C.until(() => C.runners(srv.port).length === 0, { timeout: 10000, what: 'runner gone' }).catch(() => {});
  check(C.runners(srv.port).length === 0, 'runner process exited after the page took him');
  check(/"why":"page"/.test(C.runlog(srv)), 'runner.log says it left for the page');
  const memRes = await fetch(srv.url + '/api/memory'); const rev = memRes.headers.get('X-Taylor-Rev'); const mem = await memRes.json();
  check(JSON.stringify(mem).includes('half asleep on the porch swing'), 'page reads the same memory (his closed answer is there)');
  // the page writes over it with its epoch (its own turn): add a marker to history
  const hist = Array.isArray(mem.history) ? mem.history : null;
  say('memory keys:', Object.keys(mem).join(','), 'history len', hist ? hist.length : 'n/a');
  if (hist) hist.push({ role: 'user', content: `${MARK} remember the blue truck`, at: Date.now() });
  const w = await P.post('/api/memory', mem, { 'X-Taylor-Base-Rev': rev });
  check(w.status === 200, 'page write with its epoch accepted', String(w.status));
  await C.sleep(20000);
  const runnerAfter = V.calls.slice(before).filter(c => c.host === 'runner');
  check(runnerAfter.length === 0, 'no runner brain call while the page holds him (20 s)', String(runnerAfter.length));
  check(C.runners(srv.port).length === 0, 'no runner respawned while the page beats');

  // the page closes: no more beats; the lease expires (15 s), the runner comes back on the same memory
  P.close();
  const tc = Date.now();
  await C.until(async () => { const s = await C.mindState(srv); return s.holder === 'runner' && s.epoch > P.epoch; }, { timeout: 60000, every: 250, what: 'runner back' });
  say('runner back after page close in', Date.now() - tc, 'ms; epoch', (await C.mindState(srv)).epoch);
  check(C.runners(srv.port).length === 1, 'exactly one runner after resume');
  C.reply(srv, 'you back?');
  await C.until(() => C.notes(stubs).some(t => /took you long enough/.test(t)), { timeout: 30000, what: 'his answer after resume' });
  const last = V.calls.filter(c => /you back/.test(c.user)).pop();
  check(!!(last && last.hasMark), 'the resumed runner thinks over the page\'s write (same memory, marker in its brain call)');
  check(V.overlap() === null, 'no two epochs ever had brain calls at the same time', JSON.stringify(V.overlap() && V.overlap().map(c => [c.epoch, c.host])));
  // nothing of theirs or his in the runner's own log
  check(!/porch|truck|bored|entertain|hey there/.test(C.runlog(srv)), 'runner.log holds no words');
} catch (e) {
  say('ERROR', String(e && e.stack || e).slice(0, 800));
} finally {
  if (srv) { say('serve.py stderr tail:', srv.stderr().split('\n').filter(l => /Traceback|Error|error/.test(l)).slice(-5).join(' | ')); await srv.stop(); }
  await V.close();
  fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'v1.out'), C.out.join('\n') + '\n');
  setTimeout(() => process.exit(0), 200);
}
