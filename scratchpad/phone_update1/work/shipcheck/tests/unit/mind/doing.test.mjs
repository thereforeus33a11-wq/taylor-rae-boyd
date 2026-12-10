// node --test tests/unit/mind/doing.test.mjs -- (MIND1 B3) his last own moment in the head: `last thing you were in:
// "<his own words>"`, the newest of his own search, archive title or notebook line within 12 hours, nothing added.
import test from 'node:test';
import assert from 'node:assert/strict';
import { setup, settle, HOUR, MIN } from './harness.mjs';
import { DOING_LABEL } from '../../../js/self.js';

const quoted = (u) => { const m = u.match(new RegExp(DOING_LABEL.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ' "([^"]*)"')); return m ? m[1] : null; };

test('the quote is a piece of a record he wrote, the newest one; absent when there is none', async () => {
  const t = setup({ replies: [{ text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }, { text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }] });
  await t.mind.hear('hey');
  await settle(t);
  assert.equal(quoted(t.lastUser(0)), null, 'nothing of his: no doing field');
  const now = Date.now();
  t.R.self.archive = [{ at: new Date(now - 2 * HOUR).toISOString(), what: 'a 1974 western shirt with pearl snaps', read: 'x' }];
  t.R.self.notes = [{ at: new Date(now - 3 * HOUR).toISOString(), line: 'that lot is overpriced' }];
  t.life.noteSearch('vintage pearl snap shirts from Waco estate sales and also some much longer words here', now - 10 * MIN);
  await t.mind.hear('what you up to');
  await settle(t);
  const q = quoted(t.lastUser(1));
  assert.ok(q, t.lastUser(1));
  assert.ok(q.length <= 60);
  assert.ok('vintage pearl snap shirts from Waco estate sales and also some much longer words here'.startsWith(q), q);
});

test('older than 12 hours: absent', () => {
  const t = setup({});
  t.R.self.notes = [{ at: new Date(Date.now() - 13 * HOUR).toISOString(), line: 'that lot is overpriced' }];
  assert.equal(t.mind._doing(Date.now()), '');
  t.R.self.notes.push({ at: new Date(Date.now() - HOUR).toISOString(), line: 'that lot is overpriced' });
  assert.equal(t.mind._doing(Date.now()), 'that lot is overpriced');
});

test('a minor here or the kid window: a quote of the wanting kind is dropped; a plain one stays', () => {
  const t = setup({});
  const now = Date.now();
  t.R.self.notes = [{ at: new Date(now - HOUR).toISOString(), line: 'feeling horny and bored' }];
  assert.equal(t.mind._doing(now), 'feeling horny and bored', 'adults only: his own words stand');
  t.mind.people.data.people.owner.minor = { at: new Date(now).toISOString(), from: 'said', quote: 'x' };
  assert.equal(t.mind._doing(now), '');
  t.R.self.notes.push({ at: new Date(now - MIN).toISOString(), line: 'that lot is overpriced' });
  assert.equal(t.mind._doing(now), 'that lot is overpriced');
  const k = setup({});
  k.R.self.notes = [{ at: new Date(now - HOUR).toISOString(), line: 'feeling horny and bored' }];
  k.mind.kidUntil = now + 30 * MIN;
  assert.equal(k.mind._doing(now), '');
});
