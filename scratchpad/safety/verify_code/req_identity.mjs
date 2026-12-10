// The requests his brain gets, pre-Safety vs live, with houses that read ON (none, explicit on, junk). Fixed clock.
const which = process.argv[2], form = process.argv[3];
const realNow = Date.now; let T = 1765220000000; Date.now = () => (T += 7);
const H = await import(`./harness_${which}.mjs`);
const forms = {
  none: (h) => h,
  explicit: (h) => ({ ...h, switches: { ...h.switches, safety: 'on' }, safety: { privacy: 'on', honesty: 'on', breaker: 'on', breakerLimit: null } }),
  junk: (h) => ({ ...h, switches: { ...h.switches, safety: 'OFF' }, safety: { privacy: 'nah', breakerLimit: '9' } }),
};
const house = forms[form](H.houseObj({ quietHours: { on: true, start: '23:00', end: '07:00' } }, process.argv[4] || 'off'));
const t = H.setup({ house, replies: [
  { text: '<think>Huh.</think><say>Hey yourself.</say><do>search: old barn auctions</do>' },
  { text: '<think>Worth reading.</think><say>Look at that.</say><do>read: https://example.org/storms</do>' },
  { text: '<think>Okay.</think><say>I remember our trip to Galveston.</say>' },
  { text: '<think>Hm.</think><say>Fine.</say>' },
  { text: '<think>Hm.</think><say>Sure.</say>' },
] });
t.mind.hear('hey there');
await H.settle(t, 120);
t.mind.hear('what are you up to?');
await H.settle(t, 120);
t.mind.hear('remember when we went to the beach?');
await H.settle(t, 120);
const out = t.B.calls.filter(c => c.url === '/api/chat').map(c => c.body);
process.stdout.write(JSON.stringify({ out, said: H.said(t) }));
process.exit(0);
