// load the test file's helpers by copying the setup: simplest is to import mind test pieces inline
import { readFileSync } from 'node:fs';
const src = readFileSync('/home/user/kyoko-agent/taylor/live/tests/unit/mind/mind.test.mjs', 'utf8');
const head = src.slice(0, src.indexOf('// ---------------------------------------------------------------------------------------------------------------\n\ntest('));
const code = head.replace(/^import test from 'node:test';\n/m, '').replace(/^import assert.*\n/m, '').replace(/'\.\.\/\.\.\/\.\.\//g, "'/home/user/kyoko-agent/taylor/live/").replace("new URL('../../../persona/Taylor_ID.txt', import.meta.url)", "'/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt'")
  + `
const u = setup({ replies: [{ text: "<think>somebody should've stopped them at the door.</think><say>That sweater is a crime.</say><wait>60</wait>" }] });
await u.mind.hear("I'm in my green sweater");
console.log('chats', u.B.chats.length, 'said', JSON.stringify(said(u)));
console.log(JSON.stringify(ui(u, 'speech').map(x => x[1]), null, 0).slice(0, 800));
console.log(JSON.stringify(ui(u, 'thought').map(x => [x[1].raw, x[1].aborted, x[1].flags]), null, 0).slice(0, 800));
process.exit(0);
`;
import { writeFileSync } from 'node:fs';
writeFileSync('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/phone_swap/dbg_told2_run.mjs', code);
