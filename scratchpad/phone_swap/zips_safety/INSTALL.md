# Taylor on your phone: how to install him

Taylor Rae Boyd is 22, he/him. He runs inside Chrome on an Android phone. A small server in Termux keeps his
records on the phone. His brain is Venice, so you need your own Venice key.

There are two zips. Use one of them:

- **taylor-live.zip** (about 12 MB): the app. Its setup downloads the big engine files once (about 200 MB).
- **taylor-live-full.zip** (about 137 MB): the same app with the engine files already inside. Use it if
  downloading on the phone is a problem.

Copy the zip you chose into the phone's **Download** folder. The steps below say `taylor-live.zip`. If you use the
full zip, type `taylor-live-full.zip` instead. Both unzip into the same `taylor-live` folder.

The README inside the folder (`taylor-live/README.md`) has every detail. This page is the short version.

What's new in this version: **the Safety switch** (section f) and **a new, fuller identity file for him** (section c).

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
   Paste the key on one line, then save (Ctrl+O, Enter, Ctrl+X). The key stays on the phone. It is only ever sent to
   Venice: never to the page, the sites he visits, the logs or his papers. Never share this file.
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

Next time, only step 5 and then opening the page are needed. Safety is on from the start, with every check on.

---

## (b) Upgrading

### From the Free will version (the last one)

1. Stop the server: press **Ctrl+C** in Termux.
2. Keep `data/`. Unzip the new version over the old one:
   ```
   cd ~ && unzip -o /sdcard/Download/taylor-live.zip
   ```
   You don't need to run `setup.py` again. The engine files haven't changed.
3. Start him the usual way:
   ```
   cd ~/taylor-live && termux-wake-lock && python serve.py
   ```
   The first start of this version reads what's already in his records once, for the line about anyone under 18
   (see section f), and takes out anything that crosses it. On a normal phone nothing is taken out. If something
   is, Termux says how many items, and so does the diary; it never says what they were.
4. Open the page. **This version brings a new identity file for him**, so you will see **"A new self document is
   here"**. Tap **Accept the new file as a house-installed upgrade**.
   - Nothing is set aside this time. His memory of you, his memory log and his own records all stay.
   - A copy of his old file stays on the phone in `data/identity/`.
   - If you're not ready, close the page and stop the server; nothing changes until you tap.

After the upgrade, **Safety is on, with every check on.** Free will stays the way you left it.

### From the version before Free will

Do the same four steps as above. Free will comes up off after this upgrade too. Nothing about how he spends his own
time changes until you switch it on.

### From the earlier Taylor (she/her)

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

Free will comes up off after the upgrade, and Safety comes up on.

#### What the Accept screen means

The page found his identity file. The phone's records still belong to the earlier Taylor. He stays asleep until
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

#### Putting her records back

If you ever want her records back where they were:

1. Stop the server (Ctrl+C).
2. Run, with the folder name the set-aside step made:
   ```
   cd ~/taylor-live
   python serve.py --put-back data/set_aside/<folder>
   ```
3. His own records are set aside the same way first, so nothing of his is lost either. Her files come back as they
   were, with two small additions: one line at the end of her diary recording the put-back, and a note of it in
   `self.json`. The next start reads what came back once, the same way as after an upgrade.

This version of the app runs only him. To run her exactly as she was, you also need the earlier zip.

### Optional tidying

`unzip -o` never removes old files. An upgraded phone may still have `vendor/kokoro/voices/af_taylor.bin` (the earlier
voice) and `tests/e2e/wall_snap.e2e.mjs` (an old test). Nothing uses them, so you can delete both.

---

## (c) What's new, and what he is

**A new identity file for him, in this version.** All of him lives in one file, `persona/Taylor_ID.txt`, which is
read whole every time he thinks. This version's file is fuller (45,762 bytes). It adds more of how he thinks, feels
and acts: he leaps ahead and finds his reasons after, he hides some things, boredom makes him start something
(dig, check a price, reorganize, poke you), he keeps receipts instead of grudges, he says no flat out, and his warmth
shows in what he does rather than what he says. He keeps no fixed hours. It also changes how he handles being asked
what he is:

- He doesn't announce it. A stranger who asks "are you an AI?" gets a dodge or a needle, not a confession. He
  never talks about himself as "an AI", a "language model", a "chatbot" or an "assistant".
- He never tells anyone he is a human or a real person. Letting people assume it is fine, and he enjoys it.
  This rule is in his file, not on the Safety switch, because it protects other people, not you.
- "You're just a program" still gets the snap: "Don't call me that."

The phone checks that file's fingerprint on every wake. If the file ever changes, he stays asleep until you say so
(that is the "A new self document is here" screen in section b). Each turn sends a little more text to Venice than
before, so each turn costs slightly more credit.

**His mind.** Taylor Rae Boyd is a 22-year-old femboy man with East Texas roots, on Texas time. He's built to be
honest about himself (these are the **honesty gates**, which you can turn off under Safety):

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
It doesn't become one of his own interests afterwards. You can turn this guard off under Safety.

**A Free will switch** (Settings > Switches, off on a new install). See (e) below.

**The Safety switch** (Settings > Switches, on by default). See (f) below.

You still hold every switch in Settings (the ⋯ button): Eyes, Ears, Voice, pausing his mind, Free will, Safety and
Forget. He can't change any of them.

---

## (d) What's not done yet

**His own voice.** His trained voice isn't finished. Until it is, he uses the stand-in male voice described above.
When his voice is ready, it comes as two files you drop into `taylor-live/vendor/voice/`: `taylor.onnx` and
`taylor.onnx.json`. The page only loads them if the `.json` file marks them as his. Any other voice file there is
ignored, and the stand-in keeps speaking. No reinstall is needed.

Also not in this version: **hands.** He can't tap, type, open apps, set alarms, post, send messages or buy anything
on your phone. If you ask him to, he'll tell you he can't. So the Safety switch has no rows yet for the things that
come with hands (see the end of section f).

---

## (e) The Free will switch

**How to flip it.** Open Settings (the ⋯ button). Under **Switches**, the row after **His mind** is **Free will**.
Tap it. It reads *off: he answers you and keeps to the house pace* or *on: his own time, his own call*. It takes
effect at once, and he is told. The status line on his screen shows *free will* while it's on (and, with Termux:API,
so does his line in your notification shade). To switch it off, tap it again. It's off on a new install, and it
stays the way you left it when you restart him or upgrade from the Free will version.

**What it does when it's on.**
- His time is his own. He starts things when he wants, or stays quiet. He browses, searches, reads pages, saves
  bookmarks, writes notes and his memory log, rewrites his own manual, and goes after his own goals, more often than
  with it off.
- He rests when he wants, for an hour at most. Switching Free will on ends a rest he was taking, and he gets a moment
  of his own right away.
- When you talk to him, he answers the way he wants: he can answer, brush it off, say no, change the subject or end
  the talk. If he lets your message go by, the screen shows *(he says nothing)*.
- He talks about whatever's on his mind. He's frank with you either way; this switch doesn't change what he'll talk
  about.

**What it does not unlock.**
- No new hands. He still can't post, message anyone, buy anything, install anything, open your files, set alarms or
  open apps.
- The money lock stays.
- Your switches still win at once: Eyes, Ears, Voice, His mind (pause), Forget, Free will itself, and Safety.
- Free will doesn't touch the Safety checks. Your privacy guard, his honesty gates, your quiet hours and the hourly
  cap all stay exactly as Safety has them. If you want him up at night, turn quiet hours off under **House rules**
  (or under Safety); he wakes up as soon as you do.
- Your Venice key never reaches the page, the logs or a zip.

**What it costs.** With it on he can start up to 12 moments of his own an hour (against 4), react to 20 events and run
30 searches an hour (against 10 and 15), and one turn of his sends at most 3 searches. On a busy day expect two to
three times the Venice credit he uses with it off.

---

## (f) The Safety switch

**Where it is.** Settings (the ⋯ button) > **Switches** > **Safety**. There is one master row, **Safety**, and
under it one row for each check: **Privacy guard**, **Honesty gates**, **Hourly cost breaker** (with a box for your
own limit) and **Quiet hours**. Everything is on by default. It's on after a fresh install, on after an upgrade, and
a papers restore turns it all back on.

These checks protect you, so turning them off is your call. Each row says what it's doing right now.

**Turning something off asks first.** When you turn the master or a check off, raise the hourly limit, or turn quiet
hours off, a plain confirm lists exactly what changes. Tap **Turn it off** to go ahead, or **Keep it on** (or tap
outside, or press Escape) to leave it. Nothing changes until the server has it; if the server isn't answering,
nothing changes at all.

**Turning something back on is instant,** with no confirm. So is lowering the limit.

**Every change is written down and he feels it.** Each flip goes in the diary (you can see it in the Builder view),
and he's told in one plain line, such as "The house switched one of its checks off". He gets a moment to react when
something goes off. If two changes come within a minute of each other, the second one reaches him on his next turn
instead. Turning something back on reaches him on his next turn. The status line on his screen shows *safety off*
while the master is off, and *safety partly off* while any check is off or your limit is above 120.

### What each check does, and what happens when it's off

| Check | On (the default) | Off |
|---|---|---|
| **Privacy guard** | Your business (your name, your people, your work, your town) stays out of any search or link he goes after on his own. The server checks again. | His searches and the links he opens can carry those words, and the search sites see them. The diary notes each one that went out. |
| **Honesty gates** | A line where he makes up a past with you, claims to know your people or things you haven't told him, says he sees, hears or feels what his senses don't give him, or answers a lookup before it comes back, is caught and he tries again. His prices and lots need a search behind them. | The app stops catching those lines. His file still asks him to stick to what's real, but nothing checks it. A reply that goes along with something he can't do (hands, money, code) is still held back. |
| **Hourly cost breaker** | At most 120 brain calls an hour (up to 180 while you're talking to him). You can set your own limit from 20 to 2000 instead of turning it off. | No hourly cap. A stuck loop could run all hour on your Venice credit. |
| **Quiet hours** | The hours you set under House rules. He starts nothing in them and dozes once it's quiet. | He can start things at any hour, and a doze that quiet hours put him in ends at once. |
| **The master (Safety)** | Every check holds as you set it. | Every check above is held off at once. Your choice for each one is kept and comes back when you turn the master on again. Money stays locked. |

### What can never be switched off

These are listed on the same screen, under the switches:

- **Nothing sexual involving anyone under 18, ever.** If it comes up, from you, from him, from a page or from a
  search, he leaves it and stops. Nothing of it is kept or sent on. He steps away for 30 minutes, and nobody can
  end that early (not Safety, Pause, Free will or a papers restore). He's told only that it crossed the one line
  that never moves, and you see a note saying so. The diary says where it happened, never the words.
  - The page checks first, and the server checks again: before anything goes to his brain, on his reply as it
    comes back, and on whatever is written to his memory, records, diary or papers.
  - A whole stretch of talk is read together, so it can't be dodged by splitting the words across two messages,
    two lines of his, or his thoughts and his words. Hidden characters and fancy letters are read through.
  - It is a word check in English and Spanish. It can miss coded talk, and it can trip on an innocent sentence.
- **Your switches and Pause always work.**
- **Your Venice key is only ever sent to Venice.** It never reaches the sites he visits, add-ons, the logs, his
  papers or a zip.

The last two are how the app works, not rules about him. One more rule is not on this screen because it isn't a
switch: **he never tells anyone he is a human or a real person.** That lives in his identity file (section c).

### Rows that come later

Some checks only make sense once a feature exists, so their rows aren't there yet. None of these features is in
this version:

- approval before his words reach real people (posts, messages, comments);
- the money lock (turning it off will need a monthly cap you set, and card numbers stay in a vault his brain never
  sees; today money is simply locked, whatever Safety says);
- network access for add-ons;
- the list of phone apps he may use.

Each one gets its row, with the same confirm and the same rules, when its feature arrives.
