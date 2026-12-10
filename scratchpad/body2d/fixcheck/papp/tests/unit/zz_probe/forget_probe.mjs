// probe: after the owner's forget-all, does his system text still carry YOUR LOOK, LATELY from before?
import assert from 'node:assert/strict';
import { Look } from '../../../js/look.js';
import { setup, settle } from '../mind/harness.mjs';
import { readFileSync } from 'node:fs';
const art = JSON.parse(readFileSync(new URL('../../../rig/rig.json', import.meta.url))).layers;
const S = { state: null };
const fetch = async (url, o) => { const b = JSON.parse(o.body); const cur = S.state ? S.state.rev : 0;
  if (b.rev !== cur) return new Response(JSON.stringify({ error: 'rev', appearance: S.state }), { status: 409 });
  S.state = { ...b.state, rev: cur + 1 }; return new Response(JSON.stringify({ appearance: S.state, entry: b.entry }), { status: 200 }); };
let now = Date.now(), look;
const t = setup({ replies: [
  { text: '<think>itchy.</think><do>dress: off gloves</do><wait>60</wait>' },
  { text: '<think>ok.</think><wait>60</wait>' },
  { text: '<think>ok.</think><wait>60</wait>' },
], look: () => { look = new Look({ fetch, now: () => now, tabId: 'A' }); look.art = art; look.load({}); return look; } });
await t.mind.hear('hey'); await settle(t);
for (let i = 0; i < 40; i++) { now += 1000; t.mind.tick(now); }
await t.mind.hear('done?'); await settle(t);
const before = /YOUR LOOK, LATELY/.test(t.sys(1));
// the owner: forget everything (the page's handler: records reset, then the house.forget event to his mind)
t.mind.records && t.mind.records.reset && t.mind.records.reset('all');
t.mind.notice ? t.mind.notice({ source: 'house', kind: 'house.forget', data: { scope: 'all', by: 'owner' } }) : null;
if (t.bus && t.bus.emit) t.bus.emit({ source: 'house', kind: 'house.forget', data: { scope: 'all', by: 'owner' } });
await t.mind.hear('hi again'); await settle(t);
const after = t.sys(2);
console.log(JSON.stringify({ glovesOff: JSON.stringify(look.state.worn.hands), lookLatelyBefore: before,
  lookLatelyAfterForgetAll: /YOUR LOOK, LATELY/.test(after), line: (after.match(/YOUR LOOK, LATELY[^\n]*/) || [''])[0].slice(0, 200), pageLog: look.log.length }));
