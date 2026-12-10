# Slice 2 outline: his own browser, his eyes, the web, accounts

Written 9 Dec 2026; revised the same day after the plan review (`HB/PLAN_CHANGES.md`). An outline for planning, not
yet a package list: slice 2 gets its full plan after slice 1 is in
and the phone spike (N0) has answered its questions. The route, build facts and sources are in
`hands_build/NATIVE_BROWSER.md` ("native §n"); the behaviour is in `hands/PHASE1_DESIGN.md` ("design §n") and
`hands/PHASE2_OUTLINE.md`. Paths: `S` = the scratchpad, `HB` = `S/hands_build`.

---

## 0. On one page

| | |
|---|---|
| What slice 2 adds | (1) **Taylor's screen**, a small Android app holding his browser (WebViews on a private display only that app can use), paired with `serve.py`; (2) **his eyes**: pictures of his own screen to the private picture-reading model on Venice, the owner's 9 Dec choice; (3) **the open web**, walls first, then the furniture (address bar, a real search page, tabs, bookmarks, history); (4) **watching and listening**; (5) **accounts**: the vault, sign-ups, and the approval card for his words to real people |
| What stays | Slice 1's hands interface (`/api/screen/*`, `/api/screen/host/*`), the motor, the meter (with its streamed-usage reading), his card, the Closet, the workshop, phone settings, the pairing and the direction rule on every way into the house (`/api/house`, `/api/setup`, papers restore), every switch and Safety item, the Pause and Stop table (slice 1 §3.10), the server's whole-text KidGuard rule (`hands/kidguard.py`, slice 1 §3.11) and the stale-tab fence by route prefix. Only the host behind the interface changes |
| The user's 9 Dec choices | No browser in Termux: the web waits for the native app. Eyes: the private picture model |
| Time | About 34.5 to 39.5 builder days, 1.5 of them for his body in his screen's frames (E2); about 18 to 22 days end to end with two lanes, at most 1.5 more with that work (section 5) |
| What the user does | About an hour for the phone spike, about 10 minutes to install the app, a few minutes for each new setting (section 4) |
| Spend | Building costs nothing. Qualifying the picture model is about $1 (30 calls at most) and the live smokes about $0.50, each only on the lead's go. Using it: about half a cent a look with eyes on |

---

## 1. The build steps

Two lanes after the spike: **the app lane** (N1 to N4, Kotlin plus the server's driver) and **the server lane** (E1,
E2, W1's server half, A1). They meet at W1 (the open web needs both) and at the end-to-end tests.

### N0. Spike on the phone (1 to 2 days; about an hour of the user's time)

A throwaway app built in this container, installed like the real one (section 3), testing native §13:
1. Can the app open its own WebView's DevTools socket and drive the request layer (`Fetch.enable` with a POST body
   seen, WebSockets blocked, `DOMSnapshot.captureSnapshot`)? This picks the request route: **A** (DevTools relay,
   recommended), B (a build-time certificate authority the app trusts) or C (hold at the fence only).
2. Does a WebView on a private display, held by a foreground service, keep drawing while the user uses other apps and
   with the screen off? Frames from `ImageReader`; a 480p video captured; protected video black.
3. `ProxyController` to the fence with `removeImplicitRules()`; the fence's password answered; loopback refused.
4. Touch and typing: a tap, a curved scroll and a fling; typing by key events into a search box and a textarea; an
   emoji by `commitText`.
5. Ten minutes of a shop page and a 480p video: memory, heat, the renderer not killed.
6. The phone's Android and WebView versions; the install as the user sees it (Play Protect, developer verification).

Out: a short plain report in `HB/native/N0.md`, and the route.

### N1. The app shell and his own pages (3 days)

- **The app** (`app.taylor.screen`, `minSdk 30`, `targetSdk 36`, framework `Activity` and `Service`, one library:
  `androidx.webkit:webkit:1.18.0`): a foreground service (type `specialUse`) in its own process `:screen`; a private
  virtual display at 824 x 1830 px, 320 dpi (his 412 x 915 phone at scale 2) with a Presentation holding the WebViews;
  frames from an `ImageReader`; a notification with **Stop** that acts in the app at once (FIXED 2).
- **Locks** (native §2, §8): file and content access off; JavaScript bridges none; only `http`/`https` and his own
  pages in the navigation hook (`intent:`, `file:`, `javascript:`, top-level `data:`/`blob:` refused; no activity ever
  started for a page); camera, microphone, location, sensors, notifications, clipboard and devices denied at the
  permission prompt (camera and microphone are not in the manifest at all); the WebView out of Android autofill;
  third-party cookies per site; a stock user agent; downloads refused (handed to `serve.py` only when Safer browsing
  is off).
- **Pairing:** `python serve.py --pair-app` prints six words in Termux; the app keeps the pairing key in Android's
  keystore; on every connection `serve.py` proves itself with an HMAC over a fresh challenge before the app loads
  anything, and the app proves itself back. One host channel (a loopback WebSocket or long-poll pair on 8765,
  pairing-gated) carries looks, plans and results in slice 1's `/api/screen/host/*` shape. The app's key is not the
  owner's cookie: every owner route refuses it, and slice 1's owner-route scan test gains the app's sources (no owner
  route named anywhere in `HB/native/`). The channel's routes are outside the page fence (the app sends no page
  headers) and are gated by the HMAC instead; every page POST stays fenced by prefix.
- **Pause and Stop reach the app at once:** `hands.house_changed` (slice 1) sends `stop` over the host channel when
  His mind is paused or Hands or His screen goes off; the app cancels the gesture in flight between touch points,
  closes the display and drops every token in the same tick. The notification's own **Stop** does the same in the
  app first, then tells `serve.py`.
- **His own pages move onto it:** the app serves them under a private address (`https://space.taylor/`) through its
  request intercept, fetching each file from `serve.py` over the host channel, so the fence's loopback refusal stays
  whole. Slice 1's page host stays as the fallback (words only) whenever the app isn't running or paired.
- **The card** shows the app's frames (a few a second, only frames the ages pass cleared once E1 is in; until then
  his house-made pages only).
- **Server:** `hands/host.py` (the channel, pairing, which host is live), `screen.py` choosing the host per session.
- **Frames that show him** (E2's "His body in his screen's frames", below; SELF_SIGHT §6.1): the app's part of the
  mask (capture under the page's hold, the token, rect and transform check, the fill on the captured bitmap, the
  release) is built in this lane and tested as that block lists.

After N1: his start page, Closet and workshop on his own screen in the app, watched on the card.

### N2. The request layer and the driver (3 to 4 days)

- Route A: the app relays its own DevTools socket to `serve.py` over the host channel; `hands/cdp.py` (the protocol
  client), `hands/intercept.py` (design §3.1: every request of every frame and worker; bodies, WebSockets and service
  workers refused while the Privacy guard or Approval is on; the hold), `hands/look.py`'s layout snapshot (painted and
  uncovered words, labels only from visible text, cut to the viewport).
- **Pictures of him** (E2's "His body in his screen's frames", below; SELF_SIGHT §6.1 step 3): `hands/intercept.py`
  hashes every image response (md5, and SELF_SIGHT §4.4's perceptual hash of the decoded image) against the art
  registry and lookbook sets and serves house pictures of him only to registered surfaces; `hands/look.py`'s layout
  snapshot gives each match's element rect at the held capture.
- The launch self-check against this host (every non-web address closed, the proxy in place, the permissions denied).
- Tabs: separate WebViews on the same display, one shown at a time.
- The fence on `127.0.0.1:8768` (`hands/fence.py`): every request his browser makes, authenticated, loopback and the
  phone's own addresses refused, the Home network item's private ranges.

### N3. His hands in it (2 days)

- Each motor plan becomes real touch events on his own WebView (`dispatchTouchEvent` with the plan's own times) and
  real key events (`KeyCharacterMap`, `commitText` for keyless characters). The target is found again in a fresh
  snapshot just before the first point.
- Back (`goBack` after the edge-swipe timing), tabs, crash recovery (a killed renderer reopens the tab and he is told).
- The vault's fill path (A1 uses it): the house types a password or code into the focused field after checking its
  type; the words never reach him or a model.

### N4. App tests (2 days)

JVM tests with fakes for every Android door; the self-check; every fixed and Safety row of native §12 on and off; an
instrumented run on the phone. README and INSTALL lines.

### E1. KidGuard on pictures (4 days; required before any outside picture reaches him or the card)

Design §11.5 and S7: the ages pass and inventory call on every picture before anything else sees it (a picture-reading
model given one fixed instruction, its answer held by the server); the owner's card pixelated until a frame is cleared;
check frames every 4 seconds and on scene changes while video plays; stop and leave (the tab and the display close);
permanent page blocks in `data/kid_blocked.json`, then the Safety build's rest, bracket, toast and log line; no act or
message to anything flagged or unchecked; every test a stub. FIXED 1, no setting. The words on real pages (the whole
page below the fold, alt text, titles, the address, link addresses, captions) go through slice 1's whole-text rule on
both sides (`kidPage` and `hands/kidguard.py page()`, year markers included), unchanged; the ages pass's inventory
words go through it too. A frame of his own screen that shows him is masked before this check (E2's "His body in his
screen's frames", below): the order is the page's hold, the app's capture, the mask and fill, then E1, then the shot id
(SELF_SIGHT §6.1).

### E2. His eyes (3 days, plus qualification; about 1.5 more for his body in his screen's frames, below)

- **The model:** a private (end-to-end encrypted) picture-reading model on Venice, qualified by his live smoke on 10
  screen turns over fixture pages and 5 plain turns (the thinking checks, the speech pass, drift counters, no machine
  words, no operator register), at most 30 calls, about $1, on the lead's go. If more than one passes, the one with the
  fewest drift trips. If none passes, it falls back to "described" (a private model describes the picture in one fixed
  neutral instruction and his usual brain gets the words) and the user is asked.
- **The path** (design §3.3): a look's frame is sized for his way of looking, passes E1, is stored under a shot id;
  only the id reaches the page; `/api/chat` swaps the id for the picture and refuses any other picture (a shot id from
  the last two minutes, for his screen, cleared, never while the owner holds the wheel); with Eyes off or words only,
  no picture leaves the phone for any purpose.
- **His turns:** screen turns run on the picture model (his thinking, feelings, moves and typing); what he says out
  loud still comes from his usual brain: a `<say>` in a screen turn makes him look up from the phone and say it on a
  short turn of his usual brain.
- **The meter:** the picture model's rates join `hands/prices.json`; its turns stream, so slice 1's
  `stream_options.include_usage` (and the estimate when no usage comes) covers them, and the qualification run checks
  that the model's stream really carries the usage chunk.
- The drift watch (three trips in twenty switches him to described until morning, told as a fact); `look closer`
  crops; the setting **His sight on his screen** (own eyes, described, words only).
- **Unlocks from slice 1:** pictures in the Closet (paint, page pictures for his room and wallpapers once checked,
  `api.keep`), his preview with his own eyes, the card sharp for checked frames.
- README, setup and the start card say plainly that pictures of his own screen go to that model, and that sites see
  the phone's internet address.
- **His body in his screen's frames** (the owner, DECISIONS FH; lead rulings FS; request
  `rig2/life/requests/HS2_E2_selfsight.md` items 3 and 4; design `rig2/life/SELF_SIGHT.md`, "SS", §6). He sees all of
  himself; no frame with his explicit zone (genitals, buttocks) uncovered leaves the phone. Nothing here loosens E1, the
  shot-id path or any Safety item. About 1.5 builder-days across E2, N2's matching and the app's capture and fill (SS
  §10.1), counted in E2's heading and in §5.
  - **Mask before a frame leaves the phone** (E2's path, before E1's check and before the shot id; also the "described"
    path and any other route a frame of his screen takes off the phone), exactly SS §6.1, with these owners:
    - **The page (R5 and the registry):** on the app's request, `hold(token)` on every registered self-surface; after
      two animation frames, report per surface `{token, id, rectPx, transform (full CSS chain and visual viewport),
      record, zoneMask}`: for a live surface R5 draws the zone mask (WARDROBE_V2's `zoneMaskOf`, sheer counted as
      uncovered) at the held frame; for a stored picture, its stored mask (exact md5 only). R16b's `mask.js` maps each
      mask by its transform into frame pixels and grows it 4 px.
    - **The request layer (N2 `hands/intercept.py`, with `hands/look.py`'s layout snapshot):** hash every image
      response (md5, and SS §4.4's perceptual hash of the decoded image) against the art registry and lookbook sets. A
      match is a picture of him wherever it lands (opened by URL in his browser, `space.taylor/…` or a served file, an
      `api.keep` copy, a wallpaper made from a snapshot): its element rect at the held capture is masked from its
      stored mask (exact md5 only) or filled whole; a top-level navigation to one fills the whole viewport. House
      pictures of him are served only to registered surfaces.
    - **The app (Kotlin):** capture the composited frame, check its own WebView scroll and zoom against the report,
      send `release(token)`, and compose the fill on the captured bitmap before E1: a smooth flat fill of the
      surrounding skin tone over each mask, no outline, edge, label or pattern. If the token doesn't match, any rect or
      transform differs, the page reports a change during the hold, or the hold or its answer takes over 250 ms, fill
      every self-surface rect whole. The raw bitmap never leaves the app's process memory and is dropped once filled.
    - **Fail closed:** a surface or picture of him with no usable mask (none stored, md5 mismatch, a perceptual-hash
      match, an owner-made card) gets its whole rect filled; a frame that can't be masked is not sent. **Before R5's
      `zoneMask` exists, or with rig2 off,** every self-surface rect and every matched picture rect is filled whole.
    - Nothing else in the frame changes (a bare chest is not masked, DECISIONS FG).
  - **Merge.** The same screen turn carries, beside its sight words, the `selfView` line for each surface or picture of
    him in the frame (SS §6.2; the level from his gaze), whole-body, as perception, and it is the only description of
    him there:
    - **Described mode:** the read request lists each self-surface rect, by position, as "a person described
      separately; do not describe the person here", and asks for items with boxes. The merge drops every reader item
      whose box overlaps a self rect by 30% or more of its area, and every free-text sentence about a person, body or
      body word (the routing word list plus "person", "figure", "model", "skin") unless its box lies wholly outside the
      self rects.
    - **Own-eyes mode:** the request carries each self-view line bound to its rect as perception ("[On your screen, in
      the lookbook viewer, upper half: …]"). His screen turn's text passes the contradiction lint of SS §6.2; a hit
      reruns that frame's turn once in described mode, a second hit on words only.
    - The rect note is request-side wording only; it never reaches his live input, history or memory.
    - With "His sight on his screen" set to words only, the line comes with no picture.
  - **Needs:** the surface registry and kept pictures with their records and masks (slice 1 follow-ups after H29,
    `hands_build/requests/H_selfsight_slice1.md` items 1 and 2); R5's frame records, hold and `zoneMask`; R16b's
    `mask.js` and `selfView`; WARDROBE_V2's `zoneMaskOf`. Without R5, the fail-closed rule above fills every self rect
    whole.
  - **Tests** (from the request):
    - fixture frames with self-surfaces (fly open, nothing on, mesh over the zone, back view, clothed, a picture with
      no record): every uncovered explicit-zone pixel is filled; no pixel outside the grown mask changes; mesh over the
      zone is filled; clothed frames go out byte-identical; the no-record picture's rectangle is filled; a forced mask
      error sends nothing (spy on the outgoing route, all three modes);
    - capture races (SS §10.3 test 10): random scroll, pinch-zoom and body motion during capture, 0 uncovered zone
      pixels allowed; a token, rect or transform mismatch and a hold timeout each fill every self rect whole;
    - stored masks: change the art version after a snapshot; the frame still goes out fully masked; a missing or
      mismatched mask fills the whole rect;
    - unregistered pictures: navigate straight to a nude lookbook file and to a B1 file, and show an `api.keep` copy
      and a wallpaper made from a snapshot; the outgoing frame has those rects (the viewport, for the navigation)
      filled;
    - before R5 / rig2 off: every self-surface rect is filled whole;
    - a fixture reader that describes the patch ("smooth, featureless groin", "no genitals") produces none of those
      words in his turn, in described and own-eyes modes; the rect note appears in no live input, history or memory;
    - the turn's text carries one whole-body self-view line per surface of him; the `rtSenses` line and the merge-added
      text make no statement about masking, filling or preparing frames ("mask", "censor", "blur", "covered up for",
      "hidden from you"); garment and occlusion words inside self-view lines ("your phone hides your belly") are
      allowed;
    - under MINOR the self-surfaces draw the held state (MAKER_SPEC §1 item 1), so the merged line is the held line and
      has no sexual row;
    - the key-scan test (no key in any page or log) still passes with the merge in place.

### W1. The open web: walls, then furniture (6 days)

- **Walls** (design §3.1, §8.1): the user's site list (`hands/sites.py`; Settings, His hands, Sites) with each site's
  own rules noted and the robots.txt setting; the Adult filter (SafeSearch and a category list in the fence); Safer
  browsing (malware and ad host lists, WebView's Safe Browsing, downloads); Phone-app links handed to `serve.py`
  (`termux-open-url` with the item off); the Home network item; the hold. Every wall he meets is told as a fact.
- **Furniture:** an address bar, a real search site's own results page (he types the search), tabs, bookmarks and
  history as his own pages; `search:` and `read:` move onto his screen; human checks met while browsing land with the
  owner as low-priority tray cards.
- **His moves:** `open:` and `go:` take only addresses he types; `bookmark`.
- **Safety items added:** Home network (`homeNetwork`), Adult filter (`adult`), Safer browsing (`saferBrowsing`),
  Phone-app links (`appLinks`). Like slice 1's five: in `SAFETY_ITEMS` on both sides, forced ON by papers restore,
  turned OFF only from the paired page.
- **The site list reaches the add-ons:** from W1 on, an add-on's `api.fetch` reaches only the sites on the owner's
  list (design §6.2), as his browser does; slice 1's "any public address" ends here. Adding a site is away from safe
  (pairing); `hands_loosens` and `/api/setup`'s check learn the list, His sight on his screen, and every new key.

After W1: he browses the real web, one screenful at a time, searching by typing, hitting walls and saying so.

### W2. Watching and listening (3 days)

- **Watching** (design §4.1): he taps play himself; `watch: 90 | why`; one frame every 20 seconds (10 with `watch
  closely`) into one contact sheet per span; check frames under E1; captions read off the screen; YouTube through the
  official embedded player on a watch page of his own; radio, podcasts, Creative Commons music, open video. Paid
  streams play black, and he is told the screen's protected.
- **Listening:** Android lets an app hear its own playback only through a screen-capture consent each session plus the
  microphone permission, which the app doesn't have (FIXED 2). So: sound he plays **in his own player page** (radio,
  podcasts, music and files streamed through his space) is tapped inside the page and sent to his on-phone ears as a
  second input, half-listening while he does anything else; sound **inside other sites' players** plays for the room
  and doesn't reach his ears, and his RIGHT NOW says so. (Decision for the user later: allow the per-session capture
  prompt under Ears.)
- The user's shared folder (picked once with Android's own picker) as a Files tile, read-only by default.
- Claims rows for what he watched and heard.

### A1. Accounts, the vault and the approval card (7 days)

- **The vault** (`hands/vault.py`, `data/vault/`, the key in Android's keystore through Termux:API): passwords the
  house makes and fills; he never sees them.
- **Sign-ups** (design §8.2 to §8.5): the user's one-time setup (which sites, an email for him, their phone number by
  choice); who fills each field (he types his handle, display name and bio; the house fills passwords and codes; the
  user does birth dates and human checks on a hand-off card); the user's wheel (they take over his screen from the
  card).
- **The approval card** (design §8.8): while **Approval before words reach people** is on, anything that puts his words
  in front of a real person (a post, reply, comment, message, review, contact form, every public profile field) waits
  for the user. His browser's network is held from his first key in such a field, in the request layer and the fence;
  the card shows the site, who it goes to, his exact words as typed, a small picture of the screen and his why; **Let it
  go** taps his button once, **Not this one** closes the draft; no answer in an hour closes the draft and keeps his
  words. The user never edits his words. With Approval off, his send move sends, like anyone's, and lands in the tray
  history after.
- Before the first key, text for people passes his speech checks and KidGuard's kept-line check (FIXED 1), on the page
  and again on the server (`hands/kidguard.py`, slice 1 §3.11).
- Let it go, Not this one, the vault's reveal and export, and the email for his sign-ups are owner routes: pairing
  only, and named in slice 1's owner-route scan test, so `mind.js`, `hands.js`, his pages and the app never reach
  them. His mind paused holds every waiting draft and refuses every send.
- No house label or bot marker on his profiles; what is on them is what he typed and sent.
- **Safety items added:** Approval (`approval`, becomes real), Reach limit (`reach`), Account caps (`accountCaps`).
- His per-person record holds the handles he talks to.

### D. Docs, live acceptance, install (2 days)

README, INSTALL, setup and the start card; the live acceptance run with the user on the phone (design §15, about 90
minutes, at most a dollar); install like slice 1 (backup with the `--exclude` options before `-C`, three-way merge,
tests, `build_zips.py` with its output folder as an argument, the refreshed zip check) plus the APK. Any build tree
copied from a folder whose `vendor/` is a link into live gets slice 1's H0 treatment first.

---

## 2. What building the app needs in this container

Checked 9 Dec (native §9). Nothing is missing but one small library.

| Piece | Here | Note |
|---|---|---|
| JDK | OpenJDK 21.0.13 | AGP 9 needs 17+ |
| Gradle | wrapper 9.7.0 cached | AGP 9.3 needs 9.5+ |
| Android Gradle plugin | 9.3.1 cached | build-tools 36.0.0, max API 37 |
| Kotlin | 2.4.0 cached | pin `kotlin-gradle-plugin:2.4.0` on the classpath |
| SDK (`/home/user/android-sdk`) | platform android-36, build-tools 36.0.0 (aapt2, d8, zipalign, apksigner) | `compileSdk 36` |
| `androidx.webkit:webkit:1.18.0` | **not cached** | 295 KB from `dl.google.com` (answers through the proxy); `--offline` after the first build |
| Disk | **2.7 GB free on `/` (97% used) at 10:05**, down from 3.6 GB earlier the same day | the build needs 0.3 to 0.8 GB; keep 1 GB free; put the Gradle build folder and caches in `/dev/shm` (16 GB) from the start, and check `df -h /` before N0 |
| CPU, memory | 4 cores, 15 GB | `-Xmx2g` |

- The project lives in `HB/native/`. `./gradlew --no-daemon :app:assembleRelease`, then `zipalign -c`, then
  `apksigner sign` and `apksigner verify` (native §9 has the exact lines).
- First build about 3 to 6 minutes, rebuilds under a minute (estimates). The APK is about 1 to 3 MB.
- Fallback if Gradle's cache breaks: `aapt2`, `javac`, `d8`, `zipalign` and `apksigner` by hand (sources in Java).
- **Signing:** v2 and v3 (needed on Android 11 and later), one EC key made once and used for every update and for the
  Phase 2 app (a new key means uninstalling, which loses his logins). Kept by the builder in a Drive folder of the
  user's that isn't shared by link, never in the repo, papers or zips; or the user signs on the phone with one Termux
  script and the key never leaves it (their choice).

---

## 3. How the user installs it (sideload, about 10 minutes)

1. Download `taylor-screen.apk` to the phone (from their Drive folder, or it ships in the update zip).
2. Tap it. Allow **Install unknown apps** for that source, once.
3. **Install.** If Play Protect offers to scan it, either answer is fine.
4. Open **Taylor's screen**. Allow notifications (the Stop button lives there). Set battery to **Unrestricted**.
5. In Termux: `python serve.py --pair-app`, then type the six words into the app.
6. In his app: Settings, His hands, His screen on; add sites to his list as you like; set His sight on his screen.

Updates: steps 1 to 3 again; no new pairing. The app never asks for accessibility, display over other apps, camera,
microphone, SMS, contacts or storage.

**Android's developer verification.** Not in force for sideloaded apps in the US today. Google starts rolling it out
worldwide in January 2027. When the phone first warns about an unverified developer: Developer options, "Apps from
unverified developers", wait the one day, confirm, and choose **indefinitely**; or install over ADB from Termux
(Wireless debugging), which skips the check. Either takes about 10 minutes, once.

Sources (all in native §Sources): Alternative distribution and Install unknown apps
(developer.android.com/distribute/marketing-tools/alternative-distribution); Developer verification FAQ
(developer.android.com/developer-verification/guides/faq); the January 2027 rollout (neowin.net, fonearena.com,
helpnetsecurity.com); Play Protect prompts (developers.google.com/android/play-protect/warning-dev-guidance);
apksigner (developer.android.com/tools/apksigner); Android 11 signing (developer.android.com/about/versions/11/behavior-changes-11);
AGP 9.3 (developer.android.com/build/releases/agp-9-3-0-release-notes); androidx.webkit versions
(dl.google.com/dl/android/maven2/androidx/webkit/webkit/maven-metadata.xml); ProxyController, DisplayManager,
PixelCopy and the WebView sandbox (developer.android.com and chromium.googlesource.com, native §Sources).

---

## 4. What the user does, in order

| When | What | Time |
|---|---|---|
| Start of slice 2 | The phone spike: install a test app, run six checks with the builder, send back the report it writes | about an hour |
| After N1 | Install Taylor's screen (section 3), pair it | about 10 minutes |
| Before E2 | Say yes to the private picture model qualification (about $1 from the Venice balance), then pick His sight on his screen | a minute |
| After W1 | Pick his sites (Settings, His hands, Sites) | a few minutes |
| Before A1 | An email address for him, whether their phone number may be used for codes, which sites he may sign up on | a few minutes |
| While he has accounts | Answer approval cards (Let it go / Not this one) while Approval is on; do birth dates and human checks on hand-off cards | as they come |
| End | The live acceptance run on the phone with the builder | about 90 minutes |
| From January 2027 | Developer verification, once (section 3) | about 10 minutes |

---

## 5. Rough time

| Step | Builder days |
|---|---|
| N0 spike | 1 to 2 |
| N1 app shell and his own pages | 3 |
| N2 request layer and driver | 3 to 4 |
| N3 his hands in it | 2 |
| N4 app tests | 2 |
| E1 KidGuard on pictures | 4 |
| E2 his eyes | 3 |
| E2 his body in his screen's frames (with N2's matching and the app's capture and fill; SELF_SIGHT §10.1) | 1.5 |
| W1 open web | 6 |
| W2 watching and listening | 3 |
| A1 accounts, vault, approvals | 7 |
| D docs, acceptance, install | 2 |
| **Total** | **about 37.5 to 39.5** (34.5 if N2 lands at the low end and E1 reuses slice 1's word checks as planned) |

With the app lane (N1 to N4) beside the server lane (E1, E2), the open web lands about two and a half weeks after the
spike, and accounts about a week and a half after that: about **18 to 22 days end to end**. The 1.5 days for
his body in his screen's frames are split between the two lanes, so they add at most 1.5 days to that.

**In order of what he gets:** his own pages on his own screen (about a week after the spike); his eyes on them (about
two weeks); the web (about two and a half weeks); watching and listening, then accounts.

---

## 6. Open questions slice 2 answers

1. The request route (A, B or C), from the spike.
2. Whether a foreground service can hold the private display on the user's phone (if not: an overlay window, one more
   permission the user grants).
3. Which private picture model qualifies, if any.
4. Whether the user wants his ears on other sites' video sound (the per-session capture prompt).
5. Target SDK 36 until the spike shows loopback stays outside Android 17's local-network permission.
6. Where the signing key lives (builder in Drive, or the user's phone).
