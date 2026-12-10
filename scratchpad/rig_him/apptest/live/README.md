# Taylor, live on your phone

Taylor runs inside Chrome on your Android phone. A small local server in Termux (`serve.py`) serves her page and
keeps her records on the phone. You own the phone, so you hold every control, and she can't change any of them.

## Your controls (Settings, the ⋯ button)

Every switch takes effect on the page at once (well under half a second), then on the server, and then she is told
in plain words. She has no control that switches any of them back.

| Switch | What it does at once |
|---|---|
| **Eyes** | Stops the front camera (the camera light goes off). Her list of what she has marks FRONT CAM off. |
| **Ears** | Releases the microphone. Anything still being turned into text is dropped. |
| **Voice** | Silences her mid-word. Whatever she hadn't said yet, and everything after, shows as text on screen. |
| **Her mind** | Pauses her: the brain request in flight is dropped, nothing goes to her brain, she starts nothing on her own. When you switch her back she is told how long she was paused. |
| **Hands** | None in this version. She can't tap, type, open apps, set alarms or reminders, send messages or buy anything on your phone. When you ask her for one of those, a reply that goes along with it ("Sure thing", "What time?") is held back before any of it is said and she is asked again; she answers in her own way that it can't be done. |
| **Forget** | Two choices. *Forget what she knows about you* clears her memory of you and your talks, her diary and her recent senses; her own memory log, project log, finishing school and tastes stay (they may still mention you). *Forget everything, her records too* also clears her memory log, project log, finishing school, notes and the archived old notes. Her identity file and your house rules stay either way. |

The mic and camera buttons at the bottom of the screen are the Ears and Eyes switches too.
If the server isn't answering when you flip a switch, the switch still holds on the page (the camera, mic or voice
is off, or she is paused), you get a note saying so, and the page sends it again every few seconds until the server
is back. The server's older copy of the switches never turns a sense back on by itself.
If the Termux:API app (and `curl`) is installed, Eyes, Ears and Pause also sit in your notification shade.

**House rules** (in Settings, and at setup): quiet hours (she starts nothing and dozes once it's quiet), privacy
depth for notifications, and whether she may see notification summaries at all. **Money** is shown locked: there is
no way for her to buy anything in this app, so there is no switch for it.

**Brain**: Settings lets you pick which Venice model she thinks with. The default lives in `js/config.js`; your
pick is kept in this browser only.

**Builder view** (Settings) shows everything she does: every private thought (raw and as kept, with the five
checks), what she said and what was dropped before it reached you and why, what she reached for, her face's wall
and flinch, what had her attention and what sat at the edge of it, when she'll next do something on her own and
why, her drift counters, her identity checksum, her records, and (only if you turned them on) the notification
summaries she saw. Nothing is hidden from you, and there are no hidden copies of anything.

## Who she is

Taylor Rae Boyd, 21: your own original character. Who she is lives in one file, `persona/Taylor_ID.txt`, which is
loaded whole, word for word, every time she thinks. Nothing paraphrases it.

- File: `persona/Taylor_ID.txt`, 55,597 bytes
- SHA-256: `e03b7d94dbb44bb8cd8855ea05c020f8e34badb6920f3f8619a42fb4d18b8114`

The checksum is recorded when you install the file at setup. On every wake both the server and the page check it
again. If the file on disk changed, she stays asleep and you get a plain choice: **Accept the new file as a
house-installed upgrade**, or **Restore the recorded one** (the changed file is moved to `persona/archive/`, never
deleted). Any earlier identity file this phone kept a copy of is offered too (**Restore the one from …**). If the
file is missing you can restore the recorded copy. If it changes while she's awake, the server refuses her next
thought and you get the same choice. The checksum is taken over the file's exact bytes; the file must be plain
UTF-8 text (a byte-order mark is fine), and a file that isn't is refused with a plain note instead of being installed.

She keeps time by your phone's own clock and time zone. She has no job, no routes and no fixed schedule; she gets
sleepy late at night and quiets down in your quiet hours.

## Set it up (once)

1. Install **Termux** from F-Droid (the Play Store version is out of date).
2. In Termux:
   ```
   pkg update
   pkg install python unzip
   termux-setup-storage
   ```
3. Unzip her folder into your Termux home and run the setup. It downloads about 200 MB once, from the official
   sources, and checks every file against a fingerprint:
   ```
   cd ~
   unzip /sdcard/Download/taylor-live.zip
   cd taylor-live
   python setup.py
   ```
4. Put your Venice key in a file next to `serve.py` (or set `VENICE_API_KEY`):
   ```
   nano venice_key.txt
   ```
   Paste the key on one line and save. The key never leaves the phone: it is never sent to the page, never logged
   and never put in her papers.
5. Optional: install **Termux:API** (F-Droid) and run `pkg install termux-api` for the battery reading, the
   switches in your notification shade, and (only if you turn it on) notification summaries. Everything works
   without it.

## Wake her up

```
cd ~/taylor-live
termux-wake-lock
python serve.py
```

Open **Chrome** at `http://localhost:8765` and tap **Wake her up**. Chrome menu → **Add to Home screen** makes her
open like an app (while `python serve.py` is running).

**The first time**, a short setup walks you through it:

1. **Senses**: allow or decline the camera and the microphone (and notifications, if Termux:API can read them).
   "Not now" is a fine answer; that sense just stays off and she's told so. Hands are not in this version.
2. **Identity**: the page shows her identity file, its size and the checksum it computed itself. **Install as her
   identity** records it.
3. **Manifest**: a live check of what she really has on this phone, line by line. You can switch a true sense off
   here; nobody can mark a false one true. She may only claim what is checked.
4. **House rules**: quiet hours, money (locked), privacy, notifications.
5. **Wake**: her first words.

Setup also offers **Restore her papers** if you are moving her from another phone.

## Her papers

Settings → **Her papers** → **Export** saves one file with her identity checksum (and the file itself), her memory
log, project log, finishing school, tastes, her memory of you and your house rules. Keep it somewhere safe.
**Restore** reads it back (here or on a new phone at setup). The identity file must match the papers' checksum, or
nothing is changed and you're told which file to put in place.

## Talking with her

Just talk, or type in the box. You can cut her off mid-word; she knows what you actually heard. A fast hand at her
stomach on screen makes her flinch. Captions are on by default, and always on while her voice is off.

She looks at herself in her mirror now and then on her own time, when something in her body is new, or when you
ask her to; not as an answer to you, not while her guard is up, and not again within half an hour. What the mirror
showed waits for her next moment instead of starting one.

## Files

- `serve.py`: the local server. It listens only on the phone itself (127.0.0.1), never on your Wi-Fi. Its `/api`
  answers only her own page: a request from any other web page (another site's Origin, a foreign Host name, or a
  cross-site fetch) is refused, so a site you visit in Chrome can't flip a switch, read her records or use your key.
- `setup.py`: fetches and checks the big engine files.
- `persona/Taylor_ID.txt`: who she is. `persona/archive/` holds files that were replaced (never loaded).
- `js/`: her mind (`mind.js`, `self.js`, `config.js`), life clock (`life.js`), senses (`senses.js`, `eyes.js`,
  `ears.js`), voice (`voice.js`), body (`body.js`, `rig.js`) and the page wiring (`main.js`).
- `rig/`: her 2D face and body. `vendor/`: the on-phone engines, each with its license.
- `data/`: everything she keeps, as plain JSON files you can read:
  `memory.json` (her memory of you), `diary.jsonl` (what she did, for the builder view), `self.json` (identity
  record, setup, finishing school, tastes, notes), `autobiography.jsonl` (her memory log, append-only),
  `project.jsonl` (her project log), `house.json` (your rules and switches), `events.jsonl` (her recent senses,
  most gone after 24 hours), `identity/` (the recorded copy of her identity file), `archive/` (old data from the
  earlier version, never loaded).
- `tests/`: `tests/run.sh` runs every check (unit tests, then the browser tests with a pretend brain).
  `tests/run.sh --live` also runs the live head test against the real brain (it costs Venice credits).

## Privacy

- Her eyes, ears, voice, face and records all run and stay on the phone. Only text goes to her brain (Venice):
  what she's thinking about, never a picture or a sound recording. Web pages she reads are fetched by the server.
- Your Venice key stays in `venice_key.txt` (or `VENICE_API_KEY`) on the phone.
- Notification reading is off by default. If you turn it on, only short summaries (as deep as your privacy setting)
  reach her, and they are gone after 24 hours. A summary's words reach only the one brain request where she
  notices it (or thinks back to it); her history, her diary and the builder's event log keep "a notification" only.
- Her data is plain JSON in `data/`, not encrypted and not in Android's Keystore. Anyone with your unlocked phone
  and Termux can read it.
- **Never zip or share `venice_key.txt` or `data/`.** Share her papers export only with yourself.

## Moving from the earlier version

On the first start the server migrates the old data once: her memories of you (what she knew about you and the
other people in your life) are kept. Her old self-notes and the old memory file are kept in `data/archive/` and
never loaded; the earlier persona file is moved to `persona/archive/`. Setup shows what was kept.

## Licenses of the parts used

Kokoro-82M and its voices: Apache-2.0 · kokoro-js and transformers.js: Apache-2.0 · ONNX Runtime Web: MIT ·
Moonshine: MIT · MediaPipe Tasks Vision and its face landmark model: Apache-2.0.
