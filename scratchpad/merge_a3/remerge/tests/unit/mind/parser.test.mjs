// node --test tests/unit/mind/parser.test.mjs -- the tag stream parser: chunking never changes what comes out
// (sizes 1, 5, 50), forgiving closes, phrase streaming, prefill continuation and an ignored prefill.
import test from 'node:test';
import assert from 'node:assert/strict';
import { TagParser } from '../../../js/mind.js';

function run(text, size, prefill = null) {
  const out = [];
  const p = new TagParser({ prefill, on: {
    think: (t, final, idx) => { if (final) out.push(['think', t.trim(), idx]); },
    say: (s) => out.push(['say', s]),
    tag: (tag, body) => out.push([tag, body]),
  } });
  for (let i = 0; i < text.length; i += size) p.push(text.slice(i, i + size));
  p.end();
  return { out, state: p.prefillState, parser: p };
}

const CASES = {
  clean: ['<think>sun on the rail. there they are.</think><feel>smile 0.7</feel><say>Well hey. Look who it is, all sweaty.</say><look>at</look><wait>90</wait>',
    [['think', 'sun on the rail. there they are.', 0], ['feel', 'smile 0.7'], ['say', 'Well hey.'], ['say', 'Look who it is, all sweaty.'], ['look', 'at'], ['wait', '90']]],
  repeatedCloser: ['<think>hot.</think></think><say>Hey.</say></say>',
    [['think', 'hot.', 0], ['say', 'Hey.']]],
  missingCloses: ['<think>hot out<say>Hey there.<feel>grin',
    [['think', 'hot out', 0], ['say', 'Hey there.'], ['feel', 'grin']]],
  sayThenStray: ['<think>mm.</think><say>Hi.<say>Again.</say>',
    [['think', 'mm.', 0], ['say', 'Hi.'], ['say', 'Again.']]],
  unclosedEnd: ['<think>porch.</think><say>Welp. The gnome is crooked again',
    [['think', 'porch.', 0], ['say', 'Welp.'], ['say', 'The gnome is crooked again']]],
  plain: ['Just plain words, no tags at all.', []],
  noise: ['  \n<think>a</think>\n\n<say>B.</say>\n<do>notebook: gnome faces east</do>\n',
    [['think', 'a', 0], ['say', 'B.'], ['do', 'notebook: gnome faces east']]],
  twoThinks: ['<think>one.</think><say>Hey.</say><think>two.</think><say>Bye.</say>',
    [['think', 'one.', 0], ['say', 'Hey.'], ['think', 'two.', 1], ['say', 'Bye.']]],
  longClause: ['<think>x</think><say>this one runs a long way before it stops, and then it keeps on going</say>',
    [['think', 'x', 0], ['say', 'this one runs a long way before it stops,'], ['say', 'and then it keeps on going']]],
  // (verify fix) a hand verb as its own tag is the <do> it is
  verbTag: ['<think>look.</think><mirror></mirror><search>1909 cent prices</search><say>Hm.</say><wait>60</wait>',
    [['think', 'look.', 0], ['do', 'mirror'], ['do', 'search: 1909 cent prices'], ['say', 'Hm.'], ['wait', '60']]],
  verbTagEnd: ['<think>look.</think><mirror>smile',
    [['think', 'look.', 0], ['do', 'mirror: smile']]],
  // (verify fix) the reply ends at its first <wait>: what comes after would be time that didn't pass
  afterWait: ['<mind>you up?</mind><say>You awake?</say><wait>120</wait><mind>still nothing.</mind><say>Guess not.</say><wait>60</wait>',
    [['think', 'you up?', 0], ['say', 'You awake?'], ['wait', '120']]],
};

for (const [name, [text, want]] of Object.entries(CASES)) {
  test(`parser ${name}: same events at chunk sizes 1, 5, 50`, () => {
    const a = run(text, 1).out, b = run(text, 5).out, c = run(text, 50).out;
    assert.deepEqual(a, want);
    assert.deepEqual(b, want);
    assert.deepEqual(c, want);
  });
}

test('prefill continuation: the stream picks up inside <think>, the words are the trace start', () => {
  const text = ' "used to be." — smile\'s already stoppin\'.</think><say>Now what\'s makin\' ye say that?</say>';
  for (const size of [1, 5, 50]) {
    const { out, state } = run(text, size, 'there it is.');
    assert.equal(state, 'honored');
    assert.deepEqual(out[0], ['think', 'there it is. "used to be." — smile\'s already stoppin\'.', 0]);
    assert.deepEqual(out[1], ['say', "Now what's makin' ye say that?"]);
  }
});

test('prefill ignored: a fresh <think> drops the words', () => {
  const text = '<think>porch is hot.</think><say>Hey.</say>';
  for (const size of [1, 3, 5, 50]) {
    const { out, state } = run(text, size, 'mornin\',');
    assert.equal(state, 'ignored', `size ${size}`);
    assert.deepEqual(out, [['think', 'porch is hot.', 0], ['say', 'Hey.']]);
  }
});

test('prefill with a leading-space continuation and a split "<thi" chunk stays undecided until it can tell', () => {
  const p = run('<thi', 50, 'mm. ');
  assert.equal(p.state, 'honored', 'ended undecided: the text was hers');
  const q = new TagParser({ prefill: 'mm. ', on: { think() {}, say() {}, tag() {} } });
  q.push('<thi');
  assert.equal(q.prefillState, 'pending');
  q.push('nk>x</think>');
  assert.equal(q.prefillState, 'ignored');
});

test('stop() silences everything after it', () => {
  const out = [];
  const p = new TagParser({ on: { think: (t, f) => f && out.push(t), say: (s) => out.push(s), tag: () => out.push('tag') } });
  p.push('<think>a.</think><say>One. Two');
  p.stop();
  p.push(' three.</say><feel>grin</feel>');
  p.end();
  assert.deepEqual(out, ['a.', 'One.']);
});

test('(verify fix) what came after the first <wait> goes to on.after once, never to the other handlers', () => {
  const text = '<think>a.</think><say>Hi.</say><wait>60</wait><think>no answer yet.</think><say>Hello?</say>';
  for (const size of [1, 5, 50]) {
    const out = [], after = [];
    const p = new TagParser({ on: { think: (t, f) => { if (f) out.push(['think', t]); }, say: (s) => out.push(['say', s]), tag: (tg, b) => out.push([tg, b]),
      after: (x) => after.push(x) } });
    for (let i = 0; i < text.length; i += size) p.push(text.slice(i, i + size));
    p.end();
    assert.deepEqual(out, [['think', 'a.'], ['say', 'Hi.'], ['wait', '60']], `size ${size}`);
    assert.equal(after.length, 1);
    assert.match(after[0], /no answer yet[\s\S]*Hello\?/);
  }
});
