# Hands docs, fix round rev1: every change

Files changed (in `hands/`): `PHASE1_DESIGN.md` (2658 to 2729 lines), `PHASE2_OUTLINE.md` (566 to 609),
`FOR_THE_USER.md` (89 to 94). Backups taken before the first edit, in `hands/rev1/` (md5 prefixes match the
originals: PHASE1 5d489f1a, PHASE2 dacbaba7, FOR_THE_USER 12ef4966).

Method: 159 exact-match edits (each old string had to match exactly once, in order, or nothing was written), then
three counted renames to the safety-switch build's item names, then 8 small exact-match follow-ups (listed at the end
of section 4). Nothing else in the files was touched. Read for this round: `REVIEW_rev8.json`, `taylor/fix14/DECISIONS.md`
sections AN, AP and AY, `archive912/Taylor_ID.new.txt`, and `safety/DESIGN.md`.

## 1. Lead decisions

1. **UA 'automated' token stays removed; a stock browser, no stealth, stays a build fact.** No edit needed: the
   review confirmed both (leftovers item 7). Nothing added.
2. **Captcha-solving hosts stay refused as a build fact.** No edit. The host list itself was removed in an earlier
   round (per AP) and the review confirmed it gone; what stands is the build fact in PHASE1 8.5, PHASE1's Human checks
   row and PHASE2 7.1 ("no solver or bypass is built and nothing sends a check to any service"). That fact covers
   every solving service, so no list was put back. Note: an earlier summary called the hosts "still refused"; the
   text says it as the build fact above, not as a host list.
3. **FIXED classes.**
   - Brightness floor: stays FIXED 2 (row unchanged).
   - Fence row split. PHASE1 top table: loopback by any spelling, the phone's own addresses (read at every launch
     and network change; unreadable means every private address refused) and the app's ports are **FIXED 2 and 3**.
     New Safety item **Home network** (default ON) for every other private, link-local and unique-local host, with
     its OFF line. Carried through: top item 4, 1.1, 1.5 card, 2.1 fence.py row, 8.1, section 9 (FIXED 2 row and test,
     new Home network row), 10.4 (key `homeNetwork`), 14.2 fence tests (split into always and Home network), 16 S2;
     PHASE2 revision note, 4, 6.2, 7.1 grouped row; FOR_THE_USER already had the Home network line (kept).
   - FIXED 2 Settings scope **by target**: any row, anywhere in Settings or quick settings, that changes Taylor,
     Termux or Termux's add-on apps (app info, permissions wherever listed, Special app access, per-app
     notifications, battery and background limits), the owner's stop (Accessibility, Stop Taylor tile, Pause work
     apps, always-on network, device admin, lock screen, developer options, default keyboard, brightness slider), or
     wipes or resets the phone (Reset options, Users, removing a work profile). The gate places rows by page and app
     name; a row it can't place is refused. Where: PHASE1 top item 4 and the Phase 2 FIXED row; PHASE2 revision note,
     0, 7 (full rewrite of "Never his"), 7.1 row and test fixtures, 9 grants, 13 P2.4, 14 dry run, 15 decision 2;
     FOR_THE_USER already said this (kept).
   - Malware and ad hosts: stay refused under **Safer browsing** (unchanged), FOR_THE_USER now says "malware and ad
     sites blocked".
4. **Blur unchecked frames is FIXED 1**, stated as "a picture that hasn't passed the ages pass is never shown sharp,
   under any setting": PHASE1 top item 4 and the card-blur row; FOR_THE_USER item 1 ("whatever you set").
5. **Reach limit and add-on api.fetch through the fence** stay Safety items, default ON (unchanged rows). The Reach
   limit is now worded as a house fact everywhere (see disingenuous 0).
6. **Cost breaker covers the page's hourly all-calls breaker.** Renamed to DESIGN.md's **Hourly cost breaker**
   (`breaker`, with `breakerLimit`). ON: the page's 120 calls an hour, 180 for turns addressed to him (DESIGN.md:
   ceil(1.5 N)), and his own server lane at the page's cap plus 10, 60 cents an hour, $3 a day and the balance floor.
   The owner's number N (20 to 2000) sets the page at N and 1.5 N and his lane at N+10. OFF: no cap on either
   (`breakerCap` gives Infinity). The owner's lane is never cut by it. Where: PHASE1 top table row, 0 Cost row,
   9 row and tests, 10.4 (keys, confirm), 12.6, 13.2 (five rows), 13.3 (three places), 14.1, 14.2 meter tests,
   17 cost row, R27 note; PHASE2 7.1 row; FOR_THE_USER line.
7. **Downloads move to Safer browsing.** No concrete key-reaching path exists: a download only writes a file, `file:`
   is closed (FIXED 3), and nothing opens what lands. PHASE1 top FIXED 3 row says so; Safer browsing row gains "no
   downloads" and an OFF line (files land in `data/hands/downloads/`, 200 MB, never run, opened or imported; a
   picture kept only after the ages pass, plain text only after the word check, anything else refused, FIXED 1).
   Carried through: 0, 1.5 card, 2.3 data row, 3.1 policy (`DownloadRestrictions` 3 while on, 1 with
   `DownloadDirectory` while off) and request layer and self-check, 9 FIXED 3 row and test, 9 grouped row and test,
   9 Files row, 14.3, 16 S9, 17, 18.4; PHASE2 4 and the 7.1 grouped row; FOR_THE_USER Safer browsing line.

## 2. Where `safety/DESIGN.md` differed, and DESIGN.md was followed

- "Cost breaker" became **Hourly cost breaker**, key `breaker`, custom limit `breakerLimit`, read through
  `breakerCap` / `breaker_cap`; the OFF confirm is DESIGN.md's own (the hands add one line about his lane).
- "Approval" became **Approval before words reach people**, key `approval` ("Approval" kept as a short form in
  running text, said so in PHASE1 item 7 and 10.4).
- "App blocklist" became **App allowlist**, key `apps` (DESIGN.md's AN map calls it "Phase 2 app allowlist"). The
  item keeps the listed apps off his allowlist while it is on; the two "called it ... before" notes keep the old name
  on purpose.
- Money lock: keys `money` and `moneyCap`; the money line he reads is DESIGN.md §3.2's house-rules line, word for
  word (PHASE1 11.1 YOUR PHONE line now repeats it; 10.4, 11.1 intro, 14 test, PHASE2 7.1 and decision 8 point to it).
- Storage: master `house.switches.safety`, items `house.safety[key]`; `hands/safety.py` reads only through
  `safety_master` / `safety_on` / `breaker_cap`, never `house.safety` directly (PHASE1 2.1, 10.4, 12.6, 16 S1).
- Brackets and events: DESIGN.md §2.8's `house.safety.<k>_off|_on` and its two templates replace the hands' own
  examples (10.4); the hands add OFF/ON phrases for their items.
- Fixed list: DESIGN.md §2.9's "Always on (no switch)" text, quoted word for word (10.4), replaces the hands' own line.
- Confirm: DESIGN.md §2.5 already says the hands pairing replaces its `confirm:'safety'` accident guard; PHASE1's
  switch rule and 1.6 now say the same.
- New hands keys proposed for the same registry (`SAFETY_ITEMS`): `reach`, `accountCaps`, `appLinks`,
  `homeNetwork`, `adult`, `saferBrowsing`, `refusalStop`, `battery`, `phoneLimits`, `captions`, `settingsLook`.
  DESIGN.md doesn't name these yet.

## 3. Review items (`REVIEW_rev8.json`)

**Leftovers**
- 0. Keyboard, clipboard, shade, notifications, quick settings "never": every place made conditional on the App
  allowlist, with the build fact that the package list and window filter follow the ticks: PHASE2 0 (see, move,
  not-his rows), 1, 3 (reads, clipboard, picture, claims), 5, 6.1, 7 list, 7.1 Privacy and App allowlist rows, 10,
  13 P2.3, 14 (two rows), 15 decision 6. Notification events stay never subscribed as mechanics (he sees a
  notification only on screen). FOR_THE_USER line 26 was already conditional (name updated).
- 1. Whole-screen gate and Money row: the gate now follows the items (payment/Money lock; permission/Privacy guard,
  phone and SMS also Approval, camera, mic and FIXED 2 grants always; install and uninstall/App allowlist; human
  checks to the owner and other-identity sign-ins as walls, mechanics; Look only ends all). Money row rewritten.
- 2. PHASE2 6.1 "only apps with no sign-in of the owner's": the whole sentence now hangs on the App allowlist.
- 3. PHASE1 3.5 Google: any search site, Google included, with its facts; Wikipedia the fallback.
- 4. R5 (8.9 removed from "where", superseded part marked inline), R14 (reworded, marked), R29 (now conditional on the
  App allowlist, marked rev1); the superseded note lists all three plus R27.
- 5. S13: "hand-off cards for his own sign-ups and log-ins (browsing checks are S9's tray cards)".
- 6. FOR_THE_USER "Always on" item 2: already fixed by the lead (pairing only for hands switches and Safety OFF);
  verified.
- 7. Checked clean: nothing to do.

**Disingenuous**
- 0. Reach limit line is a house fact: "The house sends your replies only to people who talked to you first, and no
  direct messages." Same in the top table and 8.7.
- 1. The why is optional: rules 4, 0, 3.4 (`phone` works bare), 3.7, 3.9, 11.1 (pick-up and one-move lines), 14.4,
  appendices A and B, acceptance steps 2 and 3, the owner-sees line; PHASE2 6.1 and 7.
- 2. `[That page says no robots.]` became `[That site keeps your browser off that page.]`; the heading is neutral.
- 3. FOR_THE_USER "the app asks you before he can make an account there": already fixed by the lead; verified.

**Switch mapping**
- 0. One owner: the App allowlist (see leftovers 0).
- 1. FIXED 2 by target (lead decision 3).
- 2. Home-screen edits: the item is now **Settings and home screen look-only** (key `settingsLook`), with OFF line
  "he can arrange the home screen and change Settings rows by hand; Put it all back doesn't cover either". PHASE1
  top row, 10.4, milestone line; PHASE2 revision note, 0, 1, 7 (look-only, His account), 7.1 row, 10, 13, 15.
  Uninstalls go to the App allowlist; Termux, its add-ons and the Taylor app are never his to remove.
- 3. Page breaker (lead decision 6).
- 4. Fence split (lead decision 3).
- 5. Masking what the owner typed is mechanics (with the wheel); "masked in pictures" left the Privacy guard row.
- 6. Downloads (lead decision 7).

**Broken or lost**
- 0. Rule 5 now names the integrity clause and says the house checks it while Honesty gates is on (11.3).
- 1. FOR_THE_USER decision line: already fixed by the lead ("For his hands nothing else needs changing" plus the
  money-line sentence); verified.
- 2. RIGHT NOW: two tagged check lines, `[checksWhileBrowsing on]` (old text) and `[checksWhileBrowsing off]` ("A
  check you hit while just browsing is a wall."); the cards-off state also added to 3.9, 0 Accounts, the Human
  checks row, PHASE2 7.1, and FOR_THE_USER.
- 3. Hardening taken: anything whose pictures never went through the ages pass (words-only, Eyes off) counts as
  unchecked for acts, whatever the Adult filter says (FIXED 1): PHASE1 top row, 8.7, 9 row and test, 11.5 (both
  bullets), 14.3 e2e; PHASE2 7.1 Minors row and test; FOR_THE_USER item 1.
- 4. Verified intact: nothing to do (one viewport, take-in, motor table, one move a look, the sandbox, vault, undo,
  informed-yes card all unchanged).

**Fix list** 0 to 18: each applied as above (0 leftovers 0; 1 FOR_THE_USER keyboard line; 2 leftovers 1; 3 leftovers
2; 4 FIXED 2 by target; 5 home screen; 6 breaker; 7 fence; 8 Google; 9 rule 5; 10 RIGHT NOW reach, why, checks; 11
robots; 12 masking; 13 R5, R14, R29, S13; 14 already fixed, verified; 15 already fixed, verified, and the duplicate
"Some sites turn" line is gone from FOR_THE_USER; 16 already fixed, verified; 17 unchecked pictures; 18 downloads).

## 4. Every edit, by file
