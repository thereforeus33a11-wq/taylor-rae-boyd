import { setup } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app/tests/unit/mind/harness.mjs';
const t = setup({});
console.log(JSON.stringify(t.mind.people.data).slice(0,400));
t.mind.people.data.here = { minor: true };
console.log(t.mind.people.hereMinor(), t.mind._minorNow(Date.now()));
