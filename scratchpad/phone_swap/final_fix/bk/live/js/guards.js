// Two guards on what he does, both pure (no fetch, no clock of their own), shared by the page and the tests. serve.py
// carries the same privacy rule as a second gate (tests/unit/life/test_server.py keeps its word lists and its answers
// in step with this file).
//
// 1. Their business stays off the web. A search or a page he goes after on his own never carries the owner's name,
//    the names of their people, their work, their town or anything else the app holds about them (memory.json:
//    them.name, them.facts, people). The one way through: their latest words, at most ASK_WINDOW old, ask for a
//    lookup and carry every one of those terms themselves.
// 2. No invented past. A sentence where he claims his own earlier activity or state (this morning, earlier, all day,
//    last night, "been poking around", a morning haze) is cut before he speaks when his records hold nothing from
//    then that backs it. Their past ("you said this morning") is never his to cut.

const MIN = 60e3, HOUR = 3.6e6, DAY = 864e5;

// ---------------------------------------------------------------------------------------------------------------
// words

const APOS = /[‘’ʼ`´]/g;
export const plain = (s) => String(s ?? '').replace(APOS, "'").normalize('NFKD').replace(/[̀-ͯ]/g, '');
// one spelling per word: lowercase, no possessive, and a plural s off a longer word ("Sam's" -> sam, "nights" -> night)
export function stem(w) {
  let x = String(w).toLowerCase().replace(/'s$|'$/, '');
  if (x.length > 4 && x.endsWith('s') && !x.endsWith('ss')) x = x.slice(0, -1);
  return x;
}
// the words of a text as written: raw, low (lowercase, no possessive), stem, capitalized, possessive
export function tokens(s) {
  const out = [];
  for (const m of plain(s).matchAll(/[A-Za-z0-9]+(?:'[A-Za-z]+)*'?/g)) {
    const raw = m[0];
    out.push({ raw, low: raw.toLowerCase().replace(/'s$|'$/, ''), stem: stem(raw), cap: /^[A-Z]/.test(raw), poss: /'s?$/i.test(raw) });
  }
  return out;
}

// words that say nothing about anybody on their own. FUNCTION words never count, even in a name; RELATION words are
// how people are named ("Dad", "their sister"), never a name; GENERAL words are common enough that a fact made of
// them points at nobody (and a name that is one of them, "Will" or "May", only counts with company or a possessive).
// Place names bigger than a town (a state, a country) are here too: they don't find anybody.
export const FUNCTION_WORDS = `a an the and or but so if then than to of in on at by for with from up down out about into
over after before is are was were be been being am do does did doing done have has had having i me my mine you your
yours he him his it its we us our ours they them their theirs this that these those there here what which who whom
whose when where why how all any some no not just very really can could would should will shall may might must im ive
id ill youre theyre hes thats theres dont doesnt didnt cant wont isnt arent wasnt werent gonna wanna gotta oh hey hi
hello yeah yes ok okay lol um uh like get got go going goes went gone now too also as much more most such only own
same other another again ever still even well near outside inside around through across along off onto upon via per`;
export const RELATION_WORDS = `mom mother mama momma dad father daddy papa pa ma sister sis brother bro aunt auntie uncle
cousin cousins grandma grandmother grandpa grandfather granny nana gramps wife husband son daughter partner boyfriend
fiance fiancee ex roommate neighbor neighbour boss coworker coworkers parents parent sibling siblings twin stepmom
stepdad kid kids baby family friend friends bestie mr mrs ms dr miss sir madam`;
export const GENERAL_WORDS = `one two three four five six seven eight nine ten first second third last next new old good
bad big small little long short high low great best better worse worst nice fine sure real right left back home house
place town city street road lane drive avenue area part side end way day days night week weekend month year time today
tonight tomorrow yesterday morning afternoon evening noon midnight hour minute early late always never often sometimes
usually maybe probably lot bit thing stuff something nothing anything everything someone somebody anyone anybody
everyone everybody people person folks guy man men child children pet dog cat work worked working job shift lives live
lived living moved move moving born raised grew grow stay stayed staying likes liked loves loved love hates hated hate
wants wanted want needs needed need met meet meets said says told tells tell asked asks ask makes made make takes took take gives
gave give comes came come plays played play drives drove reads read watches watched watch listens listened listen
eats ate eat drinks drank drink sleeps slept sleep wears wore wear thinks thought think feels felt feel looks looked
look seems seemed seem keeps kept keep starts started start finished finish tried try trying called call named name
school college class office store shop company car truck phone money rent bill food dinner lunch breakfast coffee
music song show movie game book news weather sport team church county state country center department downtown
uptown local nearby north south east west northern southern eastern western usa america american texas california
florida ohio georgia carolina virginia washington oregon arizona nevada utah colorado kansas oklahoma louisiana
arkansas missouri tennessee kentucky alabama mississippi michigan illinois indiana wisconsin minnesota iowa nebraska
dakota montana idaho wyoming alaska hawaii maine vermont massachusetts connecticut jersey pennsylvania maryland
delaware mexico canada england britain france germany italy spain japan china india january february march april
june july august september october november december monday tuesday wednesday thursday friday saturday sunday`;
// first names that are also everyday words: "Will", "May", "Rose" count only with a possessive or next to another term
export const NAME_WORDS = `will bill mark rose grace hope faith joy june april may summer autumn dawn rich frank pat sue art
bob rob ray jack nick sky river storm star angel crystal amber ruby pearl jade ivy holly daisy lily iris violet ginger
penny sunny chase hunter carter mason taylor page harper hazel cash king`;
const set = (s) => new Set(s.split(/\s+/).filter(Boolean));
const FUNCTION = set(FUNCTION_WORDS), RELATION = set(RELATION_WORDS), GENERAL = set(GENERAL_WORDS), NAMEW = set(NAME_WORDS);
const commonWord = (t) => FUNCTION.has(t.low) || RELATION.has(t.low) || GENERAL.has(t.low)
  || FUNCTION.has(t.stem) || RELATION.has(t.stem) || GENERAL.has(t.stem);
// a word that can point at somebody: three letters or more, not a number, not a common word
const distinct = (t) => t.low.length >= 3 && !/^\d+$/.test(t.low) && !commonWord(t);

// ---------------------------------------------------------------------------------------------------------------
// 1. their business stays off the web

// a fact about what they like is shared taste, not their business: a search on the same coats or the same band is
// his own topic. Only the names in it count (through people{} and them.name).
const TASTE = /\b(?:likes?|liked|loves?|loved|hates?|hated|into|enjoys?|enjoyed|prefers?|preferred|favou?rites?|fan\s+of|obsessed|wears?|wore|listens?\s+to|collects?)\b/i;
const PLACE_CTX = /\b(?:lives?|living|lived|moved|grew\s+up|born|raised|from|based|hometown|address|apartment|neighbou?rhood|street|road|avenue|town|city)\b/i;
const WORK_CTX = /\b(?:works?|working|worked|job|jobs|employed|employer|shifts?|boss|office|career|clocks?\s+in)\b/i;
const PLACE_CUE = new Set(['in', 'at', 'near', 'from', 'outside', 'on', 'to']);
const WORK_CUE = new Set(['at', 'for']);
const DETERMINER = new Set(['a', 'an', 'the', 'my', 'your', 'our', 'their', 'his', 'this', 'that']);

// what the app holds about them, as words a search can carry: names (them.name, people{}), single words (a proper
// noun in a fact, the place after "lives in", the workplace after "works at"), and facts (two words from one fact)
export function ownerModel(memory) {
  const m = memory && typeof memory === 'object' ? memory : {};
  const names = [], singles = [], facts = [];
  const addName = (s) => {
    for (const t of tokens(s)) {
      if (t.low.length < 2 || /^\d+$/.test(t.low) || (FUNCTION.has(t.low) && !NAMEW.has(t.low)) || RELATION.has(t.low)) continue;
      names.push({ term: t.stem, show: t.raw.replace(/'s?$/i, ''), soft: t.low.length <= 2 || GENERAL.has(t.low) || NAMEW.has(t.low) });
    }
  };
  const addFact = (f) => {
    const text = plain(f);
    if (!text.trim() || TASTE.test(text)) return;
    const ts = tokens(text);
    const words = new Set();
    for (const t of ts) if (distinct(t)) words.add(t.stem);
    // a proper noun ("a dog named Biscuit") counts when it's written as one; "biscuit recipe" is just food
    for (const t of ts) if (t.cap && distinct(t)) singles.push({ term: t.stem, show: t.raw.replace(/'s?$/i, ''), cased: true });
    const place = PLACE_CTX.test(text), work = WORK_CTX.test(text);
    for (let k = 0; k < ts.length; k++) {
      const c = ts[k].low;
      if (!((place && PLACE_CUE.has(c)) || (work && WORK_CUE.has(c)))) continue;
      let j = k + 1;
      while (j < ts.length && DETERMINER.has(ts[j].low)) j++;
      const run = [];
      for (; j < ts.length && run.length < 3; j++) {
        const t = ts[j];
        if (FUNCTION.has(t.low) || PLACE_CUE.has(t.low)) break;
        run.push(t);
      }
      if (!run.length) continue;
      const head = run[run.length - 1];
      // "works at a hospital": the workplace is the head word. "lives on elm street": in a place, the word in
      // front of the generic one is the name ("elm"); at work it's a kind of store ("vintage store"), not a name
      if (distinct(head)) singles.push({ term: head.stem, show: head.raw.replace(/'s?$/i, '') });
      else if (place && !work) for (const t of run.slice(0, -1)) if (distinct(t)) singles.push({ term: t.stem, show: t.raw.replace(/'s?$/i, '') });
    }
    if (words.size >= 2) facts.push({ words: [...words], show: text.trim() });
  };
  if (m.them && typeof m.them.name === 'string') addName(m.them.name);
  for (const f of (m.them && Array.isArray(m.them.facts) ? m.them.facts : [])) if (typeof f === 'string') addFact(f);
  for (const [who, list] of Object.entries(m.people && typeof m.people === 'object' ? m.people : {})) {
    addName(who);
    for (const f of Array.isArray(list) ? list : []) if (typeof f === 'string') addFact(f);
  }
  return { names, singles, facts };
}

// a link is read as its words: %20 and + are spaces, every other mark splits words (a link that won't decode whole
// still gives up its plain escapes)
export function queryText(s) {
  let t = String(s ?? '');
  if (/^\s*https?:\/\//i.test(t)) {
    t = t.replace(/\+/g, ' ');
    try { t = decodeURIComponent(t); }
    catch (e) { t = t.replace(/%([0-7][0-9A-Fa-f])/g, (_, h) => String.fromCharCode(parseInt(h, 16))); }
  }
  return t;
}

// the owner's terms a search or a link carries: [{ term, show, why }]
export function privateHits(query, model) {
  const ts = tokens(queryText(query));
  const present = (term) => ts.find(t => t.stem === term || t.low === term || t.low === term + 's');
  const hits = [], soft = [];
  const add = (term, show, why) => { if (!hits.some(h => h.term === term)) hits.push({ term, show, why }); };
  for (const n of model.names) {
    const t = present(n.term);
    if (!t) continue;
    if (n.soft) soft.push({ n, t }); else add(n.term, n.show, 'name');
  }
  for (const s of model.singles) { const t = present(s.term); if (t && (!s.cased || t.cap)) add(s.term, s.show, 'fact'); }
  for (const f of model.facts) {
    const inq = f.words.filter(w => present(w));
    if (inq.length >= 2) for (const w of inq) add(w, w, 'fact');
  }
  // "Will", "May", "Al": a name that is also a short or everyday word counts as a possessive ("Will's") or with company
  for (const { n, t } of soft) if ((t.poss && t.cap) || hits.length) add(n.term, n.show, 'name');
  return hits;
}

// a request to look something up, in their own words
export const LOOKUP_ASK = /\b(?:look(?:\s+[\w']+){0,3}\s+up|look\s+(?:into|for)|lookup|search|google|googling|find\s+(?:out|me|us|the|where|what|when|who|how|if|whether)|check\s+(?:online|the\s+(?:web|internet|news)|out|if|whether|what|when|where|who|how)|research|read\s+(?:up|this|that|it|the|about)|pull\s+up|dig\s+up|on\s+the\s+(?:web|internet|news)|online|internet|what(?:'s|\s+is|\s+are)\s+the\s+(?:weather|forecast|news|score|hours|address|time|traffic|price|prices)|(?:weather|forecast)\s+(?:in|for))\b/i;
export const ASK_WINDOW = 10 * MIN;

// asked: their latest words ask for a lookup and hold every one of the terms themselves
export function ownerAsked(words, hits) {
  const w = plain(words);
  if (!w.trim() || !LOOKUP_ASK.test(w)) return false;
  const ts = tokens(w);
  return hits.every(h => ts.some(t => t.stem === h.term || t.low === h.term || t.low === h.term + 's'));
}

// the gate: { ok, hits, asked }. lastWords/lastHeard: their latest words and when (memory.json stats)
export function privateCheck(query, { memory = null, lastWords = '', lastHeard = 0, now = Date.now() } = {}) {
  const hits = privateHits(query, ownerModel(memory));
  if (!hits.length) return { ok: true, hits, asked: false };
  const fresh = Number(lastHeard) > 0 && now - Number(lastHeard) <= ASK_WINDOW;
  if (fresh && ownerAsked(lastWords, hits)) return { ok: true, hits, asked: true };
  return { ok: false, hits, asked: false };
}

// what he's told when the gate holds a search or a link back
export function privateLine(what, hits = []) {
  const terms = [...new Set(hits.map(h => h.show || h.term))].slice(0, 4).join(', ');
  const which = terms ? ` (${terms})` : '';
  return what === 'read'
    ? `[That link had their business in it${which}, so you left it closed. You don't go poking around the internet with their business. If they want something looked up, they'll ask.]`
    : `[That search had their business in it${which}, so it never left the phone. You don't go poking around the internet with their business. If they want something looked up, they'll ask.]`;
}

// ---------------------------------------------------------------------------------------------------------------
// 2. no invented past

export const PAST_LINE = "[Your records don't back that: nothing from then in your searches, your ledger or your notes. No made-up morning, no made-up errands. Start from what's actually on your mind.]";

// when a claim says it happened, and how far back the records are read for it
const PAST_MARKS = [
  { re: /\b(?:this|all|since\s+this|earlier\s+this)\s+morning\b|\bmorning\s+haze\b/i, win: 'today' },
  { re: /\b(?:this|all|since\s+this|earlier\s+this)\s+afternoon\b/i, win: 'today' },
  { re: /\bearlier(?:\s+today|\s+on)?\b|\ball\s+day\b|\btoday\b|\ba\s+while\s+(?:ago|back)\b|\bhours?\s+ago\b|\bfor\s+hours\b|\ball\s+evening\b/i, win: 'today' },
  { re: /\blast\s+night\b|\byesterday\b|\bovernight\b|\ball\s+night\b/i, win: 'yesterday' },
  { re: /\b(?:this|all|last)\s+week(?:end)?\b|\blately\b|\brecently\b|\bthe\s+other\s+day\b|\bfor\s+days\b|\bthese\s+days\b/i, win: 'week' },
  { re: /\bsince\s+(?:dawn|sunup|noon|breakfast|lunch|(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\d{1,2})(?::\d\d)?(?:\s*(?:am|pm|o'clock))?)\b/i, win: 'today' },
];
// "been poking around": a stretch of doing something, the last few hours. Wanting, waiting and wondering aren't doing.
const BEEN_ING = /\bbeen\s+(?:\w+ly\s+|just\s+|out\s+|up\s+)?([a-z]+ing)\b/i;
const NOT_DOING = new Set(['thinking', 'meaning', 'wanting', 'wondering', 'dying', 'hoping', 'trying', 'waiting', 'saying',
  'telling', 'feeling', 'missing', 'needing', 'going', 'getting', 'doing', 'asking', 'planning', 'expecting', 'having']);
// a body's day: he has none (§4, §5-A), so nothing on paper ever backs it
const BODY_DAY = /\b(?:haze|hazy|fog|foggy|groggy|half[- ]?asleep|half[- ]?dead|hung\s?over|hangover|drowsy|slept|sleeping|asleep|nap|naps|napped|napping|dreamt|dreamed|dreaming|woke|waking|coffee|breakfast|showered|shower|bed)\b/i;
// what the claim says he did, and which of his records back that kind
const KINDS = [
  ['body', BODY_DAY],
  ['ledger', /\b(?:ledger|prices?|priced|pricing|positions?|on\s+paper)\b/i],
  ['archive', /\b(?:archive|archived|archiving|filed|filing)\b/i],
  ['notes', /\b(?:notes?|notebook|wrote|writing|written|journal|memory\s+log|diary)\b/i],
  ['browse', /\b(?:search(?:ed|ing)?|look(?:ed|ing)?\s+(?:[\w']+\s+)?up|googl\w*|brows\w*|read|reading|scroll\w*|digging|dug|pok(?:ed|ing)\s+around|pages?|articles?|listings?|lots?|auctions?|sites?|web|internet|online|ebay|etsy)\b/i],
  ['talk', /\b(?:talk(?:ed|ing)?|chat(?:ted|ting)?|told\s+(?:you|them)|said\s+to|with\s+(?:you|them)|texted|messag\w*)\b/i],
  ['perceive', /\b(?:saw|seen|watch(?:ed|ing)|heard|hearing|listen(?:ed|ing)|notic(?:ed|ing))\b/i],
];
export const PAST_BACKS = { body: [], ledger: ['ledger', 'browse'], archive: ['archive', 'browse'], notes: ['notes'],
  browse: ['browse', 'archive', 'ledger'], talk: ['talk'], perceive: ['event', 'talk'],
  any: ['browse', 'ledger', 'archive', 'notes', 'self', 'talk'] };

const FIRST_P = /^(?:i|i'm|im|i've|ive|i'd|i'll|me|my|myself|mine|we|we've|we're|we'd|us|our)$/;
const OTHER_P = /^(?:you|you're|youre|you've|you'd|you'll|ya|your|yours|yourself|they|they're|theyre|they've|they'd|they'll|them|their|theirs|he|he's|him|his|she|she's|her|hers|it|it's|its|everybody|everyone|somebody|someone|nobody|people|folks)$/;
const SKIP = /^(?:and|but|so|or|then|just|still|well|yeah|yep|nah|oh|ugh|man|honestly|now|also|plus|anyway|okay|ok|like|really|even|only|already|again|kinda|sorta|mostly)$/;
const FRAG = /^(?:been|was|were|spent|stuck|kept|sat|had|did|went|got|looked|poked|checked|scrolled|read|dug|searched|wrote|filed|woke|slept|up|out)$/;
// a clause that doesn't say it happened: a no, a wish, an if, or "like I've been sitting here" (as if; "like, I've been"
// with its comma is filler and splits off)
const HEDGE = /\b(?:not|never|no|nothing|nobody|nowhere|wish|wished|would|could|should|might|maybe|gonna|will|wanna|want|wants|need|needs|hope|hoping|pretend|pretending|supposed)\b|n't\b|^\W*(?:(?:and|but|so|then|or|even|only)\W+)?(?:if|unless)\b|\b(?:like|as\s+if|as\s+though)\s+(?:i|i've|ive|i'd|i'm|im|we|we've|we'd)\b/i;
// somebody else doing the thing just before the time word ("what you said this morning"). "it" is a thing, not a
// person, and a pronoun right before the time word is who he did it to ("I told you earlier"), not who did it
const OTHER_PERSON = /^(?:you|you're|youre|you've|you'd|you'll|ya|your|yours|yourself|they|they're|theyre|they've|they'd|they'll|them|their|theirs|he|he's|him|his|she|she's|her|hers|everybody|everyone|somebody|someone|nobody|people|folks)$/;
const OBJECT_P = /^(?:you|ya|them|him|her|everybody|everyone|somebody|someone|people|folks)$/;
const othersDid = (before, names) => before.some((w, i) => (OTHER_PERSON.test(w) || names.has(stem(w)))
  && !(i === before.length - 1 && (OBJECT_P.test(w) || names.has(stem(w)))));
const PAST_VERB = /\b(?:was|were|had|did|been|spent|went|got|saw|seen|read|found|kept|sat|woke|slept|made|wrote|ran|came|thought|heard|watched|ate|took|bought|sold|dug|left|caught|met|told|said|tried|started|finished|stayed|i'd|i've|we'd|we've|ive)\b/i;
const ADJ_BEFORE = /^(?:i'm|im|am|so|too|real|really|kinda|pretty|feel|feeling|felt|get|getting|got|be|being|bit|little|super|very|totally|all|still)$/;
// his remembered life (East Texas is real to him, D3): a memory is not a claim about today
const THEN = /\b(?:back\s+(?:home|then|in\s+\w+)|growing\s+up|as\s+a\s+kid|when\s+i\s+was|used\s+to|years?\s+ago|in\s+high\s+school|in\s+school|summers?|my\s+(?:mama|momma|mom|daddy|dad|grandma|granny|nana|papa)|texas|that\s+(?:summer|year|winter|spring|fall|day))\b/i;
// nouns that end like a doing word
const ING_NOUN = /^(?:thing|something|nothing|anything|everything|morning|evening|during|ceiling|building|wedding|ring|king|spring|string|wing|swing|sibling|darling|pudding|clothing|lightning|sing|bring)$/;
const CLAUSE_SPLIT = /[,;:—–]|\s-\s|\b(?:but|and|so|though|although|because|while|cause)\b/i;

const sentencesOf = (t) => (String(t).match(/[^.!?…\n]*(?:[.!?…]+["'”’)\]]*|\n+|$)\s*/g) || []).filter(x => x.trim());
const lowWords = (s) => tokens(s).map(t => t.raw.toLowerCase());

function pastVerbIn(s) {
  if (PAST_VERB.test(s)) return true;
  const ws = lowWords(s);
  for (let i = 0; i < ws.length; i++) if (/^[a-z]{3,}ed$/.test(ws[i]) && !(i && ADJ_BEFORE.test(ws[i - 1]))) return true;
  return false;
}

// whose clause it is: 'me' (I/me/my/we, or his own subjectless fragment: "been poking around"), 'other' (you, they, a
// name), or 'none'; a fragment or a clause with no subject of its own carries the clause before it
function ownerOf(clause, prev, names) {
  const ws = lowWords(clause);
  for (let i = 0; i < Math.min(ws.length, 8); i++) {
    const w = ws[i];
    if (SKIP.test(w)) continue;
    if (FIRST_P.test(w)) return 'me';
    if (OTHER_P.test(w) || names.has(stem(w))) return 'other';
    if (FRAG.test(w) || (/^[a-z]{3,}ing$/.test(w) && !ING_NOUN.test(w))) return prev && prev !== 'none' ? prev : 'me';
    break;
  }
  return prev || 'none';
}

function markIn(clause) {
  for (const p of PAST_MARKS) { const m = p.re.exec(clause); if (m) return { at: m.index, text: m[0], win: p.win }; }
  const b = BEEN_ING.exec(clause);
  if (b && !NOT_DOING.has(b[1].toLowerCase())) return { at: b.index, text: b[0], win: 'recent', been: true };
  if (/\bstill\b/i.test(clause) && BODY_DAY.test(clause)) { const m = BODY_DAY.exec(clause); return { at: m.index, text: m[0], win: 'today', still: true }; }
  return null;
}

// the start of "today" for a claim: the earlier of midnight on the phone and midnight in Texas, and at least six hours
// back (just after midnight, "earlier" still means the evening before)
export function dayStartOf(now = Date.now(), texasHour = null) {
  const d = new Date(now); d.setHours(0, 0, 0, 0);
  let from = Math.min(d.getTime(), now - 6 * HOUR);
  if (Number.isFinite(texasHour)) from = Math.min(from, now - texasHour * HOUR);
  return from;
}

// every claim of his own past in a text: [{ sentence, clause, mark, kind, win, from, backed }]
// ctx: { now, since (records must be older than this: the moment the turn began), dayStart, acts: [{ kind, at }],
// names: [stems of their names] }
export function pastClaims(text, { now = Date.now(), since = now, dayStart = null, acts = [], names = [] } = {}) {
  const out = [];
  const nameSet = new Set(names);
  const start = Number.isFinite(dayStart) ? dayStart : dayStartOf(now);
  const FROM = { today: start, yesterday: start - DAY, week: now - 7 * DAY, recent: now - 3 * HOUR };
  const body = plain(text).replace(/"[^"\n]*"?/g, ' ');
  for (const sentence of sentencesOf(body)) {
    if (/\?\s*$/.test(sentence.trim()) || THEN.test(sentence)) continue;
    let prev = null, upto = '';
    for (const clause of sentence.split(CLAUSE_SPLIT)) {
      upto += clause + ' ';
      const owner = ownerOf(clause, prev, nameSet);
      prev = owner;
      if (owner !== 'me') continue;
      const mark = markIn(clause);
      if (!mark) continue;
      const before = lowWords(clause.slice(0, mark.at)).slice(-3);
      if (othersDid(before, nameSet)) continue;                                   // "what you said this morning"
      if (HEDGE.test(clause)) continue;                                            // "didn't do a thing this morning"
      const been = BEEN_ING.exec(clause);
      if (been && NOT_DOING.has(been[1].toLowerCase())) continue;                  // "been thinking about it all day"
      const lasting = mark.been || mark.still || /\bstill\b/i.test(clause) || BODY_DAY.test(clause);
      if (!lasting && !pastVerbIn(upto)) continue;                                // "slow this morning" is now, not then
      const kind = BODY_DAY.test(clause) ? 'body' : ((KINDS.find(([, re]) => re.test(sentence)) || ['any'])[0]);
      const from = FROM[mark.win];
      const backs = PAST_BACKS[kind] || PAST_BACKS.any;
      const backed = backs.length > 0 && acts.some(a => a && backs.includes(a.kind) && a.at >= from && a.at < since);
      out.push({ sentence: sentence.trim(), clause: clause.trim(), mark: mark.text, kind, win: mark.win, from, backed });
    }
  }
  return out;
}

// the first claim nothing backs, or null
export const unbackedPast = (text, ctx) => pastClaims(text, ctx).find(c => !c.backed) || null;
