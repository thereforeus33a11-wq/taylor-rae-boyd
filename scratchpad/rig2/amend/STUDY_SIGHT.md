# Study: live sight with the app closed, and human vision on one phone camera

For the LIVE_SIGHT_SPEC amendment (§20), after the owner's answers of 10 Dec (DECISIONS ET, EU):
- he flips cameras himself;
- he looks closer whenever he decides to, or when he is focusing on something;
- he decides which camera he is on;
- he sees with the app closed too;
- the owner asked for human vision, if plausible.

Each finding is marked:
- **[Confirmed]**: a source says so (linked);
- **[Likely]**: follows from sources or code, but no source says it outright;
- **[Phone]**: only the owner's phone can settle it. The check is given.

Read for this study:
- `rig2/LIVE_SIGHT_SPEC.md` (all of it, §16 and §19 included);
- Phase 2 (`trb_p2`): `AndroidManifest.xml`, `service/TaylorService.kt`, `page/PageHost.kt`, `_work/phase2/BUILD.md` and `PHASE2_ASSISTANT.md` (the parts on the camera, the lock screen and the assistant role);
- the closed-app camera code in `hands_build/work/app/alive/senses.py`;
- the Termux:API source (`CameraPhotoAPI.java`, its manifest and `gradle.properties`, master branch, read 10 Dec).

Three hosts were blocked in this session: source.android.com, developers.google.com and cse.buffalo.edu. Where a fact lives there, it is taken from search results and marked as such.

---

## Part A. Seeing with the app closed

### A1. What the Phase 2 app declares today

From `trb_p2/android/app/src/main/AndroidManifest.xml` and `TaylorService.kt`:

| Item | Today | Note |
|---|---|---|
| `minSdk` / `targetSdk` | 30 / 36 | Android 11 to 16. Android 10 is not supported by `app.taylor` at all, so its rules don't matter here. |
| `CAMERA` permission | declared, asked for in setup (`Grant.CAMERA`) | |
| `FOREGROUND_SERVICE_CAMERA` | **not declared** | Needed for a camera-type service when targeting Android 14+ ([service types](https://developer.android.com/develop/background-work/services/fgs/service-types)). |
| `TaylorService` type | `specialUse\|microphone` | No `camera` type. BUILD.md item 5 says so: "his Eyes work only while one of his windows shows. A `camera` type can be added if the owner wants Eyes in the background." The owner now does. |
| `FgsType.types()` | specialUse plus mic when `RECORD_AUDIO` is granted; a `SecurityException` falls back to no mic and tells him `EARS_LATER` | The camera needs the same pattern. |
| Screen off | `ACTION_SCREEN_OFF` calls `Taylor.stop("lock")` ("Screen lock is a Stop (4.1)") | **This stops everything at lock, sight included.** With it, screen-off sight can't happen. See A1.1. |
| WebView camera grant | `onPermissionRequest` grants `VIDEO_CAPTURE` only to his own page on 127.0.0.1:8765 | Fine for the open app. Whether it keeps delivering frames with no window is A2.5. |
| Battery | `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` declared | Battery Unrestricted is a Phase 2 setup step already (P2.0 check). |
| Assistant role | `TaylorVoiceService` (`VoiceInteractionService`), `onReady()` may start `TaylorService` | This is the key exemption for starting the camera from the background (A2.2). |

**What it would need:**
1. `<uses-permission android:name="android.permission.FOREGROUND_SERVICE_CAMERA"/>`.
2. `android:foregroundServiceType="specialUse|microphone|camera"` on `TaylorService`.
3. `FgsType.types(mic, cam, sdk)`: add `FOREGROUND_SERVICE_TYPE_CAMERA` when `CAMERA` is granted.
   - Start the service with that type while his window shows, or under an exemption (A2.2).
   - On a `SecurityException`, start without the camera type and tell him a plain fact, like `EARS_LATER` (e.g. "[Your eyes come back when they open you up.]").
4. A camera-loss handler and a way back (A2.6).
5. The **Eyes off** action on the service notification, acting at once. This is the owner's switch, a fixed line.
6. A decision on the screen-lock Stop (A1.1).
7. Most likely a native camera path in the service (A2.5).

#### A1.1 The screen-lock Stop conflicts with the owner's answer

- Phase 2 made "screen off counts as a Stop" (PHASE2_ASSISTANT 4.1, BUILD.md A1). It was written for his hands (a drive on the real screen) and the assistant session on the lock screen.
- Owner Q4 ("live sight only while the app is open?") was answered "No". In ordinary use, "closed" includes the phone locked in a hand, on a table or in a pocket.
- The fixed lines say the owner's switches, Pause and Stop work at once and also stop his sight. Screen lock as a Stop is Phase 2's own rule, not one of the owner's switches.
- **For the lead:** narrow the lock Stop to what it was for: hands idle, the session closed, the lock screen kept the owner's. His sight and ears then keep running under the camera-type service, with the dot showing (A2.4). The Stop button, the tile, Pause and Eyes off still stop his sight at once.
- Until that is decided, closed-app sight means "app closed, screen on" only.

### A2. What Android 11 to 16 allows a camera foreground service

#### A2.1 The rules, by version

| Version | Rule | Status |
|---|---|---|
| Android 9+ (all apps) | "If your app is running in the background … your app cannot access the microphone or camera." A foreground service is the stated way out. | [Confirmed: Android 9 changes](https://developer.android.com/about/versions/pie/android-9.0-changes-all) |
| Android 11+ (target 30+) | A service that uses the camera must declare the `camera` type. A foreground service started while the app runs in the background cannot access the camera. | [Confirmed: Android 11 FGS changes](https://developer.android.com/about/versions/11/privacy/foreground-services) |
| Android 12+ (target 31+) | No foreground service may be started from the background except in listed cases. | [Confirmed: background start rules](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start) |
| Android 14+ (target 34+) | Every service declares its type, with the matching `FOREGROUND_SERVICE_<TYPE>` permission. Creating a camera-type service from the background now throws a `SecurityException` at once; before 14 it started, but had no camera. "You must call `startForegroundService()` … while your app has a visible activity, unless the service falls into one of the defined exemptions." | [Confirmed: same page](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start), [service types](https://developer.android.com/develop/background-work/services/fgs/service-types) |
| Android 14+ (camera) | "You cannot launch a `camera` foreground service from a `BOOT_COMPLETED` receiver" (the exemptions aside). | [Confirmed: service types, Camera](https://developer.android.com/develop/background-work/services/fgs/service-types) |
| Android 15+ (target 35+) | `BOOT_COMPLETED` receivers may not launch `camera` (or `dataSync`, `mediaPlayback`, `phoneCall`, `mediaProjection`, `microphone`) services; `ForegroundServiceStartNotAllowedException`. The `SYSTEM_ALERT_WINDOW` background-start exemption now also needs a **visible** overlay window. | [Confirmed: Android 15 behavior changes](https://developer.android.com/about/versions/15/behavior-changes-15) |
| Android 16 (target 36) | No change to camera while-in-use rules was found. Jobs started from a foreground service now follow that service's runtime rules. | [Searched: FGS changes](https://developer.android.com/develop/background-work/services/fgs/changes), [Android 16 changes](https://developer.android.com/about/versions/16/behavior-changes-16). Not found ≠ none; the phone check covers it. |

The camera type's own description: "Continue to access the camera from the background, such as video chat apps that allow for multitasking." ([service types](https://developer.android.com/develop/background-work/services/fgs/service-types)) **[Confirmed]**

#### A2.2 Starting and keeping it: case by case

| Case | Can his camera service run? | Why |
|---|---|---|
| Started while his app window shows, then the owner leaves the app | **Yes** | Created while visible, so it holds camera access as a foreground service and keeps it in the background. This is exactly what the type is for. **[Confirmed]** |
| Then the screen goes off | **Yes on stock Android**, if the service keeps running (A1.1, A2.7) | No documented rule closes the camera at screen off for a camera-type service. Screen-off recorder apps work this way: start while visible, then let the screen turn off ([developer write-up](https://dev.to/superfunicular/how-to-keep-the-camera-running-with-the-screen-off-on-android-396m), [second write-up](https://dev.to/superfunicular/how-an-android-phone-keeps-recording-video-with-the-screen-off-foreground-services-camera2-and-nfa); a vendor's posts, so anecdotal). **[Likely]**; **[Phone]**, because some makers kill or throttle it (A2.7). |
| Started from the background with no exemption | **No camera** (Android 14+: `SecurityException`; 11–13: starts without camera) | **[Confirmed]** |
| Started by the app that holds the **assistant role** (provides the `VoiceInteractionService`) | **Yes** | Listed exemption: "The service starts by an app which provides the `VoiceInteractionService`." ([while-in-use exemptions](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start#wiu-restrictions-exemptions)) **[Confirmed]**. The separate background-start rule still applies; "the user turns off battery optimizations for your app" is an exemption from that ([same page](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start)) **[Confirmed]**. Phase 2 already relies on this for the mic. |
| Started by the owner tapping his notification (an action such as "Let him see") | **Yes** | Listed exemption: "The service starts by interacting with a notification." **[Confirmed]** |
| Started from a home-screen widget tap | **Yes** | Listed exemption. **[Confirmed]** Phase 2 has no widget; it's an option. |
| His **accessibility service** (hands) is on | **Not an exemption** for camera access | Not on the while-in-use list, and no accessibility case was found in the AOSP exemption code ([search: e/OS mirror of AOSP diffs](https://gitlab.e.foundation/e/os/android_frameworks_base/-/commit/af766934d78894af3b94a1a7a5dd8a98b4b11cfd)). **[Likely no]** |
| Display over other apps (`SYSTEM_ALERT_WINDOW`) | Background-start exemption only, and on 15+ only with a visible overlay. **Not** a camera exemption. | **[Confirmed]** |
| His keyboard is the current input method | Background-start exemption only; not on the camera list. | **[Confirmed]** |
| After a reboot | **Not from `BOOT_COMPLETED`.** Through the assistant role: Android binds the chosen `VoiceInteractionService` after start-up and calls `onReady()`; starting `TaylorService` from there carries the assistant exemption, with Battery Unrestricted covering background start. | `onReady()` is not a `BOOT_COMPLETED` receiver, so the Android 15 rule shouldn't apply. **[Likely]**; **[Phone]** (Phase 2 check P2.0 / 6.3, now with the camera type). Without the role: no sight after reboot until the owner opens him or taps the notification. |
| He started it himself, in the background, without the role | **No** | Same as "no exemption". |

**[Confirmed]** `checkSelfPermission(CAMERA)` returns GRANTED even in the background, so it can't be used to predict the refusal. Catch the exception instead, as `TaylorService` does for the mic.

**[Confirmed]** Camera permission choices are "While using the app", "Only this time" and "Don't allow". "All the time" exists for location only ([Google help](https://support.google.com/android/answer/9431959)). The owner must pick **While using the app**: "Only this time" lapses soon after leaving the app.

#### A2.3 Type changes mid-run

- **[Confirmed]** The type is checked when the service is created or `startForeground()` is called. Calling `startForeground()` again from the background to **add** the camera type falls under the same while-in-use check.
- So: if he starts with eyes off and the owner turns eyes on while he is closed, the camera can be added only under an exemption (the role, a notification tap). Otherwise he is told his eyes come on when the app is next opened.
- **[Likely]** The simplest correct design starts the service with the camera type whenever `CAMERA` is granted and the start is allowed. The **eyes switch** then decides whether the camera is actually opened. A camera-type service that doesn't open the camera shows no dot (the dot follows camera use, A2.4).

#### A2.4 The privacy indicator

- **[Confirmed]** On Android 12+, "when an app accesses the microphone or camera, an icon appears in the status bar". The owner can tap it in Quick Settings to see which app uses it ([explaining access](https://developer.android.com/training/permissions/explaining-access)). Apps are told only where it may overlap them (`getPrivacyIndicatorBounds`). There is no app control to hide it. **It is always shown and never hidden.**
- **[Confirmed]** Android 12+ also has a device-wide **Camera access** toggle in Quick Settings. With it off, "your app receives a blank camera feed". So the sight code must treat an all-black, zero-variance feed as "camera access is off on the phone", tell him so, and never read it as darkness.
- **[Confirmed]** The foreground service notification is required and stays up while the service runs. With continuous closed-app sight, the green dot is on the whole time the camera is open. Termux snapshots show the dot for a second or two per shot; the Quick Settings entry then lists Termux:API as the recent user.

#### A2.5 The page's camera with no window: the WebView question

- The open-app design (`js/eyes.js`, L2) uses `getUserMedia` in his page and `requestVideoFrameCallback`.
- In Phase 2 the page lives in a WebView owned by the service. With no window showing, it is detached (`PageHost.detach`). Its timers keep running (`resumeTimers`), but nothing is drawn.
- **[Confirmed for Chrome on Android]** When a page isn't visible, Chrome stopped sending captured frames and later releases the camera on pause and reopens it on resume ([Chromium review 615043006](https://codereview.chromium.org/615043006)). Firefox and iOS do similar things ([Mozilla 1564451](https://bugzilla.mozilla.org/show_bug.cgi?id=1564451)).
- **[Likely]** A detached WebView behaves the same or worse:
  - `requestVideoFrameCallback` is tied to drawing, so it likely stops when nothing is drawn;
  - the capture may be muted.
  - No document says what Android WebView does here.
- **[Phone]** Open his page in the Phase 2 app with eyes on, then go home. Does the builder view's tracker rate (L2's timing readout) keep counting? It must be read back after returning, from a log line kept in memory.
- **Recommendation** for the amendment (a design choice, not a fact): closed-app sight runs **natively in the service**.
  - Camera2 or CameraX image analysis at 640 × 480, keeping only the latest frame.
  - The same on-phone face tracker and object detector through their Android task libraries (the same model files the page vendors).
  - Frame difference in Kotlin.
  - Only **numbers** go to the page or the runner: landmarks reduced to the SightFrame fields, labels, boxes, movement. That is the same as the open app's contract (§12).
  - A frame leaves the service only for a closer look (one JPEG in memory, posted to `serve.py`, never written).
- **One camera owner.** Two capturers can't hold one camera, so the native path either owns the camera in both modes, or hands over at window show and hide. That is the `switching` state of §3.1, with a blink. Handing over is simpler to build; owning it throughout avoids a gap.

#### A2.6 Losing the camera to another app, and getting it back

- **[Confirmed]** A higher-priority client (the app on screen, such as the owner's camera app or a video call) takes the camera. Ours is disconnected (`CameraDevice.StateCallback.onDisconnected`, or `onError` with camera-in-use).
- `CameraManager.AvailabilityCallback.onCameraAvailable(id)` fires when the camera is free again. `onCameraAccessPrioritiesChanged()` fires when priorities shift (e.g. focus moves between apps): "An application that was … disconnected … should try to open the camera again if it still wants to use it" ([AvailabilityCallback](https://developer.android.com/reference/android/hardware/camera2/CameraManager.AvailabilityCallback)).
- So:
  - on loss, his eyes go dark with a plain fact ("another app took the camera");
  - on `onCameraAvailable` for his camera id, or a priorities change, he reopens. That follows his own choice of camera (owner Q3), with no automatic flip.
- **[Confirmed, field report]** Termux:API gets `CAMERA_DISABLED … disabled by policy` after Termux has been in the background a long time (Android 11, [termux-api #514](https://github.com/termux/termux-api/issues/514)). That is the Android 9/11 background block, not another app.
- **[Phone]** Some makers' camera apps hold the camera briefly after closing. Count the seconds between closing the camera app and his eyes coming back.

#### A2.7 Doze, App Standby, battery settings and phone makers

- **[Confirmed]** Doze starts when the phone is unplugged, stationary and has its screen off for a while. It suspends network access, ignores wake locks and defers alarms and jobs, with maintenance windows that get rarer ([Doze](https://developer.android.com/training/monitoring-device-state/doze-standby)).
  - Apps on the battery-optimization exemption list "can use the network and hold partial wake locks during Doze". Battery Unrestricted puts him there, and Termux too, once it is set for Termux.
  - An app with a foreground service is not put into App Standby.
- **[Likely]** Doze doesn't close the camera of a running camera service: no rule says so. But network calls to `serve.py`, and from it to the closer-look read, depend on the exemption list for both apps.
- **[Phone]** 30 minutes screen off on a table: does his sight log show steady ticks, and do closer looks reach `serve.py`?
- **[Confirmed, field reports]** Phone makers (Samsung's "Sleeping apps", Xiaomi's autostart and battery saver, Honor and others) can kill foreground services that stock Android allows. Their settings sit beyond Battery Unrestricted ([dontkillmyapp.com, Samsung](https://dontkillmyapp.com/samsung), [Android Central on Samsung](https://www.androidcentral.com/samsung-aggressively-killing-background-apps-android-11-theres-easy-fix), [Android Police](https://www.androidpolice.com/2020/07/09/phone-makers-are-breaking-your-favorite-apps-with-reckless-changes-to-androids-power-optimization-features/?amp)). The setup page should name the steps for the owner's brand.

### A3. Interim through Termux (before Phase 2 ships)

How `termux-camera-photo` works, read from source ([CameraPhotoAPI.java](https://github.com/termux/termux-api/blob/master/app/src/main/java/com/termux/api/apis/CameraPhotoAPI.java), [termux-camera-photo script](https://github.com/termux/termux-api-package/blob/master/scripts/termux-camera-photo.in)), **[Confirmed]** unless marked:

- **Still only, no stream.** Each call:
  - opens the camera (Camera2);
  - runs a preview to a dummy surface for a fixed **500 ms** so focus and exposure settle;
  - takes one still at the camera's **largest JPEG size** (the full sensor, often 12–50 MP);
  - **writes it to the file path given**;
  - closes the camera.
  - There is no stream, no lower-resolution option and no way to get the image without a file. A [package issue](https://github.com/termux/termux-api-package/issues/169) asks for in-memory output.
- **Camera ids.** `-c <id>`, default `0`. These are Camera2 ids as `termux-camera-info` lists them. Usually `0` is the main back camera and `1` the front, but phones differ: Samsung reports logical ids such as `2` and `3` in #514, and a "back camera doesn't work" report is [termux-api #11](https://github.com/termux/termux-api/issues/11). `alive/senses.py` hard-codes `-c 1`. **[Likely]** better: take the front and back ids from `termux-camera-info` by `facing`, picking the lowest id per facing, as §3.2 already does for Chrome.
- **Time per shot.**
  - **[Likely]** about 1.5–4 s: camera open (a few hundred ms), the fixed 500 ms preview, the still capture and JPEG encode at full size, the file write, and the round trip through the API service.
  - `senses.py` allows a 15 s timeout.
  - **[Phone]** the `time` check below gives the real figure.
- **Its own foreground service?**
  - Termux:API declares **no** foreground service type for the camera; its services are plain and its `KeepAliveService` is not a camera service.
  - It **targets SDK 28** ([gradle.properties](https://github.com/termux/termux-api/blob/master/gradle.properties)), so the Android 11/14 "declare the camera type" rules don't bind it.
  - But the Android 9 rule ("background apps cannot access the camera") applies to every app whatever its target.
  - The maintainer's reply on #514: the camera, mic and location APIs "must be rewritten to comply with Android 11 background restrictions". Still on the to-do list.
  - **[Likely]** a shot works when Termux:API's process counts as active: shortly after the owner used Termux or Termux:API, or while a Termux session is in the foreground. It fails with a **0-byte file** once it has been in the background a while. Screen state matters through the same route: with the screen off nothing is in the foreground.
  - **[Phone]** the checks below settle screen on, screen off, and "a while in the background".
- **Indicator.** The green dot shows for each shot (Android 12+), attributed to Termux:API. **[Confirmed]** (A2.4).
- **The fixed line "no camera frame is ever stored": a conflict to settle.**
  - Termux:API can only write the picture to a file. `senses.py` makes a temp path under `data/tmp`, reads the file and deletes it at once (`camera()`).
  - So each Termux shot **is written to flash for a moment**, at full sensor size.
  - Android has no RAM-only folder that both Termux and Termux:API can write to. `$TMPDIR` is on flash.
  - **For the lead:** either accept a written-then-deleted file as "not stored" (it isn't kept, but it does touch flash), or keep the Termux path off and wait for Phase 2's in-memory frames.
  - Also:
    - `senses.py` base64s the **full-size** JPEG for the vision read with no resize. That can be several MB, over the 2 MB `GLANCE_MAX` the scene read uses (§5.3).
    - Downscaling in Python needs an image library that may not be installed (the Pillow package in Termux).
- **What Termux can give.**
  - A snapshot every so often, **never continuous vision**.
  - At about 2–4 s per shot, plus a full-size read each time, it is a slideshow of stills, each an expensive closer look rather than a glance.
  - Fair to the owner's question: on Termux alone, closed-app sight is "snapshots"; with Phase 2's camera service it is continuous.

**Checks the owner can run in Termux** (with Termux:API installed and its camera permission set to *While using the app*):

1. Ids and timing, screen on:
   `termux-camera-info | grep -E '"id"|facing'; time termux-camera-photo -c 1 ~/t.jpg; ls -l ~/t.jpg; rm -f ~/t.jpg`
   Shows which id faces front and back, how long a shot takes, and the file size. A size of 0 means it was blocked.
2. Screen off, after time in the background:
   `sleep 120; termux-camera-photo -c 1 ~/t.jpg; ls -l ~/t.jpg > ~/camtest.txt; rm -f ~/t.jpg`
   Start it, switch to another app, lock the screen within a few seconds, wait three minutes, then `cat ~/camtest.txt`. A size of 0 means screen-off or background shots are blocked on this phone. Run it once with `termux-wake-lock` held and once without.

---

## Part B. Human vision a phone can really run

### B1. The facts to copy

| Fact | Numbers | Source |
|---|---|---|
| Sharp only at the centre | Detail (acuity) is highest at the centre of gaze, about 1–2° wide, and falls steeply outward. Speed and flicker sensitivity fall much less. | [Strasburger, Rentschler & Jüttner 2011, J. Vision 11(5):13](https://publications.aston.ac.uk/id/eprint/23648) (review). The exact fall-off figures were not read here. |
| Motion is caught well at the edge | Far out (80°), movement thresholds are only about 10–15× the centre's, while acuity drops by 200× or more. Peripheral temporal sensitivity stays near the centre's. | [McKee & Nakayama 1984, Vision Res.](https://pubmed.ncbi.nlm.nih.gov/6695503/); Johnson & Leibowitz 1974, as summarised in the same search |
| Eye jumps and fixations | About **3 eye jumps a second** in scene viewing ([Henderson & Hollingworth 2003](https://www.psychologicalscience.org/?p=36199)). Fixations average about **250 ms** in reading (Rayner 1978, as cited in a later Rayner-group review; see [PMC2906818](https://pmc.ncbi.nlm.nih.gov/articles/PMC2906818)) and longer, around 300 ms, in scenes ([Henderson 2003, TICS 7:498](https://modeldb.science/citations/110937)). A typical 5° scene jump takes about 40–50 ms. | Rayner 1998, [Psych. Bull. 124:372](https://pubmed.ncbi.nlm.nih.gov/9849112/). The ~300 ms scene figure is the commonly cited one; its passage wasn't read here. |
| Vision dims during a jump | Sensitivity drops from about 50 ms before a jump to about 50 ms after; the window is about 75 ms. | [Ross, Morrone, Goldberg & Burr 2001, cited in PMC3175312](https://pmc.ncbi.nlm.nih.gov/articles/PMC3175312); Diamond, Ross & Morrone 2000; Matin 1974 |
| Changes during a jump or blink go unseen | A change made during a jump, a blink or a flicker is often missed unless attention is on it ("change blindness"). | [Simons & Levin 1997, TICS](https://home.cs.colorado.edu/~mozer/Teaching/syllabi/3702/readings/SimonsLevin1997.pdf); Grimes 1996; [Simons & Ambinder 2005](https://www.cse.iitk.ac.in/users/se367/11/papers/simons-ambinder-05_change-blindness.pdf) |
| Blinks | At rest about **17 a minute**, in conversation **26**, reading **4.5**. | [Bentivoglio et al. 1997, Mov. Disord.](https://pubmed.ncbi.nlm.nih.gov/9399231/) |
| Blinks when tired or focused | Rate rises with time on task and fatigue, and falls when a task needs close visual attention (about −50% with hard visual tasks). | [FAA AM-94/17](https://www.faa.gov/data_research/research/med_humanfacs/oamtechreports/1990s/1994/9417), [NASA 1985](https://ntrs.nasa.gov/citations/19850006255) |
| Blink length | Closing 75–100 ms, faster than opening; a whole blink about 250–450 ms. | [PubMed 18565090](https://pubmed.ncbi.nlm.nih.gov/18565090/) (already in STUDY_RIG) |
| Getting used to an unchanging thing | Hold your gaze, and an unchanging thing off-centre fades from awareness (Troxler fading). It is stronger farther out; in one study faded discs stayed gone about 1.5 s on average. | [Troxler effect overview](https://www.wikipedia.com/wiki/Troxler_effect); [Lou 1999](https://www.gvsu.edu/cms4/asset/92386C7F-BF75-96ED-67D9FAA81701D122/lou1999(2).pdf) |
| Light and dark adaptation | Light adaptation is fast (seconds). Dark adaptation is slow: cones plateau in about 5–10 min, rods keep improving for 20–40 min. | [Webvision, Light and Dark Adaptation](https://www.ncbi.nlm.nih.gov/books/NBK11525/); [J. Physiol. 2022, PMC9796346](https://pmc.ncbi.nlm.nih.gov/articles/PMC9796346) |
| Low light loses colour, then detail | In dim light colours lose saturation, then go: below about 10⁻²–10⁻³ cd/m² rods alone give colourless sight. Fine detail is lost too, because rods pool their signals. | [Mesopic vision](https://en.wikipedia.org/wiki/Mesopic_vision), [Purkinje effect](https://en.wikipedia.org/wiki/Purkinje_effect), [PubMed 28193810](https://pubmed.ncbi.nlm.nih.gov/28193810/) |
| Depth from one eye | Without two eyes, depth comes from occlusion, relative and familiar size, height in view, texture density, motion parallax (when the viewer moves), and focus or blur. Stereo needs two eyes. | [Cutting & Vishton 1995](https://typeset.io/pdf/perceiving-layout-and-knowing-distances-the-integration-1i3ri93gex.pdf); [NYU lecture notes](https://www.cns.nyu.edu/~msl/courses/0022X/lecturenotes/depth/depth-size.html) |
| Looking closely | Holding the centre of gaze on something: longer fixations and refixations on the regions that matter. Fixations cluster on objects and skip plain regions. | [Henderson 2003](https://modeldb.science/citations/110937) |

**One honest difference:**
- A human sees about 180–200° across with both eyes.
- His one camera sees about 66–72° (§6.1 fallbacks; the real figure comes from `termux-camera-info`).
- So his whole field is what a person sees through a window about a third of the width of their view.
- His "edge of view" is the edge of the camera frame. Things just outside it are not seen at all.
- This is the true shape of his eye, and he is told it (the spec's runtime sentence already says the camera is his eyes).

### B2. Mapping each fact onto the phone (rates from LIVE_SIGHT_SPEC §3, §7, §10)

| Human fact | On the phone | Already in the spec? | Amendment note |
|---|---|---|---|
| Sharp centre, coarse edge | The camera image is equally sharp everywhere. The **telling** is foveated: §9.2 sends detail words (expression, labels, read words) only for what is within 3° of his gaze, and edge events from anywhere. | Yes (§8 step 3, §9.2) | Make it real in the pixels too: the trackers run on the whole frame at stream size (the edge), and a closer look sends a **crop centred on his gaze** at the camera's higher resolution (the centre). A person's look is sharp where they aim it. This also cuts upload size and cost. The camera opens at e.g. 1280 × 960; trackers get a 640 × 480 downscale. **[Phone]**: whether the higher stream costs noticeably more battery. |
| About 3 jumps a second, fixations 200–300 ms | `attend.js` holds 200–400 ms exploring and 0.3–1 s on a face part. At Active 12 Hz that is about 3 frames per fixation; at Idle 4 Hz about one. | Yes (§7.2) | At Rest (1 Hz) fixations stretch to a second or more, like drowsy eyes. That fits asleep or dozing; say so rather than calling it a fault. |
| Vision dims during a jump | "During a saccade (`moving`), nothing is at the centre." | Yes (§8) | Add the edge: during `moving`, and 50 ms either side, **no event is taken in**, edge included. Saccades last 20–50 ms, under one frame at 12 Hz, so the cost is nil. |
| Changes during a jump or blink are missed | Frame difference compares each frame with the last one. | No | Across a blink or jump, compare the first frame after it with the frame **after it**, not with the one before. A change that happened while his eyes were moving or shut, with no motion after, then goes unnoticed (unless it is at the centre of his gaze, where the labels differ). That is the human result. Only the motion candidate changes. |
| Blinks 17/min, 26 talking, 4.5 reading; more when tired, fewer when focused | Blinks are drawn by the body (ARTICULATION_SPEC). §9.2: "a blink loses nothing". | Partly | Real counterparts drive the rate: in conversation (he or they spoke in the last 30 s), focused (a closer look in progress, or a hold over 1 s on one target), tired (his own sleep pressure from his real cycle). While a blink's lids are shut (about 100–150 ms of the 250–450 ms), frames are not processed. That is the human loss and a small saving. Change "a blink loses nothing" to "a blink loses what happens while shut, like a person's". |
| Getting used to unchanging things, stronger at the edge | Pull half-life 10 s in view, back after 30 s out of view; movement habituates by place. | Yes (§7.2) | Scale the half-life by distance from his gaze: shorter at the edge, longer at the centre. A thing he is looking at doesn't fade while he holds it. |
| Light adaptation (seconds), dark (minutes) | The camera's auto-exposure adapts in under a second. The real light level is readable: frame brightness on the page; exposure time and ISO in the native path's capture results; the phone's light sensor (`termux-sensor`, already in alive). | No | A slow **dark-adapted level** in his eyes, driven only by the real light reading, with human time courses (cones 5–10 min, rods 20–40 min). Going into a dark room: at first he makes out little; over minutes more. A bright light after dark: dazzled for seconds. The input is real light; the time course is human physiology from the sources, not a made-up number. |
| Low light loses colour, then detail | In a dark room the camera's own noise lowers the detectors' confidence, so labels drop out for real. | Partly, through confidence gates | Below a real light level (from exposure × ISO, or the light sensor), colour words are dropped from reads and labels. Below a lower one, only shapes and movement are reported. This copies the human order: colour first, then detail. |
| Motion caught best at the edge | Frame difference at 160 × 120: coarse in space, fast in time. That is the profile of human peripheral vision. | Yes (§4.4) | Nothing to add. It is the closest match in the whole design. |
| Depth from one eye | Face distance from iris size and eye spacing; objects from typical size per label; 2 m otherwise. | Partly (§4.2, §5.1) | Add real monocular cues: **occlusion** (box overlap order: the box drawn over is nearer); **focus** (the native path's autofocus distance in the capture result is a real distance for whatever is in focus; Chrome may expose `focusDistance` in track settings, **[Phone]**); **motion parallax** when the phone moves (gyro or frame shift, with near things shifting more). Never stereo. He is not told about depth he doesn't have. |
| Looking closely = holding the centre of gaze | A closer look is one frame to his brain (`/api/livesight/read`, §5.3). | Changed by owner Q2 | **His** decision (`<look>closer</look>`), or **automatic when he dwells**: the same target at the centre of his gaze for longer than a normal fixation run (e.g. ≥1.5 s held, or the third refixation within 10 s), while that target is new to him. No hourly cap (owner). A natural limiter, as in a person: no new read of a thing already read that hasn't changed (same labels, frame difference under the §5.3 threshold). The money guard (Venice floor 5 USD, the owner's daily ceiling) stays; it is the owner's wallet, not a limit on him. |

**Continuous or snapshots?**
- Open app, eyes on: his on-phone sight is continuous. He takes in 4–12 frames a second, depending on tier, with eye jumps between fixations. That is the same discrete rhythm human vision has (about 3 fixations a second).
- His closer look is a deep, slow read of the centre of his gaze, one frame at a time, like a person stopping to study something.
- Closed app:
  - continuous **only** with the Phase 2 camera service (A2);
  - through Termux it is snapshots, one still every few seconds at best (A3).

### B3. Battery and heat for continuous vision

**What was found** (none is a measurement on a current mid-range phone running this design):

| Source | Figure | Kind |
|---|---|---|
| Galaxy S2 camera recording, 4 min | 1.40 W (low res), 1.65 W (high res), display included | measured ([ACM 2444776.2444781](https://dl.acm.org/doi/pdf/10.1145/2444776.2444781)) |
| Camera in a streaming study, focusing | about 0.65 W for the camera alone | measured ([ResearchGate](https://www.researchgate.net/publication/267394699_Energy_Consumption_Anatomy_of_Live_Video_Streaming_from_a_Smartphone)) |
| Viewfinder, focusing and preview | about 1 W | estimate ([Pete Warden 2015](https://petewarden.com/2015/10/08/smartphone-energy-consumption/)) |
| Android power profile, typical camera app (preview plus ~10 full shots a minute) | 600 mA reference value | profile guidance (AOSP "Measure power values", via search; host blocked) |
| Image sensors | analog part 33–85% of sensor power; sensors are **not** energy-proportional: lower frame rate and resolution save less than expected; aggressive standby between frames saved up to 95% in their tests | measured ([LiKamWa et al. 2013, MobiSys](https://microsoft.com/en-us/research/?p=164977)) |
| Dashcam app, camera plus processing | 15–25% battery an hour with the screen on, 8–12% with it off | vendor-reported ([Hawk](https://mrvltechnologies.com/apps/hawk/dashcam-ios-app-battery-drain-performance/)) |
| Battery heat | charging is typically suspended at 45 °C; heat speeds battery wear | [patents and studies via search](https://www.osti.gov/servlets/purl/1977392), [TUM](https://www.nat.tum.de/en/nat/latest/physics/article/how-heat-harms-li-ion-batteries) |

**Working estimate** for a mid-range phone (about 5000 mAh × 3.85 V ≈ 19 Wh). This is arithmetic from the figures above, **not** a measurement:

| Mode | Parts | Rough power | Battery per hour |
|---|---|---|---|
| Open app, screen on, Active (12 Hz face tracker, detector 0.5–3 Hz, his body drawing) | screen 0.5–1.5 W, camera 0.4–0.8 W, tracker and detector on GPU and CPU 0.3–0.8 W, his body rendering | 1.5–3 W | **8–16%** |
| Open app, Idle tier (4 Hz) | as above with less tracker work | 1.2–2.5 W | 6–13% |
| Closed, screen on (owner in other apps), native service | camera plus trackers, no drawing of him; the screen is the owner's anyway | +0.6–1.2 W over what the owner's app uses | +3–6% |
| Closed, screen off, native service, 2–4 Hz, camera at lowest frame rate | camera 0.3–0.6 W, trackers 0.1–0.3 W, CPU kept awake | 0.5–1 W | **3–5%**. Compare: the phone on standby uses well under 1% an hour, so this is the cost that matters |
| Termux snapshots, one every 5 min | about 2–4 s at full sensor size each, plus the upload | small | under 1% |

**Heat.**
- **[Likely]** Continuous camera plus GPU tracking in a pocket or a case is the worst case for heat. The camera module and the chip sit next to each other, and a pocket stops the heat leaving.
- Android gives a real reading for this: `PowerManager.getCurrentThermalStatus()` and `getThermalHeadroom()` (Android 11+, [Thermal API](https://developer.android.com/games/optimize/adpf/thermal)), call at most once a second. Termux also gives the battery temperature (`termux-battery-status`).

**Tiers that keep it continuous without cooking the phone** (amending §10.2; every trigger is a real reading):

| Tier | When (real input) | Camera | Trackers | Human match |
|---|---|---|---|---|
| Active | a face in view, or talk in the last 30 s | 640 × 480 (or 1280 × 960 with a downscale for the centre crop), 15–30 fps | face 12 Hz, detector as §10.2, frame difference each tick | alert |
| Idle | no face for 10 s | lowest frame-rate range the camera offers (e.g. 10–15 fps) | 4 Hz | relaxed |
| Closed, screen off | service running, screen off | same as Idle | face 2 Hz, frame difference 2 Hz, detector 0.5 Hz | still looking, calmer |
| Dark or covered | proximity sensor "near", or frame brightness and exposure say dark (a pocket, face down) | camera open at the lowest rate | light and frame-difference check every 1–2 s; back to Idle on light or movement (accelerometer) | eyes open in the dark: only light and dark come in |
| Asleep (his own cycle) | his real sleep state | **owner/lead choice:** (a) off, with nothing seen; or (b) a light-only check every 5–10 s, like light through closed lids, which keeps the green dot on all night | none, or light only | eyes shut |
| Warm | thermal status MODERATE, or battery ≥ 40 °C | as Idle | rates halved, detector off | tired eyes |
| Hot | thermal status SEVERE or worse, or battery ≥ 43 °C | front only, lowest rate | face 1 Hz, nothing else | |
| Too hot | thermal status CRITICAL, or battery ≥ 45 °C | **off** until it cools below 40 °C | none | He is told plainly, "the phone's too hot, your eyes went dark till it cools". The reason is real, it goes away on its own, and it protects the owner's phone and battery. |
| Low battery | < 20% and not charging | as §10.2: rates halved; < 10%: front 2 Hz | | |
| Charging and cool | plugged in, thermal NONE | Active rates allowed even when closed | | |

**Measuring it on the phone** (the §13.3 row 12 method, extended): run each tier 20 minutes and read `termux-battery-status` every 10 s for `current` and `temperature`:

`for i in $(seq 120); do termux-battery-status | grep -E '"current"|"temperature"|"percentage"' | tr -d '\n'; echo; sleep 10; done > ~/batt_tier.txt`

Run it once with eyes off, once per tier. The difference in average current × battery voltage is the real cost on his phone. It replaces every estimate above.

---

## What only the owner's phone can settle

1. **Termux, screen on, app closed:** does `termux-camera-photo` give a non-zero file, and how long does it take? (A3 check 1.)
2. **Termux, screen off or long in the background:** 0 bytes or a picture? With and without `termux-wake-lock`. (A3 check 2.)
3. **Which camera ids** face front and back on this phone. (A3 check 1.)
4. **Phase 2, after the camera type is added:**
   - started while visible, does the camera keep running after going home and after the screen turns off (once the lock Stop is narrowed)?
   - after a reboot, through `onReady()` with the assistant role?
   - from a notification tap?
5. **Phase 2 WebView with no window:** do frames keep arriving (tracker rate in the timing readout)? This decides between page capture and a native path. (A2.5.)
6. **Doze and the phone maker:** 30–60 minutes screen off on a table. Are there gaps in his sight log, and do closer looks reach `serve.py`? Are there brand-specific killers?
7. **Getting the camera back** after the owner uses the camera app: how many seconds?
8. **Real battery and heat per tier** (B3 loop), and whether a 1280 × 960 stream for the centre crop costs more than 640 × 480.
9. **Focus distance:** does the page's track expose `focusDistance`? The native path does through the capture result.

## Items for the lead

1. **Screen lock as a Stop** (Phase 2 4.1) blocks screen-off sight. Narrow it to hands and the session; the owner's Stop, Pause and Eyes off still stop sight at once. (A1.1)
2. **The Termux path writes each still to flash** (full size, deleted at once). Does that meet "no camera frame is ever stored"? If not, the Termux interim stays off and closed-app sight waits for Phase 2. Either way, the full-size image needs a downscale before the read (2 MB `GLANCE_MAX`). (A3)
3. **Closed-app sight is likely native** (camera image analysis and the same trackers in the service, numbers only to the page and runner). That is a Phase 2 package, not a page change. (A2.5)
4. **Asleep: camera off, or light-only through closed lids?** The second keeps the green dot on through his sleep. The owner should pick. (B3)
5. **Manifest and service changes** listed in A1, with the notification's Eyes-off action.
6. **The `self.js` and `senses.js` wording** for closed-app sight and the new eye facts (blinks lose a moment, dark adaptation) belongs to the MIND1 lane (`self.js`) and L6. Send as requests, not edits.
