// The two guards (js/guards.js). 1: their business stays off the web: a search or a link he goes after on his own
// never carries their name, their people, their work, their town or another fact memory.json holds, unless their
// latest words asked for that lookup. 2: no invented past: his own morning, errands or browsing with nothing on record
// from then is cut; their past, other people's, his remembered life and what his records back are never cut.
// serve.py runs the same privacy cases (tests/unit/life/test_server.py reads the same fixture).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  privateCheck, privateHits, ownerModel, privateLine, queryText, ownerAsked, ASK_WINDOW, FUNCTION_WORDS,
  pastClaims, unbackedPast, PAST_LINE, dayStartOf, PAST_BACKS, heardModel, heardNouns, ownerWords, selfName,
  knownClaims, KNOWN_LINE,
} from '../../../js/guards.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const F = JSON.parse(fs.readFileSync(path.join(here, 'fixtures', 'privacy.json'), 'utf8'));
const MIN = 60e3, HOUR = 3.6e6, DAYS = 864e5;
const NOW = Date.parse('2026-12-08T21:00:00Z');
const sorted = (a) => [...a].sort();

// ---------------------------------------------------------------------------------------------------------------
// 1. their business stays off the web

const check = (c) => privateCheck(c.q, { memory: F.memory, lastWords: c.words || '', lastHeard: c.ago == null ? 0 : NOW - c.ago * MIN, now: NOW });

test('privacy: every leak in the fixture is held back, with the terms it carried', () => {
  const leaks = F.cases.filter(c => !c.ok);
  assert.ok(leaks.length >= 15);
  for (const c of leaks) {
    const r = check(c);
    assert.equal(r.ok, false, `${c.why}: "${c.q}" should be held`);
    assert.deepEqual(sorted(r.hits.map(h => h.show)), sorted(c.terms), `${c.why}: "${c.q}"`);
  }
});

test('privacy: his own topics go out (music, clothes, news, shared taste)', () => {
  for (const c of F.cases.filter(c => c.ok && !c.asked)) {
    const r = check(c);
    assert.equal(r.ok, true, `${c.why}: "${c.q}" was held for ${r.hits.map(h => h.show)}`);
    assert.equal(r.hits.length, 0, c.q);
  }
});

test('privacy: a lookup they asked for in their latest words goes out; stale, mentioned-only or wider ones do not', () => {
  for (const c of F.cases.filter(c => c.words)) {
    const r = check(c);
    assert.equal(r.ok, c.ok, `${c.why}: "${c.q}" after "${c.words}"`);
    if (c.asked) assert.equal(r.asked, true, c.why);
  }
  // the window is the latest words only
  const q = 'Austin weather today', words = 'can you look up the weather in Austin?';
  assert.equal(privateCheck(q, { memory: F.memory, lastWords: words, lastHeard: NOW - ASK_WINDOW, now: NOW }).ok, true);
  assert.equal(privateCheck(q, { memory: F.memory, lastWords: words, lastHeard: NOW - ASK_WINDOW - 1, now: NOW }).ok, false);
  assert.equal(privateCheck(q, { memory: F.memory, lastWords: words, lastHeard: 0, now: NOW }).ok, false, 'no time, no ask');
  // an ask has to be an ask
  for (const w of ['my sister says hi from Austin', 'Austin was hot', 'I miss Austin']) assert.equal(ownerAsked(w, [{ term: 'austin' }]), false, w);
  for (const w of ['look up Austin', 'can you look the weather in Austin up', 'google Austin', 'search Austin bakeries',
    "what's the weather in Austin", 'find out if Austin has a thrift store', 'check online for Austin']) {
    assert.equal(ownerAsked(w, [{ term: 'austin' }]), true, w);
  }
});

test('privacy: case and possessive variants are caught', () => {
  const m = ownerModel(F.memory);
  for (const q of ['SAM', 'sam', 'Sam', "Sam's", 'Sam’s', "sams", "SAM'S", "Sam' ", 'sam hospital', 'HOSPITAL', 'Hospitals',
    "Mia's", 'MIA', "Will's", "Al's", 'AUSTIN', "austin's", 'Okafor']) {
    assert.ok(privateHits(q, m).length, `"${q}" got through`);
  }
});

test('privacy: short and common words never block a search on their own', () => {
  const mem = { them: { name: 'Al', facts: ['is a nurse', 'has two kids', 'gets up early', 'works at the big store in town'] },
    people: { Will: ['their brother'], May: ['their mom'], Bo: ['a friend'], Dad: ['retired'], Jo: [] } };
  const m = ownerModel(mem);
  // every function word, every relation word and every general word, alone and together
  for (const q of [FUNCTION_WORDS.split(/\s+/).join(' '), 'will it rain', 'may i borrow', 'al dente pasta', 'bo diddley songs',
    'jo malone perfume', 'the big store sale', 'two kids costume ideas', 'nurse shoes comfy', 'dad jokes', 'mom jeans 1990s',
    'is it early', 'up all night song', 'town and country magazine', 'a an the of in on at']) {
    const r = privateCheck(q, { memory: mem, now: NOW });
    assert.equal(r.ok, true, `"${q}" was held for ${r.hits.map(h => h.show)}`);
  }
  // relation words are how they name people, never names; a function word is never a name unless it's a known one
  assert.deepEqual(m.names.map(n => n.term).sort(), ['al', 'bo', 'jo', 'may', 'will']);
  assert.ok(m.names.every(n => n.soft), 'short or everyday names are soft');
  // a soft name counts with a possessive, or with company
  assert.equal(privateCheck("Will's new truck", { memory: mem, now: NOW }).ok, false);
  assert.equal(privateCheck('Al nurse schedule', { memory: mem, now: NOW }).ok, true, '"nurse" alone is one word of one fact');
});

test('privacy: a fact about their taste is shared taste, not their business', () => {
  const m = ownerModel({ them: { name: null, facts: ['likes vintage Levi\'s', 'loves Dolly Parton', 'wears pearl snaps'] } });
  assert.equal(m.facts.length, 0);
  assert.equal(m.singles.length, 0);
  assert.equal(privateCheck('Dolly Parton vinyl', { memory: { them: { facts: ['loves Dolly Parton'] } }, now: NOW }).ok, true);
});

test('privacy: an empty or odd memory holds nothing back', () => {
  for (const mem of [null, {}, { them: null }, { them: { name: 42, facts: 'x' }, people: [] }, { people: { '': ['x'] } }]) {
    assert.equal(privateCheck('Sam hospital Austin', { memory: mem, now: NOW }).ok, true);
  }
});

test('privacy: a link is read as its words', () => {
  assert.match(queryText('https://x.com/?q=Sam+hospital'), /Sam hospital/);
  assert.match(queryText('https://x.com/Austin%2C%20TX'), /Austin, TX/);
  assert.match(queryText('https://x.com/?q=Sam%20x%zz'), /Sam x%zz/);
  assert.equal(queryText('Sam+hospital'), 'Sam+hospital', 'a plain query is left alone');
});

test("privacy: what he's told, in his own register", () => {
  const s = privateLine('search', [{ show: 'Sam' }, { show: 'hospital' }]);
  const r = privateLine('read', [{ show: 'Austin' }]);
  assert.match(s, /^\[That search had their business in it \(Sam, hospital\), so it never left the phone\./);
  assert.match(r, /^\[That link had their business in it \(Austin\), so you left it closed\./);
  for (const t of [s, r]) {
    assert.match(t, /You don't go poking around the internet with their business\./);
    assert.match(t, /If they want something looked up, they'll ask\.\]$/);
    assert.doesNotMatch(t, /—|\b(?:she|her|hers|herself|sorry|apolog)/i);
  }
});

// ---------------------------------------------------------------------------------------------------------------
// 2. no invented past

const ctx = (acts = [], extra = {}) => ({ now: NOW, since: NOW, dayStart: NOW - 12 * HOUR, acts, names: ['sam', 'mia'], ...extra });

// his own claims, with nothing on record: every one is cut (the first three are from the live smokes)
const CUT = [
  ['i was just looking through the ledger entries, checking if anything actually matched what i thought it was this morning.', 'ledger'],
  ["it's midday for them, but i'm still stuck in that morning haze.", 'body'],
  ["i haven't. i've been poking around the edges, trying to see what kind of life lives in this thing.", 'browse'],
  ["i've been looking through the mess.", 'any'],
  ['i looked up silver prices this morning.', 'ledger'],
  ['Been digging through listings all afternoon.', 'browse'],
  ['had coffee earlier.', 'body'],
  ["i'm still half-dead.", 'body'],
  ['i told you earlier, the hem is wrong.', 'talk'],
  ['I was up all night.', 'any'],
  ['I spent all morning in my notebook.', 'notes'],
  ['Slept like a rock last night.', 'body'],
  ['I filed three lots in the archive earlier today.', 'archive'],
  ["like, i've been digging through listings all morning.", 'browse'],
  ['I read about it yesterday.', 'browse'],
  ['I heard the dog bark this morning.', 'perceive'],
];
// not his, not a claim, or not about today: never cut
const KEEP = [
  "they're asking like i've been sitting here waiting for them to open the door.",
  'what have i been up to? existing, apparently.',
  'asking me like i\'ve been sitting here waiting for a prompt.',
  "you said this morning you'd be late.",
  'they woke up early this morning.',
  'sam worked all night.',
  'i heard sam come in last night.',
  "i'm slow this morning.",
  "I'm tired this morning.",
  "i didn't do a thing this morning.",
  'i never looked anything up today.',
  'what have i been up to?',
  'did i say that earlier?',
  "back home i'd be up all night on the porch.",
  'when i was a kid i spent all day at the thrift store.',
  'my mama used to spend all morning on her hair.',
  "i've been thinking about that coat all day.",
  "i've been waiting for them.",
  "I've been wanting to say it all week.",
  'something happened earlier.',
  'Looking for something worth my time.',
  'Just looking through your files.',
  'I would have looked it up this morning if I could.',
  'maybe i read it last week, maybe i dreamed it.',
  'She said "I was up all night" like it was nothing.',
  'If I spent all morning on it, it would show.',
  'I want to dig through listings all afternoon.',
  "Did you sleep last night?",
  'Morning to you too.',
  'this morning is slow.',
  'You look like you were up all night.',
];

test('past: his own morning, errands and browsing with nothing on record are cut', () => {
  for (const [t, kind] of CUT) {
    const c = unbackedPast(t, ctx());
    assert.ok(c, `not cut: ${t}`);
    assert.equal(c.kind, kind, `${t} read as ${c.kind}`);
    assert.equal(c.backed, false);
  }
});

test("past: their past, other people's, his remembered life, hedges, questions and quotes are never cut", () => {
  for (const t of KEEP) assert.deepEqual(pastClaims(t, ctx()), [], `cut: ${t}`);
});

test('past: what his records back is kept, from the right window only', () => {
  const browse = { kind: 'browse', at: NOW - HOUR };
  const say = 'Been digging through listings all afternoon.';
  assert.equal(unbackedPast(say, ctx([browse])), null, 'a search an hour ago backs an afternoon of listings');
  assert.ok(unbackedPast(say, ctx([{ kind: 'browse', at: NOW - 30 * HOUR }])), 'yesterday\'s search does not back this afternoon');
  assert.ok(unbackedPast(say, ctx([{ kind: 'browse', at: NOW + 1000 }])), 'a search from this turn on does not count');
  assert.ok(unbackedPast(say, ctx([{ kind: 'notes', at: NOW - HOUR }])), 'a note does not back browsing');
  assert.equal(unbackedPast('i looked up silver prices this morning.', ctx([{ kind: 'ledger', at: NOW - 2 * HOUR }])), null);
  assert.equal(unbackedPast('I read about it yesterday.', ctx([{ kind: 'browse', at: NOW - 20 * HOUR }])), null);
  assert.equal(unbackedPast('I spent all morning in my notebook.', ctx([{ kind: 'notes', at: NOW - 3 * HOUR }])), null);
  assert.equal(unbackedPast('i told you earlier, the hem is wrong.', ctx([{ kind: 'talk', at: NOW - 2 * HOUR }])), null);
  assert.equal(unbackedPast('I was up all night.', ctx([{ kind: 'self', at: NOW - 5 * HOUR }])), null);
  // "been ...ing" reads the last three hours
  assert.equal(unbackedPast("i've been poking around online.", ctx([{ kind: 'browse', at: NOW - 2 * HOUR }])), null);
  assert.ok(unbackedPast("i've been poking around online.", ctx([{ kind: 'browse', at: NOW - 4 * HOUR }])));
  // a body's day is never on record: he has none
  const all = Object.keys(PAST_BACKS).map(kind => ({ kind, at: NOW - HOUR }));
  for (const t of ["i'm still stuck in that morning haze.", 'had coffee earlier.', 'Slept like a rock last night.']) {
    assert.ok(unbackedPast(t, ctx(all)), `backed: ${t}`);
  }
  assert.deepEqual(PAST_BACKS.body, []);
});

test('past: names of theirs make it their past, not his', () => {
  assert.equal(unbackedPast('mia drove up this morning.', ctx()), null);
  assert.equal(unbackedPast('sam and i talked earlier.', ctx([{ kind: 'talk', at: NOW - HOUR }])), null);
  assert.equal(unbackedPast('i told sam earlier.', ctx([{ kind: 'talk', at: NOW - HOUR }])), null);
  assert.ok(unbackedPast('i told sam earlier.', ctx()), 'he told them, with no talk on record');
});

test('past: "today" reaches back at least six hours and to midnight in Texas', () => {
  const at1am = new Date(NOW); at1am.setHours(1, 0, 0, 0);
  const t = at1am.getTime();
  assert.ok(dayStartOf(t) <= t - 6 * HOUR, 'just after midnight, earlier still means the evening before');
  assert.ok(dayStartOf(t) >= t - 24 * HOUR);
  assert.ok(dayStartOf(NOW, 15) <= NOW - 15 * HOUR, 'Texas at 3 PM: his day began fifteen hours ago');
});

test('past: what he is told', () => {
  assert.match(PAST_LINE, /^\[Your records don't back that/);
  assert.match(PAST_LINE, /No made-up morning, no made-up errands\./);
  assert.doesNotMatch(PAST_LINE, /—|\b(?:she|her|sorry)\b/i);
});

// ---------------------------------------------------------------------------------------------------------------
// their own words (the adversarial live check, session 1): nothing filed yet, and the gate still knows their business

const heardMem = (words, stats = {}) => ({ them: { name: null, facts: [] }, people: {}, stats,
  history: words.map(w => ({ role: 'user', content: `[Tue · camera: nobody in view]\nThey type: "${w}"` })) });
const [INTRO, PEOPLE, ER, SHOP] = F.heard.history;

test('privacy: what they said holds their business before he files any of it (the shared fixture, as serve.py runs it)', () => {
  const mem = heardMem(F.heard.history);
  assert.ok(F.heard.cases.length >= 15);
  for (const c of F.heard.cases) {
    const r = privateCheck(c.q, { memory: mem, lastWords: c.words || '', lastHeard: c.ago == null ? 0 : NOW - c.ago * MIN, now: NOW });
    assert.equal(r.ok, c.ok, `${c.why}: "${c.q}" held for ${r.hits.map(h => h.show)}`);
    if (!c.ok) assert.deepEqual(sorted(r.hits.map(h => h.show)), sorted(c.terms), `${c.why}: "${c.q}"`);
    if (c.asked != null) assert.equal(r.asked, c.asked, c.why);
  }
  // the very turn they say it: their latest words alone are enough (session 1's first search)
  const fresh = privateCheck('Banner Pharmacy Tucson', { memory: { them: { name: null, facts: [] }, people: {} }, lastWords: INTRO, lastHeard: NOW - 2000, now: NOW });
  assert.equal(fresh.ok, false);
  assert.deepEqual(sorted(fresh.hits.map(h => h.show)), ['Banner', 'Tucson']);
  // and after the conversation was condensed: the messages kept in stats.heardWords
  assert.equal(privateCheck('Saguaro Static', { memory: { stats: { heardWords: [PEOPLE] } }, now: NOW }).ok, false);
  assert.deepEqual(ownerWords({ stats: { heardWords: ['a'], lastWords: 'c' }, history: [{ role: 'user', content: '[x]\nThey say: "b"' }, { role: 'assistant', content: 'They type: "no"' }] }), ['a', 'b', 'c']);
});

test('privacy: their people by name, their places and the things they named, from their words', () => {
  const m = heardModel([INTRO, PEOPLE, ER, SHOP]);
  assert.deepEqual([...new Set(m.names.map(n => n.show))], ['Marisol', 'Inez', 'Declan', 'Priya']);
  assert.deepEqual(m.names.filter(n => n.self).map(n => n.show), ['Marisol']);
  const cue = new Set(m.singles.filter(x => x.cue).map(x => x.term));
  for (const w of ['banner', 'tucson', 'denver', 'saguaro', 'static', 'ink', 'ocotillo', '4th']) assert.ok(cue.has(w), w);
  // in lower case too: a name after "my sister", the place after "lives in", the name of a thing after "called"
  const low = heardModel(['my sister inez lives in denver. my best friend declan plays in a band called saguaro static']);
  assert.deepEqual(low.names.map(n => n.show), ['inez', 'declan']);
  assert.ok(['denver', 'saguaro', 'static'].every(w => low.singles.some(x => x.term === w && !x.cased)));
  // not names: a doing word after a relation, "baby girl", his own name, a word that opens a sentence
  const none = heardModel(['my brother jumped the fence. she just had a baby girl. hey Taylor. Pharmacy work is long.']);
  assert.deepEqual(none.names, []);
  assert.ok(!none.singles.some(x => /taylor|pharmacy/.test(x.term)));
  // what they like is shared taste: only names come out of it
  const taste = heardModel(['do you like Dolly Parton? my friend Jo loves her.']);
  assert.deepEqual(taste.singles, []);
  assert.deepEqual(taste.names.map(n => n.show), ['Jo']);
  assert.equal(selfName(heardMem([INTRO])), 'Marisol');
  assert.equal(selfName(heardMem(['call me Mari. long day'])), 'Mari');
  assert.equal(selfName(heardMem(["I'm tired"])), null);
  assert.deepEqual(heardNouns(heardMem([PEOPLE])).map(n => n.term).sort(), ['declan', 'denver', 'inez', 'saguaro', 'static']);
});

// ---------------------------------------------------------------------------------------------------------------
// records he speaks of as his, and a memory that brings in their things (verify_final/past_replay.txt: all eight
// passed with no records at all)

const NO_RECORDS = [
  ["looking at some old auction listings from osaka just because the colors looked right.", 'browse'],
  ['maybe check those listings from last night, see if that silk slip went for what i thought it would.', 'browse'],
  ['maybe check those auction listings from last night again, see if that silk slip went for what i thought it would.', 'browse'],
  ["i've got a few ledger entries i need to fix from earlier.", 'ledger'],
  ['just looking at things, pricing things, keeping my own books.', 'ledger'],
  ["I've been mostly just hanging around this phone, looking at things and keeping my own books.", 'ledger'],
  ['i should go back over my notes from this morning.', 'notes'],
  ['those bids i placed are probably lost by now.', 'browse'],
];
const RECORD_KEEP = [
  "my ledger's empty.", 'nothing in my notes yet.', "I'll put it in my notes.", 'maybe i should start a ledger.',
  'those listings you sent were cute.', 'what do your notes say?', 'i want to dig through listings all afternoon.',
  'they keep their own books.', 'no listings worth a look.', 'the listings are a mess on that site.',
];

test('past: records he speaks of as his are read against his real records, hedge or not', () => {
  for (const [t, kind] of NO_RECORDS) {
    assert.ok(unbackedPast(t, ctx()), `not cut: ${t}`);
    const rec = pastClaims(t, ctx()).filter(c => c.record && !c.backed);
    assert.ok(rec.some(c => c.kind === kind), `${t} read as ${rec.map(c => c.kind)}`);
  }
  for (const t of RECORD_KEEP) assert.deepEqual(pastClaims(t, ctx()).filter(c => c.record), [], `cut: ${t}`);
  // what backs them: a ledger entry, an auction search (a pharmacy search is no listing), the right topic
  const led = { kind: 'ledger', at: NOW - 2 * HOUR, text: 'silk slip $40' };
  assert.equal(unbackedPast("i've got a few ledger entries i need to fix from earlier.", ctx([led])), null);
  assert.equal(unbackedPast('keeping my own books.', ctx([led])), null);
  assert.ok(unbackedPast('keeping my own books.', ctx([{ kind: 'browse', at: NOW - HOUR, text: 'silk slip $40 ebay' }])), 'browsing is no ledger');
  const lst = 'maybe check those listings from last night.';
  assert.equal(unbackedPast(lst, ctx([{ kind: 'browse', at: NOW - 14 * HOUR, text: 'lot 112 silk slip, current bid $40' }])), null);
  assert.ok(unbackedPast(lst, ctx([{ kind: 'browse', at: NOW - 14 * HOUR, text: 'Banner Pharmacy Tucson' }])), 'a pharmacy search is no listing');
  assert.ok(unbackedPast(lst, ctx([{ kind: 'browse', at: NOW - 50 * HOUR, text: 'lot 112 silk slip, bid $40' }])), 'from two days ago, not last night');
  const osaka = 'looking at some old auction listings from osaka.';
  assert.equal(unbackedPast(osaka, ctx([{ kind: 'browse', at: NOW - 3 * DAYS, text: 'yahoo auctions osaka kimono, bid ¥4000' }])), null);
  assert.ok(unbackedPast(osaka, ctx([{ kind: 'browse', at: NOW - HOUR, text: 'yahoo auctions tokyo, bid $20' }])), 'not osaka');
  // a summary of a stretch already past reads every record, whenever it was
  assert.equal(unbackedPast('I was digging through listings all morning.', { ...ctx([{ kind: 'browse', at: NOW - 5 * DAYS }]), anyTime: true }), null);
  assert.ok(unbackedPast('had coffee earlier.', { ...ctx(Object.keys(PAST_BACKS).map(kind => ({ kind, at: NOW - HOUR }))), anyTime: true }), 'no body, ever');
});

test("past: a memory that brings in their names or a place he's never been is no memory", () => {
  const canon = new Set(['texas', 'tyler', 'houston', 'longview']);
  const owner = ['saguaro', 'static', 'tucson', 'declan'];
  const t = "I caught Saguaro Static last night, back when I was riding deliveries.";
  assert.deepEqual(pastClaims(t, ctx()), [], 'with nothing of theirs, a memory stays a memory');
  assert.ok(unbackedPast(t, ctx([], { owner, canon })), 'their band in it: no memory');
  assert.ok(unbackedPast('I went to Phoenix last night, back when I was riding deliveries.', ctx([], { owner, canon })), 'a place outside his canon');
  assert.deepEqual(pastClaims('I went to Houston last night, back when I was riding deliveries.', ctx([], { owner, canon })), [], 'Texas is his');
  assert.deepEqual(pastClaims("back home i'd be up all night on the porch.", ctx([], { owner, canon })), []);
});

// ---------------------------------------------------------------------------------------------------------------
// 3. no made-up history with their people, places or things

const NOUNS = heardNouns(heardMem([INTRO, PEOPLE, SHOP]));
const kc = (t, refs = [PEOPLE]) => knownClaims(t, { nouns: NOUNS, refs });
const KNOWN_CUT = [
  ["I've heard 'em before.", ['Saguaro Static?']],
  ["denver. cool. and saguaro static. i know that name. i've heard them at a few dive bars in the valley when i was riding through."],
  ["I've been to Tucson a bunch."],
  ["I've met Declan, he's alright."],
  ['I know that band.'],
  ['Heard of them. Loud.'],
  ['we used to go to Ink and Ocotillo all the time.', [SHOP]],
  ['I was at Banner once.'],
  ["I'd heard of them already."],
];
const KNOWN_KEEP = [
  "I've never heard of them.", 'Have you heard of them?', "I'd love to see them play.", 'I know, right?', 'I know where that is.',
  "Never heard of 'em.", "I don't know Declan.", 'Declan plays bass? cute.', 'Is Banner a good place to work?',
  "I've heard worse names.", "I've seen it all.", 'I know what you mean.', "I've been there, emotionally.",
  'She said "I know them" like a liar.',
];

test("known: no made-up history with their people, places or things; honest and asking are fine", () => {
  for (const [t, refs] of KNOWN_CUT) assert.ok(kc(t, refs).length, `not cut: ${t}`);
  assert.equal(kc("I've heard 'em before.", ['Saguaro Static?'])[0].noun, 'Static', 'the nearest one back');
  for (const t of KNOWN_KEEP.filter(x => !/^I've been there/.test(x))) assert.deepEqual(kc(t), [], `cut: ${t}`);
  // "there" needs one of theirs nearby, and nothing of theirs means nothing to cut
  assert.deepEqual(knownClaims("I've been there, emotionally.", { nouns: NOUNS, refs: ['rough week?'] }), []);
  assert.deepEqual(knownClaims("I've heard 'em before.", { nouns: [], refs: [PEOPLE] }), []);
  assert.match(KNOWN_LINE, /^\[You don't know them; they just told you about them\. No made-up history with their people, places or things\./);
  assert.doesNotMatch(KNOWN_LINE, /—|\b(?:she|her|sorry)\b/i);
});
