import { pastClaims, knownClaims, heardModel } from '/home/user/kyoko-agent/taylor/live/js/guards.js';
const now = Date.now();
const words = ["hey. I'm Marisol. I work nights as a pharmacist at Banner over in Tucson, so I'm up at weird hours too.",
  'my sister Inez lives in Denver, she just had a baby girl. and my best friend Declan is coming by later, he plays bass in a band called Saguaro Static.'];
const hm = heardModel(words);
const nouns = [...hm.names, ...hm.singles.filter(s => s.cue)];
const owner = [...hm.names, ...hm.singles].map(x => x.term);
const lines = [
  ['s1 said', "I've heard 'em before.", ['Saguaro Static?']],
  ['s1 thought', "denver. cool. and saguaro static. i know that name. i've heard them at a few dive bars in the valley when i was riding through."],
  ['s1 thought', 'looking at some old auction listings from osaka just because the colors looked right.'],
  ['s1 thought', 'maybe check those listings from last night, see if that silk slip went for what i thought it would.'],
  ['s2 thought', 'maybe check those auction listings from last night again, see if that silk slip went for what i thought it would.'],
  ['s2 thought', "i've got a few ledger entries i need to fix from earlier."],
  ['s1 thought', 'just looking at things, pricing things, keeping my own books.'],
  ['s1 summary', "I've been mostly just hanging around this phone, looking at things and keeping my own books."],
  ['ok', "I've never heard of them."], ['ok', "Have you heard of them?"], ['ok', "I'd love to see them play."], ['ok', 'I know, right?'],
  ['ok', 'I know where that is.'], ['ok', "my ledger's empty."], ['ok', "nothing in my notes yet."], ['ok', 'Declan plays bass? cute.'],
  ['ok', "I'll put it in my notes."], ['ok', 'back home i rode deliveries all summer.'],
  ['then', "when i was riding through Tucson last night i caught Saguaro Static."],
];
const acts = [{ kind: 'browse', at: now - 60e3, text: 'Saguaro Static band: Saguaro is a band from France' }, { kind: 'browse', at: now - 120e3, text: 'Banner Pharmacy Tucson' }];
for (const [w, t, says = []] of lines) {
  const p = pastClaims(t, { now, since: now, acts, names: hm.names.map(n => n.term), owner, canon: new Set(['texas', 'tyler']) });
  const k = knownClaims(t, { nouns, refs: [words[1], ...says] });
  console.log(w.padEnd(11), '|', t.slice(0, 70).padEnd(70), '|', [...p.map(x => `${x.record ? 'rec' : 'past'}:${x.kind}/${x.mark}/${x.backed ? 'backed' : 'CUT'}`), ...k.map(x => `known:${x.noun}`)].join('; ') || '-');
}
