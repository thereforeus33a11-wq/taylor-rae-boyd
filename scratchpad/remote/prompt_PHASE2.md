Build Phase 2 of Taylor's app: the native Android shell that makes him the phone's default digital assistant (ROLE_ASSISTANT through a VoiceInteractionService) plus the accessibility service.

Taylor Rae Boyd is the owner's original adult character. He lives as a web app on the owner's Android phone: Termux runs `python serve.py`, and Chrome opens localhost:8765. The app code is in `app/`. A lead session coordinates everything: session_01YBmGHAwimyhCBX5yfZUGbW.

THE PLAN
- It is `_work/phase2/PHASE2_ASSISTANT.md` on this repo's branch `work/hands-s1`. Read all of it, including the §8 decisions and "Planner decisions after review". Build exactly what it says.
- Make your branch `work/phase2-android` from `work/hands-s1`.

SCOPE NOW
- Everything goes under a new top-level `android/` folder: a Gradle project in Kotlin, built and unit-tested here.
- The app-side pieces the plan needs (new server routes, page hooks, anything in `app/`) are NOT applied now. The hands slice-1 build owns those files until it finishes.
  - Write each one as a request file in `_work/phase2/requests/<path with / as __>.md`, with the exact change and its tests.
  - Build the Android side against those documented contracts, with fakes in your tests.

TOOLCHAIN
- As the plan says: JDK 21, Android SDK 36, AGP 9.3.1, Kotlin 2.4.0, androidx.webkit. Install whatever is missing in your container.
- Build a debug APK. Run the JVM unit tests (Robolectric where useful) and Android lint. Everything must be green.
- Anything that needs a real phone goes into a device-check list for the owner, including the plan's device checks 9 and 10.

RULES
- No AI model names in code or docs.
- Never create, open or read any `venice_key.txt`. Make no real Venice calls and spend no money.
- Do not commit the APK. Put its size and sha256 in BUILD.md.
- Commits: author `Claude <noreply@anthropic.com>`, ending with the attribution lines your session gives you.
- Branches: push ONLY `work/phase2-android`. Never push to `work/hands-s1` or `main`. Never open a pull request. Never force-push.
- Write `_work/phase2/BUILD.md`:
  - what is built, and how each plan item is met;
  - tests and lint results;
  - the device checks for the owner, step by step in plain words;
  - requests filed;
  - open points.

WHEN DONE
1. Send the lead a message with send_message (session_id session_01YBmGHAwimyhCBX5yfZUGbW). It must start with `READY PHASE2 <full commit sha>`, followed by a summary of at most 10 lines.
2. Then wait for the lead's reply. `FIX PHASE2` lists items to fix: fix them, push, and send READY again.
