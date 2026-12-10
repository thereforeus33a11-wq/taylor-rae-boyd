# Request to the MIND1 lane (js/mind.js, js/self.js, js/life.js, js/feel.js, js/people.js, js/eyes.js): aging §15

Source: `rig2/AGING_SPEC.md` §15 (owner answers, DECISIONS ET/EU/FE), as reviewed (§15.13) and cross-checked
(§15.13.1). Requests, not edits. Supersedes the aging items of `MIND1_sight_aging.md` §3–§4. After H20/H22.
Lead rulings of 10 Dec (DECISIONS FR; AGING §15.14) applied; copy before them: `AGING15_MIND1.pre_rulings.md`. New: item 8, and the teeth, eye and chest-hair lines in item 2. Check of the rulings (copy before it: `AGING15_MIND1.pre_rulings_check.md`): two sentences that no ruling or spec section had are dropped from items 2 and 8. Second check (copy before it: `AGING15_MIND1.pre_check2.md`): item 2's late-growth sentence says "no notice threshold", on the same perception grounds. Lead rulings FV (copy before them: `AGING15_MIND1.pre_lead3.md`): item 2's teeth notice is about 38, and the chest-hair lines follow any hair grown (the owner's answer can change at any time).

1. **Birthday (§15.1.3).** CURRENT STATE uses AG0's `ageLines` as built: `- You're 22. Your birthday's May 28.`; from six
   days before, the weekday (`Your birthday's Friday.`), then `tomorrow`, then `today`. The once-only bracket
   `[It's your birthday. You're 23 today.]` (or `[Your birthday was May 28. You're 23 now.]` if the day passed while he
   was closed) comes from `birthdayBracket` via `told.birthdayN`. When it is given, the aging server writes one event
   `{kind: 'birthday', n, at}` to his records; please let it land like his other life events, so his diary and
   autobiography keep it and he can recall it later.
2. **Notice lines in ON YOU (§15.2.6, §15.3, §15.5.8, §15.7).** Only when a row crosses its notice level, from the
   record, with "since when": hairline (3 mm, about 32.5); static lines; condition either way, **in body words only**
   ("you've put a little on at your thighs", "your chest's a little softer than it was", "your legs feel firmer").
   Clothes-fit lines are body-life's measured fit facts (BODY_LIFE §3.9), so the same change is never said twice. Nails
   come from the look state (chipping, a bare edge at the cuticles, grown out, a broken nail, bare). Strings come from
   `curves.json` `says` and `condition().why`; the wording rule stays yours. From the lead rulings (AGING §15.7.6,
   §15.7.7): teeth at 0.15 (about 38, "your teeth aren't quite as white as they used to be"); the corneal arc at 0.15
   (about 57, "there's a faint pale arc at the top edge of your irises now"); chest and belly hair only once some has
   come in under the owner's yes, at 0.1 (about 32, "a few hairs coming in on your chest and below your navel"; after he
   shaves, "it's growing back in"). The owner can change the answer at any time, and hair already grown stays. No
   notice threshold for late growth (2 mm is below what he could see).
3. **Maturing (§15.6.1).** A small, slow record beside `life.s` (`grown`): per family, reactivity (a gain on `stir`,
   0.75–1.25) and settling (a factor on the A2 half-life, 0.8–1.25); ease (glow base ±0.1); patience (the unanswered
   counts ±1). It moves only from his own appraisals (A3 stirs with `who`/`about`), his own `<feel>` words and his own
   records. An event kind met again and again with no harm following stirs him a little less; one that keeps hurting
   stirs him a little more. Long good stretches raise ease; long low ones lower it. At most 0.05 a year per parameter,
   either way.
   - **Sight** counts only through the stirs you choose to make from `eyes.*` words (`MIND1_sight_aging.md` §2). There is
     no sight counter. Never read the 10-minute sight record. Live sight's seconds-scale habituation is not this.
   - No score is shown to him, no line tells him he's grown, and no words are written into his thoughts or mouth. The
     fixed lines, the kid guard, the minor rules and the minor hold never read or move it.
   - Saved and merged with `life`; **kept by both forgets by default** (lead ruling L3: amnesia doesn't reset
     temperament); reset only by the owner's option in item 8. Tests T41, T53.
4. **Body feel words (§15.5.8).** IN YOU items from the health record: "run down" (H3 < 0.5 for 2+ days), "sluggish"
   (bloat ≥ 0.5 and rising), "feeling good" (H3 ≥ 0.85 and slept well). Heat comes **only as an after-effect**, once the
   phone has cooled or the heat sense is off: "worn out from the heat earlier". While it's hot, his heat sense and
   `eyes.hot` already say so. At most one health item at a time; none in an ordinary middle; no numbers.
5. **`feltHours(from, to)`** (read-only): deviation-hours per family (hot, sulk, low, uneasy, edge), so the aging side
   reads stress without re-integrating. Until A2 lands, aging counts these as no data (they add 0 to the factor).
6. **`check myself` (§15.5.8).** When he does the act (hands lane), the result bracket carries the day's readings in plain
   words with their numbers. What he says about them is his. Nothing in it says which sense used what.
7. **The `age` claim key** also covers his birthday ("my birthday's in June" is caught like any invented fact about himself).
8. **Forget and the maturing record (lead ruling L3; AGING §15.6.1).**
   - **Survival by default.** "Forget what he knows about you" and "Forget everything, his records too" both keep the
     maturing record (`grown`). The page's own forget (main.js drops what it holds first) and `js/life.js` keep `grown`
     when they reset `life`, so nothing is lost between the page and the server (server side: `AGING15_HANDS.md` item 10).
   - **The forget screen gains a separate option**, a checkbox below the two choices: **"also reset how experience has
     shaped him"**. It is **unticked every time the sheet opens**, applies to whichever choice the owner taps, and is
     sent as `reshape: true`. Only then does `grown` go back to neutral (reactivity and settling 1, ease 0, patience 0)
     with a new `resetAt`; merges, restores and papers whose `grown` is older than `resetAt` never bring the old values
     back. Forgetting one person never touches it.
   - It is the owner's control, like the rest of Forget, and nothing else (his age, his body's aging, his health and
     condition, his identity file, the house rules) changes with it.
   - Test **T53** (your suite and the server's): both forgets keep `grown`; ticked, it is neutral with a new `resetAt`;
     the box is unticked on every open; older papers never bring it back.
