# Request for hands slice 1's by-target list (FIXED 2), wherever its gate keeps it

From: the Phase 2 Android build. Owner now: hands slice 1. Plan: PHASE2_ASSISTANT 4.2, decision 11.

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
