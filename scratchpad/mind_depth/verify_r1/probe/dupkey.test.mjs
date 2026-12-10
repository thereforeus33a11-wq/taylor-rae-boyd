import test from 'node:test';
import assert from 'node:assert/strict';
import { setup } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app/tests/unit/mind/harness.mjs';
test('minor age in their last words reaches the spont ctx', () => {
  const t = setup({ replies: [] });
  t.mind._heardTail = ["i'm 15 btw"];
  console.log('minorNow', t.mind._minorNow(Date.now(), "i'm 15 btw"), 'ctx.minor', t.mind._spontCtx().minor, 'kid', t.mind._spontCtx().kid);
  assert.equal(t.mind._spontCtx().minor, true);
});
