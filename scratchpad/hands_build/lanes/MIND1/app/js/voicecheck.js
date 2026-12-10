// The voice check on his thoughts (MIND1 B4, audit M3). It only ever cuts whole sentences out of what his brain wrote,
// or scores two whole attempts so the better one is kept. It never writes a word, never rewrites one, and never cuts a
// sentence for having slang or his regional words in it. If nothing of his is left, the thought is empty.
//
//   registerOf(text)          how his talk is marked (counts only: measurement, never a reason to cut or redo)
//   flagThought(trace, ctx)   each sentence of a thought with what's wrong with it ([] flags = it's his)
//   repairThought(trace, ctx) the thought with the flagged sentences cut: { final, cut, mostlyCut }
//   himScore(trace, says, ctx) a number, only to choose between two whole attempts (ties keep the first)
//
// ctx: { brackets: [the code's lines this turn, minus IN YOU, the doing quote and their own words],
//        inYou: [IN YOU items], input: their words, docText: his file (the doc-copy check; optional),
//        recent: [his recent thoughts], recentSays: [his last replies], raw: the thought before checkTrace (scoring) }
import { splitSentences, surplus, softOf, words, contentWords, DOC_EXTRA } from './self.js';
import { rerunNorm } from './guards.js';

// ---------------------------------------------------------------------------------------------------------------
// his register, for the meter and the scorer only

const rx = (alts) => new RegExp(`(?<![\\w'])(?:${alts})(?![\\w'])`, 'gi');
export const REGISTER = {
  regional: rx(["y'all", "all y'all", 'fixing to', "fixin' to", 'might could', "ain't", 'reckon', 'welp', 'lord', 'buggy',
    'over yonder', 'a mess of', "how's your mama", 'tump', 'coke', 'yonder'].join('|')),
  online: rx(['be so for real', 'for real', 'the way (?:he|she|they|you|it)', "it's giving", 'mother', 'clocked',
    'unhinged', 'ngl', 'rn', 'idk', 'lmao', 'lmfao', 'lowkey', 'highkey', 'slay', 'not me', 'bestie', 'girlies', 'delulu', 'iykyk',
    'main character', 'discourse', 'serving', 'no because', 'girl'].join('|')),
  pet: rx(['sugar', 'hon', 'honey', "darlin'", 'darlin', 'darling', 'babe', 'baby', 'sweetheart', 'sweetie'].join('|')),
  oldSaying: rx(['bless (?:your|his|her|their) heart', 'poor thing', "hens' teeth", 'sewing machine', 'homemade soap',
    'crooked as a question mark', 'fit to be tied', 'wet hen', "dog won't hunt", 'heavens to betsy', 'mad as a hornet'].join('|')),
  home: rx(['texas', 'east texas', 'tyler', 'longview', 'nacogdoches', 'the gulf', 'gulf', 'piney woods', 'the pines', 'sonic',
    'whataburger', "buc-ee's", 'walmart', 'church', 'fellowship hall', 'mama', 'granny', 'grandma', 'granddad', 'grandpa',
    'county line', 'friday night', 'deer season', 'dallas', 'houston', 'back home', 'window unit', 'humidity'].join('|')),
  femboy: rx(['femboy', 'thigh-highs?', 'thigh highs?', 'skirts?', 'crop(?: top)?', 'choker', 'platforms', 'these hips', 'my hips',
    'my waist', 'a waist', 'eyeliner', 'fishnets', 'pretty boy', 'queer', 'gay', 'twink', 'lip gloss', 'nails done'].join('|')),
  ownMatter: rx(['jeans', 'denim', 'hem', 'seam', 'zipper', 'zip fly', 'selvedge', 'inseam', 'tag', 'label', 'lot', 'listing', 'era',
    'vintage', "\\d0s", "'\\d0s", 'decade', 'price', 'dollars', '\\$\\d+', 'archive', 'runway', 'collection', 'fit', 'fringe',
    'nails', 'gloves', 'boots', 'jacket', 'collar', 'sleeve', 'gown', 'shirt', 'skirt', 'wrangler', "levi's", 'helmut', 'margiela',
    'chain-?stitch(?:ed)?', 'bootcut', 'wide-leg', 'thrift'].join('|')),
};
const SPEECH_KINDS = ['regional', 'online', 'pet', 'oldSaying'];
const hits = (re, t) => (String(t || '').match(new RegExp(re.source, re.flags)) || []).map(x => x.toLowerCase());

// -> { regional, online, pet, oldSaying, home, femboy, ownMatter, stacked } (counts; stacked: sentences with 3+ markers)
export function registerOf(text) {
  const t = String(text || '').replace(/[’‘]/g, "'");
  const out = {};
  for (const k of Object.keys(REGISTER)) out[k] = hits(REGISTER[k], t).length;
  out.stacked = splitSentences(t).filter(s => SPEECH_KINDS.reduce((n, k) => n + hits(REGISTER[k], s).length, 0) >= 3).length;
  return out;
}

// ---------------------------------------------------------------------------------------------------------------
// the flags (each cuts its sentence, docword only logs)

// himself in the third person: his own name as the subject of a sentence (never a bare he/his/him: in his head that's
// the owner, a designer, a man in a story)
const NAME = "Taylor(?:\\s+Rae)?(?:\\s+Boyd)?";
const THIRD_RE = new RegExp(`(?:^|[.!?…;:—–]\\s*|\\b(?:and|but|so|then|now|while)\\s+)${NAME}(?:'s\\s+(?:got|been|gonna|going|not)\\b|\\s+(?!(?:and|or|but|is\\s+here)\\b)(?:is|was|has|had|does|did|can|can't|cannot|will|won't|would|could|should|isn't|wasn't|doesn't|didn't|needs?|wants?|thinks?|knows?|looks?|feels?|says?|said|decides?|considers?|smiles?|notices?|sees?|likes?|loves?|hates?|gets?|goes|went|takes?|makes?|tries|tried|leans?|rolls?|sighs?|laughs?|watches|turns?|keeps?|lets?|figures?|reckons?|[a-z]+s)\\b)`, 'i');
const unquote = (s) => String(s).replace(/"[^"]*"|“[^”]*”/g, ' ');
const isThird = (s) => {
  const t = unquote(s).trim();
  if (new RegExp(`^${NAME}\\s*,`, 'i').test(t)) return false;   // vocative ("Taylor, stop")
  return THIRD_RE.test(t);
};

// stage directions about their lines or his own (never his intent: "make them beg", "let them have it" stay; R14), and
// machine talk ("Analyzing input. Plan: reply briefly.")
const CLAUSE = "(?:^|[,;:—–]\\s*|\\b(?:then|so|now)\\s+)";
const PLANNER_RE = new RegExp(`${CLAUSE}(?:tell them to\\b|make them (?:say|tell|admit|ask)\\b|let them (?:finish|talk|say|guess|chew)\\b|keep it short\\b|say it,? don'?t\\b)`
  + `|(?<![\\w'])i'?ll say\\b(?!\\s+(?:this|that)\\s+for\\b)`
  + `|^(?:analy[sz]ing|processing|parsing)\\b|\\b(?:greeting|input|intent|request)\\s+(?:detected|received|analy[sz]ed)\\b|^(?:plan|output|response|next step)\\s*:|\\breply briefly\\b`, 'i');
const isPlanner = (s) => PLANNER_RE.test(unquote(s).trim().replace(/[’‘]/g, "'"));

// scene: clock, camera or a gap, with nothing of his in it (no I/my/me, no judgment, no ! or ?). Arrival words alone
// ("back.", "there they are.") are his noticing, not scene. Only the leading run of a thought, never the last sentence
const HOUR = '(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)';
const CLOCK_RE = new RegExp(`\\b(?:midnight|noon|midday|o'?clock|[ap]\\.?m\\.?|\\d{1,2}:\\d{2}|dead of night|${HOUR}[ -](?:oh[ -][a-z]+|ten|fifteen|twenty|thirty|forty|fifty)(?:[ -](?:one|two|three|four|five|six|seven|eight|nine))?)\\b`, 'i');
const GAP_RE = /\b(?:(?:\d+|an?|one|two|three|four|five|six|seven|eight|nine|ten|fifteen|twenty|thirty|forty|forty-five|fifty|sixty|ninety|a couple|a few|few|half an?)\s+(?:min|mins|minutes?|hours?|hrs?)|half an hour)\b/i;
const CAMERA_RE = /\b(?:camera|in view|on camera|in frame|out of frame|no face)\b/i;
const STANCE_RE = /(?<![\w'])(?:i|i'm|i've|i'd|i'll|me|my|mine|myself)(?![\w'])/i;
const JUDGE_RE = /(?<![\w'])(?:fine|good|great|rude|ugh|can't|won't|hate|love|cute|ugly|tacky|cheap|bad|nice|gorgeous|pretty|hot|boring|beige|wrong|nasty|stupid|dumb|wild|figures|typical|finally|shame|whatever|god|sir|please|damn|hell|ew|lol|lmao|sweet|perfect|mess|messy|sad|weird|lame|obsessed|iconic|rough|brutal|course|thank|rich|nerve|audacity|cheek|bold|lazy|slow)(?![\w'])/i;
const FILLER = new Set(['oh', 'ooh', 'ah', 'ahh', 'well', 'look', 'at', 'that', 'hi', 'hey', 'so', 'okay', 'ok', 'alright', 'um', 'uh',
  'hm', 'hmm', 'huh', 'wow', 'mm', 'mhm', 'now']);
const isFiller = (s) => { const w = words(strip(s)); return words(s).length > 0 && w.every(x => FILLER.has(x)); };
const isScene = (s) => {
  const t = String(s).replace(/[’‘]/g, "'");
  if (!(CLOCK_RE.test(t) || GAP_RE.test(t) || CAMERA_RE.test(t))) return false;
  // (his register words are never what makes a sentence his or not: they neither save nor sink one)
  return !STANCE_RE.test(t) && !JUDGE_RE.test(strip(t)) && !/[!?]/.test(t);
};

// readback: a 4-word run (2+ content words in it) from a code line this turn, or 60% of a sentence's content words
// (4 or more) from one short code line. IN YOU only as 2+ of its items together, or "in you:"
const grams = (ws, n) => { const out = []; for (let i = 0; i + n <= ws.length; i++) out.push(ws.slice(i, i + n)); return out; };
const isContent = (w) => contentWords(w).length > 0;
function sourcesOf(list) {
  const out = [];
  for (const raw of Array.isArray(list) ? list : []) {
    for (const line of String(raw || '').split('\n')) {
      const ws = words(line);
      if (ws.length < 2) continue;
      const g4 = new Set(grams(ws, 4).filter(g => g.filter(isContent).length >= 2).map(g => g.join(' ')));
      const cw = new Set(contentWords(line));
      out.push({ g4, cw, short: cw.size > 0 && cw.size <= 30 });
    }
  }
  return out;
}
function readsBack(s, src) {
  const ws = words(s);
  for (const g of grams(ws, 4)) { const k = g.join(' '); if (src.some(x => x.g4.has(k))) return true; }
  const cw = [...new Set(contentWords(s))];
  if (cw.length >= 4) for (const x of src) if (x.short && cw.filter(w => x.cw.has(w)).length / cw.length >= 0.6) return true;
  return false;
}
const itemWords = (it) => words(String(it || '').replace(/\([^)]*\)/g, ' ').replace(/,\s*fading\b/i, ' ').replace(/^with them:\s*/i, ''));
function inYouBack(s, items) {
  const t = String(s).toLowerCase();
  if (/\bin you\s*:/.test(t)) return true;
  const ws = words(s), at = [];
  (Array.isArray(items) ? items : []).forEach((it, k) => {
    const iw = itemWords(it);
    if (!iw.length) return;
    for (let i = 0; i + iw.length <= ws.length; i++) if (iw.every((w, j) => ws[i + j] === w)) at.push({ k, from: i, to: i + iw.length });
  });
  for (const a of at) for (const b of at) if (a.k !== b.k && b.from >= a.to && b.from - a.to <= 1) return true;
  return false;
}

// a 6-word run copied from his file
const _doc = { text: null, set: null };
function docGrams(text) {
  if (_doc.text === text) return _doc.set;
  _doc.text = text; _doc.set = new Set(grams(words(text), 6).map(g => g.join(' ')));
  return _doc.set;
}
const copiesDoc = (s, docText) => {
  if (!docText) return false;
  const set = docGrams(docText);
  return grams(words(s), 6).some(g => set.has(g.join(' ')));
};

const sentencesOf = (trace) => splitSentences(String(trace || '')).filter(x => x.trim());

// -> [{ sentence, flags }] in order (sentence: the raw piece, its trailing space included)
export function flagThought(trace, ctx = {}) {
  const parts = sentencesOf(trace);
  const src = sourcesOf([...(ctx.brackets || []), ...(ctx.records || [])]);
  const docText = typeof ctx.docText === 'string' ? ctx.docText : Array.isArray(ctx.docStock) ? ctx.docStock.join('\n') : typeof ctx.docStock === 'string' ? ctx.docStock : '';
  const recent = new Set();
  for (const r of ctx.recent || []) for (const s of sentencesOf(r)) { const n = rerunNorm(s); if (n.split(' ').length >= 3) recent.add(n); }
  // the leading run: scene sentences from the start (a bare "oh, look at that." is see-through), up to his first own one
  let lead = 0;
  while (lead < parts.length && (isScene(parts[lead]) || isFiller(parts[lead]))) lead++;
  return parts.map((sentence, i) => {
    const flags = [];
    if (isThird(sentence)) flags.push('third');
    if (readsBack(sentence, src) || inYouBack(sentence, ctx.inYou)) flags.push('readback');
    if (i < lead && isScene(sentence)) flags.push('scene');
    if (isPlanner(sentence)) flags.push('planner');
    if (copiesDoc(sentence, docText)) flags.push('doc');
    if (recent.has(rerunNorm(sentence))) flags.push('rerun');
    if (DOC_EXTRA.test(sentence)) flags.push('docword');
    return { sentence, flags };
  });
}

const CUTS = new Set(['third', 'readback', 'scene', 'planner', 'doc', 'rerun']);

// -> { final, cut: [{ sentence, flags }], mostlyCut } : sentences removed, never added. A thought with nothing flagged
// comes back exactly as it came in. The last sentence of a thought is never cut for scene alone
export function repairThought(trace, ctx = {}) {
  const t = String(trace ?? '');
  const fl = flagThought(t, ctx);
  if (!fl.some(x => x.flags.some(f => CUTS.has(f)))) return { final: t, cut: [], mostlyCut: false, flags: fl };
  const cutting = fl.map(x => x.flags.some(f => CUTS.has(f)));
  // scene never takes the last sentence left
  if (cutting.every(Boolean)) {
    for (let i = fl.length - 1; i >= 0; i--) {
      if (fl[i].flags.filter(f => CUTS.has(f)).every(f => f === 'scene')) { cutting[i] = false; break; }
    }
  }
  const kept = fl.filter((x, i) => !cutting[i]).map(x => x.sentence);
  const cut = fl.filter((x, i) => cutting[i]).map(x => ({ sentence: x.sentence.trim(), flags: x.flags.filter(f => CUTS.has(f)) }));
  const final = kept.join('').replace(/[ \t]{2,}/g, ' ').trim();
  const all = words(t).length, gone = cut.reduce((n, c) => n + words(c.sentence).length, 0);
  return { final, cut, mostlyCut: !final || (all > 0 && gone / all >= 0.6), flags: fl };
}

// ---------------------------------------------------------------------------------------------------------------
// the scorer: fixed integers, only ever used to keep the better of two whole attempts (the first wins a tie)

const STALL_RE = /^\s*(?:say more|say it|go on|go ahead|keep going|tell me more|and|yeah|yes|mm+|hm+|oh|really|well|so|ok(?:ay)?)\s*[.!?…]*\s*$/i;
const strip = (t) => { let s = String(t || ''); for (const k of SPEECH_KINDS.concat(['home', 'femboy'])) s = s.replace(new RegExp(REGISTER[k].source, 'gi'), ' '); return s; };

export function himScore(trace, says = [], ctx = {}) {
  const thought = String(trace || '');
  const sl = (Array.isArray(says) ? says : [says]).map(String).filter(x => x.trim());
  const both = `${thought}\n${sl.join('\n')}`.replace(/[’‘]/g, "'");
  let score = 0;
  // +2 he thought something he didn't say (register words left out, so slang can't buy this)
  if (thought.trim() && surplus(strip(thought), strip(sl.join(' ')))) score += 2;
  // +1 each, up to 3: his own matter (garments, eras, lots, prices, his archive, his look)
  score += Math.min(3, new Set(hits(REGISTER.ownMatter, both)).size);
  // +1 once: any regional, online, home or femboy marker (one bonus only)
  if (['regional', 'online', 'home', 'femboy'].some(k => hits(REGISTER[k], both).length)) score += 1;
  // +1 a first-person judgment (register words left out of it, so slang can't buy this either)
  if (sentencesOf(thought).some(s => STANCE_RE.test(s) && JUDGE_RE.test(strip(s)))) score += 1;
  // -3 each sentence of the thought as written that was narration, readback, scene or a stage direction
  const raw = ctx.raw != null ? String(ctx.raw) : thought;
  for (const f of flagThought(raw, ctx)) if (f.flags.some(x => ['third', 'readback', 'scene', 'planner'].includes(x))) score -= 3;
  // -2 a stacked sentence (3+ register markers)
  if (registerOf(both).stacked) score -= 2;
  // -1 a register word he's used in his last 20 replies
  const used = new Set(hits(REGISTER.regional, (ctx.recentSays || []).slice(-20).join('\n')).concat(hits(REGISTER.online, (ctx.recentSays || []).slice(-20).join('\n'))));
  if (hits(REGISTER.regional, sl.join(' ')).concat(hits(REGISTER.online, sl.join(' '))).some(w => used.has(w))) score -= 1;
  // -2 long for the load
  if (softOf(thought, ctx.input || '').longForLoad) score -= 2;
  // -3 a reply whose every say is a stall
  if (sl.length && sl.every(s => STALL_RE.test(s))) score -= 3;
  return score;
}

// the meter's stall and question flags for one reply's says (logged as counts; never their words)
export function sayFlags(says = []) {
  const sl = (Array.isArray(says) ? says : [says]).map(String).filter(x => x.trim());
  return { stall: !!sl.length && sl.every(s => STALL_RE.test(s)), question: sl.some(s => /\?\s*$/.test(s.trim())) };
}
