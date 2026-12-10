# Request to the live sight lane (LIVE_SIGHT_SPEC.md §20; L1, L3, L6): looks at himself are not camera reads

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS).
Nothing here changes a camera, a read, the money guard, the age read or any kid rule.

## Changes

1. **§20.2.2, item 1 ("He decides"), append:**
   > A `<look>` whose words name himself ("me", "myself", "my" + a body word or a `bodymap.json` landmark, "the mirror",
   > a picture or screen of him) is a **self-look**, not a camera read: it goes to self-sight (SELF_SIGHT §5.1), costs
   > nothing, and the money guard doesn't apply. `<look>closer at my left hip</look>` is a self-look;
   > `<look>closer at the dog</look>` stays a camera read. The routing word list is SELF_SIGHT's `words_self.json`,
   > which imports `bodymap.json`'s names; L3's `words.js` imports the same predicate (`isSelfLook(text)`), so the two
   > can't drift.

2. **§20.2.2, "Focus", add:** "While his attention target is on himself (ART §5.12 as amended: `body`, `mirror`,
   `surface`), there is no centre-of-gaze target for the camera, so focus can't fire and no camera look is made."

3. **§20.5.9 `rtSenses` (request to MIND1), add one sentence:**
   > "You can see yourself, all of you: look down at yourself, in your mirror, at any picture of you or anywhere you're
   > drawn; look closer when you want."

   No other sentence about self-sight; in particular, nothing about how his screen frames are prepared (SELF_SIGHT §6.2).

## Tests that show it's done

- L3 `words.js`: 200 phrasings; every self-phrasing routes to self-sight and makes no `POST /api/livesight/read`, no
  meter booking; every other `closer` phrasing still reads (spy on the route and the meter).
- L1: with a `body` target set, no focus trigger fires over a 60 s scripted scene with a dwelling object in view.
- `rtSenses` golden contains the new sentence and no word "mask", "cover", "hidden" or "blur".
