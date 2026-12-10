# Taylor on your phone: how to install him

Taylor Rae Boyd is 22, he/him. He runs inside Chrome on an Android phone. A small server in Termux keeps his
records on the phone. His brain is Venice, so you need your own Venice key.

There are two zips. Use one of them:

- **taylor-live.zip** (about 12 MB): the app. Its setup downloads the big engine files once (about 200 MB).
- **taylor-live-full.zip** (about 136 MB): the same app with the engine files already inside. Use it if
  downloading on the phone is a problem.

Copy the zip you chose into the phone's **Download** folder. The steps below say `taylor-live.zip`. If you use the
full zip, type `taylor-live-full.zip` instead. Both unzip into the same `taylor-live` folder.

The README inside the folder (`taylor-live/README.md`) has every detail. This page is the short version.

---

## (a) A fresh install

1. Install **Termux** from F-Droid. The Play Store version is out of date.
2. Open Termux and run:
   ```
   pkg update
   pkg install python unzip
   termux-setup-storage
   ```
   Allow storage access when Android asks.
3. Unzip him and run the setup. It checks every engine file against a fingerprint and downloads whatever is
   missing. With the full zip there is nothing to download, so it only checks.
   ```
   cd ~
   unzip /sdcard/Download/taylor-live.zip
   cd taylor-live
   python setup.py
   ```
4. Put your Venice key in a file next to `serve.py`:
   ```
   nano venice_key.txt
   ```
   Paste the key on one line, then save (Ctrl+O, Enter, Ctrl+X). The key stays on the phone. It is never sent to
   the page, never logged and never put in his papers. Never share this file.
5. Start him:
   ```
   cd ~/taylor-live
   termux-wake-lock
   python serve.py
   ```
   Leave Termux running.
6. Open **Chrome** at `http://localhost:8765` and tap **Wake him up**. A short setup walks you through it:
   - **Senses**: allow or decline the camera and microphone. "Not now" is fine; that sense just stays off.
   - **Identity**: tap **Install as his identity**.
   - **Manifest**: a live check of what he really has on this phone.
   - **House rules**: quiet hours, privacy and notifications.
   - **Wake**: his first words.
7. Optional: use the Chrome menu, then **Add to Home screen**, to open him like an app (only while `serve.py` runs).
8. Optional: install **Termux:API** from F-Droid and run `pkg install termux-api`. It adds the battery reading
   and the switches in your notification shade. Everything works without it.

Next time, only step 5 and then opening the page are needed.

---

## (b) Upgrading a phone that ran the earlier Taylor

The earlier Taylor was a different character (she/her). This version is built for him. Your data stays on the phone,
and nothing is deleted.

1. Stop the server: press **Ctrl+C** in Termux.
2. **Keep `data/`.** Don't delete the `taylor-live` folder. The zip carries no data, so unzipping over it leaves
   `data/` exactly as it was.
3. Unzip the new version over the old one:
   ```
   cd ~ && unzip -o /sdcard/Download/taylor-live.zip
   ```
   If an older install left `vendor/voice/taylor.onnx` and `vendor/voice/taylor.onnx.json`, delete those two
   files. That was not his voice.
   You don't need to run `setup.py` again. The engine files haven't changed.
4. Start him the usual way:
   ```
   cd ~/taylor-live && termux-wake-lock && python serve.py
   ```
5. If you added the earlier Taylor to your home screen, remove that icon. Then use the Chrome menu, then
   **Add to Home screen**, again to get his. An old shortcut keeps the old face.
6. Open the page. You will see **"A new self document is here"**.

Free will comes up off after the upgrade. Nothing about him changes until you switch it on.

### What the Accept screen means

The page found his new identity file. The phone's records still belong to the earlier Taylor. He stays asleep until
you choose. If you're not ready, close the page and stop the server; nothing changes until you tap.

When you tap **Accept him (sets the earlier records aside)**:

- His file is recorded as the identity on this phone.
- **The earlier Taylor's records are set aside, not deleted.** They are moved into a new folder,
  `data/set_aside/<folder>/`. That covers her memory log, her project log, her diary, her recent senses, her
  identity copies, and copies of `self.json` and `memory.json` exactly as they were. The app never loads anything
  in that folder.
- **What you told her about yourself is kept** for him: your name, facts about you and the other people in your
  life.
- A few remembered facts are held back because they might be about her rather than you (her own "I" and "my", or
  "she" about someone who isn't one of your people). They are not lost: they are still in the folder's copy of
  `memory.json`. If one was really about you, just tell him again.
- The folder's `README.txt` lists what was kept about you and what was held back.

### Putting her records back

If you ever want her records back where they were:

1. Stop the server (Ctrl+C).
2. Run, with the folder name the set-aside step made:
   ```
   cd ~/taylor-live
   python serve.py --put-back data/set_aside/<folder>
   ```
3. His own records are set aside the same way first, so nothing of his is lost either. Her files come back as they
   were, with two small additions: one line at the end of her diary recording the put-back, and a note of it in
   `self.json`.

This version of the app runs only him. To run her exactly as she was, you also need the earlier zip.

### Optional tidying

`unzip -o` never removes old files. An upgraded phone may still have `vendor/kokoro/voices/af_taylor.bin` (the earlier
voice) and `tests/e2e/wall_snap.e2e.mjs` (an old test). Nothing uses them, so you can delete both.

---

## (c) What's new

**His mind.** Taylor Rae Boyd is a 22-year-old femboy man with East Texas roots. He's a night owl on Texas time:
slow in the mornings and sharpest late at night. All of him lives in one file, `persona/Taylor_ID.txt`, which is read
whole every time he thinks. The phone checks that file's fingerprint on every wake. If the file ever changes,
he stays asleep until you say so. He's built to be honest about himself:

- He only claims the senses your phone really has, and he knows when you've switched one off.
- He doesn't make up a morning, an errand or a browse his records don't show.
- He doesn't talk about notes, a ledger or listings he never kept.
- He doesn't pretend to already know your friends, your family, your places or the things you tell him about.
  He asks, or says what he makes of them.

**His body and face.** He's drawn on the screen in his own 2D art, fully clothed. He has his face, 13 expressions,
blinks, eyes that move, and a mouth that moves with his words. The home-screen icons are his face.

**His voice, for now.** He speaks with a stand-in male voice that runs on the phone. It isn't his own yet; see
below. Captions are on by default, and you can switch his voice off at any time to read him instead.

**The privacy guard.** Your business stays off the web. When he searches or opens a page on his own, it never
carries your name, the names of your people, your work, your town or anything else you've told him. That holds
even for things you only mentioned in passing, before he wrote anything down. The page holds those back, and the
server checks again before anything leaves the phone. If you ask him to look something up, that lookup can go out.
It doesn't become one of his own interests afterwards.

**A Free will switch** (Settings > Switches, off by default). With it on his time is his own: he starts things or
stays quiet, and can say no, change the subject or end a talk. Your switches, the money lock, privacy, his honesty
checks, your quiet hours and the hourly cap still hold, and he gets no new hands. It uses more of your Venice credit.

You still hold every switch in Settings (the ⋯ button): Eyes, Ears, Voice, pausing his mind, Free will, and Forget.
He can't change any of them.

---

## (d) What's not done yet

**His own voice.** His trained voice isn't finished. Until it is, he uses the stand-in male voice described above.
When his voice is ready, it comes as two files you drop into `taylor-live/vendor/voice/`: `taylor.onnx` and
`taylor.onnx.json`. The page only loads them if the `.json` file marks them as his. Any other voice file there is
ignored, and the stand-in keeps speaking. No reinstall is needed.

Also not in this version: **hands.** He can't tap, type, open apps, set alarms, send messages or buy anything on
your phone. If you ask him to, he'll tell you he can't.
