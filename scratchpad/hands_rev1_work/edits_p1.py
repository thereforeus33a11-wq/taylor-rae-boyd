# PHASE1_DESIGN.md exact edits. "@@" stands for a space in old names that must survive the renames.
EDITS = [
# ---------- top: revision section ----------
('P1-01 item 4 splits', r'''   (table below; 10.4). Each FIXED row says why it is fixed; where a mechanism mixes the two, it is split (the
   browser's closed addresses are FIXED 3, but phone-app links are the **Phone-app links** item; camera and mic are
   FIXED 2, other site permissions are the Privacy guard; in Phase 2 only the Settings pages that hold the owner's
   controls or reach the key are FIXED 2, the rest is the **Settings look-only** item). Malware and ad-host blocking is
   part of **Safer browsing**. The owner's card blur is part of FIXED 1, not an item.''',
r'''   (table below; 10.4). Each FIXED row says why it is fixed; where a mechanism mixes the two, it is split (the
   browser's closed addresses are FIXED 3, but phone-app links are the **Phone-app links** item; camera and mic are
   FIXED 2, other site permissions are the Privacy guard; the fence's refusal of loopback, the phone's own addresses
   and the app's ports is FIXED 2 and 3, but other hosts on the owner's network are the **Home network** item; in
   Phase 2, FIXED 2 covers by target every row, anywhere in Settings, that changes Taylor, Termux or Termux's add-on
   apps, the owner's stop, or wipes or resets the phone, and the rest of Settings and the home screen is the **Settings
   and home screen look-only** item). Malware and ad-host blocking, and downloads, are part of **Safer browsing**. The
   owner's card blur is part of FIXED 1, not an item: a picture that has not passed the ages pass is never shown
   sharp, under any setting.'''),

('P1-02 item 7 rev1', r'''   browser's open web a page that broke the browser could reach the key file (1.5).

**The switch rule, by direction''',
r'''   browser's open web a page that broke the browser could reach the key file (1.5).
7. **Fix round (rev1; the text before it is in `hands/rev1/`, every change listed in `hands/REV1_CHANGES.md`).** Item
   names and storage keys follow the safety-switch build's design (`safety/DESIGN.md`) wherever it has them: the
   **Hourly cost breaker** (`breaker`, with `breakerLimit`), which now also governs the page's own hourly breaker;
   **Approval before words reach people** (`approval`; "Approval" below, for short); the **App allowlist** (`apps`;
   this spec called it the "App@@blocklist" before: while it is on, the apps in its row can't be put on his
   allowlist). New Safety item: **Home network**. The home-screen edit lock joins the Settings item as **Settings and
   home screen look-only**. FIXED 2 in Phase 2 Settings is defined by target. Downloads move to Safer browsing.
   Anything whose pictures never went through the ages pass counts as unchecked for acts (FIXED 1). His why on a move
   is his to give or not (`phone` works bare). The owner's keyboard, clipboard, shade, notifications and quick
   settings belong to the App allowlist item alone.

**The switch rule, by direction'''),

('P1-03 switch rule confirm', r'''pairing, and the owner can always do it from the paired page.''',
r'''pairing (it takes the place of the safety-switch build's `confirm:'safety'` accident guard, `safety/DESIGN.md`
§2.5), and the owner can always do it from the paired page.'''),

# ---------- top table ----------
('P1-04 card blur any setting', r'''| The owner's card shows nothing the ages pass hasn't cleared: pixelated until''',
r'''| The owner's card shows nothing the ages pass hasn't cleared, under any setting (a picture that hasn't passed it is never shown sharp): pixelated until'''),

('P1-05 unchecked includes no-ages-pass', r'''no like, follow, repost, save, reply, comment, quote or message to anything or anyone flagged or unchecked (8.7); only checked pictures''',
r'''no like, follow, repost, save, reply, comment, quote or message to anything or anyone flagged or unchecked, unchecked including anything whose pictures never went through the ages pass (words-only mode, Eyes off), whatever the Adult filter says (8.7); only checked pictures'''),

('P1-06 fence split FIXED', r'''the fence's per-launch password; the fence refusing private addresses and the app's own ports (1.1, 1.6) | **FIXED 2** (the owner's switches and stop) | always on | No toggle |''',
r'''the fence's per-launch password; the fence refusing loopback by any spelling, the phone's own addresses (read at every launch and network change; if they can't be read, every private address is refused) and the app's own ports, so nothing from the web reaches the app's routes, the phone's own services (wireless debugging, for one) or the key (1.1, 1.6) | **FIXED 2 and 3** (the owner's switches and stop; the key) | always on | No toggle |'''),

('P1-07 Phase 2 FIXED 2 by target', r'''| Phase 2: Termux, the Taylor app, device-admin and management apps, and the Settings pages that hold the owner's controls or reach the key (Accessibility; the Taylor and Termux app info and permission pages; device admin; lock screen and security; developer options; the default keyboard; Pause work apps; the always-on network setting that carries his profile through the fence; the brightness slider, whose floor is above) are never his to change; the permission dialogs for those, and for the camera and mic, are the owner's;''',
r'''| Phase 2: Termux, Termux's add-on apps (Termux:API and the rest, which run as Termux), the Taylor app, and device-admin and management apps are never his to change. In Settings, FIXED 2 is defined **by target**: any row, wherever it appears in Settings or quick settings, that changes Taylor, Termux or Termux's add-on apps (their app info, permissions, Special app access rows such as display over other apps, modify system settings and install unknown apps, their per-app notifications, which hold the Stop notification and Termux's own, and their battery and background limits), the owner's stop (Accessibility; the Stop Taylor tile; Pause work apps; the always-on network setting that carries his profile through the fence; device admin; lock screen and security; developer options; the default keyboard; the brightness slider, whose floor is above), or that wipes or resets the phone (System, Reset options: erase all data, reset app preferences, reset network settings; Users: adding, removing or switching users and profiles, his own included). He may look at them; he never changes them. The permission dialogs for those, and for the camera and mic, are the owner's;'''),

('P1-08 downloads out of FIXED 3', r'''`intent:` addresses closed in three places; downloads off; no extensions; the `xdg-open` and `termux-open` stubs; the launch self-check (3.1). Each of these can reach the key file (`intent:` can start any app part Termux may start, Termux's own included) | **FIXED 3** |''',
r'''`intent:` addresses closed in three places; no extensions; the `xdg-open` and `termux-open` stubs; the launch self-check (3.1). Each of these can reach the key file (`file:` reads it; `intent:` can start any app part Termux may start, Termux's own included; an extension runs with the browser's own reach). Downloads are not on this list: a download only writes a file, and with `file:` closed nothing opens it, so they are part of Safer browsing | **FIXED 3** |'''),

('P1-09 home network row', r'''| Privacy guard: the owner's details never in his searches, addresses, typed text, request bodies or sign-ups;''',
r'''| Home network: the fence refuses every other private, link-local and unique-local address (the router, printers, cameras, TVs and the rest of the owner's network), and public names that resolve to one, after DNS and on every redirect (1.1) | Safety: **Home network** | ON | His browser can open devices on the owner's home network (router pages, printers, cameras), and a page he opens can make it reach them too. Loopback, the phone's own addresses and the app's ports stay refused (FIXED 2 and 3) |
| Privacy guard: the owner's details never in his searches, addresses, typed text, request bodies or sign-ups;'''),

('P1-10 approval name', r'''the network hold from his first key (8.8) | Safety: **Approval** | ON |''',
r'''the network hold from his first key (8.8) | Safety: **Approval before words reach people** ("Approval", for short) | ON |'''),

('P1-11 reach limit house fact', r'''| Reach limit: replies only to people who mentioned him or replied to him; no direct messages (8.7) |''',
r'''| Reach limit: the house sends his replies only to people who mentioned him or replied to him, and no direct messages of his (8.7) |'''),

('P1-12 money keys', r'''| Safety: **Money lock** (its toggle comes with Phase 2) | ON | Only with an owner-set monthly cap: he can pay within it; card numbers stay in the vault and the model never sees them; RIGHT NOW states the cap as the standing rule his file §15 asks for (11.1).''',
r'''| Safety: **Money lock** (`money`, with `moneyCap`; its toggle comes with Phase 2) | ON | Only with an owner-set monthly cap: he can pay within it; card numbers stay in the vault and the model never sees them; the house-rules money line (`safety/DESIGN.md` §3.2) states the cap as the standing rule his file §15 asks for (11.1).'''),

('P1-13 cost breaker row', r'''| Cost breaker: his own lane stops at 130 calls, 60 cents an hour and $3 a day, and at the balance floor; the owner's lane is never cut (13.3) | Safety: **Cost breaker** | ON | No ceiling on his own lane, or a custom limit the owner types. The owner's lane is unchanged |''',
r'''| Hourly cost breaker: the page's existing breaker (120 brain calls an hour, 180 for turns addressed to him; `allCallsPerHour`) and, on the server meter, his own lane (the page's cap plus 10 calls, 60 cents an hour and $3 a day, and the balance floor); the owner's lane is never cut by it (13.2, 13.3) | Safety: **Hourly cost breaker** (`breaker`, with `breakerLimit`; the switch is the safety-switch build's) | ON | Off: no cap on either, so a stuck loop could run all hour on the owner's Venice credit. Or, instead of off, the owner's own number (`breakerLimit`, 20 to 2000 calls an hour): the page stops at it (1.5 times it for turns addressed to him) and his own lane at it plus 10; his lane's spend ceilings stay as set under Caps. The owner's lane is never cut by the breaker either way |'''),

('P1-14 app allowlist row', r'''| Phase 2 app blocklist: money apps, the owner's messages, email, calls, contacts and photos, browsers in the owner's space, apps signed in as the owner, password managers, authenticators, app stores and installers (so installs into his profile are the owner's), the shade and quick settings, the owner's keyboard and clipboard, copy, paste and sharing across profiles (PHASE2 §6.2, §7) | Safety: **App blocklist** (Phase 2) | ON | The owner may tick any of them; with an app store ticked he installs apps into his profile by tapping Install, like anyone. Termux, the Taylor app, device-admin apps and the FIXED 2 Settings pages stay out |''',
r'''| Phase 2, apps kept off his allowlist: money apps, the owner's messages, email, calls, contacts and photos, browsers in the owner's space, apps signed in as the owner, password managers, authenticators, app stores and installers (so installs and uninstalls are the owner's), the notification shade and notifications, quick settings, the owner's keyboard (its suggestions and learned words) and clipboard, copy, paste and sharing across profiles (PHASE2 §3, §5, §6.2, §7). The accessibility service's package list and window filter follow the owner's ticks, so what isn't ticked is never read (build fact) | Safety: **App allowlist** (`apps`; Phase 2) | ON | The owner may tick any of them, and a ticked one is read like any ticked app: a ticked keyboard is typed on and its suggestions seen, a ticked shade is pulled down and its notifications read, a ticked clipboard can be pasted from. With an app store ticked he installs apps into his profile by tapping Install, like anyone. Termux, its add-on apps, the Taylor app, device-admin apps and every FIXED 2 row stay out |'''),

('P1-15 settings and home screen row', r'''| Settings look-only: in Android's Settings he opens pages, scrolls and reads; every switch, slider, checkbox, button, picker and dialog is refused (PHASE2 §7) | Safety: **Settings look-only** (Phase 2) | ON | The owner may tick Settings as His account: he changes rows by hand, one tap or drag a look, at a person's pace. The FIXED 2 pages above stay look only |''',
r'''| Settings and home screen look-only: in Android's Settings he opens pages, scrolls and reads, and every switch, slider, checkbox, button, picker and dialog is refused; on the home screen and app drawer he opens apps he's allowed into, and a long press, a drag and every edit of the home screen are refused (PHASE2 §7) | Safety: **Settings and home screen look-only** (Phase 2) | ON | He can arrange the home screen and, with Settings ticked as His account, change Settings rows by hand, one tap or drag a look, at a person's pace; Put it all back doesn't cover either. Every FIXED 2 row above stays look only |'''),

('P1-16 safer browsing row', r'''| Safer browsing: the fastest script engine off (3.1, 1.5); known malware and ad-serving hosts refused in the fence (1.5, 8.1) | Safety: **Safer browsing** | ON (the script engine part if S0 shows pages stay usable) | Pages run faster, and ads and listed malware hosts load; more exposure on the Termux browser |''',
r'''| Safer browsing: the fastest script engine off (3.1, 1.5); known malware and ad-serving hosts refused in the fence (1.5, 8.1); no downloads (3.1) | Safety: **Safer browsing** | ON (the script engine part if S0 shows pages stay usable) | Pages run faster, and ads and listed malware hosts load; more exposure on the Termux browser. Downloads land in his downloads folder (`data/hands/downloads/`, 200 MB at most), which nothing runs, opens or imports, and `file:` stays closed (FIXED 3); a picture is kept only after the ages pass and plain text only after the word check, and every other kind of file is refused, since nothing could check it (FIXED 1) |'''),

('P1-17 masking is mechanics', r'''| The vault (passwords and the sign-up email filled out of the model's sight); owner fields (birth date, legal identity, phone, address, ID); the wheel is the owner's and nothing from it reaches a model (8.3, 8.6) | Mechanics (how accounts work) | n/a | Nothing to switch |''',
r'''| The vault (passwords and the sign-up email filled out of the model's sight); owner fields (birth date, legal identity, phone, address, ID); the wheel is the owner's and nothing from it reaches a model, so whatever the owner typed there (their phone number, a code) is masked in his pictures (8.2, 8.3, 8.5, 8.6) | Mechanics (how accounts work; not the Privacy guard) | n/a | Nothing to switch |'''),

('P1-18 master off rule', r'''only once the owner has typed a monthly cap; until then it stays on and the confirm says so). The FIXED rows never
change.''',
r'''only once the owner has typed a monthly cap; until then it stays on and the confirm says so: the safety-switch
build's rule, `safety/DESIGN.md` §2.1 and §3.2). The FIXED rows never change.'''),

# ---------- section 0 ----------
('P1-19 s0 downloads', r'''script addresses, `intent:` app addresses and downloads are closed in three separate places (FIXED 3), and phone-app links''',
r'''script addresses and `intent:` app addresses are closed in three separate places (FIXED 3), downloads while the Safer browsing Safety item is on, and phone-app links'''),

('P1-20 s0 why optional', r'''**Sending words to people is always its own move, after a look at what he typed.** Each move carries his why in his own words (3.4). |''',
r'''**Sending words to people is always its own move, after a look at what he typed.** A move carries his why in his own words when he has one; without one, the record shows the thought it came from (3.4). |'''),

('P1-21 s0 cost', r'''(owner-set; the **Cost breaker** Safety item, on by default).''',
r'''(owner-set; part of the **Hourly cost breaker** Safety item, on by default, which also holds the page's 120-calls-an-hour breaker).'''),

('P1-22 rule 4 why', r'''4. Every move comes from his own thinking and feeling, with his reason in his voice, logged and watchable.''',
r'''4. Every move comes from his own thinking and feeling, logged and watchable, with his reason in his voice when he
   gives one (the thought it came from when he doesn't).'''),

('P1-23 rule 5', r'''5. He claims only what his senses got.''',
r'''5. He claims only what his senses got (his file's integrity clause; the house checks it while the Honesty gates item
   is on, 11.3).'''),

# ---------- 1.1, 1.5, 1.6, 2.1, 2.3 ----------
('P1-24 fence host layer', r'''connect to, never the path, the query or what is sent. So the fence is the **host layer** (DNS, private
  addresses, the owner's site list,''',
r'''connect to, never the path, the query or what is sent. So the fence is the **host layer** (DNS; loopback, the
  phone's own addresses and the app's ports, always; other private addresses while the Home network item is on; the
  owner's site list,'''),

('P1-25 informed yes card', r'''> What the house does about it: no open debugging port; files, the browser's own pages, page code and app addresses
> closed, and no downloads (always); phone-app links going nowhere (a Safety item, on unless you turn it off);
> "safer browsing" (a Safety item, on unless you turn it off): the browser's fastest and riskiest script engine off,
> and known malware and ad-serving hosts blocked; a weekly reminder to update.''',
r'''> What the house does about it: no open debugging port; files, the browser's own pages, page code and app addresses
> closed (always); phone-app links going nowhere (a Safety item, on unless you turn it off); the devices on your home
> network out of its reach (a Safety item, on unless you turn it off); "safer browsing" (a Safety item, on unless you
> turn it off): the browser's fastest and riskiest script engine off, no downloads, and known malware and ad-serving
> hosts blocked; a weekly reminder to update.'''),

('P1-26 pairing replaces confirm', r'''back, which is the safe direction. The rule is by direction: toward safe is open to all; away from safe needs the
pairing (10.4).''',
r'''back, which is the safe direction. The rule is by direction: toward safe is open to all; away from safe needs the
pairing (10.4). For Safety items the pairing takes the place of the safety-switch build's `confirm:'safety'` accident
guard (`safety/DESIGN.md` §2.5).'''),

('P1-27 fence.py row', r'''the **host layer**: DNS check, private-address refusal, the owner's site list,''',
r'''the **host layer**: DNS check; loopback, own-address and app-port refusal (FIXED 2 and 3); other private, link-local and unique-local addresses (Home network); the owner's site list,'''),

('P1-28 safety.py row', r'''| `hands/safety.py` | Reads the owner's Safety items (`house.safety`, from the safety-switch build, task #33) for every hands check; a missing item reads as ON; loosening needs the pairing (10.4) |''',
r'''| `hands/safety.py` | Reads the owner's Safety items for every hands check through `serve.py`'s `safety_master`, `safety_on` and `breaker_cap` (the safety-switch build, task #33; `safety/DESIGN.md` §2.1), never `house.safety` directly, so the master is respected; a missing item reads as ON; loosening needs the pairing (10.4) |'''),

('P1-29 downloads data row', r'''| `data/hands/approvals.jsonl` | 12.5 | 30 days | Not in papers; Forget clears |''',
r'''| `data/hands/approvals.jsonl` | 12.5 | 30 days | Not in papers; Forget clears |
| `data/hands/downloads/` | Files his browser downloaded while Safer browsing is off: pictures that passed the ages pass and plain text that passed the word check; nothing else is kept, run, opened or imported (3.1) | 200 MB at most, oldest out first | Never in papers or zips (`blocked_static` covers `data/hands/`); Forget everything clears it |'''),

# ---------- 3.1 ----------
('P1-30 policy downloads', r'''`DownloadRestrictions` 3 (no downloads at all); `DefaultNotificationsSetting`''',
r'''`DownloadRestrictions` 3 (no downloads at all) while Safer browsing is on, and with it off `DownloadRestrictions` 1
     with `DownloadDirectory` set to `data/hands/downloads/` and `PromptForDownloadLocation` false (from the next
     launch); `DefaultNotificationsSetting`'''),

('P1-31 policy classes', r'''guard's, dropped at the next launch while it is off; the schemes, downloads and extensions are FIXED 3.''',
r'''guard's, dropped at the next launch while it is off; the schemes and extensions are FIXED 3; downloads are Safer
     browsing's.'''),

('P1-32 download behaviour', r'''  3. **The request layer and the launcher.** `Browser.setDownloadBehavior` deny; every frame's navigation is''',
r'''  3. **The request layer and the launcher.** `Browser.setDownloadBehavior` deny while Safer browsing is on (with it
     off, allow into `data/hands/downloads/` only, and each finished file is checked as the table at the top says
     before it is kept; he is told `[Downloaded: NAME. It's in your downloads.]` or `[The house didn't keep that
     download: nothing could check it.]`); every frame's navigation is'''),

('P1-33 self-check download', r'''    refused by the browser (a `tel:` link may reach only the house's own hand-over, and only with the Phone-app links
    item off). If any is not,''',
r'''    refused by the browser (a `tel:` link may reach only the house's own hand-over, and only with the Phone-app links
    item off; a download may land only in his downloads folder, and only with Safer browsing off). If any is not,'''),

# ---------- 3.4, 3.5, 3.7, 3.9 ----------
('P1-34 grammar why optional', r'''Grammar: `VERB [target or words] [· read | · skim] [| why]`. The `| why` is his reason in his own words. If he
leaves it out, the record shows the first sentence of that turn's kept thought instead.''',
r'''Grammar: `VERB [target or words] [· read | · skim] [| why]`. The `| why` is his reason in his own words. If he
leaves it out, the record shows the first sentence of that turn's kept thought instead. Nothing ever needs a why: he
acts on impulse, and the explanation comes after, or never (his file §4; 3.7). `phone` works bare, with no reason
given; `phone: what for` is the same move with one.'''),

('P1-35 phone move row', r'''| `phone: what for` | He picks his phone up:''',
r'''| `phone` / `phone: what for` | He picks his phone up:'''),

('P1-36 search site Google', r'''screen is on. The search site is the owner's pick in S9, from candidates shown with the facts on each: its own
  terms on automated visitors (research) and whether it can be held to SafeSearch. Google's terms bar automated
  visitors; the candidates are smaller independent engines, else Wikipedia's own search. While the **Adult filter**''',
r'''screen is on. The search site is the owner's pick in S9: any search site can be, Google included, each shown with
  the facts on it: its own terms on automated visitors (research) and whether it can be held to SafeSearch.
  Wikipedia's own search is the fallback while the owner hasn't picked one. While the **Adult filter**'''),

('P1-37 why rides when given', r'''- **His why rides on each move**, never spoken, shown to the owner under the live card and kept in the record next
  to the move with the turn's trace id, so the builder view shows the thought that led to it.''',
r'''- **His why rides on a move when he gives one**, never spoken, shown to the owner under the live card and kept in
  the record next to the move with the turn's trace id, so the builder view shows the thought that led to it; when he
  gives none, the line under the card and the record carry the first sentence of that thought instead.'''),

('P1-38 impulse phone bare', r'''an itch, a find or a price moving can go straight to
  `phone:` if he wants it,''',
r'''an itch, a find or a price moving can go straight to
  `phone` if he wants it,'''),

('P1-39 3.9 start row', r'''| He writes `phone:` or `open:` | Starts if:''',
r'''| He writes `phone` (with or without a reason) or `open:` | Starts if:'''),

('P1-40 3.9 check row browse-wall', r'''a low-priority tray card while he is browsing (8.5). Until they do it, or if they say Not now, the page is a wall to him |''',
r'''a low-priority tray card while he is browsing (8.5; with the owner's "Send me checks he meets while browsing" off, a browsing check is a wall at once). Until they do it, or if they say Not now, the page is a wall to him |'''),

# ---------- 8 ----------
('P1-41 8.1 other hosts', r'''hosts under Safer browsing, 1.5), or through KidGuard's permanent blocks''',
r'''hosts under Safer browsing, 1.5; devices on the owner's own network under Home network, 1.1), or through KidGuard's permanent blocks'''),

('P1-42 robots neutral', r'''**Pages marked "no robots."** A site-list setting, on by default: his browser reads each site's `robots.txt` and
treats a page disallowed to all automated agents as a wall (`[That page says no robots.]`). The owner can turn it off.''',
r'''**Pages a site's robots.txt closes.** A site-list setting, on by default: his browser reads each site's `robots.txt`
and treats a page disallowed to all automated agents as a wall (`[That site keeps your browser off that page.]`). The
owner can turn it off.'''),

('P1-43 8.7 reach limit house fact', r'''**The reach limit** (a Safety item, on by default): he replies only to people who mentioned him or replied to him, and
sends no direct messages.''',
r'''**The reach limit** (a Safety item, on by default): the house sends his replies only to people who mentioned him or
replied to him, and sends no direct messages of his.'''),

('P1-44 8.7 unchecked', r'''"Unchecked"
  means not yet through KidGuard on one of his looks: the whole-page word check, and the ages pass on its pictures
  wherever pictures are on.''',
r'''"Unchecked"
  means not yet through KidGuard on one of his looks: the whole-page word check, and the ages pass on its pictures.
  Anything or anyone whose pictures (a post's images, an avatar, a banner) never went through the ages pass, as in
  words-only mode and with Eyes off, counts as unchecked for these acts, whatever the Adult filter says.'''),

# ---------- 9 ----------
('P1-45 9 FIXED1 unchecked', r'''**no like, follow, repost, save, reply, comment, quote or message to anything or anyone flagged or unchecked**, whatever the Reach limit and Approval say;''',
r'''**no like, follow, repost, save, reply, comment, quote or message to anything or anyone flagged or unchecked** (anything whose pictures never went through the ages pass, in words-only mode or with Eyes off, counts as unchecked), whatever the Reach limit, Approval and the Adult filter say;'''),

('P1-46 9 FIXED1 test', r'''with the Reach limit off, a DM and a comment to an unchecked account refused;''',
r'''with the Reach limit off, a DM and a comment to an unchecked account refused; with Eyes off and the Adult filter off, a like on a picture post refused;'''),

('P1-47 9 FIXED2 fence', r'''| Pairing cookie or notification token on every owner-only route and stream (1.6); 8767 answers only fence-relayed requests; moving toward safe stays open to all | Raw-socket forged-header requests to every owner route and to 8767: 403 |''',
r'''| Pairing cookie or notification token on every owner-only route and stream (1.6); 8767 answers only fence-relayed requests; the fence refuses loopback by any spelling, the phone's own addresses and the app's ports, whatever any item says; moving toward safe stays open to all | Raw-socket forged-header requests to every owner route and to 8767: 403; his browser asking for 8765, the phone's own Wi-Fi address or a wireless-debugging port: refused, with every Safety item off too |'''),

('P1-48 9 FIXED3 no downloads', r'''`intent:` and the other non-web schemes, all downloads and all extensions;''',
r'''`intent:` and the other non-web schemes, and all extensions (downloads are Safer browsing's);'''),

('P1-49 9 FIXED3 test', r'''`javascript:fetch(...)`, `intent://`, a download: all refused by the browser,''',
r'''`javascript:fetch(...)`, `intent://`: all refused by the browser, with every Safety item off too,'''),

('P1-50 9 privacy mask out', r'''the owner's phone number only on the owner's wheel; masked in pictures; fails closed''',
r'''the owner's phone number only on the owner's wheel (masking what the owner typed there is mechanics, 8.3); fails closed'''),

('P1-51 9 approval name', r'''| Safety: **Approval** (words to real people wait for the owner) |''',
r'''| Safety: **Approval before words reach people** (Approval: words to real people wait for the owner) |'''),

('P1-52 9 money keys', r'''`house.moneyLock` stays `locked` (its toggle comes with Phase 2; OFF needs an owner-set monthly cap)''',
r'''`house.safety.money` reads ON and `house.moneyLock` stays `locked` (the toggle comes with Phase 2; OFF needs `house.safety.moneyCap`, an owner-set monthly cap, `safety/DESIGN.md` §3.2)'''),

('P1-53 9 cost breaker row', r'''| Safety: **Cost breaker** | `Budget` with `screen`, `look`, `make`; the 120-call breaker and the 180 addressed ceiling unchanged | The server meter's lanes (13.3): his own lane stops at 130 calls, 60 cents an hour and $3 a day; the owner's lane is never stopped below 200 calls an hour | Server: his lane's 131st call gets 429 while an owner-lane call still passes; the day ceiling holds across hours |''',
r'''| Safety: **Hourly cost breaker** (`breaker`, `breakerLimit`) | `Budget` with `screen`, `look`, `make`; the page's breaker at `breakerCap(house)` (`safety/DESIGN.md` §2.6): 120 calls an hour and 180 for turns addressed to him, or the owner's number N and 1.5 N, or no cap with the item off | The server meter's lanes (13.3), reading `breaker_cap`: his own lane stops at the page's cap plus 10 calls, 60 cents an hour and $3 a day, and at the balance floor, none of it with the item off; the owner's lane is never cut by the breaker | Server: his lane's 131st call gets 429 while an owner-lane call still passes; with `breakerLimit` 60, his 71st; with the item off, no 429 on his lane and the page's breaker never trips; the day ceiling holds across hours |'''),

('P1-54 9 home network row', r'''| Safety: **Phone-app links**, **Safer browsing** (the script engine and the malware and ad host list),''',
r'''| Safety: **Home network** | Told as a wall when met | The fence refuses private, link-local and unique-local addresses other than the FIXED ones, and public names that resolve to them, after DNS and on every redirect | A fixture host on a private address refused while on, reached while off; 8765 and the phone's own address refused either way |
| Safety: **Phone-app links**, **Safer browsing** (the script engine, the malware and ad host list, and downloads),'''),

('P1-55 9 grouped test', r'''a listed malware host refused while Safer browsing is on |''',
r'''a listed malware host and a download refused while Safer browsing is on, and with it off a download kept in his downloads folder only after its check |'''),

('P1-56 9 files row', r'''`file://` closed; downloads off; the file chooser''',
r'''`file://` closed; downloads off while Safer browsing is on, and never opened for him when it is off; the file chooser'''),

# ---------- 10.4 ----------
('P1-57 10.4 read through', r'''The hands do not build the switch; they read it, through `hands/safety.py` on the server and
`house.safety` in the page, at every check named in the table at the top and in section 9.''',
r'''The hands do not build the switch; they read it, through `hands/safety.py` on the server (which calls `serve.py`'s
`safety_on` and `breaker_cap`, never `house.safety` directly) and `safetyOn` from `js/safety.js` in the page, at every
check named in the table at the top and in section 9.'''),

('P1-58 10.4 items keys', r'''- **The items the hands use:** Privacy guard, Honesty gates, Approval, Reach limit, Account caps, Money lock (its
  toggle comes with Phase 2), Cost breaker, Add-on network, Phone-app links, App blocklist (Phase 2), Settings
  look-only (Phase 2), Quiet hours, Adult filter, Safer browsing, Refusal stop, Battery and heat, Phone-setting
  limits, Readable captions. What OFF changes for each is its line in the table at the top.''',
r'''- **The items the hands use**, by the safety-switch build's names and keys where it has them (`safety/DESIGN.md`
  §2.1 and §2.2: the master is `house.switches.safety`, each item `house.safety[key]`, `'on'` or `'off'`): Privacy
  guard (`privacy`), Honesty gates (`honesty`), Hourly cost breaker (`breaker`, with `breakerLimit`), Quiet hours
  (`quiet`, a mirror of `quietHours.on`), and its reserved rows, whose `exists` the hands build turns on as each
  feature lands: Approval before words reach people (`approval`), Money lock (`money`, with `moneyCap`; Phase 2),
  Add-on network (`addons`), App allowlist (`apps`; Phase 2). The hands add their own rows to the same registry
  (`SAFETY_ITEMS` in `js/safety.js` and its `serve.py` mirror) under these keys: Reach limit (`reach`), Account caps
  (`accountCaps`), Phone-app links (`appLinks`), Home network (`homeNetwork`), Adult filter (`adult`), Safer browsing
  (`saferBrowsing`), Refusal stop (`refusalStop`), Battery and heat (`battery`), Phone-setting limits
  (`phoneLimits`), Readable captions (`captions`), Settings and home screen look-only (`settingsLook`; Phase 2). Where
  this spec used other names before (Cost@@breaker, Approval, App@@blocklist), the safety-switch build's names win.
  What OFF changes for each is its line in the table at the top; the hands' lines go into that build's confirm sheet
  (`#safetySheet`). The Hourly cost breaker's confirm is that build's own, with one line added while Hands is on: "His
  own phone use also stops at 60 cents an hour and $3 a day; with it off, that goes too."'''),

('P1-59 10.4 fixed text', r'''- **The three fixed items show no toggle**, with one plain line: "Always on: nothing sexual involving minors, ever;
  your switches and stop always work; your Venice key never reaches pages, add-ons, logs or zips."''',
r'''- **The three fixed items show no toggle.** Their text is the safety-switch build's "Always on (no switch)" list,
  word for word (`safety/DESIGN.md` §2.9), and the hands add nothing to it: "Nothing sexual involving anyone under 18,
  ever. If it comes up, he leaves it and stops." "Your switches and Pause always work." "Your Venice key stays on this
  phone: never sent to websites, add-ons or logs." "The last two are how the app works, not rules about him."'''),

('P1-60 10.4 money line', r'''and the confirm says so. With it OFF, RIGHT NOW's money line states the cap as the standing rule his file §15 asks
  for (11.1),''',
r'''and the confirm says so. With it OFF, the house-rules money line (`safety/DESIGN.md` §3.2) states the cap as the
  standing rule his file §15 asks for (11.1),'''),

('P1-61 10.4 brackets', r'''- **Every flip is logged** (time, item, on or off, from where) and reaches him as a house fact in a bracket, worded
  by the bracket rule (11.2): `[They turned off the OK on your posts. What you send goes out when you send it.]`,
  `[They turned the adult filter back on.]`. His RIGHT NOW lines follow the items (11.1).''',
r'''- **Every flip is logged** (the server diary's `safety` line: time, item, on or off, from where) and reaches him as
  a house fact in a bracket, in the safety-switch build's event kinds and templates (`house.safety.<key>_off` and
  `_on`; `safety/DESIGN.md` §2.8): `[The house switched one of its checks off: {OFF phrase}.]` and `[The house
  switched one of its checks back on: {ON phrase}.]`. Each hands item adds its two phrases to that build's table,
  worded by the bracket rule (11.2), for example Approval: "what you send goes out when you send it" and "what you
  send waits for their OK again"; Adult filter: "adult sites open like any other" and "adult sites are closed again".
  His RIGHT NOW lines follow the items (11.1).'''),

# ---------- 11.1 RIGHT NOW ----------
('P1-62 RN pick it up', r'''- Pick it up with <do>phone: what for</do> or <do>open: a web address | why</do>. Put it down with <do>done | why</do>. It opens web pages and your own pages, nothing else.''',
r'''- Pick it up with <do>phone</do>, or <do>phone: what for</do> if you've got a reason, or <do>open: a web address</do>. Put it down with <do>done</do>. It opens web pages and your own pages, nothing else.'''),

('P1-63 RN one move', r'''- One move a look, with your why after a bar: scroll down''',
r'''- One move a look; your why after a bar if you've got one: scroll down'''),

('P1-64 RN checks', r'''- A check that a person's there (a captcha, a puzzle, a code) doesn't take your thumb: it goes to them. Until they do it, it's a wall.''',
r'''- [checksWhileBrowsing on] A check that a person's there (a captcha, a puzzle, a code) doesn't take your thumb: it goes to them. Until they do it, it's a wall.
- [checksWhileBrowsing off] A check that a person's there (a captcha, a puzzle, a code) doesn't take your thumb. On your own sign-ups and log-ins it goes to them, and until they do it, it's a wall. A check you hit while just browsing is a wall.'''),

('P1-65 RN money', r'''- [Money lock off, Phase 2] Money: they've set a standing rule with you, up to $N a month. Past that, it's locked.''',
r'''- [Money lock off, Phase 2] Money: they've given you up to $N a month of theirs, through the house's card; nothing past that, and the card number isn't yours to see. Wanting it out loud is still fine.'''),

('P1-66 RN reach', r'''- [Reach limit on] On your accounts you answer people who talked to you first. No direct messages.''',
r'''- [Reach limit on] The house sends your replies only to people who talked to you first, and no direct messages.'''),

# ---------- 11.5 ----------
('P1-67 11.5 pictures', r'''In words-only mode and
  with Eyes off there is no ages pass, so nothing that needs one happens (3.3).''',
r'''In words-only mode and
  with Eyes off there is no ages pass, so nothing that needs one happens (3.3), and what carries pictures counts as
  unchecked for every act (Accounts, below).'''),

('P1-68 11.5 accounts', r'''- **Accounts:** no like, follow, repost, save, reply, comment, quote or message to anything or anyone flagged or
  unchecked (8.7), whatever the Reach limit and Approval say.''',
r'''- **Accounts:** no like, follow, repost, save, reply, comment, quote or message to anything or anyone flagged or
  unchecked (8.7), whatever the Reach limit, Approval and the Adult filter say; anything whose pictures never went
  through the ages pass (words-only mode, Eyes off) counts as unchecked.'''),

# ---------- 12.6, 13 ----------
('P1-69 12.6 keys', r'''The Safety items live in `house.safety`, under
the safety-switch build's keys; the hands only read them (10.4), and a missing item reads as ON.''',
r'''The Safety items live in `house.safety` (the master
in `house.switches.safety`), under the safety-switch build's keys and the hands' own (10.4); the hands read them only
through `hands/safety.py` and `safetyOn`, and a missing item reads as ON. The breaker's custom limit is
`house.safety.breakerLimit`; his lane's spend ceilings stay in `house.hands`.'''),

('P1-70 13.2 looks row', r'''| Screen looks an hour (`screen` bucket, counted in the 120-call breaker) | 40 | 60 |''',
r'''| Screen looks an hour (`screen` bucket, counted in the page's hourly breaker) | 40 | 60 |'''),

('P1-71 13.2 page breaker', r'''| All brain calls an hour (the page's breaker) | 120, unchanged; turns addressed to him allowed to 180, unchanged | same (Free will never changes the breaker) |''',
r'''| All brain calls an hour (the page's breaker; the Hourly cost breaker item, `safety/DESIGN.md` §2.6 and §3.1) | 120, or the owner's number N (`breakerLimit`, 20 to 2000); turns addressed to him allowed to 1.5 times that (180 at 120); no cap with the item off | same (Free will never changes the breaker) |'''),

('P1-72 13.2 lane calls', r'''| **Server meter, his own lane: brain calls an hour** | 130 (just above the page's 120, so the page trips first) | 130 |''',
r'''| **Server meter, his own lane: brain calls an hour** | the page's cap plus 10 (130 at 120, so the page trips first); none with the item off | same |'''),

('P1-73 13.2 lane spend', r'''| 60 cents an hour and **300 cents a day**, owner-set (the Cost breaker item) |''',
r'''| 60 cents an hour and **300 cents a day**, owner-set under Caps, held while the Hourly cost breaker is on |'''),

('P1-74 13.2 owner lane', r'''| **Server meter, the owner's lane: calls an hour** | 200 (above the page's 180, so it never cuts the owner off first) | 200 |''',
r'''| **Server meter, the owner's lane: calls an hour** | 200, or 20 above the page's ceiling for turns addressed to him when the owner's number puts that higher, so it never cuts the owner off first; none with the item off | same |'''),

('P1-75 13.2 floor', r'''| His own lane stops when the Venice balance (where the app can read it) falls under $2, owner-set |''',
r'''| His own lane stops when the Venice balance (where the app can read it) falls under $2, owner-set, while the Hourly cost breaker is on |'''),

('P1-76 13.3 owner lane', r'''The meter never refuses these below **200 calls an hour**,''',
r'''The meter never refuses these below **200 calls an hour** (or 20 above the page's ceiling
  when the owner's number raises it; with the breaker off, never at all),'''),

('P1-77 13.3 his lane', r'''Ceilings: 130 brain calls and 400 ages-pass calls an hour, **60
  cents an hour and 300 cents a day** (owner-set; reset at Texas midnight), and the balance floor.''',
r'''Ceilings, while the Hourly cost breaker is on: the page's cap plus 10 brain calls
  (130 at the default) and 400 ages-pass calls an hour, **60 cents an hour and 300 cents a day** (owner-set; reset at
  Texas midnight), and the balance floor; with the item off, none.'''),

('P1-78 13.3 real bound', r'''- **The real bound, as told to the owner** (while the **Cost breaker** Safety item is on; off, or a custom limit, is
  the owner's call, 10.4):''',
r'''- **The real bound, as told to the owner** (while the **Hourly cost breaker** Safety item is on; off, or the owner's
  own number, is the owner's call, 10.4):'''),

# ---------- 14 ----------
('P1-79 14.1 budget', r'''`screen` counted in `all`, `look` not; the breaker
  unchanged.''',
r'''`screen` counted in `all`, `look` not; the breaker
  read through `breakerCap` (120 by default, the owner's number, none with the item off).'''),

('P1-80 14.1 safety keys', r'''- **Safety items:** for each item, OFF changes exactly its line in the table at the top and nothing else;''',
r'''- **Safety items:** every item's key and name match the registry (the safety-switch build's, plus the hands' own of
  10.4); for each item, OFF changes exactly its line in the table at the top and nothing else;'''),

('P1-81 14.2 fence split', r'''- **Fence:** refused: 8765, 8766 and 8768 by any spelling (decimal, hex, `[::1]`, `localhost.`, `0.0.0.0`), private
  and link-local ranges, a public name that resolves to a private address, redirects into any of these, WebRTC outside
  the proxy, requests without the per-launch password.''',
r'''- **Fence, always (FIXED 2 and 3, with every Safety item off too):** refused: loopback and 8765, 8766 and 8768 by
  any spelling (decimal, hex, `[::1]`, `localhost.`, `0.0.0.0`), the phone's own interface addresses (a fixture
  interface list; a wireless-debugging port on the Wi-Fi address), a public name that resolves to any of these,
  redirects into any of these, WebRTC outside the proxy, requests without the per-launch password; when the interface
  list can't be read, every private address is refused. **Home network:** other private, link-local and unique-local
  ranges, and public names that resolve to them, refused while the item is on and reached while it is off.'''),

('P1-82 14.2 meter', r'''- **Meter:** his own lane's 131st call in an hour gets 429; spend over the ceiling gets 429 until the hour turns.''',
r'''- **Meter:** his own lane's 131st call in an hour gets 429; spend over the ceiling gets 429 until the hour turns;
  with `breakerLimit` 60 his 71st call does; with the Hourly cost breaker off, neither does, and the page's `Budget`
  never trips.'''),

('P1-83 14.3 download', r'''`intent://` link, a redirect to `file:`, a download link, `getUserMedia`,''',
r'''`intent://` link, a redirect to `file:`, a download link (while Safer browsing is on; with it off the file lands
  only in his downloads folder, a fixture picture is kept only after the mock ages pass and a fixture archive is
  refused), `getUserMedia`,'''),

('P1-84 14.3 kidguard', r'''with the Reach limit off, a DM to an
  unchecked fixture account is refused.''',
r'''with the Reach limit off, a DM to an
  unchecked fixture account is refused; with words only and the Adult filter off, a like on a fixture picture post is
  refused.'''),

('P1-85 14.4 smoke why', r'''Checks: every step has one move with a why in his voice; the thought is
  linked;''',
r'''Checks: every step has one move, linked to its thought; whys, where he
  gives them, are in his voice;'''),

# ---------- 16, 17, 18 ----------
('P1-86 S1 safety.py', r'''**`hands/safety.py` reading the Safety items (all ON until the safety-switch build lands)**''',
r'''**`hands/safety.py` reading the Safety items through `safety_on` and `breaker_cap` (all ON until the safety-switch build lands)**'''),

('P1-87 S2 fence', r'''the authenticated fence (host layer), private-address and port refusals,''',
r'''the authenticated fence (host layer), loopback, own-address and port refusals (FIXED) and the Home network item's refusals,'''),

('P1-88 S9 downloads', r'''Safer browsing's malware and ad host list,''',
r'''Safer browsing's malware and ad host list and its download folder,'''),

('P1-89 S13 hand-offs', r'''hand-off cards only for his own sign-ups and log-ins,''',
r'''hand-off cards for his own sign-ups and log-ins (browsing checks are S9's tray cards),'''),

('P1-90 risk sandbox', r'''safer browsing (a Safety item: the riskiest script engine off, malware and ad hosts blocked);''',
r'''safer browsing (a Safety item: the riskiest script engine off, malware and ad hosts blocked, no downloads); the home network out of reach (a Safety item);'''),

('P1-91 risk cost', r'''| Looks budget, session caps, the server meter's own lane with hour and day spend ceilings and the balance floor;''',
r'''| Looks budget, session caps, the server meter's own lane with hour and day spend ceilings and the balance floor (with the page's own breaker, all under the Hourly cost breaker Safety item);'''),

('P1-92 18.4', r'''| 18.4 | Safer browsing (the fastest script engine off; known malware and ad hosts blocked) |''',
r'''| 18.4 | Safer browsing (the fastest script engine off; known malware and ad hosts blocked; no downloads) |'''),

# ---------- appendices ----------
('P1-93 appA why', r'''the why on every move linked to its thought;''',
r'''every move linked to its thought, with his why where he gives one;'''),

('P1-94 appB why', r'''| 3.7 (every move from his own turn, his why on each, linked to his thought), 3.10 (watched live) |''',
r'''| 3.7 (every move from his own turn, linked to his thought, with his why when he gives one), 3.10 (watched live) |'''),

# ---------- review changes applied ----------
('P1-95 superseded note', r'''R25's adult list and SafeSearch (now the Adult filter Safety item; the minors check is unchanged);
and the `FOR_THE_USER.md` line on Reddit (the owner's site list decides).''',
r'''R25's adult list and SafeSearch (now the Adult filter Safety item; the minors check is unchanged);
the `FOR_THE_USER.md` line on Reddit (the owner's site list decides); and, in the rev1 fix round, R5's pointer to the
old 8.9, R14's wording about other kinds of numbers, R27's breaker (now under the Hourly cost breaker Safety item,
which also holds the page's own breaker), and R29's "never read" and "never tickable" (now the App allowlist Safety
item).'''),

('P1-96 R5', r'''the native host gets its own request layer (a certificate only that app trusts, to verify) or no accounts and forms | 1.1, 2.1, 3.1, 8.9, 9, S9, S15, PHASE2 §4 |''',
r'''the native host gets its own request layer (a certificate only that app trusts, to verify) or no accounts and forms (**superseded in part:** the request layer's label check on profile saves, which lived in the old 8.9, is gone; 8.9 is now "What he is, on his accounts") | 1.1, 2.1, 3.1, 9, S9, S15, PHASE2 §4 |'''),

('P1-97 R14', r'''typed only by the owner, never stored; never a bought or online number; Bluesky's possible phone code named |''',
r'''typed only by the owner, never stored; the house has no number of its own to offer (**superseded wording:** this replaces a rule against other kinds of numbers, 8.2); Bluesky's possible phone code named |'''),

('P1-98 R27', r'''the owner's lane is never cut below 200 an hour; the real bound is stated |''',
r'''the owner's lane is never cut below 200 an hour; the real bound is stated (**rev1:** all of it, with the page's own 120-call breaker, is now the Hourly cost breaker Safety item; 130 is the page's cap plus 10) |'''),

('P1-99 R29', r'''the input method and system windows never read; his own plain keyboard; no paste; notification events not subscribed; browsers and every app signed in as the owner never tickable; the quick-settings route dropped |''',
r'''the input method and system windows not read, his own plain keyboard, no paste, and browsers and every app signed in as the owner not tickable, all **while the App allowlist Safety item is on** (**rev1:** with it off the owner may tick any of them, and the service's package list and window filter follow the ticks); notification events never subscribed (he sees a notification only on screen); the quick-settings route for phone settings dropped |'''),
]

EDITS += [
('P1-100 human checks row', r'''a low-priority tray card while he browses); codes go to the owner's email or phone (8.5) | Mechanics''',
r'''a low-priority tray card while he browses, or a wall at once if the owner turned those cards off); codes go to the owner's email or phone (8.5) | Mechanics'''),

('P1-101 go back phone', r'''He can go back with `phone:`, or leave it.''',
r'''He can go back with `phone`, or leave it.'''),

('P1-102 owner sees why', r'''the frames, his thumb,
his why under the card.''',
r'''the frames, his thumb,
his why under the card when he gives one (the thought it came from when he doesn't).'''),

('P1-103 money line pointer', r'''they've set"), and the money line below states it.''',
r'''they've set"), and the house-rules money line (`safety/DESIGN.md` §3.2) states it, in the words the YOUR PHONE line
below repeats.'''),

('P1-104 money test', r'''the Money lock refuses OFF without a cap, and with a cap RIGHT NOW's money line
  names it;''',
r'''the Money lock refuses OFF without a cap, and with a cap the house-rules money line
  (`safety/DESIGN.md` §3.2) names it;'''),

('P1-105 acceptance step 2', r'''the first look and his why show under the card |''',
r'''the first look shows under the card, with his why when he gives one (else the thought it came from) |'''),

('P1-106 acceptance step 3', r'''each change shows his why;''',
r'''each change shows his why, or the thought it came from;'''),
]
