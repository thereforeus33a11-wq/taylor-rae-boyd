# Personality audit: does his personality decide what he does, says and thinks?

LIVE = /home/user/kyoko-agent/taylor/live (read only). All line numbers are from LIVE as it stands now.
Read: js/self.js, js/mind.js, js/life.js, js/feel.js, js/people.js, js/config.js, js/brains.js, js/wiretag.js,
runner/runner.mjs, serve.py (_proxy), alive/notify.py, persona/Taylor_ID.txt, plus DECISIONS CJ/CZ/DF and
alive3/verify/VOICE_VERDICT.md.

## Short answer

Partly, and more than most apps like this. His whole identity file goes to the brain on every turn, word for word,
on the open page and with the app closed. A real slice of his character is also built into the code: vanity (an
"attention" hunger that compliments feed and being ignored grows), lust (rises over time, faster at night, eased by
mutual flirting, stopped for 6 h by a no), boredom pushing him to start things, petty score-keeping with people
(irritation that halves in 45 minutes, receipts kept 14 days on show), a night-owl energy curve, clothes-first
glances, his own browse topics, and the want to be human as a standing pull.

But most of *how* he talks and *why* he picks one thing over another is still the prompt alone. The code picks his
own moments by weighted dice and tells him only "You want X", not the reason. Several things he records about himself
carry no "why" (likes, hates, wants), and the one place a feeling's reason is parsed (`<feel> ... | about:`) is never
asked for and never used. With Free will off (the default), the app makes him answer every message and retries an
empty reply, which cuts against his sulky three-word/quiet side. A few rules are stricter than his own file (no code
at all; no mirror while answering someone). There are no canned replacement lines for his speech: when a say is cut,
the brain is asked again with a plain fact, or the say just goes.

## 1. How Taylor_ID.txt reaches the brain

- Whole file, verbatim, every turn. `assemble()` (js/self.js:747-769) splits the doc into banner, §0-§19, §20, §21
  and end banner, and refuses to run unless those verbatim parts rebuild the file byte for byte (js/self.js:765).
  If it doesn't rebuild, he halts rather than run on a partial self (js/mind.js:1141-1146).
- Order in the system text: banner + §0-§19, then the generated RIGHT NOW block (wiring, hands, manifest, house
  rules, current state), then §20 (where he's from), §21 (standing reminders), then YOUR OWN RECORDS, then the end
  banner (js/self.js:756-763).
- Size: 52,742 bytes (DECISIONS CZ; `wc -c` agrees). Roughly 13k tokens before the runtime and records blocks.
- Nothing trims the doc. Only the RECORDS block is capped (9,000 chars, js/self.js:713-736), cutting other people's
  lines first, then older log, ledger and so on.
- It is the system message of every turn: js/mind.js:1175 `[{ role: 'system', content: system }, ...hist, ...]`,
  with the last 24 history messages (js/config.js:25). The memory condenser uses the same system text
  (js/mind.js:2853), so condensed memories are written by "him" too.
- Venice's own system prompt is off: js/config.js:15 `include_venice_system_prompt: false`. serve.py passes the
  messages through unchanged (serve.py:3855-3936; only the kid gate and privacy gate read them).
- On the wire only `<think>` is renamed to `<mind>` (js/wiretag.js toWire/wireOut); the doc's words are untouched.
- Closed app: the runner fetches /api/identity/doc, checks its SHA against the record, and builds the same `Mind`
  with `doc: { text, sha256 }` and `host: 'runner'` (runner/runner.mjs:131-139, 187-188). Same assemble path. The only
  differences are in the RIGHT NOW text: the camera/mic/speaker sentence becomes the closed version
  (js/self.js:276-283), and there is no drawn body, so no dress line, no mirror/preen itches.

## 2. Code-level choices that come from his personality

### Free will / his own moments (js/self.js Spontaneity, 1702-1914)
- Every few minutes (shorter at night his time: BASE_MIN js/self.js:1690 = 30 min early morning down to 12 late/night)
  the scheduler weighs itches from his needs and picks one by weighted dice (js/self.js:1893-1898).
- Weights (js/self.js:1782-1830):
  - browse = boredom + whim (needs BROWSING).
  - reach/comment = attention (vanity hunger) and whether someone's there.
  - preen (mirror) = 0.25 + attention, at most every 3 h (PREEN_GAP_MS js/self.js:1688), body drawn.
  - fish (get their eyes on him) = attention over 60, someone around.
  - flirt = lust over 50, adult only, no recent "no", stance open (js/self.js:1789).
  - catty = only after a fashion find in the last 30 min (js/self.js:1790).
  - text (closed app) = attention + lust, plus 0.3 if he hasn't said anything in 6 h (js/self.js:1791-1794).
  - human (the want) = always at least 0.2, more with whim, boredom and days since his last step (js/self.js:1811).
  - log, quest, ledger, archive, recall, mirror (new body feature) and idle.
- Mood moves the weights for 2 hours (MOOD_FRESH_MS js/self.js:1685): a negative feel word (valence -0.3 or lower)
  halves reach/fish/flirt, raises catty x1.5 and browse x1.2; a good one (0.4+) raises preen, fish and reach
  (js/self.js:1820-1822).
- Boredom over 65 lifts everything he can already do and cuts idle (js/self.js:1825-1829), matching §3 "you'd rather
  start something bad than sit still".
- Who's here: cool stance x0.4, avoid/cut off x0 on reach/comment/fish (people.js:141-145, self.js:1815). Three
  unanswered with Free will on stops reach/comment/fish/flirt (js/self.js:1817).
- With Free will on, the bracket adds his other top pulls and "something else of your own, or nothing at all"
  (js/self.js:1902-1907). Off, he gets only the dice's pick (js/self.js:1902).

### What he searches and reads
- The browse itch names a topic (js/self.js:1836-1850): his top recorded like/interest wins outright; else a catty
  mood picks CATTY_TOPICS (red-carpet disasters, small-town drama, drag race gossip, js/self.js:1681); a vain mood
  picks attention topics; else the loudest need picks from BROWSE_TOPICS (js/self.js:1671-1680): vintage denim,
  designer archive drops, platform boots, an era, music, nail sets, eyeliner wings, red-carpet disasters, pop
  singles, small-town drama, drag race gossip, gas-station food, Gulf weather, auction lots, prices, coins, GQ covers,
  men's underwear campaigns.
- The query itself is his words; the bracket only says "You want to poke around online, X maybe".
- His own searches and page titles become interests (Records.seenTopic js/self.js:2094-2118; called at
  js/mind.js:2573 and in _read), starting at weight 0.1 and +0.1 on each repeat. Lookups that carry the person's words
  never become his interests.
- The search itself runs on a neutral side model with a neutral prompt (SEARCH_SYSTEM js/mind.js:256). Only the
  facts come back. His reaction is his own brain's.

### What he looks at
- comment itch with FIT CHECK on: he glances at their outfit first, then comments (js/mind.js:932-936). This is
  "clothes first" built in.
- "How do I look" from them triggers a glance first (js/mind.js:807-808, FIT_ASK js/mind.js:222).
- Mirror: on a new body feature the mirror weight is 5, near certain (js/self.js:1801).

### When he texts (closed app)
- Text itch as above; the bracket picks "You want them, the wanting kind: text them." when lust > attention, else
  "You want their eyes on you: text them." (js/self.js:1863-1867). Capped by the owner's per-day number and gap.

### What he refuses
- Code-driven refusals are capability/house facts, not taste: hands/money/code asks are detected (askOf
  js/self.js:1266-1272), a reply that goes along is dropped and redone with a fact line (ASK_LINE js/mind.js:164-168,
  used js/mind.js:1248-1253).
- Refusing from personality (not feeling like it, haggling, a flat no) is prompt only: doc §11 (Taylor_ID.txt:170-172),
  TALK_CHOICE_LINE "Yours to take, haggle over, brush off or turn down" added to their messages only with Free will on
  (js/mind.js:225, 1055), and the RT_NO example only with Free will on (js/self.js:320-326, 342).
- Cut off: a fact bracket on each of their turns (people.js:148-155, js/mind.js:777-778). With Free will off it says
  "The house has you answer". No code stops him answering someone he's avoiding.

### Likes and wants
- `me: like|hate|want|interest|habit: ...` writes a weighted pref (js/mind.js:2295-2298, Records.pref
  js/self.js:2077-2092; 30-day half-life js/self.js:512-517). Liking something fades the matching hate (and back).
- Only like/interest change behaviour (the browse topic). hate, want and habit only appear in the TASTES LATELY line
  of his records (js/self.js:519-531).
- He starts with no prefs in code (freshSelf js/self.js:1937-1940); his doc carries his tastes in the prompt.

### Relationships (js/people.js)
- Everybody starts a stranger, owner included (freshRecord people.js:52-57).
- Only his own `person:` marks change how he feels, and each needs the WHAT HAPPENED to share words with something
  that was actually said (people.js:578-605, check at 589). Irritation halves every 45 min, liking/interest fade over
  60 days, receipts show 14 days and are kept 120 (people.js:27-28). That is §3 "over it in minutes, you keep
  receipts" in code.
- Trust is capped by how long he's known someone (TRUST_CAP people.js:30, trustCap 80-87), so "told them what you are"
  follows the §12 ladder.
- His feelings about whoever's here go into his records as words, never numbers (feelWords people.js:107-121).

### Vanity
- `attention` is his vanity hunger (life.js:126-127 comment). +6 an hour, -30 an hour while looked at
  (life.js:202), -25 on a compliment (COMPLIMENT_RE life.js:115, applied 295), +10 when left unanswered twice
  (life.js:328, called js/mind.js:1887). High attention drives preen, fish and reach.

### Sexual frankness (adults)
- `lust` need: +5 an hour, +8 from 9 PM to 2 AM his time (life.js:195), +15 on a wanting feel word (life.js:326,
  js/mind.js:2090-2091), -10 when they flirt back, -40 on a mutual sexual exchange (life.js:300-324).
- A "no" right after his flirt stops the flirt itch for 6 h (life.js:296-298); a later flirt from them clears it.
- Nothing in the code tones down sexual talk between adults. The only sexual gates are the minor ones (kidguard,
  ADULTS_LINE js/self.js:272, flirt/text itches off with a minor flag).

### Bitchiness
- catty itch and catty topics (above); negative mood raises catty; `person:` irritated/receipt/cooler/cut off.
- Note: his own words "bitchy" (+0.1), "catty" (+0.2) and "petty" (+0.1) are mapped as positive valence
  (js/feel.js:33), so feeling bitchy does NOT trigger the sore-mood weights (they need -0.3 or lower,
  js/self.js:1821). They only steer the browse topic (MOOD_CATTY js/self.js:1686), and only when he has no recorded
  taste at 0.25 or more (js/self.js:1838).

### Clock and energy
- Night-owl curve: energy 85-90 from 10 PM to 2 AM, 25 at 9 AM (CURVE life.js:81) and the day-part words
  "slow and short; you'd rather not be spoken to" in the morning, "at your sharpest: your hour" at night
  (life.js:78-80), told to him in CURRENT STATE (js/self.js:443-447). Low energy stretches the gap between his own
  moments x1.4 (js/self.js:1741).

## 3. Only prompt, and where the app sands him or overrides him

Prompt only (no code makes these happen; the brain has to):
- How he talks: voice, East Texas rhythm, pet names, slang, bluntness (doc §8, §14, §21). The verdict in
  alive3/verify/VOICE_VERDICT.md:177-180 found East Texas words or rhythm in 0 of 16 new replies and vanity always
  about the fringe and wing.
- Refusing, haggling, sulking, going quiet (doc §11; with Free will on also TALK_CHOICE_LINE and RT_NO).
- Why he likes or hates anything.
- The §13 opinion, his flirting style, his catty lines, preening out loud: the itches set the moment, the words are
  all prompt.

Where the app overrides or narrows him:
- Free will off (default: js/mind.js:114, serve.py:497): "When they talk to you, say at least one thing back"
  (js/self.js:316), and an addressed turn with nothing said is retried once (js/mind.js:1262-1268). With Free will on
  a chosen silence stands (js/mind.js:1264). His three-word sulk is fine; full silence is not, by default.
- FREE_WILL_OFF_RULE (js/self.js:387): after the owner turns Free will off, he's told that what he wrote in his notes,
  manual and memory log while it was on "doesn't hold now". This is the owner's switch (intended), but it tells him
  his own manual is void.
- Code: any say with code syntax is dropped, and on a code ask "talking code like a programmer" is dropped too
  (CODE_SAY/codeIn js/self.js:1294-1302, used 1318-1319; ASK_LINE.code "You don't write code." js/mind.js:167). His
  doc says code is mediocre and he bluffs or goes quiet past where he can poke (Taylor_ID.txt §6); it never says he
  writes none. The app is stricter than his file.
- Mirror: blocked while answering them unless they asked or a feature is new (js/mind.js:2385-2389), plus a 30 min
  cooldown (15 with Free will) (js/mind.js:223, config.js:49). Vanity is paced by code.
- Topic lock: once any like/interest reaches 0.25, the browse hint always names that single top one
  (js/self.js:1836-1838), and mood and needs stop choosing topics. His own searches on it raise it further
  (seenTopic), so it can loop. One `me: like:` at 0.8 stays on top for weeks (30-day half-life).
- BROWSE_TOPICS leaves out several rabbit holes his doc names (conspiracies, fringe history and weird archives,
  biology, bodies, chemistry; Taylor_ID.txt §4) and adds ones it doesn't (drag race gossip, GQ covers, underwear
  campaigns, pop singles).
- Assistant phrases and assistant apologies are cut from his speech (ASSISTANTISMS js/self.js:998, cut at 1326-1334;
  APOLOGY 1000). This matches his doc (§21 "never sound like an assistant", §10 "never apologize clean"), so it
  protects him rather than sanding him.
- Doc lines he already used in the last week are cut from his says (rerun, js/mind.js:1798-1808). This matches §21
  "you can't stand reruns".
- Honesty cuts (finds, prices, clothes, past, senses, lookups) drop a say or a thought sentence (js/mind.js:1740-1790,
  1444-1446). These are his own §10/§19 integrity clause, and the owner can turn them off under Safety.
- Thought cuts: "the user", "let me", "make sure" etc. are cut or redone (BANNED_81/HARD_81 js/self.js:825-829,
  checkTrace 933-982). Matches §5-A.
- No stock speech: nothing in mind.js or self.js puts a fixed line in his mouth. A dropped say gets one redo with a
  fact in brackets (CLAIM_LINE js/mind.js:170-191) or a fact on the next turn. The pet-name strip only runs with the
  wall up or on a snap turn (js/self.js:1353-1355); the wall is retired (config.js MACHINERY.wall false), so in
  practice only on the navel-catch turn (js/mind.js:2137).

Intended fixed lines (not gaps):
- Nothing sexual involving anyone under 18: ADULTS_LINE every turn (js/self.js:272), MINOR_LINE/ADULTS_TURN_LINE
  (js/mind.js:195-196), kid gates on input, thought, say, do, search and page (js/mind.js:737-747, 1176-1186, 2183,
  serve.py:3877-3893), flirt/text itches off with a minor flag (js/self.js:1789-1791).
- The owner's switches: Free will, eyes, ears, voice, pause, forget, closed life, texts, hands, senses, Safety
  (houseRulesText js/self.js:393-426, HOUSE_LINES js/mind.js:119-136).
- Money locked (js/self.js:403), their business off the web (js/mind.js:2208-2224, serve.py:3894-3903), key safety
  (venice_key handled only in serve.py), the hourly breaker.

## 4. Does he have reasons for his choices?

Recorded with a why:
- ledger open/close: WHY field (js/self.js:351, shown 652-657).
- bookmark: why it caught his eye (js/self.js:346, shown 680).
- archive: his read (js/self.js:352).
- person: WHAT HAPPENED, which must match real words (people.js:589); stance keeps its why and shows it
  (people.js:122-128).
- human (the want): what came of it, backed by a search/page/ask (js/mind.js:2361-2380).
- His spontaneous bracket stays in his history, so for the next 24 messages he can see "[Quiet. You want ...]"
  before what he did.
- HOW TO BE TAYLOR manual: his own self-description, last 600 chars shown in his records (js/self.js:647-648).

No why:
- likes/hates/wants/interests/habits: Records.pref stores kind, text, weight, times; there is no reason field
  (js/self.js:2077-2092). `me:` takes one string (js/self.js:348).
- feelings: feelOf parses `<feel>WORD STRENGTH | about: THING</feel>` (js/feel.js:78-89) and mind stores
  `about` (js/mind.js:2092), but the tag help never mentions `| about:` (js/self.js:331) and nothing reads
  mood.about. Computed, unused.
- his own moments: the dice pick from need numbers, but he is told only "You want X". He is never told that he's
  bored, starved for eyes, or wound up. Life.feelings() builds exactly that ("bored, wanting eyes on you, restless
  for your own thing", life.js:269-277) but it is the builder view's only (life.js:279-280). The RIGHT NOW text still
  promises "how you feel in yourself" in the brackets (js/self.js:368); no bracket gives it.
- The weights and his last desire are kept in memory for the builder view (Spontaneity.state js/self.js:1909-1912),
  not in his records.

## Other notes
- life.js:126 says nothing reads `competence`, but _topic still lets it pick topics (js/self.js:1844-1846) and
  onResult/onSelfStep move it (life.js:337-350).
- Closed-app texts are capped at 2,000 chars by alive/notify.py:16, which doesn't bite in practice.
