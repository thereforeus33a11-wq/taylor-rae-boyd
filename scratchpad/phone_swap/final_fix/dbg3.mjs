import { knownClaims, heardNouns } from '/home/user/kyoko-agent/taylor/live/js/guards.js';
const PEOPLE = 'my sister Inez lives in Denver, she just had a baby girl. and my best friend Declan is coming by later, he plays bass in a band called Saguaro Static.';
const mem = { them: { name: null, facts: [] }, people: {}, history: [], stats: { lastWords: PEOPLE } };
const n = heardNouns(mem);
console.log(n.map(x => x.term).join(','));
console.log(JSON.stringify(knownClaims("I've heard 'em before.", { nouns: n, refs: [PEOPLE, 'Saguaro Static?'] })));
