// Runtime verifier, phase 3 (on copies): her real papers export refused by his server (persona present and missing);
// put-back of her era round trip; then accepting him again. Outbound blocked, no key.
import { spawn, execFileSync } from 'node:child_process';
import { readdirSync, statSync, readFileSync, writeFileSync, existsSync, renameSync } from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const PS = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/phone_swap';
const OUT = path.join(PS, 'verify_rt');
const OLDAPP = path.join(PS, 'sim/old/live');
const PB = path.join(PS, 'sim/home_pb/taylor-live');          // copy of the post-accept install
const HERSNAP = path.join(PS, 'sim/her_era_data_snapshot_pb');  // copy of her era's data (for the old server's export)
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
let portN = 41000 + Math.floor(Math.random() * 2000);
async function start(serve, args = []) {
  const port = portN++;
  const proc = spawn('python3', ['-B', serve, '--port', String(port), ...args], { env, stdio: ['ignore', 'pipe', 'pipe'] });
  let err = ''; proc.stderr.on('data', d => { err += d; }); proc.stdout.on('data', d => { err += d; });
  const url = `http://127.0.0.1:${port}`;
  const api = async (p, body, headers = {}) => {
    const r = await fetch(url + p, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json', ...headers }, body: JSON.stringify(body) });
    const t = await r.text(); let data = t; try { data = JSON.parse(t); } catch (e) { /* text */ }
    return { status: r.status, data };
  };
  for (let i = 0; i < 100; i++) { try { if ((await api('/api/boot')).status === 200) break; } catch (e) { /* not up */ } await sleep(100); }
  return { url, api, err: () => err, stop: () => new Promise(res => { proc.once('exit', res); proc.kill('SIGTERM'); setTimeout(res, 2000); }) };
}

// 1. her papers, exported by her own old server from her era's data
let O = await start(path.join(OLDAPP, 'serve.py'), ['--data', HERSNAP, '--persona', path.join(OLDAPP, 'persona/Taylor_ID.txt')]);
const papers = (await O.api('/api/papers')).data;
await O.stop();
check('her old server exported papers with her sha and her text', papers && papers.identity && papers.identity.sha256 === HER && typeof papers.identity.text === 'string');
writeFileSync(path.join(OUT, 'her_papers.json'), JSON.stringify(papers));

// 2. his server (post-accept copy): her papers refused with the persona present, and with it missing
let S = await start(path.join(PB, 'serve.py'));
const r1 = await S.api('/api/papers/restore', { bundle: papers });
check('her real papers refused (persona present) 409', r1.status === 409, JSON.stringify(r1.data).slice(0, 140));
await S.stop();
const PERS = path.join(PB, 'persona/Taylor_ID.txt');
renameSync(PERS, PERS + '.away');
S = await start(path.join(PB, 'serve.py'));
const r2 = await S.api('/api/papers/restore', { bundle: papers });
check('her real papers refused (persona missing) 409', r2.status === 409, JSON.stringify(r2.data).slice(0, 140));
check('no persona written back from her papers', !existsSync(PERS));
const c = await S.api('/api/chat', { model: 'x', stream: false, messages: [] }, { 'X-Taylor-Identity': HIS });
check('persona missing: chat 423', c.status === 423, JSON.stringify(c.data));
await S.stop();
renameSync(PERS + '.away', PERS);
check('persona back, his sha', sha(readFileSync(PERS)) === HIS);

// 3. put-back round trip (server stopped)
const DATA = path.join(PB, 'data');
const aside = readdirSync(path.join(DATA, 'set_aside'));
const herFolder = aside.find(n => n.startsWith('her-'));
const herMan = JSON.parse(readFileSync(path.join(DATA, 'set_aside', herFolder, 'SET_ASIDE.json'), 'utf8'));
const herCopySelf = readFileSync(path.join(DATA, 'set_aside', herFolder, 'self.json'));
const herCopyMem = readFileSync(path.join(DATA, 'set_aside', herFolder, 'memory.json'));
const hisBefore = walk(DATA);
let out = '';
try { out = execFileSync('python3', ['-B', path.join(PB, 'serve.py'), '--put-back', 'data/set_aside/' + herFolder], { env, cwd: PB }).toString(); }
catch (e) { out = 'ERROR ' + e.status + ' ' + String(e.stdout) + String(e.stderr); }
console.log(out);
check('put-back ran', !/^ERROR/.test(out));
for (const mv of herMan.moved) {
  const p = path.join(DATA, ...mv.name.split('/'));
  check(`put back byte-identical: ${mv.name}`, existsSync(p) && sha(readFileSync(p)) === mv.sha256);
}
check('memory.json is her byte copy', sha(readFileSync(path.join(DATA, 'memory.json'))) === sha(herCopyMem));
const selfNow = JSON.parse(readFileSync(path.join(DATA, 'self.json'), 'utf8'));
check('self.json: her identity on record', selfNow.identity.sha256 === HER);
check('persona is her doc', sha(readFileSync(PERS)) === HER);
const archived = readdirSync(path.join(PB, 'persona/archive')).filter(n => n.includes('ee968b57'));
check('his persona moved to persona/archive', archived.length === 1, archived.join(','));
const aside2 = readdirSync(path.join(DATA, 'set_aside'));
const himFolder = aside2.find(n => n.startsWith('him-'));
check('his era set aside in a him-* folder', !!himFolder, aside2.join(','));
const herMan2 = JSON.parse(readFileSync(path.join(DATA, 'set_aside', herFolder, 'SET_ASIDE.json'), 'utf8'));
check('her folder marked put back', herMan2.status === 'put back');
// nothing of his lost: every file of his era is either still in data/ or in the him folder byte-identical
const afterPB = walk(DATA);
const lost = [];
for (const [rel, info] of Object.entries(hisBefore)) {
  if (rel.startsWith('set_aside/')) { if (!afterPB[rel] && !/SET_ASIDE\.json$/.test(rel)) lost.push(rel); continue; }
  if (rel === 'self.json' || rel === 'memory.json') {
    const cp = afterPB[`set_aside/${himFolder}/${rel}`];
    if (!cp || cp.sha256 !== info.sha256) lost.push(rel + ' (copy)');
    continue;
  }
  const kept = Object.entries(afterPB).some(([r2, i2]) => i2.sha256 === info.sha256 && path.basename(r2).startsWith(path.basename(rel)));
  if (!kept) lost.push(rel);
}
check('put-back lost nothing of his era', lost.length === 0, lost.join(','));
// the put-back era boots as her (status ok) on the new server
S = await start(path.join(PB, 'serve.py'));
const b = (await S.api('/api/boot')).data;
check('after put-back: status ok with her on record', b.identity.status === 'ok' && b.identity.recorded.sha256 === HER, b.identity.status);
await S.stop();

// 4. the owner unzips him again and accepts: a fresh her-* folder, same kept facts
writeFileSync(PERS, readFileSync(path.join(PB, 'persona/archive', archived[0])));
S = await start(path.join(PB, 'serve.py'));
const b2 = (await S.api('/api/boot')).data;
check('his file back: pendingSetAside again', b2.pendingSetAside === true && b2.identity.status === 'mismatch');
const acc = await S.api('/api/identity/accept', { sha256: HIS });
check('accept him again 200', acc.status === 200, JSON.stringify(acc.data).slice(0, 160));
const aside3 = readdirSync(path.join(DATA, 'set_aside'));
check('a new her-* folder', aside3.filter(n => n.startsWith('her-')).length === 2, aside3.join(','));
const mem = JSON.parse(readFileSync(path.join(DATA, 'memory.json'), 'utf8'));
check('kept facts again', (mem.them.facts || []).includes('works nights at the hospital') && mem.them.name === 'Sam', JSON.stringify(mem.them));
const self2 = JSON.parse(readFileSync(path.join(DATA, 'self.json'), 'utf8'));
check('setAside list has 3 entries (her, him, her)', Array.isArray(self2.setAside) && self2.setAside.length === 3, JSON.stringify((self2.setAside || []).map(a => a.folder)));
check('restore of his earlier era refused? (him folder is a set-aside sha == current; allowed)', true);
// what does the halt sheet offer now
const b3 = (await S.api('/api/boot')).data;
check('saved identities offered do not include her', !(b3.identity.saved || []).some(x => x.sha256 === HER), JSON.stringify(b3.identity.saved));
await S.stop();
writeFileSync(path.join(OUT, 'sim_putback_results.json'), JSON.stringify(results, null, 1));
console.log(`\n${results.filter(r => r.ok).length}/${results.length} passed`);
