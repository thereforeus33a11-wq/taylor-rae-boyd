# Taylor: alive with the app closed, and thinking in his own words

## How he thinks and talks now

- His thoughts are his again. Before, the brain treated his thinking as its own scratch notes, so it came back sounding
  like a planner. Now his thinking goes out under its own name and comes back as him.
- He has a new main brain, called **Main** in Settings. It won a side-by-side test against the old one: his thoughts
  and texts sounded like him in 10 of 11 moments, and the last one was a tie.
- His feelings are in his own words ("restless", "amused", "pleased with myself"), not picked from a list. His face
  follows whatever word he uses.
- His file has more of how he talks: the East Texas rhythm in every message, his generation's way of saying things,
  and his vanity about the hips, the jeans, the nails and the choker, not only the fringe.
- He won't keep repeating the same lines from his file. Once he's said a line, he leaves it alone for a week.
- When he gets the urge to do something on his own, it reaches him as his own want ("You want your mirror"), not as a
  label.
- If he thinks he found or did something, it has to be real. Made-up finds don't go into his memory.

Three of his thoughts, before and after:

1. You say "hey what you doing"
   - Before: *"just back from a search. nothing good. looking at the screen, looking at them. i'll tell them i'm working."*
   - Now: *"late for them to be poking at me. nothing's on the fire, which is its own problem. "what you doing" is the
     laziest open there is and I'm not about to answer it straight."*
2. Your wifi keeps dropping
   - Before: *"i'm not a technician, but i'm not gonna let them sit there being annoyed without a guess ... i hope they
     don't expect me to fix it for them."*
   - Now: *"router's probably sitting on top of a microwave or a cordless phone base, or somebody's got a
     two-decade-old one that's dying. and they're looking away like the router's already lost."*
3. You tell him you lost your job
   - Before: *"lost a job, not a limb. i wonder if they've even eaten ... they're being quiet, so i'll be direct."*
   - Now: *"hell. and they lead with it flat like that. no "guess what," no story, just the fact. that's somebody who's
     been sitting on it a while before they could type it."*

## With the app closed

Close the app or put the phone down and he keeps going on your phone. It's the same him, with the same memory and
moods. There's only ever one of him: when you open the app, he comes back on screen and picks up where he was.

- He thinks, looks things up and writes in his books.
- When he feels like it, he texts you as a notification. That's up to 4 texts a day, at least 90 minutes apart (twice
  as many with Free will on). You can change both numbers. Two he sent in testing:
  - *"You've got me shut in here like a coat in a closet. / Come open up. / I'm bored and I'm not doing it quietly."*
  - At 3 AM: *"Hey. / You awake. / I've been up all night on a collar / and it's still not right / so either talk to me
    or / tell me it's ugly and I'll re-cut it"*
- Tap **Reply** on his notification to answer him. Your answer lands in the same conversation. Tap **Open** to bring
  him on screen. The notification keeps his last three lines.
- He comes back by himself after the phone restarts. If Android kills him, he's back within 15 minutes. If you stop
  him yourself (Ctrl+C in Termux), he stays stopped until you start him again.
- Your quiet hours, Pause and every switch work the same with the app closed.

## What he feels through your phone

These are on to start with:
- being picked up, set down, put face-down, carried or shaken
- light and dark
- something against the glass (a pocket or a bag)
- the battery: low, plugged in, unplugged, full
- the phone running hot
- the time

These are off until you turn them on:
- **Place.** He only ever gets "moving", "somewhere new" or "back where it sits at night", never where.
- **Camera when closed.** One still when you pick the phone up after a while. His eyes have to be on.
- **Mic when closed.** Six seconds when you pick the phone up. His ears have to be on.
- **Your notifications.** A short line when something lands.
- **Clipboard.** What you copied, but never a code or a password.
- **He can see what you're wearing.** A glance now and then while the app's open.

## What he can do on your phone

Everything here is off until you turn it on:
- **Buzz** your phone: short, long or twice.
- **Torch**: your flashlight on or off. It turns itself off after a minute.
- **Show you a link**: opens a page he found in your Chrome.
- **Share**: puts a few words of his in your share sheet.
- **Voice when closed**: his texts to you are spoken out loud too.
- **Phone voice backup**: the phone's own voice reads them if his doesn't answer.

Pausing your music needs the separate Android app that comes later. His closet, his workshop, changing phone settings
with your OK and his own browser are being built in the hands update.

## Setting it up on the phone

**1. Install two apps** from the same place you got Termux (F-Droid if Termux came from F-Droid):
- **Termux:API**
- **Termux:Boot**

Open Termux:Boot once after installing it.

**2. Flip these in Android Settings:**
- Apps → Termux → Battery → **Unrestricted**. Then the same for Termux:API.
- Apps → Termux:API → Notifications → **Allow**. Then the same for Termux.
- Apps → Termux → Display over other apps → **Allow**. His Open button and his links need this to open Chrome while the
  app's closed.
- Apps → Termux:API → Permissions, only for the senses you turn on:
  - Location → **Allow all the time** (for Place), with location on
  - Camera → **Allow** (for Camera when closed)
  - Microphone → **Allow** (for Mic when closed)
- Notifications → Notification access (some phones call it Device & app notifications) → turn on **Termux:API** (for
  Your notifications).
- Android 14 or newer: Developer options → **Disable child process restrictions**. On Android 12L or 13 this needs a
  computer instead. His Permissions page shows the two lines to type.
- If you'd rather his texts not show on the lock screen: Notifications → Lock screen → Hide sensitive content.

**3. In Termux, in his app folder** (where serve.py is), run:

```
pkg install termux-api nodejs-lts curl
python setup.py
python setup.py --boot
python serve.py
```

If the first line says nodejs is already installed, run `pkg upgrade nodejs` instead. Setup also checks Node.js and
asks before it installs or upgrades it.

**4. Open the app in Chrome** at http://localhost:8765. You'll see one screen about his file. Tap **Accept the new file
as a house-installed upgrade**. His memory isn't touched.

## Turning each sense and hand on or off

Everything is in **Settings**:
- **His life when the app's closed**
  - **Closed life**: he lives on with the app closed. Off means he only lives while the app is open.
  - **His texts**: his notifications to you.
  - **Awake**: keeps the phone awake for him.
  - The boxes for the money a day, texts a day and minutes between texts.
- **What he feels through your phone**: one switch for each sense above.
- **His hands on your phone**: the **Hands** switch first, then one switch for each move. With Hands off, none of the
  moves work.
- **Switches** (at the top): Eyes, He can see what you're wearing, Ears, Voice, His mind (Pause), Free will, Safety.

To open his **Permissions page**, tap the **His permissions** button under "His life when the app's closed".
- Each row says **granted**, **missing** or **off**, what it gives him, and the exact fix.
- After you change something in Android, tap **Check again**.
- Android won't tell the app about some settings. For those rows, tap **I did this**.
- If his closed life stopped, tap **Restart his closed life**.
- If Android froze him anyway, the Battery row says when and for how long.

## Money

- With the app closed, he spends at most **0.50 USD a day** to start with.
- To change it: Settings → His life when the app's closed → type the amount in the **USD a day with the app closed**
  box (0 to 20) → **Set**.
- The line under it shows what he's spent today, open and closed.
- When the day's money is used up, he stops his own moments until midnight and the house tells you once. He still
  answers when you write to him.
- With the app open, the hourly limit under Safety (Hourly cost breaker) still applies.

## Which brain he's using

Go to Settings → **Brain**. The line under "Brain he thinks with" says which one he's on, for example "Now thinking
with Main (the default)".
- If you picked a brain yourself before this update, your pick stays. A note there says Main is now his main brain, and
  you can tap **Use Main** to switch.
- If Main doesn't answer in time, **Backup** answers that turn.
