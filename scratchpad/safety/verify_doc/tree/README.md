# Taylor, live on your phone

Taylor runs inside Chrome on your Android phone. A small local server in Termux (`serve.py`) serves his page and
keeps his records on the phone. You own the phone, so you hold every control, and he can't change any of them.

## Your controls (Settings, the ⋯ button)

Every switch takes effect on the page at once (well under half a second), then on the server, and then he is told
in plain words. He has no control that switches any of them back.

| Switch | What it does at once |
|---|---|
| **Eyes** | Stops the front camera (the camera light goes off). His list of what he has marks FRONT CAM off. |
| **Ears** | Releases the microphone. Anything still being turned into text is dropped. |
| **Voice** | Silences him mid-word. Whatever he hadn't said yet, and everything after, shows as text on screen. |
| **His mind** | Pauses him: the brain request in flight is dropped, nothing goes to his brain, he starts nothing on his own. When you switch him back he is told how long he was paused. |
| **Free will** | Off by default. On: his time is his own. He starts things or stays quiet when he likes, browses, reads, writes notes, rewrites his manual and goes after his own goals more often, rests when he wants, and can turn down what he doesn't feel like doing, change the subject or end a talk (you see *(he says nothing)* when he lets a turn go by). He's frank with you either way; this switch doesn't change what he'll talk about. He is told when you flip it. His hands don't change: no posting, messaging anyone, buying, installing or opening files. Your other switches, the money lock, the privacy guard, his honesty checks, your quiet hours and the hourly cap all still hold. |
| **Hands** | None in this version. He can't tap, type, open apps, set alarms or reminders, send messages or buy anything on your phone. When you ask him for one of those, a reply that goes along with it ("Sure thing", "What time?") is held back before any of it is said and he is asked again; he answers in his own way that it can't be done. |
| **Forget** | Two choices. *Forget what he knows about you* clears his memory of you and your talks, his diary and his recent senses; his own memory log, ledger, archive, notes and tastes stay (they may still mention you). *Forget everything, his records too* also clears his memory log, ledger, archive, notes, his own things and the archived old notes. His identity file and your house rules stay either way, and set-aside eras in data/set_aside/ are not touched. |

The mic and camera buttons at the bottom of the screen are the Ears and Eyes switches too.
If the server isn't answering when you flip a switch, the switch still holds on the page (the camera, mic or voice
is off, or he is paused), you get a note saying so, and the page sends it again every few seconds until the server
is back. The server's older copy of the switches never turns a sense back on by itself.
If the Termux:API app (and `curl`) is installed, Eyes, Ears and Pause also sit in your notification shade.
The shade's line also says *free will on* while it is on; Free will itself is switched in Settings.

**House rules** (in Settings, and at setup): quiet hours (he starts nothing and dozes once it's quiet; this holds
even with Free will on, so if you want him up at night, turn quiet hours off: a doze they put him in ends as soon as
you do), privacy
depth for notifications, and whether he may see notification summaries at all. **Money** is shown locked: there is
no way for him to buy anything in this app, so there is no switch for it.

**Brain**: Settings lets you pick which Venice model he thinks with. The default lives in `js/config.js`; your
pick is kept in this browser only.

**Builder view** (Settings) shows everything he does: every private thought (raw and as kept, with the five
checks), what he said and what was dropped before it reached you and why, what he reached for, touches on
the screen, what had his attention and what sat at the edge of it, when he'll next do something on his own and
why, his drift counters, his identity checksum, his records, and (only if you turned them on) the notification
summaries he saw. Nothing is hidden from you, and there are no hidden copies of anything.

### Free will

Off by default, and off again after an upgrade or a papers restore, until you switch it on. With it on he runs on
his own time, and when you talk to him he answers the way he wants, which can mean a no, a change of subject or
saying nothing at all. Switching it on starts the new pace at once: a rest he was taking is over, and he gets a
moment of his own right away.

How often he does something on his own: the timer aims at about twice the house pace (every 3 to 45 minutes instead
of 6 to 90), and a long wait is his call. Two things stretch it. A rest he picks holds his own moments for as long as
he says, an hour at most. And when you stop answering, he spaces them out (with 3 unanswered, at least 20 minutes or
so apart); from then on he stops talking at you and only goes on with his own things until you answer.

When you switch it off he is told that what he wrote in his notes or manual while it was on doesn't hold any more,
and he goes back to answering you at the house pace.

**What stays the same either way:** he gets no new hands; the money lock; your switches win at once; your business
never goes into a web search or a link he opens; his honesty checks (no made-up past with you, no claim to see,
hear, feel or do what he can't, and no answer to a lookup before it has come back); your quiet hours exactly as you
set them; the hourly cap of 120 brain calls; and your Venice key never reaches the page, the logs or a zip.

**What Free will costs.** With it on he can start up to 12 of his own moments an hour (6 when nobody's around,
120 a day), react to 20 events and run 30 searches an hour, against 4, 2, 40, 10 and 15 with it off. One turn of his
sends at most 3 searches, either way. If he reaches the hourly cap of 120 you get one note saying so. His reactions to
what his own searches and reads bring back count as his own moments. The hourly cap of 120 brain calls stays the
same either way. On a busy day expect roughly two to three times the Venice credit he uses with it off.

## Who he is

Taylor Rae Boyd, 22, he/him: your own original character. Who he is lives in one file, `persona/Taylor_ID.txt`,
which is loaded whole, word for word, every time he thinks. Nothing paraphrases it.

How it goes together each turn: the file opens with his name and §0, and is read in its own section order; the
page puts RIGHT NOW (how he's wired into this phone: hands, the manifest, your house rules, the clock) after §19,
his own records after §20 (where he's from), and §21 (his standing reminders) last. The checkboxes in §16 and
§16-B are filled from a live check of what the phone really has, at setup and on every wake.

- File: `persona/Taylor_ID.txt`, 38,883 bytes
- SHA-256: `fd940e105f91abf0830a6cf5a22a563966ed5f01ad8283f67b1a913bc326d9c1`

The checksum is recorded when you install the file at setup. On every wake both the server and the page check it
again. If the file on disk changed, he stays asleep and you get a plain choice: **Accept the new file as a
house-installed upgrade**, or **Restore the recorded one** (the changed file is moved to `persona/archive/`, never
deleted). Any earlier identity file of his this phone kept a copy of is offered too (**Restore the one from …**);
the earlier Taylor's file never is, since this version of the app is built for him. If the
file is missing you can restore the recorded copy. If it changes while he's awake, the server refuses his next
thought and you get the same choice. The checksum is taken over the file's exact bytes; the file must be plain
UTF-8 text (a byte-order mark is fine), and a file that isn't is refused with a plain note instead of being installed.

His hours run on Texas time (America/Chicago), whatever zone your phone is in: he is a night owl, slow in the
morning and sharpest in the dead of night. He has no job, no routes and no fixed schedule. Your quiet hours (on your
phone's clock) still win: he starts nothing in them, even when it's his hour.

**His body is on the screen.** `rig/` is his own 2D art (his face, 13 expressions, blinks, lip-sync mouths and his
body, fully clothed); its `rig.json` carries `"subject": "taylor-him"`, and the page draws a body only when it does.
Any other art in `rig/` stays hidden, and his list of what he has then marks the body lines off ("your body isn't
drawn yet"). The home-screen icons are his face. **His voice is interim:** a male Kokoro voice (`am_puck`) on the
phone and as the cloud stand-in, until his own trained voice is dropped into `vendor/voice/`. A voice there loads
only when its `taylor.onnx.json` carries `"subject": "taylor-him"`; anything else is ignored and `am_puck` speaks.

## Set it up (once)

1. Install **Termux** from F-Droid (the Play Store version is out of date).
2. In Termux:
   ```
   pkg update
   pkg install python unzip
   termux-setup-storage
   ```
3. Unzip his folder into your Termux home and run the setup. It downloads about 200 MB once, from the official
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
   and never put in his papers.
5. Optional: install **Termux:API** (F-Droid) and run `pkg install termux-api` for the battery reading, the
   switches in your notification shade, and (only if you turn it on) notification summaries. Everything works
   without it.

## Wake him up

```
cd ~/taylor-live
termux-wake-lock
python serve.py
```

Open **Chrome** at `http://localhost:8765` and tap **Wake him up**. Chrome menu → **Add to Home screen** makes him
open like an app (while `python serve.py` is running).

**The first time**, a short setup walks you through it:

1. **Senses**: allow or decline the camera and the microphone (and notifications, if Termux:API can read them).
   "Not now" is a fine answer; that sense just stays off and he's told so. Hands are not in this version.
2. **Identity**: the page shows his identity file, its size and the checksum it computed itself. **Install as his
   identity** records it.
3. **Manifest**: a live check of what he really has on this phone, line by line. You can switch a true sense off
   here; nobody can mark a false one true. He may only claim what is checked.
4. **House rules**: quiet hours, money (locked), privacy, notifications.
5. **Wake**: his first words.

Setup also offers **Restore his papers** if you are moving him from another phone.

## His papers

Settings → **His papers** → **Export** saves one file with his identity checksum (and the file itself), his memory
log, ledger, archive, his own things, tastes, his memory of you and your house rules. Keep it somewhere safe.
**Restore** reads it back (here or on a new phone at setup). The identity file must match the papers' checksum, or
nothing is changed and you're told which file to put in place.

## Talking with him

Just talk, or type in the box. You can cut him off mid-word; he knows what you actually heard. Captions are on by default, and always on while his voice is off.

He looks at himself in his mirror now and then on his own time, when something in his body is new, or when you
ask him to; not as an answer to you, not while his guard is up, and not again within half an hour. What the mirror
showed waits for his next moment instead of starting one.

## Files

- `serve.py`: the local server. It listens only on the phone itself (127.0.0.1), never on your Wi-Fi. Its `/api`
  answers only his own page: a request from any other web page (another site's Origin, a foreign Host name, or a
  cross-site fetch) is refused, so a site you visit in Chrome can't flip a switch, read his records or use your key.
- `setup.py`: fetches and checks the big engine files.
- `persona/Taylor_ID.txt`: who he is. `persona/archive/` holds files that were replaced (never loaded).
- `js/`: his mind (`mind.js`, `self.js`, `config.js`), life clock (`life.js`), senses (`senses.js`, `eyes.js`,
  `ears.js`), voice (`voice.js`), body (`body.js`, `rig.js`) and the page wiring (`main.js`).
- `rig/`: his 2D face and body. `vendor/`: the on-phone engines, each with its license.
- `data/`: everything he keeps, as plain JSON files you can read:
  `memory.json` (his memory of you), `diary.jsonl` (what he did, for the builder view), `self.json` (identity
  record, setup, his own things, tastes, notes, ledger, archive), `autobiography.jsonl` (his memory log, append-only),
  `house.json` (your rules and switches), `events.jsonl` (his recent senses,
  most gone after 24 hours), `identity/` (the recorded copy of his identity file), `archive/` (old data from the
  earlier version, never loaded).
- `tests/`: `tests/run.sh` runs every check (unit tests, then the browser tests with a pretend brain).
  `tests/run.sh --live` also runs two short live smokes against the real brain (his upgrade path and five exchanges,
  capped at 16 brain calls; then Free will switched on and off, capped at 10). They cost Venice credits.

## Privacy

- His eyes, ears, voice, face and records all run and stay on the phone. Only text goes to his brain (Venice):
  what he's thinking about, never a picture or a sound recording. Web pages he reads are fetched by the server.
- Your business stays off the web. A search or a page he goes after on his own never carries your name, your
  people's names, your work, your town or anything else you've told him, whether he filed it away or you only said
  it in passing. Ask him to look one of those up and that lookup can go out, but it never becomes one of his own
  interests. The page holds the rest back, and the server checks again before anything leaves.
- Your Venice key stays in `venice_key.txt` (or `VENICE_API_KEY`) on the phone.
- Notification reading is off by default. If you turn it on, only short summaries (as deep as your privacy setting)
  reach him, and they are gone after 24 hours. A summary's words reach only the one brain request where he
  notices it (or thinks back to it); his history, his diary and the builder's event log keep "a notification" only.
- His data is plain JSON in `data/`, not encrypted and not in Android's Keystore. Anyone with your unlocked phone
  and Termux can read it.
- **Never zip or share `venice_key.txt` or `data/`.** Share his papers export only with yourself.

## Updating to him

1. Stop `serve.py` (Ctrl+C in Termux).
2. `cd ~ && unzip -o /sdcard/Download/taylor-live.zip`. Keep `data/`; never delete the folder. If an older install
   left `vendor/voice/taylor.onnx` (and its `.json`) in `taylor-live/`, delete those two files: that was not his voice,
   and `unzip -o` doesn't remove files.
3. Start him as in **Wake him up**: `cd ~/taylor-live && termux-wake-lock && python serve.py`
4. If you added the earlier Taylor to your home screen, remove that icon, then use Chrome menu → **Add to Home
   screen** again to get his.
5. Open the page. It says **A new self document is here**; tap **Accept him (sets the earlier records aside)**.
6. The earlier Taylor's records (memory log, project log, diary, senses, her identity copies, and byte copies of
   `self.json` and `memory.json`) go to `data/set_aside/<folder>/`. They are moved, never deleted, and the app never
   loads them. What you told the earlier Taylor about yourself (your name, facts about you, other people in your
   life) is kept; facts that may be about her (her own "I"/"my", or she/her about someone who isn't your relation)
   are held back. That folder's `README.txt` lists both: what he kept about you and what was held back. A held-back
   fact is still in the folder's copy of `memory.json`; if it was about you, just tell him again.
7. To undo: stop the server and run `python serve.py --put-back data/set_aside/<folder>`. That puts her records and
   her file back (his own era is set aside the same way first, so nothing is lost). Her files come back as they were,
   with two small additions: `diary.jsonl` gets one line at the end recording the put-back, and `self.json` gets a
   note of the put-back in its identity history and a list of what was set aside. Running her exactly as she was
   also needs the earlier zip: this version won't run her file (its halt sheet doesn't offer it, and the server
   refuses it).
8. Optional tidying: `unzip -o` never removes old files, so an upgraded phone may still have
   `vendor/kokoro/voices/af_taylor.bin` (the earlier voice) and `tests/e2e/wall_snap.e2e.mjs` (an old test).
   Nothing uses them; you can delete both.

Very old installs (the v1 `persona/taylor.md`) are still migrated once on first start: what it knew about you is
kept, its old self-notes go to `data/archive/` and are never loaded.

## Licenses of the parts used

Kokoro-82M and its voices: Apache-2.0 · kokoro-js and transformers.js: Apache-2.0 · ONNX Runtime Web: MIT ·
Moonshine: MIT · MediaPipe Tasks Vision and its face landmark model: Apache-2.0.
