# Rolling phone updates: update 1 and the updater (10 Dec, plan)

Owner, 10 Dec: "cant he be on my phone and you still make updates to him? I can just update him with what you got so
far, no?" Ruling (DECISIONS GC): yes. The 9 Dec install stays on his phone, and each verified piece goes on top of it
as an in-place update. His memories, people, day 0, diary, aging ledger, settings and switches survive every update.

Paths used below:
- `S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`
- `LIVE` = `/home/user/kyoko-agent/taylor/live`, the 9 Dec install
- `W` = `S/hands_build/work/app`, the hands slice 1 working tree
- `HB` = `S/hands_build`

Facts were checked at 08:35-08:50 UTC on 10 Dec. Lines marked "(checked)" were run or read for this plan.

---

## 0. In short

- **Update 1 carries three things:**
  - the updater, which comes in whatever zip ships first;
  - his mind depth pass (MIND1, built on LIVE's code), once its blind A/B passes;
  - his new look, h21_B clothed (DECISIONS GF), in his current phone body (body2d), once the chest build and the cut pass.
- **If one of the two is late, the other ships alone as update 1** and the late one becomes update 2 through the
  updater. He doesn't wait for the slower piece.
- **Nothing from hands slice 1 ships before H29.** That covers H1a, H1b, H4, H5, H6 and H10, and the open lanes H2, H7,
  H8, H9 and H11.
  - H3's two Free-will fixes are the one exception. They are already inside MIND1's `js/mind.js` and `js/guards.js`,
    which is exactly what DECISIONS EC planned.
- **MIND1's status:** verify round 2 is running, with no verdict yet. Its e2e run under load (about 25) is red at A4
  (pause, forget, papers), at look 2 and 6, and at people 1, 2 and 4. The A/B, the raters and the ship copy haven't
  started (§1.3).
- **Before anything ships,** the fixed-line e2e must pass on a quiet machine on the exact tree that ships. Those are
  people 2/4/5/6, look 2/6 and handoff 1, plus the rest of the e2e suite (§2.3, gate G2).
- **The updater is one command in Termux:** `sh ~/taylor-live/update.sh`. It checks the zip, stops him, backs up the
  code only, swaps the code, restarts him, checks him, and rolls back by itself on any failure. It never opens his data
  or the key file (§4).

---

## 1. What his phone has, and what has been verified since

### 1.1 The 9 Dec install (LIVE)

- **What the owner has:**
  - `S/phone_swap/zips_alive3/taylor-live.zip`, the slim zip: 16,511,450 B, sha256 `fc27988e…6e21a51`, 306 files plus
    the empty `data/` entry;
  - INSTALL.md. The full zip, `3ef4e916…`, has the same code plus the 7 engine files.
  - zipcheck: `differs_from_live: []`.
- **Build:**
  - `BUILD_ID = 'alive3-a'` in both `serve.py:102` and `js/config.js:70`;
  - identity file `persona/Taylor_ID.txt`, 52,742 B, sha `cf7c7675…3d87f`;
  - the rig is `taylor-him`, with the soft chest, 54 layer parts and `torso_under` / `lower_full` as `slot` (no art
    under the tee or the jeans, so those stay on; `js/appearance.js:159`).
- **Contents:**
  - alive3: his closed life and texts, what he feels through the phone, the A-moves of his hands (buzz, torch, link,
    share), the Permissions page and the money cap of 0.50 USD a day;
  - Main brain, the 52,742 B identity file, body2d with dress acts, Safety, Free will;
  - the DK fixes (the minor flag saved at once; the kit hook).
  - Suite at install: 1179 tests, with 1 known failure that only happens when a key file is present (safety.e2e:284).
- **LIVE is unchanged since the 9 Dec checksum list (checked).** All 281 code files match
  `HB/notes/LIVE_sha_before.txt` byte for byte (`S/phone_update1/work/live_now.sha` vs `S/phone_update1/work/live_before.sha`).

### 1.2 Hands slice 1 packages merged into W (`HB/notes/merges.log`)

How to read the columns:
- **Visible:** whether the owner can see it on his phone.
- **Gate:** what holds it off.
- **Alone on LIVE?** Whether it could ship on top of LIVE without the rest of slice 1 (H29 = slice 1 install).

| Pkg | Merged (UTC) | Files (non-test) | What it is | Visible? | Gate | Depends on | Alone on LIVE? | Test status |
|---|---|---|---|---|---|---|---|---|
| H3 | 00:56 | `js/mind.js`, `js/guards.js` (+ lead's w1b narrowing of `CHECKABLE_ASK`) | Free-will item 1: the quiet cue only when he chose quiet. Item 2: he doesn't answer a checkable ask before he looks it up | **Yes**, in his turns (mostly with Free will on) | none (mind logic) | nothing new | **Yes, and it already ships inside MIND1's copy of these two files** (MIND1's lane started from W after H3; its `guards.js` = W's, checked) | verify r1 PASS; gate w1a full suite 1234/0 fail |
| H4 | 01:50 | `hands/motor.py` | his hands' motor (timing, settle, hesitation) | no | no routes (`ROUTES = ()`) | H0 `hands/` skeleton, H12 | only with H29 | verify r2 PASS |
| H1a | 04:23 | `serve.py`, `hands/caps.py`, `hands/pair.py`, `hands/safety.py`, `hands/pairwords.txt` | house hands keys (`switches.hands`, screen, style, addons), the new Safety items, owner pairing (`serve.py --pair`) | barely (server side; the rows are H2/H23) | `switches.hands` off by default | H0 skeleton, H2 (BUILD_ID flip to `hands1-a`, request `js__config.js.md`) | only with H29 | verify r1 PASS |
| H1b | 05:45 | `serve.py`, `alive/__init__.py`, `alive/lease.py`, `alive/phonehands.py` | the hands mount, one gate, prefix fences, **CSP by path**, Forget everything and papers wires | no, but it touches live paths: headers, Forget, papers | partly fenced | H1a, H0 | only with H29 | verify r1 PASS |
| H5 | 05:47 | `alive/spend.py` | the hands meter inside alive's spend book | no | none | H1b | only with H29 (it touches the closed-life money cap code and adds nothing alone) | verify r2 PASS |
| H6 | 07:18 | `hands/style.py`, `js/style.js`, `css/his.css`, `space/*.json/css`, `vendor/fonts/` (10 woff2) | his style core (fonts, chips, contrast) | not until H13/H15 show it | `switches.style` | H0, H13/H15 | only with H29. Note: `vendor/fonts/` is new and must be in the zip (it isn't one of setup.py's 7 engine files) | verify r1 PASS |
| H10 | 08:28 | `js/body.js`, `js/bodies/{api,body2d,presence}.js` | phone posture (`setPhone`, `lookUp`), `snapshot()`, mirror labels (MIND1's request) | the labels change what his mind reads in the mirror; the posture is unused | nothing calls `setPhone`/`snapshot` until H14/H15 | MIND1's request | technically yes (his frames off the phone are byte-identical, proven), **but hold for H29**: MIND1's A/B is run without these labels | verify r1 PASS; its should-fix items go to H10's owner (GC); **the e2e warning below** |

- **Still in lanes, not verified and not merged:** H2 (page foundations), H7 (sandbox), H8 (space; must-fix in fix), H9
  (phone settings; must-fix in fix) and H11 (KidGuard on hands; suite unproven). None of these can ship.
- **H10 verifier's warning** (HB/notes/H10.md, "Verifier notes"):
  - These tests failed under load (15–43) in both W and a W-minus-H10 copy: people.e2e 2, 4, 5 and 6; look.e2e 2 and 6;
    handoff.e2e 1.
  - What they cover:
    - people 2: "cut off, Free will off: … the owner's switches still work";
    - people 4: "That wasn't me … Forget this person";
    - people 5/6: "the flag is the other half: 'I'm 15' … he steps away and nothing reaches his brain", Safety on and off;
    - look 2: "two tabs: … never takes it over";
    - look 6: "a3fix round 2: an ordinary save stuck in flight does not hold the flag back";
    - handoff 1: "the runner holds him … the page takes him back".
  - These are fixed lines: the minor flag, owner switches, one-mind-at-a-time and Forget. They must pass on a quiet
    machine before anything from W ships.
  - The same files exist in LIVE's tests, and MIND1 changes `people.js` and `mind.js` (cut off, Forget). So update 1
    needs the same quiet-machine pass on its own tree (§2.3 G2).
- **A harness bug for H25:** `startServer` can throw "serve.py did not start" under load and leave a serve.py running,
  which hangs the node test (freewill.e2e hung 29 min). Kill the process when the start fails.

### 1.3 The MIND1 depth pass: exactly where it stands

Sources:
- workflow `wuqabnjf1` / `wf_fbb0d154-53e`, its journal
  `~/.claude/projects/…/subagents/workflows/wf_fbb0d154-53e/journal.jsonl`;
- `S/mind_depth/BUILD_A.md` and `BUILD_B.md`;
- `S/mind_depth/verify_r2/`;
- lane `HB/lanes/MIND1`.

| Step | State |
|---|---|
| design (mechanics, voice), SPEC_DEPTH.md, review | done (02:26–02:59) |
| build A (mechanics), build B (voice and depth) | done in lane MIND1 (03:30, 04:59) |
| verify r1 | **fix**: 2 must-fix (`_spontCtx` had `minor` twice so W's old key won; a topics test proved nothing) + should-fix |
| fix r1 | done (05:29–08:08), BUILD_B.md "Fix round 1". Its merged suite had 4 timing reds at load 16–44, matched on the pre-fix tree under the same load. "Not done: a clean full-suite run at normal load." |
| **verify r2** | **running since 08:08** on W + the lane (`S/mind_depth/verify_r2/`), at load about 25. No verdict at 08:50. Its suite tail (`suite_tail.log`) has these reds so far, being triaged: <br>- e2e A4 #13 pause, #14 forget, #17 papers; <br>- look "two tabs" and "a3fix round 2" (= look 2 and 6); <br>- people "Settings > People", "cut off, Free will off" and "That wasn't me … Forget" (= people 1, 2 and 4). These are the same fixed-line files as H10's warning; <br>- one hands check ("vendor/fonts … is no link", a tree-layout check in a copy with linked vendor); <br>- one body GPU compose check ("his layers, pieces off"). <br>Some or all may be load reds; none is proven either way |
| verify r3 + fix r2 | available if r2 says fix (the workflow allows 3 verify rounds) |
| live A/B (≤1.00 USD), 3 blind raters, score against the pre-registered bar (EC) | **not started**; one improve round and a second A/B are allowed |
| merge into W, then the phone ship copy `S/mind_depth/ship/live` + `ship/INSTALL.md` | **not started**; runs only on an A/B pass |

**What MIND1 changes in LIVE terms.** Lane vs LIVE, checked file by file:
- changed: `js/mind.js`, `js/self.js`, `js/life.js`, `js/feel.js`, `js/people.js`, `js/eyes.js` and
  `persona/Taylor_ID.txt` (54,813 B, sha `30cbca01…fd8a`);
- new: `js/voicecheck.js`;
- `js/guards.js` differs from LIVE only by H3 and the lead's narrowing. MIND1 itself didn't change it.
- Not changed: `alive/senses.py`, `runner/runner.mjs` and `runner/shims.mjs`. The closed-life runner still gets the new
  mind, because it imports `js/config.js`, `self.js`, `life.js`, `mind.js`, `people.js` and `guards.js`
  (`runner/runner.mjs:39-42`).
- The lane's `serve.py` differs from LIVE only by W's test knob `TAYLOR_TEST_KEY_FILE`, which is test-only.

**Checked for this plan: MIND1 alone on LIVE works (`S/phone_update1/work/shipcheck`).**
- The copy: LIVE's code with no data, no vendor and no key, plus the 9 MIND1 files and the lane's
  `tests/unit/mind` + `tests/unit/life`.
- Every mind module imports cleanly against LIVE's other modules. `js/eyes.js` fails only because the scratch copy has
  no `vendor/mediapipe`.
- The lane's mind unit run (`run.sh`): 846 tests, 838 pass, 7 fail, 1 skip (`S/phone_update1/work/shipcheck_mind_unit.log`).
  - 6 of the reds are the three doc-sha asserts, repeated across the time zones: "the identity file is the one on
    record", "pinned: the sha is config.js's" and the Safety "runtime block … same sha256".
  - Those three wait on MIND1's request `HB/requests/MIND1_H2_doc_patch.md`:
    - `js/config.js` `IDENTITY.expectedSha256` → `30cbca01…`;
    - `tests/unit/mind/fixtures/safety_golden.json`: `docSha` and the three `assemble` shas.
  - The 7th red is `eyes_words.test.mjs`, again the missing vendor in the scratch copy.
- So MIND1 needs nothing from hands slice 1. The ship copy needs only these out-of-lane edits:
  - `js/config.js`: the doc sha and the BUILD_ID;
  - the Safety golden's four values;
  - `README.md` line 111 and the doc-bytes line;
  - `tests/run.sh`: the `mind_*.e2e.mjs` glob (`MIND1_H0_mind_e2e_glob.md`);
  - `serve.py`: the BUILD_ID line (plus the test-only key knob, if the lead takes it).
  - The RIGHT NOW golden is W-only, so it isn't needed on LIVE.

**After install, the owner taps Accept once** for the new identity file (`MIND1_H29_install_note.md`). Until then he
stays asleep, and the closed-app runner stays stopped. The open owner choices (`MIND1_OWNER_choices.md`: D12 home facts,
the shape example, the clock-and-mood line, §14's opener) are not in the build.

### 1.4 Everything else verified, or close

| Piece | State | Update 1? |
|---|---|---|
| New look: **h21_B** clothed (GF replaces GB's h32) | Chest build running (`S/chest_restore/`, `wf_b2db8ade-451`; `h21_B.png` / `h32_B.png` not built yet). h21's jaw-corner fix running (`wq8a8bn1z`). h21_B = patch_B on the fixed h21.png, checked by code (equal to h21 outside the patch, equal to h32_B inside, seam at 1×/2×/4×). Test 9 is pre-registered on h21_B and not run. This workflow's `plan:look` and `build:look` dry-run the body2d cut on final_E2_MB (`S/phone_update1/LOOK_PLAN.md`, `look_dry/`) | **yes, clothed, once it passes (§2)** |
| Live sight L0, aging AG0 | Built; neither passed its 3rd verify (FZ). Continuations running (`wtrw0i44t`, `w8s8p4088`) | no; later updates |
| Secret (SEC0) | Cloud builder running; SEC1 after H29 + MIND1 | no |
| Phase 2 Android app | 976cfd7 VERIFIED, FIX10 sent | no. It's a separate APK, not this Termux zip, and it holds its own signing key on his phone |
| His own trained voice | in progress | no; later, as an engine update (§4.9) |
| Wardrobe v2, articulation (rig2), canon pass | specs and tools in progress | no; body2d stays until rig2 |

---

## 2. Recommendation for update 1

### 2.1 What update 1 carries

1. **The updater:** `update.sh` at the app root (§4), plus `tools/make_update_zip.py` on our side. It goes in the first
   zip whatever else ships. That zip is installed by hand once; after that, every update is one command.
2. **His mind, deeper (MIND1), when the A/B passes.**
   - The set:
     - `js/mind.js`, `js/self.js`, `js/life.js`, `js/feel.js`, `js/people.js`, `js/eyes.js`, `js/voicecheck.js` (new),
       `js/guards.js` (W's, with H3);
     - `persona/Taylor_ID.txt` (`30cbca01…`);
     - `js/config.js` (doc sha + BUILD_ID), `serve.py` (BUILD_ID line only, plus the test-key knob if the lead takes it)
       and `README.md` (the sha and bytes lines);
     - tests: `tests/unit/mind/*`, `tests/unit/life/*`, `tests/e2e/mind_feltstate.e2e.mjs`, the Safety golden values,
       the `tests/run.sh` glob, and `tests/live/*` changed to `TAYLOR_TEST_KEY_FILE` (G4).
   - It is built from **LIVE**, not W, and should be exactly the merge+ship step's `S/mind_depth/ship/live` (EC).
   - It ships **exactly what the A/B judged**, so H10's mirror labels stay out.
3. **His new look (h21_B, clothed) in body2d, when the chest build and the cut pass.**
   - Ideally the `rig/` folder only: `rig.json`, `body.jpg`, `layers/` (atlas + face), `mouths/`, `plates/`,
     `iris_*.png`, `weights.png`, `hair_front.png`.
   - If LOOK_PLAN finds body2d.js or rig.js assumes the old canvas (1936×2903 vs 1936×3111, the bigger head), the code
     change joins the look part and is tested with it.
   - Hard requirements for the new rig:
     - `subject: "taylor-him"`;
     - every garment and part id that `data/` can hold is still there (`choker_plain`, `tee_erase`,
       `undershirt_black`, `jeans_ripped`, `briefs_black`, `boots_combat`, `socks_black`, `gloves_fingerless`, …), so
       his saved look state stays valid;
     - `torso_under` and `lower_full` stay `slot`, so tee, undershirt, jeans and briefs stay on exactly as today;
     - **no nude art in the phone rig** in update 1, whatever test 9 says. Nude layers come only as a later, separate
       update, after test 9 passes both panels and with the lead's go;
     - the usual outfit (DU: his original clothing) is what a minor at the phone always sees.
4. **BUILD_ID** moves to `alive3-b` in `serve.py` and `js/config.js` together.
   - This puts an open old tab behind the stale-build fence, so it reloads into the new code (`serve.py:100-102, 3716`).
   - It keeps `test_settings.py`'s `^alive3-` check green.
   - Each later update moves it again (`alive3-c`, …) until H29 flips it to `hands1-a`.

### 2.2 What waits

- **Waits for H29 (slice 1 install):**
  - all of hands slice 1: the H0 skeleton, H1a, H1b, H4, H5, H6, H10, and H2/H7/H8/H9/H11 once merged;
  - H10's mirror labels, unless the lead accepts them without an A/B.
  - Slice 1 ships when H25's e2e, H26's live smoke and H28's two checks are done, and W's fixed-line e2e is green on a
    quiet machine.
  - Through the updater, H29 becomes "update N", a code zip from W with `from_builds` = whatever is on the phone then.
    Its base check (§4.5) needs the release record of every update before it.
- **Later updates:** aging (AG0–AG3) brings `data/aging.json` and the ledger; live sight; the secret; his own voice
  (an engine update); rig2. Each gets its own gates.

### 2.3 Gates

Every gate runs on the exact tree that ships: `S/phone_update1/ship/app`, built from a LIVE copy.

| Gate | What | Who and where | Applies to |
|---|---|---|---|
| G0 | Ship tree = LIVE copy + only the listed files. `vendor` linked read-only. No `data/`, no key. The diff vs `LIVE_sha_before.txt` lists exactly the intended files | builder | all |
| G1 | `sh tests/run.sh` green on the ship tree (the full suite; the known key-file case either fixed by the knob or listed). With MIND1: the lane's mind/life unit set green; the 3 doc-sha asserts must now pass with the patched config and golden | builder, here at any load (unit sections are load-tolerant) | all |
| G2 | **Fixed-line e2e on a quiet machine.** First: people.e2e (all 6), look.e2e (all 6), handoff.e2e (1, 2). Then the rest of `tests/e2e` (safety, review kill switch, A4 pause/forget/papers, A5, upgrade, identity, freewill, closed, senses, perms) and `mind_feltstate.e2e`. Each of people/look/handoff **3 runs in a row, all green**. The same three files on untouched LIVE in the same window as a control | **a fresh cloud session** (see below). Fallback: here, in a quiet window | all |
| G3 | Updater rehearsal on a simulated 9 Dec phone (§4.10). Data byte-identical, key sentinel untouched, rollback and `--rollback` work. **Old-on-new**: LIVE's serve.py starts and serves /api/boot, his memory, people and self after the new build has run on that data. So an automatic rollback is data-safe (`data_migrates: false`) | builder + independent checker | all |
| G4 | **Live smoke, real brain**, on the ship tree, after `tests/live/*.mjs` use `TAYLOR_TEST_KEY_FILE` (see below). Required: `smoke_safety.mjs` (cap 0.30 USD, 14 requests) and `smoke_alive2.mjs` (cap 0.12 USD). Optional: `smoke_freewill.mjs` (0.40 USD) for H3's cue and answer-then-search. **Total cap 0.50 USD** (0.90 with freewill). Stop at the scripts' 6.0 USD balance floor; EC's 25 USD floor wins | lead's go; here (light load is fine) | mind |
| G5 | Zip check (a zipcheck for update zips; §4.3 lists what the updater refuses, and the builder refuses the same): BUILD_ID pair equal and new; doc sha = config = README; rig subject; rig ids ⊇ LIVE's; `torso_under`/`lower_full` still `slot`; no model names in user-facing files; exec modes; no data entries, no key, no canon pack, no scratch paths in user-facing files | builder + checker | all |
| G6 | **Look only:** h21_B built + code checks (GF) + seam look; the body2d cut (LOOK_PLAN's route) rendered at 412×915 at rest, mid-blink, visemes and gaze L/R, looked at; `tests/unit/body` (both browser files) + look.e2e on the new rig; **the owner sees a sheet and OKs it**; test 9's result is reported (it informs; it gates only nude art) | look builder, checker, lead, owner | look |
| G7 | MIND1: verify PASS + the pre-registered A/B PASS (EC's bar, unchanged) + merge into W with W's full suite | the depth-pass workflow | mind |
| G8 | Lead's go, `FOR_THE_OWNER` lines (Accept once; what's new) | lead | all |

**G2: a fresh cloud session, yes.**
- This machine ran at load 13–31 on 4 CPUs while this plan was written. Two verifiers in a row could only call the reds
  "the same under load"; nobody has seen these files green on update 1's code.
- A fresh session is a quiet container, so it can run them without that doubt.
- **What it needs:**
  - the ship tree pushed to a code-only work branch (for example `work/update1`; the identity file is already kept in
    the repo);
  - Node 22, Python 3, Playwright Chromium;
  - `python3 setup.py` for the MediaPipe wasm (from registry.npmjs.org, which is reachable by default). The Hugging
    Face and Google-storage engine files are not needed by the mocked-brain e2e, but confirm that on the first run;
  - no key and no Venice.
- **Fallback:** here, after the lead holds new launches and the load stays under 4 for 10 minutes.
- **Either way:** `--test-concurrency=1`, a per-file timeout, and the harness patched to kill a serve.py that "did not
  start".

**G4: the live smokes as written break the key rule.**
- All of them write `venice_key.txt = "dummy"` into the app folder and delete it afterwards. That covers smoke_safety,
  smoke_alive2, smoke_freewill, smoke_him, smoke_live and a9_head, in both LIVE and W (checked: `grep venice_key
  tests/live/*.mjs`).
- Before any live run, the ship tree's `tests/live/*.mjs` must instead set `TAYLOR_TEST_KEY_FILE` to a scratch dummy
  outside the app folder. The proxy still puts the real key on the wire.
- This is a test-only change. **Do not run `smoke_live.mjs` or `a9_head.mjs` at all.**

---

## 3. Where his state lives on the phone

His folder is `~/taylor-live` (INSTALL: `cd ~ && unzip …`; Termux home is `/data/data/com.termux/files/home`). The
server keeps everything of his in `data/` (`serve.py` `Cfg.data`; `--data` can move it, but INSTALL never does).

### 3.1 The files (current code: `serve.py dp(...)`, `alive/*.py`, `boot/*.sh`)

| What the owner calls it | Where |
|---|---|
| **Memories** | `data/memory.json` (his memory, history, **life**: mood, needs, and MIND1's felt state lives here, in `store.data.life`), `data/memory.rev`, `data/autobiography.jsonl`, `data/project.jsonl` |
| **People** | `data/people.json` |
| **Day 0** | `data/self.json` → `born` `{at, from}`, set once at his first words (`serve.py:1437, 1846`), plus `clock` `{maxSeenMs, trustedMs}` and his identity record. AG0 will also put it in the aging ledger's genesis |
| **Aging ledger** | `data/aging.json` (AG0; **not on the phone yet**). It comes with the aging update, and every update after that must keep it |
| **Diary** | `data/diary.jsonl`; `data/events.jsonl` (what happened around him) |
| **Settings** | `data/settings.json` (server side), and in Chrome: `localStorage` `taylor.settings` (the brain pick among others) and `taylor.setAsideSeen`, for the origin `http://localhost:8765` |
| **Switches** | `data/house.json` (switches, house rules, Safety items, Free will, closed life, his senses and hands ticks; `house.hands` later) |
| The fixed line | `data/kid.json`, `data/kid_blocked.json`, `data/kid_scan.json`, `data/owner/guard_terms.json` |
| His identity | `persona/Taylor_ID.txt` (**code**: an update replaces it, and the owner Accepts once); `data/identity/<sha>.txt` (every accepted copy, kept) |
| Earlier eras | `data/set_aside/…` (her records, moved, never deleted), `data/archive/` |
| Senses and hands | `data/places.json`, `data/place.salt`, `data/perms.json`, `data/finds.json` |
| Money | `data/spend.json` |
| Texts | `data/notify.json`, `data/inbox.jsonl`, `data/inbox_ack.json` |
| Run state | `data/mind.json` (lease epoch), `data/runner.token`, `data/reply.token`, `data/port`, `data/serve.lock`, `data/stopped`, `data/boot.log(.1)`, `data/tmp/` |
| **Voice files** | **engine files in `vendor/`, not data**: the stand-in voice under `vendor/kokoro/`; his own trained voice later as `vendor/voice/taylor.onnx` + `.json` (`"subject": "taylor-him"`). setup.py downloads 7 engine files (`FETCHED`); the slim zip leaves them out |
| **The key file** | `venice_key.txt` next to `serve.py` (or `VENICE_API_KEY`). Never in a zip, never served (`blocked_static`) |
| Outside the folder | `~/.termux/boot/taylor` and `~/.termux/taylor-watchdog.sh` (made by `setup.py --boot` with the app path baked in), the job-scheduler entry, the Termux:API grants |

### 3.2 Does INSTALL's upgrade path keep all of it?

INSTALL (a) is: Ctrl+C, `unzip -o` over the top, run, Accept. It keeps:
- **`data/`:** the zip holds only an empty `data/` directory entry.
- **`venice_key.txt`:** it is not in the zip.
- **The 7 engine files:** the slim zip leaves them out.
- **`~/.termux/…` and Chrome's storage:** same origin, same port.

### 3.3 What an unzip over the top can clobber or leave wrong

1. **Anything the owner edited in the code tree is overwritten silently.** Example: a hand-edited
   `persona/Taylor_ID.txt`. There is no backup and no way back.
2. **Files removed or renamed in a release stay on the phone.** Test globs (`tests/unit/hands/*.py`, `mind_*.e2e`) can
   then pick up stale files.
3. **The `data/` directory entry (0755)** can reset the folder's mode on Info-ZIP. The contents are kept.
4. **Run with him still running** (no Ctrl+C, or the watchdog bringing him back), the server, runner and page can
   load half-old, half-new code.
5. **Exec bits:** busybox `unzip` drops them (`boot/*.sh`, `tools/taylor-reply.sh`); Info-ZIP keeps them.
6. **The full zip rewrites `vendor/`.** Once his own voice ships as `vendor/voice/taylor.onnx`, an older full zip would
   overwrite it.
7. **INSTALL's "If you see the earlier Taylor" block runs `rm -f ~/taylor-live/vendor/voice/taylor.onnx …json`.**
   That was her file name, and his trained voice is planned under the same name. That line must leave INSTALL before
   his voice ships (or be guarded on `subject` ≠ `taylor-him`).
8. **A wrongly built zip with a data file inside** would overwrite his records. The builder's zipcheck prevents it;
   unzip itself would not.
9. **Nothing checks the code after the unzip,** and nothing rolls back.

The updater closes 1, 2, 4, 5, 6, 8 and 9, and never touches 3 (§4).

---

## 4. The updater

### 4.1 What the owner types

- **First time only** (the 9 Dec install has no updater), one line in Termux:
  ```
  cd ~/taylor-live && unzip -o -j /sdcard/Download/taylor-update-20261211-1.zip taylor-update/update.sh && sh update.sh
  ```
- **Every time after:**
  ```
  sh ~/taylor-live/update.sh                 # the newest taylor-update-*.zip in Download
  sh ~/taylor-live/update.sh /sdcard/Download/taylor-update-20261212-1.zip
  sh ~/taylor-live/update.sh --rollback      # back to the version before the last update
  sh ~/taylor-live/update.sh --status        # which version, last update, backups
  sh ~/taylor-live/update.sh --check ZIP     # only check a zip; changes nothing
  sh ~/taylor-live/update.sh --no-start      # update, but leave him stopped (offline checks only)
  ```
- He doesn't need stopping first, and Chrome can stay open. When it's done, pull down to reload; the old tab reloads
  itself through the BUILD_ID fence.

### 4.2 Shape

- **One file, `update.sh`:** a short POSIX `sh` head (dash on Termux; no bash-isms) with the logic in Python embedded
  in the same file:
  ```
  PY=$(command -v python3 || command -v python) || { echo "Python is missing. Run: pkg install python"; exit 2; }
  exec "$PY" - "$0" "$@" <<'PYEOF'
  …
  PYEOF
  ```
- **Why Python:**
  - serve.py already needs it, so it is always there;
  - `zipfile` + `hashlib` avoid Info-ZIP vs busybox differences;
  - paths, modes and atomic renames are exact.
- **Why one file:** the first-time install is one `unzip -j` of one member, and a copy of the updater fits in each
  backup.
- The program reads its code from the heredoc, so it never reads the terminal. It needs no prompts.
- **Its own replacement:** the update replaces `update.sh` itself by `os.replace` (a new inode), never by writing in
  place, so the running `sh` keeps reading the old one.
- `blocked_static` already refuses `.sh`, so the page never serves the updater.
- **Termux only, no root.** It runs on plain Linux for the tests, with these env overrides (test knobs; none touch
  his data):
  - `TAYLOR_UPDATE_APP`: app folder; default = the folder `update.sh` sits in, else `~/taylor-live`;
  - `TAYLOR_UPDATE_DOWNLOADS`: `:`-separated; default `~/storage/downloads:/sdcard/Download:/storage/emulated/0/Download`;
  - `TAYLOR_UPDATE_HOME`: backups, stage, log and lock; default `~/taylor-updates`, outside the app folder on the same
    filesystem;
  - `TAYLOR_UPDATE_PORT`: default `data/port` if present, else 8765;
  - `TAYLOR_UPDATE_START`: the start command for tests; default below;
  - `TAYLOR_UPDATE_WAIT_S`: default 90;
  - `TAYLOR_TEST_KEY_FILE`: an extra protected path, as in the tests;
  - `TAYLOR_UPDATE_TEST_DIE_AFTER`: tests only. It exits hard after N files are applied, to prove the recovery.

### 4.3 The update zip

**Name:** `taylor-update-YYYYMMDD-N.zip`. Pick the newest by name, then by mtime; ignore other names.

**Layout:**
```
taylor-update/UPDATE.json
taylor-update/SHA256SUMS        sha256 + two spaces + path, for update.sh and every file under files/
taylor-update/TREE.sha256       every code file of the release tree (not data/, not the 7 engine files, no key)
taylor-update/update.sh         the bootstrap copy (byte-identical to files/update.sh)
taylor-update/files/<path>      new or changed code files, at their app-relative paths
```

**UPDATE.json (format 1):**
```
{ "format": 1, "id": "20261211-1", "title": "His mind, deeper; the updater",
  "from_builds": ["alive3-a"], "to_build": "alive3-b",
  "files":  { "js/mind.js": {"sha256": "…", "bytes": 205205, "mode": "0644"}, "update.sh": {…, "mode": "0755"}, … },
  "base":   { "js/mind.js": "<sha256 as alive3-a shipped it>", … },   // every file it replaces or deletes
  "delete": [ ],                                                       // code paths only
  "setup":  [ ],                                                       // only "setup" or "boot"; update 1 has none
  "engine": [ ],                                                       // vendor/ paths it may add or replace; none in update 1
  "identity": { "changes": true, "sha256": "30cbca01…fd8a", "bytes": 54813 },
  "data_migrates": false,
  "min_free_mb": 50,
  "notes": [ "His thoughts and feelings run deeper.", "Tap Accept once for his updated file." ] }
```

**The updater refuses the zip, changing nothing (exit 2), when:**
1. It is not a zip, `testzip()` fails, or it is truncated.
2. UPDATE.json, SHA256SUMS or TREE.sha256 is missing or malformed, or `format` is unknown.
3. Any entry is outside `taylor-update/`.
4. Any path is absolute, has `..`, a backslash, a drive letter, NUL, an empty part, or a part starting with `.`.
5. Any entry is a symlink, hardlink, device or other non-regular type (check the `external_attr` file-type bits).
6. Any target falls under `data/`, `persona/archive/`, `tests/clips/`, `.git/` or `__pycache__/`, or matches
   `*.token`, `*.pyc` or `serve.lock`.
7. Any path component equals `venice_key.txt` **in any letter case and in any folder**.
8. Any path equals `$TAYLOR_TEST_KEY_FILE` relative to the app.
9. Any file is under `vendor/` without being listed in `engine`.
10. Any `delete` path under `vendor/` or any protected path above.
11. SHA256SUMS ≠ the entries' bytes, `files` ≠ SHA256SUMS, or the two update.sh copies differ.
12. The total uncompressed size is over 400 MB, or any member's ratio is over 200:1.
13. `setup` holds anything but `setup` or `boot`.
14. The phone's BUILD_ID (read from `serve.py` and `js/config.js`; they must agree) is not in `from_builds`.
    - If it already equals `to_build`: print "Already up to date (alive3-b)." and exit 0.
15. Free space is under `min_free_mb` + staged size + backup size.

**Local changes.** For each file in `files` or `delete` that exists on the phone, its sha must equal `base[path]`. If
it equals the new sha, it was already applied, which is fine.
- Otherwise it is "changed on this phone": stop and list it (exit 2).
- `--force` goes ahead; the backup keeps the phone's copy.

**TREE.sha256** is checked after the apply. Any other code file that differs from the release is warn-only: one line,
with the list in the log.

### 4.4 What it never touches

- **`data/` and everything under it.** The updater only:
  - `stat()`s files there to list name, size and mtime (never their contents);
  - opens `data/serve.lock` **read-only** for a non-blocking `flock` test, then closes it;
  - reads `data/port`.
- It never creates, writes, renames or deletes anything in `data/`.
- `data/stopped` and `data/boot.log` are written by serve.py and by the start line the watchdog also uses. The updater
  never writes them itself.
- **`venice_key.txt` anywhere, and `$TAYLOR_TEST_KEY_FILE`:** only `os.path.lexists`/`lstat`. They are never opened,
  copied, backed up, moved or deleted. The backup walk skips them by name.
- `vendor/`, except paths listed in `engine`. It never deletes there.
- `persona/archive/`, `~/.termux/` (except the `boot` setup step, and only when `~/.termux/boot/taylor` already
  exists), Chrome.
- **Its log** (`~/taylor-updates/update.log`) holds paths, shas, counts and times. It never holds file contents,
  house rules or the key.
- The `/api/boot` answer is compared in memory and never written to disk.

### 4.5 The steps

1. **Lock** `~/taylor-updates/.lock` (`fcntl.flock`, non-blocking). If it is taken: "Another update is running." Exit 2.
2. **Find and check the app folder:** `serve.py`, `js/config.js`, `persona/` and `data/` exist. Read the BUILD_ID pair.
3. **Recover first.** If the newest backup's `state.json` says `applying` or `applied` (a phone that died
   mid-update):
   - print "The last update didn't finish. Putting the old version back.";
   - roll back (R) from it, then go on.
4. **Check the zip** (§4.3).
   - Extract to `~/taylor-updates/stage-<id>/`, writing each member by path join under the stage root after
     re-checking it resolves inside.
   - Re-hash every staged file.
5. **Note how he is.**
   - If `/api/boot` answers on the port, keep in memory: `identity.status`, `identity.current.sha256`, `key` (a
     boolean), `setupDone` and the `house` object.
   - Was he running? (yes/no)
6. **Stop him.**
   - Find each process whose `/proc/<pid>/cmdline` has `serve.py` and whose `/proc/<pid>/cwd` is the app folder.
   - Send SIGTERM. That is the same as Ctrl+C: serve.py writes its own `data/stopped`, so the watchdog leaves him off,
     and it stops the runner.
   - Wait up to 15 s, then SIGKILL.
   - Stop any leftover `runner/runner.mjs` of this app the same way.
   - Confirm `data/serve.lock` is free.
   - Print "Stopped him." or "He wasn't running."
7. **List his data:** every path under `data/` with size and `mtime_ns`, plus the key file's lstat. Keep it in memory.
8. **Back up the code** to `~/taylor-updates/backup-YYYYMMDD-HHMMSS-alive3-a-to-alive3-b/`:
   - `files/<path>` (copy2) for every file to be replaced or deleted;
   - `added.txt`, the paths that don't exist yet;
   - `UPDATE.json`;
   - `update.sh`, a copy of the updater doing this run;
   - `state.json` `{state: "backed-up", id, from, to, at, was_running}`.
   - fsync it. Print "Saved the old version in ~/taylor-updates/backup-…".
9. **Swap.**
   - Set `state` to `applying`.
   - For each staged file: write `<dest>.upd-tmp` in the same folder, `chmod` it to the manifest mode (so exec bits
     never depend on unzip), fsync, then `os.replace` onto `<dest>`.
   - Then the deletes.
   - Set `state` to `applied`.
   - The window in which the tree is mixed is under a second, and every file is whole at every moment.
10. **Verify on disk.**
    - Every applied file's sha equals the manifest, and deletes are gone.
    - The data listing equals step 7 **exactly**.
    - The key file's lstat is unchanged.
    - TREE.sha256: warn only.
11. **Setup**, only if `setup` asks:
    - `python setup.py` with `stdin=/dev/tty` if available; otherwise print the line to run and do not fail.
    - `python setup.py --boot` only if `~/.termux/boot/taylor` exists.
    - Update 1: none.
12. **Offline self-check.**
    - Python: `compile()` every `.py` outside `data/`, `vendor/` and `tests/`, in memory, writing no `.pyc`.
    - Node (if present): `node --check` on `runner/*.mjs`, and on copies of `js/**/*.js` saved as `.mjs` in the stage
      folder, which avoids depending on Node's module detection.
    - The BUILD_ID pair equals `to_build`.
    - If `identity.changes`: sha256 of `persona/Taylor_ID.txt` = `identity.sha256`, and `js/config.js` carries it.
13. **Start him** (unless `--no-start`):
    - run `termux-wake-lock` if present;
    - then the watchdog's own line: `cd APP && nohup python serve.py >> data/boot.log 2>&1 &`, with `--port P` only if
      P ≠ 8765. serve.py clears `data/stopped`.
14. **Live self-check**, waiting up to `TAYLOR_UPDATE_WAIT_S`:
    - `GET /api/boot` is 200 and its JSON parses;
    - `key` is the same as before, which proves the key is still readable without the updater reading it;
    - `setupDone` is the same; `house` equals the note from step 5 (his switches and rules came through);
    - identity: with `changes`, status `mismatch` (or `ok` if this sha was accepted before) and `current.sha256` = the
      new sha. Without `changes`, the same status as before;
    - `GET /js/config.js` contains `to_build`; `GET /` is 200; `GET /api/people` and `GET /api/self` are 200 and their
      JSON parses (his records load in the new code).
    - If he wasn't running before, step 5 has nothing to compare: only the absolute checks run.
15. **Done.**
    - Set `state` to `done`.
    - Keep the newest 3 backups. Delete older `backup-*` folders by their exact path, only when their `state` is `done`
      or `rolled-back`.
    - Remove the stage folder.
    - Print the zip's `notes`, then "Done. Open Chrome and pull down to reload."
    - Exit 0.

**Any failure from step 9 on runs R automatically.**
- If the failure came before step 9: nothing was changed. Start him again if he was running, and exit 2.

### 4.6 Rollback (R), and `--rollback`

**R:**
1. Print "Something went wrong: <one line>. Putting the old version back."
2. Stop any server started in step 13 (step 6's routine).
3. Restore every `files/<path>` from the backup: tmp, mode, fsync, `os.replace`.
4. Remove each path in `added.txt`, **only if** its sha is still the update's sha. Otherwise leave it and report it.
5. Verify the restored shas = `base`. Compare the data listing (report only).
6. Start him again if he was running before. Check `/api/boot` is 200.
7. Set `state` to `rolled-back`.
8. Print "Rolled back. He's on alive3-a again. His memories and settings were not touched." Exit 1.
9. If R itself fails: print "Rollback didn't finish. His data in ~/taylor-live/data is safe. Run: sh
   ~/taylor-updates/backup-…/update.sh --rollback". Exit 3.

**`--rollback`:**
- Takes the newest backup whose state is `done` (or an unfinished `applying`/`applied`).
- **Execs that backup's own `update.sh` copy** with `--rollback-from <dir>`. The restore is then done by the updater
  version that wrote the backup, never by the new code being backed out.
- It runs R, always restarting him afterwards.
- No backup: "Nothing to roll back to." Exit 2.
- A second `--rollback` takes the next older `done` backup if one exists. To go forward again, run the update again.

**Data after a rollback.**
- The new code may have run for up to `WAIT_S` seconds. In update 1 he is asleep until Accept, so it writes almost
  nothing.
- G3 proves the old code reads anything it wrote (`data_migrates: false`).
- An update that sets `data_migrates: true`:
  - is never auto-rolled-back after its server has started; the updater stops him and prints what to do;
  - makes `--rollback` ask for `--yes`.
- If the owner already Accepted the new identity file, the rollback brings the old file back. The page then asks for
  one Accept again; both copies stay in `data/identity/`.

### 4.7 What it prints (plain, short)

```
Taylor update 20261211-1: His mind, deeper.
Checked the update.
Stopped him.
Saved the old version in ~/taylor-updates/backup-20261211-0912-alive3-a-to-alive3-b
Put in 14 new files.
Starting him...
He's up.
His thoughts and feelings run deeper.
Tap Accept once for his updated file.
Done. Open Chrome and pull down to reload.
```

Refusals are one line saying why plus one line saying what to do. Examples:
- "This update is for alive3-a; you have alive3-c."
- "Not enough free space: need 60 MB."
- "That zip is damaged. Copy it again."

The details go to the log, never to the screen.

**Exit codes:**
- 0: done, or already up to date;
- 1: failed and rolled back;
- 2: refused, nothing changed;
- 3: rollback needs a manual step.

### 4.8 Edges

- **The phone restarts mid-swap.** Termux:Boot starts serve.py from a mixed tree for that window (under a second). The
  next `update.sh` run sees `applying` and recovers (step 3).
  - A later update can add a start-up guard to serve.py. That isn't in update 1, to keep its code change minimal.
- **A notification Reply sent during the minute he's stopped** may not arrive. Say so in the owner lines.
- **A different port:** read from `data/port`; the restart keeps it. Chrome's storage is per origin, so the same port
  keeps his brain pick.
- **The watchdog's 15-minute tick** finds `data/stopped` (from the SIGTERM) and leaves him alone. If SIGKILL was needed
  there is no marker; the updater re-checks for a revived serve.py right before step 9 and stops it again.
- **Two downloads of the same zip** (`(1)` suffix): the sha decides, not the name.

### 4.9 Later update kinds the format already covers

- **Engine files** (his trained voice, new fonts): listed in `engine`, size-checked, backed up if replaced, never
  deleted.
- **Setup steps:** the `setup` values.
- **A data shape change:** `data_migrates: true` (§4.6). Its old-on-new test is replaced by a migration test.
- **H29** (slice 1): many files plus deletes; `base` for every one.

### 4.10 What the builder tests (in `S/phone_update1/updater/` and `sim/`)

**The sim:**
- `sim/home/taylor-live`: a copy of LIVE, with `vendor` as read-only symlinks, so a vendor write fails loudly.
- Fake data: `memory.json` (with a life block), `people.json`, `self.json` with `born`, `aging.json`, `diary.jsonl`,
  `settings.json`, `house.json`, `identity/<sha>.txt`, `set_aside/x/…`, `port`.
- A key **sentinel** at a path named by `TAYLOR_TEST_KEY_FILE`. It is never named `venice_key.txt`, and its content is
  a dummy, never a key.
- `sim/Download/`.
- Server: the real `serve.py` with `TAYLOR_NO_RUNNER=1 TAYLOR_NO_SENSES=1` on a free port.

**Cases.** The test, not the updater, hashes every data file and the sentinel before and after each case:
1. **Happy path:** a zip from a modified copy (`make_update_zip.py`).
   - The code changed, the modes are right, and the data and sentinel are byte-identical.
   - The server is up; `--status` is right.
2. **Bad zips** are refused with nothing changed, and no file by a protected name appears anywhere. Each is built in
   memory with `zipfile`, with dummy content:
   - a `data/memory.json` entry;
   - a `venice_key.txt` entry, also as `VENICE_KEY.TXT` and `js/venice_key.txt`;
   - `../x`, `/abs`, a symlink entry;
   - a corrupt/truncated zip;
   - a SHA256SUMS mismatch;
   - the wrong `from_builds`;
   - a vendor path not in `engine`.
3. **A local change** on a file the update replaces: refused; `--force` applies; the backup holds the phone's copy.
4. **No space** (`min_free_mb` huge): refused, nothing changed.
5. **The new server fails to start** (a valid serve.py that exits 1): automatic rollback; old code back; data
   identical; exit 1.
6. **The offline check fails** (a syntax error in a js file): rollback before any start.
7. **Interrupted** (`TAYLOR_UPDATE_TEST_DIE_AFTER=3`): the next run recovers, then applies.
8. **Run twice:** "Already up to date."
9. **`--rollback`** after a good update; again with no backup left: "Nothing to roll back to."
10. **Old-on-new (G3):** after case 1 plus some new-build activity on the data, LIVE's serve.py starts on it and
    serves `/api/boot`, `/api/self`, `/api/people`.
11. **No `/bin/bash`:** run the head under `dash`; no Info-ZIP needed.

**Also:**
- `FOR_THE_OWNER.md`: 5–8 plain lines: copy the zip to Download; the first-time line; later the short line; Accept
  once; `--rollback` if he seems wrong.

---

## 5. For the lead to decide

1. **Ship order:** whichever of mind and look passes first is update 1, with the updater; the other is update 2. Or
   hold both for one zip?
2. Take the `TAYLOR_TEST_KEY_FILE` knob in update 1's serve.py? It's 3 lines, test-only, and lets the live smokes stop
   writing a key file in the app folder. Or keep serve.py at the BUILD_ID line only and point the smokes' key elsewhere
   another way?
3. Test 9 for the clothed phone look. Recommended: it informs; it blocks only nude art. If it fails, the owner hears
   it and decides whether the clothed look still ships.
4. H10's mirror labels: hold for H29 (recommended), or add them to MIND1's ship after a short check?
5. G2 in a fresh cloud session (recommended) versus a quiet window here.
6. An opt-in "save his papers first" (`/api/papers` to a dated file in `~/taylor-updates`)? Default off: the updater
   backs up code, not data.
7. INSTALL's `rm vendor/voice/taylor.onnx` recovery line: drop it in the next owner notes (§3.3, item 7).
