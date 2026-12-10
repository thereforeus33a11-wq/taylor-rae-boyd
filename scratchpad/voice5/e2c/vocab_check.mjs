// Which IPA symbols survive the phone's own Kokoro tokenizer (transformers.js inside the vendored kokoro-js bundle,
// with the model's tokenizer.json)? Its normalizer deletes every character outside the vocab, silently.
import { transformers } from './kokoro_phon.web.mjs';
import fs from 'fs';
const M = '/home/user/kyoko-agent/taylor/live/vendor/kokoro/models/kokoro/';
const tok = new transformers.PreTrainedTokenizer(JSON.parse(fs.readFileSync(M + 'tokenizer.json', 'utf8')),
                                                 JSON.parse(fs.readFileSync(M + 'tokenizer_config.json', 'utf8')));
const cands = ['ʉ','ʉː','ɵ','y','yː','ɨ','ø','œ','ʏ','ɘ','ɞ','æ','ɜ','ə','ɛ','ɪ','ʊ','ᵻ','ɐ','ɑ','ɒ','ɔ','ʌ','ɚ','ɝ','ɤ','ɯ','e','o','u','i','a',
  'ː','ˑ','ˈ','ˌ','ʔ','ɾ','ɹ','ɻ','ŋ','A','I','O','W','Y','Q','ᵊ','ɫ','ɬ','ʍ','ʷ','ʰ','̃','ɡ','g','r'];
const vocab = JSON.parse(fs.readFileSync(M + 'tokenizer.json', 'utf8')).model.vocab;
const out = {};
for (const c of cands) {
  const ids = tok.encode(c).slice(1, -1);   // same normalizer + pre-tokenizer as tok(); encode() skips the tensor
  const want = [...c].map(x => vocab[x]);
  out[c] = { ids, kept: ids.length === [...c].length && want.every((w, i) => w === ids[i]) ,
             cps: [...c].map(x => 'U+' + x.codePointAt(0).toString(16).toUpperCase().padStart(4, '0')).join(' ') };
}
fs.writeFileSync('vocab_check.json', JSON.stringify(out, null, 1));
for (const [c, o] of Object.entries(out)) console.log(JSON.stringify(c), o.cps, o.kept ? 'KEPT' : 'DROPPED', o.ids.join(','));
