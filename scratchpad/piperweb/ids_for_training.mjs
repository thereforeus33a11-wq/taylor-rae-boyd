// Phoneme ids for every training line, made by the phone's own phonemizer, so training and phone agree exactly.
import { espeak } from '/home/user/kyoko-agent/taylor/live/vendor/kokoro/kokoro.web.js';
import { PiperVoice } from '/home/user/kyoko-agent/taylor/live/js/piper.js';
import fs from 'fs';
const [cfgP, tsvP, outP] = process.argv.slice(2);
const v = new PiperVoice(null, await espeak, null, JSON.parse(fs.readFileSync(cfgP)));
const known = new Set(Object.keys(v.map)); const missing = {};
const out = [];
for (const row of fs.readFileSync(tsvP, 'utf8').split('\n').filter(Boolean)) {
  const [id, , text] = row.split('\t');
  const sents = v.phonemize(text);
  for (const s of sents) for (const p of s) if (!known.has(p)) missing[p] = (missing[p] || 0) + 1;
  const ids = sents.flatMap(s => v.ids(s));   // the trainer joins sentences the same way
  out.push(`${id}\t${ids.join(' ')}\t${sents.map(s => s.join('')).join(' | ')}`);
}
fs.writeFileSync(outP, out.join('\n') + '\n');
console.log(out.length, 'lines; symbols not in the map:', JSON.stringify(missing));
