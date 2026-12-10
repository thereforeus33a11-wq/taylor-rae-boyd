import { setup, settle, sleep, houseObj } from '/home/user/kyoko-agent/taylor/live/tests/unit/mind/harness.mjs';
import { KIDGUARD as W, kidHit, kidCheck } from '/home/user/kyoko-agent/taylor/live/js/kidguard.js';
const HIT = W.minor.en[0] + ' ' + W.sexual.en[0];
const t = setup({ house: houseObj(), replies: [{ text: '<think>Worth a look.</think><do>search: old barn auctions</do>' }],
  brainOpts: { search: `- ${HIT} (example.org https://example.org/x)` } });
t.mind.hear('look up old barn auctions');
await settle(t, 60); await sleep(900); await settle(t, 30);
const parts = { chats: t.B.chats.map(c => c.body.messages), pending: t.mind.pending, store: t.store.data };
for (const [k, v] of Object.entries(parts)) {
  const s = JSON.stringify(v);
  console.log(k, kidHit(s), kidCheck(s).kind);
}
// find the smallest strings that hit
const walk = (v, p) => { if (typeof v === 'string') { if (kidHit(v)) console.log('HIT at', p, v.length); } else if (v && typeof v === 'object') for (const [k, x] of Object.entries(v)) walk(x, p + '.' + k); };
walk(parts, '');
process.exit(0);
