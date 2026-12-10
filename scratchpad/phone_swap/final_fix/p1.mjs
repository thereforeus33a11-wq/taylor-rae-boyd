import { pastClaims } from '/home/user/kyoko-agent/taylor/live/js/guards.js';
const NOW = Date.now(), HOUR=3.6e6;
const ctx = { now: NOW, since: NOW, dayStart: NOW - 12*HOUR, acts: [], names: [], owner:['saguaro','static'], canon:new Set(['texas','houston']) };
for (const t of ['I drove through Phoenix last night.', 'I was out in Phoenix last night, back when I was riding deliveries.', 'I went to Phoenix last night, back when I was riding deliveries.', "I've been hanging around this phone, keeping my own books."])
  console.log(t, JSON.stringify(pastClaims(t, ctx).map(c => [c.kind, c.mark, c.backed, c.record])));
