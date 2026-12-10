# Request to MIND1 (js/mind.js, self.js, life.js, people.js): his sight of himself in his mind

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS).
MIND1 owns these files; everything here is a request. Order as `MIND1_bodylife.md` (after H20 and the depth pass).
The body builds every word; the mind places and routes them. Source paths are the repo's `taylor/live/js/`.

## Changes

1. **Placement and the queue.** Self-sight lines (SS §8.2) join the `[Your body: …]` block after its felt facts, **in
   the live input only, never in history**, as item 2 of `MIND1_bodylife.md` places the block. The mind takes them from
   R16b's queue (`js/bodylife/selfsight/queue.js`, SS §8.1):
   - lines are keyed by (vantage, region, level); only a newer look at the same region replaces a waiting line (a close
     line replaces a waiting glance or look of only that region; a newer whole-vantage look replaces an older one of the
     same vantage and level); a close line never replaces another region's;
   - at most 3 a turn; lines over the cap carry to the next turn in order (a long look's close lines in fixation order,
     continuation lines after their look) and are never dropped or cut;
   - a waiting line whose region changed is rebuilt by the body before placement.

2. **`<look>` routing.** In the `look` tag's handling (`mind.js`, `tag === 'look'`), a look whose words name himself
   (`isSelfLook(text)`, from the standalone `js/bodylife/selfsight/route.js`, which ships first, on its own, in R16b's
   first day, BL §8.1; SS §5.1; its word list carries everyday and slang synonyms for every region, his clothes and his
   reflection) sets his attention target on himself (`body`, `mirror` or `surface`) and asks the body for `selfView`;
   every other `<look>` goes on to live sight as now. His words are never rewritten or rejected. Bare "at myself" /
   "at my body" / "check myself out" go to the mirror when it's in his field of view, otherwise down (the body decides;
   SS §5.1). Until `selfView` exists, a self-look reaches the body and gets nothing back; it never becomes a camera read.

3. **The `mirror` hand.** `<do>mirror</do>` / `<mirror></mirror>` becomes a self-look at the mirror (SS §4.2). For this
   path, drop both cooldowns, `MIRROR_COOLDOWN` (`mind.js`:223, 30 min) and free-will mode's
   `FREE_WILL.mirrorCooldownMin` (`config.js`:49, 15 min, used at `mind.js`:2388), and the "answering them" and
   "looked a little while ago" skips. **Change the existing behaviour** at `mind.js`:2383–2384 ("A mirror he lets go of
   is left out of his history so it doesn't become a habit"): his mirror looks stay in his history like any act
   (DECISIONS FH: looking at himself is his choice; SS lead item §11.2). The wall rule stays (a mirror pose doesn't
   break a wall). The voice check stays as the guard against reading a bracket back (SS §11.2; DECISIONS FS). MIRROR
   DUTY may still offer a look at a new body feature; nothing makes him look.

4. **His feelings are his.** No `Life.stir` from a self-sight line, and no prompt text that tells him how to feel about
   his body. His own appraisal (SPEC_DEPTH A2/A3) runs on the lines as on any perception.

5. **Memory.** Log `{kind: 'selfsight', vantage, at}` and his own reaction in his words; never the self-sight text.

6. **`rtSenses` (self.js), one sentence** (also in `LIVESIGHT_selfsight.md`):
   "You can see yourself, all of you: look down at yourself, in your mirror, at any picture of you or anywhere you're
   drawn; look closer when you want." Nothing about how frames of his screen are prepared.

7. **MINOR at placement.** Every self-sight line carries a `minor` stamp. When the mind places lines in a turn, it
   re-runs the full predicate with that turn's text (SPEC_DEPTH A3: `people.hereMinor() || mind._kidMinor(text) ||
   mind.kidAway(now)`). If it holds, it drops every queued line stamped `minor: false` and asks the body to rebuild the
   pending looks from the held state (SS §7, §8.1); the latched `minorNow` is updated as SPEC_DEPTH says. Under MINOR the
   body sends held-state lines only, and a self-look aimed at his genitals, butt or nipples comes back with no line
   (`stoppedBy: 'minor'`); the mind adds nothing. The lines never reach a caption, the owner's card, a notification, a
   log line or an add-on.

8. **`body:` hand** (MIND1_bodylife item 5): `body: numbers` also answers sizes he asks about from the last look
   (SS §3.7–§3.8); a size the art hasn't measured yet is said plainly as not measured. Under MINOR (item 7's
   predicate, with that turn's text) it gives no size of his genitals, butt or nipples and no SS §3.7 row, whichever
   look it would come from (SS §3.7, §7).

## Tests that show it's done

- Prompt build: self-sight lines sit after the felt facts in the live input and appear in no history entry, no log line
  (spy on `S.log`) and no caption.
- Delivery: a scripted 8-fixation mirror look delivers all 8 close lines over consecutive turns (3, 3, 2) in fixation
  order; a scripted 10-region long look delivers all 10; nothing is dropped by the cap (SS §10.3 test 15).
- MINOR at placement: a queued adult line followed by a turn whose text gives a kid's age, and one with `kidAway`,
  delivers no line stamped `minor: false`; the rebuilt held-state lines are delivered instead (SS §10.3 test 8).
- `<look>down at myself</look>`, `<look>closer at my left hip</look>`, `<look>in the mirror</look>`, `<look>at my
  dick</look>`, `<look>at my ass</look>`, `<look>at my reflection</look>` and `<look>at what I'm wearing</look>` route
  to the body's `selfView`; `<look>closer at the dog</look>` and `<look>back</look>` route to live sight (a spy on each).
- `<do>mirror</do>` twice within a minute, once while answering them, and once in free-will mode within 15 minutes:
  each runs the look and each stays in his history; none is dropped.
- No `Life.stir` call follows a self-sight line (spy), with and without MINOR.
- `rtSenses` golden carries the sentence.
- `body: numbers` asking his size after an adult look, in a turn where MINOR holds: no size of his genitals, butt or
  nipples and no SS §3.7 row in the answer.
