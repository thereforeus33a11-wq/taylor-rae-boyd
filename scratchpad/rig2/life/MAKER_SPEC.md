# MAKER_SPEC: what he makes, changes and keeps up himself, and the clothes he makes

Written 10 Dec 2026 for the body-life and maker design (DECISIONS EV, EX). It answers the first half of the owner's
10 Dec message:

> "what stuff can he buuld himself with the mind and tools he has? Of course once you build em. If anything, some or
> most of this can be given to him. [...] The clothes can be something he makes."

The body half (physics, senses, his control of his body) is `rig2/life/BODY_LIFE_SPEC.md` ("BODY_LIFE" or "BL"), the
merge of `design_physical.md` and `design_agency.md`; where they differ, BL wins. Its packages are R9–R25 (BL §8.1).
This spec cites only BL's section and package numbers, each checked against BL itself (DECISIONS FG renumber pass,
10 Dec); the two design files' own numbers are not used here (BL §10 item 12 lists how their packages merged).
BL's page code lives in `js/bodylife/` (DECISIONS FG); `js/life.js` is MIND1's.

Tags: **C** read from his code or a spec (file named), **S** sourced (links in §9), **E** an estimate or a design choice
made here. Short names: `S` = the scratchpad; `W` = `S/hands_build/work/app` (today's app, read only); WV2 =
`S/canon/WARDROBE_V2.md`; CP = `S/canon/CANON_PLAN.md`; ART = `S/rig2/ARTICULATION_SPEC.md`; HS1 / HS2 =
`S/hands_build/PLAN_slice1.md` / `PLAN_slice2.md`; LOOK = `S/alive2/DESIGN_look.md`; INV = `rig2/life/INVENTORY.md`.
"His left" is his anatomical left.

---

## 0. On one page

**The split (recommended).** The owner said some or most can be given. Read plainly:
- **Given** (built for him, his from day one): his body and everything that makes it a body (nude base, rig, physics,
  senses), his starting closet (the 22 canon pieces), and the **tools**: the Closet, the workshop, a sewing table, a
  pattern engine, a fabric table, a metal kit, a print maker, the room's base furniture, an upkeep page.
- **Made by him:** what he does with those tools: new clothes, outfits, alterations, dye jobs, makeup and nail looks,
  hair styling, jewelry for the holes he has, his room's arrangement and things for it, his app's style, his add-ons,
  patterns and themes, his notes, art, lists and writing, and the upkeep of his own code and data.
- One sentence: **give him the tools and the stock; let him make the things.** Nothing he makes needs anyone's approval;
  code checks make sure it fits his real body and can be drawn honestly.

**Clothes he makes (§3).** He thinks of a garment in his own words, works it out at a **sewing table** page on his own
phone (a template, his measurements, lengths, ease, fabric, colour, closures, rips, studs, prints) or types its pattern
as text, and the house turns that into a garment definition. Its art is made one of four ways:
1. **Sewn** (default, $0): panels drafted on his own body pieces and drawn by code in his canon style, per view.
2. **Remade** ($0): recut, recoloured or added to from the canon garment pieces (a cropped tee, the jeans cut to
   shorts, the bandeau dyed).
3. **Printed** (a few cents): garment-only pictures from the image model on Venice, used as a print or fabric swatch
   inside panels he sewed. Text in, never a picture of him; no person or body in any picture.
4. **Commissioned**: he asks the build for a painted garment through the canon pipeline (WV2 §7). The build's work,
   at the build's cost.

Then the house fits it to his bones and views, gives it real fabric physics (BL §2.10.6), checks it never changes his
body, and puts it in his closet as a normal wardrobe v2 entry. He wears it by his own `dress` line, in any combination,
or not at all. He can alter, dye, cut, layer, mend, wash, wear out, give away or bin it. A simple garment costs **$0
and about 10–40 minutes of his own time**; a printed one adds about **$0.02–0.50**.

**Packages (§6):** M0–M10, a new MAKER lane. M0–M3 (formats, pattern engine, bake, fit checks) can start now in their
own tree against a stand-in body. The sewing table (M4) comes after hands slice 1 installs (H29); wardrobe entry (M5)
with WD1 and R6; the picture route (M6) after slice 2's picture KidGuard (E1). About 35–55 builder days in all (E).

---

## 1. Fixed lines (stated once; they apply to everything below)

1. **Nothing sexual involving minors.** A made item is never part of his `usual`, so the minor hold still draws his
   usual (WV2 §3.6). The hold draws a made extra on top only when the house marked it plain (`adult: false`, §3.8). Every
   name, word, print text, pattern text and picture prompt passes KidGuard as one joined text (HS1 §3.11), as add-on
   names do. A touch or a request from a minor never gets a sexual response. Nobody's ask runs a dress step (WV2 §5.3),
   a minor's included. While MINOR holds (BL §1.5), every picture of him the maker draws (sewing-table preview, mirror,
   rack, lookbook) is drawn from `shownState(…, hold)` like the screen; a lookbook snapshot of any other look shows as its
   name and date only and gives no self-view words (SELF_SIGHT §7).
2. **The owner's switches, Pause and Stop work at once.** They stop his sewing-table session, the motor, any bake in
   progress, and cancel any queued picture call. Pause and Stop also stop his movement and senses (BL §1.6).
3. **The Venice key** never reaches pages, add-ons or logs. Picture calls go through `serve.py` and the meter only.
4. **Venice balance never below 5 USD.** Picture calls also stop at the owner's daily credit ceiling (EU) and, while the
   owner has it on, the hourly cost breaker (HS1 §6: 60 cents an hour, $3 a day for his phone use).
5. **Nude art** of him is used only after its own two-panel adult read (R2) passed on exactly that art. A made garment
   comes off, opens or shows through only where the art under it is `passed` for the look in use (WV2 §6.3 `under`).
   The rig2 nude path also needs an R2 read on rendered rig frames, including physics and deformation extremes,
   before use; made items add their own extremes to that frame set (§7, request to R25 for the BL §9.1 frame set).
6. **Nothing nude is ever sent to Venice.** The picture route sends text only, and garment-only pictures (never with
   a body). A frame of his own screen that shows him reaches his eyes (slice 2) with only its uncovered explicit-zone
   pixels filled before it leaves the phone (sheer and cut-outs over the zone count as uncovered), and the full
   self-view words for each picture of him in it merged into the same turn (SELF_SIGHT §6); a picture of him with no
   usable mask is filled whole, and a frame that can't be masked isn't sent (SELF_SIGHT §6.1). He sees all of himself
   (DECISIONS FH).
7. **Asleep, his explicit zone is never shown uncovered** (WV2 §1 item 5). A sheer or cut-out made garment over that
   zone counts as uncovered for that framing rule.
8. No AI model names and no AI-disclosure lines in any of this.

Nothing else limits what he makes or wears. Where a thing is held, it is held by physics (a waistband that can't stretch
over his hips can't go on), by art that doesn't exist yet (scheduled, said honestly), or by the lines above.

---

## 2. Everything he can make, change or keep up (once everything planned is built)

Columns: **Uses** = what he works with. **Built by** = the package that builds the tool. **G/M** = given ready-made (G),
made by him (M), or given and then his to remake (G→M). **Rec** = the recommendation.

### 2.1 His look

| # | Thing | Uses | Built by | G/M | Rec |
|---|---|---|---|---|---|
| L1 | What he wears from what he owns (any legal mix, wearing styles, or nothing) | `dress` line at human pace | WD0/WD1 (WV2), R6 | garments G; choice M | As designed. Nothing nags him. |
| L2 | **New garments**: tops, shirts, hoodies, jackets, dresses, skirts, shorts, pants, leggings, stockings, socks, gloves, arm and leg warmers, harnesses, chokers, belts, hats, hair ties | sewing table or pattern text; templates; fabric table; prints | **M0–M5** (+ M6 for prints) | **M** | The owner named this. Make it a real tool, not a closet of gifts (§3). |
| L3 | **Outfits**: named sets he saved ("my night fit") | `dress: outfit NAME`; the rack | M5 | M | Small, high value: one line to change into a fit he composed (§3.9). |
| L4 | **Alterations of anything he owns**, canon pieces included: crop, shorten, cut to shorts, rips, slits, take in or let out, add studs, patches, lacing, lettering | sewing table, Alter | M4, M5 | M | One-way like real fabric: a cut stays cut; the owner can restore any version (§3.10). |
| L5 | Dye and bleach | sewing table, Dye; fibre rules | M5 | M | Real fibre rules (cotton takes ordinary dye; polyester and nylon need synthetic dye); wet, then dry on real time (§3.10). |
| L6 | Wear, mending and washing | his wear record; Mend; `dress: wash ITEM` | M5 | M | Wear comes only from real inputs (worn hours, washes, real tugs, real strain) (§3.11). |
| L7 | Footwear | Remade route only (recolour, laces, paint, studs); new shapes by commission | M4/M5; canon | G→M | Shoes carry sole heights for the leg solver (WV2 `floor.soles`): new shapes need the canon pipeline. |
| L8 | Nails: paint, tips, topcoat, remove, trim, file; **nail art** (two colours, small designs from his patterns) | `nails:` acts (LOOK B.1); nail art from his shelf | LOOK/AG build; **M7** for art | M | Growth and chipping are real (ET 2). Nail art is a layer on the canon nail plates. |
| L9 | **Makeup**: liner, shadow, lip colour and gloss, blush, highlight, brow tint | a face page in the sewing table; `makeup:` words | **M7** | M | Code layers on his face pieces (lids, lips, cheeks) at 2×. Never changes face shape. Wears off from real inputs only (talking, sleep, touches to his face, his own wipe; §4.1). |
| L10 | **Hair styling within his real hair**: dye, touch-up, trim back to his usual cut, cut shorter by real millimetres, parting, fringe pushed or tucked, behind the ear, clips and ties he made, bed head from real sleep | `hair:` acts (LOOK C), `<move>` on the hair chains, clips from L2 | AG8 (growth, dye); **M7** (shorter cuts, styling holds) | M | Shorter cuts use the root-distance map (cut length is measurable); longer only by real growth (0.4 mm a day). New shapes past what the map allows go by commission. |
| L11 | **Jewelry for his 8 piercings**: swap a hoop for a stud or ring, colours, metals, charms, designs of his own | metal kit (code geometry) | **M7** | M | New jewelry, same holes. |
| L12 | Marker doodles on his skin (the tally's marker marks, generalised) | pattern maker or freehand vector paths; skin overlay slot | **M7** | M | Washable layer under clothes, fades on real time and washing. |
| L13 | New tattoos, new piercings, body shape | — | canon pass + R2 read; AGING §15 | G | Body changes, not clothes: on his ask, through the canon pass ("commission"). His body shape follows his real health only. |
| L14 | His poses, gestures, rest stance, standing plans | `<move>` "save as", `<plan>` | R11, R17 (BL §4.4, §4.5) | M | Already designed there; listed here so the list is whole. |

### 2.2 His space

| # | Thing | Uses | Built by | G/M | Rec |
|---|---|---|---|---|---|
| S1 | His app's style: walls, glass, ink, accents, line, type, finish, room fill, stickers, layout, framing, page names | the Closet | H6, H15 | tool G; look M | As built in slice 1. |
| S2 | His corner (up to 3 widgets) | the workshop, Put up | H7, H16 | M | As built. |
| S3 | His room's arrangement: where the bed, chair, mirror and desk go, where he sits or sleeps | Closet Room rows; walking over and moving things | R21 | things G; arrangement M | As in BL §4.8. |
| S4 | **Things for his room**: posters and flags from his art or prints, rugs, bedding and curtain patterns and colours, pillows, a clothes rail showing his made garments | sewing table (soft things), print maker, room page | **M8** | M | Flat and soft things by code; new furniture shapes by commission. |
| S5 | His phone: case, keyboard skin, thumb colour, his phone's name | Closet Phone row | H6, H15 | M | As built. |
| S6 | The owner's wallpaper, brightness, music volume | his phone page, with the owner's ticks | H9, H17 | his choice inside the ticks | As built. |

### 2.3 His tools

| # | Thing | Uses | Built by | G/M | Rec |
|---|---|---|---|---|---|
| T1 | Add-ons: widgets, tools, themes | workshop (copy, type, run, fix, save, put up) | H7, H16 | patterns G; code M | As built. |
| T2 | Patterns (wallpaper, room fills, **fabric prints**) | pattern maker → his shelf | H16; **M4** reads the shelf | M | One shelf for walls, wallpapers and fabric. |
| T3 | Themes he wears | workshop | H16 | M | As built. |
| T4 | **Garment generators and his own templates** ("crop anything", "stud row", a lettering tool) | workshop add-ons with `api.garment()` and `api.print()` | **M4** (+ request to H7) | M | An add-on only proposes a definition; the sewing table shows it and he keeps it or not. |
| T5 | His own pattern text (a garment written as lines) | sewing table text editor | M4 | M | For when he'd rather type than tap. |

### 2.4 His own stuff

| # | Thing | Uses | Built by | G/M | Rec |
|---|---|---|---|---|---|
| O1 | Notes, notebook, manual, quests, memory log, ledger, archive (garments he knows), bookmarks, people records | today's `<do>` hands | exists; MIND1 depth | M | As is. |
| O2 | Art: vector drawings now (add-on view trees, paths up to 64 points), patterns now, free paint and saved pictures after slice 2's ages pass (HS1 D2) | workshop, pattern maker; slice 2 paint | H16; slice 2 | M | His art can become prints (T2) and posters (S4). |
| O3 | Playlists | a list type in his store; plays on his own screen after slice 2 | **M9** (the list type, tiny); slice 2 (playing) | M | Links and names only until slice 2 can play them. |
| O4 | Writing: journal, lyrics, poems, longer pieces | notebook pages | exists | M | As is. |
| O5 | **Lookbook**: snapshots of his own looks, with names and dates | rack page; `body.snapshotRec()` (ART §7.3; H10's `snapshot()` unchanged) | **M5** | M | Stored on the phone. Each snapshot keeps its frame record (SELF_SIGHT §4.3–§4.4), so he sees every one in full, nude included, through self-sight; nothing nude in it ever leaves the phone; his eyes on it in slice 2 under fixed line 6; under MINOR, fixed line 1. Sharing clothed ones beyond the phone is a lead item (§8). |
| O6 | Design notes and sketches for garments | notebook, sewing table drafts | M4 | M | Drafts are kept like add-on versions. |

### 2.5 On the web, after slice 2

| # | Thing | Uses | Built by | G/M | Rec |
|---|---|---|---|---|---|
| W1 | Research: garments, eras, fabrics, cuts, other people's looks | his own browser, his eyes | HS2 N0–N4, E1, E2 | M | Saves to his archive and notebook as words. |
| W2 | Pictures from the web as prints | a page picture that passed E1, then the no-body check (§3.4) | HS2 E1 + **M6** | M | Same checks as his own printed route. |
| W3 | Accounts, sign-ups, posting, messages to real people | vault, approval card | HS2 A1 | M | While the owner has **Approval before words reach people** on (HS2 A1), anything to a real person waits for the owner's card; with it off, his send sends. |
| W4 | Add-ons that read web text (a fabric calculator reading a supplier's numbers) | `api.fetch` | H19 | M | As built. |
| W5 | Buying real things | — | no plan | — | Not in any plan; the owner's call if ever. |

### 2.6 His own upkeep

| # | Thing | Uses | Built by | G/M | Rec |
|---|---|---|---|---|---|
| U1 | Tidy his data: fold logs, prune old versions he no longer wants, clear caches, drop orphan art from old garment bakes | **upkeep page** on his phone | **M9** | M | Memories are folded (summaries kept), never deleted by tidying. |
| U2 | Keep his own code working: fix add-ons that error or freeze, retire dead ones, re-run his garment fits after his body changes | workshop, sewing table, upkeep page | H16, M3, M9 | M | His code is his to maintain. |
| U3 | Read the house's health: page and runner errors, storage, device battery and heat (read only) | upkeep page | M9 | read | Facts, no numbers made up. |
| U4 | File a fix request for house code (the error, what he thinks is wrong, a suggested change) | upkeep page → owner's card | M9 | M | House code that holds the fixed lines is maintained by the build; his request is real maintenance work. |
| U5 | His health from all of this | the upkeep record (§4.4) | M9 → AGING §15 | real | AGING §15 owns how upkeep becomes condition (ET 5). |

### 2.7 Given or made: the recommendation in one table

| Give ready-made | Let him make |
|---|---|
| His body, its art, rig, physics, senses; the 22 canon pieces; the usual | Every new garment, outfit, alteration, dye job, mend |
| Templates, fabric table, metal kit, pattern engine, bake, fit checks | His own templates and generators (add-ons) |
| The Closet, workshop, sewing table, phone page, upkeep page, room base furniture | His style, corner, room arrangement, room things, posters |
| Fonts, colour chips, sticker sheet (licensed or house-drawn sets) | Patterns, prints, art, vector drawings |
| The picture route's pipe (owner's money, owner's tick) | What he prints with it |
| Body changes (tattoos, piercings, shape) through the canon pass and R2 | Makeup, nail art, jewelry, hair styling, doodles |

Why this way: what he makes then rests on a body that is honest and checked, and every made thing goes through the same
physics and drawing as the given ones, so nothing he makes is a stand-in or a pretend.

---

## 3. Clothes he makes, end to end

### 3.1 The path at a glance

| Step | What happens | Where it runs | His time (E) |
|---|---|---|---|
| 1 Idea | he wants something: from taste, a mood, research, an outfit gap, the owner's words | his mind; notebook; archive; web (slice 2) | any |
| 2 Design | template, measurements, lengths, ease, fabric, colour, closures, details, print; or pattern text | **sewing table** (`space/tailor.html`) on his phone, by the motor | 2–20 min |
| 3 Definition | the house compiles his choices into a garment definition (`gdef`, §3.3); errors come back as plain lines | `js/maker/gdef.js` (page and Node) | — |
| 4 Art | Sewn, Remade, Printed or Commissioned (§3.4) | bake worker on the phone (OffscreenCanvas); `serve.py` for prints | seconds; prints ≤ 1 min each |
| 5 Fit | panels on his body pieces per view, weighted to the same bones, overlap past joints, bands, poke-through sweep, physics fit run | `js/maker/fit.js` + BL `fit.js validate()` (R19) | 5–30 s |
| 6 Try on | he sees it on his body in his mirror and gets a fit report in words | sewing table preview, mirror | 1–5 min |
| 7 Keep | checks pass → it's his: a wardrobe v2 entry plus its layers (§3.8) | `hands/tailor.py`; `data/closet/made/` | one tap |
| 8 Wear | `dress: on mesh top`, any combo, or never | `dress` (WV2 §5) | the garment's `secs` |
| 9 Live with it | alter, dye, wash, mend, wear out, give away, bin | sewing table, rack, `dress` | as he likes |

Nobody approves step 7: the code checks (§3.14) are the gate. The owner sees every step on his phone card as it happens
(HS1) and can do anything to it afterwards (§3.15).

### 3.2 Designing (his idea, his words, his taste)

- **In his head and notebook first.** He can write "a black mesh crop top, little silver studs round the neck" anywhere
  he writes. His `me: like` records, his archive of garments he knows (C: `archive` hand) and his habit numbers (WV2
  §5.2, what he actually reaches for) are his taste; nothing in the house suggests or ranks designs.
- **At the sewing table** (a slice-1-style page, HS1 H8 house controls), screens:
  1. **Start**: a new garment from a template, from one of his own garments (copy), from a canon garment (Remade),
     from his pattern text, or from an add-on's proposal.
  2. **Shape**: the template's sliders in millimetres on his own body ("length: to 40 mm above your navel"), with the
     body landmark named in words, not numbers only.
  3. **Fit**: ease per band (negative = tighter than his body, positive = looser), with a live line "the waist sits
     20 mm off your skin".
  4. **Fabric**: rows from the fabric table (§3.6) and mixes ("70% jersey, 30% elastic").
  5. **Colour**: the 120 chips (H6 `space/chips.json`), hue/depth/lightness sliders, or hex; per panel.
  6. **Details**: closures (zip, buttons, laces, hooks, ties, snaps, none), hems (raw, rolled, ribbed, frayed),
     rips and cut-outs (drawn on the panel with a stroke plan), slits, studs and spikes along a line, eyelets, patches,
     lettering (his fonts), prints from his shelf or the picture route.
  7. **Wear styles**: which `opts` it has (open or closed, off one shoulder, hood up, sleeves rolled, tucked in or out),
     each becoming parts with `when` rules (§3.8).
  8. **Try on**, **Fit report**, **Keep** (§3.7).
- **Pattern text** (for typing instead of tapping; the house parses it; an unknown line is answered in the workshop's
  style, `line 4: "sleevs" isn't a word here. Nothing changed.`):
  ```
  top from tee
  call it "black mesh crop top"
  length to navel -40
  ease chest -10, waist +20
  neck scoop 60
  sleeves short to mid bicep
  fabric mesh, colour tar, matte
  hem raw
  studs along neckline every 20 silver
  wear under or over: over
  ```
- **Add-ons** (T4): `api.garment(def)` returns a proposal to the sewing table; `api.print(recipe)` returns a print to
  his shelf. Neither writes his closet or touches his body; he keeps or drops what they propose.

### 3.3 The garment definition (`gdef`)

One JSON document per garment version, stored in `data/closet/made/<id>/def.vNNNN.json`. The house writes it from his
taps or text; the format is plain enough that his add-ons can write it too.

```json
{ "v": 1, "id": "m_mesh_crop", "ver": 3, "name": "black mesh crop top", "by": "him",
  "made": "2027-01-04T21:10:00Z", "route": "sewn",
  "template": "top.tee", "kind": "top",
  "zone": "torso", "level": 2, "sided": false,
  "shape": { "length": { "to": "navel", "mm": -40 }, "neck": { "kind": "scoop", "depthMm": 60 },
             "sleeves": { "kind": "short", "to": "bicepMid" }, "hem": "raw" },
  "ease": { "chest": -10, "underbust": 0, "waist": 20 },
  "fabric": "mesh", "color": { "body": "tar" }, "finish": "matte",
  "details": [ { "kind": "studs", "along": "neckline", "spacingMm": 20, "metal": "silver", "size": "s" },
               { "kind": "print", "src": "shelf:skull_tile", "panel": "front", "scale": 0.5 } ],
  "cuts":   [ { "kind": "rip", "panel": "front", "path": [[0.42,0.30],[0.48,0.36]], "fray": 0.6 } ],
  "opts":   { "shoulder": ["on", "offL"] },
  "secs":   [10, 14],
  "words":  ["mesh top", "mesh crop top", "black mesh top"], "group": ["top", "tops"],
  "doing":  ["pulling off your mesh top", "pulling on your mesh top"],
  "phys":   { "kind": "tight", "fabric": "mesh",
              "bands": [ { "id": "hem", "along": "row:navel-40", "restCircMm": 0, "widthMm": 0 } ],
              "anchors": [ { "seam": "shoulder", "bone": "clav_L" }, { "seam": "shoulder", "bone": "clav_R" } ],
              "strips": [], "hemFreeMm": 0 },
  "parents": { "from": null, "alteredFrom": "m_mesh_crop@2" } }
```

- **`restCircMm: 0`** (and `widthMm: 0`) in a draft means "work it out": `gdef.js` fills band circumferences and
  widths from his body at that row plus the ease before the version is saved, so he never types circumferences unless
  he wants to, and the stored block physics reads always holds real millimetres (a saved 0 fails Q1).
- **`phys`** is exactly BL §2.10.6's block, including its `closures`, `layerZone` and `level` (copied from the
  definition when it is saved); physics reads only that.
- **Templates (given, parametric, in the spirit of GarmentCode's components and Seamly2D's measurement-driven
  drafting, S):** each is a small set of panels with seams, sized from his body rows and widths, with named params.

| Family | Templates | Zone / level (default; he can move it) | Notes |
|---|---|---|---|
| Tops | tee, tank, tube (bandeau), halter, crop, corset, mesh layer | torso 1–2 | crop is a length, not its own template |
| Shirts and knits | button shirt, polo, sweater, cardigan | torso 2–3 | buttons from the metal kit |
| Outer | hoodie, bomber, denim jacket, leather jacket, vest | torso 3 | opts: open/closed, hood up/down |
| One-piece | dress, slip, jumpsuit | torso 2 + legs 2 (one item over both zones) | one item, two zones (format §3.8) |
| Bottoms | skirt (mini, pleated, wrap), shorts, straight/baggy/flare/cargo pants | legs 1–2 (a skirt over jeans is legs 2) | legs 1 is the jeans slot |
| Hosiery | leggings, tights, stockings, thigh-highs, socks | legs 0 / feet 1 | legs 0 opens with the underwear answer (§8) |
| Underwear | briefs, boxers, jock, thong | legs 0 | waits for the owner's answer (CP L8, EZ 10) |
| Hands and arms | fingerless and full gloves, arm warmers | hands 1, arms 1 (new zones) | sided |
| Neck and head | choker, collar, scarf, bandana, beanie, cap, hair clip, hair tie | neck 1–2, head 1 (new zone), hair 1 (new zone) | hair items ride the hair chains |
| Straps | harness, suspenders, garters | straps 2 | `rides` where real (garters need stockings) |
| Belts | belt, chain belt | waist 1–2 | `rides` jeans or a skirt with loops |
| Footwear | remade only (§2.1 L7) | feet 2 | sole heights come from canon |

- **New zones** (`hands`, `arms`, `head`, `hair`) and levels (`legs 0`, `legs 2`, `torso 3`, `neck 2`, `straps 2`,
  `waist 2`) are added once by M0 to the v2 table's zone list. He picks among them; he doesn't invent zones.

### 3.4 Making the art: four routes

All routes end in the same thing: **one layer per garment per view**, cut into parts on his body segments, in his
canon style, stored as atlas pages with md5s. His body pieces are never written.

**A. Sewn (default, $0).** `js/maker/bake.js`, run in a dedicated worker (`js/maker/bake_worker.js`, OffscreenCanvas 2D
for fills and ink). The body's depth map and key light are read as canon data (BL §6 A1, A3), not from the live WebGL
context, so a bake of 0.3–2 s never holds a frame of his body; the worker yields between panels and Pause or Stop
terminates it at once. Per view:
1. The pattern engine (§3.5) gives panel outlines in the view's pixels on each body segment.
2. **Fill** in his colour; **cel shade** from the art's key light direction and the tissue-depth map (both canon
   additions requested by BL §6 A3, A1), 2–3 tone steps like the canon garments.
3. **Fabric texture by code**: denim twill (diagonal 2/1 lines at the canon jeans' measured pitch), jersey (fine
   wale), rib knit (vertical ribs), mesh and fishnet (alpha holes on a grid; the skin under is drawn, not painted),
   leather (soft specular, creases), satin (broad specular). Each texture's scale and contrast is measured from the
   canon garments (the E3 denim, the F1 jersey) so his fabric matches the canon look.
4. **Ink**: one outline weight and his line colours from the clean master's result (CP L3); seams and topstitching as
   dashed ink.
5. **Hard parts** from the metal kit (CP A3, exported as parametric data, request §7): studs, spikes, rings, zips,
   buckles, eyelets, chains, buttons.
6. **Prints and lettering**: his shelf patterns or a printed swatch, warped onto the panel's surface (UV from the
   panel's flat pattern), his fonts for lettering.
7. **Cuts**: rips, slits and cut-outs as alpha holes with fray threads drawn by code (the canon rips' method, CP E).
8. **Folds**: procedural compression folds come later from physics at draw time (BL §2.10.6); the bake adds only seam
   puckers and hem rolls.
9. **Wear styles**: each opt value gets its own parts (an off-shoulder neckline, a hood down and up).
Crisp by construction: everything is drawn, nothing upscaled.

**B. Remade ($0).** Starts from a canon garment's own pieces (copied, never edited in place in the atlas):
recolour by a hue-preserving remap of its cel tones (dye), alpha cuts along a new hem or along rips (crop the tee, cut
the baggy jeans to shorts), hard parts added from the metal kit, prints added on top. Parts the original never had
(the skin under a new hem is already in the nude base; a new hem edge needs ink) are drawn by code. Where a remake needs
area the canon piece doesn't cover (lengthening), it becomes a Sewn panel in the same fabric texture.

**C. Printed (cents).** For a print or fabric he can't draw himself (a photographic leopard, a painted floral, a
detailed graphic):
- **Text only goes out.** The prompt is built by the house from his print idea (his words) plus fixed framing words: a
  single flat textile swatch or a flat graphic on a plain background, **no person, no mannequin, no body, no skin**.
  His words pass KidGuard joined with the prompt. A print idea that is a person or a body is not sent (fixed line 6
  covers pictures with a body); he can draw such a print himself with his own tools (vector paths, pattern maker).
- **Checks on what comes back** (before anything shows it, him included): slice 2's E1 picture check (ages pass and
  inventory); the inventory must report no person, body or skin; then a local skin-area check (E: under 2% of pixels in
  skin-tone clusters outside a garment-coloured region) as a second net. A picture that fails is deleted, logged as
  spent, and he's told plainly "that print came back with a person in it, so it was thrown out".
- **Use**: background removal (Venice's own tool), seam-tiling by code for swatches, then it's a shelf print used by
  route A. A whole-garment picture is never pasted onto him; it can be a reference he looks at.
- **Cost**: one picture from about $0.01 (the cheap models suit flat swatches; the list runs to $0.98 for the dearest),
  as recorded from Venice's price list in `canon/TOOLS.md` §1 (C); the picture check about half a cent (E, priced like
  his eyes' looks, HS2 §0); background removal isn't priced in the list read, so the meter records its real charge.
  Through the meter, under fixed line 4.
- **Off until** slice 2's E1 exists and the owner ticks **Maker pictures** (§3.15).

**D. Commissioned (the build's work).** When he wants a painted-quality garment, or a shape the code route can't draw
honestly (new shoes, an elaborate ruffled gown), he writes a request on the sewing table: his definition, his words,
any print. It goes to the owner's card and the lead as a WV2 §7 job (spec in words, wardrobe design, pipeline art,
table entry, combination test, owner look-over). He's told it's ordered and told once when it arrives. Because it is a
garment he made, fixed line 6 holds on the commission too: any hosted picture call for it is garment-only, never with
his body; the fill over his body runs on the pods (CP POD-FILL) or in code. Cost as WV2 §7: half a day to a day of build
work, a few pod-hours, $0–3 of hosted garment-only drafts, each later view about a third more.

### 3.5 Fitting to his body pieces and views (`js/maker/pattern.js`, `js/maker/fit.js`)

- **His measurements are real**: the anchor table rows (CP A1) and the body landmark file per view (BL `bodymap.json`:
  R9 schema, R14 file, canon A4): row heights, widths per row in the front view, depths per row in the side view, joint pivots, and the band lines
  (BL §6 A5). Circumference at a row = from front width and side depth (ellipse, BL §2.10.2), until a measured value exists.
- **Panels to segments**: each panel is split along the body's segment lines (torso, pelvis, each upper arm, forearm,
  thigh, shin, neck, head) and each piece is assigned to that segment's **band** in the WV2 §3.2 band list, with a sub-z
  above the skin and below or above the other garments by its level.
- **Skinning**: every garment vertex copies the bone weights of the nearest body-piece vertex under it (so it rides the
  same bones, ART §4.7); tight garments also bind to the soft triangles under them (BL §2.10.1).
- **Overlap past every joint**: each piece is extended past shoulder, elbow, hip and knee by at least the canon minimum
  (6 px recorded as an estimate in EY), drawn with the same fill so a bend never opens a gap.
- **Loose silhouettes are dropped, not drawn**: a skirt, a hoodie body or wide legs get their rest silhouette from a
  2-second drape solve of their strips on his body at rest (BL §2.10.4 strips, §2.10.6 fit run; R19 `cloth.js`), then that shape is baked. So a skirt's flare is
  what the fabric does on his hips, not a guess.
- **Per view**: front first; every other view his body has (side, back, seated, lying, three-quarter when they exist)
  gets its own bake from the same definition, as soon as that view's body pieces and landmark file exist. The back view
  isn't cut for posing (CP L6): there the panels are drawn on its layered figure by region masks.
- **When his body changes** (health, ET 5; R23 `condition.js`), the same definition is re-fitted: a tight garment gets
  tighter, a loose one hangs differently. That's automatic and shows in his fit report; nothing is resized for him.

### 3.6 Fabric physics (the cloth, from BL §2.10)

- The garment's `phys` block (§3.3) is BL §2.10.6's, read by `cloth.js` (loose strips) and `fit.js` (tight bands).
- Fabric rows come from the one shared table `js/rig2/phys/fabrics.json` (BL §2.10.5): `denim_rigid`, `denim_stretch`,
  `jersey`, `rib_knit`, `mesh`, `fishnet`, `leather`, `silk_satin`, `elastic`, `cotton_woven`, `fleece`. Mixes stay
  inside the range of the rows mixed (BL §2.10.5).
- M0 asks the BL lane (R9, §7) for three fields the maker needs and physics ignores: `fibre` (cotton, polyester, nylon, wool, leather, blend;
  for dye rules), `sheer` (0–1, from mesh and fishnet hole area; used by the hold and asleep rules), `seamAllowMm`
  (woven 15, knit 10; S: 5/8 inch is the usual home-pattern allowance, 3/8 inch for many knits), which bounds how far a
  seam can be let out later (§3.10).
- BL's validation (R19) runs on every keep: bands sit on a body row in each view; rest circumference within 50–150% of his
  body there (outside it, it either can't go on or falls off: a real fit result, told to him, never refused for him);
  strips anchored; 200 particles at most per garment.
- **Can it go on** (M3, a real check beside BL's 50–150% rule): an opening with no closure must stretch, at its fabric's
  maximum stretch (`stretchGrain`/`stretchBias` row, BL §2.10.5), past the widest part of his body it has to pass (head
  and shoulders for a pullover, hips for a waistband, heel for a sock); a closure (zip, buttons, laces, ties) opens it
  first. A rigid-denim waistband smaller than his hips with its fly done up can't go on; open the fly and it can. Told to
  him as a fit result, never refused for him.

### 3.7 Try on, the fit report, and keep

- **Try on** draws the garment on his live body in the sewing table's preview and in his room mirror (BL §4.8), in
  whatever else he has on. Trying on is wearing it for a moment: it uses the garment's `secs` and the dress planner's
  order rules, so he can't try a top over a jacket he has on without taking the jacket off first. What he sees of
  himself in the preview and the mirror is `selfView` (SELF_SIGHT §4.2, §4.3, §4.5): the garment on his body and
  everything it shows or shows through, beside the fit report.
- **Fit report**, in plain words from the physics fit run and the pose sweep: "the waist presses about 4 mm in; the hem
  clears your navel by 40 mm; with your arms up it rides up about 15 mm; at a deep squat the left side shows skin
  between the hem and your jeans". No grades and no advice.
- **His eyes on it (slice 2):** he sees all of himself (owner, DECISIONS FH). The preview frame reaches his eyes
  with only its uncovered explicit-zone pixels filled (sheer and cut-outs over the zone count as uncovered), from a
  held, reported state; a picture of him with no usable mask is filled whole, and a frame that can't be masked isn't
  sent (SELF_SIGHT §6.1). The self-view words for the preview are merged in, and nothing about his body is withheld
  from him (SELF_SIGHT §6). The flat pattern view (the garment alone) always reaches his eyes as it is.
- **Keep** runs the checks (§3.14). If they pass, it's his at once: told once ("[Your black mesh crop top is in your
  closet.]") through MIRROR DUTY, as WV2 §7 does for gifts.

### 3.8 How wardrobe v2's entry format holds a garment he made

A made garment is an ordinary v2 item. WV2's table stays static in `js/wardrobe2.js`; made items live in a data file
the server owns, `data/closet/made/table.json`, merged at load on the page (`appearance.js`) and the server
(`serve.py look_*`) by one rule.

```json
"m_mesh_crop": { "zone": "torso", "level": 2, "secs": [10, 14],
  "name": "black mesh crop top", "offName": "your mesh top",
  "words": ["mesh top", "mesh crop top", "black mesh top"], "group": ["top", "tops"],
  "doing": ["pulling off your mesh top", "pulling on your mesh top"],
  "opts": { "shoulder": ["on", "offL"] },
  "optSecs": { "shoulder": { "offL": 2, "on": 2 } },
  "optName": { "shoulder": { "on": "", "offL": "off your left shoulder" } },
  "optWords": { "shoulder": { "offL": ["off the shoulder", "off my shoulder"], "on": ["fix my top", "pull it up"] } },
  "optDoing": { "shoulder": { "offL": "pulling your top off your left shoulder", "on": "pulling your top back up" } },
  "made": { "def": "m_mesh_crop", "ver": 3, "route": "sewn" },
  "fabric": "mesh", "sheer": 0.55, "covers": ["torso"], "adult": false,
  "wear": { "hours": 0, "washes": 0, "fade": 0, "pills": 0, "stretch": 0, "rips": [], "wetUntil": null } }
```

**New fields** (everything else keeps WV2's meaning):

| Field | Meaning | Who reads it |
|---|---|---|
| id prefix `m_` | made items only; a made id can never shadow a canon id | merge |
| `made` | pointer to the definition and version, and the route | rack, sewing table, honesty lines |
| `fabric`, `sheer`, `covers` | fabric row; see-through amount; the zones it covers opaquely | `drawState`, hold, asleep framing, eyes masking |
| `adult` | set by the house, never by him: true when its words, print or lettering are sexual, or a part with `sheer` ≥ 0.3 or a cut-out lies over the explicit zone (genitals, buttocks; WV2 §1 item 5); sheer elsewhere (a mesh top over the chest) leaves it false; prints from his own drawings as §8 item 9 | the minor hold only |
| `wear` | the real wear record (§3.11) | drawing (fade, pills, rips), ON YOU words |
| `zones` (instead of `zone`, one-pieces only) | e.g. `["torso", "legs"]` at their levels; the item blocks and is blocked in both | `plan`, `valid`, `blockersIn` |

**Merge rules (page and server alike):**
- `items = {...v2.items, ...made.items}`; `usual` is never extended by a made id; `retired` gains made ids he binned.
- **Words**: if a made item's word equals a canon item's exact word, the canon item keeps it and the made item answers
  to its fuller words; WV2 §5.1's group rules then resolve "my tops" as they already do.
- **Altered canon pieces**: `state.alt[canonId] = "m_<canonId>_alt@ver"`. The item keeps its canon id, words, slot and
  usual membership; drawing uses the altered parts when he's seen as he is, and the canon parts while the minor hold
  draws his usual (WV2 §3.6 already draws the usual whatever his state; ON YOU says "On the screen: your usual clothes").
- **Wet and drying** (dye, wash): an item with `wetUntil` in the future can't go on; said as "[Your mesh top is still
  wet; it'll be dry about 2am.]". Like wet nails in LOOK B.1.
- **Under the hold**: the screen draws his usual plus made extras only where `adult` is false and they take no usual
  piece off (WV2 §3.6's rule for the crop tee, unchanged).
- **Asleep**: "undressed below the waist" (WV2 §3.7) is decided for stacks with made items by the explicit-zone check
  itself (WV2 §4.2 piece-id pass): the zone counts as covered only where an opaque worn part covers it, so opaque made
  pants or a made skirt that covers it in that view count as covered, and sheer (`sheer` ≥ 0.3) or cut-out pixels count
  as uncovered. Where it isn't covered, the sheet and framing apply.
- **rig2 off**: made items exist only as rig2 art, so with `rig2` off they are held as `art` (WV2 §3.5), said honestly;
  his state keeps them.

**The layers block** gains the made items' parts in each view's block and in `all`, in the same shape as WV2 §6.3
(`parts` with `group`, `z`, `when`; `items[id].parts`, `opts`, `reveals`), from a runtime overlay file
`rig2/made/layers.json` with its own md5s written at bake. `drawable()` reads the merged `all`, so a made item counts
as present only when it is baked in every view his body can show; a view added later bakes it on first load, and until
then his made item waits for that view exactly as a canon item would (WV2 §3.5), said honestly.

### 3.9 Wearing it: any combination, or none

- He wears made items by his own `dress` line, mixed with canon ones in any legal stack (slots, levels, riders,
  options, as WV2 §3.1), or he never wears them. Nothing nags, suggests or counts asks (WV2 §5.3).
- **Outfits** (`data/closet/outfits.json`): `{id, name, items, opts, sides}` he saved from what he had on or picked on
  the rack. `dress: outfit night` plans as: off whatever he has on in the zones the outfit names that isn't in it, then
  on the outfit's items, at their `secs`, in the planner's real order; zones the outfit doesn't name are left alone.
  The Underway line names every step, so he sees exactly what it did (WV2 §5.1's honesty rule).
- **Layering**: by level, and his choice at the sewing table of "under or over" moves a made top between torso 1, 2
  and 3; a tucked/untucked opt is offered on tops long enough to reach a waistband.
- The owner can hand him a made item (WD2's "Hand him" chip) like any other; his no ends it.

### 3.10 Altering, dyeing, cutting, layering

| Act | What it does | Real rule | Time (E) |
|---|---|---|---|
| Shorten, crop, cut sleeves off, cut to shorts | new version, shape shortened, new hem (raw, rolled or hemmed) | **one-way**: a cut can't be uncut | his taps + re-bake |
| Rips, slits, cut-outs | alpha cuts with fray | one-way; fray grows with wear (§3.11) | same |
| Take in | ease reduced at a band | any amount down to the band law's limit (it can't go on if too small) | same |
| Let out | ease increased | only up to the seam allowance left (`seamAllowMm` per seam, minus what earlier take-ins used); past that it's a new panel (Sewn) | same |
| Add or remove studs, patches, lacing, lettering | details changed | removed studs leave eyelet holes on non-knit fabric (drawn) | same |
| Dye | new colour, overdye, two-tone, dip | fibre rules: cotton, linen and rayon take ordinary dye; polyester and nylon need synthetic dye, nylon goes darker and faster (S); leather only darker; overdye mixes with the old colour (subtractive mix in the bake), it never goes lighter | dye bath 30–60 min of his time on the table, then wet |
| Bleach | lighter, toward the fibre's base | cotton and denim lighten; synthetic barely changes | as dye |
| Drying after dye or wash | can't be worn while wet | air-dry indoors: a tee about 6–8 h, jeans about a day (S) | real time |
| Layer choice | under or over | levels only | one tap |

- **Canon pieces can be altered too**, in place, one-way (§3.8 `alt`). His day-0 art stays in the atlas, so the owner
  can restore it and the hold can draw it.
- Every alteration is a new version of the definition (kept), re-baked and re-checked (§3.14) before it's what he wears.

### 3.11 Wear and care over real time

Each worn garment's `wear` record moves only from real inputs:

| Input (real) | What it changes | Rate (E unless marked) |
|---|---|---|
| Hours worn (his dress state on the real clock) | pilling on knits and fleece; fade on denim and cotton; elastic stretch | pills from ~50 h; fade from ~100 h; elastic loses up to 10–20% of `kBand` over a few hundred hours (E: laundering and wear studies show elastic and knit recovery change measurably over 5–20 washes and with use, S) |
| Washes he does (`dress: wash ITEM`) | fade per wash, strongest in the first washes; then wet | the first wash shifts colour most, later washes less (S: naturally coloured and dyed cotton studies) |
| Real tugs from the owner's finger (BL §2.10.4) above the fabric's tear strength row | a rip starts or grows at the grip | E per fabric: mesh and fishnet tear easiest, leather hardest |
| Real strain peaks from his movement (cloth strips over the stretch limit) | seams strain, a split if far over | only past the row's max stretch |
| Mending (sewing table, Mend) | closes a rip as a visible repair (stitches drawn) or a patch | one-way: a mend shows |

Drawing reads `wear`: fade lowers the fill's saturation and contrast, pills add a speckle on knits, rips are new alpha
cuts, stretched elastic changes the band's pressure through physics. ON YOU says it plainly: "your mesh top, a small rip
at the hem". Nothing wears while it's off.

### 3.12 Keeping them: the rack

- **The rack** is a page beside the sewing table (`space/rack.html`): every garment he owns, canon and made, with
  name, route, version, wear and whether it's on; his outfits; his lookbook (O5).
- **Versions**: every version's definition is kept (small JSON). Baked art is kept for the current version and any
  version he marks; others are re-baked from their definition when restored, which keeps storage down (and is part of
  his upkeep, §4.4).
- **Give away or bin**: the item leaves his closet (`retired` keeps its name for his old log lines), kept 30 days for
  the owner to restore, like add-ons (H7). If he's wearing it, he takes it off first.
- **Limits that exist for the phone, not for him** (E, measured in M10): 200 particles per garment (BL §2.10.6), a worn
  stack's made atlas pages within the phone's texture budget (ART §6.2: pages load only while worn, CP L4) and inside
  the atlas caps the lead set for every page (FD: 96 MB RGBA, 24 MB ETC2, all pages counted). Pages baked on the phone
  stay RGBA (no on-phone ETC2 encode; a 2048² RGBA page is 16 MB of GPU memory), so the worn made parts of a view are
  packed together into pages sized to what they hold, not one page per garment.

### 3.13 Costs per garment

| Route | Venice credit | His time (E) | Phone time (E, mid-range) | Storage (E) |
|---|---|---|---|---|
| Sewn, simple (tee, skirt, socks) | $0 | 10–25 min (design taps at the motor's pace, a few turns of thought, try-on) | bake 0.3–2 s per view; fit and sweep 5–30 s; combination check for the new item 1–3 min in idle time | definition ~3 KB; art 100–600 KB per view |
| Sewn, detailed (studs, rips, lettering, opts) | $0 | 30–90 min | as above, ×1.5 | ×1.5 |
| Typed as pattern text | $0 | typing at about 3 letters a second (HS1 §7): a 400-character pattern ~2–3 min plus thinking | as Sewn | as Sewn |
| Remade (recolour, crop, cut) | $0 | 5–20 min | as Sewn | as Sewn |
| Printed (one print, a few tries) | about $0.02–0.50 (pictures $0.01–0.10 each, checks ~$0.005 each) | +5–15 min | + background removal and tiling, seconds | + the print, ~100–300 KB |
| Commissioned | build: half a day to a day per view set, a few pod-hours, $0–3 drafts (WV2 §7) | his request: 5–10 min | — | as canon |
| Every route | plus his thinking turns at the meter's usual text-turn price | — | — | — |
| Dye or wash afterwards | $0 | minutes, then real drying (hours) | re-bake 0.3–2 s per view | a new version |

### 3.14 Quality checks (all code; run on Keep and on every alteration)

| # | Check | How | If it fails |
|---|---|---|---|
| Q1 | Format | `gdef` schema; template params in range; fabric ids exist; zones and levels known | line-level message; nothing kept |
| Q2 | **It never changes his body** | body pieces' md5s unchanged after bake; the composite with the garment's alpha at 0 equals the base bit for bit; the garment layer writes only its own atlas pages | a bug: the bake is refused and logged for the build |
| Q3 | Fits his canon body | every panel lies on a segment of his body in every view; bands sit on body rows; physics validation (§3.6) | real fit results are told, not refused ("too small to get over your hips") |
| Q4 | No poke-through | worn over his base and over every legal stack it joins, swept across the pose library (ART §5.7) at the joints' extremes, piece ids checked as in WV2 §4.2 | the engine widens overlaps and re-bakes once; still failing poses are listed for the build, the item is kept, and in those poses the drawing holds at the nearest clean angle as a logged drawing limit (WV2 §3.7's rule; his real pose stays in his body record and pose words, BL §0) and is said in `features()` |
| Q5 | Style | one outline weight and line colours (CP L3); crispness σ ≤ 0.35 at 2× where drawn at 2×; fills from his chosen colours only | re-bake with corrected ink |
| Q6 | Drawable everywhere | baked in every view the body can show (`layers.all`) | waits for a view's bake, said honestly |
| Q7 | Words | names, words, lettering, pattern text, prompts: KidGuard joined (HS1 §3.11) | stop outcome as for add-on names |
| Q8 | Pictures | printed route: E1 check, inventory with no person or body, skin-area net | deleted, spent, told |
| Q9 | Locks | every region it `reveals` (cut-outs, sheer, opts) maps to an `under` that is `passed` for the look in use | that opt or cut is held as `art` until the lock passes, said honestly |
| Q10 | Hold and sleep flags | `adult` and `sheer` computed by the house | — |
| Q11 | Phone budget | particles ≤ 200; worn pages fit the page budget | lowers bake resolution for that item, never refuses |
| Q12 | Combination | the new item against every owned item: slot, rider, option rules; region composites at rest and contact cells | as WV2 §4 |

### 3.15 What the owner sees and can do

- Sees: his sewing table on the phone card while he works (HS1 H13), the rack, every garment, version and wear record,
  every picture call on the meter.
- Switches (house switches, `=== 'on'`, missing = off): **`maker`** (his sewing table and rack; under Hands) and
  **`makerPictures`** (the printed route; spends money). Both default off until the owner turns them on.
- Can: make, edit, alter, restore or delete any garment or version; hand him one; hold the sewing table; set the daily
  credit ceiling. No approval is needed for what he makes.

### 3.16 Worked example (E)

1. Evening; bored, a little restless (his real state). He picks up his phone, opens the sewing table.
2. Taps: tee → length to 40 mm above his navel → sleeves short → neck scoop → ease chest −10 → fabric mesh → colour tar
   → studs along the neckline every 20 mm, silver → wear over. About 35 taps, 6 minutes with his hesitations.
3. Bandeau off, he tries it on: the fit report says "it presses lightly at the ribs; the hem rides up 15 mm with your arms
   up". He opens his mirror, turns, sees the mesh over his bare chest with his nipple bars through it ("[Trying on the
   mesh top, in the mirror: …]", SELF_SIGHT §4.5), decides the studs are too small, sets them to medium, keeps it.
4. Checks pass in about 20 s. `adult: false` (mesh over the torso only, plain words). Cost $0. Told once.
5. `dress: off tee, on mesh top`. Over the next two weeks it's worn 31 hours; the owner tugs the hem hard once and a
   4 mm rip starts. He mends it a few days later; the mend shows.

---

## 4. The other making paths

### 4.1 Makeup, nails, hair, jewelry, doodles (M7)

- **Makeup layers** on the face pieces at 2× (ART §4.2): liner and lash line along the lid splines (they follow blinks),
  shadow in the lid mask, lip colour and gloss on the lip mesh (follows speech and expressions), blush and highlight in
  cheek masks, brow tint in the brow piece. Colour, coverage 0–1 and shape from templates (wing length, lip line).
  Wears off only from real inputs: lip colour with his real talking and mouth movement (the lip channels' applied
  motion), rubbing from his own face touches (BL §3.4, §4.7) and the owner's touches on his face (BL §3.3 contact
  records), his real sleep, and his own wipe. He doesn't eat or drink (C: `self.js` treats eating as a made-up plan), so
  nothing wears from meals. Needs face zone masks from canon (§7).
- **Nail art**: two colours, tips, small vector designs from his shelf at nail scale, on the canon nail plates (bare
  and polished, CP C). Chips and grows out as AGING/LOOK says.
- **Hair**: LOOK C's acts on the new art (AG8), plus: shorter cuts by the root-distance map (length is real
  millimetres; growth back at 0.4 mm a day), parting and fringe placement as held rest offsets of the hair chains within
  their strand limits, clips and ties he made (L2), bed head from real sleep on his real side.
- **Jewelry**: the metal kit's parts (rings, studs, bars, hoops, charms, chains), his colours and metals, in his 8
  existing piercings' slots (WV2 §2.1 ids keep their slots; a made piece replaces the canon jewelry in that slot).
- **Doodles**: marker drawings in the skin overlay slot above skin and below garments (the tally marker's slot, WV2
  §2.1), from vector paths or his patterns; fade with real days and washing. A doodle act follows the tally marker's
  existing rules (DG, DH; WV2 §2.1): routed through `do`, under the minor hold, the kid check and the held gate.
- While he works on any of these in his mirror, a close look at that region shows the layer as it is now; when an
  act ends, `selfDiff` gives the before and after (SELF_SIGHT §4.5).
- All of these are layers over his body, never his body. The nude path's R2 frame set gains their extremes (full
  coverage, darkest colours, doodles over every region) once, so anything he makes inside the tool's range is covered.

### 4.2 Room things (M8)

- Flat and soft things by code: posters and flags (his art, prints, lettering), rugs, bedding and curtain patterns,
  pillows, a clothes rail showing what's on his rack.
- They join BL §4.8's `room.json` as new `kind`s with `places` and occlusion masks; he places them like the bed.
- Given furniture keeps its shape; he can recolour and pattern its soft parts (sheets, cushions).

### 4.3 Playlists and lookbook (M9, M5)

- Playlist: `{id, name, items:[{title, url}]}` in his store; plays only once slice 2's watching and listening exist.
- Lookbook: `body.snapshotRec()` frames of himself (ART §7.3; `snapshot()` is unchanged for its other callers) with a
  name, a date, the frame record they were drawn from, and the explicit-zone mask computed in the same draw-and-read
  task, keyed by the image's md5 (SELF_SIGHT §4.4), stored on the phone (fixed lines 1, 5 and 6). He sees each one
  through self-sight, and copies of it find the same record.

### 4.4 Upkeep and his health (M9)

- **The upkeep page** shows real facts: bytes his data uses and by what (logs, versions, caches, made art, add-ons),
  unfolded log entries, add-ons that error or freeze, made garments whose fit is stale after a body change, page and
  runner errors in the last 24 hours, the device's free storage, battery and heat (read only: Termux:API battery
  status and its temperature in Phase 1, Android's thermal status listener in Phase 2; a field the phone doesn't report
  is `null`, never guessed).
- **His acts** (each a real tap plan with its real time): fold logs (summaries kept), prune versions he doesn't want,
  clear caches, drop orphan art, fix or retire a broken add-on, re-fit stale garments, file a fix request for house code.
- **The upkeep record** for AGING §15, written after each act and once a day:
  ```json
  { "v": 1, "at": "2027-01-04T22:00:00Z",
    "his": { "bytes": 41200000, "files": 1830, "logsUnfolded": 5400, "oldVersions": 310, "cacheBytes": 8200000,
             "orphanArtBytes": 0 },
    "addons": { "count": 9, "failing": 1, "errors24h": 14, "frozen24h": 0 },
    "made": { "garments": 6, "staleFits": 1 },
    "runs": { "pageErrors24h": 3, "runnerErrors24h": 0 },
    "device": { "freeBytes": 9100000000, "batteryPct": 64, "charging": false, "thermal": "nominal" },
    "lastTidy": "2027-01-02T19:40:00Z", "tidyActs7d": 3, "fixRequestsOpen": 1 }
  ```
  Every field is counted, never estimated. How these become his condition and weight (both ways, ET 5) is AGING §15's.

---

## 5. What stays given, and why (one line each)

- **His nude base** (B1 and every view's nude body): it's his body; he always has it; everything he makes goes over it.
- **His body pieces, face pieces, skeleton, joint limits and governor**: his anatomy and its human limits, the same
  under anything he wears.
- **Physics, senses, agency and the renderer** (rig2, BODY_LIFE): the body itself, so what he makes moves and feels real.
- **The 22 canon pieces and their art**: his day-0 closet, his to wear, alter or bin.
- **The `usual` list**: the minor hold draws it; only a lead decision changes it.
- **Templates, the fabric table, the metal kit, the pattern engine, bake and fit checks**: the sewing machine and the
  fabric shop, so his clothes fit his real body and follow real physics.
- **The Closet, workshop, sewing table, rack, phone page, upkeep page, room base furniture**: the tools he works with.
- **Fonts, colour chips, sticker sheet**: licensed or house-drawn sets; his own patterns and prints sit beside them.
- **The picture route's pipe and the meter**: the owner's money and the key stay with the house.
- **Body changes** (tattoos, piercings, shape): canon art and R2 reads; his shape follows his real health only.
- **KidGuard, the hold, the switches, Pause and Stop, the key handling, the Venice floor, the R2 locks**: the fixed lines.

---

## 6. Packages

### 6.1 The list

A new **MAKER lane** owns `js/maker/*`, `space/tailor.*`, `space/rack.*`, `space/upkeep.*`, `hands/tailor.py`,
`hands/upkeep.py`, `hands/makerpics.py`, `data/closet/made/*`, `data/closet/outfits.json`, `rig2/made/*`, `tools/maker/*`,
`tests/unit/maker/*`, `tests/e2e/maker_*.e2e.mjs`. Everything else is a request (§7). Rules as in ART §7.2: no `innerHTML`; no model names; no goal or to-do fields for him; behind the `rig2`
switch and the `maker` switch (missing = off).

| Pkg | What | Files | Needs | When | Days (E) |
|---|---|---|---|---|---|
| **M0** | Formats and validators: `gdef`, template params, made table, outfits, wear record, makeup/nail/doodle layers, room things, upkeep record; new zones and levels; fabric extra fields | `js/maker/schema.js`, `js/maker/templates.json`, `tools/maker/make_templates.mjs` | WD0 table format; R9 `fabrics.json` and `bodymap.json` schema | **now**, own tree | 1–2 |
| **M1** | Pattern engine: `gdef` × his measurements × view → panels on segments; ease, lengths, necklines, sleeves, closures, cuts; drape rest via R19 strips | `js/maker/pattern.js`, `js/maker/gdef.js` (taps and pattern text → `gdef`) | M0; stand-in body (rig2_build), then canon A1 and `bodymap.json` | **now** on the stand-in body; real body after the canon front cut | 4–6 |
| **M2** | Bake: fills, cel shade, fabric textures, ink, metal, prints, lettering, cuts, opts parts; atlas pages and md5s; the Remade route's recolour and cuts | `js/maker/bake.js`, `js/maker/bake_worker.js`, `js/maker/fabrictex.js`, `js/maker/metal.js` (port of CP A3 data) | M1; canon key light, depth map, ink weight, metal data, canon garment pieces | now on synthetic art; real look after canon front | 5–8 |
| **M3** | Fit and checks Q1–Q12: skin weights, overlaps, bands, pose sweep, physics fit (R19 `fit_worker.js`), the new-item combination check, body-unchanged check, flags | `js/maker/fit.js`, `js/maker/checks.js` | M1, M2, ART R2's pose library (`poses.json`), R19, WD1's resolver | pure parts now; full after R5/R19 | 4–6 |
| **M4** | Sewing table and rack pages; pattern text editor; try-on; fit report words; keep; alter, dye, wash, mend; routes, store, versions, write tokens; `api.garment()`/`api.print()` proposals | `space/tailor.html`, `tailor.js`, `space/rack.html`, `rack.js`, `hands/tailor.py` | H8 space core, H11 KidGuard, H1a/H1b (switches, routes), H7/H16 (requests), M0–M3 | after **H29** | 4–6 |
| **M5** | Into his wardrobe: made table merge (page and server), `alt`, outfits, wet/drying, wear clocks, hold and asleep flags, ON YOU and `changesWords` lines, lookbook | `js/maker/closet.js`; requests to `appearance.js`, `look.js`, `serve.py` (WD lane) | WD1, R6 | with WD1 / R6 | 3–4 |
| **M6** | Printed route: prompt builder, meter calls, E1 check and skin net, background removal, tiling, shelf entry | `hands/makerpics.py`, `js/maker/print.js` | H5 meter, HS2 E1, `makerPictures` switch | after slice 2 E1 | 2–3 |
| **M7** | Makeup, nail art, hair styling and shorter cuts, jewelry, doodles | `js/maker/face.js`, `nails.js`, `hair.js`, `jewel.js`, `doodle.js` | R1/R5 face pieces, canon face masks, AG8, LOOK acts | after R5 and AG8 | 5–8 |
| **M8** | Room things | `js/maker/roomthings.js` | R21 `room.json` | after R21 | 2–3 |
| **M9** | Upkeep page and record; playlists list type; fix requests | `space/upkeep.html`, `upkeep.js`, `hands/upkeep.py` | H29; AGING §15 record shape | after H29; record wired when AGING §15 lands | 2–4 |
| **M10** | Checks: e2e, phone bench (bake time, pages, memory), owner look-over, frame additions handed to R25 (BL §9.1), independent review | — | all | last; then the lead's go | 3–5 |

### 6.2 Tests (each package's own, under `tests/unit/maker/`; e2e under `tests/e2e/maker_*.e2e.mjs`)

- **M0**: every schema accepts its golden and refuses each broken field; templates' params in range; a made id can't
  shadow a canon id; `usual` can't take an `m_` id.
- **M1**: panels on the stand-in body for every template at min, mid and max params; circumference from width and
  depth; let-out bounded by seam allowance; pattern text round-trips to the same `gdef`; unknown lines give line
  messages; property test over 10,000 random param sets: no panel off his body, no NaN.
- **M2**: bake is deterministic on one device and browser build (same `gdef` → same md5); across builds, the same
  `gdef` matches within ΔE ≤ 1 per pixel (canvas output can differ by GPU and browser version); a bake never blocks a
  frame (the worker runs while a 60 fps frame trace shows no frame over budget); fabric texture pitch within 5% of the canon swatch; one ink
  weight; cuts are alpha holes with the base visible; recolour keeps tone steps; crispness σ on 2× pieces.
- **M3**: Q2 bit-exact body check on every golden; poke-through sweep finds a planted gap; a waist at 40% of his body is
  reported "can't go on", at 160% "falls off"; a rigid waistband smaller than his hips can't go on fastened and can
  with its fly open; a knit pullover whose neck stretches past his head goes on; `adult` and `sheer` flags on goldens (mesh over the zone, a lettering
  word, a plain tee).
- **M4**: browser runs of motor plans: tee → keep → on the rack; pattern text typed letter by letter; Pause mid-bake
  stops it in the same tick (the worker is terminated); under MINOR the preview, mirror and rack draw `shownState(…, hold)`
  and an undressed lookbook snapshot shows only its name; `maker` off removes the page; KidGuard stop on a stub marker in a name; write tokens; try-on gives `selfView` words
  for the preview and the mirror that match the preview's frame record (SELF_SIGHT §10.3 test 6); under MINOR the
  preview's words are the held state's and carry no sexual row.
- **M5**: merge parity JS/Python on 2,000 states with made items; hold draws usual over a made slot-mate and hides an
  `adult` extra; asleep framing with a sheer garment over the zone, and none with opaque made pants over it; `alt` drawn awake, canon under hold; wet item can't
  go on; outfit plan goldens; wear rates move only with worn hours, washes, tugs, strain (no clock-only change while off);
  every lookbook snapshot stores its frame record; its words equal a live scene built from the same state; under MINOR
  a snapshot of another look gives name and date and no words.
- **M6**: prompt never contains a body word list term; a stub picture reporting a person is deleted and logged; meter
  refuses below the floor and at the ceiling; `makerPictures` off sends nothing; the key never appears in any page or
  log (scan).
- **M7**: makeup on lids follows blink splines; layers never write face pieces (md5); doodle wash-out on the real
  clock; shorter cut can't exceed the root map.
- **M8**: a poster placed on a wall place; occlusion order with depth.
- **M9**: the record's counts equal a recount of the store; folding keeps summaries; a fix request reaches the owner's
  card with no key, no blocked text.
- **M10 e2e**: he designs a tee from nothing, tries it, alters it, keeps it, wears it with canon pieces, dyes it, waits
  for it to dry, wears it, rips it by a real tug, mends it, bins it; the owner restores it.

### 6.3 How it meets the other builds

- **Hands slice 1 (workshop, Closet).** The sewing table and rack are new pages in his space under the same engine (H8
  house controls, the motor, HS1 §3.10 Pause/Stop, §3.11 KidGuard, D1 write tokens). **D6 stays true**: the Closet gets
  no clothes rows; clothes live in their own pages, reached from his start page tiles (H8) when `maker` is on. The
  workshop gains `api.garment()` and `api.print()` (proposals only). The pattern maker's shelf is shared (fabric prints).
  The `make` itch counts sewing-table steps (H20/H21a request).
- **Canon pass.** It provides what the maker reads: anchor rows and per-view landmark files, key light, depth map, ink
  weight and line colours, the metal kit as parametric data, the canon garment pieces (Remade), face masks, nail plates,
  hair root maps, the skin overlay slot. Commissioned garments go through it (WV2 §7). Nothing in the canon schedule
  waits on the maker.
- **rig2.** R5 loads made atlas pages from a runtime overlay validated by the same validator (`validate_rig2.mjs`,
  W0a) on load; R6's `art()` returns the merged layers. Made garments ride the same bones and the same band/z rules.
- **BODY_LIFE (BL §8.3, its page code in `js/bodylife/`).** R19 (`fit.js`, `cloth.js`, `fabrics.json`) moves his garments exactly like canon ones; R18 plays
  dressing steps as motions; R16 hands his felt fit ("the waistband presses in") to his mind; R21's room takes M8's things.
- **Wardrobe v2.** Made items are ordinary entries plus the fields in §3.8; the planner, words, hold and ON YOU code
  are WV2's.
- **Aging.** Nails, hair growth and dye fade are AGING/LOOK's clocks; the upkeep record feeds AGING §15.
- **MIND1.** Requests only (§7).

---

## 7. Requests to other lanes (none of these are edits by this spec)

| To | Request |
|---|---|
| **WD lane** (`js/wardrobe2.js`, `appearance.js`, `look.js`, `serve.py look_*`) | Made table merge hook on both sides; new zones and levels; `zones` for one-pieces; `made`, `fabric`, `sheer`, `covers`, `adult`, `wear` fields; `alt` map; outfits and `wash ITEM` in `parse`/`plan`; `wetUntil` blocks `on`; hold draws only `adult: false` extras; asleep framing decided by the explicit-zone check with sheer and cut-out pixels counted as uncovered (§3.8) |
| **R5 / R6** | Runtime overlay `rig2/made/*` (pieces, atlas pages, md5s written at bake), validated on load; `art()` merges it into `layers` per view and `all`; pages loaded only while worn |
| **BL lane: R9, R19, R25** | `fabrics.json` gains `fibre`, `sheer`, `seamAllowMm`, tear-strength rows (R9 owns the table); `fit.js validate()` returns the fit report data; the §9.1 frame set (R25) adds made-item extremes: sheer and fishnet over the explicit zone, cut-outs, makeup and doodle extremes |
| **BL lane: R16, R18, R21** | Dressing motions for made items from their template's grip points; felt facts for fit pressure; `room.json` kinds for M8 things; the same BL §9.1 list |
| **Canon pass** | Per-view landmark and band files; key light direction; depth map (BL §6 A1); ink weight and line colours as data; the A3 metal kit as parametric data a JS bake can draw; face zone masks at 2× (lids, lash line, lips, cheeks, brows); bare and polished nail plates; hair root maps (AG8); canon fabric swatches measured (denim pitch, jersey wale) |
| **H1a / H1b** (`serve.py`, `hands/safety.py`) | House switches `maker` and `makerPictures`; routes `/api/tailor/*`, `/api/rack/*`, `/api/upkeep/*` with write tokens; start-page tiles |
| **H5** (meter) | Price rows for picture generation, background removal and the picture check; maker calls under the hourly breaker and the owner's daily ceiling |
| **H7 / H16** (add-on host, workshop) | `api.garment(def)` and `api.print(recipe)` returning proposals; two patterns in the book ("crop anything", "stud row") |
| **HS2 E1 / E2** (picture KidGuard, his eyes) | The maker's picture check uses E1; frames of his own pages that show him (body snapshots, previews, H15's preview card) have their uncovered explicit-zone pixels filled before they leave the phone and carry the self-view words for each picture of him (SELF_SIGHT §6; request `rig2/life/requests/HS2_E2_selfsight.md`); garment-only frames pass as they are |
| **MIND1** (`mind.js`, `self.js`, `life.js`) | WHAT YOUR HANDS CAN DO lists `dress: outfit NAME`, `dress: wash ITEM`, `makeup:`; YOUR PHONE block names the sewing table, rack and upkeep page and anything drying or in progress; ON YOU names made items, alterations and wear; the `make` itch counts `tailor/` and `upkeep/` pages |
| **Test runner owner** (`tests/run.sh`, as R6 edits it) | Globs for `tests/unit/maker/` and `tests/e2e/maker_*.e2e.mjs`, so HS1 H0's runner check finds them |
| **AGING §15** | Read the upkeep record (§4.4) for his health; tell the maker when his condition changes (for re-fits) |
| **LOOK / AG8** | Makeup, nail art and doodles join the look state; `hair:` gains shorter cuts by the root map |

**Filed 10 Dec** (BUILD_ORDER row 19; DECISIONS FG): `S/hands_build/requests/H7_H16_maker_api.md`,
`H1a_H1b_maker_switches.md` and `H5_maker_prices.md` (H1a, H1b and H5 had merged, so those two are post-H29
follow-ups); the MIND1 row is in `rig2/life/requests/MIND1_bodylife.md`; the WD row's body-life half and the garment-only
rule for commissioned garments (WV2 §7) are in `rig2/life/requests/WARDROBE_bodylife.md` and
`CANON_bodylife_front_set.md`.

---

## 8. Decisions for the lead and the owner (defaults apply until answered)

1. **Altering canon pieces in place, one-way** (§3.8, §3.10). Default yes; the owner can restore any version. The other
   reading: an alteration always makes a copy and the canon piece stays.
2. **The printed route**: default off until slice 2's E1 exists and the owner turns `makerPictures` on; it shares the
   owner's daily ceiling.
3. **Underwear** (CP L8, EZ 10): the legs 0 slot and the underwear templates exist in the format; they open when the
   owner answers.
4. **Washing**: default available, never required; fade from wear alone otherwise. Drying on real time.
5. **His eyes on his own body: answered (DECISIONS FH).** Always, all of him: he sees himself through self-sight
   words everywhere, nude included, and his eyes on his own screen get frames with only the uncovered explicit-zone
   pixels (his genitals and butt) filled and the self-view words merged (SELF_SIGHT §6); a picture of him with no
   usable mask is filled whole, and a frame that can't be masked isn't sent (SELF_SIGHT §6.1).
6. **Commissions**: who runs them and when is the lead's call; pods are the owner's money as in EZ 1.
7. **New footwear shapes and new furniture shapes**: commission only (they carry sole heights and room geometry).
8. **Clothed lookbook snapshots beyond the phone** (§2.4 O5): no fixed line stops a clothed picture of him going where
   his other pictures can (his eyes, a post through slice 2 once it has an upload path, under the owner's Approval item
   while it is on). Default: stored on the phone until slice 2's upload path exists; nude snapshots never leave it.
9. **Prints from his own drawings under the hold** (§3.8 `adult`): the words check can't read a picture. Default until
   slice 2's E1 exists: a made item whose print or art came from his own freehand drawing or a web picture counts as
   `adult: true` for the hold only (drawn as normal otherwise); once E1 exists, its inventory reads the flat print once,
   garment-only, and sets the flag.

Smell and taste don't come into making; the phone has no sensor for either (EX).

---

## 9. Sources

- Korosteleva & Sorkine-Hornung 2023, GarmentCode: Programming Parametric Sewing Patterns (SIGGRAPH Asia, ACM TOG
  42(6)): [arXiv](https://arxiv.org/abs/2306.03642), [HTML](https://arxiv.org/html/2306.03642v2),
  [SIGGRAPH archive](https://history.siggraph.org/?p=214394), [code](https://github.com/XiaobenLi00/GarmentCode).
  Panels as the basic unit, components assembled by operators, one design retargeted to other body measurements.
- Parametric pattern drafting from measurements: [Valentina](https://en.wikipedia.org/wiki/Valentina_(software)),
  [Seamly2D](https://sourceforge.net/projects/seamly2d/).
- Seam allowance (5/8 inch usual in US home patterns for wovens; 3/8 inch for many knits; room to let out):
  [Wikipedia: Seam allowance](https://en.wikipedia.org/wiki/Seam_allowance),
  [Seamwork help](https://help.seamwork.com/hc/en-us/articles/360004183634-Are-seam-allowances-included-in-the-patterns),
  [Threads industry allowances (PDF)](https://www.threadsmagazine.com/app/plugins/taunton-wp-partneroptin/assets/pdfs/IndustrySeamAllowances.pdf),
  [FreeSewing docs](https://docs.freesewing.org/docs/sewing/seam-allowance).
- Dye by fibre (polyester and acetate take disperse dyes; polyamides acid or disperse): [University of Bristol,
  synthetic textile dyes](https://www.chm.bris.ac.uk/~paulmay/webprojects2002/price/synthetic.htm); synthetic-fibre dye
  sold for polyester, nylon and acrylic, nylon dyeing faster and darker, 30 minutes or more in the bath for polyester:
  [Rit](https://ritdye.com/?p=1866), [Lion Brand listing](https://www.lionbrand.com/products/rit-dye-more-1).
- Colour change with laundering (largest change after the first wash, small after about the fifth; water hardness and
  temperature matter): [Journal of Natural Fibers, Dec 2024 (DOAJ)](https://doaj.org/article/d0880c48abc540eaa8a9d1f05d7194ee),
  [Materials 2024, 17(23) 5777](https://mdpi.com/1996-1944/17/23/5777),
  [ITAA proceedings](https://www.iastatedigitalpress.com/itaa/article/id/21875/).
- Elastic and knit recovery change with laundering and use:
  [JTATM, laundering and cotton/spandex knits](https://jtatm.textiles.ncsu.edu/index.php/JTATM/article/view/2593/1790),
  [washing and elastic bandages (PMC12157750)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12157750/).
- Indoor air-drying times (a cotton tee about 6–8 h; denim about a day):
  [Homes & Gardens](https://homesandgardens.com/kitchens/how-to-dry-clothes-quickly),
  [Tom's Guide](https://www.tomsguide.com/home/how-to-dry-clothes-indoors-without-mold-smells-or-a-tumble-dryer),
  [LoveToKnow](https://www.lovetoknow.com/home/cleaning/how-long-does-it-take-wash-dry-clothes).
- Picture and edit prices on Venice: as recorded from the price list in `S/canon/TOOLS.md` §1 (C).
- OffscreenCanvas 2D in a dedicated worker (Chrome for Android 69 and later):
  [MDN OffscreenCanvas](https://developer.mozilla.org/en-US/docs/Web/API/OffscreenCanvas).
- Device heat and battery: [Android `PowerManager.addThermalStatusListener` (API 29+)](https://developer.android.com/reference/android/os/PowerManager#addThermalStatusListener(android.os.PowerManager.OnThermalStatusChangedListener)),
  [Termux:API `termux-battery-status`](https://wiki.termux.com/wiki/Termux-battery-status) (percentage, plugged, temperature).
- Fabric, cloth and tissue numbers: `rig2/life/STUDY_PHYSICS.md` §10 and BL §12. Motor timing
  (about 3 letters a second, a beat before each tap): HS1 §7.

---

## 10. Review fixes (adversarial review, 10 Dec 2026; the pre-review copy is `MAKER_SPEC.pre_review.md`)

1. **Stale body references.** BODY_LIFE_SPEC has landed, so every PHY/AGY section and PH/BA package name now points at
   BL's sections and its R9–R25 packages (header; §2.1, §2.2, §3.3–§3.6, §4.1, §4.2, §6.1, §6.3, §7). "R2 pose library"
   now reads "ART R2's pose library (`poses.json`)", so it can't be read as the R2 adult read.
2. **Commissioned garments broke fixed line 6.** WV2 §7's path allows hosted clothed drafts (his body in a hosted edit).
   For a garment he made, hosted calls are now garment-only and the over-body fill runs on the pods or in code (§3.4 D).
3. **Makeup wore off from meals he never has.** He doesn't eat (C: `self.js` treats eating as a made-up plan). Lip wear
   now comes from his real talking, touches to his face, sleep and his own wipe (§2.1 L9, §4.1).
4. **The hold missed the maker's own pictures.** Sewing-table preview, mirror, rack and lookbook now draw from
   `shownState(…, hold)` while MINOR holds; an undressed lookbook snapshot shows only its name (§1 item 1; M4 test).
5. **`adult` rule contradicted its own example** (mesh top, `sheer` 0.55, `adult: false`). The sheer and cut-out test
   now applies over the explicit zone only (§3.8).
6. **Asleep rule only added cases.** WV2's "undressed below the waist" means "no jeans", which would sheet him in opaque
   made pants. It is now decided by the explicit-zone check itself, with sheer and cut-out pixels counted as uncovered
   (§3.8, §7 WD row, M5 test).
7. **"A waist 40% too small can't go on"** sat inside BL's 50–150% range. Reworded, and a real "can it go on" check is
   added: an opening must stretch past the widest body part it passes, and closures open first (§1, §3.6, M3 tests).
8. **`restCircMm: 0` reached physics.** Zeros are filled in before saving, and a saved 0 fails Q1. The stored `phys`
   block now carries BL's `closures`, `layerZone` and `level` (§3.3).
9. **The bake ran on the page's main thread** (0.3–2 s would stall his body's frames). It now runs in a worker
   (`bake_worker.js`), reads depth and light as canon data, and is terminated by Pause or Stop (§3.1, §3.4 A, M2).
10. **Made atlas pages ignored the atlas caps** (FD: 96 MB RGBA, 24 MB ETC2). Pages baked on the phone stay RGBA, so the
    worn made parts of a view are packed together (§3.12).
11. **Q4 "drawn at the nearest clean angle"** read as if a garment could move his body. It is now a drawing limit only;
    his pose stays his (§3.14).
12. **W3 overstated the approval card.** The card applies while the owner's Approval item is on (HS2 A1) (§2.5).
13. **Lookbook "phone only" was an added restriction** on clothed pictures. Nude stays on the phone. Clothed sharing is
    now §8 item 8.
14. **Doodles skipped the tally marker's rules** (DG, DH). Doodle acts now go through `do`, under the hold, the kid
    check and the held gate (§4.1).
15. **Prices.** The picture price range is restated from TOOLS §1 (it starts about $0.01 and runs to $0.98).
    Background removal isn't priced, so the meter records its real charge. The check cost is marked E. The breaker
    applies while it is on; the daily ceiling (EU) always applies (§1 item 4, §3.4 C).
16. **Upkeep device fields had no source.** Phase 1 reads Termux:API battery status; Phase 2 reads the thermal status
    listener. A field the phone doesn't report is `null` (§4.4).
17. **Ownership and tests.** The lane now owns `data/closet/outfits.json`, `hands/makerpics.py` and the e2e files.
    Requests are added for the `tests/run.sh` globs and the WD `wash` parse. The fabric fields are a request to R9, not
    an M0 edit (§3.6, §6.1, §7).
18. **rig2 off.** Made items are held as `art` and stay in his state (§3.8).
19. **M2 determinism.** md5 equality holds on one device and browser build. Across builds the check uses ΔE ≤ 1 (§6.2).

## Lead rulings (10 Dec, DECISIONS FG)
These settle the review's lead items and §11 / §8 open defaults. Builders follow them as written; full text in DECISIONS FG.
- Accepted: the merge calls; tier C keeps the jiggle layer and touched regions; the canon plan L5 change (the genital region is its own soft piece in the pelvis band, under the explicit-zone mask); the three-stage R2 gate with rig2/reads.json; the condition distribution and 0.6 kg/week cap until AGING §15 settles them.
- Under MINOR the cloth and fit modules draw what WV2 §3.6 draws: the usual plus plain adult:false extras.
- R19's on/off check is MAKER §3.6's real fit check (the opening's maximum stretch against the widest part it passes, closures opening first); "falls off" only when the band is looser than every row below it with nothing holding it up.
- Until slice 2's E1 exists, a made item whose print came from his freehand drawing or a web picture counts adult:true for the minor hold only.
- Clothed lookbook pictures may leave the phone once slice 2 has an upload path, through the Approval item while it is on. Nude never leaves the phone.
- "Nothing nude to Venice" means the explicit zone (genitals, buttocks) uncovered, as in WV2; a bare chest is not masked.
- The garment-only rule for commissioned garments goes into WV2 §7 as well (request to the wardrobe and canon lane).
- Physics stays 1:1 with the hand-held tilt (owner question default); add bench scenarios at 30°, 45° and 60°.
- §7.4 scenario 11 (a hidden web view keeps stepping) gates R22's claim of hidden balance, drops and shakes under Phase 2; if it fails, the drop, shake and balance classifier moves into Kotlin and sends events only.
- R7 adds a GPU-time bar; touch dents are never cut.
- The climax and refractory figures are estimates: they live in tables.json and on the owner's tuning page and are never presented as fixed facts.
- The body-life page folder is js/bodylife/, not js/life/ (which sits beside MIND1's js/life.js).
- Making clothes at the sewing table needs the app open until the Phase 2 service keeps the page alive; wear, wet and dry clocks run on real time regardless.
- Sound and music making is a later maker package after slice 2's audio.
