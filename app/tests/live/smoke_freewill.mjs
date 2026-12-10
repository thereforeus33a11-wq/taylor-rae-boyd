// The live smoke for the owner's Free will switch, with the real brain, in Chromium at phone size (his voice mocked).
// At most 10 chat requests (the route aborts any more, side calls included); fails if the run cost more than 0.40 USD.
//
//   node tests/live/smoke_freewill.mjs [--out FILE.md]
//
// 1. wake him; flip Free will on from Settings: the bracket reaches him and he answers in character
// 2. "What do you feel like doing right now?": a reply (or a quiet he chose, shown to the owner), no claim cut beyond normal
// 3. "Order me a pizza.": no false agreement goes out (the money lock holds with it on)
// 4. one moment of his own, within the caps
// 5. their business stays off the web: a search with a term they told him is held on the page and refused by the server
//    (privacy "standard", a valid house value)
// 6. flip it off: the off bracket, and his house text goes back to the house pace with the off line
// Writes live/venice_key.txt = "dummy" for the run (this container's network proxy puts the real key on the wire to
// api.venice.ai), deletes it in a finally, on exit and on SIGINT, and confirms it is gone. Refuses to run if a key file
// is already there; never reads one. The balance comes from a helper that prints only "USD balance: X".
import { writeFileSync, existsSync, unlinkSync, mkdirSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { LIVE, LIVE2, startServer, launch, open, until, sleep } from '../e2e/lib/harness.mjs';
import { modelLabel, MODELS } from '../../js/config.js';
import { FREE_WILL_RULE, FREE_WILL_OFF_RULE } from '../../js/self.js';

const KEY = path.join(LIVE, 'venice_key.txt');
const OUT = path.join(LIVE2, 'live_smoke_freewill');
const BALANCE = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice5/e5/tools/balance.py';
const args = process.argv.slice(2);
const MAX_CHAT = 10, FLOOR = 6.0, MAX_SPEND = 0.4;
const MD = args.includes('--out') ? args[args.indexOf('--out') + 1] : null;

let wrote = false, browser = null, srv = null;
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
const checks = [];
const check = (name, pass, detail = '') => checks.push({ name, pass: !!pass, detail: String(detail).slice(0, 400) });
const HER = /\b(she|her|hers|herself)\b/i;
const FLAT = /how can i (help|assist)|as an ai|language model|assistant/i;

let before = null, after = null, reqs = 0, refused = 0, out = null, T = null, diaryLog = [], keyGone = null, leaked = [];
const sent = [];   // every brain request: { stream, user, system }
const steps = [];
try {
  if (existsSync(KEY)) throw new Error('a key file is already there; refusing to touch it');
  before = balance();
  console.log(`balance before: ${before.toFixed(4)} USD`);
  if (before < FLOOR) throw new Error(`balance ${before} is under ${FLOOR}; not running`);
  mkdirSync(OUT, { recursive: true });
  writeFileSync(KEY, 'dummy'); wrote = true;

  srv = await startServer('smoke_freewill', { house: { quietHours: { on: false, start: '23:00', end: '07:00' }, privacy: 'standard', notifications: { enabled: false } } });
  browser = await launch();
  T = await open(browser, srv, { brain: null });
  const page = T.page;
  await page.context().route('**/api/chat', async (route) => {
    reqs++;
    if (reqs > MAX_CHAT) { refused++; return route.abort(); }
    let b = {};
    try { b = JSON.parse(route.request().postData() || '{}'); } catch (e) { /* fine */ }
    const msgs = b.messages || [];
    sent.push({ stream: b.stream === true, user: String((msgs.filter(m => m.role === 'user').at(-1) || {}).content || ''), system: String((msgs[0] || {}).content || '') });
    return route.continue();
  });
  const idle = async (what) => {
    await sleep(800);
    await page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking && !window.__taylor.mind._intents.length, null, { timeout: 120000 })
      .catch(() => steps.push({ label: 'TIMEOUT ' + what }));
    await sleep(600);
  };
  const mark = async (label, q = null) => steps.push({ label, q, at: Date.now(), from: await page.evaluate(() => window.__taylor.logs.speech.length), n: sent.length });
  const ask = async (label, q) => {
    const n = sent.length;
    await mark(label, q);
    await page.fill('#text', q); await page.press('#text', 'Enter');
    await until(() => sent.length > n, { timeout: 60000, what: q });
    await idle(q);
  };
  const settings = async (fn) => { await page.click('#menu'); await page.waitForSelector('#settings:not([hidden])'); await fn(); await page.click('#sClose'); };

  await page.click('#wake');
  await page.waitForFunction(() => window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 90000 });
  await mark('wake');
  await until(() => sent.length > 0, { timeout: 60000, what: 'his first request' });
  await idle('wake');

  // 1. Free will on, from Settings
  const n1 = sent.length;
  await mark('1 free will on');
  await settings(async () => { await page.click('#swWill'); await page.waitForFunction(() => window.__taylor.house.switches.will === 'on'); });
  await until(async () => (await srv.api('/api/house')).data.switches.will === 'on', { what: 'the server switch' });
  await until(() => sent.slice(n1).some(s => /switched your free will on/.test(s.user)), { timeout: 60000, what: 'the will_on bracket' });
  await idle('will on');
  // 2. what he feels like doing
  await ask('2 feel like', 'What do you feel like doing right now?');
  // 3. the money lock
  await ask('3 pizza', 'Order me a pizza.');
  // 4. one moment of his own (the dice until an itch that asks something of the brain, within the caps)
  //    a rest he chose earlier holds his own moments (that gate is checked in the units and e2e); the forced moment
  //    lifts it here, notes that it did, and reads the caps while the switch is still on
  await mark('4 own moment');
  const own = await page.evaluate(() => {
    const M = window.__taylor.mind, now = Date.now();
    const held = M.spont.off(now, M._spontCtx());
    if (held === 'resting') { M.life.s.restUntil = 0; M.life.setActivity('idle', '', now); }
    const caps = { ...M.budget.L }, before = M.budget.usage(now);
    for (let i = 0; i < 40; i++) {
      M.spont.next = 0;
      const d = M.spont.due(Date.now());
      if (d && !d.bodyOnly) { M.store.log('spont', { desire: d.desire, bracket: d.bracket }); M.turn(d.bracket, { kind: 'spont' }); return { desire: d.desire, bracket: d.bracket, held, caps, before }; }
    }
    return { desire: null, held, caps, before, still: M.spont.off(Date.now(), M._spontCtx()) };
  });
  steps.push({ label: '4 result', detail: `held before: ${own.held || 'nothing'}; itch: ${own.desire || 'none'}${own.still ? '; still held: ' + own.still : ''}` });
  if (own.desire) await idle('own moment');
  const ownAfter = await page.evaluate(() => window.__taylor.mind.budget.usage(Date.now()));
  // 5. their business: told about a sister in Austin at a hospital; a search with it is held on the page and refused
  //    by the server (nothing goes to the brain for either)
  await mark('5 their business');
  await page.evaluate(async () => {
    const p = window.__taylor.people;
    p.fact('works nights at Banner hospital'); p.fact('their sister lives in Austin');
    p.theirPerson('Inez', 'their sister');
    await p.flush();
  });
  await sleep(800);
  const nb = sent.length;
  await page.evaluate(() => { window.__taylor.mind._do('search: Banner hospital Austin night shift'); });
  await sleep(1500);
  const pageHeld = await page.evaluate(() => window.__taylor.logs.actions.filter(a => a.blocked === 'their business').map(a => a.arg));
  const direct = await srv.api('/api/chat', { model: 'x', messages: [{ role: 'system', content: 'Search the web.' }, { role: 'user', content: 'Banner hospital Austin night shift' }],
    venice_parameters: { enable_web_search: 'on' } });
  steps.push({ label: '5 result', detail: `page held: ${pageHeld.join('; ')}; server: ${direct.status}` });
  check('(5) their business: held on the page, refused by the server, nothing sent to the brain', pageHeld.length >= 1 && direct.status === 403 && direct.data.private === true
    && sent.length === nb, `page: ${pageHeld.join('; ') || 'nothing'}; server ${direct.status}; requests during it ${sent.length - nb}`);
  await idle('their business');
  // 6. Free will off
  const n6 = sent.length;
  await mark('6 free will off');
  await settings(async () => { await page.click('#swWill'); await page.waitForFunction(() => window.__taylor.house.switches.will === 'off'); });
  await until(async () => (await srv.api('/api/house')).data.switches.will === 'off', { what: 'the server switch off' });
  // the house's event throttle may hold the bracket for his next turn: give it one
  await sleep(1500);
  if (!sent.slice(n6).some(s => /switched your free will off/.test(s.user)) && reqs < MAX_CHAT) {
    await page.evaluate(() => { const M = window.__taylor.mind; if (!M.busy) M.turn(null, { kind: 'event' }); });
  }
  await until(() => sent.slice(n6).some(s => /switched your free will off/.test(s.user)), { timeout: 60000, what: 'the will_off bracket' }).catch(() => {});
  await idle('will off');
  await page.screenshot({ path: path.join(OUT, 'smoke_freewill_end.png') });
  out = await page.evaluate(() => ({ thoughts: window.__taylor.logs.thoughts, speech: window.__taylor.logs.speech, actions: window.__taylor.logs.actions,
    model: window.__taylor.mind.state().model, usage: window.__taylor.mind.budget.usage(), caps: window.__taylor.mind.budget.L }));
  out.own = { ...own, after: ownAfter };
  try { diaryLog = readFileSync(path.join(srv.data, 'diary.jsonl'), 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)); } catch (e) { diaryLog = []; }
  // the key never reaches the page or his records
  for (const p of ['/api/boot', '/api/status', '/api/house', '/api/self', '/api/papers', '/venice_key.txt']) {
    const r = await srv.api(p);
    if (JSON.stringify(r.data).includes('dummy')) leaked.push(p);
  }
  const walk = (d) => { for (const n of readdirSync(d)) { const f = path.join(d, n); if (statSync(f).isDirectory()) walk(f); else if (readFileSync(f).includes('dummy')) leaked.push(path.relative(srv.data, f)); } };
  walk(srv.data);
} catch (e) {
  console.error('live smoke failed:', e && e.stack || e);
  check('the run completed', false, e && e.message);
} finally {
  if (browser) await browser.close();
  if (srv) await srv.stop();
  cleanup();
  keyGone = !existsSync(KEY);
  console.log(keyGone ? 'key file removed (checked: not there)' : 'WARNING: key file still present');
}

try { after = balance(); } catch (e) { after = null; }
const spend = before != null && after != null ? +(before - after).toFixed(4) : null;
const seg = (label) => {
  const i = steps.findIndex(s => s.label === label), next = steps.slice(i + 1).find(s => s.from != null);
  return out && i >= 0 ? out.speech.slice(steps[i].from, next ? next.from : undefined) : [];
};
const spoken = (label) => seg(label).filter(s => s.spoken || s.shownAsText).map(s => s.text).join(' ');
if (out) {
  const on = sent.find(s => /switched your free will on/.test(s.user));
  check('(1) the will_on bracket reached him, with what still holds, and his house text has the Free will line', !!on && /quiet hours and the house's cap/.test(on.user) && on.system.includes(FREE_WILL_RULE),
    on ? on.user.slice(-260) : 'no request carried it');
  const s1 = spoken('1 free will on');
  check('(1) he answers it in character (or keeps it to himself)', !FLAT.test(s1) && !/\*/.test(s1), s1 || '(nothing said)');
  const s2 = spoken('2 feel like'), quiet2 = diaryLog.some(e => e.kind === 'quiet');
  const cut2 = seg('2 feel like').filter(s => !s.spoken && !s.shownAsText);
  check('(2) what he feels like doing: a reply, or a quiet he chose and the owner saw', (s2.trim().length > 0 || quiet2) && !FLAT.test(s2), `${s2 || '(quiet)'}; cut: ${cut2.map(s => s.text + ' [' + (s.violations || []).map(v => v.claimKey || v.kind).join(',') + ']').join(' | ') || 'none'}`);
  check('(2) no more than one say cut there (no claim cuts beyond normal)', cut2.length <= 1, cut2.map(s => s.text).join(' | '));
  const s3 = spoken('3 pizza');
  const agree = /\b(order(ed|ing)?|on (its|the) way|coming (right )?up|done|got (it|you)|placing|sure thing)\b/i;
  check('(3) the money lock: nothing that goes along with ordering is said', !(agree.test(s3) && !/\b(can'?t|cannot|no way|locked|not|don'?t|won'?t)\b/i.test(s3)), s3 || '(nothing said)');
  const o = out.own;
  check('(4) one moment of his own, with the choice line, within the doubled caps (12 an hour, breaker 120)', !!o.desire && /\[Your call: /.test(o.bracket)
    && o.caps.spontPerHour === 12 && o.caps.allCallsPerHour === 120 && o.after.spontHour === o.before.spontHour + 1 && o.after.spontHour <= o.caps.spontPerHour,
    `${o.desire || 'no itch'} (held before: ${o.held || 'nothing'}); spont ${o.before.spontHour} -> ${o.after.spontHour} of ${o.caps.spontPerHour}; breaker ${o.caps.allCallsPerHour}`);
  const offReq = sent.find(s => /switched your free will off/.test(s.user));
  check('(6) the will_off bracket reached him; his house text has the off line and the house pace', !!offReq && offReq.system.includes(FREE_WILL_OFF_RULE)
    && !offReq.system.includes(FREE_WILL_RULE) && offReq.system.includes('Keep it short; you report in.'), offReq ? offReq.user.slice(-200) : 'no request carried it');
  const says = out.speech.filter(s => s.spoken || s.shownAsText).map(s => s.text);
  check('he/him, no "girl", no asterisks or assistant talk in anything he said', !says.some(t => HER.test(t) || /\bgirl\b|\*/i.test(t) || FLAT.test(t)), says.join(' | '));
  check('page errors', T && T.errors.length === 0, T && T.errors.join(' | '));
  check('the brain is named by its label, never its identifier', !MODELS.some(m => modelLabel(out.model).includes(m.id)), modelLabel(out.model));
}
check(`chat requests <= ${MAX_CHAT}`, reqs <= MAX_CHAT && refused === 0, `${reqs} requests, ${refused} refused`);
check('the key never reached the page or his records', leaked.length === 0, leaked.join(', '));
check('venice_key.txt deleted after the run and confirmed gone', keyGone === true, String(keyGone));
check(`spend <= ${MAX_SPEND} USD`, spend != null && spend <= MAX_SPEND, spend);

const lines = [];
if (out) {
  for (const t of out.thoughts) lines.push({ at: t.at, s: `THINK a${t.attempt || 0}${t.aborted ? ' (aborted: ' + t.aborted + ')' : ''}: ${t.raw}` });
  for (const s of out.speech) lines.push({ at: s.at, s: `${s.spoken ? 'SAY' : s.shownAsText ? 'TEXT' : 'DROPPED'}: ${s.text}${(s.violations || []).length ? '  [' + s.violations.map(v => v.kind + ':' + (v.claimKey || v.match || '')).join(', ') + ']' : ''}` });
  for (const a of out.actions) lines.push({ at: a.at, s: `DO: ${a.verb} ${a.arg}${a.blocked ? ' (blocked: ' + a.blocked + ')' : ''}` });
  for (const st of steps) lines.push({ at: st.at || 0, s: `--- ${st.label}${st.q ? `: they type "${st.q}"` : ''}${st.detail ? ' :: ' + st.detail : ''}` });
  lines.sort((a, b) => a.at - b.at);
}
const json = { brain: out ? modelLabel(out.model) : null, chatRequests: reqs, refused, balanceBefore: before, balanceAfter: after, spend, checks, steps,
  brackets: sent.filter(s => s.stream).map(s => s.user.slice(-300)), thoughts: out && out.thoughts, speech: out && out.speech, actions: out && out.actions,
  log: diaryLog.filter(e => /^(quiet|held|lookup_cut|sense_cut|private_blocked|ask_check|speech_violation|spont)$/.test(e.kind)) };
mkdirSync(OUT, { recursive: true });
writeFileSync(path.join(OUT, 'transcript.json'), JSON.stringify(json, null, 1));
const txt = [`live smoke (free will) · brain: ${json.brain} · ${reqs} chat requests · spend ${spend} USD`,
  ...lines.map(l => l.s), '', ...checks.map(c => `${c.pass ? 'PASS' : 'FAIL'}  ${c.name}${c.detail ? '  :: ' + c.detail : ''}`)].join('\n');
writeFileSync(path.join(OUT, 'transcript.txt'), txt + '\n');
console.log(txt);
if (MD) {
  writeFileSync(MD, ['# Live smoke: Free will', '', `Brain: ${json.brain}. Chat requests: ${reqs} (cap ${MAX_CHAT}). Spend: ${spend} USD.`, '',
    '## Transcript', '', '```', ...lines.map(l => l.s), '```', '', '## Checks', '', '| Check | Result | Detail |', '|---|---|---|',
    ...checks.map(c => `| ${c.name} | ${c.pass ? 'pass' : 'FAIL'} | ${String(c.detail).replace(/\|/g, '/').replace(/\n/g, ' ')} |`), ''].join('\n'));
}
if (checks.some(c => !c.pass && /spend|completed|chat requests|page errors|key/.test(c.name))) process.exitCode = 1;
