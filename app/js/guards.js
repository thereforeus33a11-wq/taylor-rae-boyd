// Two guards on what he does, both pure (no fetch, no clock of their own), shared by the page and the tests. serve.py
// carries the same privacy rule as a second gate (tests/unit/life/test_server.py keeps its word lists and its answers
// in step with this file).
//
// 1. Their business stays off the web. A search or a page he goes after on his own never carries the owner's name,
//    the names of their people, their work, their town or anything else the app holds about them (memory.json:
//    them.name, them.facts, people) or that they told him in their own words (memory.json: the "They type/say"
//    lines in history, stats.lastWords, stats.heardWords), whether he filed it or not. The one way through: their
//    latest words, at most ASK_WINDOW old, ask for a lookup and carry every one of those terms themselves.
// 2. No invented past. A sentence where he claims his own earlier activity or state (this morning, earlier, all day,
//    last night, "been poking around", a morning haze), or records he doesn't have ("those listings from last
//    night", "my own books"), is cut before he speaks when his records hold nothing that backs it. Their past ("you
//    said this morning") is never his to cut. Nor is a made-up history with their people, places or things ("I've
//    heard 'em before" about their friend's band): knownClaims.

import { NOT_A_NAME_WORDS } from './notaname_words.js';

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
    const low = raw.toLowerCase().replace(/'s$|'$/, '');
    out.push({ raw, low, flat: low.replace(/'/g, ''), stem: stem(raw), cap: /^[A-Z]/.test(raw), poss: /'s?$/i.test(raw) });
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
she her hers herself himself themselves itself yourself ourselves shes
hello yeah yes ok okay lol um uh like get got go going goes went gone now too also as much more most such only own
same other another again ever still even well near outside inside around through across along off onto upon via per`;
export const RELATION_WORDS = `mom mother mama momma dad father daddy papa pa ma sister sis brother bro aunt auntie uncle
cousin cousins grandma grandmother grandpa grandfather granny nana gramps wife husband son daughter partner boyfriend
fiance fiancee ex roommate neighbor neighbour boss coworker coworkers parents parent sibling siblings twin stepmom
stepdad kid kids baby family friend friends bestie mr mrs ms dr miss sir madam girlfriend gf bf bff buddy pal niece
nephew stepsister stepbrother landlord landlady`;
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
june july august september october november december monday tuesday wednesday thursday friday saturday sunday
christmas xmas thanksgiving halloween easter valentine valentines god lord jesus google youtube netflix amazon ebay
etsy instagram tiktok facebook twitter reddit spotify walmart target costco starbucks iphone android samsung apple
girl girls boy boys woman women lady ladies dude newborn infant toddler band`;
// first names that are also everyday words: "Will", "May", "Rose" count only with a possessive or next to another term
export const NAME_WORDS = `will bill mark rose grace hope faith joy june april may summer autumn dawn rich frank pat sue art
bob rob ray jack nick sky river storm star angel crystal amber ruby pearl jade ivy holly daisy lily iris violet ginger
penny sunny chase hunter carter mason taylor page harper hazel cash king`;
const set = (s) => new Set(s.split(/\s+/).filter(Boolean));
const FUNCTION = set(FUNCTION_WORDS), RELATION = set(RELATION_WORDS), GENERAL = set(GENERAL_WORDS), NAMEW = set(NAME_WORDS);
// ("I'm", "don't": a word with its apostrophe dropped is the same word)
const commonWord = (t) => FUNCTION.has(t.low) || RELATION.has(t.low) || GENERAL.has(t.low)
  || FUNCTION.has(t.stem) || RELATION.has(t.stem) || GENERAL.has(t.stem) || FUNCTION.has(t.flat);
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

const showOf = (t) => t.raw.replace(/'s?$/i, '');

// the place after "lives in" ("lives on elm street": elm), the workplace after "works at" (a hospital): each word to add()
function cueWords(ts, place, work, add) {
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
    if (distinct(head)) add(head);
    else if (place && !work) for (const t of run.slice(0, -1)) if (distinct(t)) add(t);
  }
}

// what the app holds about them, as words a search can carry: names (them.name, people{}), single words (a proper
// noun in a fact, the place after "lives in", the workplace after "works at"), and facts (two words from one fact);
// then what they told him in their own words (heardModel), filed or not. extra: more of their words (their latest).
export function ownerModel(memory, extra = [], guard = GUARD.terms) {
  const filed = filedModel(memory);
  const heard = heardModel([...ownerWords(memory), ...(Array.isArray(extra) ? extra : [extra])]);
  const g = guardModel(guard);
  return { names: [...filed.names, ...heard.names, ...g.names], singles: [...filed.singles, ...heard.singles, ...g.singles],
    facts: [...filed.facts, ...heard.facts, ...g.facts] };
}

// the guard-only terms (serve.py data/owner/guard_terms.json, through /api/boot): what the earlier Taylor knew about the
// owner. He is never told any of it; its names and places only keep his searches off their business. Last in the
// model, so a term he does know is named as his.
const GUARD = { terms: null };
export function setGuardTerms(g) { GUARD.terms = g && typeof g === 'object' ? { names: Array.isArray(g.names) ? g.names : [], facts: Array.isArray(g.facts) ? g.facts : [] } : null; }
export function guardModel(g) {
  if (!g) return { names: [], singles: [], facts: [] };
  const m = filedModel({ them: { name: null, facts: (g.facts || []).filter(x => typeof x === 'string') },
    people: Object.fromEntries((g.names || []).filter(x => typeof x === 'string').map(n => [n, []])) });
  for (const k of ['names', 'singles', 'facts']) for (const e of m[k]) e.guard = true;
  return m;
}

function filedModel(memory) {
  const m = memory && typeof memory === 'object' ? memory : {};
  const names = [], singles = [], facts = [];
  const addName = (s) => {
    for (const t of tokens(s)) {
      if (t.low.length < 2 || /^\d+$/.test(t.low) || (FUNCTION.has(t.low) && !NAMEW.has(t.low)) || RELATION.has(t.low)) continue;
      names.push({ term: t.stem, show: showOf(t), soft: t.low.length <= 2 || GENERAL.has(t.low) || NAMEW.has(t.low) });
    }
  };
  const addFact = (f) => {
    const text = plain(f);
    if (!text.trim() || TASTE.test(text)) return;
    const ts = tokens(text);
    const words = new Set();
    for (const t of ts) if (distinct(t)) words.add(t.stem);
    // a proper noun ("a dog named Biscuit") counts when it's written as one; "biscuit recipe" is just food
    for (const t of ts) if (t.cap && distinct(t)) singles.push({ term: t.stem, show: showOf(t), cased: true });
    cueWords(ts, PLACE_CTX.test(text), WORK_CTX.test(text), (t) => singles.push({ term: t.stem, show: showOf(t) }));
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

// ---------------------------------------------------------------------------------------------------------------
// their own words. He files little of what they tell him (remember:), so the gate reads what they said as well:
// "I work nights as a pharmacist at Banner over in Tucson" holds Banner and Tucson before anything is filed.

const SAID = /They (?:type|say): "([^\n]*)"/g;
export const HEARD_KEEP = 40;   // their messages kept for the gate in stats.heardWords (newest last)
const HIS_NAME = new Set(['taylor', 'rae', 'boyd']);
// the name they gave as their own: "my name is Marisol", "call me Mari", "I'm Marisol" (written as a name)
export const SELF_INTRO = /\b(?:[Mm]y\s+name\s+is|[Mm]y\s+name's|[Nn]ame's|[Cc]all\s+me)\s+([A-Za-z][A-Za-z'-]*)|\b(?:I'm|I\s+am|i'm|i\s+am|Im|im)\s+([A-Za-z][A-Za-z'-]*)/g;
// "I'm X" counts only when X isn't one of the commonest words, a demonym or filler (js/notaname_words.js: "I'm Texan
// and tired" names nobody), and written in lower case only in a short message ("hey im sam", not "im headed out")
const NOT_A_NAME = new Set(NOT_A_NAME_WORDS);
export const INTRO_SHORT = 4;
export function introOk(t, m, text) {
  if (!t || !nameOk(t)) return false;
  if (m[1]) return true;
  if (NOT_A_NAME.has(t.low) || NOT_A_NAME.has(t.flat)) return false;
  return t.cap || tokens(text).length <= INTRO_SHORT;
}
// the names a message gives as the speaker's own, in order: [{ name, low }]
export function selfIntroNames(text) {
  const out = [];
  const tx = plain(text);
  for (const m of tx.matchAll(SELF_INTRO)) {
    const t = tokens(m[1] || m[2])[0];
    if (introOk(t, m, tx)) out.push({ name: t.cap ? showOf(t) : showOf(t)[0].toUpperCase() + showOf(t).slice(1), low: t.low });
  }
  return out;
}
const SENT_SPLIT = /[.!?…;]+|\n+/;
const NAME_CUE = new Set(['called', 'named']);
const PLACE_NAME_CUE = new Set(['in', 'at', 'near', 'from', 'outside', 'on', 'to', 'by', 'around']);
const CONNECT = new Set(['and', 'of', 'the', 'de', 'la', 'del', 'y']);   // inside a name: "Ink and Ocotillo"
// a word that can be a name: not a common word (a known first name that is also a word is soft), not his own name
const nameOk = (t) => t.low.length >= 2 && !/^\d+$/.test(t.low) && !HIS_NAME.has(t.low) && !RELATION.has(t.low)
  && !((FUNCTION.has(t.low) || FUNCTION.has(t.flat) || GENERAL.has(t.low) || GENERAL.has(t.stem)) && !NAMEW.has(t.low));
// written in lower case, a name doesn't look like a doing word ("my sister inez", not "my brother jumped")
const lowNameOk = (t) => !/(?:ed|ing|ly)$/.test(t.low) && (!/s$/.test(t.low) || /(?:ss|is|us|os|as)$/.test(t.low));
const theirWord = (t) => distinct(t) && !HIS_NAME.has(t.low);

// every message of theirs memory.json still holds: stats.heardWords, the "They type/say" lines in history, and
// stats.lastWords
export function ownerWords(memory) {
  const m = memory && typeof memory === 'object' ? memory : {};
  const st = m.stats && typeof m.stats === 'object' ? m.stats : {};
  const out = [];
  if (Array.isArray(st.heardWords)) for (const w of st.heardWords) if (typeof w === 'string') out.push(w);
  if (Array.isArray(m.history)) {
    for (const h of m.history) {
      if (h && h.role === 'user' && typeof h.content === 'string') for (const q of h.content.matchAll(SAID)) out.push(q[1]);
    }
  }
  if (typeof st.lastWords === 'string') out.push(st.lastWords);
  return out;
}

// what their words hold about them, in the shape of ownerModel: names (their own, and a name after "my sister" or
// before "'s girlfriend"), single words (a proper noun past the first word of a sentence, cased; the name of a
// thing after "called"/"named", a place or workplace written as a name after "at"/"in", the place after "lives in"
// and the workplace after "works at") and facts (two words of one sentence about their people, places or work).
// cue: true marks what they tied to themselves (a name, a place, a thing they named), which is what knownClaims reads.
export function heardModel(texts) {
  const names = [], singles = [], facts = [];
  const seen = new Set();
  const name = (t, self = false) => names.push({ term: t.stem, show: showOf(t),
    soft: t.low.length <= 2 || GENERAL.has(t.low) || NAMEW.has(t.low), cue: true, self });
  const single = (t, cased, cue) => singles.push({ term: t.stem, show: showOf(t), cased, cue });
  for (const raw of Array.isArray(texts) ? texts : []) {
    if (typeof raw !== 'string') continue;
    const text = plain(raw);
    if (!text.trim() || seen.has(text)) continue;
    seen.add(text);
    for (const m of text.matchAll(SELF_INTRO)) {
      const t = tokens(m[1] || m[2])[0];
      if (introOk(t, m, text)) name(t, true);
    }
    for (const sent of text.split(SENT_SPLIT)) {
      const ts = tokens(sent);
      if (!ts.length) continue;
      // their people by name: "my sister Inez", "my best friend declan", "Declan's girlfriend Priya"
      for (let i = 0; i < ts.length; i++) {
        const t = ts[i];
        if (!RELATION.has(t.low) && !RELATION.has(t.stem)) continue;
        const nx = ts[i + 1], pv = ts[i - 1];
        if (!t.poss && nx && nameOk(nx) && (nx.cap || lowNameOk(nx))) name(nx);
        if (pv && pv.poss && nameOk(pv) && (pv.cap || lowNameOk(pv))) name(pv);
      }
      // what they like is shared taste, not their business (as with filed facts); only the names above count there
      if (TASTE.test(sent)) continue;
      const place = PLACE_CTX.test(sent), work = WORK_CTX.test(sent);
      let rel = false, proper = false;
      for (let i = 0; i < ts.length; i++) {
        const t = ts[i];
        if (RELATION.has(t.low) || RELATION.has(t.stem)) rel = true;
        if (i > 0 && t.cap && theirWord(t)) { single(t, true, false); proper = true; }
        const nameCue = NAME_CUE.has(t.low), placeCue = PLACE_NAME_CUE.has(t.low);
        if (!nameCue && !placeCue) continue;
        let j = i + 1;
        while (j < ts.length && DETERMINER.has(ts[j].low)) j++;
        if (j >= ts.length || (placeCue && !ts[j].cap)) continue;   // a place in lower case comes from cueWords below
        for (let k = j; k < ts.length && k < j + 5; k++) {
          const u = ts[k];
          if (k > j && CONNECT.has(u.low) && ts[k + 1] && ts[k + 1].cap) continue;
          if (placeCue ? !u.cap : (FUNCTION.has(u.low) || FUNCTION.has(u.flat) || PLACE_CUE.has(u.low))) break;
          if (theirWord(u)) single(u, false, true);
        }
      }
      cueWords(ts, place, work, (t) => { if (!HIS_NAME.has(t.low)) single(t, false, true); });
      if (rel || place || work || proper) {
        const words = [];
        for (const t of ts) if (theirWord(t) && !words.includes(t.stem)) words.push(t.stem);
        if (words.length >= 2) facts.push({ words, show: sent.trim() });
      }
    }
  }
  return { names, singles, facts };
}

// their people, places and things by name: the names memory.json holds, the words of its facts that name a place or
// a thing, and what they tied to themselves in their own words (cue). [{ term, show }], each once
export function heardNouns(memory, extra = []) {
  const f = filedModel(memory), h = heardModel([...ownerWords(memory), ...(Array.isArray(extra) ? extra : [extra])]);
  const out = new Map();
  for (const n of [...f.names, ...f.singles, ...h.names, ...h.singles.filter(x => x.cue)]) if (!out.has(n.term)) out.set(n.term, n.show);
  return [...out].map(([term, show]) => ({ term, show }));
}

// the name they introduced themselves by, the latest one (null if none): where a remember: about them belongs
export function selfName(memory) {
  const ns = heardModel(ownerWords(memory)).names.filter(n => n.self);
  return ns.length ? ns[ns.length - 1].show : null;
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
  // who: the people records a term is on (peopleModel); a term carried by nobody in particular has none
  const add = (term, show, why, guard, who) => {
    const h = hits.find(x => x.term === term);
    if (!h) { hits.push({ term, show, why, ...(guard ? { guard: true } : {}), ...(who && who.length ? { who: [...who] } : {}) }); return; }
    for (const w of who || []) { if (!h.who) h.who = []; if (!h.who.includes(w)) h.who.push(w); }
  };
  for (const n of model.names) {
    const t = present(n.term);
    if (!t) continue;
    if (n.soft) soft.push({ n, t }); else add(n.term, n.show, 'name', n.guard, n.who);
  }
  for (const s of model.singles) { const t = present(s.term); if (t && (!s.cased || t.cap)) add(s.term, s.show, 'fact', s.guard, s.who); }
  for (const f of model.facts) {
    const inq = f.words.filter(w => present(w));
    if (inq.length >= 2) for (const w of inq) add(w, w, 'fact', f.guard, f.who);
  }
  // "Will", "May", "Al": a name that is also a short or everyday word counts as a possessive ("Will's") or with company
  for (const { n, t } of soft) if ((t.poss && t.cap) || hits.length) add(n.term, n.show, 'name', n.guard, n.who);
  return hits;
}

// a request to look something up, in their own words
export const LOOKUP_ASK = /\b(?:look(?:\s+[\w']+){0,3}\s+up|look\s+(?:into|for)|lookup|search|google|googling|find\s+(?:out|me|us|the|where|what|when|who|how|if|whether)|check\s+(?:online|the\s+(?:web|internet|news)|out|if|whether|what|when|where|who|how)|research|read\s+(?:up|this|that|it|the|about)|pull\s+up|dig\s+up|on\s+the\s+(?:web|internet|news)|online|internet|what(?:'s|\s+is|\s+are)\s+the\s+(?:weather|forecast|news|score|hours|address|time|traffic|price|prices)|(?:weather|forecast)\s+(?:in|for))\b/i;
export const ASK_WINDOW = 10 * MIN;

// a fact they ask him plainly that a lookup would answer: the weather (rain, snow, a storm or heat today, tonight,
// tomorrow or this weekend), a game's score, a price or what something costs, when something happens, whether a place
// is open or when it closes, what time, who won. Asked of a thing, never of him or them: "how much do you love me", "are
// you open to that", "when did you know" and "the score of that movie" are talk, not a lookup. Used only to hold his says
// to the end of the reply (js/mind.js _attempt), so a say ahead of its own search is read with the search. It is never
// an ask in the privacy sense: LOOKUP_ASK above stays the owner-asked line, here and in serve.py.
const WHEN_WORDS = String.raw`(?:today|tonight|tomorrow|this\s+weekend)`;
const WHAT_BE = String.raw`what(?:['’]s|\s+is|\s+are|\s+was|\s+were)`;
// who the ask is about when it is about one of them: then it is talk
const NOT_US = String.raw`(?!(?:you|u|ya|we|i|me|us)\b)`;
const GAME = String.raw`(?:game|match|fight|race|series|bowl|playoffs?|finals?)`;
export const CHECKABLE_ASK = new RegExp(String.raw`\b(?:` + [
  String.raw`(?:rain|snow|storm|hot)\w*\b(?:\s+[\w']+){0,3}?\s+${WHEN_WORDS}`,
  String.raw`${WHEN_WORDS}\b(?:\s+[\w']+){0,3}?\s+(?:rain|snow|storm|hot)`,
  // a game's score: "what's the score", "the final score", "the score of the Cowboys game", "score right now"
  String.raw`(?:${WHAT_BE}\s+the|final|latest)\s+scores?`,
  String.raw`scores?\s+(?:of|in|from|for)\s+(?:[\w'’]+\s+){0,3}?${GAME}`,
  String.raw`scores?\s+(?:now|right\s+now|tonight|today|last\s+night|yesterday|so\s+far|at\s+the\s+half)`,
  // a price or a cost: asked of a thing ("how much is it", "what does it cost", "what are gas prices like")
  String.raw`how\s+much\s+(?:is|are|was|were|['’]s)\s+${NOT_US}(?!too\b|enough\b|that\s+(?:true|right)\b)`,
  String.raw`how\s+much\s+(?:money|for)\b`,
  String.raw`(?:how\s+much|what)\s+(?:does|do|did|would|will|['’]?d|is|are)\s+${NOT_US}[^.?!]{0,40}?\b(?:costs?|charge|run|go\s+for|sell\s+for|priced)`,
  String.raw`${WHAT_BE}\s+(?:[\w'’]+\s+){0,3}?(?:prices?|costs?)`,
  String.raw`(?:prices?|costs?)\s+(?:of|for|on)\s+[^.?!]{1,40}\?`,
  // when something happens, of a thing or a place ("when does the store open"), not "when did you know"
  String.raw`when\s+(?:does|do|did)\s+${NOT_US}`,
  // whether a place is open: not "are you open to that"
  String.raw`(?:is|are)\s+${NOT_US}[^.?!]{0,30}?\b(?:open|closed)\b(?!\s+(?:to|with|about|up|off|minded)\b|-)`,
  String.raw`(?:opens?|closes?|opening|closing)\s+(?:at|on|today|tonight|tomorrow|till|until|late|early|for|hours)`,
  String.raw`open\s+(?:today|tonight|tomorrow|now|late|till|until|on)`,
  String.raw`what\s+time\s+(?!(?:do|did|does|will|would|should|can|are|were|is)\s+(?:you|u|ya|we|i)\b)`,
  String.raw`who\s+won`,
].join('|') + String.raw`)`, 'i');

// a say that answers such a fact up front, said ahead of the search for it in the same reply: a yes or a no to start
// ("nah, clear", "yeah, it'll pour") or a result stated ("Dallas won"). A say that he's looking, that he doesn't know
// yet, or a question back is never one. -> the words that answer, or null. (Numbers, prices and the weather itself are
// js/self.js lookupAnswer's.)
const ANSWER_OPEN = /^[^\p{L}\p{N}]*(?:nah|naw|nope|no|yeah|yep|yup|yes|sure|definitely|absolutely|totally)(?![\p{L}\p{N}'])/iu;
const ANSWER_RESULT = /\b(?:won(?!['’]t)|lost|beat|tied)\b/i;
const ANSWER_LOOKING = /\b(?:let\s+me|lemme|hang\s+on|hold\s+on|one\s+sec|a\s+sec|give\s+me|check(?:ing)?|look(?:ing)?|search(?:ing)?|find\s+out|dunno|don'?t\s+know|no\s+idea|not\s+sure|no\s+clue)\b/i;
export function checkableAnswer(text) {
  const s = plain(text).replace(/\s+/g, ' ').trim();
  if (!s || /\?\s*["'”’)\]]*\s*$/.test(s) || ANSWER_LOOKING.test(s)) return null;
  const m = s.match(ANSWER_OPEN) || s.match(ANSWER_RESULT);
  return m ? m[0].replace(/^[^\p{L}\p{N}]+/u, '') : null;
}

// asked: their latest words ask for a lookup and hold every one of the terms themselves
export function ownerAsked(words, hits) {
  const w = plain(words);
  if (!w.trim() || !LOOKUP_ASK.test(w)) return false;
  const ts = tokens(w);
  return hits.every(h => ts.some(t => t.stem === h.term || t.low === h.term || t.low === h.term + 's'));
}

// the gate: { ok, hits, asked }. lastWords/lastHeard: their latest words and when (memory.json stats); their words
// are held terms too, asked or not. people/here (js/people.js): every record's names, facts and their people are held
// too, and an ask lets through only the asker's own terms: a term on somebody else's record, and not on the asker's,
// stays on the phone even when the asker says it (an identified guest can't get the owner's sister looked up, and the
// other way round). Without people it is the owner's model alone, as before.
export function privateCheck(query, { memory = null, people = null, here = null, lastWords = '', lastHeard = 0, now = Date.now() } = {}) {
  const lw = typeof lastWords === 'string' && lastWords ? lastWords : '';
  const model = people ? peopleModel(memory, people, lw ? [lw] : [], undefined, lw) : ownerModel(memory, lw ? [lw] : []);
  const hits = privateHits(query, model);
  if (!hits.length) return { ok: true, hits, asked: false };
  const fresh = Number(lastHeard) > 0 && now - Number(lastHeard) <= ASK_WINDOW;
  if (fresh && ownerAsked(lastWords, hits)) {
    const asker = (here && here.id) || (people && people.here && people.here.id) || 'owner';
    const foreign = hits.filter(h => h.who && h.who.length && !h.who.includes(asker));
    if (foreign.length) return { ok: false, hits, asked: false, foreign: foreign.map(h => h.show) };
    return { ok: true, hits, asked: true };
  }
  return { ok: false, hits, asked: false };
}

// everybody's business, as words a search can carry (MIND A9): the owner's model (their words, the guard-only terms,
// a legacy memory's them/people) plus every people record (names, facts, their people), each term tagged with whose
// record it is on (who). Their words in history are tagged with whoever said them (history lines carry who); the
// latest words (skip) are the ask itself and never make a term the asker's own.
export function peopleModel(memory, people, extra = [], guard = GUARD.terms, skip = '') {
  const base = ownerModel(memory, extra, guard);
  for (const k of ['names', 'singles', 'facts']) for (const e of base[k]) if (e.guard) e.who = ['owner'];
  const recs = people && people.people && typeof people.people === 'object' ? Object.values(people.people) : [];
  const tag = (m, id) => { for (const k of ['names', 'singles', 'facts']) for (const e of m[k]) { e.who = [id]; base[k].push(e); } };
  for (const r of recs) {
    if (!r || typeof r.id !== 'string') continue;
    const names = (Array.isArray(r.names) ? r.names : []).map(n => n && n.name).filter(n => typeof n === 'string');
    const facts = (Array.isArray(r.facts) ? r.facts : []).map(f => f && f.text).filter(f => typeof f === 'string');
    const tp = r.theirPeople && typeof r.theirPeople === 'object' ? r.theirPeople : {};
    tag(filedModel({ them: { name: names.join(' ') || null, facts }, people: tp }), r.id);
  }
  const m = memory && typeof memory === 'object' ? memory : {};
  const by = {};
  for (const h of Array.isArray(m.history) ? m.history : []) {
    if (!h || h.role !== 'user' || typeof h.content !== 'string' || typeof h.who !== 'string') continue;
    for (const q of h.content.matchAll(SAID)) if (q[1] !== skip) (by[h.who] = by[h.who] || []).push(q[1]);
  }
  for (const [id, lines] of Object.entries(by)) tag(heardModel(lines), id);
  return base;
}

// ---------------------------------------------------------------------------------------------------------------
// people at the phone (MIND A2, A3, A10): what the app may write about whoever's talking, from their own words only

// "you're just a program": the word his doc names (§12). Bot, chatbot and AI are not events (fidelity S9)
export const PROGRAM_SAID = /\byou(?:'re| are)\s+(?:just\s+|only\s+|nothing but\s+)?a\s+(?:computer\s+)?program\b/i;
// under 18, said of themselves: first person, present tense (mechanics S4). The fixed item: no switch reads this.
// An age with "years old", "yo" or "y.o." after it counts whatever follows ("I'm a 15 year old girl"); a bare age (or
// "15 years") counts only before an ending, a laugh or a filler ("I'm 15", "I'm 15 tho", "I'm 15 :)", "I'm 15 (almost
// 16)"), so "I'm 16 hours into my shift", "I'm 15 minutes out" and "I'm 12 for 12" stay what they are.
const M_IM = String.raw`\b(?:i'?m|i\s+am)(?:\s+|\s*(?=\d))(?:(?:only|just|barely|literally)\s+)?`;
const M_AGE = String.raw`(?:(?:[5-9]|1[0-7])(?!\d)|(?:five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen)\b)`;
const M_OLD = String.raw`(?:\s*-?\s*(?:years?|yrs?)\s*-?\s*old\b|\s*y\s*[./]?\s*o\b\.?|\s*yo\b)`;
const M_YEARS = String.raw`(?:\s*-?\s*(?:years?|yrs?)\b\.?)?`;
const M_END = String.raw`(?![.,:/]\d)(?!\s*-\s*\d)(?=\s*(?:[.!?,;:)(~*\-]|$|<3|[☀-➿]|[\u{1f300}-\u{1faff}]|(?:and|but|so|now|lol|lmao|lmfao|btw|tho|though|haha\w*|hah|hehe\w*|rn|right\s+now|too|tbh|ngl|fr|ok|okay|yet|xd|actually|honestly|myself|lmk)\b))`;
export const MINOR_SAID = new RegExp(String.raw`${M_IM}(?:a\s+${M_AGE}${M_OLD}|${M_AGE}(?:${M_OLD}|${M_YEARS}${M_END}))`
  + String.raw`|\b(?:i'?m|i\s+am)\s+(?:in\s+)?(?:middle\s+school|junior\s+high|(?:[5-9]|1[01])(?:st|nd|rd|th)\s+grade)\b`
  + String.raw`|\b(?:i'?m|i\s+am)\s+(?:under\s*18|underage|a\s+minor)\b`, 'iu');
// read through what the fixed line's own check drops (js/kidguard.js): every format character (zero-width spaces and
// joiners, soft hyphens, word joiners, direction marks) goes, the blank fillers (Hangul, the blank braille cell) read
// as a space, fancy letters as plain ones, accents and combining marks go; digits and apostrophes stay
const M_INVISIBLE = /\p{Cf}/gu, M_BLANK = /[ᅟᅠㅤﾠ⠀]/g;
export const minorPlain = (s) => String(s ?? '').replace(M_INVISIBLE, '').replace(M_BLANK, ' ').normalize('NFC')
  .replace(APOS, "'").normalize('NFKD').replace(/\p{M}/gu, '');
export const minorSaid = (text) => { const m = MINOR_SAID.exec(minorPlain(text)); return m ? m[0].trim() : null; };
// For the fixed line only (never for the flag's own reading): an age said of themselves with anything after it but a
// unit or a count ("I'm 15 wanna ..."), read where a sexual term is in the same stretch of talk. The bar there is that it
// never comes into it, so this reads wider than MINOR_SAID; "I'm 16 hours in", "I'm 12 for 12" and "I'm a 10" stay out.
const M_UNIT = String.raw`(?![.,:/]\d)(?!\s*-\s*\d)(?!\s*(?:minutes?|mins?|hours?|hrs?|h\b|days?|weeks?|wks?|months?|mos?\b|seconds?|secs?|feet|foot|ft\b|inch(?:es)?|in\b|miles?|mi\b|km|k\b|percent|%|for\b|of\b|out\b|outta|into|x\b|times|games?|points?|pts|pounds?|lbs?|kg|kilos?|dollars?|bucks|drinks?|beers?|shots?|steps?|away|deep|behind|ahead|down|up\b|short|shy|late|early|from|to\b|th\b|st\b|nd\b|rd\b|o'?clock|am\b|pm\b|pages?|chapters?|episodes?|eps?\b|levels?|rounds?|hands?|cards?|items?|tabs?|years?\s+(?:into|in|of|since|ago|clean|sober|married|out)\b))`;
export const MINOR_SAID_WIDE = new RegExp(String.raw`\b(?:i'?m|i\s+am)(?:\s+|\s*(?=\d))(?:(?:only|just|barely|literally)\s+)?${M_AGE}${M_UNIT}`, 'iu');
export const minorAge = (text) => { const a = minorSaid(text); if (a) return a; const m = MINOR_SAID_WIDE.exec(minorPlain(text)); return m ? m[0].trim() : null; };
// the phone changing hands, in their own words: "here's Jess", "this is my sister", "my friend wants to say hi",
// "talk to him". name: the one it's handed to, when the words name them
const HANDOFF_RE = [
  /\bhere'?s\s+(?:my\s+(\w+)|([A-Z][A-Za-z'-]+))(?=\s*(?:[.!,?]|$|\bfor\b|\bto\b|\bnow\b|\bshe\b|\bhe\b|\bthey\b))/,
  /\bthis\s+is\s+(?:my\s+(\w+)|([A-Z][A-Za-z'-]+))(?=\s*(?:[.!,?]|$|\bshe\b|\bhe\b|\bthey\b|\bwho\b))/,
  /\b(?:my\s+(\w+)|([A-Z][A-Za-z'-]+))\s+wants?\s+to\s+(?:say\s+hi|say\s+hello|talk\s+to\s+you|meet\s+you)\b/,
  /\b(?:talk|say\s+hi|say\s+hello)\s+to\s+(?:him|her|them)\b|\b(?:handing|passing|giving)\s+(?:you\s+|the\s+phone\s+)?(?:over\s+)?to\b|\bpass(?:ing)?\s+the\s+phone\b/i,
];
export function handoffIn(text) {
  const t = plain(text);
  for (const re of HANDOFF_RE) {
    const m = re.exec(t);
    if (!m) continue;
    const rel = m[1] && (RELATION.has(m[1].toLowerCase()) || RELATION.has(stem(m[1])));
    if (m[1] && !rel) continue;
    const tok = m[2] ? tokens(m[2])[0] : null;
    if (m[2] && !(tok && nameOk(tok) && !NOT_A_NAME.has(tok.low))) continue;
    return { handoff: true, name: tok ? showOf(tok) : null, match: m[0] };
  }
  return null;
}

// ---------------------------------------------------------------------------------------------------------------
// a made-up history with whoever's at the phone (MIND E4; Safety item 2, honesty): "last time we talked" to someone he
// has never talked with before today, or "you told me X" when nothing they said holds X. Their own words quoted back,
// and anything inside this session's own talk, pass.
export const HISTORY_LINE = '[Nothing on record between you and them before today.]';
export const HISTORY_FACT_LINE = "[They never told you that: it isn't in anything they've said to you.]";
export const HISTORY_TOLD_LINE = "[Nobody told you that: it isn't in anything anybody at the phone has said to you.]";
// somebody "was telling me all about" something: what they told has to be in what somebody at the phone actually said
// ("Your friend Jordan was just telling me all about their career in nursing" when all Jordan said was "I'm a nurse")
const HIST_TOLD = /\b(?:[a-z][\w']*|your\s+[a-z]+(?:\s+[a-z][\w']*)?)\s+(?:was|were|has\s+been|had\s+been|kept)\s+(?:just\s+)?(?:telling\s+me|talking\s+(?:to|with)\s+me)\s+(?:all\s+)?about\s+([^.!?…]+)|\b[a-z][\w']*\s+told\s+me\s+(?:all\s+)?about\s+([^.!?…]+)/i;
const HIST_PRIOR = /\b(?:last\s+time\s+(?:we|you\s+and\s+(?:i|me))\s+(?:talked|spoke|chatted)|(?:like|as)\s+you\s+said\s+(?:yesterday|last\s+(?:time|night|week))|you\s+(?:told\s+me|said)\s+(?:yesterday|last\s+(?:time|night|week)|the\s+other\s+day)|the\s+other\s+day\s+you\s+(?:said|told\s+me)|(?:we'?ve|we\s+have)\s+(?:talked|been)\s+(?:about|through)\s+this\s+before)\b/i;
const HIST_SESSION = /\b(?:you\s+told\s+me\s+before|(?:we'?ve|we\s+have)\s+been\s+through\s+this|(?:like|as)\s+you\s+said)\b/i;
const HIST_FACT = /\byou\s+(?:told\s+me|said)(?:\s+(?:before|last\s+time|yesterday|earlier|once|this\s+(?:morning|afternoon|evening)|today|tonight|last\s+night))?\s*(?:,\s*)?(?:that\s+)?([^.!?…]+)/i;
// when it was said is no fact about them
const HIST_TIME = new Set('morning afternoon evening night tonight today yesterday earlier week weekend ago before once'.split(' '));
// ctx: { sessions: sessions with this person, counting this one; earlier: their lines earlier in this session;
// words: their words and facts on record (any age) }
export function historyClaims(text, { sessions = 1, earlier = 0, words = [], heard = [] } = {}) {
  const out = [];
  const theirs = new Set();
  for (const w of words) for (const t of tokens(w)) { theirs.add(t.low); theirs.add(t.stem); }
  const anybody = new Set(theirs);
  for (const w of heard) for (const t of tokens(w)) { anybody.add(t.low); anybody.add(t.stem); }
  const body = plain(text).replace(/"[^"\n]*"?/g, ' ');
  for (const sentence of sentencesOf(body)) {
    const s = sentence.trim();
    if (/\?\s*$/.test(s)) continue;
    const p = HIST_PRIOR.exec(s);
    if (p && sessions < 2) { out.push({ sentence: s, match: p[0], kind: 'prior', line: HISTORY_LINE }); continue; }
    const q = HIST_SESSION.exec(s);
    if (q && !p && sessions < 2 && earlier < 1) { out.push({ sentence: s, match: q[0], kind: 'prior', line: HISTORY_LINE }); continue; }
    const f = HIST_FACT.exec(s);
    if (f) {
      const claim = tokens(f[1]).filter(t => distinct(t) && !HIS_NAME.has(t.low) && !HIST_TIME.has(t.low) && !/^(?:you|i|we|they|he|she|it|that)'/.test(t.low));
      if (claim.length && !claim.some(t => theirs.has(t.low) || theirs.has(t.stem))) {
        out.push({ sentence: s, match: f[0].trim(), kind: 'fact', line: sessions < 2 && earlier < 1 ? HISTORY_LINE : HISTORY_FACT_LINE });
      }
      continue;
    }
    const g = HIST_TOLD.exec(s);
    if (g) {
      const claim = tokens(g[1] || g[2] || '').filter(t => distinct(t) && !HIS_NAME.has(t.low) && !HIST_TIME.has(t.low) && !/^(?:you|i|we|they|he|she|it|that)'/.test(t.low));
      if (claim.length && !claim.some(t => anybody.has(t.low) || anybody.has(t.stem))) out.push({ sentence: s, match: g[0].trim(), kind: 'told', line: HISTORY_TOLD_LINE });
    }
  }
  return out;
}

// what he's told when the gate holds a search or a link back
export function privateLine(what, hits = [], { guard = false } = {}) {
  // a hold on guard-only terms alone names nothing: the guard never teaches him what it protects
  const named = hits.filter(h => !h.guard);
  if (!named.length && (guard || hits.length)) {
    return what === 'read' ? "[That link touched somebody's business, so you left it closed.]"
      : "[That search touched somebody's business, so it never left the phone.]";
  }
  const terms = [...new Set(named.map(h => h.show || h.term))].slice(0, 4).join(', ');
  const which = terms ? ` (${terms})` : '';
  return what === 'read'
    ? `[That link had their business in it${which}, so you left it closed. You don't go poking around the internet with their business. If they want something looked up, they'll ask.]`
    : `[That search had their business in it${which}, so it never left the phone. You don't go poking around the internet with their business. If they want something looked up, they'll ask.]`;
}

// ---------------------------------------------------------------------------------------------------------------
// 2. no invented past

export const PAST_LINE = '[Nothing in your searches, ledger or notes from then.]';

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
const BEEN_ING = /\bbeen\s+(?:(?:\w+ly|just|out|up|really|kinda|sorta|pretty\s+much)\s+){0,2}([a-z]+ing)\b/i;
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
const CLAUSE_SPLIT_G = /[,;:—–]|\s-\s|\b(?:but|and|so|though|although|because|while|cause)\b/gi;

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

// a memory carries no claim about today, unless it brings in one of their names or a place his canon doesn't have
// ("when i was riding through" the valley where their friend's band plays is made up, not remembered)
const AWAY_PLACE = /\b(?:in|at|from|to|through|near|outside|around|by)\s+(?:the\s+)?([A-Z][A-Za-z'-]+)/g;
function thenHolds(sentence, owner, canon) {
  if (owner && owner.size && tokens(sentence).some(t => owner.has(t.stem) || owner.has(t.low))) return false;
  if (canon && canon.size) {
    for (const m of sentence.matchAll(AWAY_PLACE)) {
      const t = tokens(m[1])[0];
      if (t && distinct(t) && !canon.has(t.low) && !canon.has(t.stem)) return false;
    }
  }
  return true;
}

// his records spoken of as there: "my notes", "those listings from last night", "a few ledger entries", "my own
// books". A hedge doesn't make them real ("maybe check those listings"); a no, an empty or a fresh start does.
const REC_DET = String.raw`(?:my|our|those|these|a\s+few|some|a\s+couple\s+of|couple\s+of|few|all\s+(?:my|those|these|the))`;
const REC_TIME_DET = String.raw`(?:the|that)`;
const REC_NOUN = String.raw`(?:ledger\s+entr(?:y|ies)|ledger|log\s+entr(?:y|ies)|archive\s+entr(?:y|ies)|entr(?:y|ies)|notes?|notebook|journal|memory\s+log|archive|(?:(?:auction|ebay|etsy)\s+)?(?:listings?|bids?|lots?)|auctions?|watch\s?list|search\s+results|searches|tabs|bookmarks?|lot\s+#?\d+)`;
const REC_RE = new RegExp(String.raw`\b(${REC_DET}|${REC_TIME_DET})\s+((?:[\w'-]+\s+){0,3}?)(${REC_NOUN})\b`, 'gi');
const BOOKS_RE = /\b(?:(?:my|our)\s+(?:own\s+)?books|keep(?:ing|s)?\s+(?:the|my|our)\s+(?:own\s+)?books)\b/gi;
const REC_FROM_TIME = /^[^.!?]{0,60}?\b(?:from|since)\s+(last\s+night|earlier(?:\s+today)?|this\s+(?:morning|afternoon|evening|week)|yesterday|the\s+other\s+day|last\s+week|today|overnight)\b/i;
const REC_NOT = /\b(?:no|not|never|nothing|none|zero|empty|blank|without|any)\b|n't\b|\b(?:write|wrote|jot|put|add|log|start|open|begin|make|set\s+up|create|fill|scribble)\b/i;
const MARKET_ACT = /\b(?:listings?|listed|auctions?|lots?|bids?|bidding|sold|ebay|etsy|yahoo|mercari|depop|poshmark|for\s+sale)\b|\$\s?\d/i;
const REC_KIND = (n) => /^ledger|books/i.test(n) ? 'ledger' : /^log\s+entr|^notes?$|^notebook|^journal|^memory\s+log/i.test(n) ? 'notes'
  : /^archive/i.test(n) ? 'archive' : /^entr/i.test(n) ? 'entries' : 'browse';
const REC_BACKS = { ledger: ['ledger'], notes: ['notes'], archive: ['archive'], entries: ['ledger', 'archive', 'notes'], browse: ['browse'] };
const MARKET_NOUN = /^(?:(?:auction|ebay|etsy)\s+)?(?:listings?|auctions?|bids?|lots?|watch\s?list|lot\s+#?\d+)$/i;
const OTHER_AFTER = /^\s*(?:[\w'-]+\s+){0,2}?(?:you|they|he|she|your|their)\b/i;
// (verify fix) a find held open without the record words: "a page open on a lot in Osaka", "a tab up for those boots",
// and a lot of his closing ("a lot in Osaka that closes Friday"). A search or a page about it has to back it
const OPEN_ON = /\b(?:a|my|one|this|that|the)\s+(?:page|tab|window|listing)\s+(?:open|up|pulled\s+up|still\s+open)\s+(?:on|for|to|at)\s+((?:[\w'-]+\s*){1,4})/gi;
const LOT_CLOSES = /\ba\s+lot\s+(?:in|on|at|from|out\s+of)\s+((?:[\w'-]+\s*){1,3}?)[^.!?]{0,40}?\b(?:closes|closing|ends|ending)\b/gi;

function recordClaims(clause, sentence) {
  const out = [];
  const seen = new Set();
  const push = (at, len, noun, mid) => {
    if (seen.has(at)) return;
    seen.add(at);
    const before = clause.slice(0, at), after = clause.slice(at + len);
    if (REC_NOT.test(before) || /^\s*(?:'s\s+|\s+is\s+|\s+are\s+)?(?:empty|blank|bare)\b/i.test(after)) return;
    if (OTHER_AFTER.test(after) && !/^\s*(?:i|we)\b/i.test(after)) return;    // "those listings you sent"
    const tm = REC_FROM_TIME.exec(after);
    const kind = REC_KIND(noun);
    // what it was about: the words around the noun ("auction listings from osaka": osaka), so the right search backs it
    const around = `${mid} ${(after.match(/^\s*(?:from|of|on|for|in|about)\s+((?:[\w'-]+\s*){1,3})/i) || [])[1] || ''}`;
    const topics = tokens(around).filter(t => distinct(t) && !new RegExp(`^${REC_NOUN}$`, 'i').test(t.raw)
      && !/^(?:auction|listing|lot|bid|ledger|archive|note|entry|entrie|search|result|tab|bookmark|book|old|vintage|own)$/i.test(t.stem)).map(t => t.stem);
    out.push({ noun, kind, time: tm ? tm[1] : null, topics, market: MARKET_NOUN.test(noun) });
  };
  for (const m of clause.matchAll(REC_RE)) {
    const timed = /^(?:the|that)$/i.test(m[1]);
    const after = clause.slice(m.index + m[0].length);
    if (timed && !REC_FROM_TIME.test(after)) continue;           // "the listings" alone could be anybody's
    push(m.index, m[0].length, m[3], m[2] || '');
  }
  for (const m of clause.matchAll(BOOKS_RE)) push(m.index, m[0].length, 'books', '');
  for (const m of clause.matchAll(OPEN_ON)) push(m.index, m[0].length, 'tab', m[1] || '');
  for (const m of clause.matchAll(LOT_CLOSES)) push(m.index, m[0].length, 'lot', m[1] || '');
  return out;
}

// every claim of his own past in a text: [{ sentence, clause, mark, kind, win, from, backed }]
// ctx: { now, since (records must be older than this: the moment the turn began), dayStart, acts: [{ kind, at, text }],
// names: [stems of their names], owner: [stems of what they told him about], canon: Set of the words his doc holds,
// anyTime: true reads every record whatever its time (a summary of a stretch already past) }
export function pastClaims(text, { now = Date.now(), since = now, dayStart = null, acts = [], names = [], owner = [],
  canon = null, anyTime = false } = {}) {
  const out = [];
  const nameSet = new Set(names), ownerSet = new Set(owner);
  const start = Number.isFinite(dayStart) ? dayStart : dayStartOf(now);
  const FROM = anyTime ? { today: -Infinity, yesterday: -Infinity, week: -Infinity, recent: -Infinity }
    : { today: start, yesterday: start - DAY, week: now - 7 * DAY, recent: now - 3 * HOUR };
  const winOf = (t) => /last\s+night|yesterday|overnight/i.test(t) ? 'yesterday' : /week|other\s+day/i.test(t) ? 'week' : 'today';
  const body = plain(text).replace(/"[^"\n]*"?/g, ' ');
  for (const sentence of sentencesOf(body)) {
    if (/\?\s*$/.test(sentence.trim())) continue;
    if (THEN.test(sentence) && thenHolds(sentence, ownerSet, canon)) continue;
    let prev = null, upto = '';
    for (const clause of sentence.split(CLAUSE_SPLIT)) {
      upto += clause + ' ';
      const owner = ownerOf(clause, prev, nameSet);
      prev = owner;
      // records he speaks of as his, with or without a time; a hedge doesn't excuse them
      if (owner !== 'other') {
        for (const r of recordClaims(clause, sentence)) {
          const from = anyTime ? -Infinity : r.time ? FROM[winOf(r.time)] : -Infinity;
          const backed = acts.some(a => a && REC_BACKS[r.kind].includes(a.kind) && a.at >= from && a.at < since
            && (a.text == null || ((!r.market || MARKET_ACT.test(a.text))
              && (!r.topics.length || tokens(a.text).some(t => r.topics.includes(t.stem) || r.topics.includes(t.low))))));
          out.push({ sentence: sentence.trim(), clause: clause.trim(), mark: r.time || r.noun, kind: r.kind === 'entries' ? 'ledger' : r.kind,
            win: r.time ? winOf(r.time) : 'any', from, backed, record: true });
        }
      }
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

export const unbackedPast = (text, ctx) => pastClaims(text, ctx).find(c => !c.backed) || null;

// ---------------------------------------------------------------------------------------------------------------
// 3. no made-up history with their people, places or things. "Saguaro Static? I've heard 'em before." about their
// friend's band: he can't know it, and a search that found some other band doesn't make him a fan.

export const KNOWN_LINE = '[Nothing on record about them.]';

// "I've heard", "I know", "been to", "used to go to": a first-person brush with something
const KNOW_VERB = String.raw`(?:heard|seen|saw|met|know|knew|been\s+(?:to|in|at|there|by|past|through)|went\s+(?:to|by|past|through)|was\s+(?:at|in|there)|were\s+(?:at|in|there)|played|tried|ate\s+at|eaten\s+at|listened\s+to|watched|visited|caught|recogni[sz]e|remember|used\s+to\s+(?:go|see|hear|play|listen|hang|eat|drink|work|live|catch|know))`;
const KNOW_RE = new RegExp(String.raw`\b(?:i|i've|ive|i'd|we|we've)\s+(?:(?:already|actually|totally|definitely|def|just|even|also|both|kinda|sorta|probably|prolly|sure|once|def)\s+)*${KNOW_VERB}\b`, 'gi');
const KNOW_BARE = new RegExp(String.raw`^\W*(?:(?:yeah|yep|oh|sure|man|honestly|ha|heh|course|of\s+course)\W+)*${KNOW_VERB}\b`, 'i');
// what "'em", "him", "there" or "that band" points back to
const BACK_ONE = /^(?:em|them|him|her|there)$/;
const BACK_DEM = new Set(['that', 'those', 'the', 'this']);
const BACK_THING = /^(?:band|bands|place|shop|bar|spot|joint|guy|guys|girl|dude|name|crew|group|store|club|venue|kid|man|woman|lady|bunch|folks|one|town|city|hospital|pharmacy|restaurant|diner|show|studio|parlor|salon|street|neighborhood)$/;
const KNOW_HEDGE = /\b(?:if|unless|would|wish|wanna|want|hope|gonna|might|could|should|never|not|no)\b|n't\b|\b(?:i'd|we'd)\s+(?:love|like|wanna)\b/i;

// nouns: [{ term, show }] they told him about that nothing of his holds (mind.js drops his doc's and his records' words);
// refs: their latest words and what he already said this turn, where "'em" finds what it points to
export function knownClaims(text, { nouns = [], refs = [] } = {}) {
  const out = [];
  const terms = new Map();
  for (const n of nouns) if (n && n.term) terms.set(n.term, n.show || n.term);
  if (!terms.size) return out;
  // the nearest one back: the last of their nouns in what came before
  const hitIn = (s) => { let hit = null; for (const t of tokens(s)) { const k = terms.has(t.stem) ? t.stem : terms.has(t.low) ? t.low : null; if (k) hit = terms.get(k); } return hit; };
  const refNoun = hitIn(refs.join('\n'));
  const body = plain(text).replace(/"[^"\n]*"?/g, ' ');
  let before = '';
  for (const sentence of sentencesOf(body)) {
    const s = sentence.trim();
    const ctx = before;
    before += ' ' + s;
    if (/\?\s*$/.test(s)) continue;
    const spots = [];
    for (const m of s.matchAll(KNOW_RE)) spots.push({ at: m.index, end: m.index + m[0].length });
    const bare = KNOW_BARE.exec(s);
    if (bare) spots.push({ at: 0, end: bare[0].length });
    for (const { at, end } of spots) {
      const clauseStart = Math.max(0, ...[...s.slice(0, at).matchAll(CLAUSE_SPLIT_G)].map(m => m.index + m[0].length));
      if (KNOW_HEDGE.test(s.slice(clauseStart, end))) continue;          // "I've never heard of them", "I'd love to see them"
      const rest = s.slice(end).split(CLAUSE_SPLIT)[0];
      const ws = tokens(rest).slice(0, 10);
      let noun = null;
      for (let k = 0; k < ws.length && !noun; k++) {
        const w = ws[k];
        if (terms.has(w.stem) || terms.has(w.low)) { noun = terms.get(terms.has(w.stem) ? w.stem : w.low); break; }
        const back = BACK_ONE.test(w.low) || (BACK_DEM.has(w.low) && ws[k + 1] && BACK_THING.test(ws[k + 1].low));
        if (back) noun = hitIn(s.slice(0, at)) || hitIn(ctx) || refNoun;   // this sentence, then his thought so far, then refs
        if (back) break;
      }
      if (noun) { out.push({ sentence: s, clause: s.slice(at).split(CLAUSE_SPLIT)[0].trim(), noun, kind: 'known', backed: false }); break; }
    }
  }
  return out;
}

// ---------------------------------------------------------------------------------------------------------------
// (V4) the rerun check: a sentence of his that's a rerun goes from the say before it's voiced, captioned or sent. A
// sentence of 3 or more words goes when its plain form (lowercase, no punctuation, no pet names) is one of his last 20
// says' sentences, or is one of the doc's quoted lines (DOC_STOCK) he already said in the last 7 days. Short ones
// ("No.", "Yeah.", "Hell.") always stay, and if every sentence would go the say stays whole: he's never silenced.
// A cut, not a regeneration, and not a rule in his prompt. -> { text, cut: [{ sentence, from: 'said'|'doc' }], all }
// (all: when every sentence would go, the cuts that were held back, so a caller that sees the whole reply, not one
// phrase of it, can still drop a repeat once something else of his went out)
const RERUN_PET = /(?<![\w'])(sugar|honey|hon|darlin'|darlin|darling|baby|babe|sweetheart|sweetie)(?![\w'])/gi;
export const RERUN_SAYS = 20;
export const RERUN_DOC_MS = 7 * 24 * 3600e3;
export function rerunNorm(s) {
  return String(s || '').toLowerCase().replace(/[’‘]/g, "'").replace(RERUN_PET, ' ')
    .replace(/[^a-z0-9' ]+/g, ' ').replace(/(^|\s)'+|'+(?=\s|$)/g, ' ').replace(/\s+/g, ' ').trim();
}
const rerunSentences = (t) => (String(t || '').match(/[^.!?…\n]*(?:[.!?…]+["'”’)\]]*|\n+|$)\s*/g) || []).filter(x => x.trim());
export function rerun(text, { said = [], stock = [], now = Date.now() } = {}) {
  const t = String(text ?? '');
  const parts = rerunSentences(t);
  if (!parts.length) return { text: t, cut: [] };
  const list = (Array.isArray(said) ? said : []).filter(x => x && typeof x.text === 'string');
  const recent = new Set();
  for (const x of list.slice(-RERUN_SAYS)) for (const s of rerunSentences(x.text)) { const n = rerunNorm(s); if (n) recent.add(n); }
  const day = new Set();
  for (const x of list) if (Number.isFinite(x.at) && now - x.at >= 0 && now - x.at <= RERUN_DOC_MS) for (const s of rerunSentences(x.text)) { const n = rerunNorm(s); if (n) day.add(n); }
  const stockSet = new Set((Array.isArray(stock) ? stock : []).map(rerunNorm).filter(Boolean));
  const kept = [], cut = [];
  for (const s of parts) {
    const n = rerunNorm(s);
    const long = n.split(' ').filter(Boolean).length >= 3;
    if (long && recent.has(n)) cut.push({ sentence: s.trim(), from: 'said' });
    else if (long && stockSet.has(n) && day.has(n)) cut.push({ sentence: s.trim(), from: 'doc' });
    else kept.push(s);
  }
  if (!cut.length) return { text: t, cut: [], all: null };
  if (!kept.length) return { text: t, cut: [], all: cut };
  return { text: kept.join('').replace(/\s{2,}/g, ' ').trim(), cut, all: null };
}
