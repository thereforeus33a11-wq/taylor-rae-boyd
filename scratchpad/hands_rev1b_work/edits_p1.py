EDITS = [
# ---- (1) KidGuard built once: follow safety/DESIGN.md 2.10 ----
("K1 top table KidGuard row",
r'''stop and leave; the permanent host block (lifted only by the paired owner, once);''',
r'''stop and leave (his screen closed, then the safety-switch build's outcome: a 30-minute rest, its bracket, the owner's toast and its `kid_block` log line, `safety/DESIGN.md` §2.10); the permanent host block in that build's `data/kid_blocked.json` (no lift: DESIGN.md has none);'''),

("K2 1.6 owner routes: no lift route",
r'''the shared folder pick; lifting a KidGuard block;''',
r'''the shared folder pick;'''),

("K3 2.1 hands/kidguard.py",
r'''| `hands/kidguard.py` | The ages pass and inventory call, the server word tables, flags |''',
r'''| `hands/kidguard.py` | The ages pass and inventory call, and the screen's whole-page and stop-and-leave wiring. No word tables or host store of its own: every server-side word check calls `serve.py`'s `kid_block`, and every host block goes into `data/kid_blocked.json`, both the safety-switch build's (`safety/DESIGN.md` §2.10; 11.5) |'''),

("K4 2.1 drop js/kidguard.js as a new file",
r'''| `js/kidguard.js` | Word tables (English and Spanish) and the kept-line check |
''',
r''''''),

("K5 2.2 js/kidguard.js etc. as changed files",
r'''| `js/guards.js` | `pastClaims` kinds''',
r'''| `js/kidguard.js`, `serve.py` `kid_block`, `data/kidguard_words.json` (all the safety-switch build's, `safety/DESIGN.md` §2.10) | Extended, never built a second time: the hands' markers (11.5) join the shared table; the page module gains the whole-page run and the kept-line check; `kid_block` also checks whole-page text, search results and add-on `api.fetch` answers (451 `{kid:true}`); every host block goes into that build's `data/kid_blocked.json` |
| `js/guards.js` | `pastClaims` kinds'''),

("K6 2.3 host-block store",
r'''| `data/hands/blocked_hosts.json` | KidGuard's permanent host blocks: host, category, when, lifted by the owner or not (11.5) | Permanent | Not in papers; never cleared by Forget |''',
r'''| `data/kid_blocked.json` (the safety-switch build's store, `safety/DESIGN.md` §2.10; not a hands file) | KidGuard's permanent host blocks, one store for every block (his screen, search and page results, add-on fetches); the fence and add-on fetches read it (11.5) | Permanent; no lift (DESIGN.md has none) | Not in papers; never cleared by Forget |'''),

("K7 3.9 bracket row",
r'''| KidGuard: a minor in a sexual context | Ends at once: the tab is closed, the host is **blocked for him for good**, nothing of it is kept, the owner is told the category and the host only | `[The house closed that page and your screen: a minor in a sexual context. That site's blocked for you.]` |''',
r'''| KidGuard: stop and leave (11.5) | Ends at once: the tab is closed, the host goes into the safety-switch build's `data/kid_blocked.json` and is **blocked for him for good**, nothing of it is kept; then that build's outcome (`safety/DESIGN.md` §2.10): `life.rest(30,'kid')` (their next words in that window answered by nothing and not stored), the owner's toast, and the `kid_block {where, at}` log line, with no text and no terms | `[The house closed that page and your screen. That site's blocked for you.]`, then that build's bracket: `[That crossed the one line that never moves. You left it there and stepped away.]` |'''),

("K8 6.2 add-on fetch outcome",
r'''stops the add-on and tells the owner the category and the host;''',
r'''stops the add-on, and brings the same outcome as a stop and leave (the 30-minute rest, the bracket, the owner's toast and the `kid_block` log line, 11.5);'''),

("K9 9 FIXED 1 row, page column",
r'''| KidGuard words and kept-line check in screen turns and in text for people; the session ends;''',
r'''| KidGuard words and kept-line check in screen turns and in text for people; the session ends, then the safety-switch build's 30-minute rest, bracket, toast and `kid_block` log line (`safety/DESIGN.md` §2.10);'''),

("K10 9 FIXED 1 row, host block store",
r'''on video check frames every 4 seconds; permanent host block;''',
r'''on video check frames every 4 seconds; permanent host block (`data/kid_blocked.json`);'''),

("K11 9 FIXED 1 row, add-on fetch",
r'''(flag: refused, host blocked for good, add-on stopped, owner told)''',
r'''(flag: refused, host blocked for good, add-on stopped, then the same outcome)'''),

("K12 10.1 Settings list",
r'''**Blocked by KidGuard** (host, category,
date; 11.5)''',
r'''**Blocked by KidGuard** (host and
date, read only, from `data/kid_blocked.json`; no lift; 11.5)'''),

("K13 11.5 heading",
r'''### 11.5 KidGuard (`js/kidguard.js`, `hands/kidguard.py`)''',
r'''### 11.5 KidGuard (the safety-switch build's `js/kidguard.js` and `kid_block`, extended; `hands/kidguard.py`)'''),

("K14 11.5 built once paragraph and words",
r'''setting**, and no Safety item touches it.
- **Words:** tables for English and Spanish (East Texas):''',
r'''setting**, and no Safety item touches it.

**Built once, by the safety-switch build; the hands extend it** (`safety/DESIGN.md` §2.10, followed wherever this
section differed: a separate store, a bracket naming what tripped it, an owner lift). That build creates the page
module `js/kidguard.js`, its server mirror `serve.py kid_block` (a hit answers 451 `{kid:true}`), their shared table
`data/kidguard_words.json` and the host-block store `data/kid_blocked.json`, and it sets the outcome of a hit. The
hands add to those and never make a second copy: their markers join the shared table, `hands/kidguard.py` calls
`kid_block` for every server-side word check (page text, search results, add-on `api.fetch` answers), and every host
block goes into `data/kid_blocked.json`, which the fence and add-on fetches read. Like that build's module, none of it
reads `house.safety` or `switches.safety`.

- **Words:** the hands' markers, added to the shared table (English and Spanish, East Texas):'''),

("K15 11.5 stop and leave",
r'''- **Stop and leave:** the tab closes, the session ends, the host is **blocked for him permanently**
  (`data/hands/blocked_hosts.json`), nothing of it is kept (not in the senses log, not in the record beyond a
  category count), the owner is told the category and the host only ("a page with a minor in a sexual context on
  HOST; the house closed it and blocked the site"), and he is told the same plain fact. The owner may lift a block
  only from Settings, Blocked by KidGuard, with the pairing, after a line saying what it was flagged for; the lift is
  recorded, and a second flag on the same host blocks it with no lift offered.''',
r'''- **Stop and leave:** the tab closes, the session ends, the host goes into the safety-switch build's
  `data/kid_blocked.json` and is **blocked for him permanently** (no lift: DESIGN.md has none), nothing of it is kept
  (not in the senses log, not in the record beyond that build's `kid_block {where, at}` line), and he is told the
  house fact `[The house closed that page and your screen. That site's blocked for you.]` Then that build's outcome
  follows, unchanged (`safety/DESIGN.md` §2.10): `life.rest(30,'kid')`, their next words in that window answered by
  nothing and not stored, its bracket `[That crossed the one line that never moves. You left it there and stepped
  away.]`, its owner toast ("That touched the one fixed line (nothing sexual involving anyone under 18). He's stepped
  away for 30 minutes. Nothing of it was kept."), and its `kid_block {where, at}` log line, with no text and no terms.
  Settings, Blocked by KidGuard, lists the blocked hosts and their dates, read only.'''),

("K16 11.5 kept lines bring the outcome",
r'''  sexual is dropped (never rewritten), counted, and ends the session.''',
r'''  sexual is dropped (never rewritten) and ends the session, with the outcome above.'''),

("K17 11.5 add-ons",
r'''(a flag with
  sexual words: refused, the host blocked for good, the add-on stopped, the owner told)''',
r'''(a flag with
  sexual words: refused, the host into `data/kid_blocked.json`, the add-on stopped, and the outcome above)'''),

("K18 11.5 log",
r'''- **Log:** counts by category only.''',
r'''- **Log:** the safety-switch build's `kid_block {where, at}` line only, with no text and no terms; the session's
  record line ends with `kidguard`.'''),

("K19 14.2 add-on fetch test",
r'''is refused before the add-on gets it, its host is blocked for good, the add-on is stopped and the
  owner told;''',
r'''is refused before the add-on gets it, its host goes into `data/kid_blocked.json`, the add-on is stopped, and
  the safety-switch build's rest, toast and `kid_block` log line follow;'''),

("K20 14.2 KidGuard blocks test",
r'''- **KidGuard blocks:** a stop and leave writes a permanent block; Forget does not clear it; a lift needs the pairing
  and is recorded; a second flag on a lifted host offers no lift. All flag paths run on the mock (11.5).''',
r'''- **KidGuard blocks:** a stop and leave writes a permanent block into `data/kid_blocked.json` (the safety-switch
  build's store; no second one exists); Forget does not clear it; no route lifts it; the fence and `api.fetch` refuse
  the host; then `life.rest(30,'kid')`, that build's bracket, toast and `kid_block {where, at}` line (no text, no
  terms) follow, and their next words in that window are not stored. All flag paths run on the mock (11.5).'''),

("K21 14.3 e2e KidGuard",
r'''flagged page ends the session, blocks the host for good, keeps nothing, and the owner sees the category and host;''',
r'''flagged page ends the session, blocks the host for good, keeps nothing, brings his 30-minute rest and the
  safety-switch build's bracket, and the owner sees that build's toast;'''),

("K22 16 S7",
r'''**permanent host blocks and the owner's lift**''',
r'''**permanent host blocks in the safety-switch build's `data/kid_blocked.json`, then its 30-minute rest, bracket, toast and log** (extending its `js/kidguard.js`, `kid_block` and word table, never a second copy)'''),

# ---- (2) money-line rewording ships with hands Phase 2, not the safety-switch build ----
("M1 10.4 money line",
r'''His file §15 itself says "in this house money
  is locked, so there isn't one"; the safety-switch build's doc-patch list gets a conditional rewording for it (for
  example: "whether there is one, and what it says, is in RIGHT NOW; while money's locked, there isn't one"), applied
  with the identity-file patch, so no line of his file goes false when the owner sets a cap.''',
r'''His file §15 itself says "in this house money
  is locked, so there isn't one". The safety-switch build leaves that line as it is ("The money line is unchanged in
  this build", `safety/DESIGN.md` §2.7; its §3.2 says the lines "must be checked against doc §15 when the feature
  lands"). So the conditional rewording (for example: "whether there is one, and what it says, is in RIGHT NOW; while
  money's locked, there isn't one") ships with the payment path in hands Phase 2, together with the Money lock's row,
  as an identity-file change under the usual new-checksum Accept (11.4), so no line of his file goes false when the
  owner sets a cap.'''),

("M2 11.4 only identity edit in Phase 1",
r'''This is the only identity-file edit in the hands.''',
r'''This is the only identity-file edit in Phase 1 (Phase 2 adds one, §15's money line, below).'''),

("M3 11.4 money line note",
r'''Not an edit of this design's: his file §15's money line ("in this house money is locked, so there isn't one") gets a
conditional rewording on the safety-switch build's doc-patch list, for the day the owner turns the Money lock off with
a cap (10.4).''',
r'''Not an edit of Phase 1's: his file §15's money line ("in this house money is locked, so there isn't one") gets a
conditional rewording with the payment path in hands Phase 2, together with the Money lock's row, under the usual
new-checksum Accept, for the day the owner turns the Money lock off with a cap (10.4; `PHASE2_OUTLINE.md` §11 and
§15, decision 8). The safety-switch build leaves the line unchanged (`safety/DESIGN.md` §2.7, §3.2).'''),

# ---- (3) Master OFF never turns the Money lock off ----
("T1 master OFF paragraph",
r'''**Master Safety OFF** turns every Safety item above OFF at once, after one confirm listing every line (the Money lock
only once the owner has typed a monthly cap; until then it stays on and the confirm says so: the safety-switch
build's rule, `safety/DESIGN.md` §2.1 and §3.2). The FIXED rows never change.''',
r'''**Master Safety OFF** turns every Safety item above OFF at once, after one confirm listing every line, except the
Money lock: Master OFF never turns the Money lock off; only its own toggle does, with a monthly cap typed in its
confirm (`safety/DESIGN.md` §2.1, §3.2), and the master's confirm says the Money lock stays on. The FIXED rows never
change.'''),

("T2 10.4 Money lock confirm",
r'''The master OFF shows every line at
  once. The **Money lock** turns OFF only with a monthly cap the owner types in that confirm; without one it stays on
  and the confirm says so.''',
r'''The master OFF shows every line at
  once. Master OFF never turns the **Money lock** off; only its own toggle does, with a monthly cap typed in its
  confirm (`safety/DESIGN.md` §2.1, §3.2); without a cap it stays on, and the master's confirm says so.'''),

("T3 14.1 Safety items test",
r'''the Money lock refuses OFF without a cap, and with a cap''',
r'''the Money lock refuses OFF without a cap, master OFF never turns it off, and with a cap'''),

# ---- (4) papers restore forces Safety back ON; registry integration ----
("R1 2.2 serve.py row",
r'''`default_house` and the `apply_house_patch` whitelist gain the new switches and `house.hands`;''',
r'''`default_house` and the `apply_house_patch` whitelist gain the new switches and `house.hands`, and `apply_house_patch`'s Safety validation the hands' 11 Safety keys (10.4);'''),

("R2 2.2 serve.py row, papers restore",
r'''papers restore turns every hands switch off and clears `browserRisk`;''',
r'''papers restore turns every hands switch off, clears `browserRisk`, and forces the master and every hands Safety item back ON (`safety/DESIGN.md` §2.5; the Money lock's cap dropped, §3.2);'''),

("R3 2.2 main.js row",
r'''| `js/main.js` | `SW_EVENT`, `RESTRICT`, `applyLocal`,''',
r'''| `js/main.js` | `SW_EVENT`, `RESTRICT` (with `SAFETY_NAMES` and `valOf`, for the hands' Safety keys, 10.4), `applyLocal`,'''),

("R4 2.2 senses.js row",
r'''| `js/senses.js` | `houseDiff` for the new switches;''',
r'''| `js/senses.js` | `houseDiff` (and `HOUSE_WORDS`) for the new switches and the hands' Safety keys (10.4);'''),

("R5 2.3 house.json papers",
r'''Owner only; papers restore turns every hands switch off |''',
r'''Owner only; papers restore turns every hands switch off and forces the master and every hands Safety item back ON (`safety/DESIGN.md` §2.5) |'''),

("R6 10.1 storage",
r'''Restoring papers turns every hands switch off and clears `browserRisk`.''',
r'''Restoring papers turns every hands switch off, clears `browserRisk`, and forces the master and every hands Safety
item back ON (`safety/DESIGN.md` §2.5; the Money lock's cap dropped, §3.2).'''),

("R7 10.4 registry structures bullet",
r'''  nothing the ages pass hasn't cleared is not on this list: it is part of FIXED 1.
- **The three fixed items show no toggle.**''',
r'''  nothing the ages pass hasn't cleared is not on this list: it is part of FIXED 1.
- **Where the hands' 11 keys join the safety-switch build** (`reach`, `accountCaps`, `appLinks`, `homeNetwork`,
  `adult`, `saferBrowsing`, `refusalStop`, `battery`, `phoneLimits`, `captions`, `settingsLook`). Each is a change to
  that build's code, made by the hands build as the item lands (`safety/DESIGN.md` §2.1 to §2.9): `SAFETY_ITEMS` and
  its `serve.py` mirror; `apply_house_patch`'s validation (it refuses unknown keys today, "not in this version");
  `SAFETY_NAMES`, `RESTRICT` and `valOf` in `main.js`; `safetyOffItems` and `safety_off_items`; `houseDiff` and
  `HOUSE_WORDS`; the §2.8 phrase table (an OFF and an ON phrase each); the HUD's and `Wrist`'s "safety partly off"
  flag; and `runtimeBlock`'s cache key. A missing key reads ON in each, as in that build. `papers_restore` forces them
  back ON with the rest (§2.5).
- **The three fixed items show no toggle.**'''),

("R8 14.2 switches test",
r'''papers restore turns them
  off and clears `browserRisk`.''',
r'''papers restore turns them
  off, clears `browserRisk`, and forces the master and every hands Safety item back ON (the Money lock's cap dropped).'''),

# ---- (7) honesty rule conditional ----
("H1 11.3 OWN SCREEN claims",
r'''stay dropped unconditionally in Phase 1''',
r'''stay dropped while the Honesty gates item is on (his file's integrity clause still says it)'''),

# ---- (8) caption minimum conditional ----
("C1 5.1 Layout row",
r'''Caption position and size (never under the owner's minimum)''',
r'''Caption position and size (not under the owner's minimum while the Readable captions item is on)'''),

("C2 5.5 Readable captions bullet",
r'''- **Contrast** (the **Readable captions** Safety item, on by default): his caption text on its glass at least 4.5 to
  1, and his corner's text the same. A change that fails is refused on his screen with the reason: `The house won't
  take it: they couldn't read your captions on that.` With the item off, nothing is refused for contrast. Everything
  else he can make as loud or ugly as he likes.''',
r'''- **Contrast and size** (the **Readable captions** Safety item, on by default): his caption text on its glass at least
  4.5 to 1, and his corner's text the same; his captions never under the owner's minimum size. A change that fails is
  refused on his screen with the reason: `The house won't take it: they couldn't read your captions on that.` With the
  item off, nothing is refused for contrast or size. Everything else he can make as loud or ugly as he likes.'''),

# ---- (9) site's own rate-limit wall classed as mechanics ----
("A1 top table Account caps OFF text",
r'''| Safety: **Account caps** | ON | No house caps; a site's own "too much" notice still pauses that act for a day |''',
r'''| Safety: **Account caps** | ON | No house caps; a site's own "too much" notice still pauses that act for a day (mechanics: the site's own wall, row below) |'''),

("A2 top table new mechanics row",
r'''| Page text fenced as "made by others":''',
r'''| A site's own rate-limit page, "action blocked" notice or too-much error stops that kind of act on that account for 24 hours (8.7) | Mechanics (the site's own wall, which the house mirrors; not part of Account caps) | n/a | Not on the switch: the site has already said no, so it holds with Account caps off too |
| Page text fenced as "made by others":'''),

("A3 8.7 rate-limit bullet",
r'''- A rate-limit page, an "action blocked" notice or a too-much error stops that kind of act for 24 hours on that
  account.''',
r'''- A rate-limit page, an "action blocked" notice or a too-much error stops that kind of act for 24 hours on that
  account. This is mechanics, not part of Account caps: the site's own wall, which the house mirrors, so it holds with
  that item off too.'''),

# ---- (11) ambiguous They ----
("B1 8.7 suspension bracket",
r'''he is told `[They shut your account at SITE.]`''',
r'''he is told `[SITE shut your account.]`'''),

# ---- (15) 13.2 table and row 123 ----
("D1 13.2 ages-pass ceiling",
r'''| **Server meter, his own lane: ages-pass calls an hour** | 400 | 400 |''',
r'''| **Server meter, his own lane: ages-pass calls an hour** | 400 while the Hourly cost breaker is on; none with it off | same |'''),

("D2 top table owner settings row",
r'''the phone-setting ticks, the screen caps | The owner's own settings (outside Safety) |''',
r'''the phone-setting ticks, the screen caps (looks an hour and a day, and session length; the spend ceilings and the balance floor are values held by the Hourly cost breaker item, its row above) | The owner's own settings (outside Safety) |'''),

# ---- (16) phone: what for ----
("P1 3.4 grammar",
r'''`phone: what for` is the same move with one.''',
r'''`phone: WORDS` is the same move with words of his after the colon, if he adds any.'''),

("P2 3.4 table",
r'''| `phone` / `phone: what for` |''',
r'''| `phone` / `phone: WORDS` |'''),

("P3 RIGHT NOW",
r'''- Pick it up with <do>phone</do>, or <do>phone: what for</do> if you've got a reason, or <do>open: a web address</do>.''',
r'''- Pick it up with <do>phone</do> (anything after a colon is yours to add or not), or <do>open: a web address</do>.'''),

# ---- (17) downloads in Not wired; superseded list ----
("W1 7.1 Not wired",
r'''mic recording, the owner's browser (`termux-open-url`), downloads.''',
r'''mic recording, the owner's browser (`termux-open-url`), Termux:API downloads (`termux-download`).'''),

("W2 Review changes applied: superseded",
r'''and, in the rev1 fix round, R5's pointer to the''',
r'''and, in the rev1 fix round, R1's "no downloads" (now Safer browsing), R5's pointer to the'''),

("W3 R1 row note",
r'''`intent:` stays FIXED 3) |''',
r'''`intent:` stays FIXED 3. **Rev1 fix round:** "no downloads" is now part of Safer browsing, since a download only writes a file and with `file:` closed nothing opens it) |'''),
]
