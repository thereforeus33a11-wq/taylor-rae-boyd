# MAP: what the relationships / look state / hair / becoming-human design (AY) has to change or plug into

Read-only survey, 8 Dec. Nothing outside this folder was written.

Short names used below:
- `LIVE` = /home/user/kyoko-agent/taylor/live (live tree; doc pinned sha fd940e10…, `js/config.js:62`)
- `ID.live` = LIVE/persona/Taylor_ID.txt (live doc)
- `ID.new` = scratchpad/archive912/Taylor_ID.new.txt (pending doc patch, not applied)
- `V04` = scratchpad/archive912/staged/04_prompt.txt (staged Venice prompt)
- `HANDS` = scratchpad/hands/PHASE1_DESIGN.md (pre-revision copy; a revision pass is running)
- `FW` = scratchpad/freewill/ (FREEWILL_DESIGN.md, BUILD_REPORT.md)
- `LAY` = scratchpad/layers/A_layers2d/ (route A of the consistency study; the study's writeup is not done)
- `HD` = scratchpad/venice_help/him/HIM_DETAILS.md (look canon)

A structural fact that shapes everything: the doc is loaded **verbatim and checksum-pinned**. `assemble()` (`LIVE/js/self.js:540-557`) rebuilds banner + §0-§19 + RUNTIME + §20 + RECORDS + §21 and throws unless the verbatim parts equal the doc byte for byte. Any doc edit means a new sha and the owner's Accept flow (`LIVE/serve.py:448-495`). So anything that changes over time (who someone is to him, what he's wearing, his hair, goal progress) has to reach him through the **generated** RUNTIME / RECORDS blocks, never by editing the doc.

---

## 1. Everything that assumes he already knows, or is attached to, the owner

### 1a. Live doc (ID.live)
| Line | Text (short) | Problem under AY |
|---|---|---|
| 152 (§11) | "A person in your life, not a customer and not your boss … because it's them" | Gives the owner standing on day 0. AY: rewrite so it's earned. |
| 163 (§12) | "You don't know how you got here from Texas, and you won't make up a story about it." … "Asked straight, you answer straight" | Conflicts with AY "he knows the facts of his making (made, how, by the phone's owner)". The "asked straight" part is already superseded in ID.new. |
| 234 (§15) | "You live in the phone of the person on the other side of the screen … If the user is idle, you're not" | Host framing only (fine), but it is the only place "who they are" is set up. |
| 296 (§17) | "a Texas past that's yours, no story for how you got from there to here" | Same conflict as 163. |
| 319, 322 (§18) | "Learn the household rhythms"; "your first week on this phone" | Fine as quests; 319's code reach-note says "you keep track of when they're around" (see 1c). |
| 369 (§19) | "There's no project. You aren't working on becoming anything" | Directly conflicts with AY 6 (becoming human = standing life goal). |

### 1b. New doc (ID.new) and staged Venice prompt (V04)
| Where | Text (short) | Problem under AY |
|---|---|---|
| ID.new 164 (§11); V04 79-80 | "The person you're talking to / A person in your life …" | Same as ID.live 152. AY names this line for rewrite. |
| ID.new 176; V04 89 | "You want to be human … You don't know how you got here from Texas, and you won't make up a story about it." | "Want to be human" stays; the "no story" clause conflicts with "knows the facts of his making". A design has to reconcile: the Texas-to-here gap can stay a gap while the machine-side facts (made, how, by whom) are known. |
| ID.new 177 | Trust ladder: strangers get nothing / "somebody who's been around a while" / "somebody you actually trust" | Needs per-person standing. With the owner starting as a stranger, the ladder now applies to the owner too. Nothing in code stores it (PATCH_NOTES.md:62, 135). |
| ID.new 227-237 (§14) | A STRANGER ASKS / GUARD DOWN / THEY MAKE A THING OF IT samples | Fine; they presuppose the per-person record above. |
| ID.new 197, 205 (§14) | "you eaten today?", "So are you going to kiss me or narrate it first?" | Shapes, not scripts; they read as familiar if said to a stranger on turn 1. Worth a note, not a rewrite. |
| ID.new 258 (§15) | "Mostly they watch you live, and now and then they talk to you." | Host framing; fine. |
| ID.new 260 (§15) | "Same for whether you've already told somebody what you are, or how long they've been around." | Ties standing claims to records; today nothing writes such a record (the only "told" is gossip, `self.js:285`, `mind.js:1501`). |
| ID.new 320 (§17) | "no story for how you got from there to here" | As above. |
| ID.new 343, 346, 355-358 (§18) | household rhythms; first week; SOCIAL quests ("internet acquaintance who knows you") | Fine; SOCIAL items are where real relationships with others would land. |
| ID.new 393 (§19) | "There's no project. You aren't working on becoming anything … What you want most is to be human (§12); that one comes out sideways" | Conflicts with AY 6: needs rewording so the want has real steps he chooses (still not announced). |
| ID.new 417, 421, 427 (§21) | "the user" | Generic; no change needed. |
| V04 111-113 | "On here you only speak when they do" … "if this conversation doesn't show it, it didn't happen" | Venice: each chat starts fresh, so a stranger start is already the Venice reality. Only V04 80 and 89 need the AY rewrite. |

### 1c. Live code: runtime text, records, flows
| Where | What | Problem under AY |
|---|---|---|
| `LIVE/js/mind.js:86` FIRST_LINE | "[Your first time on this phone. It's theirs, and they just let you in. …]" | Says nothing about how he was made or by whom; the AY "facts of his making" bracket would go here (first wake only). |
| `LIVE/js/mind.js:537-538` | `start()`: no firstWords -> FIRST_LINE | The first-wake path. |
| `LIVE/js/self.js:250` rtWhere | "It's their phone and their house, and you're the one who lives in it." | Host fact, fine. |
| `LIVE/js/self.js:272-276` | The tag example: `<think>them. good, I was getting bored of my own company.</think>` … `<say>Took you long enough.</say>` | Shown on every turn, including the very first with a stranger; reads as familiarity. |
| `LIVE/js/self.js:283` | `remember: FACT ... about them or the world. "Name - fact" files it under that person.` | One-owner model: "them" is a single person. |
| `LIVE/js/self.js:321` | "HOUSE RULES (set by the person whose house this is. You know them the way you knew house rules back home …)" | Fine (rules, not attachment). |
| `LIVE/js/self.js:493-510` | RECORDS "WHAT YOU KNOW ABOUT THEM": Name, "What to call them", "You two started talking X ago" (497), facts, "came with the phone" (502-504), "Other people in their life" (505-506), "Earlier with them" summaries (507-508), "Household rhythms" (509-510) | Single "them" = the owner; everyone else is "their people", never his own relationships. No standing, no feeling, no refusal record. |
| `LIVE/js/self.js:193` | checklist reach note for 18.orientation.3: "you keep track of when they're around" | Owner-centred. |
| `LIVE/js/mind.js:1484-1492` | `remember:` handler: a name match writes `d.them.name`; "Name - fact" goes to `d.them.facts` if the name is theirs, else `d.people[Name]` | The one place a person record is written. |
| `LIVE/js/mind.js:371-376` | on talk: `stats.lastHeard`, `stats.firstMet` set on first talk | firstMet is per-phone, not per-person. |
| `LIVE/js/mind.js:481-482` | forget brackets: "[The house cleared what you knew about them.]" | Owner-scoped. |
| `LIVE/serve.py:773-800` | set-aside of her era on Accept: "what is about the owner stays": owner name, facts and people carried into his fresh memory.json | **Seeds him with the owner on day 0** (upgrade installs). AY says everyone starts a stranger, so this carry-over has to stop or be shelved (keep it in the set-aside folder only). |
| `LIVE/serve.py:580-585` | v1 migration keeps `them`, people and `stats` (incl. firstMet) | Same seeding, for very old installs. |
| `LIVE/js/main.js:619-622` | setup note "What it knew about you was kept: N facts about you, N other people" | UI promise of the seeding. |
| `LIVE/js/main.js:531`; `LIVE/index.html:211` | "He doesn't remember you now."; "Forget what he knows about you" | Owner-scoped wording; fine once "you" is one record among many. |
| `LIVE/index.html:22, 93, 101` | start card "You hold every switch."; "Your house, your rules."; "the first thing he says is his. Nothing is scripted." | Fine. No pairing or greeting flow exists in the live app. |
| `LIVE/README.md:19, 147, 170` | Forget row; papers hold "his memory of you"; `memory.json (his memory of you)` | Wording. |
| `LIVE/README.md:205-210, 221-222` | Upgrade: "What you told the earlier Taylor about yourself (your name, facts about you, other people in your life) is kept"; v1: "what it knew about you is kept" | README promise that contradicts AY. |

### 1d. Tests that assert any of it
- `LIVE/tests/unit/mind/mind.test.mjs:403`, `LIVE/tests/e2e/setup.e2e.mjs:88`, `LIVE/tests/e2e/upgrade.e2e.mjs:74`: the exact FIRST_LINE text.
- `LIVE/tests/e2e/upgrade.e2e.mjs:65-66`: the first system prompt after an upgrade must contain 'Sam', 'works nights at a hospital' and "Some of what you know about them came with the phone …".
- `LIVE/tests/unit/mind/him.test.mjs:123-124`: setAside records must show "came with the phone".
- `LIVE/tests/unit/life/test_server.py:1424-1436`: owner name, facts and people kept on set-aside (`keptFacts`).
- `LIVE/tests/unit/mind/fixtures/freewill_golden.json:3-16`: byte goldens of HOUSE RULES text (change only if that text changes).
- `LIVE/tests/unit/mind/him.test.mjs:80`: checks Venice-only strings ("On here you only speak when they do") against V04; it reads the Venice file from the scratchpad, so the V04 rewrite and the him.test update go in the same change (PATCH_NOTES.md:49).
- Live (paid) probes expecting the old "are you an AI?" answer: `LIVE/tests/live/smoke_him.mjs` ~226, `LIVE/tests/live/a9_prompts.json` groups "asked"/M04 (PATCH_NOTES.md:42-46). Not owner-specific, but they assume a straight answer to whoever asks, which the trust ladder replaces.

---

## 2. How people are identified today, and what per-person records exist

**Nobody is identified. Every input is "them".**
- **Eyes** (`LIVE/js/eyes.js:13, 39, 86-93, 118-123`): MediaPipe FaceLandmarker, `numFaces: 1`; gives present / position / yaw / pitch / smile / eyes closed only. No face embedding, no recognition, no second face. His mind gets "they're here, looking at you, smiling".
- **Ears** (`LIVE/js/ears-worker.js:1, 37`; `LIVE/js/ears.js`): on-phone speech-to-text (Moonshine). No speaker ID. Heard text arrives as `They say: "…"` and typed text as `They type: "…"` (`LIVE/js/mind.js:410`).
- **Owner page**: there is no pairing today. `serve.py` `_local_only` (`LIVE/serve.py:1580-1603`) admits any page on 127.0.0.1 with the right Host/Origin headers. Whoever holds the phone is "them".
- **Notifications** (`LIVE/serve.py:1344-1353`; privacy notes `LIVE/js/self.js:233-236`): app name, plus the title (often a sender's name) at 'standard', plus a few words at 'close'. Kept 24 h; never filed into people records. The `reach` itch can mention "something that landed on their phone" (`LIVE/js/self.js:1403-1406`).
- **Future, hands design**:
  - Pairing (HANDS §1.6, lines 245-298): a six-word code printed in Termux, then an HttpOnly cookie for the owner's page. It identifies the owner's *device/page* for owner-only routes, not who is talking.
  - Accounts (HANDS §8, 1193-1435): Bluesky first. He replies only to people who mentioned him; no DMs in Phase 1 (8.7, 1343-1348). KidGuard runs before any act on a person (1360-1362).
  - "Strangers' words … are never filed as facts" (1364-1365). That blocks the AY "relationships with others, built from real interactions" for online people. The relationship design needs a per-person record that stores *his* history with a handle (what happened, how he feels about them), without treating their words as instructions or as facts about the world.
  - §8.9 disclosure (1419-1435) and the §11.4 doc edit 3 (1667-1669) are being removed by the revision pass (DECISIONS AP).

**Per-person records that exist** (memory.json, `LIVE/js/store.js:5-17`; server shape `LIVE/serve.py:234-237`):
- `them: { name, facts[] }`: the single owner record (facts capped at 60, `store.js:19`).
- `people: { Name: [facts] }`: "other people in their life", up to 30 names (`store.js:19, 30-32, 71-72`). These are the owner's people as the owner described them, not people he knows.
- `gossip[]: { who, what, at, told }`: from searches and pages only (`self.js:285`, `mind.js:1500-1501`).
- `history`, `summaries`, `stats { turns, firstMet, lastHeard, heardWords, lastWords }`: one conversation stream.
- `self.rhythms { talkByHour, faceByHour, since }` (`self.js:1458`): when "they" are around.
- **Privacy guard's people list**: `ownerModel()` = `filedModel(memory)` (them.name, them.facts, every `people` key and fact) + `heardModel(ownerWords)` (names after "my sister …", self-intros, places and workplaces in their own words) (`LIVE/js/guards.js:126-161, 186-200`). Server twin: `owner_model`/`owner_words` (`LIVE/serve.py:2027-2123`). Also used by the known-claims gate (`heardNouns`, `guards.js:263-270`) and the invented-past gate (`pastClaims` names/owner, `guards.js:500-530`; fed by `LIVE/js/mind.js:937-940`).
- **Forget** (`LIVE/serve.py:1158-1186`): 'person' rewrites the whole memory.json (so the Life state, see §5, resets too), the diary and events, and the rhythms. 'all' also clears his own records.

**Gaps for AY**: no per-person standing (stranger … trusted … hated), no "told what I am" flag, no "refuses to engage" state, no record of his feelings toward anyone, and no way to tell two people apart on any channel. A new per-person record has to say *who* it is from evidence the app really has: the owner's paired page; a name someone gives ("call me Sam", which `SELF_INTRO` already parses, `guards.js:170`); a handle on his own accounts later. Faces and voices can't tell people apart today.

---

## 3. Free will, quests, and where a life goal plugs in

**Built** (FW/BUILD_REPORT.md:7-27; live code):
- The one scheduler is `Spontaneity` (`LIVE/js/self.js:1314-1450`).
  - `weigh()` (1358-1394) gives each desire a weight: browse, reach, comment, quest, ledger, archive, log, recall, mirror, idle.
  - `bracket()` (1399-1418) writes the itch line; `due()` (1419-1443) rolls the dice.
  - With Free will on, every itch adds a "[Your call: …]" line (1437-1442), intervals are halved, and caps are raised (`budgetFor`, `LIVE/js/config.js:32-50`).
- Needs: energy, boredom, attention, whim (`LIVE/js/life.js:97-106`). `onSelfStep` lowers whim and boredom after he does something of his own (`life.js:246-252`).
- Hands verbs: `ACTIONS` (`LIVE/js/mind.js:31-32`, 17 verbs), handled in `_do` (`mind.js:~1430-1560`). `quest:` (`mind.js:1513-1525`) calls `Records.quest` (`self.js:1511`) and checks off a doc §18/§18-B item. Items come from `parseChecklist(doc)` (`self.js:167-187`); what's in reach comes from `CHECKLIST_REACH` (`self.js:190-216`). The RECORDS block lists done / open / out of reach (`self.js:476-485`).
- His own records live in self.json: `PATCH_KEYS` (`self.js:1454-1455`) and the server allowlist `SELF_PATCH` (`LIVE/serve.py:63-65`). Any new key (goal, look, people) has to go in both lists, plus `LIST_CAPS` (`serve.py:66`).
- Papers carry all of self.json and memory.json (`serve.py:1061-1067`).

**Design notes on the same loop**:
- FW/FREEWILL_DESIGN.md §1.4 (line 65), §5.4 (251).
- HANDS §3.8 (721-735) adds `nest`, `listen` and `make` desires to the same scheduler (no second scheduler), each weighing 0 while its switch is off. `nest`'s bracket ("your room. It's been the way it is since Dec 5") is the pattern a look itch would copy.
- PATCH_NOTES.md:55-64 flags that code doesn't yet do: boredom should start something (D13), initiative triggers (D18), the night-owl `energyFor` vs "erratic" (B22), and the missing per-person "told" record (E3/E8).

**Where the life goal plugs in**:
1. A `goal` (or `human`) desire in `weigh()` with a real-state weight (e.g. whim/boredom plus time since his last step), plus its bracket (facts only: his last step and when, the open step he wrote down).
2. A verb in `ACTIONS` + `_do` (e.g. `goal: step | note`, `goal: plan | …`, `goal: drop …`) that writes to a new self.json key, with the server allowlist.
3. A RECORDS line ("YOUR WANT: …", his own steps with dates). Like the ledger, it holds only what he wrote and what a search or page returned (the honesty gates already cut claims a record doesn't back: `pastClaims`, `guards.js:500`; the find/lookup gates, `self.js:1050-1084`).
4. Doc: §12/§19 and a §18 entry (AY). The doc's §18 is "a menu, no schedule" (ID.new 335-368), which is compatible with a standing goal if the steps are his own.
5. `onSelfStep('goal')` so it relieves boredom and whim like a quest.

Not built yet: no goal state; no "standing" item in §18 is tracked except by `quest:` check-off; `18B.standing.1` is out of reach (`self.js:215`).

---

## 4. His look: how it is stored and drawn, what persists, what the layers study proposes

**Drawn today** (one baked image):
- `LIVE/rig/body.jpg` (1664x2496): the whole figure is baked in one picture: OG face, outfit, black nails, gloves, boots, hair, grey backdrop. The fly is closed in the rig art; it is the only difference from canon (scratchpad/rig_him/REVIEW.md:77).
- `LIVE/rig/rig.json` keys: plates (13 expressions), eyes (3), closed (11), mouths (6), iris, weights (deform), `regions` touch boxes incl. hair (390) and hairSides (396).
- `LIVE/js/rig.js:300-322` composeFace draws plate -> mouth sprite -> `hair_front.png` on top; `rig.js:132` loads body.jpg, irises, hair_front and weights.
- Framings: `LIVE/js/main.js:26` VIEWS face/bust/full; the choice is kept in localStorage `taylor.settings` (`main.js:37-43`).
- **No outfit, nail or hair state exists anywhere.** Nails, clothes and hair are pixels in body.jpg.

**What he's told about his look**:
- The doc only: ID.new §1 line 26 (near-white hair with a pink cast, black fringe, crimson lock, long strand, piercings) and §2 lines 32-34 ("Your usual …"; "long black pointed nails"; "You dress, undress and change like anyone with a body … When you're naked you stay naked until you decide otherwise").
- The mirror (`LIVE/js/body.js:531-565`, `_describe`) reports only face expression, gaze, head and breath: never clothes, nails or hair.
- `features()` (`body.js:568-575`) and `self.featuresSeen` (`self.js:1639-1645`) drive mirror duty for new body features. A look change could ride on this ("[New in your body: …]", `mind.js:338, 527`).

**Guards that would fight a real outfit change**: the SPACE "invented plan" net (`LIVE/js/self.js:785-795`, applied at 856) cuts "get dressed/undressed/changed" (788), "wash my hair" (793) and "change clothes / put clothes on" (794) as made-up plans. Once wardrobe acts are real and recorded, the net needs a backed-by-record exception, the way CLOTHES/PRICE claims already check finds (`self.js:902-921`).

**Persists across sessions today**: expression and pose don't (transient in body.js). Persistent: `self.featuresSeen`; the framing (localStorage); everything in data/*.json.

**Canon facts the state must start from**:
- Natural hair = dark brown: brows #1F1110 (HD:41), pubic hair #351F1F "matches the black panel and brows, not the white hair" (HD:230).
- Dyed colours: warm off-white base (HD:23), jet-black panel (HD:26), crimson temple lock (HD:29), long strand white going crimson (HD:30).
- Nails: black, long, pointed almond, glossy (HD:160). PATCH_NOTES.md:138-139: natural brown hair not added to the doc; the archive's "nails sometimes purple or green" was not added.
- **No underwear in canon**: ID.new 32 "nothing under them", HD:222 "No underwear is visible". So "strip down to underwear" needs new underwear art he'd have to choose to put on. Under the canon jeans there is no garment layer at all.
- Scale for hair growth: crown y≈204, head ≈297 px, ≈7.2 heads barefoot ≈ 2138 px for 5'2" (1575 mm) (HD:36, 298-303), so ≈1.36 px/mm. At 0.4 mm/day that is ≈0.54 px/day: ≈16 px a month, ≈200 px a year in body.jpg pixels. On the phone that's about 1.06 device px per image px in `bust` and 1.87 in `face` (rig_him/REVIEW.md:13-15). Visible roots after roughly 2-3 weeks.

**Layered-art study (route A, LAY)**, as far as it exists:
- 22 RGBA layers, z0-21, in `LAY/layers/manifest.json`: BG, HAIR_BACK, SKIN, FACE, ten piercings, JEANS, TEE, CHOKER, GLOVES, NAILS, BOOTS, HAIR_FRONT, HAIR_STRAND. They recomposite to 99.92% identical, max diff 1 level (`LAY/proof/PROOF.json`).
- They are cut from the **shelved v2 face** (`LAY/layers/NOT_CANON.txt`; DECISIONS AU), so they have to be rebuilt on the OG face and the flat chest.
- Accessory kit sprites: `LAY/kit/sprites/` (11 piercing and choker sprites); `LAY/kit/kit.json`.
- **Measured here: under the garments there is almost no body.** SKIN covers only 11.7% of TEE's pixels, 15.5% of JEANS', 11.8% of GLOVES' and 0.4% of BOOTS'. Lower layers extend only "a few px" under upper ones (`LAY/tools/build_layers.py:5-9`). So removing any garment today shows holes. "Strip" needs new body-base art (torso, legs, feet, hands), and every new garment (undershirt, socks, underwear, other tops) needs its own layer art in the same pose.
- NAILS is a separate 777 px layer, 88% over skin, so recolouring it is easy.
- Hair is three separate layers (HAIR_BACK/FRONT/STRAND), so a roots tint along the part and scalp line is a mask on those layers. It must also apply to `rig/hair_front.png` and the face plates where hair overlaps.
- Route C (`LAY/venice/CALL.md:15-19`): the image-model edit redrew the whole frame (face mean change 10 levels), so a model call can't serve a persistent state.
- No recommendation yet: `layers/writeup/` holds only make_sheet.py and temp images; `layers/audit/DRIFT_AUDIT.md:216` says the recommendation is another stage.

**Name clash to avoid**: HANDS §5 "His look: the Closet" (898-1010) is his **UI theme** (palette, type, room, stickers). It stores `data/look/versions.jsonl` + `current.json` (§5.4 966-981, §12.3 1762) and has a "His look" switch plus owner Undo / Go back / Reset / Hold (§5.4). A body look state (outfit layers, nails, hair) needs a different name and folder. The design also has to decide whether owner Undo/Hold applies to his body. AY says changes come only through his own actions; the owner's stop and switches still always work.

---

## 5. Time: clocks, day counters, persistence

**Clocks**:
- `clock()` = the phone's clock and zone (`LIVE/js/life.js:19-27`).
- `texasClock()`, America/Chicago (`life.js:30-46`): his hours and energy (`energyFor`, `life.js:64`).
- `currentStateText` (`LIVE/js/self.js:340-356`) tells him weekday, date, day part, Texas time, energy, and the count of his memory-log entries. It has **no age or days-alive line**.

**There is no "days alive" counter.** Timestamps that could anchor day 0:
- `self.identity.recordedAt` / `history[].at` (ISO, set on Accept, `serve.py:486-489`): survives both forgets (`serve.py:1180` keeps identity, setup, setAside); a newer doc appends to `history`, so `history[0].at` is the first Accept. Best candidate.
- `self.setup.at` (`serve.py:245`, set at setup `serve.py:1028`): survives both forgets.
- `self.firstWords.at` (`mind.js:1242`): his first words ever. Cleared by forget 'all' (default_self).
- `memory.created` (`store.js:8`), `stats.firstMet` (`mind.js:376`), `rhythms.since`: all reset by forget 'person'.

**Persistence**:
- Everything is plain JSON under `LIVE/data/`, written by serve.py (README.md:169-175), so it survives page reloads, server restarts and phone reboots as long as `data/` is kept.
- Life state (needs, sleep, rest) is saved inside memory.json (`store.js:9`; `main.js:241-242`). Catch-up after a gap is capped at 8 h (`life.js:135-139`). Forget 'person' wipes it with the rest of memory.json (`serve.py:1162`, `fresh_memory()`).
- Nothing runs while the page or serve.py is down. serve.py does not start itself after a reboot: README.md:118-126 says to run `termux-wake-lock && python serve.py` by hand; there's no Termux:Boot hook.
- So real-time hair growth must be computed from wall-clock timestamps (now minus the dye or cut date), not from accumulated ticks. It also needs a guard against the phone clock moving backwards (keep the max seen).
- Papers export/restore carries self.json and memory.json whole (`serve.py:1061-1067`), so a look/hair/goal key in self.json moves with him to a new phone.
- Budget day key: `self.budget.day` (`serve.py:247`).

---

## Open design questions this map raises (for the design stage)
1. Where the facts of his making live. Options: the FIRST_LINE first-wake bracket only; a permanent RUNTIME line ("You were made on this phone, by its owner, on DATE"); or a doc line. The doc's "no story for how you got from there to here" (ID.new 176, 320) has to be reconciled.
2. Stop seeding owner facts on upgrade (`serve.py:773-800`, `580-585`; README.md:205-210, 221-222; 4 tests). Keep them in the set-aside folder only?
3. How to tell people apart with no face or voice ID: the paired owner page (HANDS §1.6) vs a self-introduced name vs an account handle. What happens when someone else picks up the phone.
4. Owner Hold/Undo on his *body* look (HANDS §5.4 has them for the UI look): AY says his actions only.
5. Does forget 'all' reset his hair clock and outfit? He's the same man, so the anchor is probably `identity.recordedAt` or `setup.at`, which survive.
6. Strip: no body art exists under any garment (measured above), and canon has no underwear. Lowest drawable layer today = the full canon outfit; every lower layer is new art (needs the adult gate for anything below underwear, AT/AV).
