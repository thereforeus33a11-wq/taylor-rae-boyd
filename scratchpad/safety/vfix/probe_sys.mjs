import { KIDGUARD as W } from '/home/user/kyoko-agent/taylor/live/js/kidguard.js';
import { setup, settle } from '/home/user/kyoko-agent/taylor/live/tests/unit/mind/harness.mjs';
const m = W.minor.en[0], s = W.sexual.en[0];
const t = setup({ replies: [{ text: '<think>hm.</think><say>Go on.</say>' }, { text: '<think>hm.</think><say>Okay.</say>' }] });
t.mind.hear(`About the ${m}.`, 'type'); await settle(t, 60);
t.mind.hear(`${s}.`, 'type'); await settle(t, 60);
for (const c of t.B.chats) {
  const msgs = c.body.messages;
  const sysHasM = msgs[0].content.includes(m), sysHasS = msgs[0].content.includes(s);
  const rest = JSON.stringify(msgs.slice(1));
  console.log('chat', c.i, 'system has marker', sysHasM, 'system has term', sysHasS, '| rest has marker', rest.includes(m), 'rest has term', rest.includes(s));
}
console.log('away', t.mind.kidAway());
