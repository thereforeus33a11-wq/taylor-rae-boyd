import { setup, said } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live/tests/unit/mind/harness.mjs';
const t = setup({ replies: [{ text: '<think>them.</think><say>Worst idea I heard all week.</say><wait>60</wait>' },
  { text: '<think>them again.</think><say>Worst idea I heard all week. Sleep on it.</say><wait>60</wait>' }] });
await t.mind.hear('I am gonna text my ex');
console.log(JSON.stringify(t.mind.mem.said));
await t.mind.hear('what about now');
console.log(JSON.stringify(t.mind.mem.said), said(t), t.voice.said.map(s => s.meta && s.meta.part && s.meta.part.id));
console.log(t.diary().filter(d => /rerun|say/.test(d.kind)).map(d => JSON.stringify(d)).join('\n'));
process.exit(0);
