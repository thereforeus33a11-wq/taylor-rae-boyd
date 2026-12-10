# Phase 2 review: android/ (app.taylor) at fd9982a, branch work/phase2/android

**Verdict: FIX.** One must, eleven shoulds and seventeen notes. The shoulds are wanted in the same round.

Must-fix list:
1. **safety-01**: Stop from the notification, tile, screen-off or app button does nothing locally to the page's mic or camera, and the web view keeps granting mic and camera after a Stop.

How this review was done: read only, at fd9982a. There were two lenses (spec, safety), and each finding was checked against the code by a separate verifier. The safety lens's input was cut off after safety-06. I re-checked safety-07, -08 and -09 against the code myself; their grading below is mine. Line numbers are from the checkout. Where a verifier cited different PageHost lines (79, 113-118), the real lines are 57 and 91-96.

---

## MUST

### safety-01: Stop leaves the page's mic and camera running
- **Where:**
  - `android/app/src/main/java/app/taylor/Taylor.kt:25-26` (Taylor.stop)
  - `page/PageBridge.kt:11-14`
  - `page/PageHost.kt:57`, `:91-96`
- **Problem:**
  - Taylor.stop runs the Stoppables first: HandsService goes idle, TaylorSession hides, AssistActivity finishes. None of these touches the web view.
  - It then sends `PageBridge.stopped(source)`. That call does nothing when `window.__taylor.native` is missing, and app/js has no `native`: `app/js/main.js:132` sets `window.__taylor = T` and nothing more. The hook exists only as a request (`_work/phase2/requests/app__js__main.js.md:5-30`).
  - `host.stopped` goes to `HostChannel.Unpaired`, which does nothing.
  - `PageHost.detach` calls `resumeTimers()` on purpose (`PageHost.kt:57`), and the service keeps the web view alive (`TaylorService.kt:61`).
  - `onPermissionRequest` (`PageHost.kt:91-96`) grants AUDIO_CAPTURE and VIDEO_CAPTURE to the page's origin without checking `Taylor.stopped` or the gate.
  - Result: after any native Stop, including screen lock, Ears keep running and can get the mic again. This breaks `PHASE2_ASSISTANT.md:125` ("Pause and Stop close it at once") and the FIXED 2 claim at `BUILD.md:156` and `:235`.
- **Fix:**
  - In `onPermissionRequest`, deny when `Taylor.stopped` is set, and when the gate has Ears off (audio) or Eyes off (video).
  - Make the page Stop confirm itself: `evaluateJavascript` with a callback, the hook returns `'ok'`.
  - If there is no `'ok'` within about 200 ms, and always for `"lock"`, do a hard local stop: `loadUrl("about:blank")` (or `PageHost.destroy()`). That ends every getUserMedia track. Reload his page only when the owner next opens him or calls him up.
  - Add a unit test: Stop with no hook leaves no page holding media.

## SHOULD (wanted in the same round)

### spec-01: the service never gets the mic type when the mic is granted after it starts
- **Where:** `MainActivity.kt:108-111`, `service/TaylorService.kt:50-54`
- **Problem:**
  - The FGS type is chosen once, in onStartCommand.
  - `TaylorService.start` is called only from `MainActivity.kt:46` (onCreate) and `TaylorVoiceService.kt:20` (onReady).
  - In the section 7 order, ROLE comes before MIC (`GrantFlow.kt:4-18`), so the service is already running when the mic is granted.
  - The grant result (`MainActivity.kt:108-111`) only calls `fillSetup()`, and the activity is singleTask (`AndroidManifest.xml:39`), so onCreate does not run again.
  - The service stays specialUse only. Background Ears are blocked, and checks 5 and 9 can fail for this reason alone. Decision 14 treats a check 9 failure as the signal to switch to the fallback design.
- **Fix:**
  - After RECORD_AUDIO is granted, call `TaylorService.start(this)` again while the activity is in front.
  - BUILD.md check 5: note this.
  - The camera half does not apply: the manifest declares only specialUse and microphone (`AndroidManifest.xml:66`).

### spec-02: `Taylor.stopped` is never cleared
- **Where:** `Taylor.kt:16`, `:26`
- **Problem:**
  - The only write is `stopped = true` in stop(). The comment at :16 promises a clear that no code does.
  - Screen-off sets it (`TaylorService.kt:31`).
  - It is read by AssistGate (`AssistGate.kt:47`, `:49`), OwnSessionPolicy (`:75`) and `HandsGate.live` (`HandsGate.kt:15`).
  - So after the first lock, he is shut out for the life of the process. Plan 4.1 (`PHASE2_ASSISTANT.md:233`) says Stop ends one drive. This is latent while the gate is SAFE.
- **Fix:**
  - Make `stopped` cover the drive only. Clear it when the owner calls him up or opens a session (an owner action), and when a new owner-started drive begins. Or drop it from AssistGate and OwnSessionPolicy.
  - Add a test, and state the rule in BUILD.md open points.
  - Combine with safety-10: set the flag before the handlers run, and keep it until that clear.

### spec-03: closing the call-up window can leave his app blank
- **Where:** `assist/TaylorSession.kt:102`, `SessionView.kt:53`, `PageHost.kt:52-60`
- **Problem:**
  - onHide detaches the web view and leaves it with no parent. PageHost does not remember the previous holder.
  - MainActivity re-attaches only in onResume or showPage (`MainActivity.kt:50-53`, `60-64`).
  - The session is an overlay, so the activity underneath is usually not paused and onResume does not run.
  - If he is called up over His page and the window is then closed, the page area is empty. This breaks decision 14.
- **Fix:**
  - Override `onWindowFocusChanged(true)` in MainActivity to call `showPage()`. Or have PageHost hand the view back to the last container that is still attached.
  - BUILD.md check 10: add "call him up while His page is open, then close the window".

### spec-04: Decision 9's start check can never pass
- **Where:** `service/TaylorService.kt:62-66`
- **Problem:**
  - `handsWasOn` and `earsWasOn` are copied once, at service start, from a gate that is always SAFE (`GateInputs.kt:16-37`). TaylorService never listens to the gate.
  - So `StartPolicy.onReady` (`AssistGate.kt:80-83`) is always false. `TaylorVoiceService.kt:18-19` always notes "waiting for the owner".
  - BUILD.md check 6 (`:205`) expects the service to start by itself. The one-time copy would still be wrong after slice 2.
- **Fix:**
  - Update RunState from a `Taylor.gate.listen` callback, so it holds the latest Hands and Ears.
  - Add to BUILD.md open point 2 and check 6: "check 6 reads 'waiting for the owner' until pairing".

### spec-06: facts are lost when no page is listening
- **Where:** `TaylorService.kt:59`, `TaylorVoiceService.kt:17`, `:29`, `HandsService.kt:64`, `Taylor.kt:35`
- **Problem:**
  - EARS_LATER is sent before `Taylor.page` exists (line 59 runs before line 61), so it is always lost in the very case it exists for.
  - `roleKnown = true` is stored before ROLE_HELD is sent, and usually there is no page yet, so ROLE_HELD is never sent again.
  - ROLE_GONE and HANDS_GONE are fire-and-forget the same way.
  - `PageBridge` does nothing until the hook exists, and nothing queues or retries.
- **Fix:**
  - Queue facts in Taylor when there is no page or no hook.
  - Flush the queue from `onPageFinished`, using an evaluateJavascript callback that confirms the hook ran.
  - Set `roleKnown` only after ROLE_HELD is confirmed delivered.

### spec-07: the keyboard part of device check 7 cannot be observed
- **Where:** `MainActivity.kt:86`, `hands/KeyboardSwitch.kt:18` (`switchIn`)
- **Problem:**
  - The setup screen has no EditText, so no keyboard ever comes up.
  - `switchIn` drops a false return from `switchToInputMethod`, and no DeviceChecks note is written.
  - BUILD.md:206 tells the owner to watch for his keyboard in a text box that does not exist.
- **Fix:**
  - Add a focused EditText to the Device checks section.
  - Record `check7.keyboard` through DeviceChecks.note: the switch result, the IME before, the IME after the switch, and the IME after the switch back.

### safety-02: the web view trusts anything on 127.0.0.1:8765
- **Where:** `page/PageHost.kt:75-76`, `:91-96`, `TaylorService.kt:61`, `TaylorVoiceService.kt:18-20`
- **Problem:**
  - The check is only scheme, host and port.
  - The page is loaded at boot with no wait for serve.py, and serve.py exits if the port is taken (`app/serve.py:5588-5593`).
  - An installed app that binds 8765 first gets Taylor's mic grant (under his microphone FGS) and camera, plus calledUp and fact calls carrying the front app's name.
  - It is overstated in one place: `ownerSays` has no callers today.
- **Fix:**
  - Until slice 2 pairing can prove the page, grant mic or camera in `onPermissionRequest` only after the page has proved itself. For example, after `onPageFinished`, compare a per-boot nonce from serve.py (fetched over the paired channel) with the one the page shows.
  - Until then, at minimum: no mic or camera grant while `!Taylor.host.paired`, or ask the owner once per process. Do not load the page at boot until serve.py answers.
  - Note the rule in BUILD.md.

### safety-03: screen-off Stop exists only while TaylorService runs
- **Where:** `service/TaylorService.kt:30-37`, `:71`
- **Problem:**
  - The only ACTION_SCREEN_OFF receiver lives in TaylorService.
  - "Close Taylor" (`MainActivity.kt:92-94`) stops the service while HandsService stays bound (`HandsService.kt:23-29`).
  - It is latent now (`driving` is never set), but once slice 1 sets it, a drive running with the service closed would not stop on lock.
- **Fix:**
  - Register a second screen-off receiver in `HandsService.onServiceConnected` (unregister in onUnbind and onDestroy) that calls `Taylor.stop("lock")`. Or move the receiver into an Application subclass.
  - Add a test.

### safety-04: the notification Stop can disappear, and the tile is never offered
- **Where:** `service/TaylorService.kt:82-89`, `MainActivity.kt:46`, `GrantFlow.kt:5`
- **Problem:**
  - With targetSdk 36 (`build.gradle.kts:20`), Android 14 and later let the owner swipe away the ongoing FGS notification, and there is no deleteIntent to bring it back.
  - The service starts before notifications are granted, yet GrantFlow promises "his Stop button is always in your shade".
  - StopTileService is never offered through `requestAddTileService`.
- **Fix:**
  - Use `setDeleteIntent` to post the notification again.
  - When notifications are denied, show an in-app warning that Stop is missing from the shade.
  - On API 33 and later, add a setup step that calls `StatusBarManager.requestAddTileService` for the Stop Taylor tile.
  - Soften the GrantFlow text.

### safety-06: the front app's name goes unchanged into a trusted bracketed fact
- **Where:** `assist/Facts.kt:17-19`, `assist/TaylorSession.kt:113-115`, `AssistGate.kt:43`, `:56`, `:64`
- **Problem:**
  - `getApplicationLabel(...).toString()` is put straight into "[They called you up over $app...]".
  - The page's filter (requests `app__js__main.js.md:28`) checks only the leading `[`, the trailing `]` and the length.
  - A label such as `Maps.] [They type: "..."` forges a fact or owner speech in his context. JS injection is not possible (JSONObject.quote); this is text injection.
- **Fix:**
  - Add `Facts.cleanLabel`: strip `[ ] " \` and control characters and newlines, collapse whitespace, cap at 40 characters.
  - If anything was removed, or the result is blank, use CALLED_UP.
  - Add a unit test with a hostile label.

### safety-07: window reading and screenshots are held back only by convention
- **Where:** `res/xml/hands.xml:7`, `:9`; `src/test/java/app/taylor/RulesTest.kt` (no such rule)
- **Problem:**
  - The service declares `canRetrieveWindowContent` and `canTakeScreenshot`.
  - RulesTest enforces the filter setter (`:16-21`) but nothing about where `rootInActiveWindow`, `getWindows`, `takeScreenshot` or `takeScreenshotOfWindow` may be called.
  - Today the only use is `WindowPictureTest.kt:13-16`, which is limited to his own package. Nothing stops slice 1 code from reading windows without `HandsGate.mayRead` or `mayPicture`.
- **Fix:**
  - Add a RulesTest that allows those calls only in WindowPictureTest.kt and one gated reader file.
  - That reader must call `HandsGate.mayRead` or `mayPicture` before every read.

## NOTES (fix when convenient; not blocking)

### From the spec lens
- **spec-05**, `_work/phase2/BUILD.md:44`, `:156`
  - Problem: Pause is listed as a Stop source, but `Taylor.pause` (`Taylor.kt:29-33`) has no callers, and Wake goes to `Unpaired.wake()`, which returns false (`HostChannel.kt:27`).
  - Fix: reword so that Pause and Wake are contract-only until slice 2.
- **spec-08**, `page/PageBridge.kt:16`
  - Problem: `ownerSays` is never called, SessionView has no input, and check 9 dropped the owner-message hand-off.
  - Fix: either state that the in-window page's own input and Ears are the hand-off, or add a text box that calls ownerSays. Put the clause back in check 9.
- **spec-09**, `setup/GrantFlow.kt:13`
  - Problem: section 7 steps 8, 12 and 13 have no owner text, and neither does the note that a greyed-out "Display over other apps" is covered by the step 4 Allow.
  - Fix: add that text to ROLE.how and OVERLAY.how, plus a closing line about Advanced Protection.
- **spec-10**, `MainActivity.kt:82`
  - Problem: the Restricted settings button shows on every Android version.
  - Fix: add `Build.VERSION.SDK_INT >= TIRAMISU` to the condition.
- **spec-11**, `MainActivity.kt:47`
  - Problem: on a cold first open the page is blank, because `Taylor.page` is created later, in `onStartCommand` (`TaylorService.kt:61`).
  - Fix: let MainActivity get or create the PageHost through a shared accessor, or re-attach when the service reports the page is ready.
- **spec-12**, `assist/AssistGate.kt:51`
  - Problem: when Hands is on but Real screen is off, or after a Stop, he is told HANDS_OFF ("Your hands are off"), which is not true.
  - Fix: use CALLED_UP or over(app) when `g.hands` is true.
- **spec-13**, `hands/HandsGate.kt:18`
  - Problem: the Android gate refuses only `app.taylor`, not `app.taylor.screen`.
  - Fix: add a NEVER_HIS set of both packages to filter, mayRead and mayGesture, with a test.
- **spec-14**, `assist/AssistGate.kt:47`
  - Problem: `mayListen` is computed but never read.
  - Fix: pass it to calledUp, or remove it and document that the page's Ears switch is the only control.
- **spec-15**, `page/PageHost.kt:86`
  - Problem: the comment says other links "open outside the app", but the code only blocks them.
  - Fix: correct the comment.

### From the safety lens
- **safety-08**, `hands/CoverOverlay.kt` (`view` field and `test`), `HandsService.kt:49-53`
  - Problem: `goIdle` touches the cover's plain `view` field and the keyboard's `ownerIme` from whatever thread calls it, while `test()` posts show and switchIn to main. Today every Stop and gate path runs on main, so this is latent. Once slice 2 pushes gate updates or Stop from a network thread, a race can leave the cover or his keyboard in place.
  - Fix: make goIdle post itself to the main looper if called off it, and make those fields @Volatile.
- **safety-09**, `android/app/build.gradle.kts:37-39`, `BUILD.md:24`
  - Problem: the device-test APK is a debug build, so it is debuggable, and over the paired ADB (BUILD.md:191) `run-as app.taylor` can read his web storage. This is acceptable for A6.
  - Fix: before daily use, install a release build that is not debuggable (open point 1), and say so in BUILD.md.
- **safety-10**, `Taylor.kt:25-26`
  - Problem: `stopped` is set after the handlers run (`.also`) and lives in memory only. Under START_STICKY, a restart quietly lifts a Stop.
  - Fix: set it first, and keep it in RunState until the owner-action clear from spec-02.
- **safety-11**, `assist/SessionView.kt:38`
  - Problem: the session window has no Stop button.
  - Fix: add Stop, wired to `Taylor.stop("session")`, and Pause when it is real.
- **safety-12**, `hands/KeyboardSwitch.kt:10`
  - Problem: `ownerIme` is kept in memory only. If the process dies mid-switch, the owner is left on a keyboard whose keys do nothing.
  - Fix: save it in prefs and restore it from onServiceConnected through goIdle.
- **safety-13**, `page/PageHost.kt:90`
  - Problem: there is no `onConsoleMessage` override, so the page's console output (including API error text) goes to logcat.
  - Fix: override it to return true.
- **safety-14**, `AndroidManifest.xml:12`
  - Problem: SYSTEM_ALERT_WINDOW and its setup step are unused; the cover uses TYPE_ACCESSIBILITY_OVERLAY.
  - Fix: remove both until the marker and face bubble exist.
- **safety-15**, `host/HostChannel.kt:11`
  - Problem: Stop calls `host.stopped` on the main thread. Once slice 2 makes it a real network call, Stopper's runCatching will swallow NetworkOnMainThreadException and the server will never hear of the Stop.
  - Fix: the contract should say stopped() and paused() queue the call to a background executor and retry until the server confirms.

---

## Plan items (spec lens)

| Item | Status | Gaps |
|---|---|---|
| A1 shell (package, FGS with Stop, tile, setup screen, Stop order) | Mostly done | spec-01 mic type; spec-05 Pause not wired (docs); safety-01 Stop does not reach the page; safety-04 shade/tile |
| A2 role parts (manifest, voice_interaction.xml, lock-screen close, recognizer refuses, no assist flags) | Done | spec-06 facts lost; spec-04 decision 9 inputs |
| A3 accessibility skeleton (hands.xml, idle filter, single setter, HandsGate, GlobalActions) | Done | safety-07 no read/screenshot rule test; spec-13 second package |
| A4 grant flow (section 7 order, decision 10, GrantReader) | Done for order and state | spec-09 and spec-10 owner text |
| A5 keyboard | Done (keys do not type yet, as planned) | safety-12 |
| A6 device-test build (DeviceChecks, three tests, BUILD.md sheet) | Done in shape | spec-07 keyboard check cannot be seen; check 6 cannot pass (spec-04); check 9 hand-off dropped (spec-08); check 10 misses spec-03 |
| Decisions 2, 3, 4, 5, 6, 7, 10, 12 | Done | none |
| Decision 9 (start on boot if Hands or Ears was on) | Partial | spec-04 |
| Decision 11 | Request file only | (owned by slice 1) |
| Decision 13 (owner-message hand-off) | Partial | spec-08 |
| Decision 14 (one web view moves between windows) | Partial | spec-03 blank after close; spec-11 blank on cold open; spec-01 mic type |
| FIXED 2 (Stop local first) | Order is correct and tested (`RulesTest.kt:64-72`) | No local effect on the page (safety-01) |
| FIXED 3 (key never in either direction) | Done (`RulesTest.kt:30-35`; no key in android/) | none |

Other spec-lens results:
- There are 46 unit tests, matching BUILD.md.
- app/ is unchanged in this commit, and the requests name hands slice 1 as owner.
- BUILD.md open points omit four things: spec-02, spec-04, spec-05 and spec-06.

## Refuted or partly refuted claims
- **safety-05 (AssistActivity exported, ignores the gate): refuted.**
  - The plan makes it the exported second door for ACTION_ASSIST and headset VOICE_COMMAND (`PHASE2_ASSISTANT.md:71-75`, `:93-94`).
  - No assist content arrives there, so AssistGate would only return the plain fact it already sends (`AssistActivity.kt:30`). It shows the paused face (`:28-29`).
  - Quiet hours and phoneShow govern only his own sessions (OwnSessionPolicy). Stop finishes the activity (`:35`).
  - MainActivity is already exported as the launcher activity.
  - Optional hardening: send a plain fact, not calledUp, when the referrer is a third-party app.
- **spec-05, partly refuted.** "Once paused locally there is no way back" cannot happen, because nothing pauses locally. The plan does not ask for a native Pause, so only the doc fix remains (now a note).
- **safety-02, partly overstated.** `ownerSays` has no callers, so the owner's words are not sent today. The attack needs a hostile app that is already installed and takes the port while serve.py is down. Rated should, not must.
- **spec-01, the camera half is refuted.** No camera FGS type is declared (`AndroidManifest.xml:66`).

## Lens summaries
- **Spec:**
  - A1 to A6 are built and match the plan's shape.
  - The section 7 grant order and decisions 2 to 7, 10 and 12 are met.
  - Decisions 9, 13 and 14 are partial (spec-04, spec-08, spec-03 and spec-11).
  - Device-sheet checks 5, 6, 7 (keyboard), 9 and 10 can mislead or cannot pass as written.
  - Four omissions from BUILD.md's open points.
  - No musts from this lens after verification.
- **Safety:**
  - These checks passed:
    - HandsService is held idle (single setter tested, FilterSpec cannot be empty, `driving` never set).
    - The lock screen closes the session and AssistActivity at once.
    - The recognizer refuses without opening the mic.
    - There is no addJavascriptInterface, and bridge arguments are JSON-quoted.
    - Cleartext is allowed only to localhost.
    - Components are permission-bound, and PendingIntents are immutable.
    - allowBackup is false and data extraction is excluded.
    - There are no Log or println calls, and no Venice key anywhere in android/.
  - The one must: native Stop does not quiet the page's media (safety-01).
  - Shoulds: page trust on the port (safety-02), lock Stop only while the service runs (safety-03), Stop missing from the shade or tile (safety-04), label injection (safety-06), no read/screenshot rule test (safety-07).
