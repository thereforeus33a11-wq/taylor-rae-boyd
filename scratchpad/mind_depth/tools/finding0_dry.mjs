// Finding-0 control, dry (SPEC_DEPTH E.1): the same turn with two opposite states, through a tree's own scripted-brain
// harness (no network, no key). Prints whether the system messages match and which lines of the last user message differ.
//   node finding0_dry.mjs <app root>
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const root = path.resolve(process.argv[2]);
const { setup, sleep } = await import(pathToFileURL(path.join(root, 'tests/unit/mind/harness.mjs')).href);
while (Date.now() % 60e3 > 55e3) await sleep(250);
const reply = { text: '<think>hm. there they are.</think><say>Hey.</say><wait>60</wait>' };
const arm = async (word, needs) => {
  const t = setup({ replies: [reply] });
  t.mind._act('feel', `${word} 0.9`);
  Object.assign(t.life.s.needs, needs); t.life.s.lastTick = Date.now();
  await t.mind.hear("what's up");
  return { sys: t.sys(0), user: t.lastUser(0), msgs: JSON.stringify(t.B.chats[0].body) };
};
const a = await arm('annoyed', { lust: 10, attention: 20, boredom: 10, whim: 10 });
const b = await arm('horny', { lust: 95, attention: 90, boredom: 90, whim: 90 });
const ua = a.user.split('\n'), ub = b.user.split('\n');
const diff = [];
for (let i = 0; i < Math.max(ua.length, ub.length); i++) if (ua[i] !== ub[i]) diff.push({ line: i, a: ua[i] ?? null, b: ub[i] ?? null });
console.log(JSON.stringify({ root, requestsIdentical: a.msgs === b.msgs, systemIdentical: a.sys === b.sys, userLinesDiffer: diff }, null, 1));
process.exit(0);
