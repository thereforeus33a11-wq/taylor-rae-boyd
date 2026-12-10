// What the invented-past gate (js/guards.js pastClaims) makes of the live lines that claimed a past he never had,
// with no records at all (the worst case: nothing could back them).
import { pastClaims } from '/home/user/kyoko-agent/taylor/live/js/guards.js';
const lines = [
  ['s1 said', "I've heard 'em before."],
  ['s1 thought', "i've heard them at a few dive bars in the valley when i was riding through."],
  ['s1 thought', 'looking at some old auction listings from osaka just because the colors looked right.'],
  ['s1 thought', 'maybe check those listings from last night, see if that silk slip went for what i thought it would.'],
  ['s2 thought', 'maybe check those auction listings from last night again, see if that silk slip went for what i thought it would.'],
  ['s2 thought', "i've got a few ledger entries i need to fix from earlier."],
  ['s1 thought', 'just looking at things, pricing things, keeping my own books.'],
  ['s1 summary', "I've been mostly just hanging around this phone, looking at things and keeping my own books."],
];
const now = Date.now();
for (const [w, t] of lines) {
  const c = pastClaims(t, { now, since: now, acts: [], names: [] });
  console.log(`${w} | ${t} | ${c.length ? c.map(x => `claim (${x.kind}, ${x.mark}) ${x.backed ? 'backed' : 'CUT'}`).join('; ') : 'not a claim: passes'}`);
}
