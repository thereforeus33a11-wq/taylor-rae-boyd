# Taylor, live on your phone

She runs inside Chrome on your Android phone, served by a tiny local server in Termux.
Everything she sees, hears and remembers stays on the phone. The only thing that leaves it is
what goes to her brain (Venice), and that goes with your own key, which never leaves the phone either.

| Part | Where it runs |
|---|---|
| Her face and body (2D rig) | on the phone (WebGL) |
| Her voice | on the phone (Kokoro-82M with her blended voice; her own trained voice drops into `vendor/voice/`) |
| Her ears (speech → text) | on the phone (Moonshine) |
| Her eyes (front camera, face tracking) | on the phone (MediaPipe) |
| Her memory and diary | on the phone (`data/memory.json`, `data/diary.jsonl`) |
| Her brain | Venice Uncensored Role-Play for now (on-phone is planned). Only text goes to it. |

## Set it up (once)

1. Install **Termux** from F-Droid (the Play Store version is out of date).
2. In Termux:
   ```
   pkg update
   pkg install python unzip
   termux-setup-storage
   ```
   Allow file access when asked.
3. Unzip her folder into your Termux home and run the setup. It downloads about 200 MB once, from the
   official sources, and checks every file against a fingerprint:
   ```
   cd ~
   unzip /sdcard/Download/taylor-live.zip
   cd taylor-live
   python setup.py
   ```
   (If you got the full zip, setup just says everything is already there.)
4. Add your Venice key to a file next to `serve.py`:
   ```
   nano venice_key.txt
   ```
   Paste the key on one line, then save (Ctrl+O, Enter, Ctrl+X). Don't share this file with anyone.

## Wake her up

```
cd ~/taylor-live
termux-wake-lock
python serve.py
```

Then open **Chrome** and go to `http://localhost:8765`. Tap **Wake her up** and allow the microphone and camera.
To make her full-screen, use Chrome's menu → **Add to Home screen**. After that she opens like an app,
as long as `python serve.py` is running in Termux.

The first wake takes a little longer while her voice and ears load. In the default (private) mode she waits
for them rather than use the cloud. If your phone can't make her voice fast enough, open her settings (☰) and
pick **On this phone, cloud if it can't keep up**. The settings panel shows how fast the phone is making her
voice and hearing you.

**Her own trained voice:** when it's ready, put `taylor.onnx` and `taylor.onnx.json` in `vendor/voice/`.
She switches to it by herself on the next wake.

## Talking with her

- Just talk. She hears you through the mic, and you can cut her off mid-word. She knows what you actually heard.
- Or type in the box at the bottom.
- The ◉ button turns her eyes (camera) on and off; the mic button turns her ears on and off.
- She keeps her own hours (Central time): she works routes, takes breaks, and sleeps from about 11 PM to 6:30 AM.
  Waking her for nothing costs you.
- Settings → **Builder view** shows her private side (thoughts, needs, what she remembers). Settings →
  **Forget everything** wipes her memory of you.

## Files

- `serve.py` — the local server. It listens only on the phone itself (127.0.0.1), never on your Wi-Fi.
- `setup.py` — fetches and checks the big engine files.
- `persona/taylor.md` — who she is (from the taylor-clementine canon).
- `js/` — her mind, life clock, voice, ears, eyes and body.
- `rig/` — her 2D face and body.
- `vendor/` — the engines (Kokoro voice model, ONNX runtime, Moonshine ears, MediaPipe eyes). Licenses are in each folder.
- `vendor/voice/` — her own trained voice, once it exists.
- `data/` — her memory and diary, created when she first wakes. Back this folder up if you want to keep her.

## Licenses of the parts used

Kokoro-82M and its voices: Apache-2.0 · kokoro-js and transformers.js: Apache-2.0 · ONNX Runtime Web: MIT ·
Moonshine: MIT · MediaPipe Tasks Vision and its face landmark model: Apache-2.0.
