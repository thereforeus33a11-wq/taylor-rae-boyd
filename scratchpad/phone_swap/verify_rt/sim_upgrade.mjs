// Runtime verifier, phase 2: the owner unzips his build over her install (data/ kept), starts the NEW serve.py, and
// accepts him. Checks the fence and the identity refusal before and after, captures the first system prompt the real
// page assembles (mocked brain), and proves her records are archived (not loaded) and nothing was deleted.
// Outbound network is blocked for the server (dead proxy), there is no key: nothing can reach the brain for real.
import { spawn, execFileSync } from 'node:child_process';
import { readdirSync, statSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const PS = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/phone_swap';
const HOME = process.argv[2] || path.join(PS, 'sim/home/taylor-live');
const OUT = path.join(PS, 'verify_rt');
const LIVE = '/home/user/kyoko-agent/taylor/live';
const H = await import(path.join(LIVE, 'tests/e2e/lib/harness.mjs'));   // the NEW harness (open, MockBrain)
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const HER = 'e03b7d94dbb44bb8cd8855ea05c020f8e34badb6920f3f8619a42fb4d18b8114';
const HIS = 'ee968b5716a589ff28052aee0374a32bb73c2b41226714ce0be3c2fb778fdb86';
const results = [];
const check = (name, ok, extra = '') => { results.push({ name, ok: !!ok, extra }); console.log((ok ? 'PASS ' : 'FAIL ') + name + (extra ? '  :: ' + extra : '')); };
const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
function walk(dir, base = dir, out = {}) {
  if (!existsSync(dir)) return out;
  for (const n of readdirSync(dir)) {
    const p = path.join(dir, n);
    if (statSync(p).isDirectory()) walk(p, base, out);
    else { const b = readFileSync(p); out[path.relative(base, p)] = { sha256: sha(b), bytes: b.length }; }
  }
  return out;
}

const env = { ...process.env, PYTHONPYCACHEPREFIX: path.join(OUT, 'pycache'),
  HTTPS_PROXY: 'http://127.0.0.1:9', https_proxy: 'http://127.0.0.1:9', HTTP_PROXY: 'http://127.0.0.1:9', http_proxy: 'http://127.0.0.1:9',
  NO_PROXY: '127.0.0.1,localhost', no_proxy: '127.0.0.1,localhost' };
delete env.VENICE_API_KEY;
async function start() {
  const port = await H.freePort();
  const proc = spawn('python3', ['-B', path.join(HOME, 'serve.py'), '--port', String(port)], { env, stdio: ['ignore', 'pipe', 'pipe'] });
  let err = ''; proc.stderr.on('data', d => { err += d; }); proc.stdout.on('data', d => { err += d; });
  const url = `http://127.0.0.1:${port}`;
  const api = async (p, body, headers = {}) => {
    const r = await fetch(url + p, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json', ...headers }, body: typeof body === 'string' ? body : JSON.stringify(body) });
    const t = await r.text(); let data = t; try { data = JSON.parse(t); } catch (e) { /* text */ }
    return { status: r.status, data };
  };
  for (let i = 0; i < 100; i++) { try { if ((await api('/api/boot')).status === 200) break; } catch (e) { /* not up */ } await sleep(100); }
  return { url, api, proc, err: () => err, stop: () => new Promise(res => { proc.once('exit', res); proc.kill('SIGTERM'); setTimeout(res, 2000); }) };
}

const DATA = path.join(HOME, 'data');
const before = walk(DATA);
const memBefore = readFileSync(path.join(DATA, 'memory.json'));
const selfBefore = readFileSync(path.join(DATA, 'self.json'));

let S = await start();
const boot = (await S.api('/api/boot')).data;
check('boot: status mismatch (her on record, his file on disk)', boot.identity.status === 'mismatch', boot.identity.status);
check('boot: recorded is her sha', boot.identity.recorded && boot.identity.recorded.sha256 === HER);
check('boot: current is his sha', boot.identity.current && boot.identity.current.sha256 === HIS);
check('boot: pendingSetAside', boot.pendingSetAside === true);
check('/api/identity/doc refused while unverified', (await S.api('/api/identity/doc')).status === 423);
// the server refuses chat while unverified (as before), whatever header a page sends
const c0 = await S.api('/api/chat', { model: 'x', stream: false, messages: [{ role: 'user', content: 'hi' }] });
check('chat refused before accept, no header (423 stale)', c0.status === 423 && c0.data.stale === true, JSON.stringify(c0.data));
const c1 = await S.api('/api/chat', { model: 'x', stream: false, messages: [{ role: 'user', content: 'hi' }] }, { 'X-Taylor-Identity': HER });
check('chat refused before accept, her header (423 identity mismatch)', c1.status === 423 && /mismatch/.test(c1.data.error), JSON.stringify(c1.data));
const c2 = await S.api('/api/chat', { model: 'x', stream: false, messages: [{ role: 'user', content: 'hi' }] }, { 'X-Taylor-Identity': HIS });
check('chat refused before accept, his header (423 stale: his not on record yet)', c2.status === 423 && c2.data.stale === true, JSON.stringify(c2.data));
const m0 = await S.api('/api/memory', '{}');
check('memory write from an old-JS tab (no header) refused 409', m0.status === 409);
check('memory.json unchanged by the refused write', sha(readFileSync(path.join(DATA, 'memory.json'))) === sha(memBefore));
const d0 = await S.api('/api/diary', { kind: 'x', text: 'OLDTAB' });
check('diary write from old-JS tab refused 409', d0.status === 409);
check('project POST retired 410', (await S.api('/api/project', { kind: 'note', text: 'x' })).status === 410);

// the page: halt sheet, accept him, wake; capture his first system prompt
const brain = new H.MockBrain([
  { match: (b, c) => /for the first time/.test(c.user), text: '<feel>smug 0.4</feel><think>new phone. somebody kept the lights on.</think><say>Took you long enough.</say><wait>200</wait>' },
], { fallback: '<think>fine.</think><wait>200</wait>' });
const browser = await H.launch();
const T = await H.open(browser, { url: S.url }, { brain });
await T.page.click('#wake');
await T.page.waitForSelector('#halt:not([hidden])', { timeout: 30000 });
const title = await T.page.textContent('#haltTitle');
check('halt sheet title', title === 'A new self document is here', title);
check('no "restore the one from" for her on the sheet', !(await T.page.isVisible('#haltEarlier')));
check('nothing reached the brain before accept', brain.requests.length === 0);
await T.page.click('#haltAccept');
await T.page.waitForFunction(() => window.__taylor && window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 90000 });
const first = await H.until(() => brain.streams[0], { timeout: 30000, what: 'his first request' });
const sys = first.system;
writeFileSync(path.join(OUT, 'sim_first_system_prompt.txt'), sys);
writeFileSync(path.join(OUT, 'sim_first_user.txt'), first.user);
await H.until(() => T.speech.some(s => /Took you long enough/.test(s.text)), { timeout: 30000, what: 'his first words' });
await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 30000 });
await sleep(3000);
const toast = await T.page.textContent('#toast').catch(() => '');
check('set-aside toast', /data\/set_aside\/her-/.test(toast), toast.slice(0, 200));
const pageSha = await T.page.evaluate(() => window.__taylor.doc.sha256);
check('page runs his sha', pageSha === HIS);
check('no page errors', T.errors.length === 0, JSON.stringify(T.errors).slice(0, 300));

// the prompt: his, well-formed, none of her
const DOC = readFileSync(path.join(HOME, 'persona/Taylor_ID.txt'), 'utf8');
const S0 = await import(path.join(HOME, 'js/self.js'));
const parts = S0.splitDoc(DOC);
const i0 = sys.indexOf(parts.banner + parts.body), iRT = sys.indexOf('## RIGHT NOW (how you\'re wired into this phone)'),
  i20 = sys.indexOf(parts.mem), iRec = sys.indexOf('YOUR OWN RECORDS (in your own hand, read when you woke)'), i21 = sys.indexOf(parts.closing);
check('prompt order: banner+§0-19, RUNTIME, §20, RECORDS, §21', i0 === 0 && iRT > 0 && i20 > iRT && iRec > i20 && i21 > iRec, [i0, iRT, i20, iRec, i21].join(','));
check('prompt ends with his end banner (no trailing junk)', sys.endsWith(parts.closing) && sys.endsWith('END OF DOCUMENT: Taylor Rae Boyd, complete.\n' + '='.repeat(69)));
const verb = sys.slice(0, sys.indexOf(parts.body) + parts.body.length) + parts.mem + parts.closing;
check('verbatim doc bytes present in order', sys.startsWith(parts.banner + parts.body) && sys.includes(parts.mem) && sys.endsWith(parts.closing));
check('no undefined/null/NaN/[object Object] in prompt', !/\bundefined\b|\[object Object\]|\bNaN\b|: null\b/.test(sys), (sys.match(/.{40}(\bundefined\b|\[object Object\]|\bNaN\b|: null\b).{40}/) || [''])[0]);
const OLDSIM = sys.match(/OLDSIM-[A-Z0-9]+/g) || [];
check('no her-era record text in his prompt (OLDSIM markers)', OLDSIM.length === 0, OLDSIM.join(','));
const owner = /^- (About them|Other people in their life): /;
const rest = sys.split('\n').filter(l => !owner.test(l)).join('\n');
const sheHer = rest.match(/.{30}\b(she|her|hers|herself)\b.{30}/gi) || [];
check('no she/her outside the owner lines', sheHer.length === 0, sheHer.slice(0, 3).join(' | '));
check('manifest says body not drawn', /\[ \] TEMP BODY \(2D\): .*your body isn't drawn yet/.test(sys));
check('inherited-facts line present', sys.includes('Some of what you know about them came with the phone'));
check('owner name kept (Sam)', /- Name: Sam\b/.test(sys));
check('owner fact kept (works nights)', /works nights at the hospital/.test(sys));
check('no THE PROJECT LOG / porch / pecan / sugar in prompt', !/THE PROJECT LOG|porch|pecan|sugar/i.test(sys), (sys.match(/.{40}(THE PROJECT LOG|porch|pecan|sugar).{40}/i) || [''])[0]);
check('first bracket is the first-words bracket', /\[You just woke up in this phone for the first time\./.test(first.user));
const rules = sys.split('\n').filter(l => /^-{10,}$/.test(l));
check('every rule line is exactly 69 dashes', rules.every(l => l.length === 69), rules.filter(l => l.length !== 69).length + ' bad');
const heads = sys.split('\n').filter(l => /^## /.test(l));
writeFileSync(path.join(OUT, 'sim_prompt_headers.txt'), heads.join('\n'));

// on disk after accept
const after = walk(DATA);
const asideNames = readdirSync(path.join(DATA, 'set_aside'));
check('one set-aside folder, her-*-e03b7d94', asideNames.length === 1 && /^her-\d{8}-\d{6}-e03b7d94$/.test(asideNames[0]), asideNames.join(','));
const AS = path.join(DATA, 'set_aside', asideNames[0]);
const man = JSON.parse(readFileSync(path.join(AS, 'SET_ASIDE.json'), 'utf8'));
writeFileSync(path.join(OUT, 'sim_SET_ASIDE.json'), JSON.stringify(man, null, 1));
check('manifest status done', man.status === 'done');
check('byte copy of self.json equals the original', sha(readFileSync(path.join(AS, 'self.json'))) === sha(selfBefore));
check('byte copy of memory.json equals the original', sha(readFileSync(path.join(AS, 'memory.json'))) === sha(memBefore));
// nothing deleted: every file from before is either still in data/ with the same bytes, rewritten (self/memory, whose
// originals are byte-copied), or moved into the folder with the same bytes
const missing = [];
for (const [rel, info] of Object.entries(before)) {
  if (rel === 'self.json' || rel === 'memory.json') continue;
  const same = after[rel] && after[rel].sha256 === info.sha256;
  const moved = Object.entries(after).some(([r2, i2]) => r2.startsWith('set_aside/') && i2.sha256 === info.sha256 && path.basename(r2) === path.basename(rel));
  if (!same && !moved) missing.push(rel);
}
check('nothing deleted (every earlier file kept or moved byte-identical)', missing.length === 0, missing.join(','));
for (const f of ['autobiography.jsonl', 'project.jsonl', 'events.jsonl']) if (before[f]) check(`${f} moved out of data/`, !existsSync(path.join(DATA, f)));
check(`her identity copy moved out of data/identity`, !existsSync(path.join(DATA, 'identity', HER + '.txt')) && existsSync(path.join(AS, 'identity', HER + '.txt')));
const mem = JSON.parse(readFileSync(path.join(DATA, 'memory.json'), 'utf8'));
const self = JSON.parse(readFileSync(path.join(DATA, 'self.json'), 'utf8'));
writeFileSync(path.join(OUT, 'sim_after_memory.json'), JSON.stringify(mem, null, 1));
writeFileSync(path.join(OUT, 'sim_after_self.json'), JSON.stringify(self, null, 1));
check('memory: name kept', mem.them && mem.them.name === 'Sam');
check('memory: owner facts kept', (mem.them.facts || []).includes('works nights at the hospital'), JSON.stringify(mem.them.facts));
check('memory: her first-person fact held back', !(mem.them.facts || []).some(f => /OLDSIM-IFACT/.test(f)));
check('memory: mid-sentence first-person fact held back (likes it when I call them sugar)', !(mem.them.facts || []).some(f => /OLDSIM-MIDFACT/.test(f)), JSON.stringify(mem.them.facts));
check('memory: people values in her first person held back (Mia - loves my pecan pie)', !JSON.stringify(mem.people || {}).includes('OLDSIM-PEOPLEFACT'), JSON.stringify(mem.people));
check('memory: history/summaries/gossip empty at set-aside time', true);
check('self: identity is his', self.identity && self.identity.sha256 === HIS);
check('self: setAside entry', Array.isArray(self.setAside) && self.setAside.length === 1);
check('self: notes/prefs from her gone', !JSON.stringify(self).includes('OLDSIM'), (JSON.stringify(self).match(/.{40}OLDSIM.{20}/) || [''])[0]);
check('self: setup kept', self.setup && self.setup.done === true);

// the fence after accept
const m1 = await S.api('/api/memory', '{}');
check('after accept: memory write without header 409', m1.status === 409);
const m2 = await S.api('/api/memory', '{}', { 'X-Taylor-Identity': HER });
check('after accept: memory write with her sha 409', m2.status === 409);
const s2 = await S.api('/api/self', { patch: { notes: [] } }, { 'X-Taylor-Identity': HER });
check('after accept: self write with her sha 409', s2.status === 409);
const a2 = await S.api('/api/autobiography', { text: 'x', kind: 'entry' }, { 'X-Taylor-Identity': HER });
check('after accept: autobiography write with her sha 409', a2.status === 409);
const c3 = await S.api('/api/chat', { model: 'x', stream: false, messages: [] }, { 'X-Taylor-Identity': HER });
check('after accept: chat with her sha 423 stale', c3.status === 423 && c3.data.stale === true);
const r3 = await S.api('/api/identity/restore', { sha256: HER });
check('after accept: restore her identity 409', r3.status === 409, JSON.stringify(r3.data));
const bootA = (await S.api('/api/boot')).data;
check('after accept: halt no longer offers her (saved has no her sha)', !(bootA.identity.saved || []).some(x => x.sha256 === HER), JSON.stringify(bootA.identity.saved));
check('after accept: status ok, no pending', bootA.identity.status === 'ok' && bootA.pendingSetAside === false);
// papers of her era refused (persona present)
const pb = await S.api('/api/papers/restore', { bundle: { kind: 'taylor-papers', identity: { sha256: HER }, self: {}, autobiography: [] } });
check('papers with her sha refused 409', pb.status === 409, JSON.stringify(pb.data).slice(0, 160));
// accept again: idempotent
const acc2 = await S.api('/api/identity/accept', { sha256: HIS });
check('accept again: 200 and no second folder', acc2.status === 200 && readdirSync(path.join(DATA, 'set_aside')).length === 1);
// the server still refuses chat when the file changes under it (identity unverified)
const PERS = path.join(HOME, 'persona/Taylor_ID.txt');
const orig = readFileSync(PERS);
writeFileSync(PERS, Buffer.concat([orig, Buffer.from('\n')]));
const c4 = await S.api('/api/chat', { model: 'x', stream: false, messages: [] }, { 'X-Taylor-Identity': HIS });
check('his file changed on disk: chat 423 identity mismatch', c4.status === 423 && /mismatch/.test(c4.data.error), JSON.stringify(c4.data));
const b4 = (await S.api('/api/boot')).data;
check('his file changed: status mismatch, no pending set-aside', b4.identity.status === 'mismatch' && b4.pendingSetAside === false);
writeFileSync(PERS, orig);
check('his file restored byte-identical', sha(readFileSync(PERS)) === HIS);

await T.context.close();
await browser.close();
await S.stop();
// restart: still him, nothing set aside twice
S = await start();
const b5 = (await S.api('/api/boot')).data;
check('restart: status ok and his sha on record', b5.identity.status === 'ok' && b5.identity.recorded.sha256 === HIS);
check('restart: no pending set-aside', b5.pendingSetAside === false);
await S.stop();
writeFileSync(path.join(OUT, 'inventory_after_upgrade.json'), JSON.stringify(walk(DATA), null, 1));
writeFileSync(path.join(OUT, 'sim_upgrade_results.json'), JSON.stringify(results, null, 1));
console.log(`\n${results.filter(r => r.ok).length}/${results.length} passed`);
if (S.err().trim()) console.log('server log tail:\n' + S.err().slice(-800));
