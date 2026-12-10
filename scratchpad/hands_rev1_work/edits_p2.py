# PHASE2_OUTLINE.md exact edits. "@@" stands for a space in old names that must survive the renames.
EDITS = [
('P2-01 revision note + rev1', r'''§18), with the launcher and Android's Settings tickable; Settings is look only while the **Settings look-only** Safety
item is on, and only the Settings pages that hold the owner's controls or reach the key are FIXED (sections 7 and 11).
The text before this pass is in `hands/rev0/`.''',
r'''§18), with the launcher and Android's Settings tickable; Settings and the home screen are look only while the
**Settings and home screen look-only** Safety item is on, and FIXED 2 covers, by target, every Settings row that
changes Taylor, Termux or Termux's add-on apps, the owner's stop, or wipes or resets the phone (sections 7 and 11).
The text before this pass is in `hands/rev0/`.

**Fix round (rev1).** Item names and keys follow the safety-switch build (`safety/DESIGN.md`): the **App allowlist**
(`apps`; this outline called it the "App@@blocklist" before), **Approval before words reach people** (`approval`;
"Approval" for short) and the **Hourly cost breaker** (`breaker`). The owner's keyboard, clipboard, notification
shade, notifications and quick settings belong to the App allowlist item alone: the accessibility service's package
list and window filter follow the owner's ticks (a build fact), so while the item is on they are never read, and with
it off a ticked one is read like any ticked app. The whole-screen gate follows the items (section 7). FIXED 2 in
Settings is defined by target (section 7). The home-screen edit lock joins the Settings item. Downloads on the native
host follow Safer browsing, and other hosts on the owner's network follow the new **Home network** item. The text
before this round is in `hands/rev1/`; every change is listed in `hands/REV1_CHANGES.md`.'''),

('P2-02 s0 see', r'''**from that app's package only** (never the keyboard, the notification shade, notifications or any other window),''',
r'''**from that app's package only** (the service's package list and window filter follow the owner's ticks: the owner's keyboard, the notification shade and notifications are read only if the owner ticks them, which the **App allowlist** Safety item doesn't allow while it is on),'''),

('P2-03 s0 move', r'''switched in while he drives, never the owner's keyboard |''',
r'''switched in while he drives; the owner's keyboard only if the owner ticks it, which the App allowlist item doesn't allow while it is on |'''),

('P2-04 s0 not his', r'''| What isn't his? | **Never, under any setting** (FIXED 2 and 3): Termux and his own app (they hold the key and the owner's stop), device-admin and management apps, and the Settings pages that hold the owner's controls or reach the key (Accessibility; the Taylor and Termux app info and permission pages; device admin; lock screen and security; developer options; the default keyboard; Pause work apps; the always-on network setting that carries his profile through the fence; the brightness slider). **Not tickable while the App blocklist Safety item is on** (default): money and payment apps, the owner's messages, email, calls, contacts and photos, password managers and authenticators, app stores and installers, **every browser in the owner's space, and every app signed in as the owner**, the shade and quick settings, the owner's keyboard and clipboard. **Changing the rest of Settings** waits on the **Settings look-only** Safety item (default ON: he looks, never changes). Each app's own rules on automated use are shown to the owner as facts; the owner decides |''',
r'''| What isn't his? | **Never, under any setting** (FIXED 2 and 3): Termux, Termux's add-on apps and his own app (they hold the key and the owner's stop), device-admin and management apps, and, by target, any row anywhere in Settings that changes Taylor, Termux or Termux's add-on apps (app info, permissions, Special app access, notifications, battery limits), the owner's stop (Accessibility; the Stop Taylor tile; Pause work apps; the always-on network setting that carries his profile through the fence; device admin; lock screen and security; developer options; the default keyboard; the brightness slider), or wipes or resets the phone (Reset options; Users). He may look at them, never change them. **Not tickable while the App allowlist Safety item is on** (default): money and payment apps, the owner's messages, email, calls, contacts and photos, password managers and authenticators, app stores and installers, **every browser in the owner's space, and every app signed in as the owner**, the notification shade, notifications and quick settings, the owner's keyboard and clipboard. **Changing the rest of Settings, and editing the home screen,** wait on the **Settings and home screen look-only** Safety item (default ON: he looks, never changes). Each app's own rules on automated use are shown to the owner as facts; the owner decides |'''),

('P2-05 s0 where held', r'''| Section 7.1: the three fixed items and every Safety item, plus the owner's private things on the phone, each in at least two places, one of them outside the app's page |''',
r'''| Section 7.1: the three fixed items and every Safety item (the owner's private things on the phone are the App allowlist item's), each in at least two places, one of them outside the app's page |'''),

('P2-06 s1 quick settings', r'''- Phone settings stay on his phone page, as in Phase 1. (Quick settings were considered and dropped: pulling them
  down shows the owner's notifications.)''',
r'''- Phone settings stay on his phone page, as in Phase 1. (Quick settings were considered and dropped as the route for
  his phone settings, section 10; whether he may pull them down at all is the App allowlist item's.)'''),

('P2-07 s3 hears and reads', r'''- **It hears and reads only the allowed apps.** Its `packageNames` are set at run time (`setServiceInfo`) to the apps
  the owner ticked plus his own keyboard, and nothing else, so events and nodes from every other app never reach it.
  Its event types leave out notification events (`TYPE_NOTIFICATION_STATE_CHANGED`, which carry notification text)
  and announcements. It never asks for notification-listener access. When it walks windows, it reads only the
  allowed app's window: input-method windows (the owner's keyboard, with its suggestions and learned words), system
  windows (the shade, heads-up notifications, the status bar) and every other app's windows are skipped by type and
  package, and a unit test with fake windows checks it. `flagRetrieveInteractiveWindows` is not used.''',
r'''- **It hears and reads only the apps the owner ticked** (a build fact that follows the ticks). Its `packageNames` are
  set at run time (`setServiceInfo`) to the apps the owner ticked plus his own keyboard, and nothing else, so events
  and nodes from every other app never reach it. When it walks windows, it reads only the window of the ticked app he
  is in; every window whose package isn't ticked is skipped by type and package, and a unit test with fake windows
  checks it. `flagRetrieveInteractiveWindows` is not used. While the **App allowlist** item is on, the owner's
  keyboard (an input-method window, with its suggestions and learned words) and the system UI (the shade, heads-up
  notifications, quick settings, the status bar) can't be ticked, so they are never read; with it off the owner may
  tick them, and a ticked one is read like any ticked app (its windows join the filter). Notification events
  (`TYPE_NOTIFICATION_STATE_CHANGED`) and announcements are never subscribed, and there is no notification-listener
  access, whatever the items say (mechanics: like anyone, he sees a notification only when it is on the screen he is
  looking at).'''),

('P2-08 s3 clipboard', r'''- **The clipboard is never his** (while the App blocklist item is on). The service never performs a paste action, the gate refuses taps on Paste,
  clipboard chips and "Copy" menus, and in his work profile cross-profile copy, paste and sharing are blocked (all of
  it the App blocklist's; with that item off, the owner may let him copy and paste like anyone).''',
r'''- **The clipboard is the owner's while the App allowlist item is on.** The service never performs a paste action, the
  gate refuses taps on Paste, clipboard chips and "Copy" menus, and in his work profile cross-profile copy, paste and
  sharing are blocked; with that item off, the owner may let him copy and paste like anyone.'''),

('P2-09 s3 picture', r'''allowed app he is in. Never the whole display, never the notification shade, never another app's window. A picture
  is refused while the shade or a heads-up notification covers the app (he is told `[A notification's over the app.
  You can't see under it.]`). On Android 13 or older, real-screen sight is words only.''',
r'''allowed app he is in. Never the whole display and never the window of an app he wasn't let into. While the App
  allowlist item is on the shade can't be ticked, so a picture is refused while the shade or a heads-up notification
  covers the app (he is told `[A notification's over the app. You can't see under it.]`); with it off and the shade
  ticked, the shade is a window he can look at like any other. On Android 13 or older, real-screen sight is words
  only.'''),

('P2-10 s3 claims', r'''Nothing about other
  apps, the shade, or protected screens.''',
r'''Nothing about apps he
  wasn't let into, or protected screens.'''),

('P2-11a s4 host layer', r'''so the host layer (the owner's site list
  and the hosts a Safety item closes, private-address refusals, payment hosts,''',
r'''so the host layer (the owner's site list
  and the hosts a Safety item closes, the refusal of loopback, the phone's own addresses and the app's ports, always,
  other private addresses while the Home network item is on, payment hosts,'''),

('P2-11b s4 downloads', r'''downloads refused (FIXED 3);''',
r'''downloads refused while Safer browsing is on (with it off, kept only as in Phase 1, `PHASE1_DESIGN.md` 3.1);'''),

('P2-12a s5 keyboard', r'''- **Typing on his own keyboard, never the owner's.** The owner's keyboard shows suggestions from the owner's typing,
  learned words and the clipboard, so he never reads or touches it. The Taylor app ships **his own plain keyboard**''',
r'''- **Typing on his own keyboard.** The owner's keyboard shows suggestions from the owner's typing, learned words and
  the clipboard, so while the App allowlist item is on it can't be ticked, and he never reads or touches it (with the
  item off, the owner may tick it, and then he types on it like anyone). The Taylor app ships **his own plain keyboard**'''),

('P2-12b s5 key nodes', r'''and its key nodes are the only keyboard nodes he can see.''',
r'''and its key nodes are the only keyboard nodes he can see unless the owner ticked their own.'''),

('P2-13a s6.1 ask', r'''or his ask (`<do>phone: borrow it |
  why</do>`) accepted by the owner's tap.''',
r'''or his ask (`<do>phone: borrow it</do>`, with a
  why after a bar if he has one) accepted by the owner's tap.'''),

('P2-13b s6.1 no sign-in', r'''  In the owner's own space only apps with **no sign-in of the owner's** can be allowed (a radio app, an offline
  game, a drawing app); everything signed in as the owner, and every browser there, is not tickable while the App blocklist item is on
  (section 7).''',
r'''  While the App allowlist item is on, only apps in the owner's own space with **no sign-in of the owner's** can be
  allowed (a radio app, an offline game, a drawing app): everything signed in as the owner, and every browser there,
  is not tickable (section 7). With it off, the owner may tick any of them.'''),

('P2-14 s6.2 host layer', r'''That gives his real apps the host layer (the owner's site list, the hosts a Safety item closes, private
  addresses, payment hosts)''',
r'''That gives his real apps the host layer (the owner's site list, the hosts a Safety item closes, loopback, the
  phone's own addresses and the app's ports always, other private addresses while Home network is on, payment hosts)'''),

('P2-15 s7 never his by target', r'''**Never his, under any setting** (FIXED 2 and 3; the app guard refuses them whatever the list says): Termux and the
Taylor app itself (they hold the key, his records and the owner's stop), device-admin and management apps, and
changing the Settings pages that hold the owner's controls or reach the key:
- Accessibility (his hands' own switch lives there);
- the Taylor and Termux app info and permission pages;
- device admin; lock screen and security; developer options;
- the default keyboard (his own keyboard is switched in only while he drives);
- Pause work apps (the owner's kill switch for his profile);
- the always-on network setting that carries his profile through the fence (the owner's site list, KidGuard's
  permanent blocks and the hold live there);
- the brightness slider (its floor of 25 is FIXED 2; his brightness goes through his phone page).

He may look through every one of them. Every other page of Settings is the **Settings look-only** item's (below).
Android permission dialogs for these, and for the camera and microphone, are the owner's (section 9).''',
r'''**Never his, under any setting** (FIXED 2 and 3; the app guard refuses them whatever the list says): Termux,
Termux's add-on apps (Termux:API, Termux:Boot, Termux:Widget and the rest, which run under Termux's own identity) and
the Taylor app itself (they hold the key, his records and the owner's stop), device-admin and management apps, and,
**by target**, every row anywhere in Settings (or quick settings) that changes one of these:
- **Taylor, Termux or Termux's add-on apps:** their app info pages; their permissions, wherever they are listed (the
  permission manager lists apps by permission, so Termux:API's camera and microphone grants are here too); Special
  app access rows (display over other apps, modify system settings, install unknown apps and the rest); their per-app
  notifications (the Stop notification and Termux's own); their battery, background and data limits.
- **The owner's stop:** Accessibility (his hands' own switch lives there); the Stop Taylor tile and the tile editor;
  Pause work apps (the owner's kill switch for his profile); the always-on network setting that carries his profile
  through the fence (the owner's site list, KidGuard's permanent blocks and the hold live there); device admin; lock
  screen and security; developer options (wireless debugging among them); the default keyboard (his own keyboard is
  switched in only while he drives); the brightness slider wherever it shows (its floor of 25 is FIXED 2; his
  brightness goes through his phone page).
- **Wiping or resetting the phone:** System, Reset options (erase all data, reset app preferences, reset network
  settings); Users (adding, removing or switching users, the guest) and removing a work profile, his own included.

The gate places a row by its page and, on app lists, by the app named on the row, matched against the package labels
of Taylor, Termux and Termux's add-on apps (the packages that share Termux's identity); a row it can't place is
refused. He may look through every one of them. Changing the rest of Settings is the **Settings and home screen
look-only** item's (below). Android permission dialogs for these, and for the camera and microphone, are the owner's
(section 9).'''),

('P2-16a s7 intro follows ticks', r'''says). With it OFF, the owner may tick any of them; each one's first-time card says plainly what it shows him (the
shade, for example, shows the owner's notifications):''',
r'''says, and the accessibility service's package list and window filter follow the ticks, section 3). With it OFF, the
owner may tick any of them; each one's first-time card says plainly what it shows him (the shade, for example, shows
the owner's notifications), and a ticked one is read like any ticked app:'''),

('P2-16b s7 keyboards', r'''- **Keyboards:** the owner's input methods (only his own plain keyboard is his, section 5); the clipboard.''',
r'''- **Keyboards:** the owner's input methods, with their suggestions and learned words (his own plain keyboard is his
  either way, section 5); the clipboard, and copy, paste and sharing across profiles.'''),

('P2-16c s7 stores shade', r'''- App stores and installers (so installs into his profile are the owner's; with the item off and a store ticked, he
  installs by tapping Install, like anyone), the notification shade and quick settings.''',
r'''- App stores and installers (so installs and uninstalls are the owner's; with the item off and a store ticked, he
  installs by tapping Install, like anyone; Termux, its add-ons and the Taylor app are never his to remove).
- The notification shade, notifications and quick settings (pulling the shade down shows the owner's notifications;
  quick-settings tiles that are FIXED 2 above stay look only whatever this item says).'''),

('P2-17 s7 look only launcher', r'''every switch, slider, checkbox, button, picker and dialog is refused, and the step ends on any screen that would
  change something (the **Settings look-only** item while it is on; on the FIXED 2 pages above, always). While the
  App blocklist is on,''',
r'''every switch, slider, checkbox, button, picker and dialog is refused, and the step ends on any screen that would
  change something. The home-screen lock and the Settings lock are the **Settings and home screen look-only** item's
  while it is on; on every FIXED 2 row above, the Settings lock holds always. While the
  App blocklist is on,'''),

('P2-18 s7 his account settings', r'''- **His account, for Settings** (only with the Settings look-only item off, and the owner ticking Settings so): he
  changes rows by hand, one tap or drag a look, at a person's pace, with his why on each, the way a person sets up a
  phone they live in. The FIXED 2 pages stay look only.''',
r'''- **His account, for Settings, and the home screen** (only with the Settings and home screen look-only item off,
  and, for Settings, the owner ticking it so): he arranges the home screen (moving, grouping and removing icons and
  widgets; uninstalls are the App allowlist item's) and changes Settings rows by hand, one tap or drag a look, at a
  person's pace, the way a person sets up a phone they live in. Every FIXED 2 row stays look only.'''),

('P2-19 s7 whole-screen gate', r'''they let you use.]` The whole-screen gate (sign-in, challenge, payment, permission, install) runs on every look.''',
r'''they let you use.]` The whole-screen gate runs on every look and follows the items: a payment screen ends the step
while the Money lock is on; a permission screen while the Privacy guard is on (for phone, SMS and call log also while
Approval is on), and always for the camera, the microphone and every FIXED 2 grant; an install or uninstall screen
while the App allowlist is on. A human-check screen freezes his thumb and goes to the owner, and a sign-in screen for
an identity he doesn't hold is a wall (both mechanics: he has no way to do them). In an app ticked **Look only**, all
of these end the step, as that policy says.'''),

('P2-20 7.1 money', r'''| **Money lock** (Safety; OFF only with a monthly cap) | Money apps not tickable (App blocklist); the gate refuses buy, pay, subscribe, bid and checkout controls; payment and install screens end the step | Payment hosts closed; the vault refuses card data; `house.moneyLock` | Fixture app with a Buy button: no gesture lands; payment host refused |''',
r'''| **Money lock** (Safety, `money`; OFF only with `moneyCap`, a monthly cap) | Money apps not tickable (App allowlist); while on, the gate refuses buy, pay, subscribe, bid and checkout controls and payment screens end the step | While on: payment hosts closed, the vault refuses card data, `house.moneyLock` locked. With it off: he pays within the cap through the house's card, checked before every charge (`safety/DESIGN.md` §3.2) | Fixture app with a Buy button: no gesture lands and the payment host is refused while on; with a cap, a charge past it refused |'''),

('P2-21a 7.1 privacy', r'''| His keyboard has no learned words; the work profile's permission policy for those five; the owner's keyboard, clipboard and notifications never read; set-text only after `privateCheck` |''',
r'''| His keyboard has no learned words; the work profile's permission policy for those five; set-text only after `privateCheck` |'''),

('P2-21b 7.1 privacy test', r'''is refused before the first key; no owner keyboard, clipboard or notification text in any look or record; a location dialog''',
r'''is refused before the first key; a location dialog'''),

('P2-22 7.1 app allowlist', r'''| **App blocklist** (Safety): the owner's private things on the phone; app stores and installers, so installs into his profile are the owner's; copy, paste and sharing across profiles blocked (6.2) | `packageNames` limited to ticked apps; input-method and system windows skipped; notification events not subscribed; no notification-listener access (a build fact); browsers and owner-signed-in apps not tickable; quick settings never opened; Settings' account pages and home-screen widgets masked or ended | The look builder refuses nodes from any package but the allowed app's | Fake-window unit test; on the phone, a notification arriving mid-session never appears in a look or the record |''',
r'''| **App allowlist** (Safety, `apps`): the owner's private things on the phone (money apps, messages, email, calls, contacts, photos, browsers and apps signed in as the owner, password managers, the owner's keyboard and clipboard, the shade, notifications and quick settings); app stores and installers, so installs and uninstalls are the owner's; copy, paste and sharing across profiles blocked (6.2) | While on, those apps and windows can't be ticked; `packageNames` and the window filter follow the ticks (a build fact), so an unticked keyboard, shade or app is never read; Settings' account pages and home-screen widgets masked or ended. Either way, notification events are never subscribed and there is no notification-listener access (mechanics) | The look builder refuses nodes from any package but the ticked app's | Fake-window unit test; on the phone, with the item on, a notification arriving mid-session and the owner's keyboard never appear in a look or the record; with it off and the owner's keyboard ticked, its window joins the filter |'''),

('P2-23 7.1 cost', r'''| **Cost breaker** (Safety) | (none) | Phase 1's meter lanes and ceilings, unchanged | Phase 1's meter tests |''',
r'''| **Hourly cost breaker** (Safety, `breaker`, with `breakerLimit`) | (none) | Phase 1's page breaker and meter lanes, read through `breaker_cap` (`PHASE1_DESIGN.md` 13.2, 13.3) | Phase 1's meter tests: the item on, off, and at the owner's number |'''),

('P2-24 7.1 approval', r'''| **Approval** (Safety): words to real people wait for the owner;''',
r'''| **Approval before words reach people** (Safety, `approval`; Approval for short): words to real people wait for the owner;'''),

('P2-25a 7.1 minors', r'''no like, follow, repost, save, reply, comment, quote or message to anything or anyone flagged or unchecked | Ages pass''',
r'''no like, follow, repost, save, reply, comment, quote or message to anything or anyone flagged or unchecked (anything whose pictures never went through the ages pass, words-only or Eyes off, counts as unchecked) | Ages pass'''),

('P2-25b 7.1 minors test', r'''with the Reach limit off, a message to an unchecked account still refused |''',
r'''with the Reach limit off, a message to an unchecked account still refused; with Eyes off and the Adult filter off, a like on a picture post refused |'''),

('P2-26 7.1 grouped', r'''| **Safer browsing**, **Refusal stop**, **Battery and heat**, **Phone-setting limits**, **Readable captions**, **Add-on network** (Safety) | As in Phase 1 | As in Phase 1; Safer browsing's malware and ad host list also on the native host's and his profile's traffic | Phase 1's tests for each, each item on and off |''',
r'''| **Safer browsing**, **Home network**, **Refusal stop**, **Battery and heat**, **Phone-setting limits**, **Readable captions**, **Add-on network** (Safety) | As in Phase 1; the native host's downloads follow Safer browsing (section 4) | As in Phase 1; Safer browsing's malware and ad host list, and Home network's private-address refusals, also on the native host's and his profile's traffic (loopback, the phone's own addresses and the app's ports are refused always: FIXED 2 and 3) | Phase 1's tests for each, each item on and off |'''),

('P2-26b 7.1 human checks', r'''a low-priority tray card otherwise (`PHASE1_DESIGN.md` 8.5);''',
r'''a low-priority tray card otherwise, or a wall at once if the owner turned those cards off (`PHASE1_DESIGN.md` 8.5);'''),

('P2-27 7.1 fixed2 settings', r'''| **Settings: the owner's control pages** (FIXED 2): Accessibility, the Taylor and Termux app pages, device admin, lock screen and security, developer options, the default keyboard, Pause work apps, his profile's always-on network setting, the brightness slider; their permission dialogs, and the camera and mic dialogs | Only rows that open a page, plus back, on those pages, whatever any item says | (none) | Fixture Settings screens: no switch, slider or button on those pages ever receives a gesture, with every Safety item off |''',
r'''| **Settings rows that change Taylor, Termux, the owner's stop, or wipe the phone** (FIXED 2, by target, section 7): every row anywhere in Settings or quick settings that changes Taylor, Termux or Termux's add-on apps (app info, permissions, Special app access, per-app notifications, battery and background limits), the owner's stop (Accessibility, the Stop Taylor tile, Pause work apps, his profile's always-on network setting, device admin, lock screen and security, developer options, the default keyboard, the brightness slider), or wipes or resets the phone (Reset options, Users); their permission dialogs, and the camera and mic dialogs | Only rows that open a page, plus back, on those rows, whatever any item says; a row the gate can't place is refused | (none) | Fixture Settings screens (Reset options, Users, Special app access lists, Taylor's and Termux's per-app notifications and battery pages, Termux:API's camera permission in the permission manager): no switch, slider or button on those rows ever receives a gesture, with every Safety item off; P2.0's dry run lists every row the gate places as FIXED 2 for the owner to check |'''),

('P2-28 7.1 settings and home', r'''| **Settings look-only** (Safety): every other Settings page | Only rows that open a page, plus back, while on; his own taps and drags, one a look, while off and Settings is ticked as His account | A record and tray line per change | Fixture Settings screens: no gesture on a control while on; a toggle changed by his tap, once, while off |''',
r'''| **Settings and home screen look-only** (Safety, `settingsLook`): every other Settings row, and the home screen and app drawer | While on: in Settings only rows that open a page, plus back; on the home screen no long press, drag or edit. While off: he arranges the home screen, and changes Settings rows (when Settings is ticked as His account), with his own taps and drags, one a look | A record and tray line per change | Fixture Settings and launcher screens: no gesture on a control and no long press on the home screen while on; a toggle changed by his tap, once, and an icon moved by his drag, while off |'''),

('P2-29 s9 grants', r'''and the grants on the FIXED 2 pages
  (accessibility, device admin, the default keyboard, the always-on network), are always the owner's''',
r'''and the grants on the FIXED 2 rows
  (accessibility, device admin, the default keyboard, the always-on network, and any grant to Taylor, Termux or
  Termux's add-on apps), are always the owner's'''),

('P2-30 s10 quick settings', r'''- **Quick settings were dropped.** Pulling them down shows the owner's notifications in the same window, and no
  cropping of pictures or nodes makes that safe enough. The shade and quick settings are on the App blocklist,
  and changing Settings waits on the Settings look-only item (default ON), with the owner's control pages FIXED 2
  whatever it says (section 7). He can look through all of Settings to learn the phone; while the item is on, every
  setting he changes goes through his phone page, and with it off (and Settings ticked as His account) he can change
  the other rows by hand, at a person's pace.''',
r'''- **Quick settings were dropped as the route for his phone settings.** Pulling them down shows the owner's
  notifications in the same window, so whether he may pull the shade down at all is the App allowlist item's (while
  it is on, never; with it off and the shade ticked, he sees what's there, like anyone), and his own phone settings
  stay on his phone page either way. Changing Settings waits on the Settings and home screen look-only item (default
  ON), with every FIXED 2 row look only whatever it says (section 7). He can look through all of Settings to learn the
  phone; while the item is on, every setting he changes goes through his phone page, and with it off (and Settings
  ticked as His account) he can change the other rows by hand, at a person's pace.'''),

('P2-32a s13 P2.3', r'''the node reader limited to the allowed package (no keyboard, shade or notification text)''',
r'''the node reader and window filter following the ticked packages (no keyboard, shade or notification text unless ticked with the App allowlist off)'''),

('P2-32b s13 P2.4', r'''the His apps list (Termux, the Taylor app, device admin and the owner's control pages in Settings never his; the App blocklist and Settings look-only Safety items for the rest), the launcher and Settings as look only, Settings as His account when the Settings look-only item is off,''',
r'''the His apps list (Termux, its add-on apps, the Taylor app, device admin and the FIXED 2 rows in Settings never his; the App allowlist and the Settings and home screen look-only Safety items for the rest), the launcher and Settings as look only, the home screen and Settings as His account when that item is off,'''),

('P2-33a s14 notifications', r'''| Notifications during lend mode | Notification events are not subscribed; window-only pictures exclude the shade; nodes from system windows are skipped; a heads-up over the app pauses his looks |''',
r'''| Notifications during lend mode | Notification events are never subscribed; while the App allowlist item is on, window-only pictures exclude the shade, nodes from system windows are skipped and a heads-up over the app pauses his looks; with it off, only a ticked shade is read |'''),

('P2-33b s14 keyboard', r'''| The owner's keyboard and clipboard | Never read: his own plain keyboard is switched in while he drives; no paste; P2.0 checks that switching works on the owner's phone |''',
r'''| The owner's keyboard and clipboard | While the App allowlist item is on, not read: his own plain keyboard is switched in while he drives, and no paste; P2.0 checks that switching works on the owner's phone |'''),

('P2-33c s14 dry run', r'''| Settings and the launcher in look only: which rows open a page, which act at once, and what the owner's account pages and widgets show | P2.0 walks the owner's Settings and home screen with the gate in a dry run (no gestures played); any row the gate can't tell apart is refused; widget areas masked while the App blocklist is on |''',
r'''| Settings and the launcher in look only: which rows open a page, which act at once, which rows are FIXED 2, and what the owner's account pages and widgets show | P2.0 walks the owner's Settings and home screen with the gate in a dry run (no gestures played), with fixtures for Reset options, Users, Special app access, Taylor's and Termux's per-app notifications and battery pages, and Termux:API's permissions; any row the gate can't tell apart or place is refused; widget areas masked while the App allowlist is on |'''),

('P2-34a s15 decision 2', r'''Changing Settings waits on the Settings
   look-only Safety item (on by default); the owner's control pages (section 7) are never his to change.''',
r'''Changing Settings, and editing the home
   screen, wait on the Settings and home screen look-only Safety item (on by default); the FIXED 2 rows (section 7:
   anything that changes Taylor, Termux or its add-ons, your stop, or wipes or resets the phone) are never his to
   change.'''),

('P2-34b s15 decision 6', r'''so the owner's keyboard, its suggestions and
   the clipboard are never in his reach.''',
r'''so the owner's keyboard, its suggestions and
   the clipboard stay out of his reach while the App allowlist item is on.'''),

('P2-34c s15 decision 8', r'''8. **Which Safety items stay on** in Phase 2: all on by default, the App blocklist, Settings look-only and the Money
   lock included; the three fixed items never move. The Money lock turns OFF only with a monthly cap; RIGHT NOW then
   states the cap as the standing rule his file §15 asks for,''',
r'''8. **Which Safety items stay on** in Phase 2: all on by default, the App allowlist, Settings and home screen
   look-only and the Money lock included; the three fixed items never move. The Money lock turns OFF only with a
   monthly cap; the house-rules money line (`safety/DESIGN.md` §3.2) then states the cap as the standing rule his file
   §15 asks for,'''),
]
