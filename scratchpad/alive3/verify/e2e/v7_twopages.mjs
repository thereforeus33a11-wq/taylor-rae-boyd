// 2 (cont.): two real pages (Chromium, both visible) on one house: does the last visible page win and keep him, or do
// the two hand him back and forth? Counted from the house's own lease record (diary `mind` grants) over 30 s.
import fs from 'node:fs';
import path from 'node:path';
import * as C from './common.mjs';
const { say, check } = C;
const V = await C.startVenice();
const browser = await C.launch();
const stubs = C.stubDir('v7');
let srv;
try {
  srv = await C.startServer('v7', { house: C.HOUSE, env: C.aliveEnv(V, stubs, { VENICE_API_KEY: 'dummy' }) });
  await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 30000, what: 'runner' });
  const A = await C.open(browser, srv, { brain: new C.MockBrain() });
  await C.wake(A.page);
  await C.until(async () => (await C.mindState(srv)).holder === 'page', { timeout: 15000, what: 'page A holds' });
  const grants0 = C.diaryOf(srv).filter(d => d.kind === 'mind').length;
  const B = await C.open(browser, srv, { brain: new C.MockBrain() });
  await C.wake(B.page);
  const visA = await A.page.evaluate(() => document.visibilityState), visB = await B.page.evaluate(() => document.visibilityState);
  say('visibility A/B:', visA, visB);
  const t0 = Date.now();
  await C.sleep(30000);
  const grants = C.diaryOf(srv).filter(d => d.kind === 'mind').slice(grants0);
  say('lease grants in the 30 s after page B opened:', grants.length, grants.map(g => `${g.holder}#${g.epoch}`).join(' '));
  check(grants.length <= 2, 'two visible pages: the last one keeps him (no back-and-forth)', `${grants.length} grants in 30 s`);
  check(C.runners(srv.port).length === 0, 'no runner while pages are open');
  check(V.overlap() === null, 'no overlapping brain calls across epochs');
} catch (e) {
  say('ERROR', String(e && e.stack || e).slice(0, 800));
} finally {
  await browser.close();
  try { if (srv) await srv.stop(); } catch (e) { /* */ }
  await V.close();
  fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'v7.out'), C.out.join('\n') + '\n');
  setTimeout(() => process.exit(0), 300);
}
