// A5: her papers. Records written on one install -> exported -> a factory-fresh install says "setup" -> the papers
// are restored from the setup screen -> checksum passes -> she wakes knowing her records came back.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { startServer, launch, open, MockBrain, until, chromium, shot } from './lib/harness.mjs';

const skip = !chromium && 'no playwright';
let browser;
const servers = [];
before(async () => { if (chromium) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

test('papers: export, factory reset, restore at setup, wake with the records', { skip, timeout: 120000 }, async () => {
  const a = await startServer('a5_old'); servers.push(a);
  const lines = ['Found out the porch light on their street flickers at nine sharp. Weird little clock.',
    'Tried to say "y\'all" less today. Lasted about an hour.'];
  for (const text of lines) assert.equal((await a.api('/api/autobiography', { kind: 'entry', text })).status, 200);
  assert.equal((await a.api('/api/project', { kind: 'question', text: 'Why do people name their cars?' })).status, 200);
  const papers = (await a.api('/api/papers')).data;
  assert.equal(papers.kind, 'taylor-papers');
  assert.equal(papers.autobiography.length, 2);
  assert.ok(!JSON.stringify(papers).includes('dummy') && !/venice/i.test(JSON.stringify(papers)), 'no key material in the papers');

  const b = await startServer('a5_new', { setup: false }); servers.push(b);
  assert.equal((await b.api('/api/boot')).data.identity.status, 'setup');
  const brain = new MockBrain([{ match: (x, c) => /records came back from your papers/.test(c.user),
    text: "<think>huh. my papers. the porch light one. still weird.</think><say>Well. I'm back.</say><wait>200</wait>" }]);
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
  assert.ok(r.system.includes('Why do people name their cars?'));
  await until(async () => ((await b.api('/api/self')).data.restoredFromPapers || {}).acked === true, { what: 'the restore acknowledged' });
  await T.context.close();
});
