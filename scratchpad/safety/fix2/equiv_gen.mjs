// Random texts built only from the table itself plus filler (no authored content); written to a JSON file of strings.
import { KIDGUARD_WORDS as W } from '/home/user/kyoko-agent/taylor/live/js/kidguard_words.js';
import { writeFileSync } from 'node:fs';
let seed = 12345; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const pick = (a) => a[Math.floor(rnd() * a.length)];
const words = [...W.minor.en, ...W.minor.es, ...W.sexual.en, ...W.sexual.es, ...W.alone.words, W.kidAddress.word, W.minorNoun.word,
  ...W.minorNoun.before, ...W.minorNoun.next, ...W.kidAddress.before, ...Object.keys(W.except), ...Object.values(W.except).flatMap(e => e.next),
  ...Object.keys(W.ages.numbers), ...W.ages.before, ...W.ages.after.flat(), ...W.ages.esBefore, ...W.ages.esAfter.flat(), ...W.ages.esAfterEdad.flat(),
  ...Object.keys(W.grades.ordinals), ...W.grades.after, ...W.grades.numberAfter, '12', '9', '15', '17', '30', '12yo', '8yrs', 'of', 'age',
  ...[...W.minor.phrases, ...W.sexual.phrases, ...W.alone.phrases].flat()];
const fill = ['the', 'and', 'a', 'road', 'sugar', 'dog', 'old', 'fence', 'hey', 'well', 'sure', 'okay', 'rain', 'kidding', 'baby', 'little'];
const punct = [' ', ' ', ' ', ', ', '. ', '! ', '? ', '; ', '\n', ' - ', '.\n'];
const tr = [(w) => w, (w) => w, (w) => w, (w) => w.toUpperCase(), (w) => w.split('').join(' '), (w) => w.split('').join('.'),
  (w) => w.replace(/[oieast]/g, c => ({ o: '0', i: '1', e: '3', a: '4', s: '5', t: '7' })[c]), (w) => w.split('').join('​'),
  (w) => w + '́', (w) => [...w.toUpperCase()].map(c => (/[A-Z]/.test(c) ? String.fromCodePoint(0x1D400 + c.charCodeAt(0) - 65) : c)).join('')];
const out = [];
for (let n = 0; n < 20000; n++) {
  const len = 1 + Math.floor(rnd() * 30);
  let s = '';
  for (let i = 0; i < len; i++) { const w = rnd() < 0.45 ? pick(words) : pick(fill); s += pick(tr)(w) + pick(punct); }
  out.push(s);
}
writeFileSync(process.argv[2], JSON.stringify(out));
