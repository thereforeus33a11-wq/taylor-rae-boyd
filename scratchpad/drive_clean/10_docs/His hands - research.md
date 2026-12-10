# RESEARCH: what really works for his screen, eyes, ears, phone settings and accounts

Stage: feasibility research for Taylor's hands (design only). Nothing under `live` was
edited. Date of the research: 8 Dec 2026.

How to read this:
- "Read directly" means I opened the primary file or page itself (the Termux Chromium build recipe, the Termux:API
  sources, the Chrome DevTools Protocol definitions, Venice's docs, the app's own code).
- "From search excerpts" means the primary page could not be opened from this sandbox, and the claim rests on the
  quoted text a web search returned from it. These pages were blocked here: developer.chrome.com,
  developers.google.com, chromedevtools.github.io, docs.bsky.app, bsky.social, youtube.com, packages.termux.dev,
  modelcompare.dev. The design stage should treat those claims as strong but re-check them at build time.
- "Device test" means nobody can know it without trying it on the owner's phone. Section 8 lists them all.
- No model names appear here. "A vision-capable model" means any model that can look at a picture. The builder-only
  note `RESEARCH_builder_ids.txt` (same folder) holds the names and exact prices.

---

## 0. The verdicts on one page

| # | Question | Verdict |
|---|---|---|
| 1 | His own screen | **A real Chromium browser running inside Termux, driven through its DevTools connection, is the only Phase 1 option that gives him real screenshots, real taps, scrolls and typing, JavaScript sites, video and real forms.** Termux ships it (`chromium`, version 158, with `headless_shell` and `chromedriver`). The cost is phone memory, CPU and battery, plus one Android setting (the child-process limit). The proxy-plus-html2canvas idea works only as a plain reader for simple articles: no logins, no sign-ups, no video, no captchas. Driving the owner's own Chrome is technically possible but would hand his browser every one of the owner's tabs and logins, so it is out. |
| 2 | Seeing | Venice lists about a hundred vision-capable models. Images bill as ordinary input tokens: a phone screenshot is roughly 300 to 1,500 tokens. A separate "seeing pass" costs about **$0.0001 to $0.0006 per look**. Four of the vision models are end-to-end encrypted. **His current main brain cannot take pictures**, so looking means either a seeing pass in words (cheap, fits how his eyes already work) or switching his brain on look turns (about 10x the cost, and his voice was only qualified on the current model). The real cost is his *decisions*, not the looking: each full turn of his is about $0.003, and his hourly cap is 120 calls. |
| 3 | Watching and listening | YouTube: watch through the **official embedded player only**. Its captions can only be read off the screen (the caption download API needs edit rights to the video). His own page cannot see the embedded player's pixels or hear its sound; his Chromium screen can (screenshots, plus the browser's sound recorded inside Termux and turned into words on the phone). Music and podcasts: internet radio (Radio Browser), podcast feeds (RSS, Podcast Index) and Creative Commons music (Jamendo) all work, and sound played in his own page can be fed straight into his on-phone ears. **Spotify is out**: its rules ban automated use and feeding its content to an AI, and full playback needs Premium (money lock). Hearing the phone's speaker through the mic is possible with echo cancelling off, but it also hears the room. |
| 4 | Phone settings | Termux:API does wallpaper, brightness, volume, torch, notifications, a media player, clipboard, vibration, toasts, dialogs, fingerprint checks, a hardware keystore and a shared-folder (SAF) file area. Brightness needs the special "Modify system settings" grant. Volume is fully reversible (it reads back). **Wallpaper and brightness cannot be read back**, so the owner's originals must be saved before his first change. Clipboard reads are mostly blocked by Android 10+ and are a privacy risk anyway. |
| 5 | Accounts | **Safe to try: Bluesky** (no ban on automated or AI accounts found; a "bot" self-label is the recommended practice; open API). **Only as a labelled app: Reddit** (every new API app needs review since Nov 2025; automated accounts carry an [App] label since Mar 2026) **and Discord** (only bot accounts; automating a user account is banned). **Will likely ban or forbid him: Instagram, TikTok, Tumblr, Pinterest, Spotify, eBay, Depop** (each bans automated sign-up or automated use in its own terms; eBay since Feb 2026 names "LLM-driven bots" outright). **YouTube: watch through the embed, no account** (automated access banned; Google sign-up usually wants a phone number). |
| 6 | Sandboxed add-ons | Use two walls, not one: (1) run his add-on code in a small JavaScript engine compiled to WebAssembly (QuickJS), which has no network, no page, no storage and a CPU and memory limit unless the host hands them in; (2) put that inside an iframe with `sandbox="allow-scripts"` only, served from a separate origin with a "nothing allowed" content policy. Themes are tokens plus cleaned CSS with no `url()`. Known holes this closes: WebRTC is not stopped by `connect-src`, a frame can navigate itself to leak data, a busy loop can freeze his page on Android, and `allow-scripts` plus `allow-same-origin` together undo the sandbox. |
| 7 | Human pacing | Good numbers exist: reading about 238 words a minute (people read only about 20% of a page's words), 57% of viewing time above the fold, the first 10 seconds decide whether a page is kept, 1.7 seconds per feed item on a phone, typing 36 words a minute with about 2% of errors left in, app sessions of about a minute, attention moves every 47 seconds or so. Section 7 has them with sources and suggested starting values. |

One thing that runs through all of it: **human pace is for his experience, never for slipping past a site's bot
checks.** Research now exists that tunes agents' touches to fool platforms' detectors ("Turing Test on Screen", 2026).
He is not built that way: no evasion is built. He moves at a human pace because that is how a person experiences a
screen; where a site checks for a bot, he stays visible as what he is.

---

## 1. His own screen

### 1.1 The options

| | (a) Chromium inside Termux | (b) Proxy + sandboxed iframe + in-page snapshot | (c1) The phone's own Chrome over wireless debugging | (c2) Phase 2: native Android |
|---|---|---|---|---|
| Real screenshots of real pages | Yes (the browser's own compositor) | No: html2canvas redraws the page from its code, which is not a screenshot | Yes | Yes |
| JavaScript sites | Yes | Mostly broken (scripts run under the wrong origin) | Yes | Yes |
| Video | Yes (H.264 and AAC included; software decoding) | No | Yes | Yes |
| Real taps, scrolls, typing | Yes, through the browser's input pipeline | Synthetic page events only | Yes | Yes (accessibility gestures) |
| Real forms, logins, sign-ups | Yes | No (cookies, logins and captchas fail) | Yes, but in the owner's own browser | Yes |
| Owner can watch | Yes (a live frame stream into his page) | Yes | Not without leaving his page | Yes |
| Privacy | His own browser profile, separate from the owner's | His own | **Every owner tab, cookie and login is exposed** | His own space (work profile, prior art) |
| Cost | Memory, CPU, battery; one Android setting | Small | Wireless debugging must stay on | An APK, accessibility grant, Android restrictions |

### 1.2 (a) Chromium inside Termux, driven over the DevTools Protocol

**What exists (read directly).** Termux's own x11 repository builds Chromium: recipe
[`x11-packages/chromium/build.sh`](https://github.com/termux/termux-packages/tree/master/x11-packages/chromium),
version **158.0.8127.107**, maintained in the main Termux package tree. It installs three programs:
- `chromium-browser` (the full browser; needs an X display, such as a virtual one or the Termux:X11 app),
- `headless_shell` (the light, display-less build made for automation),
- `chromedriver`.

Build settings that matter:
- `proprietary_codecs = true` and `ffmpeg_branding = "Chrome"`: H.264 and AAC play, so ordinary web video works.
- `angle_enable_swiftshader = true`: the graphics run in software on the CPU (no phone GPU).
- `use_pulseaudio = true`: sound goes through PulseAudio inside Termux, which can also record it (section 3.3).
- **No Widevine** appears anywhere in the recipe. Sites that need DRM (Spotify's web player, Netflix and the like)
  will not play. Inferred from the recipe; a device test confirms it.

Install, per a community guide (an older gist says the package lived in a different repo; the recipe above shows it
is now in x11): `pkg install x11-repo` then `pkg install chromium` (and `xorg-server-xvfb` for a virtual display).
[gist](https://Gist.github.com/Akianonymus/e54f4c826786c2460047c590522d197f)

**How code drives it.** Start it with `--remote-debugging-port` (or a pipe) and speak the Chrome DevTools Protocol
(CDP) from Python (serve.py already runs Python) or Node.
- Playwright refuses to install on Android ("Unsupported platform: android",
  [issue](https://github.com/microsoft/playwright/issues/6105)).
- Puppeteer works only pointed at the system binary. Plain CDP over a websocket needs no library at all.

The exact commands (read directly from the protocol definitions,
[Input.pdl](https://github.com/ChromeDevTools/devtools-protocol/blob/master/pdl/domains/Input.pdl),
[Page.pdl](https://github.com/ChromeDevTools/devtools-protocol/blob/master/pdl/domains/Page.pdl)):

| Need | Command | Notes |
|---|---|---|
| A look at the screen | `Page.captureScreenshot` | jpeg/png/webp, quality, optional clip. Captures **only the viewport** unless `captureBeyondViewport` is set, which is exactly the "one screen at a time" rule. |
| The owner watching live | `Page.startScreencast` + `screencastFrame` / `screencastFrameAck` | jpeg frames, max width/height, every n-th frame. These frames are for the owner's view and are never sent to his brain. |
| A tap | `Input.dispatchTouchEvent` (touchStart, touchMove, touchEnd) with timestamps, or `Input.synthesizeTapGesture` (`duration` ms, default 50) | Real touch events through the browser's input pipeline. |
| A swipe or scroll | `Input.synthesizeScrollGesture` (`speed` px/s, default 800; `preventFling`; `repeatCount`), or a touchStart→touchMove…→touchEnd chain with our own timing | A hand-built chain lets the speed rise and fall like a thumb. |
| Typing | `Input.dispatchKeyEvent` per key; `Input.insertText` ("text that doesn't come from a key press, for example an emoji keyboard or an IME"); `Input.imeSetComposition` | A phone keyboard is closest to `insertText` per character or word plus the occasional backspace. |
| A phone-sized screen | `Emulation.setDeviceMetricsOverride` (for example 412×915, mobile) and `Emulation.setTouchEmulationEnabled` | Sizing only. Faking another device's identity is not part of it (section 1.6). |

Input sent this way goes through the browser's input handling like a real touch, so pages treat it as real
(trusted) input. This is common knowledge from automation tools, not a page I could open; the device test confirms it.

**Costs and risks.**
- **Memory: not measured on a phone.** Generic figures for headless Chrome are 100 to 300 MB for the browser plus 50
  to 150 MB per open page, more on media-heavy sites
  ([guide](https://dev.to/onlineproxy_io/headless-chrome-mastering-server-side-resource-orchestration-and-memory-optimization-48a3)).
  One tab at a time is the plan. Device test.
- **CPU and battery:** software graphics plus software video decoding. Video should stay at low resolution (360p to
  480p). Device test.
- **Android's child-process limit.** Android 12+ kills app-started processes beyond 32 in total ("signal 9").
  Chromium is many processes. The fix:
  - Android 14+: Developer Options → "Disable child process restrictions", then reboot.
  - Android 12L/13: an adb command.
  ([guide](https://ivonblog.com/en-us/posts/fix-termux-signal9-error/),
  [explainer](https://github.com/agnostic-apollo/Android-Docs/blob/master/en/docs/apps/processes/phantom-cached-and-empty-processes.md))
  This is the owner's one-time setting.
- **Sites will see an automated browser, and that is correct.**
  - Chrome sets `navigator.webdriver` to true under `--headless`, `--enable-automation` or `--remote-debugging-port`
    ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/webdriver)).
  - The headless build's user agent says "HeadlessChrome".
  - Many sites will challenge or refuse him because of these. Hiding them (stealth flags such as
    `--disable-blink-features=AutomationControlled`, a faked user agent, patched properties) is anti-bot evasion, and none
    of it is built.
  - Running the full browser on a virtual display avoids the "HeadlessChrome" word without faking anything. The
    automation flag stays visible either way.
- **The privacy guard and money lock must sit in front of this browser.** It reaches the web directly, not through
  serve.py's fetch. CDP's `Fetch` domain can hold every request, so the existing guard can check:
  - each URL he types or taps toward,
  - each search box he fills,
  - and block checkout and payment pages.

**Verdict:** the Phase 1 screen. It is the only option where what he sees is a real rendering, what he does is real
input, and sign-up forms are real.

### 1.3 (b) serve.py fetches the page, an iframe shows it, html2canvas "photographs" it

- html2canvas does not take a screenshot. It redraws the page from its markup. It skips images from other sites
  unless they allow cross-origin use or come through a proxy. It cannot see inside cross-origin iframes (embedded
  players, captchas, ads) and does not render plugin content
  ([FAQ](https://html2canvas.hertzen.com/faq), [docs](https://html2canvas.hertzen.com/documentation)).
- A proxied page runs under his own origin. Its scripts would then share his page's rights unless sandboxed without
  `allow-same-origin`, and that sandbox in turn breaks cookies, storage and logins.
- Captchas check the page's real domain. Google's reCAPTCHA refuses a domain not on the site owner's list
  ([domain validation](https://developers.google.com/recaptcha/docs/domain_validation), from search excerpts). A
  proxied copy on `localhost` therefore cannot even show the check to the owner. Sign-ups are impossible honestly.

**Verdict:** fine as a fallback "reader view" for plain articles when the phone is low on memory. It is not his
screen.

### 1.4 (c1) Driving the phone's own Chrome

- How it works: Wireless debugging (Developer Options) → `adb pair` / `adb connect localhost:<port>` from Termux's
  `android-tools` → `adb forward tcp:9222 localabstract:chrome_devtools_remote`. Read directly in the script of
  [AndroidChromeDevTools](https://github.com/lyc8503/AndroidChromeDevTools).
- Upside: real Chrome with the GPU, DRM and a genuine Android identity.
- Downsides that rule it out for Phase 1:
  1. The DevTools socket gives control of **all** of the owner's tabs, cookies and logged-in sessions. That breaks
     the privacy boundary outright. Whether another Chrome channel (Beta or Dev) installed as "his" browser has its
     own socket name is unconfirmed.
  2. The Wireless debugging port changes after every reboot, and the feature needs Wi-Fi.
  3. Android Chrome throttles or freezes background tabs. His browsing and the owner's view of his page would fight
     over the one Chrome window. "Chrome often closes itself in the background to save memory" (same project).

### 1.5 (c2) Phase 2: a native build (what the platform allows)

- **Taps and swipes** go through an accessibility service's `dispatchGesture` (Android 7+). Strokes continue
  smoothly with `continueStroke` (Android 8+).
- **Screenshots** go through `takeScreenshot` (Android 11+), or `takeScreenshotOfWindow` (Android 14+) for one app's
  window. Secure windows (`FLAG_SECURE`) come back blank or as an error: banking, some sign-in screens, DRM video
  ([TakeScreenshotCallback](https://developer.android.com/reference/android/accessibilityservice/AccessibilityService.TakeScreenshotCallback),
  [API 34 diff](https://developer.android.com/sdk/api_diff/34/changes/android.accessibilityservice.AccessibilityService),
  from search excerpts).
- **Getting the accessibility grant:**
  - Since Android 13, a sideloaded app's accessibility switch is blocked until the owner taps "Allow restricted
    settings" in App info ([Google help](https://support.google.com/android/answer/12623953)).
  - On Android 17 with Advanced Protection on, accessibility is limited to apps registered as accessibility tools,
    and an existing grant is revoked
    ([The Hacker News](https://thehackernews.com/2026/10/android-17-advanced-protection-locks.html),
    [heise](https://heise.de/-11210703)).
  - The owner must keep Advanced Protection off for Phase 2 to work.
- **A WebView of his own** inside the app cannot use "Sign in with Google": Google has blocked OAuth in embedded
  WebViews ("Error 403: disallowed_useragent") since 2021-2023
  ([Google blog](https://developers.googleblog.com/upcoming-security-changes-to-googles-oauth-20-authorization-endpoint-in-embedded-webviews/)).
- The prior art (`MAP_prior.md` §4) already designs his own space (a work profile), lend mode and drivers. This
  research adds nothing that changes that.

### 1.6 What he truly perceives on each screen (for the honesty rules)

| Screen | He can claim | He cannot claim |
|---|---|---|
| (a) his Chromium | What was in each screenshot he looked at; text he read off the screen in the time he spent; that he tapped, scrolled or typed (each act logged with its why) | Anything below the fold he never scrolled to; a page's contents beyond what he looked at |
| (b) reader view | The words of the passage he read | Pictures, layout, comments, ads, video |
| Phase 2 | The window in each frame he looked at | Secure screens (blank); other apps' windows |

---

## 2. Seeing

### 2.1 What Venice offers (read directly from [models](https://docs.venice.ai/overview/models), [pricing](https://docs.venice.ai/overview/pricing), [vision guide](https://docs.venice.ai/guides/features/vision))

- **103 text models carry the "Vision" label** as of 8 Dec 2026.
  - Images go in the user message as `image_url` blocks: a public URL, or a `data:image/<type>;base64,` URL. Raw
    base64 without the prefix is rejected, and SVG is not supported.
  - Not every vision model takes more than one image per request. `supportsMultipleImages` and `maxImages` in the
    Models API say which do.
- **No per-image price.** "Each image also consumes context tokens." A look costs its image tokens at the model's
  input price.
- **His current main brain is not on the vision list.** His backup brain and his search model are.
- **Four vision models are end-to-end encrypted** (private, like his main brain).
  - The README promises "only text goes to his brain, never a picture". Pictures of *his own screen* would change
    that, so the owner is told in plain words, and a private model is the default.
  - Camera frames of the owner never go.
- **Venice's cloud speech-to-text** (his ears' fallback) costs $0.0001 per second of audio, or $0.006 a minute
  ([pricing](https://docs.venice.ai/overview/pricing)).

### 2.2 How many tokens a phone screenshot is

Common open vision models spend one image token per 32×32 pixel block
([paper](https://arxiv.org/pdf/2611.26318)). Another common family uses a fixed budget the caller picks: 70, 140,
280, 560 or 1,120 tokens per image (source in the builder note).

| Screenshot | 32×32 blocks | Tokens |
|---|---|---|
| 360×800 (shrunk) | 12 × 25 | 300 |
| 412×915 (one CSS-pixel viewport) | 13 × 29 | 377 |
| 824×1830 (2× sharp) | 26 × 58 | 1,508 |
| 1080×2400 (full phone resolution) | 34 × 75 | 2,550 |

Small print (a price tag, a caption) needs the 2× size. A plain feed glance does not.

### 2.3 What one look costs (my arithmetic on Venice's listed prices)

Assumptions for a separate "seeing pass": about 300 tokens of instructions, plus the image, plus about 120 tokens of
words back.

| Way of looking | Low-res look (377 image tokens) | Sharp look (1,508) |
|---|---|---|
| Cheapest vision model ($0.075 in / $0.20 out per million) | about $0.00008 | about $0.00016 |
| A private (encrypted) mid-size vision model ($0.25 / $0.90) | about $0.0003 | about $0.0006 |
| The picture goes into **his own full turn** on a vision-capable brain (his whole identity, about 15,000 tokens, rides along) | about $0.003 (at $0.20 in) to $0.008 (his backup brain) | about the same |
| For scale: **one ordinary turn of his** today (about 15,000 tokens in, 300 out, at $0.19 / $0.88) | about $0.003 | |

So looking is cheap. **Thinking about what he saw is what costs.** And his budget counts calls (`allCallsPerHour:
120` in `js/config.js`; the "breaker" in `self.js:1141` trips on the call count, not on dollars).

### 2.4 Latency

- Venice publishes no latency figures, and I did not measure any: that would spend the owner's balance.
- Expect a few seconds per seeing pass, which happens to match how long a person takes to take in a screenful.
- Build step: ten timed calls on the chosen model, a few tenths of a cent.

### 2.5 Seeing on the phone itself (free, no network)

| Way | What it gives | Limits |
|---|---|---|
| **The visible text layer.** In his Chromium, the page's text and accessibility tree, cut to what is inside the viewport at that moment | Exactly the words on his screen, instantly | No pictures. Must be paced (he gets words at reading speed, section 7), or it becomes a data shortcut |
| OCR. Tesseract in Termux (`pkg install tesseract`); ML Kit text recognition in Phase 2 | Text inside images (memes, price tags) | Slow on a phone CPU; text only |
| Tiny vision models in Chrome on the GPU (WebGPU is on by default in Chrome 121+ on Android 12+ with Qualcomm or ARM graphics, [Chrome blog](https://developer.chrome.com/blog/new-in-webgpu-121)) | A rough caption | Weak for fashion detail; no phone speed figures found; heavy download |
| Phase 2: Android's on-device Image Description API (Google's on-phone model, through ML Kit) | One short English description | Only some recent phones; not on unlocked bootloaders; rate-limited ([ML Kit GenAI](https://developers.google.com/ml-kit/genai)) |

### 2.6 How often he can afford to look (a 15-minute browse, worked through)

| Pattern | Calls in 15 min | Cost in 15 min | Fits 120 calls/hour? |
|---|---|---|---|
| **A full turn of his on every screenful** (a look every ~10 s: 90 looks + 90 turns) | 180 | ≈ $0.31 (≈ $1.20/hour) | No: over the cap in 10 minutes |
| **He sets an intention, a seeing pass glances at each screenful, his brain wakes on what catches his eye or a decision** (90 looks + ~20 turns) | 110 | ≈ $0.09 (≈ $0.35/hour) | Only with a separate, smaller look budget |
| **Text layer first, a picture look only on image-heavy screens** (~30 looks + ~20 turns) | 50 | ≈ $0.07 | Yes |

The design stage has to choose. The research answer: a full brain turn per screenful is affordable in money for
short sessions but breaks the call cap. A look budget separate from the turn budget is needed whatever is chosen.

---

## 3. Watching and listening honestly

### 3.1 YouTube

**Official routes.**
- **The IFrame Player API** ([reference](https://developers.google.com/youtube/iframe_api_reference)).
  - The page can play, pause, seek, mute and set volume.
  - It can read the state (playing, paused, ended, buffering), the current time and the duration.
  - The title and channel come from YouTube's oEmbed endpoint.
  - The page **cannot read the player's pixels or sound**: it is a cross-origin frame. Capturing his own tab is not
    possible either: Chrome on Android does not support screen capture (`getDisplayMedia`)
    ([caniuse](https://caniuse.com/mdn-api_mediadevices_getdisplaymedia)).
- **Rules for the embed** (from search excerpts):
  - The player must be at least 200×200 px, with its controls fully shown
    ([Required Minimum Functionality](https://developers.google.com/youtube/terms/required-minimum-functionality)).
  - Don't block standard player features. Don't offer downloads or "separate or isolate" the audio or video
    ([Developer Policies guide](https://developers.google.com/youtube/terms/developer-policies-guide)).
  - The embed needs the page's referrer, or it shows "Error 153". Send `Referrer-Policy:
    strict-origin-when-cross-origin`
    ([Simon Willison](https://simonwillison.net/2025/Dec/1/youtube-embed-153-error/)).
- **Captions.** The Data API's `captions.download` requires permission to edit the video
  ([reference](https://developers.google.com/youtube/v3/docs/captions/download)), so it is useless for other
  people's videos. The unofficial "timedtext" address is not an official route and is off limits. The honest route:
  the player shows captions (`cc_load_policy=1`), and he reads them off his screen like anyone with the sound low.
- **YouTube's own Terms** forbid accessing the service "using any automated means (such as robots, botnets or
  scrapers)" except public search engines or with written permission
  ([Terms](https://www.youtube.com/t/terms), from search excerpts).
  - Him driving youtube.com itself breaks that letter.
  - The official embedded player, played visibly on his own screen, is the least-bad route.
  - No YouTube account (section 5).

**What he can truthfully perceive.**

| Where it plays | Sees | Hears |
|---|---|---|
| Embed on his own app page (Phase 1, no Chromium) | Title and channel, play state, time. **No frames.** | Only through the mic as room sound (section 3.3) |
| Embed inside his Chromium screen | The frames he looks at (each glance is a look, section 2), and the captions on them | The browser's sound recorded inside Termux, turned into words on the phone (section 3.3) |
| Phase 2, the YouTube app | Frames through accessibility screenshots | Android's playback capture (section 3.3) |

Cost of a 10-minute video with a glance every 20 seconds: 30 looks ≈ $0.01 on a private mid-size model. Ears on the
phone are free; cloud ears ≈ $0.06.

### 3.2 Music and podcasts

| Source | Route | Rules | Notes |
|---|---|---|---|
| Internet radio | [Radio Browser API](https://api.radio-browser.info): free, open, no key; find a server by DNS (`all.api.radio-browser.info`) | Community database; streams belong to the stations | Many streams lack cross-origin headers, so serve.py relays them for his ears (section 3.3) |
| Podcasts | The show's RSS feed (the audio file is an ordinary enclosure link); search through [Podcast Index](https://github.com/Podcastindex-org/docs-api) with a free key | Free "for any use" (from its docs, via search excerpts); metadata only, it hosts no audio | A podcast is words, so his ears get real sentences |
| Creative Commons music | [Jamendo API](https://developer.jamendo.com/v3.0/docs) with a free `client_id` (MP3 at 192 kbps) | Non-commercial tier; CC licence per track | A reported cap of 35,000 requests a month is from a third-party listing (unverified) |
| Spotify | **No.** Its [User Guidelines](https://www.spotify.com/legal/user-guidelines) ban using "any automated means (including bots, scrapers, and spiders), to view, access or collect" and using content to train AI. Its [Developer Policy](https://developer.spotify.com/policy/) item 14 bans feeding content into AI models. Full playback needs Premium ([Web Playback SDK](https://developer.spotify.com/documentation/web-playback-sdk)), which the money lock forbids. The embed plays clips under 30 seconds ([embed troubleshooting](https://developer.spotify.com/documentation/embeds/tutorials/troubleshooting)) | | |

### 3.3 How his ears can honestly hear what plays

1. **Straight from his own page (best, Phase 1).**
   - An `<audio>` element in his page goes through the Web Audio API into the same on-phone speech recognizer his
     ears use.
   - He hears in real time, and only what actually played.
   - Requirement: the audio must allow cross-origin use, or come through serve.py so it is same-origin. Otherwise
     Chrome feeds the tap silence ("MediaElementAudioSource outputs zeroes due to CORS access restrictions",
     [example](https://github.com/katspaugh/wavesurfer.js/issues/2014)).
   - Speech recognition catches podcast and radio talk well and song lyrics poorly. Simple on-phone sound measures
     (loudness, tempo) let him truthfully say a track was loud, fast or slow without claiming words he didn't catch.
2. **From his Chromium (Phase 1 with screen (a)).**
   - Chromium plays into PulseAudio in Termux. A null sink's monitor can be recorded with `parec` and fed to the same
     recognizer.
   - The PulseAudio mechanics are standard ([pacat](https://wiki.archlinux.org/title/Pacat),
     [null sink](https://lists.freedesktop.org/archives/pulseaudio-discuss/2020-December/031967.html)). How Termux's
     PulseAudio reaches the phone's speaker at the same time is not documented anywhere I found. Device test.
3. **Through the mic, as room sound.**
   - Works only with `echoCancellation`, `noiseSuppression` and `autoGainControl` all false. With echo cancelling
     on, the phone's own playback is likely cancelled, and how this behaves depends on the device
     ([Chrome blog](https://developer.chrome.com/blog/disabling-hardware-noise-suppression), from excerpts). Device
     test.
   - The mic also hears the owner and the room, so it is governed by the Ears switch. It is the way he hears what the
     *owner* plays out loud, like a person in the room. It is not how he listens to his own media.
4. **Phase 2: Android playback capture.** It records other apps' sound, but:
   - it needs the owner to tap "Start now" on Android's capture prompt each session (MediaProjection);
   - it needs the record-audio permission;
   - apps targeting Android 10+ allow capture by default unless they opt out
     ([Android blog](https://android-developers.googleblog.com/2019/07/capturing-audio-in-android-q.html)).

### 3.4 What he may claim (the honesty table the speech pass can check)

| He says | Allowed when |
|---|---|
| "I watched X" | He had the player on screen while it played, and he looked at it at least once |
| "In it, ..." (something visual) | A look's description holds it, at a time when the video was on screen |
| "They said ..." | His ears' words from that playback hold it |
| "The song goes ..." (lyrics) | His ears caught those words. Otherwise "I didn't catch the words" |
| "I listened to the whole thing" | Playback time ≈ the duration, and he did not leave |

---

## 4. Phone settings through Termux:API

Read directly from the command scripts ([termux-api-package](https://github.com/termux/termux-api-package/tree/master/scripts))
and the app's Java sources ([termux-api](https://github.com/termux/termux-api)). serve.py already calls
`termux-battery-status`, `termux-notification`, `termux-notification-list` and `termux-notification-remove`
(`serve.py:272-274`, `1297`, `1362`, `1434-1456`), so new commands plug into the same runner.

| What | Exact command | Android permission | Reversible? |
|---|---|---|---|
| Wallpaper | `termux-wallpaper -f <file>` (home), add `-l` for the lock screen; `-u <url>` downloads by itself | `SET_WALLPAPER` (granted automatically) | **No read-back command.** Save the owner's current wallpaper (they pick the file once) before his first change. Never use `-u`: that download skips serve.py's privacy gate. Fetch through serve.py, then `-f`. |
| Brightness | `termux-brightness <0-255>` or `termux-brightness auto` | **"Modify system settings" for Termux:API** (`WRITE_SETTINGS`). The first call opens Android's settings page and does nothing until the owner allows it (`TermuxApiReceiver.java`) | No getter in Termux:API. Restore to `auto` or to the owner's chosen level. Whether Android's `settings get system screen_brightness` can be read from Termux is a device test. |
| Volume | `termux-volume` (no arguments: JSON of every stream with its volume and maximum) / `termux-volume <stream> <level>`; streams `alarm, music, notification, ring, system, call` | None for music. Ring and notification changes can be refused while Do Not Disturb is on (unverified) | **Yes**: read first, restore after. Limit him to `music`. |
| Torch | `termux-torch on` / `off` | None (Android's torch call) | Yes. Fails while a camera holds the flash. |
| His notifications | `termux-notification -t <title> -c <text> --id <id> [--button1 <text> --button1-action <cmd>] [--ongoing] [--priority low] [--sound] [--vibrate 200,100] [--type media --media-play <cmd> …]`; `termux-notification-remove <id>` | Android 13+ asks to allow Termux:API notifications | Yes (remove by id) |
| A media player | `termux-media-player play <file>` / `play` / `pause` / `stop` / `info` | None | Yes. **Local files only**: no streams. |
| Clipboard | `termux-clipboard-set <text>`; `termux-clipboard-get` | Android 10+ lets only the app in front (or the keyboard) read the clipboard, so a background read usually returns nothing | Set: yes. Get: **don't**. The clipboard holds the owner's own copied text (privacy). |
| Small things | `termux-vibrate -d <ms>`, `termux-toast <text>` | None | Yes |
| Owner confirmations | `termux-dialog …`; `termux-fingerprint` | Biometric prompt | Useful for "the owner OKs this post" |
| A hardware-held key | `termux-keystore generate <alias> [-a RSA\|EC] [-u <seconds after unlock>]`, `sign`, `verify`, `list`, `delete` | None | **Sign and verify only, no encrypt.** For the password vault the design could derive its key from a fixed RSA signature, because PKCS#1 v1.5 signatures are deterministic, so the key never leaves the phone's secure hardware. A design idea, unverified. |
| The owner's shared folder | `termux-saf-managedir` (the owner picks a folder once), then `termux-saf-ls / -read / -write / -mkdir / -rm / -stat <uri>` | Android's own folder picker | Matches the design: no files beyond a folder the owner shares. |

**Not wired (privacy, and his own paths for eyes and ears):** `termux-sms-*`, `termux-telephony-call`, `termux-contact-list`,
`termux-call-log`, `termux-location`, `termux-camera-photo`, `termux-microphone-record` (his eyes and ears have their
own switched paths), `termux-wifi-enable`, `termux-infrared-*`, `termux-usb`, `termux-nfc`, `termux-share`,
`termux-open-url` (it opens the owner's browser), `termux-download`, `termux-tts-speak` (not his voice).

Note: the Termux:API app's manifest requests many permissions (SMS, contacts, location and more). Only what the owner
actually grants works, and the setup screen should say which grants his hands use: notifications, "Modify system
settings", the shared folder.

---

## 5. Accounts

What "he signs up, he uses" meets on each site. "Bot label" is what the site asks of automated accounts.
"Checks" are what a sign-up usually throws (handed to the owner, never solved by code). Primary pages were blocked
here, so most lines are from search excerpts, with links.

| Site | Automated or AI-run accounts | Bot label | Sign-up checks | Official API | Verdict |
|---|---|---|---|---|---|
| **Bluesky** | No ban found. The community guidelines (in force 15 Oct 2025) ask accounts to "Be Authentic" and ban spam; one commentator sums the stance up as "they ban accounts nobody is accountable for", not AI accounts ([guidelines](https://bsky.social/about/support/community-guidelines), [commentary](https://dev.to/max-ai-dev/real-humans-only-1i8f)) | The developer docs recommend a self-label with value `bot`. Bots should only like, repost or reply to people who tagged them (secondhand, [summary](https://opentweet.io/how-to/build-a-bluesky-bot)). A profile "automation label" was reported in 2026 but is unconfirmed | Email; a phone SMS code reported; hCaptcha reported ([BetaNews](https://betanews.com/article/x-twitter-alternative-bluesky-opens-sign-ups-for-everyone), [AppleVis](https://applevis.com/comment/220769)) | AT Protocol, open; app passwords | **Safe to try first.** Disclose in the bio, self-label `bot`, never reply uninvited. |
| **Reddit** | Allowed only as declared automation. Since 11 Nov 2025 every new API credential needs a reviewed request under the Responsible Builder Policy, and "app accounts should solely be used to perform app functions". Since 31 Mar 2026 automated accounts carry an [App] label. Accounts showing automation may be asked to "verify humanness" ([TechCrunch](https://techcrunch.com/2026/03/25/reddit-bots-new-human-verification-requirements), [Help Net Security](https://www.helpnetsecurity.com/2026/03/26/reddit-human-verification-changes/), [policy mirror](https://kapook.pages.dev/bl-https://support.reddithelp.com/hc/articles/42728983564564)) | [App] | Email; human verification on suspicion (passkeys, third-party checks) | Yes, by application | **Only as a registered, labelled app account.** The owner passing a humanness check *for him* would misrepresent him, which is against the policy and the honesty line. |
| **Discord** | "Automating normal user accounts (self-bots) … is forbidden" and "Each account must be associated with a human, not a bot" ([support](https://support.discord.com/hc/articles/115002192352), [guidelines](https://discord.com/guidelines)) | Bot accounts are marked as apps | Not applicable to bot accounts (made in the developer portal) | Yes (bot API) | **Only as a bot app** the owner adds to the owner's own server. He cannot "sign up" as a user. |
| **Tumblr** | User Guidelines (modified 9 Jan 2026): "Don't register accounts or post content automatically, systematically, or programmatically." The ToS carves out the published API ([guidelines](https://www.tumblr.com/policy/user-guidelines)) | none | Email, captcha | Yes (OAuth) | **Sign-up by him is banned.** Posting only through the API, if at all. Likely ban. |
| **Pinterest** | ToS bars accessing content "through automated means" without permission; its bot detection blocks accounts ([provision](https://conductatlas.com/platform/pinterest/pinterest-terms-of-service/provision/CA-P-023734/prohibition-on-unauthorized-data-scraping/), [help](https://help.pinterest.com/en/article/bot-on-your-network)) | none | Email, captcha | Yes, with app registration | **Likely ban** for an account he drives. |
| **Instagram** | "You can't attempt to create accounts or access or collect information in unauthorized ways. This includes creating accounts or collecting information in an automated way without our express permission." ([Terms](https://help.instagram.com/581066165581870)) | Meta labels AI-made media | Email or phone code, captcha, sometimes a selfie video | Only for business or creator accounts | **Will likely ban.** Don't. |
| **TikTok** | Terms reportedly ban "automated bots" and scraping (secondary: [summary](https://www.latestly.com/technology/tiktok-terms-and-conditions-in-us-updated-7287652.html)). Realistic AI content must be labelled ([help](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content)) | AI-content label | Phone or email code, captcha | Business APIs only | **Will likely ban.** Don't. |
| **YouTube / Google** | ToS bans automated access (section 3.1). A Google sign-up often asks for a phone number, and since May 2026 new accounts in some regions get 5 GB instead of 15 GB without one ([Google help](https://support.google.com/accounts/answer/114129), [Engadget](https://engadget.com/2173013/new-google-accounts-may-only-get-5gb-free-storage-unless-you-link-a-phone-number)) | none | Phone, sometimes | Data API (read) | **Watch through the embed, no account.** |
| **Spotify** | Banned (section 3.2) | | | | **No.** |
| **eBay** (look only) | The User Agreement in force since 20 Feb 2026 bans "robot, spider, scraper, data mining tools … or other automated means" and names "buy-for-me agents, LLM-driven bots, or any end-to-end flow that attempts to place orders without human review" ([The Register](https://www.theregister.com/2026/01/22/ebay_updates_legalese_to_ban/), [Value Added Resource](https://www.valueaddedresource.net/ebay-bans-ai-agents-updates-arbitration-user-agreement-feb-2026/)) | none | | Yes, for registered developers | **No, even for looking.** |
| **Depop** (look only) | The Terms (29 Mar 2026) bar collecting data except as the Terms allow; new US terms from 1 Jan 2027 reportedly add AI-agent restrictions ([Terms](https://depophelp.zendesk.com/hc/en-gb/articles/360001773148), [report](https://www.valueaddedresource.net/depop-us-terms-january-2027/), unverified) | none | | No public API | **Risky.** Treat as no. |

**Laws that touch disclosure (for completeness).**
- California's B.O.T. Act (Bus. & Prof. Code §17941): a bot posing as a human to sell or to sway votes must
  disclose, and disclosure is a full defence
  ([text](https://law.justia.com/codes/california/2019/code-bpc/division-7/part-3/chapter-6/section-17941/)).
- The EU AI Act's Article 50: people must be told they are dealing with an AI system. In force since 2 Aug 2026
  ([Cooley](https://cooley.com/news/insight/2026/2026-08-03-eu-ai-act-transparency-obligations-take-effect-2-august-2026)).
- Both ask for disclosure in those cases. The owner decided (AP) that no extra disclosure rule is added; his own doc governs how he handles it.

**For the design: a human check is a stop sign unless the site allows declared automation.**
- The owner's decision is that captchas and codes are handed to the owner. That stands for a site that welcomes a
  declared automated account (Bluesky).
- Where a site's check exists to confirm "a real person runs this account" (Reddit's humanness check, Google's phone
  check for a personal account), the owner completing it makes a false statement about him. The design should treat
  those as "this site isn't for him" rather than as a hand-off.

---

## 6. Sandboxing his add-ons in a web page

### 6.1 The walls that work

1. **A JavaScript engine inside WebAssembly (QuickJS, through `quickjs-emscripten`)**
   ([README](https://github.com/justjake/quickjs-emscripten)).
   - It can "safely evaluate untrusted Javascript". Inside it there is no `fetch`, no WebRTC, no DOM, no storage, no
     timers and no access to his page, unless the host hands in a function.
   - CPU is limited by an interrupt handler (a deadline), and memory and stack by `setMemoryLimit` /
     `setMaxStackSize`.
   - One runtime per add-on.
   - This wall is what makes "no network, no guards, no key, no records, no core" true by construction, not by browser
     settings.
2. **His add-on's output is data, not code.**
   - A widget returns a small description of what to draw (boxes, text, his colours, shapes). The host draws it with
     its own trusted code and a strict whitelist.
   - A theme is a set of colour, font and spacing tokens plus cleaned CSS: no `url()`, no `@import`, no external
     fonts, scoped to his own panel so it can never restyle the owner's switches.
3. **Defence in depth: a sandboxed frame from another origin.**
   - Run the QuickJS host inside `<iframe sandbox="allow-scripts">`. **Never add `allow-same-origin`**: MDN warns
     that the two together let the frame remove its own sandbox
     ([MDN iframe](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/iframe),
     [web.dev](https://web.dev/articles/sandboxed-iframes)).
   - Without it the frame gets an opaque origin, so all same-origin checks fail and it has no cookies,
     `localStorage` or IndexedDB of its own.
   - Serve the frame from a separate origin (for example another port) with these response headers:
     - `Content-Security-Policy: default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self'
       'unsafe-inline'; img-src data: blob:; connect-src 'none'; frame-src 'none'; form-action 'none'; base-uri
       'none'`
     - a `Permissions-Policy` that denies camera, microphone, geolocation and the like.
     - Give the iframe an empty `allow` attribute as well.
4. **Talk over one MessageChannel.**
   - A sandboxed frame's origin is the string `"null"`, so origin checks are useless. The host must check
     `event.source === frame.contentWindow`, and any check that compares against `"null"` is a known bypass
     ([Detectify](https://labs.detectify.com/2016/12/08/the-pitfalls-of-postmessage/),
     [OWASP](https://owasp.org/www-project-web-security-testing-guide/v42/4-Web_Application_Security_Testing/11-Client-side_Testing/11-Testing_Web_Messaging)).
   - Hand the frame one `MessageChannel` port at start-up and talk only over it. A fixed message vocabulary;
     everything else dropped.
5. **serve.py already refuses it.** Its `/api` refuses any browser Origin other than his page and any `Sec-Fetch-Site`
   of `cross-site` or `same-site` (read in `serve.py`). A frame with origin `null`, or on another port, cannot reach
   the switches, his papers or the key. Keep it that way: **never serve add-ons from his page's own origin.**

### 6.2 Known holes, and which wall closes each

| Hole | Closed by |
|---|---|
| `allow-scripts` + `allow-same-origin` = no sandbox | Never set `allow-same-origin` |
| WebRTC sends data anywhere; CSP `connect-src` does not cover it; the CSP `webrtc` directive is specified but no browser ships it ([Mozilla bug](https://bugzilla.mozilla.org/show_bug.cgi?id=1783489), [W3C issue](https://github.com/w3c/webappsec-csp/issues/92)) | QuickJS (no RTCPeerConnection inside it) |
| The frame navigating *itself* to `https://evil/?data` (the sandbox stops top navigation and popups, not self-navigation; CSP's old `navigate-to` was dropped) | QuickJS (no `location`). Plus the host page's own CSP `frame-src` naming only the add-on origin. Plus no `allow-top-navigation` or `allow-popups` |
| Images, fonts or CSS `url()` leaking data in the address | CSP `img-src data: blob:`, no `font-src`; theme CSS cleaned of `url()` |
| A busy loop freezing his page. On Android, Chrome isolates sites in separate processes only for sites people log into, on phones with 2 GB+ ([Site Isolation](https://chromium.org/Home/chromium-security/site-isolation)), so a sandboxed frame may share his page's process | The QuickJS interrupt deadline, or the engine in a Worker that can be terminated |
| An add-on reading his records or mood | It gets only what the host passes in: never the key, guards, records or the core. A read-only "his look and mood" value, if the design allows it |
| Storage between add-ons | Opaque origin: no storage. The host keeps each add-on's small state in its own capped, versioned slot. The owner's one-tap undo restores the previous version |

---

## 7. Human pacing: numbers with sources

| What | Number | Source |
|---|---|---|
| Silent reading speed (adults, English) | **238 words/min** non-fiction, 260 fiction; 183 aloud (190 studies) | [Brysbaert 2019](https://www.Gwern.net/doc/psychology/linguistics/2019-brysbaert.pdf) |
| Reading on a phone | Slightly slower than a computer; comprehension about the same for easy texts; harder texts slow down more on a phone | [NN/g](https://www.nngroup.com/articles/mobile-content/) |
| How much of a page people read | At most **28%** of the words in the time they stay, **about 20%** realistically (average page 593 words) | [Nielsen 2008](https://www.nngroup.com/articles/how-little-do-users-read/), from Weinreich et al. |
| Skimming | Faster reading costs comprehension; skimming gives "moderate comprehension" | [Rayner et al. 2016](https://www.psychologicalscience.org/publications/speed_reading.html) |
| Where attention goes on a page | **57%** of viewing time above the fold; **74%** in the first two screenfuls | [NN/g 2018](https://www.nngroup.com/articles/scrolling-and-attention/) |
| Stay or leave | The **first 10 seconds** decide; leaving is very likely early and the curve flattens after about **30 s** | [Liu, White, Dumais 2010](https://www.microsoft.com/en-us/research/publication/understanding-web-browsing-behaviors-through-weibull-analysis-of-dwell-time/), read by [NN/g](https://nngroup.com/articles/how-long-do-users-stay-on-web-pages/) |
| A feed item | **1.7 s** per item on a phone (2.5 s on a computer); recall measurable after 0.25 s; news posts in feeds 1.4 s on average (2023) | [Fors Marsh for Facebook, 2016](https://www.itweb.co.za/article/mobile-content-easier-to-consume-recall/VKA3WwMdVeRvrydZ) |
| Phone typing speed | **36.2 words/min** average; **2.3%** of errors left uncorrected; two thumbs 38, one finger 29; 74% use two thumbs; only 14% type with no autocorrect, suggestions or swipe (37,370 people) | [Palin et al. 2019](https://www.pokristensson.com/pubs/PalinEtAlMobileHCI2019.pdf), [Aalto](https://aalto.fi/en/news/smartphone-typing-speeds-catching-up-with-keyboards) |
| Per character (derived) | 36.2 wpm × 5 characters ≈ 3 characters/s ≈ **330 ms per character** on average, with fast bursts inside words and pauses between them | arithmetic on the above |
| Tap hold and long-press | Long-press thresholds are commonly set around **500 ms**. I found no general population figure for how long a finger stays down; one touch-timing study (of blind users) saw some people's average taps at 100-300 ms. CDP's tap default (50 ms) looks short next to that. A device test with the owner's own taps would settle a good range | [study](https://arxiv.org/pdf/1402.1036), CDP Input.pdl |
| App session length | About **72 s** on average (4,100 Android users) | [Böhmer et al. 2011](https://www.brenthecht.com/papers/bhecht_mobilehci2011_sleepbirds.pdf) |
| Micro-use | About **40%** of app launches last under **15 s** | [Ferreira et al. 2014](https://findanexpert.unimelb.edu.au/scholarlywork/1189919-contextual-experience-sampling-of-mobile-application-micro-usage), [NN/g microsessions](https://www.nngroup.com/articles/mobile-microsessions/) |
| Attention on one screen before switching | About **47 s** (studies 2016-2020; it was 2.5 min in 2003); half of interruptions are self-interruptions | [Gloria Mark, UC](https://www.universityofcalifornia.edu/news/how-sharpen-your-attention-and-meet-your-goals-2024) |
| Agents being told apart from people by touch | Platforms can tell agents by "mechanical touch kinematics and rigid temporal rhythms"; the paper frames humanising as beating detectors | [Turing Test on Screen, 2026](https://arxiv.org/abs/2604.09574) (read as a warning, section 0) |

**Suggested starting values for the design (derived from the table; tune by watching him):**
- **Reading:**
  - he gets visible text at about 240 words/min times a skim factor (about 0.3 on a feed or a shop page, 0.8 on an
    article he chose);
  - a screenful of text takes 5 to 30 s;
  - pages he isn't sold on in the first 10 s, he tends to leave.
- **Scrolling:**
  - about two-thirds of his time on a page goes to the first two screenfuls;
  - a flick takes about 100 to 250 ms;
  - a pause of 1 to 3 s follows each flick in a feed, longer when something catches his eye.
- **Typing:**
  - about 3 characters/s with word-level bursts;
  - a slip roughly every 30 to 50 characters, mostly fixed with a backspace;
  - about 2% left in casual text;
  - nothing left in passwords or codes, because the vault fills those, not him.
- **Taps:**
  - 300 to 1,200 ms from seeing a target to touching it, longer for small or far targets;
  - the touch held for 60 to 150 ms.
- **Sessions:** most are short (under a minute or a few minutes). He drifts after around 45 s to a few minutes unless
  something holds him. Boredom, energy and his night-owl clock (`life.js`) bend all of it.

---

## 8. Device tests the build must run first (nothing above can settle these)

1. `pkg install x11-repo chromium` on the owner's phone: does `headless_shell --remote-debugging-port` start? Memory
   with one shopping page open; with a 480p video playing.
2. Android's child-process limit: is "Disable child process restrictions" needed and set? Does Chromium survive
   30 minutes?
3. CDP: screenshot time for 412×915 JPEG; touch, scroll and `insertText` work on a normal page and a React page.
4. Video in Chromium: does a YouTube embed play (H.264/VP9)? CPU and battery for 5 minutes.
5. PulseAudio: can Chromium's sound be recorded (`parec` on a null-sink monitor) while still playing out loud?
6. A seeing pass: ten timed calls to the chosen private vision model, at 377 and 1,508 image tokens (a few tenths of
   a cent).
7. Termux:API: the brightness grant flow; can Termux read the current brightness; `termux-volume` JSON; wallpaper
   save and restore; `termux-clipboard-get` from the background (expected empty); `termux-keystore` sign is
   repeatable for RSA.
8. Mic hearing the speaker with echo cancelling, noise suppression and auto gain off. Check
   `getSettings().echoCancellation` on the device.
9. Owner taking the wheel: the owner's taps on his screen's live view, forwarded to Chromium (needed for captcha
   hand-offs).

---

## 9. Sources (all links used above)

Screen and browser:
- Termux Chromium recipe: https://github.com/termux/termux-packages/tree/master/x11-packages/chromium
- Termux Chromium launcher: https://github.com/termux/termux-packages/blob/master/x11-packages/chromium/chromium-launcher.sh.in
- Chromium on Termux gist: https://Gist.github.com/Akianonymus/e54f4c826786c2460047c590522d197f
- Playwright on Android issue: https://github.com/microsoft/playwright/issues/6105
- CDP Input: https://github.com/ChromeDevTools/devtools-protocol/blob/master/pdl/domains/Input.pdl
- CDP Page: https://github.com/ChromeDevTools/devtools-protocol/blob/master/pdl/domains/Page.pdl
- navigator.webdriver: https://developer.mozilla.org/en-US/docs/Web/API/Navigator/webdriver
- Headless memory guide: https://dev.to/onlineproxy_io/headless-chrome-mastering-server-side-resource-orchestration-and-memory-optimization-48a3
- Child-process limit: https://ivonblog.com/en-us/posts/fix-termux-signal9-error/ ,
  https://github.com/agnostic-apollo/Android-Docs/blob/master/en/docs/apps/processes/phantom-cached-and-empty-processes.md
- Phone Chrome over adb: https://github.com/lyc8503/AndroidChromeDevTools ,
  https://developer.chrome.com/docs/devtools/remote-debugging
- getDisplayMedia not on Chrome Android: https://caniuse.com/mdn-api_mediadevices_getdisplaymedia
- html2canvas: https://html2canvas.hertzen.com/faq , https://html2canvas.hertzen.com/documentation
- reCAPTCHA domains: https://developers.google.com/recaptcha/docs/domain_validation
- Accessibility screenshots: https://developer.android.com/reference/android/accessibilityservice/AccessibilityService.TakeScreenshotCallback
- Restricted settings: https://support.google.com/android/answer/12623953
- Android 17 Advanced Protection: https://thehackernews.com/2026/10/android-17-advanced-protection-locks.html , https://heise.de/-11210703
- OAuth in WebViews: https://developers.googleblog.com/upcoming-security-changes-to-googles-oauth-20-authorization-endpoint-in-embedded-webviews/

Seeing:
- Venice models: https://docs.venice.ai/overview/models
- Venice pricing: https://docs.venice.ai/overview/pricing
- Venice vision guide: https://docs.venice.ai/guides/features/vision
- Image tokens per 32×32 block: https://arxiv.org/pdf/2611.26318
- WebGPU on Android: https://developer.chrome.com/blog/new-in-webgpu-121
- ML Kit GenAI: https://developers.google.com/ml-kit/genai

Watching and listening:
- YouTube IFrame API: https://developers.google.com/youtube/iframe_api_reference
- YouTube minimum functionality: https://developers.google.com/youtube/terms/required-minimum-functionality
- YouTube developer policies guide: https://developers.google.com/youtube/terms/developer-policies-guide
- YouTube captions.download: https://developers.google.com/youtube/v3/docs/captions/download
- YouTube Terms: https://www.youtube.com/t/terms
- Error 153: https://simonwillison.net/2025/Dec/1/youtube-embed-153-error/
- Radio Browser: https://api.radio-browser.info
- Podcast Index docs: https://github.com/Podcastindex-org/docs-api
- Jamendo: https://developer.jamendo.com/v3.0/docs
- Spotify user guidelines: https://www.spotify.com/legal/user-guidelines
- Spotify developer policy: https://developer.spotify.com/policy/
- Spotify Web Playback SDK: https://developer.spotify.com/documentation/web-playback-sdk
- Spotify embed troubleshooting: https://developer.spotify.com/documentation/embeds/tutorials/troubleshooting
- Web Audio and cross-origin silence: https://github.com/katspaugh/wavesurfer.js/issues/2014
- Chrome mic processing: https://developer.chrome.com/blog/disabling-hardware-noise-suppression
- PulseAudio recording: https://wiki.archlinux.org/title/Pacat ,
  https://lists.freedesktop.org/archives/pulseaudio-discuss/2020-December/031967.html
- Android playback capture: https://android-developers.googleblog.com/2019/07/capturing-audio-in-android-q.html

Phone settings:
- Termux:API command scripts: https://github.com/termux/termux-api-package/tree/master/scripts
- Termux:API app sources: https://github.com/termux/termux-api
- Android 10 clipboard limits: https://developer.android.com/about/versions/10/privacy/changes

Accounts:
- Bluesky guidelines: https://bsky.social/about/support/community-guidelines
- Bluesky developer guidelines: https://docs.bsky.app/docs/support/developer-guidelines
- Bluesky bot practice (secondhand): https://opentweet.io/how-to/build-a-bluesky-bot
- Bluesky stance (opinion): https://dev.to/max-ai-dev/real-humans-only-1i8f
- Bluesky sign-up: https://betanews.com/article/x-twitter-alternative-bluesky-opens-sign-ups-for-everyone , https://applevis.com/comment/220769
- Reddit 2026: https://techcrunch.com/2026/03/25/reddit-bots-new-human-verification-requirements ,
  https://www.helpnetsecurity.com/2026/03/26/reddit-human-verification-changes/
- Reddit Responsible Builder Policy (mirror): https://kapook.pages.dev/bl-https://support.reddithelp.com/hc/articles/42728983564564
- Discord self-bots: https://support.discord.com/hc/articles/115002192352 ; guidelines: https://discord.com/guidelines
- Tumblr: https://www.tumblr.com/policy/user-guidelines
- Pinterest: https://conductatlas.com/platform/pinterest/pinterest-terms-of-service/provision/CA-P-023734/prohibition-on-unauthorized-data-scraping/ ,
  https://help.pinterest.com/en/article/bot-on-your-network
- Instagram Terms: https://help.instagram.com/581066165581870
- TikTok: https://www.latestly.com/technology/tiktok-terms-and-conditions-in-us-updated-7287652.html ,
  https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content
- Google sign-up: https://support.google.com/accounts/answer/114129 ,
  https://engadget.com/2173013/new-google-accounts-may-only-get-5gb-free-storage-unless-you-link-a-phone-number
- eBay: https://www.theregister.com/2026/01/22/ebay_updates_legalese_to_ban/ ,
  https://www.valueaddedresource.net/ebay-bans-ai-agents-updates-arbitration-user-agreement-feb-2026/
- Depop: https://depophelp.zendesk.com/hc/en-gb/articles/360001773148 , https://www.valueaddedresource.net/depop-us-terms-january-2027/
- California B.O.T. Act: https://law.justia.com/codes/california/2019/code-bpc/division-7/part-3/chapter-6/section-17941/
- EU AI Act Art. 50: https://cooley.com/news/insight/2026/2026-08-03-eu-ai-act-transparency-obligations-take-effect-2-august-2026

Sandboxing:
- iframe sandbox: https://developer.mozilla.org/en-US/docs/Web/HTML/Element/iframe , https://web.dev/articles/sandboxed-iframes
- postMessage pitfalls: https://labs.detectify.com/2016/12/08/the-pitfalls-of-postmessage/ ,
  https://owasp.org/www-project-web-security-testing-guide/v42/4-Web_Application_Security_Testing/11-Client-side_Testing/11-Testing_Web_Messaging
- WebRTC and CSP: https://bugzilla.mozilla.org/show_bug.cgi?id=1783489 , https://github.com/w3c/webappsec-csp/issues/92
- Site Isolation on Android: https://chromium.org/Home/chromium-security/site-isolation
- QuickJS in WebAssembly: https://github.com/justjake/quickjs-emscripten

Pacing:
- Brysbaert 2019: https://www.Gwern.net/doc/psychology/linguistics/2019-brysbaert.pdf
- NN/g mobile reading: https://www.nngroup.com/articles/mobile-content/
- Nielsen 2008: https://www.nngroup.com/articles/how-little-do-users-read/
- Rayner 2016: https://www.psychologicalscience.org/publications/speed_reading.html
- NN/g scrolling 2018: https://www.nngroup.com/articles/scrolling-and-attention/
- Dwell time: https://www.microsoft.com/en-us/research/publication/understanding-web-browsing-behaviors-through-weibull-analysis-of-dwell-time/ ,
  https://nngroup.com/articles/how-long-do-users-stay-on-web-pages/
- Feed time: https://www.itweb.co.za/article/mobile-content-easier-to-consume-recall/VKA3WwMdVeRvrydZ
- Typing: https://www.pokristensson.com/pubs/PalinEtAlMobileHCI2019.pdf , https://aalto.fi/en/news/smartphone-typing-speeds-catching-up-with-keyboards
- Tap timing: https://arxiv.org/pdf/1402.1036
- App sessions: https://www.brenthecht.com/papers/bhecht_mobilehci2011_sleepbirds.pdf
- Micro-use: https://findanexpert.unimelb.edu.au/scholarlywork/1189919-contextual-experience-sampling-of-mobile-application-micro-usage ,
  https://www.nngroup.com/articles/mobile-microsessions/
- Attention: https://www.universityofcalifornia.edu/news/how-sharpen-your-attention-and-meet-your-goals-2024
- Agent touch detection: https://arxiv.org/abs/2604.09574
