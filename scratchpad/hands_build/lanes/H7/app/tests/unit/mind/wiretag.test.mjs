// node --test tests/unit/mind/wiretag.test.mjs -- his thinking tag on the wire (V2): <mind> out, <think> back in.
import test from 'node:test';
import assert from 'node:assert/strict';
import { toWire, wireOut, TagRename } from '../../../js/wiretag.js';
import { BRAIN } from '../../../js/config.js';

const REPLY = '<mind>still on that collar. fine, them first.</mind><feel>sore 0.6</feel><say>Yeah?</say><wait>90</wait>';
const WANT = '<think>still on that collar. fine, them first.</think><feel>sore 0.6</feel><say>Yeah?</say><wait>90</wait>';
const run = (parts, from = 'mind', to = 'think') => {
  const r = new TagRename(from, to);
  let out = '';
  for (const p of parts) out += r.push(p);
  return out + r.end();
};

test('the wire tag is mind, and the brain table sends no think tag out', () => {
  assert.equal(BRAIN.wireTag, 'mind');
  assert.equal(toWire('<think>a</think> b <THINK>c</Think>'), '<mind>a</mind> b <mind>c</mind>');
  assert.equal(toWire('< /think >'), '</mind>');
  assert.equal(toWire('<thinking> stays'), '<thinking> stays');
  assert.equal(toWire('<think>x</think>', 'think'), '<think>x</think>');
});

test('a reply renamed back whole, at every split into two chunks', () => {
  for (let i = 0; i <= REPLY.length; i++) assert.equal(run([REPLY.slice(0, i), REPLY.slice(i)]), WANT, `split at ${i}`);
});

test('a reply renamed back at every split into three chunks', () => {
  for (let i = 0; i <= REPLY.length; i++) {
    for (let j = i; j <= REPLY.length; j += 3) assert.equal(run([REPLY.slice(0, i), REPLY.slice(i, j), REPLY.slice(j)]), WANT, `split at ${i},${j}`);
  }
});

test('one character at a time', () => {
  assert.equal(run([...REPLY]), WANT);
});

test('mixed case and spaces inside the brackets', () => {
  assert.equal(run(['<MIND>hm</Mind>']), '<think>hm</think>');
  assert.equal(run(['<mind>hm', '< /mind >']), '<think>hm</think>');
  assert.equal(run(['< mind>hm</mind >']), '<think>hm</think>');
});

test('what only looks like the tag goes through unchanged', () => {
  assert.equal(run(['<mindful> is a word']), '<mindful> is a word');
  assert.equal(run(['<mind', 'ful> too']), '<mindful> too');
  assert.equal(run(['ends on <min']), 'ends on <min');
  assert.equal(run(['ends on <']), 'ends on <');
  assert.equal(run(['a < b and <say>x</say>']), 'a < b and <say>x</say>');
});

test('a reply already in <think> reads the same', () => {
  assert.equal(run([WANT.slice(0, 9), WANT.slice(9)]), WANT);
});

test('wireOut maps strings and text parts, and leaves pictures alone', () => {
  const img = { type: 'image_url', image_url: { url: 'data:image/jpeg;base64,AAAA' } };
  const msgs = [
    { role: 'system', content: 'Your <think> channel.' },
    { role: 'assistant', content: '<think>hm.</think><say>Hey.</say>' },
    { role: 'user', content: [{ type: 'text', text: '[<think> is yours]' }, img] },
  ];
  const out = wireOut(msgs, 'mind');
  assert.equal(out[0].content, 'Your <mind> channel.');
  assert.equal(out[1].content, '<mind>hm.</mind><say>Hey.</say>');
  assert.equal(out[2].content[0].text, '[<mind> is yours]');
  assert.equal(out[2].content[1], img);
  assert.equal(msgs[1].content, '<think>hm.</think><say>Hey.</say>', 'his history itself is untouched');
  assert.equal(JSON.stringify(out).includes('<think'), false);
});
