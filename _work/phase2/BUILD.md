# Phase 2 build: the Android app `app.taylor` (A1 to A6)

Built 10 Dec 2026 on branch `work/phase2-android` (from `work/hands-s1`), in the new top-level `android/` folder.
Plan: `PHASE2_ASSISTANT.md` (this folder), section 6.1, with the §8 decisions and the planner decisions after review.

Nothing in `app/` was changed. The app-side pieces are request files in `requests/` (see below). The Android side is
built against those contracts, with fakes in its tests.

## What is built

One Gradle project, Kotlin, one module `:app` = **"Taylor" (`app.taylor`)**. His browser `app.taylor.screen` is hands
slice 2's; `android/settings.gradle.kts` notes where it joins as `:screen`.

| | |
|---|---|
| Toolchain | JDK 21, Gradle 9.7.0 (wrapper), Android Gradle plugin 9.3.1 (its built-in Kotlin), Kotlin 2.4.0, SDK platform 36, build-tools 36.0.0 |
| App | `compileSdk 36`, `targetSdk 36`, `minSdk 30`, versionName `0.2.0-a6` |
| Libraries | `androidx.core` 1.18.0, `androidx.webkit` 1.15.0; tests: JUnit 4.13.2, Robolectric 4.18.1, `androidx.test:core` 1.7.0 |
| Build | `sh android/build.sh` (a clean build of both APKs, the unit tests and lint, then each APK's size and sha256). Needs `ANDROID_HOME` or `android/local.properties` (`sdk.dir=...`, gitignored) |
| Signing key | Lives **only on his phone** (`~/.taylor-key`, made there once by `tools/make_key.sh`). Every APK he installs is signed there by `tools/sign_on_phone.sh`. Builds here are never signed with it: the release APK comes out unsigned |

### APKs (not committed)

Both come from one clean build (`sh android/build.sh`). Two clean builds in a row gave the same bytes; an incremental build can differ.

| APK | What it's for | Size | sha256 |
|---|---|---|---|
| `app/build/outputs/apk/release/app-release-unsigned.apk` | **His phone.** Signed there, then installed | 5,885,931 bytes | `b4968eae37a1a58043442c8266ac2048ed71ad6fcb8f86b5828cfa8966936335` |
| `app/build/outputs/apk/debug/app-debug.apk` | **Tests here only. Never installed on his phone.** It carries this container's debug key, and Android won't update between keys | 7,375,822 bytes | `37a554ebea73f79058998957afe1a9a541447eb82e55c2cbed364386e99fd618` |

### Signing on his phone (once for the key, then every APK)

1. **Tools, once.** In Termux: `pkg install apksigner`. It brings `openjdk-21`, which has `keytool`. Termux's
   `apksigner` package depends on `openjdk-21`, checked 10 Dec in termux-packages.
2. **The key, once.** Copy `android/tools/make_key.sh` and `android/tools/sign_on_phone.sh` to the phone, then run
   `sh make_key.sh`.
   - It makes `~/.taylor-key/taylor.jks` (PKCS12, RSA 4096, alias `taylor`) and the password file next to it, readable
     only by Termux.
   - Run again, it leaves an existing key alone.
3. **Back up `~/.taylor-key` off the phone**, for example to your Drive, or to a computer by `adb pull` or a USB copy. A
   lost key means uninstalling Taylor and setting up every grant again.
4. **Each APK.** Copy `app-release-unsigned.apk` to the phone and run
   `sh sign_on_phone.sh app-release-unsigned.apk <sha256 from the table above>`.
   - It refuses if the sha256 doesn't match.
   - Otherwise it signs with `apksigner sign`, makes `app-release-signed.apk`, and shows `apksigner verify
     --print-certs`.
   - Note the certificate's SHA-256 the first time. It must be the same on every later APK, for both of his apps.
5. **Install** `app-release-signed.apk`: `termux-open app-release-signed.apk`, or `adb install -r
   app-release-signed.apk` if the phone refuses an app that asks for accessibility.

The whole flow ran here as a dry run with a throwaway key: a wrong sha256 is refused, a match signs, and `apksigner
verify` passes. The key and the signed APK were deleted after.

### What the review round changed (FIX PHASE2 on `fd9982a`)

All of it is in `android/`; `app/` is untouched.

| Item | What changed |
|---|---|
| **M1** Stop must quiet his page | **Media:** `page/MediaGate` decides every mic and camera request. Nothing is granted after a Stop or to any origin but his page. Paired, the house's Ears rules the mic and Eyes the camera. Unpaired, only with the owner's OK for this process (S7). **Confirm or blank:** every bridge call returns `'ok'` from the page's hook. A Stop not confirmed within 200 ms, and every screen-lock Stop, unloads the page (`about:blank`), ending its tracks. It comes back only on an owner touch (see FIX2 1) (`PageHost.stopMedia`, `hardStop`, `reloadIfBlanked`) |
| S1 | Granting the mic in Setup starts his service again, so the microphone type is added (check 5) |
| S2 | `Taylor.stopped` is set before any Stop handler runs, is kept in `RunState`, and clears only on an owner touch (`Taylor.ownerCallUp`; narrowed in FIX2 1). Also open point 9 |
| S3 | Back from the call-up window, `MainActivity.onWindowFocusChanged` puts his page back (check 10) |
| S4 | `RunState.handsWasOn` and `earsWasOn` follow the gate through a listener (check 6, open point 2) |
| S5 | `Taylor.facts` (`page/FactQueue`) holds every fact until the page's hook confirms it. It flushes on `onPageFinished`. The role is marked known only after `[The long press …]` is delivered |
| S6 | Device checks has a text box. The keyboard test writes `check7.keyboard`: the keyboard before, whether the switch worked, the keyboard after it, and after the switch back |
| S7 | Media is refused unless paired, or the owner's OK for this process (Setup, "His page's mic and camera"). The page loads only once serve.py answers |
| S8 | `HandsService` has its own screen-off Stop (registered on connect, removed on unbind and destroy) |
| S9 | The notification re-posts itself when swiped away (delete intent). His app warns when notifications are off. New setup step **Stop Taylor tile**: Android's add-tile prompt on Android 13+, a manual step below. The notifications text is softened |
| S10 | `Facts.cleanLabel`: an app name with `[ ] " \`, a control or format character, or over 40 characters isn't used (`[They called you up.]` instead) |
| S11 | Window reads and pictures appear only in `hands/GatedReader` (gate first, then the root's package re-checked) and `WindowPictureTest` (own window only). A source test checks this |
| S12 | `onRenderProcessGone` rebuilds the web view into the same window and returns true. It is noted as `page.rendererGone` |
| S13 | The page waits for `GET /api/status` (backoff 1 s doubling to 30 s) before loading, and retries after a main-frame error |
| S14 | File inputs ("Restore papers") open Android's picker through his app's activity, or are cancelled when it isn't showing. It uses `FileChooserParams.createIntent` and `startActivityForResult`: the app uses plain `Activity`, so `ActivityResult` isn't available |
| S15 | `Taylor.ensurePage` is the one owner of the page. His app, the session window, the assist door and the service all use it, so a cold start shows the page |
| S16 | `FgsStarter`: a refused start (`SecurityException` or `ForegroundServiceStartNotAllowedException`) falls back to no mic type, then gives up cleanly (`stopSelf`, `[Your ears come back …]` queued). It never throws |
| S17 | `HandsService` removes its gate listener on unbind and destroy. Three connects leave one listener |
| S18 | `hands/ImeSwap` saves the owner's keyboard id in prefs before switching. Switch-back runs on idle, unbind, destroy and the next connect. His keyboard has a 🌐 key that always goes back |
| S19 | The page's Stop calls `window.TaylorAndroid.stop()`, a JS bridge with only `stop`, which calls `Taylor.stop("page")` (not sent back to the page). serve.py's Stops reach the app over the host channel (`HostChannel` contract, request 5) |
| S20 | The FIXED 2 rows are hard-coded natively in `hands/FixedLists.kt` (`FixedTargets`) and checked under every gesture, whatever the Safety items say. The server mirror is named to slice 1 |
| S21 | `NeverHis`: `app.taylor`, `app.taylor.screen`, `com.termux`, `com.termux.api`, `com.termux.boot`, `com.termux.widget`, and the paired page's browser (set at pairing). They are never read, driven or ticked |
| S22 | Assist is text only until slice 2 E1. The picture isn't kept and `png` is always null |
| S23 | `HostChannel.appLabels` sends `POST /api/native/apps`. The main.js and serve.py requests say how labels are stored and shown |
| S24 | The self.js request (to H21/H22 and MIND1) has the table of facts to RIGHT NOW lines |
| S25 | The safety.js request lists the two new Safety items and the five Android grants shown read-only (`POST /api/native/grants`) |
| safety-09 | The debug APK turns on WebView debugging. It is test-only. His phone gets only the release APK, signed there |
| spec-05 | Pause and Wake reach serve.py only by contract (`HostChannel.paused` / `wake`). Unpaired, Pause is local only and **Wake him** says to pair first |

### What the second review round changed (FIX2 on `8eb149e`)

| Item | What changed | Test |
|---|---|---|
| 1 (S2) Only the owner lifts a Stop | `Taylor.ownerCallUp` now runs only from `TaylorSession.onShow` (only the system can start it) and from the owner's own buttons: **He's stopped. Bring him back** at the top of his app, and **Wake him**. `AssistActivity` and a plain `MainActivity` resume show the page but leave the Stop | `Fix2Test.onlyTheOwnerLiftsAStop`: explicit-intent starts of both doors and a resume keep `stopped`; the button clears it |
| 2 (S20) The real role pages | `FixedTargets.WHOLLY_BLOCKED`: `com.android.permissioncontroller` and `com.google.android.permissioncontroller` (Default apps, every role picker, permission dialogs) get no gesture at all. `mayGesture`'s `frontClass` and `frontTitle` have no defaults | `permissionControllerIsBlocked` |
| 3 (S21) Termux and the browser | `NeverHis` adds `com.termux.styling`, `.tasker`, `.window`, `.x11`. `pairedBrowser` is saved in RunState's prefs and restored on start | `termuxAddOnsAndThePairedBrowserIsKept` |
| 4 Pause | `MediaGate` refuses while paused on both branches. `Taylor.pause` runs `page.stopMedia("pause")` | `pauseQuietsMedia` (unpaired and paused) |
| 5 The page's Stop | It is checked like any Stop: the page isn't sent `stopped` (no loop) but is asked `mediaEnded()`, which reports real track state, and is unloaded without a `true`. The bridge is now `WebViewCompat.addWebMessageListener` for his origin only; the app acts only on `'stop'` from the top frame. No `addJavascriptInterface` | `stopBridgeOnlyFromHisTopFrame`, `PageHostTest.aPageStopIsCheckedButNotSentBack` |
| 6 Timers | The unload timer has its own token. A call-up or **Bring him back** cancels it. While stopped, nothing reloads by itself: no load, error retry or renderer rebuild loads the page | `callUpCancelsThePendingUnloadAndStoppedNeverAutoReloads` |
| 7 | `stopped` is written with `edit(commit = true)` | `stopMarkIsCommitted` |
| 8 FAILED start | It can't come from an allowed `startForegroundService`: the allowed window covers the specialUse/untyped start, and only the mic type can be refused, which falls back. So FAILED is a sticky restart or a plain `startService`, with no deadline to call `startForeground`. A guarded `stopForeground` then `stopSelf` | `FixRoundPureTest.foregroundStartFallsBackAndNeverThrows` |
| 9 Stale keyboard | `ImeSwap.switchBack` drops the saved id when the owner is on a third keyboard, and switches nothing | `staleOwnerKeyboardIsDropped` |
| 10 Lint on the release APK | `checkReleaseBuilds = false` is gone, so `lintVitalRelease` (the fatal-severity checks) runs inside `assembleRelease` on the APK that gets signed on his phone. The Android 13 callback in item 11 was flagged by **`lintDebug`** (`NewApi` is Error severity, which lintVital doesn't run). The SDK guard that fixed it stays | `build.sh` fails if either lint fails |
| 11 Hardening | **Recognizer:** it also refuses `onCheckRecognitionSupport` explicitly (Android 13+), and touches nothing of his. **Service:** when it stops, it drops the page only if no window shows it; a showing page stays with that window until it detaches | `RulesTest.recognizerTouchesNothingOfHis` |

Two of these were also checked by putting the old code back: the `MainActivity.onResume` call-up and `MediaGate`'s
unpaired-paused grant. `Fix2Test` failed both times, and the code was restored.

### What the third review round changed (FIX3 on `e2e1616`)

| Item | What changed | Test |
|---|---|---|
| N1 (medium) A squatter on 127.0.0.1:8765 (the unproven view described here was dropped in FIX4 M2) | `page/LinkProof` and `page/ServeLink`. **Pairing:** Setup's **Pair this app** takes the six words from `python serve.py --pair-app`. The server must prove it knows them first (a tag over the app's fresh nonce). Only then does the app send its own tag. Both keep a link key that never crosses the wire, and the words are stretched with PBKDF2 (200 000 rounds). **Proof:** before every load the app sends a fresh 32-byte challenge, and only a correct HMAC counts as up. Anything else that answers, a 200 included, is "not proven". **Unproven:** no load, no media (the owner's OK no longer applies), facts stay queued, no Stop bridge. The owner may still choose, per process, to *see* his page unproven, with none of those. serve.py's half is request 8, with the reference code and test vectors | `Fix3Test`: the vectors match the Python reference; pair then prove; a squatter answering 200 (empty, `{}`, a zero proof, HTML, a replayed proof) is never proven; pairing with a squatter or the wrong words never sends the app's tag; no media for an unproven page even with the owner's OK; end to end, a squatter's page gets no load, then (owner's choice) no media, no facts, no bridge. Mutations of the probe, `MediaGate` and the facts guard were each caught |
| N2 (low) Pause told apart | New `paused(source)` hook. Pause sends it, not `stopped`, then asks `mediaEnded()` the same way. A pause that had to unload the page leaves it blank after the server unpauses, until an owner touch. **This is intended:** an unloaded page is one the app couldn't confirm quiet, so only the owner brings it back | `pauseIsToldApartFromStop` |
| N3 (low) Keyboard id spellings | `ImeSwap.canon` gives one spelling for both forms (`pkg/.Cls` = `pkg/pkg.Cls`), the same as `ComponentName.unflattenFromString(...).flattenToString()`, and every comparison uses it | `keyboardIdsMatchInEitherSpelling` (checked against `ComponentName`) |
| N4 (info) | Open point 11 | none |
| N5 (medium, regression from FIX2 11) A page left with no window and no service | `Taylor.serviceUp` is set by the service on a good start and cleared in `onDestroy`. `PageHost.detach` drops the page (`hardStop`, `pauseTimers`, destroy) when nothing holds it and the service is down. **Close Taylor** unloads the page at once, so either order of the service's `onDestroy` and the app's `onPause` ends with no page | `Fix3ServiceTest` (5): a destroyed service then detach; Close with the service first and with the activity first; the call-up window closing after the system stopped the service; with the service up, the page stays. Removing the detach drop and the Close unload were each caught |
| N6 (docs) | The FIX2 row 10 wording is corrected: `lintDebug` flagged the callback, not `lintVitalRelease` | none |

### Round P2-SECRET (on `2dfe460`): his secrets on the native side

The owner can give him a secret that no window of the app shows. It lives only in serve.py's `data/secret/` and his
brain requests. The page never holds it. The native side gets no new feature, only guards:

| # | Guard | Test (`SecretTest` unless named) |
|---|---|---|
| 1 | His page's web view is `IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS`: Android's autofill service is never asked to save what the owner types in the whisper or Settings fields | `autofillIsOffForHisPage` |
| 2 | `onConsoleMessage` returns true and logs nothing (review safety-13): nothing the page prints reaches logcat | `consoleMessagesAreSwallowed` |
| 3 | The assist text skips password and one-time-code fields: by input type (text password, web password, visible password, number password) and by HTML (an `input` with type=password, or autocomplete one-time-code, current-password or new-password) | `assistTextSkipsSecretFieldsOnARealStructure`, `theSecretFieldRule` |
| 4 | His hands' screen text (`GatedReader.textOf`) skips nodes Android marks `isPassword`, with everything under them | `handsSkipPasswordNodes`, on real `AccessibilityNodeInfo` nodes |
| 5 | No secret path through the bridge; `ownerSays(text: String)` carries words only. The whisper and Settings use the web view's own pairing and serve.py's routes | `noSecretPathThroughTheBridge` (a source rule) |
| 6 | New setup step **Pair his page**, right after pairing the app. It opens his page, whose own existing pairing flow the owner uses (Settings, Pair this page, the words from `python serve.py --pair`), then the owner taps **I paired it**. No native pairing, no bridge call. Until then, his turns from an unpaired page carry only a wordless line, never his secrets | `pairingThePageIsASetupStep` |
| 7 | `allowBackup=false` and the data extraction rules are unchanged; `MediaGate` is untouched | none |
| 9 | No `Log` and no `println` of page text anywhere; the existing source rule covers the new code | `RulesTest.assistContentIsNeverLoggedOrWritten` |

**How real the assist test's structure is.** Robolectric runs Android's own `AssistStructure` builder (in its copy
of the real Android framework) over a real activity window:
- It records `inputType` (a password `EditText` shows 129) and `HtmlInfo`, written through the same `ViewStructure` API
  a WebView uses (`onProvideVirtualStructure`: `newChild`, `setText`, `setInputType`, `setHtmlInfo`).
- It **can't** make a real WebView supply its page's fields: Robolectric's WebView is a stand-in that provides none.
- So the test's "page" is a view filling its virtual structure exactly as WebView does, and both routes are tested on
  that real structure (HtmlInfo without an input type; input type without HtmlInfo).
- A real WebView's structure is a device check.

**Mutations, all caught:** `autofillOn`, `consoleLogs`, `assistReadsPassword`, `handsReadPassword`.

**Also in this round:**
- **The scope of the guarantee (verify S1).** Request 8 and this file now say it in the verifier's words: "The owner
  is protected when the owner's request line and headers arrive in the first read, which serve.py's tests must show
  for the app's web view, its HttpURLConnection probe and alive, the paired Chrome page and the runner. A split owner
  request is protected only if it completes within 200 ms, and a sustained young-connection flood can refuse it (503)
  indefinitely; accepted, like CPU."
- **Two documented limits, pinned in `LimitsTest`, added to (k):**
  - case C: a split request 300 ms late under 1 arrival/ms survives 15/100 on the model (the verifier measured
    16/100). The test fails if it drops below 15.
  - case E: a young flood answers a split request 503, never a silent drop.
- **The probe's margin (amended).** prove gets its own **15 s** past window (`PROVE_PAST`). Under a connection
  flood a full accept backlog can cost SYN retransmits (1 s, then 3 s) before a prove leaves, and with a 5 s window
  that would let a flood make the owner's page reconnect cheaply. Replaying a prove gains nothing; its `c` is
  remembered until its time + 60 s. `X-Taylor-Link` stays at 5 s, `alive` at 60 s, the future side at +5 s.
  - The connect timeout is **4 s** (`ServeLink.CONNECT_MS`). I had first set it to 1 s, which only fails sooner and
    ends the same way. 2 s rides out only the first SYN retransmit (about 1 s); 4 s rides out the second (about 3 s)
    too. When serve.py is down, the connect is refused at once on loopback, so nothing gets slower. Worst case at
    serve.py: 4 s connect + 2 s header read + 3 s read = 9 s, inside 15 s with margin
    (`theProbesTimeoutsFitInsideProvesWindow`).
  - Tests: `Fix10Test.proveWindowIsFifteenSeconds` (a prove 10 s old is answered, 16 s refused; `X-Taylor-Link`
    still refused at 6 s).
  - The mutation `proveWindow5` is caught; `linkWindow60` was re-run and is caught.

### What the tenth review round changed (FIX10 on `976cfd7`)

All of it is in request 8 and the models in `TestSupport.kt`; no app code changed.

**S-1, the front reader against fast streamers.** "Fewest header bytes per second" rewarded a fast streamer: on
loopback, 255 attackers streaming headers got the owner's split request evicted in 100 of 100 seeds. Now:
- A waiting connection that has sent more than 8 KB without finishing its headers is closed at once.
- At the cap, one waiting connection is evicted at random among those older than 200 ms; never a younger one, never
  the arriving one. If none is old enough, the arriving unclassified connection gets 503.
- The RNG is injectable for tests and seeded from `SecureRandom` in serve.py.

`Fix10Test` covers it:
- **The verifier's repro as written, owner open in 100/100.**
- The same attack kept under the 8 KB cap, so only the eviction rule protects the owner: also 100/100.
- A split owner request through a churning flood of 1 000 fast streamers: at least 99/100.
- 8 KB + 1 closed and 8 KB − 1 open.
- With only young waiters at the cap, 503 and nobody evicted.

The repro as written has its attackers send 50 KB each, so the 8 KB cap closes them before any eviction, and it would
pass under the old rule too. The under-the-cap version is the one the `evictByRate` mutation fails.

**S-2, a captured X-Taylor-Link.** `X-Taylor-Link` and `prove` are refused when `c` is more than 5 s old; `alive`
keeps its 60 s. A header replayed later gets no cookie, and the app's cookie stays valid; the cookie is still issued
only on the connection that carried the header. Tests: a 6 s old header and prove refused, 4 s accepted, and the
app's cookie still valid.

**N-1, future skew.** The future side is now +5 s for every `c`. Each `c` is remembered until its own time + 60 s, so
a future-dated `c` can't be replayed after falling out of memory. Tests: +5 accepted and +6 refused; a `c` dated +5
and used at once is still a replay at real time +64; the seen set never grows past the window.

**Mutations, 24 of 24 caught**, run against the seven model test classes (`Fix10Test`, `Fix9Test`, `Fix8Test`,
`Fix7SlotsTest`, `Fix7Test`, `Fix5Test`, `Fix3Test`):
- **FIX10's four:**
  - `evictByRate`: the under-the-cap repro fails;
  - `noHeaderCap`;
  - `linkWindow60`;
  - `seenFromFirstSight`.
- **Every earlier hook, still asserted:**
  - FIX9 B and A: `evictNewest`, `keepEveryCookie`.
  - FIX9: `bareProveOwner`, `deadlineAfterComplete`, a `c` with no time, `logQueries`, a bare probe when paired.
  - FIX8: `runnerNotReserved`, both seen-set caps, the cookie compared with `==`.
  - FIX7: `capCountsReserved`, `idleOnly`, no page header, `skipBootUnlink`, `aliveWithoutM`, "no code" mapped to busy.
  - FIX6: `checkTagBeforeT`, `consumeOnlyOnSuccess`, `writeWords`.

### What the ninth review round changed (FIX9 on `f74b123`)

| Item | What changed | Test (`Fix9Test` unless named) |
|---|---|---|
| M1 The deadline and the owner's long-lived traffic | Request 8: the 10 s deadline is for the request to **arrive** (line, headers, body). After that it no longer applies: not to a handler's own work, not to SSE (held to the idle rule on its writes), not to `alive` (its 500 ms heartbeat). The model's `sweep` applies the deadline only while a request is still arriving | `anAliveLinkIsStillOpenAtSixtySeconds`, `anSseStreamIsStillOpenAtSixtySeconds`, `aLongHandlerIsNotCut` (30 s), `headersTrickledInAreCutAtTenSeconds` |
| S1 Authenticated prove | `prove?c=…&m=HMAC(K, "app\|prove\|c")`. Only an authenticated prove gets a reserved slot; a bare one is unproven traffic and gets `{}` (no free oracle). **App:** its probe sends `m` once paired, and a bare probe before | `bareProvesNeverTakeTheOwnersSlots` (as many bare proves as there are reserved slots; the owner's alive, page and prove still get 200), `proveIsNoFreeOracle`, `theAppsProbeIsAuthenticated` |
| S2 A front reader | Request 8 rule (h'): connections are read and classified before they take a slot (2 s header deadline, about 256 sockets). At the cap the **oldest** unclassified one is closed, never the one arriving | `headerPhaseTricklersDontBlockTheOwner`, `atTheCapTheOldestUnclassifiedGoesNotTheOwner` (on a model of the front reader) |
| S3 Replay after 60 s | Every `c` (prove, alive, `X-Taylor-Link`) is `"<unix seconds>.<32 hex>"`, MAC over the whole string; serve.py refuses one more than 60 s off its clock. **App:** `LinkProof.timedNonce` for all three. `log_message` strips `/api/native/` query strings and never logs the header or cookie | `aCapturedChallengeOverSixtySecondsOldIsRefused` (all three), `theLogHoldsNoChallengeOrMac` |
| A (addendum) One cookie | A new proven load **replaces** `taylor_app` (`cookie = it`); the old one stops working. The Chrome page uses `owner_ok` | `aNewProvenLoadReplacesTheCookie` |
| B (addendum) Eviction rule | Replaces oldest-first. The front reader classifies on the first read, before any cap check (the owner's request arrives in one segment). At the cap it evicts the waiting connection with the fewest header bytes per second, ties at random | `theOwnerGetsThroughAChurningFlood` (1 000 connect-and-stall tricklers, 100 seeded runs, at least 99 must succeed), `atTheCapTheSlowestGoesNotTheOwner` (a request split over two segments) |
| Nit: reserved size | max(16, fan-out + 4) per owner = 20. Fan-out 16: the app's web view at most 6 (Chromium's per-host limit), plus alive and a prove; the paired Chrome page 6; the runner 2 | in the gate model |
| Nit: a squatter's "no code" | Recorded in request 8 as accepted: it costs the owner a re-pair and nothing more | none |

**Mutations, all caught:**
- The four asked for: a bare prove treated as owner; the deadline sweeping the owner's connections after their
  request is in; `c` with no time (the app's `timedNonce`); the newest unclassified connection closed at the cap.
- Two more: query strings logged, and the app's probe sent bare when paired.
- FIX7 and FIX8's ten re-run against the changed models, on their test classes.
- The addendum's two: every cookie kept, and the newest unclassified connection evicted.

**A flaky test, fixed in `7620eab`'s follow-up.** `aCapturedChallengeOverSixtySecondsOldIsRefused` dated its
"61 s old" challenge from the real clock, while the model's clock is fixed when it's built. Pairing takes about a
second, so a second ticking over could make the gap 60, and the test failed once. It now dates the challenge from each
model's own clock, and it passed in three fresh runs and the full build. `7620eab` was pushed with that one failure in
it: the push didn't wait for the build. The next commit fixes it; nothing in the app changed.
- "Alive accepted without `m`" was missed at first: the flood test still used untimed codes, which the new time
  check refuses before `m` is read. The flood now uses timed codes, and it's caught.

### What the eighth review round changed (FIX8 on `3f889e5`)

The page-token design was accepted as built. Additions, all in request 8 and the model:

| Item | What changed | Test (`Fix8Test`) |
|---|---|---|
| 1 The owner's other traffic | The paired Chrome page (a valid `owner_ok` pairing cookie) and the runner (its 0600 token, closed-app life) also use the reserved slots, compared in constant time | `pairedPageAndRunnerUseReservedSlots` (through 100 tricklers; a wrong cookie or token stays unproven) |
| 2 Bounded replay memory | The seen-`c` sets for `alive` and for the page header keep a `c` for 60 s, capped at 10 000, oldest out first | `replayMemoryIsBounded` (both sets) |
| 3 The cookie | 32 random bytes, constant-time compare, memory only, gone after a restart. A stale cookie falls quietly to the unproven pool; the next proven load gets a fresh one | `theCookieIsMemoryOnlyAndAStaleOneIsJustUnproven`, `cookieCompareIsConstantTime` (a source rule on the model) |

**Mutations, all caught:** the runner token not counted as reserved; a seen-`c` set with no cap (the page one and the
alive one, each on its own); a cookie compared with `==`.

No app code changed in FIX8, so its APKs were byte-identical to FIX7's.

### What the seventh review round changed (FIX7 on `c85bef8`)

| Item | What changed | Test (`Fix7Test` unless named) |
|---|---|---|
| 1 Erasing `P` | Request 8: at serve.py boot a stale `app_pair_code.json` is unlinked, next to "prune expired events". A timer (or the housekeeping tick) unlinks it at `until` with no calls needed. `app_pair_code.json` is named on the never-in list next to `app_link.json` | `aStaleCodeIsUnlinkedAtBoot`, `theCodeGoesAtUntilWithNoCalls` (on the request-8 model) |
| 2 Authenticated, capped alive links | Request 8: `GET /api/native/alive?c=<64 hex>&m=HMAC(K, "app\|alive\|c")`; each `c` is remembered 60 s and a replay is refused. Anything unauthenticated gets 403 and is closed at once, so it holds no thread. At most 4 authenticated links, the oldest evicted. **App:** `ServeLink.aliveQuery()` sends a fresh `c` and its `m`; the keep-alive link uses it | `theAppsAliveQueryIsAuthenticated`, `anUnauthenticatedFloodHoldsNothing` (1 000 bad requests; the owner's link stays), `replayRefusedAndTheCapEvictsTheOldest` |
| 3 Slow and flooding clients (amended) | Request 8 (serve.py's rule). A **10 s total deadline per request** (accept to response, however slowly bytes trickle) plus an idle timeout. A **pool of about 48 for unproven traffic** (beyond it, 503 and close). **About 16 reserved slots unproven traffic never uses**: `prove`, the authenticated `alive` links, and page and API requests carrying the page token. **App:** its proven load sends `X-Taylor-Link: c=…&m=HMAC(K, "app\|page\|c")`, and serve.py answers with a memory-only `taylor_app` session cookie (HttpOnly, SameSite=Strict) that puts the page's requests in the reserved slots. Accepted open point: a hostile app can always use CPU | `Fix7SlotsTest` on a model of the rules: `aHundredTricklersDontStarveTheOwner` (48 in, 52 get 503; the owner's prove, alive and token request still answer; no reserved slot for unproven traffic), `aTricklingClientIsCutAtTheTotalDeadline`, `thePageTokenNeedsKAndIsNotReplayable`, `theProvenLoadCarriesThePageHeader`. serve.py's own tests: list item (h) |
| 4 "No code" | Request 8's route table: `start` answers `{"ok": false, "why": "no code"}` when no code is live. **App:** that is REFUSED ("…used up or timed out, run --pair-app again"), not busy | `noCodeIsRefused` (never made, and past `until`), `Fix5Test.busyIsNotNotProven` |
| 5 Rules for serve.py's own tests | Request 8 lists them: (a) the used set's cap and expiry; (b) `serverSecret` fresh at each start; (c) 0600, `O_EXCL`, atomic rename; (d) `--pair-app` replacing an older code; (e) malformed `finish` bodies → `unknown`, no exception (also in the route table); (f) every alive rule; (g) constant-time compares; (h) the timeouts and the thread cap; (i) the boot unlink and the `until` timer on the real files. The model now covers (a) and (e) | `theUsedSetIsCappedAndExpires` (10 050 uses: 10 000 kept, oldest out first, expired entries dropped), `malformedFinishBodiesAreUnknown` (ten malformed bodies) |
| 6 Nits | `RulesTest.pageOpensNoWebSocket` **fails** if `app/js` is missing instead of skipping. Request 8 says "constant-time compares; no answer reveals anything about `P` or `appTag`" in place of "same shape". The WebSocket string rule stays as a tripwire | `RulesTest.pageOpensNoWebSocket` |

**Mutations, 27 of 27 caught:**
- **The full set of 24 on the whole suite, on `db4cf1a`:** the 21 from FIX4 to FIX6, plus your three: the boot without
  the stale unlink, an alive link accepted without `m`, and "no code" mapped to busy.
- **Three for the amended item 3, on the final commit:** the cap counting reserved traffic too, only the idle timeout
  with no total deadline, and the proven load without the page header.
- The model's first wiring of "the cap counts reserved traffic" only touched unproven traffic, so that mutation was
  missed. The hook now puts the owner under the same cap, and the mutation is caught.

### What the sixth review round changed (FIX6 on `f0ef5a8`)

| Item | What changed | Test |
|---|---|---|
| R1 Where serve.py keeps `P` | Request 8: `--pair-app` computes `P` (PBKDF2, the app's salt and rounds) once and stores only `{p, until}`, 0600, with no `sha` and no `tries`. The words are never stored or logged. `P` is never logged and never goes into zips, papers, backups, Drive or a GET route. It is erased on a successful `finish` and when `until` passes; `start` and `finish` check `until` | `Fix5Test.serveKeepsPNeverTheWordsAndErasesIt`, against `Request8Serve`, a model of request 8 in the tests: `P` equals the vector; no word of the code anywhere; erased after success and after expiry |
| R2 Stateless `start` | Request 8: `start` returns `s`, `exp` (now + 60 s) and `t = HMAC(serverSecret, "start\|a\|s\|exp")` with the `serverTag`, and stores nothing. `finish` checks in order: `exp`, then `t`, then the used set; it marks `(a, s)` used **before** it checks the tag, then checks `appTag`. The used set drops entries at `exp` and is capped at 10 000. No pending table, no `start` rate limit, no LRU. The keep-alive route's cap of 4 is gone too, for the same reason. **App:** `finish` carries `exp` and `t` back. A reply with no well-formed `s` (64 hex) and `serverTag` (429, 5xx, unparseable, empty) is **BUSY** ("serve.py is busy or not answering, try again"). A well-formed `s` and `serverTag` whose tag doesn't verify is always **SERVER_NOT_PROVEN** (wrong or old words, or not his serve.py), even if `exp` and `t` are missing, so a squatter can't hide behind "busy". It restarts once on `unknown`, `expired` or `used` | `statelessStartRules` (forged `t`, a `t` that doesn't cover a changed `exp`, an expired `exp`, used before the tag), `aThousandStartsFromAnotherCallerDontBlockTheOwner`, `aWrongFinishCostsOnlyItsOwnStart`, `pairingRestartsOnceOnAStaleStart`, `busyIsNotNotProven` |
| Nit: the old try-count test line | Deleted from request 8 | none |
| Nit: FirstRun's comment | It now says the clear also drops the page's localStorage conveniences (`taylor.settings`, `taylor.setAsideSeen`): nothing on a first install. `deleteAllData` is async, and a fresh install has nothing to race | none |
| Nit: no WebSocket | Request 8 says the page never opens one; live updates stay on EventSource. A source rule checks `app/js` and `index.html`; it ran, it wasn't skipped | `RulesTest.pageOpensNoWebSocket` |
| Nit: a redirect seen twice | `unloadForSafety` is idempotent while already unloaded with a retry pending: the backoff isn't doubled | `Fix5Test.aSecondSafetyUnloadDoesntDoubleTheBackoff` |

**Mutations re-run on the whole suite, 21 of 21 caught:**
- The 15 from FIX4 and FIX5.
- The three server-side ones, applied to the request-8 model: `appTag` checked before `t`; the used set not consumed
  on a wrong `appTag`; `P` written as words.
- Three for this round's app changes: a busy reply reported as "not proven"; a mismatch hidden as busy (checking
  `exp`/`t` before the tag); a second safety unload doubling the backoff.

serve.py's own tests (request 8) must cover the three server-side rules against the real code. The model only shows
the app works against the rules as written.

### What the fifth review round changed (FIX5 on `7caa7eb`, with FIX4's addendum `98dce43` kept)

| Item | What changed | Test (`Fix5Test` unless named) |
|---|---|---|
| F1 Recovery after a serve.py hiccup | The two states are split. **Unloaded for safety** (`PageHost.unloadForSafety`) covers a lost keep-alive, a failed 10 s, grant or fact re-proof, a load that never commits (F2) and a redirect (N2). It unloads the page and retries by itself: 1 s, doubling, at most 30 s, for as long as the page exists. Nothing loads until PROVEN. **Blanked** stays the owner's alone: Stop, Pause, lock; a late safety unload never starts retries over it. His app says "Reconnecting…" with **Try now** (at once, backoff reset) while unloaded, and **Bring him back** only for the owner's unload (stopped, blanked, or no page) | `keepAliveDeathRecoversWithNoOwnerTouch`, `aFailedTenSecondReproofRecovers`, `aFailedGrantReproofRecoversAndTheOldDocumentGetsNoGrant`, `theOwnersStopStaysBlank`, `backoffCapsAtThirtySeconds` (1, 2, 4, 8, 16, 30, 30 s; Try now), `theAppShowsTheWayBackOrTryNow` |
| F2 A proven load that never commits | A 15 s timer is armed with the load. If no document has started by then, the page is unloaded for safety and retried | `aLoadThatNeverCommitsIsRetried` |
| F3 The dead-link window | `dead` (atomic) is set on the link's own thread before main hears. `shouldInterceptRequest` now sees **every** request: subresources pass only while a proven load is armed or proven, and never while `dead`. The armed main frame needs `!dead` too. `dead` resets only on a new proof | `aDeadLinkStopsSubresourcesAtOnce` (fired on another thread, checked before main runs), `noSubresourceWithoutAProvenOrArmedLoad` |
| F4 His own picker and permission dialog | The page is never let go of in `onPause`, only in `onStop` and `onDestroy`. `ownUiPending` is set just before his app's own file picker or permission dialog (`askPermission`) and cleared in its result. `onStop` with it set keeps the page | `ownPermissionDialogKeepsThePage`; `Fix4AddendumTest`: the picker case and real backgrounding still dropping the page |
| F5 The pairing limits | Request 8 rewritten. Each `(a, s)` takes exactly one `finish`, used up right or wrong. The code has no try count, only its 30-minute expiry. At most 4 pending, a new `start` evicts the oldest, pending expires after 60 s, 10 `start`s a minute. No connection rule. `finish` says `unknown`, `expired` or `wrong`. **App:** on `unknown` or `expired` it starts again once by itself | `pairingSurvivesEvictionWithOneAutomaticRestart`, `aWrongFinishCostsOnlyItsOwnStart` (100 wrong finishes, then the owner pairs), `pendingStartsAreCappedAndExpire` |
| N1 First-run storage clear | `page/FirstRun`: once per install of this version, before the first page load, the web view's storage (`WebStorage.deleteAllData`, cookies) is emptied, keyed by a pref | `storageIsClearedOnceOnly` |
| N2 Redirects | A redirect of the proven load is refused (empty 403), never followed, and counts as a failure: unloaded for safety, retried with backoff. Request 8: `/` never redirects | `aRedirectIsNotFollowedAndRetriedWithBackoff` |
| S3 nit | The compare rule also forbids `contentEquals`, `Arrays.equals`, `.equals(` and `compareTo` | `RulesTest.proofCompareIsConstantTime` |

**Mutations re-run on the whole suite, all caught:**
- The verifier's six from FIX4: dropping the `onPageStarted` reset, a reload through without a probe, no re-proof
  before a grant, allowing `localhost`, unblocking Service Workers, `==` in `LinkProof.same`.
- Nine for this round: `contentEquals` in `LinkProof.same`, a safety unload that never retries, an uncapped backoff,
  Bring him back while unloaded for safety, no commit timeout, subresources ignoring `dead`, `onStop` ignoring
  `ownUiPending`, no automatic pairing restart, following a redirect.

### What the fourth review round changed (FIX4 on `3e39f14`)

| Item | What changed | Test |
|---|---|---|
| M1 The page held to the proof after the load | "Proven" now belongs to one document (`PageHost.docGen`). Only the app's own load after a proof counts, and only once: the next main-frame request passes (`shouldInterceptRequest`) and the next main-frame start is proven. Any other main-frame request (his page's own `location.reload()`, a link, `location.href`) gets an empty 403 before a byte loads; the app proves serve.py again and loads afresh. Every other main-frame start clears "proven", removes the Stop bridge and stops the watch. Each media grant and each fact is re-proven first; the request waits for the answer. While a proven page is up, the keep-alive link (`GET /api/native/alive`, request 8) notices a dead serve.py within 1.5 s, and the proof is asked again every 10 s. Anything but PROVEN unloads the page | `Fix4Test`: `aPageReloadAfterTheProofFailsGetsNothing` (the lead's scenario: proven, the probe flips to UNPROVEN, the page reloads itself: 403, not proven, permission denied, facts queued, no bridge, no load until serve.py proves again, then one load); `pageInitiatedNavigationIsCancelledAndReproven`; `onlyTheAppsOwnProvenLoadIsProven`; `everyMainFrameStartResetsTheProof`; `grantIsReprovenFirst`; `factIsReprovenFirst`; `aDeadServeIsNoticedByTheKeepAlive`; `reproofEveryTenSeconds` |
| M2 No unproven view | It is gone (`showUnproven` doesn't exist). Unpaired or unproven, nothing loads, and his app shows its own screen: "pair this app", "he's stopped", or "waiting for his serve.py to prove itself". Service Workers are blocked (`page/SwBlock`: `setBlockNetworkLoads(true)`, no file or content access, and an empty 403 for anything a worker would fetch) | `serviceWorkersAreBlocked`, `noUnprovenViewAndNoLocalhost`, `Fix3Test.aSquatterGetsNoPageNoMediaNoFactsNoBridge` (nothing loads, ever) |
| S1 127.0.0.1 only | His own page is `http://127.0.0.1:8765` and nothing else; the bridge's origins match. His page uses no `localhost` URLs (checked in `app/js` and `index.html`) | `noUnprovenViewAndNoLocalhost` |
| S2 Hooks only into the proven document | `PageHost.run` (window, stopped, paused) calls the page only while it is proven. Only the `mediaEnded()` question goes to any page. A Stop of an unproven page unloads it | `hooksOnlyIntoTheProvenDocument` |
| S3 Constant-time compare | A source rule: `LinkProof.same` uses `MessageDigest.isEqual` and no `==` | `RulesTest.proofCompareIsConstantTime` |
| S4 The pairing limits | Request 8: at most 4 pending `(a, s)`, 10 `start`s a minute, and a failed `finish` costs a try only for an `(a, s)` from a `start` on the same connection | Request 8's tests |
| Nit: "pause" reserved | `Taylor.stop("pause")` is sent as `stop-pause`: a Stop, never read as a pause | `aStopNamedPauseIsAStop` |
| Nit: open points | Now in order | none |
| S5 (addendum) A file picker with the service down | His app lets go of the page in `onStop` (and when finishing), not on every pause. With a file picker out (`pendingFiles`), it keeps the page through the stop, so the picker's answer reaches a live page. The picker's result is read by the app itself (one file, several, or none) | `Fix4AddendumTest`: `filePickerAnswerReachesALivePageWithTheServiceDown`, `onlyPausedKeepsThePage`, `stopWithoutAPickerDropsThePageWhenTheServiceIsDown` |
| S6 (addendum) A way back after Pause or Close | **Bring him back** shows whenever his page is down: stopped, unloaded (a Pause that had to unload it, Close) or not there at all. It brings him back through a fresh probe. The status line says the same | `bringBackAfterPause`, `bringBackAfterClose` |

**The mutations the lead asked for were each caught by the suite**, every one run against the whole suite with the
code restored after:
- dropping the `onPageStarted` reset (alone, and every navigation reset);
- letting a page reload through without a probe;
- dropping the re-proof before a grant;
- allowing `localhost`;
- unblocking Service Workers;
- `==` in `LinkProof.same`.

The addendum's guards were checked the same way: dropping the page on every pause, ignoring a pending picker on
stop, and showing the button only when stopped. Each was caught.

### How each plan item is met

**A1, the shell.**
- `MainActivity`: his page and the setup screen, with **His page**, **Setup** and **Stop** at the top.
- `service/TaylorService`: the foreground service.
  - It owns the one web view (decision 14) and keeps it alive.
  - Its notification carries **Stop**.
  - Its type is `specialUse` on Android 14 and later, plus `microphone` when the mic grant is held. If Android refuses
    the mic type from the background, it runs without it and tells his page `[Your ears come back when they open you
    or call you up.]`.
  - Screen off counts as a Stop (4.1), here and in `HandsService`.
  - It remembers whether it was running; the gate listener keeps whether Hands or Ears was on (decision 9).
- `service/StopTileService`: the **Stop Taylor** tile.
- `Taylor.stop()`: Stop runs every local part first (hands idle, session closed), then tells the page, then the server
  (FIXED 2). `Taylor.pause()` marks the gate paused locally first.

**A2, the role's parts.** These are the four parts of 1.1.
- `TaylorVoiceService`:
  - It is guarded by `BIND_VOICE_INTERACTION` and points at `xml/voice_interaction.xml` exactly as 1.1 gives it
    (session and recognition services named, `supportsAssist` true, keyguard launch false, local interaction false).
  - `onReady` tells his page `[The long press on their phone calls you up now.]` the first time it is bound. It also
    runs the decision 9 start check.
  - `onShutdown` tells his page `[The long press doesn't call you up anymore.]` when the role is gone.
  - `showOwn()` opens his own window only under decision 4's rule, with show flags `0`. A source test checks that
    `SHOW_WITH_ASSIST` and `SHOW_WITH_SCREENSHOT` appear nowhere.
- `TaylorSessionService` and `TaylorSession`. On show:
  - **Lock screen:** if the phone is locked, the session closes at once. Nothing is read, the mic is not opened, and
    the only fact is `[They tried to call you up on the lock screen.]` (1.3).
  - **His page:** the session moves his live page in from the service (decision 13). Without the service it shows the
    placeholder bubble. **Open Taylor** is always there; **Wake him** shows when he is paused.
  - **Assist text and picture:** they go through `AssistGate` (4.1 and 4.2, decision 6). Whatever is kept goes only to
    the host channel (`assistLook`, not paired in this build, so nothing leaves). Nothing is written to files or logs,
    and both are dropped when the session hides.
- `TaylorRecognitionService` refuses at once: `ERROR_LANGUAGE_UNAVAILABLE` on Android 12 and later, `ERROR_CLIENT`
  before. It never opens the mic (decision 5).
- `AssistActivity` handles `ACTION_ASSIST` and `VOICE_COMMAND`. It shows the same session view, with the same lock
  screen rule.

**A3, the accessibility service skeleton.**
- `xml/hands.xml` is as 3.1 gives it: the three event types, `feedbackGeneric`, `flagReportViewIds`, retrieve, gestures
  and screenshot true, `isAccessibilityTool="false"`, `packageNames="app.taylor"`. Key filtering, touch exploration
  and interactive windows are never set.
- `HandsService` holds itself idle: his own package, event types 0, the cover removed, his keyboard switched back.
- `HandsGate` is the 4.1 table as pure Kotlin.
  - `live`: Hands, Real screen, not paused, not stopped, not quiet hours, KidGuard not stepped away.
  - `filter`: idle, or his own package plus the driven ticked app.
  - `mayRead`: the driven ticked app's nodes only.
  - `mayGesture`: `TargetAppGuard`, a "his account" tick, and look-only for Settings and home screen.
  - `mayPicture`: follows sight.
- `GlobalActions` is the 3.1 table.
  - Back and Home are always allowed in a driven session.
  - Recents, notifications, quick settings and closing the shade are allowed only with the App allowlist off and the
    shade ticked.
  - Lock screen, power dialog, screenshot, split screen, the accessibility shortcut and buttons, and headset hook are
    never allowed. Any other action is refused.
- The never-empty package list is covered three ways:
  - `FilterSpec` can't be built empty or blank.
  - `ServiceInfoApplier` is the only file that sets the service's filter, and a source test checks that.
  - It only ever applies a `FilterSpec`.

**A4, the grant flow.**
- `setup/GrantFlow` holds the steps in section 7's order, accessibility before the role (decision 10):
  - Notifications
  - Stop Taylor tile (S9)
  - Battery Unrestricted
  - Pair (waits for slice 2)
  - His hands, with a **Restricted settings (App info)** button for Android 13 and later
  - Digital assistant app
  - Display over other apps
  - Microphone
  - Camera
  - His keyboard
- `GrantReader` reads each grant's state:
  - Accessibility: `ENABLED_ACCESSIBILITY_SERVICES`, in either spelling.
  - The role: `RoleManager.isRoleHeld(ROLE_ASSISTANT)`.
  - The battery optimisation exemption, overlay, the runtime permissions, and the enabled keyboards.
- `GrantReader` opens the exact page for each step:
  - `ACTION_ACCESSIBILITY_SETTINGS` for his hands.
  - `ACTION_APPLICATION_DETAILS_SETTINGS` for the restricted step.
  - `ACTION_MANAGE_DEFAULT_APPS_SETTINGS` for the role, falling back to `ACTION_VOICE_INPUT_SETTINGS`.
  - The pages for overlay, battery and keyboards.
- Owner screens use Android's own names ("Digital assistant app").

**A5, his keyboard.**
- `keyboard/TaylorKeyboard` ("Taylor's keyboard") uses the plain QWERTY of `KeyboardLayout` and the skin hook
  `KeyboardSkin.current`.
- Keys don't type yet, except the 🌐 key, which always goes back to the owner's keyboard. `KeyboardSwitch`
  (`ImeSwap`) puts his keyboard in and the owner's back, with the owner's keyboard id saved first. It is used only by
  the device check and by idle, unbind and the next connect, which always switch back.

**A6, the device-test build.**
- This is the debug APK above. The setup screen's **Device checks** section has three owner-started tests:
  - **Cover test:** a pass-through cover for 5 seconds.
  - **Keyboard switch test:** his keyboard for 5 seconds, then back.
  - **Window picture test:** a picture of his own setup screen only, reported as its size and then dropped.
- It also lists what the role and the service noted as yes/no and times only:
  - Assist text arrived or not.
  - Picture arrived or not.
  - A lock-screen close.
  - What `onReady` did.
  - The service's mic type.
  - The keyboard switch (`check7.keyboard`) and the window picture (`check7.picture`).
  - A page hard stop (`page.hardStop`) and a renderer rebuild (`page.rendererGone`).
- Screen text, pictures and heard words are never kept.

**His page in the app (decisions 13 and 14).**
- `page/PageHost` makes the web view once, on a `MutableContextWrapper` (`Taylor.ensurePage`, one owner). It loads
  `http://127.0.0.1:8765/` once, after serve.py answers `GET /api/status`.
- `attach` and `detach` move the view between the activity and the session window without reloading. Timers keep
  running while no window shows it.
- Mic and camera requests go through `MediaGate` (M1, S7). Only his own page can have them: `http` on `127.0.0.1` or
  `localhost`, port 8765. Links elsewhere don't load in his app.
- Cleartext is allowed for those two hosts only (`network_security_config.xml`).
- `page/PageBridge` calls `window.__taylor.native.{fact, calledUp, ownerSays, stopped, window}`, with the argument
  JSON-quoted. Each call returns `'ok'` or `'none'`, and facts stay queued until `'ok'` (request
  `app__js__main.js.md`).

**The owner's switches.**
- `gate/GateParser` reads `GET /api/native/gate` version 1 (request `app__serve.py.md` 4) with serve.py's rules:
  - A switch is on only on the exact `'on'`.
  - Paused only on the exact `'paused'`.
  - A Safety item reads ON unless exactly `false`.
  - A tick is on only on the exact `true`.
  - Anything unknown reads as everything off.
- Until slice 2's host channel fills it, the gate stays `SAFE`. So in this build:
  - His hands are always idle.
  - A call-up never keeps the screen. He hears `[They called you up. Your hands are off, so you didn't see their
    screen.]` when Android handed it over.

**The FIXED lines in this build.**
- **FIXED 1:** nothing of the screen reaches him in this build. Kept assist text goes only to `POST /api/assist/look`,
  where serve.py runs KidGuard's word check first (request 6). Pictures wait for slice 2 E1.
- **FIXED 2:**
  - Stop acts locally first. It comes from the notification, the tile, the app button, screen off (service and
    hands), the page (`TaylorAndroid.stop`), serve.py (by contract) and Pause.
  - It always quiets his page's media (M1).
  - The never-his apps and the FIXED 2 screens are native and not toggleable.
- **FIXED 3:** no key anywhere. A source test checks that `venice`, `api_key` and `apikey` appear nowhere under
  `android/app/src/main`.
- **The word stays out of his head.** The facts never contain "assistant", "as an AI", "language model", "chatbot" or
  "how can I help" (unit test).

## Tests and lint

- `./gradlew :app:testDebugUnitTest`: **176 tests, 0 failures, 0 errors, 0 skipped.**

  | Class | Tests | What it covers |
  |---|---|---|
  | `AssistGateTest` | 12 | Every 4.1 and 4.2 row, the lock screen, decisions 4 and 9, and the facts' wording |
  | `HandsGateTest` | 8 | The idle filter, reads, gestures, pictures, `TargetAppGuard`, the empty-filter refusal, the global-action table |
  | `GateParserTest` | 7 | Robolectric |
  | `RulesTest` | 11 | Source rules (one filter setter, a constant-time proof compare (FIX4 S3), window reads only through the gate (S11), the recognizer touches nothing of his (FIX2 11), no assist flags, no key, no logging), the grant order, the keyboard layout, the Stop order |
  | `ManifestTest` | 6 | Robolectric: the role's four parts, `hands.xml`, the permissions guarding each service, the assist and voice-command doors |
  | `PageHostTest` | 13 | Robolectric: ten moves each way, one load; waiting for serve.py with backoff; the main-frame retry; M1 (no hook: blank after 200 ms; lock: at once; back only on the owner's open or call-up); a page Stop isn't sent back; renderer rebuild in place; media versus gate and Stop; file chooser cancel and hand-off; his own page only; the bridge's answers |
  | `FixRoundPureTest` | 7 | Hostile app names (S10), the start fallback (S16), the saved owner keyboard (S18), `MediaGate`, `FactQueue`, the FIXED 2 lists with every Safety item off (S20, S21), no piling gate listeners |
  | `SecretTest` | 7 | Robolectric: P2-SECRET's guards |
  | `LimitsTest` | 2 | Robolectric: request 8's documented limits, pinned |
  | `Fix10Test` | 12 | Robolectric: FIX10 on the request-8 models |
  | `Fix9Test` | 13 | Robolectric: FIX9 on the request-8 models and `ServeLink` |
  | `Fix8Test` | 4 | Robolectric: FIX8 on the request-8 models |
  | `Fix7Test` | 8 | Robolectric: FIX7 items 1, 2, 4 and 5 on the request-8 model and `ServeLink` |
  | `Fix7SlotsTest` | 4 | Robolectric: FIX7 item 3 (amended), slots and the page token |
  | `Fix5Test` | 19 | Robolectric: one or more per FIX5 item (see the FIX5 table) |
  | `Fix4AddendumTest` | 5 | Robolectric: FIX4 S5 and S6 on the real `MainActivity` |
  | `Fix4Test` | 12 | Robolectric: one or more per FIX4 item (see the FIX4 table) |
  | `Fix3ServiceTest` | 5 | Robolectric: FIX3 N5, the page never outlives both its window and the service |
  | `Fix3Test` | 8 | Robolectric: one or more per FIX3 note (see the FIX3 table) |
  | `Fix2Test` | 8 | Robolectric: one or more per FIX2 item (see the FIX2 table) |
  | `FixRoundAndroidTest` | 4 | Robolectric: the Stop mark is set first and kept, and the owner clears it (S2); `RunState` follows the gate (S4); facts wait for the page (S5); the hands lock Stop and one listener over three connects (S8, S17) |
  | `FgsTypeTest` | 1 | `specialUse` only from Android 14 |
  | `OwnerCallUpTest` | 1 | Robolectric: an owner call-up stops any drive (not the calling session) and clears a past Stop |

- `./gradlew :app:lintDebug`: **No issues found.** `lintVitalRelease` (fatal checks on the release APK) runs inside
  `assembleRelease` and passes.
  - It first found that the `specialUse` service type needs Android 14 while `minSdk` is 30. That is fixed in
    `FgsType`.
  - The rest were cleaned up in code. `lint.xml` turns off only `BatteryLife` (sideloaded, never a store),
    `OldTargetApi` (the plan fixes 36), `IconLauncherShape`, `TypographyDashes` (owner text quotes the
    `--pair-app` flag) and the version-update notices.
  - Two suppressions are marked in place and are left as they are:
    - `InlinedApi` on constants that are only compared.
    - `ExportedService` on the recognition service, which other apps must reach so it can refuse them.
- `aapt2 dump badging` shows package `app.taylor`, target 36. `apksigner verify` passes.

## Device checks for the owner

Install first.
1. Sign `app-release-unsigned.apk` on the phone as in "Signing on his phone".
2. Install it: in Termux run `termux-open app-release-signed.apk`, tap Install, and allow installs from Termux once.
3. If the phone refuses an app that asks for accessibility, install it over ADB from Termux:
   `adb install -r app-release-signed.apk` (Termux `android-tools`, Wireless debugging paired).
4. Start `python serve.py` in Termux as usual, then open **Taylor**.

| # | What to do | What should happen | Note down |
|---|---|---|---|
| 0a | Open Taylor. Allow notifications. Swipe the notification away | A "Taylor" notification with a **Stop** button. Swiped away, it comes straight back | Yes or no |
| 0q | **Pair his page** (after 0p): Setup, Pair his page. His page opens; in it, Settings, Pair this page, the words from `python serve.py --pair`. Then I paired it | In his page: **Settings, His secrets shows Give**, not "Pair this page…". Until you do this, this check reads "waiting for the owner", like check 6 | Yes, or waiting for the owner |
| 0r | **No autofill in his page.** Type into his page's whisper field and a Settings field, then leave the page | No save-password or autofill prompt appears. Settings, Passwords and accounts (your autofill service) holds nothing new from Taylor | Yes or no |
| 0p | **Pair first.** This needs serve.py's half (request 8) on the phone. In Termux run `python serve.py --pair-app`. In Setup tap **Open: Pair this app** and type the six words. Then try once with a wrong word | The right words: "Paired", and his page loads. A wrong word: "didn't prove it knows those words", and nothing is paired | Yes or no |
| 0b | Tap **His page**. Then stop serve.py in Termux, watch his app, start serve.py again, and wait | His page shows once serve.py proves itself. When serve.py stops, his page goes within about 2 seconds and his app says "Reconnecting…" with **Try now**. When serve.py is back, his page comes back by itself within 30 seconds, or at once with Try now. **All the checks after 0p need request 8 on the phone** (Phase 2 installs after the hands lane's serve.py work carries it) | Yes or no, and roughly how long the page took to go |
| 0c | Setup: **Stop Taylor tile** (Android 13+: Android asks to add it; older: add it by hand). Tap the tile | The tile is in quick settings. Tapping it stops him (his page goes quiet) | Yes or no |
| 0d | Setup: **Allow his page the mic and camera**, then turn Ears on in his page. Tap **Stop** at the top. Then close and reopen the app, and tap **He's stopped. Bring him back** | His Ears work after the OK, not before. After Stop the mic dot goes off within a moment. Reopening alone leaves him stopped; the button brings his page back | Yes or no |
| 0e | In his page, use **Restore papers** (or any file input) | Android's file picker opens. Cancelling leaves the page working | Yes or no |
| 1 | Setup: follow **His hands**, then **Digital assistant app**. Pick Taylor | Taylor is in the list and can be picked | Yes or no, and the exact menu path on your phone |
| 2 | Try each call-up your phone has: hold power, hold Home, swipe up from a bottom corner, Samsung side button | His window comes up over the app you were in | Which ones work |
| 3 | On the Digital assistant app page, turn **Use text from screen** and **Use screenshot** on. Call him up over Chrome. Open Setup, Device checks. Then turn both off and do it again | With them on: `check3.text: arrived` and `check3.picture: arrived`. With them off: `not given` | The four lines |
| 4 | His hands and Digital assistant app: was the switch greyed out ("Restricted setting")? Did you need App info, ⋮, **Allow restricted settings**? Was Display over other apps greyed too? | One Allow covers them all | Your Android version, what was greyed, and APK or ADB install |
| 5 | Grant the Microphone in Setup (that starts his service again with the mic type). Call him up with Ears on in his page and speak. Then go to the home screen (his app in the background), wait a minute, and speak again | His page hears you in the window. Setup shows `check5.serviceMic: started with the mic type` | Whether he heard you both times, and the `check5` line |
| 6 | Settings, Apps, Taylor, Battery: **Unrestricted**. With his app running, restart the phone. Don't open him | **Until pairing** (slice 2) it reads `check6.onReady: waiting for the owner`: the app can't read Hands or Ears yet, so they count as off. That is the expected result now. After pairing, with Hands or Ears on, it reads "starting his service" and his notification comes back by itself | The `check6` line, and whether the notification came back |
| 7 | Setup, Device checks: **Cover test**; then enable Taylor's keyboard (setup step), tap the **Type here** box and press **Keyboard switch test**; then **Window picture test** | Cover: the screen tints for 5 seconds and your taps still work through it. Keyboard: his keyboard shows in the box for 5 seconds, then yours is back. Its 🌐 key also takes you back. Picture: "worked: W×H" on Android 14 and later | The cover result, the `check7.keyboard` line and the `check7.picture` line |
| 8 | Lock the phone. On the lock screen, try the long press | Either nothing opens, or his window flashes and closes at once. Setup shows `check8.lockScreen: closed at once` if it opened | Which one happened |
| 9 | With his page running and Ears on, call him up over Chrome and talk to him in the window. Then close the window, put his app in the background and talk again | His page keeps running in the window: same mood, no restart, he hears you. In the background his Ears still hear you (mic dot showing) | Each half, yes or no. Anything that paused |
| 10 | Switch ten times between his app (**His page**) and the call-up window. Then call him up over **His page** itself and close the window | No reload, no lost words, never two copies of his page. After closing, his page is back in his app, not blank | Yes or no. When it went wrong, which switch it was |

Undo: under Digital assistant app pick another app (or None), and switch off Taylor's hands in Accessibility. Setup,
**Close Taylor** stops his service.

## Requests filed (`_work/phase2/requests/`)

| File | What |
|---|---|
| `app__serve.py.md` | The Real screen switch (`HANDS_SWITCHES`, loosening); `house.hands.apps` (`not`/`look`/`his`, step-up a loosening) with the never-his packages refused (the Taylor apps, Termux and its add-ons, the paired browser) and `appLabels`; the Safety items `apps` (out of reserved) and `settingsLook`; `GET /api/native/gate` v1; `POST /api/native/{stop,pause,wake,apps,grants}`; the server's Stops pushed to the app; `POST /api/assist/look`, text only until slice 2 E1, with KidGuard and `kid_stop('screen')`; the fact lines. Each has its tests |
| `app__js__safety.js.md` | `apps` exists, `settingsLook` added, `SAFETY_KEYS`, and the five Android grants shown read-only with defaults and hints |
| `app__js__main.js.md` | The `window.__taylor.native` hook (`fact`, `calledUp`, `ownerSays`, `stopped`, `window`; each must answer, Stop within 200 ms, no loop back), the page's Stop calling `TaylorAndroid.stop()`, the `#swRealScreen` row, and the His apps list with labels from the app |
| `app__js__self.js.md` | To H21/H22 and MIND1: `realScreen` in the switch list, the table of facts to RIGHT NOW lines, and the golden test changes |
| `app__index.html.md` | The row markup |
| `app__hands__by_target_list.md` | The three FIXED 2 rows and the never-his packages. The native list (`FixedLists.kt`, the Phase 2 Android build's) holds on the phone; slice 1 owns the server mirror |

## Open points

1. **The signing key** is decided: only on his phone, every APK signed there (see "Signing on his phone"). The debug
   APK is test-only.
2. **Pairing and the host channel** are slice 2 (N1). Until then:
   - The gate is `SAFE`. Hands stay idle and the call-up never keeps the screen.
   - Decision 9 reads Hands and Ears as off, so `onReady` waits for the owner (check 6).
   - His page's mic and camera need the owner's OK for each process (S7).
   - Stop, Pause and Wake reach only the app and his page, not serve.py. A serve.py Stop can't reach the app.
   - His apps labels and the grants report have no channel to go over.
   - `HostChannel.Unpaired` is the single place to replace.
3. **The look-only rule.** In this build gestures need a "his account" tick, and "look only" allows reads only. Outline
   3 and 7 may define look-only gestures (scrolling) more finely. `HandsGate.mayGesture` is the one place to change.
4. **A phone call as a Stop (4.1).** It needs a call-state listener and `READ_PHONE_STATE`. It is not in this build, and
   it is listed for P2.1 with the session loop.
5. **Camera in the background.** The service's type is `specialUse|microphone`, so his Eyes work only while one of his
   windows shows. A `camera` type can be added if the owner wants Eyes in the background.
6. **Robolectric** is used for the web view, the manifest and JSON. The role and accessibility callbacks themselves
   (`onReady`, `onHandleAssist`, `onServiceConnected`) need the phone: device checks 1 to 9.
7. The build machine of `PHASE2_ASSISTANT.md` 9 was not this container. Here the SDK was installed fresh to
   `/opt/android-sdk` (cmdline-tools, platform 36, build-tools 36.0.0, platform-tools). `play.google.com` and
   `repo.gradle.org` are blocked here, and nothing needed them.
8. `HANDOFF.md` is not touched on this branch. The lead owns it.
9. **The Stop rule (S2, FIX2 1).** A Stop holds until the owner touches him:
   - the long press (the system-bound session);
   - **Bring him back** (shown whenever his page is down: a Stop, a Pause that had to unload it, or Close) or
     **Wake him**;
   - a new drive the owner starts (slice 1's session loop must clear `Taylor.stopped` when it starts one).

   Opening his app or the assist door from another app doesn't count. It is kept across process deaths. Until then:
   - His page gets no mic or camera.
   - A call-up's screen is dropped.
   - His own window stays shut.
   - His page doesn't load at all, after a Stop or after a restart with the Stop still set. It stays blank until that
     touch.
10. **Not built yet, by plan:** "Add an app" for His apps, which reads `PackageManager` and sends labels. It needs
    the paired channel, so it comes with slice 2.
11. **"Bring him back" and other apps (FIX3 N4).** It is a normal button. Another app's accessibility service, if the
    owner has switched one on, could press it and lift a Stop. His own hands can't: `app.taylor` is never his.
    Android's accessibility grant is the owner's, so this is noted, not coded around.
12. **The link key** lives in the app's private prefs (`link`), like the Stop mark. Wrapping it with the Android
    Keystore would protect it from a rooted phone's file reads. That's a later hardening, not needed for a squatter
    on the port.
