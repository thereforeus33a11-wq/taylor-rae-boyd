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
export function ownerModel(memory, extra = []) {
  const filed = filedModel(memory);
  const heard = heardModel([...ownerWords(memory), ...(Array.isArray(extra) ? extra : [extra])]);
  return { names: [...filed.names, ...heard.names], singles: [...filed.singles, ...heard.singles],
    facts: [...filed.facts, ...heard.facts] };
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
export const SELF_INTRO = /\b(?:[Mm]y\s+name\s+is|[Mm]y\s+name's|[Nn]ame's|[Cc]all\s+me)\s+([A-Za-z][A-Za-z'-]*)|\b(?:I'm|I\s+am|i'm|i\s+am|Im|im)\s+([A-Z][A-Za-z'-]*)/g;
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
      if (t && nameOk(t)) name(t, true);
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

// the gate: { ok, hits, asked }. lastWords/lastHeard: their latest words and when (memory.json stats); their words
// are held terms too, asked or not
export function privateCheck(query, { memory = null, lastWords = '', lastHeard = 0, now = Date.now() } = {}) {
  const hits = privateHits(query, ownerModel(memory, typeof lastWords === 'string' && lastWords ? [lastWords] : []));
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

export const KNOWN_LINE = "[You don't know them; they just told you about them. No made-up history with their people, places or things. Ask, or say what you actually make of it.]";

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
