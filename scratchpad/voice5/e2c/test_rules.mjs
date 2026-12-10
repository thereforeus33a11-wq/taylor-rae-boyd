// Tests for texas_rules.mjs. Usage: node test_rules.mjs [<corpus.json> <out.json>]
//  1. test_cases.json: [preset, input, expected, why] must match exactly (the Python twin runs the same file).
//  2. Every preset is idempotent on every case (applying it twice changes nothing more).
//  3. Every output symbol is in Kokoro's vocab (the tokenizer would silently delete anything else).
//  4. With a corpus (a JSON list of phoneme strings), writes {preset: [outputs]} for test_rules.py to compare byte for byte.
import fs from 'fs';
import { texas, PRESETS } from './texas_rules.mjs';
const vocab = JSON.parse(fs.readFileSync('/home/user/kyoko-agent/taylor/live/vendor/kokoro/models/kokoro/tokenizer.json', 'utf8')).model.vocab;
const extra = new Set([...' |']);   // the Piper joiner is not a Kokoro symbol; it is never sent to Kokoro
let fail = 0;
const cases = JSON.parse(fs.readFileSync(new URL('./test_cases.json', import.meta.url), 'utf8'));
for (const [p, inp, want, why] of cases) {
  const got = texas(inp, p);
  if (got !== want) { fail++; console.log(`FAIL ${p} ${JSON.stringify(inp)} -> ${JSON.stringify(got)} (want ${JSON.stringify(want)}): ${why}`); }
  for (const q of Object.keys(PRESETS)) {
    const once = texas(inp, q);
    if (texas(once, q) !== once) { fail++; console.log(`FAIL not idempotent ${q} ${JSON.stringify(inp)}`); }
    for (const c of once) if (!(c in vocab) && !extra.has(c)) { fail++; console.log(`FAIL ${q} writes ${c} (not in vocab)`); }
  }
}
console.log(`${cases.length} cases x ${Object.keys(PRESETS).length} presets: ${fail ? fail + ' FAILED' : 'all passed'}`);
const [corpusP, outP] = process.argv.slice(2);
if (corpusP) {
  const corpus = JSON.parse(fs.readFileSync(corpusP, 'utf8'));
  const out = {};
  for (const p of Object.keys(PRESETS)) out[p] = corpus.map(s => texas(s, p));
  fs.writeFileSync(outP, JSON.stringify(out));
  const bad = new Set();
  for (const p of Object.keys(PRESETS)) for (const s of out[p]) for (const c of s) if (!(c in vocab) && !extra.has(c)) bad.add(c);
  console.log(`corpus: ${corpus.length} strings x ${Object.keys(PRESETS).length} presets written to ${outP}; symbols outside vocab in outputs (from the input itself): ${[...bad].join(' ') || 'none'}`);
}
process.exit(fail ? 1 : 0);
