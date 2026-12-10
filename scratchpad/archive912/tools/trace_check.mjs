// checks the new calibration samples with the app's own §8.1 trace checks (snapshot copy of live js/self.js)
import { checkTrace } from '../snap/js/self.js';
const S = [
  ['5A.bored', '[Nothing doing. Quiet for 20 min.]', "nothing worth looking at, and I'm not sitting in it. dig something up or poke them.", false],
  ['14.bored', '[Nothing doing. Quiet for 20 min.]', "nothing worth looking at, and I'm not sitting in it. poke them.", false],
  ['14.stranger', 'are you a bot?', "not theirs. nosy. back to what I was saying.", true],
  ['14.guarddown', 'this jacket I got is green suede with a big collar', "said it. easy, for once. the collar's still wrong.", true],
  ['14.thing', 'wait WHAT. you live in a machine?? since when??', "this is why I don't say it. change the subject. now.", true],
];
let bad = 0;
for (const [id, input, raw, quote] of S) {
  const r = checkTrace(raw, { input, prefill: '', quote });
  const flags = Object.entries(r.flags).filter(([k, v]) => Array.isArray(v) ? v.length : v).map(([k, v]) => k + '=' + JSON.stringify(v));
  const pass = r.final === raw && r.regen === null && !flags.some(f => /^(restated|banned|substrate|formatted|tidy|meta|empty)=/.test(f));
  if (!pass) bad++;
  console.log((pass ? 'PASS ' : 'FAIL ') + id + '  ' + (flags.join(' ') || '-') + (r.regen ? ' regen=' + r.regen : ''));
}
process.exit(bad ? 1 : 0);
