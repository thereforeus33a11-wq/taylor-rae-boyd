# Adversarial review, lens = MECHANICS (alive2: DESIGN_mind.md, DESIGN_look.md, doc amendments, look prototype)

Reviewed 8 Dec, about 20:30-21:15. I checked both designs against the live code as it stands now. Live is read-only;
everything I ran was on copies under `alive2/review_mech/`. No pods, no image calls, no paid calls, no keys read.

`LIVE` = /home/user/kyoko-agent/taylor/live. Line numbers are as of this review. The live tree is still being edited,
so each citation also names the symbol.

## Verdict

**The doc amendments are verified: they pass everything I could run.** The code plans of both designs have defects that
would break tests or behave wrongly if built as written. They need edits before any build, though none needs a
redesign. Must-fix items: M1-M9. Should-fix items: S1-S17.

---

## 1. Re-runs (what I ran myself)

| Check | Result |
|---|---|
| `apply_amendments.py` copied to `review_mech/doc/` (only `SP` repointed) and run on fresh copies of the current live tree | Reproduced exactly: doc sha `72b408d2…`, 49,548 bytes; the original checker passes on the pending patch; the checker copy passes at 28/20; 4/4 trace checks pass; the mind suite is **295/60/50 baseline, 299/60/50 amended, 0 failures** |
| Same with `--no-look` (`review_mech/doc_nolook/`) | All green, sha `0f82bbf9…`, 49,179 bytes, 299/60/50 |
| Checker copy vs archive912's `check_doc.mjs` (diff) | Only the two count asserts and the label differ, as claimed |
| Negative test: the amended doc **without** the three `18.human.*` CHECKLIST_REACH rows | 2 failures: "Records: the checklist ids are his doc's, in order" and "checklist: the doc's ids are CHECKLIST_REACH, in order". So the claim that the rows must land with the doc is right |
| **Not run by the job; run here** on a full copy of live with the amended doc, its sha, the reach rows, the him.test numbers and the traces (`review_mech/full/`) | life suite: node 49 + 19, python `test_server.py` 52 OK, kill-switch browser 3, **all pass**. Body suite: 5, 26, 8 extra seeds, rig browser 6, **all pass**. e2e (mocked brain, Chromium): **49/49 pass**. Logs: `review_mech/{life,body,e2e}_amended.log` |
| Only the live and paid tests weren't run | as stated in the design |

So the doc patch can ship with the safety-switch build as described: amended doc, sha in config.js, the 3 reach rows,
archive912's him.test numbers and the staged Venice 04.

## 2. Prototype sheet and hair maths

**SHEET.jpg (opened).** It renders what it claims:
- five hair tiles: day 0, 30, 90 and 180, plus day 180 with only the crimson lock redone on day 175;
- four nail tiles (as drawn, plum, crimson, and his right plum / his left black). The per-hand split is correct by
  "his right = image-left";
- the glove-off panel, magenta over 24,163 of 27,358 px (88%), with the render skipped and said so;
- the noticing table.

The disclosed flaws are visible: a blob at the part on day 30, and a straight edge across the top on days 90 and 180.

**Maths, all re-derived:**
- Scale: 2138 px / 1575 mm = 1.3575 px/mm. At 0.4 mm/day that's 0.543 px/day. The C.4 table rows check out (e.g. day
  7: 3.8 px; × 1.87 gives 7.1).
- Noticing days: 6 device px is 5.9 / 10.4 / 22.1 days; 12 device px is 11.8 / 20.8 / 44.2 days (face / bust / full).
  This matches RESULTS.json. Nit: bust at 10.4 days means first noticeable on **day 11**, not 10.
- "Device px" are CSS px × 2 on the 824×1740 test screen (`rig_him/REVIEW.md:12-13`). Noticeability follows physical
  size, so state the thresholds as 3 / 6 CSS px.
- Fade: `lookmath.FADE` stores time constants (tau). Half-life = tau × ln 2:

  | Zone | tau | Half-life |
  |---|---|---|
  | white toner | 21 | 14.6 d |
  | white brass | 120 | 83 d |
  | black | 150 | 104 d |
  | crimson | 25 | 17.3 d |

  The 7/30/90/180-day percentages in C.3 recompute correctly, including the 85% cap on black.
- Brown fraction recount from `root_dist.npy`: 2.7% / 31.9% / 73.3% at day 30/90/180, against the sheet's
  3% / 31% / 70%. The gap is the denominator. **86,246 hair px have a root distance, but RESULTS implies 89,794 hair
  px.** So about 3.5k hair px (about 4%) are never reached by the geodesic seeds and **never turn brown, at any day**.
  - The painted map (C.2) fixes this.
  - The JS-vs-Python fixture (F.3 #5) must not bake in the unreachable pixels.
- Brow brown #1F1010 against HIM_DETAILS:41 #1F1110: consistent.

## 3. MUST FIX (wrong or breaking if built as written)

**M1. Day 0 / `born` comes out wrong on upgraded phones, and the two designs use different day 0s.**
- **Wrong date on upgrades.** `identity_accept` appends to `identity.history` (`serve.py:486-489`). `set_aside_era`
  carries `identity` and `setup` forward through `SELF_KEEP` (`serve.py:72`, used at `:805`). On a phone upgraded from
  her, `identity.history[0]` is **her** first Accept and `setup.at` is **her** setup date. That breaks three things:
  - mind B2 ("from `identity.history[0].at`") gives a born date from her era;
  - B1's HOW YOU GOT HERE ("they set you up on …", from `self.setup.at`) says her date;
  - his "days alive" and his hair would start already aged.
- **Fix the date.** born = the first history entry whose sha is not in `HER_SHAS` (`serve.py:68`), as the look design
  already noticed in A.1. Use `born.at` for the "set you up" line too, not `setup.at`.
- **Two day 0s.** The look design keeps its own `appearance.day0` ("first run of this build", open Q G5). Per the
  brief, the look must use `born.at`. Set `appearance.day0` and every initial `dyedAt` / `trimmedAt` to `born.at`.
- **Two clock guards.** `born.maxSeen` (mind) and `appearance.clock.maxSeenMs` (look) should be one server-owned
  `self.clock.maxSeenMs`. The server should advance it on every request. Neither design says who advances it.

**M2. Restoring papers silently drops all the new self keys.**
- `papers_restore` rebuilds self as `default_self()` and keeps only keys that already exist in it
  (`serve.py:1117-1118`, `s.update({k: v ... if k in s or k == 'migrated'})`).
- So `born`, `human`, `appearance` and `appearanceLog` vanish on restore unless they are added to `default_self()`
  (`serve.py:244`). Both designs claim these travel in papers, and neither lists `default_self()`.
- The restore path also bypasses `validate_appearance`.
- Add test: export, then restore, keeps all four keys.

**M3. `forget('all')` does not read `SELF_KEEP`.**
- It keeps a literal tuple, `('version', 'identity', 'setup', 'setAside')` (`serve.py:1180`). Mind B2 says `born`
  "joins SELF_KEEP" and so survives both forgets. That's not enough: the tuple must be edited too, for `born` and
  `appearance`. The look design (B.5) names both places correctly.
- Side effect to decide on: `SELF_KEEP` is also what `set_aside_era` carries across an era change and a put-back
  (`serve.py:805`). Adding `born` and `appearance` there means a put-back of an earlier era keeps the current body and
  day 0.

**M4. The boredom hook (mind C3) crashes the scheduler.**
- As written, browse, quest, human and ledger each gain 0.3 × (boredom − 65)/35 whether or not they're feasible. Two
  of them then crash:
  - `quest` with no open reachable item gets weight > 0;
  - `ledger` with nothing open gets weight > 0;
  - `bracket()` then calls `this._pick(x.openReach).text` or `this._pick(x.openLedger).what` (`self.js` Spontaneity
    `bracket`, :1437-1438);
  - `_pick([])` returns `undefined`, which throws a TypeError.
- `browse` with BROWSING off would itch for something he can't do.
- Fix: boost only desires that are already above 0. Add the test "boredom 90, nothing open, BROWSING off: no
  throw, no infeasible itch".

**M5. Any RUNTIME change breaks the Free-will runtime golden. The mind design says it won't.**
- `freewill.test.mjs` test 12 pins the sha256 of the whole Free-will-off RUNTIME block (about :321-336). That covers
  rtWhere, rtFixed (example tags and verb list), the manifest and CURRENT STATE.
- I changed only the RT example tags (A8.5) on a copy: **1 failure** ("runtime block: off is byte for byte…").
- Every RUNTIME edit in both designs breaks it:
  - rtWhere;
  - the example tags;
  - the six new verb lines;
  - the `remember:` line;
  - HOW YOU GOT HERE;
  - the "first came awake" line;
  - the On-you lines.
- Mind E10 says "re-pin only if a golden carries the rtFixed example". It does. Add an explicit, deliberate re-pin
  step, and keep the test's other assertions (Free will on swaps exactly the two lines and adds the no-shape).

**M6. The new FIRST_LINE breaks more tests than listed.**
- E10 lists `mind.test.mjs:403`, `setup.e2e.mjs:88` and `upgrade.e2e.mjs:74`. It misses:
  - the **MockBrain matchers** `/first time on this phone/` at `tests/e2e/setup.e2e.mjs:21` and
    `tests/e2e/upgrade.e2e.mjs:20`;
  - `tests/live/smoke_him.mjs:170`.
- The new text "Your first time **awake** on this phone" matches none of them. So the mock brain stops answering the
  first wake, and the e2e fails in confusing ways.
- Simplest fix: keep "Your first time on this phone." verbatim as the opening, and drop "awake" there, in CURRENT
  STATE ("first came awake") and in HOW YOU GOT HERE.
- "Awake" also primes "woke up" openings, which `WOKE_RE` (`mind.js:94`) then cuts at the cost of a regeneration, and
  his doc says there's no waking in here.

**M7. `/api/people` is missing from the stale-tab fence.**
- `FENCED` (`serve.py:83`, enforced at :1713) blocks writes from a tab still running an older identity. The new
  `POST /api/people` (mind E6) must be added.
- The same goes for any new look write route, if the look state doesn't go through `/api/self`.

**M8. Look acts run their hand steps while he isn't running, and two tabs can overwrite each other.**
- Steps carry absolute `atMs` (look B.3) and `advance(state, now)` applies the ones that are due. After a reload, a
  hidden tab or a tab the OS killed, every overdue hand step is applied at once: he "finished" painting while he wasn't
  there. That's the opposite of B.3.6.
- Mobile Chrome gives no reliable close event. `pagehide` (`main.js:894`) doesn't fire when the OS kills the tab,
  hidden tabs throttle timers, and `Spontaneity.off` returns 'hidden'. So `doing.pausedAt` can't be written at close.
- Fix: store each step's remaining duration plus a `doing.lastTick` heartbeat. On resume, if now − lastTick is more
  than a short grace, freeze at lastTick and re-time the rest. Chemistry steps (drying, processing) keep wall-clock
  ends.
- Concurrency: `self_patch` replaces whole keys (`serve.py:970-1003`, `s[k] = v`). Two open tabs each ticking
  `appearance` will overwrite each other. Add a version counter with compare-and-set in `validate_appearance`, or
  apply steps on the server.
- F.3's e2e "a reload mid-act resumes with no reset" should also assert that **no hand step completed while the page
  was gone**.

**M9. Fixed item 1 (minors) never reaches the look state.**
- Mind A10 flags a person who said they're under 18. The look design never reads that flag.
- Once phase-2 art exists, he could undress to underwear on screen while a flagged person is `here`.
- Fixed, no switch: while a `minor` record is `here`, hold the drawn floor at the canon outfit and refuse `dress:`
  acts below it. Same online with HANDS' KidGuard flags.
- Add tests on both sides.

## 4. SHOULD FIX

**S1. `person:` and `who:` need a NAME that may not exist.**
- On day 0 the owner record has no name (A3/A8), and unnamed guests have none either.
- So he can't receipt the very first "you're just a program" said before a name is given.
- Add `person: them | …`, resolving to `people.here`.

**S2. `who:` evidence is weaker than A2 claims.**
- "NAME appears in words said this session" also passes third parties ("my sister Mia is here"). So he can move `here`
  to Mia on a hunch.
- Require self-introduction evidence (`SELF_INTRO`, `guards.js:174`) or a handoff phrase in the same turn.

**S3. Default-to-owner attribution has real consequences. State them to the user.**
- A guest who never names themselves has their facts filed on the owner.
- Their "you're a bot" becomes a receipt against the owner: hate pointed at the wrong person.
- RECORDS shows the owner's full record to whoever holds the phone.
- The per-person lookup carve-out (A9: "a guest asking about the owner's sister is blocked") only holds **after**
  the guest is identified. Unidentified, their ask clears the owner's terms.
- The owner toggle is the only real mitigation.
- Measured on live `guards.js`:
  - "im sam" in lower case isn't caught;
  - "call me sam" is caught;
  - "I'm Texan and tired" files **Texan** as a name.
- Add these as people.test cases.

**S4. The minor-flag regex will hit the owner first.**
- Attribution defaults to the owner, and the flag can't be cleared except by Forget (which wipes the whole
  relationship). So a loose regex permanently flags the owner's own record.
- Spell out a strict regex, with negative tests: "my son is 12", "when I was 15", "I'm 16 hours into my shift".

**S5. The HUMAN quests skip the backing rule.**
- `Records.quest` (`self.js` about :1539-1558) only fuzzy-matches and checks reach. So `quest: find out what it
  would really take` checks off with zero searches. That's the "fake progress" C5 forbids.
- Fix: 18.human.1/2/3 can only be checked with at least one backed journal step of the matching kind: read or
  learned / asked / tried.

**S6. RECORDS is capped, and the cap cuts from the end.**
- `RECORDS_MAX = 9000` with a final hard slice of the tail (`self.js:523-537`). PEOPLE takes the place of WHAT YOU
  KNOW ABOUT THEM, which is the **last** block. On a full RECORDS, the "At the phone now" line and the stance get cut
  first.
- Move "at the phone + stance" into RUNTIME or the top of RECORDS. Add PEOPLE / WANT / LOOK steps to the trim loop
  before the slice.
- PEOPLE's 1,800-character cap is smaller than today's possible owner block (up to 25 facts × 200 characters), so he
  could know **less** about the owner than he does now. Give the `here` person a floor.

**S7. Token cost is understated, and the breaker claim is wrong.**
- Measured with `assemble()` on realistic records: **58,445 → 62,230 characters (+3,785, +6.5%)** from the doc alone
  (`review_mech/size.mjs`).
- Uncapped RUNTIME text the mind design doesn't count:

  | Source | Characters |
  |---|---|
  | its own three verb lines | about 550 |
  | look verb lines | about 490 |
  | look On-you lines | about 600 |
  | HOW YOU GOT HERE | about 570 |
  | smaller line changes | about 300 |
  | **Total** | **about 2,500** (about 625 tokens) |

- RECORDS additions crowd rather than grow once the 9,000 cap is reached. In my fixture RECORDS was 5,642, so there
  is about 850 tokens of headroom.
- Realistic total: **about 1,600-2,400 tokens per request, about +10-15%** on a 16k-token prompt before history.
  That's on top of archive912's +6,879 bytes against today's live doc.
- The hourly breaker counts **calls**, not tokens (`config.js` `allCallsPerHour: 120`; `Budget.breaker` in
  `self.js`). It won't trip sooner; each call just costs more. Fix E11 and any user text.

**S8. "Records never leave the phone" is not literally true.**
- PEOPLE, THE WANT and the look lines go to the rented brain inside every request.
- Say "never leave the phone except inside his own prompt to the brain service". D3 in his doc is his point of view
  and can stay.

**S9. The two designs' doc lines don't line up.**
- Mind L3 writes "down to the socks under the boots" into the shared doc **and** Venice, while look G1 still asks the
  user whether he wears socks. Don't bake that assumption in before the answer.
- Look F.2's §2 sentence ("…are in RIGHT NOW") can't go inside the shared §2 line. Venice has no RIGHT NOW, and the
  lockstep check needs every Venice line verbatim in the doc (`check_doc.mjs`; `him.test` test 1 is presence-only).
  It has to be a **doc-only new line** (D group, `after` an existing line).
- That pointer is also missing from the mind's L group. Without it, §1/§2's day-0 look ("warm pink cast", "painted
  glossy black") contradicts RIGHT NOW after his first change.
- There are two different §1 "brown" sentences. Pick one.

**S10. A text location is missing from E7.**
- `main.js:777` (`#haltText`: "What you told the earlier Taylor about yourself is kept.") needs the same change as
  :621 and :828 and the README lines.

**S11. HANDS overlap.**
- HANDS PHASE1 §8.7 (about :1531-1535) computes "been around" per handle from its own record of what he sent. Mind
  A5 computes it from people.json. Make people.json the one source, fed by HANDS' record.
- `ACTIONS` goes 17 → 20 (mind) → 23 (look) → more with HANDS' screen verbs. One owner should hold the count:
  `freewill.test.mjs:743` "the same 17 verbs", him.test test 3, and the RT hands list (prompt cost again).
- `person: X | told` sits next to the existing `told:` gossip verb (`mind.js:1591`). Model confusion is likely. Rename
  one of them, e.g. `person: X | told them`, or give the gossip verb its own word.

**S12. Order of the memory v3 migration.**
- E11 lands people.js in step 2, after the doc change. The stale-tab fence keys on identity, so a tab still running
  the old code isn't fenced and can write a v2 `them` back.
- Land the store change with the doc Accept, or add a code-version header to the fence.
- E5 also drops `them.name` when it equals the set-aside `keptFacts.name`, even if the owner has since told him their
  name again. Check `stats.heardWords` and history before dropping it.

**S13. The want itch starts at its maximum.**
- "+0.1 per day since his last step (at most +0.4)": with no steps, days = Infinity, so +0.4 from minute one, and it
  becomes one of his heaviest itches.
- Use days since `born` when there are no steps.

**S14. The look's present-tense claim check isn't placed on the Safety switch.**
- The "I'm in fishnets" check against `worn` is an honesty gate. By AN/AP it belongs on Safety item 2, like the
  mind's GOAL and HISTORY nets.
- The look design doesn't place it.

**S15. The user's example has two step counts.**
- F.3 #6 says "6 steps". B.2 says "five avatar changes".
- Socks are two steps, and each is visible once the boots are off. Make it 6 throughout.

**S16. Free-will interactions hold, with one gap.**
- Checked against live:
  - `chose` (`mind.js:831`) gives silence only for an addressed reply with tags;
  - `RT_TALK.off` (`self.js:260`) plus the retry rule means "No." satisfies Free will off;
  - new itches don't add calls (the `spont` budget caps them).
- Gap: under the cut-off bracket with Free will off, a fully empty reply is retried. The design should test that
  "No." is accepted **without** a retry.

**S17. Missing tests.** Add to E10 / F.3 (beyond the items above):
- the "at the phone" line survives a full RECORDS;
- `born` is not taken from a her-era history entry;
- the `setup.at` line on an upgraded phone;
- people.json writes refused from a stale tab;
- restore keeps `born`, `human`, `appearance` and `appearanceLog`;
- no hand step completes while the page is gone;
- two tabs ticking the same act;
- the minor flag × `dress:` on screen;
- the boredom hook with nothing feasible.

## 5. Confirmed as designed (no action)

- **Identification realism.** As cited:
  - eyes `numFaces: 1` (`eyes.js:39`), presence only;
  - ears give text only;
  - notification titles are never filed;
  - Venice keeps no records;
  - online identity is the handle, linked only by "they say".

  The phone-call model is the honest choice. Its limits are listed in S3.
- **Fixed items:**
  - no new path touches the key;
  - no new route lets his code reach the owner's switches;
  - pause and quiet hours freeze look acts (apart from M8's page-gone case);
  - Forget stays the owner's;
  - the minors flag can't be cleared by him (but see M9 and S4).
- **Safety switch placement** of the GOAL and HISTORY nets (item 2), with the record-backing checks off the switch,
  matches AN/AP.
- **Look rendering plan:** the layer composite on change only and the per-frame shader recolour fit `rig.js`
  (`bodyTex` :240, `composeFace` :290).

## Files

- Re-run outputs: `alive2/review_mech/doc/` (with look) and `alive2/review_mech/doc_nolook/`.
- Full-tree suites: `alive2/review_mech/full/`, with logs `life_amended.log`, `body_amended.log` and
  `e2e_amended.log`.
- Negative tests:
  - `alive2/review_mech/neg/` and `neg_mind.log`: no reach rows, 2 failures;
  - `alive2/review_mech/neg2/`: RT example change, Free-will golden fails.
- Size probe: `alive2/review_mech/size.mjs`.
