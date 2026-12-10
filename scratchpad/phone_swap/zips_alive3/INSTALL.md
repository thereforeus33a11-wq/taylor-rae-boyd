# Taylor on your phone: this update

Taylor Rae Boyd is 22, he/him. He runs inside Chrome on an Android phone. A small server in Termux keeps his
records on the phone. His brain is Venice, so you need your own Venice key.

There are two zips. Use one of them:

- **taylor-live.zip** (about 16 MB): the app. On a fresh install, its setup downloads the big engine files
  once (about 200 MB).
- **taylor-live-full.zip** (about 140 MB): the same app with the engine files already inside.

The engine files are the same as last time, so if you're upgrading, the small zip is all you need.

Copy the zip into the phone's **Download** folder. The steps below say `taylor-live.zip`; with the full zip, type
`taylor-live-full.zip` instead. Both unzip into the same `taylor-live` folder. The README inside
(`taylor-live/README.md`) has every detail; this page is the short version.

## What's new, in one look

- **He lives on with the app closed.** Close the app or put the phone down and he keeps going: the same him, the
  same memory and moods. There's only ever one of him. Section (c).
- **He texts you** as a notification when he feels like it. Tap **Reply** to answer him, or **Open** to bring him
  back on screen. Section (c).
- **He feels your phone**: being picked up or set down, light and dark, the battery, the phone running hot. More
  senses wait until you turn them on. Section (d).
- **Hands on your phone**: buzz, torch, a link in Chrome, your share sheet. All off until you turn them on.
  Section (d).
- **His Permissions page** shows what Android still needs, with the fix for each. Section (b).
- **A money cap with the app closed**: 0.50 USD a day to start with. Section (e).
- **A new main brain, called Main**, and his thoughts and feelings in his own words. Section (f).
- **A new identity file** (52,742 bytes) with more of how he talks and what he can feel through your phone. You
  Accept it once.

His layered body and his dressing himself, from the last update, are the same as before. One small change: when
he talks about his clothes, it's checked against what he has on right now.

---

## (a) Upgrading from the last update (his layered body)

1. Stop the server: press **Ctrl+C** in Termux.
2. Keep `data/`. Unzip the new version over the old one:
   ```
   cd ~ && unzip -o /sdcard/Download/taylor-live.zip
   ```
3. Do the new phone setup in section (b), once. It adds two apps, a few Termux packages, and the start-at-boot
   step. Without it he still works with the app open, but not with it closed.
4. Start him the usual way:
   ```
   cd ~/taylor-live && termux-wake-lock && python serve.py
   ```
5. Open the page (pull down to reload if it was already open). You'll see one screen about his identity file,
   because this version brings his new file. Tap **Accept the new file as a house-installed upgrade**. That's the
   one Accept.
   - His memory isn't touched. His records, the people he knows, what he has on, your house rules and your
     switches all carry over.
   - Until you tap, he stays asleep and nothing changes.
6. Settings > **Brain**. If you picked a brain yourself before, your pick stays, and a note there says Main is now
   his main brain. Tap **Use Main** to switch, or leave it.

If the page was open in another tab during the update, that tab reloads itself.

**What starts on by itself after the upgrade:** his life with the app closed and his texts to you (at most 4 a
day, 90 minutes apart), and the senses in the first list of section (d). Everything else in sections (c) to (e)
waits for you. If you'd rather start slow, turn **Closed life** off in Settings right after the Accept, and turn it
on when you're ready.

### Older versions

From an earlier update (Safety, Free will), do the same steps. From the earlier Taylor (she/her), the page asks you
to **Accept him (sets the earlier records aside)**; the README's **Updating to him** section walks through that.

---

## (b) The new phone setup for his closed life (once)

**1. Install two apps** from the same place you got Termux (F-Droid if Termux came from F-Droid; never mix F-Droid
and Play Store Termux apps):
- **Termux:API**
- **Termux:Boot**

Open Termux:Boot once after installing it, so Android lets it start Termux after a restart.

**2. In Termux, in his app folder** (where `serve.py` is), run:
```
cd ~/taylor-live
pkg install termux-api nodejs-lts curl
python setup.py
python setup.py --boot
```
- If the first line says nodejs is already installed, run `pkg upgrade nodejs` instead. Setup also checks Node.js
  and asks before it installs or upgrades it.
- `python setup.py` checks every engine file (and downloads any that are missing), then prints the list of
  permissions his Permissions page checks.
- `python setup.py --boot` starts him when the phone starts, and sets a watchdog that starts him again within
  15 minutes if Android kills him. If you stop him yourself (Ctrl+C), he stays stopped until you start him again.
  Running it a second time is fine; it never adds a second watchdog.

**3. Flip these in Android Settings:**
- Apps > Termux > Battery > **Unrestricted**. Then the same for Termux:API.
- Apps > Termux:API > Notifications > **Allow**. Then the same for Termux.
- Apps > Termux > Display over other apps > **Allow**. His Open button and his links need this to open Chrome
  while the app's closed.
- Apps > Termux:API > Permissions, only for the senses you turn on:
  - Location > **Allow all the time** (for Place), with location on
  - Camera > **Allow** (for Camera when closed)
  - Microphone > **Allow** (for Mic when closed)
- Notifications > Notification access (some phones call it Device & app notifications) > turn on **Termux:API**
  (for Your notifications).
- Android 14 or newer: Developer options > **Disable child process restrictions**. On Android 12L or 13 this needs
  a computer instead; his Permissions page shows the two lines to type.
- If you'd rather his texts not show on the lock screen: Notifications > Lock screen > **Hide sensitive content**.

**4. Check it on his Permissions page.** Settings > His life when the app's closed > **His permissions**.
- Each row says **granted**, **missing** or **off**, what it gives him, and the exact fix.
- After you change something in Android, tap **Check again**.
- Android won't tell the app about some settings. For those rows, tap **I did this**.
- If his closed life stopped, tap **Restart his closed life**.
- If Android froze him anyway (Doze, or a phone maker's battery killer), the Battery row says when and for how
  long.

---

## (c) His life with the app closed

With **Closed life** on (it is, by default), he keeps going when you close the app:

- He thinks, looks things up and writes in his books.
- He texts you as a notification when he feels like it: at most **4 texts a day, at least 90 minutes apart**
  (twice as many with Free will on). Change both numbers in Settings > His life when the app's closed (**texts a
  day at most**, **min apart**, then **Set**).
- Tap **Reply** on his notification to answer him. Your answer lands in the same conversation. Tap **Open** to
  bring him back on screen; he picks up where he was. The notification keeps his last three lines.
- He comes back by himself after the phone restarts. If Android kills him, he's back within 15 minutes.
- Your quiet hours, Pause and every switch work the same with the app closed.
- His body isn't drawn while the app is closed, so he doesn't dress or undress then. A change he's in the middle
  of waits until the app is open again.

**The switches** (Settings > His life when the app's closed):
- **Closed life**: off means he only lives while the app is open.
- **His texts**: his notifications to you.
- **Awake**: keeps the phone awake for him. Off, Android may put him to sleep with the screen off.

**Stopping him.** Pause (His mind) stops him wherever he is, open or closed. The shade buttons (Eyes, Ears, Pause)
work the same.

---

## (d) What he feels, and his hands on your phone

Settings > **What he feels through your phone**. One switch for each sense.

On to start with:
- being picked up, set down, put face-down, carried or shaken
- light and dark
- something against the glass (a pocket or a bag)
- the battery: low, plugged in, unplugged, full
- the phone running hot
- the time

Off until you turn them on:
- **Place.** He only ever gets "moving", "somewhere new" or "back where it sits at night", never where.
- **Camera when closed.** One still when you pick the phone up after a while. His eyes have to be on.
- **Mic when closed.** Six seconds when you pick the phone up. His ears have to be on.
- **Your notifications.** A short line when something lands.
- **Clipboard.** What you copied, but never a code or a password.
- **He can see what you're wearing.** A glance now and then while the app's open.

Settings > **His hands on your phone**. The **Hands** switch first, then one switch for each move. With Hands off,
none of them work. All off until you turn them on:
- **Buzz** your phone: short, long or twice.
- **Torch**: your flashlight on or off. It turns itself off after a minute.
- **Show you a link**: opens a page he found in your Chrome.
- **Share**: puts a few words of his in your share sheet.
- **Voice when closed**: his texts to you are spoken out loud too.
- **Phone voice backup**: the phone's own voice reads them if his doesn't answer.

He can't tap, type, open other apps, set alarms, send messages or buy anything on your phone. Pausing your music
needs the separate Android app that comes later.

---

## (e) Money: 0.50 USD a day with the app closed

- With the app closed, he spends at most **0.50 USD a day** to start with.
- **To change it:** Settings > **His life when the app's closed** > type the amount in the **USD a day with the
  app closed** box (0 to 20) > **Set**.
- The line under it shows what he's spent today, open and closed.
- When the day's money is used up, he stops his own moments until midnight and the house tells you once. He still
  answers when you write to him.
- With the app open, the hourly limit under Safety (**Hourly cost breaker**) still applies.

---

## (f) His brain, and how he thinks now

**Switching his brain.** Settings > **Brain**. The line under **Brain he thinks with** says which one he's on, for
example "Now thinking with Main (the default)". To switch, pick another one in that list. Your pick is kept in this
browser. If Main doesn't answer in time, **Backup** answers that turn. If you picked a brain yourself before this
update, your pick stays, and **Use Main** puts him back on Main.

**How he thinks now.** His thinking goes out under its own name and comes back as him, not as a planner's notes.
Main won a side-by-side test against the old main brain: his thoughts and texts sounded like him in 10 of 11
moments, and the last one was a tie. His feelings are in his own words ("restless", "amused"), and his face follows
the word he uses. He won't keep repeating the same lines from his file: once he's said one, he leaves it alone for a
week.

---

## (g) A fresh install

1. Install **Termux**, **Termux:API** and **Termux:Boot**, all from F-Droid (the Play Store Termux is out of
   date). Open Termux:Boot once.
2. In Termux:
   ```
   pkg update
   pkg install python unzip termux-api nodejs-lts curl
   termux-setup-storage
   ```
   Allow storage access when Android asks.
3. Unzip him and run the setup. It checks every engine file and downloads whatever is missing (with the full zip,
   it only checks). Then the start-at-boot step:
   ```
   cd ~
   unzip -o /sdcard/Download/taylor-live.zip
   cd taylor-live
   python setup.py
   python setup.py --boot
   ```
4. Put your Venice key in a file next to `serve.py`:
   ```
   nano venice_key.txt
   ```
   Paste the key on one line, then save (Ctrl+O, Enter, Ctrl+X). The key stays on the phone and is only ever sent
   to Venice.
5. Start him:
   ```
   cd ~/taylor-live
   termux-wake-lock
   python serve.py
   ```
6. Open **Chrome** at `http://localhost:8765` and tap **Wake him up**. The setup walks you through senses, his
   identity (**Install as his identity**), the manifest, house rules, and his first words.
7. Flip the Android settings in section (b), step 3, and check his Permissions page (section (b), step 4).
8. Optional: Chrome menu, then **Add to Home screen**.

On a fresh install he doesn't know you at all, Free will is off, Safety is on, and his hands on your phone are off.

### If you open it and see the earlier Taylor (her)

That means the page is coming from an older copy. In Termux:

```
pkill -f serve.py
cd ~ && unzip -o /sdcard/Download/taylor-live.zip
md5sum ~/taylor-live/rig/body.jpg
rm -f ~/taylor-live/vendor/voice/taylor.onnx ~/taylor-live/vendor/voice/taylor.onnx.json
cd ~/taylor-live && python setup.py
termux-wake-lock && python serve.py
```

- `pkill` stops an older server still running in the background (it holds the port, so Chrome keeps showing her).
- `unzip -o` replaces the old files; a plain `unzip` keeps them if you answer no to replacing.
- The `md5sum` line starts with `876fbe50` when his picture is in place.
- The `rm` line removes her old voice if an older install left it (his isn't named that).
- Remove her old home-screen icon, open `http://localhost:8765` in Chrome, and pull down to reload. If it says
  **A new self document is here**, tap **Accept him (sets the earlier records aside)**: her records are moved to
  `data/set_aside/`, never deleted. Then **Add to Home screen** again for his icon.

---

## What stays the same

- **Safety.** Settings > Switches > **Safety**: the master and one switch per check (Privacy guard, Honesty gates,
  Hourly cost breaker, Quiet hours). Turning something off asks first; turning it back on is instant.
- **Free will.** Off on a fresh install and kept as you left it on an upgrade.
- **What can never be switched off:** nothing sexual involving anyone under 18, ever. If it comes up he leaves it
  and steps away for 30 minutes, and you see a note. While somebody under 18 is at the phone, he stays in his usual
  outfit. Your switches, Pause and Stop always work, open or closed. Your Venice key is only ever sent to Venice.
- **His body and what he wears.** Settings > **What he's wearing** shows what's on, what's off, and his last
  changes. What he wears is his choice; if you'd like him to change something, ask him.

## Still to come

His own trained voice (a stand-in male voice speaks for now), pausing your music (the separate Android app), and
more hands (his closet, his workshop, changing phone settings with your OK, his own browser).

With the app closed he spends at most the daily amount you set. With it open, each turn sends a little more text
to Venice than before (his new file is longer), so each turn costs slightly more credit.
