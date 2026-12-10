// texas_rules.mjs: subtle rural East Texas vowel rules for Taylor's phone voice (Kokoro-82M, kokoro-js).
//
// A pure, deterministic function over the phone's phoneme string:
//   normText (voice_pod/phone_norm.mjs) -> kokoro-js phonemize (espeak-ng en-us) -> dropG -> texas(ph) -> tokenizer.
// It only rewrites vowels inside words; spaces, punctuation, stress marks and every r are kept exactly. The Python twin
// is texas_rules.py; both are checked byte for byte on the same test set (test_rules.mjs / test_rules.py).
//
// Every symbol written here is in Kokoro's vocabulary (vocab_check.mjs: the tokenizer's normalizer silently DELETES
// anything else, e.g. ʉ, ɵ, ɝ, ɫ, ˑ).
//
// Rules (on espeak's output, where a stress mark sits directly before the stressed vowel):
//   PRICE    /aɪ/ -> [aː] at a word end and before a voiced sound; [aɪ] kept before a voiceless one.   (rwA)
//   PINPEN   /ɛ/ -> [ɪ] directly before n or m (ten = tin, them = thim, again = agin).                (rwA)
//   MOUTH    /aʊ/ -> [æʊ] everywhere (fronted onset: now, down, out).                                  (R1)
//   GOAT     stressed /oʊ/ -> [əʊ] (centralised onset), never before l (told, whole stay back).      (R1)
//   GOOSE    stressed /uː/ -> GOOSE_SYM (fronted), never before l (school, cool stay back).          (R1)
//   FACE     stressed /eɪ/ -> [ɛɪ] (lowered onset, the Southern shift), never before l.              (R2)
//   PRICE_VL [aː] also before a voiceless sound in a few very common words only (like, right, night). (R3)
//   DRAWL    phrase-final content word: its primary-stressed vowel, if short, gets the length mark ː
//            (on a diphthong's first part: æʊ -> æːʊ). No breaking, no new glides.                   (R4)
// Function words are never lengthened (DRAWL) and never reduced: "my" is [maː], never [mə]; "I" is [aː].
// "-in'" for unstressed -ing is already done by phone_norm.dropG before this runs.

export const GOOSE_SYM = 'ɨː';   // nearest supported stand-in for [ʉː]; chosen by the formant/ASR probe (probe/)
export const GOAT_SYM = 'əʊ';

export const PRESETS = {
  std: [],
  rwA: ['PRICE', 'PINPEN'],
  R1: ['PRICE', 'PINPEN', 'MOUTH', 'GOAT', 'GOOSE'],
  R2: ['PRICE', 'PINPEN', 'MOUTH', 'GOAT', 'GOOSE', 'FACE'],
  R3: ['PRICE', 'PINPEN', 'MOUTH', 'GOAT', 'GOOSE', 'FACE', 'PRICE_VL'],
  R4: ['PRICE', 'PINPEN', 'MOUTH', 'GOAT', 'GOOSE', 'FACE', 'DRAWL'],
};

// Characters that separate words (Kokoro's punctuation, spaces, and the " | " sentence joiner of the Piper path).
const SEP = new Set([...' \t\n;:,.!?—…"()“”«»¡¿|']);
// A phrase ends at one of these (or at the end of the string).
const PHRASE_END = new Set([...';:,.!?—…|']);
const STRESS = new Set(['ˈ', 'ˌ']);
const VOICELESS = new Set([...'ptkfθsʃhçxʧ']);   // tʃ starts with t
const VOWEL = new Set([...'aeiouæɐɑɒɔəɚɛɜɪʊʌᵻᵊyøœɨɯɤAIOQWY']);
// R3: PRICE stays a monophthong before a voiceless sound in these words only (keys: the std word without stress marks).
const PRICE_VL_WORDS = new Set(['laɪk', 'laɪks', 'ɹaɪt', 'ɔːlɹaɪt', 'naɪt', 'naɪts', 'tənaɪt']);
// R4: never lengthened, even phrase-finally (pronouns, articles, clitics, short prepositions, auxiliaries).
const NO_DRAWL = new Set(['aɪ', 'maɪ', 'miː', 'mi', 'juː', 'jʊ', 'jɐ', 'jə', 'jɚ', 'hiː', 'hɪm', 'ɪm', 'hɜː', 'ʃiː', 'ɪt',
  'ɪts', 'wiː', 'ʌs', 'ðeɪ', 'ðɛm', 'ðəm', 'ɛm', 'əm', 'ðə', 'ɐ', 'ə', 'eɪ', 'ɐn', 'æn', 'ən', 'tʊ', 'tə', 'tuː', 'ɔn',
  'ɑːn', 'ɪn', 'æt', 'ɐt', 'ɔf', 'ʌv', 'ɐv', 'ɪz', 'æz', 'wʌz', 'bɪn', 'hæz', 'hæd', 'dʌz', 'ɑːɹ', 'ɚ']);

const strip = w => w.filter(c => !STRESS.has(c)).join('');

// One word (an array of code points, no separators) -> [new word, list of rule names that fired].
function word(w, rules, phraseFinal) {
  const key = strip(w);
  const fired = [];
  const on = r => rules.includes(r);
  let out = [];
  // PRICE (+ PRICE_VL)
  for (let i = 0; i < w.length; i++) {
    if (on('PRICE') && w[i] === 'a' && w[i + 1] === 'ɪ') {
      let j = i + 2;
      while (j < w.length && STRESS.has(w[j])) j++;
      const nxt = j < w.length ? w[j] : null;
      const vl = nxt !== null && VOICELESS.has(nxt);
      if (!vl || (on('PRICE_VL') && PRICE_VL_WORDS.has(key))) {
        out.push('a', 'ː'); fired.push(vl ? 'PRICE_VL' : 'PRICE'); i++; continue;
      }
    }
    out.push(w[i]);
  }
  w = out; out = [];
  // PINPEN, MOUTH, GOAT, GOOSE, FACE: one left-to-right pass on the PRICE output
  for (let i = 0; i < w.length; i++) {
    const c = w[i], n1 = w[i + 1], n2 = w[i + 2];
    const stressed = i > 0 && STRESS.has(w[i - 1]);
    if (on('PINPEN') && c === 'ɛ' && (n1 === 'n' || n1 === 'm')) { out.push('ɪ'); fired.push('PINPEN'); continue; }
    if (on('MOUTH') && c === 'a' && n1 === 'ʊ') { out.push('æ', 'ʊ'); fired.push('MOUTH'); i++; continue; }
    if (on('GOAT') && stressed && c === 'o' && n1 === 'ʊ' && n2 !== 'l') {
      out.push(...GOAT_SYM); fired.push('GOAT'); i++; continue;
    }
    if (on('GOOSE') && stressed && c === 'u' && n1 === 'ː' && n2 !== 'l') {
      out.push(...GOOSE_SYM); fired.push('GOOSE'); i++; continue;
    }
    if (on('FACE') && stressed && c === 'e' && n1 === 'ɪ' && n2 !== 'l') {
      out.push('ɛ', 'ɪ'); fired.push('FACE'); i++; continue;
    }
    out.push(c);
  }
  w = out;
  // DRAWL: lengthen the last primary-stressed vowel of a phrase-final content word, if it is not long already
  if (on('DRAWL') && phraseFinal && !NO_DRAWL.has(key)) {
    const p = w.lastIndexOf('ˈ');
    if (p >= 0 && p + 1 < w.length && VOWEL.has(w[p + 1])) {
      let e = p + 1;
      while (e < w.length && (VOWEL.has(w[e]) || w[e] === 'ː')) e++;   // the nucleus: vowels and length marks
      if (!w.slice(p + 1, e).includes('ː')) {
        w = [...w.slice(0, p + 2), 'ː', ...w.slice(p + 2)]; fired.push('DRAWL');
      }
    }
  }
  return [w, fired];
}

// The rules: phonemes (string) -> { out: string, log: [{ i, before, after, rules }] }.
// `rules` is a preset name ('rwA', 'R1'...) or an array of rule names.
export function texasLog(ph, rules = 'R2') {
  const rs = Array.isArray(rules) ? rules : PRESETS[rules];
  if (!rs) throw new Error('unknown preset ' + rules);
  const cps = Array.from(String(ph));
  // tokens: alternating separator runs and words
  const toks = [];
  for (const c of cps) {
    const isSep = SEP.has(c);
    const last = toks[toks.length - 1];
    if (last && last.sep === isSep) last.cs.push(c); else toks.push({ sep: isSep, cs: [c] });
  }
  const log = [];
  let wi = 0;
  for (let t = 0; t < toks.length; t++) {
    if (toks[t].sep) continue;
    const after = toks[t + 1];
    const phraseFinal = !after || after.cs.some(c => PHRASE_END.has(c)) || t + 2 >= toks.length;
    const [nw, fired] = word(toks[t].cs, rs, phraseFinal);
    if (fired.length) log.push({ i: wi, before: toks[t].cs.join(''), after: nw.join(''), rules: fired });
    toks[t].cs = nw;
    wi++;
  }
  return { out: toks.map(t => t.cs.join('')).join(''), log };
}

export function texas(ph, rules = 'R2') {
  return texasLog(ph, rules).out;
}
