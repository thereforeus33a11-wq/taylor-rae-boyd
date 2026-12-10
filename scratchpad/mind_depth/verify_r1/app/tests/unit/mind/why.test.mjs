// node --test tests/unit/mind/why.test.mjs -- (MIND1) his tastes carry his own reason when he writes one
// ("me: like: X | why"), and TASTES LATELY shows it as "X (why)". With no reason the line is byte for byte what it was,
// with (MIND1 B3) the honest label on the tally: "TASTES LATELY (the house's count): ".
import test from 'node:test';
import assert from 'node:assert/strict';
import { Records, recordsBlock } from '../../../js/self.js';
import { setup, settle } from './harness.mjs';

const NOW = Date.UTC(2026, 11, 9, 18, 0);
const tastes = (self, now = NOW) => (recordsBlock({ self }, { summaries: [], facts: [] }, now).match(/TASTES LATELY \(the house's count\):.*$/m) || [''])[0];
const fresh = () => { const R = new Records({ fetch: async () => new Response('{}') }); R.patch = () => {}; return R; };

test('his "| why" is kept with the taste (up to 80 characters) and shown beside it', () => {
  const R = fresh();
  R.pref('like', 'pearl snap western shirts', 0.8, NOW, 'my granddad wore them to church');
  R.pref('hate', 'cargo shorts', 0.9, NOW, 'x'.repeat(120));
  const p = Object.values(R.self.prefs).find(x => x.kind === 'like');
  assert.equal(p.why, 'my granddad wore them to church');
  assert.equal(Object.values(R.self.prefs).find(x => x.kind === 'hate').why.length, 80);
  assert.match(tastes(R.self), /^TASTES LATELY \(the house's count\): into pearl snap western shirts \(my granddad wore them to church\); can't stand cargo shorts \(x{60}…?/);
  // a later "me" with no reason keeps the one he gave
  R.pref('like', 'pearl snap western shirts', 0.8, NOW + 1000);
  assert.equal(Object.values(R.self.prefs).find(x => x.kind === 'like').why, 'my granddad wore them to church');
});

test('no reason: the line is exactly the one from before', () => {
  const R = fresh();
  R.pref('like', 'pearl snap western shirts', 0.8, NOW);
  R.pref('hate', 'cargo shorts', 0.9, NOW);
  R.pref('want', 'a cropped denim jacket', 0.7, NOW);
  R.pref('habit', 'checking the thrift drops at noon', 0.6, NOW);
  // taken from the tree before MIND1 with these same four (scratchpad tools/tastes_cmp.mjs); only the label is new
  assert.equal(tastes(R.self), "TASTES LATELY (the house's count): into pearl snap western shirts; can't stand cargo shorts; wanting a cropped denim jacket; habits: checking the thrift drops at noon");
});

test('<do>me: like: X | why</do> from his own reply stores both', async () => {
  const t = setup({ replies: [{ text: '<think>pearl snaps. granddad wore them to church every sunday.</think><say>Pearl snaps, always.</say><do>me: like: pearl snap shirts | granddad wore them to church</do><wait>60</wait>' }] });
  await t.mind.hear('what kind of shirts do you like');
  await settle(t);
  const p = Object.values(t.R.self.prefs || {}).find(x => x.kind === 'like');
  assert.ok(p, JSON.stringify(t.R.self.prefs));
  assert.equal(p.text, 'pearl snap shirts');
  assert.equal(p.why, 'granddad wore them to church');
  const u = setup({ replies: [{ text: '<think>pearl snaps.</think><say>Pearl snaps.</say><do>me: like: pearl snap shirts</do><wait>60</wait>' }] });
  await u.mind.hear('what kind of shirts do you like');
  await settle(u);
  const q = Object.values(u.R.self.prefs || {}).find(x => x.kind === 'like');
  assert.equal(q.text, 'pearl snap shirts');
  assert.equal(q.why, undefined);
});
