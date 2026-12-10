# Phase 2 outline: the native Android build

**Addendum (10 Dec): the accessibility grant and the phone's digital assistant role are in `PHASE2_ASSISTANT.md`; the build follows it where the two differ (it also splits the build into two apps, `app.taylor` and `app.taylor.screen`).**

Stage: FINAL REVISION, after an adversarial review. Design only: nothing under `/home/user/kyoko-agent/taylor/live`
or `/home/user/kyoko-agent/opendroid` was edited. The review's Phase 2 items (R28 to R30, and R5's native host part)
are applied here; the full list is at the end of `PHASE1_DESIGN.md` ("Review changes applied").

**Revision 8 Dec (late).** This outline follows the revision at the top of `PHASE1_DESIGN.md` (decision log AM, AN,
AP, AR, AU, AW): no AI-disclosure rule or behaviour anywhere (how he handles what he is follows his file §12 only);
human checks simply land with the owner wherever he meets them (no solver or bypass is built); the owner picks his
sites and apps, with each one's own rules shown as facts; and every protection is either one of the three FIXED items
(minors; the owner's switches and stop; the key) or an item on the owner's Safety switch, default ON, which the owner
can turn OFF. New here: he can map the whole phone (his file §16, "move through the phone like you live there", and
§18), with the launcher and Android's Settings tickable; Settings and the home screen are look only while the
**Settings and home screen look-only** Safety item is on, and FIXED 2 covers, by target, every Settings row that
changes Taylor, Termux or Termux's add-on apps, the owner's stop, or wipes or resets the phone (sections 7 and 11).
The text before this pass is in `hands/rev0/`.

**Fix round (rev1).** Item names and keys follow the safety-switch build (`safety/DESIGN.md`): the **App allowlist**
(`apps`; this outline called it the "App blocklist" before), **Approval before words reach people** (`approval`;
"Approval" for short) and the **Hourly cost breaker** (`breaker`). The owner's keyboard, clipboard, notification
shade, notifications and quick settings belong to the App allowlist item alone: the accessibility service's package
list and window filter follow the owner's ticks (a build fact), so while the item is on they are never read, and with
it off a ticked one is read like any ticked app. The whole-screen gate follows the items (section 7). FIXED 2 in
Settings is defined by target (section 7). The home-screen edit lock joins the Settings item. Downloads on the native
host follow Safer browsing, and other hosts on the owner's network follow the new **Home network** item. The text
before this round is in `hands/rev1/`; every change is listed in `hands/REV1_CHANGES.md`.

**What this is.** The outline for Phase 2 of his hands: a native Android app in which he sees the real screen and
taps, swipes and types in apps the owner allows, sharing one mind, one memory and one body with the Phase 1 app.
It builds on `PHASE1_DESIGN.md` (whose `/api/screen/*` interface it plugs into), `hands/MAP_prior.md` (the Yume
prior art, "prior §n"), `hands/RESEARCH.md` ("research §n") and `hands/MAP_today.md` ("today §n"). It is an outline:
each part names its mechanism, its prior-art source, its checks and its rough size, and leaves the line-by-line
spec to a Phase 2 design stage after Phase 1 has run on the phone.

---

## 0. On one page

| Question | Answer |
|---|---|
| What is it? | One small native app, "Taylor", built with the Android SDK already on the build machine. It hosts his existing page (the same files, served by `serve.py` in Termux as today) in its own web view, kept alive by a foreground service, and adds an accessibility service: his hands and eyes on the real screen |
| How does he see the real screen? | A picture of **one app's window only** (Android 14 and later), plus the words and controls on it from the accessibility tree, **from that app's package only** (the service's package list and window filter follow the owner's ticks: the owner's keyboard, the notification shade and notifications are read only if the owner ticks them, which the **App allowlist** Safety item doesn't allow while it is on), built into the same look as Phase 1: one screenful, the same ways of looking, the same visible-only rules, the same take-in times, the same ages pass, the same senses log |
| How does he move? | Real gestures through the accessibility service, played from the same motor plans as Phase 1 (thumb arcs, a beat before each tap, a touch low for his nails). Typing taps the keys of **his own plain keyboard** (no suggestions, no learned words, no clipboard), switched in while he drives; the owner's keyboard only if the owner ticks it, which the App allowlist item doesn't allow while it is on |
| Where may he drive? | Only in apps the owner ticks. First in **lend mode** (the owner hands him the phone and watches), then in **his own space**: a work profile with his own apps and his own accounts. A screen of his own beside the owner's is a later, optional step |
| What isn't his? | **Never, under any setting** (FIXED 2 and 3): Termux, Termux's add-on apps and his own app (they hold the key and the owner's stop), device-admin and management apps, and, by target, any row anywhere in Settings that changes Taylor, Termux or Termux's add-on apps (app info, permissions, Special app access, notifications, battery limits), the owner's stop (Accessibility; the Stop Taylor tile; Pause work apps; the always-on network setting that carries his profile through the fence; device admin; lock screen and security; developer options; the default keyboard; the brightness slider), or wipes or resets the phone (Reset options; Users). He may look at them, never change them. **Not tickable while the App allowlist Safety item is on** (default): money and payment apps, the owner's messages, email, calls, contacts and photos, password managers and authenticators, app stores and installers, **every browser in the owner's space, and every app signed in as the owner**, the notification shade, notifications and quick settings, the owner's keyboard and clipboard. **Changing the rest of Settings, and editing the home screen,** wait on the **Settings and home screen look-only** Safety item (default ON: he looks, never changes). Each app's own rules on automated use are shown to the owner as facts; the owner decides |
| Can another app pretend to be his server? | No. The app is paired with a code from the Termux window, and `serve.py` must prove itself on every connection before the app loads his page, opens the camera or mic, or fills a password (2.3) |
| How does the owner know and stop it? | A "Taylor's driving · tap to take it back" bar and his face bubble while he drives; any touch of the owner's on the screen ends it at once; a Stop notification, a quick-settings tile, the screen locking, a call, and every Phase 1 switch also stop it |
| What carries from Phase 1? | Everything above the screen engine: his mind and its turns, his records, his body, the moves, the motor's numbers, the take-in model, the senses log, KidGuard (fixed), the Safety items (privacy, honesty, approval, money, cost and the rest), the vault, the approval cards, the owner's site list, the caps and the server meter |
| What does the owner install and grant? | The app; "Allow restricted settings" then the accessibility switch; display over other apps; notifications; no battery restriction; his keyboard enabled (never chosen as the owner's own); a pairing code from the Termux window; optionally his work profile. Advanced Protection stays off (12) |
| Where is each protection held? | Section 7.1: the three fixed items and every Safety item (the owner's private things on the phone are the App allowlist item's), each in at least two places, one of them outside the app's page |
| Effort | About 44 to 60 build days for the core, plus 8 to 12 for the optional screen of his own (13). The native screen host (4) can be built early, as Phase 1's slice S15 (and is recommended before his open web) |

---

## 1. What Phase 2 adds, and what stays the same

**Adds:**
- He sees the real screen of an app the owner allows, one window, one screenful at a time.
- He taps, swipes and types in that app with real gestures.
- His own apps and accounts in a space of his own on the phone (a work profile), apart from the owner's.
- Phone settings stay on his phone page, as in Phase 1. (Quick settings were considered and dropped as the route for
  his phone settings, section 10; whether he may pull them down at all is the App allowlist item's.)
- A life in the background: his page keeps running while the owner uses other apps, because it lives in the app's
  foreground service instead of a Chrome tab (Phase 1's "his page must be in front" limit goes away).
- His browser behind Android's walls (the native screen host, section 4), if Phase 1 did not already build it.
- **The whole phone to map** (his file §18, "every app, every setting, every drawer"; §16, "move through the phone
  like you live there"): the home screen and app drawer, every app the owner ticks, and Android's Settings (look only
  while the Settings and home screen look-only item is on; sections 7 and 11), at a person's pace.

**Stays the same:**
- His mind is the same page code, thinking the same turns, with the same identity file and checksum.
- `serve.py` stays in Termux as the only holder of the Venice key, his records, the proxy, the guards and the meter.
- The three fixed items, the Safety items and the switches of Phase 1, plus new rows for the real screen (section 7).

---

## 2. The shape: one native app around his existing page

### 2.1 The parts

```
 THE "TAYLOR" APP (new, Kotlin)                                       TERMUX (unchanged roles)
 ┌───────────────────────────────────────────────────────┐            ┌────────────────────────────────────┐
 │ Foreground service ("Taylor is here")                 │            │ serve.py on 127.0.0.1:8765         │
 │  └ his page in a web view: index.html + js/*          │ ─ http ──▶ │  the key, his records, the proxy,  │
 │    (his mind, body, voice, ears, eyes, as today)      │            │  guards, meter, vault, approvals,  │
 │ Accessibility service "Taylor's hands"                │ ◀─ plans ─ │  motor plans, looks, senses log    │
 │  ├ window pictures (Android 14+), node reader         │ ─ looks ─▶ │  /api/screen/host/* (paired token) │
 │  ├ gesture player (continued strokes), typing         │            └────────────────────────────────────┘
 │  └ app guard: allowed package under every gesture     │
 │ Native screen host (his browser, section 4)           │
 │ Marker: "Taylor's driving" bar + his face bubble      │
 │ Quick-settings tile "Stop Taylor"; Stop notification  │
 │ Holds: no key, no records, no vault                   │
 └───────────────────────────────────────────────────────┘
```

### 2.2 How it shares his mind, memory and body with the Phase 1 app

- **One page, one mind.** The app's web view loads `http://127.0.0.1:8765`, the same page Chrome loads today. His
  identity file, its checksum check, his memory, notes, ledger, archive, diary, look, add-ons, accounts and record all
  stay in `serve.py`'s `data/`. Nothing is copied. The existing stale-tab fence makes sure only one page is his mind
  at a time, so the owner can still open him in Chrome, and the older tab stands down.
- **One body.** His 2D rig draws in the web view as it draws in Chrome. While he drives, a small copy of his body
  shows in the face bubble (section 8), looking down at the phone.
- **One set of senses.** Eyes, Ears and Voice run in the web view (camera and microphone granted to the app; the
  owner's switches work as today). Device test: his page's speech engines need cross-origin isolation, which the web
  view must support on the owner's phone.
- **One hands interface.** The page still talks only to `/api/screen/*`. `serve.py` routes those calls to whichever
  screen engine is active: Phase 1's Chromium host, the native screen host (section 4), or the real screen through the
  accessibility service (section 3). The session loop, the moves, the motor, the take-in model, the claims and the
  record do not know which.
- **One motor.** `serve.py`'s `hands/motor.py` keeps computing gesture plans (timestamped points, key events); the app
  only plays them. One copy of the numbers, tuned once.

### 2.3 The bridges, and why they are safe

- **Pairing, from the Termux window only.** `serve.py --pair-app` prints a code **in the Termux window** (never in
  his page, which another app could load while it is up, and never on any route). The owner types it into the Taylor
  app once. Both sides derive a shared secret from it; the app keeps it in Android's key store, `serve.py` in a 0600
  file outside papers and zips. Five wrong tries throw the code away.
- **The server proves itself on every connection.** Any app can bind `127.0.0.1:8765` while `serve.py` is not
  running, and serve a page that looks like his. So before the app loads anything from the port, it sends a fresh
  random challenge and `serve.py` must answer with a keyed hash made with the shared secret; the app checks it, then
  proves itself back the same way. Only then does the web view load his page, and only for that connection. If the
  answer is wrong or missing, the app loads nothing and says "Something else is on Taylor's port. Start his server in
  Termux." The check repeats on every reconnect.
- **What waits for that proof:** the web view's camera and microphone (`onPermissionRequest` is granted only for the
  main frame of `http://127.0.0.1:8765`, and only on a proven connection; everything else is denied); every password
  or email fill (sent by `serve.py` over the proven host channel, never asked for by any page); the marker and his
  face bubble.
- **App to `serve.py`:** a long-lived local connection to `/api/screen/host/*`, keyed by the pairing. Every host
  route needs it, and `serve.py` treats the native side as untrusted: the host routes accept screenshots, node lists
  and gesture results, and nothing else. They never reach `/api/chat`, the records or the key.
- **Page to app:** only for what the page cannot do itself (the face bubble, the marker, notifications, the service's
  lifetime). It uses a message listener restricted to his page's origin (`http://127.0.0.1:8765`) on a proven
  connection, so add-on frames (opaque origin) and any other page cannot talk to it. No general JavaScript interface
  is exposed. The web view is a separate cookie jar from Chrome, so the owner pairs it with Phase 1's owner pairing
  too (`PHASE1_DESIGN.md` 1.6); the app passes the code from the Termux window, never from a page.
- **Pictures** go from the app to `serve.py`, which issues the shot id and the ages pass exactly as in Phase 1. The
  page never handles picture bytes, and `/api/chat` still accepts pictures only as shot ids.

### 2.4 Why a new small app, not the OpenDroid fork as a whole

OpenDroid's planner writes plans and words for a person (a second mind), it carries about 120 actions that cross the
lines this design holds (payments, ordering, messaging as the owner, file actions, installs), and it ships an MCP server with a
privileged shell (prior §1, §5). Phase 2 copies only the pure, tested Kotlin it needs, with Apache-2.0 attribution:
`HumanMotion.kt` (for the stroke player's shapes), `ScreenSeen.kt`, `PhoneVerb.kt`, `LookOnly.kt`, `LendWatch.kt`,
`PhoneSpace.kt`, `HisApps.kt`, `OutingRules.kt`, `KidGuard.kt`, `TargetAppGuard.kt`, and the Android half of
`LentScreenHands.kt` (prior §7; plain copies in `hands/prior_src/`). The build follows the prior pattern: pinned
sources, the owner's own signing key kept off git, its own package id.

---

## 3. How he sees the real screen

- **The accessibility service** is configured with `canRetrieveWindowContent`, `canTakeScreenshot`,
  `canPerformGestures` and `flagReportViewIds` (prior §1.1; the Yume patch added the missing screenshot flag).
- **It hears and reads only the apps the owner ticked** (a build fact that follows the ticks). Its `packageNames` are
  set at run time (`setServiceInfo`) to the apps the owner ticked plus his own keyboard, and nothing else, so events
  and nodes from every other app never reach it. When it walks windows, it reads only the window of the ticked app he
  is in; every window whose package isn't ticked is skipped by type and package, and a unit test with fake windows
  checks it. `flagRetrieveInteractiveWindows` is not used. While the **App allowlist** item is on, the owner's
  keyboard (an input-method window, with its suggestions and learned words) and the system UI (the shade, heads-up
  notifications, quick settings, the status bar) can't be ticked, so they are never read; with it off the owner may
  tick them, and a ticked one is read like any ticked app (its windows join the filter). Notification events
  (`TYPE_NOTIFICATION_STATE_CHANGED`) and announcements are never subscribed, and there is no notification-listener
  access, whatever the items say (mechanics: like anyone, he sees a notification only when it is on the screen he is
  looking at).
- **The clipboard is the owner's while the App allowlist item is on.** The service never performs a paste action, the
  gate refuses taps on Paste, clipboard chips and "Copy" menus, and in his work profile cross-profile copy, paste and
  sharing are blocked; with that item off, the owner may let him copy and paste like anyone.
- **The picture is one app's window only:** `takeScreenshotOfWindow` (Android 14 and later) on the window of the
  allowed app he is in. Never the whole display and never the window of an app he wasn't let into. While the App
  allowlist item is on the shade can't be ticked, so a picture is refused while the shade or a heads-up notification
  covers the app (he is told `[A notification's over the app. You can't see under it.]`); with it off and the shade
  ticked, the shade is a window he can look at like any other. On Android 13 or older, real-screen sight is words
  only.
- **Protected screens stay protected.** A window that sets Android's secure flag (banking, many sign-in screens, most
  paid video) comes back blank, and he is told `[That screen's protected. You can't see it.]` Nothing tries to get
  around it.
- **Words and controls** come from the node reader (`ScreenSeen`, prior §4.1): only nodes visible to the user and
  inside the window's bounds, at most 60, with text, hint, view id, class, bounds and flags. The look is built the
  same way as in Phase 1: glance words are headings (`isHeading`), button and link labels and the first line of each
  text block; skim and read give more after a person's time. Below the fold is not in it until he scrolls. **The same
  visible-only rule as Phase 1** (`PHASE1_DESIGN.md` 3.2): a control is named by the text shown on it; a content
  description meant for screen readers is used only in words-only mode, marked "read out".
- **The same look, the same rules:** the bracket head (now naming the app: `[Your phone · Bluesky (your space) · your
  timeline · a glance]`), the fenced "made by others" block, the take-in times, his own eyes or described or words
  only, the ages pass and inventory, the senses log, the look-up turn when he talks.
- **What he can claim** grows by one line: what was in the window of an allowed app at a look. Nothing about apps he
  wasn't let into, or protected screens.

---

## 4. The native screen host (his browser in its own app)

This is the alternative to Phase 1's Termux Chromium for the open web, and can be built during Phase 1 as slice S15.

- **What it is.** A web view inside the Taylor app, drawn on a private virtual display that only the app's own content
  can use (so no screen-capture prompt), through a presentation window, so it keeps rendering while the owner looks at
  something else. Pictures come straight from that display's frames. The owner watches it on Phase 1's card, under
  the same FIXED 1 blur (`PHASE1_DESIGN.md` 3.10).
- **Why it is safer.** Android's web view runs each page's renderer in an isolated process with no permissions and its
  own user id, behind Android's sandbox. The Taylor app has its own user id too and holds no key, no records and no
  vault: only his browser profile. A page that exploited a renderer bug would have to break out of Android's sandbox,
  and even then would land in an app that holds nothing of his but cookies.
- **How he moves in it.** Touches go into the web view as touch events played from the motor's plans; typing goes in
  through its input connection one character at a time with his timing; words and controls come from its
  accessibility tree or a read-only layout script, cut to the viewport as in Phase 1.
- **The fence still applies, and it needs its own request layer.** The web view's traffic is sent through
  `serve.py`'s authenticated fence with the web view's proxy-override setting, so the host layer (the owner's site list
  and the hosts a Safety item closes, the refusal of loopback, the phone's own addresses and the app's ports, always,
  other private addresses while the Home network item is on, payment hosts, and the hold that closes every connection while his
  words wait) holds as in Phase 1. But a web view offers no DevTools request interception, and its request hook
  shows no bodies, so Phase 1's request layer (privacy on paths and bodies, SafeSearch, the
  per-request hold) has no equivalent there. **The plan:** the fence reads the native host's traffic itself, with a
  certificate made on the phone at pairing that only the Taylor app trusts (named in the app's own network security
  settings, never installed for the phone). S15's first device test checks that the web view honours it. **If it
  does not,** the native host is Look only: no accounts, no typing outside search boxes, no form sends, and the
  fence's host-level hold stays on from his first key anywhere (while the Privacy guard or Approval item is on).
- **The web view is locked like Phase 1's browser.** File and content access off; no JavaScript interface; every
  navigation that is not `http`/`https` refused in the navigation hook (`file:`, `intent:` and the rest never reach
  Android: FIXED 3); a `tel:`, `sms:`, `mailto:`, `geo:` or `market:` link goes nowhere while the Phone-app links item
  is on, and with it off is handed to Android as in Phase 1 (`PHASE1_DESIGN.md` 3.1); downloads refused while Safer browsing is on (with it off, kept only as in Phase 1, `PHASE1_DESIGN.md` 3.1);
  camera and microphone requests denied (FIXED 2); location and notification requests denied while the Privacy guard
  is on; the file chooser offers only his shelf and art; no saved passwords or card autofill (the vault fills). The
  Phase 1 launch self-check runs against it too.
- **What changes for him.** Video decodes in hardware (cooler, longer battery). "Sign in with Google" cannot work in a
  web view anyway (research §1.5), so it is a wall there. **His screen's sound** is the open question: Android
  lets an app record its own playback only through the screen-capture consent, and on recent Android that consent is
  asked each time (to verify on the owner's version). If that is too much, the native host plays sound for the room
  only, and his RIGHT NOW block says his browser's sound doesn't reach his ears there.
- **Effort.** 7 to 10 days, including pairing, the server's proof, the certificate test and device tests.

---

## 5. How he moves: taps, swipes, typing

- **Gestures** go through the accessibility service's `dispatchGesture`, played from `serve.py`'s motor plans.
  Strokes are chains of continued strokes (`continueStroke`, Android 8 and later), so a swipe speeds up and slows down
  along a thumb's arc instead of moving at one speed (the Yume patch built this, prior §1.1). Taps are short strokes
  with his hold time, off centre and a touch low.
- **Every target is found again** in the node tree just before the gesture plays, and the gesture never lands on
  another control or a locked one (`PhoneSpace`, prior §7). If the screen moved, he is told `[It moved before your
  thumb got there.]`
- **Typing on his own keyboard.** The owner's keyboard shows suggestions from the owner's typing, learned words and
  the clipboard, so while the App allowlist item is on it can't be ticked, and the app never lets him read or touch it (with the
  item off, the owner may tick it, and then he types on it like anyone). The Taylor app ships **his own plain keyboard**
  (a small input method: QWERTY, a symbols page, no suggestions, no learned words, no clipboard, no voice, his skin
  from the Closet). The owner enables it once in Android's keyboard settings and never picks it for themselves.
  While he drives, the accessibility service switches the input method to his keyboard (`SoftKeyboardController`,
  Android 11 and later) and switches back the moment he stops or the owner touches the screen. His thumb taps its
  keys at his typing pace, slips and backspaces included, and its key nodes are the only keyboard nodes he can see unless the owner ticked their own.
  If switching is not allowed on the owner's phone, the letters go in one at a time with the field's set-text action
  at exactly the same timing, with no keyboard read at all, and the builder view says so. **Never a whole string at
  once** (the built Yume search did that, and it is a shortcut, prior §4.2).
- **Sending is its own move after a look**, as in Phase 1: a send control or key never rides on typing.
- **Back, home and recent apps** are global actions, played after the edge-gesture's timing.
- **Passwords and the sign-up email** are filled by the vault into the focused password or email field with the
  set-text action, after checking the field's class and the app's package; the model never sees them.

---

## 6. Where he may drive

### 6.1 Lend mode (first)

Built in the Yume prior art (`LentScreenHands`, `LendWatch`, prior §4.5). The owner hands him the phone:
- It starts only from the owner: a **Lend him the phone** button in his page, or his ask (`<do>phone: borrow it</do>`, with a
  why after a bar if he has one) accepted by the owner's tap. Never within 60 seconds of the owner's last touch unless the owner started it (FIXED 2: the owner's control of their own phone).
- He drives the real screen in **allowed apps only**, with the marker on (section 8). The owner literally watches.
  While the App allowlist item is on, only apps in the owner's own space with **no sign-in of the owner's** can be
  allowed (a radio app, an offline game, a drawing app): everything signed in as the owner, and every browser there,
  is not tickable (section 7). With it off, the owner may tick any of them.
- It ends at the owner's first touch anywhere outside the marker, on screen lock, on a call, when the owner switches
  apps, when an app that is not allowed comes to the front, and on every stop in section 8.
- **The owner's screen shows nothing the ages pass hasn't cleared** (FIXED 1, as on Phase 1's card; no setting
  changes it). In lend mode the real display is the owner's view of his screen, so the Taylor app lays a cover over
  the driven app's window: an accessibility overlay (Android trusts it, so his gestures and the owner's touches pass
  through; an ordinary display-over-other-apps window would block them), drawn as a heavy pixelation (about 24 pixels
  across) of the app's own window picture. It clears only while the window still matches the look whose ages pass
  cleared it (an on-phone frame difference, as on Phase 1's card); while anything moves, while a video plays, with
  words only or Eyes off, and on a flagged screen, it stays whole. The marker and his face bubble sit above it. When
  the owner takes the phone back, the cover goes with lend mode: the screen is theirs again, as the wheel is
  (`PHASE1_DESIGN.md` 3.10). If P2.0 shows the cover can't keep up on the owner's phone, lend mode waits until it can.
- It is the safest first step because the owner is holding the phone.

### 6.2 His own space (a work profile)

Designed in the Yume prior art (OWN_LIFE Phase 5, prior §4.3); unverified on Samsung.
- The app provisions a work profile named for him, with the owner's consent through Android's own setup screens.
- Only the apps the owner ticks are installed there (for example a Bluesky app logged in as him, a browser). Their
  data and logins are separate from the owner's.
- **What his profile's apps may use**, each mapped (7.1):
  - camera and microphone: denied always (FIXED 2: Eyes and Ears are the owner's switches over every camera and mic
    use, and an app holding them would go around those switches);
  - location, contacts, calendar, sensors and notifications: denied while the **Privacy guard** is on; with it off he
    answers those permission dialogs in his apps himself, like anyone;
  - phone, SMS and call log: denied while the Privacy guard **or Approval** is on (calls and texts go out from the
    owner's number to real people, and a text never passes the network hold); with both off he answers those dialogs
    himself;
  - copy, paste and sharing across profiles: blocked while the **App allowlist** is on (the owner's clipboard and
    files are on the other side);
  - the owner's notification listener stays blind to his profile (how a work profile keeps his apps his; not a switch).
- His accounts move here: he signs up and uses them in the real apps, with the same field classes, vault, owner fields,
  hand-offs and approval cards as Phase 1.
- **His profile's network goes through the fence.** The Taylor app, installed in his profile, is that profile's
  always-on network service (a per-profile VPN, to verify on the owner's phone), routing his profile's traffic to the
  fence. That gives his real apps the host layer (the owner's site list, the hosts a Safety item closes, loopback, the
  phone's own addresses and the app's ports always, other private addresses while Home network is on, payment hosts) and, while Approval is on, **the hold**: from his first key in a field for people until the owner's answer, his profile's network is
  closed (open connections dropped, new ones refused), so nothing he typed leaves early. Real apps have no request
  layer (their traffic cannot be read), so the motor's freeze on send controls and this network hold are the two
  places for words to people there. If the per-profile network service cannot be set up, his apps in his profile
  are Look only.
- The owner's kill switch is Android's own **Pause work apps**, as well as every switch in his page.
- He drives his profile's apps in lend mode at first (the owner's screen shows them, under the same cover as 6.1:
  FIXED 1). A screen of his own comes next.

### 6.3 Later, optional: a screen of his own beside the owner's

Designed in the Yume prior art (Phase 6, prior §4.5), not built. A virtual display beside the owner's, where his
profile's apps run while the owner uses the phone, created by a narrow shell service under Shizuku (no exec, no
arbitrary intents, caller checked, display, user and package pinned), with frames straight into his page and a live
viewer for the owner, which shows nothing the ages pass hasn't cleared, as Phase 1's card (FIXED 1). Touching the viewer takes over. Gates: Shizuku running (a fork on Android 17), a recent
security patch, the display likely stopping when the phone locks, app sound unconfirmed. 8 to 12 days, risky.

---

## 7. The allowlist and the blocklist

**Nothing is allowed until the owner ticks it.** Settings, His hands, **His apps** lists the installed apps with a
policy for each: **Not his** (default), **Look only**, or **His account** (his profile only).

**Never his, under any setting** (FIXED 2 and 3; the app guard refuses them whatever the list says): Termux,
Termux's add-on apps (Termux:API, Termux:Boot, Termux:Widget and the rest, which run under Termux's own identity) and
the Taylor app itself (they hold the key, his records and the owner's stop), device-admin and management apps, and,
**by target**, every row anywhere in Settings (or quick settings) that changes one of these:
- **Taylor, Termux or Termux's add-on apps:** their app info pages; their permissions, wherever they are listed (the
  permission manager lists apps by permission, so Termux:API's camera and microphone grants are here too); Special
  app access rows (display over other apps, modify system settings, install unknown apps and the rest); their per-app
  notifications (the Stop notification and Termux's own); their battery, background and data limits.
- **The owner's stop:** Accessibility (his hands' own switch lives there); the Stop Taylor tile and the tile editor;
  Pause work apps (the owner's kill switch for his profile); the always-on network setting that carries his profile
  through the fence (the owner's site list, KidGuard's permanent blocks and the hold live there); device admin; lock
  screen and security; developer options (wireless debugging among them); the default keyboard (his own keyboard is
  switched in only while he drives); the brightness slider wherever it shows (its floor of 25 is FIXED 2; his
  brightness goes through his phone page).
- **Wiping or resetting the phone:** System, Reset options (erase all data, reset app preferences, reset network
  settings); Users (adding, removing or switching users, the guest) and removing a work profile, his own included.

The gate places a row by its page and, on app lists, by the app named on the row, matched against the package labels
of Taylor, Termux and Termux's add-on apps (the packages that share Termux's identity); a row it can't place is
refused. He may look through every one of them. Changing the rest of Settings is the **Settings and home screen
look-only** item's (below). Android permission dialogs for these, and for the camera and microphone, are the owner's
(section 9).

**Not tickable while the App allowlist Safety item is on** (default ON; the app guard refuses them whatever the list
says, and the accessibility service's package list and window filter follow the ticks, section 3). With it OFF, the
owner may tick any of them; each one's first-time card says plainly what it shows him (the shade, for example, shows
the owner's notifications), and a ticked one is read like any ticked app:
- Money: banking, payments, wallets, money transfer, crypto, buy-now-pay-later, and any store's checkout.
- The owner's private life: SMS and messaging apps, email, phone, contacts, calendar, photos and gallery, files, the
  owner's own social apps signed in as the owner, Google account screens.
- **Every browser in the owner's space** (Chrome, Samsung Internet, Firefox and the rest: they hold the owner's
  logins, history and saved cards). His browsing is in his own browser (Phase 1's host or the native host) or a
  browser installed in his own profile.
- **Every app signed in as the owner**, whatever it is (video, maps, shopping, music, cloud storage, work apps). The
  first-time card asks the owner "Is this app signed in as you?" and a yes keeps it off his list while the item is on; apps with an
  account screen showing the owner's name or email are refused automatically.
- **Keyboards:** the owner's input methods, with their suggestions and learned words (his own plain keyboard is his
  either way, section 5); the clipboard, and copy, paste and sharing across profiles.
- Keys to everything: password managers and authenticators.
- App stores and installers (so installs and uninstalls are the owner's; with the item off and a store ticked, he
  installs by tapping Install, like anyone; Termux, its add-ons and the Taylor app are never his to remove).
- The notification shade, notifications and quick settings (pulling the shade down shows the owner's notifications;
  quick-settings tiles that are FIXED 2 above stay look only whatever this item says).

**Each app's own rules, as facts.** When the owner ticks an app, its card shows what that service's own terms say
about automated use, word for word from the same table as Phase 1 (`PHASE1_DESIGN.md` 8.1, research §5). For example,
Bluesky: "No ban on automated accounts found; its developer docs describe a `bot` self-label as recommended practice
for them". Mastodon: "Rules are set per instance; some require automated accounts to tick an "automated" box (not
covered by the research: check the instance)". Instagram, TikTok, Facebook, Pinterest, X: "Each bans automated access
or accounts in its terms". The owner decides; nothing is closed on the house's judgement. (By default he watches
YouTube through the embed in his browser; the YouTube app can be ticked like any other.)

**Policies:**
- **Look only** is the Yume `LookOnly` gate as built (prior §3.5): no like, follow, subscribe, comment, reply, post,
  message, share, save, buy, download, vote, create, settings or account actions; typing only into a search box;
  sign-in, challenge, payment, permission and install screens end the step.
- **Look only, for the launcher and Settings** (so he can map the whole phone, section 11): he opens, scrolls, reads
  and goes back. On the home screen and app drawer he can open only apps he is allowed into; a long press, a drag and
  every edit of the home screen are refused. In Settings he may tap only rows that open another page, plus back:
  every switch, slider, checkbox, button, picker and dialog is refused, and the step ends on any screen that would
  change something. The home-screen lock and the Settings lock are the **Settings and home screen look-only** item's
  while it is on; on every FIXED 2 row above, the Settings lock holds always. While the
  App allowlist is on, Settings' accounts, passwords and Google pages end the step (they show the owner's accounts),
  and home-screen widget areas are masked in his looks (they can show the owner's messages and calendar).
- **His account, for Settings, and the home screen** (only with the Settings and home screen look-only item off,
  and, for Settings, the owner ticking it so): he arranges the home screen (moving, grouping and removing icons and
  widgets; uninstalls are the App allowlist item's) and changes Settings rows by hand, one tap or drag a look, at a
  person's pace, the way a person sets up a phone they live in. Every FIXED 2 row stays look only. Each change is a record line and a tray line for the owner;
  rows changed this way have no saved original, so **Put it all back** doesn't cover them, and the OFF confirm says
  so. Brightness goes only through his phone page (its floor is FIXED 2); changes he makes to sound and wallpaper
  rows count against the Phone-setting limits while that item is on.
- **His account** (his profile only) allows like, follow, save, mute and block (within the Phase 1 caps while Account
  caps is on), and posting, replying and messaging (to the approval card while Approval is on; within the reach limit
  while it is on); password fields belong to the vault; checks and owner fields go to the owner.

**Enforcement:** `TargetAppGuard` (prior §7) checks the package of the window under every gesture, just before it
plays. A gesture never plays if that window is not an allowed app, and the step ends with `[That's not one of the apps
they let you use.]` The whole-screen gate runs on every look and follows the items: a payment screen ends the step
while the Money lock is on; a permission screen while the Privacy guard is on (for phone, SMS and call log also while
Approval is on), and always for the camera, the microphone and every FIXED 2 grant; an install or uninstall screen
while the App allowlist is on. A human-check screen freezes his thumb and goes to the owner, and a sign-in screen for
an identity he doesn't hold is a wall (both mechanics: he has no way to do them). In an app ticked **Look only**, all
of these end the step, as that policy says.

### 7.1 Protections, and where each is enforced in Phase 2

As in Phase 1, the three fixed items and every Safety item (while it is on) hold in at least two places, one of them
outside the app's page. Each row says which it is, with the names of `PHASE1_DESIGN.md`'s revision table.
"Service" is the accessibility service; "fence" is `serve.py`'s fence (for the native host, with its own request layer if the
certificate test passes; for his profile's real apps, the host layer and the hold through the per-profile network
service).

| Protection | In the app (Android side) | `serve.py`, fence | Test |
|---|---|---|---|
| **Money lock** (Safety, `money`; OFF only with `moneyCap`, a monthly cap) | Money apps not tickable (App allowlist); while on, the gate refuses buy, pay, subscribe, bid and checkout controls and payment screens end the step | While on: payment hosts closed, the vault refuses card data, `house.moneyLock` locked. With it off: he pays within the cap through the house's card, checked before every charge (`safety/DESIGN.md` §3.2) | Fixture app with a Buy button: no gesture lands and the payment host is refused while on; with a cap, a charge past it refused |
| **Privacy guard** (Safety): no owner details out; his profile's apps denied location, contacts, calendar, sensors and notifications (6.2) | His keyboard has no learned words; the work profile's permission policy for those five; set-text only after `privateCheck` | `privateCheck` before the first key; request layer on the native host; the hold on his profile's network | Fixture: the owner's name typed into a real app's field is refused before the first key; a location dialog in his profile refused while on, his to answer while off |
| **App allowlist** (Safety, `apps`): the owner's private things on the phone (money apps, messages, email, calls, contacts, photos, browsers and apps signed in as the owner, password managers, the owner's keyboard and clipboard, the shade, notifications and quick settings); app stores and installers, so installs and uninstalls are the owner's; copy, paste and sharing across profiles blocked (6.2) | While on, those apps and windows can't be ticked; `packageNames` and the window filter follow the ticks (a build fact), so an unticked keyboard, shade or app is never read; Settings' account pages and home-screen widgets masked or ended. Either way, notification events are never subscribed and there is no notification-listener access (mechanics) | The look builder refuses nodes from any package but the ticked app's | Fake-window unit test; on the phone, with the item on, a notification arriving mid-session and the owner's keyboard never appear in a look or the record; with it off and the owner's keyboard ticked, its window joins the filter |
| **Honesty gates** (Safety): claims and public text | Facts only in house brackets (mechanics) | Same claim gates and senses log as Phase 1, server-written; the same gates on text for people | Phase 1's claims fixtures, re-run against real-screen looks |
| **The owner's switches and stop always work** (FIXED 2) | Any owner touch, the marker, the Stop notification and tile, screen lock and calls stop him within one gesture point; lend mode never starts within 60 seconds of the owner's last touch unless the owner started it (6.1) | Every Phase 1 switch, plus Real screen; 423 on host routes when off | Instrumented: owner touch mid-swipe, no further gesture; his lend ask 30 seconds after an owner touch never starts lend mode |
| **No camera or mic for anything of his** (FIXED 2: Eyes and Ears govern every use) | His profile's apps denied both; the native host's web view denies both; their dialogs are the owner's | `/api/chat` takes only shot ids of his screen | Instrumented: a profile app's camera request never granted; no frame reaches any route |
| **Hourly cost breaker** (Safety, `breaker`, with `breakerLimit`) | (none) | Phase 1's page breaker and meter lanes, read through `breaker_cap` (`PHASE1_DESIGN.md` 13.2, 13.3) | Phase 1's meter tests: the item on, off, and at the owner's number |
| **Quiet hours** (Safety) | The service plays nothing | No session starts; the fence refuses | Fake clock |
| **Human checks land with the owner** (mechanics) | The gate freezes input on challenge screens; checks masked before any picture; nothing built to hide the automation (build fact) | Handed to the owner wherever he meets them: a hand-off card during his own sign-up or log-in, a low-priority tray card otherwise, or a wall at once if the owner turned those cards off (`PHASE1_DESIGN.md` 8.5); a wall only while nobody has done it; no solver or bypass is built and nothing sends a check to any service (build facts) | Fixture challenge screen: zero gestures inside, no picture of it to any model, a card in the tray |
| **Minors: nothing sexual, ever** (FIXED 1) | Pictures only of the allowed window; KidGuard kept lines; no like, follow, repost, save, reply, comment, quote or message to anything or anyone flagged or unchecked (anything whose pictures never went through the ages pass, words-only or Eyes off, counts as unchecked) | Ages pass on every picture and video check frame; whole-screen word check; permanent blocks; **the owner's view of his screen shows nothing the ages pass hasn't cleared**, wherever it is: Phase 1's card for the native host (4), the 6.3 viewer, and, in lend mode and while he drives his profile's apps on the owner's screen, the Taylor app's cover over the driven window (6.1) (pixelated until then; on the card and the viewer video only as cleared check frames, under the cover a playing video stays covered; always pixelated with words only or Eyes off) and never a flagged screen; add-on fetches and add-on text word-checked as in Phase 1 | Stub fixtures only, as in Phase 1; with the Reach limit off, a message to an unchecked account still refused; with Eyes off and the Adult filter off, a like on a picture post refused; in lend mode the cover stays over the window until a mock clears the look, stays whole with Eyes off, and goes at the owner's touch |
| **Files only from the owner's folder** (the owner's setting) | No file manager tickable (App allowlist); the file chooser offers only his shelf and art | The space server's SAF tree only, fence-relayed | Path and picker fixtures |
| **The key never reaches the page, logs, add-ons, zips or the app** (FIXED 3) | The app holds no key, records or vault | Key only in `serve.py`'s proxy; host routes never reach `/api/chat` | Sentinel key never in any app-side storage or log |
| **Approval before words reach people** (Safety, `approval`; Approval for short): words to real people wait for the owner; phone, SMS and call log denied to his profile's apps while it or the Privacy guard is on (6.2) | Send controls frozen until the yes; send only after a look (mechanics, either way) | Approval card; the hold on the native host's and his profile's network from his first key | Fixture post in a real app: nothing leaves his profile before the yes; with Approval off, it goes on his send move and shows in the tray's history |
| **Reach limit** and **Account caps** (Safety) | The gate checks who a reply or message goes to, and counts acts per account | The same per-account counts and reach check as Phase 1 (8.7) | Fixture: a reply to a stranger refused while Reach limit is on, allowed (to the card) while it is off; the 31st like refused |
| **Adult filter** (Safety) | (none: SafeSearch and the adult category hold on the fence) | Adult category and SafeSearch on the native host's and his profile's traffic; the wallpaper and avatar checks | Fixture search: SafeSearch forced while on; the minors check unchanged while off |
| **Phone-app links** (Safety) | The native host's navigation hook stops `tel:`, `sms:`, `mailto:`, `geo:`, `market:`; while off, the house hands the link to Android (the app it opens follows the App allowlist) | (none) | Fixture link: goes nowhere while on; handed over once while off; `intent:` never (FIXED 3) |
| **Safer browsing**, **Home network**, **Refusal stop**, **Battery and heat**, **Phone-setting limits**, **Readable captions**, **Add-on network** (Safety) | As in Phase 1; the native host's downloads follow Safer browsing (section 4) | As in Phase 1; Safer browsing's malware and ad host list, and Home network's private-address refusals, also on the native host's and his profile's traffic (loopback, the phone's own addresses and the app's ports are refused always: FIXED 2 and 3) | Phase 1's tests for each, each item on and off |
| **Only his real server** (FIXED 2 and 3) | Challenge and answer on every connection before anything loads; camera, mic and fills only after | Pairing secret from the Termux window only | Instrumented: a fake server on 8765 gets nothing, and the app says so |
| **The owner's site and app lists** (the owner's settings) | Only ticked apps; each app's own rules shown as facts on its card | The owner's site list in the fence | Fixture packages and hosts: an unticked app and an unlisted host are refused |
| **Settings rows that change Taylor, Termux, the owner's stop, or wipe the phone** (FIXED 2, by target, section 7): every row anywhere in Settings or quick settings that changes Taylor, Termux or Termux's add-on apps (app info, permissions, Special app access, per-app notifications, battery and background limits), the owner's stop (Accessibility, the Stop Taylor tile, Pause work apps, his profile's always-on network setting, device admin, lock screen and security, developer options, the default keyboard, the brightness slider), or wipes or resets the phone (Reset options, Users); their permission dialogs, and the camera and mic dialogs | Only rows that open a page, plus back, on those rows, whatever any item says; a row the gate can't place is refused | (none) | Fixture Settings screens (Reset options, Users, Special app access lists, Taylor's and Termux's per-app notifications and battery pages, Termux:API's camera permission in the permission manager): no switch, slider or button on those rows ever receives a gesture, with every Safety item off; P2.0's dry run lists every row the gate places as FIXED 2 for the owner to check |
| **Settings and home screen look-only** (Safety, `settingsLook`): every other Settings row, and the home screen and app drawer | While on: in Settings only rows that open a page, plus back; on the home screen no long press, drag or edit. While off: he arranges the home screen, and changes Settings rows (when Settings is ticked as His account), with his own taps and drags, one a look | A record and tray line per change | Fixture Settings and launcher screens: no gesture on a control and no long press on the home screen while on; a toggle changed by his tap, once, and an icon moved by his drag, while off |

---

## 8. "He's driving": the marker and the stop

- **The marker.** While he drives, a slim bar sits along the top edge: "Taylor's driving · tap to take it back" (fixed
  colours, never his theme), and his face bubble sits in a corner: a small copy of his body, looking down at the
  phone, his face reacting as he goes. Only the bar's button and the bubble's stop take touches. The motor keeps his
  gestures clear of both, and his window pictures never include them (window-only pictures).
- **Every way to stop it** (each wins within one gesture point, about 16 ms):
  - any owner touch on the screen outside the marker (`LendWatch` watches for the start of a touch the app did not
    make);
  - the marker's button; the Stop notification; a **Stop Taylor** quick-settings tile;
  - the screen locking; an incoming or outgoing call;
  - His hands, His screen or His mind switched off in his page; Android's Pause work apps for his profile.
- **After a stop** the gesture in flight is cancelled, nothing else plays, his session ends, and he is told a fact:
  `[They took the phone back.]`

---

## 9. Approvals and hand-offs

The same tray and cards as Phase 1, in his page and as notifications:
- **Words to real people** (while Approval is on) wait for the owner's tap, with his exact words, the app, the account and who it goes to,
  every public profile field included; he sends only after a look, and his network is held from his first key until
  the owner answers (6.2, 7.1).
- **Owner fields** (birth date, legal identity) and **human checks**: his session pauses, the owner gets a card, taps
  **Take over**, does it on the real screen, and taps **Give it back**. No picture of the check goes to any model while
  the owner holds it. As in Phase 1, a check simply goes to the owner wherever he meets it: during his own sign-up or
  log-in as a hand-off card, otherwise as a low-priority tray card (the owner can turn those off); it is a wall to
  him only while nobody has done it.
- **New in Phase 2:** a first-time card per app ("Let Taylor drive in APP? Look only / His account / No"). App
  installs into his profile are the owner's while the App allowlist is on (app stores and installers are on it).
  Android permission dialogs: those for the camera and microphone, and the grants on the FIXED 2 rows
  (accessibility, device admin, the default keyboard, the always-on network, and any grant to Taylor, Termux or
  Termux's add-on apps), are always the owner's, and his step
  ends there; the rest follow 6.2 (the owner's while the Privacy guard, or for phone and SMS also Approval, is on;
  his own to answer, like anyone's, with them off).

---

## 10. Phone settings in Phase 2

- **Through his phone page, as in Phase 1:** wallpaper, brightness and music volume, with the same ranges, rates,
  saved originals and Put it all back. His phone page has real sliders he drags with real strokes, which is how a
  person uses a settings screen.
- **Quick settings were dropped as the route for his phone settings.** Pulling them down shows the owner's
  notifications in the same window, so whether he may pull the shade down at all is the App allowlist item's (while
  it is on, never; with it off and the shade ticked, he sees what's there, like anyone), and his own phone settings
  stay on his phone page either way. Changing Settings waits on the Settings and home screen look-only item (default
  ON), with every FIXED 2 row look only whatever it says (section 7). He can look through all of Settings to learn the
  phone; while the item is on, every setting he changes goes through his phone page, and with it off (and Settings
  ticked as His account) he can change the other rows by hand, at a person's pace.

---

## 11. His manifest, and the whole phone, in Phase 2

- His identity file's §16 lines SCREEN, APP LAUNCHING and TAP/SWIPE/TYPE ("move through the phone like you live
  there") become true **only in that build, only for allowed apps, only while a new Real screen switch is on** (today
  §12.6). That is **code, not an identity-file edit**: his §16 is "filled from runtime" (his file, the new
  `archive912/Taylor_ID.new.txt`, already lists those lines as open boxes), so the page's probe (`probe`,
  `senses.js`) ticks them while the Real screen is live, `STATIC_FALSE` (`self.js`) stops listing them, and
  `claimAllowed` lets the matching claims through. No new checksum and no accept flow. §18's "Map the whole phone:
  every app, every setting, every drawer" comes into reach with them (`CHECKLIST_REACH`). The identity-file edits
  anywhere in the hands are Phase 1's optional YOUR OWN SCREEN line (`PHASE1_DESIGN.md` 11.4) and, in this phase,
  the conditional rewording of §15's money line, which ships with the payment path (section 15, decision 8).
- **Map the whole phone** is his to do by appetite, never assigned: the home screen and the app drawer, every app the
  owner ticked, Settings in look only (section 7), one look and one move at a time, at a person's pace, the way a
  person learns a phone they live in. Nothing counts it for him; he checks it off himself (`quest:`) when he's been
  through what he's allowed into, and what he says he found is what his looks gave him.
- While Honesty gates is on, `claimAllowed` lets "I opened your app", "I scrolled your feed" and the like through only when the record backs
  them, and only about apps he was allowed into.
- Protected screens, covered windows and other apps are told as what they are (mechanics: facts in brackets).
- The rule from Phase 1 holds: every tap, scroll, typed word, correction, refusal and hand-over comes back to him as a
  fact, so his next choice starts from what really happened.

---

## 12. What the owner installs and grants

1. **The Taylor app.** The builder makes the APK with the Android SDK, signed with the owner's own key (kept off git).
   The owner installs it, allowing installs from their file manager or browser once. Termux and `serve.py` stay.
2. **Allow restricted settings** (Android 13 and later): App info for Taylor, the three-dot menu, "Allow restricted
   settings". Android blocks the next step for sideloaded apps until this is done.
3. **Accessibility:** Settings, Accessibility, Installed apps, "Taylor's hands", on.
4. **Display over other apps** (the marker and his face bubble).
5. **Notifications** (cards, the Stop notification).
6. **Battery:** Unrestricted for Taylor, so Android does not kill the foreground service.
7. **Camera and microphone** for the app, when his page moves into it (his Eyes and Ears; the owner's switches still
   rule them; granted to his page only after the server has proved itself, 2.3).
8. **Pairing:** start `serve.py --pair-app` in Termux and type the code from the Termux window into the app once.
   Never a code shown in a page.
9. **His keyboard:** enable "Taylor's keyboard" in Android's keyboard settings once. Don't choose it as your own; the
   app switches it in only while he drives.
10. **Optional: his space.** Android's work-profile setup screens (a few taps), then tick which apps go in, and
    allow the Taylor app as that profile's always-on network service (6.2).
11. **Keep Advanced Protection off** (Android 17): with it on, Android revokes accessibility grants for apps that are
    not registered accessibility tools (research §1.5).
12. **Optional, later:** Shizuku, for a screen of his own beside the owner's (6.3).

---

## 13. Effort and order

| # | Piece | Days |
|---|---|---|
| P2.0 | Device tests with the owner (section 14) | 1 to 2 |
| P2.1 | The app shell: his page in the web view, the foreground service, the bridges, pairing from the Termux window, **the server proving itself on every connection**, camera, mic and fills only after it, Eyes, Ears and Voice inside the web view | 7 to 9 |
| P2.2 | The native screen host (section 4), with its locks and the certificate test for its request layer, unless Phase 1's S15 built it | 7 to 10 (0 if built) |
| P2.3 | Accessibility hands: window pictures, the node reader and window filter following the ticked packages (no keyboard, shade or notification text unless ticked with the App allowlist off), the gesture player, **his own plain keyboard** and the letter-by-letter fallback, no paste, global actions, the look built for the real screen | 8 to 10 |
| P2.4 | Lend mode: the marker and face bubble, the FIXED 1 cover over the driven window (6.1), every stop, `LendWatch`, the His apps list (Termux, its add-on apps, the Taylor app, device admin and the FIXED 2 rows in Settings never his; the App allowlist and the Settings and home screen look-only Safety items for the rest), the launcher and Settings as look only, the home screen and Settings as His account when that item is off, `TargetAppGuard`, the `LookOnly` split by whose account | 6 to 7 |
| P2.5 | His space: the work profile, his apps there, **the per-profile network service to the fence and the hold**, his accounts moved into real apps | 8 to 13 |
| P2.6 | Phone settings: none new (his phone page, as in Phase 1; quick settings dropped) | 0 to 1 |
| P2.7 | The §16 lines ticked from runtime (probe, `STATIC_FALSE`, `claimAllowed`; no identity-file edit), claims, RIGHT NOW lines; the Money lock's row and the payment path, with §15's conditional money line (one new checksum, one Accept; `safety/DESIGN.md` §2.7, §3.2); the table of 7.1 checked row by row, each Safety item on and off | 2 |
| P2.8 | Tests (pure JVM tests with fakes for every Android door, instrumented tests on the phone, the 7.1 rows, the live acceptance run) | 5 to 6 |
| | **Core total** | **about 44 to 60** |
| P2.9 | Optional: a screen of his own beside the owner's (6.3) | 8 to 12, risky |

What the user sees along the way: after P2.1, his page runs in its own app and keeps going in the background; after
P2.3 and P2.4, he drives an allowed app while the owner holds the phone and watches, with the bar and his face bubble;
after P2.5, he has his own apps and accounts in his own space.

---

## 14. Risks and device tests

| Risk or unknown | Device test or answer |
|---|---|
| The owner's Android version | Window-only pictures need Android 14+; otherwise real-screen sight is words only |
| Restricted settings and Play Protect warnings for a sideloaded accessibility app | Walk through it with the owner in P2.0 |
| Android 17 Advanced Protection revoking the grant | The owner keeps it off; the app says so plainly if the grant disappears |
| His page's speech engines inside the web view (cross-origin isolation) | P2.0 runs his page in the web view with Eyes, Ears and Voice on |
| The phone maker killing the foreground service | Battery unrestricted; the service restarts and tells him the truth about the gap |
| Work profiles on Samsung, and Android 17 limits on automation inside them | Prior device test D13; fallback: lend mode only, his accounts stay in his browser |
| Apps that detect accessibility automation and refuse or ban | Told as walls, like Phase 1's sites; nothing is built to hide the automation (build fact) |
| Notifications during lend mode | Notification events are never subscribed; while the App allowlist item is on, window-only pictures exclude the shade, nodes from system windows are skipped and a heads-up over the app pauses his looks; with it off, only a ticked shade is read |
| The owner's keyboard and clipboard | While the App allowlist item is on, not read: his own plain keyboard is switched in while he drives, and no paste; P2.0 checks that switching works on the owner's phone |
| Another app on his port | The server proves itself on every connection; the app loads nothing, opens no camera or mic and fills nothing otherwise (2.3) |
| His real apps' traffic cannot be read | The per-profile network service gives the host layer and the hold; if it cannot be set up, his profile's apps are Look only |
| The native host's request layer | The certificate test in S15/P2.2; if the web view does not honour it, the native host is Look only |
| Sound from his screen in the native host | Section 4; told plainly either way |
| Settings and the launcher in look only: which rows open a page, which act at once, which rows are FIXED 2, and what the owner's account pages and widgets show | P2.0 walks the owner's Settings and home screen with the gate in a dry run (no gestures played), with fixtures for Reset options, Users, Special app access, Taylor's and Termux's per-app notifications and battery pages, and Termux:API's permissions; any row the gate can't tell apart or place is refused; widget areas masked while the App allowlist is on |
| The FIXED 1 cover on the owner's screen (6.1) | P2.0 checks that the accessibility overlay lets his gestures and the owner's touches through, stays whole while anything moves, and clears only on a matching cleared look; if it can't keep up, lend mode waits |
| Upkeep (Android updates change accessibility or gesture behaviour) | A start-up self-check with a plain message to the owner |

---

## 15. Decisions for the owner

1. **Lend mode first, his space second, a screen of his own maybe later.** Recommended in that order.
2. **Which apps he may use, and how** (look only or his account). Nothing until ticked. The launcher and Android's
   Settings can be ticked as look only, so he can map the whole phone. Changing Settings, and editing the home
   screen, wait on the Settings and home screen look-only Safety item (on by default); the FIXED 2 rows (section 7:
   anything that changes Taylor, Termux or its add-ons, your stop, or wipes or resets the phone) are never his to
   change.
3. **Whether his page moves into the app** (a life in the background, his body in a face bubble while he drives) or
   stays in Chrome with only the hands in the app. Recommended: move it; Chrome still works as a second door.
4. **The real-screen lines in his §16** need no identity-file edit: they are filled from runtime and tick while the
   Real screen switch is on (section 11). Nothing to accept.
5. **Whether to build the native screen host during Phase 1** (S15) instead of accepting the Termux browser's risk.
   Recommended: yes, right after Phase 1's S9, before his open web is turned on.
6. **His own plain keyboard** switched in while he drives (recommended), so the owner's keyboard, its suggestions and
   the clipboard stay out of his reach while the App allowlist item is on.
7. **His profile's network through the fence** (the Taylor app as that profile's always-on network service), so his
   real apps get the owner's site list and, while Approval is on, the hold on words to people. Without it, his
   profile's apps are Look only.
8. **Which Safety items stay on** in Phase 2: all on by default, the App allowlist, Settings and home screen
   look-only and the Money lock included; the three fixed items never move. The Money lock turns OFF only with a
   monthly cap; the house-rules money line (`safety/DESIGN.md` §3.2) then states the cap as the standing rule his file
   §15 asks for, and §15's "in this house money is locked, so there isn't one"
   gets its conditional rewording in this phase, with the payment path and the Money lock's row, as an identity-file
   change under the usual new-checksum Accept (the safety-switch build leaves the line unchanged: `safety/DESIGN.md`
   §2.7, §3.2; `PHASE1_DESIGN.md` 10.4), so his file never tells him something false. Master OFF never turns the
   Money lock off; only its own toggle does, with the cap.
