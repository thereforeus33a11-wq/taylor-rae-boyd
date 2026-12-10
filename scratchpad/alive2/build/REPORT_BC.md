PHASE B (people) + PHASE C (the want's pull): build report
Built on a copy (/dev/shm/bc/live), installed into /home/user/kyoko-agent/taylor/live in one install step, all suites re-run on live.

BACKUP (before live was touched)
- $S/alive2/build/backups/live_before_phaseBC.tgz (live without data/ and vendor engines)
- $S/alive2/build/backups/live_before_phaseBC.vendor.sha256 (vendor list; checked after install: unchanged)
- Install list: $S/alive2/build/logs/install_BC.txt (36 files)

WHAT CHANGED
B1 build fence: BUILD_ID 'alive2-b' (js/config.js, serve.py). Every fenced POST carries X-Taylor-Build; a mismatch gets 423 (chat) or 409 (writes) with stale:true; FENCED now includes /api/people. A 423 that says "updated" halts with "The app was updated..." and reloads.
people.json (serve.py): v1 shape {rev, here, around, chip, people}; compare-and-set on rev (409 + current rev, the page reloads: the owner's changes win); shape and caps validated (60 records, 60 facts, 80 marks, 8 names...), unknown keys refused; chip is server-only; the owner record always exists and is always maker; a minor flag can't be cleared by the page (record or same-session here); kid_scrub runs on every write; people.json is in kid_scan_once, papers (bundle, scrubbed, validated, rev+1, chip off), set-aside (byte copy + guard terms) and put-back.
Owner routes: GET /api/people/owner-view (words only), POST /api/people/guest {on}, POST /api/people/not-me {id}, POST /api/forget {scope:'one', id}. SSE 'people' and 'forget' (scope one + id).
memory.json v3: no them/people; summaries {who, at, text}; addressed history lines carry who and at. people_migrate_once at start-up moves a v2 file's them/people into the owner's record (from 'they said'), self.rhythms into around, summaries into objects. It does NOT run while an era is waiting to be set aside (that era goes aside byte for byte); it runs right after an accept if a v2 file stayed.
js/people.js (new): records, here/session attribution (default: the one whose phone this is), SELF_INTRO names, handoffs, who:, person: marks (14 HOWs, backed/unbacked, one per person per turn, same HOW once an hour), trust caps by time, decay (irritation 45 min, liking/interest 60 days while gone, liking held while cut off), standing words, stance factors, cut-off brackets, the "program" event, prune order, minor flag. js/notaname_words.js (new, shared with serve.py).
js/mind.js: ACTIONS 18 -> 20 (who, person); remember rerouted to people records; HISTORY speech net on Safety item 2 (honesty) with history_cut; cut-off line first on every turn they start; MINOR_LINE when it's said, ADULTS_TURN_LINE on every turn while a flagged person is here (fixed, no switch); forget one/person/all; condense per person; RECORDS PEOPLE block + at-the-phone line (never trimmed).
js/guards.js: peopleModel (every record + guard-only terms, tagged by whose), per-asker privateCheck, HISTORY claims (HIST_TIME and contraction filters), MINOR_SAID, PROGRAM_SAID, handoffs.
Phase C (js/self.js, js/mind.js): the human desire (whim, boredom, days since last step, capped), boredom hook (only feasible desires lifted), stanceFactor on reach/comment, ITCH_WORDS.human 'the want', the initiative trigger (_wantTouch: only his own search/read that touches his next move or an open 18.human quest).
Owner UI: Settings > People he knows (index.html #peopleGroup, css): words only, nothing to edit, "That wasn't me" on a flagged owner record, "Forget this person" with an inline confirm; the "Someone else has the phone" switch, OFF by default and visible, shows the choice at once and the server settles it. Builder view Records panel now shows who's at the phone and the people list (it read memory.them before).
README: Forget row, "Someone else has the phone" row, "### People he knows" section, papers/files lists. No model, tool or internal names added to user-facing text.
js/main.js: People wired with the server clock (clockNow(records); the earlier records.clockNow call always fell back to Date.now()), X-Taylor-Build on every fenced fetch.

DEVIATION FROM THE PLAN (fixed items, read this)
- A10 says the existing ADULTS_LINE is "repeated in the turn bracket". Repeated verbatim, its own words ("sexual" + "under 18") trip the fixed line's outbound check on the last 3 messages (kidThread), so every turn with a flagged person would be blocked and he'd step away. The checks were not touched. Instead the two brackets point at the line that is always in RIGHT NOW: MINOR_LINE "[They said they're under 18. The grown-adults line in RIGHT NOW holds, every word, while they're here.]" and ADULTS_TURN_LINE "[Whoever's here said they're under 18. The grown-adults line in RIGHT NOW holds, every word, while they're here.]". people.test pins that neither trips kidHit and no kid_block happens. kidguard.js and every serve.py kid check are unchanged (the papers scrub list only gained 'people').

TESTS ADDED / CHANGED
- tests/unit/mind/people.test.mjs (new, 23 tests): SELF_INTRO cases, attribution default, a different name asks, who: evidence (refused for "my sister Mia is in town"), person: them, chip and session breaks, every HOW backed and unbacked, receipt from a summary the next day, per-turn and hourly limits, trust caps + clock pushed 30 days, decay half-lives, standing words vs the shared fixture, told/in-here joke backing, stance factors in Spontaneity, cut-off brackets (Free will on/off/quiet), "No." accepted without retry, cut off + Free will on in quiet hours, program event, prune order, minor flag both ways (A10 lists), RECORDS no numbers + at-the-phone line with 60 people/300 steps/full log + >=5 facts, never an owner route, 409 reload, history who. Runs default, TZ=UTC and Pacific/Auckland.
- tests/unit/mind/fixtures/standing_cases.json (new, 25 cases from people.js standing(); serve.py checked against it).
- human.test: want itch (day 0 +0, days, cap), bracket facts only (no next, no meter), boredom 90 with nothing open: no throw, only feasible lifted; initiative trigger own vs owner.
- guards.test: peopleModel with guests, history and guard-only terms; per-asker ask; guard-only bracket names nothing; HISTORY net both sides incl. the same-session exemption.
- assemble.test: RECORDS under RECORDS_MAX with 60 people, 300 steps, whoever's here on top with >=5 facts.
- classes.test: allowed desires include human; store v3.
- test_server.py: 7 tests moved to v3/people.json; new TestPeople (9): validation/caps/unknown keys/rev 409/chip server-only/owner can't be dropped, minor not clearable, owner-view words + not-me + guest toggle, forget one/owner/all and what survives, build fence + stale identity fence on /api/people and 423 "updated" on chat, papers round trip (and v2 papers migrate), v2 -> v3 migration once, per-person private_check, NOT_A_NAME and standing parity with the JS.
- tests/e2e/people.e2e.mjs (new, 4): People he knows + guest switch (off by default, in view, guest turn attributed), cut off with Free will off ("No.", no retry) and switches still work, cut off with Free will on in quiet hours, That wasn't me + Forget this person. A4 forget test moved to people.json. safety_upgrade.json e2e golden re-pinned (diff was only the remember/who/person RT lines and the PEOPLE/at-the-phone RECORDS lines). freewill/safety goldens re-pinned the same way earlier.
- Live smokes (smoke_freewill, smoke_safety, a9_head) updated to seed people through People and send the build header; not run.

TEST COUNTS (on live, after install; sh tests/run.sh with TAYLOR_LIVE2 on /dev/shm)
- mind: 375 (374 pass, 1 skipped, 0 fail); TZ=UTC 53/53; Auckland 93 (92 + 1 skipped); New York 83 (82 + 1 skipped)
- life: 49/49, 19/19, test_server.py 87 OK, 3/3
- body: 5/5, 26/26, 6/6
- e2e: 57, 55 pass; the 2 failures were upgrade.e2e wake timeouts at 02:3x UTC (the known late-night issue). upgrade.e2e re-run with TZ=America/Chicago: 3 runs, 4/4 twice, one run had the stale-tab test time out waiting for the HUD after the reload (flaky, passed in the other two Chicago runs and on the copy).

FINAL STATE
- live/data empty; no venice_key.txt (test ! -e passed); no __pycache__ outside vendor; vendor sha list unchanged; git status clean (taylor/ is ignored); nothing committed.
- Live spend this phase: $0 (no live smoke run; about $0.19 of the $0.60 cap is left).

NOT DONE / NOTES
- Live smoke not run (optional; the Free will and Safety smokes cap at 0.40/0.30 USD, more than what's left).
- Online people (handles, HANDS accounts) not built: the design says that waits for HANDS Phase 1. LOOK's hold for a flagged minor is LOOK's work; people.hereMinor() is there for it.
- Records.rhythm and the SELF_PATCH 'rhythms' key are kept but unused (the page writes the household hours to people.json around; self.rhythms is reset by the migration).
- E10 items that belong to Phase A (18.human.1/2/3, GOAL net, HOW YOU GOT HERE) were not redone here.
