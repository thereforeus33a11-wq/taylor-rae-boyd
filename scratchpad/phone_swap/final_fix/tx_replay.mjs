// Every kept thought and say of the six live sessions through the new gates, with the owner's words heard so far and
// the searches that went out so far (as browse records). Prints what each gate would cut.
import fs from 'node:fs';
import { pastClaims, knownClaims, heardModel } from '/home/user/kyoko-agent/taylor/live/js/guards.js';
const V = process.argv[2];
const doc = fs.readFileSync('/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt', 'utf8');
const canon = new Set((doc.toLowerCase().match(/[a-z][a-z'-]+/g) || []));
let heard = [];
for (const s of ['s1', 's2', 's3', 's4', 's5', 's6']) {
  if (s === 's6') heard = [];
  const lines = fs.readFileSync(`${V}/${s}/transcript.txt`, 'utf8').split('\n');
  const acts = [];
  let says = [], step = '';
  for (const L of lines) {
    let m;
    if ((m = L.match(/^--- (.*?): they (?:type|say) "(.*)"$/))) { heard.push(m[2]); says = []; step = m[1]; continue; }
    if ((m = L.match(/^--- (.*)$/))) { says = []; step = m[1]; continue; }
    if ((m = L.match(/^OUT: search "(.*)" -> 200/))) { acts.push({ kind: 'browse', at: 0, text: m[1] }); continue; }
    const t = L.match(/^THINK a\d+: (.*)$/), y = L.match(/^SAY: (.*)$/);
    if (!t && !y) continue;
    const text = (t || y)[1];
    const hm = heardModel(heard);
    const nouns = [...hm.names, ...hm.singles.filter(x => x.cue)].filter(n => !canon.has(n.term));
    const owner = [...hm.names, ...hm.singles].map(x => x.term);
    const now = 1e13;
    const p = pastClaims(text, { now, since: now, acts, names: hm.names.map(n => n.term), owner, canon }).filter(c => !c.backed);
    const k = knownClaims(text, { nouns, refs: [heard[heard.length - 1] || '', ...says] });
    if (y) says.push(text);
    for (const c of p) console.log(`${s} ${step} | ${t ? 'THINK' : 'SAY'} | ${c.record ? 'record' : 'past'} ${c.kind}/${c.mark} | ${c.sentence.slice(0, 120)}`);
    for (const c of k) console.log(`${s} ${step} | ${t ? 'THINK' : 'SAY'} | known ${c.noun} | ${c.sentence.slice(0, 120)}`);
  }
}
