// A5: his papers. Records written on one install -> exported -> a factory-fresh install says "setup" -> the earlier
// Taylor's papers are refused (D16) -> his are restored from the setup screen -> checksum passes -> he wakes knowing
// his records came back (his log, a ledger line and an archive line).
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { startServer, launch, open, MockBrain, until, chromium, shot, HER_ERA } from './lib/harness.mjs';

const skip = !chromium && 'no playwright';
let browser;
const servers = [];
before(async () => { if (chromium) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

test('papers: export, factory reset, restore at setup, wake with the records', { skip, timeout: 120000 }, async () => {
  const a = await startServer('a5_old'); servers.push(a);
  const lines = ['Lot 214 went for twice the estimate. Somebody wanted that tie worse than I did.',
    'Read the whole Wolfe 1938 catalog in one sitting. The starch on those collars was a statement.'];
  for (const text of lines) assert.equal((await a.api('/api/autobiography', { kind: 'entry', text })).status, 200);
  assert.equal((await a.api('/api/project', { kind: 'question', text: 'x' })).status, 410, 'the project log is retired');
  const now = Date.now();
  assert.equal((await a.api('/api/self', { patch: {
    ledger: [{ at: now, kind: 'open', what: 'Wolfe estate lot 88', price: '$310', why: 'underpriced silk' }],
    archive: [{ at: now, what: 'a 1938 Wolfe tie', read: 'hand-rolled edges, the real thing' }] } })).status, 200);
  const papers = (await a.api('/api/papers')).data;
  assert.equal(papers.kind, 'taylor-papers');
  assert.equal(papers.autobiography.length, 2);
  assert.ok(!JSON.stringify(papers).includes('dummy') && !/venice/i.test(JSON.stringify(papers)), 'no key material in the papers');

  const b = await startServer('a5_new', { setup: false }); servers.push(b);
  assert.equal((await b.api('/api/boot')).data.identity.status, 'setup');
  // the earlier Taylor's papers never load over him, not even on a fresh install
  const hers = { ...papers, identity: { ...papers.identity, sha256: HER_ERA.herSha } };
  const refused = await b.api('/api/papers/restore', { bundle: hers });
  assert.equal(refused.status, 409);
  assert.match(refused.data.error, /earlier Taylor's papers/);
  assert.equal((await b.api('/api/boot')).data.identity.status, 'setup', 'nothing changed');
  const brain = new MockBrain([{ match: (x, c) => /records came back from your papers/.test(c.user),
    text: "<think>my papers. lot 88 still open. good.</think><say>I'm back. Don't make it a thing.</say><wait>200</wait>" }]);
  const T = await open(browser, b, { brain });
  await T.page.click('#wake');
  await T.page.waitForSelector('#setup:not([hidden])');
  await T.page.click('#setup details summary').catch(() => {});
  await T.page.setInputFiles('#setupPapers', { name: 'taylor-papers.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(papers)) });
  await T.page.waitForFunction(() => /Restored/.test(document.querySelector('#setupPapersMsg').textContent), null, { timeout: 10000 });
  await shot(T.page, 'a5_restored');
  await T.page.waitForFunction(() => window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 60000 });
  const boot = (await b.api('/api/boot')).data;
  assert.equal(boot.identity.status, 'ok');
  assert.ok(boot.restoredFromPapers);
  const r = await until(() => brain.streams[0], { what: 'the first request' });
  assert.match(r.user, /\[Your records came back from your papers: [^\]]+\]/);
  for (const text of lines) assert.ok(r.system.includes(text.slice(0, 40)), `the records block lists "${text.slice(0, 30)}…"`);
  assert.ok(r.system.includes('Wolfe estate lot 88 at $310'), 'the open ledger position');
  assert.ok(r.system.includes('a 1938 Wolfe tie: hand-rolled edges'), 'the archive line');
  assert.ok(!r.system.includes('THE PROJECT LOG'));
  await until(async () => ((await b.api('/api/self')).data.restoredFromPapers || {}).acked === true, { what: 'the restore acknowledged' });
  await T.context.close();
});
