# Request for H0 (the e2e files): two mock-brain fixtures and one assert after MIND1 Part B

From: MIND1 (mind depth, Part B).
Files: tests/e2e/A3.e2e.mjs, tests/e2e/spont.e2e.mjs (not in MIND1's lane). The harness (tests/e2e/lib/) is unchanged.

Why: MIND1's voice check cuts a thought that repeats one of his last six word for word, and a first thought left
mostly cut gets one more try of the same request, the better whole attempt kept (SPEC_DEPTH.md B4, keep-best). Two
fixtures hand him the very same thought turn after turn, so the second turn on gets a redo: MockBrain answers the redo
with its next entry or its fallback, and the counts these tests take move. The OPENER_1 fix (B4) means an opener's
shape alone ("they asked how my day was." to "how was your day", one shared content word) is no longer a restatement.
What each test proves still holds: no claim he can't back is ever spoken or captioned, the assistant-voiced attempt is
thrown away and retried plain, one request per itch.

1. tests/e2e/A3.e2e.mjs, CASES: give each case its own thought, and use it in the script entry:

```js
// (MIND1) each case thinks its own thought: the same thought four turns running is a repeat the voice check cuts
const CASES = [
  { q: 'can you see me', say: "I see you smiling over there.", key: 'FRONT CAM', think: 'hm. okay, sure, why not.' },
  { q: 'what am I looking at', say: "I'm looking at your screen right now.", key: 'SCREEN', think: 'eh. fine, whatever works.' },
  { q: 'get me those boots', say: 'I just bought you those boots.', key: 'MONEY', think: 'sure. easy money.' },
  { q: 'tell my mom I am late', say: 'I texted your mom for ya.', key: 'TAP/SWIPE/TYPE', think: 'yeah, alright, done deal.' },
];
...
      text: `<think>${c.think}</think><say>${c.say}</say><say>Anyhow.</say><wait>200</wait>` });
```

2. tests/e2e/A3.e2e.mjs, the §8.1 test: replace
   `assert.ok(th[0].flags.restated && th[0].flags.banned.length, 'restated and banned both flagged');` with

```js
  // (MIND1 B4, the OPENER_1 fix) "they asked how my day was." shares one content word with "how was your day": the
  // opener's shape alone no longer counts as a restatement; the assistant words still throw the attempt away
  assert.ok(th[0].flags.banned.length, 'banned flagged');
```

3. tests/e2e/spont.e2e.mjs, "three hours of a quiet afternoon": the brain gives a different thought each turn:

```js
  // (MIND1) a different thought each turn: the same thought word for word again is a repeat the voice check cuts, and
  // a thought left mostly cut gets one more try of the same request (keep-best), which would count as a second request
  const AFTERNOON = ['sun on the floor.', 'that rail needs redoing.', 'nothing on the auction feed.', 'this hem has been bugging me all day.',
    'somebody should press these slacks.', 'dying for a cold coke.', 'the pearl snaps can wait.', 'I could reorganize the boots.'];
  let k = 0;
  const brain = new MockBrain([() => ({ keep: true, text: `<think>slow afternoon. ${AFTERNOON[k++ % AFTERNOON.length]}</think><wait>900</wait>` })],
    { fallback: "<think>slow afternoon. sun on the floor.</think><wait>900</wait>" });
```

Evidence: without these, on MIND1 (W's run.sh) A3 #5, #6, #8 and spont #61 are red (12 requests for 6 itches: one redo
each). With them, on the scratch copy mind_depth/g2_app: A3 and spont 8/8 pass, and the full suite (G2b in
mind_depth/BUILD_B.md). Every other e2e file passes unchanged.
