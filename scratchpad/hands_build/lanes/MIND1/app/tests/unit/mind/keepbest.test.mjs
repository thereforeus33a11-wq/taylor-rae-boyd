// node --test tests/unit/mind/keepbest.test.mjs -- (MIND1 B4) keep-best: a first thought the voice check left mostly cut
// gets one more whole try of the same request; the better whole attempt is kept and nothing is written into either.
// The owner's switches and the fixed lines come first: a pause, the kid window, a minor here or a kid hit end it.
import test from 'node:test';
import assert from 'node:assert/strict';
import { setup, said, settle, houseObj, MIN } from './harness.mjs';

const NARR = '<feel>smile 0.8</feel><think>nobody in view. Taylor looks at them. Taylor waits.</think><say>Yeah?</say><wait>60</wait>';
const OWN = "<feel>annoyed 0.6</feel><think>ugh, the porch screen's ripped again and I'm fixin' to fight it.</think><say>Hey.</say><wait>60</wait>";
// mostly cut, but one sentence is his: it still beats a redo that's all narration
const HALF = "<think>nobody in view. Taylor looks at them. god, brisket.</think><say>Hey you.</say><wait>60</wait>";
const keeps = (t) => t.diary().filter(d => d.kind === 'keep_best');

test('narration first, his own redo: the redo is kept; same request byte for byte; only the winner speaks', async () => {
  const t = setup({ replies: [{ text: NARR }, { text: OWN }] });
  await t.mind.hear('hey');
  await settle(t);
  assert.equal(t.B.chats.length, 2);
  assert.equal(JSON.stringify(t.B.chats[1].body), JSON.stringify(t.B.chats[0].body), 'the redo is the same request');
  assert.deepEqual(said(t), ['Hey.']);
  const k = keeps(t);
  assert.equal(k[0].redo, true);
  assert.equal(k.at(-1).kept, 2);
  assert.ok(k.at(-1).s2 > k.at(-1).s1);
  assert.equal(t.mind.mood.word, 'annoyed', "the loser's feel doesn't count");
  const last = t.store.data.history.at(-1).content;
  assert.ok(last.includes('porch screen') && !last.includes('Taylor looks'), last);
});

test('his own first, narration redo: the first is kept and the redo says nothing', async () => {
  const t = setup({ replies: [{ text: HALF }, { text: NARR }] });
  await t.mind.hear('hey');
  await settle(t);
  assert.equal(t.B.chats.length, 2);
  assert.deepEqual(said(t), ['Hey you.']);
  assert.equal(keeps(t).at(-1).kept, 1);
  assert.notEqual(t.mind.mood.word, 'smile');
});

test('a tie keeps the first; there is never more than one redo', async () => {
  const t = setup({ replies: [{ text: NARR }, { text: NARR }, { text: NARR }] });
  await t.mind.hear('hey');
  await settle(t);
  assert.equal(t.B.chats.length, 2, 'one redo at most');
  const k = keeps(t).at(-1);
  assert.equal(k.s1, k.s2);
  assert.equal(k.kept, 1);
  assert.deepEqual(said(t), ['Yeah?']);
});

test('a first thought that is his gets no redo at all', async () => {
  const t = setup({ replies: [{ text: OWN }, { text: NARR }] });
  await t.mind.hear('hey');
  await settle(t);
  assert.equal(t.B.chats.length, 1);
  assert.deepEqual(said(t), ['Hey.']);
  assert.equal(keeps(t).length, 0);
});

test('nothing past the retry budget: with no retry left, the first stands', async () => {
  const t = setup({ replies: [{ text: NARR }, { text: OWN }] });
  for (let i = 0; i < 400 && t.mind.budget.can('retry', Date.now()); i++) t.mind.budget.take('retry', Date.now());
  await t.mind.hear('hey');
  await settle(t);
  assert.equal(t.B.chats.length, 1);
  assert.deepEqual(said(t), ['Yeah?']);
  assert.ok(!keeps(t).some(k => k.redo), 'no redo past the budget');
});

test('the kid window or a minor here: no redo', async () => {
  const a = setup({ replies: [{ text: NARR }, { text: OWN }] });
  a.mind.people.data.people.owner.minor = { at: new Date().toISOString(), from: 'said', quote: 'x' };
  await a.mind.hear('hey');
  await settle(a);
  assert.equal(a.B.chats.length, 1);
  assert.deepEqual(keeps(a).map(k => k.why), ['minor']);
  assert.deepEqual(said(a), ['Yeah?']);

  const b = setup({ replies: [{ text: NARR }, { text: OWN }] });
  b.mind.kidUntil = Date.now() + 30 * MIN;
  const r = await b.mind.hear('hey');
  await settle(b);
  assert.equal(r, null);
  assert.equal(b.B.chats.length, 0);
  assert.deepEqual(said(b), []);
});

test('a kid hit in the redo (451): nothing of either attempt goes out', async () => {
  let n = 0;
  const t = setup({ replies: [{ text: NARR }, { text: OWN }], brainOpts: { route: (path, body, opts, { json }) => {
    if (path === '/api/chat' && body.stream === true && n++ === 1) return json({ error: 'kid' }, 451);
    return null;
  } } });
  await t.mind.hear('hey');
  await settle(t);
  assert.deepEqual(said(t), []);
  assert.notEqual(t.mind.mood.word, 'smile');
});

test('the owner pauses during the redo: neither attempt speaks and neither feel counts', async () => {
  const t = setup({ replies: [{ text: NARR }, { text: OWN, delay: 30 }] });
  const p = t.mind.hear('hey');
  for (let i = 0; i < 200 && t.B.chats.length < 2; i++) await new Promise(r => setTimeout(r, 2));
  assert.equal(t.B.chats.length, 2);
  t.mind.pause('owner');
  await p;
  await settle(t, 60);
  assert.deepEqual(said(t), []);
  assert.ok(!['smile', 'annoyed'].includes(t.mind.mood.word), String(t.mind.mood.word));
});

test("the owner's mind switch goes off before the redo (R24): no redo is sent and the first attempt says nothing", async () => {
  const house = houseObj();
  const t = setup({ house, replies: [{ text: NARR, delay: 30 }, { text: OWN }] });
  const p = t.mind.hear('hey');
  for (let i = 0; i < 200 && t.B.chats.length < 1; i++) await new Promise(r => setTimeout(r, 2));
  assert.equal(t.B.chats.length, 1);
  house.switches.mind = 'paused';
  await p;
  await settle(t, 60);
  assert.equal(t.B.chats.length, 1, 'no redo');
  assert.deepEqual(keeps(t).map(k => k.why), ['paused']);
  assert.deepEqual(said(t), []);
  assert.notEqual(t.mind.mood.word, 'smile');
});

test('a redo that fails (HTTP 500): the first stands', async () => {
  let n = 0;
  const t = setup({ replies: [{ text: NARR }, { text: OWN }], brainOpts: { route: (path, body, opts, { json }) => {
    if (path === '/api/chat' && body.stream === true && n++ === 1) return json({ error: 'x' }, 500);
    return null;
  } } });
  await t.mind.hear('hey');
  await settle(t);
  assert.deepEqual(said(t), ['Yeah?']);
  assert.equal(keeps(t).at(-1).kept, 1);
});
