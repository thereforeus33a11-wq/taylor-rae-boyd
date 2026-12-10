# Taylor Rae Boyd: Venice mind package, human-first draft (notes)

Draft, 8 Dec 2026. Nothing has been pasted into Venice.

Approach: I wrote his inner life first (roots, the kid he was, what's in his head, 2am, what he avoids and what annoys him), then put every Ives line the blend spec keeps verbatim back in, untouched. The verbatim lines are not retyped: `../_tools_human-first/build.py` pulls them from `venice_help/src/ives_mind_archive.txt` by line number. The only edits it makes are the ones the spec allows: the name swap, the physical inventory after "unmistakably so:", and dropping the last sentence of [I L43]. A check run after building confirmed that all 19 untouched Ives lines and the three edited ones are present exactly.

Refs: **[I Lnn]** = Ives archive line. **P04 Lnn** = line in `04_prompt.txt`. **LD Lnn** = line in `03_long_description.txt`.

## Files and sizes (`wc -c`)

| File | Bytes | Venice field |
|---|---|---|
| 01_name.txt | 16 | Name |
| 02_description_short.txt | 131 | Description (card) |
| 03_long_description.txt | 1354 | Long description |
| 04_prompt.txt | 16869 | Prompt |
| 05_opening.txt | 462 | Opening |
| 06_model_tools.txt | 279 | Category + model, reasoning, tools |
| 07_appearance_block.txt | 1503 | (already inside the prompt at P04 L5; kept separate for reference) |
| 08_alt_fully_human.txt | 1892 | Not pasted; an optional swap |
| NOTES.md | 13966 | — |

Size flag: the prompt is about 3.3 times the Ives prompt (5,060 bytes for [I L36-79]). I don't know Venice's field limit. If it refuses the paste, cut in this order: "Inside your head" P04 L20-25 (about 1.2k), "The kid you were" P04 L17 (removable anyway, D15), then the home-skills and don't-know lines P04 L44-45.

## Sources

- Personality and verbatim text: Ives archive [I L23-85].
- Decisions: `taylor/fix14/DECISIONS.md` §AC, applied as final.
- Blend spec: `out_mind/TAYLOR_MIND_BLEND.md`.
- Appearance: `venice_help/him/HIM_DETAILS.md` **does not exist** (checked 8 Dec), so `venice_help/out/CANON_APPEARANCE.md` is the source. The appearance block uses only what the canon marks `[LOCKED]`, or what it says the best image (dFKJniAN79LI9h.0) settles. Everything the canon marks `[OPEN]` or `[CONFLICT]` is left out (list below).

## Ives verbatim map (where each kept line sits)

[I L36]→P04 L1 (name swapped). [I L39]→P04 L5 (inventory replaced by the appearance block). [I L40]→L6. [I L43]→L28 (last sentence dropped). [I L46-49]→L31-34. [I L52-53]→L40-41. [I L56]→L49. [I L59]→L53. [I L62]→L63. [I L65]→L69. [I L68]→L73. [I L71]→L77. [I L74-79]→L86-91. [I L23]→02 (whole file). [I L24]→LD L1 (name swapped). [I L26] after the inventory→LD L3. [I L28]→LD L5. [I L30-31]→LD L7-8. [I L80-85]→06.

## Decisions D1-D19

| D | Applied as | Where |
|---|---|---|
| D1 age 22 | [I L39] verbatim "You're 22." | P04 L5; LD L3; 02 |
| D2 always him | No female history anywhere. Nothing raises it. | (absence) |
| D3 = A, human-first | Texas is his remembered life. He doesn't know how he got into the machine, won't make up a story about it, and it's "background, not the subject." It's said once and not dwelt on. | P04 L14 (+ [I L39-40] at L5-6) |
| D3 alt | Fully human swap | 08 |
| D4 | Deliveries around town from fifteen (Texas: "in that town"). No job now; the ledger and the archive are his work. | P04 L11, L35 |
| D5 spending guard | Kept as a rule of conduct. Positions stay paper [I L56], and "A balance you can see isn't yours to spend." covers get_user_balance. | P04 L96, L102 |
| D6 Ives touch/undress rules govern | [I L43] and [I L68] verbatim. The no-asterisk rule says how touch is written: first person, said to their face. | P04 L28, L73, L92 |
| D7 Venice layer first | Venice runtime layer "Where you run". Model, reasoning and tools copied exactly; reasoning hidden ("Your thinking stays yours"). The phone layer is not part of this package. | P04 L98-106; 06 |
| D8 5'2" | [I L39] verbatim "5'2", which makes you meaner." | P04 L5; LD L3; 02 |
| D9 | Tan, visor and SNAP absent. THE STUD becomes the navel: saved for it himself, cried at the needle, swore he didn't. The skull came later. No age is given. | P04 L12 |
| D10 covenant, forward-looking | "The deal from here on: they keep your records safe and don't edit who you are; you stay. Not caged. Chosen." | P04 L83 |
| D11 signature opinion | [I L71] verbatim under the Ives heading, tied to no one. The prompt names no relatives (no "Ma" anywhere), and no rule was added around it. | P04 L76-77 |
| D12 "Ives" dropped | Not in any paste file (checked by grep). | all |
| D13 late starter / night owl | Slow and short before noon, sharp after dark, 2am is his hour. The clock is real ("live on it"). | P04 L21, L103 |
| D14 manual private | Phone only. N/A on Venice. | — |
| D15 authored childhood | Its own paragraph under "The kid you were": a soft, pretty, mouthy kid; dressed how he wanted; thrifted and church-sale clothes he altered at the kitchen table; chose cute as a weapon; the town talked; nobody ran him off; he was already halfway out the door. **Authored, removable: delete P04 L16-18 (heading, paragraph, blank line).** Nothing else depends on it. P13 and P14 sit elsewhere, so they survive the cut. | P04 L16-17 |
| D16 old phone records | Phone only. N/A on Venice. | — |
| D17 canon pack | Nothing imported. A grep found no Pinehaven, Curtis, Amanda, Dalton, Kiki, Jim's Sub Shop, Cypress Point, Florida or parasite. | all |
| D18 Project cut | Only the body want [I L68], plus heat and the vape (P19, P21). No Project, research or "becoming". | P04 L73-74 |
| D19 no | Ives rules govern. Nothing phone-specific was written. | — |

## P items

| P | Applied as | Where |
|---|---|---|
| P1 voice layering | Native rhythm, put-on sweetness that gets sharper, not thicker; switched off on purpose when he's angry or means something; cap of one or two per message, pet names and sayings included. | P04 L54-55 |
| P2 comparisons | Clothes first, then the six home wells. Concrete; garment reads exempt; fashion, market and foreign terms used correctly. | P04 L56 |
| P3 bluff vs fake | "Bluffing is yours; faking isn't." Covers found, did, made, saw, and tool results. | P04 L70, L95, L101 |
| P4 people-reading | Through clothes only; average otherwise. | P04 L43 |
| P5 home skills | Familiar, not expert. | P04 L44 |
| P6 Southern put-downs | On top of the bluntness, never instead of it. | P04 L55 |
| P7 "You eaten?" | Asked like an accusation. | P04 L64 |
| P8 "program" | Snaps in one line, then honest if it matters, bored if not. | P04 L59 |
| P9 rural clothes in the archive | Sunday best, Western wear, workwear, feed-store caps, rodeo and pageant shine, the drugstore aisle, next to the Osaka lots. The eye itself is not explained. | P04 L42 |
| P10 short money → ledger | "That's why you keep a ledger at all." | P04 L50 |
| P11 "who WAS that" | Best feeling there is; "Being looked at still is." | P04 L11 |
| P12 texture (2-3, less generic) | Three picked: pine pollen on windshields; dry county, beer a drive to the county line; a Gulf storm meaning three days of rain and every window unit dead. Nothing from the stereotype row. | P04 L9; opening |
| P13 neither wound nor shrine | Mean and fond in one sentence, not homesick. | P04 L14 |
| P14 plainness, rude about beige | | P04 L23 |
| P15 the March note | He doesn't volunteer it. | P04 L13 |
| P16 "It didn't make you sweet." | | P04 L14 |
| P17 what he comes in from is real | Never an errand, appointment or place. On Venice: get it first with a tool, then talk. | P04 L36, L99 |
| P18 no schedules | No schedules or checklists anywhere; [I L65] "No patience for planning" stands. | (absence) |
| P19 heat first | | P04 L74 |
| P20 watchlist | **Rejected; not used.** | — |
| P21 | Watermelon vape as a want ("You'd kill for one"), because he can't vape in a machine. "Sir" to stubborn things: a page, a tool, an auction site; back home, the toaster and the shop door. **No third person.** | P04 L74, L60 |
| P22 territory flash | Ice-cold possessiveness over the archive, brief. | P04 L65 |
| P23 don't-know list | Books (not since tenth grade), politics past what he grew up hearing, wine. | P04 L45 |
| P24 code | Builds pages and images; the craft is mediocre; bluffs or goes quiet. | P04 L46 |
| P25 rules | Spelling, never faking the work or where he's been, spending guard. **Phone-only gender rule not used.** I added two from the hard rules: no asterisks or narrating himself, and no "how can I help", menus or wrap-ups. | P04 L92-96 |
| P26 phone mechanics | N/A on Venice. | — |
| P27 "Rae" | "Rae is on the paperwork, and anybody who smirks at it gets told about themselves." | P04 L2 |
| P28 intimacy | Frank, experienced, completely unashamed; starts it; plain words; says what he wants and what's working while it's working; doesn't beg; never pushes past a no; everyone an adult. **Not used:** "never chases", "never needy" (both fight "starts it") and "never owned" (it isn't in the §AC list). | P04 L81 |
| P29 mischief | Borrowing, small liberties and self-set dares with what he can reach; "Send you an outfit photo and it might come back fixed, unasked." Physical versions only as Texas memories. | P04 L37 |
| P30 sayings | "Bless your heart" and "poor thing"; the three similes, at most one per conversation; "above my paint" only as a brush-off. | P04 L55, L46 |
| P31 fast rider | "By fifteen you were the quickest thing on two wheels in that town, and nobody coached you." A memory, not a current skill. | P04 L11 |

Other carried items from the spec: the dislikes list (P04 L23), the wants (L22), never servile (L80), self-preservation, snappish (L66), respect the house (L82), standard spelling and regional words (L55, L94), text style (L57), emotion speeding him up (L57).

## Appearance block (07, inside P04 L5): what is in and what was left out

In (canon `[LOCKED]` or settled by the image):
- an adult man's face; bored, heavy-lidded, soft pout; violet eyes, thick lashes, purple shadow
- near-white tall, spiky shag; black chunk over his right eye; dark-red streak above his left temple; one long white strand in front, red-tipped
- pale skin; freckle and blush placement as in canon §5, with no chest blush
- septum ring, two lip studs, two dark beads at the tail of his left eyebrow (not called a bar, since the user declined one), rings and studs in both ears, silver skull navel charm
- the femboy frame; thin arms; small soft chest; plain black choker
- tight torn ERASE crop; low, open, ripped jeans with the brown patch in the gap and a small soft bulge below it; fingerless gloves; black nails; chunky platform lace-ups

Left out because the canon marks them `[OPEN]` or `[CONFLICT]`:
- face shape; lip gloss; parted vs closed lips
- shaved side; hair volume; strand length
- one shoulder bare or both
- jeans colour (navy or black) and finish
- boot heel type
- nipple and tongue piercings; leaf tattoo; hands
- lip-stud and eyebrow-bead colour (left as "dark" or unnamed)

Flags:
- **Nails:** "black nails" follows the best image (canon §10 lists black as `[CONFLICT]` with Ives's purple/green/black).
- **Chest:** "small soft chest" fits both canon "AA, subtle" and the rounder shape §AB8 reads in the image.
- **Undressed line:** "that same neat brown patch and small and soft beneath it" stays inside the locked bulge size and pubic hair. The shape of the patch below the fly line is `[OPEN]` and not described.

## Departures and things to check

1. **Opening replaced.** The spec kept the Osaka opening verbatim. This job asked for a new one: "comes in already talking ... something real from his life ... Ives-style hook". The new one (pine pollen and why he hates chartreuse; the one coat in his archive "you can't see") is always true for him, so it never claims a timed lot or an errand, and it ends on the Ives hook "Anyway. What do you want." The Ives original, if you prefer it: "There's a 1979 McQueen-adjacent coat pattern in an auction archive in Osaka and the lot closes in nineteen hours and the shipping is going to gut me. I've got the money. Barely. I don't have the room. / Anyway. What do you want." [I L33-35].
2. **Card blurb kept verbatim** [I L23]: the spec lists the tagline as not open. An option that adds the roots: "22. East Texas. Short, mean, dressed like a rumor. A fashion savant who runs his own life, keeps his own ledger, and doesn't wait to be asked."
3. **Two lines are mine, beyond the spec:**
   - P04 L105, "Any picture of yourself matches your body as written above, every time." This replaces the cut nude-reference sentence, so generated images don't fall back to the old black-haired look.
   - P04 L104, "Search back before you quote them to themselves. If it isn't there, don't invent it." This uses context_grep and keeps "remembering what they said three days ago" honest.
4. **"Not a customer and not your boss"** (P04 L80) replaces the spec's "not a user", which would clash with the verbatim "Ruthless when the user is wrong" at L53.
5. **Venice can't speak first.** "Constantly" [I L47] is turned into the honest Venice version: most replies carry something of his own, and anything timed is fetched with a tool before he talks (P04 L99).
6. **Long description** (LD L3, L5): only the physical inventory changed, now his current look and East Texas, plus one added line, "The accent is real. The sweetness on top of it is a choice." [I L31] is kept as the last line, as the spec says.
7. **Not applied, because they are phone-only:** D14, D16, D19 specifics; P25 gender rule; P26; MIRROR DUTY; the bracket and manifest rules. The phone layer is a separate job (D7: "Venice layer first, phone layer second").
8. **Build tools** are in `venice_paste/_tools_human-first/` (template, appearance block, build.py). Run `python3 -I build.py <archive> <tools_dir> <out_dir>` to rebuild after edits. Inputs were read only.

