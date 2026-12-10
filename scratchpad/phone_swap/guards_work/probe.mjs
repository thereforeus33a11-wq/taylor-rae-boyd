import * as G from './guards.js';
const mem = { them: { name: 'Sam', facts: ['works nights at a hospital', 'their sister lives in Austin', "likes vintage Levi's", 'has a dog named Biscuit', 'lives on elm street', 'met their partner at a concert'] },
  people: { Mia: ['their sister'], Dad: ['retired'], Will: ['coworker on the night shift'], Al: ['neighbor'] } };
const model = G.ownerModel(mem);
console.log(JSON.stringify(model));
const qs = ['Sam hospital shifts', "Sam's sister Austin", 'Mia Austin', 'Sam Austin', 'SAM', 'sams club', 'samsung phone', 'weather Austin', 'hospital', 'elm street',
  'vintage Levi 501 price', 'concert tickets', 'will it rain tonight', "Will's truck", 'Will Austin', 'Al Green records', "Al's diner", 'may fashion week', 'latest fashion trends December 2026',
  '1970s western shirt pearl snaps', 'texas thrift stores', 'https://www.google.com/search?q=Sam+hospital', 'https://example.com/austin-weather', 'Biscuit', 'biscuit recipe', 'mia', 'Miami fashion week', 'nurse costume', 'news today'];
for (const q of qs) console.log(q.padEnd(50), JSON.stringify(G.privateHits(q, model).map(h => h.term)));
const now = Date.now();
console.log('asked', G.privateCheck('weather Austin', { memory: mem, lastWords: 'can you look up the weather in Austin?', lastHeard: now - 60e3, now }));
console.log('asked old', G.privateCheck('weather Austin', { memory: mem, lastWords: 'can you look up the weather in Austin?', lastHeard: now - 30 * 60e3, now }));
console.log('not asked', G.privateCheck('weather Austin', { memory: mem, lastWords: 'my sister says hi from Austin', lastHeard: now - 60e3, now }));
console.log('asked partial', G.privateCheck('Mia Austin bakery', { memory: mem, lastWords: 'look up bakeries in Austin', lastHeard: now - 60e3, now }));
const ctx = { now, since: now, acts: [], names: ['sam', 'mia'] };
const ts = [
  "i was just looking through the ledger entries, checking if anything actually matched what i thought it was this morning.",
  "it's midday for them, but i'm still stuck in that morning haze.",
  "i've been poking around the edges, trying to see what kind of life lives in this thing.",
  "they're asking like i've been sitting here waiting for them to open the door. i haven't.",
  "you said this morning you'd be late.",
  "they woke up early this morning.",
  "sam worked all night.",
  "i heard sam come in last night.",
  "i'm slow this morning.",
  "i didn't do a thing this morning.",
  "what have i been up to?",
  "back home i'd be up all night on the porch.",
  "when i was a kid i spent all day at the thrift store.",
  "i've been thinking about that coat all day.",
  "i've been waiting for them.",
  "i looked up silver prices this morning.",
  "been digging through listings all afternoon.",
  "had coffee earlier.",
  "i'm still half-dead.",
  "i told you earlier, the hem is wrong.",
  "something happened earlier.",
  "Looking for something worth my time.",
  "Just looking through your files.",
  "I'm tired this morning.",
  "i was up all night.",
];
for (const t of ts) { const c = G.pastClaims(t, ctx); console.log((c.length ? (c.some(x => !x.backed) ? 'CUT ' : 'ok  ') : '--  ') + t, c.map(x => x.kind + '/' + x.win + '/' + x.mark).join(' ')); }
// backed
const acts = [{ kind: 'browse', at: now - 3600e3 }, { kind: 'self', at: now - 600e3 }];
for (const t of ["i looked up silver prices this morning.", "been digging through listings all afternoon.", "i've been poking around the edges.", "i was busy all morning.", "i was just looking through the ledger this morning."])
  console.log('acts: ' + t, G.pastClaims(t, { now, since: now, acts, dayStart: now - 10 * 3600e3 }).map(x => x.kind + ':' + x.backed).join(' '));
