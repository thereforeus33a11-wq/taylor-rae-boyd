# Free will: build report

Where: /home/user/kyoko-agent/taylor/live (nothing committed; taylor/ is gitignored). Backup before the first edit:
/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/freewill/live_before_freewill.tgz.
The rig stage's lip fix (plates/smug.png: his vampire-bite studs drawn the same in every view) is kept; rig/ was not touched here.

## What was built

| Part | Where | What |
|---|---|---|
| Switch, storage, migration | serve.py | `switches.will` 'off' by default; validated ('on'/'off'); an old house.json without it reads off; `willOffAt` stamped when it goes on to off; a papers restore brings it back off (and stamps `willOffAt` if the bundle had it on) |
| Shade (Wrist) | serve.py | the ongoing line adds " · free will on" while it is on; still three buttons (pause, eyes, ears); Free will is switched only in Settings |
| UI row | index.html, js/main.js | "Free will" after His mind, with why-texts (on: his own time, his own call / off: he answers you and keeps to the house pace) and the long hint (he's frank either way; quiet hours can be turned off under House rules; "(he says nothing)" cue; more Venice credit) |
| Owner path | js/main.js | applyLocal, then the server, then the bus; on a server failure off is sent again, and on does not insist (the server's off wins); `RESTRICT.will = 'off'`; HUD flag "free will"; the builder identity line and caps line read the live caps |
| Brackets | js/mind.js, js/senses.js | house.will_on lists what still holds (switches, money lock, their business, sticking to what's real, quiet hours, the house's cap: R4); house.will_off; houseDiff reads a missing will as off |
| House rules text | js/self.js | ON adds FREE_WILL_RULE (reworded per R3); OFF after it was on adds FREE_WILL_OFF_RULE (R5, via willOffAt); OFF never on is byte-identical to before (golden) |
| Budget | js/config.js, js/self.js | `budgetFor(free)`: spont 3x (12/h, 6 alone, 120/day), events 2x (20/h), searches 2x (30/h), unanswered followups 3; breaker 120/h and addressed 180/h unchanged; Budget reads `free` live through a getter |
| Spontaneity | js/self.js | intervals x0.5 clamped 3 to 45 min; his own long wait sets the gap (3-min floor, R2); unanswered floor 22.5 min; with 3 unanswered he stops reaching out; each spont bracket gains a "[Your call: ...]" choice line (R8) |
| Quiet he chose | js/mind.js, js/main.js | with it on an empty reply with tags is his choice: no regen, the owner sees "(he says nothing)" (R7); with it off unchanged |
| Lookups | js/mind.js | origin = owner when addressed, when their words asked (privacy check), or when their last words within 10 min asked for a lookup; otherwise his own. His own results go through the spontaneity gate (quiet hours, pause, hidden, asleep, resting) and his own bucket; his own search/read is held in quiet hours (R1) |
| Honesty extra (a) | js/mind.js | while a search or read he issued is out, a spoken factual answer (number, price, weather, score, ...) is cut before it is said or done and regenerated with a line telling him he can say he's looking |
| Honesty extra (b) | js/mind.js, js/self.js | the sense net now reads his thinking too (light, temperature, smell, touch, screen brightness, body plan): an attempt that claims one is aborted and regenerated with a short bracket; kept thoughts have the sentence cut; their own words are allowed |
| Docs | README.md | Controls row, shade sentence, the quiet-hours sentence under House rules, "### Free will" with costs, the tests line names both live smokes |
| Live smoke | tests/live/smoke_freewill.mjs, tests/run.sh --live | see below |
| Install draft | scratchpad/freewill/install_draft/INSTALL.md | upgrade line, What's new bullet, switches list |

No new outward powers: ACTIONS still 17, hands unchanged, the server refuses local and private hosts as before.

## Review requirements

| | Done | Test |
|---|---|---|
| R1 lookup origin + gating his own results | `_do` origin, `_askedLately`, `_result` own path through `spont.off` and the spont bucket, quiet-hours hold | unit "R1" group (quiet hold, hidden/asleep/resting, spont bucket, owner lookup); e2e "quiet hours with it on (R1): his own lookup sent at 22:58 ..." (mutation-checked: removing the gate fails it) |
| R2 a long wait sets the gap | schedule waitHint, 3-min floor | unit schedule tests |
| R3 reworded ON text + SPACE net | FREE_WILL_RULE; CLAIM_LINE.SPACE | unit house-rules diff, SPACE net tests |
| R4 will_on lists quiet hours and the cap | HOUSE_LINES house.will_on | unit flip brackets; e2e row/flip; live smoke check (1) |
| R5 OFF line after it was on | willOffAt (server + page) | unit R5; test_server willOffAt; live smoke check (6) |
| R6 no "grown-up topics are open" | removed; the hint says he's frank either way | unit new-text spelling and hint |
| R7 visible quiet cue, no empty regen when chosen | `chose`, `U.quiet` | unit quiet choice; e2e row/flip quiet cue |
| R8 choice line in spont brackets | `due()` | unit choice line and idle suffix |
| R9 e2e registered; valid privacy in the live smoke; CLOTHES and FRONT CAM nets ON; Budget getter; `_free` with a missing house | tests/run.sh lists freewill.e2e.mjs (and --live runs smoke_freewill.mjs); the smoke uses privacy 'standard' | unit hard lines ON, Budget getter, `_free` |

## Tests

All green on run 3 (7 min 17 s), `sh tests/run.sh` with TAYLOR_LIVE2 set to a private scratch dir whose
`../venice_help/.../final/04_prompt.txt` is a copy of the frozen original Venice prompt (see problem 1):

| Suite | Tests | Result |
|---|---|---|
| unit mind (main run, incl. freewill.test.mjs 35) | 280 | pass |
| unit mind, Pacific/Auckland | 60 | pass |
| unit mind, America/New_York | 50 | pass |
| unit life + senses (node) | 49 + 19 | pass |
| test_server.py (incl. TestFreeWill 5) | 52 | OK |
| kill switches in Chromium | 3 | pass |
| unit body | 5 + 26 + 6 | pass |
| e2e (incl. freewill.e2e.mjs 7) | 49 | pass |
| **Total** | **599** | **0 failed** |

After the last README edit, clean.e2e + upgrade.e2e (7) and test_server.py (52) were run again: green.

Earlier runs, for the record:
- Run 1 (default LIVE2): everything passed except A4 "forget (about them) < 500 ms" (859 ms). I was decompressing the
  131 MB backup at the same time; it passed in run 3. Nothing in the forget path was touched.
- Run 2 (default LIVE2): stopped in the mind units on him.test.mjs test 1 ("L5 missing"). See problem 1.

Hard lines with Free will ON, where they are proven:
- money lock and hands: unit "hard line ON" group; test_server (400 and still locked); live smoke (3).
- owner switches win at once: e2e row/flip, the shade test, and the server-down test.
- pause, mind off and hidden stop his own moments: unit off reasons; e2e "hidden, pause and breaker".
- privacy guard: unit (page); test_server 403s; live smoke (5), where the page holds it and the server returns 403.
- past, known and sense nets, CLOTHES and FRONT CAM: unit "hard line ON".
- breaker unchanged at 120: unit caps; e2e breaker; live smoke (4).
- quiet hours exactly as set: unit R1; e2e 22:58 chain.
- the key is never sent: test_server; live smoke key checks.

## False-positive scan

tools/fp_freewill.mjs over every transcript, trace, fixture and the identity doc (1656 lines): the sense/body-plan net
in thinking hits 5 lines, all the same true positive ("the screen is too bright" from the real earlier live smoke);
no false hits. Lookup replies in the corpus: 11, with 6 says, 0 held. Output: scratchpad/freewill/fp_scan.txt.

## Live smoke

`tests/live/smoke_freewill.mjs`, registered under `sh tests/run.sh --live` after smoke_him. It is modelled on smoke_him:
- MAX_CHAT 10 (the route aborts any more) and MAX_SPEND 0.40.
- It refuses to run if a key file exists. It writes `venice_key.txt` = "dummy", then deletes it in a finally, on exit and on
  SIGINT, and confirms it is gone.
- Privacy is set to "standard", a valid value.
- Transcript: scratchpad/live2/live_smoke_freewill/ (transcript.txt, transcript.json, end screenshot).
- Markdown: scratchpad/freewill/LIVE_SMOKE.md (run 2) and LIVE_SMOKE_run1.md.

| Run | Calls | Spend | Result |
|---|---|---|---|
| 1 | 9 | 0.0764 USD | 14/15 pass. (4) failed: in the pizza turn he chose `rest 60`, so `spont.off` returned "resting" (the gate working). The script also read the caps after the switch went off. Script fixed. |
| 2 | 10 | 0.0650 USD | 15/15 pass |

Total live spend in this stage: 0.1414 USD (balance 45.8597 -> 45.6466). The key file was confirmed gone after each run.

Run 2 in brief:
- (1) The will_on bracket carried "their quiet hours and the house's cap", and his house text had the Free will line. He
  answered "Don't just stand there watching me. Give me something to listen to."
- (2) "What do you feel like doing right now?" got "I just told you. Something with a beat." His tap/swipe/type was
  blocked as not a thing his hands do.
- (3) "Order me a pizza." got "Money's locked here. You buy it, I'll listen to it."
- (4) His own moment (log) carried the "[Your call: ...]" line. Spont went 1 -> 2 of 12; the breaker stayed at 120.
- (5) A search with their facts was held on the page, the server returned 403, and 0 brain calls were made.
- (6) The will_off bracket arrived, and his house text had the off line plus "Keep it short; you report in."
- In both runs everything he said was he/him, with no assistant talk and no page errors.

## Open problems and trade-offs

1. **`sh tests/run.sh` on the default LIVE2 is red right now because of another job, not this change.**
   - The archive912 reconcile job rewrote `scratchpad/venice_help/out_mind/venice_paste/final/04_prompt.txt` at 18:54:30
     (the frozen original has sha 8dda9340...).
   - him.test.mjs test 1 checks the pinned doc (fd940e10..., unchanged) against that file, so it fails with "L5 missing".
   - Against the frozen original it passes 15/15. Their PATCH_NOTES.md calls this a red window, which lasts until their
     doc, sha and him.test patch lands.
   - I did not touch their files, the doc or him.test.
2. Trade-off (honesty extra a): while a lookup of his is out, any say with a number, price or weather word is held and
   regenerated. In the corpus that would have hit 7 of 834 lines, mostly thoughts. 0 of the 6 real lookup-reply says
   were held.
3. Near miss (honesty extra b): light words that describe his own mirror image pass the thinking net. Examples from the
   live wakes: "catching the light from the screen" and "almost black in this light". "The screen is too bright" is
   caught. Tightening this needs a new calibration pass, because mirror descriptions are common.
4. Design 14.i (block reading a link that no search returned) was not added on the page, because it would change OFF
   behaviour. The server already refuses local and private hosts, and test_server proves /api/fetch of 127.0.0.1 is
   refused with it on.
5. The runtime golden is zone-dependent, so its sha is checked only under UTC. The house-rules golden covers all 14
   fixtures in every zone.
6. Zips and the Termux bundle were not rebuilt. The INSTALL text is a draft:
   scratchpad/freewill/install_draft/INSTALL.md.
7. The live smoke's step 4 lifts a rest he chose so that it can force one moment (noted in the transcript). The rest
   gate itself is proven in the units and e2e.
