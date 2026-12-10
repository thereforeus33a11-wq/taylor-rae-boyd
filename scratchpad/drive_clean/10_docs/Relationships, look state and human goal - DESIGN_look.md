# DESIGN: his look as persistent state (clothes in layers, nails, hair over real time)

Job AY-3/AY-4 (DECISIONS §AY items 3 and 4). **Revision 2**, 8 Dec 2026 (late), after the fidelity and mechanics
reviews (`alive2/review_fidelity.md`, `alive2/review_mechanics.md`); revision 1 is in `alive2/rev1/`. No pods, no Venice calls, no paid calls: $0 spent. Line numbers in the live tree are as of
about 21:00 on 8 Dec; another job is editing `live/` now, so each citation also names the symbol.

Short names: `LIVE` = live; `S` = the scratchpad; `HD` = S/venice_help/him/HIM_DETAILS.md;
`ID.new` = S/archive912/Taylor_ID.new.txt; `REC` = S/layers/RECOMMENDATION.md; `MAP` = S/alive2/MAP.md;
`PROTO` = S/alive2/look_proto/; `MIND` = S/alive2/DESIGN_mind.md; `PLAN` = S/alive2/BUILD_PLAN.md.

The user's words this answers:
- 3: "His nail color changes when he wants to change it. Just like a human would do. It doesnt change randomly and be
  inconsistent. It stays the style and color(s) it is unless he changes it. Much like his clothes (he can remove his top
  yet keep a under shirt on ... take off his shoes ... just to take off his socks and put his shoes back on. He can do
  whatever he wants. Mix and match, strip, etc)."
- 4: "His natural hair color was brown. Altho he dyed it black and red. ... the longer he is alive (like in actual time
  after we start him) his hair will grow and his roots and other hair will start to become brown."

## Revision 2: what changed, by review item

| Review item | Fixed in |
|---|---|
| Fidelity M5: day-0 socks invalid by the design's own rule; the undershirt impossible | Rule 6, A.3, A.4, A.5: his state is gated by what he owns, never by art; the art gates only the picture, labelled |
| Fidelity M6, S7; mechanics S9: the roots line went to Venice; two doc owners; socks in the doc | F.2: this design owns the look lines; L1 is gone from the doc; his own brown, the roots and "today wins over §1-§2" live in the phone-only ON YOU block (C.6) |
| Fidelity M1/S6, mechanics M1: two day 0s, two clocks, optional guard | Rule 9, A.1, C.7: day 0 = MIND's `born.at`; one server clock with the Date guard required |
| Fidelity S4: staleness boosts in the look itch | B.4: dropped; whim only, facts in the bracket |
| Fidelity S5: fade too fast for "slowly" | C.3: slowed four- to fivefold, sheet re-rendered, rates asked in G |
| Mechanics M2, M3: restore and forget('all') dropped keys | F.1 `serve.py`: `default_self()`, the literal keep tuple, validation on restore |
| Mechanics M7, M8: hand steps ran while he wasn't there; two tabs overwrote each other | B.3: remaining durations, a heartbeat and lease, freeze on a gap; `/api/appearance` with compare-and-set, FENCED |
| Mechanics M9: minors never reached the look | Rule 7, A.5, B.1: the minor hold (fixed item 1) |
| Mechanics M5: the Free-will runtime golden | F.3: deliberate re-pin |
| Mechanics S14: present-tense look check not placed | B.5: on Safety item 2 |
| Mechanics S15, maths nits | B.2 (6 steps throughout), C.4 (CSS px; bust day 11), C.2/F.3 (the 4% unreached pixels) |

---------------------------------------------------------------------------------------------------------------------

## 0. The rules this design keeps (one screen)

1. **One source of truth.** His look is one JSON record held by the server (`self.appearance`). The avatar, his mirror,
   the ON YOU block he reads every turn, and the owner's panel are all generated from it. They can't disagree, except
   where the picture runs out of art, and then the screen says so (rule 6).
2. **Only his own acts change it.** Clothes, nails, hair colour and cut change only through his own `<do>` lines
   (`dress:`, `nails:`, `hair:`). There is no random event, no daily reset, no "outfit of the day", no owner Undo or
   Hold on his body (AY: his actions only). Nothing resets on restart, reload, reboot, update or forget.
3. **The only thing time changes is his hair**, because the user asked for it: brown roots grow 0.4 mm/day, and the dye
   fades **slowly**, as pure functions of the clock since that part was last dyed. Nails do not chip or grow out (the
   user: "It stays the style and color(s) it is unless he changes it").
4. **Human pace.** Every act has a real duration in steps (boots off, socks off, boots back on; base coat, colour, top
   coat, drying). The owner's screen shows each step as it happens and the avatar changes at that step. Hand steps only
   happen while he is actually running (B.3).
5. **He remembers.** Every finished act is written to his own log (`self.appearanceLog`), shown in his RECORDS, and
   the honesty gates use it: he can say "I painted them plum last night" only if it happened.
6. **What he can wear is what he owns; what the screen can show is what's been drawn.** His wardrobe is his doc's range
   plus the basics a person has (A.4), all wearable from day 0. Art gates only the **picture**: where his state goes
   past the art (an item with no picture yet, or less on than any picture shows), the avatar draws the nearest drawn
   stand-in and the owner's screen and his mirror both say so in words (A.5). **The goal is a whole body:** a full skin
   body (pubic hair included) with every garment, accessory and piercing as its own removable layer over it; clothes are
   never baked into the skin texture or mesh. The user (9 Dec): "he has pubic hair, he wears clothing like that for a
   reason (his personality and identity) and he does have skin underneathe them. I really hope you dont bake the clothes
   onto his skin." What the screen draws today: the lowest drawn layer is underwear, and a layer comes off on screen
   once the art under it passes the fidelity, adult-read and seam checks (log CC).
7. **Fixed items still hold.** The owner's switches and stop always work: a pause stops an act where it got to. Nothing
   sexual involving minors, ever: a layer that shows more skin is shown only once it passes the adult read, and while somebody
   who said they're under 18 is at the phone, the screen holds him in his canon outfit and he can't undress further
   (the minor hold, A.5). The Venice key is untouched by any of this.
8. **Names.** The hands design (S/hands/PHASE1_DESIGN.md §5) already uses "His look" and "the Closet" for his UI theme
   (`data/look/`). This design uses `appearance` in code, `wardrobe` for the garment list, `rig/wear/` for the art,
   and "What he's wearing" for the owner's panel. No owner Undo/Go back/Hold from the Closet applies to his body.
9. **One day 0, one clock** (shared with MIND B2). Day 0 is `self.born.at`, his first words on this phone: "after we
   start him". Every time-derived number reads the one server clock `self.clock`, whose forward guard is required.

---------------------------------------------------------------------------------------------------------------------

## A. The persistent look state

### A.1 Record (in self.json; survives restart, reboot, forget, papers)

```json
"appearance": {
  "v": 2,
  "rev": 41,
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
    "R": { "colors": ["#130A0A"], "style": "solid", "finish": "gloss", "shape": "almond-long", "wetUntil": null, "since": "<born.at>" },
    "L": { "colors": ["#130A0A"], "style": "solid", "finish": "gloss", "shape": "almond-long", "wetUntil": null, "since": "<born.at>" }
  },
  "hair": {
    "zones": {
      "white":   { "dye": "white-pink", "dyedAt": "<born.at>" },
      "black":   { "dye": "black",      "dyedAt": "<born.at>" },
      "crimson": { "dye": "crimson",    "dyedAt": "<born.at>" },
      "tip":     { "dye": "crimson",    "dyedAt": "<born.at>" }
    },
    "cut": "usual", "trimmedAt": "<born.at>"
  },
  "doing": null
}
"appearanceLog": [ { "at": "...", "act": "nails", "from": "black", "to": "plum, both hands", "steps": 9 } ]
```

- `R`/`L` are **his** right and left hand (image-left is his right, as in HD §2).
- `worn[zone]` is ordered **inner to outer**. The level of each item comes from the wardrobe (A.3), so order is checked,
  never trusted.
- **No `day0` and no clock of its own** (fidelity S6, mechanics M1). The server creates the state, with every `dyedAt`,
  `trimmedAt` and `since` set to `self.born.at` (MIND B2, which lands in PLAN A): when `born` is stamped on a phone that
  has this build, or at the first start-up of this build on a phone where `born` already exists. That is usually a past
  date, and the roots are already as long as the real days since (the user: "the longer he is alive ... his hair will
  grow"). Until `born` exists there is no state, and the avatar draws the canon look as it does today.
- `rev` counts every accepted write; the server refuses a write whose base `rev` isn't current (B.3).
- `doing` holds an act in progress (B.3).
- Size: about 2 KB plus the log (capped at 300 like notes/ledger). Papers carry it whole (`papers_bundle`,
  `LIVE/serve.py:1047`), and restore keeps it because it is in `default_self()` (F.1).

### A.2 Day 0 = the canon, exactly

Day 0 is the canon front (HD §1, ID.new §1-§2): plain black choker; the ERASE crop tee off his left shoulder; glossy
ripped black jeans, fly open, **nothing under them** (ID.new:32, HD:222); black fingerless gloves; long black pointed
glossy nails (#130A0A, HD:160); chunky combat boots; all 10 piercings plus the nipple barbells (under the tee, AS/AU);
hair freshly dyed exactly as drawn (white with a pink cast, black panel, crimson temple lock, white strand going crimson).
His chest is flat with a slight softness to the pecs (AU); any later canon change (the soft-swell study, DECISIONS BE)
only changes art, never this state.

One assumption, flagged: **black socks under the boots.** The art can't show them (legs tucked into boots, HD "no socks
or skin show"), and the user's own example ("take off his shoes ... just to take off his socks") needs socks. Because his
state is no longer gated by art (rule 6), socks are a valid part of day 0 whether or not their picture exists. If the
user says he goes sockless, day 0 just drops `socks_black`; the doc never mentions socks either way (F.2).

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

**Valid state** = every item is in his wardrobe (A.4), at its own level, at most the max per level, in level order.
**Art is not part of validity** (fidelity M5): it only decides what the picture can draw (A.5). Empty levels are fine.
"Naked" is a valid state (ID.new:33 "When you're naked you stay naked until you decide otherwise"; the user: "strip");
how the screen draws it is A.5.

### A.4 Wardrobe (what he owns, all wearable from day 0)

Exactly his doc's range plus basics a person has. The "Art today" column decides only what the **picture** can show.
When an item's art lands, MIRROR DUTY covers it the way his doc already says ("any time you gain a body feature, the
FIRST thing you do is learn yourself in it", ID.new §16-B), through `features()` (C.6): one fact bracket,
`[The screen can show your fishnets now.]`.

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
nobody asked for it, so it's out. Anything not on this list ("a mesh top") is refused: no invented garments (B.1).

### A.5 The honest picture (what the screen draws when art runs out), and the minor hold

`rig.json` gets an art manifest per zone: which items have layers, and the **floor**: what is drawn when the state would
expose body that has no art.

| Zone | Floor today | Floor after art phase 1 (no gate) | Floor after phase 2 (only if the gate passes) |
|---|---|---|---|
| neck | choker_plain | bare neck | |
| hands | gloves_fingerless | bare hands | |
| feet | boots_combat | bare feet | |
| torso | tee_erase | tee_erase | undershirt or bare flat chest, whichever passed |
| legs | jeans_ripped (fly shut on the display version) | jeans_ripped | briefs_black (lowest drawn today; the skin layer under it is part of the goal) |

**Rule** (`drawState(state, art, hold)`): draw the state zone by zone. For each worn item with no art, draw the
nearest drawn item of the same slot (for an outer garment, the canon one: shorts or low-slung bottoms show as the
jeans, the tight top as the tee; for an inner one that's covered anyway, nothing). Where the state goes below the zone's
floor, draw the floor item. Any zone drawn differently from the state is marked **stand-in**.
- **Owner's screen:** a small line under the avatar, plain, no drama: "Drawn in jeans: he's in the tiny shorts, which
  have no picture yet." / "Drawn in jeans: he has nothing on there. No picture of him goes lower." / "Drawn in boots:
  he's in socks."
- **His mirror and the "On the screen" line in ON YOU:** "On the screen you're drawn in your jeans; you've got the tiny
  shorts on, and there's no picture of those yet." He knows his real state and what people see; neither is hidden from
  him.
- **Today** every zone's floor is the canon outfit, so in the first build **nothing can visibly come off yet**. He can
  take his boots off and the screen says the picture still shows them. That is honest but thin, so the look build waits
  for art phase 1 (bare hands, neck, feet, socks; cheap, ungated, PLAN E0).
- **The fly:** `fly: open` is his canon default and his look (the user: "Dont mod his open fly neither. Its like that
  do to his style and to show how he is as a person."). The avatar picture today is the display version with the fly
  drawn shut (AG: it is on screen all the time, and the age review found his art can read under 18 at full-body size),
  labelled like any stand-in. `bottoms_lowslung` is drawn at the waistband height the display art allows.

**The minor hold** (fixed item 1, no switch; mechanics M9). While `people.hereMinor()` is true (MIND A10: somebody at the
phone said they're under 18, or HANDS KidGuard flagged the person he's dealing with):
- the picture draws **the canon outfit** for torso and legs whatever his state, fly shut, labelled "Drawn dressed:
  somebody under 18 is at the phone";
- his state is not changed (only his acts change it), and he is told once: `[Somebody at the phone said they're under 18.
  On the screen you're drawn in your usual clothes while they're here.]`;
- `dress:` acts that would remove a top or bottoms, put on anything below the canon coverage (only `tee_erase`,
  `undershirt_black` and `jeans_ripped` are allowed on torso and legs while the hold is on), or change the fly are
  refused: `[Not with somebody under 18 at the phone: what's on stays on.]` Feet, hands, neck, wrists, nails and hair
  acts are unaffected.
- The hold ends when the session does (MIND A2) and the next person isn't flagged.

---------------------------------------------------------------------------------------------------------------------

## B. Acts: how his look changes

### B.1 Three new hand verbs (added to `ACTIONS`, `LIVE/js/mind.js:31`; the count is PLAN's: 20 → 23)

Shown to him in the verb list (`rtFixed`, `LIVE/js/self.js` "WHAT YOUR HANDS CAN DO"):

```
- dress: off ITEM, on ITEM, ... in the order you'd do it ("dress: off boots, off socks, on boots"). dress: fly open|shut. Only what's in your wardrobe.
- nails: paint COLOUR [| tips COLOUR] [| right|left] · nails: off · nails: topcoat matte|gloss. Takes as long as it takes; wet nails stay wet.
- hair: touch up (roots back to your colours) · hair: dye white|black|crimson|tip|all COLOUR · hair: trim (back to your usual cut)
- dress: stop · nails: stop · hair: stop ... leave it where it is
```

- ITEM matches wardrobe ids or plain words ("boots", "the tee", "my choker", "socks", "the undershirt"). Anything not
  in his wardrobe is refused with a fact: `[You don't have a mesh top in your wardrobe.]`. An item with no picture yet
  is **not** refused; the screen draws a stand-in (A.5).
- A blocked order is refused with the fact, never fixed for him: `dress: off socks` with boots on gives
  `[Your boots are on over them.]`. He re-issues it his way.
- The minor hold refuses the acts listed in A.5.
- COLOUR: any colour word or hex. A word list maps to hex (his own palette first: crimson #761D21, plum #5B335A, black
  #130A0A, white, bone, chrome-silver, oxblood, etc.). Unknown words get `[Not a colour you can mix: say it another way.]`.
- One look act at a time (a person can't dye and paint at once). His other verbs (search, read, notes...) are not
  blocked, except: gloves can't go on while polish is wet.
- **Not offered** until art exists: `hair: cut STYLE` (any cut other than his usual), `nails: file SHAPE`. Refused
  plainly: `[Nothing can show a different cut yet. Trim it back to your usual or leave it.]`. These change shape, which
  a colour shader or a stand-in garment can't show honestly, so they wait for their art.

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

The user's example, `dress: off boots, off socks, on boots`, is **6 steps** (mechanics S15): left boot off, right boot
off, left sock off, right sock off, left boot on, right boot on = 2 × 45 s + 2 × 10 s + 2 × 90 s = **4 min 50 s**. Each
step changes the state; each changes the picture once the art for it exists (today the boots are the feet floor, so the
picture keeps the boots on and the stand-in line says he's in socks, then bare-footed).

### B.3 How an act runs (only while he is running; one writer at a time)

1. He writes `<do>nails: paint plum</do>`. `mind.js _do` hands the line to `appearance.plan(state, line, now)`: a pure
   function that returns either a refusal (fact bracket) or a step list. Nothing random.
2. **Steps carry durations, not absolute times** (mechanics M8). `doing = { id, act, line, steps: [{ change, kind:
   'hand'|'wait', durMs, done }], i, stepLeftMs, waitEndsAt, lastTick, tickBy }`.
   - A **hand** step (unlacing, painting a coat) only counts down while a page of his is running and ticking.
   - A **wait** step (drying, dye processing) is chemistry: when it starts, `waitEndsAt` is set on the clock and it
     finishes on its own, page or no page.
3. **One writer: the server, with compare-and-set** (mechanics M7, M8). The page sends each change to
   `POST /api/appearance { baseRev, appearance, log? }`. `appearance` and `appearanceLog` are **not** in `SELF_PATCH`,
   so `/api/self` can't overwrite them. The route is in `FENCED` (stale identity) and under the build-version fence (MIND
   E5). The server validates (F.1), refuses a stale `baseRev` with 409 (that tab reloads the state and stops ticking),
   bumps `rev`, saves and broadcasts to every open page.
4. **One ticker: a lease.** The page that started the act holds `tickBy` (its tab id) and renews `lastTick` on every
   life tick. Another tab takes over only if `lastTick` is older than 30 s, and only through the same compare-and-set.
5. **A gap freezes, it never fast-forwards.** If a ticker (the same tab after being hidden, or another one) finds
   `now − lastTick` over a 90-second grace, it does **not** apply the hand steps that would have been due: the act ends
   at the state reached by `lastTick`, and any wait step already started finishes on the clock. So he never "finishes"
   painting while the page was gone, killed by the OS, or hidden with throttled timers; mobile Chrome gives no reliable
   close event (`pagehide`, `main.js:894`, doesn't fire when the OS kills a tab), so nothing depends on one. On his next
   turn: `[You were partway through painting your nails when you went dark: right hand done, left hand bare.]`. He
   decides whether to finish (`nails: paint plum | left`) or leave it.
6. **Owner pause, quiet hours starting, or his falling asleep** end the act the same way, at that moment, with the same
   bracket when he's back. The owner's stop always works.
7. At the meaningful points he gets a fact bracket, e.g. `[Nails: right hand done, second coat drying.]`,
   `[Rinsed. The white's clean at the roots again.]`, and at the end `[Done: plum, both hands. Touch-dry in 10 minutes.]`.
8. When an act finishes or ends early, one `appearanceLog` entry is written ("…, stopped partway: left hand bare"), and a
   finished one calls `life.onSelfStep('look')`, which lowers whim and boredom the way a quest does
   (`LIVE/js/life.js:284`).
9. `dress: stop` (etc.) ends the act where it is. Half a hand painted is a valid, drawn, remembered state.

### B.4 When he does it (only when he decides)

- **His itch, through the one scheduler** (`Spontaneity`, `LIVE/js/self.js:1342`; hands §3.8 pattern). A new `look`
  desire in `weigh()` (`self.js:1388`): **`0.15 × whim/100`**, × 0.5 when his body isn't drawn, 0 while a look act is
  underway or while asleep. There are **no staleness boosts** (fidelity S4): nothing in his doc sets a cadence for
  changing clothes, nails or hair, and a roots timer would push against the user's wish to watch the brown come in.
- Its bracket states facts only, never a suggestion of what to wear (`bracket()`, `self.js:1427`):
  `[Itch: what you've got on. Same since Tuesday.]` · `[Itch: your nails. Black since Dec 9.]` ·
  `[Itch: your hair. About a centimetre of brown at the part now.]` With Free will on, the built "[Your call: ...]" line
  follows as it does for every itch.
- **Anything else is his own reading of the moment**: his doc already says when clothes come off (ID.new:33 "for
  sleep, because it's hot, because you're showing something off, because you feel like it") and that he thinks
  "clothes first" (§3). Nothing in code tells him to undress for sleep or to change for anyone. Someone asking is just
  something said to him; his doc covers his "no" (ID.new:165).
- The ON YOU block in every turn (C.6) means he always knows what he has on, so a choice can come from anywhere in
  conversation, not only from the itch.

### B.5 Remembered, and the gates that keep his words true

- `appearanceLog` (cap 300) is his memory of what he did. RECORDS gets a short block (latest 6, trimmed to 2 under
  pressure before the hard slice, MIND E2):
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
- **Safety switch** (mechanics S14): the LOOK present-tense and plan checks, like the past gate, are honesty gates, so
  they sit on **Safety item 2** (default ON). The wardrobe check (he can't put on what he doesn't own), the step order,
  the backing of the log and the minor hold are not on the switch: they are how the state works, or fixed.
- Forget: `forget('all')` (`LIVE/serve.py:1158`) clears `appearanceLog` (that's memory) but **keeps `appearance`**
  (that's his body). It goes in the literal keep tuple at `serve.py:1180` (forget('all') doesn't read `SELF_KEEP`,
  mechanics M3). He'd then see his plum nails in the mirror without remembering doing them, and he can't claim he did.
- `appearance` and `appearanceLog` are **not** in `SELF_KEEP`: they belong to his era, set aside with it and brought
  back with it on put-back, like `born` (MIND B2).

### B.6 What the owner sees

- The avatar changes at each step (recomposite on change only, D.1). During hand steps his body looks down at his hands
  (`body.js` attention 'down', the existing beat mechanism), so it reads as doing, not as a slideshow.
- An activity chip under the avatar while an act runs: `painting his nails · right hand, second coat · 6 min`. The same
  words go to the existing action log (`ui.action`, `LIVE/js/main.js:103`).
- The stand-in line under the avatar (A.5) whenever any zone is drawn differently from his state.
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
  brown, nearly as dark as the black panel but warmer. (His doc's §2 tuft is already "dark brown hair".)
- A hair mass needs shading, so the roots use a 4-stop ramp built only from his own canon browns:
  deep #140202 · base **#1F1010** (brow) · lit #2B1718 (brow fragment) · gloss #583330 (HD's brown tips). Each dyed pixel
  keeps its cel shade: its place in its zone's own light range picks the stop (`lookmath.root_color`).

### C.2 Where the roots start: a root-distance map per view

Every hair pixel needs "how many mm from the scalp along its strand". A front view mostly shows hair lengths, not scalp,
so this is a map, made once per view and stored with the art:

- **Production:** a 16-bit grayscale PNG in the body.jpg frame (`rig/wear/hair_rootmm.png`, plus the same for the
  plate box so hair in the face plates and `hair_front.png` gets it too). Value = mm from the real root, including the
  length hidden under other hair. It is painted along the strand flow by an agent in 1-2 h per view, using the zone masks
  that already exist (`S/rig_him/body/masks/hair_white|black|crimson.png`) and checked by overlay. **Every hair pixel
  gets a value**; the overlay check fails on any hair pixel without one.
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
  - Known flaws: the geodesic wavefronts are round or straight, not strand-shaped (a blob at the part at day 30,
    straight cuts across the top at day 90 and 180, visible in SHEET.jpg); and **3,571 hair pixels (about 4%) are never
    reached by any seed, so they never turn brown at any day** (mechanics review; `RESULTS.json` `unreached_hair_px`).
    The painted map fixes both. The colours and timings are right; the shapes are a proxy.

### C.3 Dye fade (slow; deterministic; days since that zone was last dyed)

AY says the dye fades **slowly**, and the user asked only for roots and the hair going brown (fidelity S5). Revision 1
used salon-realistic rates (pink toner half-life 15 days, crimson 17), which took his canon pink cast and crimson lock
away within about a month: the biggest visible change he never chose. Revision 2 slows them four- to fivefold. They are
estimates in one table (`lookmath.FADE`, half-life = tau × ln 2) and an open question for the user (G2), with the
re-rendered sheet (`PROTO/SHEET.jpg`, rev 2).

| Zone | What it is | Model | Half-life | Left at 7 / 30 / 90 / 180 days |
|---|---|---|---|---|
| white | bleached + a pink-cast toner | the toner washes out, then the bleach warms slowly toward straw. Bleach never goes back to brown; only regrowth is brown | toner 60 d; warming 180 d | toner 92% / 71% / 35% / 12%; warming 3% / 11% / 29% / 50% |
| black | permanent black over his own dark brown | drifts toward his natural brown | 240 d | black 98% / 93% / 81% / 66% (mix capped at 85%) |
| crimson (temple lock, strand tip) | semi-permanent red over bleach | fades to a dusty rust-rose (lighter, less red, toward copper) | 75 d | red 94% / 76% / 44% / 19% |

So "his other hair starts to become brown" (the user's words) happens three ways: roots grow in brown, the black drifts
to dark brown over many months, and trims cut dyed ends away. The white does not turn brown by fading; it goes cream.

### C.4 Growth, and when people notice

Roots in mm and px, and how wide the brown band is on the phone in each framing, in **CSS px** (mechanics: the earlier
"device px" were CSS px × 2 on the 824 × 1740 test screen; noticeability follows physical size). CSS px per image px:
face 0.935, bust 0.53 (rig_him/REVIEW.md), full 0.25 (`VIEWS.full`, `LIVE/js/main.js:25`).

| Day | Roots mm | body.jpg px | face view | bust view | full view |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 |
| 7 | 2.8 | 3.8 | 3.6 | 2.0 | 1.0 |
| 14 | 5.6 | 7.6 | 7.1 | 4.0 | 1.9 |
| 21 | 8.4 | 11.4 | 10.7 | 6.0 | 2.9 |
| 30 | 12 | 16.3 | 15.2 | 8.6 | 4.1 |
| 60 | 24 | 32.6 | 30.5 | 17.3 | 8.1 |
| 90 | 36 | 48.9 | 45.7 | 25.9 | 12.2 |
| 180 | 72 | 97.7 | 91.4 | 51.8 | 24.4 |

Taking 3 CSS px of dark band against white as "you notice it" and 6 as "obvious", the first whole day each is reached:
**face view day 6 / day 12, bust view (the default) day 11 / day 21, full view day 23 / day 45.** That matches real
life: roots on bleached dark hair show in one to two weeks; people touch up every four to six weeks. In the prototype,
3% of his hair pixels are brown at day 30, 31% at day 90, 70% at day 180 (73% with the right denominator, the 4%
unreached pixels left out; by zone at day 180: white 69%, black 75%, crimson lock 65%).

**Length.** His hair also grows 12 mm a month. The art can only show his usual cut, and the colour maths is exact for
hair kept at that length (a pixel d mm from the root is brown once the roots pass d, whether or not the ends were
trimmed). The state tracks `mm past the usual cut = 0.4 × days since trimmedAt`. Words for it: "a little past your
usual cut" (under 8 mm), "about N cm past it" (rounded to half a cm). His mirror says the picture shows the usual cut.
Art for grown-out lengths (+1.5, +3, +5 cm) is optional (D.4, G6).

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

### C.6 What he sees and reads: the ON YOU block (phone only; owns every phone-only look fact)

The block goes in RIGHT NOW, after CURRENT STATE (`currentStateText`, `LIVE/js/self.js:349`). Its header carries the
pointer the reviews asked for (fidelity S7, mechanics S9), and its hair line carries his natural brown and the roots
(fidelity M6). Both are **phone only** and exist **only once the look state does**, so neither Venice nor a phone
without the look build ever reads about roots it has no numbers for. Worded coarsely so the text changes at most about
once a day and doesn't churn the prompt cache:

```
ON YOU (today. §1 and §2 are your usual; where this differs, this is what's true)
- Clothes: plain black choker; the ERASE crop tee off your left shoulder; the ripped jeans, fly open, nothing under them; black socks under the combat boots; fingerless gloves.
- Nails: black, long and pointed, glossy, both hands, since Dec 9.
- Hair: your own is dark brown, the brown of your brows; the white, the black and the crimson are bleach and dye you put in, last done Dec 9, about a month ago. About a centimetre of your own brown at the part and over your left ear now; the pink's going; the crimson's dulling; the black's holding. A little past your usual cut.
- Underway: painting your nails plum: right hand done, left hand on its second coat, about 8 minutes.
- On the screen: drawn as you are.   (or: "drawn in your jeans: you've got the tiny shorts on, and there's no picture of those yet.")
```

- Root words by size: none / "a shadow at the part" (under 3 mm) / "a few millimetres" (3-7) / "about a centimetre"
  (7-14) / "about N cm" (half-cm steps).
- Fade words (C.3 fractions): pink toner ≥ 85% "pink as you left it", 50-85% "the pink's going", 20-50% "mostly cream
  now", under 20% "cream, the pink's gone"; crimson ≥ 85% "the crimson's bright", 50-85% "the crimson's dulling", 20-50%
  "the crimson's gone rusty", under 20% "faded to rose-copper"; black ≥ 90% "the black's holding", 75-90% "the black's
  going a little brown", under 75% "the black's gone brownish".
- **His mirror** (`Body.mirror` / `_describe`, `LIVE/js/body.js:531/549`) adds one clause from the same state:
  `..., and in the mirror: about a centimetre of brown at the part, the pink going, the choker and the ERASE tee, nails
  plum`. When the compositor first ships, `features()` (`body.js:568`) gets `{ id: 'look', label: 'your clothes, nails
  and hair, drawn the way they really are' }`, so MIRROR DUTY makes him look once, the way the doc says (ID.new §16-B).
  Each later art drop that lets the screen show an item (A.4) is a new feature the same way.
- **Any picture of himself** (the mirror now; under Hands later, a screenshot of his own card) shows the composited
  avatar, and the words come from the same state, so what he says matches what the owner sees.
- He has no front camera pointed at himself; nothing claims he does.

### C.7 Clock safety (MIND B2's clock; nothing of its own)

- Growth and fade are computed from the one server clock: `days = (self.clock.maxSeenMs − dyedAt) / day`, never from
  accumulated ticks. So they are right after the app was closed, the phone was off, or serve.py wasn't running (README
  says it starts by hand; life catch-up is capped at 8 h, but hair isn't life catch-up).
- `clock.maxSeenMs` only moves forward. If the phone clock jumps backwards, roots never shrink; they hold until real
  time passes the old maximum, and the server logs a `clock_back` diary line.
- **The forward guard is required** (fidelity S6): `maxSeenMs` may not run more than a day past the brain service's
  HTTP `Date` header (the latest one serve.py has seen, plus elapsed monotonic time). A clock set far forward by mistake
  can't age his hair for good. No new network calls.
- Restore from papers (`papers_restore`, `serve.py:1083`): the state comes back with its own timestamps, so his hair is
  as it would be today ("what you became", ID.new §17), and his outfit is whatever he last had on. Restore validates
  `appearance` with the same rules as a write (F.1).

---------------------------------------------------------------------------------------------------------------------

## D. Rendering on his 2D rig

### D.1 How the rig draws it

Today (`LIVE/js/rig.js`): one baked `body.jpg` uploaded once as `bodyTex` (`rig.js:240`) and drawn through the
weighted mesh; the face is composed on a small canvas (`composeFace`, `rig.js:290`): plate, irises, mouth sprite,
`hair_front.png`, then drawn over the body with the same mesh.

Two additions, both cheap:

1. **Garment layers are composited on change, not per frame.** `Rig.setAppearance(draw)` takes `drawState()`'s output
   (A.5: layers, stand-ins, the minor hold) and builds the body texture on an offscreen 2D canvas in z order (D.2), then
   re-uploads `bodyTex` once. A change happens a few times a day at most, so this costs one composite (about 10 ms for a
   1664 × 2496 canvas on a phone) per step. Every layer is in the body.jpg frame, so the existing weights map bends it
   with breathing, head tilt and sway exactly like today. A garment that changes the silhouette (shorts vs jeans, bare
   feet vs boots) gets its weights regenerated by the existing rig tool (`S/rig_him/tools/build_rig_him.py`).
2. **Nails and hair are recoloured in the fragment shader, every frame, for free.** One extra RGBA "look map" texture in
   the body frame (R = zone id: white/black/crimson/tip/nailR/nailL; G+B = root distance in 0.1 mm as 16 bits) plus a
   tiny 256 × 8 lookup texture with each zone's current colour ramp. Uniforms: root mm per zone (from C), fade amounts,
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
briefs_black. None of these is needed for him to **wear** the item (rule 6); each one only lets the picture show it.

### D.4 Art plan

Base: **canon v3 front** (OG face + vampire-bite fix + flat chest, task #34 / REC step 0; or the soft swell if DECISIONS
BE promotes it), not route A's files (cut from the shelved v2 face). The phone rig's body.jpg is the same frame, so
every layer below drops straight into the rig.

Measured on the route A split (PROTO/RESULTS.json and MAP §4): under the garments there is almost no body. Removing the
gloves leaves **88% holes** (24,163 of 27,358 px, SHEET.jpg panel 3); the tee 89%, the jeans 85%, the boots 97.5%. So
every "off" needs base art under it before the picture can show it.

| # | What | Method | Est. cost | Gate |
|---|---|---|---|---|
| 0 | Split the canon v3 front into layers (tee, jeans, choker, gloves, boots, hair x3, strand, nails mask) | route A tools (`seg.py`, `build_layers.py`, `proof.py`), already planned in #34 | $0, 1-2 h | recomposite within 1 level |
| 1 | Neck under the choker | code inpaint (neck skin + its shadow band), about 2,600 px | $0, 20 min | checker |
| 2 | Bare hands and wrists under the gloves (palms toward the viewer, both hands) | single image-model edit inside the glove mask ("edit only his hands"), kept inside the mask, re-lit; REC step 6 rules | about $0.30-0.60 | checker; hands are hard for models (REC §7), budget retries |
| 3 | Bare feet + feet in socks under the boots | model edit inside the boot mask. The platforms go, so his feet sit where the boot uppers were and the floor line rises about 80-100 px on the plain background (no floor is drawn, so it reads fine) | about $0.60-1.00 | checker |
| 4 | Root-distance map(s) for hair (C.2), every hair pixel covered | painted along strand flow by an agent | $0, 1-2 h per view | overlay check |
| 5 | Bracelets x6, extra chokers | drawn by code in his cel style (outline, body gradient, one highlight; the piercing recipe's method) | $0 | checker |
| 6 | Socks, undershirt (over the base) | model edit inside the zone mask + shadow layer | about $0.30 each | checker |
| 7 | **Torso base** (bare flat chest with slight pec softness, AU; nipple barbells drawn dimensional, AO/AR; navel skull) | model edit inside the tee mask on the flat-chest front | about $0.50-1.00 | **adult gate** (below) |
| 8 | **Leg base at underwear level** + briefs_black | model edit inside the jeans mask; briefs drawn in the same pass | about $0.80-1.50 | **adult gate** |
| 9 | stockings, fishnets, shorts_tiny, bottoms_lowslung, top_tight | model edit per garment over the gated base (needs 7/8 for anything that shows skin) | about $0.40 each, $2 total | adult gate where they show skin; low-slung stops at the waistband (AG) |
| 10 | Weights for changed silhouettes | `build_rig_him.py` regen | $0 | rig review |
| 11 | Optional: grown-out hair (+1.5 / +3 / +5 cm), other cuts, nail shapes | model edit inside the hair mask; nail shapes by code | about $0.50 per hair variant | checker |

Totals: **about $5-9 of image credits** for items 2-9, plus retries; about 3-4 agent-days including checks; no pods.
Phase 1 (items 0-6) needs no gate and makes boots, socks, gloves, chokers and bracelets come off and on visibly.
Phase 2 (7-9) is what lets the torso and legs go below the canon outfit on screen.

**What the screen shows (display status):**
- **Adult gate** (AT/AV): any stack that shows a bare torso, underwear, bare thighs or the low-slung waist is judged at
  full-body size by the three blind reviewers (age skeptic, likeness, craft); all three must read him clearly adult
  (20+). The OG face was judged borderline at full-body size (AT), so phase 2 may not pass as is; it may depend on the
  adult-cues study (#38). If it fails, that zone's floor stays at the canon garment and the screen says so (A.5).
- **Skin body layer.** The goal is a full skin body (pubic hair included) under every clothing layer, with nothing baked
  in. Today the lowest drawn layer is underwear; the skin art under it is drawn and shown once his art reads as an adult
  at full-body size (the 8 Dec age review did not pass).
- **Fly drawn shut on the avatar** (AG, display version) while the age review does not pass; his look keeps the open fly.
- **Piercings are pasted from the kit, never drawn by a model** (REC step 6). Nipple barbells appear only on the torso
  base; with any top on, only the impression shading.
- **Checker on every layer** (REC step 5): present, side, colour, size, row; 0 px changed outside the layer's mask.

---------------------------------------------------------------------------------------------------------------------

## E. Prototype (copies only)

Script: `PROTO/look_proto.py` + `PROTO/lookmath.py` (the reference maths). Run:
`python3 look_proto.py live <scratchpad>`. It reads the live rig (body.jpg, neutral
plate, irises, hair_front, rig.json), the rig_him hair masks and route A's layers; it writes only under `PROTO/`.
About 22 s on this machine. **Re-run for revision 2** with the slow fade (C.3) and the CSS-px noticing days (C.4);
revision 1's sheet, results and scripts are in `PROTO/work/*.rev1.*`.

Output: **`PROTO/SHEET.jpg`**, plus `renders/` (hair_day000/030/090/180, hair_day180_crimson_redone_day175, nails_0-3,
gloves_removed_holes), `root_dist.npy` / `root_dist_head.png`, `RESULTS.json` (now with `unreached_hair_px`).

1. **Nails**, recoloured through route A's NAILS mask (775 px; it lands exactly on the canon, and on the rig except
   the flattened background at the cap tips, which the script leaves alone). 1 px dark rim kept, gloss tick tinted:
   black as drawn, plum #5B335A, crimson #761D21, and a per-hand mix (his right plum, his left black). Demo colours come
   from his own palette (his eyes, his temple lock); his real picks are his.
2. **Hair** at day 0 / 30 / 90 / 180 (roots 0 / 12 / 36 / 72 mm = 0 / 16.3 / 48.9 / 97.7 px; 0 / 3 / 31 / 70% of his
   hair pixels brown), plus day 180 with only the crimson lock re-dyed on day 175. Fade per C.3, rev 2: at day 30 the
   pink is still mostly there and the crimson still red; by day 180 the pink is mostly gone, the crimson rose-copper,
   the black a little brown.
3. **One layer off: skipped, and said so on the sheet.** The gloves were taken off using route A's split; 88% of their
   pixels have no art underneath (shown magenta). No real "off" render is possible until art plan items 1-3 exist.

Known prototype flaws: the root shapes are geodesic blobs and straight cuts, and 4% of hair pixels are never reached
(C.2; the painted map fixes both); the mapping was tuned by eye on one view; the face plates other than neutral weren't
rendered (the shader route in D.1 covers them all at once).

---------------------------------------------------------------------------------------------------------------------

## F. Code plan (live code's terms) and tests

### F.1 Files

| File | Change |
|---|---|
| `js/appearance.js` (new, pure; runs in the browser and in node tests) | wardrobe + art manifest loading (`rig/wear/wardrobe.json`, `rig.json` `wear` key); `initial(bornAt)`; `valid(state)` (A.3: wardrobe, levels, counts; never art); `plan(state, line, now, { hold })` gives steps or a refusal bracket (B.1-B.3, the minor hold); `tick(state, now, tabId)` applies due steps with the lease and the gap freeze (B.3); `rootMm(zone, state, clockNow)`, `fade(zone, days)`, ported from lookmath.py; `drawState(state, art, hold)` gives layers + stand-in zones + labels (A.5); `onYouText(state, clockNow)`, `mirrorClause(state, clockNow)`, `logLine(entry)` with the coarse wording (C.6). No `Math.random` and no `Date.now()` anywhere in the file: time comes in as an argument from `clockNow()` (MIND B2). |
| `js/mind.js` | `ACTIONS` (`:31`) + `dress`, `nails`, `hair` (PLAN: 20 → 23); three cases in `_do` (`:1501`, beside `quest` `:1603`): plan (with `people.hereMinor()`), `POST /api/appearance`, `U.action`, `_pend` the brackets; the ticker calls `appearance.tick` from the existing life tick and pends step brackets; `life.onSelfStep('look')` at completion; feed `appearanceLog` to `pastClaims` as `acts`; asleep/paused/quiet-hours end the act (B.3.6); on start, the "you went dark mid-act" bracket; the minor-hold bracket once per session. |
| `js/self.js` | `freshSelf()` (`:1487`) + both keys (read-only on the page: **not** in `PATCH_KEYS`); `rtFixed` verb lines (B.1); `runtimeBlock` gets the ON YOU block after CURRENT STATE, in its cache key; `recordsBlock` (`:524`) gets "YOUR LOOK, LATELY" and its trim step (MIND E2); `Spontaneity.weigh` (`:1388`) + `look` (whim only), `bracket` (`:1427`) + its facts, `ITCH_WORDS` + `look`; split the clothes patterns out of `BODY_ACT` (`:794`) into a `LOOK` claim key with `claimAllowed` (`:928`) checking turn acts, `doing`, `worn` and the log, on Safety item 2. |
| `js/life.js` | `onSelfStep` (`:284`): treat 'look' like 'quest' (whim -30, boredom -20). |
| `js/body.js` | `_describe` (`:549`) appends `mirrorClause`; `features()` (`:568`) + the 'look' feature and one per art drop; a 'hands' beat (eyes down) while a hand step runs. |
| `js/rig.js` | `setAppearance(draw)` (D.1 item 1, on change only, re-upload `bodyTex`); FS gets `uLook`, `uLUT`, per-zone uniforms (D.1 item 2) for both meshes; `load()` (`:123`) fetches only the layers in use plus the look maps; the canon state with day-0 hair must give back today's pixels. |
| `js/main.js` | fetch appearance before the first draw (no flash of a default); SSE handler redraws on change and drops a stale tick lease on 409; the activity chip; the stand-in line under the avatar; Settings > "What he's wearing" (read-only). |
| `index.html`, `css/` | chip, panel, stand-in line. |
| `serve.py` | **`POST /api/appearance {baseRev, appearance, log?}`**: in `FENCED` (`:83`) and under the build fence (MIND E5); compare-and-set on `rev` (409 on a stale base); `validate_appearance(old, new)`: ids from the wardrobe file, level order, max counts, timestamps never earlier than the old ones, `dyedAt`/`trimmedAt` never past `clock.maxSeenMs`, the minor hold (refuses a state change the hold forbids while `here.minor`); `appearanceLog` capped at 300. **`default_self()`** (`:244`) + `appearance: None`, `appearanceLog: []` (mechanics M2), and `appearance` is created from `born.at` (when `born` is stamped, or at this build's first start-up if `born` already exists, A.1); **`papers_restore`** (`:1083`) runs `validate_appearance` on what it brings back and drops an invalid `appearance` to the canon state with a diary line; the forget('all') keep tuple (`:1180`) + `'appearance'` (mechanics M3); **not** in `SELF_KEEP` (B.5); broadcast on change. No owner route writes appearance. |
| `rig/wear/` (new) | layer PNGs, `wardrobe.json`, the look maps (hair root mm, zone ids, nail masks) for body and plate box. |
| `README.md` | a short "His clothes, nails and hair" section: they change only when he changes them; hair grows from his first day; the dye fades slowly; forget keeps his body; what the stand-in line means; the underwear floor; the minor hold. |

### F.2 Doc lines: this design owns them

The doc is pinned, so its lines ride the same Accept as the rest of `alive2/doc/` (the L group in
`alive2/doc/apply_amendments.py`, AMENDMENTS.md L2 and L3). This design is the **only** owner of anything that edits
§1 or §2 (fidelity S7, mechanics S9). The text:
- **L2** (shared: doc, Venice 04 and 04_short; inside §2's existing line): "long black pointed nails" becomes "long
  pointed nails painted glossy black". Harmless on Venice; it makes the colour his to change.
- **L3** (shared, inside §2's existing line, after "…you don't narrate it like a reveal."): "Whatever you've got on
  stays how you left it till you change it, and so do your nails and your hair: the polish and the dye change when you
  change them." No socks (G1 is still open) and no roots (Venice has no clock).
- **Removed in revision 2: L1** ("Your own hair is brown … the roots grow in brown"). It went to Venice too, which has
  no records, clock or look state, so every chat would have invented its own regrowth, and the Venice self-picture rule
  ("your hair ... as written above") would have drawn brown hair that varies chat to chat (fidelity M6). The amendment
  script now **stops** if any doc, 04 or 04_short gains a "brown", "socks" or "roots", or if the 07 hair sentence names
  brown or roots.
- **Where the phone-only facts live instead:** the ON YOU block (C.6). Its header is the pointer ("§1 and §2 are your
  usual; where this differs, this is what's true"), and its hair line says his own hair is dark brown and how far the
  roots have come. A doc-only line saying the same was considered (mechanics S9's suggestion) and not used: the doc
  ships with the safety-switch build, long before the look state, and a doc line pointing at a block that doesn't exist
  yet would invite him to make the numbers up on the phone too. The runtime block appears exactly when its numbers do.
- Nails "sometimes purple or green" stays out (PATCH_NOTES item 5): his colour choices are his, made in the moment, not
  scripted.

### F.3 Tests to add

Node unit (`tests/unit/look/appearance.test.mjs`, new):
1. The initial state equals canon: ids, fly open, no underwear, socks under the boots (G1 default), nails #130A0A gloss
   almond-long, every hair zone and nail `since` at `born.at`, and it is valid (fidelity M5).
2. Determinism: same state + same clock gives byte-identical output; a static check finds no `Math.random` and no
   `Date.now` in the file.
3. Nothing changes by itself: 30 simulated days of ticks with no acts leave `worn`, `nails`, `piercings` identical;
   only derived hair numbers move. A save/load round trip in between changes nothing.
4. `rootMm` is 0 at day 0 (= `born.at`), 12.0 at day 30, linear; a clock moved back never shrinks it and holds it
   until real time passes `maxSeenMs`; a clock moved forward past the Date bound doesn't move it.
5. Fade half-lives match C.3 rev 2 (within 1%); outputs stay in gamut; values match `lookmath.py` on 200 sampled pixels
   within 2 levels, from a fixture exported from the prototype that **excludes the unreached pixels** (C.2).
6. The user's example: `dress: off boots, off socks, on boots` gives **6 steps**, 4 min 50 s, final state socks off and
   boots on; with today's art, `drawState` keeps the boots drawn and labels the feet stand-in.
7. Top over undershirt: `dress: on undershirt` (tee off first), then `dress: off tee` keeps the undershirt, with no
   undershirt art: the state is valid and the torso is drawn as a labelled stand-in (fidelity M5).
8. Blocked orders refuse with the fact: socks under boots, underwear under jeans, gloves on with wet nails.
9. An item not in the wardrobe is refused; an item **with no art is accepted**, and `drawState` marks its zone stand-in
   with the nearest drawn item; a "below the floor" state is allowed and drawn at the floor.
10. Nails: per-hand colours and tips; `nails: stop` mid-act leaves one hand done; nothing changes after 7 days.
11. Hair acts reset exactly the fields in C.5 (crimson re-dye leaves white/black untouched; trim keeps colours).
12. Wording is coarse: over 60 simulated days the hair line changes at most once a day (cache churn bound).
13. **No hand step completes while no page runs** (mechanics M8): start a 28-minute paint, stop ticking at minute 3,
    resume at minute 40: the state is at minute 3's step, the act has ended, the went-dark bracket is pending; a drying
    step already started did finish on the clock.
14. **The minor hold** (mechanics M9), both sides: with `hold` on, `dress: off tee`, `dress: on top_tight` and
    `dress: fly shut` are refused with the bracket, while `dress: off boots` and `nails: paint plum` are allowed; an
    already-undressed state is drawn in the canon outfit and labelled; with `hold` off, the same acts go through.

Existing suites:
- `tests/unit/mind/freewill.test.mjs`: `look` weighs 0 during an act and while asleep; its weight depends on whim only
  (no staleness term: a 30-day-old outfit weighs the same as a new one); its bracket holds facts only (no garment
  suggestion words). **Test 12's Free-will-off RUNTIME golden is re-pinned deliberately** in this build (ON YOU, the
  verb lines), keeping its on/off swap assertions (mechanics M5).
- `tests/unit/mind/mind.test.mjs`: `_do('dress: off boots')` posts `appearance.doing`, calls `U.action`, pends the end
  bracket; owner pause ends the act where it got to; the went-dark bracket on restart; asleep holds the verb.
- `tests/unit/mind/guards.test.mjs`: "I painted my nails last night" cut without a log entry, kept with one; "gonna get
  changed" kept only with a `dress:` in the turn or an act underway; "I'm wearing fishnets" cut when `worn` says jeans;
  all three pass untouched with Safety item 2 off (they're on the switch); the wardrobe refusal still holds with it off.
- `tests/unit/mind/assemble.test.mjs` / `him.test.mjs`: RIGHT NOW has the ON YOU block with its header; the doc, 04
  and 04_short contain no "roots" and no new "brown"; verbatim doc parts are unchanged (the doc pin still holds); the
  RT hands list equals ACTIONS (23).
- `tests/unit/life/test_server.py`: `/api/appearance` accepts a valid write, refuses unknown ids, wrong level order,
  timestamps moving backwards, a `dyedAt` past the clock, a stale `baseRev` (409), a stale tab (fence), and a held
  change while `here.minor`; `/api/self` can't write `appearance`; `appearance` is created at `born.at`, both when `born` is stamped and at first start-up on a phone where it already exists;
  `forget('all')` keeps `appearance` and clears `appearanceLog`; `forget('person')` keeps both; **papers export, then
  restore, keeps both** and validates them (mechanics M2).
- `tests/unit/body/rig.browser.mjs`: the canon state composites to today's body.jpg (max 1 level); a nail recolour
  changes only nail-mask pixels; a day-90 hair render changes only hair-mask pixels and matches the Python reference
  within 2 levels on sampled pixels; the stand-in line shows when a zone is drawn differently; the minor hold draws the
  canon outfit.
- `tests/e2e/`: an act run end to end in the real page: the chip appears, the avatar changes per step, a reload
  mid-act resumes from the saved state with no reset **and no hand step completed while the page was gone**; **two tabs
  open on the same act**: only one ticks, the other's write gets 409 and it follows the broadcast.

---------------------------------------------------------------------------------------------------------------------

## G. Open questions for the lead / user

1. **Socks on day 0?** Assumed black socks under the boots (A.2). The art can't show either way, and the doc says
   nothing about socks until this is answered.
2. **How fast the dye fades** (new). Revision 2's slow rates: the pink cast half gone in about two months, the crimson
   in about two and a half, the black barely moving for months (C.3; `PROTO/SHEET.jpg`). Slower still, or no fade at
   all, and only the roots?
3. **The fly on the avatar**: the display version draws it shut (AG) and his canon "open" shows as a labelled stand-in.
   His look keeps the open fly (the user, BO).
4. **A display-only owner floor** under the Safety switch ("keep him drawn dressed on screen", e.g. in public)? It would
   change only the picture, never his state, and the screen would say so. Not designed in; no one asked.
5. **Phase 2 art waits on the adult read.** The user kept the OG face and A-pose (BW). Until his art reads as an adult
   at full-body size, torso and legs stay at the canon garments on screen; he can still take them off in his state,
   labelled.
6. **Grown-out hair art** (C.4): worth making, or is "the picture shows your usual cut" enough until he trims?

(Revision 1's "day 0 = the first run of this build or his first Accept?" is settled: day 0 is `born.at`, his first
words on this phone, MIND B2.)
