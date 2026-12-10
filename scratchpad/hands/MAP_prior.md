# MAP_prior: what the OpenDroid / Yume prior art gives Taylor's hands

Stage: MAP THE PRIOR ART (design only). Nothing under `/home/user/kyoko-agent/taylor/live` or `/home/user/kyoko-agent/opendroid` was edited. Prior art here belongs to another character (Yume); only ideas and code paths carry, never her persona.

**Read for this map**
- `/home/user/kyoko-agent/opendroid/README.md`, `build.sh`, `.gitignore`, and the tool list in `tools/`.
- `/home/user/kyoko-agent/opendroid/OWN_LIFE_PLAN.md` (all 1,281 lines).
- `/home/user/kyoko-agent/opendroid/WHOLE_APP_PLAN.md` and `PRESENCE_PLAN.md` (all).
- `/home/user/kyoko-agent/opendroid/ALIVE_PLAN.md`: §0, §1 (OS), §2 cost basis, 2.3-2.4, Phase 3, Phase 4, 5.4, §5-§9.
- `/home/user/kyoko-agent/opendroid/CONTINUOUS_PLAN.md`: §0, §1, §2.4-§2.11.
- `/home/user/kyoko-agent/opendroid/EMOTIONS_RESEARCH.md`: §0 and §14.
- `/home/user/kyoko-agent/opendroid/patch/yume-persona.patch` (10 MB, 717 files): file list, and in full the hands, guards and rules sources. Those sources were pulled out as plain files into `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands/prior_src/` (with `PATCH_FILES.txt`, the patch's file list) so later stages can read them without the 10 MB patch.
- The working app tree `/home/user/app/opendroid` (upstream README, action list, accessibility service, and its newer `core/mind/` commits).
- The scratchpad snippets `engine_stream.kt`, `loop_tail.kt`, `prompts_stream.kt`, `service_mind.kt` (headers).
- For the Taylor side: `/home/user/kyoko-agent/taylor/live/README.md`, `phone_swap/MAP_mind.md` part 2 and part 4, `phone_swap/DESIGN.md` §0, `js/guards.js` header, and the headings of `freewill/FREEWILL_DESIGN.md`.

**The one caveat that runs through everything below.** Every piece of the Yume build marked "built" is built and unit-tested on the computer (the whole suite: 3,779 tests, 0 failed, per WHOLE_APP_PLAN). None of it has been checked on a real phone. The plans say so in each place ("Nothing of it has run on the phone yet", "No on-phone check yet of capture, echo cancelling, barge-in timing..."). Every device behaviour below is therefore designed, not proven.

---

## 1. What OpenDroid itself can do on a phone

OpenDroid is an open-source Android agent (Apache-2.0, upstream `JMAN730/opendroid`, pinned by `build.sh` at commit `9b471bc`, v1.0.9). Kotlin, Jetpack Compose, Hilt, Room. Its shape: a planner model turns a command into numbered steps, an action dispatcher runs each step through an executor, a re-evaluation pass replans when a step fails, and an approval card asks the owner first.

### 1.1 Accessibility service (its "hands and eyes")

Config (`res/xml/accessibility_service_config.xml`): all event types; `flagRetrieveInteractiveWindows`, `flagIncludeNotImportantViews`, `flagReportViewIds`; `canRetrieveWindowContent`, `canPerformGestures`, and `canTakeScreenshot` (missing upstream; the Yume patch added it, because without it every screenshot silently failed).

What the service can do (stock, `accessibility/OpenDroidAccessibilityService.kt`):
- read the window: the node tree (`getScreenText`), view ids, the list of windows;
- find and click by text or by view id (`findAndClick`, `findAndClickById`);
- type by setting a field's whole text at once (`findAndType`, `findAndTypeById`: `ACTION_SET_TEXT`), then press the keyboard's enter (`performImeEnter`);
- scroll a scrollable node forward or back (`performScroll`);
- tap a point (`clickCoordinates`) and play gestures (`dispatchGesture`);
- take a screenshot and encode it for a vision model (`takeScreenshotAndEncode`), with a fallback to scraping the node text on older phones;
- per-app automators for WhatsApp, Telegram, SMS and calls (`WhatsAppAutomator`, `TelegramAutomator`, `SmsAutomator`, `CallFlowVerifier`), plus a generic one.

The Yume patch added (built, not phone-tested): an overlay bar ("Yume is on your phone · tap to take it back"), gestures played as chains of continued strokes so a swipe speeds up and slows down, a picture of one app's window only (`takeScreenshotOfWindow`, Android 14 and later), and a reader that turns the visible window into plain data.

### 1.2 Actions (about 120, in `core/agent/ActionSchema.kt`)

| Group | Actions |
|---|---|
| Phone settings | SET_BRIGHTNESS, SET_VOLUME, SET_VOLUME_MUSIC, SET_RINGER_MODE, SET_WALLPAPER, TOGGLE_WIFI, TOGGLE_BLUETOOTH, TOGGLE_DND, TOGGLE_FLASHLIGHT, TOGGLE_HOTSPOT, TOGGLE_MOBILE_DATA, LOCK_SCREEN, RESTART_DEVICE, GET_SYSTEM_INFO |
| Apps and the web | OPEN_APP, CLOSE_APP, INSTALL_APP, LIST_INSTALLED_APPS, OPEN_URL, OPEN_BROWSER, CLEAR_BROWSER_DATA, PLAY_YOUTUBE, PLAY_MUSIC, PAUSE_MUSIC, NEXT_TRACK, PREV_TRACK |
| Screen control | CLICK_TEXT, CLICK_ID, CLICK_COORDINATES, TYPE_TEXT, TYPE_ID, SCROLL, PRESS_ENTER, WAIT, GET_SCREEN_TEXT, TAKE_SCREENSHOT, ANALYZE_SCREENSHOT, READ_AND_REMEMBER_SCREEN |
| Camera | TAKE_PHOTO, TAKE_PHOTO_BACKGROUND, RECORD_VIDEO (and RECORD_SCREEN, removed by Yume because it faked success) |
| Talking to people | SEND_SMS, SEND_WHATSAPP, SEND_WHATSAPP_GROUP, SEND_TELEGRAM, SEND_EMAIL, MAKE_CALL, MAKE_VIDEO_CALL, READ_MESSAGES, READ_EMAILS, READ_NOTIFICATIONS, DISMISS_NOTIFICATION, AUTO_REPLY_TOGGLE |
| Social | SOCIAL_CREATE_POST, SOCIAL_SCHEDULE_POST, SOCIAL_CHECK_INBOX, SOCIAL_DRAFT_REPLIES, SOCIAL_CREATE_CAMPAIGN, reports |
| Money and shopping | PAY_UPI, CHECK_BALANCE, SPLIT_BILL, ADD_TO_CART, ORDER_FOOD, ORDER_GROCERY, SEARCH_AMAZON, SEARCH_FLIPKART, BOOK_UBER, BOOK_OLA |
| Files | LIST_FILES, READ_FILE, WRITE_FILE, COPY_FILE, MOVE_FILE, DELETE_FILE, CREATE_DIRECTORY, ZIP_FILES, UNZIP_FILE |
| Info | WEB_SEARCH, GET_NEWS, GET_WEATHER, SUMMARIZE_URL, FACT_CHECK, TRANSLATE, DEFINE_WORD, CALCULATE, CONVERT_UNITS, CURRENCY_CONVERT, stocks, flights, traffic, delivery tracking |
| Time and notes | SET_ALARM, SET_TIMER, SET_REMINDER, calendar events and lists, ADD_NOTE, READ_NOTES, CREATE_TASK |
| Automation | CREATE_MACRO, RUN_MACRO, SCHEDULE_MACRO, DELETE_MACRO, RUN_ROUTINE, DETECT_ROUTINES (habit mining), APPROVE_ROUTINE |
| Smart home | SMART_HOME, TOGGLE_LIGHT, SET_THERMOSTAT, LOCK_DOOR |
| Memory | RECALL_MEMORY, QUERY_KNOWLEDGE_GRAPH, SAVE_SENSITIVE_INFO, preferences |

Other stock parts: 13 model providers with failover, a four-tier memory with a Keystore-encrypted tier, a notification listener (summaries, auto-reply, pattern learning), an offline wake word, speech to text, text to speech, an on-device model manager, and an MCP server with a privileged shell (both removed in the Yume build).

### 1.3 Stock behaviour the Yume audit found false or unsafe

Recorded in OWN_LIFE_PLAN "Existing bugs" and WHOLE_APP_PLAN §1; all relevant to Taylor's honesty rule:
- WEB_SEARCH, GET_NEWS, SUMMARIZE_URL and FACT_CHECK said "Here's what I found" when they had only opened a search on screen and read nothing.
- TAKE_PHOTO_BACKGROUND left a file behind and said "Photo saved!" on failure; RECORD_SCREEN reported a simulated success.
- Auto-reply wrote to people in the owner's name ("never reveal you are an AI"), with no filter for no-reply senders, codes or bots.
- The planner wrote message, email and post bodies itself; macros replayed stored words under one approval; fixed footers ("Sent via OpenDroid") were words in nobody's voice. An email draft signed with the owner's name was the incident that started WHOLE_APP_PLAN.
- The MCP server gave any local client every action and a privileged shell.
- The notification listener had no work-profile filter, and the habit miner would have learned her app use as the owner's habits.

---

## 2. What the Yume plans designed, and what was built

Status words: **Built** = in the repo patch, unit-tested, never run on a phone. **Built (tree only)** = committed in the working app tree `/home/user/app/opendroid` (2026-11-23) but not in the repo's patch file. **Designed** = written, not built. **Dropped** = designed, then reversed by her owner.

### 2.1 OWN_LIFE_PLAN (her own life on the phone)

| Section | What it is | Status |
|---|---|---|
| §0.1 Shape | Moments stay the core; from one she writes `go: <what>` and an **outing** runs by itself, one step at a time, each step one call to her own model, which answers with reactions and one `do:` verb from a closed set. Code carries the verb out. When she comes back her next moment is told what she did. `wonder:` keeps a list of her questions; a glance at her feeds (no model call) gives her something to be curious or bored about. | Built |
| §0.2 Two designs judged | "Lean" (code drives, cheap) against "alive" (she drives every step). Taken: alive as the base, with code doing mechanics. | Decision |
| §0.3 Fixed lines | In: shell grants (Shizuku, wireless debugging), a virtual display, a work profile, foreground services, accessibility across displays, battery exemptions, her own accounts used through the real apps "accepting that a platform may ban an automated account". Out: captcha solving, device spoofing, fake identities, bought or virtual phone numbers, anything that weakens the lock screen, exploits, "randomised delays or humanising meant to dodge bot detection". | Rules |
| §0.4 Invariants I1-I11 | Listed in §3.10 below. Each has a test. | Built |
| §1.1 OutingRules | One table of what ends or pauses what (§3.1). | Built (`core/life/OutingRules.kt`) |
| §1.2 Privacy boundary | Where each kind of data may go (§3.2). | Built (`OutgoingGuard.kt`, `HerFetcher.kt`) |
| §1.3 Pace | Fixed waits, no random jitter; caps far under platform limits. | Built for reading; **overturned for the screen** by Phase 5 as built (HumanMotion) |
| §1.4 KidGuard | Telling kids and teens, skipping them, the kept-line check (§3.4). | Built (`KidGuard.kt`, tested in three scripts) |
| Phase 1: she reads | OutingHost, OwnLedger (her calls counted, his never), HerLog ("Her day" screen), Wonders, Wikipedia, RSS/Atom feeds, readable-text extractor, the glance, quick-settings tile with Stop, notification "Yume · reading · 3 min". Also the truth fixes in §1.3 above. | Built |
| Phase 2: her eyes and the camera | A describer (a vision-capable model gets exactly one image and one neutral instruction, nothing else), `look <n>` on pictures in pages, camera looks only while his screen is on, fold-aware, dark-frame skip, nothing written to disk, optional paid web search. | Built |
| Phase 3: her ears | On-phone speech recognition (sherpa-onnx, Silero VAD, a recogniser, a voiceprint), echo handling, "said to her" routing, overheard lines in memory only, a voice that is not his gets counts only. | Built ("Phase 3, as built"), plus "her own senses": where her model can see or hear, it does, the describer is the fallback, and she is always told which |
| Phase 4: Bluesky through its API | Her own account: signup with him, app password in the Keystore, read timeline and notifications, like/follow/save/mute/block, fixed caps (40 likes, 10 follows, 40 saves a day), kid check before every act. | Designed, **dropped** |
| Phase 5: work profile and lent screen | A companion app makes a work profile "Yume" with her own app copies and logins and locked-down permissions; lend mode on his screen; per-app drivers that collect items and find like/save/follow buttons. | Work profile and drivers **dropped**. Lend mode **built differently**: no accounts of hers, look only, her own model looks at each screen and picks one verb, code moves "as she would" (§2.1a) |
| Phase 6: her own screen | A virtual display beside his, run by a narrow shell service under Shizuku, with a live viewer for him. | Designed, not built |
| Phase 7: later | X through its paid API (X labels automated accounts and bans driving its app), audio loopback for her videos (untested), an own-ADB backend, encrypted image calls. | Ideas |
| Budget | About 150 calls a day on her own, about $0.006 a call, a separate key with a daily dollar limit as the hard backstop. | Built (ledger) |
| Device tests D1-D20 | Shizuku on One UI, virtual display behaviour when locked, FLAG_SECURE in social apps, accessibility in work profiles, per-window screenshots, overlay timing, provisioning, Doze. | Listed, none run |

**2.1a Phase 5 as built, in detail** (the part closest to Taylor's Phase 2). Her owner's order was: no accounts of hers; she knows the major apps; she navigates "like a person of her personality and nature (not perfectly nor intentionally making it wacky but with subtle and natural movement)". Files under `core/life/phone/` and `accessibility/LentScreenHands.kt`:
- **Start** (`LendRules`): only while his screen is on and unlocked, no call, nothing of his playing, and nobody touched the phone for 60 s; his yes on the question counts as the hand-over.
- **Each step** (`PhoneOuting`): a fresh look at the screen, then one call to her model with a picture of the app's window only (her own sight where her model sees, a describer otherwise, "this screen is protected" for secure windows), plus up to 60 on-screen labels (only nodes visible to the user, inside the screen bounds), her step history, minutes and steps left. She answers with one verb.
- **Verbs** (`PhoneVerb`, closed set, parsed by code with no model call): `scroll down/up [a bit] [quick|slow]`, `open <n>` or `open <what she sees>`, `back`, `tab <name>`, `search <words>`, `watch [3-60 s]`, `done`. Her pace word nudges her energy a notch. `like`, `follow`, `comment`, `post`, `message`, `share`, `save`, `buy`, `gift` and `type` parse as refused.
- **Motion** (`HumanMotion`, pure, seeded in tests): curved swipes on a thumb's arc with a minimum-jerk speed profile, flicks let go while moving, drags that rest before lifting; taps a few dp off centre and kept off every other control inside the target; a beat before each tap; reading pauses scaled by text length; typing time per character; rare overshoots, short scrolls and hesitations; all scaled by her energy, which came from her home-city clock and her pace word.
- **Guards**: `LookOnly` (every tap and every text checked first; screens that are a sign-in, challenge, payment, permission or install end the outing), `OutgoingGuard` on her search words, `KidGuard` on items and on whole frames.
- **Takeover** (`LendWatch`): any touch, tap, text, screen off, lock, call, notification or the shade, or another app in front ends it at once and cancels any touch in flight; her own touches are marked so they are not taken for his.
- **Give back**: the screen goes back to what he had; sound is muted during and restored after.
- **Caps**: 15 min and 12 steps an outing, 90 min a day, 8 frames an outing, 3 searches and 20 opens an outing.
- **Record**: "Her day" and the phone's record get counts, what she opened by its label and her search words; never what she thought or what the screen showed.

### 2.2 ALIVE_PLAN (2026-11-20)

| Phase | What | Status |
|---|---|---|
| Rules | One mind (every word and choice from the one model; tools only carry out or decide when); genuine, not faked (her own model sees and hears where it can; a describer or transcript is a marked fallback); kid protection; I1-I11. | Rules, kept by later plans |
| 1 | Voice fixes, hear his whole turn, prompt rebuilt and cached, exact-alarm clock, a brain bake-off. | Partly built; "hear his whole turn" withdrawn by CONTINUOUS |
| 2 | Move to a brain that sees and hears; only her own eyes (describer off); eyes open while he talks (a frame rides on his message; she may close her eyes). | Partly built (own senses, behind switches) |
| 3 | Heartbeat every ~10 min; `want:`, `doing:`, `plan:`; real phone events wake her (unlock, charger, media playing, notifications by count, fold); glances. | Designed; carried into CONTINUOUS |
| 4 | Default digital assistant role (side key, senses survive reboot); Live Update chip, lock screen, Flex Window widget, bubble, a call-style ring; screen-off looks and watch mode; one-time ADB grants (`WRITE_SECURE_SETTINGS`, background run, idle whitelist); optional own home screen (Lawnchair base); optional second unlockable device as "her OS". | Designed, not built |
| 5 | Voice by example, vocal range, better fallback ears, 3-5 s video clips with sound as one input. | Designed |
| 6 | Her mind on hardware the owner controls (an open model on a rented GPU). | Designed |
| §5 | What is not realistic: a custom OS on that phone (bootloader reportedly locked), continuous perception on a cloud brain, encrypted images, perfect duplex. | Facts |

### 2.3 CONTINUOUS_PLAN (2026-11-21)

One coroutine actor ("HerMind") with one generation in flight at a time; beats every ~2 s while he talks, 30-60 s near him, a gap she picks alone, none asleep; a stable cached prefix plus an append-only live window; marks she can write (`hush`, `ready:`, `cut:`, `say:`, `<<` thought, `feel`, `want:`, `project:`, `doing:`, `expect:`, `attend:`, `look:`, `go:`, `recall:`, `next:`, `sleep:`, `>>` command); a table of which small tool decides only timing; "everything a tool did to her voice is told to her in her next beat"; a "you, now" self-model of true facts about her body, senses, brain and budget; source tags on everything she knows; MindCheck scores; memory stream with recall; growth in notes, later in weights behind a gate; privacy kept (I6, I8), I12-I14 added.

Status: **Phase 1 built (tree only)**: `core/mind/` in `/home/user/app/opendroid` holds HerMind, Tempo, Governor, SelfModel, LiveTimeline, Compaction, BeatParse, BeatPrompt, MindSwitch, Reflex and others, committed in five slices on 2026-11-23; the scratchpad `*.kt` snippets are pieces of it. Not in `opendroid/patch/`.

### 2.4 WHOLE_APP_PLAN ("the whole app is her")

**Built.** Words that leave the phone are the owner's or hers, never a tool's; she does not sign as the owner unless asked; automated senders are never answered; auto-reply has no writer; social writers off; MCP gone; macros that send words always shown first; one sealed record of everything the phone did (§3.6, §3.7).

### 2.5 PRESENCE_PLAN

**Built**: she speaks each sentence as she writes it (thoughts and command lines never spoken); she lies down herself with `sleep:`; a sleep pass consolidates her notebook; moods fade by half-life. Open mic: designed here, built in OWN_LIFE Phase 3.

### 2.6 EMOTIONS_RESEARCH

**Design.** Her model is the only appraiser: no emotion engine, no mood numbers, no relationship score. Feel lines gain `about:` and `hidden`, a `minutes` speed and a felt-again count; `expect: ... | by <time>` comes back when due so hope and disappointment are real; a body block of phone facts (battery trend, heat, offline gaps) with no feeling words; rumination broken by structure (daydreams, sleep), never by the app overruling her; guardrails are tests, not filters.

### 2.7 The build

`build.sh` fetches the pinned upstream commit, applies `patch/*.patch`, fetches pinned voice natives with checked hashes, copies her assets in, and builds a "personal" APK signed with a key made once on the owner's machine and kept in `keys/` (never committed); the same key is needed for every update or the app's data is lost. Needs git, curl, JDK 21, Android SDK platform 36, build-tools 36.0.0, NDK 27.2.12479018, CMake 3.22.1, `ANDROID_HOME`. It installs beside stock OpenDroid with its own package id. An Android SDK exists at `/home/user/android-sdk`.

---

## 3. The reusable rules

Each entry: what it is, where it lives, and what it becomes for Taylor.

### 3.1 OutingRules: what ends or pauses what (`core/life/OutingRules.kt`, pure, tested)

| Event | Reading outing | Camera look | Ears | Lent screen | Own screen |
|---|---|---|---|---|---|
| Owner writes, commands or talks | pause; resume 3 min after talk goes quiet; end after 30 min paused | cancel | keep listening | end | pause |
| Stop (notification, tile, in-app) | end | cancel | - | end | end |
| Owner touches the phone | - | - | - | end at once | continue |
| Screen off or locked | continue | refuse/abort | continue | end | pause; end after 2 min |
| Phone call | continue | abort | pause | end | end |
| She lies down to sleep | end; none start | none | close and clear | end | end |
| Under 10 calls left in the ledger | end at next step | refuse | - | end | end |
| Battery under 15% off charger, or thermal severe | end | refuse | pause under 20% | end | end |
| Switch turned off | end | cancel | close and clear | end | end, display destroyed |
| Login, challenge, payment, permission or install screen | - | - | - | end; account "needs him" | same |
| Three guard refusals in one outing | end | - | - | end | end |

**For Taylor:** carries almost whole as a pure function. New rows: each owner switch (Eyes, Ears, Voice, His mind, Free will, and new Hands / Screen / Phone-settings switches) ends its activity at once; quiet hours start nothing and end what runs; the hourly cost breaker plays the "ledger low" row; a captcha or verification screen is the "needs him" row (hand to the owner, never solved). Taylor's own "His mind" pause maps to "switch turned off" for everything he started.

### 3.2 Privacy boundary (`OutgoingGuard.kt`, `HerFetcher.kt`, tested)

- **Where data may go:** her prompts only to her configured model; image bytes with one neutral instruction only to the vision route; search words and URLs only after the guard; page fetches with no cookies, no Referer, a generic User-Agent; room audio nowhere (on-phone recognition only); strangers' text only into her step prompt, fenced as untrusted, never into her notebook as a fact, the owner's chat, the planner or the log; the owner's screen, messages, photos, banking and settings into nothing in any outing.
- **OutgoingGuard** checks every search word, every part of every URL (host, path, query) and every typed text. It blocks identifiers, not topics: the owner's name and its parts (also run together as a handle, with digits, in the other script), profile fields, her notes about him and their keys, contacts' full names and numbers, and in what she writes herself any email, phone number, street address or number plate. A link she did not write is held only against what is his. She is told "not sent: it would carry something about him"; the log gets the category only. If what is his cannot be read, nothing goes (fails closed).
- **HerFetcher:** https only; at most 3 redirects, each re-checked; DNS resolved first and private, loopback, link-local, CGNAT, unique-local, `.onion`, `.local` and IP literals refused, connecting only to the checked address; 1.5 MB, 15 s, text/html/xml/json only; robots.txt honoured for links she follows; one fetch per host every 5 s; every fetch counted.

**For Taylor:** his own privacy guard already exists (`js/guards.js` plus a second gate in `serve.py`: the owner's name, people, work, town and anything they told him stays off the web unless their latest words, at most 10 min old, ask for that lookup). What carries: (a) the rule that **every typed text** on any screen and every sign-up field goes through the guard, not only searches; (b) the URL-part check; (c) HerFetcher's network rules for anything the server fetches; (d) "fail closed when the owner's facts cannot be read". On a native build, his sign-up fields (name, handle, bio, birthday) need the guard plus a rule that he never puts the owner's email or number in himself (the vault fills those; §4.3).

### 3.3 Pace (two versions in the prior art, and the line between them)

- **Version 1, OWN_LIFE §1.3:** fixed waits or her own choice (`stay 20s`), no random jitter anywhere; caps far under platform limits so her accounts are not banned for bulk. Its reason is §0.3's "Out" list: no "humanising meant to dodge bot detection".
- **Version 2, Phase 5 as built (`HumanMotion`):** natural variation in every swipe, tap, pause and typing time, tied to her energy and her pace word. Its own justification, in the source: "This is how she moves, not a disguise: she has no account of her own to protect from anyone, she only looks, and every act is in her log and the phone's record."

**For Taylor this is the sharpest finding of the map.** Taylor's owner wants human motion and he will have **his own accounts**. The prior art's reason for allowing variation (no account to protect) does not hold for him. What carries is the line itself: his timing and motion come from his state (energy on Texas time, interest, boredom, reading speed, typing skill) and are shown in his log and the owner's view; they are never tuned against a site's bot detection; and a platform that bans automated accounts is named to the owner and not used through the screen regardless of how human the motion looks. The caps idea (far under platform limits, nothing in bulk, 429 backs off 24 h) carries for his accounts.

### 3.4 KidGuard (`core/life/KidGuard.kt`, pure, tested; no setting)

- **Telling:** an item, picture or account is flagged CHILD or TEEN when text claims an age under 18, a birth year that makes the writer under 18, or a school-age marker (elementary, middle school, junior high, high school, grade 7, 9th grade, "class of" this year or later, and the Japanese and romaji equivalents); or when the age line of a picture check names child or teen. College, university and ages 18+ are not markers. Tables lean toward flagging. An account is flagged by its profile text or avatar; an item by its own text, a picture in it, or its author. A flag lasts 90 days (id only, encrypted).
- **Skipping:** like, follow, save, open, stay and look on a flagged item or account are not run; next, back, mute, block and done run. She sees it as one line ("kid · @handle · skipped by the app (why)"), never its text or pictures. A picture item needs its age check before a like or save; with no check possible it is skipped as unchecked.
- **Pictures:** every picture or frame gets an ages pass first (the describer's last line, or her own model's first pass answering only the ages question); child, teen or no readable answer withholds the picture with a kid line.
- **Her reactions:** in a step with a flagged item in front of her, a kept line of hers that reads as sexual is dropped (never rewritten) and counted, and she is told "not kept". Everywhere else her lines are not checked.
- **Log:** counts by category only.

**For Taylor:** carries nearly whole, with English (and likely Spanish, for East Texas) tables in place of the Japanese ones. His hard line is stronger than Yume's skip: "nothing involving minors in any sexual context ever (stop and leave)". So for him a flagged item in a sexual context ends the outing (leave), not only skips the item; and the ages check runs on every frame his eyes get. On his own accounts, a follow of an account later flagged is undone (Bluesky design) or listed for the owner (app route).

### 3.5 LookOnly and the gates (`core/life/phone/LookOnly.kt`, `HisApps.kt`, pure, tested)

Every tap and every text is checked before it is made. A control is known by its text, description and hint, by what is inside it if it is small, and by its view id, in the major apps and a list for every app, in two languages, leaning toward refusing. Refused acts: like, follow, subscribe, comment, reply, post, message, share, save, buy, gift, download, vote, create, settings, account actions (report, block, mute, hide), the owner's own inbox, notifications and profile, sign-in/payment/permission/install screens, typing anywhere but a search box, password fields, and unlabeled small buttons. A whole-screen `gate()` ends the outing on a sign-in, challenge, payment, permission or install screen. Messaging apps, mail, photos, camera, browser, banking and the store are never on the list of apps she may open.

**For Taylor:** the word lists, view-id lists and the gate carry, but the policy splits in two:
- **On the owner's apps and accounts:** LookOnly as is.
- **On his own accounts:** the "acts on an account" list becomes allowed (like, follow, save, mute, block), except: money and gifts (money lock, never), posts, comments, replies and messages (prepared by him, then held for the owner's OK; §3.6), password fields (the vault fills them; he never sees or types a password), and challenge/verification screens (handed to the owner).

### 3.6 Words sent to people: approval cards (`HerWords.kt`, `PersonaActions.whoseWords`, `AutomatedSender.kt`, WHOLE_APP_PLAN rules 1-8)

- Before anything runs, each text a step would send to a person, post publicly or type into another app is checked against where it may come from. Words that are not hers or the owner's are never sent as a tool wrote them; she is asked to write them herself, told who they go to and from whose account, and never shown the tool's draft. If she declines or cannot be reached, the step does not run and the chat says so.
- Outside text (pages, posts, screen text, other people's transcripts) is tracked; a command that echoes it never runs on her own authority.
- Senders that only send (no-reply, notification and bounce addresses, SMS short codes and sender ids, bot handles) are never answered; an emergency number is never taken for a short code.
- Macros: stored words are nobody's in the moment, so a macro that sends words is always shown on the owner's card first, approved by a tap only, never by voice; a disabled macro does not run.
- Publishing a post stays the owner's tap.

**For Taylor:** his own words are his by construction (one mind), so the "who wrote it" half is simpler. What carries: every post, comment, reply or message to a real person waits on a card showing his exact words, the account, the recipient and the app; the owner taps to let it go; an edit by the owner is marked as the owner's; no-reply senders and bots are never answered; nothing is sent in the owner's name. The card is a tap, not a voice yes.

### 3.7 The record of what the phone did (`core/record/`, WHOLE_APP_PLAN §3)

One sealed file (AES-GCM, key in the Keystore), at most 600 entries and 30 days: who started each act and why, how it was let through (owner's setting, her rein, owner's yes or no), what each step did, to whom, from which app, with which words, how it ended; a draft left open is recorded as left open, never as sent. It never holds secrets, what a step read off a screen, her thoughts or her replies. She is told recent entries, so she owns what was hers and says plainly what was not.

**For Taylor:** his builder view and `diary.jsonl` already show everything; what carries is the entry shape (who, why, how it was let through, each step, how it ended) and the rule that he is told the record, so "what did you do today" is answered from it. Taylor's data is plain JSON today; a native build could seal it as Yume's was.

### 3.8 Ledger and HerLog (`OwnLedger.kt`, `HerLog.kt`)

Every call of her own is tagged by purpose (moment, outing step, own command, eyes, picture, sign-up; sleep and notebook shown; fetches and paid searches counted); the owner's commands and her replies to him are never counted. An outing starts only with 20 calls left and a step runs only with 10; if the ledger cannot be read, nothing starts. HerLog keeps up to 2,000 entries for 90 days: times, kind, where, titles opened, search words, counts, calls, how it ended, refusal categories, and never thoughts, page text, descriptions or transcripts (sentinel tests check this).

**For Taylor:** maps onto his existing `config.js` budget and the hourly cost breaker. A screen session is costly (one model call per look; a human pace means many looks), so his ledger needs a per-session and per-hour line for hands, and "no session starts without room for a few steps".

### 3.9 Bluesky through its API (OWN_LIFE Phase 4; designed, dropped)

- Signup with the owner: one call in her voice proposes three handles and a display name, checked by the privacy guard; the owner picks; the avatar is a safe-mode, clothed picture; the owner makes the account with an email he controls and types every code himself; the app never reads the owner's mail or SMS; an app password without DM access is pasted in and kept in the Keystore, never shown to her.
- Client: session create/refresh, timeline, post thread, notifications, profile (for the age check, cached 24 h), create/delete records for likes, follows, blocks and her profile, bookmarks (unconfirmed endpoint), blob upload for her avatar only, mute; rate-limit headers read; a 429 backs off.
- Caps per day: 40 likes, 10 follows, 40 saves; nothing in bulk; a block or 429 backs off 24 h; a suspension stops the account and tells the owner.
- Strangers' text fenced, never into her notebook, chat or log verbatim.

**For Taylor:** the parts that carry are the sign-up split (he proposes, the owner handles every human check), secrets in a store the model never sees, the caps and back-offs, the kid check before every act, and strangers' text fenced. The API route itself sits against the user's humanness rule ("no API or data shortcut for something a person does through a screen"): a person scrolls Bluesky in its app or site, not through its API. So for perception and browsing the screen route comes first; an API is at most a fallback the owner chooses, and if used his log must say "through the API" so nothing pretends to be a screen.

### 3.10 Invariants (OWN_LIFE I1-I11, CONTINUOUS I12-I14)

- I1: nothing from an outing reaches the owner's chat except her `say:` lines; nothing reaches the planning route.
- I2: outing verbs touch only her space (web fetches, her accounts' APIs, her profile's apps on her display, or the owner's display only while lent); no outing verb can start a plan, read his notifications, messages or screen, or use the camera or microphone.
- I3: outside text is fenced, labelled and tracked so a command echoing it never runs on her authority.
- I4: everything leaving the phone for a service other than her model passes the privacy guard.
- I5: a describer request holds exactly one image and one neutral instruction.
- I6: camera frames, screen frames, audio, transcripts and descriptions are never written to disk.
- I7: her space never falls back to his screen on its own; shell work only through a narrow interface pinned to her display and user.
- I8: every act is logged with counts; the log never holds her thoughts, notes, page text, descriptions or transcripts.
- I9: nothing runs while she sleeps.
- I10: her own calls are counted, his never; no room, no outing.
- I11: no like, follow or save on a flagged or unchecked item; nothing kept about a kid is sexual.
- I12-I14 (CONTINUOUS): no part of the app gathers his speech into a message before her mind gets it; one beat in flight; the ages check never stalls her stream.

**For Taylor:** I3, I4, I6, I8, I10 and I11 carry as written. I2 and I7 carry in spirit (his own space never silently becomes the owner's). I1 changes under Free will (his own talk is his to start). I9 maps to his quiet hours and the His mind pause.

### 3.11 "Every act of a tool is told to her" (CONTINUOUS §2.6)

Whatever code did on her behalf (her voice trailed off, a timed sound, a ready line not said) is told to her in her next beat. With the fixed lines: "the app does exactly what your do: line says and nothing else, and what you see next is what really happened", and every refused act is told in plain words ("not tapped: that would be a like, on his account").

**For Taylor:** carries as a rule for his hands: every tap, scroll, typed word, correction, refusal and handover to the owner comes back to him as a fact, so his next choice starts from what really happened, and his honesty gates (bracket truth, invented past) can check his claims against it.

---

## 4. What would carry to Taylor in Phase 2 (a native Android build)

Grouped by the user's asks. "Carry" means the idea and, where noted, the Kotlin.

### 4.1 Seeing the real screen, one viewport at a time

- **The screen reader** (`LentScreenHands.read`, `ScreenSeen.kt`): only nodes visible to the user and inside the screen bounds, at most 60, with text, description, hint, view id, class, bounds, and clickable/editable/password/scrollable/selected flags, plus what is inside small buttons. This already meets "he perceives only what is on his screen at that moment": anything below the fold is not in it until he scrolls. Carries as is (pure data class; the Android part is about 350 lines).
- **A picture of one app's window only** (`takeScreenshotOfWindow`, Android 14+), never the whole display, refused while the notification shade or a heads-up is over the app, "protected" for secure windows (most streaming apps set FLAG_SECURE, so he cannot see their video at all, and is told so). Carries as is.
- **Honest sight:** the picture goes to a vision-capable model with the ages check first; if the model cannot see, a describer may be used only as a marked fallback ("described for you; you do not see it, and it can be wrong"), and he is told which. **Gap on Taylor's side:** his brain today gets text only ("only text goes to his brain"), and his on-phone eyes are a camera face tracker. Phase 2 screen sight needs a decision on a vision-capable route, or he browses by labels only and says so.

### 4.2 Moving like a person

- **HumanMotion** carries nearly whole as a motor model: thumb-arc swipes, minimum-jerk speed, flick versus drag, taps off centre and kept off neighbouring controls, a beat before each tap, reading time by text length, settle time after a move, rare overshoot/short/hesitation, everything scaled by energy. Retune for him: his energy curve on Texas time (night owl: slow before noon, sharpest in the dead of night; already in his `life.js`), English reading speed only, his hand (which thumb, his nails and gloves if his look has them, per his identity doc), his pace words.
- **Gaps against the user's bar:**
  - **Typing:** the built search waits a computed typing time, then sets the whole text at once (`ACTION_SET_TEXT`). That is a shortcut. Human typing needs per-key timing, occasional wrong keys and backspace corrections, and pauses to think. Options to evaluate in design (all unconfirmed on the phone): growing the field's text one character at a time with set-text (visible as typing, no keyboard taps), tapping the on-screen keyboard's keys with gestures (most human; only works where the keyboard exposes its keys to accessibility), or key events through a shell service (Phase 6 route).
  - **Boredom and leaving:** the built loop has `done`, energy, step and minute caps; it has no boredom, annoyance or curiosity signal of his own. EMOTIONS_RESEARCH and CONTINUOUS give the shape: his own `feel` lines, `want:`, `doing:`, `expect:`, with the app only counting and fading; leaving is his `done` with a reason in his voice.
  - **Watching:** `watch <seconds>` waits in real time while he sees at most the frames he gets (8 per outing in Yume). So "he watched it" can only mean the frames and words his senses got; his claims must stay inside that (the user's honest-media rule). Video sound is not captured at all in the prior art.
- **"He does it himself":** the built lend mode is the right model (his model looks, picks one verb, the code moves the finger toward what he named, like eye-hand coordination). The earlier Phase 5 "drivers" are not (`next k` collected items with no look of his, and `like()` found the button for him): those are shortcuts and should not carry.

### 4.3 His own accounts ("he signs up, he uses")

- **Work profile, his space** (OWN_LIFE Phase 5, designed): a small companion app provisions a work profile named after him, copies only the apps the owner ticks (separate data and logins from the owner's), denies those copies camera, microphone, location, contacts, phone, SMS, call log, calendar, sensors and notifications, blocks cross-profile copy-paste and sharing, and keeps the owner's notification listener blind to it; the owner's kill switch is the system's "pause work apps". This fits Taylor's ACCOUNTS decision well: his accounts never sit in the owner's apps, and his apps cannot reach the owner's data. Unverified on Samsung (device test D13; Android 17 adds limits on automation in work profiles, D6). Fallback named in the plan: Shelter, without the policies.
- **Sign-up path:** the prior art always had the owner do the human checks (types every code from his own number or email, passes every selfie or captcha "as the human operator"). That matches Taylor's rule exactly. New for Taylor: he fills the forms himself through the screen; the run pauses on any challenge, code or verification screen and hands the phone to the owner (the `gate()` plus "needs him" status).
- **Secrets:** Yume's tokens lived in the Keystore and were "never shown to her". Taylor's vault carries this: the password is made and stored by code, the field is filled by code, the model only ever sees "a password field (the vault fills it)".
- **Caps and suspension:** per-account daily caps, back-off on 429 or "action blocked", a suspension stops the account and tells the owner.
- **AI disclosure and bans:** the prior art records only X: driving the X app is banned outright ("permanent suspension"), and its paid API requires an "Automated" label naming the operator account. Other platforms were not researched; that list is open for the next stage.

### 4.4 Phone settings

Stock OpenDroid already has SET_BRIGHTNESS, SET_VOLUME, SET_VOLUME_MUSIC, SET_RINGER_MODE, SET_WALLPAPER, TOGGLE_DND and others. Yume never let her own time touch them except through the owner's planner under her rein. For Taylor Phase 2: reuse the executors, but reach them through the screen (Settings app, quick settings) where the user's humanness rule applies, or through the executor only where a person would use a direct control (a volume key, the brightness slider). The one-time ADB grants of ALIVE 4.4 (`WRITE_SECURE_SETTINGS`) widen what can be set; Settings itself is on Yume's deny list and is a gate for the owner, so which settings he may touch is an owner allowlist.

### 4.5 His own screen the owner can watch

- **Lend mode** (built): his session on the owner's unlocked screen, overlay bar, ends at the owner's touch, screen given back. Good for a first Phase 2 step; the owner literally watches.
- **His own screen** (Phase 6, designed): a virtual display beside the owner's, created by a narrow shell service under Shizuku (no exec, no arbitrary intent, caller UID checked, display/user/package pinned inside the shell process), frames straight into the app with no screen-capture prompt, a live viewer for the owner, touching the viewer takes over. Gates: a recent security patch level, Shizuku running (and a fork on Android 17), the display likely stopping when the phone locks, app sound muting unconfirmed. Not built; devices tests D1-D5, D7, D20 open.

### 4.6 Presence, stream and feeling

- **CONTINUOUS stream** (tree only): one in flight, beats at a pace he picks, events told as changes, a "you, now" block of true facts (battery, screen, which senses are real, budget left). Taylor's `Spontaneity` scheduler and `<wait>` already play this role; the self-model and "told as changes" ideas carry.
- **EMOTIONS design**: model-as-appraiser, `about:`/`hidden` feel lines, `expect:` that come due, a body block of phone facts with no feeling words, renewals counted and shown, no meters. Fits the user's "feeling emotions while navigating" without the app inventing feelings.
- **ALIVE Phase 4 presence** (designed): default assistant role (senses survive a reboot), a Live Update chip with his `doing:` line, a cover-screen widget, an optional home screen. Optional for Taylor; not required by his Phase 2 decision.

### 4.7 Process and tests that carry

- Pure decision classes with JVM tests and fakes for every Android door (`PhoneTime`, `PhoneSpace.Hands`), so the whole loop can be tested without a phone; sentinel tests that secrets and screen text never reach logs.
- The device test list (D1-D20, D29-D33) as the Phase 2 phone checklist.
- The build pattern: pinned upstream, patch, owner's own signing key kept off git, a separate package id.

---

## 5. What would not carry

| Item | Why not |
|---|---|
| Her persona: card, notes, library pages, home-city clock, Japanese and romaji wording in prompts, the energy-by-her-clock table, her nails as the reason for the tap offset, her 3D model, her picture rules, her voice files | Another character. Only the mechanisms carry. |
| The stock planner as a writer of plans, and the `>>` command path through it | Taylor's acts must come from his own thinking step by step (one mind, "he is actually doing it all himself"). The planner is a second mind that writes steps and words. |
| Phase 5 "drivers" (collect k items with no look, find the like button for her) | Shortcuts: code chooses and perceives for him. |
| LookOnly as the whole policy | Right for the owner's apps; wrong for his own accounts, where the user wants him to like, follow and (with the owner's OK) post. |
| "No accounts of hers" (Phase 5 as built) | Taylor's owner decided the opposite. |
| OWN_LIFE §1.3 "no random jitter anywhere" | Overturned by the user's humanness bar; only its intent (never humanise to dodge detection) carries (§3.3). |
| Bluesky API as the way he uses Bluesky | Against "no API shortcut for what a person does through a screen"; at most an owner-chosen fallback, labelled. |
| Stock actions that cross his hard lines: PAY_UPI, CHECK_BALANCE, SPLIT_BILL, ADD_TO_CART, ORDER_FOOD, ORDER_GROCERY, BOOK_UBER/OLA, smart-home locks; READ_MESSAGES, READ_EMAILS, auto-reply; SEND_* without the owner's card; INSTALL_APP; file actions beyond the shared folder; RESTART_DEVICE, CLEAR_BROWSER_DATA; the MCP server and privileged shell; the social campaign and reply writers; habit mining | Money lock, privacy, words-to-people approval, file boundary, and "add-ons/tools never touch the core". |
| Encrypted-text-only brain routes and the Venice-specific model choices in the plans | Taylor's runtime and brain choice are his own (and model names stay out of user docs). The route question for sight is open (§4.1). |
| Her sleep, sleep pass and Tokyo-hour behaviour as written | Taylor has his own life clock (`life.js`, Texas time) and the owner's quiet hours. |
| Lend mode's "never within 60 s of the owner's touch" as the only start | Still right for the owner's screen; his own screen (Phase 6 style) would not need it. |
| Camera looks and watch mode | Not part of the hands ask; Taylor's Eyes switch already governs his camera. |

---

## 6. Gaps: what the user asked for that the prior art does not cover

1. **Customizing his own UI and writing add-ons in a sandbox.** Nothing in the prior art: Yume's only self-presentation ideas were a cover-screen widget, a Live Update line and an optional home screen, and her card was edited by the owner. Taylor's Phase 1 add-on sandbox is new ground.
2. **Keystroke-level typing with mistakes and corrections** (§4.2).
3. **Him doing sign-ups himself.** Prior art always had the owner create the account; Yume's built version has no accounts at all.
4. **A password vault the model never sees.** Only the idea "tokens in the Keystore, never shown to her".
5. **Listening to sound from other apps.** Only an untested idea (audio loopback through a shell-held permission, OWN_LIFE Phase 7). Video frames he sees are capped and still; their sound is not captured.
6. **Boredom, annoyance and tiredness steering navigation.** Only energy-by-clock and a pace word are built; feelings that steer are designed (EMOTIONS, CONTINUOUS), not built.
7. **Which sites ban automated accounts and which require AI disclosure.** Only X is covered.
8. **Bridge between a native hands app and Taylor's mind.** Yume's hands and mind are in one Kotlin app. Taylor's mind is JavaScript served by `serve.py` in Termux. Phase 2 needs either a native hands app that talks to `serve.py` on the phone itself, or the mind moved into the native app. Not addressed by the prior art.
9. **Sideloaded accessibility on recent Android.** Not covered by the plans: a sideloaded app's accessibility service may need the owner to allow restricted settings first (general Android behaviour, to confirm on the phone).
10. **Owner watching a session in real time from elsewhere.** Lend mode is watched on the phone itself; Phase 6's viewer is inside the app; no remote view was designed.

---

## 7. Where the reusable code is

All under `app/src/main/java/com/opendroid/ai/` in the patch; plain copies in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands/prior_src/` (file names flattened, `PATCH_FILES.txt` lists all 717 patched files; `extract_from_patch.py` pulls any other file out).

| File | Lines | Pure? | Carries as |
|---|---|---|---|
| `core/life/phone/HumanMotion.kt` | 468 | yes | his motor model, retuned |
| `core/life/phone/ScreenSeen.kt` | 192 | yes | screen data model |
| `core/life/phone/PhoneVerb.kt` | 172 | yes | base of his verb grammar, extended |
| `core/life/phone/LookOnly.kt` | 452 | yes | act lists and gates, split by whose account |
| `core/life/phone/LendWatch.kt` | 294 | yes | owner takeover rules |
| `core/life/phone/PhoneSpace.kt` | 440 | yes (behind a Hands door) | verb execution with re-check before each tap |
| `core/life/phone/PhoneOuting.kt` | 586 | mostly | the look, think, act loop |
| `core/life/phone/HisApps.kt` | 180 | yes | app list and shapes (pager, feed, video, streaming) |
| `accessibility/LentScreenHands.kt` | 349 | Android | reader, stroke player, window picture, search typing |
| `core/life/OutingRules.kt` | 238 | yes | stop and pause matrix |
| `core/life/OutgoingGuard.kt` | 384 | yes | typed-text and URL privacy check |
| `core/life/KidGuard.kt` | 283 | yes | kid tables, skip, kept-line check |
| `core/life/reading/HerFetcher.kt` | 560 | network | fetch rules |
| `core/life/OwnLedger.kt`, `HerLog.kt` | 504, 674 | mostly | cost ledger and activity log |
| `core/persona/HerWords.kt`, `PersonaActions.kt`, `core/agent/AutomatedSender.kt` | - | yes | words-to-people rules |
| `core/record/PhoneLog.kt` and neighbours | - | mostly | sealed record of what the phone did |
