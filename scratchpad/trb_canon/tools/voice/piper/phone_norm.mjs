// His spelling -> what the phone's espeak-ng should hear, and his dropped g on the phonemes.
// Used in TWO places that must agree exactly:
//   1. ids_v2.mjs, which makes the training ids (phone_ids_v2.tsv) from the line set;
//   2. the phone (app/js/piper.js), before and after phonemize (see runtime_mood_patch.md).
// Both functions are idempotent, so applying them twice changes nothing.
//
// Why: the phone's espeak-ng reads his spellings wrong ("ridin'" -> "riddin", "ye" -> "yee", "ol'" -> "all",
// "mm-hm" -> "em em aitch em", "HOT" -> "aitch oh tee"). His text keeps his spelling; only the phonemizer
// sees this normalized copy.

const ACRONYMS = new Set(['OK', 'ATM', 'USA', 'AC', 'ID', 'UPS', 'ASAP', 'ETA', 'IOU', 'EMS', 'ICU', 'ATV', 'UTV', 'SUV',
  'BBQ', 'DIY', 'RV', 'AM', 'PM', 'AI', 'TV', 'GPS', 'DJ', 'PE', 'IRS', 'DMV', 'FAQ', 'USB', 'PIN', 'ER', 'CEO']);
// stretched words: "onnnn" -> "on", but "cooool" -> "cool"
const DOUBLE_OK = new Set(['cool', 'good', 'too', 'soon', 'food', 'boo', 'ooh', 'see', 'free', 'wee', 'whee', 'yeehaw',
  'all', 'well', 'hell', 'yall', 'sooner', 'bless', 'yess', 'loose', 'moon', 'noon', 'need', 'feel', 'sweet', 'teeth']);

function destretch(w) {
  if (!/(\p{L})\1\1/u.test(w)) return w;
  const two = w.replace(/(\p{L})\1{2,}/gu, '$1$1');
  return DOUBLE_OK.has(two.toLowerCase()) ? two : w.replace(/(\p{L})\1{2,}/gu, '$1');
}

const keepCase = (from, to) => (from[0] === from[0].toUpperCase() ? to[0].toUpperCase() + to.slice(1) : to);

export function normText(text) {
  let t = String(text);
  t = t.replace(/\s+[-–—]+\s+|[—–]/g, ', ');                         // spaced hyphen / dashes -> a beat
  t = t.replace(/\p{L}+/gu, w => destretch(w));                     // onnnn -> on
  t = t.replace(/\b\p{Lu}{2,}\b/gu, w =>                            // HOT -> hot, GPS stays
    ACRONYMS.has(w) || !/[AEIOUY]/.test(w) ? w : w.toLowerCase());
  t = t.replace(/\b(\p{L}{2,})in'(?!\p{L})/gu, '$1ing');            // ridin' -> riding (dropG makes it -in again)
  t = t.replace(/\bye\b/gi, m => keepCase(m, 'ya'));                // ye -> ya (never "yee")
  t = t.replace(/\bya'll\b/gi, m => keepCase(m, "y'all"));
  t = t.replace(/\bol'(?!\p{L})/gi, m => keepCase(m, 'ole'));       // ol' -> ole (not "all")
  t = t.replace(/\bhon\b/gi, m => keepCase(m, 'hun'));
  t = t.replace(/\bta\b/gi, m => keepCase(m, 'to'));                // fixin' ta -> fixin' to (tuh)
  t = t.replace(/\ba'?ight\b/gi, m => keepCase(m, 'ight'));         // aight -> "ight" (not "eight")
  t = t.replace(/\b(?:m+-?h+m+|m+\s+h+m+|uh-?hm+)\b/gi, m => keepCase(m, 'uh-huh'));  // mm-hm -> uh-huh
  t = t.replace(/\bm{2,}\b/gi, m => keepCase(m, 'hmm'));            // mmm -> hmm
  t = t.replace(/\b(?:pf+t*|psh+|hmph|tsk)\b[.!,]?/gi, '');         // sounds espeak would spell out
  return t.replace(/\s+/g, ' ').replace(/\s+([.,!?;:])/g, '$1').trim();
}

// Every unstressed word-final -ing is -in' in his mouth: ɪŋ -> ɪn at a word end, unless the syllable is stressed
// (thing, bring, king: "ˈɪŋ"; anything, everything: "ˌɪŋ" keep the g). Works on PiperVoice.phonemize() output.
const END = /^[\s.,!?;:]$/;
export function dropG(sentences) {
  return sentences.map(s => s.map((p, i) =>
    (p === 'ŋ' && s[i - 1] === 'ɪ' && (i + 1 === s.length || END.test(s[i + 1])) && s[i - 2] !== 'ˈ' && s[i - 2] !== 'ˌ')
      ? 'n' : p));
}
