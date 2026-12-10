Set aside from the phone app (taylor/live), 8 Dec 2026, when his own rig went in. Moved, not deleted.
Nothing here is loaded by the app or shipped in its zips. To put an item back, move it to the path given.

her_rig/
    The earlier Taylor's 2D rig art (she/her era): body.jpg, plates/, mouths/, irises, hair_front.png,
    weights.png and rig.json (no "subject" key). 67 files, byte-identical to what was in live/rig/
    (sha256 list: phone_swap/body_work/her_rig.sha256).
    Came from: taylor/live/rig/
    Replaced by: his rig (scratchpad/rig_him/rig/, rig.json "subject": "taylor-him").

af_taylor.bin
    The earlier Taylor's blended Kokoro voice (her stand-in voice). 522,240 bytes. Unused by him: his voice
    is am_puck until his own trained voice ships. No code, test or zip build referenced it (the zip builder
    already skipped it).
    Came from: taylor/live/vendor/kokoro/voices/af_taylor.bin

placeholder_icons/icon-192.png, placeholder_icons/icon-512.png
    The neutral placeholder home-screen icons (a dark square with a white serif "T") that stood in while
    his art did not exist yet. Her face icons had already been replaced by these in the mind-swap stage.
    Came from: taylor/live/icon-192.png and taylor/live/icon-512.png
    Replaced by: his icons (scratchpad/rig_him/icons/).

app_check_run1_data/, app_check_run2_data/, app_check_run3_data/
    His own records from the three real-app checks of this stage (serve.py run exactly as the phone runs it,
    a browser walked through setup and one short chat each). Each holds what serve.py wrote to live/data:
    identity/<hash>.txt (the identity he was installed with), memory.json, diary.jsonl, events.jsonl,
    self.json, house.json. They are test records, not the phone's: live/data was empty before each run and
    was left empty after it, so the phone still starts fresh. No key is in any of them.
    Came from: taylor/live/data/ (after each run)
