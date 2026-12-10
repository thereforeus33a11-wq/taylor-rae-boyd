// The phone's phonemizer for Kokoro: her spelling normalizer (voice_pod/phone_norm.mjs normText), then kokoro-js's own
// phonemize() (espeak-ng en-us inside live/vendor/kokoro/kokoro.web.js, plus kokoro-js's post-processing), then
// phone_norm's dropG (unstressed word-final ɪŋ -> ɪn). kokoro_phon.web.mjs is a byte-identical copy of the vendored
// bundle except that its export line also exports the internal phonemize function (df).
// Usage: node phon.mjs <lines.json> <out.json>
import { phonemize } from './kokoro_phon.web.mjs';
import { normText, dropG } from '/home/user/kyoko-agent/taylor/voice_pod/phone_norm.mjs';
import fs from 'fs';
const [inP, outP] = process.argv.slice(2);
const { lines } = JSON.parse(fs.readFileSync(inP, 'utf8'));
const out = [];
for (const [i, line] of lines.entries()) {
  const norm = normText(line);
  const raw = await phonemize(norm, 'a');
  const std = dropG([[...raw]])[0].join('');
  const plain = await phonemize(line, 'a');          // no normalizer, for the log only
  out.push({ i, text: line, norm, espeak_plain: plain, espeak_norm: raw, std });
}
fs.writeFileSync(outP, JSON.stringify(out, null, 1));
for (const o of out) console.log(o.i, o.norm, '\n   ', o.std);
