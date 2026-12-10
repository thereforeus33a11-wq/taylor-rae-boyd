# Request for MIND1 depth (js/voicecheck.js, BUILD notes): read `⟦secret⟧` as one opaque word

From: the secret design (scratchpad/secret/SECRET_SPEC.md §5.3, §5.7, §6, §9; PKG_SECRET.md §5.3). For MIND1's next
fix round. Inert until SEC1 lands: no mark exists before then, so no golden, fixture or score moves.

While a secret is on file, SEC1 replaces a thought (or a do line's argument, or a hushed span) that holds one with the
fixed mark `⟦secret⟧` before the page reads it. Two different hidden contents can then leave the same visible
sentence: "ok so <hush>A</hush> and that's that" and "ok so <hush>B</hush> and that's that" both read
`ok so ⟦secret⟧ and that's that`. Today's lane code (checked read-only on `HB/lanes/MIND1/app/js/voicecheck.js`):

- a lone `⟦secret⟧`, `mm. ⟦secret⟧` and `⟦secret⟧ ⟦secret⟧` pass with no flag (good);
- `ok so ⟦secret⟧ and that is that` with that sentence among `recent` is flagged `rerun`, cut, and `mostlyCut` is
  true, so keepbest would send a second brain call for a thought that wasn't a repeat.

Please:

1. `flagThought`: a sentence that holds `⟦secret⟧` is never flagged `rerun` (the mark hides what differs), and the
   mark is not read as scene, filler, a read-back of the code's lines, an IN YOU read-back or a copy of his file. Other
   flags on the rest of the sentence's words stay as they are.
2. `repairThought` / keepbest: a thought that is wholly marks (with spaces and punctuation) counts as kept, never
   `mostlyCut`, so no redo is sent for it.
3. `himScore` and `registerOf`: the mark adds and takes nothing (it isn't a register word or a stall).
4. One test in `voicecheck.test.mjs` for each of 1-3 (`rerun` on two marked sentences with different hidden content;
   a wholly-marked thought; the score unchanged by adding a mark).
5. In BUILD_B's merge notes, write down the final `<feel>` body format (the name, the strength, the `| about: …`
   part, as `_commitFeels` reads it), and any rename of these mind.js places SEC1 hooks after you: the SSE read loop
   (its `kid` case), `notice`, `_knownCtx`, `_pastCut`, `_historyIn`, `_honestSummary`, `_speakPlain`, `_actDo`'s
   `search` / `read` / `show`, the `store.log` cut kinds (`woke_cut`, `past_cut`, `lookup_cut`, `history_cut`,
   `claim`, `speech_violation`, `rerun_cut`), and `stats` save.

Order on `js/mind.js` after slice 1 (recorded by the lead, `LEAD_secret_order.md`): H20 → **MIND1 depth** → SEC1 →
MIND1 body requests → LIVE_SIGHT L7. SEC1 starts only after MIND1 depth has merged, and does not touch
`js/voicecheck.js`, `js/self.js`, `js/people.js`, `js/life.js` or `js/feel.js`.
