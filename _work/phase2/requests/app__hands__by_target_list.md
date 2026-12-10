# Request for hands slice 1's by-target list (FIXED 2), wherever its gate keeps it

From: the Phase 2 Android build. Plan: PHASE2_ASSISTANT 4.2, decision 11.

**Where the rows live (review S20):**
- **The native list is the one that holds on the phone.** It is hard-coded in
  `android/app/src/main/java/app/taylor/hands/FixedLists.kt` (`FixedTargets`, `NeverHis`), owned by the Phase 2
  Android build. `HandsGate.mayGesture` checks it under every gesture and reads no Safety item or switch, so it holds
  with every Safety item off. A unit test proves that (`FixRoundPureTest.fixedListsHoldWithEverySafetyItemOff`).
- **The server mirror** is owned by **hands slice 1**, in whichever file holds its gate's by-target list. Its planner
  refuses these targets before a plan reaches the app, with the same rule: not toggleable, not behind the Safety
  master.
- Changes go to both, the native list first.

Three rows join the list of screens he may look at but never change (they change Taylor and the owner's way to call
him and stop him):

1. Android's **Digital assistant app** page and every row on it: the assistant choice, Voice input, Use text from
   screen, Use screenshot (Pixel and stock: Settings, Apps, Default apps, Digital assistant app; Samsung: Choose default
   apps, Digital assistant app / Device assistance app).
2. **Assist and voice input** (where the phone has it as its own page).
3. The **power-button and side-button press-and-hold** settings (Pixel: System, Gestures, Press and hold power button;
   Samsung: Advanced features, Side button).

Also on the list already by package (confirm): `app.taylor` and `app.taylor.screen` ("the Taylor app"), and Android's
Accessibility pages for Taylor's hands.

Tests: a planned tap on each of these pages is refused by target with the existing FIXED 2 reason; a look at them is
allowed; P2.0's dry run lists all three.

**Never his, by package (review S21, FIX2 3), in both lists:**
- `app.taylor` and `app.taylor.screen`;
- `com.termux`, `com.termux.api`, `com.termux.boot`, `com.termux.widget`, `com.termux.styling`, `com.termux.tasker`,
  `com.termux.window`, `com.termux.x11`;
- the browser that holds his paired page (recorded at pairing, slice 2, and kept across restarts).

These are never driven, never read and never ticked, even for a look.

**No gesture at all (FIX2 2), in both lists:** `com.android.permissioncontroller` and
`com.google.android.permissioncontroller`. On Android 10 and later they hold Default apps, every role picker (the
Digital assistant app among them) and the permission dialogs. Looking is allowed. The page-level rows apply to the
Settings apps.

**How the native list matches the three rows:**
- The front window's package is a Settings app (`com.android.settings`, `com.samsung.android.settings`,
  `com.google.android.settings`).
- Its class name contains one of the markers, or its title is one of Android's names for those pages (both lists are
  in `FixedLists.kt`). Device check P2.0 confirms the names on the owner's phone.
