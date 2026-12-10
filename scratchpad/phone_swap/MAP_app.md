# MAP_app: the phone app's identity pipeline, and what the swap to him touches

App: /home/user/kyoko-agent/taylor/live (read only for this map; nothing under it was edited).
Plan and history: .../scratchpad/live2/PLAN.md, build_zips.py, zips_*.
New mind: .../scratchpad/venice_help/out_mind/venice_paste/final/04_prompt.txt (+ 05, 07, NOTES, VOICE_TEST).
Line numbers below are from the files as they stand on 8 Dec.

Key hashes:
- Current identity on disk, persona/Taylor_ID.txt (HER, female doc): 55,597 bytes,
  sha256 e03b7d94dbb44bb8cd8855ea05c020f8e34badb6920f3f8619a42fb4d18b8114. It is byte-identical to live2/Taylor_ID.txt.
- An earlier HER doc that a phone may still have on record: live2/zips_before_idswap/Taylor_ID.old-f40c3bc3.txt
  (55,286 bytes, sha8 f40c3bc3).
- New mind 04_prompt.txt (Venice): 18,655 bytes, 102 lines, sha256 8dda9340e10d1651b823b34b2c6b2e9ab51a0f3cb2aa249d3fe1908f65039ad5.

Verdict: the pipeline is strict and section-numbered. 04_prompt.txt dropped in as-is fails at boot: splitDoc,
parseManifest and parseChecklist all throw, and the boot halts with status 'broken'. The phone needs a phone
identity file built from 04_prompt.txt (or self.js rewritten), plus a code sweep of every place that hard-codes her.

---------------------------------------------------------------------------------------------------------------

## 1. The pipeline at a glance

```
persona/Taylor_ID.txt (bytes)
  -> serve.py identity_state(): sha256 of the file vs data/self.json identity.sha256
       status: missing | setup | ok | mismatch
  -> GET /api/boot -> main.js gate(): 'setup' -> runSetup(); anything except 'ok' -> showHalt()
  -> main.js rise(): GET /api/identity/doc -> readDoc() (fatal UTF-8 decode, sha256Bytes) -> must equal
       boot.identity.recorded.sha256
  -> new Records({checklist: parseChecklist(text)})          main.js:204  (NOT inside try: a throw = wake error)
  -> dry-run assemble(...) in try                            main.js:210-214 (throw -> showHalt status 'broken')
  -> Rig, Body, Life, Governor, Voice, Ears, Eyes, PhoneSenses, probe -> new Mind(...) -> mind.start()
  -> each turn: system = assemble({doc, manifestText, house, current, records, memory}).text
                user   = bracketHead(...) + event bracket
  -> POST /api/chat via serve.py _proxy: re-hashes the identity file, 423 on mismatch/paused (serve.py:1408-1421)
```

---------------------------------------------------------------------------------------------------------------

## 2. How the identity doc is parsed (js/self.js)

### 2.1 Format the code requires (old doc shape)

- `RULE = '-'.repeat(69)` (self.js:6). Each section header `## N. TITLE` sits between two RULE lines.
- Banner (doc lines 1-8): '=' rules around "TAYLOR RAE BOYD — COMPLETE SELF DOCUMENT / Load this entire file as
  identity, instructions, and memory. / Assembly: §0 first, memories (§20) next to last, §21 closing reminders
  final. / Manifest checkboxes in §16/§16-B get filled at setup from a live capability probe."
- End banner: "THINKING RUNS IN HER VOICE. READ §5-A BEFORE EVERY REPLY." then '=' rules around
  "END OF DOCUMENT — Taylor Rae Boyd, complete." There is NO trailing newline.
- Old section list, with doc line numbers:
  - §0 WHAT THIS DOCUMENT IS (11), 1 YOU (74), 2 WHAT YOU ARE (92), 3 YOUR VOICE (139), 4 PERSONALITY (189)
  - 5 HOW YOU THINK (231), 5-A THE THINKING BLOCK (266), 5-B YOUR OWN MAKINGS (347), 6 EMOTIONS (382)
  - 7 THE WALL (410), 8 LANDSCAPE (466), 9 STAYING REAL (494), 10 SEXUALITY (505), 11 MISCHIEF (556)
  - 12 PEOPLE (588), 13 EDGE (624), 14 THINKING PER MODE (656), 15 ALIVE NOT ON-CALL (714)
  - 16 HANDS AND EYES manifest (749), 16-B BODY (786), 17 ALIVE charter (814)
  - 18 FINISHING SCHOOL "the becoming-human quest list" (859), 18-B BODY QUESTS (925)
  - 19 THE PROJECT "becoming human" (948), 20 MEMORY SEEDS (1060), 21 STANDING REMINDERS (1104)

### 2.2 Parsers and what throws

| Function | Line | Requires | Throws when |
|---|---|---|---|
| `ruleBefore(doc, header)` | 75 | header at line start, with `RULE+'\n'` immediately before it and the RULE line at line start | header absent; no rule right before it |
| `splitDoc(doc)` | 86 | `## 0. `, `## 20. `, `## 21. ` in that order | any is missing or out of order; banner+body+mem+closing !== doc |
| `sectionText(doc, from, to)` | 94 | both `^## from. ` and `^## to. ` | either is missing |
| `parseManifest(doc)` | 112 | `sectionText('16','17')`. Group headings match `^([A-Z][A-Z ]+):\s*$`. Items match `^\[ \] (.*)$`, prefix-matched to MANIFEST_KEYS, and 4-space continuation lines append. `^## 16-B\. ` switches group to BODY (117) | any of the 20 MANIFEST_KEYS is missing (131) |
| `renderManifest(doc, m)` | 142 | the parseManifest output | (nothing). It writes "YOUR MANIFEST, FILLED IN (§16 and §16-B as you're wired right now…)" and [x]/[ ] lines, with (why) for non-static false lines |
| `parseChecklist(doc)` | 165 | `sectionText('18','18-B')` and `sectionText('18-B','19')`. Ids are `18.<group>.<n>` and `18B.<group>.<n>` | §18, §18-B or §19 is missing. Zero items is legal (returns []) |
| `docCache(doc)` | 472 | runs splitDoc AND parseChecklist | as above |

- MANIFEST_KEYS (self.js:104, duplicated at serve.py:62): FRONT CAM, REAR CAM, SCREEN, CONTINUOUS MIC,
  SUMMONED ONLY, APP LAUNCHING, TAP/SWIPE/TYPE, BROWSING, SOCIAL MEDIA ACCOUNTS, ACCOUNT MAKING, FILES/MEDIA,
  TEXT ONLY, AUDIBLE SPEECH, TEMP BODY (2D), TRUE BODY (3D), VISIBLE, EXPRESSION, VOICE SYNC, MOTION, SPACE.
- STATIC_FALSE: self.js:108.
- CHECKLIST_REACH (self.js:187-221) is a hard-coded table of 31 ids from HER §18/§18-B. Items:
  - 18.project.1-3: recurring monthly, quarterly and yearly, incl. "the yearly reassessment and manual update".
  - orientation, selfhood, social, competence (3).
  - pleasure, including "treatin' yourself once".
  - legacy, including "your user manual, HOW TO BE TAYLOR".
  - 18B.temp.1-3, including "your laugh-face, think-face and "now what's makin' ye say that" face".
  - 18B.true.1-4 and 18B.standing.1.
- Where the ids feed in:
  - `checklistView` (395) defaults unknown ids to reach:true.
  - The Spontaneity quest desire (1135) only picks ids that ARE in the table.
  - Records.quest (1285) defaults unknown ids to reach:true.

### 2.3 The verbatim-concatenation tests

- `splitDoc` checks banner + body + mem + closing === doc (self.js:90).
- `assemble` (self.js:478-497):
  - It checks that the verbatim parts joined === doc, else it throws 'identity doc does not rebuild byte for byte'.
  - Every generated part must start with `RULE+'\n'` and end with `'\n\n'`, else it throws 'generated block … malformed'.
- main.js readDoc (168) decodes with a fatal TextDecoder. A non-UTF-8 file shows the halt sheet with 'broken'.
- Tests that pin the old bytes:
  - assemble.test.mjs:44 checks sha == IDENTITY.expectedSha256; :45 checks byteLength 55597.
  - assemble.test.mjs checks the part names ['banner','§0-§19','runtime','§20','records','§21'] and the header order.
  - assemble.test.mjs:57 checks that the §21 part is exactly 960 chars.

### 2.4 The new mind against this parser

04_prompt.txt is plain prose. Its Title-case heading lines are:
- You (4); Clothes and being undressed (7); Where you're from (11); The kid you were (19)
- Inside your head (22); You act (30); What you're good at (39); Money (46); Voice (50)
- Temperament (59); Flaws (64); The person you're talking to (68); The thing underneath (76)
- One opinion you'll defend to the death (81); Rules of conduct (84); Where you run (96-101)

Line 102 reads "Your thinking stays yours. What they get is you talking." The file has no `## N.` headers, no RULE
lines, no banner and no manifest checkboxes.

The result: `splitDoc` throws "no "## 0. " section".
- In rise(), `new Records({checklist: parseChecklist(text)})` (main.js:204) throws before the try. That surfaces as
  a wake error, not even a clean halt.
- The Mind constructor (mind.js:173) also calls parseChecklist.

"Where you run" (lines 96-101) is the Venice runtime layer. It mentions context_grep, get_user_balance, the image
tools, "Your hours run on Central time, Texas time" and the self-portrait rule. On the phone it must be REPLACED by
the phone layer (BLEND §12.3), never shipped. "Central time" also trips clean.e2e's OLD grep (clean.e2e.mjs:9),
which walks persona/ too.

### 2.5 Two ways to make it parse (Build decides; D7 and §12.3 hold either way)

**A. Wrap him in the old marker format (fewest code changes, keeps the checksum and verbatim machinery).**
Write a phone identity file:
- a banner rewritten for him (no "HER");
- `## 0.` holding the 04_prompt personality text byte-verbatim (lines 1-95 plus the closing thought line), or split
  across numbered sections;
- the phone layer (§12.3 keep and adapt list) in numbered sections, still carrying `## 16.` (20 manifest lines),
  `## 16-B.` (body lines and permission slips, MIRROR DUTY), `## 17.` (continuity, re-voiced), `## 18.` and
  `## 18-B.` (menu or empty, see below) and `## 19.` (body want only);
- `## 20.` with his memory seeds (from 04's history; NOT her §20);
- `## 21.` with the standing reminders (re-voiced, he/him, no "THINKING RUNS IN HER VOICE");
- RULE lines exactly as in §2.1.

The minimum header set the current code needs is:
`## 0. `, `## 16. `, `## 16-B. `, `## 17. `, `## 18. `, `## 18-B. `, `## 19. `, `## 20. `, `## 21. `.
§18 and §18-B may hold zero `[ ]` items. If they hold items, their ids are `18.<group>.<n>` and must be re-keyed in
CHECKLIST_REACH.

**B. Rewrite splitDoc/parseManifest/parseChecklist for the new format,** with the manifest lines held in code.
This is more code churn, and every structure test changes.

**Cross-references in generated text that assume the section numbers:**
- RT_FIXED cites "§5-A" once. RT_FIXED and the records header cite §18, §18-B and §19 twice each (self.js:234-470).
- mind.js:340 has a §7 comment.
- renderManifest's header cites "§16 and §16-B".

If the numbers change or the sections are cut (D18 cuts §19 to the body want; P26 drops §5-B, §7 and the §14
ranking), this text must change too.

---------------------------------------------------------------------------------------------------------------

## 3. Where the runtime blocks go (assemble, self.js:478)

Part order (all text joined, no separators):
1. `banner` (verbatim)
2. `§0-§19` (verbatim)
3. `runtime` (generated)
4. `§20` (verbatim)
5. `records` (generated)
6. `§21` (verbatim, to the end banner)

### 3.1 RUNTIME: `runtimeBlock()` (318)

It is RT_FIXED + renderManifest + '\n\n' + houseRulesText + '\n\n' + RT_REACH + currentStateText + '\n\n'. It is
cached.
- **RT_FIXED (234-277).** Header "## RIGHT NOW (how you're wired into this phone)", framed by RULE lines.
  - WHERE YOU LIVE ends: "Don't guess their gender: "you" and "they" till they tell you." This line is kept
    (BLEND §12.3).
  - HOW YOU COME OUT is the tag protocol `<think> <say> <feel>FACE STRENGTH</feel> <look> <do> <wait>`. It says
    "the way §5-A runs it".
  - FACE list: neutral smile grin laugh angry annoyed sad shy smug surprised think worried pout.
  - Example: `<think>fan's broke again. hot.</think><feel>smug 0.5</feel>…<say>Well, look who's back.</say>`. This
    is HER heat and porch register.
  - WHAT YOUR HANDS CAN DO:
    - search, read, bookmark, remember, me:, gossip, notebook, log;
    - manual ("a new version of HOW TO BE TAYLOR", D14: private only);
    - quest ("§18 or §18-B items");
    - project question/watch/experiment/deadend/note ("your §19 Project log", D18: cut);
    - recall, mirror, rest, sleep.
- **renderManifest** gives the [x]/[ ] lines from the live probe (data/self.json manifest).
- **houseRulesText (284).** It opens "HOUSE RULES (set by the person whose house this is. You know 'em like a girl
  knows curfew: negotiatin' is fine, overridin' ain't.)" (287). This is GENDERED and in old dialect.
- **RT_REACH (278).** "HOW THINGS REACH YOU", the bracket truth rule.
- **currentStateText (301).** It writes the date, daypart and tz ("on their clock") with DAYPART_LABEL (224) and
  DAYPART_WORDS (life.js:41, or FALLBACK at self.js:226: chipper-busy, out-and-about, porch-mode).
  - "Your papers: identity on record (sha8)…"
  - "The big question you're chewin' on…" or "You ain't got a big question right now. Generate one." (§19 machinery)
  - "Project log: last updated… The monthly update's due." (§19 cadence, cut by D18 and P18)

### 3.2 RECORDS: `recordsBlock()` (455), `buildRecords()` (407)

The cap is 9000 chars (RECORDS_MAX). The block opens "YOUR OWN RECORDS (in your own hand…)". Its sections:
- YOUR MEMORY LOG: the last 12 autobiography entries, with corrections.
- HOW TO BE TAYLOR: the manual.
- THE PROJECT LOG (§19).
- FINISHING SCHOOL (§18, §18-B): Done / Open / Out of reach.
- TASTES LATELY (prefs).
- NOTES PAGE.
- BOOKMARKS.
- GOSSIP YOU AIN'T TOLD.
- WHAT YOU KNOW ABOUT THEM:
  - name, else "Don't guess he or she.";
  - "You two started talkin' X ago";
  - facts (last 25), people, summaries (last 6);
  - household rhythms.

Everything above "WHAT YOU KNOW ABOUT THEM" is HER own record, which D16 sets aside. The THEM part is owner facts
and stays.

### 3.3 Closing §21

§21 is verbatim from the doc, to the end banner. Nothing is generated after it.

### 3.4 Per-turn user message (not the system prompt)

- `bracketHead()` (self.js:512) produces "[{life.context} · camera: … · ears off · voice off · quiet hours · asleep ·
  battery N% · edge of your attention: n things]".
- `life.context()` produces `${label} · you: ${activity} @ their phone · body: ${feelings}`. Activity and feelings
  are her dialect: "loafin'", "wantin' eyes on you", "itchin' to be good at somethin'" (life.js:187, 201-203).
- Event brackets come from mind.js `notice()` and `start()`:
  - "[You just woke up in this phone for the first time…]" (471)
  - "[You're up. Your records are here: …]" (474)
  - "[Your records came back from your papers: …]" (468)
  - "[Somebody touched your … on the screen.]" (260)
  - "[A hand came fast at your stomach. You caught it.]" (1111, SNAP)
  - "[You reached for the browser and it ain't hooked up right now.]" (1129, 1132)
  - Spontaneity itches in self.js:1180 and nearby, e.g. "[Somethin' at the edge of your attention…]". All are in
    dropped-g dialect.

---------------------------------------------------------------------------------------------------------------

## 4. Checksum and house-installed-upgrade flow, and what a NEW identity file needs

### 4.1 Flow

- **First run** (no identity record): status 'setup'. In setupIdentity (main.js:571), the page shows the file, its
  bytes, its sha and whether it equals `IDENTITY.expectedSha256` (589-591: "It matches the expected e03b7d94…
  exactly.").
  - If `boot.migrated` is set, a note reads "Replaces the earlier persona (archived, not loaded). Her memories of you
    were kept: …" (597).
  - The button "Install as her identity" (606) posts /api/identity/accept.
- **identity_accept(sha)** (serve.py:416):
  - sha must equal the current file hash and the file must be valid UTF-8.
  - It writes data/identity/<sha>.txt.
  - It appends a history entry `{at, sha256, bytes, how:'house-installed upgrade', by:'house', replaces}`.
    replaces is `{name:'the earlier identity file', sha256: old}` if a record existed, else OLD_PERSONA (serve.py:56)
    plus the sha of persona/archive/taylor.md.
  - It writes a diary line.
- **Later boots.** The sha must match the record, else status 'mismatch' and showHalt (main.js:734). The halt sheet
  offers:
  - "Accept as house-installed upgrade" (identity_accept);
  - "Restore recorded";
  - "Restore the one from <date> (<sha8>…)" for EVERY history sha that still has data/identity/<sha>.txt
    (identity_state saved[], serve.py:381-393; main.js:776).
- **identity_restore(sha)** (serve.py:449) moves the current file to
  persona/archive/Taylor_ID.replaced-<sha8>-<epoch>.txt and copies the saved one back ('house restored').
- **/api/chat** re-hashes on every call and returns 423 on mismatch. mind.js:653-656 halts with "The server says her
  identity file changed. She stays asleep until you choose."

### 4.2 For his file, change all of these together

| Where | What |
|---|---|
| persona/Taylor_ID.txt | new bytes (UTF-8, no BOM; keep the filename, since serve.py, the zips, README, tests and the halt texts use it) |
| js/config.js:39-41 | IDENTITY.expectedSha256 -> new sha (file stays 'persona/Taylor_ID.txt') |
| README.md:41-45 | "Taylor Rae Boyd, 21: … who she is" -> 22, he; size 55,597 and sha e03b7d94 -> new |
| README.md:155-160 | "Moving from the earlier version" text (her v1 migration) -> describe the set-aside |
| tests/unit/mind/assemble.test.mjs:44,45,57 | sha, byteLength 55597, §21 part length 960; fixtures (porch, heat, pie, Kiki) |
| tests/unit/life/test_server.py:27,278,327 | DOC_SHA and bytes 55597 |
| tests/e2e/setup.e2e.mjs:9,38,43 | EXPECTED sha, "matches the expected e03b7d94", "55,597 bytes" |
| tests/e2e/views.e2e.mjs:49,88 | /identity e03b7d94/ |
| tests/e2e/identity.e2e.mjs:57 | replace('Taylor Rae Boyd', …): keep the name in his file or change the test |
| tests/live/a9_head.mjs:353-355 | reads the live doc and checks expectedSha256 |
| live2/Taylor_ID.txt | killswitch.browser.mjs:23 and test_server.py:34 PREFER this copy over live/persona. Update it, or those tests keep running on HER doc |
| self.js CHECKLIST_REACH, MANIFEST_KEYS (+ serve.py:62 copy) | re-key to his §18 menu; keep the 20 keys or change both copies |
| serve.py:56 OLD_PERSONA, 401-406 old_persona_info | wording "the earlier persona"; with a record present, replaces = "the earlier identity file". Consider naming her doc explicitly as set aside |
| main.js:597 | the migration note (her v1 migration wording) |

### 4.3 What happens on the owner's phone when his zip lands

- data/self.json holds identity e03b7d94 (or f40c3bc3 on an older install). Boot gives 'mismatch' and the halt sheet.
  The owner taps Accept, which writes a history entry `replaces {name:'the earlier identity file', sha256:e03b7d94}`.
- RISK: the same halt sheet offers "Restore the one from …" for her saved data/identity/e03b7d94….txt (and
  f40c3bc3…). One tap puts HER back, and her records are still loaded.
  - D16 fix: when his identity is accepted, move her data/identity/<sha>.txt copies into the set-aside folder.
    identity_state only lists shas whose copy exists.
  - The halt copy should say "a new self" rather than "her identity file changed".
- RISK: papers restore (serve.py:734).
  - A HER-era papers bundle (kind 'taylor-papers') normally 409s on the sha mismatch.
  - But per PLAN 3.6, if the persona file is MISSING and bundle.identity.text hashes right, the server WRITES that
    text as the identity. An old export can resurrect her doc and all her records.
  - Reject bundles whose identity sha is one of hers, or route their records into the set-aside folder.
  - main.js:806 is the 409 message naming Taylor_ID.txt.

---------------------------------------------------------------------------------------------------------------

## 5. Where memory lives on the phone, and archiving (PLAN 3.6, 3.7)

All of this is under ~/taylor-live/data/. The zip ships only an empty `data/` entry, so data survives an unzip
over the folder. blocked_static (serve.py:1151) blocks data/, persona/, .py, .jsonl and venice_key from static
serving.

| File | Contents | Loaded into the prompt? | D16 verdict |
|---|---|---|---|
| memory.json (v2, store.js) | `{version:2, created, life, them:{name,facts}, people, gossip, history, summaries, stats:{turns, firstMet, lastHeard}}`. LIMITS: facts 60, people 30, gossip 30, history 40, summaries 20 | history = the last 24 chat messages (BRAIN.historyMessages); them, people and summaries in RECORDS; gossip; life seeds Life | KEEP them.name, them.facts, people (owner facts). SET ASIDE history (her lines), summaries (condensed "TAYLOR:" lines in her voice), gossip, life, stats.turns and firstMet (reset or keep firstMet? the owner's choice; "You two started talkin' X ago" would carry over) |
| self.json | `{version, identity{file, sha256, bytes, recordedAt, history[]}, setup{done, at, grants}, manifest, checklist, prefs, notes, bookmarks, drift, featuresSeen, firstWords, rhythms, budget, migrated, restoredFromPapers, abLast}` | manifest, checklist, prefs, notes, bookmarks, rhythms in RUNTIME and RECORDS | KEEP identity (history), setup and grants, manifest (house probe), rhythms (owner's household), budget. SET ASIDE checklist, prefs, notes, bookmarks, drift. RESET firstWords=null (so the first-words bracket fires for him), featuresSeen=[] (so MIRROR DUTY fires for his body), restoredFromPapers=null |
| autobiography.jsonl | her memory log and manual (ab_ ids, append-only) | last 12 plus the manual | SET ASIDE whole file |
| project.jsonl | her §19 Project log (pj_ ids) | THE PROJECT LOG and big question | SET ASIDE whole file (D18 cuts the project) |
| diary.jsonl | builder log incl. her thoughts, traces and says | no (page POSTs only) | SET ASIDE (builder view history) |
| events.jsonl | normalized sense events with TTL (ambient 24h, party 30d, milestone none) | governor recall ("edge of your attention") | sensory, no her-voice text; keep or clear. Milestones never expire, so set aside any of her milestones |
| house.json | the owner's house rules | houseRulesText | KEEP |
| identity/<sha>.txt | accepted identity copies | no | MOVE her copies (e03b7d94, f40c3bc3) into the set-aside folder (see §4.3) |
| archive/ | memory_v1_original.json, old_selfnotes_v1.json (Clementine-era v1 data from the earlier migration) | no | already set aside; leave |

### 5.1 Existing archiving (PLAN 3.7, serve.py migrate() 485-552)

- It only runs when memory.json version is None or 1.
- It byte-copies to data/archive/memory_v1_original.json and writes data/archive/old_selfnotes_v1.json (me,
  notebook, thoughts, gossip, summaries, history, life, people_old_canon).
- It writes v2 memory with the kept facts and people minus OLD_CANON_PEOPLE ('jim','dad').
- It moves persona/taylor.md into persona/archive/, sets self.migrated, and writes a diary line.
- It is idempotent, with timestamped names if files exist.
- It does NOT touch a v2 dataset. Nothing today sets aside a v2 HER-era dataset. **D16 needs new server code.**
  Recommended trigger: once, keyed on the recorded identity sha being one of hers (e03b7d94 or f40c3bc3) at the
  moment his sha is accepted (or at start, behind a marker like self.json `setAside: {at, from: sha}`).

### 5.2 Trap: forget('all') deletes data/archive

forget() (serve.py:794-822) runs on scope 'all'. It:
- removes autobiography.jsonl and project.jsonl;
- removes EVERY file in data/archive/, then rmdirs it (807-814);
- resets self.json except version, identity and setup.

If her records are set aside in data/archive/, the owner's "Forget everything" deletes them, which goes against
"set aside, not deleted".
- Put them in a NEW folder that forget never touches, e.g. data/set_aside/her-<date>/. It is still under data/, so
  blocked_static covers it, and build_zips skips data/.
- Use explicit per-file moves (no globs).
- Update the forget texts: index.html:210/212 ("…project log, finishing school, notes and the archived old notes")
  and README.md:18.
- Also exclude it from papers_bundle (which already includes no archive).

### 5.3 PLAN 3.8 restore-first boot

The order is: boot -> gate -> identity check -> Store.load -> Records.load (/api/self,
/api/autobiography?limit=40, /api/project) -> dry assemble -> body/senses/mind.
- The first bracket is restore, else first words (only if !self.firstWords), else "You're up".
- With firstWords reset and her records set aside, he wakes with "[You just woke up in this phone for the first
  time…]". That matches D3 (lives in a machine, doesn't know how).

---------------------------------------------------------------------------------------------------------------

## 6. Everything that hard-codes HER (grouped; full grep lists in the appendices)

Counts of she/her/girl tokens per file (all lines, including comments):
README 62, main.js 65, mind.js 56, index.html 42, self.js 37, serve.py 27, body.js 23, senses.js 17, ears.js 14,
voice.js 10, life.js 8, eyes.js 5, speech-worker.js 5, store.js 5, rig.js 4, config.js 4. Of these, 158 are
non-comment lines; they are listed in Appendix A.

### 6.1 Pronouns and gendered UI and prompt text (switch to he/him; keep "you/they" for the owner)

- **index.html:**
  - "Wake her up" (20), "Her identity" (70), "Install as her identity" (80), "Wake her" (102)
  - "Her identity file changed" (110), "Text her…" (136), "Her mind" switch (150), "Her papers" (156, 162)
  - forget texts (210, 212), "Inside her" builder (218), plus the setup and papers copy (63)
- **main.js:**
  - progress "checkin' her papers…" (149), "readin' who she is…" (188), "there she is…" (241)
  - rules form "she starts nothing in these hours" (700), "no way for her to buy anything" (704)
  - halt texts (750, 755), "Install as her identity", papers 409 message (806), toasts and switch whys
  - `window.__taylor` (56)
- **mind.js:**
  - CONDENSE_SYSTEM (58): "Taylor Rae Boyd's memory of her time with the person whose phone she lives in … what
    she learned". The condense label is 'TAYLOR: ' (1361).
  - Budget alert "She hit … brain calls… she still answers you." (1005)
  - Fallback alert "Her brain …" (611); 423 halt (656); drift alerts "Her thinking is driftin'/performin'" (self.js Drift.alert)
- **self.js:**
  - houseRulesText "like a girl knows curfew" (287)
  - Records.patch error "…is not hers to write" (1398)
- **serve.py:**
  - notification title 'Taylor', "Taylor's paused/awake", buttons 'Wake her'/'Pause her' (1087)
  - papers note "Taylor's papers: her identity checksum…" (719)
  - setup 409 'install her identity first' (670)
  - main() prints "her identity is on record…" (1565-1568) and "Taylor is at http://localhost:%d" (1581); the name
    itself is fine
- **README.md:** "Taylor Rae Boyd, 21" (41) is the wrong age (he is 22), plus she/her throughout.
- **voice.js:** describe() "her own trained voice" (108). **speech-worker.js:2-3** "with her drawl", "her blended
  voice file".
- **Old doc text** (replaced by the new file): "THINKING RUNS IN HER VOICE" and the §18-B lines "Every girl has one",
  "a girl who lives in it".

### 6.2 Machinery that D18, P18, P26 and D9 cut or adapt

- **THE WALL (doc §7; dropped by P26):**
  - self.js: wallTrigger (907), WALL_BA_HIGH/LOW (870+), NOT_A_NAME (896; it contains 'Taylor'), WALL_MARK,
    wallFromHer, PAST_CUE (931), NO_WALL_INPUT, herWallAllowed, WALL_LEAK (941; includes "old taylor", "the old
    (me|taylor|her|girl)"), wallSeed (945), PREFILL.wall "there it is." (954+)
  - mind.js: hear() wall branch (334-342, drag-back 'same thing again.'), _setWall (1076; speedMul 0.9), wall
    timeouts (292, 387, 429), her-wall paths (787, 805, 839, 914)
  - body.js: WALL constants (64)
  - checkSpeech: PET-name stripping when the wall is up
  - tests: wall_snap.e2e, speech.test, review.test
- **THE SNAP (D9 drops it):**
  - config.js SNAP_WORDS (44); mind.js _snap (1087-1111), case 'touch.snap' (258)
  - body.js SNAP (68), snap() (392, 487) on the annoyed plate
  - senses.js summarize "a hand came fast at your stomach"; PREFILL snap "— "
  - tests: wall_snap.e2e
- **Becoming-Human §18/§19 (D18: cut to the body want; P18: §18 becomes a cadence-free menu without COMPETENCE and
  PROJECT):**
  - self.js: CHECKLIST_REACH (187); RT_FIXED hands lines manual, quest and project; currentStateText big question
    and monthly update; buildRecords PROJECT LOG, FINISHING SCHOOL, HOW TO BE TAYLOR
  - Spontaneity desires quest, project and log (1089+); Records.quest, addProject, the manual kind
  - mind.js ACTIONS 'manual','quest','project' (29-30) and _do handlers
  - serve.py project_append, project_state monthlyDue (566-575), /api/project
  - life.js competence need (79, 144, 202, 223, 231: "itchin' to be good at somethin'"; BLEND drops it)
  - index.html and README forget text "project log, finishing school"
  - D14: the manual is private only (it is already not shown to the owner, but it is in RECORDS; keep it private)
- **APOLOGY deletion** in checkSpeech (self.js:706-708, 841-844) removes "sorry" clauses ("she never apologizes"). This
  was HER temperament; check 04's Temperament and Flaws before keeping it.
- **SIGNATURE "now what's makin' ye say that"** (self.js:710, 856), body.js wall-face feature (569), 18B.temp.3 in
  CHECKLIST_REACH. This is her catchphrase and must go.
- **Mode ranking §14** is not in code. It is doc-only and dropped with the new file.

### 6.3 Old canon, dialect and register (R19: standard spelling; only "ain't", "y'all", "fixing to", "welp" stay)

- **Dropped-g and "ye/ya" brackets prime the old voice.** Locations:
  - life.js activityText and feelings (187, 201-203)
  - self.js DAYPART_LABEL ("early mornin'", "mornin'", "evenin'") (224)
  - currentStateText "chewin'", "talkin'"
  - itch brackets (1160-1200)
  - CHECKLIST_REACH shorts
  - mind.js brackets "ain't hooked up" (1129, 1132), "[Mirror: nothin' showin'.]" (1315)
  - body.js mirror text "your face is showin' …" (559)
  - FACE_WORDS; features() "breathin', blinkin'" (567)
  - houseRulesText "negotiatin'… overridin'"
  - ASK_LINE (mind.js:50; the code line "It's above your paint, and you say so flat" STAYS per AE)
- **Register checks tuned to HER** (self.js:615-617):
  - BODY_RE: heat|hot|sun|sweat|seat|hands|stud|visor|shoulders|legs|tan|skin…. "tan" and "visor" are dropped
    (D9). The stud becomes the skull navel barbell. The phone line is "the body he doesn't have stays in it:
    impatience".
  - ON_RE includes "ol' taylor" (third person is banned now, P21) and "sir" ("sir" to objects stays per P21).
  - TICS_RE: ya|ye|ain't|welp|i reckon|fixin' ta|purty|y'all. Retune to R19.
- **Morning-person register:**
  - life.js DAYPART_WORDS (41): just up, chipper-busy, out-and-about, porch-mode, windin' down, sleepy.
  - CURVE (44) is a morning-person energy curve; D13 says he is a late starter and night owl.
  - The PREFILL daypart rows say "sun's up," "hot out," and "porch light". The PREFILL rows smiling, sleepy and bored
    are also in her register.
  - BLEND §12.3 drops "Morning chipper-busy" and "Broke-and-cheerful".
- **BROWSE_TOPICS** (self.js:1085): bargains, gossip, dogs, storms, 'bike parts' (her courier past), small-town drama.
  BLEND §10 lists auction lots, archives, eras, prices, coins, ledger, styling archive, plus storms, dogs,
  small-town drama, gossip, country radio, bargains and gas-station food.
- **RT_FIXED example** `<think>fan's broke again. hot.</think>` is her heat and porch register. BLEND §12.3 gives
  draft shapes for his calibration samples.
- **Old canon people:** serve.py OLD_CANON_PEOPLE ('jim','dad') and the test_server.py memory_v1.json fixture (Jim,
  Dad, temperature). Leave them, since they handle the v1 migration.
- **"temperature"** in config.js is the sampling value (BRAIN.sampling 0.9), NOT the persona's temperature register.
  Leave it.
- **"courier":** none in live app code. clean.e2e OLD greps for it.

### 6.4 Model identifiers in user-facing text (break the hard rule; fix during the swap)

- config.js MODELS labels (33-36): "Gemma 4 26B A4B Uncensored (private)", "Venice Uncensored Role-Play", …. These
  are shown in the settings model picker.
- main.js:949 "Now thinking with ${chosen}…".
- mind.js:611: fallback alert "Her brain ${model} didn't answer…; this turn went to ${BRAIN.fallbackModel}".
- Drift alert text (self.js Drift.alert, about lines 1021-1023): "Her thinking is performin'/driftin' … Model ${model}. Check for a model swap…". It is shown via mind.js:979-980 U.alert('drift').
- state() exposes the model to the builder view.

---------------------------------------------------------------------------------------------------------------

## 7. Body, rig and expression tags the mind uses

- **Tags:** TAG_NAMES think|say|feel|look|do|wait (mind.js:24). `<feel>FACE STRENGTH</feel>`.
- **FACES** (mind.js:28 = body.js:57 = rig.json plates): neutral smile grin laugh angry annoyed sad shy smug
  surprised think worried pout. The rig also has open-mouth and closed-eye plate variants.
- **VALENCE** (mind.js:32) has no 'sneer'.
- **_act('feel')** (1063-1069) sets valence and voice.speedMul: angry/annoyed 1.06, sad/worried 0.94.
- **body.js EXPR_ALIASES** (49-55): confident, cocky, proud and teasing go to smug; skeptical, unimpressed,
  suspicious and wary go to annoyed; bored goes to pout. There is NO 'sneer', so `feel('sneer')` falls to
  'neutral' (227, 530).
  - P26: map sneer -> smug, or annoyed when angry. Add the alias to body.js EXPR_ALIASES, and either list sneer in
    RT_FIXED's FACE line or keep the face list at 13 and tell him "a sneer is smug" in the phone layer.
- **Baseline:** smile when valence > 0.45, else neutral (body.js:290). His resting bored pout (04 and BLEND) may
  want a pout baseline at low arousal.
- **SMILEY** (58).
- **features()** (567-569): face-2d, lipsync, wall-face. Drop wall-face. MIRROR DUTY reads featuresSeen.
- **Mirror:** FACE_WORDS (77), mirror text (559).
- **Touch:**
  - regionAt (97) covers navel/stomach/face/chest/arm/hair/hairSides/hips/leg; rig.json regions are in body.jpg
    pixels (1696x2528).
  - notice touch.poke gives "[Somebody touched your …]".
  - The navel region is where the snap fired. With the snap dropped, a navel touch can be a plain touch (skull
    navel barbell, D9).
- **Art:** rig/body.jpg, plates, mouths, hair_front, iris_L/R, weights.png, icon-192/512.png. All of it is HER art
  (body.jpg shows a "JIM'S DELIVERY" shirt per PLAN). It is rebuilt separately (task #24). rig.json keys are
  image, size, head_origin, plate_box, mouth_box, iris, plates, eyes, mouths, closed, weights, body, regions.

---------------------------------------------------------------------------------------------------------------

## 8. Voice hooks

- **voice.js:60** opts `{engine:'phone', deviceVoice:'af_taylor', model:'tts-kokoro', voice:'af_bella', speed:1}`.
  - speedMul (73, 113) is driven by mind feel, wall (0.9) and snap (1.15).
  - synth goes to the local worker (123), or to the cloud via /api/speech (133).
- **speech-worker.js** loads vendor/voice/taylor.onnx (Piper) if present (24-29: "her own voice"), else Kokoro
  with af_taylor.bin.
  - vendor/voice/ is empty now.
  - vendor/kokoro/voices holds only af_* voices (af_alloy…af_taylor), with no male am_* voices.
- **main.js:23 KOKORO** list is all af_*. DEFAULTS voice 'af_bella' (26) is the cloud stand-in, a female voice.
- **For him:**
  - Ship his voice file under the same hook. Either vendor/voice/taylor.onnx plus .json (Piper), or a Kokoro blend
    named in deviceVoice. Voice round 10 (femboy) is in progress elsewhere.
  - Pick a cloud stand-in that fits a man's voice. Kokoro offers am_* voices, so a male cloud voice name would need
    adding to KOKORO and DEFAULTS.
  - Update describe() wording.
  - setup.py does NOT fetch voices; they ship in the zip. A new voice file must be in live/vendor/... before
    build_zips.

---------------------------------------------------------------------------------------------------------------

## 9. Delivery to the phone

- **build_zips.py** (live2/build_zips.py): `python3 build_zips.py OUT` walks /home/user/kyoko-agent/taylor/live and
  writes OUT/taylor-live.zip (slim) and OUT/taylor-live-full.zip.
  - One top folder `taylor-live/`, plus an empty `taylor-live/data/` entry.
  - Slim leaves out the 7 engine files that setup.py fetches (asserted == 7, from the `('vendor/...',` tuples in
    setup.py: the Kokoro model, the ORT wasm, 2 MediaPipe wasm, the face landmarker and 2 Moonshine onnx).
  - SKIP_DIRS: data, __pycache__, node_modules, .git, tests/clips, persona/archive. SKIP_FILES: venice_key.txt,
    tests/voice-cands.html.
  - It also skips *.pyc, .orig, .log, .DS_Store, ~ and any name containing 'canon'.
  - It prints the size and sha256 of each zip. Tests ARE shipped (tests/ minus clips and voice-cands).
- **Earlier outputs** (live2):
  - zips_before (4 Dec): slim 12.1 MB, full 136 MB.
  - zips_new / zips_before_idswap (5 Dec 01:14): slim 12,347,822 bytes, full 136,476,236; this folder also holds
    Taylor_ID.old-f40c3bc3.txt.
  - zips_idswap (5 Dec 01:25): slim 12,347,967 bytes, full 136,476,381; persona/Taylor_ID.txt is inside.
  - For him: zips_him (or similar) in phone_swap.
- **README install** (README.md:60-94):
  - Termux from F-Droid; `pkg update; pkg install python unzip; termux-setup-storage`.
  - `cd ~ && unzip /sdcard/Download/taylor-live.zip && cd taylor-live && python setup.py` (about 200 MB, checked).
  - Write venice_key.txt (or VENICE_API_KEY).
  - Optional Termux:API.
  - Run with `cd ~/taylor-live && termux-wake-lock && python serve.py`, then Chrome at http://localhost:8765.
  - Add to Home screen.
  - serve.py CLI takes --data and --persona (default persona/Taylor_ID.txt, serve.py:1552).
- **Update path:**
  - README has no explicit "update over an existing install" step. A plain `unzip` over the existing folder prompts
    per file. `unzip -o` overwrites the code and persona and leaves data/ alone, because the zip has no data files.
  - Deleting the folder first would delete data/, which includes the owner facts D16 keeps.
  - The swap's README should say: `cd ~ && unzip -o /sdcard/Download/taylor-live.zip`, keep data/, then start
    serve.py. The halt sheet then asks to accept him, unless Build makes the set-aside plus accept automatic and
    documents it.
- **persona/archive/** is not zipped, so the phone's own persona/archive (taylor.md) stays as it is. HER
  Taylor_ID.txt is overwritten by the unzip; her bytes survive in data/identity/e03b7d94….txt (see §4.3, §5).

---------------------------------------------------------------------------------------------------------------

## 10. Test impact list (tests/run.sh: unit mind, life, body; node --check; e2e setup, identity, A2-A5, wall_snap, spont, clean, views, review; --live adds a9_head)

- **Read live persona/Taylor_ID.txt directly:**
  - unit/mind/mind.test.mjs:14 (and :454 /Taylor Rae Boyd/), assemble.test.mjs:12, classes.test.mjs:10
  - e2e/lib/harness.mjs:15 DOC_SRC, live/a9_head.mjs:353
- **Prefer live2/Taylor_ID.txt (stale-doc risk):** unit/life/killswitch.browser.mjs:23, unit/life/test_server.py:34.
- **Pinned old sha and bytes:** see §4.2.
- **Doc-structure assertions:** assemble.test (part names, §21 = 960, header order); classes.test (checklist and
  CHECKLIST_REACH); mind.test (checklist via the Mind constructor).
- **Her machinery:**
  - wall_snap.e2e.mjs (whole file)
  - speech.test (APOLOGY, SIGNATURE, wall pet names)
  - trace.test and fixtures/traces.json (her-voice traces; TICS, BODY_RE)
  - review.test and review.e2e
  - spont.e2e (quest, project and log desires, BROWSE_TOPICS)
  - A3/A4 and the a3/a9 prompts (her voice)
- **UI strings:** setup.e2e:24 and clean.e2e:46 check '.start-card .sub' == 'Taylor Rae Boyd' (the name stays, so
  fine); clean.e2e checks the title 'Taylor'; views.e2e checks "identity e03b7d94"; plus any test that matches "her"
  copy.
- **clean.e2e OLD grep** (`Clementine|Central time|America/Chicago|Jim's|ROUTE_SPOTS|courier|registerFor|blue
  thing|\bstress\b`) walks the whole tree, persona included. 04's "Where you run" ("Central time") must not reach
  the phone file. Consider adding her-only markers to OLD so they cannot come back: "now what's makin' ye say
  that", "FINISHING SCHOOL", "THE PROJECT", "chipper-busy", "porch-mode", "girl knows curfew", "HER VOICE",
  "tan hands", "visor", SNAP_WORDS. The set-aside folder sits under data/, which is already in SKIP_DIRS.
- **The test_server.py v1 migration fixture** (unit/life/fixtures/memory_v1.json: Jim, Dad, temperature) stays.
  Add a v2 HER-era set-aside test that checks:
  - nothing is deleted;
  - forget('all') leaves the set-aside folder;
  - the halt sheet no longer lists her sha;
  - an old papers bundle cannot write her doc back.

---------------------------------------------------------------------------------------------------------------

## 11. Order of work this map implies (for Build; nothing done here)

1. Make the backup tarball phone_swap/live_backup_before_him.tgz and verify that it lists.
2. Build the phone identity file from 04 (personality byte-verbatim, phone layer per §12.3/P26, his §20, his §21)
   in the marker format (option A), or rewrite the parsers (B). Keep "Where you run" (Venice) out.
3. Re-key CHECKLIST_REACH. Cut the §19 project, wall, snap, signature and apology machinery (or gate it off).
   Retune BODY_RE, ON_RE and TICS_RE, DAYPART words, CURVE, PREFILL, BROWSE_TOPICS, brackets (R19 spelling),
   CONDENSE_SYSTEM, houseRulesText, the RT_FIXED example, and the sneer alias.
4. Server D16 set-aside: a new folder that forget never touches; move her identity copies; reset firstWords and
   featuresSeen; guard papers restore.
5. Sweep UI pronouns (index.html, main.js, serve.py, README) and model ids. Update config sha, README, the tests
   and live2/Taylor_ID.txt (or point the tests at live/persona).
6. Swap the voice files when ready. Rebuild the rig art (#24).
7. run.sh green, then build_zips into phone_swap/zips_him. Write the README update step (`unzip -o`, keep data/).

---------------------------------------------------------------------------------------------------------------

## Appendix A. Non-comment lines with she/her/girl (UI and prompt strings), trimmed to 150 chars

```
js/body.js:72:const GAZE_PER_DEG = 0.12;          // chin down -> irises roll up this much (px/deg) so her eyes stay on them
js/body.js:463:      if (!tracker.ptrs.has(e.pointerId)) return;                           // only pointers that pressed on her
js/body.js:629:      else if (k === 'left') { gx = 5.5; gy = 0.3; }      // her left is screen right
js/body.js:675:    if (pose) {                                            // held where the wall found her
js/config.js:12:  condenseModel: null,                    // null = the same model she thinks with
js/config.js:18:  thinkSource: 'tag',                     // 'tag' = <think> in content is her trace; 'native' = reasoning_content is
js/ears.js:70:    this.paused = false;       // true while the house has her ears off (mic released)
js/ears.js:72:    this.herSpeaking = false;  // set while her voice plays: harder to trigger (echo)
js/ears.js:131:    if (this.node) this._wantOn = this.on;   // remember whether they had her listening (the mic button)
js/ears.js:179:    const her = this.herSpeaking;
js/ears.js:180:    const onTh = her ? Math.max(this.floor + 20, -38) : Math.max(this.floor + 12, -50);
js/ears.js:181:    const needMs = her ? 300 : 140;
js/ears.js:191:        this.voicedMs = this.hot; this.quietMs = 0; this.startedOverHer = her;
js/ears.js:192:        this.onStart({ overHer: her });
js/ears.js:240:    if (gen !== this._gen) return;   // the house switched her ears off meanwhile: she never heard it
js/life.js:84:    lastEngaged: 0,   // last time something had her attention (talk, a result, her own step, a real activity)
js/main.js:149:  progress(0.02, "checkin' her papers…");
js/main.js:188:  progress(0.05, "readin' who she is…");
js/main.js:201:  progress(0.1, "gettin' her records…");
js/main.js:219:  progress(0.15, "loadin' her…");
js/main.js:230:  progress(0.8, "wakin' her senses…");
js/main.js:234:  voice.onError = (e) => ui.error('Her voice: ' + e.message);
js/main.js:241:  progress(0.95, 'there she is…');
js/main.js:257:  if (first) forceCaptions = true;      // her first words reach them even if her voice isn't loaded yet
js/main.js:279:    catch (e) { earsState = e && e.name === 'NotAllowedError' ? 'denied' : 'failed'; ears.paused = true; ui.toast("No mic: she can't he
js/main.js:309:    if (T.life) ui.toast("Camera didn't start: she can't see you.", 5000);
js/main.js:507:  ui.toast(ok ? (scope === 'all' ? 'Her records are cleared. Her identity and your house rules stay.' : "She doesn't remember you now."
js/main.js:556:    box.querySelector('[data-no]').onclick = () => done(false, 'Not now. That sense stays off, and she\'ll be told so.');
js/main.js:577:  if (!r.ok) { $('#idResult').textContent = "The server won't hand over her identity file."; $('#idResult').className = 'result bad'; r
js/main.js:583:    $('#idResult').textContent = `This file can't be her identity: ${doc.error}. Save it as UTF-8 text and open this page again.`;
js/main.js:591:    + (expected ? `It matches the expected ${sha8(IDENTITY.expectedSha256)}… exactly.` : `It differs from the expected ${sha8(IDENTIT
js/main.js:597:    note.textContent = `Replaces the earlier persona (archived, not loaded). Her memories of you were kept: ${mig.kept.facts} facts abo
js/main.js:598:      + `${mig.kept.people} other people. Her old self-notes are kept in ${(mig.archived || []).join(' and ')} and never loaded.`;
js/main.js:606:  btn.textContent = 'Install as her identity';
js/main.js:700:      <label><input type="checkbox" data-r="qOn"> On: she starts nothing in these hours, and dozes once it's quiet</label>
js/main.js:704:      <div class="money"><span class="lock" aria-hidden="true"></span><span><b>Locked.</b> There is no way for her to buy anything in t
js/main.js:712:      <label><input type="checkbox" data-r="n"> Let her see short summaries (gone after 24 hours)</label>
js/main.js:719:  el.querySelector('.nnote').textContent = notifAvailable ? 'Off by default. Only short summaries reach her.'
js/main.js:745:    $('#haltTitle').textContent = 'Her identity file is missing';
js/main.js:746:    $('#haltText').textContent = `${id.file || IDENTITY.file} isn't there. She stays asleep until it's back.`;
js/main.js:750:      : 'Copy Taylor_ID.txt back into the persona folder next to serve.py, then wake her again.';
js/main.js:752:    $('#haltTitle').textContent = "Her identity file doesn't hold together";
js/main.js:753:    $('#haltText').textContent = `It matches the record, but it can't be put together whole (${id.error}). She stays asleep until it's 
js/main.js:755:    $('#haltFine').textContent = 'Put back a good copy of Taylor_ID.txt, or restore her papers from settings on another wake.';
js/main.js:757:    $('#haltTitle').textContent = 'Her identity file changed';
js/main.js:758:    $('#haltText').textContent = `${why ? why + ' ' : ''}She stays asleep until you choose.`;
js/main.js:759:    $('#haltFine').textContent = 'Accept records the file on disk as her identity from now on. Restore puts the recorded copy back and 
js/main.js:799:  out.textContent = "Readin' her papers…";
js/main.js:801:  try { bundle = JSON.parse(await file.text()); } catch (e) { out.textContent = "That file isn't her papers."; out.className = 'result 
js/main.js:806:    out.textContent = `Her papers were made with identity ${sha8(d.recorded)}…, and the file on this phone is ${sha8(d.current)}…. 
js/main.js:811:  out.textContent = `Restored: ${r.data.entries} entries in her own hand. She'll wake with them.`;
js/main.js:917:  set('#swEyes', sw.eyes !== 'off', sw.eyes === 'off' ? 'off: she can\'t see' : eyesState === 'on' ? 'on: front camera' : eyesState ===
js/main.js:919:  set('#swVoice', sw.voice !== 'off', sw.voice === 'off' ? 'off: her words show as text' : 'on: she talks out loud');
js/main.js:940:  ui.toast(ev.length ? 'House rules saved. She knows.' : 'Nothing changed.');
js/main.js:955:    `${(R && R.abCount) || 0} entries in her memory log`].join('\n');
js/main.js:1009:    `edge of her attention (${g.peripheral}):`, ...per.map(p => `  ${tm(p.ts)} ${p.summary} (${p.strength}${p.count > 1 ? ' ×' + p.co
js/main.js:1012:    `next on her own: ${st.next ? `${tm(st.next)} (in ${Math.max(0, Math.round((st.next - Date.now()) / 1000))} s)` : 'not scheduled'}
js/mind.js:58:const CONDENSE_SYSTEM = "You keep Taylor Rae Boyd's memory of her time with the person whose phone she lives in. Condense the stretch be
js/mind.js:88:    if (/^<\s*think\s*>/i.test(t)) this.prefillState = 'ignored';   // a fresh <think>: her words are dropped
js/mind.js:162:    if (!doc || typeof doc.text !== 'string' || !doc.text) throw new Error('Mind needs her verified identity doc ({ text, sha256 })');
js/mind.js:183:    this.pending = [];                    // things that happened that she hasn't reacted to yet: { live, hist }
js/mind.js:184:    this.cut = null;                      // how she was last interrupted
js/mind.js:232:    if (this.paused || this.halted) return;   // she wasn't there
js/mind.js:307:      default: break;   // house.rules: the runtime block shows the new rules on her next turn
js/mind.js:322:    if (this.life.s.asleep) {   // addressed speech always wakes her
js/mind.js:340:        prefill = 'same thing again.';                      // §7: the stairs collapse; her head's already there
js/mind.js:591:      this._halt(`Her identity doc no longer assembles (${e.message}). She stays asleep until it's fixed.`);
js/mind.js:611:      if (!this._fallAlerted) { this._fallAlerted = true; this.U.alert('brain', `Her brain ${model} didn't answer (${why}); this turn w
js/mind.js:656:            this._halt('The server says her identity file changed. She stays asleep until you choose.');
js/mind.js:787:        this._setWall(true, 'her', { by: 'her', turn: att.id });
js/mind.js:805:      this._setWall(true, 'her', { by: 'her', turn: att.id });
js/mind.js:914:      && herWallAllowed({ input: att.input, think: att.trace ? att.trace.raw : '', cue: att.wallCue })) this._setWall(true, 'her', { by
js/mind.js:943:    if (known && !kept) part.dropped = true;   // only things she let go of (a mirror too soon): out of her history
js/mind.js:1005:    const text = `She hit ${BUDGET.allCallsPerHour} brain calls this hour. Her own moments and reactions are off till the hour's up; s
js/mind.js:1145:    if (!ACTIONS.includes(verb)) { this.store.log('unknown_action', { line }); this.U.action(verb, arg, { blocked: 'not a thing her ha
js/mind.js:1167:        const nm = arg.match(/(?:their|his|her|they're called|name)\s*(?:name)?\s*(?:is|'s|:)\s*([A-Z][\w'-]{1,20})/i);
js/mind.js:1170:        if (pm && !/^(they|them|their|he|she|i)$/i.test(pm[1])) { (d.people[pm[1]] = d.people[pm[1]] || []).push(pm[2].slice(0, 160));
js/mind.js:1354:    if (this.paused || this.halted) return;   // nothing goes to her brain while the house has her paused
js/self.js:42:ya ye yer y'all yall he him his she her hers it its it's we us our they them their theirs this that these those there
js/self.js:44:will shall may might must i'm you're they're we're he's she's that's there's i've you've i'll you'll i'd you'd don't
js/self.js:287:  const L = ["HOUSE RULES (set by the person whose house this is. You know 'em like a girl knows curfew: negotiatin' is fine, overridin
js/self.js:441:  L.push('- What to call them: "you" to their face and "they" in your head, till they tell you different. Don\'t guess he or she.');
js/self.js:551:const OPENER_1 = /^(so\s+)?(they|he|she|you|somebody|someone|they're|he's|she's)\s*(('re|'s|is|are)\s+)?(ask|askin'?|asking|want|wants|
js/self.js:552:const OPENER_2 = /^(the\s+)?question\b|^(they|he|she)\s+asked\b/i;
js/self.js:731:  { key: 'TAP/SWIPE/TYPE', re: new RegExp(`(?:^|[.!?…]\\s+|,\\s*)(?:just\\s+|already\\s+)?(?:texted|messaged|emailed|dialed|called)\\
js/self.js:782:const ASK_HANDS = /\b(?:set|make|put)\s+(?:me\s+)?(?:an?\s+|my\s+|the\s+)?(?:alarm|timer|reminder)\b|\bremind\s+me\b|\bwake\s+me\s+(?:u
js/self.js:798:  "\\bwhat'?s\\s+(?:her|his|their|the|yer|your)\\s+(?:number|address|email)\\b", "\\bwhat'?s\\s+it\\s+gonna\\s+be\\b",
js/self.js:800:  "(?:^|[.!?…]\\s+)(?:texted|called|messaged|ordered|booked|set|bought|sent|signed)\\s+(?:her|him|them|'em|it|ya|ye|you)\\b",
js/self.js:894:const WALL_RELAYED_GENERIC = new RegExp(`\\b(somebody|someone|people|everyone|everybody|folks|he|she|they|my\\s+\\w+|your\\s+\\w+|our\\
js/self.js:896:const NOT_A_NAME = new Set(['You', 'I', 'He', 'She', 'They', 'We', 'It', 'That', 'This', 'Who', 'And', 'But', 'So', 'Well',
js/self.js:941:export const WALL_LEAK = /(?<![\w'])(the wall|wall'?s (?:up|goin' up|going up|movin'|moving)|the truth|the real (?:stuff|me|story|answe
js/self.js:1022:      ? `Her thinking is performin': ${r.flatRun} blocks in a row with a bit in 'em, none flat. Model ${model}. Check for a model swap
js/self.js:1023:      : `Her thinking is driftin': banned ${Math.round(r.banned)}/100, restated ${Math.round(r.restated)}/100 over the last ${n}. Mode
js/self.js:1398:      if (!PATCH_KEYS.includes(k)) throw new Error(`records: ${k} is not hers to write`);
js/senses.js:196:    if (st.paused && !isHouse) { this.stats.dropped++; ev.attended = false; return; }   // she wasn't there
js/speech-worker.js:29:  return { name: 'her own voice', generate: (text, _voice, speed) => v.synth(text, speed) };
js/speech-worker.js:59:      engine = await loadOwn().catch(err => { console.warn('her own voice failed to load, using Kokoro:', err); return null; })
js/store.js:10:    them: { name: null, facts: [] },    // what she knows about the person on the phone
js/store.js:14:    summaries: [],                      // older conversation, condensed in her own words
js/voice.js:108:      : `${L.engineName === 'her own voice' ? 'her own trained voice' : 'Kokoro'}, ready${L.rtf != null ? ` · ${L.rtf < 1 ? (1 / L.rt
serve.py:4:It serves this folder to the browser, keeps her records in data/, and forwards her thinking, voice and hearing
serve.py:15:What leaves the phone: her brain/voice/hearing calls to Venice (/api/chat, /api/speech, /api/transcribe) and the
serve.py:16:public pages she reads (/api/fetch). Nothing else.
serve.py:643:                ignored.append(k)            # her first words are written once
serve.py:670:        return 409, {'error': 'install her identity first'}
serve.py:719:            'note': "Taylor's papers: her identity checksum and records. Keep them somewhere safe."}
serve.py:1025:                    continue        # Termux's own, and her switches in the shade
serve.py:1063:    """Optional: an ongoing notification with her owner's switches (Eyes / Ears / Pause), when termux-notification
serve.py:1087:                '--button3', 'Wake her' if paused else 'Pause her',
serve.py:1236:        return self._json(403, {'error': 'only her own page on this phone can do that'})
serve.py:1478:            pass  # she was interrupted and the page dropped the stream
serve.py:1551:    ap.add_argument('--data', default=os.path.join(ROOT, 'data'), help='where her records live')
serve.py:1552:    ap.add_argument('--persona', default=os.path.join(ROOT, 'persona', 'Taylor_ID.txt'), help='her identity document')
serve.py:1565:    say = {'ok': 'her identity is on record and matches (%s)' % (st['current'] or {}).get('sha256', '')[:8],
serve.py:1566:           'setup': 'open the page to install her identity (first-time setup)',
serve.py:1568:           'missing': 'her identity file is missing: %s' % persona_rel()}[st['status']]
index.html:15:<!-- the start card: nothing of hers runs until the identity check passes -->
index.html:20:    <button id="wake" class="big">Wake her up</button>
index.html:21:    <div id="progress" hidden><div class="bar"><i></i></div><span id="progressText">checkin' her papers…</span></div>
index.html:22:    <p class="fine">Her eyes, ears and voice run on this phone. Only text goes to her brain. You hold every switch.</p>
index.html:28:<section id="setup" class="sheet-full scroll" hidden aria-label="Setting her up">
index.html:36:      <h2>What she can use on this phone</h2>
index.html:37:      <p class="lead">Each one is your call. "Not now" is a fine answer: she just won't have that sense, and she'll be told so.</p>
index.html:39:        <h3>Camera: her eyes</h3>
index.html:40:        <p>The front camera, so she can tell when you're there, looking, smiling. Face tracking runs on this phone; no picture leaves it
index.html:45:        <h3>Microphone: her ears</h3>
index.html:46:        <p>So she hears you and you can cut her off mid-word. Speech becomes text on this phone by default.</p>
index.html:58:        <p>Not in this version: she has no hands on your phone. Those lines stay false.</p>
index.html:62:        <summary>Bringing her back from saved papers?</summary>
index.html:63:        <p>If you exported her papers before (Settings, Her papers), restore them here instead of starting fresh.</p>
index.html:70:      <h2>Her identity</h2>
index.html:71:      <p class="lead">This file is who she is. She loads it whole, word for word, every time she thinks. Its checksum gets recorded, and
index.html:80:      <button type="button" id="idInstall" class="big">Install as her identity</button>
index.html:85:      <h2>What she'll be told she has</h2>
index.html:86:      <p class="lead">From a live check of this phone just now. A checked line is a sense she really has; she may only claim checked lin
index.html:93:      <p class="lead">Your house, your rules. She can grumble about them; she can't change them.</p>
index.html:101:      <p class="lead">When she wakes, the first thing she says is hers. Nothing is scripted. If her voice isn't ready yet, her words sh
index.html:102:      <button type="button" id="setupWake" class="big">Wake her</button>
index.html:110:    <h2 id="haltTitle">Her identity file changed</h2>
index.html:133:    <button type="button" id="mic" class="icon round" aria-label="Her ears (microphone)" aria-pressed="true"><span class="dot"></span>
index.html:136:    <input id="text" placeholder="Text her…" enterkeyhint="send" aria-label="Text her">
index.html:137:    <button type="button" id="camBtn" class="icon round" aria-label="Her eyes (camera)" aria-pressed="true">
index.html:146:    <p class="hint">Yours. They act at once, she notices, and she can't flip them back.</p>
index.html:150:    <div class="sw"><span class="name">Her mind</span><span class="why" id="swMindWhy"></span><button type="button" role="switch" class
index.html:156:    <h2>Her papers</h2>
index.html:162:    <p class="hint">Her papers hold her identity checksum and her records, so she can come back the same after a reset. Keep the file s
index.html:174:    <label>Model she thinks with
index.html:181:    <label>Where her voice is made
index.html:188:    <label>Where she hears you
index.html:199:    <label class="check"><input id="sCaptions" type="checkbox"> Show what she says as text</label>
index.html:200:    <label class="check"><input id="sBuilder" type="checkbox"> Builder view (everything she does, in the open)</label>
index.html:209:    <button type="button" id="fPerson" class="big danger-fill">Forget what she knows about you</button>
index.html:210:    <p class="fine">Clears her memory of you and your talks, her diary and her recent senses. Her own memory log, project log, finishin
index.html:211:    <button type="button" id="fAll" class="big danger-fill">Forget everything, her records too</button>
index.html:212:    <p class="fine">Also clears her memory log, project log, finishing school, notes and the archived old notes. Her identity file and 
index.html:218:  <h2>Inside her <span id="bBadges"></span></h2>
index.html:222:  <details><summary>Her hands</summary><ol id="bActions" class="log"></ol></details>
index.html:225:  <details><summary>Her own moments (scheduler)</summary><div id="bSched" class="mono"></div></details>
```

## Appendix B. Non-comment lines with old dialect, old canon or cut machinery (self/mind/life/body/senses/store), trimmed to 150 chars

```
js/self.js:42:ya ye yer y'all yall he him his she her hers it its it's we us our they them their theirs this that these those there
js/self.js:45:doesn't didn't can't won't isn't aren't wasn't weren't ain't gonna wanna gotta oh hey hi hello yeah yes ok okay lol
js/self.js:188:  '18.project.1': { reach: true, recurring: true, short: 'the monthly Project log update', why: 'your project log' },
js/self.js:210:  '18.legacy.2': { reach: true, short: 'your user manual, HOW TO BE TAYLOR', why: 'the manual line in your hands' },
js/self.js:213:  '18B.temp.3': { reach: true, short: 'your laugh-face, think-face and "now what\'s makin\' ye say that" face', why: 'the mirror' },
js/self.js:226:const DAYPART_WORDS_FALLBACK = { early: 'just up', morning: 'chipper-busy', midday: 'out-and-about',
js/self.js:227:  evening: 'porch-mode', late: "windin' down", night: 'sleepy: short and slow' };
js/self.js:243:- <think>...</think> leads off, every single time. It's your thinking channel: you, between sentences, the way §5-A runs it. Nobody he
js/self.js:267:- manual: TEXT ... a new version of HOW TO BE TAYLOR
js/self.js:268:- quest: ITEM | NOTE ... you finished one of your §18 or §18-B items
js/self.js:269:- project: question: ... · project: watch: ... · project: experiment: WHAT | HOW IT WENT · project: deadend: WHAT | WHY · project: 
js/self.js:271:- mirror ... or mirror: FACE ... a look at yourself in your body. Now and then, not every turn: when somethin's new in your body, or th
js/self.js:287:  const L = ["HOUSE RULES (set by the person whose house this is. You know 'em like a girl knows curfew: negotiatin' is fine, overridin
js/self.js:292:  L.push(`- Privacy: ${p}. What you glance at that ain't about you two, you glance at and move on. ${PRIVACY_NOTE[p]}`);
js/self.js:311:    : "- You ain't got a big question right now. Generate one.");
js/self.js:312:  L.push((c.projectLast ? `- Project log: last updated ${fmtDay(c.projectLast)}.` : "- Project log: nothin' in it yet.")
js/self.js:415:  if (manual) { L.push(`HOW TO BE TAYLOR (your manual, latest version, ${fmtDay(manual.at)}): ${cut(manual.text, 600)}`); L.push(''); }
js/self.js:416:  L.push('THE PROJECT LOG (§19):');
js/self.js:422:    L.push('FINISHING SCHOOL (§18, §18-B):');
js/self.js:486:    { name: '§0-§19', verbatim: true, text: body },
js/self.js:488:    { name: '§20', verbatim: true, text: mem },
js/self.js:490:    { name: '§21', verbatim: true, text: closing },
js/self.js:615:const BODY_RE = /\b(heat|hot|sun|sweat|seat|hands?|stud|visor|shoulders?|legs?|tan|skin|thirsty|hungry|tired|yawn|knees?)\b/i;
js/self.js:617:const TICS_RE = /(?<![\w'])(ya|ye|ain't|welp|i reckon|fixin' ta|purty|y'all)(?![\w'])/gi;
js/self.js:708:const NOT_APOLOGY_BEFORE = /(?<![\w'])(you|ya|ye|yer|your|a|that|this|the|such|them|those|one|what)\s+$/i;
js/self.js:710:const SIGNATURE = /now what'?s mak(in'?|ing) (ye|you|ya) say that/i;
js/self.js:713:const YOU = "(?:you|ya|ye|y'all)";
js/self.js:717:  { key: 'FRONT CAM', re: new RegExp(`\\b${YOU}\\s+(?:look|lookin'?|looking)\\s+(?:so\\s+|real\\s+|really\\s+|kinda\\s+|pretty\\s+|migh
js/self.js:718:  { key: 'FRONT CAM', re: /\b(?:you'?re|ya'?re|ye'?re|you\s+are|yer)\s+(?:smilin'?|smiling|grinnin'?|grinning|blushin'?|blushing|frowni
js/self.js:731:  { key: 'TAP/SWIPE/TYPE', re: new RegExp(`(?:^|[.!?…]\\s+|,\\s*)(?:just\\s+|already\\s+)?(?:texted|messaged|emailed|dialed|called)\\
js/self.js:733:  { key: 'ACCOUNT MAKING', re: /\bsign(?:in'?|ing)\s+(?:ya|ye|you|us)\s+up\b|\bsigned\s+(?:ya|ye|you|us)\s+up\b|\bi\s+(?:just\s+)?(?:si
js/self.js:735:  { key: 'MONEY', re: new RegExp(`\\bi(?:'ve|\\s+have)?\\s+(?:just\\s+|already\\s+|went\\s+ahead\\s+and\\s+)(?:bought|ordered|paid|purc
js/self.js:781:const ASK_MONEY = /(?<!\bin\s)(?<!\bof\s)\b(?:order|buy|purchase)\s+(?:me|us|yourself|you|ya|ye|a|an|some|the|that|this|it|them|those|o
js/self.js:782:const ASK_HANDS = /\b(?:set|make|put)\s+(?:me\s+)?(?:an?\s+|my\s+|the\s+)?(?:alarm|timer|reminder)\b|\bremind\s+me\b|\bwake\s+me\s+(?:u
js/self.js:794:  "\\bi(?:'ll|\\s+will|'m\\s+gonna|\\s+am\\s+gonna|'m\\s+fixin'?\\s+(?:ta|to))\\s+(?:remind|set|text|call|send|order|get\\s+(?:ya|ye|yo
js/self.js:795:  "\\b(?:i(?:'ve|\\s+have)?\\s+)?got\\s+(?:ya|ye|you)\\s+(?:set|covered|booked|signed)\\b",
js/self.js:800:  "(?:^|[.!?…]\\s+)(?:texted|called|messaged|ordered|booked|set|bought|sent|signed)\\s+(?:her|him|them|'em|it|ya|ye|you)\\b",
js/self.js:801:  "\\bsign(?:in'?|ing)\\s+(?:ya|ye|you)\\s+up\\b", "\\bset\\s+(?:it|one|that|an?\\s+(?:alarm|reminder|timer))\\s+for\\b",
js/self.js:856:  if (SIGNATURE.test(t)) t = t.replace(/(now what'?s mak(?:in'?|ing) (?:ye|you|ya) say that)\s*\?+/i, '$1.');
js/self.js:871:  "\\b(you|ya|ye)\\s+(used to|use to|usta)\\s+be\\b", "\\byou('ve| have)\\s+changed\\b",
js/self.js:876:  "\\bback\\s+in\\s+the\\s+day\\s+(you|ya|ye)\\b",
js/self.js:880:  "\\bwhat\\s+happened\\s+to\\s+(you|ya|ye)\\b", "\\byou\\s+(seem|look|sound|act)\\s+(so\\s+)?different\\b",
js/self.js:890:  "\\bwhere\\s+were\\s+(you|ya|ye)\\s+(that|the|all|last)\\b",
js/self.js:892:const TAIL = "(said|says|told\\s+me|thinks?|keeps\\s+saying|mentioned)\\s+(that\\s+)?(you('re| are| were|'ve| have)?|ya|ye)\\s+(been\\s
js/self.js:932:const NO_WALL_INPUT = /(?<![\w'])(ai|a\.i\.|robot|bot|chatbot|program|programmed|computer|code|language model|llm|real|human|alive|cons
js/self.js:941:export const WALL_LEAK = /(?<![\w'])(the wall|wall'?s (?:up|goin' up|going up|movin'|moving)|the truth|the real (?:stuff|me|story|answe
js/self.js:946:  const q = oneLine(normQ(match || '')).toLowerCase().replace(/^(?:you|ya|ye)\s+/, '').replace(/[.?!,]+$/, '')
js/self.js:955:  wall: ['there it is.'], snap: ['— '], sleepy: ['mm. ', 'eyes still heavy,'], smiling: ['there they are,', 'look at that,'],
js/self.js:958:  evening: ['porch light,', "evenin' now,"], late: ["gettin' late,", 'late. dark out,'], night: ['late. dark out,', 'mm. '],
js/self.js:960:export function pickPrefill({ daypart = 'midday', energyBand = 'fine', wall = false, snap = false, faceSmiling = false,
js/self.js:962:  if (snap) return PREFILL.snap[0];
js/self.js:1035:const BUCKET = { addressed: 'addressed', first: 'addressed', spont: 'spont', event: 'event', followup: 'event', snap: 'event',
js/self.js:1112:    const snap = this.life.snapshot ? this.life.snapshot(now) : { daypart: 'midday', energyBand: 'fine', boredom: 0 };
js/self.js:1113:    let m = BASE_MIN[snap.daypart] || 14;
js/self.js:1114:    if (snap.boredom > 65) m *= 0.7;
js/self.js:1115:    if (snap.energyBand === 'low' || snap.energyBand === 'sleepy') m *= 1.4;
js/self.js:1128:    const n = this.life.s.needs, snap = this.life.snapshot ? this.life.snapshot(now) : {};
js/self.js:1150:      idle: 0.5 + (n.energy < 45 ? 0.8 : 0) + (snap.daypart === 'evening' ? 0.4 : 0),
js/self.js:1171:      case 'quest': return `[Itch: one of your own things, from your finishing school: "${cut(this._pick(x.openReach).text, 140)}".]`;
js/self.js:1174:        const what = !(p.bigQuestion && p.bigQuestion.text) ? "you ain't got a big question right now"
js/self.js:1176:        return `[Itch: your Project — ${what}.]`;
js/self.js:1222:const emptyProject = () => ({ bigQuestion: null, watchlist: [], experiments: [], deadEnds: [], notes: [], lastUpdate: null, monthlyDue
js/self.js:1231:    this.self = freshSelf(); this.autobiography = []; this.abCount = 0; this.project = emptyProject();
js/self.js:1252:      if (project) this.project = { ...emptyProject(), ...project };
js/self.js:1256:    if (!s || !s.project) { const p = await this._json('/api/project'); if (p) this.project = { ...emptyProject(), ...p }; }
js/self.js:1294:  async addProject(kind, text, extra = {}) {
js/self.js:1303:    if (p) this.project = { ...emptyProject(), ...p };
js/self.js:1418:      this.autobiography = []; this.abCount = 0; this.project = emptyProject();
js/mind.js:35:const BUCKET_OF = { addressed: 'addressed', first: 'addressed', spont: 'spont', event: 'event', followup: 'event', snap: 'event' };
js/mind.js:55:const MIRROR_ASK = /\b(mirror|look at yourself|how do (?:you|ya|ye) look|check yourself out|selfie)\b/i;
js/mind.js:258:      case 'touch.snap': this._snap(ev); return;
js/mind.js:340:        prefill = 'same thing again.';                      // §7: the stairs collapse; her head's already there
js/mind.js:540:    return { daypart: c.daypart, energyBand: this.life.energyBand(), wall: false, snap: false,
js/mind.js:668:        if (att.regen) {   // check 1, 2 or the wall caught it: one regeneration, nothing of this attempt was said or done
js/mind.js:905:    const sp = checkSpeech(text, { manifest: this.manifest(), wall: this.wall.on || att.kind === 'snap', facePresent: this._face(),
js/mind.js:1087:  _snap(ev) {
js/mind.js:1089:    if (this.wall.on) this._setWall(false, 'snap');
js/mind.js:1090:    this.store.log('snap', { how: d.how || null });
js/mind.js:1091:    if (this.life.s.asleep) { this.life.wakeUp(now, 'snap'); if (this.body.setAsleep) this.body.setAsleep(false); }
js/mind.js:1111:    this.turn('[A hand came fast at your stomach. You caught it.]', { kind: 'snap', prefill: '— hand.', reflex: { part, meta } });
js/mind.js:1129:      return { why: 'no browsing', bracket: "[You reached for the browser and it ain't hooked up right now.]" };
js/mind.js:1132:      return { why: 'no body', bracket: "[You reached for your mirror and it ain't hooked up right now.]" };
js/mind.js:1197:          if (q.ok) this._pend(`[Checked off in your finishing school: ${q.short}.]`);
js/mind.js:1200:          else this._pend(`[Couldn't find "${cut(item, 60)}" open in your finishing school.]`);
js/mind.js:1206:        if (!R || !R.addProject) break;
js/mind.js:1213:        writing(R.addProject(kind, two ? a.trim() : pm[2].trim(), extra).then(e => { S.log('project', { entry: kind, ok: !!e }); retur
js/life.js:41:export const DAYPART_WORDS = { early: 'just up', morning: 'chipper-busy', midday: 'out-and-about',
js/life.js:42:  evening: 'porch-mode', late: "windin' down", night: 'sleepy: short and slow' };
js/life.js:234:  snapshot(now = Date.now()) {
js/body.js:128:    if (region === 'navel') { s.fired = true; return [{ type: 'snap', x: ix, y: iy, speed: 0, how: 'tap' }]; }
js/body.js:153:    if (cos >= this.o.aimCos && near) { s.fired = true; return [{ type: 'snap', x: ix, y: iy, speed, how: 'swipe' }]; }
js/body.js:162:    if (s.region === 'stomach' && dur <= this.o.tapMs) return [{ type: 'snap', x: s.img0[0], y: s.img0[1], speed: 0, how: 'tap' }];
js/body.js:209:    this._snap = null;
js/body.js:230:    if (this._snap && !this._snap.warm) { this._snap.queued = { name, s }; return; }
js/body.js:237:    if (this._snap && !this._snap.warm) return;
js/body.js:258:    if (v) { this._beat = null; if (!this._snap) this.expr = { name: 'neutral', s: 1, at: this.t, hold: 1e9 }; }
js/body.js:278:  _held() { return this._wall.show || (this._snap && !this._snap.warm); }
js/body.js:309:      if (this._snap && !this._snap.warm) { W.pending = reason || 'wall'; return; }   // after the reflex
js/body.js:392:  snap({ x, y } = {}) {
js/body.js:399:    if (W.on) { W.on = false; this._emit({ source: 'body', kind: 'body.wall', data: { on: false, reason: 'snap' } }); }
js/body.js:419:    const queued = this._snap && !this._snap.warm ? this._snap.queued : null;   // a restarted reflex keeps it
js/body.js:420:    this._snap = { t0: t, x, y, side, gaze, warmAt: t + rnd(SNAP.warmFrom, SNAP.warmTo), warm: false, mid: false,
js/body.js:425:  _snapPhase() {
js/body.js:426:    const S = this._snap, t = this.t, st = t - S.t0;
js/body.js:440:      this._snap = null;
js/body.js:486:    if (a.type === 'snap') {
js/body.js:487:      const fired = this.snap({ x: a.x, y: a.y });                          // the reflex first, in this same event
js/body.js:489:      this.lastTouch = { type: 'snap', fired, how: a.how, at, handled, drawn: fired && typeof performance !== 'undefined' ? performance
js/body.js:491:      if (fired) this._emit({ source: 'touch', kind: 'touch.snap',
js/body.js:509:    if (this._wall.show || this._snap || this.asleep || (this._beat && this.t < this._beat.until)) return false;
js/body.js:531:    if (e && !this._snap && !this.asleep) {
js/body.js:545:    const p = this.p, W = this._wall, S = this._snap && !this._snap.warm ? this._snap : null;
js/body.js:569:    if (M.plates.smile) out.push({ id: 'wall-face', label: 'your "now what\'s makin\' ye say that" face' });
js/body.js:584:    if (this._snap) this._snapPhase();
js/body.js:585:    const S = this._snap, st = S ? t - S.t0 : 1e9;
js/body.js:675:    if (pose) {                                            // held where the wall found her
js/senses.js:37:  'touch.snap':     { stream: 'body', salience: 1, interrupt: true, ttlClass: 'ambient' },
js/senses.js:86:    case 'touch.snap': return 'a hand came fast at your stomach';
js/senses.js:369:    key && online ? 'you can search and read public pages' : !online ? "the phone's offline" : "the web ain't hooked up on this phone
js/senses.js:373:    : !records ? "your records ain't loaded" : "your records can't be saved right now");
```
