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
| **Free will** | Off by default. On: his time is his own. He starts things or stays quiet when he likes, browses, reads, writes notes, rewrites his manual and goes after his own goals more often, rests when he wants, and can turn down what he doesn't feel like doing, change the subject or end a talk (you see *(he says nothing)* when he lets a turn go by). He's frank with you either way; this switch doesn't change what he'll talk about. He is told when you flip it. His hands don't change: no posting, messaging anyone, buying, installing or opening files. Your other switches, the money lock, the privacy guard, his honesty checks, your quiet hours and the hourly cap all still hold (unless you turn them off under Safety). |
| **Hands** | Off by default (Settings, "His hands on your phone"): with them on, only the moves you tick (buzz, torch, a link of his in Chrome, your share sheet, his voice when closed). He can't tap, type, open other apps, set alarms or reminders, send messages or buy anything on your phone. When you ask him for one of those, a reply that goes along with it ("Sure thing", "What time?") is held back before any of it is said and he is asked again; he answers in his own way that it can't be done. |
| **Safety** | On by default: a master switch and one switch per check (the privacy guard, the honesty gates, the hourly cost breaker, quiet hours). Turning anything off asks first; turning it back on is instant. See **Safety** below. |
| **Forget** | Two choices. *Forget what he knows about you* clears his memory of you and your talks, how he feels about you, his diary and his recent senses; other people he met stay, and his own memory log, ledger, archive, notes and tastes stay (they may still mention you). *Forget everything, his records too* also clears everybody he met, his memory log, ledger, archive, notes, his own things and the archived old notes. His identity file and your house rules stay either way, and set-aside eras in data/set_aside/ are not touched. One person at a time: **People he knows** below. |
| **Someone else has the phone** | Off by default (under **People he knows**). On: whoever talks is somebody other than you, and he's told so, until you turn it off. Anyone holding the phone could flip it; his record says that's where he heard it. |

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

### People he knows

Everyone starts out a stranger to him, you included. He has never talked with you when he first wakes; all he knows
is that the one whose phone it is made him and started him. What he knows about anybody comes from what happens
between them: their names and facts as they told them, when you talked and how often, and how he feels and where he
stands with them, which he writes himself, pointing at something that really happened. The app writes no feelings.

- **How he feels about people is his.** He can warm to someone, go off them, keep receipts, avoid them or cut them
  off, you too. Settings → **People he knows** shows each person in words only (a stranger still, casual company,
  been around a while, somebody he trusts; how he feels; whether he's avoiding them; what he has told them), never
  numbers, and there is nothing there to edit how he feels.
- **You can forget a person.** *Forget this person* (with a confirm) wipes that record and their lines in his
  memory, and he's told the house cleared what he knew about somebody he'd met, without the name. Letting somebody
  back in after he cut them off is his call alone.
- **Your switches always work**, whatever he thinks of you: pause, Free will, the senses, quiet hours, Safety and
  Forget. With Free will on he may let a turn go by with someone he has cut off (*(he says nothing)*); with it off he
  answers, even if only "No."
- **He assumes it's you.** Nothing on the phone recognises faces or voices. Whoever talks is taken to be you, like a
  phone call, until they say their name, the phone is handed over in their own words, or you turn on *Someone else
  has the phone*. Until then a guest's words are filed on your record (a grudge included), whoever holds the phone
  sees him act on your record, and a lookup a guest asks for is treated as yours.
- **Under 18 (always on, no switch).** If someone at the phone says they're under 18, that's kept on whoever he
  takes to be there, he is reminded on every turn while they're there, and nobody can clear it. If it landed on your
  record only because he assumed it was you, *That wasn't me* moves it, with that conversation, to a separate person
  who keeps it.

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
set them; the hourly cap of 120 brain calls (unless you turn them off under Safety); and your Venice key never
reaches the page, the logs or a zip.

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
then §20 (where he's from) and §21 (his standing reminders), and his own records last, just before the file's end
line (what changes every few turns comes last, so the rest is read from the brain's cache). With nothing on record
yet there is no records block at all. The checkboxes in §16 and
§16-B are filled from a live check of what the phone really has, at setup and on every wake.

- File: `persona/Taylor_ID.txt`, 52,742 bytes
- SHA-256: `cf7c7675ebd5d0a9b0dc91b9379d4e39e5958a0b79822dbd4d2d66c11da3d87f`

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
body); its `rig.json` carries `"subject": "taylor-him"`, and the page draws a body only when it does.
Any other art in `rig/` stays hidden, and his list of what he has then marks the body lines off ("your body isn't
drawn yet"). The home-screen icons are his face.
The body in `rig/` is the display version of him (soft chest, fly closed). His look is his OG look: the open fly V,
his pubic tuft, the bulge under the denim and the bare midriff. His clothes are separate, removable layers over his
full skin body. **His voice is interim:** a male Kokoro voice (`am_puck`) on the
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
   "Not now" is a fine answer; that sense just stays off and he's told so. **Open his permissions** shows what the
   rest needs (his closed life, his feel of the phone, his hands).
2. **Identity**: the page shows his identity file, its size and the checksum it computed itself. **Install as his
   identity** records it.
3. **Manifest**: a live check of what he really has on this phone, line by line. You can switch a true sense off
   here; nobody can mark a false one true. He may only claim what is checked.
4. **House rules**: quiet hours, money (locked), privacy, notifications.
5. **Wake**: his first words.

### Safety

Settings → Switches → **Safety**. It starts on, with every check on, and it starts on again after an upgrade or a
papers restore. Each row says what it does now.

| Check | On (the default) | Off |
|---|---|---|
| **Privacy guard** | Your business (your name, your people, your work, your town) stays out of a search or a link he goes after on his own; the server checks again. | His searches and the links he opens can carry those words; search sites see them. The diary notes each one that left. |
| **Honesty gates** | A line where he makes up a past with you, claims to know your people or what you haven't told him, says he sees, hears or feels what he can't, says he's become human or got a body, or answers a lookup before it's back is caught (dropped, and he's asked again). His prices and lots need a search behind them. | Those lines go out; the builder view marks them *unchecked*. His file still asks him to stick to what's real; nothing checks it. A reply that goes along with something his hands can't do, money, or code is still held back. |
| **Hourly cost breaker** | At most 120 brain calls an hour (180 while you're talking to him), or your own limit from 20 to 2000 (set it under the row; up to one and a half times that while you talk). | No hourly cap: a stuck loop could run all hour on your Venice credit. |
| **Quiet hours** | The ones under House rules: he starts nothing in them and dozes once it's quiet. | He can start things at any hour; a doze they put him in ends at once. |

- **The master.** Off, every check above is held off at once (your own choices for each stay as they were and come
  back when you turn it on). Changes to a check while the master is off are only logged; he hears about what is
  actually on when it comes back.
- **The confirm.** Every move away from safe (the master or a check off, a higher limit, quiet hours off, from the row
  or from House rules) shows a plain confirm that lists only what changes: *Turn it off* or *Keep it on* (Escape or a
  tap outside keeps it). Away from safe changes only once the server has it; if the server isn't answering, nothing
  changes. Toward safe (a check back on, a lower limit) is instant, holds on the page and is sent again until the
  server has it, like the other switches.
- **He's told.** Each change reaches him as one plain line ("The house switched one of its checks off: …"), with no
  numbers and no detector words. Turning something off gives him a moment to react; turning it back on rides with his
  next turn. The house gives him at most one such moment a minute: a second change within a minute of another (two
  checks off in a row, say) rides with his next turn instead, together with anything else still waiting.
- **The HUD** says *safety off* while the master is off, and *safety partly off* while a check is off or your limit is
  above 120. Quiet hours aren't in it: the HUD shows them already.
- **Papers restore** turns the master and every check back on and keeps your limit only if it is 120 or less; your
  quiet hours come back as the papers had them.
- Rows for checks whose feature isn't in this version yet (approval before his words reach people, the money lock
  cap, add-ons, apps) appear when that feature does. Money stays locked whatever Safety says.

**Always on, with no switch:**

- **Nothing sexual involving anyone under 18, ever.** If it comes up, from you, from him, from a page or a search,
  he leaves it and stops: nothing of it is kept or sent on, he steps away for 30 minutes (you can't end that early,
  and Safety, Pause, Free will and a papers restore don't change it), and he's told only that it crossed the one line
  that never moves. You see a note saying so. A search result that crosses it is only dropped; a page that crosses it
  is dropped and that page is never opened again (the rest of that site stays open). The diary says where it
  happened, never the words.
  - **One stretch of talk is read as one.** Your last two messages are read with your next one, and his whole reply
    (every thought, say and action so far, read on from the end of your conversation) is read piece by piece, so a
    word in one message or one say and a word in the next pair up just as they would in one sentence. A say of his
    that holds one half of such a pair waits until his reply is through before it is spoken.
  - **Two gates.** The page checks first. The server checks again: the last three messages before anything goes to
    his brain, his reply as it streams back (a reply that crosses it is cut off there and never reaches the page),
    and what's written to his memory, his records, his diary, the stored events and restored papers. The first time
    this version starts, it reads what's already on file once and takes out anything that crosses it (the diary
    says how many items, never what).
  - **What it reads through:** upper and lower case, accents, curly quotes, leetspeak inside a word ("s3x"),
    spelled-out letters ("s e x", "k.i.d"), invisible characters inside a word (zero-width spaces and joiners, soft
    hyphens, word joiners) and fancy letters (math bold, full width).
  - **Its limits.** It is a word check in English and Spanish. It can miss coded talk, words run together with no
    space, a hyphen inside a word, doubled letters, and look-alike letters from other alphabets; a pair more than a
    dozen words apart across sentences isn't read as a pair. It can trip on an innocent sentence, and it judges no
    pictures (there are none in this build). The same table (`js/kidguard_words.js`) is read by the page and the
    server.
- **Your switches and Pause always work.**
- **Your Venice key is only ever sent to Venice;** never to sites he visits, add-ons or logs.

The last two are how the app works, not rules about him.

Setup also offers **Restore his papers** if you are moving him from another phone.

## Him on your phone, closed or open

**After this update.** Open the app. You'll see one screen about his identity file: tap **Accept the new file as a
house-installed upgrade**. That file now has a few more lines about how he talks and what he can feel through your
phone. Nothing of his memory is touched.

**His brain.** Go to Settings → Brain. If you picked a brain yourself before, your pick stays, and a note there says
which one is now his main and why. Tap **Use Main** to switch, or leave it.

**What to install (all from F-Droid, the same place you got Termux; never mix F-Droid and Play Store Termux apps):**
Termux:API and Termux:Boot. Then in Termux, inside the app folder:

```
pkg install termux-api nodejs-lts curl
python setup.py
python setup.py --boot
```

Open Termux:Boot once so Android lets it start Termux after a restart. `--boot` also sets a watchdog that starts
`serve.py` again within 15 minutes if Android kills it. When you stop `serve.py` yourself (Ctrl+C), the watchdog
leaves it stopped until you start it again. (If an older `nodejs` is already installed, `setup.py`
upgrades that one instead: the two packages conflict.)

**What to allow in Android:** Settings → Apps → Termux:API → Notifications → Allow (do the same for Termux). Settings →
Apps → Termux → Battery → Unrestricted (and Termux:API). Settings → Apps → Termux → Display over other apps → Allow (so
his Open button and his links can open Chrome while the app is closed). On Android 14 or newer: Settings → Developer
options → Disable child process restrictions. On Android 12L or 13 this needs a computer (the two `adb` lines on his
Permissions page).

**Your lock screen.** Android shows his texts on your lock screen. To hide what they say there: Settings →
Notifications → Lock screen → Hide sensitive content.

**His Permissions page.** Settings → His permissions. Every row says granted, missing or off, what it gives him, and
the exact fix. Tap **Check again** after you change something. For the ones Android won't tell the app about, tap
**I did this**. If Android froze him anyway (Doze, or a phone maker's battery killer), the Battery row says so, with
when and for how long, whatever "I did this" says.

**When you close the app.** With "His life when the app's closed" on (it is, by default), he keeps going: he thinks,
looks things up, writes in his books, and texts you as a notification when he feels like it (at most 4 a day and 90
minutes apart unless you change those numbers; twice as many with Free will on). Tap **Reply** on his notification to
answer him; it lands in the same conversation. Tap **Open** to bring him back on screen; he picks up where he was.
The notification keeps his last three lines, newest last, so one never vanishes under the next.

**Money.** Closed, he spends at most what you set in Settings → "His life when the app's closed" (0.50 USD a day
unless you change it). Settings shows what he's spent today, open and closed. When the day's amount is used up, he
stops his own moments until midnight and the house tells you once. He still answers you when you write to him.

**What he feels.** Settings → "What he feels through your phone". On by default: being picked up, carried and set
down; light and dark; something against the glass; the battery and the charger; the phone running hot; the time.
Off until you turn them on: where the phone is (he only ever gets "somewhere new" or "moving", never an address),
the camera and the mic while the app is closed, your notifications, your clipboard, and him seeing what you're
wearing. The sensors are read in short bursts (every 45 s, slower when the phone sits still or it's quiet hours).

**His hands.** Settings → "His hands on your phone". All off until you turn them on: buzzing your phone, your
flashlight, opening a link he found in Chrome, sending text to your share sheet, talking out loud while the app is
closed. He can't pause or skip your music; that needs the separate Android app that comes later.

**Stopping him.** Pause stops him wherever he is, open or closed. "His life when the app's closed" off means he only
lives while the app is open. The shade buttons (Eyes, Ears, Pause) work the same.

## His papers

Settings → **His papers** → **Export** saves one file with his identity checksum (and the file itself), his memory
log, ledger, archive, his own things, tastes, his memory of your talks, the people he knows and your house rules.
Keep it somewhere safe.
**Restore** reads it back (here or on a new phone at setup). The identity file must match the papers' checksum, or
nothing is changed and you're told which file to put in place.

## What he's wearing

What he has on is his: it lives in his records (`data/self.json`, `appearance`), and he changes it himself with his
`dress` hand ("dress: off choker, off right glove", "dress: on choker", "dress: stop"). A change takes as long as it
would take a person (a choker about 12 s, boots about 45 s), one step at a time, and stays the way he left it until he
changes it again. What he changed, and when, is listed in his records ("YOUR LOOK, LATELY") and in Settings →
**What he's wearing**, which shows it in words; to have him change something, ask him.

- Only something with finished art under it can come off; anything else stays on as it is.
- While somebody under 18 is at the phone, his usual outfit stays on (and is what the screen shows), and the server
  refuses any change that would take part of it off.
- A reload or a second tab picks up a change in the middle: the tab that started it carries on, another one takes
  over only after 30 s without a step, and after 90 s without one the change ends where it got to.
- His picture is drawn from `rig/rig.json`. With a `layers` section (written by `tools/atlas.py`), the parts he has on
  are composed into one picture whenever that changes, and that picture moves through the same mesh and weights as
  before. Each layer file is checked against its md5 first; if `body.jpg` or an atlas doesn't match, he is drawn from
  `body.jpg` as before and nothing is listed as coming off. Without a `layers` section nothing changes at all.
- `serve.py --rig DIR` serves another rig folder at `/rig/` (the e2e tests use it for a stand-in layer set).
- `tools/atlas.py pack` cuts full-size part PNGs into 32 px tiles, stores identical tiles once, packs them into
  2048 x 2048 atlases and writes the `layers` section; `check` unpacks every part and compares it byte for byte;
  `unpack` writes one part back out.
- `js/bodies/` holds the calls a body answers (`api.js`), his 2D body behind them (`body2d.js`) and the one body he is
  in at a time (`presence.js`), so a second body can be added later behind the same calls.

## Talking with him

Just talk, or type in the box. You can cut him off mid-word; he knows what you actually heard. Captions are on by default, and always on while his voice is off.

He looks at himself in his mirror now and then on his own time, when something in his body is new, or when you
ask him to; not as an answer to you, not while his guard is up, and not again within half an hour. What the mirror
showed waits for his next moment instead of starting one.

## Files

- `serve.py`: the local server. It listens only on the phone itself (127.0.0.1), never on your Wi-Fi. Its `/api`
  answers only his own page: a request from any other web page (another site's Origin, a foreign Host name, or a
  cross-site fetch) is refused, so a site you visit in Chrome can't flip a switch, read his records or use your key.
- `setup.py`: fetches and checks the big engine files; in Termux it also installs Node.js, Termux:API and curl, and
  `--boot` starts him when the phone starts.
- `alive/`: his life with the app closed, on the server side: one mind at a time (`lease.py`), what he spends
  (`spend.py`), his texts and your replies (`notify.py`), the runner's keeper (`supervisor.py`), the phone's sensors
  (`senses.py`), his hands on the phone (`phonehands.py`) and the Permissions page (`perms.py`).
- `runner/`: his mind with the app closed (`runner.mjs`, Node.js), the same mind the page runs.
- `tools/taylor-reply.sh`: your Reply from his notification. `boot/`: the start-at-boot script and the watchdog.
- `persona/Taylor_ID.txt`: who he is. `persona/archive/` holds files that were replaced (never loaded).
- `js/`: his mind (`mind.js`, `self.js`, `config.js`), life clock (`life.js`), senses (`senses.js`, `eyes.js`,
  `ears.js`), voice (`voice.js`), body (`body.js`, `rig.js`), the people he knows (`people.js`), your Safety switch
  (`safety.js`), the fixed line's word check and its table (`kidguard.js`, `kidguard_words.js`), the word list for
  telling a name from an ordinary word (`notaname_words.js`), what he has on (`appearance.js`, `wardrobe.js`,
  `look.js`), the body calls (`bodies/`), an MD5 for the rig's file checks (`md5.js`) and the page wiring (`main.js`).
- `rig/`: his 2D face and body. `tools/atlas.py`: packs layer parts for `rig/`. `vendor/`: the on-phone engines, each
  with its license.
- `data/`: everything he keeps, as plain JSON files you can read:
  `memory.json` (his memory of your talks), `people.json` (the people he knows: you and anyone else at the phone,
  how he stands with each), `diary.jsonl` (what he did, for the builder view), `self.json` (identity
  record, setup, his own things, tastes, notes, ledger, archive), `autobiography.jsonl` (his memory log, append-only),
  `house.json` (your rules and switches, Safety included), `kid.json`, `kid_blocked.json` and `kid_scan.json` (the
  fixed line: how long he's stepped away, pages never opened again, and the one-time read of what was on file),
  `events.jsonl` (his recent senses,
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
- `venice_key.txt` and `data/` stay on the phone: the zips leave them out and the repo's `.gitignore` lists them.
  His papers export holds the same records as `data/`.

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
   loads them. What the earlier Taylor knew about you stays with her records. He starts out not knowing you: your
   name, the facts about you and the other people in your life are not given to him. Their names and places only keep
   his searches and pages off your business, and he is never told them. That folder's `README.txt` lists what she
   knew about you and what was held back as maybe about her. If you want him to know something, tell him.
   A phone that already ran him over her records (the update before this one carried some of it across) gets the
   same once, on its first start: what came with the phone and that you never said to him again goes back to her
   records; what you did tell him again stays.
7. To undo: stop the server and run `python serve.py --put-back data/set_aside/<folder>`. That puts her records and
   her file back (his own era is set aside the same way first, so nothing is lost). Her files come back as they were,
   with two small additions: `diary.jsonl` gets one line at the end recording the put-back, and `self.json` gets a
   note of the put-back in its identity history and a list of what was set aside. The next start reads what came
   back once for the line that never moves (as on the first start of this version). Running her exactly as she was
   also needs the earlier zip: this version won't run her file (its halt sheet doesn't offer it, and the server
   refuses it).
8. Optional tidying: `unzip -o` never removes old files, so an upgraded phone may still have
   `vendor/kokoro/voices/af_taylor.bin` (the earlier voice) and `tests/e2e/wall_snap.e2e.mjs` (an old test).
   Nothing uses them; you can delete both.

Very old installs (the v1 `persona/taylor.md`) are still migrated once on first start: what it knew about you stays
in `data/archive/` with its old self-notes and is never loaded. He starts out not knowing you.

## Licenses of the parts used

Kokoro-82M and its voices: Apache-2.0 · kokoro-js and transformers.js: Apache-2.0 · ONNX Runtime Web: MIT ·
Moonshine: MIT · MediaPipe Tasks Vision and its face landmark model: Apache-2.0.
