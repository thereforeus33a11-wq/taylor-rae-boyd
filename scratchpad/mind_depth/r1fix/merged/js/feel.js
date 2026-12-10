// <feel> in his own words. He names how he feels however he names it; this only works out which of the rig's 13 faces
// goes with it and how good or bad it sits. His word is never rejected or rewritten. No DOM: the page and the runner
// both use it.

export const FACES = ['neutral', 'smile', 'grin', 'laugh', 'angry', 'annoyed', 'sad', 'shy', 'smug', 'surprised', 'think', 'worried', 'pout'];

// how a face sits on the valence line the body reads (baseline 0.45)
export const VALENCE = { neutral: 0.3, smile: 0.75, grin: 0.85, laugh: 0.95, smug: 0.65, shy: 0.45, surprised: 0.35, think: 0.3,
  worried: -0.3, sad: -0.6, pout: -0.2, annoyed: -0.5, angry: -0.8 };

// his words -> [face, how good or bad it sits (-1..1)]
const WORDS = {
  // good in himself
  pleased: ['smile', 0.6], 'pleased with myself': ['smug', 0.6], smug: ['smug', 0.5], tickled: ['laugh', 0.7],
  cackling: ['laugh', 0.8], giggly: ['laugh', 0.7], giddy: ['laugh', 0.8], silly: ['laugh', 0.6], delighted: ['laugh', 0.8],
  happy: ['smile', 0.7], glad: ['smile', 0.6], good: ['smile', 0.5], content: ['smile', 0.5], cozy: ['smile', 0.5],
  relaxed: ['smile', 0.4], relieved: ['smile', 0.5], grateful: ['smile', 0.6], sweet: ['smile', 0.5], warm: ['smile', 0.5],
  loved: ['smile', 0.7], adored: ['smile', 0.7], seen: ['smile', 0.5], pampered: ['smile', 0.6], cute: ['smile', 0.6],
  pretty: ['smile', 0.6], tender: ['smile', 0.4], soft: ['smile', 0.4], smitten: ['smile', 0.6], amused: ['grin', 0.5],
  excited: ['grin', 0.7], hyped: ['grin', 0.7], thrilled: ['grin', 0.8], eager: ['grin', 0.6], keen: ['grin', 0.5],
  // proud of what he's got
  vain: ['smug', 0.5], preening: ['smug', 0.5], proud: ['smug', 0.6], cocky: ['smug', 0.5], confident: ['smug', 0.5],
  gorgeous: ['smug', 0.6], hot: ['smug', 0.6], fabulous: ['smug', 0.7], serving: ['smug', 0.7], 'feeling myself': ['smug', 0.6],
  'full of myself': ['smug', 0.5], 'dolled up': ['smug', 0.6], 'done up': ['smug', 0.6], primped: ['smug', 0.5],
  spoiled: ['smug', 0.4], triumphant: ['smug', 0.7], admired: ['smug', 0.6], unbothered: ['smug', 0.2], sly: ['smug', 0.4],
  sneer: ['smug', 0.3], smirk: ['smug', 0.4], sassy: ['smug', 0.3],
  // wanting
  wanting: ['grin', 0.5], horny: ['grin', 0.6], 'turned on': ['grin', 0.6], hungry: ['grin', 0.4], thirsty: ['grin', 0.4],
  flirty: ['grin', 0.6], frisky: ['grin', 0.6], naughty: ['grin', 0.6], slutty: ['grin', 0.6], lusty: ['grin', 0.6],
  'hot and bothered': ['grin', 0.6], teasing: ['grin', 0.5], playful: ['grin', 0.5], cheeky: ['grin', 0.5],
  devilish: ['grin', 0.5], wicked: ['grin', 0.5], mischievous: ['grin', 0.5], needy: ['pout', 0.1], bratty: ['pout', 0.2],
  // sharp
  petty: ['smug', 0.1], catty: ['smug', 0.2], bitchy: ['annoyed', 0.1], mean: ['annoyed', -0.2], snippy: ['annoyed', -0.3],
  salty: ['annoyed', -0.3], spiteful: ['annoyed', -0.3], sore: ['annoyed', -0.4], cranky: ['annoyed', -0.4],
  irritated: ['annoyed', -0.5], annoyed: ['annoyed', -0.5], offended: ['annoyed', -0.5], bitter: ['annoyed', -0.5],
  'grossed out': ['annoyed', -0.5], disgusted: ['annoyed', -0.6], 'fed up': ['annoyed', -0.6], 'over it': ['annoyed', -0.4],
  done: ['annoyed', -0.4], bothered: ['annoyed', -0.3],
  pissy: ['annoyed', -0.4], miffed: ['annoyed', -0.3], ticked: ['annoyed', -0.5], 'ticked off': ['annoyed', -0.5],
  hangry: ['annoyed', -0.3], impatient: ['annoyed', -0.3], shady: ['smug', 0], snide: ['smug', 0],
  mad: ['angry', -0.7], angry: ['angry', -0.8], pissed: ['angry', -0.8], 'pissed off': ['angry', -0.8],
  insulted: ['angry', -0.6], furious: ['angry', -0.9], livid: ['angry', -0.9],
  // put out
  'put out': ['pout', -0.3], sulky: ['pout', -0.4], pouty: ['pout', -0.2], huffy: ['pout', -0.3], grumpy: ['pout', -0.4],
  moody: ['pout', -0.3], 'in a mood': ['pout', -0.3], whiny: ['pout', -0.3], jealous: ['pout', -0.4], envious: ['pout', -0.3],
  ignored: ['pout', -0.5], 'left on read': ['pout', -0.5], neglected: ['pout', -0.5], 'bent out of shape': ['pout', -0.4],
  achy: ['pout', -0.3], hungover: ['pout', -0.4], flustered: ['pout', 0.3],
  // low
  sad: ['sad', -0.6], blue: ['sad', -0.4], down: ['sad', -0.4], low: ['sad', -0.4], gloomy: ['sad', -0.4],
  hurt: ['sad', -0.6], stung: ['sad', -0.5], lonesome: ['sad', -0.5], lonely: ['sad', -0.5], homesick: ['sad', -0.4],
  wistful: ['sad', -0.2], lost: ['sad', -0.3], rejected: ['sad', -0.6], ashamed: ['sad', -0.6], drained: ['sad', -0.4],
  exhausted: ['sad', -0.5], miserable: ['sad', -0.8], heartbroken: ['sad', -0.9], crushed: ['sad', -0.8],
  // uneasy
  worried: ['worried', -0.4], 'on edge': ['worried', -0.5], nervous: ['worried', -0.3], anxious: ['worried', -0.5],
  scared: ['worried', -0.7], unsure: ['worried', -0.2], guilty: ['worried', -0.4], sorry: ['worried', -0.3],
  awkward: ['worried', -0.2],
  shy: ['shy', 0.2], embarrassed: ['shy', -0.1],
  // thinking it over
  curious: ['think', 0.3], nosy: ['think', 0.3], interested: ['think', 0.3], intrigued: ['think', 0.4],
  thoughtful: ['think', 0.1], pensive: ['think', -0.1], confused: ['think', -0.1], restless: ['think', -0.1],
  // caught out
  stunned: ['surprised', 0], 'caught off guard': ['surprised', 0.1], surprised: ['surprised', 0.1], startled: ['surprised', 0],
  shocked: ['surprised', -0.1], 'taken aback': ['surprised', -0.1], spooked: ['surprised', -0.3],
  // flat
  bored: ['neutral', -0.2], tired: ['neutral', -0.2], sleepy: ['neutral', -0.1], wiped: ['neutral', -0.3],
  lazy: ['neutral', 0.1], chill: ['neutral', 0.3], calm: ['neutral', 0.3], fine: ['neutral', 0.1], okay: ['neutral', 0.1],
  meh: ['neutral', -0.1],
};
// a face name used as a word ("grinning", "laugh") sits where the face does
const FACE_WORDS = { neutral: 0, smile: 0.6, smiling: 0.6, grin: 0.6, grinning: 0.6, laugh: 0.8, laughing: 0.8,
  think: 0.1, thinking: 0.1, pout: -0.3, pouting: -0.3 };
const FACE_OF = { smiling: 'smile', grinning: 'grin', laughing: 'laugh', thinking: 'think', pouting: 'pout' };
// a word nothing above knows: neutral, a little low if it carries one of these
const NEG_RE = /\b(?:not|bad|awful|hate|sick|ugh|cry(?:ing)?|worse|rough|shit(?:ty)?|terrible|upset|mess(?:ed)?|broke(?:n)?|gross|pain|aching)\b/i;

// (MIND1) which family a word belongs to: how it moves him (js/life.js keeps one felt state per family, each fading at
// its own pace) and what it steers. Face and valence above are unchanged; this only sorts his words.
export const FAMILIES = ['hot', 'edge', 'sulk', 'low', 'glow', 'spark', 'want', 'uneasy', 'curious'];
const FAM_WORDS = {
  // loud and quick: "fast and loud ... gone in minutes"
  hot: ['irritated', 'annoyed', 'cranky', 'offended', 'bitter', 'fed up', 'bothered', 'mad', 'angry', 'pissed', 'pissed off',
    'insulted', 'furious', 'livid', 'grossed out', 'disgusted', 'pissy', 'miffed', 'ticked', 'ticked off', 'hangry', 'impatient'],
  // contempt, petty, keeps score
  edge: ['petty', 'catty', 'bitchy', 'mean', 'snippy', 'salty', 'spiteful', 'sneer', 'shady', 'snide', 'sassy', 'bratty'],
  // going quiet, three-word answers
  sulk: ['sore', 'put out', 'sulky', 'pouty', 'huffy', 'grumpy', 'moody', 'in a mood', 'whiny', 'jealous', 'envious', 'ignored',
    'left on read', 'neglected', 'bent out of shape', 'over it', 'done'],
  low: ['sad', 'blue', 'down', 'low', 'gloomy', 'hurt', 'stung', 'lonesome', 'lonely', 'homesick', 'wistful', 'lost', 'rejected',
    'ashamed', 'drained', 'exhausted', 'miserable', 'heartbroken', 'crushed', 'tired', 'sleepy', 'wiped', 'achy', 'hungover',
    'hungry', 'meh'],
  // pleased with himself (his resting state has some of it)
  glow: ['pleased', 'pleased with myself', 'smug', 'vain', 'preening', 'proud', 'cocky', 'confident', 'gorgeous', 'hot', 'fabulous',
    'serving', 'feeling myself', 'full of myself', 'dolled up', 'done up', 'primped', 'spoiled', 'triumphant', 'admired',
    'unbothered', 'sly', 'smirk', 'good', 'content', 'cozy', 'relaxed', 'relieved', 'grateful', 'sweet', 'warm', 'loved', 'adored',
    'seen', 'pampered', 'cute', 'pretty', 'tender', 'soft', 'smitten', 'lazy', 'chill', 'calm', 'fine', 'okay'],
  // amused more than warm (his resting state has some of it)
  spark: ['tickled', 'cackling', 'giggly', 'giddy', 'silly', 'delighted', 'amused', 'excited', 'hyped', 'thrilled', 'eager', 'keen',
    'happy', 'glad', 'playful', 'cheeky', 'mischievous', 'teasing', 'devilish', 'wicked'],
  want: ['wanting', 'horny', 'turned on', 'thirsty', 'flirty', 'frisky', 'naughty', 'slutty', 'lusty', 'hot and bothered', 'needy'],
  uneasy: ['worried', 'on edge', 'nervous', 'anxious', 'scared', 'unsure', 'guilty', 'sorry', 'awkward', 'shy', 'embarrassed',
    'flustered', 'spooked', 'stunned', 'caught off guard', 'startled', 'shocked', 'taken aback'],
  curious: ['curious', 'nosy', 'interested', 'intrigued', 'restless', 'thoughtful', 'pensive', 'confused', 'surprised', 'bored'],
};
const FAMILY = {};
for (const [f, ws] of Object.entries(FAM_WORDS)) for (const w of ws) FAMILY[w] = f;
const FACE_FAMILY = { smile: 'spark', smiling: 'spark', grin: 'spark', grinning: 'spark', laugh: 'spark', laughing: 'spark',
  pout: 'sulk', pouting: 'sulk', think: 'curious', thinking: 'curious' };
// a negator within two words before his word turns it ("not pleased", "ain't mad", "no longer bothered")
const NEGATOR_RE = /\b(?:not|ain'?t|isn'?t|never|hardly|no\s+longer)\s+(?:\S+\s+)?$/i;

const KEYS = Object.keys(WORDS).sort((a, b) => b.length - a.length);
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const KEY_RE = KEYS.map(k => [k, new RegExp(`(?:^|[^a-z])${esc(k).replace(/ /g, '\\s+')}(?:$|[^a-z])`, 'i')]);
const clamp01 = (x) => Math.max(0, Math.min(1, x));

// the phrase he wrote, read: { word, about, strength, low, key, negated }. key is the word of WORDS it names (or a face
// name used as a word), negated when a negator sits within two words before it
function readPhrase(raw) {
  let text = String(raw ?? '');
  let about = null;
  const bar = text.indexOf('|');
  if (bar >= 0) {
    const rest = text.slice(bar + 1);
    const m = rest.match(/^\s*about\s*:\s*([\s\S]*)$/i);
    about = (m ? m[1] : rest).trim() || null;
    text = text.slice(0, bar);
  }
  text = text.replace(/\s+/g, ' ').trim();
  let strength = 0.5;
  const sm = text.match(/[\s,]*(-?\d*\.?\d+)\s*(%)?$/);
  if (sm && /\d/.test(sm[1])) {
    let n = parseFloat(sm[1]);
    if (sm[2]) n /= 100;
    if (Number.isFinite(n)) strength = clamp01(n);
    text = text.slice(0, sm.index).trim();
  }
  const word = text;
  const low = word.toLowerCase().replace(/[^\w\s'-]+/g, ' ').replace(/\s+/g, ' ').trim();
  let key = null, faceWord = null, at = 0;
  if (WORDS[low]) key = low;
  else if (low in FACE_WORDS) faceWord = low;
  if (!key && !faceWord) {
    for (const [k, re] of KEY_RE) { const m = re.exec(low); if (m) { key = k; at = m.index + (/^[a-z]/.test(m[0]) ? 0 : 1); break; } }
  }
  if (!key && !faceWord) {
    let pos = 0;
    for (const w of low.split(/([^a-z]+)/)) {
      if (w && w in FACE_WORDS) { faceWord = w; at = pos; break; }
      pos += w.length;
    }
  }
  const negated = (key || faceWord) && at > 0 ? NEGATOR_RE.test(low.slice(0, at)) : false;
  return { word, about, strength, low, key, faceWord, negated };
}

// (MIND1) the family his word belongs to, and how a negator turns it: a negated glow or spark is a sulk at 0.6 of
// the strength ("not pleased"); a negated sore word is no feeling to steer by ("not mad"). { family, scale, negated }
export function affectOf(raw) {
  const r = readPhrase(raw);
  let family = r.key ? FAMILY[r.key] || null : r.faceWord ? FACE_FAMILY[r.faceWord] || null : null;
  let scale = 1;
  if (family && r.negated) {
    if (family === 'glow' || family === 'spark') { family = 'sulk'; scale = 0.6; }
    else { family = null; scale = 0; }
  }
  return { family, scale, negated: !!r.negated };
}
export const familyOf = (raw) => affectOf(raw).family;

// "<feel>WORDS [STRENGTH] [| about: THING]</feel>" -> { word, face, valence, strength, about }
export function feelOf(raw) {
  let text = String(raw ?? '');
  let about = null;
  const bar = text.indexOf('|');
  if (bar >= 0) {
    const rest = text.slice(bar + 1);
    const m = rest.match(/^\s*about\s*:\s*([\s\S]*)$/i);
    about = (m ? m[1] : rest).trim() || null;
    text = text.slice(0, bar);
  }
  text = text.replace(/\s+/g, ' ').trim();
  let strength = 0.5;
  const sm = text.match(/[\s,]*(-?\d*\.?\d+)\s*(%)?$/);
  if (sm && /\d/.test(sm[1])) {
    let n = parseFloat(sm[1]);
    if (sm[2]) n /= 100;
    if (Number.isFinite(n)) strength = clamp01(n);
    text = text.slice(0, sm.index).trim();
  }
  const word = text;
  const low = word.toLowerCase().replace(/[^\w\s'-]+/g, ' ').replace(/\s+/g, ' ').trim();
  let face = null, valence = 0;
  if (WORDS[low]) [face, valence] = WORDS[low];
  else if (low in FACE_WORDS) { face = FACE_OF[low] || low; valence = FACE_WORDS[low]; }
  if (!face) {
    for (const [k, re] of KEY_RE) if (re.test(low)) { [face, valence] = WORDS[k]; break; }
  }
  if (!face) {
    for (const w of low.split(/[^a-z]+/)) if (w && w in FACE_WORDS) { face = FACE_OF[w] || w; valence = FACE_WORDS[w]; break; }
  }
  if (!face) { face = 'neutral'; valence = NEG_RE.test(low) ? -0.2 : 0; }
  if (!FACES.includes(face)) face = 'neutral';
  // (MIND1) "not pleased" sits low and pouts; "not mad" sits easy
  const r = readPhrase(raw);
  if (r.negated) {
    const fam = r.key ? FAMILY[r.key] : r.faceWord ? FACE_FAMILY[r.faceWord] : null;
    if (fam === 'glow' || fam === 'spark') { face = 'pout'; valence = -0.3; }
    else { face = 'neutral'; valence = 0.1; }
  }
  return { word, face, valence, strength, about };
}

// his wanting words (V11: they raise the appetite once per feel)
// (MIND1) "hungry" is food, not him wanting: it's out
export const WANTING_RE = /\b(?:wanting|horny|turned on|thirsty|frisky|lusty|slutty|hot and bothered|needy|naughty)\b/i;

export const WORD_COUNT = KEYS.length;
