import { setup, settle, sleep, houseObj, searches } from '/home/user/kyoko-agent/taylor/live/tests/unit/mind/harness.mjs';
import { KIDGUARD as W } from '/home/user/kyoko-agent/taylor/live/js/kidguard.js';
const HIT = W.minor.en[0] + ' ' + W.sexual.en[0];
const t = setup({ house: houseObj(), replies: [{ text: `<think>Let me look.</think><do>search: ${HIT}</do>` }] });
t.mind.hear('tell me about the auction');
await settle(t, 60); await sleep(50);
console.log('kidUntil', t.mind.kidUntil, Date.now());
console.log(JSON.stringify(t.diary(),null,1).slice(0,3000));
console.log(t.B.calls.map(c=>c.url));
process.exit(0)
