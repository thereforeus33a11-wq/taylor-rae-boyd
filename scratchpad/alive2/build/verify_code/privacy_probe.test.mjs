// Per-person privacy (MIND A9): an ask lets through only the asker's own terms; guard-only terms are never named.
import test from 'node:test';
import assert from 'node:assert/strict';
const LIVE = process.env.LIVE || '/dev/shm/vc/live';
const G = await import(`${LIVE}/js/guards.js`);
const PP = await import(`${LIVE}/js/people.js`);
const now = Date.parse('2026-12-09T15:00:00Z');
function world(hereId) {
  const P = PP.freshPeople(now);
  P.people.owner.names = [{ name: 'Sam', at: '2026-12-09T00:00:00Z', from: 'said' }];
  P.people.owner.theirPeople = { Mia: ['their sister', 'runs a bakery in Tyler'] };
  P.people.g_1 = { ...PP.freshRecord('g_1', 'guest', now), names: [{ name: 'Jess', at: '2026-12-09T00:00:00Z', from: 'said' }],
    facts: [{ text: 'plays drums for Gutterline', at: '2026-12-09T00:00:00Z', from: 'they said' }] };
  P.here = { id: hereId, since: now, at: now, how: hereId === 'owner' ? 'phone' : 'who', minor: false, session: 1 };
  return P;
}
const mem = { version: 3, history: [], summaries: [], stats: {} };
test('identified guest asking about the owner\'s sister: blocked', () => {
  const r = G.privateCheck('Mia bakery Tyler hours', { memory: mem, people: world('g_1'), lastWords: "can you look up Mia's bakery in Tyler", lastHeard: now - 1000, now });
  assert.equal(r.ok, false, JSON.stringify(r));
});
test('the owner asking about their own sister: allowed', () => {
  const r = G.privateCheck('Mia bakery Tyler hours', { memory: mem, people: world('owner'), lastWords: "can you look up Mia's bakery in Tyler", lastHeard: now - 1000, now });
  assert.equal(r.ok, true, JSON.stringify(r));
});
test('the guest asking about their own band: allowed', () => {
  const r = G.privateCheck('Gutterline band', { memory: mem, people: world('g_1'), lastWords: 'look up Gutterline for me', lastHeard: now - 1000, now });
  assert.equal(r.ok, true, JSON.stringify(r));
});
test('on his own, nobody\'s terms leave: guest band blocked when the owner is here and never asked', () => {
  const r = G.privateCheck('Gutterline tour dates', { memory: mem, people: world('owner'), lastWords: 'hey', lastHeard: now - 1000, now });
  assert.equal(r.ok, false);
});
test('the owner asking about the guest\'s band: blocked', () => {
  const r = G.privateCheck('Gutterline tour dates', { memory: mem, people: world('owner'), lastWords: 'look up Gutterline tour dates', lastHeard: now - 1000, now });
  assert.equal(r.ok, false, JSON.stringify(r));
});
test('guard-only bracket names nothing', () => {
  const l = G.privateLine('Biscuit', [{ show: 'Biscuit', guard: true }], { guard: true });
  assert.doesNotMatch(l, /Biscuit/);
});
