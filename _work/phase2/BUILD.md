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

Both come from one clean build (`sh android/build.sh`). An incremental build can differ in bytes.

| APK | What it's for | Size | sha256 |
|---|---|---|---|
| `app/build/outputs/apk/release/app-release-unsigned.apk` | **His phone.** Signed there, then installed | 5,782,499 bytes | `3321cc46e63e2be0f3d7eaa7ebe1c2674f5e51f5e2c72477e843f09a8b03df29` |
| `app/build/outputs/apk/debug/app-debug.apk` | **Tests here only. Never installed on his phone.** It carries this container's debug key, and Android won't update between keys | 7,231,034 bytes | `b42a61017e4122ba459b974c0e98b59c5bd34d56ecbe3bd2d59732aceb6f515c` |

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

### How each plan item is met

**A1, the shell.**
- `MainActivity`: his page and the setup screen, with **His page**, **Setup** and **Stop** at the top.
- `service/TaylorService`: the foreground service.
  - It owns the one web view (decision 14) and keeps it alive.
  - Its notification carries **Stop**.
  - Its type is `specialUse` on Android 14 and later, plus `microphone` when the mic grant is held. If Android refuses
    the mic type from the background, it runs without it and tells his page `[Your ears come back when they open you
    or call you up.]`.
  - Screen off counts as a Stop (4.1).
  - It remembers whether it was running and whether Hands or Ears was on, for decision 9.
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
- Keys don't type yet. `KeyboardSwitch` puts his keyboard in and the owner's back. It is used only by the device check
  and by idle, which always switches back.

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
- Screen text, pictures and heard words are never kept.

**His page in the app (decisions 13 and 14).**
- `page/PageHost` makes the web view once, on a `MutableContextWrapper`. It loads `http://127.0.0.1:8765/` once.
- `attach` and `detach` move the view between the activity and the session window without reloading. Timers keep
  running while no window shows it.
- Mic and camera requests from the web view are granted only to his own page, `http` on `127.0.0.1` or `localhost`
  port 8765. Links elsewhere don't load in his app.
- Cleartext is allowed for those two hosts only (`network_security_config.xml`).
- `page/PageBridge` calls `window.__taylor.native.{fact, calledUp, ownerSays, stopped, window}`, with the argument
  JSON-quoted. Each call is a no-op until the page has the hook (request `app__js__main.js.md`).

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
- **FIXED 1:** nothing of the screen reaches him in this build. Kept assist content goes only to `POST /api/assist/look`,
  where serve.py runs KidGuard's word check and the ages pass first (request 6).
- **FIXED 2:** Stop acts locally first. It comes from the notification, the tile, the app button, screen off and Pause.
- **FIXED 3:** no key anywhere. A source test checks that `venice`, `api_key` and `apikey` appear nowhere under
  `android/app/src/main`.
- **The word stays out of his head.** The facts never contain "assistant", "as an AI", "language model", "chatbot" or
  "how can I help" (unit test).

## Tests and lint

- `./gradlew :app:testDebugUnitTest`: **47 tests, 0 failures, 0 errors, 0 skipped.**

  | Class | Tests | What it covers |
  |---|---|---|
  | `AssistGateTest` | 12 | Every 4.1 and 4.2 row, the lock screen, decisions 4 and 9, and the facts' wording |
  | `HandsGateTest` | 8 | The idle filter, reads, gestures, pictures, `TargetAppGuard`, the empty-filter refusal, the global-action table |
  | `GateParserTest` | 7 | Robolectric |
  | `RulesTest` | 7 | Source rules (one filter setter, no assist flags, no key, no logging), the grant order, the keyboard layout, the Stop order |
  | `ManifestTest` | 6 | Robolectric: the role's four parts, `hands.xml`, the permissions guarding each service, the assist and voice-command doors |
  | `PageHostTest` | 5 | Robolectric: ten moves each way, one web view, one load; his own page only; the bridge's quoting |
  | `FgsTypeTest` | 1 | `specialUse` only from Android 14 |
  | `OwnerCallUpTest` | 1 | An owner call-up stops any drive (not the calling session) and clears a past Stop |

- `./gradlew :app:lintDebug`: **No issues found.**
  - It first found that the `specialUse` service type needs Android 14 while `minSdk` is 30. That is fixed in
    `FgsType`.
  - The rest were cleaned up in code. `lint.xml` turns off only `BatteryLife` (sideloaded, never a store),
    `OldTargetApi` (the plan fixes 36), `IconLauncherShape` and the version-update notices.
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
| 0a | Open Taylor. Allow notifications | A "Taylor" notification with a **Stop** button stays up | Yes or no |
| 0b | Tap **His page** | His page from serve.py shows inside the app | Yes or no |
| 0c | Pull down quick settings, edit tiles, add **Stop Taylor**, tap it | Nothing breaks. The app stays up | Yes or no |
| 1 | Setup: follow **His hands**, then **Digital assistant app**. Pick Taylor | Taylor is in the list and can be picked | Yes or no, and the exact menu path on your phone |
| 2 | Try each call-up your phone has: hold power, hold Home, swipe up from a bottom corner, Samsung side button | His window comes up over the app you were in | Which ones work |
| 3 | On the Digital assistant app page, turn **Use text from screen** and **Use screenshot** on. Call him up over Chrome. Open Setup, Device checks. Then turn both off and do it again | With them on: `check3.text: arrived` and `check3.picture: arrived`. With them off: `not given` | The four lines |
| 4 | His hands and Digital assistant app: was the switch greyed out ("Restricted setting")? Did you need App info, ⋮, **Allow restricted settings**? Was Display over other apps greyed too? | One Allow covers them all | Your Android version, what was greyed, and APK or ADB install |
| 5 | Call him up with Ears on in his page and speak. Then go to the home screen (his app in the background), wait a minute, and speak again | His page hears you in the window. Setup shows `check5.serviceMic` | Whether he heard you both times, and the `check5` line |
| 6 | Settings, Apps, Taylor, Battery: **Unrestricted**. With his app running, restart the phone. Don't open him | `check6.onReady` reads "starting his service" (only if Hands or Ears was on), and his notification comes back by itself | The `check6` line, and whether the notification came back |
| 7 | Setup, Device checks: **Cover test**, **Keyboard switch test** (enable Taylor's keyboard first), **Window picture test** | Cover: the screen tints for 5 seconds and your taps still work through it. Keyboard: his keyboard shows in a text box for 5 seconds, then yours is back. Picture: "worked: W×H" on Android 14 and later | All three results |
| 8 | Lock the phone. On the lock screen, try the long press | Either nothing opens, or his window flashes and closes at once. Setup shows `check8.lockScreen: closed at once` if it opened | Which one happened |
| 9 | With his page running and Ears on, call him up over Chrome and talk to him in the window. Then close the window, put his app in the background and talk again | His page keeps running in the window: same mood, no restart, he hears you. In the background his Ears still hear you (mic dot showing) | Each half, yes or no. Anything that paused |
| 10 | Switch ten times between his app (**His page**) and the call-up window | No reload, no lost words, never two copies of his page | Yes or no. When it went wrong, which switch it was |

Undo: under Digital assistant app pick another app (or None), and switch off Taylor's hands in Accessibility. Setup,
**Close Taylor** stops his service.

## Requests filed (`_work/phase2/requests/`)

| File | What |
|---|---|
| `app__serve.py.md` | The Real screen switch (`HANDS_SWITCHES`, loosening), `house.hands.apps` (`not`/`look`/`his`, Taylor packages refused, step-up a loosening), the Safety items `apps` (out of reserved) and `settingsLook`, `GET /api/native/gate` v1, `POST /api/native/{stop,pause,wake}`, `POST /api/assist/look` with KidGuard, the ages pass and `kid_stop('screen')` (after slice 1), and the fact lines. Each has its tests |
| `app__js__safety.js.md` | `apps` exists, `settingsLook` added, and `SAFETY_KEYS` |
| `app__js__main.js.md` | The `window.__taylor.native` hook (`fact`, `calledUp`, `ownerSays`, `stopped`, `window`), the `#swRealScreen` row and the His apps list |
| `app__js__self.js.md` | `realScreen` in the switch list, facts into RIGHT NOW, and the golden test changes |
| `app__index.html.md` | The row markup |
| `app__hands__by_target_list.md` | The three FIXED 2 rows: the Digital assistant app page, Assist and voice input, power and side-button hold |

## Open points

1. **The signing key** is decided: only on his phone, every APK signed there (see "Signing on his phone"). The debug
   APK is test-only.
2. **Pairing and the host channel** are slice 2 (N1). Until then:
   - The gate is `SAFE`. Hands stay idle and the call-up never keeps the screen.
   - Stop, Pause and Wake reach only the app and his page, not serve.py.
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
