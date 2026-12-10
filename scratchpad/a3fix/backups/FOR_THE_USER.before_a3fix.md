# Taylor: alive with the app closed, now together with his layered body

This update puts two pieces of work together: his layered body (he dresses himself) and his life with the app
closed (plus thinking in his own words). Both are in the app now, and nothing of either was dropped. The zips for
your phone are in the zips folder (`phone_swap/zips_alive3`), with `INSTALL.md` next to them.

The app copy here is updated and checked: 1,165 tests, and the only failure is a known one that trips because of
the pretend key used in testing (the same test passes with no key). No brain calls were made and nothing was spent.

## What changed for him

- **His thoughts are his again.** Before, the brain treated his thinking as its own scratch notes, so it came back
  sounding like a planner. Now his thinking goes out under its own name and comes back as him.
- **A new main brain, called Main.** It won a side-by-side test against the old one: his thoughts and texts sounded
  like him in 10 of 11 moments, and the last one was a tie.
- **His feelings are in his own words** ("restless", "amused", "pleased with myself"), and his face follows the word
  he uses.
- **His file has more of how he talks:** the East Texas rhythm, his generation's way of saying things, and his
  vanity about the hips, the jeans, the nails and the choker. Once he's said a line from his file, he leaves it
  alone for a week.
- **His urges reach him as his own wants** ("You want your mirror"), and a find he made up never goes into his
  memory.
- **He lives on with the app closed.** The same him, with the same memory and moods, and only ever one of him. He
  thinks, looks things up, writes in his books, and texts you when he feels like it (at most 4 a day, 90 minutes
  apart). Tap **Reply** to answer him, **Open** to bring him back on screen.
- **He feels your phone:** being picked up or set down, light and dark, the battery, the phone running hot, the
  time. Place, the camera and mic when closed, your notifications, your clipboard and seeing what you're wearing
  stay off until you turn them on.
- **Hands on your phone** (buzz, torch, a link in Chrome, your share sheet, his texts read out loud): all off until
  you turn them on.
- **His body and what he wears** work as before while the app is open. With the app closed his body isn't drawn, so
  he doesn't dress or undress then; a change he's in the middle of waits until you open the app.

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

## What you have to do on the phone

`INSTALL.md` has every step. In short:

1. Stop the server (Ctrl+C in Termux), copy `taylor-live.zip` to Download, and unzip it over the old folder:
   `cd ~ && unzip -o /sdcard/Download/taylor-live.zip`. Keep `data/`.
2. Install **Termux:API** and **Termux:Boot** from F-Droid. Open Termux:Boot once.
3. In Termux, in `~/taylor-live`: `pkg install termux-api nodejs-lts curl`, then `python setup.py`, then
   `python setup.py --boot`.
4. In Android Settings: Termux and Termux:API on **Unrestricted** battery, notifications allowed for both, Termux
   allowed to **Display over other apps**, and (Android 14 or newer) **Disable child process restrictions** in
   Developer options.
5. Start him (`cd ~/taylor-live && termux-wake-lock && python serve.py`), open the page, and tap **Accept the new file
   as a house-installed upgrade** once. His memory isn't touched.
6. Open Settings > His life when the app's closed > **His permissions** and fix anything that says **missing**.
7. Your choices, any time:
   - Money with the app closed: **0.50 USD a day** to start. Change it in Settings > His life when the app's closed >
     **USD a day with the app closed** > **Set**.
   - His brain: Settings > **Brain**. If you picked one yourself before, your pick stays; tap **Use Main** to move him
     to Main.
   - Senses and hands: turn on the ones you want, one switch each.

Everything that keeps him safe is unchanged: nothing sexual involving anyone under 18, ever (no switch); while
somebody under 18 is at the phone he stays in his usual outfit; your switches, Pause and quiet hours work the same
with the app open or closed; Safety and Free will are where you left them.

## What can only be checked on your real phone

Everything here was tested with a pretend phone and a pretend brain, and no money was spent. These need your phone:

- **Start at boot and the watchdog.** Restart the phone and see that he comes back by himself. Some phone makers
  stop Termux:Boot or delay the 15-minute watchdog.
- **Staying alive with the screen off.** Whether your phone's battery saver still freezes Termux after
  **Unrestricted**. If it does, the Battery row on his Permissions page says when and for how long.
- **His texts.** That they show up, that **Reply** puts your answer in the conversation, and that **Open** brings
  Chrome up from a closed app (this needs Display over other apps).
- **The sensors.** Which ones your phone has (light, proximity, motion, battery temperature) and whether being
  picked up and set down reads right.
- **Camera, mic and clipboard with the app closed.** Android limits these for apps in the background, so they may
  not work on every phone even when they're switched on and allowed.
- **Place.** It needs location on and **Allow all the time** for Termux:API.
- **His hands.** That buzz, the torch, a link in Chrome, the share sheet and his texts read out loud work on your
  phone.
- **Node.js in Termux.** That `pkg install nodejs-lts` (or `pkg upgrade nodejs`) works and his closed life starts.
- **Main, for real.** The before and after thoughts above came from the earlier test; this update made no brain
  calls. Watch his first few thoughts and texts.
- **What he spends.** Compare the day's spend line in Settings with your Venice account after a day or two.
- **His body on the phone,** drawn while his closed life runs in the background, and handing over smoothly when you
  open and close the app.

## Three small things to know

- While the app is closed he doesn't dress or undress, because his body isn't drawn then. A change he's in the
  middle of picks up again when you open the app. Tell us if you'd rather it work differently.
- When he talks about his clothes, his words are checked against his usual outfit, not against what he has on right
  now. So with his boots off, "love these boots" still passes. That's a small follow-up.
- The zips' empty `data` folder now unzips as a folder you can write to. In earlier zips it could unzip locked on a
  fresh install (an upgrade over an existing `data` folder was never affected).
