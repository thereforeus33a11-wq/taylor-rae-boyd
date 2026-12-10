# Request for H23 (js/main.js builder view): show how he feels as his mind has it

From: MIND1 (mind depth, Part A).
File: js/main.js (the builder view; H23 owns it).

What changed under it (MIND1, in js/life.js):
- His felt state now lives with his life (`life.s.fam`, `life.s.feel`) and is saved with it.
- `life.feelings(now, { minor, withThem })` returns the IN YOU text exactly as his brain gets it on a turn
  ("put out (\"tone it down\") · bored stiff"), or '' at rest.
- `life.felt(now)` returns the numbers: each family's distance from rest (hot, edge, sulk, low, glow, spark, want,
  uneasy, curious, 0..1), `mood` ({ word, family, own, fading, about, who }) and `needs` (lust, attention, boredom,
  whim, fatigue).
- js/main.js still reads `st.mood` (the face's mood) for the builder view; that stays right for the face but no longer
  shows what his brain is told he feels.

What to do:
- In the builder view, show `life.feelings(Date.now(), { minor: <the same minor test the mind uses> })` as one line
  ("In him: ..."), and the `felt()` family numbers (two decimals, only those above 0).
- Read-only. Nothing here writes to his life or his mood, and nothing changes on Pause or Stop (IN YOU is only built
  inside a turn; this is a view of it).
- With somebody under 18 here, or the kid window open, pass `minor: true` so the view shows what his brain would get
  (nothing of the wanting kind, no "about").
- Later (with the A/B tools): rolling 50-reply rates from `say_register` and `trace_soft` beside the SPEC_DEPTH G.1
  bands.

No test of MIND1 depends on this; it's for the owner's view.

## Update (MIND1 Part B): the voice meter lines are in

Now logged by js/mind.js (counts and flags only, never his words):
- `trace_soft` keeps its fields and adds `register`: `registerOf(thought)` from js/voicecheck.js
  (`{ regional, online, pet, oldSaying, home, femboy, ownMatter, stacked }`, counts).
- `say_register` (one per reply): the same counts over the reply's says, plus `stall` (every say a stall: "Yeah?",
  "say more", "go on") and `question` (a question to them).
- `voice_cut` (per thought the voice check cut): `{ attempt, idx, cut: [{ flags, words }], mostlyCut }` (flags: third,
  readback, scene, planner, doc, rerun; idx 'condense' for memory-log lines).
- `keep_best`: `{ redo: true, attempt }` when a mostly-cut first thought got its one redo, `{ redo: false, why }` when
  it couldn't (paused, kid window, minor, attempt, cut, budget), and `{ kept: 1|2, s1, s2, why }` for the pick.

For the builder view: rolling 50-reply rates from `say_register` (any marker, each kind, stall, question) and from
`trace_soft.register`, beside SPEC_DEPTH.md §G.1's bands; the keep-best redo rate and how often the redo won.
Read-only, as above.
