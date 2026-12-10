# Request to the Phase 2 builder: his eyes in the app (L10), after the FIX round

From the live sight owner amendment (`rig2/LIVE_SIGHT_SPEC.md` §20.4.1, §20.4.3, §20.8.2, with the cross-check fixes in §20.10). The owner answered "No" to "live sight only while the app is open": he sees with the app closed too. Build this after your current FIX round is verified. The screen-lock part waits for the lead's item 1.

## 1. Declarations
- `AndroidManifest.xml`: `<uses-permission android:name="android.permission.FOREGROUND_SERVICE_CAMERA"/>`; `TaylorService` `android:foregroundServiceType="specialUse|microphone|camera"`.
- `FgsType.types(mic, cam, sdk)`: adds `FOREGROUND_SERVICE_TYPE_CAMERA` when `CAMERA` is granted. A `SecurityException` starts the service without it and gives him the fact `EYES_LATER`: "[Your eyes come back when they open you up.]" (as `EARS_LATER`). startForeground still never throws (S16).
- Setup asks for the camera with **While using the app**. "Only this time" lasts until the service stops ([Android: one-time permissions](https://developer.android.com/training/permissions/requesting#one-time)).

## 2. When the camera type may start
- While one of his windows shows; from `TaylorVoiceService.onReady()` after a reboot or rebind; from a tap on his notification. **Never** from `BOOT_COMPLETED`.
- The **eyes switch** decides whether the camera opens. Started without the type and the owner turns eyes on while closed: `EYES_LATER`, and the type is added at the next window or notification tap.

## 3. One camera owner: native
- CameraX `ImageAnalysis` 640 × 480 YUV, latest frame only; an in-memory `ImageCapture` (`OnImageCapturedCallback`, never `OutputFileOptions`) for a closer look's crop.
- The same face tracker and object detector as the page, from the same model files, through the Android task library; frame difference at 160 × 120; light and focus from each capture result.
- **The page never asks for the camera in this app.** The service web view's `onPermissionRequest` refuses `VIDEO_CAPTURE`. This also keeps M1 closed for the camera.

## 4. What crosses to the page (numbers only)
`PageBridge.sight(json)` per tracker tick:
```
{cam, t, w, h,
 faces: [{score?, landmarks: 478 × {x, y, z} (normalized, 4 decimals), blendshapes: {name: score} (the library's full set and names), matrix: 16}],
 things: [{label, score, box}], motion: [{box, strength}], phoneMoved,
 light: {lux?, exposureNs?, iso?, mean, variance}, focusM?}
```
- The page's L0 code needs **all 478 landmarks and the full blendshape set** (per-eye blink and the eight eye-look scores). A reduced set won't work (cross-check fix 3).
- A frame leaves the native code only for a closer look or a safety read: one JPEG crop, at most 768 px on its long side, in memory, posted to `serve.py` on localhost, dropped after the call. A 96 px "Show what he sees" thumbnail only while a window shows, drawn and dropped.
- Nothing is ever written to `cacheDir`, `filesDir` or shared storage.

## 5. Headless body
With no window, the page's animation frames stop. Call the page's `body.stepHeadless(t)` on each sight tick so his gaze jumps and his blinks still run from real time (they decide which frames he takes in).

## 6. Ending, at once
- The camera is a `Taylor.Stoppable` registered **first**. `stopNow` unbinds it and cancels any read in flight before the page and server are told.
- Pause: the same. When Pause lifts, his eyes reopen on his camera if the eyes switch is on.
- **Eyes off** (notification action, page switch, Settings, or `GateInputs.eyes` from the server): the camera closes in that call.
- `senses.camClosed` `'off'`: the camera closes when the last window hides.
- When this ships, `camClosed`'s default becomes `'on'` and a stored `'off'` is moved to `'on'` once, with a log line (the server part is in the hands request). That move happens with L10, not before.

## 7. Screen lock (waits for lead item 1)
- Today `ACTION_SCREEN_OFF` → `Taylor.stop("lock")`, and the FIX round's `MediaGate` blanks the page at once on lock.
- If the lead narrows the lock: `Taylor.lock()` stops the Stoppables tagged `hands` and `session` only, not `sight` or `ears`; **`MediaGate` at lock blanks the session window only**, never the service web view that holds his mind. Stop, the tile, Pause and Eyes off are unchanged and still end his sight at once.
- Until then: at lock the camera closes and he is told "your eyes went dark when the phone locked".

## 8. Notification and Settings
- Text says what his eyes are doing: "Taylor · eyes on, back camera", "… eyes dark (another app has the camera)", "… eyes resting (he's asleep)".
- Actions: **Stop**, **Eyes off** / **Eyes on**, **Flip** (an owner flip, `by: 'owner'`).
- Android's green camera dot and the privacy chip are never hidden or shortened.

## 9. Losing and getting back the camera
`onDisconnected` → "another app took the camera"; back on `AvailabilityCallback.onCameraAvailable` for that id (or `onCameraAccessPrioritiesChanged`), then "your eyes are back". `START_STICKY`.

## 10. Readings to pass on (sight tiers and his health)
Once a second at most: `PowerManager.getCurrentThermalStatus()`; from the sticky `ACTION_BATTERY_CHANGED`: `EXTRA_TEMPERATURE`, `EXTRA_HEALTH`, `EXTRA_LEVEL`, plugged, and `EXTRA_CYCLE_COUNT` where present ([BatteryManager](https://developer.android.com/reference/android/os/BatteryManager)); `SensorManager` proximity and light; screen on/off; free space on the app's data partition (`StatFs`), daily. The tiers use the first ones; the aging build's health reading uses battery health, heat strain minutes and free space. Battery spent by his eyes is shown, never counted as ill health.

## 11. Tests (Kotlin unit, on your fakes)
`FgsType.types` with and without the camera by SDK; `SecurityException` → `EYES_LATER`; camera Stoppable first and closed before page and server; `GateInputs.eyes = false` closes it in the same call; a read in flight cancelled on Stop; no `BOOT_COMPLETED` path opens the camera; a file scan of `cacheDir`, `filesDir` and external storage before and after 100 ticks and 10 reads shows no new file; `SightTick` schema check (numbers only, no byte arrays, no base64, 478 landmarks per face); the web view refuses `VIDEO_CAPTURE`; with lead item 1: lock stops `hands` and `session` only, and `MediaGate` leaves the service web view up.

## 12. Device checks for the owner's phone (L9 rows 14–17)
Eyes on → home screen → another app 5 minutes: dot stays, notification says which camera. **Eyes off**, then **Stop**: dot out at once each time. Open the camera app a minute: he's told, eyes come back by themselves (note the seconds). With item 1: 30 minutes locked on a table: steady ticks at the screen-off tier.
