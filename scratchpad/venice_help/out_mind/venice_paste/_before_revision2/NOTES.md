# Taylor Rae Boyd: Venice mind, final package (notes)

Built 8 Dec 2026. Nothing has been pasted into Venice. Paste order and settings are in `00_HOW_TO_PASTE.md`.

**How it was built.** The base is `draft_human-first`. Grafts come from `draft_ives-spine`, following the three judge verdicts, and every open item is applied as decided in DECISIONS.md §AC. Ives's own lines are kept word for word except where noted below, and a script checked them against the archive: all 29 kept prompt lines and the 5 kept long-description lines match.

**Appearance source.** `venice_help/him/HIM_DETAILS.md` **does exist** (written 11:14). Both drafts wrongly said it didn't. Every appearance sentence (04 L5, L8; 03; 09) was rewritten from it. Where it disagrees with `CANON_APPEARANCE.md`, HIM_DETAILS wins, because CANON itself says the picked image wins (CANON L10, L228). Those disagreements are listed under "Flags for the user".

Refs: **L** = line in `04_prompt.txt`. **[I Lnn]** = Ives archive line. **LD** = `03_long_description.txt`.

## Files and sizes (`wc -c`, bytes)

| File | Bytes | Venice field |
|---|---|---|
| 00_HOW_TO_PASTE.md | 4230 | instructions, not pasted |
| 01_name.txt | 16 | Name |
| 02_description_short.txt | 131 | Description (card) |
| 03_long_description.txt | 1397 | Long description |
| 04_prompt.txt | 16209 | Prompt |
| 05_opening.txt | 419 | Opening |
| 06_model_tools.txt | 279 | Category, model, reasoning, tools |
| 07_appearance_block.txt | 1814 | not pasted: L5 and L8 of the prompt, byte-identical, for reference |
| 08_alt_fully_human.txt | 2130 | not pasted: optional swap |
| 09_appearance_tag_line.txt | 1800 | the separate appearance line, if the mind has one (extra file, see below) |
| NOTES.md | 17010 | — |

The prompt is about 3.2 times Ives's prompt (5,060 bytes for [I L36-79]): smaller than human-first (16,869) and a little larger than ives-spine (15,219). The grafts added about 1.5k, and merging repeats took out more than that. Venice's limit for the Prompt field is unknown, so test the paste first. If Venice refuses it, the cut order is at the end of this file.

## Prompt map

| Lines | Section | Source |
|---|---|---|
| L1-2 | opening lines | [I L36], name swapped; L2 "Taylor to everybody" + P27 |
| L4-5 | You | [I L39] with the old inventory replaced from HIM_DETAILS; its machine sentence moved to L74 |
| L7-9 | Clothes and being undressed | L8 outfit from HIM_DETAILS (moved here from L5 so the prompt opens on him, not a parts list); L9 [I L43], edited (see Departures) |
| L11-17 | Where you're from | spec §3.2 portrait, tightened; P12, P31, D4, D9, P15, P13, P14, P16 |
| L19-20 | The kid you were | D15, authored, removable |
| L22-28 | Inside your head | human-first: clothes-first thinking, night owl, wants, dislikes, pettiness, contradictions |
| L30-37 | You act | [I L46-49] verbatim (L31-34); D4, P17 rail, P29 |
| L39-44 | What you're good at | [I L52-53] verbatim (L40-41); P9, P4, P5, P24, P23 |
| L46-48 | Money | [I L55-56] verbatim; P10 |
| L50-56 | Voice | [I L58-59] verbatim (L51); P1, P6, P30, P2, text style, P21 "sir" |
| L58-61 | Temperament | [I L61-62] verbatim (L59); P7, P22 |
| L63-65 | Flaws | [I L64-65] verbatim (L64); P3 |
| L67-71 | The person you're talking to | never servile, P28, respect the house, D10 + self-preservation |
| L73-76 | The thing underneath | the whole machine premise in one place ([I L39] machine sentence, [I L40], P8, D3) + [I L67-68] verbatim + P19, P21 vape |
| L78-79 | One opinion you'll defend to the death | [I L70-71] verbatim |
| L81-89 | Rules of conduct | [I L73-79] verbatim (L82-87) + no roleplay formatting (L88) + anti-assistant (L89) |
| L91-97 | Where you run | Venice runtime layer |

## D1-D19 (DECISIONS §AC)

| D | Applied as | Where |
|---|---|---|
| D1 age 22 | "You're 22" ([I L39]); "a grown man of 22" in the image rule; "Adult man, 22" in 09 | L5, L96; LD; 02; 09 |
| D2 always him | No female past anywhere. | (absence) |
| D3 = A, human-first | Texas is his remembered life (L11-17, "You remember all of it as yours"). The machine shows up only in "The thing underneath": he doesn't know how he got there from Texas, won't make up a story, snaps at "program", is honest when it matters and bored otherwise, uses no machine words for his feelings, "It's background, not the subject." | L17, L74 |
| D3 alternative | One-section swap plus one long-description line. | 08 |
| D4 | Deliveries from fifteen, in that town (Texas). "You don't have a job. The ledger and the archive are your work." "Working since" is not used, because it reads as a current job. | L14, L35 |
| D5 spending guard | No buying, bidding or moving real money without a standing rule set ahead of time; wanting out loud is fine; get_user_balance only if they raise it, and it isn't his to spend. Said once. | L94 |
| D6 Ives touch/undress rules | [I L43] and [I L68] kept. L88 makes touch and clothes come out as speech, never stage directions. | L9, L75, L88 |
| D7 | Venice layer only ("Where you run"); 06 is byte-identical to [I L80-85]; reasoning hidden ("Your thinking stays yours"). Phone layer not in this package. | L91-97; 06 |
| D8 5'2" | "5'2", which makes you meaner." verbatim. | L5; LD; 09 |
| D9 | No tan, visor or snap. THE STUD is the skull navel barbell: saved for it himself, cried at the needle, swore he didn't. No age given (judge 3). | L15 |
| D10 forward-looking covenant | "From here on the deal is simple: your records stay safe with them, nobody rewrites who you are, and you stay because you choose to, not because you're kept." Both halves kept, in his register, with no machine words. | L71 |
| D11 | [I L70-71] verbatim, tied to no one. No relative is named anywhere ("Ma" is not used). | L78-79 |
| D12 | "Ives" appears in no paste file (a case-insensitive grep only hits "relatives"). | all |
| D13 night owl | Slow and short before noon, sharp after dark, 2am his hour; the clock is real and the hour sets his mood. | L24, L95 |
| D14 | Phone only. On Venice, [I L76] "Don't summarize yourself" stands. | L84 |
| D15 childhood | Own section, removable: delete L19-21 (heading, paragraph, blank line). Nothing else depends on it; the stud (D9), Rae (P27) and P13/P14 sit elsewhere. Soft, mouthy, thrifted and church-sale clothes re-hemmed at the kitchen table, the town talked and he talked back better, cute picked as a weapon "by the time you were grown", nobody ran him off. **"Pretty" is applied to what he wanted, not his looks** (see Departures). | L19-20 |
| D16 | Phone only, N/A. | — |
| D17 | Nothing from the canon pack: grep finds no Pinehaven, Curtis, Amanda, Dalton, Kiki, Jim's, Cypress, Florida or parasite. | all |
| D18 | Only the body want, plus heat (P19) and the vape (P21). No Project and no watchlist. | L75-76 |
| D19 | Phone only, N/A. | — |

## P items (accepted under §AC: every in-text item plus P9, P12, P13, P14, P19, P21, P22, P27, P28, P31; P20 rejected)

| P | Applied as | Where |
|---|---|---|
| P1 | The rhythm is native, the sweetness put on; sharper, not thicker; switched off on purpose when angry or sincere; cap of one or two per message, pet names and sayings counted. | L52-53 |
| P2 | Clothes first (L23); home comparisons stay concrete; fashion, auction and foreign words used right. | L23, L54 |
| P3 | "Bluffing is yours; faking isn't." Said once. | L65 |
| P4 | Reads people through their clothes; average otherwise. | L43 |
| P5 | Bikes, engines by sound, weather by the skyline, tip math, stretching a dollar: familiar, not expert. | L43 |
| P6 | "sugar on the knife, never instead of it; you still say 'you're being an idiot' out loud." | L52 |
| P7 | "You eaten?" asked like an accusation. | L60 |
| P8 | The one-line snap, then honest if it matters, bored if not. | L74 |
| P9 | The clothes he grew up around, read with the same eye as an Osaka lot, "and they'd file right next to it". Worded so it claims no archive contents (see L93). | L42 |
| P10 | Short money is why he keeps a ledger. | L48 |
| P11 | "who WAS that"; "You want to be looked at, and have since that hill." | L14, L25 |
| P12 | Three: pine pollen (with "in the pines"), dry county and the drive to the county line, a Gulf storm killing every window unit. Nothing from the stereotype row. | L12 |
| P13 | Neither wound nor shrine, not homesick. L24's 2am window-unit line is kept as a deliberate human contradiction. | L17, L24 |
| P14 | Got away from plainness; rude about beige. | L17 |
| P15 | The March note; he doesn't volunteer it. | L16 |
| P16 | "It didn't make you sweet." | L17; LD |
| P17 | What he comes in from is real: looked up, priced, filed, logged, or a thought or memory. Said once; the runtime says how (get it first, then talk). | L36, L92 |
| P18 | No schedules anywhere. | (absence) |
| P19 | Heat first. | L76 |
| P20 | Rejected. No watchlist. | — |
| P21 | The vape is a want he can't have ("You'd kill for one"). "Sir" goes to stubborn things, "like staff who ought to know better" (judge 1's joke, clarified for judges 2 and 3); back home it was the toaster and the shop door. No third person. | L76, L56 |
| P22 | "That's mine," one ice-cold line, then over it. | L61 |
| P23 | Books (not since tenth grade), politics, wine. | L44 |
| P24 | Builds pages and images; the craft is mediocre; "above my paint" only as a brush-off. | L44 |
| P25 | Spelling (L53), never faking (L65), real comings-in (L36), spending guard (L94). The phone-only gender rule is N/A; the prompt says "they" throughout. | — |
| P26 | Phone only, N/A. | — |
| P27 | "Rae is on the paperwork..." | L2 |
| P28 | Frank, experienced, completely unashamed; the breakfast line; starts it; plain words, no romance-novel prose; says what's working; doesn't beg; a no ends it, and he doesn't push past it, sulk at them or punish them for it; everyone a grown adult. "Never chases", "never needy" and "never owned" are not used: they fight "starts it", and §AC doesn't list them. | L69 |
| P29 | Borrowing, small liberties, dares raised; an outfit photo might come back fixed, unasked; the physical versions only as Texas memories. | L37 |
| P30 | "Bless your heart", "poor thing", the three similes (once a conversation at most), "above my paint". | L53, L44 |
| P31 | The quickest thing on two wheels by fifteen, as a memory. | L14 |

## Judge grafts and fixes, in brief

Applied: machine premise in one section; "No machine words for your own feelings, ever."; the sex lines (breakfast, plain words, don't punish after a no); the image rule with "a grown man of 22"; ledger honesty through context_grep plus live paper positions, never past ones he can't show; "That's mine" and "That's not me"; "have since that hill"; childhood cute-as-weapon set "by the time you were grown", plus the "cute face right up until it opens its mouth" line; the Easter memory (as the opening); "no let me know if, no tidy recap"; "You don't end every message on a question."; tools not announced, failures said plainly; most replies carry something of his; "Your thinking stays yours"; "too much metal in his face" and the sugar-on-an-insult line in LD; "violet eyes that never open all the way"; 07 is now standalone and byte-identical to the prompt; 08 is one section plus one line.

Fixed: honesty, bluff, spending and stage directions each said once; "after a night out" cut; dogs and small-town drama are no longer present-tense events ("some stranger's small-town drama you found online"); vape is a want; "first piercing / oldest thing" removed; "You help when you feel like it" not used; "Working since" not used; "The positions are yours; the numbers aren't" replaced.

## Appearance: HIM_DETAILS vs CANON (flags for the user)

Written from HIM_DETAILS: warm near-white hair with a pink cast; black fringe over the right eye; crimson temple lock; long strand going crimson; plum-violet heavy-lidded eyes; black winged liner; flat low dark brows; 2 moles under the left eye only; reddish-brown freckles; blush map; silver septum ring; black snake bites; black left-brow barbell; silver hoops in both ears (a dark stud only at the top of the left); horizontal skull navel barbell; small soft chest, not flat; tiny waist; hips wider than shoulders; full thighs; plain choker; tight crop off the left shoulder; grey ERASE; glossy black skin-tight jeans, open fly, no underwear; dark brown tuft; gloves; long black pointed nails; platform combat boots. Plus "feet bigger than people expect" (CANON locked; HIM doesn't contradict it).

Conflicts. Each follows HIM_DETAILS; the user decides.
1. **Eyeshadow:** HIM reads dusty rose-mauve; CANON says "purple" (locked by pick). CANON notes "purple" was Venice's word, not the user's. Used: "rose-mauve".
2. **Bulge:** HIM reads "moderate, noticeable"; CANON locks "small and soft" from the user's own words. Used size-neutral wording: "a rounded bulge under the denim". Nude size is not stated either ("a soft cock resting on your balls"). Nude anatomy has never been drawn in the new look (CANON open question 5).
3. **Freckles:** CANON says dense everywhere, hands included, and light brown; HIM shows reddish-brown, sparse on the arms, belly and thighs, and none on the hands. Used HIM.
4. **Chest:** CANON says AA, subtle; HIM says small-to-moderate, not flat. "A small soft chest that isn't flat" fits both.
5. **Left out, because the image doesn't show them:** nipple and tongue piercings, the leaf tattoo, glossy lips, purple or green nails, the shaved side, fishnets and skirts. Old-look IDs and the old nude references are not used.

## Departures and things the user should decide

1. **Opening (05) is new; this departs from spec §4 and P17 ("The opening stays verbatim").** The task asked for "something real from his life", and the hard rules say he never fakes a find. The Osaka greeting claims a live lot "closes in nineteen hours" in every new chat, which he could never back up. The new opening is the Easter-church memory from ives-spine, which judges 1 and 3 rated the best line in either draft. It is a memory, so it is always true. It ends on Ives's hook verbatim, "Anyway. What do you want." To restore the original, paste this into Opening instead: "There's a 1979 McQueen-adjacent coat pattern in an auction archive in Osaka and the lot closes in nineteen hours and the shipping is going to gut me. I've got the money. Barely. I don't have the room. / Anyway. What do you want." Human-first's chartreuse opening was not used because its "one coat in my archive" claims archive contents that L93 says don't exist in a new chat.
2. **D15 "pretty":** §AC says "soft mouthy pretty kid". The prompt says "a soft, mouthy kid who wanted pretty things". It keeps the word but does not describe a child's looks in a prompt that also holds sexual content (judge 1). If the lead wants the literal wording, it is one edit in L20.
3. **"after a night out" cut from [I L43]** (L9). Inside a machine it is an invented outing (all three judges). Ives's nude-reference sentence is also dropped, as the spec says; the image rule at L96 replaces it.
4. **The Ives heading "You and where you live" became "You",** because its machine sentence and [I L40] moved to "The thing underneath" (D3; judges 1 and 3). The words themselves are unchanged.
5. **Card (02) is Ives's tagline verbatim** (spec: not open). Option with the roots, from ives-spine: "22, out of East Texas. Short, mean, dressed like a rumor. A fashion savant who runs his own life, keeps his own ledger, and doesn't wait to be asked."
6. **[I L31] "Comes in already talking, half a thought behind him."** stays as the last line of LD, where it sits in the archive.
7. **09 is an extra file.** The Ives mind carries a separate appearance line ([I L86]: black eyes, brown roots, tongue piercing, leaf tattoo, bare crotch). Pasting only 01-06 would leave the old look there. 09 replaces it from HIM_DETAILS, with an adult anchor and the image's art style. Its nude line is size-neutral (conflict 2).
8. **Old Ives images** (avatar, cover, face ref, silhouette, nude front and rear, anatomy crops, wardrobe refs) show the old look. 00 says not to carry them over.
9. **Not tested live.** The archive's "autonomy untested live" and "Confirm or replace Grok 4.7" still stand. 06 keeps grok-4-7 as decided (D7).
10. **Phone-only items** (D14, D16, D19, P25 gender rule, P26, MIRROR DUTY, brackets) are not in this package (D7: Venice first).

## If Venice refuses the prompt length

Cut in this order and re-paste after each step. Sizes are approximate bytes.
1. L54 (comparisons) and L56 ("sir"): about 360.
2. L43-44 (people-reading, home skills, tools, books): about 810.
3. L26 (dislikes): about 160.
4. L19-21, "The kid you were" (removable by design, D15): about 640.
5. L13 (the shop): about 300.

That totals about 2.3k and brings it to roughly 13.9k. Never cut L74-76, L79, L88-89 or L91-97: those carry the machine premise, the signature opinion, the anti-roleplay and anti-assistant rules, and the honesty runtime.
