import { setup, settle } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d/app/tests/unit/mind/harness.mjs';
import { Look } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d/app/js/look.js';
const t = setup({ replies: [{ text: '<think>x.</think><wait>60</wait>' }], look: () => { const l = new Look({ fetch: async () => new Response('{}') }); l.art = { items: { choker_plain: { parts: ['c'], reveals: ['n'] } }, parts: { c: { tiles: [[0,0,0,0,0]] }, nu: { tiles: [[0,0,0,0,0]] } }, under: { n: { parts: ['nu'], status: 'passed' } } }; l.load({}); return l; } });
await t.mind.hear('hey'); await settle(t);
const msgs = t.B.chats[0].body.messages;
console.log(msgs.length, msgs.map(m => m.role + ':' + m.content.length));
for (const [i, m] of msgs.entries()) { const k = m.content.indexOf('- dress:'); const o = m.content.indexOf('ON YOU'); console.log(i, k, o, k >= 0 ? m.content.slice(k, k + 200) : ''); }
const m0 = msgs[0].content; const j = m0.indexOf('- mirror'); console.log(m0.slice(j, j + 400));
let k = -1; const out = []; while ((k = m0.indexOf('ON YOU', k + 1)) >= 0) out.push(m0.slice(k - 2, k + 160)); console.log(out);
