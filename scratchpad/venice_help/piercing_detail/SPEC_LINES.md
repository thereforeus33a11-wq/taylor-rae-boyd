# Spec lines: dimensional piercings (paste-ready wording, not yet applied)

These lines are for whoever owns `venice_help/him/HIM_DETAILS.md`, `HIM_PROMPT_LONG.txt` and `HIM_PROMPT_SHORT.txt`.
I did not edit those files. Every line below matches what `piercing_detail/final_proto/front_detailed.png` now shows.
The look and the measurements come from `piercing_detail/RECIPE.md`.

User, 8 Dec: "I want you to give some detail to the vamp bites also. Id like because it reads better as piercings
instead of two black dots. Same applies to his other piercings. Shouldnt look flat cys they arent."

Each "find" string and anchor below was checked against the current files and occurs exactly once
(`python3 piercing_detail/tools/spec_dryrun.py`).

---

## 1. HIM_DETAILS.md, "### Piercings" table: find/replace

| Row | Find (exact, unique) | Replace with |
|---|---|---|
| 1 | `\| polished silver (#D6C5C4, near-white glints, black outline) \|` | `\| polished silver (#D6C5C4, near-white glints, black outline), drawn as a round tube: white stripe upper-left, dark core, faint shadow below \|` |
| 2 | `2 balls (about 5 px) visible` | `2 balls (about 7 px) visible` |
| 2 | `about 15 px apart vertically \| black, glossy \|` | `about 15 px apart vertically \| glossy black beads: white glint upper-left, dark lower-right, small contact shadow; the bar stays under the skin \|` |
| 3 | `black, glossy, with only a dim grey sheen (no clear white glint) and a pale outline halo` | `glossy black bead: crisp white glint at about 10-11 o'clock, dark lower-right, warm reflected rim, pink-brown contact shadow under its lower-right; no pale halo` |
| 4 | `black, glossy, with a small grey-white glint at its upper right (the brighter glint of the pair) and a pale outline halo` | `the same glossy black bead as #3, same size, glint also at the upper-left (one light for both, never mirrored); no pale halo` |
| 5 | `ball stud / barbell end` | `ball stud / barbell end, with a short visible silver post going into the rim on its left` |
| 6 | `polished silver drawn as dark chrome \|` | `polished silver drawn as dark chrome: thick tube, white stripe on the upper edge, dark core \|` |
| 7 | `\| 7 \| Lobe \| **his left (image-right)** \| thick hoop (about 18-20 px) \| polished silver \|` | `\| 7 \| Lobe \| **his left (image-right)** \| thick hoop (about 18-20 px) \| polished silver drawn as a thick gunmetal tube: white stripe upper-left, dark core, darker where it enters the lobe, back arc showing \|` |
| 8 | `\| polished silver \| outer rim at about mid-ear height` | `\| polished silver drawn like #7 (short thick banded ring, edge-on) \| outer rim at about mid-ear height` |
| 9 | `\| 9 \| Lobe \| **his right (image-left)** \| thick hoop (about 18-20 px) \| polished silver \|` | `\| 9 \| Lobe \| **his right (image-left)** \| thick hoop (about 18-20 px) \| polished silver, drawn like #7 (a matching pair) \|` |
| 10 | `chrome/polished silver (#C8C3C8)` | `chrome/polished silver (#C8C3C8); sculpted skull: domed cranium with a crescent glint upper-left, cheekbones, deep warm-black sockets (about #0C0809, never teal), 4 teeth, shaded end balls, small cast shadow below-right` |

(The `\|` in the table is a literal `|` in the file.)

## 2. HIM_DETAILS.md: new paragraph straight after the "How the silver is drawn (added by critic)" paragraph

> **Every piercing is dimensional (user, 8 Dec: "Shouldn't look flat 'cause they aren't").** Each piece reads as a
> small, real, three-dimensional piece of jewellery, drawn in his own cel style: a thin dark warm outline, 2-3 flat
> tone steps, one crisp near-white highlight, no airbrushing and no photoreal chrome. The light matches his canon:
> a soft key from the front and above, a touch from image-left (his right). So every glint sits at about
> 10-11 o'clock, every form shadow is on the lower-right, and every piece on skin has a small warm contact shadow
> under its lower-right. Pieces over the grey background cast nothing on it and have **no pale halo**.
> Black balls (#2-#5) are glossy beads, not dots. Hoops and the septum are round tubes: a white stripe on the lit
> edge, a dark core, and darker where they go into the skin. The navel skull is sculpted, not stamped. Sizes as
> drawn now: vampire bites and brow balls about 7 px (+17-20% on the old dots), everything else unchanged.
> Exactly 10 pieces in clothed art.

## 3. HIM_DETAILS.md, art-style "Lines" bullet

Find: `A thin pale halo sits outside hard edges against the background (and around each piercing ball and the septum ring).`
Replace: `A thin pale halo sits outside hard edges against the background. Piercings never have it (removed 8 Dec).`

## 4. HIM_DETAILS.md, "## 4. Never drift": amendments

Add the bold sentence after the anchor text shown (each anchor occurs once):

- **#14**, after `the only nose jewellery (the white dot on the nose tip is a highlight, not a stud).`:
  **It is a round polished tube, not a flat white line: white stripe upper-left, dark core, both dark tips going
  up into the nostrils, a faint shadow below.**
- **#15**, after `Never a ring, never on the chin, never skin-coloured, never missing.` (before the user quote):
  **Drawn as glossy 3D beads, never two flat black dots: crisp white glint at about 10-11 o'clock, dark lower-right,
  warm contact shadow under the lower-right, no pale halo. Both the same size. In every mouth shape the glint stays
  upper-left and the shadow lower-right.**
- **#16**, after `in the outer fifth just before the tail.`:
  **Two glossy 3D beads (about 7 px), glint upper-left, small contact shadow; the bar itself is never drawn on top
  of the skin.**
- **#17**, after `a glossy black upper-helix ball, a silver mid-helix hoop and a thick silver lobe hoop.`:
  **The helix ball shows its short silver post going into the rim. The hoops are thick gunmetal tubes with a white
  stripe, a dark core and a darker end at the hole.**
- **#18**, after `The top of that ear is hidden by white side wisps and black fringe strands.`:
  **Both hoops are drawn like the left-ear hoops (thick tube, white stripe, dark core).**
- **#19**, after `(black eye sockets, teeth). It is not a dangling ring.`:
  **The skull is sculpted silver (domed cranium, deep warm-black sockets, 4 teeth), with shaded end balls and a
  soft cast shadow below-right.**

New item at the end of the list:

- **42. Every piercing is 3D jewellery in his cel style, lit from the front-above, a touch from image-left: glint
  10-11 o'clock, shadow lower-right, contact shadow on skin, no pale halo, never a flat dot or a flat stroke, never
  photoreal chrome. Same place, count, colour, gauge and orientation in every view. (User, 8 Dec.)**

Nude art only (already decided in §AR/§AS/§AO; worth repeating under item 42 so nobody misses it): the nipple
barbells are small horizontal silver barbells, 2 balls each, drawn with the same ball recipe as the navel balls
(glint upper-left, contact shadow). In clothed art they never show as metal.

## 5. Image prompts

Every find/replace and anchor in this file was applied to in-memory copies of the current files and recounted by
`python3 piercing_detail/tools/spec_dryrun.py` (prints DRY RUN OK; it never writes the spec files). Run it again
right before pasting: if someone has changed a file since, it names the find string that no longer matches.

### HIM_PROMPT_LONG.txt (now 1400 characters; after the edit 1398, cap 1400)

| Find | Replace | Change |
|---|---|---|
| `silver septum ring, 2 black vampire-bite lip studs,` | `3D piercings: silver septum ring, 2 black ball vampire bites,` | +10 |
| `5 down his left thigh to knee,` | `5 down his left thigh,` | -8 |
| `inner ends lowered,` | `inner ends low,` | -4 |

### HIM_PROMPT_SHORT.txt (now 497 characters; after the edit 497, cap 500)

| Find | Replace | Change |
|---|---|---|
| `silver septum ring, black vampire bites, ear hoops,` | `3D silver septum ring, glossy black vampire bites, ear hoops,` | +10 |
| `jeans with open fly and bulge` | `jeans, open fly, bulge` | -7 |
| `crimson lock and long` | `crimson lock, long` | -3 |

The two cuts in each file keep every fact: the rips still run down his left thigh, and the brows still have their
inner ends low.

### Negative prompt (only for models that take one; not counted in the caps)

`flat black dots, flat piercings, sticker halo around piercings, photoreal chrome, lens flare, gold jewelry`

### Short edit-prompt line (for any edit call that touches the face or ears; under 200 characters)

`Keep every piercing three-dimensional: glossy black beads with a white glint upper left, round silver tubes with a highlight stripe, a small shadow on the skin.`
