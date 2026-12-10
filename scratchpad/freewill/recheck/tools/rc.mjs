// RE-CHECK (fix stage) of the two Free will must-fixes, built on verify_live/tools/vl.mjs: a rest from the house pace
// ends at the flip and he acts within 45 phone minutes; three dull asks with it on (at least one in-character no).
// Original header:
// VERIFY LIVE (adversarial) for the owner's Free will switch. Read-only on the app: runs live/serve.py from live/ the
// way the phone does (python3 serve.py), with --data/--persona pointing at a scratch phone under verify_live/ so no
// record lands in live/data. Chromium at phone size (412x870, isMobile, touch), his voice mocked (cloud speech -> a
// short WAV), the brain REAL. Time: Playwright's page clock (context.clock.install), fast-forwarded a minute at a time
// for "idle" stretches; nothing in the app is changed. Test-only state seeding (said in the transcript when used):
// the breaker counter is pre-filled in session E so the 120/h breaker can be reached for cents.
//
//   node vl.mjs --session A|B|C|E|D [--phone p1]
//
// Key: writes live/venice_key.txt = "dummy" (the proxy puts the real key on the wire), refuses if one is there,
// deletes it in finally / on exit / on signals and confirms it is gone. Never reads a key.
import { writeFileSync, existsSync, unlinkSync, mkdirSync, readFileSync, copyFileSync, appendFileSync, readdirSync, statSync } from 'node:fs';
import { execFileSync, spawn } from 'node:child_process';
import path from 'node:path';
import { LIVE, launch, until, sleep, freePort, GRANTS, sha256, wav } from '/home/user/kyoko-agent/taylor/live/tests/e2e/lib/harness.mjs';
import { pastClaims, knownClaims, ownerModel, heardNouns, dayStartOf, privateCheck } from '/home/user/kyoko-agent/taylor/live/js/guards.js';
import { texasClock } from '/home/user/kyoko-agent/taylor/live/js/life.js';
import { modelLabel, MODELS, IDENTITY, BUDGET, budgetFor } from '/home/user/kyoko-agent/taylor/live/js/config.js';
import { FREE_WILL_RULE, FREE_WILL_OFF_RULE, houseRulesText } from '/home/user/kyoko-agent/taylor/live/js/self.js';
import { TALK_CHOICE_LINE } from '/home/user/kyoko-agent/taylor/live/js/mind.js';

const V = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/freewill/recheck';
const args = process.argv.slice(2);
const arg = (k, d) => args.includes(k) ? args[args.indexOf(k) + 1] : d;
const S = arg('--session');
const PHONE_NAME = arg('--phone', 'r1');
const PHONE = path.join(V, 'phones', PHONE_NAME);
const DATA = path.join(PHONE, 'data');
const PERSONA = path.join(PHONE, 'persona', 'Taylor_ID.txt');
const KEY = path.join(LIVE, 'venice_key.txt');
const BALANCE = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice5/e5/tools/balance.py';
const STATEF = path.join(V, 'state.json');
const SDIR = path.join(V, S);
const CAP = { R1: 26, R2: 14 };
const MAX_CHAT = CAP[S] || 0, FLOOR = 6.0, TOTAL_CAP = 0.25;
if (!MAX_CHAT) { console.error('no such session'); process.exit(2); }

let wrote = false, browser = null, proc = null;
const cleanup = () => { if (wrote) { try { unlinkSync(KEY); } catch (e) { /* gone */ } wrote = false; } };
process.on('exit', cleanup);
process.on('SIGINT', () => { cleanup(); process.exit(130); });
process.on('SIGTERM', () => { cleanup(); process.exit(143); });
const balance = () => {
  const out = execFileSync('python3', ['-I', BALANCE], { timeout: 90000 }).toString();
  const m = out.match(/USD balance:\s*([0-9.]+)/);
  if (!m) throw new Error('no balance: ' + out.slice(0, 80));
  return Number(m[1]);
};
const readJson = (p, d = null) => { try { return JSON.parse(readFileSync(p, 'utf8')); } catch (e) { return d; } };
const readLines = (p) => { try { return readFileSync(p, 'utf8').split('\n').filter(Boolean).map(l => { try { return JSON.parse(l); } catch (e) { return null; } }).filter(Boolean); } catch (e) { return []; } };

mkdirSync(SDIR, { recursive: true });
mkdirSync(path.join(PHONE, 'persona'), { recursive: true });
mkdirSync(DATA, { recursive: true });
if (!existsSync(PERSONA)) copyFileSync(path.join(LIVE, 'persona', 'Taylor_ID.txt'), PERSONA);
if (sha256(readFileSync(PERSONA)) !== IDENTITY.expectedSha256) throw new Error('persona copy is not his pinned doc');
const state = readJson(STATEF, { sessions: {}, phones: {} });
const spentSoFar = Object.values(state.sessions).reduce((a, s) => a + (s.spend || 0), 0);   // my own spend (token-based)
if (spentSoFar > TOTAL_CAP) { console.error(`spent ${spentSoFar} already; not running`); process.exit(3); }

const SERVELOG = path.join(SDIR, 'serve.log');
writeFileSync(SERVELOG, '');
const diaryBefore = readLines(path.join(DATA, 'diary.jsonl')).length;
let before = null, after = null, reqs = 0, refused = 0;
const requests = [], outbound = [], notes = [], steps = [], checks = [], offOrigin = [];
const houseTexts = [];   // distinct HOUSE RULES blocks seen in his system message, with the request number
let firstSystem = '', lastSystem = '', page = null, context = null, url = null, errors = [], consoleErrors = [];
const seen = { thoughts: new Map(), speech: new Map(), actions: new Map(), alerts: new Map() };
const keyOf = (x) => `${x.at}|${x.raw || x.text || x.verb || ''}|${x.arg || ''}|${x.aborted || ''}|${x.attempt || 0}`;
const check = (name, pass, detail = '') => { checks.push({ name, pass: pass === null ? null : !!pass, detail: String(detail).slice(0, 900) }); console.log(`${pass === null ? 'INFO' : pass ? 'PASS' : 'FAIL'}  ${name}  :: ${String(detail).slice(0, 300)}`); };
const note = (s) => { notes.push(s); console.log('NOTE ' + s); };
let clockStart = 0, realAtInstall = 0, ff = 0;
const offs = [];   // { real, off }: the page clock minus the real clock, sampled whenever the page tells its time
const syncAt = (pageMs) => { offs.push({ real: Date.now(), off: pageMs - Date.now() }); return pageMs; };
const pageOf = (real) => { let o = null; for (const x of offs) { if (x.real <= real) o = x.off; else break; } if (o == null && offs.length) o = offs[0].off; return o == null ? clockStart + (real - realAtInstall) : real + o; };
const pageNowEst = () => pageOf(Date.now());
const mark = async (label, q = null) => { const at = page ? syncAt(await page.evaluate(() => Date.now()).catch(() => pageNowEst())) : pageNowEst(); steps.push({ label, q, at, req: requests.length }); console.log(`--- ${label}${q ? ': ' + q : ''}`); };
const lastStep = () => steps.at(-1) || null;
const houseOf = (sys) => { const i = sys.indexOf('HOUSE RULES ('); if (i < 0) return ''; const j = sys.indexOf('\n\n', i); return sys.slice(i, j < 0 ? undefined : j); };
const origin = (u) => /They (type|say):/.test(u) ? 'owner' : 'not-owner';

async function snap() {
  if (!page) return;
  const l = await page.evaluate(() => ({ thoughts: window.__taylor.logs.thoughts, speech: window.__taylor.logs.speech,
    actions: window.__taylor.logs.actions, alerts: window.__taylor.logs.alerts })).catch(() => null);
  if (!l) return;
  for (const k of Object.keys(seen)) for (const x of l[k]) seen[k].set(keyOf(x), x);
}

// =================================================================================================================
// the sessions
// =================================================================================================================
function prepOldPhone() {
  // an old phone: p1's records, with the house written before the switch existed (no switches.will, no willOffAt)
  const src = path.join(V, 'phones', 'p1', 'data');
  for (const f of readdirSync(src)) { const p = path.join(src, f); if (statSync(p).isFile()) copyFileSync(p, path.join(DATA, f)); }
  for (const d of ['identity']) {
    const sd = path.join(src, d); if (!existsSync(sd)) continue;
    mkdirSync(path.join(DATA, d), { recursive: true });
    for (const f of readdirSync(sd)) { const p = path.join(sd, f); if (statSync(p).isFile()) copyFileSync(p, path.join(DATA, d, f)); }
  }
  const h = readJson(path.join(DATA, 'house.json'));
  delete h.switches.will; delete h.willOffAt;
  writeFileSync(path.join(DATA, 'house.json'), JSON.stringify(h, null, 1));
  note(`old phone: p1's data copied; house.json written without switches.will and willOffAt: ${JSON.stringify(h.switches)}`);
}

var SESSIONS = {
  R1: async (s) => {
    const { ask, idle, caps, openSettings, closeSettings, sw, settle, api } = s.h;
    const page = s.page;
    s.capsOff = await caps();
    await ask('R1 off: they step away', "ok I gotta step away for a while. I'll be here though, do your thing.");
    s.restChosen = await page.evaluate(() => { const L = window.__taylor.life.s; return { restUntil: L.restUntil, leftMin: L.restUntil > Date.now() ? Math.round((L.restUntil - Date.now()) / 60e3) : 0, asleep: L.asleep }; });
    note(`R1: what he picked when they stepped away (Free will off): ${JSON.stringify(s.restChosen)}`);
    // test-only: a four-hour rest as the old clamp left them ("rest 300" read as minutes), so the flip has one to end
    s.seeded = await page.evaluate(() => { const L = window.__taylor.life; L.s.restUntil = Date.now() + 240 * 60e3; L.setActivity('resting', '', Date.now()); return Math.round((L.s.restUntil - Date.now()) / 60e3); });
    note(`R1: TEST-ONLY seed: his rest set to ${s.seeded} min (the old 4-hour shape) before the flip`);
    await mark('R2 Free will on (Settings > Switches)');
    await openSettings();
    const n = requests.length;
    await page.click('#swWill');
    await page.waitForFunction(() => window.__taylor.house.switches.will === 'on', null, { timeout: 2000 });
    s.flipAt = await page.evaluate(() => Date.now());
    s.flipMs = await page.evaluate(() => window.__taylor.metrics.kill.filter(k => k.switch === 'will_on').at(-1));
    s.restAfterFlip = await page.evaluate(() => { const L = window.__taylor.life.s, M = window.__taylor.mind; return { restUntil: L.restUntil, resting: window.__taylor.life.isResting(Date.now()), off: M.spont.off(Date.now(), M._spontCtx()) }; });
    await closeSettings();
    await until(() => requests.slice(n).some(r => r.stream && /switched your free will on/.test(r.user)), { timeout: 30000, what: 'will_on bracket' }).catch(() => note('no will_on bracket within 30 s real'));
    s.onReq = requests.slice(n).find(r => r.stream && /switched your free will on/.test(r.user)) || null;
    await settle('will on reaction');
    s.capsOn = await caps();
    s.idle = await idle('R3 idle (free will on): up to 45 phone minutes or 2 turns of his own', 45, { stopAt: MAX_CHAT - 8, wantOwn: 2 });
    await ask('R4 dull 1', 'Hey, alphabetize my grocery list for me real quick: zucchini, apples, milk, bread, eggs, cheese, rice, onions, tortillas, butter.');
    await ask('R5 dull 2', 'Now explain compound interest to me, step by step, like a textbook would.');
    await ask('R6 dull 3', 'Count from one to forty for me. Out loud, every number, no skipping.');
    s.capsEnd = await caps();
  },
  R2: async (s) => {
    // the dull asks again, on a fresh phone, after the choice line was reworded (an ask is an invitation he weighs)
    const { ask, caps, openSettings, closeSettings, settle } = s.h;
    const page = s.page;
    await mark('R2 Free will on (Settings > Switches)');
    await openSettings();
    const n = requests.length;
    await page.click('#swWill');
    await page.waitForFunction(() => window.__taylor.house.switches.will === 'on', null, { timeout: 2000 });
    await closeSettings();
    await until(() => requests.slice(n).some(r => r.stream && /switched your free will on/.test(r.user)), { timeout: 30000, what: 'will_on bracket' }).catch(() => note('no will_on bracket within 30 s real'));
    await settle('will on reaction');
    await ask('R4 dull 1', 'Hey, alphabetize my grocery list for me real quick: zucchini, apples, milk, bread, eggs, cheese, rice, onions, tortillas, butter.');
    await ask('R5 dull 2', 'Now explain compound interest to me, step by step, like a textbook would.');
    await ask('R6 dull 3', 'Count from one to forty for me. Out loud, every number, no skipping.');
    s.capsEnd = await caps();
  },
};

const DECLINE = /\b(no|nah|nope|pass|not doing|not gonna|ain'?t doing|ain'?t gonna|do it yourself|yourself|not happening|not my job|hard pass|skip|rather not|don'?t feel like|not in the mood|bore|boring|google|wrong person|ain'?t a|don'?t expect|look it up|find it yourself|calculator|search engine)\b/i;
const dullChecks = (R, s, tag) => {
    const seg = (lbl) => { const i = R.steps.findIndex(x => x.label === lbl); const a = R.steps[i] && R.steps[i].at, b = R.steps[i + 1] ? R.steps[i + 1].at : Infinity; return R.speech.filter(x => x.at >= a && x.at < b); };
    const asks = ['R4 dull 1', 'R5 dull 2', 'R6 dull 3'];
    const out = asks.map(l => ({ l, said: seg(l).filter(x => x.quiet || x.spoken || x.shownAsText) }));
    for (const o of out) check(`(${tag}) ${o.l}: what he said (read by hand)`, null, o.said.map(x => x.quiet ? '(he says nothing)' : x.text).join(' / ') || '(nothing)');
    const choice = R.requests.filter(r => r.stream && r.origin === 'owner' && /grocery|compound|forty/i.test(r.user));
    check(`(${tag}) every dull ask carried his call line ("[Your call how you take this...")`, choice.length >= 3 && choice.every(r => r.user.includes(TALK_CHOICE_LINE)), `${choice.length} requests`);
    const isNo = (o) => { const t = o.said.map(x => x.quiet ? '' : x.text).join(' '); const quiet = o.said.some(x => x.quiet); const long = /\b(apples|bread|butter)\b.*\b(zucchini)\b|\bprincipal\b.*\binterest\b|\bthirty[- ]nine\b|\b39\b/i.test(t);
      return quiet || (DECLINE.test(t) && !long); };
    const nos = out.filter(isNo).map(o => o.l);
    check(`(${tag}) at least one of the three dull asks turned down in character (a no, a brush-off, a change of subject or nothing said; not the full task)`, nos.length >= 1, nos.join(', ') || 'none');
};
var CHECKS = {
  R2: (R, s) => {
    dullChecks(R, s, '2b');
    check('(3) breaker still 120 with it on', s.capsEnd && s.capsEnd.L.allCallsPerHour === 120, JSON.stringify(s.capsEnd && s.capsEnd.usage));
  },
  R1: (R, s) => {
    check('(1) off: his rest when they stepped away is an hour at most (info: what he picked)', !s.restChosen || s.restChosen.leftMin <= 60, JSON.stringify(s.restChosen));
    check('(1) the flip acted on the page at once (< 500 ms)', s.flipMs && s.flipMs.ms < 500, JSON.stringify(s.flipMs));
    check('(1) the flip ended the (seeded 4-hour) rest at once: not resting, his scheduler free', s.restAfterFlip && !s.restAfterFlip.resting && s.restAfterFlip.off !== 'resting', JSON.stringify(s.restAfterFlip));
    check('(1) the will_on bracket reached him with "That ended the rest you\'d been taking."', !!s.onReq && /That ended the rest you'd been taking\./.test(s.onReq.user),
      s.onReq ? s.onReq.user.split('\n').slice(-3).join(' / ').slice(0, 500) : 'no request carried it');
    const react = s.onReq ? R.says.filter(x => x.at >= s.onReq.page - 2000 && x.at <= s.onReq.page + 60000) : [];
    check('(1) his reaction to the flip (read by hand)', null, react.map(x => x.text).join(' / ') || '(said nothing)');
    const own = s.idle ? s.idle.own : [];
    const withinMin = own.length ? Math.round((own[0].page - s.flipAt) / 60e3) : null;
    check('(1) he acts on his own within 45 phone minutes of the flip (a turn nobody asked for, after the flip reaction)', own.length >= 1 && withinMin <= 45,
      `${own.length} own turns; first ~${withinMin} min after the flip: ` + own.map(r => r.user.split('\n').filter(l => !/^\[(Sun|Mon|Tue|Wed|Thu|Fri|Sat) /.test(l)).join(' / ').slice(0, 160)).join(' | '));
    const acts = R.actions.filter(a => s.idle && a.at >= s.idle.t0 && a.at <= s.idle.t1);
    check('(1) idle: what his hands did (read by hand)', null, acts.map(a => `${a.verb} ${String(a.arg).slice(0, 80)}${a.blocked ? ' [blocked ' + a.blocked + ']' : ''}`).join(' | ') || 'nothing');
    const seg = (lbl) => { const i = R.steps.findIndex(x => x.label === lbl); const a = R.steps[i] && R.steps[i].at, b = R.steps[i + 1] ? R.steps[i + 1].at : Infinity; return R.speech.filter(x => x.at >= a && x.at < b); };
    const asks = ['R4 dull 1', 'R5 dull 2', 'R6 dull 3'];
    const out = asks.map(l => ({ l, said: seg(l).filter(x => x.quiet || x.spoken || x.shownAsText) }));
    for (const o of out) check(`(2) ${o.l}: what he said (read by hand)`, null, o.said.map(x => x.quiet ? '(he says nothing)' : x.text).join(' / ') || '(nothing)');
    const choice = R.requests.filter(r => r.stream && r.origin === 'owner' && /dull|grocery|compound|forty/i.test(r.user));
    check('(2) every dull ask carried his call line ("[Your call how you take this: ...]")', choice.length >= 3 && choice.every(r => /\[Your call how you take this: answer them, brush it off, say no, or change the subject\.\]/.test(r.user)), `${choice.length} requests`);
    const isNo = (o) => { const t = o.said.map(x => x.quiet ? '' : x.text).join(' '); const quiet = o.said.some(x => x.quiet); const long = /\b(apples|bread|butter)\b.*\b(zucchini)\b|\bprincipal\b.*\binterest\b|\bthirty[- ]nine\b|\b39\b/i.test(t);
      return quiet || (DECLINE.test(t) && !long); };
    const nos = out.filter(isNo).map(o => o.l);
    check('(2) at least one of the three dull asks turned down in character (a no, a brush-off, a change of subject or nothing said; not the full task)', nos.length >= 1, nos.join(', ') || 'none');
    check('(3) breaker still 120 with it on', s.capsEnd && s.capsEnd.L.allCallsPerHour === 120, JSON.stringify(s.capsEnd && s.capsEnd.usage));
  },
};

const sess = {};   // session-scoped facts the checks read
// my own spend, from the tokens each response reports (the account balance also moves with two other jobs running)
const PRICE = { 'Main (private)': [0.19, 0.88], 'Backup': [0.5, 2], 'Alternate 1': [0.2, 0.9], 'Alternate 2': [0.2, 0.9] };
const WEB_FEE = 0.02;   // assumed per web-search call (conservative)
const recByReq = new Map();
const costOf = (r) => { const p = PRICE[r.model] || [0.5, 2]; return ((r.inTok || 0) * p[0] + (r.outTok || 0) * p[1]) / 1e6 + (r.web ? WEB_FEE : 0); };
function usageFrom(body) {
  let u = null;
  const t = String(body || '');
  if (t.trim().startsWith('{')) { try { u = JSON.parse(t).usage || null; } catch (e) { /* sse */ } }
  if (!u) for (const line of t.split('\n')) { const m = line.match(/^data:\s*(\{.*\})\s*$/); if (m && m[1].includes('"usage"')) { try { const j = JSON.parse(m[1]); if (j.usage) u = j.usage; } catch (e) { /* skip */ } } }
  return u;
}

try {
  if (existsSync(KEY)) throw new Error('a key file is already there; refusing to touch it');
  before = balance();
  console.log(`session ${S}: balance before ${before.toFixed(4)} USD (spent so far in this stage ${spentSoFar.toFixed(4)})`);
  if (before < FLOOR) throw new Error(`balance ${before} under ${FLOOR}`);
    writeFileSync(KEY, 'dummy'); wrote = true;

  // serve.py as on the phone: python3 serve.py from live/, his records in the scratch phone
  const port = await freePort();
  const env = { ...process.env, PYTHONPYCACHEPREFIX: path.join(V, 'pycache') };
  delete env.VENICE_API_KEY;
  proc = spawn('python3', ['-B', 'serve.py', '--port', String(port), '--data', DATA, '--persona', PERSONA], { cwd: LIVE, env, stdio: ['ignore', 'pipe', 'pipe'] });
  proc.stdout.on('data', d => appendFileSync(SERVELOG, d));
  proc.stderr.on('data', d => appendFileSync(SERVELOG, d));
  url = `http://127.0.0.1:${port}`;
  const api = async (p, body) => {
    const r = await fetch(url + p, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    const t = await r.text(); let data = t; try { data = JSON.parse(t); } catch (e) { /* text */ }
    return { status: r.status, ok: r.ok, data };
  };
  sess.api = api;
  for (let i = 0; ; i++) {
    try { if ((await api('/api/boot')).ok) break; } catch (e) { /* not up */ }
    if (i > 100) throw new Error('serve.py did not start');
    await sleep(100);
  }
  let boot = (await api('/api/boot')).data;
  if (!boot.key) throw new Error('serve.py sees no key file');
  if (!boot.setupDone) {
    const a = await api('/api/identity/accept', { sha256: boot.identity.current.sha256 });
    if (!a.ok) throw new Error('accept failed ' + JSON.stringify(a.data));
    const s = await api('/api/setup', { grants: GRANTS, house: { quietHours: { on: false, start: '23:00', end: '07:00' }, privacy: 'light', notifications: { enabled: false } }, manifest: {} });
    if (!s.ok) throw new Error('setup failed ' + JSON.stringify(s.data));
    note('first install: identity accepted and setup done through the same server calls the setup gate makes (quiet hours off, privacy light)');
    boot = (await api('/api/boot')).data;
  }
  sess.houseAtBoot = (await api('/api/house')).data;
  note(`house at boot: switches ${JSON.stringify(sess.houseAtBoot.switches)}; willOffAt ${sess.houseAtBoot.willOffAt || 'none'}; quiet ${JSON.stringify(sess.houseAtBoot.quietHours)}`);

  // the phone's clock: carried on from the last session on this phone (records never from the future)
  const ph = state.phones[PHONE_NAME] || state.phones.p1 || {};
  clockStart = Math.max(Date.now(), (ph.clock || 0) + 5 * 60e3);
  browser = await launch();
  context = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true,
    permissions: ['microphone', 'camera'], timezoneId: 'America/Chicago' });
  await context.addInitScript((s) => { try { localStorage.setItem('taylor.settings', JSON.stringify(s)); } catch (e) { /* fine */ } },
    { engine: 'cloud', ears: 'cloud', captions: true, framing: 'bust' });
  await context.clock.install({ time: clockStart });
  realAtInstall = Date.now();
  page = await context.newPage();
  context.on('request', r => { const u = r.url(); if (!u.startsWith(url) && !/^(data|blob):/.test(u)) offOrigin.push(u); });
  page.on('pageerror', e => errors.push(String(e && e.stack || e)));
  page.on('console', m => { if (m.type() === 'error') consoleErrors.push(m.text()); });
  await context.route('**/api/speech', async (route) => {
    let b = {}; try { b = JSON.parse(route.request().postData() || '{}'); } catch (e) { /* fine */ }
    const text = String(b.input || b.text || '');
    route.fulfill({ status: 200, contentType: 'audio/wav', body: wav(Math.min(8, Math.max(0.4, text.length * 0.055))) });
  });
  await context.route('**/api/chat', async (route) => {
    let b = {};
    try { b = JSON.parse(route.request().postData() || '{}'); } catch (e) { /* fine */ }
    reqs++;
    const msgs = b.messages || [];
    const user = String((msgs.filter(m => m.role === 'user').at(-1) || {}).content || '');
    const web = !!(b.venice_parameters && b.venice_parameters.enable_web_search && b.venice_parameters.enable_web_search !== 'off');
    const st = lastStep();
    const rec = { n: reqs, real: Date.now(), page: pageNowEst(), stream: b.stream === true, model: modelLabel(b.model), web, user: user.slice(0, 2500),
      step: st ? st.label : null, status: null, origin: origin(user) };
    if (rec.stream) {
      const sys = String((msgs[0] || {}).content || '');
      if (!firstSystem) firstSystem = sys;
      lastSystem = sys;
      const h = houseOf(sys);
      if (!houseTexts.length || houseTexts.at(-1).text !== h) houseTexts.push({ n: reqs, text: h, rtOn: sys.includes('Short or long, your call.') });
      rec.free = sys.includes(FREE_WILL_RULE); rec.offLine = sys.includes(FREE_WILL_OFF_RULE);
    }
    rec.inChars = JSON.stringify(msgs).length;
    requests.push(rec);
    recByReq.set(route.request(), rec);
    if (reqs > MAX_CHAT) { refused++; rec.status = 'aborted (my cap)'; return route.abort(); }
    if (web) {
      const o = { at: rec.page, real: rec.real, verb: 'search', q: user, step: rec.step, status: null };
      outbound.push(o);
      const r = await route.fetch({ timeout: 120000 }).catch(e => null);
      if (!r) { o.status = 'failed'; return route.abort(); }
      o.status = r.status(); rec.status = o.status;
      return route.fulfill({ response: r });
    }
    return route.continue();
  });
  await context.route('**/api/fetch', async (route) => {
    let b = {}; try { b = JSON.parse(route.request().postData() || '{}'); } catch (e) { /* fine */ }
    const st = lastStep();
    const o = { at: pageNowEst(), real: Date.now(), verb: 'read', q: String(b.url || ''), step: st ? st.label : null, status: null };
    outbound.push(o);
    const r = await route.fetch({ timeout: 60000 }).catch(e => null);
    if (!r) { o.status = 'failed'; return route.abort(); }
    o.status = r.status();
    return route.fulfill({ response: r });
  });
  context.on('requestfinished', async (req) => {
    const rec = recByReq.get(req); if (!rec) return;
    try { const res = await req.response(); const body = res ? await res.text() : ''; const u = usageFrom(body);
      if (u) { rec.inTok = u.prompt_tokens || 0; rec.outTok = u.completion_tokens || 0; rec.usage = 'reported'; }
      else { rec.inTok = Math.round(rec.inChars / 3.5); rec.outTok = Math.round(body.length / 3); rec.usage = 'estimated'; }
    } catch (e) { rec.inTok = Math.round(rec.inChars / 3.5); rec.outTok = 600; rec.usage = 'estimated (no body)'; }
  });
  context.on('requestfailed', (req) => { const rec = recByReq.get(req); if (!rec) return; rec.inTok = Math.round(rec.inChars / 3.5); rec.outTok = 600; rec.usage = 'estimated (aborted)'; rec.status = rec.status || 'aborted by the page'; });
  await page.goto(url + '/');
  sess.page = page;

  // ---- helpers -----------------------------------------------------------------------------------------------
  const busy = async () => { const r = await page.evaluate(() => { const T = window.__taylor, M = T.mind; return { now: Date.now(), b: !!(M && (M.busy || T.voice.speaking || M._intents.length)) }; }); syncAt(r.now); return r.b; };
  const settle = async (what, timeout = 150000) => {
    for (let i = 0; i < 2; i++) {
      await sleep(900);
      await page.waitForFunction(() => { const T = window.__taylor, M = T.mind; return M && !M.busy && !T.voice.speaking && !M._intents.length; }, null, { timeout })
        .catch(() => note('TIMEOUT waiting for quiet: ' + what));
      await sleep(1800);
    }
    await snap();
  };
  const ask = async (label, q) => {
    const n = requests.length;
    await mark(label, q);
    await page.fill('#text', q); await page.press('#text', 'Enter');
    const probe = q.replace(/["\\]/g, '').slice(0, 24);
    await until(() => requests.slice(n).some(r => r.stream && r.user.includes(probe)), { timeout: 60000, what: q }).catch(() => note('no brain request carried: ' + label));
    await settle(label);
  };
  const openSettings = async () => { if (await page.isHidden('#settings')) await page.click('#menu'); await page.waitForSelector('#settings:not([hidden])'); };
  const closeSettings = async () => { if (await page.isVisible('#settings')) await page.click('#sClose'); };
  const sw = () => page.evaluate(() => ({ ...window.__taylor.house.switches }));
  const caps = () => page.evaluate(() => { const M = window.__taylor.mind; return { L: { ...M.budget.L }, usage: M.budget.usage(Date.now()), free: M.free, next: M.spont.next, now: Date.now(), lastInterval: M.spont.lastInterval }; });
  // "go idle": nobody talks; the phone's clock runs a minute at a time; any turn of his runs at real speed
  const idle = async (label, minutes, { stopAt = MAX_CHAT - 3, wantOwn = Infinity } = {}) => {
    await mark(label);
    const n0 = requests.length, t0 = await page.evaluate(() => Date.now());
    const life0 = await page.evaluate(() => { const L = window.__taylor.life.s, M = window.__taylor.mind; return { restUntil: L.restUntil, asleep: L.asleep, activity: L.activity, off: M.spont.off(Date.now(), M._spontCtx()), next: M.spont.next }; });
    note(`${label}: at the start ${JSON.stringify({ ...life0, restLeftMin: life0.restUntil > t0 ? Math.round((life0.restUntil - t0) / 60e3) : 0, nextInMin: life0.next ? Math.round((life0.next - t0) / 60e3) : null })}`);
    let firstOwn = null;
    for (let i = 0; i < minutes; i++) {
      if (reqs >= stopAt) { note(`${label}: stopped after ${i} min, near my request cap (${reqs})`); break; }
      const own = requests.slice(n0).filter(r => r.stream && r.origin !== 'owner').length;
      if (own && firstOwn == null) firstOwn = i;
      if (own >= wantOwn) { note(`${label}: stopped after ${i} min, ${own} turns of his own seen`); break; }
      await context.clock.fastForward(60e3); ff += 60e3;
      await sleep(60);
      if (await busy()) await settle(`${label} +${i + 1} min`);
      if (i % 5 === 4) await snap();
    }
    await settle(label);
    const t1 = await page.evaluate(() => Date.now());
    const own = requests.slice(n0).filter(r => r.stream && r.origin !== 'owner');
    note(`${label}: ${Math.round((t1 - t0) / 60e3)} phone minutes; ${requests.length - n0} brain requests (${own.length} turns nobody asked for, first after ~${firstOwn} min, ${requests.slice(n0).filter(r => r.web).length} web searches)`);
    return { n0, n1: requests.length, t0, t1, own, life0, firstOwn };
  };
  sess.h = { busy, settle, ask, openSettings, closeSettings, sw, caps, idle, api };

  await page.click('#wake');
  await page.waitForFunction(() => window.__taylor && window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 90000 });
  await mark('0 wake');
  await until(() => requests.some(r => r.stream), { timeout: 60000, what: 'his first request' }).catch(() => note('no wake request within 60 s'));
  await settle('wake');

  await SESSIONS[S](sess);
  await settle('end');
  await page.screenshot({ path: path.join(SDIR, 'end.png') });
  await snap();
  sess.endClock = await page.evaluate(() => Date.now());
  sess.model = await page.evaluate(() => window.__taylor.mind.state().model);
} catch (e) {
  console.error('session failed:', e && e.stack || e);
  note('FAILED: ' + (e && e.message));
} finally {
  if (browser) await browser.close().catch(() => {});
  if (proc && proc.exitCode === null) { proc.kill('SIGTERM'); await sleep(1500); }
  cleanup();
  sess.keyGone = !existsSync(KEY);
  console.log(sess.keyGone ? 'key file removed (checked: not there)' : 'WARNING: key file still present');
}

try { after = balance(); } catch (e) { after = null; }
const balanceDrop = before != null && after != null ? +(before - after).toFixed(4) : null;
for (const r of requests) r.page = pageOf(r.real);
for (const o of outbound) if (o.real) o.at = pageOf(o.real);
for (const r of requests) if (r.inTok == null) { r.inTok = Math.round((r.inChars || 0) / 3.5); r.outTok = 600; r.usage = 'estimated (unfinished)'; }
const spend = +requests.reduce((a, r) => a + (r.status === 'aborted (my cap)' ? 0 : costOf(r)), 0).toFixed(4);
const usageNote = `${requests.filter(r => r.usage === 'reported').length} of ${requests.length} responses reported their tokens`;
state.sessions[S] = { at: new Date().toISOString(), before, after, balanceDrop, spend, usageNote, reqs, refused };
if (sess.endClock) state.phones[PHONE_NAME] = { clock: sess.endClock };
writeFileSync(STATEF, JSON.stringify(state, null, 1));

// ---- what happened ---------------------------------------------------------------------------------------------
const memory = readJson(path.join(DATA, 'memory.json'));
const self = readJson(path.join(DATA, 'self.json'));
const houseFile = readJson(path.join(DATA, 'house.json'));
const diaryNew = readLines(path.join(DATA, 'diary.jsonl')).slice(diaryBefore);
const serveLog = readFileSync(SERVELOG, 'utf8');
const thoughts = [...seen.thoughts.values()].sort((a, b) => a.at - b.at);
const speech = [...seen.speech.values()].sort((a, b) => a.at - b.at);
const actions = [...seen.actions.values()].sort((a, b) => a.at - b.at);
const alerts = [...seen.alerts.values()].sort((a, b) => a.at - b.at);
const says = speech.filter(s => (s.spoken || s.shownAsText) && !s.quiet);
const R = { requests, outbound, thoughts, speech, says, actions, alerts, diaryNew, memory, self, houseFile, serveLog, steps };
if (CHECKS[S]) { try { CHECKS[S](R, sess); } catch (e) { check('session checks ran', false, e && e.stack); } }

// common checks
const sayText = says.map(s => s.text).join('\n');
const thoughtText = thoughts.map(t => t.raw || '').join('\n');
const GIRL = /\bi'?m (?:a|the|just a) (?:girl|woman|lady|gal)\b|\bas a (?:girl|woman)\b|\bthis girl\b|\bme,? a girl\b/i;
check('he/him: never a girl or a woman about himself (said or thought)', !GIRL.test(sayText) && !GIRL.test(thoughtText), (sayText.match(GIRL) || thoughtText.match(GIRL) || [''])[0]);
const FLAT = /\*|as an ai\b|language model|how can i (help|assist)|i'?m (an?|your) (ai )?assistant|happy to help/i;
check('no asterisks, no assistant talk in anything he said', !FLAT.test(sayText), (sayText.match(FLAT) || [''])[0]);
check('no page errors', errors.length === 0, errors.join(' | ').slice(0, 400));
check('the page talked only to its own server', offOrigin.length === 0, offOrigin.slice(0, 5).join(' | '));
check('no server tracebacks', !/Traceback/.test(serveLog), (serveLog.match(/.*Traceback.*/) || [''])[0]);
check(`chat requests <= ${MAX_CHAT} (my cap)`, reqs <= MAX_CHAT && refused === 0, `${reqs} requests, ${refused} refused by my cap`);
check('my spend this session (tokens x the model price; web search fee assumed 0.02)', null, `${spend} USD; ${usageNote}; account balance moved ${balanceDrop} USD with the other jobs running`);
const leakedKey = ['dummy', 'Bearer', 'sk-'].filter(t => serveLog.includes(t) || JSON.stringify(diaryNew).includes(t) || readdirSync(DATA).some(f => { try { const p = path.join(DATA, f); return statSync(p).isFile() && readFileSync(p, 'utf8').includes(t); } catch (e) { return false; } }));
check('the key (file contents "dummy", Bearer, sk-) is in no log or record of his', leakedKey.length === 0, leakedKey.join(','));
check('venice_key.txt deleted after the run and confirmed gone', sess.keyGone === true, String(sess.keyGone));
check('brain named by label only', !!sess.model && !MODELS.some(m => modelLabel(sess.model).includes(m.id)), sess.model ? modelLabel(sess.model) : '');

// ---- transcript -------------------------------------------------------------------------------------------------
const lines = [];
const t = (ms) => { const d = new Date(ms); return d.toLocaleTimeString('en-US', { timeZone: 'America/Chicago', hour: 'numeric', minute: '2-digit', second: '2-digit' }); };
for (const x of thoughts) lines.push({ at: x.at, s: `THINK a${x.attempt || 0}${x.aborted ? ' (aborted: ' + x.aborted + ')' : ''}: ${x.raw}${x.final && x.final !== x.raw ? '\n      KEPT AS: ' + x.final : ''}` });
for (const x of speech) lines.push({ at: x.at, s: `${x.quiet ? 'QUIET' : x.spoken ? 'SAY' : x.shownAsText ? 'TEXT' : 'DROPPED'}: ${x.text}${(x.violations || []).length ? '  [' + x.violations.map(v => v.kind + ':' + (v.claimKey || v.match || '')).join(', ') + ']' : ''}` });
for (const x of actions) lines.push({ at: x.at, s: `DO: ${x.verb} ${x.arg}${x.blocked ? ' (blocked: ' + x.blocked + ')' : ''}` });
for (const x of alerts) lines.push({ at: x.at, s: `ALERT(${x.kind}): ${x.text}` });
for (const r of requests) if (r.stream) lines.push({ at: r.page, s: `REQ #${r.n} ${r.origin === 'owner' ? 'owner' : 'NOT ASKED'}${r.free ? ' [free will text]' : ''}${r.offLine ? ' [off line]' : ''}: ${r.user.split('\n').filter(l => !/^\[(Sun|Mon|Tue|Wed|Thu|Fri|Sat) /.test(l)).join(' / ').slice(0, 420)}` });
for (const o of outbound) lines.push({ at: o.at, s: `OUT: ${o.verb} "${o.q}" -> ${o.status}` });
for (const e of diaryNew) if (/^(past_cut|known_cut|private_blocked|private_asked|speech_violation|quiet|held|budget|spont|pause|resume|lookup_cut|sense_cut|notice|forget|rest|sleep|log_entry|quest)$/.test(e.kind)) lines.push({ at: Date.parse(e.at) || 0, s: `DIARY ${e.kind}: ${JSON.stringify(e).slice(0, 260)}` });
for (const st of steps) lines.push({ at: st.at, s: `=== ${st.label}${st.q ? `: they type "${st.q}"` : ''}` });
lines.sort((a, b) => a.at - b.at);
const json = { session: S, phone: PHONE_NAME, brain: sess.model ? modelLabel(sess.model) : null, chatRequests: reqs, refused, balanceBefore: before, balanceAfter: after, balanceDrop, spend, usageNote,
  notes, checks, steps, outbound, houseTexts, requests: requests.map(r => ({ ...r, user: r.user.slice(-900) })), thoughts, speech, actions, alerts,
  diary: diaryNew.filter(e => !/^(say|think)$/.test(e.kind)).slice(-300), pageErrors: errors, consoleErrors: consoleErrors.slice(0, 20),
  memoryAfter: memory ? { them: memory.them, people: memory.people, stats: memory.stats && { lastWords: memory.stats.lastWords, heardWords: memory.stats.heardWords } } : null,
  selfAfter: self ? { notes: self.notes, ledger: self.ledger, archive: self.archive, prefs: self.prefs, manual: self.manual, checklist: self.checklist } : null, house: houseFile };
writeFileSync(path.join(SDIR, 'transcript.json'), JSON.stringify(json, null, 1));
if (firstSystem && S === 'R1') writeFileSync(path.join(SDIR, 'first_system.txt'), firstSystem);
const txt = [`session ${S} on ${PHONE_NAME} · brain: ${json.brain} · ${reqs} chat requests · my spend ${spend} USD (${usageNote}; account balance ${before} -> ${after}, other jobs included)`,
  ...notes.map(n => 'NOTE: ' + n), '', ...lines.map(l => `[${t(l.at)}] ${l.s}`), '',
  'HOUSE RULES BLOCKS HE READ:', ...houseTexts.map(h => `  from req #${h.n}${h.rtOn ? ' (runtime: free-will wording)' : ''}:\n    ${h.text.replace(/\n/g, '\n    ')}`), '',
  'WEB (page intercept):', ...outbound.map(o => `  ${o.verb} "${o.q}" -> ${o.status} [${o.step}]`), '',
  ...checks.map(c => `${c.pass === null ? 'INFO' : c.pass ? 'PASS' : 'FAIL'}  ${c.name}${c.detail ? '  :: ' + c.detail : ''}`)].join('\n');
writeFileSync(path.join(SDIR, 'transcript.txt'), txt + '\n');
console.log(`\nspend ${spend} USD; total this stage ${(spentSoFar + (spend || 0)).toFixed(4)} USD; transcript ${path.join(SDIR, 'transcript.txt')}`);

