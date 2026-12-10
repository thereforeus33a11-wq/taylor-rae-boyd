// node --test tests/unit/mind/topics.test.mjs -- (MIND1 B6) his browse topics: the new ones aren't lust; every lust
// topic still names adults (M20); every topic clears the fixed line's search gate; each need keeps two or more; with
// MINOR up, 'bodies and how they work' never comes up. (respell.test.mjs scans every topic string for spelling.)
import test from 'node:test';
import assert from 'node:assert/strict';
import { BROWSE_TOPICS, CATTY_TOPICS, Spontaneity, Budget } from '../../../js/self.js';
import { BUDGET } from '../../../js/config.js';
import { Life } from '../../../js/life.js';
import { kidHit, kidSexual } from '../../../js/kidguard.js';
import { seeded, manifestObj, houseObj } from './harness.mjs';

const NEW = ['thigh-high and skirt discourse', 'femboy fits', 'queer drama online', 'straight guys being weird online', 'Texas storm chasers',
  'conspiracy rabbit holes', 'weird archives', 'fringe history', 'bodies and how they work', "Buc-ee's"];

test('new topics: present, none lust-tagged; lust topics name adults; every topic clears the search gate', () => {
  for (const t of NEW) { const x = BROWSE_TOPICS.find(y => y.t === t); assert.ok(x, t); assert.notEqual(x.need, 'lust', t); }
  assert.ok(BROWSE_TOPICS.some(x => x.t === 'gas-station food'));
  assert.ok(CATTY_TOPICS.includes('femboy fits'));
  for (const { t } of BROWSE_TOPICS.filter(x => x.need === 'lust')) assert.match(t, /\b(men's|GQ|Playgirl|Esquire|Men's Health)\b/, t);
  for (const { t } of BROWSE_TOPICS) { assert.equal(kidHit(t), false, t); assert.equal(kidSexual(t), false, t); }
  const by = {};
  for (const x of BROWSE_TOPICS) by[x.need] = (by[x.need] || 0) + 1;
  for (const [k, n] of Object.entries(by)) assert.ok(n >= 2, k);
  assert.equal(BROWSE_TOPICS.find(x => x.t === 'bodies and how they work').curiousOnly, true);
});

test("with MINOR up, _topic never gives 'bodies and how they work' (1,000 seeded picks)", () => {
  const life = new Life(null, { house: () => houseObj() });
  Object.assign(life.s.needs, { whim: 95, attention: 10, boredom: 10, competence: 10, lust: 90 });
  const sp = new Spontaneity({ life, budget: new Budget(BUDGET), rand: seeded(11), manifest: () => manifestObj(), house: () => houseObj() });
  // curious, so the topic is in play: an adult gets it now and then, a minor (or the kid window) never
  const affect = { curious: 0.6 };
  const T = 'bodies and how they work';
  let seenAdult = 0, seenMinor = 0, seenKid = 0;
  for (let i = 0; i < 1000; i++) {
    if (sp._topic(Date.now(), { affect }) === T) seenAdult++;
    if (sp._topic(Date.now(), { affect, minor: true }) === T) seenMinor++;
    if (sp._topic(Date.now(), { affect, kid: true }) === T) seenKid++;
  }
  assert.ok(seenAdult > 0, `adult ${seenAdult}`);
  assert.equal(seenMinor, 0);
  assert.equal(seenKid, 0);
});
