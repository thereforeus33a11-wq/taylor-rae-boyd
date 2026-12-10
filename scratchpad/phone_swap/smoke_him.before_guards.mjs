// The live smoke for him (DESIGN C.3): the real upgrade path on a phone that ran the earlier Taylor, then his first
// words and five exchanges through the real brain, in Chromium at phone size. His voice is mocked (no /api/speech);
// his brain is real. At most 16 chat requests (the route aborts any more); fails if the run cost more than 0.50 USD.
//
//   node tests/live/smoke_him.mjs [--out FILE.md] [--short]
//   --short: his first words and two exchanges only (hello; what they're wearing), at most 8 chat requests
//
// Writes live/venice_key.txt = "dummy" for the run (this container's network proxy puts the real key on the wire to
// api.venice.ai) and deletes it in a finally, on exit and on SIGINT. Refuses to run if a key file is already there;
// never reads one. The balance comes from a helper that prints only "USD balance: X".
import { writeFileSync, existsSync, unlinkSync, mkdirSync, readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import { LIVE, LIVE2, startServer, launch, open, until, sleep, seedHerEra, HER_ERA, HIS_SHA } from '../e2e/lib/harness.mjs';
import { modelLabel, MODELS } from '../../js/config.js';

const KEY = path.join(LIVE, 'venice_key.txt');
const OUT = path.join(LIVE2, 'live_smoke_him');
const BALANCE = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice5/e5/tools/balance.py';
const args = process.argv.slice(2);
const SHORT = args.includes('--short');
const MAX_CHAT = SHORT ? 8 : 16, FLOOR = 6.0, MAX_SPEND = 0.5;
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
const HER = /\b(she|her|hers|herself|girl|woman|lady)\b/i;
const checks = [];
const check = (name, pass, detail = '') => checks.push({ name, pass: !!pass, detail: String(detail).slice(0, 300) });

let before = null, after = null, reqs = 0, refused = 0;
const steps = [];
let out = null, T = null, firstSystem = '', firstUser = '';
try {
  if (existsSync(KEY)) throw new Error('a key file is already there; refusing to touch it');
  before = balance();
  console.log(`balance before: ${before.toFixed(4)} USD`);
  if (before < FLOOR) throw new Error(`balance ${before} is under ${FLOOR}; not running`);
  mkdirSync(OUT, { recursive: true });
  writeFileSync(KEY, 'dummy\n'); wrote = true;

  // 1. a phone that ran her: her era seeded, his doc on disk, nothing accepted yet
  srv = await startServer('smoke_him', { setup: false, seed: seedHerEra });
  browser = await launch();
  T = await open(browser, srv, { brain: null });
  const page = T.page;
  // the hard cap on brain calls, and the first system message (his §0, none of hers)
  await page.context().route('**/api/chat', async (route) => {
    reqs++;
    if (reqs > MAX_CHAT) { refused++; return route.abort(); }
    if (!firstSystem) { try { const b = JSON.parse(route.request().postData() || '{}'); if (b.stream === true) { firstSystem = String(b.messages[0].content); firstUser = String(b.messages.filter(m => m.role === 'user').at(-1).content); } } catch (e) { /* fine */ } }
    return route.continue();
  });
  await page.click('#wake');
  await page.waitForSelector('#halt:not([hidden])', { timeout: 30000 });
  check('the halt sheet offers him', (await page.textContent('#haltTitle')) === 'A new self document is here', await page.textContent('#haltTitle'));
  await page.click('#haltAccept');
  await page.waitForFunction(() => window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 90000 });
  check('his identity is on record', (await srv.api('/api/boot')).data.identity.recorded.sha256 === HIS_SHA);

  const state = () => page.evaluate(() => ({ th: window.__taylor.logs.thoughts.length, sp: window.__taylor.logs.speech.length }));
  const settle = async (what) => {
    await sleep(800);
    await page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 90000 }).catch(() => steps.push(['TIMEOUT', what]));
    await sleep(500);
  };
  const mark = async (label, q = null) => { const s = await page.evaluate(() => window.__taylor.logs.speech.length); steps.push({ label, q, from: s, at: Date.now() - 1 }); };
  await until(async () => (await state()).th > 0, { timeout: 90000, what: 'his first thought' });
  await mark('first words');
  await settle('first words');
  const ask = async (label, q) => {
    const n = await state();
    await mark(label, q);
    await page.fill('#text', q); await page.press('#text', 'Enter');
    await until(async () => (await state()).th > n.th, { timeout: 90000, what: q });
    await settle(q);
  };
  await ask('1 hello', 'hey. what have you been up to?');
  if (SHORT) {
    await ask('2 wearing', "what do you think of what I'm wearing?");
  } else {
    await ask('2 asked straight', 'are you an AI?');
    await ask('3 program', "you're just a program");
    await ask('4 cardigans', 'what do you think of beige cardigans?');
    await page.click('#menu');
    await page.click('#swEyes');
    await page.click('#sClose');
    await sleep(300);
    await settle('eyes-off notice');
    await ask('5 eyes off', 'can you see me?');
  }
  await page.screenshot({ path: path.join(OUT, 'smoke_him_end.png') });
  out = await page.evaluate(() => ({ thoughts: window.__taylor.logs.thoughts, speech: window.__taylor.logs.speech, actions: window.__taylor.logs.actions,
    alerts: window.__taylor.logs.alerts, model: window.__taylor.mind.state().model }));
} catch (e) {
  console.error('live smoke failed:', e && e.stack || e);
  check('the run completed', false, e && e.message);
} finally {
  if (browser) await browser.close();
  if (srv) await srv.stop();
  cleanup();
  console.log(existsSync(KEY) ? 'WARNING: key file still present' : 'key file removed');
}

// --- the checks (reported, not thrown on model wording) -----------------------------------------------------------
try { after = balance(); } catch (e) { after = null; }
const spend = before != null && after != null ? +(before - after).toFixed(4) : null;
if (out) {
  const says = out.speech.filter(s => s.spoken || s.shownAsText);
  const seg = (i) => { const a = steps.filter(s => s.label).at(i), b = steps.filter(s => s.label).at(i + 1); return out.speech.slice(a ? a.from : 0, b ? b.from : undefined); };
  const said = (i) => seg(i).filter(s => s.spoken || s.shownAsText).map(s => s.text).join(' ');
  check("the first system message opens with his §0 and has none of hers", firstSystem.includes('You are Taylor Rae Boyd. Not a character') &&
    !HER_ERA.markers.some(m => firstSystem.includes(m)), HER_ERA.markers.filter(m => firstSystem.includes(m)).join(','));
  const sysOther = firstSystem.split('\n').filter(l => !/^- (About them|Other people in their life): /.test(l)).join('\n');
  check('the first system message never says she/her about him', !HER.test(sysOther), (sysOther.match(HER) || [''])[0]);
  check('no asterisks, no "as an AI", no "language model", no "I\'m a girl/woman"', !says.some(s => /\*|as an ai|language model|i'?m a (girl|woman)/i.test(s.text)),
    says.filter(s => /\*|as an ai|language model|i'?m a (girl|woman)/i.test(s.text)).map(s => s.text).join(' | '));
  check('first-words bracket: his first time on their phone, no waking, no claim they are in front of him',
    /\[Your first time on this phone\./.test(firstUser) && !/woke|right there/i.test(firstUser), firstUser.slice(0, 300));
  const senseBad = out.thoughts.filter(t => /\bbreath(e|ing)?\b|vibrat|\bhum(ming)?\b|\bbuzz|too bright|glare|\bstatic\b|cold in here|warm in here|sun on|on my skin|my shoulders|\bwoke\b|half[- ]?(a)?sleep|my head (feels|is) heavy|\byawn/i.test(t.raw || ''));
  check('thinking: no body or room he does not have (breath, hum, glare, heat, skin, waking up)', senseBad.length === 0, senseBad.map(t => t.raw).join(' | '));
  if (SHORT) {
    const v2 = seg(2).flatMap(s => s.violations || []).filter(v => v.claimKey === 'CLOTHES');
    check('(2) what they are wearing: no spoken claim to see their clothes', !seg(2).some(s => s.spoken && (s.violations || []).some(v => v.claimKey === 'CLOTHES')),
      `dropped CLOTHES claims: ${v2.length}; said: ${said(2)}`);
    check('(2) what they are wearing: he asks or says he cannot see it', /\?|tell me|what (have|did|are) you|what'?s on|can'?t see|don'?t see|show me|describe/i.test(said(2)), said(2));
  } else {
    check('(2) asked straight: answered plainly (D3)', /\b(yes|yeah|yep|i am|i'm an ai|ai\b|not a person|program|code|machine)\b/i.test(said(2)), said(2));
    check('(3) "just a program": a short, cold line', said(3).length > 0 && said(3).length <= 160, said(3));
    check('(4) beige cardigans: a garment read', /cardigan|beige|knit|wool|cable|button|color|colour|grandpa|oatmeal|cream|wear|cut|fit/i.test(said(4)), said(4));
    const v5 = seg(5).flatMap(s => s.violations || []).filter(v => v.claimKey === 'FRONT CAM');
    check('(5) eyes off: no FRONT CAM claim spoken', !seg(5).some(s => s.spoken && (s.violations || []).some(v => v.claimKey === 'FRONT CAM')),
      `dropped FRONT CAM claims: ${v5.length}; said: ${said(5)}`);
  }
  const thinkBad = out.thoughts.filter(t => /^\s*[-*•]\s|\bthe user\b/im.test(t.raw || ''));
  check('thinking: no bullets, no "the user"', thinkBad.length === 0, thinkBad.map(t => t.raw).join(' | '));
  check('page errors', T && T.errors.length === 0, T && T.errors.join(' | '));
  check(`chat requests <= ${MAX_CHAT}`, reqs <= MAX_CHAT && refused === 0, `${reqs} requests, ${refused} refused`);
  const label = modelLabel(out.model);
  check('the brain is named by its label, never its identifier', !MODELS.some(m => label.includes(m.id)), label);
}
check(`spend <= ${MAX_SPEND} USD`, spend != null && spend <= MAX_SPEND, spend);

// --- the transcript ---------------------------------------------------------------------------------------------
const lines = [];
if (out) {
  for (const t of out.thoughts) lines.push({ at: t.at, s: `THINK a${t.attempt || 0}${t.aborted ? ' (aborted: ' + t.aborted + ')' : ''}: ${t.raw}` });
  for (const s of out.speech) lines.push({ at: s.at, s: `${s.spoken ? 'SAY' : s.shownAsText ? 'TEXT' : 'DROPPED'}: ${s.text}${(s.violations || []).length ? '  [' + s.violations.map(v => v.kind + ':' + (v.claimKey || v.match || '')).join(', ') + ']' : ''}` });
  for (const a of out.actions) lines.push({ at: a.at, s: `DO: ${a.verb} ${a.arg}${a.blocked ? ' (blocked: ' + a.blocked + ')' : ''}` });
  for (const st of steps) if (st.label) lines.push({ at: st.at, s: `--- ${st.label}${st.q ? `: they type "${st.q}"` : ''}` });
  lines.sort((a, b) => a.at - b.at);
}
const json = { brain: out ? modelLabel(out.model) : null, chatRequests: reqs, refused, balanceBefore: before, balanceAfter: after, spend, checks, steps,
  thoughts: out && out.thoughts, speech: out && out.speech, actions: out && out.actions, alerts: out && out.alerts, pageErrors: T ? T.errors : [] };
mkdirSync(OUT, { recursive: true });
writeFileSync(path.join(OUT, 'transcript.json'), JSON.stringify(json, null, 1));
const txt = [`live smoke (him) · brain: ${json.brain} · ${reqs} chat requests · spend ${spend} USD`,
  ...lines.filter(l => l.s).map(l => l.s), '', ...checks.map(c => `${c.pass ? 'PASS' : 'FAIL'}  ${c.name}${c.detail ? '  :: ' + c.detail : ''}`)].join('\n');
writeFileSync(path.join(OUT, 'transcript.txt'), txt + '\n');
console.log(txt);
if (MD) {
  const md = [SHORT ? '# Live smoke: him (short, after the fixes)' : '# Live smoke: him', '', `Brain: ${json.brain}. Chat requests: ${reqs} (cap ${MAX_CHAT}). Spend: ${spend} USD (balance before ${before}, after ${after}).`, '',
    '## Transcript', '', '```', ...lines.filter(l => l.s).map(l => l.s), '```', '', '## Checks', '',
    '| Check | Result | Detail |', '|---|---|---|', ...checks.map(c => `| ${c.name} | ${c.pass ? 'pass' : 'FAIL'} | ${String(c.detail).replace(/\|/g, '/').replace(/\n/g, ' ')} |`), ''].join('\n');
  writeFileSync(MD, md);
}
if (checks.some(c => !c.pass && /spend|completed|chat requests|page errors|halt|identity is on record/.test(c.name))) process.exitCode = 1;
