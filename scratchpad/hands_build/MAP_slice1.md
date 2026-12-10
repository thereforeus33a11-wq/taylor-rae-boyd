# Slice 1 map: his hands on the newest code

- **Base tree** ("body2d" below): `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d/app`.
- **Compared against** ("live"): `/home/user/kyoko-agent/taylor/live`.
- **Design**: `.../scratchpad/hands/PHASE1_DESIGN.md` (rev 8 Dec, late) and `.../scratchpad/hands/PHASE2_OUTLINE.md`.

Every `file:line` below is in body2d unless it says live. Line numbers are as of 9 Dec, 09:30 UTC.

The body build was still editing body2d then: `serve.py` (+16 lines from about 1500 on) and `js/rig.js` changed at 09:25. Find each place by its function name; the numbers are a guide.

**Where things stand:** the hands are not built yet. This map is what the slice-1 build follows.

Slice 1 contains:
- the one hands interface;
- the motor;
- his phone card;
- the Closet;
- the workshop;
- phone settings;
- the owner's pairing;
- the Safety keys for these parts;
- his phone itches;
- RIGHT NOW;
- the 3 open Free-will items.

Slice 2 (others): the native Android browser, his eyes, watching and listening, accounts and the vault, approvals.

---

## 0. What changed since the design was written

### 0.1 The user's choices of 9 Dec

- **No Termux browser.** His browser waits for the native Android host (slice 2). None of the design's Chromium parts are built in slice 1:
  - `hands/cdp.py`;
  - `hands/browser.py` (launch, profile, screencast);
  - the layout-snapshot half of `hands/look.py`;
  - `hands/fence.py` (8768);
  - `hands/intercept.py`;
  - `hands/policy/managed.json`;
  - `hands/bin/*` stubs;
  - `hands/lists/`, `hands/gates.py`, `hands/sites.py`, `hands/approve.py`, `hands/vault.py`;
  - the S0 Chromium spike;
  - the 8767 fence relay;
  - the 3.11 change to `search:` and `read:`. They stay exactly as today, which is the design's own "Hands off" row of 3.11.
- **Eyes: a private picture model, in slice 2.** Slice 1 is words-only sight (the design's S5 says "words-only sight for now").
  - No picture of his screen goes anywhere.
  - No ages pass runs in slice 1 unless the lead builds one early for his paint (D2).

### 0.2 Builds that landed after the design or beside it

- **Safety switch (task #33): landed.**
  - `js/safety.js` SAFETY_ITEMS 12-22, with `exists` flags. `addons` is reserved, `exists: false`.
  - `serve.py` has:

    | Name | Line |
    |---|---|
    | SAFETY_ITEMS `('privacy','honesty','breaker')` | 443 |
    | SAFETY_RESERVED `('approval','money','moneyCap','addons','apps')` | 444 |
    | safety_master | 448 |
    | safety_on | 453 |
    | breaker_cap | 468 |
    | safety_off_items | 477 (generic over SAFETY_ITEMS) |
    | safety_loosens | 487 |

  - The design's "until it lands, `hands/safety.py` reads every item as ON" no longer applies. Hands code reads through these functions.
- **Free will (task #29): landed.**
  - `house.switches.will`.
  - `js/config.js` FREE_WILL 35-40 and budgetFor 42-49.
  - Spontaneity's boredom lift: `js/self.js` BORED_AT 65, weigh 1547.
- **The body build: body2d's own changes.**
  - One body at a time behind Presence: `js/bodies/api.js`, `js/bodies/body2d.js`, `js/bodies/presence.js`.
  - The layered rig with clothes and face pieces: `js/rig.js`, `rig/rig.json` "layers".
  - The clothes logic: `js/appearance.js`, `js/wardrobe.js`, `js/look.js` (class `Look`, his clothes).
  - The `dress` act.
  - POST `/api/appearance` (serve.py 3202-3203; functions 1494-1763).
  - The lip-stud fix.

  Where body2d differs from live:

  | File | What body2d adds |
  |---|---|
  | `serve.py` | FENCED 91-92 adds `/api/appearance`; the wardrobe and look functions 1494-1763; self.json `appearance` and `appearanceLog` (257-266); the rig translate_path; `--rig` (4565) |
  | `js/mind.js` | `dress` in ACTIONS 41-42; the `look` constructor param; `_canDress`, `_dress`, `_lookTick` (about 2063-2099) |
  | `js/self.js` | The dress line in rtFixed; ON YOU in runtimeBlock; claim key `LOOK` at 996; claimAllowed 1086 `case 'LOOK': return !!dressing` |
  | `js/main.js` | Presence boot 295-303; onAppearance 317; renderLook about 1362 |
  | `js/senses.js` | onAppearance 499-506 and 575 |
  | `js/body.js` | The `hands` beat 529; the worn clause in `_describe` 557+; setLook |
  | `index.html` | `#lookGroup` "What he's wearing" 175-180 |
  | New files | `js/md5.js` and `js/bodies/*` |

- **Where to build.** The design's file list names live. Slice 1 is built on body2d, or on live once the body update installs. Live lacks everything in the table above.

### 0.3 The slice-1 engine: a page host for his own pages

The design's 1.4 is one hands interface for both phases:
- `/api/screen/*` (look, act, state, close, frames, audio, wheel) for the loop;
- `/api/screen/host/*` for whatever runs the screen. In Phase 2 that is the native host, keyed by pairing.

With no Termux browser, slice 1 needs a host for his own pages that posts the same host shape. The proposal (D1):

**Where his pages run**
- His space pages are served by 8765 under `/space/`. The pages are: start, closet, workshop, phone, history, results.
- Each response carries this policy, plus Trusted Types:

  ```
  Content-Security-Policy: sandbox allow-scripts; default-src 'none'; script-src 'self'; style-src 'self';
    img-src 'self' data: blob:; font-src 'self'; connect-src 'none'; form-action 'none'; base-uri 'none'
  ```

- The CSP sandbox gives each page an opaque origin. `_local_only` (serve.py 3009-3019) already refuses Origin `null`, so no space page can call any `/api`.
- The pages show in an `<iframe sandbox="allow-scripts">` inside his phone card on the app page.

**The house script is the host**
- `space/space.js` runs in each space page. On `look` it:
  - settles (300 ms still, or 1.5 s);
  - computes one viewport's words and touchables (getBoundingClientRect; getComputedStyle for visibility and opacity);
  - hit-tests with elementFromPoint, so covered things don't count;
  - takes labels from visible text only.
- On `act` it plays the server's motor plan on its own controls and reports back.

**How the frame talks to the server**
- One MessageChannel port is handed to the frame at load. It has a fixed vocabulary: `look`, `act`, `result`, `state`, `error`. Anything else is dropped and counted.
- The app page (`js/screen.js`) relays:
  - plans from the server to the frame;
  - reports from the frame to `/api/screen/host/look` and `/api/screen/host/result`.
- These are the same routes and body shape the Phase-2 native host posts. Records, caps, switches and the meter stay on the server and do not change when Phase 2 arrives.

**His writes**
- His writes are: Closet apply; workshop run, save and put up; phone set.
- They are 8765 routes that the app page calls on his behalf after the frame reports his completed tap on Apply, Run or Set.
- They need the owner's pairing cookie (`SameSite=Strict`), so they ride only on the paired app page's own requests. No other app on the phone can call them.
- This replaces design 5.5's route: "8767, fence-relayed with a per-launch header, Origin 8767, session token".

**What the page host can't do**
- Synthetic events are untrusted (`isTrusted` false). Native controls ignore them:
  - no `<input type=range>` drag;
  - no native text insertion.
- So space pages use house-built sliders, fields and an editor that take the motor plan directly. Typing works the same way: the house script puts each letter in at the plan's time, slips and backspaces included.

**Alternative: the design's 8767**
- A second listener serving only `/space/` and refusing `/api`, with the same CSP and no fence.
- It adds a port and a token and gains nothing in slice 1.

**Device checks, in place of S0's browser checks**
- **COEP.** `Handler.end_headers` (serve.py 2958-2963) sends COOP and COEP `require-corp` on every 8765 response. So `/space/` and `/addon/` carry COEP too, which a cross-origin-isolated parent needs from its frames. Check that the sandboxed frames load.
- **Workers in opaque-origin frames.** `new Worker(url)` from an opaque origin fails the same-origin check. The workshop needs one of these, checked on the phone:
  - a `blob:` worker made inside the frame (`worker-src blob:`); or
  - QuickJS on the frame's main thread with its interrupt handler.
- **Brightness read-back.** Check whether `settings get system screen_brightness` can be read (section 1.11).

---

## 1. Part by part

Each part lists:
- **Add**: files to add, adjusted from design 2.1;
- **Change**: file:line in body2d, from design 2.2;
- **Body-build conflicts**;
- **No longer true**: what the design assumed.

### 1.1 One hands interface for both phases

**Add**
- `hands/__init__.py`: the routes table `serve.py` mounts. It sends 423 on every route whose switch is off.
- `hands/screen.py`. In slice 1 it takes the place of `browser.py` and `look.py`. It handles:
  - the session state;
  - `/api/screen/look|act|state|close` for the page's loop;
  - `/api/screen/host/look|result` for the host (the page host now, the native host in Phase 2);
  - take-in time computed from the reported words (3.2's numbers);
  - a `sight: 'words'` field;
  - `shot` ids, always null until slice 2.
- `hands/record.py`:
  - `data/hands/record.jsonl` (12.1);
  - the senses events (kind `screen_seen`, into `data/events.jsonl`);
  - session summaries.

**Change**
- `serve.py` do_GET 3025-3087 and do_POST 3129-3239: mount the `hands/` routes ahead of static.
- `serve.py` FENCED 91-92: add `/api/screen`, `/api/style`, `/api/addons`, `/api/phoneset`. The stale-build 409 at 3137-3146 then covers them.
- `serve.py` BUILD_ID 95 (`'alive2-b'`) and `js/config.js` BUILD_ID 62: bump both together.
- `serve.py` blocked_static 2929-2943:
  - It already blocks top-level `data/` and `persona/`, `.py`, `.jsonl` and dot-dirs.
  - Add the `hands/` source folder, so its json and data files are never served.
  - Add `vendor/quickjs` source maps.

**Body-build conflicts**
- `/api/appearance` (3202-3203) stays the clothes route.
- Nothing new may use `/api/look*` (section 2).

**No longer true**
- 1.4's "`browser.py` implements the host".
- `/api/screen/frames` (screencast) and `/api/screen/audio` have no source in slice 1. They answer 404 until slice 2.
- The wheel ("Take the wheel") is for outside pages, so it waits for slice 2. His own pages have nothing of the owner's to type.

### 1.2 The owner's pairing, and the owner page's walls

**Add `hands/pair.py`**
- At start, with no paired page or with `--pair`, a six-word code is printed in the Termux window only.
- The owner types it into Settings, His hands, **Pair this page**. The page gets a cookie:
  - `HttpOnly; SameSite=Strict; Path=/`;
  - 256 random bits;
  - lasts a year.
- Only its hash is kept, in `data/owner/pair.json` (0600).
- Five wrong codes and a new code is printed. `--unpair` forgets every pairing.
- `owner_ok(handler)` is the check.
- `data/owner/notify.token` is not needed in slice 1. Its buttons (Let it go) are approvals, which are slice 2. "Stop his screen" is toward safe, so it is open to all.

**Change**
- `serve.py` main() 4559 (argparse 4561-4565): add `--pair` and `--unpair`. Print the code before `serve_forever` (4618).
- `serve.py` set_house 661-690:
  - Replace the `confirm == 'safety'` path (ConfirmNeeded) with the pairing check.
  - The check applies to any patch where safety_loosens (487) is true, and to any hands switch turned on.
  - Toward safe stays open to all.
- `serve.py` do_POST `/api/house` 3204-3212: pass the cookie's owner flag into set_house.
- `serve.py` Wrist 2834-2885:
  - The shade buttons are curl strings with no cookie (`_act` 2845). For hands they may only send toward-safe patches. Add "Stop his screen": `switches.screen: 'off'`.
  - The eyes and ears toggles are not hands switches and stay as they are.
- `js/main.js`:
  - RESTRICT 64-65, valOf 69, patchOf/setVal/stricter/towardSafe 78-98, flip 514-522, setSafety 526+: away from safe now asks for pairing instead of `confirm:'safety'`.
  - Add **Pair this page** to the His hands group.
- **CSP for the app page** (design 1.6), added in `Handler.end_headers` 2958-2963 for `index.html`:
  - report-only first, then enforced;
  - `frame-src 'self'` (the space and add-on frames are `/space/` and `/addon/` on 8765), not `http://127.0.0.1:8766`;
  - the speech workers keep `'wasm-unsafe-eval'`.
- **innerHTML.** There are eight uses in `js/main.js`, not four: 827, 873, 1135, 1202, 1213, 1289 (the Safety sheet), 1378 (the `li(html)` helper) and 1407 (builder badges).
  - Rewrite all eight to build elements and set `textContent`.
  - Add a lint test over `js/` for innerHTML, outerHTML, insertAdjacentHTML, document.write, eval and `new Function`.
  - Live has the same eight.

**Body-build conflicts**
- The body build's clothes list in renderLook (about 1362) uses the `li(html)` helper at 1378, so it is one of the rewrites.
- `js/look.js`, `js/appearance.js` and `js/bodies/*` have no innerHTML.

**No longer true**
- "the four innerHTML uses".
- `frame-src http://127.0.0.1:8766`.
- "8767 answers only fence-relayed requests".
- The notification token in slice 1.

### 1.3 House switches and `house.hands`

**Slice-1 switches** (all `'on'|'off'`, default off):
- `hands`, `screen`, `style` (the design's `look`; see section 2), `addons`, `phone`.
- `accounts` is slice 2.

**Slice-1 `house.hands` keys**

| Key | Value |
|---|---|
| `sight` | always `'words'` |
| `caps` | |
| `spendPerHourCents`, `spendPerDayCents`, `balanceFloorCents` | |
| `addonsGoLive` | `'now'` or `'ask'` |
| `phoneAllowed` | `{wallpaper, lockScreen, brightness, volume}` |
| `putBackOnEnd` | false |
| `styleHeld` | false |
| `topTint` | `'on'` |
| `captionMin` | D5 |

Not in slice 1: `screenSound`, `openWeb`, `browserRisk`, `accountsOnTermux`, `nativeHost`, `sites`, `checksWhileBrowsing`.

**Change**
- `serve.py`:
  - default_house 429-434: add the switches and `hands`.
  - apply_house_patch 538-616:
    - the top-level whitelist at 545 gains `'hands'`;
    - the switches loop 572-579 gains `('hands','screen','style','addons','phone')` with `('on','off')`;
    - add a validator for `hands`.
  - house_changes 619: words for each change.
  - papers_restore house reset 1894-1915: every hands switch off. The hard-coded `house['safety'] = {'privacy':'on','honesty':'on','breaker':'on', ...}` at 1908 must become "every key in SAFETY_ITEMS on", so new keys are forced on too.
  - Wrist.args 2849+: " · on his phone" while a session runs.
- `js/main.js`:
  - DEFAULTS 40 and SW_EVENT 42-44;
  - applyLocal 465-512 and flip 514-522;
  - renderSwitches 1173: a "His hands" group after the Free will row;
  - renderHud 1043: an "on his phone" pill.
- `js/senses.js` HOUSE_WORDS 62 and houseDiff 466: the new switches and the new Safety keys, so he is told the change.
- `js/mind.js` HOUSE_LINES 79-88: a line for each new house event.
- `js/self.js` houseRulesText 345: the new switches listed as theirs.
- `index.html`:
  - the Hands row "none in this version" (153) becomes the His hands group;
  - setup's "Not in this version" (58).

**Body-build conflicts**
- The body build's `#lookGroup` "What he's wearing" (index.html 175-180) is in Settings. His hands must not reuse `look` for an id, a switch or a label.

**No longer true**
- `switches.look`: the name is taken by his clothes.
- `accounts` in slice 1.

### 1.4 The Safety keys for these parts

**Add `hands/safety.py`**
- It reads only through `serve.py` safety_master 448, safety_on 453 and breaker_cap 468.
- A missing item reads as ON.
- Hands switches read `=== 'on'`.

**Slice-1 keys** (from BJ's 11):

| Key | Item | What it does |
|---|---|---|
| `refusalStop` | Refusal stop | Three refused moves end the session for 10 minutes |
| `battery` | Battery and heat | Start only over 20% or charging; end under 15% off the charger or over 42 C |
| `phoneLimits` | Phone-setting limits | Music 0-70%, 2 wallpapers a day, 6 changes an hour |
| `captions` | Readable captions | Contrast 4.5:1 and the caption minimum on his style |
| `addons` | Add-on network (today reserved) | Exists in slice 1 only if `api.fetch` ships (D8). While it is ON, add-ons have no network, which is all slice 1 needs |

- `adult` ships only if wallpapers or stickers from pictures ship (D2).
- `homeNetwork` waits for the browser. `_fetch_page`'s `public_host` already refuses private addresses for add-on fetches.
- reach, accountCaps, appLinks, saferBrowsing and settingsLook stay out until slice 2.

**Change**
- `js/safety.js`, together:
  - SAFETY_ITEMS 12-22 and SAFETY_KEYS 23;
  - SAFETY_OFF and SAFETY_ON phrases 54-65;
  - safetyLine 108 and SAFETY_WORDS 127.
- `serve.py` SAFETY_ITEMS 443 and SAFETY_RESERVED 444. apply_house_patch's Safety validation (580-601) picks them up from the tuple.
- `js/main.js`:
  - SAFETY_NAMES 67, RESTRICT 64-65, valOf 69, towardSafe 78-98;
  - the Safety sheet 1287-1289, rewritten without innerHTML;
  - SAFETY_ROW_ID 1188.
- `js/self.js` runtimeBlock 414-431: the cache key `sk` (used at 424) covers privacy, honesty and breaker only. Add the new keys and the hands switches, so RIGHT NOW regenerates when they change.
- Wrist's "safety off / partly off" uses safety_off_items 477, which is already generic.
- `serve.py` battery() 2709-2727 returns only `level` and `charging`. Add `temperature` from `termux-battery-status` for the 42 C stop. The background push 2917-2922 can stay as it is.

**Body-build conflicts:** none. The body build added no Safety key.

**No longer true**
- "Until the Safety build lands, read every item as ON."
- `confirm:'safety'`: the pairing replaces it.
- An owner caption minimum: none exists.
  - `js/main.js` DEFAULTS 40 has no such setting.
  - `css/app.css` `#caption` 126-130 is a fixed 19px.
  - D5.

### 1.5 The server meter and caps

**Add `hands/meter.py`** (13.3):
- calls and spend per rolling hour;
- two lanes (his talk, his screen);
- the day ceiling;
- the balance floor.

**Change**
- `serve.py` _proxy 3253-3336:
  - Add the meter hook, with the lane from a header the page sets on screen turns.
  - Refuse any image part on screen-lane calls in slice 1. The shot-id whitelist is slice 2.
  - Today breaker_cap is used only in the diary path, so there is no meter to hook into: this is new code.
- `js/config.js` BUDGET 26-30: add `screenLooksPerHour: 40`, `screenLooksPerDay: 240`, `sessionLooks: 40`, `sessionMinutes: 15`, `makePerHour: 10`. budgetFor 42-49 multiplies them; with Free will, the session caps are 60 looks or 25 minutes.
- `js/self.js` BUCKET 1422 and Budget 1424-1489: new buckets `screen` and `make`. The ages-pass bucket arrives in slice 2 as `ages`, not `look`.

**Body-build conflicts:** a Budget bucket named `look` would read as clothes.

### 1.6 The motor (human timing)

**Add `hands/motor.py`**
- Pure and seeded.
- It returns plans: timestamped touch points for tap, flick, drag, swipe and hold; key events for typing (slips and fixes included); back; hesitation; settle.
- Values come from design 3.6.
- Pace bands sharp, fine, low and slow come from `js/life.js` ENERGY_WORDS 115 and energyBand 251. The page sends the band with each act.
- Mood comes from his last `<feel>` while it is fresh (60 s). Every 10 minutes on his phone counts like 20 minutes of talk (session fatigue).
- The page host plays the plans (space.js). The record keeps every gesture's timing.

**Body-build conflicts:** none.

**No longer true**
- "`browser.py` plays the plan over DevTools."
- Millimetres need a conversion. The frame reports its CSS size and devicePixelRatio, and the motor converts the 1.2 mm spread and the 1.5 mm low landing from that.

### 1.7 His sessions: the loop that lets him pick his phone up himself

The task's slice-1 list doesn't name this, but "he does it on his own" needs it: it is the design's S5 minus the browser parts.

**Add `js/hands.js`**
- the session loop and the screen turn kind;
- a pure `outing(event, state)` with the slice-1 rows below;
- the head facts (time on his phone, screens since he stopped on anything, refusals, energy word);
- the itch context.

**Change**
- `js/mind.js`:
  - TAG_NAMES 36 gains `type`.
  - ACTIONS 41-42 gains `phone`, `done`, `scroll`, `swipe`, `tap`, `hold`, `back`, `key`, `read`, `skim`, `look closer`.
  - `open:` and `go:` wait for slice 2: in slice 1 there is no address for him to type.
  - The turn loop (about 880-1019) gains a `screen` kind with max tokens 900. `_request` 815-817 uses BRAIN.sampling's 500 for every turn today.
  - `_do` 1849-2100 routes the moves to hands.js. `search` and `read` at 1916-1917 stay as today.
  - `_needs` 1826-1847 gates by switch and budget.
  - `_act` 1754-1773 parses `<feel>name strength | about: THING</feel>`.
  - The trace checks gain the operator-register patterns for screen turns.
- `js/life.js`:
  - ACTIVITIES 130 gains `phone`; setActivity 229.
  - onResult 278 and onSelfStep 285 carry the boredom effects.
- `js/senses.js` Governor 185 and setFocus 208: focus while he is on his phone.
- Visibility, at `js/mind.js` 378 and `js/main.js` 410, 452 and 1033: pause after the current gesture; end after 2 minutes hidden.

**outing() rows for slice 1**
- He writes `phone`. Start conditions:
  - Hands and His screen on;
  - not paused, asleep or in quiet hours;
  - his page in front;
  - battery over 20% or charging;
  - room for 5 looks.
- The owner talks: pause.
- The page is hidden: pause, then end.
- `done`.
- A switch goes off: end at once, cancelling the gesture in flight.
- Quiet hours start.
- `rest` or `sleep`.
- An hour or day cap, or the meter trips.
- The session cap.
- Battery under 15% or over 42 C.
- Three refused moves.
- KidGuard stop-and-leave (add-on text or fetch answers).

Not in slice 1: the own-eyes `<say>` pause, the approval hold, a Chromium crash, the human-check, sign-in, checkout and age-ID rows.

**Body-build conflicts**
- `<look>` is already the gaze tag (TAG_NAMES 36). Screen moves are named by their move (`read`, `skim`, `look closer` inside `<do>`), never a `look` tag.
- `this.store.log('look', ...)` and `life.onSelfStep('look')` already mean clothes. Screen record kinds are `screen_*`.
- The body build's `dress` branch and `_dress`/`_lookTick` (about 2063-2099) sit in `_do`. The screen-move branch goes after `mirror` (2049-2062) and does not touch `dress`.

**No longer true**
- 3.11: `search:` and `read:` opening his screen.
- `open:` and `go:` with addresses.
- The own-eyes `<say>` hold (3.3), which is slice 2.

### 1.8 The phone card the owner watches, and his body's `phone` state

**Add `js/screen.js`**
- The card:
  - about 46% of the width, in his phone case;
  - between `#top` (index.html 123) and `#bar` (132), never over either.
- The space frame inside it.
- His thumb: dot and trail, keys lighting on his house keyboard, letters going in one by one.
- The line under the card: move · why, "taking it in", or "thinking".
- The timeline drawer, Hide, and **Stop his screen**.

**Change**
- `index.html`: a card slot between `#top` 123 and `#bar` 132. `#caption` 130 stays where it is.
- `css/app.css`: card styles. Owner surfaces keep the existing tokens (1-16).
- `js/body.js`:
  - add a `phone` posture (head tipped, eyes down toward the card) and a "looks up" beat;
  - setState 288 takes `{emotion, valence, wall, speaking}`, so add `setPhone(on)`;
  - beat 515 gains `lookUp` beside the body build's `hands` beat at 529.
- `js/bodies/api.js` BODY_CALLS 25-26 gains `setPhone`.
- `js/bodies/body2d.js` passes it to body.js. `js/bodies/presence.js` forwards it through its Proxy.

**FIXED 1 on the card:** D2.

**Body-build conflicts**
- The `hands` beat (eyes down on a clothes change) and the `phone` posture both look down. The posture must hold under the beat and not cancel it.
- Card and posture go through `presence.body` (main.js 295-303), never the rig directly. Only one body is drawn at a time.

**No longer true**
- Screencast frames (`Page.startScreencast`). The card holds the live frame of his own pages instead.
- "Pixelated until the ages pass clears it." There is no ages pass in slice 1.

### 1.9 The Closet (his style)

**Names**
- The design calls this "his look": `switches.look`, `data/look/`, `js/look.js`, `/api/look/owner`, the LOOK claim group, Budget `look`. The body build's clothes already use every one of those names.
- Proposed (D3): **style**.

  | Design name | Proposed name |
  |---|---|
  | `switches.look` | `switches.style` |
  | `data/look/` | `data/style/` (`versions.jsonl`, `current.json`, `shelf/`) |
  | `js/look.js` | `js/style.js`, applying `body[data-his]` tokens |
  | His Closet apply | `/api/style/apply`: his, pairing cookie, from the app page |
  | `/api/look/owner` | `/api/style/owner`: undo, go back, reset, hold |
  | LOOK claim group | STYLE |
  | Record kind `look` | `style` |

- The Closet keeps its name for him (and he can rename it). It never changes what he wears: clothes stay the body build's `dress` act and POST `/api/appearance` (DECISIONS CC; D6).

**Add**
- `hands/space.py` with `validate_style`:
  - known keys only; chip names or `#rrggbb`; bundled fonts; values in range; shelf ids;
  - while Readable captions is on: contrast 4.5:1 and the caption minimum;
  - stickers and corner in their slots;
  - at most 4 changes a minute and 120 a day;
  - versions fold at 500.
- `space/closet.html`, `space/space.js`, `space/space.css`.
- The chip book (about 120 named chips).
- `vendor/fonts/` (about ten).
- `space/art/` (sticker sheet, phone cases, keyboard skins; an art job).

**Change**
- `js/main.js`:
  - Settings, His hands, His style: Undo, Go back, Reset to plain, Hold, and the switch.
  - Apply `body[data-his]` at boot and on the SSE `style` event, beside onAppearance 317.
- `css/app.css`:
  - his selectors only: `.his-glass`, `.his-caption`, `#his-card`, `#corner`, `#room`;
  - owner surfaces re-declare the fixed tokens 1-16;
  - `body`'s `var(--bg)` (19) stays the owner's.
- `index.html` theme-color (6) follows his wall colour while his page is open. `hands.topTint` lets the owner turn that off.
- `serve.py` broadcast 2895: `style` events.
- `js/mind.js` `_mirror` 2327 parses the first word as a face today. `mirror: room` needs a branch before that, which reads `js/style.js`'s readout.
- `js/body.js` `_describe` 557+ needs no change.
- **The preview card** is drawn with his tokens over his body art from `presence.body.art()` (body2d.js `art()`), wearing what he has on, so it matches the app.

**The room behind his body (5.6)**
- The layered compose clears to `L.bg` (201,201,203) at `js/rig.js` 522-525. The screen draw clears to 0.79/0.79/0.8 at 739.
- With `layers.bodyOk`, his body is composed from separate layers over that clear. Clearing the compose to alpha 0 gives a matte for free. The draw clear at 739 can then be his wall colour, or transparent over a CSS room.
- Before turning that on, check for a halo on his near-white hair in all three framings (`VIEWS`, main.js 38).
- Without `layers.bodyOk` (the `body.jpg` fallback), the design's "room around the HUD and card only" holds.
- Ask the rig owner first.

**Paint and the shelf:** D2.

**Body-build conflicts**
- All the names above.
- YOUR LOOK, LATELY (self.js about 580) lists clothes changes. Style gets its own line, YOUR STYLE, LATELY.
- `js/senses.js` onAppearance 499-506 is for clothes. Style gets its own handler.

**No longer true**
- `8767/closet/apply` and the fence relay.
- Preview from `rig/body.jpg`.
- Forget everything resetting his look to plain, while the body build keeps his clothes (1.15, D4).

### 1.10 The workshop (sandboxed add-ons)

**Add**
- `addon/host.html` and `addon/host.js`, served from 8765 `/addon/` with:
  - this policy:

    ```
    Content-Security-Policy: sandbox allow-scripts; default-src 'none'; script-src 'self' 'wasm-unsafe-eval';
      worker-src blob:; img-src data: blob:; connect-src 'none'; frame-src 'none'; form-action 'none'; base-uri 'none'
    ```

  - a Permissions-Policy denying camera, mic, geolocation, USB, serial and payment;
  - CORP `cross-origin`;
  - the COEP `require-corp` that end_headers already adds.
- `vendor/quickjs/` (quickjs-emscripten, MIT, with its licence file).
- `js/addons.js`:
  - frames in his corner;
  - the trusted view-tree renderer (400 nodes, a whitelist);
  - one MessageChannel with `load`, `draw`, `tap`, `state`, `error`, `stop`;
  - a 200 ms draw deadline.
- `hands/addons.py`:
  - `data/addons/index.json` and `<id>/vNNNN.js`;
  - 12 add-ons, 16 KB each, 50 versions;
  - run, save and put up;
  - the owner's list: view code, turn off, back one version, remove (kept 30 days), "ask me first".
- `space/workshop.html`: the pattern book (about ten patterns), bench, editor (about 22 lines a screen), Try, Put up.

**Change**
- `serve.py`:
  - `/api/addons/*` routes: his go through the app page with the cookie; the owner's go through Settings with the cookie;
  - 423 by `switches.addons`;
  - blocked_static covers `data/addons/` (already, through `data/`).
- `js/main.js`: Settings, His add-ons; a section in renderBuilder 1399.
- `js/self.js` Budget: the `make` bucket (10 an hour, 15 with Free will).
- Theme add-ons return style values. They go through `validate_style` (1.9), at most once a minute.
- **KidGuard.** Every view-tree text goes through `js/kidguard.js` kidCheck/kidHit 181-183 and the kept-line check before it is drawn. A flagged draw is refused, the add-on stopped, and the owner told the category.

**Body-build conflicts**
- None in code.
- The add-on API's `api.look()` returns his style tokens. Rename it `api.style()`.
- `api.face()` reads his face word from `presence.body`, not the rig.

**No longer true**
- The 8766 listener. The CSP sandbox header gives the opaque origin from 8765. Keep 8766 only if the phone's Chrome turns out not to honour the CSP sandbox in frames.
- "His browser cannot reach 8766."
- Workshop Run going from his browser to his space server, then over SSE to the frame. In slice 1 his Workshop page is itself a frame in the app page, so Run goes from the Workshop frame to the app page to the add-on frame, with the same records.
- `worker-src` and Worker creation in an opaque origin: device check (0.3).

### 1.11 Phone settings

**Add `hands/phoneset.py`**
- The allowlist:
  - `termux-wallpaper -f FILE`, never `-u`;
  - `-l` (lock screen) only if ticked;
  - `termux-brightness 25..255` or `auto`, never below 25 (FIXED 2);
  - `termux-volume music N`, the music stream only.
- The checks:
  - Hands and Phone settings on;
  - not quiet hours while that item is on;
  - not paused;
  - in range;
  - Phone-setting limits;
  - originals saved;
  - the file is inside his shelf with its check marks.
- The originals: `data/phone/originals.json` and `data/phone/original_wallpaper.*`.
- Put it all back; put back on session end (off by default).
- One record line with his why.
- `space/phone.html`: three rows with house sliders.

**Change**
- `serve.py` Termux 2682-2703:
  - `run()` (2689) already takes argument lists;
  - add wallpaper, brightness and volume wrappers;
  - termux_caps 423 lists them.
- `serve.py`:
  - owner routes for switch on, Put it all back and the originals, all needing the pairing;
  - his set route, needing the pairing through the app page.
- `js/main.js`:
  - Settings, His hands, Phone settings (with ticks);
  - the Termux:API grant walk-through;
  - a toast and tray line: "Taylor set your wallpaper to his 'pines at dusk'. Put it back".

**Termux:API facts** (vendored sources in `.../scratchpad/hands/dl_termuxapi/`)
- **Wallpaper.** WallpaperAPI only sets (`setBitmap`, with FLAG_SYSTEM or FLAG_LOCK) and cannot read back. The owner picks the current wallpaper file once, as the design says.
- **Brightness.** BrightnessAPI only sets (0-255, or auto). Either the owner's level is picked once in setup, or `settings get system screen_brightness` is read: device check.
- **Volume.** VolumeAPI reads every stream (`termux-volume` with no arguments). Music is read before each change.

**Body-build conflicts:** none.

**No longer true**
- "His phone page is reachable only from his browser through the fence." It is now reachable only through the paired app page's frame relay.
- Wallpapers from pictures on pages: no browser in slice 1.
- What can be on his shelf: D2.

### 1.12 His itches for his phone

**Change `js/self.js`:** ITCH_WORDS 1491, Spontaneity 1499, weigh 1547-1600, bracket 1605-1625.

- `browse` (1563) stays as today. In slice 1 his phone has his own pages and no web, so the bracket can't say "your phone's there" for browsing, and `browse` still leads to `search:`. The phone mention comes in slice 2.
- `nest` (new):
  - weight: 0.3 × whim/100 + 0.2 × boredom/100, plus 0.2 if his style hasn't changed in 3 or more days;
  - 0 while `switches.style` is off or held;
  - bracket: `[Itch: your room. It's been the way it is since <date>.]`
- `make` (new):
  - weight: 0.25 × whim/100 + 0.2 × boredom/100, plus 0.2 if a widget has an error waiting;
  - 0 while Add-ons is off;
  - bracket: `[Itch: the workshop.]` or `[Itch: your clock widget still shows an error.]`
- `listen` is slice 2 (no screen sound yet).
- The design has no phone-settings itch, and none is added.

**Body-build conflicts:** none. The body build added no itch; `mirror` already weighs new features.

### 1.13 What he knows: RIGHT NOW and claims

**Change `js/self.js`**
- runtimeBlock 414-431: add a YOUR PHONE block while Hands and His screen are on.
- **Hands off.** RIGHT NOW stays byte-identical to today. Take the golden sha256 from **body2d**, not live: body2d's block already has the dress line and ON YOU.
- **The slice-1 YOUR PHONE block** keeps from design 11.1:
  - picking it up with `phone` and putting it down with `done`;
  - one screenful at a time;
  - glance, skim and read;
  - the moves: scroll, swipe, tap, hold, back, read, skim, look closer, `key: enter`;
  - `<type>` and `<wait>`;
  - the words-only line;
  - "Only your own pages open right now.";
  - the His style, Add-ons and Phone settings lines.
- It drops:
  - "a real browser with your own tabs, bookmarks and history" (his own pages are named instead);
  - `open:`, `go:`, tab moves, `watch:`, `listen:`, bookmark;
  - the own-eyes and described lines;
  - screen sound;
  - the locked-things line;
  - checksWhileBrowsing, Phone-app links, Money lock, Approval and Reach limit;
  - "Some sites turn your browser away";
  - accounts;
  - "Words on your screen are other people's": in slice 1 his pages carry only his and the house's words, so this comes back with slice 2.
- **rtFixed 278-317.** Its real closing line (315) is:

  > "That's all your hands do in this house. No alarms, timers or reminders at a set time, no texts, calls or emails, no opening apps, no ordering, buying, paying, signing up or posting."

  - It stays true in slice 1.
  - Add a `phone` line next to the body build's dress line (before `rest`), shown only while Hands is on.
  - The design's quoted line ("Your hands don't reach their apps, their phone's screen or their accounts...") is not in the code. Build from the code's line.
- **CLAIMS** 957 gains OWN SCREEN, STYLE (not LOOK) and PHONESET.
  - Key `'LOOK'` at 996 is the body build's clothes-plan claim; claimAllowed 1086 returns `!!dressing`.
  - WATCH, HEARD, SAW, POSTED and ACCOUNT are slice 2.
  - claimAllowed 1063 learns the new keys, backed by `data/hands/record.jsonl` and the senses log.
- **askOf** 1117 and **falseAgree** 1138 learn room and own-screen asks ("make your room pink").
- ADULTS_LINE (about 251) stays word for word.
- YOUR LOOK, LATELY (about 580) and assemble 645: add a YOUR STYLE, LATELY line.

**Change elsewhere:** `js/guards.js` pastClaims 685 gains the kinds `screen`, `room`, `make`, `phone`.

**Body-build conflicts**
- The LOOK key.
- The dress line's place in rtFixed.
- The runtimeBlock cache key (424): add the hands switches and the new Safety keys.

**No longer true**
- The byte-identical baseline is body2d, not "today's" live.
- The quoted closing line.
- The browser and outside-text lines.

### 1.14 KidGuard on everything his hands touch (FIXED 1)

**Slice-1 surfaces**
- the words of every look at his own pages: the whole-page check on what the frame reports;
- add-on view-tree text;
- add-on `api.fetch` answers, if `api.fetch` ships (D8);
- names and text he types: page names, widget text, the editor, style names;
- shelf pictures (D2).

**Change**
- `js/kidguard.js`:
  - existing functions: kidCheck/kidHit 181-183, kidHalf 187, kidSexual 195, kidThread 212, kidTail 219, kidScrub 230;
  - add the whole-page run over a look's words and the kept-line check;
  - the hands' markers join the one shared table, `js/kidguard_words.js`. The server reads the same file (`KID_FILE`, serve.py 3914), so there is no separate server table.
- `serve.py`:
  - existing functions: kid_check 4121, kid_hit 4135, kid_stop 4290, kid_blocked 4326, kid_block_url 4332;
  - kid_stop writes the 30-minute `until` to `data/kid.json`, adds the diary line `kid_block`, and broadcasts `kid`;
  - `KID_WHERE` (4277) gains `'screen'` and `'addon'`. kid_stop maps an unknown `where` to `'page'`.
- The page side of the stop is already built: `js/mind.js` kidStop 1642 and `_kid451` 1673. The hands' stop-and-leave closes the card and frame, then calls the same path.
- An add-on `api.fetch` goes through `_fetch_page` 3380-3434, which already runs public_host, PublicRedirects, the kid checks and kid_block_url.

**Body-build conflicts:** none. The clothes come from a fixed table and don't pass through KidGuard.

**No longer true**
- **`kid_block` is not a function.** The design's "`serve.py`'s `kid_block` (451 `{kid:true}`)" names the diary kind. The server pieces are kid_check, kid_hit, kid_stop, kid_blocked and kid_block_url.
- **The permanent host block.** `data/kid_blocked.json` is per page: kid_url_key (about 4311) says "One page that crossed the line is closed, never the whole site". kid_block_url also keeps only the newest 2,000 entries (`items[-2000:]`). For add-on fetch hosts this is D7.
- **"life.rest(30,'kid')".** In body2d the rest is kid_stop's `data/kid.json` plus the page's kid path.
- **`data/kidguard_words.json`.** The word table is `js/kidguard_words.js`, read by both the page and the server.

### 1.15 Records, data, papers, Forget, set-aside

**New data in slice 1**

| Path | Kept | Papers / Forget / set-aside |
|---|---|---|
| `data/hands/record.jsonl` | 30 days | Not in papers; both Forget scopes clear it; set-aside moves it |
| `data/events.jsonl`, kind `screen_seen` | 24 h | Existing rules |
| `data/screen_history.jsonl` | 2,000 lines or 90 days | His own pages only in slice 1; in papers |
| `data/style/` (`versions.jsonl`, `current.json`, `shelf/`) | Versions fold at 500 | In papers, shelf up to 5 MB |
| `data/addons/` | 50 versions each | In papers; Forget everything clears it |
| `data/phone/originals.json`, `original_wallpaper.*` | Until the originals change | Not in papers |
| `data/owner/pair.json` | Until `--unpair` | Never in papers, zips or set-aside |

**Change in `serve.py`**
- papers_bundle 1765 and papers_restore 1802 (the house reset 1894-1915; the Safety dict at 1908).
- forget 1920-1974. Scope `all` clears the hands record, add-ons and style, and keeps the pairing.
- SET_ASIDE_FILES 74 is a tuple of files. Moving the `style/` and `addons/` folders with an era is new code.
- SELF_KEEP 76: unchanged.
- The zip builder's skip list is not in this tree (it lives with the packaging script). Add `data/owner/`, `data/phone/` and `vendor/quickjs` source maps there.

**Body-build conflicts**
- forget `all` at 1959-1965 keeps `appearance`: "what he has on is his body, not a memory: it stays".
- Design 5.4 resets his look to plain on Forget everything.
- Clothes and room are different things, so both rules can hold. The reasons should agree, though (D4).

**No longer true:** `data/look/` (now `data/style/`).

### 1.16 Tests

**Add**
- `tests/unit/hands/*.test.mjs`:
  - outing();
  - motor plans;
  - validate_style;
  - the view-tree whitelist;
  - the Hands-off RIGHT NOW golden, taken from body2d;
  - the innerHTML/eval lint.
- `tests/unit/hands/test_*.py`:
  - the pairing;
  - raw-socket requests with forged Host, Origin and Sec-Fetch-Site headers to every owner route getting 403;
  - toward-safe routes open without the cookie;
  - 423 by switch;
  - the meter;
  - phoneset ranges, limits, originals and put-back against Termux stubs;
  - papers restore forcing every Safety item on;
  - Forget.
- `tests/e2e/hands_*.e2e.mjs`: headless Chrome hosting the app page with the space frame and the add-on frame:
  - his own pages driven by MockBrain;
  - fixture text with markup or direction overrides shown as plain text;
  - no request fired from a space or add-on frame.
- `tests/live/smoke_hands.mjs`: capped.
- All added to `tests/run.sh`.

**Change:** `tests/unit/life/test_server.py` where it checks the house shape or the Safety tuple.

**No longer true:** 14.3's "real Chromium as his browser over the pipe".

### 1.17 Docs

README.md, INSTALL.md, the start card and setup cover, plainly:
- the pairing code in Termux;
- the His hands group;
- the Phone settings grants: Termux:API's "Modify system settings" and notifications;
- the walk-through for taking away the Termux:API permissions his hands never need: SMS, Phone, Contacts, Location, Camera, Microphone.

---

## 2. Conflicts with the body build, in one place

| What | Body build has (body2d) | Design wanted | Plan |
|---|---|---|---|
| `js/look.js` | class `Look`, his clothes: load, dress, tick, view, remote; HOLD_LINE 151 | Theme tokens `body[data-his]` | New `js/style.js` |
| "His look", `switches.look`, `data/look/`, `/api/look/owner` | "look" means what he wears; `self.json` `appearance`; `/api/appearance` | His theme | "style" everywhere (D3) |
| CLAIMS key `'LOOK'` | self.js 996, claimAllowed 1086 (`!!dressing`) | A new LOOK claim group | STYLE |
| Log kind `look`, `life.onSelfStep('look')` | Clothes steps | Theme changes | Kind `style` |
| Settings `#lookGroup` (index.html 175-180) | "What he's wearing" | His hands, His look | His hands, His style; ids don't reuse `look` |
| Budget bucket `look` | (none, but the name reads as clothes) | Ages passes | `ages` (slice 2) |
| The Closet | Clothes change only through `dress` (DECISIONS CC) | The Closet as "his look" | The Closet never touches clothes (D6) |
| Forget everything | Keeps `appearance` (serve.py 1959-1965) | Style reset to plain | D4 |
| `<look>` tag | The gaze tag (mind.js TAG_NAMES 36) | Screen "looks" | No new tag; moves are named |
| Body calls | Presence over one body; BODY_CALLS (api.js 25-26) | `js/body.js` phone state | `setPhone` added to BODY_CALLS, the Body2D adapter and body.js |
| `beat('hands')` | Eyes down on a clothes change (body.js 529) | "looks up" beat | `lookUp` beat; the phone posture holds under `hands` |
| `_describe` | Has a worn clause | `mirror: room` | A branch in `_mirror` 2327 before the face parse |
| Preview card art | The layered rig, `presence.body.art()` | `rig/body.jpg` | Use `presence.body.art()` and his current clothes |
| Room behind his body | Compose clears to `L.bg` (rig.js 522-525); draw clears at 739 | A shader key on the baked grey | Clear the compose to alpha 0 when `layers.bodyOk`; check for a hair halo |
| renderLook | Uses `li(html)` (main.js 1378) | The innerHTML rewrite | Part of the eight rewrites |
| RIGHT NOW baseline | Dress line, ON YOU | "Byte-identical to today's" | Golden taken from body2d |
| FENCED | Includes `/api/appearance` (91-92) | New routes | Add the hands routes to the same tuple |
| BUILD_ID | `'alive2-b'` (serve.py 95, config.js 62) | | Bump both |

---

## 3. What the design assumed that is no longer true

1. **A Termux Chromium is his browser.** The user chose to wait for the native browser. Slice 1 has a page host for his own pages (0.3).
   - Gone from slice 1: cdp.py, browser.py, fence.py (8768), intercept.py, the managed policy, the bin stubs, the launch self-check, the screencast, the 8767 fence relay, S0's Chromium checks, and 3.11's `search:`/`read:` change.
2. **His own pages live on 8767, reached only through the fence.** They are now 8765 `/space/` under a CSP sandbox. His writes are cookie-gated routes called by the paired app page.
3. **Add-ons on a separate 8766 listener.** A CSP-sandboxed `/addon/` on 8765 gives the same opaque origin. Keep 8766 only if the device check fails.
4. **The ages pass exists for every picture in Phase 1.** Slice 1 is words-only, so nothing has the ages pass (D2).
5. **Four innerHTML uses in main.js.** There are eight: 827, 873, 1135, 1202, 1213, 1289, 1378, 1407.
6. **The rtFixed closing line** reads "Your hands don't reach their apps...". The code's line (self.js 315) is "That's all your hands do in this house. No alarms, ...".
7. **The Safety build may not have landed.** It has. `confirm:'safety'` is now replaced by the pairing.
8. **The owner has a caption minimum.** No such setting exists (D5).
9. **battery() gives the temperature.** It returns `level` and `charging` only (serve.py 2709-2727).
10. **KidGuard's host block is permanent.** `data/kid_blocked.json` is per page and keeps the newest 2,000.
11. **`kid_block` is a serve.py function.** It is a diary kind. The functions are kid_check, kid_hit, kid_stop, kid_blocked and kid_block_url.
12. **"His look" is free as a name.** The body build uses it for clothes (section 2).
13. **The preview and room use `rig/body.jpg` with a baked grey.** The layered rig composes from separate layers, so a matte comes from the compose clear.
14. **A `phone` body state in body.js.** Calls now go through Presence and BODY_CALLS.
15. **RIGHT NOW stays byte-identical to "today's".** Today's baseline is body2d's, with the dress line and ON YOU.
16. **Wallpaper, brightness and volume read-back.**
    - Wallpaper: none on Android.
    - Brightness: none through Termux:API; `settings get` is a device check.
    - Volume: yes.
17. **`hands/safety.py` reads every item as ON until the Safety build lands.** It reads the landed functions.
18. **Termux commands need moving to argument lists.** Termux.run already takes lists (2689).
    - Wrist's button actions are shell strings run by termux-notification, but they carry fixed JSON only.
    - Hands adds no outside text to them in slice 1.

---

## 4. The three Free-will items (task #44)

| # | Item | Where (body2d) | Live | State |
|---|---|---|---|---|
| 1 | Quiet cue after a lookup-only reply or a gated say | `js/mind.js` `_finish` 1548. The cue at 1567-1573 is `if (o.free && o.kind === 'addressed' && att && !att.killed && !att.dead && o.id === this.turnId && !rec.spoke && !this.paused && !this.halted) { ... this.U.quiet(); }`. The page shows it at `js/main.js` 165-166 | Same code; the cue at `js/mind.js` 1550 | **Still open** in both |
| 2 | Answer-then-search | `js/mind.js` `_attempt` 1029 (`lookupAsk` from `LOOKUP_ASK`, guards.js 354); `_openGate` 1354-1388 (holds at 1366-1367; `lookupInReply` at 1368); `_speak` 1448 (lookup check at 1474-1480) | Same code; `lookupAsk` at 1009 | **Still open** in both |
| 3 | Lip studs doubling while he talks | `js/rig.js` 258-270, 613-646, 652-666, 669-682; `rig/rig.json` `layers.face` and `faceBase` | Live `js/rig.js` has no faceBase or sprite path (composeFace at 290 draws the studs in the plates) | **Fixed in body2d**, open in live until the body update installs |

### Item 1: why it is still open, and the fix

The cue fires on any addressed Free-will turn where `rec.spoke` is false, whatever the cause. Three cases fire it wrongly:

- **A lookup-only reply.** He writes `<do>search: ...</do>` with no say. `_actDo` 1530 pushes a kept `do`, but `_finish` never looks at it. His answer comes on the result turn, yet the owner is told he chose quiet.
- **A gated say.** The drop path in `_speak` 1494-1505 returns without marking `att`. With every say dropped, `rec.spoke` is false and the cue shows.
- **A failed turn.**
  - An HTTP error throws `brain ${status}` at 974.
  - The catch at 1014-1016 shows `U.error`.
  - `finally` still calls `_finish` (1018), which shows the cue as well.
  - `chose` (1007, his own tags with nothing said) only skips the retry. It is never passed to `_finish`.

**Fix:**
- In the turn loop, set `att.choseQuiet = chose` only on a complete reply whose stream ended normally.
- Set `att.failed = true` in the catch at 1014.
- Set `att.saidDropped = true` in `_speak`'s drop path (1494).
- Show the cue only if all of these hold:
  - `att.choseQuiet`;
  - not `att.failed`;
  - not `att.saidDropped`;
  - no kept `do` of search or read in this reply;
  - no `this._intents` entry from this turn still out.

Tests:
- 500 on both models: no cue.
- All says gated: no cue.
- Search-only reply: no cue, and the answer comes on the result turn.
- His own tags with no say: cue.

### Item 2: why it is still open, and the fix

- Says are held to the end of the reply only for `ask` (1366) or `lookupAsk` (1367).
- `lookupAsk` needs `LOOKUP_ASK` (guards.js 354), which catches "look up", "search", "what's the weather/score/price" and "weather in/for", but misses everyday checkable facts asked plainly: "will it rain tomorrow", "how much is", "when does it open/close", "what time does", "who won".
- `lookupInReply` (1368) is computed only from what is held when the gate opens. A say released early, ahead of a later `<do>search` in the same reply, is never caught: `_speak` 1474 can't know about a search that hasn't been parsed yet.

**Fix:**
- Hold says to the end of the reply for every `kind !== 'addressed'` turn, and for addressed turns whose input asks a checkable fact. Widen `LOOKUP_ASK`:
  - rain, snow, storm or hot tomorrow;
  - score, price, cost, how much;
  - when does;
  - open or close;
  - what time.
- Then the existing `lookup_cut` (1371-1383) sees the search and the say together.

Tests:
- "will it rain tomorrow" with a reply of `<say>nah, clear</say><do>search: weather</do>`: the say is cut, and he answers after the search.
- The same for "how much is X".

### Item 3: what the body build did

- `rig.json` `layers.faceBase` points at stud-free plates and mouths (`rig/layers/face/plates/*`, `mouths/*`).
- rig.js 261-266 loads them with an md5 check. 268-269 swaps them in only when every sprite and base loaded.
- `_drawFacePieces` 652-666 draws each stud once, on whole pixels, at `studAt` 669-682. That is the expression anchors blended the way composeFace blends expressions, with the lip studs weighted by how much of each mouth shows.
- Evidence: `body2d/shots/mouth_talk_O_face.png`.
- **Fallback.** If any md5 fails, `layers.faceOk` is false and the plates with studs drawn in come back, which brings back the doubling. So check on the phone after install that `faceOk` is true (the builder's rig line, or `layers.why` empty).
- Install is `body2d/INTEGRATE.md` section 8.

---

## 5. Decisions for the lead

- **D1. The page host for his own pages, and its walls.**
  - Recommended: 8765 `/space/` and `/addon/` under a CSP sandbox; his writes cookie-gated through the paired app page; the frame relays to `/api/screen/host/*` in the Phase-2 shape.
  - The alternative is the design's 8767 and 8766 listeners without the fence.
  - Device checks: sandboxed frames under COEP, and Worker creation in an opaque origin.
- **D2. FIXED 1 and pictures in slice 1.**
  - The design says the card never shows a picture the ages pass hasn't cleared. In words-only mode it says the card stays pixelated, and that paint saves and add-on images (`api.keep`) go through the ages pass (11.5). Yet 7.3 lets "his own paint and his patterns" become a wallpaper with no ages pass. The two disagree.
  - House-made things are not pictures of anything: chips, fonts, the sticker sheet, house controls, code patterns from a fixed set (stripes, gingham, houndstooth, leopard, toile lines). Free-hand paint and `api.keep` rasters are pictures.
  - Recommended:
    - The card shows his own house-made pages sharp.
    - Paint and `api.keep` move to slice 2 with the private picture model's ages pass. Or build the ages pass in slice 1 for those two only.
    - Patterns-only shelf, room, stickers and wallpaper in slice 1.
    - Never loosen FIXED 1.
- **D3. The name.** "Style" for his theme layer (switches, data, js, routes, claim group, log kind). The Closet keeps its name for him.
- **D4. Forget everything and his style.**
  - The body build keeps his clothes as "his body, not a memory". The design resets his look to plain and clears the shelf.
  - Pick one rule for both, or keep both and state why they differ.
- **D5. The caption minimum.** There is no owner setting today (fixed 19px).
  - Add `hands.captionMin` with Settings, default 19px; or
  - treat the CSS size as the floor while Readable captions is on.
- **D6. The Closet and his clothes.** The Closet never changes what he wears; that stays `dress` (CC). Confirm the Closet carries no clothes rows, even as a link.
- **D7. KidGuard blocks for add-on fetches.** The Safety build blocks per page. The design wants the host blocked for good.
  - Add a host key to the same `data/kid_blocked.json`, exempt from the 2,000 trim; or
  - keep per page.
- **D8. `api.fetch` and the Add-on network item in slice 1.** Building it through `_fetch_page` is small and makes the `addons` Safety item real. Without it the item stays reserved and add-ons have no network, which is its ON state anyway.
- **D9. The two Free-will fixes (items 1 and 2) go in with slice 1's mind.js changes.** They touch the same `_finish`, `_openGate` and `_speak` that the screen turn kind edits.

---

## 6. What slice 1 leaves ready for slice 2

- `/api/screen/host/look|result` in the shape the native host posts, keyed by the pairing.
- `sight` fixed at `'words'`.
- `shot` ids null.
- `/api/screen/frames` and `/api/screen/audio` answering 404.
- Safety keys still to add: reach, accountCaps, appLinks, homeNetwork, adult (unless D2 brings pictures), saferBrowsing, settingsLook.
- `switches.accounts` not yet in the whitelist.
- The `ages` Budget bucket.
- Claim groups to add: WATCH, HEARD, SAW, POSTED, ACCOUNT.
- RIGHT NOW's browser, eyes, sound, approval and account lines.
- The outing() rows for own-eyes, approvals and human checks.
- `notify.token` for Let it go.
