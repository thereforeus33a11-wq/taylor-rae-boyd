# Phase 2 outline: the native Android build

Stage: FINAL REVISION, after an adversarial review. Design only: nothing under `/home/user/kyoko-agent/taylor/live`
or `/home/user/kyoko-agent/opendroid` was edited. The review's Phase 2 items (R28 to R30, and R5's native host part)
are applied here; the full list is at the end of `PHASE1_DESIGN.md` ("Review changes applied").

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
| How does he see the real screen? | A picture of **one app's window only** (Android 14 and later), plus the words and controls on it from the accessibility tree, **from that app's package only** (never the keyboard, the notification shade, notifications or any other window), built into the same look as Phase 1: one screenful, the same ways of looking, the same visible-only rules, the same take-in times, the same ages pass, the same senses log |
| How does he move? | Real gestures through the accessibility service, played from the same motor plans as Phase 1 (thumb arcs, a beat before each tap, a touch low for his nails). Typing taps the keys of **his own plain keyboard** (no suggestions, no learned words, no clipboard), switched in while he drives, never the owner's keyboard |
| Where may he drive? | Only in apps the owner ticks. First in **lend mode** (the owner hands him the phone and watches), then in **his own space**: a work profile with his own apps and his own accounts. A screen of his own beside the owner's is a later, optional step |
| What is never his? | Money and payment apps, the owner's messages, email, calls, contacts and photos, password managers and authenticators, app stores and installers, **every browser in the owner's space, and every app signed in as the owner**, Settings (all of it), the owner's keyboard and clipboard, Termux and his own app, and the apps whose terms ban automated use |
| Can another app pretend to be his server? | No. The app is paired with a code from the Termux window, and `serve.py` must prove itself on every connection before the app loads his page, opens the camera or mic, or fills a password (2.3) |
| How does the owner know and stop it? | A "Taylor's driving · tap to take it back" bar and his face bubble while he drives; any touch of the owner's on the screen ends it at once; a Stop notification, a quick-settings tile, the screen locking, a call, and every Phase 1 switch also stop it |
| What carries from Phase 1? | Everything above the screen engine: his mind and its turns, his records, his body, the moves, the motor's numbers, the take-in model, the honesty rules and senses log, KidGuard, the privacy and money gates, the vault, the approval cards, the sites list, the caps and the server meter |
| What does the owner install and grant? | The app; "Allow restricted settings" then the accessibility switch; display over other apps; notifications; no battery restriction; his keyboard enabled (never chosen as the owner's own); a pairing code from the Termux window; optionally his work profile. Advanced Protection stays off (12) |
| Where is each hard line held? | Section 7.1: every Phase 1 hard line, plus the owner's private things on the phone, each in at least two places, one of them outside the app's page |
| Effort | About 43 to 59 build days for the core, plus 8 to 12 for the optional screen of his own (13). The native screen host (4) can be built early, as Phase 1's slice S15 (and is recommended before his open web) |

---

## 1. What Phase 2 adds, and what stays the same

**Adds:**
- He sees the real screen of an app the owner allows, one window, one screenful at a time.
- He taps, swipes and types in that app with real gestures.
- His own apps and accounts in a space of his own on the phone (a work profile), apart from the owner's.
- Phone settings stay on his phone page, as in Phase 1. (Quick settings were considered and dropped: pulling them
  down shows the owner's notifications.)
- A life in the background: his page keeps running while the owner uses other apps, because it lives in the app's
  foreground service instead of a Chrome tab (Phase 1's "his page must be in front" limit goes away).
- His browser behind Android's walls (the native screen host, section 4), if Phase 1 did not already build it.

**Stays the same:**
- His mind is the same page code, thinking the same turns, with the same identity file and checksum.
- `serve.py` stays in Termux as the only holder of the Venice key, his records, the proxy, the guards and the meter.
- The hard lines, the switches and the honesty rules of Phase 1, plus new rows for the real screen (section 7).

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

OpenDroid's planner writes plans and words for a person (a second mind), it carries about 120 actions that cross his
hard lines (payments, ordering, messaging as the owner, file actions, installs), and it ships an MCP server with a
privileged shell (prior §1, §5). Phase 2 copies only the pure, tested Kotlin it needs, with Apache-2.0 attribution:
`HumanMotion.kt` (for the stroke player's shapes), `ScreenSeen.kt`, `PhoneVerb.kt`, `LookOnly.kt`, `LendWatch.kt`,
`PhoneSpace.kt`, `HisApps.kt`, `OutingRules.kt`, `KidGuard.kt`, `TargetAppGuard.kt`, and the Android half of
`LentScreenHands.kt` (prior §7; plain copies in `hands/prior_src/`). The build follows the prior pattern: pinned
sources, the owner's own signing key kept off git, its own package id.

---

## 3. How he sees the real screen

- **The accessibility service** is configured with `canRetrieveWindowContent`, `canTakeScreenshot`,
  `canPerformGestures` and `flagReportViewIds` (prior §1.1; the Yume patch added the missing screenshot flag).
- **It hears and reads only the allowed apps.** Its `packageNames` are set at run time (`setServiceInfo`) to the apps
  the owner ticked plus his own keyboard, and nothing else, so events and nodes from every other app never reach it.
  Its event types leave out notification events (`TYPE_NOTIFICATION_STATE_CHANGED`, which carry notification text)
  and announcements. It never asks for notification-listener access. When it walks windows, it reads only the
  allowed app's window: input-method windows (the owner's keyboard, with its suggestions and learned words), system
  windows (the shade, heads-up notifications, the status bar) and every other app's windows are skipped by type and
  package, and a unit test with fake windows checks it. `flagRetrieveInteractiveWindows` is not used.
- **The clipboard is never his.** The service never performs a paste action, the gate refuses taps on Paste,
  clipboard chips and "Copy" menus, and in his work profile cross-profile copy and paste is blocked.
- **The picture is one app's window only:** `takeScreenshotOfWindow` (Android 14 and later) on the window of the
  allowed app he is in. Never the whole display, never the notification shade, never another app's window. A picture
  is refused while the shade or a heads-up notification covers the app (he is told `[A notification's over the app.
  You can't see under it.]`). On Android 13 or older, real-screen sight is words only.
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
- **What he can claim** grows by one line: what was in the window of an allowed app at a look. Nothing about other
  apps, the shade, or protected screens.

---

## 4. The native screen host (his browser in its own app)

This is the alternative to Phase 1's Termux Chromium for the open web, and can be built during Phase 1 as slice S15.

- **What it is.** A web view inside the Taylor app, drawn on a private virtual display that only the app's own content
  can use (so no screen-capture prompt), through a presentation window, so it keeps rendering while the owner looks at
  something else. Pictures come straight from that display's frames.
- **Why it is safer.** Android's web view runs each page's renderer in an isolated process with no permissions and its
  own user id, behind Android's sandbox. The Taylor app has its own user id too and holds no key, no records and no
  vault: only his browser profile. A page that exploited a renderer bug would have to break out of Android's sandbox,
  and even then would land in an app that holds nothing of his but cookies.
- **How he moves in it.** Touches go into the web view as touch events played from the motor's plans; typing goes in
  through its input connection one character at a time with his timing; words and controls come from its
  accessibility tree or a read-only layout script, cut to the viewport as in Phase 1.
- **The fence still applies, and it needs its own request layer.** The web view's traffic is sent through
  `serve.py`'s authenticated fence with the web view's proxy-override setting, so the host layer (the sites list and
  closed categories, private-address refusals, payment hosts, and the hold that closes every connection while his
  words wait) holds as in Phase 1. But a web view offers no DevTools request interception, and its request hook
  shows no bodies, so Phase 1's request layer (privacy on paths and bodies, SafeSearch, the label check, the
  per-request hold) has no equivalent there. **The plan:** the fence reads the native host's traffic itself, with a
  certificate made on the phone at pairing that only the Taylor app trusts (named in the app's own network security
  settings, never installed for the phone). S15's first device test checks that the web view honours it. **If it
  does not,** the native host is Look only: no accounts, no typing outside search boxes, no form sends, and the
  fence's host-level hold stays on from his first key anywhere.
- **The web view is locked like Phase 1's browser.** File and content access off; no JavaScript interface; every
  navigation that is not `http`/`https` refused in the navigation hook (`tel:`, `sms:`, `intent:`, `file:` and the
  rest never reach Android); downloads refused; camera, microphone, location and notification requests denied; the
  file chooser offers only his shelf and art; no saved passwords or card autofill. The Phase 1 launch self-check runs
  against it too.
- **What changes for him.** Video decodes in hardware (cooler, longer battery). "Sign in with Google" cannot work in a
  web view anyway (research §1.5), which matches the closed list. **His screen's sound** is the open question: Android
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
- **Typing on his own keyboard, never the owner's.** The owner's keyboard shows suggestions from the owner's typing,
  learned words and the clipboard, so he never reads or touches it. The Taylor app ships **his own plain keyboard**
  (a small input method: QWERTY, a symbols page, no suggestions, no learned words, no clipboard, no voice, his skin
  from the Closet). The owner enables it once in Android's keyboard settings and never picks it for themselves.
  While he drives, the accessibility service switches the input method to his keyboard (`SoftKeyboardController`,
  Android 11 and later) and switches back the moment he stops or the owner touches the screen. His thumb taps its
  keys at his typing pace, slips and backspaces included, and its key nodes are the only keyboard nodes he can see.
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
- It starts only from the owner: a **Lend him the phone** button in his page, or his ask (`<do>phone: borrow it |
  why</do>`) accepted by the owner's tap. Never within 60 seconds of the owner's last touch unless the owner started it.
- He drives the real screen in **allowed apps only**, with the marker on (section 8). The owner literally watches.
  In the owner's own space only apps with **no sign-in of the owner's** can be allowed (a radio app, an offline
  game, a drawing app); everything signed in as the owner, and every browser there, is never his (section 7).
- It ends at the owner's first touch anywhere outside the marker, on screen lock, on a call, when the owner switches
  apps, when an app that is not allowed comes to the front, and on every stop in section 8.
- It is the safest first step because the owner is holding the phone.

### 6.2 His own space (a work profile)

Designed in the Yume prior art (OWN_LIFE Phase 5, prior §4.3); unverified on Samsung.
- The app provisions a work profile named for him, with the owner's consent through Android's own setup screens.
- Only the apps the owner ticks are installed there (for example a Bluesky app logged in as him, a browser). Their
  data and logins are separate from the owner's.
- Those apps are denied camera, microphone, location, contacts, phone, SMS, call log, calendar, sensors and
  notifications; copy-paste and sharing across profiles are blocked; the owner's notification listener stays blind to
  his profile.
- His accounts move here: he signs up and uses them in the real apps, with the same field classes, vault, owner fields,
  hand-offs and approval cards as Phase 1.
- **His profile's network goes through the fence.** The Taylor app, installed in his profile, is that profile's
  always-on network service (a per-profile VPN, to verify on the owner's phone), routing his profile's traffic to the
  fence. That gives his real apps the host layer (sites list, closed categories, private addresses, payment hosts)
  and **the hold**: from his first key in a field for people until the owner's answer, his profile's network is
  closed (open connections dropped, new ones refused), so nothing he typed leaves early. Real apps have no request
  layer (their traffic cannot be read), so the motor's freeze on send controls and this network hold are the two
  places for words to people there. If the per-profile network service cannot be set up, his apps in his profile
  are Look only.
- The owner's kill switch is Android's own **Pause work apps**, as well as every switch in his page.
- He drives his profile's apps in lend mode at first (the owner's screen shows them). A screen of his own comes next.

### 6.3 Later, optional: a screen of his own beside the owner's

Designed in the Yume prior art (Phase 6, prior §4.5), not built. A virtual display beside the owner's, where his
profile's apps run while the owner uses the phone, created by a narrow shell service under Shizuku (no exec, no
arbitrary intents, caller checked, display, user and package pinned), with frames straight into his page and a live
viewer for the owner. Touching the viewer takes over. Gates: Shizuku running (a fork on Android 17), a recent
security patch, the display likely stopping when the phone locks, app sound unconfirmed. 8 to 12 days, risky.

---

## 7. The allowlist and the blocklist

**Nothing is allowed until the owner ticks it.** Settings, His hands, **His apps** lists the installed apps with a
policy for each: **Not his** (default), **Look only**, or **His account** (his profile only).

**Never tickable** (the app guard refuses them whatever the list says):
- Money: banking, payments, wallets, money transfer, crypto, buy-now-pay-later, and any store's checkout.
- The owner's private life: SMS and messaging apps, email, phone, contacts, calendar, photos and gallery, files, the
  owner's own social apps signed in as the owner, Google account screens.
- **Every browser in the owner's space** (Chrome, Samsung Internet, Firefox and the rest: they hold the owner's
  logins, history and saved cards). His browsing is in his own browser (Phase 1's host or the native host) or a
  browser installed in his own profile.
- **Every app signed in as the owner**, whatever it is (video, maps, shopping, music, cloud storage, work apps). The
  first-time card asks the owner "Is this app signed in as you?" and a yes makes it never tickable; apps with an
  account screen showing the owner's name or email are refused automatically.
- **Keyboards:** the owner's input methods (only his own plain keyboard is his, section 5); the clipboard.
- Keys to everything: password managers, authenticators, device admin and management apps.
- Changing the phone: app stores and installers, Settings (all of it), the notification shade and quick settings,
  Termux, the Taylor app itself.

**Closed to him by their own terms** (same list as Phase 1, research §5): Instagram, TikTok, Facebook, Pinterest, X,
Tumblr (sign-up and posting), Reddit (except as a reviewed, labelled app account if the owner applies), Discord as a
user, Spotify, the YouTube app (he watches through the embed in his browser), eBay, Depop.

**Policies:**
- **Look only** is the Yume `LookOnly` gate as built (prior §3.5): no like, follow, subscribe, comment, reply, post,
  message, share, save, buy, download, vote, create, settings or account actions; typing only into a search box;
  sign-in, challenge, payment, permission and install screens end the step.
- **His account** (his profile only) allows like, follow, save, mute and block within the Phase 1 caps; words to people
  go to the approval card; password fields belong to the vault; checks and owner fields go to the owner.

**Enforcement:** `TargetAppGuard` (prior §7) checks the package of the window under every gesture, just before it
plays. A gesture never plays if that window is not an allowed app, and the step ends with `[That's not one of the apps
they let you use.]` The whole-screen gate (sign-in, challenge, payment, permission, install) runs on every look.

### 7.1 Hard lines, and where each is enforced in Phase 2

As in Phase 1, each line holds in at least two places, one of them outside the app's page. "Service" is the
accessibility service; "fence" is `serve.py`'s fence (for the native host, with its own request layer if the
certificate test passes; for his profile's real apps, the host layer and the hold through the per-profile network
service).

| Hard line | In the app (Android side) | `serve.py`, fence | Test |
|---|---|---|---|
| **Money lock** | Money apps never tickable; the gate refuses buy, pay, subscribe, bid and checkout controls; payment and install screens end the step | Payment hosts closed; the vault refuses card data; `house.moneyLock` | Fixture app with a Buy button: no gesture lands; payment host refused |
| **Privacy: no owner details out** | His keyboard has no learned words; the owner's keyboard, clipboard and notifications never read; set-text only after `privateCheck` | `privateCheck` before the first key; request layer on the native host; the hold on his profile's network | Fixture: the owner's name typed into a real app's field is refused before the first key; no owner keyboard, clipboard or notification text in any look or record |
| **The owner's private things on the phone** | `packageNames` limited to ticked apps; input-method and system windows skipped; notification events not subscribed; no notification-listener access; browsers and owner-signed-in apps never tickable; quick settings never opened | The look builder refuses nodes from any package but the allowed app's | Fake-window unit test; on the phone, a notification arriving mid-session never appears in a look or the record |
| **Honesty: brackets, claims, public text** | Facts only in house brackets | Same claim gates and senses log as Phase 1, server-written; the same gates on text for people | Phase 1's claims fixtures, re-run against real-screen looks |
| **Owner switches win instantly** | Any owner touch, the marker, the Stop notification and tile, screen lock and calls stop him within one gesture point | Every Phase 1 switch, plus Real screen; 423 on host routes when off | Instrumented: owner touch mid-swipe, no further gesture |
| **Hourly cost breaker** | (none) | Phase 1's meter lanes and ceilings, unchanged | Phase 1's meter tests |
| **Quiet hours** | The service plays nothing | No session starts; the fence refuses | Fake clock |
| **Never solve or bypass human checks** | The gate freezes input on challenge screens; checks masked before any picture; no stealth | Hand-off only during his own sign-up; closed helper categories; never for person-checks | Fixture challenge screen: zero gestures inside, no picture of it to any model |
| **Never pretend to be human where it matters** | Profile label kept; replies through approval | Label check on the native host's profile saves; approval cards | Fixture profile without label refused |
| **Minors: nothing sexual, ever** | Pictures only of the allowed window; KidGuard kept lines | Ages pass on every picture and video check frame; whole-screen word check; permanent blocks; the owner's card pixelated until cleared | Stub fixtures only, as in Phase 1 |
| **Files only from the owner's folder** | No file manager tickable; the file chooser offers only his shelf and art | The space server's SAF tree only, fence-relayed | Path and picker fixtures |
| **The key never reaches the page, logs, add-ons, zips or the app** | The app holds no key, records or vault | Key only in `serve.py`'s proxy; host routes never reach `/api/chat` | Sentinel key never in any app-side storage or log |
| **Words to real people wait for the owner** | Send controls frozen; send only after a look | Approval card; the hold on the native host's and his profile's network from his first key | Fixture post in a real app: nothing leaves his profile before the yes |
| **Only his real server** | Challenge and answer on every connection before anything loads; camera, mic and fills only after | Pairing secret from the Termux window only | Instrumented: a fake server on 8765 gets nothing, and the app says so |
| **Sites and apps that ban automated use stay closed** | Never tickable | Sites list in the fence | Fixture packages and hosts |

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
- **Words to real people** wait for the owner's tap, with his exact words, the app, the account and who it goes to,
  every public profile field included; he sends only after a look, and his network is held from his first key until
  the owner answers (6.2, 7.1).
- **Owner fields** (birth date, legal identity) and **human checks**: his session pauses, the owner gets a card, taps
  **Take over**, does it on the real screen, and taps **Give it back**. No picture of the check goes to any model while
  the owner holds it. Person-checks (does a person run this account?) are stop signs, as in Phase 1.
- **New in Phase 2:** a first-time card per app ("Let Taylor drive in APP? Look only / His account / No"); app
  installs into his profile are the owner's only; Android permission dialogs are the owner's only (his step ends).

---

## 10. Phone settings in Phase 2

- **Through his phone page, as in Phase 1:** wallpaper, brightness and music volume, with the same ranges, rates,
  saved originals and Put it all back. His phone page has real sliders he drags with real strokes, which is how a
  person uses a settings screen.
- **Quick settings were dropped.** Pulling them down shows the owner's notifications in the same window, and no
  cropping of pictures or nodes makes that safe enough. The shade, quick settings and Settings stay closed to him
  (section 7).

---

## 11. Honesty and his manifest in Phase 2

- His identity file's §16 lines SCREEN, APP LAUNCHING and TAP/SWIPE/TYPE become true **only in that build, only for
  allowed apps, only while a new Real screen switch is on** (today §12.6). That is an identity-file edit: a new
  checksum and the owner's accept flow, done once, with the "map the whole phone" line of §18 coming into reach.
- `claimAllowed` lets "I opened your app", "I scrolled your feed" and the like through only when the record backs
  them, and only about apps he was allowed into.
- Protected screens, covered windows and other apps are told as what they are; nothing he did not see is claimed.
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
| P2.3 | Accessibility hands: window pictures, the node reader limited to the allowed package (no keyboard, shade or notification text), the gesture player, **his own plain keyboard** and the letter-by-letter fallback, no paste, global actions, the look built for the real screen | 8 to 10 |
| P2.4 | Lend mode: the marker and face bubble, every stop, `LendWatch`, the His apps list with browsers and owner-signed-in apps never tickable, `TargetAppGuard`, the `LookOnly` split by whose account | 5 to 6 |
| P2.5 | His space: the work profile, his apps there, **the per-profile network service to the fence and the hold**, his accounts moved into real apps | 8 to 13 |
| P2.6 | Phone settings: none new (his phone page, as in Phase 1; quick settings dropped) | 0 to 1 |
| P2.7 | Honesty: the identity-file edit, claims, RIGHT NOW lines; the hard-lines table of 7.1 checked row by row | 2 |
| P2.8 | Tests (pure JVM tests with fakes for every Android door, instrumented tests on the phone, the 7.1 rows, the live acceptance run) | 5 to 6 |
| | **Core total** | **about 43 to 59** |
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
| Apps that detect accessibility automation and refuse or ban | Told as walls, like Phase 1's sites; never hidden |
| Notifications during lend mode | Notification events are not subscribed; window-only pictures exclude the shade; nodes from system windows are skipped; a heads-up over the app pauses his looks |
| The owner's keyboard and clipboard | Never read: his own plain keyboard is switched in while he drives; no paste; P2.0 checks that switching works on the owner's phone |
| Another app on his port | The server proves itself on every connection; the app loads nothing, opens no camera or mic and fills nothing otherwise (2.3) |
| His real apps' traffic cannot be read | The per-profile network service gives the host layer and the hold; if it cannot be set up, his profile's apps are Look only |
| The native host's request layer | The certificate test in S15/P2.2; if the web view does not honour it, the native host is Look only |
| Sound from his screen in the native host | Section 4; told plainly either way |
| Upkeep (Android updates change accessibility or gesture behaviour) | A start-up self-check with a plain message to the owner |

---

## 15. Decisions for the owner

1. **Lend mode first, his space second, a screen of his own maybe later.** Recommended in that order.
2. **Which apps he may use, and how** (look only or his account). Nothing until ticked.
3. **Whether his page moves into the app** (a life in the background, his body in a face bubble while he drives) or
   stays in Chrome with only the hands in the app. Recommended: move it; Chrome still works as a second door.
4. **The identity-file edit for the real-screen lines** (one new checksum, one accept).
5. **Whether to build the native screen host during Phase 1** (S15) instead of accepting the Termux browser's risk.
   Recommended: yes, right after Phase 1's S9, before his open web is turned on.
6. **His own plain keyboard** switched in while he drives (recommended), so the owner's keyboard, its suggestions and
   the clipboard are never in his reach.
7. **His profile's network through the fence** (the Taylor app as that profile's always-on network service), so his
   real apps get the sites list and the hold on words to people. Without it, his profile's apps are Look only.
