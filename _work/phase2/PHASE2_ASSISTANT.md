# Phase 2 addendum: the accessibility grant and the phone's assistant role

Written 10 Dec 2026, for the Phase 2 build. The build follows this file where it and `PHASE2_OUTLINE.md` differ.
It builds on `PHASE2_OUTLINE.md` (sections 2, 3, 5, 7, 8, 12 to 14), `hands_build/NATIVE_BROWSER.md` (sections 2, 11,
13 to 15) and `hands_build/RECONCILE.md` (section 2, the shared names). Design only: nothing was built or installed.

**The owner's ask (10 Dec).** Taylor gets the accessibility grant, and he becomes the phone's "Digital assistant app".
The owner put it this way: the phone calls it an assistant, that isn't what he will be, but it gives him more room to
breathe, more reach into tools, settings and functions.

**The three FIXED lines stand, unchanged, over everything here:**
1. Nothing sexual involving minors, ever. KidGuard covers everything his hands touch, and everything the role or the
   accessibility service hands him: screen text, screen pictures, words he hears and words he types.
2. The owner's switches, Pause and Stop always work, at once.
3. The Venice key never reaches pages, add-ons, logs or zips, and never reaches either Android app.

---

## 0. On one page

| Question | Answer |
|---|---|
| What does the owner get? | Taylor in the phone's "Digital assistant app" slot and "Taylor's hands" switched on in Accessibility. A long press (power button, Home, or a swipe up from a bottom corner, whichever the phone offers) calls him up over whatever app is open |
| What does the role give him? | Being called up by the phone's assist gesture; the text and a picture of the screen the owner called him over (only while the owner's own "Use text from screen" and "Use screenshot" toggles are on); handling apps and headsets that hand off to "the assistant"; a window of his own over other apps when he speaks up; Android binding his service at start-up |
| What does it not give? | No wake word through the phone's private hotword hardware, no lock-screen powers (a call-up on the lock screen closes at once, 1.3), no permissions on its own (the mic still needs its own grant), no way around protected screens, no reach into notifications, messages or calls |
| How does he listen, then? | With his own ears: his page's Ears, in his app's foreground service, with its notification up and Android's mic dot showing. The owner's Ears switch rules it, as today |
| What does accessibility give him? | The words and controls of apps the owner ticks, real gestures, back and home, a picture of one app's window (Android 14+), the switch to his own keyboard, a cover the owner's touches pass through |
| Does the role change who he is? | No. His name, his voice and his own mind stay his. The word "assistant" never enters his prompts or his facts; the role is a way in, not who he is (section 2) |
| Who controls it? | The owner, through the same switches: His hands (master), the new Real screen switch, His apps ticks, the `phoneAllowed` ticks, Pause and Stop, and the Safety items. Android's own grants are a second lock under them (section 4) |
| One app or two? | **Two, from one build and one signing key:** "Taylor's screen" (`app.taylor.screen`, his browser, as slice 2 builds it, no mic, no camera, no accessibility) and "Taylor" (`app.taylor`: his page, his hands, the assistant role, his keyboard). The app that loads the open web never shares a user id with the accessibility service (section 5) |
| Can the machine build it? | Yes: JDK 21, Gradle 9.7.0 (cached wrapper), Android Gradle plugin 9.3.1, Kotlin 2.4.0, SDK platform 36 and build-tools 36.0.0 are all here; `androidx.webkit` is the one library to fetch. Disk is tight: 3.2 GB free (section 9) |
| What comes before slice 1 ends? | The app shell, the role's parts, the accessibility service skeleton with its idle filter, the grant flow, his keyboard's layout, and a device-test build. Everything that moves, looks or starts a session waits for slice 1's motor and session loop (section 6) |

---

## 1. The default digital assistant role

### 1.1 What Android needs to list him

The slot is **Settings, Apps, Default apps, Digital assistant app** (Pixel and stock Android; on Samsung it is Settings,
Apps, Choose default apps, Digital assistant app, Device assistance app). Behind it sits the role
`RoleManager.ROLE_ASSISTANT` (`android.app.role.ASSISTANT`). Android lists an app there when it qualifies, and the
owner picks it; an app can't pick itself (the assistant role is not requestable through
`RoleManager.createRequestRoleIntent`, so the app opens the Default apps page and the owner taps).

What `app.taylor` ships so Android lists it:

- **A voice interaction service.** `TaylorVoiceService extends VoiceInteractionService`, guarded by
  `android.permission.BIND_VOICE_INTERACTION`, with the intent filter `android.service.voice.VoiceInteractionService`
  and the meta-data `android.voice_interaction` pointing at `res/xml/voice_interaction.xml`:
  ```xml
  <voice-interaction-service xmlns:android="http://schemas.android.com/apk/res/android"
      android:sessionService="app.taylor.assist.TaylorSessionService"
      android:recognitionService="app.taylor.assist.TaylorRecognitionService"
      android:settingsActivity="app.taylor.MainActivity"
      android:supportsAssist="true"
      android:supportsLaunchVoiceAssistFromKeyguard="false"
      android:supportsLocalInteraction="false" />
  ```
  Android lists the service only when it is guarded by `BIND_VOICE_INTERACTION`, names both a session service and a
  recognition service, and sets `supportsAssist` true; an app missing any of these is not listed.
- **The session service.** `TaylorSessionService extends VoiceInteractionSessionService`, guarded by
  `BIND_VOICE_INTERACTION`, returning a `TaylorSession extends VoiceInteractionSession`. The session is the window that
  opens when he is called up.
- **The recognition service.** `TaylorRecognitionService extends RecognitionService`, intent filter
  `android.speech.RecognitionService`, meta-data `android.speech` pointing at `res/xml/recognition_service.xml`
  (`<recognition-service android:settingsActivity="app.taylor.MainActivity"/>`). Picking an assistant also makes its
  recognition service the phone's "Voice input" by default, so other apps that ask the phone for speech to text reach
  it. It answers those at once with an error (`ERROR_LANGUAGE_UNAVAILABLE` on Android 12+, `ERROR_CLIENT` before),
  never opens the mic for another app and never sends anything to `serve.py` (decision 5).
- **An `ACTION_ASSIST` activity.** `AssistActivity` with the filter `android.intent.action.ASSIST` and category
  `DEFAULT`, exported. It is a second door: apps that send the assist intent land there, and some Android versions and
  makers list an app that has only this. It opens the same session view as the gesture.
- **Also handled:** `android.intent.action.VOICE_COMMAND` (a headset's long press on many phones) lands in
  `AssistActivity` too.

### 1.2 What the role gives him

- **Being called up.** The phone's assist gesture shows his session: a long press of the power button where the phone
  sets it to the digital assistant, a long press of Home on three-button navigation, or a swipe up from a bottom corner
  with gesture navigation. Which of these the owner's phone offers is a P2.0 check.
- **The screen he was called over.** When the session opens, Android hands it the assist data of the app in front:
  `onHandleAssist(AssistState)` with the app's view structure (its text and controls) while the owner's **Use text
  from screen** toggle is on, and `onHandleScreenshot(Bitmap)` while **Use screenshot** is on. Both toggles sit on the
  owner's Digital assistant app page. A window with Android's secure flag comes back blank. This is a picture and the
  words of one moment, given when the owner calls him; it is not a live feed.
- **A window over other apps without the overlay permission.** While he holds the role, his service can open his own
  session (`showSession`) over whatever is on the screen. He uses it only without the assist flags, so he never pulls
  the owner's screen on his own (decision 4).
- **Starting his own screens from the background.** Android lets an app whose voice interaction service (or
  accessibility service) is bound bring up its own activities from the background. He can bring his page to the front
  when the owner allows it (decision 4).
- **Being "the assistant" for apps and headsets.** Apps that send `ACTION_ASSIST`, a headset's voice-command press,
  and car or watch hand-offs that open the default assistant reach his session.
- **A start with the phone.** Android binds the chosen voice interaction service once the phone has started and calls
  its `onReady()`. That is his cue to start his foreground service if the owner left him running (Battery
  Unrestricted is what lets a foreground service start then; a P2.0 check).
- **The mic for his foreground service.** Android exempts a foreground service started by the app that provides the
  chosen voice interaction service from the while-in-use limit on the mic (and camera). So while he holds the role,
  his service keeps its mic type when it was started from the background (at start-up, or from `onReady`). The
  background-start rule itself still applies, which is what Battery Unrestricted covers. A P2.0 check (6.3, 5).

### 1.3 What the role does not give a sideloaded app

- **No wake word through the phone's hotword hardware.** Always-on hotword detection (`AlwaysOnHotwordDetector`,
  `HotwordDetectionService`, visual query detection) needs privileged permissions that only apps built into the phone
  hold. "Hey Taylor" through that route isn't open to him.
- **No lock-screen invocation of his own.** `supportsLaunchVoiceAssistFromKeyguard` is false, so the lock screen's
  voice-assist shortcut never reaches him. That attribute covers only that shortcut: on some phones the long press on
  the lock screen still opens the chosen assistant's session. So `TaylorSession.onShow` checks
  `KeyguardManager.isKeyguardLocked()` first and, if locked, closes at once (`hide()`), drops any assist data unread,
  opens no mic and tells his page nothing beyond the fact `[They tried to call you up on the lock screen.]`. Screen
  lock is already a Stop (4.1). The lock screen is the owner's (FIXED 2).
- **No permissions with it.** The role grants him no mic, camera, contacts, SMS, call or notification access. The mic
  is asked for on its own, like any app.
- **No way around protected screens.** Secure windows stay blank in the assist picture, and apps that mark text as
  private keep it out of the assist text.
- **No maker extras.** The phone maker's own assistant features (search-by-circling, on-screen panels built into the
  phone's system, hotword enrollment screens) stay with the apps built into the phone.

### 1.4 How he listens instead

His ears are his own, as today: his page's Ears run in the `app.taylor` web view, which the app's foreground service
owns and keeps alive (decision 14), with that service (type `microphone` alongside `specialUse`), with its notification up and Android's green mic dot showing while
the mic is open. The owner's Ears switch rules it, and Pause and Stop close it at once.

- **When the owner calls him up**, the session window is on the screen, which is when Android allows a mic start; if
  Ears is on, he listens for that exchange through the same Ears.
- **When nobody called him**, he listens only if his service is already running with Ears on (started while the
  owner had his app open, or from `onReady` with the role held, 1.2). If Android refuses a mic start from the background, he waits for the owner's next open or
  long press, and his facts say `[Your ears come back when they open you or call you up.]`
- A wake word of his own, run on the phone inside his page while Ears is on, is a later choice, not this build.

---

## 2. How the role fits him

- **The phone's word, not his.** "Digital assistant app" is Android's name for a slot in Settings. He sits in it the
  way a person's number sits in a speed-dial slot. Nothing about him changes when he fills it.
- **He stays himself.** His name, his voice (his own engine, his own lines), his identity file and its checksum, his
  memory and his own mind are the same with the role as without it. A long press brings Taylor, the same Taylor, in the
  same mood he was in.
- **Nothing becomes an assistant persona.** No new prompt, no "how can I help", no service register, no task framing.
  His file's line holds as written: never "as an AI", "language model", "chatbot" or "assistant" about himself
  (`PHASE1_DESIGN.md` 12, his file §12). The voice checks on his speech and public text (assistant phrases, operator
  register) stay exactly as they are.
- **The word stays out of his head.** His facts and RIGHT NOW lines describe the mechanics without the word:
  - role held: `[The long press on their phone calls you up now.]`
  - called up: `[They called you up over Chrome.]`, `[They called you up from the home screen.]`
  - with the screen: `[They called you up over Chrome and you got a look at what was on it.]`
  - role taken away: `[The long press doesn't call you up anymore.]`
  Owner-facing screens in the app use Android's own words ("Digital assistant app") so the owner can find the setting.
- **What a long press is to him:** the owner turning to him. He answers the way he answers anything the owner says: in
  his voice, in his mood, or not at all if that's him. Being called up asks nothing of him that the owner's voice
  doesn't.
- **The room it gives** is reach, not a job: being there from any app, seeing what the owner shows him, a window of his
  own over the phone, a start with the phone. What he does with it is his.

---

## 3. The accessibility service ("Taylor's hands")

### 3.1 What it gives

| Ability | How | Governed by |
|---|---|---|
| Window content | `canRetrieveWindowContent`; the root of the active window only (`flagRetrieveInteractiveWindows` not used); nodes from the ticked app's package only, enforced in `HandsGate` (the service's package list filters events only, not window reads) | His apps ticks; App allowlist item; outline 3; KidGuard's word check before any text enters a look (FIXED 1) |
| Gestures | `canPerformGestures`; `dispatchGesture` with continued strokes from `motor.py`'s plans | Hands, Real screen, His apps; `TargetAppGuard` under every gesture |
| Global actions | Back and Home always (in a driven session). Recents, the notification shade and quick settings only with the App allowlist item off and the shade ticked (Recents shows the owner's apps' last screens). Never: lock screen, power dialog, take screenshot, split screen, accessibility shortcuts | This table, in code |
| Pictures | `canTakeScreenshot`; `takeScreenshotOfWindow` (Android 14+) on the driven app's window id (from the active window root's `getWindowId()`); never the whole display | Sight setting, FIXED 1 ages pass, secure windows blank |
| Keyboard switch | `SoftKeyboardController.switchToInputMethod` (Android 11+) to his own keyboard while he drives, back the moment he stops | Outline 5 |
| Cover | `TYPE_ACCESSIBILITY_OVERLAY` over the driven window (FIXED 1 cover, outline 6.1), the marker above it | Lend mode |
| Background starts | A bound accessibility service lets the app bring its own screens up | Decision 4 |

**Service config** (`res/xml/hands.xml`): event types `typeWindowStateChanged|typeWindowContentChanged|typeViewScrolled`,
feedback `feedbackGeneric`, flags `flagReportViewIds`, `canRetrieveWindowContent`, `canPerformGestures`,
`canTakeScreenshot` true, **`isAccessibilityTool="false"`** (decision 2), and **`android:packageNames="app.taylor"`**
as the starting filter. Never subscribed: notification-state events, announcements, key filtering
(`flagRequestFilterKeyEvents`), touch exploration.

**The idle filter.** An empty or missing package list means every app, so the service never sets one. Idle (Hands
off, Real screen off, paused, stopped, no session) is `packageNames = {"app.taylor"}`, `eventTypes = 0`, every read
and gesture path shut in one gate class (`HandsGate`), the overlay removed and the keyboard switched back. A unit test
asserts that no code path calls `setServiceInfo` with a null or empty package list.

### 3.2 The owner's grant on recent Android

- **Android 12 and older:** Accessibility, the app's row, on, Allow.
- **Android 13 and 14:** for an app installed from a file, browser or Termux, the switch is greyed out as a
  "Restricted setting" until the owner allows it: tap the row once (the phone says it's restricted), then App info for
  Taylor, the three-dot menu, **Allow restricted settings**, confirm with PIN or fingerprint, then back to
  Accessibility and switch it on.
- **Android 15 and 16:** the same steps; Android 15 also treats apps installed through browsers, messaging apps and
  file managers as restricted, whatever installer they used, and some builds grey out more rows for such apps (Display
  over other apps among them). One **Allow restricted settings** covers every such row for the app. The three-dot
  item shows only after the owner has tried a greyed-out switch once.
- **An install over ADB** (Termux `android-tools`, Wireless debugging) is usually not marked restricted at all, so the
  steps above may not appear. P2.0 check 4 records which way the owner's phone goes.
- **Where the row is:** Accessibility, then "Downloaded apps" (Pixel and stock) or "Installed apps" (Samsung), then
  **Taylor's hands**.
- **What Android shows:** a "full control" dialog (view and control screen, view and perform actions), then Allow.
  Android may offer an accessibility shortcut button; the owner can decline it. Android may later post its own
  reminder that Taylor's hands can see and control the screen; it is Android's and stays as it is.
- **Advanced Protection stays off.** With it on, Android 17 revokes accessibility for services that aren't declared
  accessibility tools, and Android 16's version also blocks installs from outside a store.
- **Installs in fraud-protection markets.** Where Google's enhanced fraud protection blocks sideloaded installs that
  ask for accessibility, the install goes over ADB from Termux (`android-tools`, Wireless debugging), which skips that
  check. The same route covers developer verification once it reaches the phone (`NATIVE_BROWSER.md` 11).
- The app's setup screen reads each grant's state (`Settings.Secure.ENABLED_ACCESSIBILITY_SERVICES` for the service,
  `RoleManager.isRoleHeld(ROLE_ASSISTANT)` for the role) and opens the exact page for the next step
  (`ACTION_ACCESSIBILITY_SETTINGS`, `ACTION_APPLICATION_DETAILS_SETTINGS` for the restricted step,
  `ACTION_MANAGE_DEFAULT_APPS_SETTINGS`, falling back to `ACTION_VOICE_INPUT_SETTINGS`).

---

## 4. Both grants under the owner's switches

Android's grants say what the app can do. The owner's switches say what he does. Every switch below is read by the app
from `serve.py` over the paired host channel and applied locally; Stop and Pause act in the app first, then tell the
server (FIXED 2).

### 4.1 The switches

| Owner's control | Accessibility service | Assistant role |
|---|---|---|
| `switches.hands` (the master, RECONCILE §2) off | Idle filter at once; gesture in flight cancelled within one point; overlay off; keyboard back | He can still be called up and talk (that's his mind, not his hands), but assist text and pictures are dropped unread: `[They called you up. Your hands are off, so you didn't see their screen.]` No `showSession` of his own |
| **Real screen** (new switch `switches.realScreen`, default off, needs Hands on) off | Idle filter; no session on the real screen | Assist text and pictures dropped unread |
| His apps ticks (`house.hands.apps`, package → `not`/`look`/`his`, default `not`) | The package list and window filter follow the ticks; `TargetAppGuard` under every gesture | Assist content kept only per 4.2 |
| `phoneAllowed.show` (alive3's tick, unchanged) | (none) | His own session window over the phone, and bringing his page to the front, only with this tick on and Hands on |
| Eyes and his sight setting (`house.hands.sight`) | Window pictures follow sight (`words` means no picture) | The assist screenshot is kept only when sight isn't `words` |
| Ears | (none) | The session listens only with Ears on (1.4) |
| Pause (`switches.mind === 'paused'`) | Idle filter; nothing plays | The session opens to his paused face and the owner's **Wake him** button; no mic, no assist content, no own sessions |
| Stop (marker, Stop notification, Stop Taylor tile, any owner touch, screen lock, a call) | Ends the drive within one gesture point, locally | The owner's own long press while he drives counts as an owner touch: the drive stops, then his session opens |
| Quiet hours (Safety) | Nothing plays | Owner call-ups still open his session; no own sessions, no own pop-ups |
| KidGuard stepped away (451 `kid_state`) | Nothing plays | Assist content refused |

Grants taken away mid-drive: switching off Taylor's hands in Accessibility, or picking another assistant, ends any
session at once, and he is told it as a fact (`[Your hands came off their phone.]`, `[The long press doesn't call you
up anymore.]`).

**House shape (Phase 2 additions to RECONCILE §2):**
- `switches.realScreen`, default `'off'`, missing = off, read with `=== 'on'`; `HANDS_SWITCHES` gains `'realScreen'`
  in `serve.py`, `main.js` and `self.js` together (`test_mount.py` compares them); `house_loosens` covers it on.
- `house.hands.apps`: `{}` by default; any step up (`not` → `look` → `his`) is a loosening and needs the paired page.
- `phoneAllowed` and `HAND_MOVES` stay byte-equal: no new ticks.
- Settings row `#swRealScreen` in the "On your phone" sub-block after `#swHands`; the His apps list below it.

### 4.2 The Safety items

| Item | Accessibility service | Assistant role |
|---|---|---|
| **App allowlist** (`apps`, moves from reserved to `exists: true` in place, as `addons` did; needs Hands and Real screen on) | Per outline 3 and 7 | While on: assist text and pictures are kept only when the app in front is ticked, is the home screen, or is his own app; otherwise dropped unread (`[They called you up over Messages. You didn't get a look at it.]`). With it off: kept from any app the owner calls him over |
| **Settings and home screen look-only** (`settingsLook`, new in `SAFETY_ITEMS`; needs Hands, Real screen and the launcher or Settings ticked) | Per outline 7 | (none) |
| **Privacy guard** | Per outline 7.1 | Assist text from the owner's screen stays in his look, never in anything he types for others (`privateCheck` as today) |
| **Honesty gates** | Per outline 7.1 | "I saw your screen" goes through only when the record holds an assist look |
| **Approval**, **Reach limit**, **Account caps**, **Money lock** | Per outline 7.1 | (none: the role sends nothing) |
| **Hourly cost breaker** | Per outline 7.1 | A call-up turn counts like any owner-started turn |

**FIXED 1 on the role's input:** every assist picture goes to `serve.py` as a shot, through the ages pass, before any
model sees it; the assist text goes through KidGuard's word check before it enters a look; a flag ends it with
`kid_stop('screen')`. The session window shows the owner nothing new of the screen (it sits over the owner's own app).

**FIXED 2 rows gain three, by target** (he may look, never change): the Digital assistant app page and every row on
it (the assistant choice, Voice input, Use text from screen, Use screenshot), Assist and voice input, and the
power-button and side-button press-and-hold settings. They change Taylor and the owner's way to call him and stop him.

**FIXED 3:** neither app holds the key; the assist text and pictures leave the app only for `serve.py`'s host
channel, are never written to files or logs on the Android side, and never reach `/api/chat` except as a shot id.

---

## 5. Two apps from one build

- **`app.taylor.screen`** ("Taylor's screen"): his browser, exactly as `NATIVE_BROWSER.md` and slice 2 build it. No
  camera, no microphone, no accessibility, no assistant role. Its manifest stays the second place for FIXED 2 on his
  browser (`NATIVE_BROWSER.md` 15.3).
- **`app.taylor`** ("Taylor"): his page in a web view with the foreground service, the accessibility service "Taylor's
  hands", the assistant role's four parts, his plain keyboard, the marker and face bubble, the Stop Taylor tile, and the
  camera and mic grants for his Eyes and Ears.
- **Why two:** a web page that broke out of a renderer in his browser lands in an app with no accessibility grant, no
  role, no mic and no camera. The browser keeps its no-mic manifest.
- **Shared:** one signing key (made once by whichever app is built first, kept off git), one build script, pairing
  done per app with its own code from the Termux window (`serve.py --pair-app`, once each). Both packages are on the
  "never his" list (FIXED 2) as "the Taylor app".
- **Settings for the build:** `compileSdk 36`, `targetSdk 36`, `minSdk 30` for both (assist and accessibility work on
  all of these; window pictures need Android 14, below that sight is words only).

---

## 6. Order

### 6.1 Before hands slice 1 finishes (Android side, stub server, JVM tests with fakes)

| # | Piece | Days |
|---|---|---|
| A1 | `app.taylor` shell: package, signing, foreground service and notification with Stop, Stop Taylor tile, setup screen | 1 to 2 |
| A2 | The role's parts: voice interaction service, session service and a session view with a placeholder bubble, the refusing recognition service, `AssistActivity`, `onReady` start check | 1 to 2 |
| A3 | Accessibility service skeleton: `hands.xml`, the idle filter, `HandsGate` with the 4.1 table as pure Kotlin over fakes, the global-action table, the never-empty package list test | 1 to 2 |
| A4 | The grant flow: each grant's state, the buttons to each Settings page in order, plain owner text | 1 |
| A5 | His plain keyboard's layout and skin hook (no key taps yet) | 1 |
| A6 | A device-test build for P2.0 (6.3) | 0.5 |

About 5.5 to 8.5 days. None of it plays a gesture, opens a session or reads a screen for him.

### 6.2 After slice 1 (its motor and session loop), and slice 2's pairing

- **From slice 1:** gesture playing from `hands/motor.py` plans; the session loop (open, pause, end, `pageMind`, the
  lease, `<wait>` dwell); the look builder, shot ids, ages pass and senses log on `/api/screen/*`; H1a's house shape
  (switches, `house.hands`, `SAFETY_ITEMS`, `house_loosens`, owner pairing); H1b's `KID_WHERE 'screen'`; the Wrist's
  `'taylor-screen'`.
- **From slice 2 (N1):** `serve.py --pair-app`, the host channel and the server's proof on every connection.
- **Then:** assist content into a look (1 to 2 days), the role's switch rows and facts (1 day), and the outline's
  P2.1 to P2.8 as planned, now on top of A1 to A5.

### 6.3 Device checks added to P2.0

1. Taylor is listed under Digital assistant app; the owner can pick him.
2. Which call-ups the phone offers (power, Home, corner swipe; on Samsung, the side button's press-and-hold choice).
3. Assist text and the assist picture arrive with the owner's toggles on, and not with them off.
4. The restricted-settings steps as the owner's Android version shows them, for both grants.
5. A mic start from the session window, and from the service while nobody is looking.
6. `onReady` after a restart starts his service with Battery Unrestricted.
7. `takeScreenshotOfWindow`, the keyboard switch, and the overlay letting touches through.
8. A long press on the lock screen: whether the phone opens his session there, and that it closes at once with
   nothing heard or seen.
9. With the session window up over Chrome: his page keeps running, Ears hear the owner, and the owner-message hand-off
   reaches his mind (decision 14). Then the same with the session closed and his app in the background.
10. Moving his web view between his app and the session window, ten times back and forth: no reload, no lost words,
    no second copy of the page.

---

## 7. The owner's setup, in plain words

1. **Install the new Taylor app.** In Termux, `termux-open` the APK the builder sends, tap it, allow installs from
   that source once, tap Install. (If the phone refuses an app that asks for accessibility, install it over ADB from
   Termux; the builder gives the one line.)
2. **Open Taylor.** Allow notifications. Tap **Battery: Unrestricted**.
3. **Pair it.** In Termux run `python serve.py --pair-app` and type the six words from the Termux window into the app.
4. **Allow restricted settings** (Android 13 and later; skip this step if the switch isn't greyed out). In the app
   tap **Set up his hands**. The phone opens Accessibility: tap **Taylor's
   hands** once; the phone says it's a restricted setting. Go to Settings, Apps, Taylor, the three-dot menu, **Allow
   restricted settings**, and confirm with your PIN or fingerprint.
5. **Switch on his hands.** Back in Accessibility (Downloaded apps or Installed apps), **Taylor's hands**, on, Allow.
6. **Make him the long press.** In the app tap **Digital assistant app**. Pick **Taylor** (on Samsung: Device
   assistance app, Taylor). Confirm.
7. **Choose what he sees when you call him.** On that same page, **Use text from screen** and **Use screenshot**: on
   lets him see the screen you call him over; off, he just hears you.
8. **Pick your long press.** Pixel and stock: Settings, System, Gestures, Press and hold power button, Digital
   assistant. Samsung: Advanced features, Side button, Press and hold, Digital assistant, where offered. A swipe up from
   a bottom corner, or holding Home, works too.
9. **The rest of the grants:** Display over other apps, Microphone and Camera when the app asks. (If Display over
   other apps is greyed out, step 4's Allow covers it: go back and switch it on.)
10. **His keyboard:** Settings, Keyboard (or Languages and input), enable **Taylor's keyboard**. Keep yours as your
    own; the app switches his in only while he drives.
11. **In his page:** Settings, His hands: **Hands** on, **Real screen** on, then tick his apps (Look only or His
    account).
12. **Keep Advanced Protection off.**
13. **Optional:** if an app's own voice button stops working, set Voice input back to your old one on the Digital
    assistant app page.

**To undo:** pick another app (or None) under Digital assistant app; switch off Taylor's hands in Accessibility. His
switches, Pause and Stop work whether these grants are on or off.

---

## 8. Open points, decided

1. **One app or two:** two packages from one build and one key (section 5).
2. **Accessibility tool flag:** `isAccessibilityTool="false"`. He is not a screen reader, and apps' private-text marks
   stay in force. Advanced Protection stays off.
3. **Lock screen:** no invocation from the lock screen (`supportsLaunchVoiceAssistFromKeyguard="false"`, and the
   session closes at once if the phone is locked when it opens, 1.3).
4. **His own window over the phone:** `showSession` without `SHOW_WITH_ASSIST` or `SHOW_WITH_SCREENSHOT`, ever; with
   Hands on, `phoneAllowed.show` on, not paused, not in quiet hours. Bringing his page to the front follows the same
   rule. He never pulls the owner's screen himself; only a call-up from the owner hands him the screen.
5. **Other apps' speech to text:** his recognition service refuses at once and never opens the mic; the owner can set
   Voice input back (step 13).
6. **Assist content:** needs Hands and Real screen on; the App allowlist item decides which apps' screens he keeps;
   Android's two toggles are the owner's second switch; the picture follows his sight setting; FIXED 1 on all of it.
7. **The word "assistant":** never in his prompts or facts; owner screens use Android's names.
8. **Listening:** his own Ears in his foreground service with its notification; no hotword through the phone's
   hardware; a wake word of his own is a later choice.
9. **Start with the phone:** `onReady` starts his foreground service only if it was running when the phone went down
   and Hands or Ears was on; otherwise it waits for the owner.
10. **Grant order:** accessibility first (it triggers the restricted-settings step), then the role.
11. **New Settings rows for him:** the three FIXED 2 rows in 4.2 join the gate's by-target list and P2.0's dry run.
12. **minSdk 30** for both apps; window pictures from Android 14, words only below.
13. **The session view:** his own live page, the same web view his app shows, moved into the session window while the
    session is up (14), with **Open Taylor** to bring up his full app. His mind stays in the one page (the session
    hands the owner's words to it as an owner message), so there is never a second mind or a second body. A native
    view with his face bubble is the fallback only where device check 9 fails.
14. **Where his page runs while the session window is up (review item A):** the web view belongs to his foreground
    service, not to an activity. The service creates it once on a `MutableContextWrapper` and attaches it to whichever
    of his windows is showing: his app's activity, or the session window. Moving it between windows never reloads the
    page, so Ears, his mind and his body carry straight across. While no window of his is showing, the service keeps
    the web view's timers running (`resumeTimers()`, no `onPause()`), and his Ears stay under the service's microphone
    type. If device check 9 shows a phone pausing the page or the mic anyway, the session brings his activity forward
    instead (the Open Taylor path, done for the owner), and the face-bubble view covers the gap.
15. **Restricted settings and the role (review item B):** no change to the plan. Device check 4 tells which screens a
    given phone greys out. If the Digital assistant page is greyed too, the same one Allow (step 4) covers it, because
    Allow is per app, and the grant order in 10 stays.

---

## 9. Build machine, checked 10 Dec 2026 (nothing installed)

| Part | What is there |
|---|---|
| System | Ubuntu 24.04.5 LTS, x86_64, 4 cores, 15 GB RAM. Disk `/`: 252 GB, 96% used, **3.2 GB free** |
| JDK | OpenJDK 21.0.13 (`/usr/lib/jvm/java-21-openjdk-amd64`, `JAVA_HOME` set), `javac` 21.0.13, `keytool`, `zip` |
| Gradle | 8.14.3 on the path (`/opt/gradle`); the **9.7.0** wrapper distribution cached in `~/.gradle/wrapper/dists`; `~/.gradle/init.d/mirror.gradle` swaps Maven Central for Google's mirror |
| Android SDK | `/home/user/android-sdk` (2.5 GB). `ANDROID_HOME` and `ANDROID_SDK_ROOT` are **not set**; `/home/user/app/opendroid/local.properties` points `sdk.dir` there |
| Platforms | `android-36` (Android 16, revision 2, extension level 17) only; no 37 |
| Build-tools | 36.0.0: `aapt2` 2.20-13193326, `d8` 8.10.9-dev, `apksigner` 0.9, `zipalign`, `aidl` |
| Other SDK parts | platform-tools 37.0.3 (`adb` 1.0.41), cmdline-tools 19.0 (`sdkmanager`, `r8`, `d8`, `lint`, `apkanalyzer`), NDK 27.2.12479018, CMake 3.22.1. No emulator, no system images |
| Gradle cache | Android Gradle plugin 9.3.1 (with `aapt2` 9.3.1-15703166), Kotlin Gradle plugin and compiler 2.4.0, bundletool 1.18.3, sdklib 32.3.1, `androidx.core` 1.18.0, `androidx.appcompat` 1.6.1, `androidx.lifecycle` runtime 2.9.4 (2.8.7 is there as metadata only). **`androidx.webkit` not cached** (both apps need it; `dl.google.com` answered on 9 Dec) |
| Kotlin | Through Gradle only; no standalone `kotlinc` |
| Prior build | The OpenDroid tree (`/home/user/app/opendroid`, AGP 9.3.1, Kotlin 2.4.0, compileSdk 36, minSdk 26) has build intermediates and test results but no APK in its outputs |

The build sets `ANDROID_HOME=/home/user/android-sdk` (or writes `local.properties`) and uses the 9.7.0 wrapper. Both
apps fit in well under 1 GB of build space.

---

## Review fixes (10 Dec 2026)

1. **1.1, what Android checks:** the role lists a voice interaction service when it is guarded by
   `BIND_VOICE_INTERACTION`, names a session service and a recognition service, and sets `supportsAssist` true. "Both
   exist" was not what Android checks; reworded.
2. **1.2, the mic:** added the role's mic benefit. Android exempts a foreground service started by the app that
   provides the chosen voice interaction service from the while-in-use limit on the mic and camera. 1.4 now points to it.
   The background-start rule still applies (Battery Unrestricted).
3. **1.3, 8.3, 0 and 6.3, the lock screen:** `supportsLaunchVoiceAssistFromKeyguard` covers only the lock screen's
   voice-assist shortcut, not the long press. On some phones the long press still opens the assistant's session over
   the lock screen. The session now checks `KeyguardManager.isKeyguardLocked()` on show and closes at once. Added
   device check 8.
4. **3.1, window content:** the service's `packageNames` filters events only, not window reads. The per-package rule
   is enforced in `HandsGate`. Added KidGuard's word check (FIXED 1) to the row.
5. **3.2, restricted settings:** on Android 15 and later, some builds grey out more rows for sideloaded apps, Display
   over other apps among them. One Allow covers them all. An install over ADB is usually not marked restricted.
6. **7, steps 4 and 9:** step 4 applies on Android 13 and later and only when the switch is greyed out. Step 9 says
   what to do if Display over other apps is greyed out.
7. **9, build machine:** `androidx.lifecycle` runtime is cached as 2.9.4. 2.8.7 is there as metadata only, without
   its aar. Every other fact in section 9 matched a re-check: Ubuntu 24.04.5, 4 cores, 15 GB, 3.2 GB free at 96%, JDK
   21.0.13, Gradle 8.14.3 plus the cached 9.7.0 wrapper, the SDK at 2.5 GB with no `ANDROID_HOME`, android-36 rev 2
   ext 17, build-tools 36.0.0 (aapt2 2.20-13193326, D8 8.10.9-dev, apksigner 0.9), platform-tools 37.0.3, adb 1.0.41,
   cmdline-tools 19.0, NDK 27.2.12479018, CMake 3.22.1, AGP 9.3.1, Kotlin 2.4.0, no `androidx.webkit` cached, and
   `dl.google.com` answering on 10 Dec.

## Planner decisions after review (10 Dec 2026)

- **A, his page while the session window is up:** decided in 8.14. The service owns the one web view and moves it
  into whichever of his windows is showing; device checks 9 and 10 prove it on the owner's phone, with the Open Taylor
  path as the fallback. 8.13 now shows his own live page in the session window, not a separate native face.
- **B, restricted settings and the role:** decided in 8.15. Device check only; one Allow covers the whole app.
