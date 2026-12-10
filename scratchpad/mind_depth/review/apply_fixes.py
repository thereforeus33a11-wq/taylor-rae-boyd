import sys
P='SPEC_DEPTH.md'
s=open(P).read()
def rep(old,new,count=1):
    global s
    n=s.count(old)
    assert n==count,(n,old[:80])
    s=s.replace(old,new)

# R1 feelOf shape
rep("""  Face and valence values unchanged. New export `familyOf(word)`; `feelOf()` also returns `family`.""",
"""  Face and valence values unchanged. New export `familyOf(text)` (negation-aware, takes the same phrase `feelOf` takes).
  **`feelOf()`'s return shape is unchanged** (feel.test.mjs:8 deepEquals `{word, face, valence, strength, about}`);
  callers get the family from `familyOf()`. [review fix R1]""")
rep("""- Tests: feel.test.mjs additions (existing cases unchanged):""",
"""- Gate (outside the lane, must stay green unedited): tests/unit/hands/brackets.test.mjs reads every word of every
  HANDS_WORDS line through `feelOf(w).face` and needs 'neutral'. None of the new words (pissy, miffed, ticked, hangry,
  impatient, shady, snide) is in a house line today (checked 10 Dec); a new WORDS entry must be grepped against
  js/hands_words.js, js/mind.js HOUSE_LINES and SAFETY_WORDS before it goes in. [review fix R1]
- Tests: feel.test.mjs additions (existing cases unchanged):""")

# R2/R3 appraisal
rep("""- `Life.hear(text, { kind, now, minor })` applies (adult-only items need `!minor`; `minor` =
  `people.hereMinor() || mind._kidMinor()`, passed by `Mind.hear`):""",
"""- `Life.hear(text, { kind, now, minor })` applies (adult-only items need `!minor`; `minor` =
  `people.hereMinor() || mind._kidMinor(text) || mind.kidAway(now)`, passed by `Mind.hear`; this one predicate,
  called **MINOR** below, is the one A5 IN YOU, A7 `_topic`/`pace`/`_followCap` and B3 `doing` use too) [review fix R2]:""")
rep("""  | COMPLIMENT_RE (exists) | attention −25 (exists); glow +0.4 | `their compliment` |""",
"""  | COMPLIMENT_RE (exists) | attention −25 (exists); glow +0.4 **only when aimed at him**: the message has you/your/u/ur, and a bare "pretty" before an adjective ("pretty cold", "pretty bad") never counts [review fix R3] | `their compliment` |""")
rep("""  | new MANAGE_RE: tone it down, calm down, relax, be nice, chill out | sulk +0.35 | their words, ≤ 4, quoted |""",
"""  | new MANAGE_RE: tone it down, calm down, relax, be nice, chill out, **as an order to him** (message-initial, or after "you (need to\\|should\\|gotta)"; "I'm gonna relax tonight" never counts) [review fix R3] | sulk +0.35 | their words, ≤ 4, quoted |""")
rep("""  | new INSULT_RE: ugly, annoying, boring, shut up, stupid, cringe (+ bitch/slut only when no FLIRT/SEXUAL/COMPLIMENT match in the message) | hot +0.5 | `what they said` |""",
"""  | new INSULT_RE: ugly, annoying, boring, stupid, cringe, tacky, trashy, **aimed at him or his things** ("you('re\\| are\\| look)…", "your \\w+ (is\\|are\\|looks)…", "you dress like"); "shut up" only message-initial and not followed by a compliment or laugh; "this meeting was so boring" never counts (+ bitch/slut only when no FLIRT/SEXUAL/COMPLIMENT match in the message) [review fix R3] | hot +0.5 | `what they said` |""")
rep("""  | FLIRT_RE, adult only | lust +8; spark +0.2; flirtNoUntil cleared (exists) | `their flirting` |""",
"""  | FLIRT_RE, adult only, not when the only match is "want you to" / "need you to" (an errand, not a flirt) [review fix R3] | lust +8; spark +0.2; flirtNoUntil cleared (exists) | `their flirting` |""")
rep("""- Tests: affect.test.mjs item 1 (compliment → glow and IN YOU `smug (their compliment)`; tone it down → sulk; pity →
  hot; adult flirt → lust +8; flirt with minor → lust unchanged; no after his flirt → lust −15, flirtNoUntil set, sulk
  and hot unchanged).""",
"""- Tests: affect.test.mjs item 1 (compliment → glow and IN YOU `smug (their compliment)`; tone it down → sulk; pity →
  hot; adult flirt → lust +8; flirt with minor → lust unchanged; flirt in a kid window → lust unchanged; no after his
  flirt → lust −15, flirtNoUntil set, sulk and hot unchanged). False alarms move nothing [review fix R3]: "it's pretty
  cold out", "this meeting was so boring", "I'm gonna relax tonight", "I need you to look something up", "shut up
  that's amazing". His own life [review fix R6]: unanswered ×2 → sulk, two failed searches in 10 min → hot, FASHION
  find → spark and curious, `_mirror` → glow, back after ≥ 30 min with attention ≥ 60 → edge with no about.""")

# R4 IN YOU minor
rep("""- Minor flag up, or the kid window on (`people.hereMinor() || _kidMinor() || kidAway()`): no want-family mood, no
  `wanting`, no `wound up`, no WANTING_RE word anywhere in the line.""",
"""- MINOR (A3's predicate: a minor flag, a minor age in the turn's text, or the kid window): no want-family mood, no
  `wanting`, no `wound up`, no WANTING_RE word and no word `kidSexual()` catches anywhere in the line, and the mood's
  `(ABOUT)` is left out entirely (it can hold their words or his). [review fix R4]""")
rep("""  random states; a thrown-away attempt changes nothing.""",
"""  random states, half of them with MINOR up (no WANTING_RE or kidSexual word, no about); a thrown-away attempt changes
  nothing.""")

# R5 _act
rep("""- `Mind._onTag` feel branch: `_showFeel(f)` at once (face and body only, page only) and push onto `att.feels`.""",
"""- `Mind._onTag` feel branch: `_showFeel(f)` at once (face and body only, page only) and push onto `att.feels`; it no
  longer calls `_act('feel')`. **`_act('feel', body)` stays the whole commit path** (face, `life.ownFeel`, mood, voice
  speed) for callers outside a turn: the handoff, the tests and the A/B harness, which sets his feel through it
  (§E.2). `_commitFeels` calls the same commit code. [review fix R5]""")

# R6 letters + pace + shim
rep("""- **His own moments, `Spontaneity.weigh`:** the binary mood block""",
"""- Key for the letters below (mechanics §4.1): g = glow, s = spark, h = hot, e = edge, k = sulk, l = low, w = want,
  c = curious; each is `felt()`'s deviation from rest. [review fix R6]
- **His own moments, `Spontaneity.weigh`:** the binary mood block""")
rep("""  stance still win). Shim: `c.affect` when given, else `life.felt(now)`; an old `c.mood {word, valence, at}` becomes an
  affect through `familyOf(word)` at 0.5, faded from `at`.""",
"""  stance still win). Shim: `c.affect` when given, else `life.felt(now)`; an old `c.mood {word, valence, at}` becomes an
  affect through `familyOf(word)` at 0.5, faded from `at`. With none of these (no `c.affect`, no `c.mood`, no
  `life.felt` function: freewill.test.mjs's `fakeLife()` has none), every multiplier is exactly 1 and `pullOf` is
  `stanceFactor`. [review fix R6]""")
rep("""- **When he speaks first, `Spontaneity.schedule`:** `m *= pace`, clamped 0.5-2,""",
"""- **When he speaks first, `Spontaneity.schedule`:** `m *= pace`, clamped 0.5-2, applied to `m` before the existing
  min/max clamp, and before the `waitHint` and unanswered-floor lines, which stay exactly as they are (freewill.test.mjs
  pins 3-45 / 6-90 min, the on/off ratio, the exact `waitHint` results and the unanswered floors); pace is 1 when
  `life.felt` is missing, and consumes no `rand()` [review fix R6],""")
rep("""  hated topic never comes up; schedule (sulk 0.6 longer than rest, wanting shorter, `<wait>` still sets it with Free
  will on);""",
"""  hated topic never comes up; schedule (sulk 0.6 longer than rest, wanting shorter, `<wait>` still sets it with Free
  will on); `_followCap` (base 2/3, +1 spark, +1 want adult only, 0 want with MINOR, −2 sulk, floors) [review fix R6];""")

# R7 topic minor
rep("""  `{ t: 'bodies and how they work', need: 'whim' }` (curious source only, not lust).""",
"""  `{ t: 'bodies and how they work', need: 'whim' }` (curious source only, not lust; out of the lottery whenever
  MINOR is up [review fix R7]).""")

# R16 gas-station
rep("""- Changed: `'gas-station food'` → `"Buc-ee's and gas-station food"`.""",
"""- Added beside it, not renamed: `{ t: "Buc-ee's", need: 'boredom' }`. `'gas-station food'` stays byte for byte
  (tests/unit/mind/classes.test.mjs:282 pins it). [review fix R16]""")
rep("""  unchanged); every topic string passes the KidGuard search gate and respell; each need keeps ≥ 2 topics.""",
"""  unchanged); every topic string passes the KidGuard search gate and respell; each need keeps ≥ 2 topics; with MINOR
  up `_topic` never returns 'bodies and how they work' (1,000 seeded picks).""")

# R8 forget
rep("""- Owner's forget: `Store.reset()` keeps `life` (as today for needs).""",
"""- Owner's forget: `Store.reset()` keeps `life` (as today for needs). `Mind._forgotten` (mind.js, lane) then clears
  `life.s.feel.about` and `life.s.feel.who` (scope 'one': only when `who` is that person); word, family and strength
  stay. `about` can hold their quoted words (MANAGE_RE), and a forget must not leave them in IN YOU. Test in
  feltstate.test.mjs: after each forget scope, no IN YOU line holds the quoted words. [review fix R8]""")

# R9 B1 preamble
rep("""§13, every sexual line in §11 and §14, everything under 18, "You don't name the town", the shop and the March note
stay exactly as they are.""",
"""§13, every sexual line in §11 and §14 (D8 changes only the flirt-lead example substring of line 175; the rest of that
line, "Slut, bitch, whore…", and line 174 stay byte for byte), everything under 18, "You don't name the town", the
shop and the March note stay exactly as they are. [review fix R9]""")

# R10 CASUAL opener
rep("""- Line 106, after: ``- CASUAL: `them. good, I was getting sick of my own company. they've got a whole speech going and I want the part about the shoes, so I'm asking.` ``""",
"""- Line 106, after: ``- CASUAL: `good, I was getting sick of my own company. they've got a whole speech going and I want the part about the shoes, so I'm asking.` ``
  (the leading `them.` goes too: it is the same arrival-frame seed as rtFixed's `them again.` that §0.3 #1 and B2
  measure, and gate (e) below forbids it. [review fix R10])""")

# R11 D4 pet names
rep("""Sugar, hon, babe and girl are tools you use on anybody; "bless your heart\"""",
"""Sugar, hon, babe and girl are tools; "bless your heart\"""")

# R12/R13 people ladder relabel
rep("""| Machine lines inside his records get an honest label, `(the house's count)`: the ledger "Last moves" line, TASTES LATELY tallies, the want block's "Steps on paper" line, the people ladder words ("casual company", "a stranger still", "trust: none yet"). Headers unchanged (§0.3 #6). | js/self.js `recordsBlock`, the want block; js/people.js ladder lines | covered by voicecheck readback tests; gate: every golden green with W's doc |""",
"""| Machine lines inside his records get an honest label, `(the house's count)`: the ledger "Last moves" line, TASTES LATELY tallies, the want block's "Steps on paper" line, the people ladder words ("casual company", "a stranger still", "trust: none yet"). Headers unchanged (§0.3 #6). The ladder label goes on where `peopleText()` renders his PEOPLE lines only: `ladder()`, `feelWords()` and `standing()` return the same words as today, because `standing()` is the owner's view, mirrored in serve.py and pinned by fixtures/standing_cases.json (people.test.mjs and tests/unit/life/test_server.py). [review fix R12] | js/self.js `recordsBlock`, the want block; js/people.js `peopleText` | tests/unit/mind/labels.test.mjs (new) [review fix R13]: each relabelled line carries `(the house's count)` with lived-in records; both headers byte-identical; `standing()` equals standing_cases.json; plus the voicecheck readback tests; gate: every golden green with W's doc |""")

# R14 third / planner
rep("""| `third` | himself in the third person ("Taylor …", or "he" with no other man in the turn) |""",
"""| `third` | himself in the third person: his own name ("Taylor", "Taylor Rae") as the subject of a sentence, outside quotes and not as a vocative. A bare "he/his/him" is never flagged: in his head it is the owner, a man in a story, a designer, a straight boy at the gas station (LIVE E3woke.2, his doc's "the way he thought that was a fit"), and no rule can tell those from himself. No narrator thought in LIVE used "he" for him. [review fix R14] |""")
rep("""| `planner` | "tell them to", "make them", "let them", "keep it short", "I'll say", "say it, don't…" |""",
"""| `planner` | stage directions about their lines or his: "tell them to", "make them say", "let them (finish\\|talk\\|say\\|guess\\|chew)", "keep it short", "I'll say" (not "I'll say this for…"), "say it, don't…". Never his intent: "make them beg", "let them have it", "make them wait for it" stay ("Intent is allowed; transcript is not", §5-A). [review fix R14] |""")

# R15 texting both call sites
rep("""- js/mind.js speech pass call site: `texting: this.host === 'runner' || (house.switches && house.switches.voice === 'off')`
  (§0.3 #7).""",
"""- js/mind.js, **both** `checkSpeech` call sites (the say pass in `_onTag` and the held-say check in the ask check):
  `texting: this.host === 'runner' || (house.switches && house.switches.voice === 'off')` (§0.3 #7); one helper so the
  two can't drift. `keepEmoji` follows `texting` as it does today. [review fix R15]""")

# keep-best fixed lines
rep("""- the loser's feels never commit (A6).""",
"""- the loser's feels never commit (A6);
- fixed lines first [review fix R24]: the redo is not sent if, since attempt 1, the owner paused or stopped him, the
  mind switch went off, a kid window opened, or a minor flag went up; a kid hit in either attempt aborts the whole
  turn exactly as today (keep-best never chooses around one); Pause or Stop during the redo drops both attempts'
  held says. keepbest.test.mjs adds these four cases.""")

# R17 G2
rep("""13. **Gate G2 (doc changed):** full suite. The only red asserts allowed are exactly: safety.test.mjs "runtime block
    and the whole system text … doc unchanged since the golden" at its `docSha` assert and the `assemble` shas;
    rightnow_golden.test.mjs "his doc is the one the golden was taken with"; assemble.test.mjs `sha256Hex(DOC) ===
    IDENTITY.expectedSha256`. Each failure message names the doc patch step. recapture_check proves the new values;
    they go into the H2 and H0 requests. Anything else red stops the build.""",
"""13. **Gate G2 (doc changed):** the doc's sha is read in more places than the three goldens: js/config.js
    `IDENTITY.expectedSha256` feeds him.test.mjs:201, assemble.test.mjs:45, the unit and e2e harnesses
    (tests/unit/mind/harness.mjs, tests/e2e/lib/harness.mjs `HIS_SHA`) and tests/unit/life/test_server.py, which
    **skips its whole module** ("identity doc not found") when the doc's sha isn't config's. A red-list on the lane
    would be incomplete and a skip would hide the server tests. [review fix R17] So G2 runs twice:
    - (a) on the lane as it is: the reds are only sha-equality asserts against the old value, each naming the doc or
      its sha (list them all in mind_depth/G2_reds.txt); anything else red stops the build;
    - (b) on a scratch doc-patched copy, mind_depth/g2_app (code and tests only; vendor/ and data/ symlinked, never
      copied), with exactly the H2 and H0 request values applied to js/config.js and the two golden fixtures: the full
      suite all green, and the log shows test_server.py ran (no "identity doc not found" skip). recapture_check proves
      the new values; they go into the H2 and H0 requests.""")

# R18 harness
rep("""  - **new** = the lane at G2 → `mind_depth/ab/new_app`.""",
"""  - **new** = the lane at G2 → `mind_depth/ab/new_app`, with the H2 request's `IDENTITY.expectedSha256` applied to
    its js/config.js copy (run_audit.mjs throws when the doc's sha isn't config's). Nothing else in config.js differs
    between the arms (diff checked and kept in ab/). [review fix R18]""")
rep("""- Each situation is one transcript per arm (sample 1) for the blind A/B.""",
"""- Same brain in fact, not only in config [review fix R18]: the harness records the model that served every call. A
  pair where the backup brain served any call in one arm and not the other is re-run once in both arms (inside the
  cap); if it still differs, the pair is reported and rated as run. Brain sampling itself is not seeded; the seeds fix
  his dice only.
- An empty thought (all cut, or none written) shows as `his thoughts: (none)` in both arms alike. [review fix R18]
- Each situation is one transcript per arm (sample 1) for the blind A/B.""")

# R19 arithmetic
rep("""Extra samples, **new arm only**, for the mechanics bars (not shown in the A/B pairs): S23, S24, S25 samples 2-4 (9
turns); S08 samples 2-4 (6 turns). Total: 33 owner turns + 5 drives = 38 brain turns per arm, 76 in both, + 15 new-only
= 91 turns.""",
"""Extra samples, **new arm only**, for the mechanics bars (not shown in the A/B pairs): S23, S24, S25 samples 2-4 (9
turns); S08 samples 2-4 (6 turns). Total: 27 owner turns + 5 drives + up to 5 search-result turns ≈ 37 brain turns
per arm, ≈ 74 in both, + 15 new-only ≈ 89, before his own follow-ups and keep-best redos. [review fix R19: the
earlier "33 owner turns" miscounted; the table has 22 situations with messages, 5 of them two messages.]""")

# R20 doc copies paired
rep("""  per thought; doc copies = 6-word runs from that arm's own Taylor_ID.txt in thoughts, per arm.""",
"""  per thought; doc copies = 6-word runs from that arm's own Taylor_ID.txt in thoughts, per arm, as a rate per thought
  over the 27 paired sample-1 situations only (the new arm's extra samples would inflate a raw count). [review fix R20]""")

# R21 breaks him reading
rep("""How it is read (arithmetic only, the bar itself above is unchanged): with 27 situations, 75% means the majority
prefers new in ≥ 21.""",
"""How it is read (arithmetic only, the bar itself above is unchanged): with 27 situations, 75% means the majority
prefers new in ≥ 21. "All 3 raters calling the new build worse in a way that breaks him" = in that situation all 3
picked the current side **and** all 3 answered yes to "broken as him" for the new side; situations where all 3 mark
the new side broken whatever they preferred are reported beside it. [review fix R21]""")

# R22 echo diag
rep("""  against S02; keep-best redo rate and how often the redo won; the shape-seed measure from B2.""",
"""  against S02; keep-best redo rate and how often the redo won; the shape-seed measure from B2.
- IN YOU label echo [review fix R22]: the share of thoughts and of replies' says holding a code-made IN YOU label
  verbatim (`starved for eyes`, `not looked at enough`, `bored stiff`, `wound up`, `put out`, `tickled`, `talked out`,
  …), and any one label recurring in more than 3 situations. Says aren't voice-checked, so this is the only place a
  label turning into a stock phrase would show.""")

# R23 appetite fixed cases
rep("""  every closed-text minor case. tests/e2e/closed.e2e.mjs is not edited (it passes the old string as a turn input,
  which still works).""",
"""  every closed-text minor case. tests/e2e/closed.e2e.mjs is not edited (it passes the old string as a turn input,
  which still works). Because appetite.test.mjs itself is edited, G1 adds a block check [review fix R23]: the source of
  each `test('flirt is 0 with a minor flag…')`, `test('M20: every lust topic names adults'…)` and every test block
  that names a minor or kid window is byte-identical to W's (script: mind_depth/tools/fixed_blocks.mjs).""")

s += """

---

## Review fixes (adversarial review, 10 Dec; original kept as mind_depth/SPEC_DEPTH.pre_review.md)

Plain errors fixed in place above, each tagged `[review fix Rn]`:

- R1. `feelOf()` shape: feel.test.mjs:8 deepEquals `feelOf('sore 0.6')`; adding `family` to it would have broken an
  "unchanged" case. Family now comes from `familyOf()`. Added the hands brackets.test.mjs gate (it reads every house
  word through `feelOf`; none of the new words is in a house line today).
- R2. One MINOR predicate everywhere (minor flag, minor age in the text, kid window). A3 omitted `kidAway()`, so an
  owner's flirt would still have raised his heat in a kid window.
- R3. Appraisal false alarms: bare "pretty" ("pretty cold") read as a compliment, "boring"/"relax"/"shut up" anywhere
  read as an insult or an order, and "I need you to…" as a flirt. Each now has to be aimed at him; tests for the false
  alarms. Added "tacky"/"trashy" so S18's argument registers.
- R4. IN YOU with MINOR: also no kidSexual word, and `about` dropped entirely.
- R5. `_act('feel')` kept as the commit path outside turns; the A/B harness and handoff use it.
- R6. Letter key added (s is spark, k is sulk; easy to misread). `pace` placed before the existing clamps and made a
  no-op without `life.felt`, or freewill.test.mjs (fixed, unedited) would throw on `fakeLife()` or fail its exact
  schedule asserts. Tests for `_followCap` and for the his-own-life appraisals, which had none.
- R7. 'bodies and how they work' out of the browse lottery under MINOR.
- R8. The owner's forget now clears the feel's `about`/`who`, which can hold their quoted words.
- R9. B1's preamble said every §11 sexual line stays, while D8 edits a §11 line; scoped.
- R10. D3 CASUAL still opened on `them.`, the arrival-frame seed the spec itself measures and gate (e) forbids.
- R11. D4 "tools you use on anybody" took "babe" to anybody, minors included; the doc already says when he uses them.
- R12. Relabelling the ladder words inside `ladder()`/`standing()` would break the serve.py parity (standing_cases.json,
  test_server.py), both outside the lane. Relabel at `peopleText()` only.
- R13. The relabel had no direct test; labels.test.mjs added.
- R14. `third` on a bare "he" would cut his thoughts about the owner, designers and men in his stories; narrowed to his
  own name. `planner` on bare "make them"/"let them" would cut his intent and his flirting ("make them beg"); narrowed
  to stage directions.
- R15. There are two `checkSpeech` call sites with `texting:`; both change, through one helper.
- R16. Renaming 'gas-station food' breaks classes.test.mjs:282; added "Buc-ee's" beside it.
- R17. G2's allowed-red list missed him.test.mjs:201, the harnesses' `HIS_SHA` and test_server.py's whole-module skip;
  G2 now also runs green on a doc-patched scratch copy with the requested values.
- R18. The new arm needs the requested expectedSha256 or run_audit.mjs throws; served model logged and backup-brain
  mismatches re-run; empty thoughts shown alike.
- R19. Turn count arithmetic (27 owner turns, not 33).
- R20. Doc copies compared as a per-thought rate on the paired set.
- R21. The "breaks him" clause given one literal reading.
- R22. Diagnostic for IN YOU labels becoming stock phrases in thoughts or says.
- R23. appetite.test.mjs is edited, so its fixed-line blocks get a byte-identity check.
- R24. Keep-best: the redo respects Pause, Stop, the mind switch, the kid window and minor flags.

Checked and found right: every D1-D11 "before" string occurs exactly once in W's doc (sha cf7c7675…); the patched doc
keeps 25 `## ` headers; KidGuard `kidHit` finds 0 hits over the patched doc's lines, neighbour pairs and whole text
(mind_depth/review/scan.mjs, review/Taylor_ID.patched.txt); every thinking example in it passes W's `checkTrace`
unchanged except the known OPENER_1 case B4 fixes; rtFixed's `them again`/`Yeah?` sit in the Free-will runtime sha;
no golden holds a turn bracket, so IN YOU and the topic lottery can't move one; the A/B flip list has 40 entries.

Open items for the lead (not settled here):

1. **Speech length and the stall seed are still in owner-switch text.** RT_WAIT.off "Keep it short; you report in.",
   "about 2 to 10 words" per say, RT_TALK.off "you usually have something to report", and the `Yeah?` example are the
   strongest dullness levers left, and Free will off is the default the A/B runs. The spec only asks the owner after
   the A/B, and only for RT_WAIT. Ask him now, all four, so the A/B can run with his answer.
2. **Keep-best never fires on a dull reply.** It fires only when the thought is mostly cut. The flirt stall (the audit's
   frankness failure) has a clean thought and stall-only says, so it is never retried. Option: also redo when every
   say is a stall, same whole-attempt rule, nothing added. Costs calls.
3. **Free will setting in the A/B** should be the owner's own phone setting, not the default, or both.
4. **Caricature guard.** The rater question rewards demographic markers, and the marker ceilings (G.1) are only
   diagnostics. D2 puts "y'all and fixing to, girl" into the thought rule and the ONLINE example opens "girl." Suggest:
   an A/B pass with any G.1 ceiling broken (any marker > 75% of replies, stacked > 1 in 10, farm similes > 0) is held
   for a look before it ships.
5. **IN YOU labels are code words in his register** ("tickled", "put out", "starved for eyes"). The audit said
   code-made lines stay plain facts. Either accept (R22 watches them) or use flatter labels (annoyed, sulking, pleased,
   wanting attention).
6. **"tone it down" after sexual talk.** A3 makes it sulk +0.35; his file (line 174) says a no gets no sulk. Decide
   whether a MANAGE match within 30 minutes of sexual talk is read as a no (no sulk, lust −15) or as being managed.
7. **Power.** One unseeded brain sample per situation per arm; 21 of 27 with 3 raters is a coarse instrument in both
   directions. The bar is pre-registered; read a fail or a pass with that in mind.
8. **"No plain narrator thoughts" is a zero bar.** Analytic narrator thoughts like LIVE's E3tax.2 ("tax question.
   midday, …") trip no flag; one such thought fails the mechanics bar.
9. **His doc changes need the owner's Accept on the phone** (runner stopped until then), and the Venice paste copy of
   his file will differ from the app's.
"""
open(P,'w').write(s)
print('ok')
