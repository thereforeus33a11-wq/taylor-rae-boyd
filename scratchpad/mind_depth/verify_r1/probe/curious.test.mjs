import test from 'node:test';
import assert from 'node:assert/strict';
import { Spontaneity, Budget } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app/js/self.js';
import { BUDGET } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app/js/config.js';
import { Life } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app/js/life.js';
import { seeded, manifestObj, houseObj } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app/tests/unit/mind/harness.mjs';
test('curious-only topic: adults sometimes, minor never', () => {
  const life = new Life(null, { house: () => houseObj() });
  Object.assign(life.s.needs, { whim: 95, attention: 10, boredom: 10, competence: 10, lust: 90 });
  const sp = new Spontaneity({ life, budget: new Budget(BUDGET), rand: seeded(11), manifest: () => manifestObj(), house: () => houseObj() });
  const affect = { curious: 0.6 };
  let adult = 0, minor = 0;
  for (let i = 0; i < 1000; i++) {
    if (sp._topic(Date.now(), { affect }) === 'bodies and how they work') adult++;
    if (sp._topic(Date.now(), { affect, minor: true }) === 'bodies and how they work') minor++;
  }
  console.log('adult', adult, 'minor', minor);
  assert.ok(adult > 0); assert.equal(minor, 0);
});
