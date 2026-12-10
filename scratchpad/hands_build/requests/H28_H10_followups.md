# Request: H10 follow-ups (from H10's verify, 10 Dec)

From: the lead. H10 (his body on his phone) VERIFIED and merged into W on 10 Dec. These are the verifier's should-fix
items. They are not blockers. Owner: H28 (the slice-1 surface follow-ups), except items 7 and 8, which go to H25 and
the lead's gate. Source: `HB/notes/H10.md` "Verifier notes"; logs in `HB/live2/verify_H10/`.

1. **Only `at` takes the phone gaze.** Add a test that a glance, or `gaze('left')`, while he's on his phone moves his
   eyes away from `PHONE.gaze`. Today removing `this.attn.kind === 'at'` from the gaze pull in `update()` passes every test.
2. **Falling asleep on his phone eases.** `asleep` is a boolean in the `ph` weight, so his head jumps about 8° in one
   frame, and jumps back on waking. Ease it the way the wall does through `still`. Add a test that no frame moves the
   head more than the wall's per-frame cap when he falls asleep or wakes on his phone.
3. **The card's side.** `PHONE.gaze` is fixed to screen right. His style's Layout row lets him put his card on either
   side, so pass the side in (for example `setPhone(on, { side })`). Owner of the caller: H13, H15 or H23, whichever
   lands the Layout row. Add a left-side case.
4. **Record:** `tests/unit/body/body.test.mjs` gained four mirror assertions outside H10's row. The lead accepts this
   on the record (MIND1 request under S8: new cases for an existing suite go in its file; H3 set the precedent). No
   action.
5. **Snapshot wording.** `snapshot`'s `rig.draw(0)` can snap `drop` to its target when the two are within 0.05.
   That's harmless. Change the note's "moves no view or drop" to say so exactly.
6. **The alpha check is vacuous.** In `snapshot.browser.mjs`, the "5% opaque" check always passes, because the context
   is `alpha: false`. Drop it, or test alpha on an `alpha: true` canvas. The "more than one colour" check stays.
7. **For H25 (harness):** under load, `tests/e2e/lib/harness.mjs startServer` can throw "serve.py did not start"
   and leave that serve.py running. The node process then never exits (freewill.e2e hung 29 minutes). Kill the
   child when the start fails, and add a test with a stub server that never answers.
8. **For the lead's gate:** rerun people.e2e (2, 4, 5, 6), look.e2e (2, 6) and handoff.e2e (1) on a quiet machine.
   They failed under load average 15–43 both with and without H10, so they're load-sensitive, not H10's.
