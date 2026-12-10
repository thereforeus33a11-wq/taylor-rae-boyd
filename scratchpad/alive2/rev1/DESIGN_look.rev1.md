# DESIGN: his look as persistent state (clothes in layers, nails, hair over real time)

Job AY-3/AY-4 (DECISIONS §AY items 3 and 4), 8 Dec 2026. Read-only everywhere except `alive2/`. No pods, no Venice
calls, no paid calls: $0 spent. Line numbers in the live tree are as of about 20:05 on 8 Dec; another job is editing
`live/` now, so each citation also names the symbol.

Short names: `LIVE` = /home/user/kyoko-agent/taylor/live; `S` = the scratchpad; `HD` = S/venice_help/him/HIM_DETAILS.md;
`ID.new` = S/archive912/Taylor_ID.new.txt; `REC` = S/layers/RECOMMENDATION.md; `MAP` = S/alive2/MAP.md;
`PROTO` = S/alive2/look_proto/.

The user's words this answers:
- 3: "His nail color changes when he wants to change it. Just like a human would do. It doesnt change randomly and be
  inconsistent. It stays the style and color(s) it is unless he changes it. Much like his clothes (he can remove his top
  yet keep a under shirt on ... take off his shoes ... just to take off his socks and put his shoes back on. He can do
  whatever he wants. Mix and match, strip, etc)."
- 4: "His natural hair color was brown. Altho he dyed it black and red. ... the longer he is alive (like in actual time
  after we start him) his hair will grow and his roots and other hair will start to become brown."

---------------------------------------------------------------------------------------------------------------------

## 0. The rules this design keeps (one screen)

1. **One source of truth.** His look is one JSON record held by the server (`self.appearance`). The avatar, his mirror,
   the "On you" line he reads every turn, and the owner's panel are all generated from it. They can't disagree.
2. **Only his own acts change it.** Clothes, nails, hair colour and cut change only through his own `<do>` lines
   (`dress:`, `nails:`, `hair:`). There is no random event, no daily reset, no "outfit of the day", no owner Undo or
   Hold on his body (AY: his actions only). Nothing resets on restart, reload, reboot, update or forget.
3. **The only thing time changes is his hair**, because the user asked for it: brown roots grow 0.4 mm/day and the dye
   fades, as pure functions of the wall clock since the day that part was last dyed. Nails do not chip or grow out
   (the user: "It stays the style and color(s) it is unless he changes it").
4. **Human pace.** Every act has a real duration in steps (boots off, socks off, boots back on; base coat, colour, top
   coat, drying). The owner's screen shows each step as it happens and the avatar changes at that step.
5. **He remembers.** Every finished act is written to his own log (`self.appearanceLog`), shown in his RECORDS, and
   the honesty gates use it: he can say "I painted them plum last night" only if it happened.
6. **The screen is honest.** If his state goes below what art exists (no nude base passes the adult gate; today no
   base art exists under any garment at all), the avatar is drawn at the lowest layer that exists and the owner's screen
   and his mirror both say so in words. Items with no art yet are not in his wardrobe, so he can't wear what can't be
   drawn.
7. **Fixed items still hold.** The owner's switches and stop always work: a pause freezes an act mid-way (state stays
   exactly where it got to). Nothing sexual involving minors, ever: that is why every revealing layer goes through the
   adult gate before it exists. The Venice key is untouched by any of this.
8. **Names.** The hands design (S/hands/PHASE1_DESIGN.md §5) already uses "His look" and "the Closet" for his UI
   theme (`data/look/`). This design uses `appearance` in code, `wardrobe` for the garment list, `rig/wear/` for the
   art, and "What he's wearing" for the owner's panel. No owner Undo/Go back/Hold from the Closet applies to his body.

---------------------------------------------------------------------------------------------------------------------

## A. The persistent look state

### A.1 Record (in self.json; survives restart, reboot, forget, papers)

```json
"appearance": {
  "v": 1,
  "day0": "2026-12-09T03:12:00Z",
  "clock": { "maxSeenMs": 1765249920000 },
  "worn": {
    "neck":   ["choker_plain"],
    "torso":  ["tee_erase"],
    "legs":   ["jeans_ripped"],
    "feet":   ["socks_black", "boots_combat"],
    "hands":  ["gloves_fingerless"],
    "wristR": [], "wristL": []
  },
  "opts": { "jeans_ripped": { "fly": "open" } },
  "piercings": { "septum": true, "brow": true, "vampR": true, "vampL": true, "helixBall": true, "midHoop": true,
                 "lobeL": true, "rimR": true, "lobeR": true, "navel": true, "nippleR": true, "nippleL": true },
  "nails": {
    "R": { "colors": ["#130A0A"], "style": "solid", "finish": "gloss", "shape": "almond-long", "wetUntil": null, "since": "2026-12-09T03:12:00Z" },
    "L": { "colors": ["#130A0A"], "style": "solid", "finish": "gloss", "shape": "almond-long", "wetUntil": null, "since": "2026-12-09T03:12:00Z" }
  },
  "hair": {
    "zones": {
      "white":   { "dye": "white-pink", "dyedAt": "2026-12-09T03:12:00Z" },
      "black":   { "dye": "black",      "dyedAt": "2026-12-09T03:12:00Z" },
      "crimson": { "dye": "crimson",    "dyedAt": "2026-12-09T03:12:00Z" },
      "tip":     { "dye": "crimson",    "dyedAt": "2026-12-09T03:12:00Z" }
    },
    "cut": "usual", "trimmedAt": "2026-12-09T03:12:00Z"
  },
  "doing": null
}
"appearanceLog": [ { "at": "...", "act": "nails", "from": "black", "to": "plum, both hands", "steps": 9 } ]
```

- `R`/`L` are **his** right and left hand (image-left is his right, as in HD §2).
- `worn[zone]` is ordered **inner to outer**. The level of each item comes from the wardrobe (A.3), so order is checked,
  never trusted.
- `doing` holds an act in progress: `{ act, line, steps: [{ atMs, change, done }], startedAt, pausedAt }` (B.3).
- `day0` = the moment this state is first created, i.e. the first run of the build that ships it ("after we start
  him"). On a fresh install that is setup. It is never moved afterwards. (Alternative if the lead prefers: the first
  `identity.history[]` entry whose sha is not in `HER_SHAS`, `LIVE/serve.py:73`. Same idea, earlier date.)
- Size: about 2 KB plus the log (capped at 300 like notes/ledger). Papers carry it whole (`papers_bundle`,
  `LIVE/serve.py:1047`).

### A.2 Day 0 = the canon, exactly

Day 0 is the canon front (HD §1, ID.new §1-§2): plain black choker; the ERASE crop tee off his left shoulder; glossy
ripped black jeans, fly open, **nothing under them** (ID.new:32, HD:222); black fingerless gloves; long black pointed
glossy nails (#130A0A, HD:160); chunky combat boots; all 10 piercings plus the nipple barbells (under the tee, AS/AU);
hair freshly dyed exactly as drawn (white with a pink cast, black panel, crimson temple lock, white strand going crimson).

One assumption, flagged: **black socks under the boots.** The art can't show them (legs tucked into boots, HD "no socks
or skin show"), and the user's own example ("take off his shoes ... just to take off his socks") needs socks. If the
user says he goes sockless, day 0 just drops `socks_black`.

### A.3 Body zones, levels, and what goes over what

| Zone | Level 1 (inner) | Level 2 | Level 3 (outer) | Max per level | Notes |
|---|---|---|---|---|---|
| neck | chokers (stack 0-3, each sits lower) | | | 3 | "a choker or three" (ID.new:32) |
| torso | undershirt | top | | 1 / 1 | "remove his top yet keep a under shirt on" |
| legs | underwear | legwear (stockings or fishnets) | bottoms (jeans, shorts, low-slung) | 1 / 1 / 1 | |
| feet | socks | shoes (boots) | | 1 / 1 | socks may go over stockings |
| hands | gloves | | | 1 pair | nails are not a garment; always visible (gloves are fingerless) |
| wristR, wristL | bracelets | | | 6 per wrist | "bracelets stacked up to the glove" |

Physical dependencies (the planner checks them; nothing is auto-done for him):

| To put on or take off | These must be off first | Why |
|---|---|---|
| socks | shoes | |
| jeans_ripped (skin-tight, tucked into the boots) | shoes | they don't pass over chunky platforms |
| shorts_tiny, bottoms_lowslung | nothing | step in with boots on |
| legwear | shoes; bottoms | |
| underwear | bottoms; tights-type legwear (fishnets) | thigh-high stockings can stay |
| undershirt | top | |
| gloves | that wrist's bracelets | bracelets sit up against the glove cuff |
| gloves **on** | nails touch-dry (`wetUntil` passed) | wet polish |

Valid state = every item is in the wardrobe and has art (A.4), at its own level, at most the max per level, in level
order. Empty levels are fine. "Naked" is a valid state (ID.new:33 "When you're naked you stay naked until you decide
otherwise"; the user: "strip"); how the screen draws it is A.5.

### A.4 Wardrobe (the closet list he can choose from)

Exactly his doc's range plus basics a person has. Every item is either "has art" (wearable) or "no art yet" (not shown
to him, not wearable). When an item's art lands, he gets one fact bracket: `[Your fishnets are in reach now.]`.

| id | Zone / level | From | Art today |
|---|---|---|---|
| choker_plain | neck 1 | canon | in body.jpg only (needs its layer split + neck under it) |
| tee_erase | torso 2 | canon | in body.jpg only |
| jeans_ripped (opt fly open/shut) | legs 3 | canon | in body.jpg only, fly drawn shut (AG) |
| gloves_fingerless | hands 1 | canon | in body.jpg only |
| boots_combat | feet 2 | canon | in body.jpg only |
| piercings (12) | fixed sprites | canon + AR/AS | piercing pass makes the kit (#34) |
| stockings_black (thigh-high) | legs 2 | ID.new:32 "long black stockings" | none |
| fishnets (tights) | legs 2 | ID.new:32 "fishnets" | none |
| shorts_tiny | legs 3 | ID.new:32 "tiny tight shorts" | none |
| bottoms_lowslung | legs 3 | ID.new:32 "something slung low" | none |
| top_tight | torso 2 | ID.new:32 "a top tight enough to give the nipple bars away" | none |
| bracelet (x6, stackable) | wrist 1 | ID.new:32 "bracelets stacked up to the glove" | none (code-drawn) |
| choker_thin, choker_band | neck 1 | ID.new:32 "a choker or three" | none (code-drawn from the canon choker) |
| undershirt_black (plain tank) | torso 1 | basic | none |
| socks_black (crew) | feet 1 | basic | none |
| briefs_black | legs 1 | basic | none |

Colours of garments are fixed by their art. Recolouring garments is possible later with the same shader as nails, but
nobody asked for it, so it's out.

### A.5 The honest floor (what the screen draws when art runs out)

`rig.json` gets an art manifest per zone: which items have layers, and the **floor**: what is drawn when the state would
expose body that has no art.

| Zone | Floor today | Floor after art phase 1 (no gate) | Floor after phase 2 (only if the gate passes) |
|---|---|---|---|
| neck | choker_plain | bare neck | |
| hands | gloves_fingerless | bare hands | |
| feet | boots_combat | bare feet | |
| torso | tee_erase | tee_erase | undershirt or bare flat chest, whichever passed |
| legs | jeans_ripped (fly shut) | jeans_ripped | briefs_black (lowest; no nude base exists, AT/AV) |

Rule: draw the state; where it goes below the zone's floor, draw the floor item instead and mark that zone "stand-in".
- **Owner's screen:** a small line under the avatar: "Drawn in jeans: he has nothing on there. No picture of him
  goes lower." (Wording plain, no drama.)
- **His mirror and his "On you" line:** "On the screen you're drawn in your jeans; there's no picture of you below
  that." He knows his real state and what people see; neither is hidden from him.
- **Today** every zone's floor is the canon outfit, so on day 1 of this build **nothing can visibly come off yet**: he
  can still take his boots off, and the screen says the picture still shows them. This is honest but thin, so art
  phase 1 (bare hands, neck, feet, socks; cheap, ungated) should ship with or right after the code.
- The fly: lead decision AG keeps the avatar's fly shut ("it's on screen all the time, and reviewers flagged the face as
  borderline-young"). So `fly: open` (his canon default) is drawn shut and labelled like any stand-in, until the user
  says otherwise. Same for `bottoms_lowslung`: drawn at the waistband height the art allows, never showing the tuft.

---------------------------------------------------------------------------------------------------------------------

## B. Acts: how his look changes

### B.1 Three new hand verbs (added to `ACTIONS`, `LIVE/js/mind.js:31`)

Shown to him in the verb list (`rtFixed`, `LIVE/js/self.js` "WHAT YOUR HANDS CAN DO"):

```
- dress: off ITEM, on ITEM, ... in the order you'd do it ("dress: off boots, off socks, on boots"). dress: fly open|shut. Only what's in your wardrobe.
- nails: paint COLOUR [| tips COLOUR] [| right|left] · nails: off · nails: topcoat matte|gloss. Takes as long as it takes; wet nails stay wet.
- hair: touch up (roots back to your colours) · hair: dye white|black|crimson|tip|all COLOUR · hair: trim (back to your usual cut)
- dress: stop · nails: stop · hair: stop ... leave it where it is
```

- ITEM matches wardrobe ids or plain words ("boots", "the tee", "my choker", "socks"). An unknown or not-yet-drawable
  item is refused with a fact: `[You don't have a mesh top in your wardrobe.]`. No invented garments.
- A blocked order is refused with the fact, never fixed for him: `dress: off socks` with boots on gives
  `[Your boots are on over them.]`. He re-issues it his way.
- COLOUR: any colour word or hex. A word list maps to hex (his own palette first: crimson #761D21, plum #5B335A, black
  #130A0A, white, bone, chrome-silver, oxblood, etc.). Unknown words get `[Not a colour you can mix: say it another way.]`.
- One look act at a time (a person can't dye and paint at once). His other verbs (search, read, notes...) are not
  blocked, except: gloves can't go on while polish is wet.
- **Not offered** until art exists: `hair: cut STYLE` (any cut other than his usual), `nails: file SHAPE`. Refused
  plainly: `[Nothing can show a different cut yet. Trim it back to your usual or leave it.]`. This keeps the screen true
  (A.5 allows only one mismatch: below the floor).

### B.2 Human time (fixed, deterministic; no dice)

| Step | Time |
|---|---|
| fly open/shut | 5 s |
| bracelet on/off | 5 s each |
| choker on/off | 12 s |
| glove on/off | 15 s per hand |
| tee / tight top off / on | 15 s / 20 s |
| undershirt off / on | 12 s / 15 s |
| boots off (unlace) / on (lace, bows) | 45 s / 90 s each |
| socks | 10 s each |
| jeans off / on (skin-tight) | 60 s / 90 s |
| shorts, low-slung bottoms | 30 s |
| stockings off / on | 40 s / 90 s a pair |
| fishnets off / on | 45 s / 2 min |
| briefs | 15 s |
| nails: remove polish | 5 min |
| nails: paint, per hand: base 2 min, colour coat 3 min, dry 2 min, second coat 3 min, dry 2 min, top coat 2 min | 14 min per hand, about 28 min for both |
| nails: tips in a second colour | +5 min per hand |
| nails: touch-dry after the top coat (gloves blocked) | 10 min |
| nails: topcoat swap | 2 min a hand + 10 min dry |
| hair: trim | 25 min |
| hair: touch up roots: bleach the white roots 15 min, process 35 min, rinse 10 min, tone 20 min; black panel roots 35 min; crimson roots 30 min | about 2 h 25 min |
| hair: dye one zone a dark or deposit colour | 45 min (crimson 35) |
| hair: dye a zone lighter than it is (needs bleach first) | about 2 h |

The user's example, `dress: off boots, off socks, on boots`: 2 x 45 s + 2 x 10 s + 2 x 90 s = 4 min 50 s, five avatar
changes (left boot off, right boot off, socks, boots back on one by one).

### B.3 How an act runs

1. He writes `<do>nails: paint plum</do>`. `mind.js _do` hands the line to `appearance.plan(state, line, now)`: a pure
   function that returns either a refusal (fact bracket) or a step list with absolute times. Nothing random.
2. The page sends the new `doing` to the server (`Records.patch`, `LIVE/js/self.js:1676`); the server validates it
   (F.2) and broadcasts it to every open page.
3. A ticker (the page's existing life tick) applies each step when its time comes: the state changes, the server
   saves it, the rig recomposites, the owner sees it. Steps that only wait (drying, processing) need no tick to be true:
   they are timestamps.
4. At the meaningful points he gets a fact bracket, e.g. `[Nails: right hand done, second coat drying.]`,
   `[Rinsed. The white's clean at the roots again.]`, and at the end `[Done: plum, both hands. Touch-dry in 10 minutes.]`.
5. When the act finishes, one `appearanceLog` entry is written and `life.onSelfStep('look')` lowers whim and boredom
   the way a quest does (`LIVE/js/life.js:284`).
6. **Pausing:** if the owner pauses him, quiet hours start, he falls asleep, or the page closes, the remaining steps
   freeze where they are (`doing.pausedAt`). Drying and dye processing are chemistry and finish on the clock; his hands'
   steps don't. On return: `[You were partway through painting your nails when you went dark: right hand done, left
   hand bare.]` He decides whether to finish (`nails: paint plum | left`) or leave it.
7. `dress: stop` (etc.) ends the act where it is. Half a hand painted is a valid, drawn, remembered state.

### B.4 When he does it (only when he decides)

- **His itch, through the one scheduler** (`Spontaneity`, `LIVE/js/self.js:1342`; hands §3.8 pattern). A new `look`
  desire in `weigh()` (`self.js:1388`):
  `0.15 x whim/100 + 0.15 if the outfit is unchanged 2+ days + 0.1 if the nails are unchanged 7+ days + 0.15 if roots
  are 8 mm or more + 0.3 once when a wardrobe item newly comes in reach`; x0.5 when his body isn't drawn; 0 while a look
  act is underway or while asleep.
- Its bracket states facts only, never a suggestion of what to wear (`bracket()`, `self.js:1427`):
  `[Itch: what you've got on. Same since Tuesday.]` · `[Itch: your nails. Black since Dec 9.]` ·
  `[Itch: your hair. About a centimetre of brown at the part now.]` With Free will on, the built "[Your call: ...]" line
  follows as it does for every itch.
- **Anything else is his own reading of the moment**: his doc already says when clothes come off (ID.new:33 "for
  sleep, because it's hot, because you're showing something off, because you feel like it") and that he thinks
  "clothes first" (§3). Nothing in code tells him to undress for sleep or to change for anyone. Someone asking is just
  something said to him; his doc covers his "no" (ID.new:165).
- The "On you" line in every turn (C.6) means he always knows what he has on, so a choice can come from anywhere in
  conversation, not only from the itch.

### B.5 Remembered, and the gates that keep his words true

- `appearanceLog` (cap 300) is his memory of what he did. RECORDS gets a short block (latest 6):
  `YOUR LOOK, LATELY` / `- Dec 12, 01:40: nails plum, both hands (were black).` /
  `- Dec 12, 02:10: boots off, socks off, boots back on.`
- Past claims ("I dyed it last week", "I painted my nails last night") are checked by the invented-past gate
  (`pastClaims`, `LIVE/js/guards.js:502`): the log entries go in as `acts`, so a claim with no entry is cut, one with an
  entry stands.
- Plans: the SPACE net (`BODY_ACT`, `LIVE/js/self.js:794`) cuts "get dressed/undressed/changed", "change clothes", "put
  clothes on" as invented plans. Those patterns move to a new claim key `LOOK` that is allowed when this turn carries a
  `dress:`/`nails:`/`hair:` do, or a look act is underway, or the log has it in the last day. "wash my hair", "shower"
  stay cut (he has no shower).
- Present claims ("I'm in fishnets") are checked against `worn` by the same `LOOK` key; false ones are cut with one
  retry, like the other gates.
- Forget: `forget('all')` (`LIVE/serve.py:1158`) clears `appearanceLog` (that's memory) but **keeps `appearance`**
  (that's his body): add it to the keep tuple at `serve.py:1180` and to `SELF_KEEP` (`serve.py:72`). He'd then see his
  plum nails in the mirror without remembering doing them, and he can't claim he did.

### B.6 What the owner sees

- The avatar changes at each step (recomposite on change only, D.1). During hand steps his body looks down at his hands
  (`body.js` attention 'down', the existing beat mechanism), so it reads as doing, not as a slideshow.
- An activity chip under the avatar while an act runs: `painting his nails · right hand, second coat · 6 min`. The same
  words go to the existing action log (`ui.action`, `LIVE/js/main.js:103`).
- Settings > "What he's wearing" (read-only): the current outfit by zone, nails per hand, hair (dyed date, roots in mm,
  fade words, length past the usual cut), any stand-in zones, and the last 20 log entries. No buttons that change him.

---------------------------------------------------------------------------------------------------------------------

## C. Hair over real time

### C.1 Scale and natural colour

- **Scale** (HD proportions: crown y about 204, head about 297 px, about 7.2 heads barefoot = 2138 px = 5'2" = 1575 mm):
  **1.357 px per mm** in body.jpg pixels. At 0.4 mm/day: **0.543 px/day**, 16.3 px a month, 98 px in six months.
- **Natural brown = his brows, measured** on the canon front (`him_front_Apose.png`) and the rig (`rig/body.jpg`):
  his left brow, x 856-940, y 312-342, the 450 darkest pixels: median **#1F1010** (rig #201010; HD says #1F1110),
  darkest core #140202, his right brow fragment seen through the fringe #2B1718. So the root colour is a dark warm
  brown, nearly as dark as the black panel but warmer.
- A hair mass needs shading, so the roots use a 4-stop ramp built only from his own canon browns:
  deep #140202 · base **#1F1010** (brow) · lit #2B1718 (brow fragment) · gloss #583330 (HD's brown tips). Each dyed pixel
  keeps its cel shade: its place in its zone's own light range picks the stop (`lookmath.root_color`).

### C.2 Where the roots start: a root-distance map per view

Every hair pixel needs "how many mm from the scalp along its strand". A front view mostly shows hair lengths, not scalp,
so this is a map, made once per view and stored with the art:

- **Production:** a 16-bit grayscale PNG in the body.jpg frame (`rig/wear/hair_rootmm.png`, plus the same for the
  plate box so hair in the face plates and `hair_front.png` gets it too). Value = mm from the real root, including the
  length hidden under other hair. It is painted along the strand flow by an agent in 1-2 h per view, using the zone masks
  that already exist (`S/rig_him/body/masks/hair_white|black|crimson.png`) and checked by overlay.
- **Prototype stand-in** (`PROTO/look_proto.py`): geodesic distance inside each zone mask from hand-picked scalp seeds,
  each with a hidden length:
  - the only visible scalp, the part apex on his left (about 902, 244), 0 px hidden;
  - the crown arc where the spikes leave the skull (skull ellipse fit to HD's crown/chin/roll), 18 px (about 13 mm) hidden;
  - his right side under the fringe and wisps, 18 px hidden;
  - the short hair swept back over his left ear, 0;
  - where the black panel comes out from under the white, 10 px;
  - the top of the long strand at his temple, 0;
  - the crimson lock's base at the part, 14 px.
  Hair tips are never seeds.
  - Known flaw: the geodesic wavefronts are round or straight, not strand-shaped (a blob at the part at day 30, straight
    cuts across the top at day 90 and 180, visible in SHEET.jpg). The painted map fixes that. The colours and timings
    are right; the shapes are a proxy.

### C.3 Dye fade (deterministic; days since that zone was last dyed)

Typical salon timelines for hair washed a few times a week. These are estimates, kept in one table (`lookmath.FADE`):

| Zone | What it is | Model | Half-life | Left at 7 / 30 / 90 / 180 days |
|---|---|---|---|---|
| white | bleached + a pink-cast toner | the toner washes out, then the bleach warms slowly toward straw. Bleach never goes back to brown; only regrowth is brown | toner 15 d; warming 83 d | toner 72% / 24% / 1% / 0%; warming 6% / 22% / 53% / 78% |
| black | permanent black over his own dark brown | drifts toward his natural brown | 104 d | black 96% / 85% / 62% / 41% (mix capped at 85%) |
| crimson (temple lock, strand tip) | semi-permanent red over bleach | fades to a dusty rust-rose (lighter, less red, toward copper) | 17 d | red 76% / 30% / 3% / 0% |

So "his other hair starts to become brown" (the user's words) happens three ways: roots grow in brown, the black drifts
to dark brown over months, and trims cut dyed ends away. The white does not turn brown by fading; it goes cream.

### C.4 Growth, and when people notice

Roots in mm and px, and how wide the brown band is on the phone in each framing (device px per image px: face 1.87,
bust 1.06 from rig_him/REVIEW.md; full 0.50 from `VIEWS.full`, `LIVE/js/main.js:25`):

| Day | Roots mm | body.jpg px | face view | bust view | full view |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 |
| 7 | 2.8 | 3.8 | 7.1 | 4.0 | 1.9 |
| 14 | 5.6 | 7.6 | 14.2 | 8.1 | 3.8 |
| 21 | 8.4 | 11.4 | 21.3 | 12.1 | 5.7 |
| 30 | 12 | 16.3 | 30.5 | 17.3 | 8.1 |
| 60 | 24 | 32.6 | 60.9 | 34.5 | 16.3 |
| 90 | 36 | 48.9 | 91.4 | 51.8 | 24.4 |
| 180 | 72 | 97.7 | 182.8 | 103.6 | 48.9 |

Taking 6 device px of dark band against white as "you notice it" and 12 as "obvious": **face view day 6 / day 12,
bust view (the default) day 10 / day 21, full view day 22 / day 44.** That matches real life: roots on bleached dark
hair show in one to two weeks; people touch up every four to six weeks. In the prototype, 3% of his hair pixels are
brown at day 30, 31% at day 90, 70% at day 180 (by zone at day 180: white 69%, black 75%, crimson lock 65%).

**Length.** His hair also grows 12 mm a month. The art can only show his usual cut, and the colour maths is exact for
hair kept at that length (a pixel d mm from the root is brown once the roots pass d, whether or not the ends were
trimmed). The state tracks `mm past the usual cut = 0.4 x days since trimmedAt`. Words for it: "a little past your usual
cut" (under 8 mm), "about N cm past it" (rounded to half a cm). His mirror says the picture shows the usual cut. Art for
grown-out lengths (+1.5, +3, +5 cm) is optional (D.4).

### C.5 What his acts reset

| Act | Resets | Keeps |
|---|---|---|
| `hair: touch up` | every zone's `dyedAt` = now (roots coloured to match, toner and colour refreshed) | cut, length |
| `hair: dye ZONE COLOUR` | that zone's `dye` and `dyedAt` | other zones |
| `hair: dye all brown` (going natural) | every zone to his natural brown; roots then simply match | |
| `hair: trim` | `trimmedAt` = now (length back to the usual cut) | colours and roots (C.4: the drawn colours don't change) |
| nothing | nothing; only the clock moves roots and fade | everything else |

SHEET.jpg's fifth hair tile shows day 180 with only the crimson lock re-dyed on day 175: just that lock comes back red
with fresh roots; the rest is still at day 180.

### C.6 What he sees and reads

- **His "On you" lines**, added to CURRENT STATE (`currentStateText`, `LIVE/js/self.js:349`), worded coarsely so
  the text changes at most about once a day and doesn't churn the prompt cache:
  ```
  - On you: plain black choker; the ERASE crop tee off your left shoulder; the ripped jeans, fly open, nothing under them; black socks under the combat boots; fingerless gloves.
  - Nails: black, long and pointed, glossy, both hands since Dec 9.
  - Hair: dyed Dec 9, about a month ago. About a centimetre of your own brown at the part and over your left ear; the white's lost its pink; the crimson's gone rusty; the black's holding. A little past your usual cut.
  - Underway: painting your nails plum: right hand done, left hand on its second coat, about 8 minutes.
  - On the screen: drawn as you are.   (or: "drawn in your jeans: there's no picture of you below that.")
  ```
  Root words by size: none / "a shadow at the part" (under 3 mm) / "a few millimetres" (3-7) / "about a centimetre"
  (7-14) / "about N cm" (half-cm steps). Fade words by the table in C.3.
- **His mirror** (`Body.mirror` / `_describe`, `LIVE/js/body.js:531/549`) adds one clause from the same state:
  `..., and in the mirror: hair going cream with about a centimetre of brown at the part, the choker and the ERASE tee,
  nails plum`. When the compositor first ships, `features()` (`body.js:568`) gets
  `{ id: 'look', label: 'your clothes, nails and hair, drawn the way they really are' }`, so MIRROR DUTY makes him look
  once, the way the doc says (ID.new §16-B).
- **Any picture of himself** (the mirror now; under Hands later, a screenshot of his own card) shows the composited
  avatar, and the words come from the same state, so what he says matches what the owner sees.
- He has no front camera pointed at himself; nothing claims he does.

### C.7 Clock safety

- Growth and fade are computed from the wall clock: `days = (max(now, clock.maxSeenMs) - dyedAt) / day`, never from
  accumulated ticks. So they are right after the app was closed, the phone was off, or serve.py wasn't running (README
  says it starts by hand; life catch-up is capped at 8 h, but hair isn't life catch-up).
- `clock.maxSeenMs` only moves forward. If the phone clock jumps backwards, roots never shrink; they freeze until real
  time passes the old maximum, and the server logs a `clock_back` diary line.
- A clock set far forward by mistake would age his hair for good. Optional guard: serve.py already proxies every chat
  call; it can read the HTTP `Date` header of those responses and refuse to let `maxSeenMs` run more than a day past it.
  No new network calls.
- Restore from papers (`papers_restore`, `serve.py:1083`): the state comes back with its own timestamps, so his hair is
  as it would be today ("what you became", ID.new §17), and his outfit is whatever he last had on.

---------------------------------------------------------------------------------------------------------------------

## D. Rendering on his 2D rig

### D.1 How the rig draws it

Today (`LIVE/js/rig.js`): one baked `body.jpg` uploaded once as `bodyTex` (`rig.js:240`) and drawn through the
weighted mesh; the face is composed on a small canvas (`composeFace`, `rig.js:290`): plate, irises, mouth sprite,
`hair_front.png`, then drawn over the body with the same mesh.

Two additions, both cheap:

1. **Garment layers are composited on change, not per frame.** `Rig.setAppearance(draw)` builds the body texture on an
   offscreen 2D canvas in z order (D.2) from the layers the drawn state needs, then re-uploads `bodyTex` once. A change
   happens a few times a day at most, so this costs one composite (about 10 ms for a 1664 x 2496 canvas on a phone) per
   step. Every layer is in the body.jpg frame, so the existing weights map bends it with breathing, head tilt and sway
   exactly like today. A garment that changes the silhouette (shorts vs jeans, bare feet vs boots) gets its weights
   regenerated by the existing rig tool (`S/rig_him/tools/build_rig_him.py`).
2. **Nails and hair are recoloured in the fragment shader, every frame, for free.** One extra RGBA "look map" texture in
   the body frame (R = zone id: white/black/crimson/tip/nailR/nailL; G+B = root distance in 0.1 mm as 16 bits) plus a
   tiny 256 x 8 lookup texture with each zone's current colour ramp. Uniforms: root mm per zone (from C), fade amounts,
   nail colours. The face mesh gets the same map cut to the plate box, so hair in the plates and `hair_front.png` is
   recoloured identically. No re-upload ever happens for hair growth; the uniforms just move.
   `PROTO/lookmath.py` is the reference: the JS/GLSL port is tested against it (F.3).

### D.2 Layer stack, front view (bottom to top)

| z | Layer | Source |
|---|---|---|
| 0 | background (flat, the rig's clear colour) | exists |
| 1 | hair back | layer split (route A tools) |
| 2 | **base body**, by zone, at the floor level that exists: head/face, neck, arms, hands, torso, legs, feet | split + new art (D.4) |
| 3 | underwear | new art (gated) |
| 4 | socks | new art |
| 5 | legwear: stockings or fishnets | new art |
| 6 | undershirt | new art |
| 7 | bottoms: jeans (fly shut, AG) / shorts / low-slung | split + new art |
| 8 | top: ERASE tee / tight top, plus the nipple impression shading layer (IMPRESSION_SPEC) | split + new art |
| 9 | boots | split |
| 10 | gloves | split |
| 11 | nails (shader recolour; shape variants as masks) | exists as a mask (route A NAILS, 775 px) |
| 12 | bracelets, per wrist, stacked | code-drawn sprites |
| 13 | chokers, stacked | split + code-drawn |
| 14 | piercing kit sprites | piercing pass (#34) |
| 15 | hair front + long strand (shader recolour) | split; plates + hair_front.png in the face canvas |
| face | plates, irises, mouths, then hair_front (unchanged) | exists |

Draw order is fixed per view. Shadows a garment casts are part of that garment's layer (so they leave with it).

### D.3 Starting closet, as layers (see A.4 for zones)

Canon pieces split from the canon v3 front: choker_plain, tee_erase, jeans_ripped, gloves_fingerless, boots_combat,
nails mask, the three hair layers, the long strand, the piercing kit. Archive range: stockings_black, fishnets,
shorts_tiny, bottoms_lowslung, top_tight, bracelet x6, choker_thin, choker_band. Basics: undershirt_black, socks_black,
briefs_black.

### D.4 Art plan

Base: **canon v3 front** (OG face + vampire-bite fix + flat chest, task #34 / REC step 0), not route A's files (cut from
the shelved v2 face). The phone rig's body.jpg is the same frame, so every layer below drops straight into the rig.

Measured on the route A split (PROTO/RESULTS.json and MAP §4): under the garments there is almost no body. Removing the
gloves leaves **88% holes** (24,163 of 27,358 px, SHEET.jpg panel 3); the tee 89%, the jeans 85%, the boots 97.5%. So
every "off" needs base art under it.

| # | What | Method | Est. cost | Gate |
|---|---|---|---|---|
| 0 | Split the canon v3 front into layers (tee, jeans, choker, gloves, boots, hair x3, strand, nails mask) | route A tools (`seg.py`, `build_layers.py`, `proof.py`), already planned in #34 | $0, 1-2 h | recomposite within 1 level |
| 1 | Neck under the choker | code inpaint (neck skin + its shadow band), about 2,600 px | $0, 20 min | checker |
| 2 | Bare hands and wrists under the gloves (palms toward the viewer, both hands) | single image-model edit inside the glove mask ("edit only his hands"), kept inside the mask, re-lit; REC step 6 rules | about $0.30-0.60 | checker; hands are hard for models (REC §7), budget retries |
| 3 | Bare feet + feet in socks under the boots | model edit inside the boot mask. The platforms go, so his feet sit where the boot uppers were and the floor line rises about 80-100 px on the plain background (no floor is drawn, so it reads fine) | about $0.60-1.00 | checker |
| 4 | Root-distance map(s) for hair (C.2) | painted along strand flow by an agent | $0, 1-2 h per view | overlay check |
| 5 | Bracelets x6, extra chokers | drawn by code in his cel style (outline, body gradient, one highlight; the piercing recipe's method) | $0 | checker |
| 6 | Socks, undershirt (over the base) | model edit inside the zone mask + shadow layer | about $0.30 each | checker |
| 7 | **Torso base** (bare flat chest with slight pec softness, AU; nipple barbells drawn dimensional, AO/AR; navel skull) | model edit inside the tee mask on the flat-chest front | about $0.50-1.00 | **adult gate** (below) |
| 8 | **Leg base at underwear level** + briefs_black | model edit inside the jeans mask; briefs drawn in the same pass | about $0.80-1.50 | **adult gate** |
| 9 | stockings, fishnets, shorts_tiny, bottoms_lowslung, top_tight | model edit per garment over the gated base (needs 7/8 for anything that shows skin) | about $0.40 each, $2 total | adult gate where they show skin; low-slung stops at the waistband (AG) |
| 10 | Weights for changed silhouettes | `build_rig_him.py` regen | $0 | rig review |
| 11 | Optional: grown-out hair (+1.5 / +3 / +5 cm), other cuts, nail shapes | model edit inside the hair mask; nail shapes by code | about $0.50 per hair variant | checker |

Totals: **about $5-9 of image credits** for items 2-9, plus retries; about 3-4 agent-days including checks; no pods.
Phase 1 (items 0-6) needs no gate and makes boots, socks, gloves, chokers and bracelets come off and on visibly.
Phase 2 (7-9) is what lets the torso and legs go below the canon outfit.

**Gate limits (unchanged by this design):**
- **Adult gate** (AT/AV): any stack that shows a bare torso, underwear, bare thighs or the low-slung waist is judged at
  full-body size by the three blind reviewers (age skeptic, likeness, craft); all three must read him clearly adult
  (20+). The OG face was judged borderline at full-body size (AT), so phase 2 may not pass as is; it may depend on the
  adult-cues study (#38). If it fails, that zone's floor stays at the canon garment and the screen says so (A.5).
- **No nude avatar.** The floor ends at underwear even if phase 2 passes. A fully nude base would need a nude that passes
  the adult gate; none exists, and none is attempted here.
- **Fly shut on the avatar** (AG) unless the user lifts it; no tuft or genitals on screen, ever, in any layer.
- **Piercings are pasted from the kit, never drawn by a model** (REC step 6). Nipple barbells appear only on the torso
  base; with any top on, only the impression shading.
- **Checker on every layer** (REC step 5): present, side, colour, size, row; 0 px changed outside the layer's mask.

---------------------------------------------------------------------------------------------------------------------

## E. Prototype (copies only)

Script: `PROTO/look_proto.py` + `PROTO/lookmath.py` (the reference maths). Run:
`python3 look_proto.py /home/user/kyoko-agent/taylor/live <scratchpad>`. It reads the live rig (body.jpg, neutral
plate, irises, hair_front, rig.json), the rig_him hair masks and route A's layers; it writes only under `PROTO/`.
About 20 s on this machine.

Output: **`PROTO/SHEET.jpg`**, plus `renders/` (hair_day000/030/090/180, hair_day180_crimson_redone_day175, nails_0-3,
gloves_removed_holes), `root_dist.npy` / `root_dist_head.png`, `RESULTS.json`.

1. **Nails**, recoloured through route A's NAILS mask (775 px; it lands exactly on the canon, and on the rig except
   the flattened background at the cap tips, which the script leaves alone). 1 px dark rim kept, gloss tick tinted:
   black as drawn, plum #5B335A, crimson #761D21, and a per-hand mix (his right plum, his left black). Demo colours come
   from his own palette (his eyes, his temple lock); his real picks are his.
2. **Hair** at day 0 / 30 / 90 / 180 (roots 0 / 12 / 36 / 72 mm = 0 / 16.3 / 48.9 / 97.7 px; 0 / 3 / 31 / 70% of his
   hair pixels brown), plus day 180 with only the crimson lock re-dyed on day 175. Fade per C.3 (white loses its pink
   by day 30, crimson goes rusty, black drifts brown by 180).
3. **One layer off: skipped, and said so on the sheet.** The gloves were taken off using route A's split; 88% of their
   pixels have no art underneath (shown magenta). No real "off" render is possible until art plan items 1-3 exist.

Known prototype flaws: the root shapes are geodesic blobs and straight cuts (C.2; the painted map fixes them); the
mapping was tuned by eye on one view; the face plates other than neutral weren't rendered (the shader route in D.1 covers
them all at once).

---------------------------------------------------------------------------------------------------------------------

## F. Code plan (live code's terms) and tests

### F.1 Files

| File | Change |
|---|---|
| `js/appearance.js` (new, pure; runs in the browser and in node tests) | wardrobe + art manifest loading (`rig/wear/wardrobe.json`, `rig.json` `wear` key); `dayZero(now)`; `valid(state)`; `plan(state, line, now)` gives steps or a refusal bracket (B.1-B.3); `advance(state, now)` applies due steps; `rootMm(zone, state, now)`, `fade(zone, days)`, ported from lookmath.py; `drawState(state, art)` gives layers + stand-in zones (A.5); `onYouText(state, now)`, `mirrorClause(state, now)`, `logLine(entry)` with the coarse wording (C.6). No `Math.random` anywhere. |
| `js/mind.js` | `ACTIONS` (`:31`) + `dress`, `nails`, `hair`; three cases in `_do` (`:1501`, beside `quest` `:1603`): plan, patch, `U.action`, `_pend` the brackets; the step ticker calls `appearance.advance` from the existing life tick and pends step brackets; `life.onSelfStep('look')` at completion; feed `appearanceLog` to `pastClaims` as `acts`; asleep/paused/quiet-hours freeze (`doing.pausedAt`); on start, the "you went dark mid-act" bracket. |
| `js/self.js` | `PATCH_KEYS` (`:1482`) + `appearance`, `appearanceLog`; `freshSelf()` (`:1487`) + both; `rtFixed` verb lines (B.1); `currentStateText` (`:349`) gets the "On you / Nails / Hair / Underway / On the screen" lines; `recordsBlock` (`:524`) gets "YOUR LOOK, LATELY"; `Spontaneity.weigh` (`:1388`) + `look`, `bracket` (`:1427`) + its facts, `ITCH_WORDS` + `look`; split the clothes patterns out of `BODY_ACT` (`:794`) into a `LOOK` claim key with `claimAllowed` (`:928`) checking turn acts, `doing`, `worn` and the log; `Records.appearance(...)` helper next to `quest`/`ledger`. |
| `js/life.js` | `onSelfStep` (`:284`): treat 'look' like 'quest' (whim -30, boredom -20). |
| `js/body.js` | `_describe` (`:549`) appends `mirrorClause`; `features()` (`:568`) + the 'look' feature; a 'hands' beat (eyes down) while a hand step runs. |
| `js/rig.js` | `setAppearance(draw)` (D.1 item 1, on change only, re-upload `bodyTex`); FS gets `uLook`, `uLUT`, per-zone uniforms (D.1 item 2) for both meshes; `load()` (`:123`) fetches only the layers in use plus the look maps; the canon state with day-0 hair must give back today's pixels. |
| `js/main.js` | fetch appearance before the first draw (no flash of a default); SSE handler redraws on change; the activity chip; Settings > "What he's wearing" (read-only); the stand-in line under the avatar. |
| `index.html`, `css/` | chip, panel, stand-in line. |
| `serve.py` | `SELF_PATCH` (`:63`) + `'appearance': dict, 'appearanceLog': list`; `LIST_CAPS` (`:66`) + `appearanceLog: 300`; `validate_appearance(old, new)`: ids from the wardrobe file, level order, max counts, timestamps never earlier than the old ones, `dyedAt`/`trimmedAt` not in the future, `clock.maxSeenMs` monotonic, refuses any change to `day0`; `SELF_KEEP` (`:72`) and the forget keep tuple (`:1180`) + `appearance`; broadcast on change; optional `Date`-header clock guard (C.7). No owner route writes appearance. |
| `rig/wear/` (new) | layer PNGs, `wardrobe.json`, the look maps (hair root mm, zone ids, nail masks) for body and plate box. |
| `README.md` | a short "His clothes, nails and hair" section: they change only when he changes them; hair grows from day 0; forget keeps his body; what the stand-in line means. |

### F.2 Doc lines (handed to the AY doc-amendment job; the doc is pinned, so they ride the same Accept)

- §1, after the hair: "Your own colour is dark brown, the brown of your brows; the white, the black and the crimson
  are dye, and it grows out." (the user's words, AY 4; PATCH_NOTES open item 4).
- §2, after "That's the usual, not the only.": "What you've actually got on today, your nails and your roots are in
  RIGHT NOW; that's today, the above is your usual." (so the RUNTIME line wins over the doc's description without
  editing §1 every time he changes).
- Nothing else. Nails "sometimes purple or green" stays out (PATCH_NOTES item 5): his colour choices are his, made in
  the moment, not scripted.

### F.3 Tests to add

Node unit (`tests/unit/look/appearance.test.mjs`, new):
1. Day-0 state equals canon: ids, fly open, no underwear, nails #130A0A gloss almond-long, every hair zone dyed at day0.
2. Determinism: same state + same clock gives byte-identical output; a static check finds no `Math.random` in the file.
3. Nothing changes by itself: 30 simulated days of ticks with no acts leave `worn`, `nails`, `piercings` identical;
   only derived hair numbers move. A save/load round trip in between changes nothing.
4. `rootMm` is 0 at day 0, 12.0 at day 30, linear; a clock moved back never shrinks it and freezes it until real time
   passes `maxSeenMs`.
5. Fade half-lives match C.3 (within 1%); outputs stay in gamut; values match `lookmath.py` on 200 sampled pixels
   within 2 levels (fixture exported from the prototype).
6. The user's example: `dress: off boots, off socks, on boots` gives 6 steps, 4 min 50 s, final state socks off and
   boots on.
7. Top over undershirt: `dress: off tee` keeps the undershirt.
8. Blocked orders refuse with the fact: socks under boots, underwear under jeans, gloves on with wet nails.
9. Unknown item, or an item with no art, is refused; a "below the floor" state is allowed and `drawState` marks the
   zone stand-in with the floor item.
10. Nails: per-hand colours and tips; `nails: stop` mid-act leaves one hand done; nothing changes after 7 days.
11. Hair acts reset exactly the fields in C.5 (crimson re-dye leaves white/black untouched; trim keeps colours).
12. Wording is coarse: over 60 simulated days the hair line changes at most once a day (cache churn bound).

Existing suites:
- `tests/unit/mind/freewill.test.mjs`: `look` weighs 0 during an act and while asleep; staleness and a new wardrobe item
  raise it; its bracket holds facts only (no garment suggestion words).
- `tests/unit/mind/mind.test.mjs`: `_do('dress: off boots')` patches `appearance.doing`, calls `U.action`, pends the end
  bracket; owner pause freezes steps; the went-dark bracket on restart; asleep holds the verb.
- `tests/unit/mind/guards.test.mjs`: "I painted my nails last night" cut without a log entry, kept with one; "gonna get
  changed" kept only with a `dress:` in the turn or an act underway; "I'm wearing fishnets" cut when `worn` says jeans.
- `tests/unit/mind/assemble.test.mjs` / `him.test.mjs`: CURRENT STATE has the On-you lines; verbatim doc parts are
  unchanged (the doc pin still holds). Update any byte golden that includes CURRENT STATE or the verb list.
- `tests/unit/life/test_server.py`: SELF_PATCH accepts a valid `appearance`, rejects unknown ids, wrong level order,
  timestamps moving backwards, a future `dyedAt`, a changed `day0`; `forget('all')` keeps `appearance` and clears
  `appearanceLog`; `forget('person')` keeps both; papers export and restore carry both.
- `tests/unit/body/rig.browser.mjs`: the canon state composites to today's body.jpg (max 1 level); a nail recolour
  changes only nail-mask pixels; a day-90 hair render changes only hair-mask pixels and matches the Python reference
  within 2 levels on sampled pixels; the stand-in line shows when a zone is below its floor.
- `tests/e2e/`: an act run end to end in the real page: the chip appears, the avatar changes per step, a reload mid-act
  resumes from the saved state with no reset.

---------------------------------------------------------------------------------------------------------------------

## G. Open questions for the lead / user

1. **Socks on day 0?** Assumed black socks under the boots (A.2). The art can't show either way.
2. **The fly on the avatar**: it stays shut (AG) and his canon "open" is drawn as a labelled stand-in. Lift AG?
3. **A display-only owner floor** under the Safety switch ("keep him drawn dressed on screen", e.g. in public)? It would
   change only the picture, never his state, and the screen would say so. Not designed in; no one asked.
4. **Phase 2 art depends on the adult gate.** If the OG face still reads borderline at full-body size, torso and legs
   can't go below the canon garments on screen; he can still take them off in his state, labelled.
5. **Day 0** = the first run of this build (A.1), or the first Accept of his identity?
6. **Grown-out hair art** (C.4): worth making, or is "the picture shows your usual cut" enough until he trims?
