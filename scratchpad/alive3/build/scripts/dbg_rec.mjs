import { setup } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live/tests/unit/mind/harness.mjs';
const t = setup({ replies: () => ({ text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }) });
await t.mind.hear("hey"); await t.mind.turn("[Quiet for 40 min.]", { kind: "spont" });
for (const c of t.B.chats) { const s = c.body.messages[0].content; const i = s.indexOf('YOUR OWN RECORDS (in your own hand'); console.log(i < 0 ? 'none' : s.slice(i - 80, i + 900)); }
process.exit(0);
