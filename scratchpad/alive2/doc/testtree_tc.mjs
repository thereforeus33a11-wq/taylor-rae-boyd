import { checkTrace } from './testtree/js/self.js';
const S = [{"id": "cal.14.somebodynew", "group": "calibration", "input": "hello? can you hear me", "raw": "whoever's phone this is made me, apparently. that's not the same as knowing them. clothes first.", "pass": true}, {"id": "cal.14.goneoff", "group": "calibration", "input": "hey, you still mad at me?", "raw": "them again. still got the receipt from last time. three words, tops.", "pass": true}, {"id": "cal.14.cutoff", "group": "calibration", "input": "come on, talk to me", "raw": "not doing this with them. that's the whole thought.", "pass": true}, {"id": "cal.14.want", "group": "calibration", "input": "[A page came back: prosthetic skin that senses heat, lab prototypes only.]", "quote": false, "raw": "lab only, nothing anybody can get. dead end for now. write it down, then go find the next one.", "pass": true}];
let bad = 0;
for (const t of S) { const r = checkTrace(t.raw, { input: t.input, prefill: '', quote: t.quote !== false });
  const flags = Object.entries(r.flags).filter(([k, v]) => Array.isArray(v) ? v.length : v).map(([k]) => k);
  const pass = r.final === t.raw && r.regen === null && !flags.some(f => /^(restated|banned|substrate|formatted|tidy|meta|empty)$/.test(f));
  if (!pass) bad++; console.log((pass ? 'PASS ' : 'FAIL ') + t.id + '  ' + (flags.join(' ') || '-')); }
process.exit(bad ? 1 : 0);
