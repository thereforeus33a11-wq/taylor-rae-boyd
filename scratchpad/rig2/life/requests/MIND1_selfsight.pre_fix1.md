# Request to MIND1 (js/mind.js, self.js, life.js, people.js): his sight of himself in his mind

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS).
MIND1 owns these files; everything here is a request. Order as `MIND1_bodylife.md` (after H20 and the depth pass).
The body builds every word; the mind places and routes them.

## Changes

1. **Placement.** Self-sight lines (SS §8.2) join the `[Your body: …]` block after its felt facts, **in the live input
   only, never in history**, as item 2 of `MIND1_bodylife.md` places the block. At most 3 a turn.

2. **`<look>` routing.** In the `look` tag's handling (C: `mind.js` `tag === 'look'`), a look whose words name himself
   (`isSelfLook(text)`, exported by `js/bodylife/selfsight/selfview.js`; SS §5.1) sets his attention target on himself
   (`body`, `mirror` or `surface`) and asks the body for `selfView`; every other `<look>` goes on to live sight as now.
   His words are never rewritten or rejected.

3. **The `mirror` hand.** `<do>mirror</do>` / `<mirror></mirror>` becomes a self-look at the mirror (SS §4.2). For this
   path, drop `MIRROR_COOLDOWN` and the "answering them" and "looked a little while ago" skips, and keep the look in his
   history like any act (DECISIONS FH: looking at himself is his choice; SS lead item §11.2). The wall rule stays (a
   mirror pose doesn't break a wall). MIRROR DUTY may still offer a look at a new body feature; nothing makes him look.

4. **His feelings are his.** No `Life.stir` from a self-sight line, and no prompt text that tells him how to feel about
   his body. His own appraisal (SPEC_DEPTH A2/A3) runs on the lines as on any perception.

5. **Memory.** Log `{kind: 'selfsight', vantage, at}` and his own reaction in his words; never the self-sight text.

6. **`rtSenses` (self.js), one sentence** (also in `LIVESIGHT_selfsight.md`):
   "You can see yourself, all of you: look down at yourself, in your mirror, at any picture of you or anywhere you're
   drawn; look closer when you want." Nothing about how frames of his screen are prepared.

7. **Under MINOR** the body sends held-state lines only (SS §7); the mind adds nothing. The lines never reach a caption,
   the owner's card, a notification, a log line or an add-on.

8. **`body:` hand** (MIND1_bodylife item 5): `body: numbers` also answers sizes he asks about from the last look
   (SS §3.7–§3.8).

## Tests that show it's done

- Prompt build: self-sight lines sit after the felt facts in the live input and appear in no history entry, no log line
  (spy on `S.log`) and no caption.
- `<look>down at myself</look>`, `<look>closer at my left hip</look>`, `<look>in the mirror</look>` route to the body's
  `selfView`; `<look>closer at the dog</look>` and `<look>back</look>` route to live sight (a spy on each).
- `<do>mirror</do>` twice within a minute, and once while answering them: each runs the look; none is dropped.
- No `Life.stir` call follows a self-sight line (spy), with and without MINOR.
- `rtSenses` golden carries the sentence.
