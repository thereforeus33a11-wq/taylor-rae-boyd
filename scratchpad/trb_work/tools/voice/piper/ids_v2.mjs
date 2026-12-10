// Phoneme ids for every training line, made by the phone's own phonemizer (app/js/piper.js + Kokoro's espeak-ng),
// exactly as piperweb/ids_for_training.mjs did, plus his spelling normalizer (phone_norm.mjs) around it. The phone must
// run the same two steps (runtime_mood_patch.md), so training and phone agree.
// Usage: node ids_v2.mjs <voice config json> <lines tsv: id<TAB>tag<TAB>text> <out tsv> [--plain]
//   --plain: skip the normalizer (the old tool's behaviour), for comparison only.
import { espeak } from '../../../app/vendor/kokoro/kokoro.web.js';
import { PiperVoice } from '../../../app/js/piper.js';
import { normText, dropG } from './phone_norm.mjs';
import fs from 'fs';
const args = process.argv.slice(2);
const plain = args.includes('--plain');
const [cfgP, tsvP, outP] = args.filter(a => !a.startsWith('--'));
const v = new PiperVoice(null, await espeak, null, JSON.parse(fs.readFileSync(cfgP)));
const known = new Set(Object.keys(v.map)); const missing = {};
const out = [];
for (const row of fs.readFileSync(tsvP, 'utf8').split('\n').filter(Boolean)) {
  const [id, , text] = row.split('\t');
  const sents = plain ? v.phonemize(text) : dropG(v.phonemize(normText(text)));
  for (const s of sents) for (const p of s) if (!known.has(p)) missing[p] = (missing[p] || 0) + 1;
  const ids = sents.flatMap(s => v.ids(s));   // the trainer joins sentences the same way
  out.push(`${id}\t${ids.join(' ')}\t${sents.map(s => s.join('')).join(' | ')}`);
}
fs.writeFileSync(outP, out.join('\n') + '\n');
console.log(out.length, 'lines; symbols not in the map:', JSON.stringify(missing));
