// The test canary for his secrets and every test secret built from it (SECRET_SPEC §8, PKG_SECRET §3.2): the same
// pieces and the same joins as secret_canary.py (test_secret.py checks both agree). No file holds a joined string.

const F = ['Tav', 'rel', 'lo'];
const S = ['Mor', 'van', 'cett'];
const N = ['73', '51'];
const W = [['win', 'dow'], ['gar', 'den']];
const P1 = ['Ostr', 'avelle'];
const P2 = ['Lun', 'dra', 'port'];
const N1 = ['Bri', 'zel', 'da'];
const N2 = ['Fen', 'wicke'];
const N3 = ['Cor', 'va', 'dine'];
const Y1 = ['19', '64'];
const Y2 = ['20', '19'];
const SYL = ['qu', 'zor', 'vex', 'lim', 'dra', 'pel', 'tok', 'nur', 'sav', 'gri', 'mol', 'fen', 'bax', 'rud', 'yel', 'kos'];

export const FIRST = F.join('');
export const SURNAME = S.join('');
export const NUMBER = N.join('');
export const NOUNS = W.map(w => w.join(''));
export const CANARY = [FIRST, SURNAME, NUMBER, ...NOUNS].join(' ');

export const SURNAME_TYPO = SURNAME.slice(0, -3) + 'i' + SURNAME.slice(-2);
export const NUMBER_DASH = N[0] + '-' + N[1];
export const NOUN_PLURAL = NOUNS[0] + 's';
export const PARAPHRASE = 'the man with the odd name keeps a lamp near the glass by the flowers';

export const PLACE = P1.join('');
export const PLACE2 = P2.join('');
export const NAME = N1.join('');
export const NAME2 = N2.join('');
export const NAME3 = N3.join('');
export const CODE_YEAR = Y1.join('');
export const YEAR = Y2.join('');

export const MOVE = "I don't want to move to " + PLACE;
export const BACK = "I'm not going back to " + PLACE;
export const LOVE = 'I think I love ' + NAME;
export const COULDNT = 'i couldnt tell ' + NAME2;
export const COULDNT_APOS = "I couldn't tell " + NAME2;
export const CODE = 'the code is ' + CODE_YEAR;
export const SECOND = NAME3 + ' moved to ' + PLACE2 + ' in ' + YEAR;
export const MY = 'my ' + NAME;
export const LOVE_HIM = 'I think I love him';

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1) >>> 0;
    t = (t ^ ((t + (Math.imul(t ^ (t >>> 7), t | 61) >>> 0)) >>> 0)) >>> 0;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const FILLER = ['the', 'house', 'was', 'quiet', 'and', 'we', 'sat', 'by', 'the', 'window', 'for', 'a', 'long', 'time',
  'talking', 'about', 'nothing', 'much', 'then', 'she', 'said', 'it', 'would', 'rain', 'later', 'so', 'we',
  'went', 'inside', 'made', 'coffee', 'watched', 'the', 'road', 'there', 'were', 'birds', 'on', 'wire',
  'every', 'morning', 'after', 'that', 'people', 'walked', 'past', 'with', 'dogs', 'children', 'laughed',
  'in', 'yard', 'next', 'door', 'old', 'car', 'never', 'started', 'first', 'try', 'summer', 'came', 'early'];
const ORDINALS = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth'];

export function invented(i) {
  const s = SYL[i % 16] + SYL[Math.floor(i / 16) % 16] + SYL[Math.floor(i / 256) % 16] + 'ath';
  return s[0].toUpperCase() + s.slice(1);
}

export function longStandin(i, n = 16000, seed = null) {
  const r = mulberry32(seed != null ? seed : 1000 + i);
  const tok = invented(i);
  const head = `This is the ${ORDINALS[i % 10]} stand-in about ${tok} and the number ${i}.`;
  const words = [];
  let k = 0, len = 0;
  while (head.length + 1 + len < n + 20) {
    k++;
    words.push(FILLER[Math.floor(r() * FILLER.length)]);
    if (k % 11 === 0) words[words.length - 1] += '.';
    len += words[words.length - 1].length + 1;
  }
  return (head + ' ' + words.join(' ')).slice(0, n);
}

export function shortStandin(i, sentences = 2, seed = null) {
  const r = mulberry32(seed != null ? seed : 5000 + i);
  const out = [`This is the ${ORDINALS[i % 10]} note about ${invented(i)}.`];
  for (let s = 1; s < sentences; s++) {
    const k = 4 + Math.floor(r() * 8);
    const w = [];
    for (let j = 0; j < k; j++) w.push(FILLER[Math.floor(r() * FILLER.length)]);
    const t = w.join(' ');
    out.push(t[0].toUpperCase() + t.slice(1) + '.');
  }
  return out.join(' ');
}

export const variants = () => [SURNAME_TYPO, NUMBER_DASH];
