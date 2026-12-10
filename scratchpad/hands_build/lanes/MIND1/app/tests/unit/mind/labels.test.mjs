// node --test tests/unit/mind/labels.test.mjs -- (MIND1 B3) machine lines inside his records carry the honest label
// "(the house's count)": the ledger's Last moves, TASTES LATELY, the want's Steps on paper, the people ladder words.
// The two headers are byte for byte as before, and standing() (the owner's view) keeps its words.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { recordsBlock, wantLines, Records } from '../../../js/self.js';
import { peopleText, freshPeople, freshRecord, standing } from '../../../js/people.js';

const STANDING = JSON.parse(readFileSync(new URL('./fixtures/standing_cases.json', import.meta.url), 'utf8'));
const L = "(the house's count)";
const NOW = Date.parse('2026-12-09T18:00:00Z');
const iso = (ms) => new Date(ms).toISOString();

test('the ledger, the tastes and the want carry the label; the records header is unchanged', () => {
  const self = {
    ledger: [{ at: iso(NOW - 3600e3), kind: 'open', what: 'lot 9', price: '$40', why: 'cheap' }, { at: iso(NOW - 1800e3), kind: 'note', what: 'note', price: '', why: 'slow movers' }],
  };
  const R = new Records({ fetch: async () => ({ ok: false }) });
  R.pref('like', 'pearl snap western shirts', 0.8, NOW);
  self.prefs = R.self.prefs;
  const rec = recordsBlock({ self }, { summaries: [], facts: [] }, NOW);
  assert.ok(rec.includes('YOUR OWN RECORDS (in your own hand, read when you came back)'));
  assert.match(rec, /- Last moves \(the house's count\): /);
  assert.match(rec, /TASTES LATELY \(the house's count\): /);
  const h = { steps: [{ id: 'x', at: iso(NOW - 3600e3), kind: 'read', what: 'how skin feels in the cold', came: 'x', backing: { type: 'find' } }], next: null, dropped: [] };
  assert.ok(wantLines(h, { at: iso(NOW - 8 * 86400e3) }, NOW).join('\n').includes(`Steps on paper ${L}: 1`));
});

test('the people ladder line carries the label; the PEOPLE header is unchanged; standing() keeps its words', () => {
  const P = freshPeople(NOW);
  const g = { ...freshRecord('g1', 'guest', iso(NOW - 86400e3)), names: [{ name: 'Sam', at: iso(NOW - 86400e3) }], sessions: 2, turns: 6, firstMet: iso(NOW - 86400e3), lastSeen: iso(NOW - 3600e3) };
  P.people.g1 = g;
  P.people.owner = { ...P.people.owner, sessions: 3, turns: 10, firstMet: iso(NOW - 2 * 86400e3), lastSeen: iso(NOW - 600e3) };
  const txt = peopleText(P, NOW).block.join('\n');
  assert.ok(txt.includes("PEOPLE (in your own hand and on record; nobody's more to you than this shows):"));
  const lines = txt.split('\n').filter(l => /^- (The one whose phone this is \(|Sam\.)/.test(l));
  assert.ok(lines.length >= 2, txt);
  for (const l of lines) assert.ok(l.includes(L), l);
  for (const c of STANDING.cases) assert.ok(!JSON.stringify(c.standing).includes(L));
  if (new Date(NOW).getTimezoneOffset() !== 0) return;   // standing_cases.json dates were taken at UTC
  for (const c of STANDING.cases) assert.deepEqual(standing(c.record, c.now), c.standing, c.why);
});
