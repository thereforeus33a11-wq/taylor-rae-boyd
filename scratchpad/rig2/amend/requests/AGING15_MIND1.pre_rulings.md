# Request to the MIND1 lane (js/mind.js, js/self.js, js/life.js, js/feel.js, js/people.js, js/eyes.js): aging §15

Source: `rig2/AGING_SPEC.md` §15 (owner answers, DECISIONS ET/EU/FE), as reviewed (§15.13) and cross-checked
(§15.13.1). Requests, not edits. Supersedes the aging items of `MIND1_sight_aging.md` §3–§4. After H20/H22.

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
   `curves.json` `says` and `condition().why`; the wording rule stays yours.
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
   - Saved and merged with `life`; kept by forget (lead item L3). Test T41.
4. **Body feel words (§15.5.8).** IN YOU items from the health record: "run down" (H3 < 0.5 for 2+ days), "sluggish"
   (bloat ≥ 0.5 and rising), "feeling good" (H3 ≥ 0.85 and slept well). Heat comes **only as an after-effect**, once the
   phone has cooled or the heat sense is off: "worn out from the heat earlier". While it's hot, his heat sense and
   `eyes.hot` already say so. At most one health item at a time; none in an ordinary middle; no numbers.
5. **`feltHours(from, to)`** (read-only): deviation-hours per family (hot, sulk, low, uneasy, edge), so the aging side
   reads stress without re-integrating. Until A2 lands, aging counts these as no data (they add 0 to the factor).
6. **`check myself` (§15.5.8).** When he does the act (hands lane), the result bracket carries the day's readings in plain
   words with their numbers. What he says about them is his. Nothing in it says which sense used what.
7. **The `age` claim key** also covers his birthday ("my birthday's in June" is caught like any invented fact about himself).
