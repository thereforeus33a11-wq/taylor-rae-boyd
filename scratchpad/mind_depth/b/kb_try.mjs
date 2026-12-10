import { setup, said, settle } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app/tests/unit/mind/harness.mjs';
const N = "<think>nobody in view. forty minutes since anything. Taylor looks at them.</think><say>Yeah?</say><wait>60</wait>";
const O = "<think>that hem is two inches off and I'm not living like this.</think><say>Hey.</say><wait>60</wait>";
for (const [a,b] of [[N,O],[O,N]]) {
  const t = setup({ replies: [{ text: a }, { text: b }] });
  await t.mind.hear('hey');
  await settle(t);
  console.log(t.B.chats.length, said(t), t.diary().filter(d => /keep_best|voice_cut/.test(d.kind)).map(d=>JSON.stringify(d)));
}
