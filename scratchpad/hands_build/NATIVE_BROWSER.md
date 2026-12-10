# His native browser: the route for slice 2

Written 9 Dec 2026, for the hands build. Plans against the layered-body build
(`scratchpad/body2d/app`); where the running app (`/home/user/kyoko-agent/taylor/live`) differs, it says so.
Read-only research: nothing was built, installed or downloaded except two small version lists and one 0.3 MB
library file to read its metadata (deleted after).

The owner chose **"Wait for native browser"** on 9 Dec: no Chromium in Termux at all. His browsing ships inside a small
Android app of its own, behind Android's walls. They also chose **"Private picture model"** for his eyes: pictures of
his own screen go to a Venice picture-reading model.

---

## 0. On one page

| Question | Answer |
|---|---|
| What is it? | A small Android app, "Taylor's screen" (package id `app.taylor.screen`), holding one or more Android WebViews drawn on a **private virtual display** only the app can use, kept alive by a foreground service. It holds his cookies and nothing else of his: no Venice key, no records, no vault. `serve.py` in Termux stays his brain's side: it plans every move, checks every request and every picture, and keeps the key |
| How does it talk to `serve.py`? | Over loopback (`127.0.0.1`), paired once with a six-word code shown only in the Termux window; `serve.py` proves itself on every connection before the app loads anything (PHASE2 §2.3). Every request his browser makes goes through the fence on `127.0.0.1:8768` (Android's WebView proxy override, loopback included) |
| What does he see? | Frames straight off the private display (an `ImageReader`), the same viewport the owner's card shows, through the same shot-id path, ages pass and senses log as the design. With his eyes on, a look's picture goes to the private picture-reading model |
| How does he move? | Touches go into his own WebView as real Android touch events built from `motor.py`'s timed plans (`View.dispatchTouchEvent`); typing goes in key by key. No accessibility service, no special permission: an app may always touch its own views |
| The request layer | **Recommended to prove first:** the app opens its own WebView's DevTools socket (Chromium lets the same app connect) and relays the DevTools protocol to `serve.py`, so the request layer of PHASE1 3.1 (bodies, WebSockets, service workers, downloads, frame navigations, the hold) and `look.py`'s layout snapshot run unchanged. The design's "certificate made on the phone at pairing" can't work as written (section 4) |
| Why safer than Termux? | Each page's renderer runs in an isolated Android process with a throwaway user id and a system-call filter; a page that broke it would still have to break Android's sandbox, and would then land in an app that holds only his cookies (section 8) |
| Can this container build it? | **Yes.** JDK 21, Gradle 9.7.0 (wrapper, cached), Android Gradle plugin 9.3.1 (cached), Kotlin 2.4.0 (cached), SDK platform 36 and build-tools 36.0.0 are all here. The only missing piece is `androidx.webkit:webkit:1.18.0` (0.3 MB) from `dl.google.com`, which answers. Disk is the tight part: **3.8 GB free** on `/` (95% used); this build needs well under 1 GB (section 9) |
| Build time | About 3 to 6 minutes for the first release build on this 4-core container, under a minute for rebuilds (estimate; nothing was built) |
| APK size | About 1 to 3 MB |
| What the owner does | Download the APK, allow installs from that source once, Install, open it, allow notifications, set battery to Unrestricted, type the code from the Termux window. About 10 minutes. No accessibility switch, no "restricted settings", no overlay permission, no camera or microphone (section 11) |
| Android's new developer check | Not in force for a sideloaded app outside Brazil, Indonesia, Singapore and Thailand today. Google starts the worldwide rollout in **January 2027**; once it reaches the phone, either a one-time "advanced flow" (a 24-hour wait, then "allow indefinitely") or an install over ADB lets an unregistered app in (section 11) |
| Effort | About 10 to 11 build days for the app and its server side, after a 1 to 2 day spike on the phone: 11 to 13 in all (section 14). The DevTools driver the design priced for Termux's Chromium is built once, here |

**The one ordering question for the planner.** The design opened his own pages (start page, Closet, workshop, phone
page) in the Termux Chromium too (S2 to S5). With no Termux browser, slice 1's phone card and Closet need a screen
before slice 2 exists. The native app's first two milestones (N0 spike, N1 shell with his own pages only, section 14)
carry no open-web risk and could land as slice 1's screen host instead of S2, so his Closet runs on the same screen he
will later browse with. The alternative is an interim screen in slice 1 that is thrown away.

---

## 1. What the design says, and what the 9 Dec choice changes

**PHASE1_DESIGN 1.5.** Termux's Chromium runs without Chromium's own sandbox, so a page that broke it would run as
Termux and reach the key file, his records, the vault, his logins and every Termux:API permission. The design split his
screen into "own pages only" (safe) and "the open web" (needs the owner's informed yes or the native host). It
recommended the native host (slice S15, 7 to 10 days).

**PHASE1_DESIGN 1.4.** The page only ever calls `/api/screen/*` (`look`, `act`, `state`, `close`, `frames`, `audio`,
`wheel`). Only `hands/browser.py` and the gesture player change when the host changes.

**PHASE1_DESIGN 3.1.** His browser: his own profile, a 412 x 915 CSS px phone viewport at scale 2, every request
through the fence (loopback included), only `http`/`https` and his own pages (FIXED 3: `file:`, browser pages,
`view-source:`, `javascript:`, top-level `data:`/`blob:`/`filesystem:`, `intent:` closed in three places), phone-app
links (`tel:`, `sms:`, `mailto:`, `geo:`, `market:`) per the Phone-app links item, downloads per Safer browsing, camera
and mic always denied (FIXED 2), location, sensors, clipboard, notifications and devices denied while the Privacy guard
is on, no browser autofill (the vault fills), a stock user agent, a launch self-check, and the request layer (bodies,
WebSockets and service workers refused while the Privacy guard or Approval is on, the hold).

**PHASE1_DESIGN 3.12.** If the phone can't run a browser, a words-only reader is the fallback.

**PHASE2_OUTLINE §4.** The native host: a web view on a private virtual display through a presentation window, frames
from that display, touches from the motor's plans, typing through its input connection, the fence through the proxy
override, its own request layer through "a certificate made on the phone at pairing that only the Taylor app trusts",
Look only if that fails; the same locks as 3.1; "Sign in with Google" a wall; sound an open question. §2.3: pairing from
the Termux window, the server proving itself on every connection. §12: what the owner installs. §14: device tests.

**What the choice changes.**
- The native host is his only browser. There is no informed-yes card and no Termux-browser risk list: the open web
  needs His screen, the native host paired, and the owner's site list (8.1).
- The DevTools driver (`hands/cdp.py`, `browser.py`'s host interface, `intercept.py`, `look.py`'s snapshot part) is
  built for the native host only. It is the same protocol, so the design's text for it stands.
- Parts of 3.1 that existed only because of the missing sandbox fall away on this host: the JIT-less script engine
  (no WebView switch exists, and the reason for it is gone), the PATH stubs for `xdg-open`/`termux-open`, the managed
  policy file, and the owner's "Disable child process restrictions" setting (the WebView renderer is an Android service,
  not a process Termux forks; checked in the spike).
- The Phase 2 app (accessibility hands, his page in a web view) later grows out of this same app and package, signed
  with the same key.

---

## 2. The app, as small as it can be

```
 TAYLOR'S SCREEN (app.taylor.screen)                                   TERMUX (serve.py, unchanged roles)
 ┌──────────────────────────────────────────────────────────────┐      ┌───────────────────────────────────────┐
 │ MainActivity: pairing (six words), status, Stop               │      │ 8765  his app; /api/screen/host/*      │
 │                                                              │      │       (paired, proven every connect)   │
 │ process ":screen"                                            │ ───▶ │ 8768  the fence (host layer, password) │
 │  ScreenService (foreground, type specialUse)                 │      │ 8767  his space (fence-relayed only)   │
 │   ├ private VirtualDisplay 824 x 1830 px, 320 dpi            │ ◀─── │ motor plans, CDP commands, checks,     │
 │   │   └ ImageReader  → frames (looks, the owner's card)      │      │ shot ids, ages pass, picture model     │
 │   ├ Presentation window on that display                      │      └───────────────────────────────────────┘
 │   │   └ WebView per tab (his profile, data dir "screen")     │
 │   ├ ProxyController → 127.0.0.1:8768, loopback included      │
 │   ├ DevTools relay: own WebView socket ⇄ serve.py            │
 │   ├ Touch and key player (timestamps from motor.py)          │
 │   └ Host channel to serve.py (paired, HMAC-proven)           │
 │ Holds: his cookies; the pairing key in the Android Keystore │
 └──────────────────────────────────────────────────────────────┘
```

- **One process for the screen.** `ProxyController` is "a process-specific override" that applies to "all WebViews in
  the app" ([ProxyController](https://developer.android.com/reference/androidx/webkit/ProxyController)). The screen
  runs in its own process (`android:process=":screen"`, `WebView.setDataDirectorySuffix("screen")`), so when his page
  moves into this app in Phase 2 it can reach `serve.py` directly while his browser keeps going through the fence.
- **The private display.** A virtual display created without `VIRTUAL_DISPLAY_FLAG_PUBLIC` "belongs to the application
  that created it. Only the owner of a private virtual display and the apps that are already on that display are
  allowed to place windows upon it" and needs no permission; its content renders to "a Surface provided by the
  application" ([DisplayManager](https://developer.android.com/reference/android/hardware/display/DisplayManager)).
  Nothing of it appears on the phone's real screen, so the owner sees his browser only through the card (FIXED 1's
  blur holds by construction). Android has a window type for exactly this, `TYPE_PRIVATE_PRESENTATION`: a Presentation
  aimed at a private virtual display uses it ([AOSP change, search excerpt](https://android.googlesource.com/platform/frameworks/base/+/d0746b46a5d8049a7105a16eb25c44810376527e)).
  Flutter shipped this pattern for years to host Android WebViews off-screen ("The Android View is inflated inside of a
  VirtualDisplay"), with touches "dispatched directly to the known Android View" and text input the fiddly part
  ([Flutter, Virtual Display](https://flutter.googlesource.com/mirrors/flutter/+/HEAD/docs/platforms/android/Virtual-Display.md)).
  Size: 412 x 915 CSS px at scale 2 is 824 x 1830 px at 320 dpi.
- **The foreground service** is type `specialUse` (permission `FOREGROUND_SERVICE_SPECIAL_USE`, a free-form
  `PROPERTY_SPECIAL_USE_FGS_SUBTYPE` line; the review of that line happens only on Google Play; no time limit, unlike
  `dataSync`/`mediaProcessing`) ([service types](https://developer.android.com/develop/background-work/services/fgs/service-types)).
  The owner starts it once from the app; it stays while His screen is on, so `serve.py` never has to start an activity
  from the background. Its notification carries **Stop his screen**, which tears the display and every WebView down
  in the app itself, with no round trip to `serve.py` (FIXED 2).
- **WebView locks** (the 3.1 list on this host):
  - `setAllowFileAccess(false)` and `setAllowContentAccess(false)`; no `addJavascriptInterface` at all.
  - `shouldOverrideUrlLoading`: anything not `http`/`https` (or his space through the fence) is refused, and the app
    never calls `startActivity` for a page's link. `intent:` and the rest never reach Android (FIXED 3). Phone-app links
    are stopped the same way; with the Phone-app links item off, the app passes the one link to `serve.py`, which hands
    it to Android with `termux-open-url` as in 3.1 (the Taylor app itself can't start an activity from the background).
  - `setDownloadListener`: refused while Safer browsing is on; with it off, the file goes to `serve.py` for the checks
    in the design's top table, never stored in the app.
  - `WebChromeClient.onPermissionRequest`: camera and microphone denied always. The manifest **declares no `CAMERA` or
    `RECORD_AUDIO` permission**, so nothing in the app could hand them on (FIXED 2, in a second place). Location:
    `onGeolocationPermissionsShowPrompt` denied while the Privacy guard is on; the manifest declares coarse and fine
    location, requested from the owner only when the guard is off and a site asks, so the item's OFF means what the
    design says. WebView has no web notifications, sensors-permission prompts or device APIs to grant.
  - `onShowFileChooser`: only his shelf and art, served by `serve.py`.
  - The WebView is marked `importantForAutofill = noExcludeDescendants`, so the owner's password manager and card
    autofill never attach to his pages (the vault fills; the same mechanics as 3.1's `PasswordManagerEnabled` false).
  - `setMediaPlaybackRequiresUserGesture(true)` (the default): sound starts only when he taps play.
  - Google Safe Browsing in WebView is on by default ([Managing WebView objects](https://developer.android.com/develop/ui/views/layout/webapps/managing-webview));
    it follows the **Safer browsing** item (on with it, off without it), next to the fence's malware and ad lists.
  - `<meta-data android:name="android.webkit.WebView.MetricsOptOut" android:value="true"/>`: no diagnostics upload
    from his browser (same page).
  - `onRenderProcessGone` handled: the tab is destroyed and rebuilt, and he is told the page crashed
    (same page, "Termination Handling API").
  - The user agent stays the WebView's own, with nothing added (3.1, "a stock browser"). Sites can tell it is an
    embedded browser; Google sign-in refuses embedded browsers, so it is a wall there (RESEARCH §1.5). WebView may
    still send `X-Requested-With: app.taylor.screen` on some requests while Chromium finishes removing that header
    ([Android Developers Blog](https://android-developers.googleblog.com/2023/02/improving-user-privacy-by-requiring-opt-in-to-send-x-requested-wih-header-from-webview.html));
    the package id carries nothing of the owner, and the request layer can strip it.
- **Manifest permissions, complete:** `INTERNET`, `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_SPECIAL_USE`,
  `POST_NOTIFICATIONS`, `ACCESS_COARSE_LOCATION`, `ACCESS_FINE_LOCATION`, `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`
  (to open the battery page). Nothing else. No accessibility service, no overlay, no SMS, phone, contacts or storage.
- **Network security config:** cleartext allowed for `127.0.0.1` only (apps targeting Android 9+ block cleartext by
  default; Android 17 adds an implicit localhost config that allows it anyway)
  ([Network security configuration](https://developer.android.com/privacy-and-security/security-config)).
- **Target SDK 36.** On Android 17, apps targeting 37 lose local-network access until they ask for
  `ACCESS_LOCAL_NETWORK`; apps targeting 36 or lower keep it through `INTERNET`, and WebView traffic "will inherit
  permission state from the host app" ([Local network permission](https://developer.android.com/privacy-and-security/local-network-permission)).
  That page does not say whether loopback counts; targeting 36 removes the question until the spike answers it.
  `minSdk` 30 (Android 11).

---

## 3. How it pairs with `serve.py` on localhost

Every Android app shares the phone's loopback, so the Taylor app reaches Termux's listeners on `127.0.0.1` directly,
and so can any other app. That is why everything below is keyed.

1. **Pairing, once.** The owner runs `python serve.py --pair-app` in Termux; it prints six words there and nowhere
   else. They type them into the app. App and server swap fresh random nonces and each proves it knows the code with an
   HMAC over both nonces; both derive the pairing key from the code and the nonces. The app imports it into the
   Android Keystore as a non-exportable HMAC key; `serve.py` keeps it in a 0600 file under `data/owner/`, never in
   papers, zips or set-aside. Five wrong tries throw the code away (PHASE2 §2.3).
2. **The server proves itself on every connection.** Any app can bind `127.0.0.1:8765` while `serve.py` is down. So on
   every connect the app sends a challenge, `serve.py` answers with the HMAC, and then the app answers the server's
   challenge the same way. Only then does the app load anything into a WebView. A wrong or missing answer: nothing
   loads, and the app says "Something else is on Taylor's port. Start his server in Termux."
3. **The host channel.** `serve.py` is a stdlib threading HTTP server that already streams Server-Sent Events, so the
   channel follows that pattern on `8765`: the app holds one SSE stream (`GET /api/screen/host/stream`) for what
   `serve.py` sends (DevTools commands, motor plans, "look now", Stop), and posts results (`POST
   /api/screen/host/{frame,cdp,done}`). Each request carries a session token derived from the pairing key for that
   proven connection. These routes take frames, DevTools replies and gesture results only; they never reach
   `/api/chat`, his records or the key (PHASE2 §2.3). If the channel drops, the app stops every WebView at once.
4. **The fence.** The app sets `ProxyConfig` to `127.0.0.1:8768` with `removeImplicitRules()`, which "force[s]
   localhost and link-local URLs to be sent through the proxy" ([ProxyConfig.Builder](https://developer.android.com/reference/androidx/webkit/ProxyConfig.Builder)),
   and waits for the listener before loading a page. So his space on `8767` comes through the fence's relay like any
   site, and loopback, the phone's own addresses and the app's ports are refused there (FIXED 2 and 3), exactly as in
   1.1. The fence's per-launch password reaches the app over the proven channel; WebView answers a proxy's `407`
   through `WebViewClient.onReceivedHttpAuthRequest` with `handler.proceed(user, password)`, as developers report
   ([search excerpt](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/54957724/using-webview-and-proxy-with-authentication);
   [HttpAuthHandler](https://developer.android.com/reference/android/webkit/HttpAuthHandler)). The spike confirms it.
5. **His own pairing for the owner's page is separate** (PHASE1 1.6): the owner's page in Chrome keeps its cookie; this
   app's pairing only covers the host routes.

---

## 4. The request layer: three routes, one recommended

The host layer (the fence) needs nothing new. The request layer (full addresses, request bodies, WebSockets, service
workers, frame navigations, downloads, the per-tab hold) is the open question PHASE2 §4 left.

**What the WebView gives natively.** `shouldInterceptRequest` sees every request's address and headers (no body);
`shouldOverrideUrlLoading` sees navigations; `ServiceWorkerControllerCompat` can block every service worker's network;
`setDownloadListener` sees downloads. So address-level privacy, SafeSearch, KidGuard words in addresses and scheme
refusals work on any route. What is missing natively is **request bodies**.

**Route A, recommended to prove first: the DevTools protocol over the WebView's own socket.**
- `WebView.setWebContentsDebuggingEnabled(true)` in the screen process opens an abstract Unix socket named
  `webview_devtools_remote_<pid>` ([aw_devtools_server.cc](https://chromium.googlesource.com/chromium/src/+/000656de87f157fb7c762f144192fd08e4c03285/android_webview/browser/aw_devtools_server.cc);
  [Debug using Chrome DevTools](https://developer.android.com/develop/ui/views/layout/webapps/debug-chrome-devtools)).
- Chromium lets a peer connect if it is root or shell (adb) or **the same user id as the browser process** ("From
  processes signed with the same key ... user_id equals getuid()")
  ([devtools_auth.cc](https://chromium.googlesource.com/chromium/src/+/main/content/browser/android/devtools_auth.cc)).
  The Taylor app is that user id; other apps are refused.
- The app connects with `LocalSocket`, speaks the DevTools HTTP/WebSocket handshake, and relays the protocol frames
  over the host channel. `serve.py`'s driver then runs PHASE1 3.1's request layer as written: `Target.setAutoAttach`,
  `Fetch.enable` at the request stage (request bodies included), `Network.setBlockedURLs` for `ws://*`/`wss://*`,
  `Page.frameRequestedNavigation`, download behaviour, the hold; and `look.py` builds the viewport words and
  touchables from `DOMSnapshot` exactly as for Chromium.
- No certificate, no reading of TLS, no change to the fence. Nothing else on the phone gains a way in: only the same
  app or adb can open that socket.
- No published app is found doing this from inside itself; it is the spike's first test (N0.1). If `Fetch` or
  auto-attach is missing in WebView's DevTools, route B or C.

**Route B: the fence reads the traffic (the design's plan) needs a correction.** A network security config can trust
only `"system"`, `"user"` or "a raw resource ID", that is, a certificate compiled into the APK
([Network security configuration, `<certificates>`](https://developer.android.com/privacy-and-security/security-config)).
A certificate "made on the phone at pairing" can't be named there. The two ways to do it anyway:
- the certificate authority is made at build time and baked in, and its private key is carried to `serve.py` on the
  phone; or
- the app accepts the fence's certificate itself in `WebViewClient.onReceivedSslError`, calling `proceed()` only when
  the chain matches the key exchanged at pairing. Whether WebView asks the app about every subresource is unverified.
In both, Android 17's default certificate-transparency check does not apply to custom anchors (same page). Use only if
A fails.

**Route C: Look only.** PHASE2 §4's fallback: no accounts, no typing outside search boxes, no form sends, and the
fence's host-level hold from his first key while the Privacy guard or Approval item is on. Address-level checks still
run natively.

---

## 5. His eyes: pictures of his own WebView

- **Frames come off the private display.** The virtual display renders into an `ImageReader` surface; each acquired
  image is the composited viewport, video included. A look takes the latest frame after the settle and take-in times
  (1.2); the owner's card gets a few frames a second (3.10). `PixelCopy.request(Window, ...)` on the presentation window
  is the second way ([PixelCopy](https://developer.android.com/reference/android/view/PixelCopy)).
- **Protected video stays protected.** A non-secure virtual display blanks secure content: "The content of secure
  windows will be blanked if shown on this display" ([DisplayManager](https://developer.android.com/reference/android/hardware/display/DisplayManager));
  `PixelCopy` returns `ERROR_SOURCE_INVALID` for "hardware-protected" sources. Paid streams play black to him and he
  is told the screen's protected. Nothing tries to get around it.
- **The path after the frame is the design's.** The app posts the frame to `serve.py`; `serve.py` sizes it for the way
  he looked, runs the ages pass and inventory (FIXED 1), stores it under a shot id, and only the id reaches the page;
  `/api/chat` swaps the id for the picture and refuses any other image (1.2, 3.3). With the owner's 9 Dec choice, that
  picture goes to the **private picture-reading model** on Venice (his own eyes, 3.3). Words only or Eyes off: no
  picture leaves the phone for any purpose.
- **The owner's card** gets only frames the ages pass cleared, pixelated until then (FIXED 1); the app never shows the
  page anywhere else.
- **Words and controls** come from the DevTools layout snapshot (route A), cut to the viewport, painted and uncovered
  only (3.2). Without route A, a read-only script through `evaluateJavascript` can collect them, but it runs in the
  page's own world, so a page can feed it hidden text; the picture stays the check (3.2's visible-only rule).

---

## 6. His hands inside it: touches and typing

- **Touches.** For each point of a motor plan the app builds a `MotionEvent` (`ACTION_DOWN`, `ACTION_MOVE`s,
  `ACTION_UP`, the plan's own timestamps in `uptimeMillis`) and calls `webView.dispatchTouchEvent(ev)` on the
  presentation's thread at that time. Coordinates are CSS px x 2. The page receives ordinary touch events through the
  same path a finger takes, so a site sees a touch, not a script. No special permission: Android's `INJECT_EVENTS` is a
  signature-level permission needed only to inject into **another** app's windows
  ([AOSP change](https://android.googlesource.com/platform/frameworks/native/+/985a1b2d79)); an app dispatching events
  to its own view needs none. Flicks and drags keep their speed curve because every move point carries its time. The
  target is re-found in a fresh layout snapshot just before the first point (3.4).
- **Typing.** One character at a time at the motor's pace: `KeyCharacterMap.load(VIRTUAL_KEYBOARD).getEvents()` turns
  a character into key events for `webView.dispatchKeyEvent`; characters with no key (emoji, some accents) go through
  the WebView's input connection with `commitText`, still one at a time. Typos and backspaces are real key events. No
  soft keyboard is involved, so the owner's keyboard, its suggestions and the clipboard never are. Text input is the
  part Flutter had to work around on virtual displays, so it is spike test N0.4. DevTools `Input.dispatchTouchEvent` and
  `Input.insertText` per character are the fallback.
- **Back, tabs, address bar.** Back is `webView.goBack()` after the edge-swipe timing; tabs are separate WebViews on
  the same display (one shown at a time); the address bar and furniture are his space's pages (3.5), as in the design.
- **Passwords and the sign-up email** are filled by `serve.py`'s vault through the DevTools channel into the focused
  field after checking its type; the model never sees them (8.6). Without route A, through the input connection.

---

## 7. His ears: the sound of his screen

Android lets an app capture playback only through screen-capture consent: an app "must bring up the prompt displayed
by `MediaProjectionManager.createScreenCaptureIntent()`, and the user must approve it", plus `RECORD_AUDIO`
([Capture video and audio playback](https://developer.android.com/media/platform/av-capture)); since Android 14 the
consent is per capture session ([Media projection](https://developer.android.com/media/grow/media-projection)). The
manifest leaves `RECORD_AUDIO` out (FIXED 2: the mic is the owner's switch), so on this host his screen's sound plays
for the room, and his RIGHT NOW block says his browser's sound doesn't reach his ears there (PHASE2 §4). If the owner
wants his ears on it later, that is a Phase 2 change with the owner's consent prompt each session, under Ears.

---

## 8. Android's WebView walls against Termux's Chromium

| | Chromium in Termux (set aside) | WebView in its own app (this route) |
|---|---|---|
| Page renderer | No Chromium sandbox inside Termux (PHASE1 1.5) | Out of process since Android 8, always out of process since Android 11, in sandboxed processes "which run in the embedding app's context" ([WebView renderer README](https://chromium.googlesource.com/chromium/src/+/main/android_webview/renderer/)) |
| Sandbox layers | None | `android:isolatedProcess` with an ephemeral user id, plus Chromium's own seccomp-bpf filter on top of Android's ([Chrome Android Sandbox Design](https://chromium.googlesource.com/chromium/src/+/HEAD/docs/security/android-sandbox.md)) |
| If a page breaks the renderer | It runs as Termux: key file, records, vault, logins, every Termux:API permission | It is in a process with no permissions and a throwaway uid; it must break Android's sandbox next |
| If it breaks that too | (already everything) | It lands in the Taylor app: his cookies, the fence password, the pairing key, whose routes take only frames and results. No key, records, vault, storage, camera, mic, SMS or phone permission |
| Files | Closed by policy, stubs and the navigate wrapper | File and content access off; the app holds no storage permission |
| `intent:` and app links | Through `xdg-open`/`termux-open`, so stubbed | Refused in the navigation hook; the app never starts an activity for a page |
| Child-process limit | The owner's Developer options setting | Not needed (spike confirms) |
| Updates | `pkg upgrade` | WebView updates through Google Play with Chrome |
| Video | Software decode | Hardware decode (cooler, longer battery) |

---

## 9. Building it in this container

**What is here (read on 9 Dec, nothing installed):**

| Piece | Here | Current (9 Dec 2026) | Needed |
|---|---|---|---|
| JDK | OpenJDK 21.0.13 (`/usr/lib/jvm/java-21-openjdk-amd64`) | | 17 or newer for AGP 9 |
| Gradle | `/opt/gradle` 8.14.3; wrapper dist **9.7.0** cached in `~/.gradle` (164 MB) | 9.9.3 | AGP 9.3 needs Gradle 9.5+ ([AGP 9.3](https://developer.android.com/build/releases/agp-9-3-0-release-notes)) |
| Android Gradle plugin | **9.3.1** cached | 9.5.3 (needs Gradle 9.6+) | 9.3.1: max API 37, build-tools 36.0.0, JDK 17 ([AGP 9.3](https://developer.android.com/build/releases/agp-9-3-0-release-notes), [AGP 9.5](https://developer.android.com/build/releases/gradle-plugin)) |
| Kotlin | Gradle plugin, compiler and stdlib **2.4.0** cached | 2.5.0 | Pin `kotlin-gradle-plugin:2.4.0` on the classpath (AGP 9.3.1 would otherwise pull 2.2.10, which isn't cached), as `/home/user/app/opendroid/build.gradle` does |
| SDK (`/home/user/android-sdk`, 2.5 GB) | cmdline-tools 19.0, platform **android-36**, build-tools **36.0.0** (aapt2, d8, zipalign, apksigner), platform-tools 37.0.3, NDK 27.2 and CMake (not needed) | cmdline-tools 24.0, platform android-37.2, build-tools 37.0.0 ([SDK repository manifest](https://dl.google.com/android/repository/repository2-3.xml)) | compileSdk 36 and build-tools 36.0.0 are enough |
| androidx libraries | annotation 1.8.1+, annotation-experimental, core 1.18.0, jspecify 1.0.0 cached | | **`androidx.webkit:webkit:1.18.0` not cached** (295 KB AAR; `minCompileSdk=33`; needs annotation 1.8.1, annotation-experimental 1.3.0, core 1.1.0, jspecify 1.0.0, all cached) ([maven metadata](https://dl.google.com/dl/android/maven2/androidx/webkit/webkit/maven-metadata.xml)) |
| Network | `dl.google.com` (Google Maven and SDK repository), `repo.maven.apache.org`, `services.gradle.org` and `plugins.gradle.org` all answer through the proxy | | Only webkit's files on the first build; `--offline` after |
| CPU, memory | 4 cores (Xeon 2.1 GHz), 15 GB RAM, no swap | | Gradle with `-Xmx2g` |
| Disk | `/` 252 GB, **3.8 GB free (95% used)**, shared with the body build and everything else; `/dev/shm` 16 GB in RAM | | About 0.3 to 0.8 GB for this build (build folder plus Gradle's transforms of webkit and the app) |

**So the container can build it today.** The project goes in `scratchpad/hands_build/native/`; check `df -h /`
before each build and keep 1 GB free; the build folder can live in `/dev/shm` if disk runs short.

**Project shape.** `settings.gradle.kts` (repositories `google()`, `mavenCentral()`); `build.gradle.kts` with AGP
9.3.1 and the Kotlin 2.4.0 pin on the classpath; `app/build.gradle.kts`: `namespace` and `applicationId`
`app.taylor.screen`, `compileSdk 36`, `minSdk 30`, `targetSdk 36`, release minified with R8, one dependency
`androidx.webkit:webkit:1.18.0`; `gradle.properties` `org.gradle.jvmargs=-Xmx2g`; `local.properties`
`sdk.dir=/home/user/android-sdk`. No AppCompat, no Compose: framework `Activity` and `Service`, which keeps the APK
small and the dependency list to one library. Kotlin sources compile through AGP 9's built-in Kotlin support.

**Commands.**
```
export ANDROID_HOME=/home/user/android-sdk JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
cd /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/native
./gradlew --no-daemon :app:assembleRelease            # first time online (webkit only), then add --offline
BT=$ANDROID_HOME/build-tools/36.0.0
$BT/zipalign -c -P 16 4 app/build/outputs/apk/release/app-release-unsigned.apk   # AGP already aligned it
$BT/apksigner sign --ks <keystore> --ks-key-alias taylor-screen \
    --out taylor-screen.apk app/build/outputs/apk/release/app-release-unsigned.apk
$BT/apksigner verify --print-certs taylor-screen.apk
```
`zipalign` goes before signing; changing an APK after `apksigner` invalidates it
([apksigner](https://developer.android.com/tools/apksigner)).

**Time.** About 3 to 6 minutes for the first release build (configuration, Kotlin, dex, R8), under a minute for
rebuilds, on these 4 cores. An estimate from comparable builds; nothing was built here.

**Without Gradle (fallback if the cache breaks).** Everything for a plain build is in build-tools 36.0.0 and the JDK:
`aapt2 compile`/`link` against `platforms/android-36/android.jar`, `javac` (with the sources in Java, since no
stand-alone Kotlin compiler is installed), `d8` over the classes and webkit's `classes.jar`, `zipalign`, `apksigner`.

**If the container is ever fresh.** About 450 MB to fetch: cmdline-tools 164 MB, platform-36 62 MB, build-tools 36
60 MB, platform-tools 9 MB (sizes from the SDK repository manifest), Gradle 9.7.0 150 MB, plus Android Gradle plugin
dependencies (about 600 MB in today's cache, of which a small app uses part).

---

## 10. Signing for sideload

- Android 11 and later refuse an app targeting API 30+ that is signed only with the old v1 scheme; v2 or newer is
  required ([Android 11 behavior changes](https://developer.android.com/about/versions/11/behavior-changes-11)).
  `apksigner` picks the schemes from the min and max SDK; with `minSdk 30` it signs v2 and v3
  ([apksigner](https://developer.android.com/tools/apksigner)).
- **Every update must carry the same key**, or Android refuses it and the only way forward is uninstalling, which
  wipes his browser profile (his logins and cookies). A debug key is made per machine, so the first install already
  uses the release key. One key, made once: `keytool -genkeypair -keystore taylor-screen.p12 -storetype PKCS12
  -alias taylor-screen -keyalg EC -groupname secp256r1 -validity 36500`. The same key signs the Phase 2 app later.
- **Where the key lives (the owner's choice):**
  1. *Builder-signed (recommended, fewest steps for the owner).* The builder signs; the keystore and its password are
     kept in a Drive folder of the owner's that is **not** shared by link (the Taylor root folder is link-editable, so
     not there), and never in the repo, papers or zips. The scratchpad is not durable, so it can't be the only copy.
  2. *Phone-signed.* The builder ships an unsigned, aligned APK plus Google's `apksigner.jar` (from build-tools); the
     owner runs one Termux script that makes the key on the phone and signs. The key never leaves the phone. Costs a
     Termux `openjdk-21` install. Termux's own `apksigner` package is a different, older tool with its own syntax
     ([fornwall/apksigner](https://github.com/fornwall/apksigner)), so the script uses Google's.
- Android 14 to 17 block installs of apps targeting below API 24 ([minimum targetSdk matrix, search excerpt](https://bayton.org/android/android-minimum-targetsdk-matrix/));
  target 36 is far above it.

---

## 11. Installing it on the phone

**What the owner does (about 10 minutes):**
1. Get `taylor-screen.apk` onto the phone: download it from their Drive folder in Chrome or Files, or (if it ships in
   the update zip) run `termux-open ~/taylor-live/native/taylor-screen.apk` in Termux.
2. Tap it. The first time, Android asks to allow **Install unknown apps** for that source (Chrome, Files or Termux):
   allow it once. "Android blocks such installs until the user opts into allowing the installation of apps from other
   sources"; on Android 8 and later the switch is per source
   ([Alternative distribution](https://developer.android.com/distribute/marketing-tools/alternative-distribution)).
3. **Install.** Google Play Protect may offer to scan an app it has never seen (Scan app / Don't install, or Send
   this time) ([Play Protect warnings](https://developers.google.com/android/play-protect/warning-dev-guidance)); either
   is fine.
4. Open **Taylor's screen**. Allow notifications (the Stop button lives there). Tap **Battery: Unrestricted** (the app
   opens the page).
5. In Termux: `python serve.py --pair-app`. Type the six words from the Termux window into the app.
6. In his app (Chrome): Settings, His hands, His screen on. The open web follows the owner's site list; no
   informed-yes card on this host.

Updates: steps 1 to 3 again, no new pairing.

**What it does not need.** No accessibility switch, so no "Allow restricted settings" (that is Phase 2); no display
over other apps; no camera, microphone, SMS, phone, contacts or storage permission. Google's enhanced fraud protection
blocks sideloaded installs that ask for SMS, notification or accessibility permissions in its pilot markets
([Google Security Blog](https://security.googleblog.com/2024/02/piloting-new-ways-to-protect-Android-users-from-financial-fraud.html);
[Malaysia rollout](https://blog.google/intl/en-my/company-news/technology/google-launches-enhanced-protection-in-google/));
this app asks for none of them.

**Android's developer verification (where it stands on 9 Dec 2026).**
- Since 30 Sep 2026 it is enforced in Brazil, Indonesia, Singapore and Thailand, for the participating stores; "if
  users sideload your app directly, these new verification requirements won't apply to your app yet"
  ([Developer verification FAQ](https://developer.android.com/developer-verification/guides/faq)). It applies to
  certified devices on Android 8 and later, delivered through Google Play services (same FAQ).
- On 19 Nov 2026 Google set **January 2027** as the start of the worldwide rollout, reaching all countries and install
  sources over several months ([Neowin](https://www.neowin.net/news/despite-backlash-android-developer-verification-is-launching-globally-in-2027/),
  [FoneArena](https://www.fonearena.com/blog/497356/android-developer-verification-global-rollout.html),
  [Help Net Security](https://www.helpnetsecurity.com/?p=391844); from search excerpts).
- Once it reaches the owner's phone, an app from an unregistered developer installs in one of three ways (same FAQ):
  - **The advanced flow, once:** Developer options, "Apps from unverified developers", a check that nobody is coaching
    them, restart, a one-day wait, confirm with fingerprint or PIN, then allow "for 7 days or indefinitely"; each
    install then shows a warning with **Install Anyway**. Developer options can be turned off again afterwards.
    Updates to an unregistered app fail if the advanced flow is turned off, so "indefinitely" fits here.
  - **ADB:** "Apps installed using ADB won't require verification", and the one-day wait does not apply. Termux's
    `android-tools` can do this on the phone itself over Wireless debugging.
  - **A free limited-distribution account:** for "students and hobbyists", "up to 50 specific devices", no ID; it
    registers the package and the signing key.
  Recommended: nothing now; when the warning first appears on the phone, the advanced flow once, set to indefinitely.

---

## 12. The fixed items and the Safety items on this host

| Item | On the native host |
|---|---|
| FIXED 1 (minors) | Unchanged and server-side: every frame, contact sheet and page text through `serve.py`'s ages pass and `kid_block`; stop and leave closes the tab and the display; host blocks in `data/kid_blocked.json` read by the fence. The page is never on the phone's real screen, and the owner's card shows only cleared frames |
| FIXED 2 (the owner's switches and stop) | Stop in the app's notification acts locally at once; a switch off in his page or `serve.py` closes the host channel, and a dropped channel stops every WebView; no camera or mic permission in the manifest; the fence refuses loopback, the phone's own addresses and the app's ports |
| FIXED 3 (the key) | The app holds no key and never calls `/api/chat`; the host routes accept frames and results only; the APK holds nothing secret; the app writes no page text, addresses or frames to files or logs; only web addresses open (navigation hook, file access off, no app links started) |
| Phone-app links | Stopped in the navigation hook; with the item off, handed to `serve.py`, which uses `termux-open-url` |
| Home network | The fence, unchanged (all his traffic goes through it, loopback included) |
| Privacy guard | Address checks natively and in route A; bodies in route A; geolocation prompt denied while on, asked of the owner when off |
| Approval, the hold | The fence's hold as designed; the per-tab hold through route A (C: host-level hold from his first key) |
| Adult filter | SafeSearch on addresses (natively or route A), the category list in the fence |
| Safer browsing | The fence's malware and ad lists, WebView's Google Safe Browsing, downloads refused; with it off, downloads go to `serve.py`'s checks. (No script-engine switch exists in WebView) |
| Hourly cost breaker, Quiet hours, Battery and heat, Refusal stop, Reach limit, Account caps, Honesty gates | Server-side, unchanged |

---

## 13. The spike on the phone (N0, with the owner, about an hour of their time)

1. **DevTools from inside:** the app opens its own `webview_devtools_remote_<pid>` socket; `Target.setAutoAttach`,
   `Fetch.enable` with a POST body seen, `Network.setBlockedURLs` for WebSockets, `DOMSnapshot.captureSnapshot`. Decides
   route A, B or C.
2. **The private display from a foreground service:** a Presentation (or a window context of type
   `TYPE_PRIVATE_PRESENTATION`) holding a WebView keeps rendering while the owner uses other apps, and with the screen
   off; frames from `ImageReader`; a 480p video plays and is captured; protected video comes back black. If a service
   can't hold the window, the fallback is an overlay window (one owner grant, which Phase 2 asks for anyway).
3. **The proxy:** `ProxyController` with `removeImplicitRules()`; the fence's `407` answered through
   `onReceivedHttpAuthRequest`; his space on 8767 through the relay; loopback refused.
4. **Touch and typing:** a tap, a curved scroll and a fling on a plain page and a script-heavy one; typing into a
   search box and a textarea by key events, an emoji by `commitText`.
5. **Memory and heat:** a shop page and a 480p video for ten minutes; the renderer is not killed by the child-process
   limit with that setting left alone.
6. **The owner's Android version and WebView version** (`WebViewCompat.getCurrentWebViewPackage`), and the install
   flow as the owner sees it (Play Protect, developer verification state).

---

## 14. Build order and effort

| # | Milestone | Days | What the owner sees after it |
|---|---|---|---|
| N0 | Spike app and the phone tests above | 1 to 2 | A short plain report: which request route, how hot, how hungry |
| N1 | The app shell: pairing and the server's proof, the host channel, the foreground service and Stop, the private display, one WebView with every lock in section 2, the proxy, **his own pages only** (8767 through the fence), frames to the card | 3 | His start page, Closet and workshop on his own screen, watched on the card. Can serve as slice 1's screen host |
| N2 | The DevTools relay and `serve.py`'s driver on it (`cdp.py` over the relay, the host interface of 1.4, `look.py`'s snapshot), the request layer of 3.1 on route A (or B/C), the launch self-check against this host, tabs | 3 to 4 | Nothing new on the card; the walls are in |
| N3 | The touch and key player from motor plans, target re-find, back and tabs, the vault fill path, crash recovery | 2 | He scrolls, taps and types at his own pace |
| N4 | Tests: JVM tests with fakes for every Android door, the 3.1 self-check, the fixed and Safety rows of section 12 on and off, an instrumented run on the phone; README and INSTALL lines | 2 | Ready for the open web |
| | **Total** | **about 11 to 13** | |

The design's S15 estimate (7 to 10 days) assumed the DevTools driver already existed for the Termux Chromium; with no
Termux browser, N2 builds it here once.

---

## 15. What this asks of the design

1. PHASE2 §4's "a certificate made on the phone at pairing ... named in the app's own network security settings" can't
   work as written (a config names only built-in resources, system or user certificates). Route A replaces it if the
   spike passes; route B needs a build-time authority or pinning in `onReceivedSslError`.
2. The screen runs in its own process (`:screen`), because the proxy override covers every WebView in a process.
3. The manifest declares no camera or microphone permission (FIXED 2, a second place), and declares location only for
   the Privacy guard's OFF.
4. The WebView is excluded from Android autofill, the same mechanics as 3.1's browser autofill off.
5. Phone-app links on this host are handed over by `serve.py`, not the app.
6. With no Termux browser: no informed-yes card, no managed policy file, no PATH stubs, no JIT-less flag, no
   child-process setting for the owner; WebView's Google Safe Browsing joins Safer browsing.
7. Target SDK 36 until the spike shows loopback is outside Android 17's local-network permission.
8. Slice ordering: N0 and N1 can stand in for S2 as slice 1's screen host (section 0).

**Code facts for the planner (both trees, 9 Dec).** Neither `scratchpad/body2d/app` nor `taylor/live` has a `hands/`
package, `/api/screen/*` routes, pairing or a Content-Security-Policy yet. `serve.py` binds `127.0.0.1:8765`, is a
`ThreadingMixIn` `HTTPServer` with SSE streams, and sends `Cross-Origin-Opener-Policy`/`Cross-Origin-Embedder-Policy`
on his page (body2d `serve.py` 4,611 lines, live 4,331). The body build adds `js/look.js` for what he has on, so the
design's planned `js/look.js` (his theme tokens, PHASE1 2.1) needs another name.

---

## Sources

Read 9 Dec 2026. "Search excerpt" means the page was found through search and its text quoted from the result,
because the host was outside this session's network (`www.androidauthority.com` and `www.techrepublic.com` among them).

Android and WebView
- ProxyController: https://developer.android.com/reference/androidx/webkit/ProxyController
- ProxyConfig.Builder (removeImplicitRules): https://developer.android.com/reference/androidx/webkit/ProxyConfig.Builder
- HttpAuthHandler: https://developer.android.com/reference/android/webkit/HttpAuthHandler
- WebView with an authenticating proxy (search excerpt): https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/54957724/using-webview-and-proxy-with-authentication
- Managing WebView objects (Safe Browsing, metrics opt-out, renderer termination and priority): https://developer.android.com/develop/ui/views/layout/webapps/managing-webview
- Debug WebViews with Chrome DevTools: https://developer.android.com/develop/ui/views/layout/webapps/debug-chrome-devtools
- Network security configuration: https://developer.android.com/privacy-and-security/security-config
- Local network permission (Android 17): https://developer.android.com/privacy-and-security/local-network-permission
- DisplayManager (private virtual displays, secure content): https://developer.android.com/reference/android/hardware/display/DisplayManager
- Presentation: https://developer.android.com/reference/android/app/Presentation
- Private presentation window type, AOSP (search excerpt): https://android.googlesource.com/platform/frameworks/base/+/d0746b46a5d8049a7105a16eb25c44810376527e
- PixelCopy: https://developer.android.com/reference/android/view/PixelCopy
- Input injection needs INJECT_EVENTS only across apps, AOSP: https://android.googlesource.com/platform/frameworks/native/+/985a1b2d79
- Foreground service types: https://developer.android.com/develop/background-work/services/fgs/service-types
- Capture audio playback: https://developer.android.com/media/platform/av-capture
- Media projection (consent per session): https://developer.android.com/media/grow/media-projection
- X-Requested-With in WebView: https://android-developers.googleblog.com/2023/02/improving-user-privacy-by-requiring-opt-in-to-send-x-requested-wih-header-from-webview.html
- Google sign-in in embedded WebViews (RESEARCH §1.5): https://developers.googleblog.com/upcoming-security-changes-to-googles-oauth-20-authorization-endpoint-in-embedded-webviews/

Chromium and prior art
- WebView renderer README: https://chromium.googlesource.com/chromium/src/+/main/android_webview/renderer/
- Chrome Android Sandbox Design: https://chromium.googlesource.com/chromium/src/+/HEAD/docs/security/android-sandbox.md
- DevTools socket authorisation: https://chromium.googlesource.com/chromium/src/+/main/content/browser/android/devtools_auth.cc
- WebView DevTools server: https://chromium.googlesource.com/chromium/src/+/000656de87f157fb7c762f144192fd08e4c03285/android_webview/browser/aw_devtools_server.cc
- Flutter, Virtual Display (WebView on a virtual display): https://flutter.googlesource.com/mirrors/flutter/+/HEAD/docs/platforms/android/Virtual-Display.md

Building and signing
- Android Gradle plugin 9.5 (current): https://developer.android.com/build/releases/gradle-plugin
- Android Gradle plugin 9.3 (cached here): https://developer.android.com/build/releases/agp-9-3-0-release-notes
- SDK repository manifest (platforms, build-tools, cmdline-tools, sizes): https://dl.google.com/android/repository/repository2-3.xml
- androidx.webkit versions: https://dl.google.com/dl/android/maven2/androidx/webkit/webkit/maven-metadata.xml
- Android Gradle plugin versions: https://dl.google.com/dl/android/maven2/com/android/tools/build/gradle/maven-metadata.xml
- Gradle current version: https://services.gradle.org/versions/current
- apksigner: https://developer.android.com/tools/apksigner
- Android 11 behavior changes (v2 signing): https://developer.android.com/about/versions/11/behavior-changes-11
- Minimum installable targetSdk (search excerpt): https://bayton.org/android/android-minimum-targetsdk-matrix/
- Termux's apksigner package: https://github.com/fornwall/apksigner

Installing
- Alternative distribution, Install unknown apps: https://developer.android.com/distribute/marketing-tools/alternative-distribution
- Developer verification FAQ: https://developer.android.com/developer-verification/guides/faq
- Global rollout from January 2027 (search excerpts): https://www.neowin.net/news/despite-backlash-android-developer-verification-is-launching-globally-in-2027/ , https://www.fonearena.com/blog/497356/android-developer-verification-global-rollout.html , https://www.helpnetsecurity.com/?p=391844
- Play Protect install prompts: https://developers.google.com/android/play-protect/warning-dev-guidance
- Enhanced fraud protection: https://security.googleblog.com/2024/02/piloting-new-ways-to-protect-Android-users-from-financial-fraud.html , https://blog.google/intl/en-my/company-news/technology/google-launches-enhanced-protection-in-google/

Design inputs: `scratchpad/hands/PHASE1_DESIGN.md` (revision top, 0 to 2, 3.1, 3.12, 16), `PHASE2_OUTLINE.md` (0,
2, 3, 4, 12 to 15), `FOR_THE_USER.md`, `REV1_CHANGES.md`, `REVIEW_rev8.json`, `RESEARCH.md` §1.5;
`scratchpad/taylor/fix14/DECISIONS.md` AX, BH, BJ, CG.
