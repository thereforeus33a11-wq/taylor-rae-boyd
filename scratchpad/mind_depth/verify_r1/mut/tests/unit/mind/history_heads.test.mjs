// node --test tests/unit/mind/history_heads.test.mjs -- (MIND1 B3) old turn heads leave history: what earlier turns
// carry is the clock alone; the camera words and IN YOU are on the newest turn only.
import test from 'node:test';
import assert from 'node:assert/strict';
import { setup, settle } from './harness.mjs';

test('after three turns no earlier user turn carries camera: or IN YOU; the newest carries the camera', async () => {
  const t = setup({ replies: [
    { text: '<think>porch is cold.</think><say>Hey.</say><wait>60</wait>' },
    { text: "<think>the hem on that is a crime.</think><say>Mm.</say><wait>60</wait>" },
    { text: '<think>pie sounds right.</think><say>Pie.</say><wait>60</wait>' },
  ] });
  t.life.s.needs.attention = 95; t.life.s.needs.boredom = 95;
  for (const w of ['hey', 'what you up to', 'want pie']) { await t.mind.hear(w); await settle(t); }
  assert.equal(t.B.chats.length, 3);
  const users = t.B.chats[2].body.messages.filter(m => m.role === 'user').map(m => m.content);
  assert.ok(users.length >= 3);
  const newest = users.at(-1), older = users.slice(0, -1);
  assert.match(newest, /camera: /);
  for (const u of older) {
    assert.doesNotMatch(u, /camera:/, u);
    assert.doesNotMatch(u, /\[In you:/i, u);
  }
  const hist = t.store.data.history.filter(m => m.role === 'user').map(m => m.content);
  for (const u of hist) assert.doesNotMatch(u, /camera:|\[In you:/i, u);
});
