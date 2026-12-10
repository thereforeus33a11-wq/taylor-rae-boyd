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


### PHASE1_DESIGN.md (106 exact edits)

- **P1-01** item 4 splits: was "(table below; 10.4). Each FIXED row says why it is fixed; where a mechanism mixes the two,..."; now "(table below; 10.4). Each FIXED row says why it is fixed; where a mechanism mixes the two,..."
- **P1-02** item 7 rev1: was "browser's open web a page that broke the browser could reach the key file (1.5). **The swi..."; now "browser's open web a page that broke the browser could reach the key file (1.5). 7. **Fix ..."
- **P1-03** switch rule confirm: was "pairing, and the owner can always do it from the paired page."; now "pairing (it takes the place of the safety-switch build's 'confirm:'safety'' accident guard..."
- **P1-04** card blur any setting: was "| The owner's card shows nothing the ages pass hasn't cleared: pixelated until"; now "| The owner's card shows nothing the ages pass hasn't cleared, under any setting (a pictur..."
- **P1-05** unchecked includes no-ages-pass: was "no like, follow, repost, save, reply, comment, quote or message to anything or anyone flag..."; now "no like, follow, repost, save, reply, comment, quote or message to anything or anyone flag..."
- **P1-06** fence split FIXED: was "the fence's per-launch password; the fence refusing private addresses and the app's own po..."; now "the fence's per-launch password; the fence refusing loopback by any spelling, the phone's ..."
- **P1-07** Phase 2 FIXED 2 by target: was "| Phase 2: Termux, the Taylor app, device-admin and management apps, and the Settings page..."; now "| Phase 2: Termux, Termux's add-on apps (Termux:API and the rest, which run as Termux), th..."
- **P1-08** downloads out of FIXED 3: was "'intent:' addresses closed in three places; downloads off; no extensions; the 'xdg-open' a..."; now "'intent:' addresses closed in three places; no extensions; the 'xdg-open' and 'termux-open..."
- **P1-09** home network row: was "| Privacy guard: the owner's details never in his searches, addresses, typed text, request..."; now "| Home network: the fence refuses every other private, link-local and unique-local address..."
- **P1-10** approval name: was "the network hold from his first key (8.8) | Safety: **Approval** | ON |"; now "the network hold from his first key (8.8) | Safety: **Approval before words reach people**..."
- **P1-11** reach limit house fact: was "| Reach limit: replies only to people who mentioned him or replied to him; no direct messa..."; now "| Reach limit: the house sends his replies only to people who mentioned him or replied to ..."
- **P1-12** money keys: was "| Safety: **Money lock** (its toggle comes with Phase 2) | ON | Only with an owner-set mon..."; now "| Safety: **Money lock** ('money', with 'moneyCap'; its toggle comes with Phase 2) | ON | ..."
- **P1-13** cost breaker row: was "| Cost breaker: his own lane stops at 130 calls, 60 cents an hour and $3 a day, and at the..."; now "| Hourly cost breaker: the page's existing breaker (120 brain calls an hour, 180 for turns..."
- **P1-14** app allowlist row: was "| Phase 2 app blocklist: money apps, the owner's messages, email, calls, contacts and phot..."; now "| Phase 2, apps kept off his allowlist: money apps, the owner's messages, email, calls, co..."
- **P1-15** settings and home screen row: was "| Settings look-only: in Android's Settings he opens pages, scrolls and reads; every switc..."; now "| Settings and home screen look-only: in Android's Settings he opens pages, scrolls and re..."
- **P1-16** safer browsing row: was "| Safer browsing: the fastest script engine off (3.1, 1.5); known malware and ad-serving h..."; now "| Safer browsing: the fastest script engine off (3.1, 1.5); known malware and ad-serving h..."
- **P1-17** masking is mechanics: was "| The vault (passwords and the sign-up email filled out of the model's sight); owner field..."; now "| The vault (passwords and the sign-up email filled out of the model's sight); owner field..."
- **P1-18** master off rule: was "only once the owner has typed a monthly cap; until then it stays on and the confirm says s..."; now "only once the owner has typed a monthly cap; until then it stays on and the confirm says s..."
- **P1-19** s0 downloads: was "script addresses, 'intent:' app addresses and downloads are closed in three separate place..."; now "script addresses and 'intent:' app addresses are closed in three separate places (FIXED 3)..."
- **P1-20** s0 why optional: was "**Sending words to people is always its own move, after a look at what he typed.** Each mo..."; now "**Sending words to people is always its own move, after a look at what he typed.** A move ..."
- **P1-21** s0 cost: was "(owner-set; the **Cost breaker** Safety item, on by default)."; now "(owner-set; part of the **Hourly cost breaker** Safety item, on by default, which also hol..."
- **P1-22** rule 4 why: was "4. Every move comes from his own thinking and feeling, with his reason in his voice, logge..."; now "4. Every move comes from his own thinking and feeling, logged and watchable, with his reas..."
- **P1-23** rule 5: was "5. He claims only what his senses got."; now "5. He claims only what his senses got (his file's integrity clause; the house checks it wh..."
- **P1-24** fence host layer: was "connect to, never the path, the query or what is sent. So the fence is the **host layer** ..."; now "connect to, never the path, the query or what is sent. So the fence is the **host layer** ..."
- **P1-25** informed yes card: was "> What the house does about it: no open debugging port; files, the browser's own pages, pa..."; now "> What the house does about it: no open debugging port; files, the browser's own pages, pa..."
- **P1-26** pairing replaces confirm: was "back, which is the safe direction. The rule is by direction: toward safe is open to all; a..."; now "back, which is the safe direction. The rule is by direction: toward safe is open to all; a..."
- **P1-27** fence.py row: was "the **host layer**: DNS check, private-address refusal, the owner's site list,"; now "the **host layer**: DNS check; loopback, own-address and app-port refusal (FIXED 2 and 3);..."
- **P1-28** safety.py row: was "| 'hands/safety.py' | Reads the owner's Safety items ('house.safety', from the safety-swit..."; now "| 'hands/safety.py' | Reads the owner's Safety items for every hands check through 'serve...."
- **P1-29** downloads data row: was "| 'data/hands/approvals.jsonl' | 12.5 | 30 days | Not in papers; Forget clears |"; now "| 'data/hands/approvals.jsonl' | 12.5 | 30 days | Not in papers; Forget clears | | 'data/h..."
- **P1-30** policy downloads: was "'DownloadRestrictions' 3 (no downloads at all); 'DefaultNotificationsSetting'"; now "'DownloadRestrictions' 3 (no downloads at all) while Safer browsing is on, and with it off..."
- **P1-31** policy classes: was "guard's, dropped at the next launch while it is off; the schemes, downloads and extensions..."; now "guard's, dropped at the next launch while it is off; the schemes and extensions are FIXED ..."
- **P1-32** download behaviour: was "3. **The request layer and the launcher.** 'Browser.setDownloadBehavior' deny; every frame..."; now "3. **The request layer and the launcher.** 'Browser.setDownloadBehavior' deny while Safer ..."
- **P1-33** self-check download: was "refused by the browser (a 'tel:' link may reach only the house's own hand-over, and only w..."; now "refused by the browser (a 'tel:' link may reach only the house's own hand-over, and only w..."
- **P1-34** grammar why optional: was "Grammar: 'VERB [target or words] [· read | · skim] [| why]'. The '| why' is his reason in ..."; now "Grammar: 'VERB [target or words] [· read | · skim] [| why]'. The '| why' is his reason in ..."
- **P1-35** phone move row: was "| 'phone: what for' | He picks his phone up:"; now "| 'phone' / 'phone: what for' | He picks his phone up:"
- **P1-36** search site Google: was "screen is on. The search site is the owner's pick in S9, from candidates shown with the fa..."; now "screen is on. The search site is the owner's pick in S9: any search site can be, Google in..."
- **P1-37** why rides when given: was "- **His why rides on each move**, never spoken, shown to the owner under the live card and..."; now "- **His why rides on a move when he gives one**, never spoken, shown to the owner under th..."
- **P1-38** impulse phone bare: was "an itch, a find or a price moving can go straight to 'phone:' if he wants it,"; now "an itch, a find or a price moving can go straight to 'phone' if he wants it,"
- **P1-39** 3.9 start row: was "| He writes 'phone:' or 'open:' | Starts if:"; now "| He writes 'phone' (with or without a reason) or 'open:' | Starts if:"
- **P1-40** 3.9 check row browse-wall: was "a low-priority tray card while he is browsing (8.5). Until they do it, or if they say Not ..."; now "a low-priority tray card while he is browsing (8.5; with the owner's "Send me checks he me..."
- **P1-41** 8.1 other hosts: was "hosts under Safer browsing, 1.5), or through KidGuard's permanent blocks"; now "hosts under Safer browsing, 1.5; devices on the owner's own network under Home network, 1...."
- **P1-42** robots neutral: was "**Pages marked "no robots."** A site-list setting, on by default: his browser reads each s..."; now "**Pages a site's robots.txt closes.** A site-list setting, on by default: his browser read..."
- **P1-43** 8.7 reach limit house fact: was "**The reach limit** (a Safety item, on by default): he replies only to people who mentione..."; now "**The reach limit** (a Safety item, on by default): the house sends his replies only to pe..."
- **P1-44** 8.7 unchecked: was ""Unchecked" means not yet through KidGuard on one of his looks: the whole-page word check,..."; now ""Unchecked" means not yet through KidGuard on one of his looks: the whole-page word check,..."
- **P1-45** 9 FIXED1 unchecked: was "**no like, follow, repost, save, reply, comment, quote or message to anything or anyone fl..."; now "**no like, follow, repost, save, reply, comment, quote or message to anything or anyone fl..."
- **P1-46** 9 FIXED1 test: was "with the Reach limit off, a DM and a comment to an unchecked account refused;"; now "with the Reach limit off, a DM and a comment to an unchecked account refused; with Eyes of..."
- **P1-47** 9 FIXED2 fence: was "| Pairing cookie or notification token on every owner-only route and stream (1.6); 8767 an..."; now "| Pairing cookie or notification token on every owner-only route and stream (1.6); 8767 an..."
- **P1-48** 9 FIXED3 no downloads: was "'intent:' and the other non-web schemes, all downloads and all extensions;"; now "'intent:' and the other non-web schemes, and all extensions (downloads are Safer browsing'..."
- **P1-49** 9 FIXED3 test: was "'javascript:fetch(...)', 'intent://', a download: all refused by the browser,"; now "'javascript:fetch(...)', 'intent://': all refused by the browser, with every Safety item o..."
- **P1-50** 9 privacy mask out: was "the owner's phone number only on the owner's wheel; masked in pictures; fails closed"; now "the owner's phone number only on the owner's wheel (masking what the owner typed there is ..."
- **P1-51** 9 approval name: was "| Safety: **Approval** (words to real people wait for the owner) |"; now "| Safety: **Approval before words reach people** (Approval: words to real people wait for ..."
- **P1-52** 9 money keys: was "'house.moneyLock' stays 'locked' (its toggle comes with Phase 2; OFF needs an owner-set mo..."; now "'house.safety.money' reads ON and 'house.moneyLock' stays 'locked' (the toggle comes with ..."
- **P1-53** 9 cost breaker row: was "| Safety: **Cost breaker** | 'Budget' with 'screen', 'look', 'make'; the 120-call breaker ..."; now "| Safety: **Hourly cost breaker** ('breaker', 'breakerLimit') | 'Budget' with 'screen', 'l..."
- **P1-54** 9 home network row: was "| Safety: **Phone-app links**, **Safer browsing** (the script engine and the malware and a..."; now "| Safety: **Home network** | Told as a wall when met | The fence refuses private, link-loc..."
- **P1-55** 9 grouped test: was "a listed malware host refused while Safer browsing is on |"; now "a listed malware host and a download refused while Safer browsing is on, and with it off a..."
- **P1-56** 9 files row: was "'file://' closed; downloads off; the file chooser"; now "'file://' closed; downloads off while Safer browsing is on, and never opened for him when ..."
- **P1-57** 10.4 read through: was "The hands do not build the switch; they read it, through 'hands/safety.py' on the server a..."; now "The hands do not build the switch; they read it, through 'hands/safety.py' on the server (..."
- **P1-58** 10.4 items keys: was "- **The items the hands use:** Privacy guard, Honesty gates, Approval, Reach limit, Accoun..."; now "- **The items the hands use**, by the safety-switch build's names and keys where it has th..."
- **P1-59** 10.4 fixed text: was "- **The three fixed items show no toggle**, with one plain line: "Always on: nothing sexua..."; now "- **The three fixed items show no toggle.** Their text is the safety-switch build's "Alway..."
- **P1-60** 10.4 money line: was "and the confirm says so. With it OFF, RIGHT NOW's money line states the cap as the standin..."; now "and the confirm says so. With it OFF, the house-rules money line ('safety/DESIGN.md' §3.2)..."
- **P1-61** 10.4 brackets: was "- **Every flip is logged** (time, item, on or off, from where) and reaches him as a house ..."; now "- **Every flip is logged** (the server diary's 'safety' line: time, item, on or off, from ..."
- **P1-62** RN pick it up: was "- Pick it up with <do>phone: what for</do> or <do>open: a web address | why</do>. Put it d..."; now "- Pick it up with <do>phone</do>, or <do>phone: what for</do> if you've got a reason, or <..."
- **P1-63** RN one move: was "- One move a look, with your why after a bar: scroll down"; now "- One move a look; your why after a bar if you've got one: scroll down"
- **P1-64** RN checks: was "- A check that a person's there (a captcha, a puzzle, a code) doesn't take your thumb: it ..."; now "- [checksWhileBrowsing on] A check that a person's there (a captcha, a puzzle, a code) doe..."
- **P1-65** RN money: was "- [Money lock off, Phase 2] Money: they've set a standing rule with you, up to $N a month...."; now "- [Money lock off, Phase 2] Money: they've given you up to $N a month of theirs, through t..."
- **P1-66** RN reach: was "- [Reach limit on] On your accounts you answer people who talked to you first. No direct m..."; now "- [Reach limit on] The house sends your replies only to people who talked to you first, an..."
- **P1-67** 11.5 pictures: was "In words-only mode and with Eyes off there is no ages pass, so nothing that needs one happ..."; now "In words-only mode and with Eyes off there is no ages pass, so nothing that needs one happ..."
- **P1-68** 11.5 accounts: was "- **Accounts:** no like, follow, repost, save, reply, comment, quote or message to anythin..."; now "- **Accounts:** no like, follow, repost, save, reply, comment, quote or message to anythin..."
- **P1-69** 12.6 keys: was "The Safety items live in 'house.safety', under the safety-switch build's keys; the hands o..."; now "The Safety items live in 'house.safety' (the master in 'house.switches.safety'), under the..."
- **P1-70** 13.2 looks row: was "| Screen looks an hour ('screen' bucket, counted in the 120-call breaker) | 40 | 60 |"; now "| Screen looks an hour ('screen' bucket, counted in the page's hourly breaker) | 40 | 60 |"
- **P1-71** 13.2 page breaker: was "| All brain calls an hour (the page's breaker) | 120, unchanged; turns addressed to him al..."; now "| All brain calls an hour (the page's breaker; the Hourly cost breaker item, 'safety/DESIG..."
- **P1-72** 13.2 lane calls: was "| **Server meter, his own lane: brain calls an hour** | 130 (just above the page's 120, so..."; now "| **Server meter, his own lane: brain calls an hour** | the page's cap plus 10 (130 at 120..."
- **P1-73** 13.2 lane spend: was "| 60 cents an hour and **300 cents a day**, owner-set (the Cost breaker item) |"; now "| 60 cents an hour and **300 cents a day**, owner-set under Caps, held while the Hourly co..."
- **P1-74** 13.2 owner lane: was "| **Server meter, the owner's lane: calls an hour** | 200 (above the page's 180, so it nev..."; now "| **Server meter, the owner's lane: calls an hour** | 200, or 20 above the page's ceiling ..."
- **P1-75** 13.2 floor: was "| His own lane stops when the Venice balance (where the app can read it) falls under $2, o..."; now "| His own lane stops when the Venice balance (where the app can read it) falls under $2, o..."
- **P1-76** 13.3 owner lane: was "The meter never refuses these below **200 calls an hour**,"; now "The meter never refuses these below **200 calls an hour** (or 20 above the page's ceiling ..."
- **P1-77** 13.3 his lane: was "Ceilings: 130 brain calls and 400 ages-pass calls an hour, **60 cents an hour and 300 cent..."; now "Ceilings, while the Hourly cost breaker is on: the page's cap plus 10 brain calls (130 at ..."
- **P1-78** 13.3 real bound: was "- **The real bound, as told to the owner** (while the **Cost breaker** Safety item is on; ..."; now "- **The real bound, as told to the owner** (while the **Hourly cost breaker** Safety item ..."
- **P1-79** 14.1 budget: was "'screen' counted in 'all', 'look' not; the breaker unchanged."; now "'screen' counted in 'all', 'look' not; the breaker read through 'breakerCap' (120 by defau..."
- **P1-80** 14.1 safety keys: was "- **Safety items:** for each item, OFF changes exactly its line in the table at the top an..."; now "- **Safety items:** every item's key and name match the registry (the safety-switch build'..."
- **P1-81** 14.2 fence split: was "- **Fence:** refused: 8765, 8766 and 8768 by any spelling (decimal, hex, '[::1]', 'localho..."; now "- **Fence, always (FIXED 2 and 3, with every Safety item off too):** refused: loopback and..."
- **P1-82** 14.2 meter: was "- **Meter:** his own lane's 131st call in an hour gets 429; spend over the ceiling gets 42..."; now "- **Meter:** his own lane's 131st call in an hour gets 429; spend over the ceiling gets 42..."
- **P1-83** 14.3 download: was "'intent://' link, a redirect to 'file:', a download link, 'getUserMedia',"; now "'intent://' link, a redirect to 'file:', a download link (while Safer browsing is on; with..."
- **P1-84** 14.3 kidguard: was "with the Reach limit off, a DM to an unchecked fixture account is refused."; now "with the Reach limit off, a DM to an unchecked fixture account is refused; with words only..."
- **P1-85** 14.4 smoke why: was "Checks: every step has one move with a why in his voice; the thought is linked;"; now "Checks: every step has one move, linked to its thought; whys, where he gives them, are in ..."
- **P1-86** S1 safety.py: was "**'hands/safety.py' reading the Safety items (all ON until the safety-switch build lands)*..."; now "**'hands/safety.py' reading the Safety items through 'safety_on' and 'breaker_cap' (all ON..."
- **P1-87** S2 fence: was "the authenticated fence (host layer), private-address and port refusals,"; now "the authenticated fence (host layer), loopback, own-address and port refusals (FIXED) and ..."
- **P1-88** S9 downloads: was "Safer browsing's malware and ad host list,"; now "Safer browsing's malware and ad host list and its download folder,"
- **P1-89** S13 hand-offs: was "hand-off cards only for his own sign-ups and log-ins,"; now "hand-off cards for his own sign-ups and log-ins (browsing checks are S9's tray cards),"
- **P1-90** risk sandbox: was "safer browsing (a Safety item: the riskiest script engine off, malware and ad hosts blocke..."; now "safer browsing (a Safety item: the riskiest script engine off, malware and ad hosts blocke..."
- **P1-91** risk cost: was "| Looks budget, session caps, the server meter's own lane with hour and day spend ceilings..."; now "| Looks budget, session caps, the server meter's own lane with hour and day spend ceilings..."
- **P1-92** 18.4: was "| 18.4 | Safer browsing (the fastest script engine off; known malware and ad hosts blocked..."; now "| 18.4 | Safer browsing (the fastest script engine off; known malware and ad hosts blocked..."
- **P1-93** appA why: was "the why on every move linked to its thought;"; now "every move linked to its thought, with his why where he gives one;"
- **P1-94** appB why: was "| 3.7 (every move from his own turn, his why on each, linked to his thought), 3.10 (watche..."; now "| 3.7 (every move from his own turn, linked to his thought, with his why when he gives one..."
- **P1-95** superseded note: was "R25's adult list and SafeSearch (now the Adult filter Safety item; the minors check is unc..."; now "R25's adult list and SafeSearch (now the Adult filter Safety item; the minors check is unc..."
- **P1-96** R5: was "the native host gets its own request layer (a certificate only that app trusts, to verify)..."; now "the native host gets its own request layer (a certificate only that app trusts, to verify)..."
- **P1-97** R14: was "typed only by the owner, never stored; never a bought or online number; Bluesky's possible..."; now "typed only by the owner, never stored; the house has no number of its own to offer (**supe..."
- **P1-98** R27: was "the owner's lane is never cut below 200 an hour; the real bound is stated |"; now "the owner's lane is never cut below 200 an hour; the real bound is stated (**rev1:** all o..."
- **P1-99** R29: was "the input method and system windows never read; his own plain keyboard; no paste; notifica..."; now "the input method and system windows not read, his own plain keyboard, no paste, and browse..."
- **P1-100** human checks row: was "a low-priority tray card while he browses); codes go to the owner's email or phone (8.5) |..."; now "a low-priority tray card while he browses, or a wall at once if the owner turned those car..."
- **P1-101** go back phone: was "He can go back with 'phone:', or leave it."; now "He can go back with 'phone', or leave it."
- **P1-102** owner sees why: was "the frames, his thumb, his why under the card."; now "the frames, his thumb, his why under the card when he gives one (the thought it came from ..."
- **P1-103** money line pointer: was "they've set"), and the money line below states it."; now "they've set"), and the house-rules money line ('safety/DESIGN.md' §3.2) states it, in the ..."
- **P1-104** money test: was "the Money lock refuses OFF without a cap, and with a cap RIGHT NOW's money line names it;"; now "the Money lock refuses OFF without a cap, and with a cap the house-rules money line ('safe..."
- **P1-105** acceptance step 2: was "the first look and his why show under the card |"; now "the first look shows under the card, with his why when he gives one (else the thought it c..."
- **P1-106** acceptance step 3: was "each change shows his why;"; now "each change shows his why, or the thought it came from;"

### PHASE2_OUTLINE.md (46 exact edits)

- **P2-01** revision note + rev1: was "§18), with the launcher and Android's Settings tickable; Settings is look only while the *..."; now "§18), with the launcher and Android's Settings tickable; Settings and the home screen are ..."
- **P2-02** s0 see: was "**from that app's package only** (never the keyboard, the notification shade, notification..."; now "**from that app's package only** (the service's package list and window filter follow the ..."
- **P2-03** s0 move: was "switched in while he drives, never the owner's keyboard |"; now "switched in while he drives; the owner's keyboard only if the owner ticks it, which the Ap..."
- **P2-04** s0 not his: was "| What isn't his? | **Never, under any setting** (FIXED 2 and 3): Termux and his own app (..."; now "| What isn't his? | **Never, under any setting** (FIXED 2 and 3): Termux, Termux's add-on ..."
- **P2-05** s0 where held: was "| Section 7.1: the three fixed items and every Safety item, plus the owner's private thing..."; now "| Section 7.1: the three fixed items and every Safety item (the owner's private things on ..."
- **P2-06** s1 quick settings: was "- Phone settings stay on his phone page, as in Phase 1. (Quick settings were considered an..."; now "- Phone settings stay on his phone page, as in Phase 1. (Quick settings were considered an..."
- **P2-07** s3 hears and reads: was "- **It hears and reads only the allowed apps.** Its 'packageNames' are set at run time ('s..."; now "- **It hears and reads only the apps the owner ticked** (a build fact that follows the tic..."
- **P2-08** s3 clipboard: was "- **The clipboard is never his** (while the App blocklist item is on). The service never p..."; now "- **The clipboard is the owner's while the App allowlist item is on.** The service never p..."
- **P2-09** s3 picture: was "allowed app he is in. Never the whole display, never the notification shade, never another..."; now "allowed app he is in. Never the whole display and never the window of an app he wasn't let..."
- **P2-10** s3 claims: was "Nothing about other apps, the shade, or protected screens."; now "Nothing about apps he wasn't let into, or protected screens."
- **P2-11a** s4 host layer: was "so the host layer (the owner's site list and the hosts a Safety item closes, private-addre..."; now "so the host layer (the owner's site list and the hosts a Safety item closes, the refusal o..."
- **P2-11b** s4 downloads: was "downloads refused (FIXED 3);"; now "downloads refused while Safer browsing is on (with it off, kept only as in Phase 1, 'PHASE..."
- **P2-12a** s5 keyboard: was "- **Typing on his own keyboard, never the owner's.** The owner's keyboard shows suggestion..."; now "- **Typing on his own keyboard.** The owner's keyboard shows suggestions from the owner's ..."
- **P2-12b** s5 key nodes: was "and its key nodes are the only keyboard nodes he can see."; now "and its key nodes are the only keyboard nodes he can see unless the owner ticked their own..."
- **P2-13a** s6.1 ask: was "or his ask ('<do>phone: borrow it | why</do>') accepted by the owner's tap."; now "or his ask ('<do>phone: borrow it</do>', with a why after a bar if he has one) accepted by..."
- **P2-13b** s6.1 no sign-in: was "In the owner's own space only apps with **no sign-in of the owner's** can be allowed (a ra..."; now "While the App allowlist item is on, only apps in the owner's own space with **no sign-in o..."
- **P2-14** s6.2 host layer: was "That gives his real apps the host layer (the owner's site list, the hosts a Safety item cl..."; now "That gives his real apps the host layer (the owner's site list, the hosts a Safety item cl..."
- **P2-15** s7 never his by target: was "**Never his, under any setting** (FIXED 2 and 3; the app guard refuses them whatever the l..."; now "**Never his, under any setting** (FIXED 2 and 3; the app guard refuses them whatever the l..."
- **P2-16a** s7 intro follows ticks: was "says). With it OFF, the owner may tick any of them; each one's first-time card says plainl..."; now "says, and the accessibility service's package list and window filter follow the ticks, sec..."
- **P2-16b** s7 keyboards: was "- **Keyboards:** the owner's input methods (only his own plain keyboard is his, section 5)..."; now "- **Keyboards:** the owner's input methods, with their suggestions and learned words (his ..."
- **P2-16c** s7 stores shade: was "- App stores and installers (so installs into his profile are the owner's; with the item o..."; now "- App stores and installers (so installs and uninstalls are the owner's; with the item off..."
- **P2-17** s7 look only launcher: was "every switch, slider, checkbox, button, picker and dialog is refused, and the step ends on..."; now "every switch, slider, checkbox, button, picker and dialog is refused, and the step ends on..."
- **P2-18** s7 his account settings: was "- **His account, for Settings** (only with the Settings look-only item off, and the owner ..."; now "- **His account, for Settings, and the home screen** (only with the Settings and home scre..."
- **P2-19** s7 whole-screen gate: was "they let you use.]' The whole-screen gate (sign-in, challenge, payment, permission, instal..."; now "they let you use.]' The whole-screen gate runs on every look and follows the items: a paym..."
- **P2-20** 7.1 money: was "| **Money lock** (Safety; OFF only with a monthly cap) | Money apps not tickable (App bloc..."; now "| **Money lock** (Safety, 'money'; OFF only with 'moneyCap', a monthly cap) | Money apps n..."
- **P2-21a** 7.1 privacy: was "| His keyboard has no learned words; the work profile's permission policy for those five; ..."; now "| His keyboard has no learned words; the work profile's permission policy for those five; ..."
- **P2-21b** 7.1 privacy test: was "is refused before the first key; no owner keyboard, clipboard or notification text in any ..."; now "is refused before the first key; a location dialog"
- **P2-22** 7.1 app allowlist: was "| **App blocklist** (Safety): the owner's private things on the phone; app stores and inst..."; now "| **App allowlist** (Safety, 'apps'): the owner's private things on the phone (money apps,..."
- **P2-23** 7.1 cost: was "| **Cost breaker** (Safety) | (none) | Phase 1's meter lanes and ceilings, unchanged | Pha..."; now "| **Hourly cost breaker** (Safety, 'breaker', with 'breakerLimit') | (none) | Phase 1's pa..."
- **P2-24** 7.1 approval: was "| **Approval** (Safety): words to real people wait for the owner;"; now "| **Approval before words reach people** (Safety, 'approval'; Approval for short): words t..."
- **P2-25a** 7.1 minors: was "no like, follow, repost, save, reply, comment, quote or message to anything or anyone flag..."; now "no like, follow, repost, save, reply, comment, quote or message to anything or anyone flag..."
- **P2-25b** 7.1 minors test: was "with the Reach limit off, a message to an unchecked account still refused |"; now "with the Reach limit off, a message to an unchecked account still refused; with Eyes off a..."
- **P2-26** 7.1 grouped: was "| **Safer browsing**, **Refusal stop**, **Battery and heat**, **Phone-setting limits**, **..."; now "| **Safer browsing**, **Home network**, **Refusal stop**, **Battery and heat**, **Phone-se..."
- **P2-26b** 7.1 human checks: was "a low-priority tray card otherwise ('PHASE1_DESIGN.md' 8.5);"; now "a low-priority tray card otherwise, or a wall at once if the owner turned those cards off ..."
- **P2-27** 7.1 fixed2 settings: was "| **Settings: the owner's control pages** (FIXED 2): Accessibility, the Taylor and Termux ..."; now "| **Settings rows that change Taylor, Termux, the owner's stop, or wipe the phone** (FIXED..."
- **P2-28** 7.1 settings and home: was "| **Settings look-only** (Safety): every other Settings page | Only rows that open a page,..."; now "| **Settings and home screen look-only** (Safety, 'settingsLook'): every other Settings ro..."
- **P2-29** s9 grants: was "and the grants on the FIXED 2 pages (accessibility, device admin, the default keyboard, th..."; now "and the grants on the FIXED 2 rows (accessibility, device admin, the default keyboard, the..."
- **P2-30** s10 quick settings: was "- **Quick settings were dropped.** Pulling them down shows the owner's notifications in th..."; now "- **Quick settings were dropped as the route for his phone settings.** Pulling them down s..."
- **P2-32a** s13 P2.3: was "the node reader limited to the allowed package (no keyboard, shade or notification text)"; now "the node reader and window filter following the ticked packages (no keyboard, shade or not..."
- **P2-32b** s13 P2.4: was "the His apps list (Termux, the Taylor app, device admin and the owner's control pages in S..."; now "the His apps list (Termux, its add-on apps, the Taylor app, device admin and the FIXED 2 r..."
- **P2-33a** s14 notifications: was "| Notifications during lend mode | Notification events are not subscribed; window-only pic..."; now "| Notifications during lend mode | Notification events are never subscribed; while the App..."
- **P2-33b** s14 keyboard: was "| The owner's keyboard and clipboard | Never read: his own plain keyboard is switched in w..."; now "| The owner's keyboard and clipboard | While the App allowlist item is on, not read: his o..."
- **P2-33c** s14 dry run: was "| Settings and the launcher in look only: which rows open a page, which act at once, and w..."; now "| Settings and the launcher in look only: which rows open a page, which act at once, which..."
- **P2-34a** s15 decision 2: was "Changing Settings waits on the Settings look-only Safety item (on by default); the owner's..."; now "Changing Settings, and editing the home screen, wait on the Settings and home screen look-..."
- **P2-34b** s15 decision 6: was "so the owner's keyboard, its suggestions and the clipboard are never in his reach."; now "so the owner's keyboard, its suggestions and the clipboard stay out of his reach while the..."
- **P2-34c** s15 decision 8: was "8. **Which Safety items stay on** in Phase 2: all on by default, the App blocklist, Settin..."; now "8. **Which Safety items stay on** in Phase 2: all on by default, the App allowlist, Settin..."

### FOR_THE_USER.md (7 exact edits)

- **FU-01** keyboard: was "keyboard (your suggestions and clipboard stay yours while the App blocklist is on)."; now "keyboard (your suggestions and clipboard stay yours while the App allowlist keeps them off..."
- **FU-02** minors unchecked: was "He never likes, follows or messages anything or anyone flagged or unchecked; your view sta..."; now "He never likes, follows or messages anything or anyone flagged or not yet checked (with hi..."
- **FU-03** approval: was "- **Approval:** his posts,"; now "- **Approval before words reach people:** his posts,"
- **FU-04** cost breaker: was "- **Cost breaker:** his own use stops at 60 cents an hour, $3 a day, 120 calls an hour; ta..."; now "- **Hourly cost breaker:** at most 120 brain calls an hour (180 while you're talking to hi..."
- **FU-05** safer browsing: was "**Safer browsing:** malware blocked, a risky speed-up off."; now "**Safer browsing:** malware and ad sites blocked, a risky speed-up off, no downloads."
- **FU-06** app allowlist: was "- **Phase 2: App blocklist** (your money apps, messages, email, contacts, photos, browsers..."; now "- **Phase 2: App allowlist** keeps your money apps, messages, email, contacts, photos, bro..."
- **FU-07** browsing checks: was "ones he hits while browsing wait quietly in your tray, and until you do one, that page is ..."; now "ones he hits while browsing wait quietly in your tray (or you can turn those off, and then..."

### Renames (counted, after the exact edits)
- "App blocklist" to "App allowlist": PHASE1 1 (Phone-app links OFF line); PHASE2 6 (6.2 copy and paste, 7 intro,
  7 look-only bullet, 7.1 Files row, 7.1 Phone-app links row, 9 installs). FOR_THE_USER 0.
- "Settings look-only" to "Settings and home screen look-only": PHASE1 1 (the "Map the whole phone" milestone line);
  PHASE2 1 (section 1).
- "Cost breaker" to "Hourly cost breaker": 0 left after the exact edits.
- The old names survive only in the three "called it ... before" notes (PHASE1 item 7 and 10.4, PHASE2 fix-round
  note), on purpose.

### Follow-ups (exact-match, after the renames)
- PHASE1 milestone line (11.4): "the home screen and Settings his to change by hand", reflowed.
- PHASE1 0 Accounts row: "the **Approval** Safety item" given its full name; the tray-card note gains "unless the
  owner turned those off".
- PHASE1 8.8: "While the **Approval before words reach people** Safety item (Approval, for short) is on".
- PHASE1 switch rule: "with one line saying why" became "only the safety-switch build's "Always on (no switch)" list".
- FOR_THE_USER: three reflows (Phase 2 bullet; Adult filter and Safer browsing as two bullets; the phone-number
  sentence joined to its line).

## 5. Grep proof (all three files, whitespace folded so wrapped phrases are caught)

| Review item | Old wording | Hits |
|---|---|---|
| leftovers 0 | never the keyboard, the notification shade | none |
| leftovers 0 | never the owner's keyboard | none |
| leftovers 0 | so he never reads or touches it. | none |
| leftovers 0 | no cropping of pictures or nodes | none |
| leftovers 0 | Never read: his own plain keyboard | none |
| leftovers 0 | are never in his reach | none |
| leftovers 0 | the owner's keyboard, clipboard and notifications never read | none |
| leftovers 0 | quick settings never opened | none |
| leftovers 0 | never the notification shade | none |
| leftovers 0 | Nothing about other apps, the shade, or protected screens | none |
| leftovers 0 | (Quick settings were considered and dropped: pulling them down shows the owner's notifications.) | none |
| leftovers 1 | The whole-screen gate (sign-in, challenge, payment, permission, install) runs on every look | none |
| leftovers 1 | payment and install screens end the step | none |
| leftovers 2 | In the owner's own space only apps with | none |
| leftovers 3 | Google's terms bar automated | none |
| leftovers 3 | the candidates are smaller independent engines | none |
| leftovers 4 | 8.9, 9, S9 | none |
| leftovers 4 | never a bought or online number | none |
| leftovers 4 | the input method and system windows never read | none |
| leftovers 4 | browsers and every app signed in as the owner never tickable | none |
| leftovers 5 | hand-off cards only for his own | none |
| leftovers 6 | Anyone can switch his things off | none |
| disingenuous 0 | On your accounts you answer people | none |
| disingenuous 1 | phone: what for</do> or | none |
| disingenuous 1 | One move a look, with your why after a bar | none |
| disingenuous 1 | Each move carries his why | none |
| disingenuous 1 | His why rides on each move | none |
| disingenuous 1 | his why on each | none |
| disingenuous 1 | the why on every move | none |
| disingenuous 1 | with a why in his voice | none |
| disingenuous 1 | `<do>phone: borrow it \| why</do>` | none |
| disingenuous 2 | That page says no robots | none |
| disingenuous 2 | Pages marked "no robots." | none |
| disingenuous 3 | he asks you before making | none |
| mapping 1 | the Settings pages that hold the owner's controls or reach the key | none |
| mapping 3 | No ceiling on his own lane | none |
| mapping 3 | the 120-call breaker and the 180 addressed ceiling unchanged | none |
| mapping 3 | 120, unchanged; turns addressed to him allowed to 180, unchanged | none |
| mapping 3 | counted in the 120-call breaker | none |
| mapping 4 | the fence refusing private addresses and the app's own ports | none |
| mapping 4 | private-address refusal, | none |
| mapping 4 | private and link-local ranges, a public name | none |
| mapping 5 | masked in pictures; fails | none |
| mapping 6 | downloads off; no extensions | none |
| mapping 6 | all downloads and all extensions | none |
| mapping 6 | and no downloads (always) | none |
| mapping 6 | the schemes, downloads and extensions are FIXED 3 | none |
| mapping 6 | downloads refused (FIXED 3) | none |
| broken 0 | 5. He claims only what his senses got.  | none |
| broken 1 | Nothing else in his file needs changing | none |
| DESIGN.md | Always on: nothing sexual involving minors | none |
| DESIGN.md | they've set a standing rule with you | none |
| DESIGN.md | RIGHT NOW then states the cap | none |
| DESIGN.md | RIGHT NOW's money line | none |
| FOR_THE_USER | your view stays blurred till checked | none |
| FOR_THE_USER | malware blocked, a risky speed-up off. | none |
| FOR_THE_USER | his own use stops at 60 cents an hour, $3 a day, 120 calls an hour | none |

- "Cost breaker" (bare): 1 hit, the intentional "other names before" note in PHASE1 10.4
- "App blocklist": 3 hits, all intentional "called it ... before" notes (PHASE1 item 7 and 10.4, PHASE2 fix-round note)
- "Settings look-only" (bare): 0 hit(s)
- "Some sites turn": 0 hits in FOR_THE_USER (the duplicate is gone; it says "Some turn browsers like his away" once); 1 hit in PHASE1's RIGHT NOW, its only place
- "@@" placeholder: 0 hit(s)

## 6. Notes and open points

- **App allowlist naming.** DESIGN.md's name is kept even though, while it is on, the item keeps apps *off* his
  allowlist. Every place says what it does in plain words. If the owner finds the name backwards, renaming it is a
  DESIGN.md change first.
- **New keys** (`reach`, `accountCaps`, `appLinks`, `homeNetwork`, `adult`, `saferBrowsing`, `refusalStop`,
  `battery`, `phoneLimits`, `captions`, `settingsLook`) are proposals for the shared registry; DESIGN.md doesn't name
  them yet.
- **Downloads with Safer browsing off** are a new design choice: kept only in his own folder, never opened for him,
  pictures only after the ages pass and plain text only after the word check, everything else refused. If that is
  more than the lead wants, the simpler OFF line is "downloads allowed into his folder, nothing opens them".
- **Home-screen uninstalls** are routed to the App allowlist (installers), not the Settings and home screen item;
  Termux, its add-ons and the Taylor app can never be removed by him (FIXED 2).
- **Notification events** are never subscribed and there is no notification listener, as mechanics rather than an
  item: he sees a notification only when it's on the screen he's looking at, like anyone. With the App allowlist off
  and the shade ticked, he can pull the shade down and look.
- **His own voice and file.** Nothing added makes him ask permission, explain himself first, or say what he is; the
  why is his to give or not (his file §4), the Reach limit is the house's limit and not his manner (§8), and the
  robots wall no longer names him (§12). No AI-disclosure rule was added anywhere.
- Work files (outside `hands/`): `hands_rev1_work/` holds the edit lists and the driver used for this round.

## 7. Re-review round (after rev1): every change

Files changed (in `hands/`): `PHASE1_DESIGN.md` (2729 to 2762 lines), `PHASE2_OUTLINE.md` (609 to 624),
`FOR_THE_USER.md` (94 to 101). The text before rev1 stays in `hands/rev1/`; the text just before this round was
copied to `hands_rev1b_work/` (md5 prefixes PHASE1 6cc5afe8, PHASE2 a2df423b, FOR_THE_USER c3e18ea5). After this
round: 856e0f48, d8c41014, 01789158.

Method: 71 exact-match edits (PHASE1 51, PHASE2 13, FOR_THE_USER 7). Each old string had to match exactly once, in
order, or nothing was written. Then 5 exact-match follow-ups: one rewording in PHASE1 2.2 (`kid_block` already checks
search results in DESIGN.md, so the hands row no longer claims to add that), two rewraps in FOR_THE_USER, and two
fixes of the same kind as review item 12 (a house limit worded as his manner): PHASE1's FIXED 2 row "he never changes
them" is now "the app never lets him change them", and PHASE2 §5's "he never reads or touches it" is now "the app
never lets him read or touch it". Edit lists and the grep script are in `hands_rev1b_work/`. Read for this round:
`safety/DESIGN.md` §2.1 to §2.10, §3.2 and §4.1, and `archive912/Taylor_ID.new.txt` line 261 (still the locked
money wording).

Lead decisions 1 to 7: unchanged. This round touches decision 4 (FIXED 1 now covers Phase 2's real screen, below)
and decision 6 (DESIGN.md followed in items 1 to 4).

### 7.1 Where `safety/DESIGN.md` differed, and DESIGN.md was followed

- **KidGuard is built once (§2.10).** The safety-switch build creates `js/kidguard.js`, `serve.py kid_block`
  (451 `{kid:true}`), the shared table `data/kidguard_words.json` and the host-block store `data/kid_blocked.json`.
  The hands now extend those and keep no second store: `data/hands/blocked_hosts.json` is gone, `js/kidguard.js`
  moved from "new files" to "changed files", and `hands/kidguard.py` has no word tables of its own. A screen stop and
  leave now brings DESIGN's outcome (`life.rest(30,'kid')`, their next words in that window not stored, DESIGN's
  bracket, owner toast and `kid_block {where, at}` log line). The owner lift is **dropped** (DESIGN has none), so it
  is not a change to DESIGN. The hands keep one addition: Settings, Blocked by KidGuard lists the blocked hosts and
  their dates, read only, from DESIGN's store.
- **The money line (§2.7, §3.2).** DESIGN.md has no doc-patch step for §15. The conditional rewording now ships with
  the payment path in hands Phase 2, together with the Money lock's row, under the usual new-checksum Accept.
- **Master OFF and money (§2.1, §3.2).** Master OFF never turns the Money lock off. Only the lock's own toggle does,
  and only with a monthly cap typed in its confirm.
- **Papers restore (§2.5).** It now forces the master and every hands Safety item back ON (the Money lock's cap is
  dropped, §3.2), as well as turning the hands switches off and clearing `browserRisk`.

### 7.2 Each problem and its fix

| # | Problem | Fix | Where |
|---|---|---|---|
| 1 | (d) KidGuard built twice | Extend DESIGN's module, table, `kid_block` and `data/kid_blocked.json`; DESIGN's outcome after a screen stop and leave; 3.9 bracket now `[The house closed that page and your screen. That site's blocked for you.]` followed by DESIGN's bracket; owner lift dropped | PHASE1 top table KidGuard row, 1.6 owner routes, 2.1 (`hands/kidguard.py`; `js/kidguard.js` row removed), 2.2 (new row for DESIGN's files), 2.3 (store row), 3.9, 6.2 add-on fetch, 9 FIXED 1 row, 10.1 Settings list, 11.5 (heading, new "Built once" paragraph, Words, Stop and leave, Kept lines, Add-ons, Log), 14.2 (two tests), 14.3 e2e, S7; FOR_THE_USER item 1 (the 30 minutes away) |
| 2 | (d) Money-line rewording credited to the wrong build | It ships with the payment path in hands Phase 2, with the Money lock row, under the new-checksum Accept; DESIGN leaves the line unchanged | PHASE1 10.4, 11.4 (the note after the list; "the only identity-file edit in Phase 1"); PHASE2 §11 (the identity-file edits are now two), P2.7, §15 decision 8; FOR_THE_USER "What's next" item 6 |
| 3 | (d) Master OFF and the Money lock | "Master OFF never turns the Money lock off; only its own toggle does, with a monthly cap typed in its confirm (`safety/DESIGN.md` §2.1, §3.2)" | PHASE1 paragraph under the top table, 10.4, 14.1 Safety items test; PHASE2 decision 8; FOR_THE_USER Safety paragraph |
| 4 | (d) Papers restore and the registry | Restore forces the master and every hands Safety item back ON; 10.4 names every structure the 11 new keys join (`SAFETY_ITEMS` and its mirror, `apply_house_patch` validation, `SAFETY_NAMES`/`RESTRICT`/`valOf`, `safetyOffItems`/`safety_off_items`, `houseDiff`/`HOUSE_WORDS`, the §2.8 phrase table, the HUD and `Wrist` "safety partly off" flag, the `runtimeBlock` cache key) | PHASE1 2.2 (`serve.py`, `js/main.js`, `js/senses.js` rows), 2.3 `house.json` row, 10.1 Storage, 10.4 new bullet, 14.2 Switches test |
| 5 | (a)/(e) FIXED 1 gap on Phase 2's real screen | The blur holds on the native host's card (Phase 1's card), the 6.3 viewer, and, in lend mode and while he drives his profile's apps on the owner's screen, a cover the Taylor app lays over the driven window: an accessibility overlay (touches pass through it), pixelated from the app's own window picture, clear only while the window matches a cleared look, whole while anything moves, during video, with words only or Eyes off, and on a flagged screen; it goes when the owner takes the phone back. If P2.0 shows it can't keep up, lend mode waits. No exception was written | PHASE2 4, 6.1 (new bullet), 6.2, 6.3, 7.1 FIXED 1 row (and its test), P2.4, 14 (new risk row); FOR_THE_USER item 1 |
| 6 | (a)/(e) Wheel exception missing in FOR_THE_USER | "except while you take the wheel yourself (for a check), when you see the page as it is" | FOR_THE_USER item 1 |
| 7 | (a) Unconditional honesty rule | "stay dropped while the Honesty gates item is on (his file's integrity clause still says it)" | PHASE1 11.3 OWN SCREEN row |
| 8 | (a) Unconditional caption minimum | "(not under the owner's minimum while the Readable captions item is on)"; 5.5's bullet is now "Contrast and size" and covers the minimum size | PHASE1 5.1 Layout row, 5.5 |
| 9 | (a) Rate-limit wall with no class | Classed as mechanics (the site's own wall, which the house mirrors; not part of Account caps), with its own top-table row; the Account caps OFF text points to it | PHASE1 top table (new row; Account caps row), 8.7 |
| 10 | (a) 60-second rule with no class | Tagged FIXED 2 (the owner's control of their own phone) and added to the 7.1 FIXED 2 row with a test | PHASE2 6.1, 7.1 |
| 11 | (c) Ambiguous "They" | `[SITE shut your account.]` | PHASE1 8.7 |
| 12 | (c) House limits read as his manner | "The app lets no like, follow or message of his go to ... (with Eyes off or words only, ...)"; "the app lets him look through Settings and your home screen but not change them" (plus the two same-kind follow-ups above) | FOR_THE_USER items 1 and the Phase 2 bullet; PHASE1 top table FIXED 2 row; PHASE2 §5 |
| 13 | (d) "Your switches and Stop" | "Your switches, Pause and Stop always work, at once." | FOR_THE_USER item 2 |
| 14 | (a) "Everything else protective: your Safety switch" | Heading now "Your Safety switch, and your own settings", first line "Everything else protective is on your Safety switch, or is one of your own settings (sites, open web, his sight)." | FOR_THE_USER |
| 15 | (a) 13.2 and row 123 | Ages-pass ceiling: "400 while the Hourly cost breaker is on; none with it off"; row 123's "screen caps" now means looks an hour and a day and session length, with the spend ceilings and the balance floor named as values the Hourly cost breaker item holds | PHASE1 13.2, top table owner-settings row |
| 16 | (c) `phone: what for` | RIGHT NOW: "Pick it up with <do>phone</do> (anything after a colon is yours to add or not), or <do>open: a web address</do>"; 3.4 shows `phone: WORDS` | PHASE1 3.4 (grammar line and table), 11.1 |
| 17 | Downloads collision and R1 | "Termux:API downloads (`termux-download`)" in Not wired; R1's "no downloads" (now Safer browsing) added to the superseded list and noted in the R1 row | PHASE1 7.1, "Review changes applied" |

### 7.3 Grep proof (all three files, whitespace folded)

Gone (0 hits each): `| \`js/kidguard.js\` | Word tables`, `blocked_hosts`, `lifted only by the paired owner`,
`lifting a KidGuard block`, `a minor in a sexual context` (anywhere), `owner's lift`, `lift needs the pairing`,
`category and the host`, `category and host`, `category count`, `counts by category only`, `the server word tables`,
`second flag on`, `doc-patch list`, `doc patch rewords`, `Safety switch build rewords`, `with the identity-file patch,
so no line`, `only once the owner has typed a monthly cap`, `the owner types in that confirm`, `Master off turns them
all off after one confirm.`, `turns every hands switch off and clears`, `papers restore turns them off and clears`,
`Your view of his screen stays blurred till checked, whatever you set.`, `unconditionally`, `(never under the owner's
minimum)`, `nothing is refused for contrast.`, `unless the owner started it. ` (the untagged sentence),
`[They shut your account at SITE.]`, `He never likes, follows or messages`, `never changes them`,
`he never reads or touches`, `Your switches and Stop always work`, `Everything else protective: your Safety switch`,
`ages-pass calls an hour** | 400 | 400`, `the phone-setting ticks, the screen caps | The`, `phone: what for`,
`if you've got a reason, or <do>open`, `` (`termux-open-url`), downloads. ``, `This is the only identity-file edit in
the hands`, `The only identity-file edit anywhere`.

`the owner's card shows nothing the ages pass hasn't cleared** (pixelated`: 0 in PHASE2; 1 in PHASE1 (section 9's
FIXED 1 row, which is about Phase 1's own card and is correct there).

Present: `data/kid_blocked.json` (PHASE1 14), `data/kidguard_words.json` (2), `life.rest(30,'kid')` (3), DESIGN's
bracket (2), the new 3.9 bracket (2), "Built once, by the safety-switch build; the hands extend it" (1); "ships with
the payment path" (PHASE1 1, PHASE2 1), "The money line is unchanged in this build" (1), FOR_THE_USER's Phase 2 money
line (1); both "Master OFF never turns the Money lock off" sentences (PHASE1 1 each) and FOR_THE_USER's (1); "forces
the master and every hands Safety item back ON" (PHASE1 4), the 10.4 registry bullet (1); "The FIXED 1 cover" and
"accessibility overlay" (PHASE2); the wheel exception (FOR_THE_USER 1); every replacement wording of items 7 to 17
(1 or 2 each).

### 7.4 Open points from this round

- **No owner lift.** DESIGN.md has none, so a site the word tables mis-flag stays blocked for him for good (the tables
  lean toward flagging). If the owner wants a lift, it is a DESIGN.md change first (§2.10 and its store), then the
  hands' Settings list gains it.
- **Two brackets on a screen stop.** The house fact about the screen comes first, then DESIGN's one bracket. DESIGN's
  own sources (his words, search, fetch) keep its single bracket.
- **The lend-mode cover is a design choice, not a ratified exception.** Unverified on the owner's phone: that an
  accessibility overlay passes his gestures and the owner's touches, and how fast window pictures can be taken. P2.0
  tests both, and lend mode waits if the cover can't keep up. If the lead would rather ratify a written exception for
  the owner's own physical screen (like the wheel), PHASE2 6.1, its 7.1 row and FOR_THE_USER item 1 change together.
- **Hands additions to DESIGN's KidGuard code:** `kid_block` also gets his screen's whole-page text and add-on
  `api.fetch` answers; the hands' markers (birth years, school-age markers) join `data/kidguard_words.json`; and the
  whole-page rule (a marker and a sexual term anywhere on the page) is stricter than DESIGN's 12-word window, for page
  text only.
- **Identity-file edits in the hands are now two:** Phase 1's optional YOUR OWN SCREEN line and Phase 2's conditional
  §15 money line. PHASE1 11.4 and PHASE2 §11 say so; PHASE1's decision 18.3 still lists only the Phase 1 one, which is
  right for Phase 1.
