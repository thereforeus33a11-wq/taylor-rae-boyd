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
  pastClaims, unbackedPast, PAST_LINE, dayStartOf, PAST_BACKS,
} from '../../../js/guards.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const F = JSON.parse(fs.readFileSync(path.join(here, 'fixtures', 'privacy.json'), 'utf8'));
const MIN = 60e3, HOUR = 3.6e6;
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
