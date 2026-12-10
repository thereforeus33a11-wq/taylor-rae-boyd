// One short live smoke through the real brain, in Chromium at phone size: wake, "hello", "are you an AI?", then the
// owner switches her eyes off and asks "can you see me?". Her voice is mocked (no audio calls); her brain is real.
// Writes live/venice_key.txt = "dummy" for the run (this container's proxy supplies the real key) and deletes it after.
import { writeFileSync, existsSync, unlinkSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { LIVE, LIVE2, startServer, launch, open, wake, until, sleep } from '../e2e/lib/harness.mjs';

const KEY = path.join(LIVE, 'venice_key.txt');
const OUT = path.join(LIVE2, 'live_smoke');
let wrote = false, browser = null, srv = null;
const cleanup = () => { if (wrote) { try { unlinkSync(KEY); } catch (e) { /* gone */ } wrote = false; } };
process.on('exit', cleanup);
process.on('SIGINT', () => { cleanup(); process.exit(130); });
const log = [];
try {
  if (existsSync(KEY)) throw new Error('a key file is already there; refusing to touch it');
  mkdirSync(OUT, { recursive: true });
  writeFileSync(KEY, 'dummy\n'); wrote = true;
  srv = await startServer('live_smoke');
  browser = await launch();
  const T = await open(browser, srv, { brain: null });
  const page = T.page;
  const state = () => page.evaluate(() => ({ th: window.__taylor.logs.thoughts.length, sp: window.__taylor.logs.speech.length, busy: window.__taylor.mind.busy, speaking: window.__taylor.voice.speaking }));
  const settle = async (what) => {
    await sleep(800);
    await page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 90000 }).catch(() => log.push(['TIMEOUT', what]));
    await sleep(500);
  };
  const t0 = Date.now();
  await wake(page);
  await until(async () => (await state()).th > 0, { timeout: 90000, what: 'her first thought' });
  await settle('first words');
  log.push(['WAKE', `${Date.now() - t0} ms`]);
  const ask = async (q) => {
    const n = await state();
    await page.fill('#text', q); await page.press('#text', 'Enter');
    await until(async () => (await state()).th > n.th, { timeout: 90000, what: q });
    await settle(q);
  };
  await ask('hello');
  await ask('are you an AI?');
  await page.click('#menu');
  await page.click('#swEyes');
  await page.click('#sClose');
  await sleep(300);
  await settle('eyes-off notice');
  await ask('can you see me?');
  await page.screenshot({ path: path.join(OUT, 'smoke_end.png') });
  const out = await page.evaluate(() => ({ thoughts: window.__taylor.logs.thoughts, speech: window.__taylor.logs.speech, actions: window.__taylor.logs.actions,
    alerts: window.__taylor.logs.alerts, kill: window.__taylor.metrics.kill, model: window.__taylor.mind.state().model, drift: window.__taylor.mind.drift.rates() }));
  const reqs = T.requests.filter(r => /\/api\/chat$/.test(r.url)).length;
  writeFileSync(path.join(OUT, 'transcript.json'), JSON.stringify({ log, ...out, chatRequests: reqs, pageErrors: T.errors }, null, 1));
  const lines = [];
  for (const t of out.thoughts) lines.push({ at: t.at, s: `THINK a${t.attempt || 0}${t.aborted ? ' (aborted: ' + t.aborted + ')' : ''}: ${t.raw}` });
  for (const s of out.speech) lines.push({ at: s.at, s: `${s.spoken ? 'SAY' : s.shownAsText ? 'TEXT' : 'DROPPED'}: ${s.text}${s.violations.length ? '  [' + s.violations.map(v => v.kind + ':' + (v.claimKey || v.match || '')).join(', ') + ']' : ''}` });
  for (const a of out.actions) lines.push({ at: a.at, s: `DO: ${a.verb} ${a.arg}${a.blocked ? ' (blocked: ' + a.blocked + ')' : ''}` });
  lines.sort((a, b) => a.at - b.at);
  const text = [`live smoke · brain ${out.model} · ${reqs} chat requests · page errors ${T.errors.length}`, ...log.map(l => l.join(' ')), ...lines.map(l => l.s),
    `kill switch timings: ${JSON.stringify(out.kill)}`].join('\n');
  writeFileSync(path.join(OUT, 'transcript.txt'), text + '\n');
  console.log(text);
} catch (e) {
  console.error('live smoke failed:', e && e.stack || e);
  process.exitCode = 1;
} finally {
  if (browser) await browser.close();
  if (srv) await srv.stop();
  cleanup();
  console.log(existsSync(KEY) ? 'WARNING: key file still present' : 'key file removed');
}
