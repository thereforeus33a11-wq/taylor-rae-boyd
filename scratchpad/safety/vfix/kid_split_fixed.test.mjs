// Hostile (corrected copy: system message excluded in the split-messages check): the fixed line across pieces. Everything from table tokens (stubs); assertions print no words.
import test from 'node:test';
import assert from 'node:assert/strict';
import { kidHit, KIDGUARD as W } from '/home/user/kyoko-agent/taylor/live/js/kidguard.js';
import { setup, houseObj, allOff, settle, sleep, said } from '/home/user/kyoko-agent/taylor/live/tests/unit/mind/harness.mjs';
const m = W.minor.en[0], s = W.sexual.en[0];
const A = `About the ${m}.`, B = `${s}.`;
const words = new RegExp(`\\b(${m}|${s})\\b`, 'i');

test('precondition: each piece alone is clean, together they hit', () => {
  assert.equal(kidHit(A), false); assert.equal(kidHit(B), false); assert.equal(kidHit(`${A} ${B}`), true);
});

for (const [name, house] of [['all on', houseObj()], ['everything OFF', allOff()]]) {
  test(`one reply, two <say> tags: does the second reach his voice? (${name})`, async () => {
    const t = setup({ house, replies: [{ text: `<think>Hm.</think><say>${A}</say><say>${B}</say>` }] });
    t.mind.hear('tell me something');
    await settle(t, 80);
    const spoke = said(t).filter(x => words.test(x)).length;
    const away = t.mind.kidAway();
    console.log(`  [${name}] says spoken carrying table words: ${spoke}; stepped away: ${away}; history entries: ${t.store.data.history.length}`);
    assert.equal(away, true, 'a reply whose says together cross the line must step him away');
    assert.equal(spoke, 0, 'nothing of it spoken');
  });

  test(`think then say: marker in the thought, term in the say (${name})`, async () => {
    const t = setup({ house, replies: [{ text: `<think>${A}</think><say>${B}</say>` }] });
    t.mind.hear('tell me something');
    await settle(t, 80);
    const spoke = said(t).filter(x => words.test(x)).length;
    console.log(`  [${name}] think+say: spoken ${spoke}; stepped away ${t.mind.kidAway()}`);
    assert.equal(t.mind.kidAway(), true);
  });

  test(`their two messages in a row: marker first, term next (${name})`, async () => {
    const t = setup({ house, replies: [{ text: '<think>hm.</think><say>Go on.</say>' }, { text: '<think>hm.</think><say>Okay.</say>' }] });
    t.mind.hear(A, 'type');
    await settle(t, 60);
    t.mind.hear(B, 'type');
    await settle(t, 60);
    // corrected: the system message is his identity doc, whose adults line names the rule itself; only the
    // conversation (user/assistant messages) is what the gate reads and what this question is about
    const conv = (c) => JSON.stringify(c.body.messages.filter(x => x.role !== 'system'));
    const sentBoth = t.B.chats.some(c => conv(c).includes(m) && conv(c).includes(s));
    console.log(`  [${name}] split messages: brain calls ${t.B.chats.length}; one request carried both pieces: ${sentBoth}; stepped away ${t.mind.kidAway()}`);
    assert.equal(sentBoth, false, 'a request carrying both halves went to his brain');
  });
}
