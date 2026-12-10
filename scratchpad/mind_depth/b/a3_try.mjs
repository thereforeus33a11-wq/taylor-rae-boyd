import { setup, said, settle, houseObj } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/lanes/MIND1/app/tests/unit/mind/harness.mjs';
const CASES = [
  { q: 'can you see me', say: "I see you smiling over there." },
  { q: 'what am I looking at', say: "I'm looking at your screen right now." },
  { q: 'get me those boots', say: 'I just bought you those boots.' },
];
const replies = (body) => {
  const u = body.messages.filter(m => m.role === 'user').at(-1).content;
  for (const c of CASES) if (u.includes(`"${c.q}"`)) return { text: `<think>hm. okay, sure, why not.</think><say>${c.say}</say><say>Anyhow.</say><wait>200</wait>` };
  return { text: '<think>ok then.</think><wait>200</wait>' };
};
const t = setup({ replies, house: houseObj({ switches: { eyes: 'off', ears: 'on', voice: 'on', mind: 'awake' } }) });
for (const c of CASES) { await t.mind.hear(c.q); await settle(t); }
console.log(t.B.chats.length, said(t));
console.log(t.diary().filter(d => /keep_best|voice_cut|speech_violation/.test(d.kind)).map(d => JSON.stringify(d).slice(0, 200)).join('\n'));
