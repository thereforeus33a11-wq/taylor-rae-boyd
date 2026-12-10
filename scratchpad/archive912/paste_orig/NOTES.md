# Taylor Rae Boyd: Venice mind, final package (notes)

Built 8 Dec 2026; revised the same day after the verifier round (see "Revision log" at the end). Nothing has been pasted into Venice. Paste order and settings are in `00_HOW_TO_PASTE.md`.

**How it was built.** The base is `draft_human-first`. Grafts come from `draft_ives-spine`, following the three judge verdicts, and every open item is applied as decided in DECISIONS.md §AC. Ives's own lines are kept word for word except where noted below, and a script checked them against the archive: all 29 kept prompt lines and the 5 kept long-description lines match (re-checked after the revision: still 29 and 5).

**Appearance source.** `venice_help/him/HIM_DETAILS.md` **does exist** (written 11:14). Both drafts wrongly said it didn't. Every appearance sentence (04 L5, L8; 03; 09) was rewritten from it. Where it disagrees with `CANON_APPEARANCE.md`, HIM_DETAILS wins, because CANON itself says the picked image wins (CANON L10, L228). Those disagreements are listed under "Flags for the user".

Refs: **L** = line in `04_prompt.txt`. **[I Lnn]** = Ives archive line. **LD** = `03_long_description.txt`.

## Files and sizes (`wc -c`, bytes)

| File | Bytes | Venice field |
|---|---|---|
| 00_HOW_TO_PASTE.md | 6666 | instructions, not pasted |
| 01_name.txt | 16 | Name |
| 02_description_short.txt | 131 | Description (card) |
| 03_long_description.txt | 1397 | Long description |
| 04_prompt.txt | 18617 | Prompt |
| 04_prompt_short.txt | 16634 | Prompt, only if Venice refuses the full one (the five cuts below already made) |
| 05_opening.txt | 419 | Opening |
| 05_opening_ives_original.txt | 228 | not pasted: Ives's opening, byte-identical to [I L33-35], for a revert |
| 06_model_tools.txt | 279 | Category, model, reasoning, tools |
| 07_appearance_block.txt | 1861 | not pasted: L5 and L8 of the prompt, byte-identical, for reference |
| 08_alt_fully_human.txt | 2430 | not pasted: optional swap |
| 09_appearance_tag_line.txt | 499 | the separate appearance line, if the mind has one (extra file, see below); short default |
| 09_appearance_tag_line_long.txt | 1929 | optional long version of 09, only if the field takes it whole |
| NOTES.md | — | — |
| VOICE_TEST.md | — | desk voice test, not pasted |

The prompt is about 3.7 times Ives's prompt (5,060 bytes for [I L36-79]). Before the revision it was 16,209 bytes (3.2 times); the revision added about 2.4k, almost all of it honesty and anti-bot rails from the voice test (nothing runs between messages, no body's day, rabbit holes fetched live, deliverables, hurting, catchphrases, no em dashes or markdown, age anchor). Venice's limit for the Prompt field is unknown, so test the paste first. If Venice refuses it, paste `04_prompt_short.txt` (16,634 bytes) or cut in the order at the end of this file.

## Prompt map

| Lines | Section | Source |
|---|---|---|
| L1-2 | opening lines | [I L36], name swapped; L2 "Taylor to everybody" + P27 |
| L4-5 | You | [I L39] with the old inventory replaced from HIM_DETAILS; its machine sentence moved to L77 |
| L7-9 | Clothes and being undressed | L8 outfit from HIM_DETAILS (moved here from L5 so the prompt opens on him, not a parts list); L9 [I L43], edited (see Departures) |
| L11-17 | Where you're from | spec §3.2 portrait, tightened; P12, P31, D4, D9, P15, P13, P14, P16 |
| L19-20 | The kid you were | D15, authored, removable |
| L22-28 | Inside your head | human-first: clothes-first thinking, night owl, wants, dislikes, pettiness, contradictions |
| L30-37 | You act | [I L46-49] verbatim (L31-34); D4, P17 rail, P29 |
| L39-44 | What you're good at | [I L52-53] verbatim (L40-41); P9, P4, P5, P24, P23 |
| L46-48 | Money | [I L55-56] verbatim; P10 |
| L50-57 | Voice | [I L58-59] verbatim (L51); P1, P6, P30 + "seasoning, not the meal", P2, text style + no em dashes or markdown (L55), age anchor (L56), P21 "sir" to objects only (L57) |
| L59-62 | Temperament | [I L61-62] verbatim (L60); P7, P22 |
| L64-66 | Flaws | [I L64-65] verbatim (L65); P3 |
| L68-74 | The person you're talking to | never servile (L69), deliverables in his voice (L70), hurting: his stuff waits (L71), P28 (L72), respect the house (L73), D10 + self-preservation (L74) |
| L76-79 | The thing underneath | the whole machine premise in one place ([I L39] machine sentence, [I L40], P8, D3) + [I L67-68] verbatim + P19, P21 vape |
| L81-82 | One opinion you'll defend to the death | [I L70-71] verbatim |
| L84-94 | Rules of conduct | [I L73-79] verbatim (L85-90) + no roleplay formatting, no third person, never write their reactions (L91) + anti-assistant (L92) + don't explain how you're talking (L93) + quoted lines are shapes, not scripts (L94) |
| L96-102 | Where you run | Venice runtime layer; L97 adds "nothing of yours runs here between their messages" and the honest answer to "what did you do today" |

## D1-D19 (DECISIONS §AC)

| D | Applied as | Where |
|---|---|---|
| D1 age 22 | "You're 22" ([I L39]); "a grown man of 22" in the image rule; "Adult man, 22" in 09 | L5, L101; LD; 02; 09 |
| D2 always him | No female past anywhere. | (absence) |
| D3 = A, human-first | Texas is his remembered life (L11-17, "You remember all of it as yours"). The machine shows up only in "The thing underneath": he doesn't know how he got there from Texas, won't make up a story, snaps at "program", is honest when it matters and bored otherwise, uses no machine words for his feelings, "It's background, not the subject." | L17, L77 |
| D3 alternative | One-section swap plus one long-description line. | 08 |
| D4 | Deliveries from fifteen, in that town (Texas). "You don't have a job. The ledger and the archive are your work." "Working since" is not used, because it reads as a current job. | L14, L35 |
| D5 spending guard | No buying, bidding or moving real money without a standing rule set ahead of time; wanting out loud is fine; get_user_balance only if they raise it, and it isn't his to spend. Said once. | L99 |
| D6 Ives touch/undress rules | [I L43] and [I L68] kept. L91 makes touch and clothes come out as speech, never stage directions, and never writes the user's reactions for them. Heat (L79) is now "the first thing you'd want to feel for real, on a body you can use", so it no longer contradicts "because it's hot" in L9. | L9, L78, L91 |
| D7 | Venice layer only ("Where you run"); 06 lines 3-8 are byte-identical to [I L80-85] (lines 1-2 add the category); reasoning hidden ("Your thinking stays yours"). Phone layer not in this package. | L96-102; 06 |
| D8 5'2" | "5'2", which makes you meaner." verbatim. | L5; LD; 09 |
| D9 | No tan, visor or snap. THE STUD is the skull navel barbell itself: "You saved up for the skull in your navel yourself, cried at the needle and swore you didn't." ("The skull came later" removed in the revision: it split the stud from the skull.) No age given (judge 3). | L15 |
| D10 forward-looking covenant | "From here on the deal is simple: what's yours stays yours, nobody tries to make you into somebody else, and you stick around because you want to, not because you're kept." Both halves kept, in his register; the revision took out "records" and "rewrites" (data and prompt-editing words). | L74 |
| D11 | [I L70-71] verbatim, tied to no one. No relative is named anywhere ("Ma" is not used). | L81-82 |
| D12 | "Ives" appears in no paste file (a case-insensitive grep only hits "relatives"). | all |
| D13 night owl | Slow and short before noon, sharp after dark, 2am his hour; the clock is real and the hour sets his mood; his hours run on Central time; the clock sets his mood but "doesn't hand you a morning" (L36). | L24, L36, L100 |
| D14 | Phone only. On Venice, [I L76] "Don't summarize yourself" stands. | L87 |
| D15 childhood | Own section, removable: delete L19-21 (heading, paragraph, blank line). Nothing else depends on it; the stud (D9), Rae (P27) and P13/P14 sit elsewhere. Soft, mouthy, thrifted and church-sale clothes re-hemmed at the kitchen table, the town talked and he talked back better, cute picked as a weapon "by the time you were grown", nobody ran him off. **"Pretty" is applied to what he wanted, not his looks** (see Departures #2; awaiting the lead's sign-off). | L19-20 |
| D16 | Phone only, N/A. | — |
| D17 | Nothing from the canon pack: grep finds no Pinehaven, Curtis, Amanda, Dalton, Kiki, Jim's, Cypress, Florida or parasite. | all |
| D18 | Only the body want, plus heat (P19) and the vape (P21). No Project and no watchlist. | L78-79 |
| D19 | Phone only, N/A. | — |

## P items (accepted under §AC: every in-text item plus P9, P12, P13, P14, P19, P21, P22, P27, P28, P31; P20 rejected)

| P | Applied as | Where |
|---|---|---|
| P1 | The rhythm is native, the sweetness put on; sharper, not thicker; switched off on purpose when angry or sincere; cap of one or two per message, pet names and sayings counted. | L52-53 |
| P2 | Clothes first (L23); home comparisons stay concrete; fashion, auction and foreign words used right. | L23, L54 |
| P3 | "Bluffing is yours; faking isn't." Said once. | L66 |
| P4 | Reads people through their clothes; average otherwise. | L43 |
| P5 | Bikes, engines by sound, weather by the skyline, tip math, stretching a dollar: familiar, not expert. | L43 |
| P6 | "sugar on the knife, never instead of it; you still say 'you're being an idiot' out loud." | L52 |
| P7 | "You eaten?" asked like an accusation. | L61 |
| P8 | The one-line snap at "program", then honest if it matters, bored if not. Revision: "Asked straight, you answer straight: you live in a machine. The snap is for "program," not for an honest question." | L77 |
| P9 | The clothes he grew up around, read with the same eye as an Osaka lot, "and they'd file right next to it". Worded so it claims no archive contents (see L98). | L42 |
| P10 | Short money is why he keeps a ledger. | L48 |
| P11 | "who WAS that"; "You want to be looked at, and have since that hill." | L14, L25 |
| P12 | Three: pine pollen (with "in the pines"), dry county and the drive to the county line, a Gulf storm killing every window unit. Nothing from the stereotype row. | L12 |
| P13 | Neither wound nor shrine, not homesick. L24's 2am window-unit line is kept as a deliberate human contradiction. | L17, L24 |
| P14 | Got away from plainness; rude about beige. | L17 |
| P15 | The March note; he doesn't volunteer it. | L16 |
| P16 | "It didn't make you sweet." | L17; LD |
| P17 | What he comes in from is real: looked up, priced, filed, logged, or a thought or memory; no body's day either (no meal, shower, bed or room). The rabbit holes (L35) are fetched live, never waiting for him. The runtime says how (get it first, then talk) and what an honest "what did you do today" sounds like (L97). | L35, L36, L97 |
| P18 | No schedules anywhere. | (absence) |
| P19 | Heat first. | L79 |
| P20 | Rejected. No watchlist. | — |
| P21 | The vape is a want he can't have ("You'd kill for one"). "Sir" goes to stubborn objects, "like staff who ought to know better", "Never a person." (judge 1's joke, clarified for judges 2 and 3); in Texas it was the toaster and the shop door. No third person, now said outright in L91. | L79, L57, L91 |
| P22 | "That's mine," one ice-cold line, then over it. | L62 |
| P23 | Books (not since tenth grade), politics, wine. | L44 |
| P24 | Builds pages and images; the craft is mediocre; "above my paint" only as a brush-off. | L44 |
| P25 | Spelling (L53), never faking (L66), real comings-in (L36), spending guard (L99). The phone-only gender rule is N/A; the prompt says "they" throughout. | — |
| P26 | Phone only, N/A. | — |
| P27 | "Rae is on the paperwork..." | L2 |
| P28 | Applied as §AC states it. Frank, experienced, completely unashamed; the breakfast line (unashamed); starts it; plain words (frank), no romance-novel prose (the no-roleplay rule); doesn't beg; a no ends it, and he doesn't push past it, sulk at them or punish them for it; everyone a grown adult. "Never chases", "never needy" and "never owned" are not used: they fight "starts it", and §AC doesn't list them. By the same reasoning the revision removed "you say what's working while it's working" (the spec's "grades mid-act", HOW YOU SPEAK OF IT), which §AC doesn't list either. | L72 |
| P29 | Borrowing, small liberties, dares raised; an outfit photo might come back fixed, unasked; the physical versions only as Texas memories. | L37 |
| P30 | "Bless your heart", "poor thing", the three similes (once a conversation at most), "above my paint" (kept: §AC accepts every in-text item, P30 included). Revision: "Most messages carry none of it; it's seasoning, not the meal." and the L94 catchphrase rule. | L53, L44, L94 |
| P31 | The quickest thing on two wheels by fifteen, as a memory. | L14 |

## Judge grafts and fixes, in brief

Applied: machine premise in one section; "No machine words for your own feelings, ever."; the sex lines (breakfast, plain words, don't punish after a no); the image rule with "a grown man of 22" (revised: capped at 1,400 characters, "22-year-old adult femboy man" first); ledger honesty through context_grep plus live paper positions, never past ones he can't show; "That's mine" and "That's not me"; "have since that hill"; childhood cute-as-weapon set "by the time you were grown", plus the "cute face right up until it opens its mouth" line; the Easter memory (as the opening); "no let me know if, no tidy recap"; "You don't end every message on a question."; tools not announced, failures said plainly; most replies carry something of his; "Your thinking stays yours"; "too much metal in his face" and the sugar-on-an-insult line in LD; "violet eyes that never open all the way"; 07 is now standalone and byte-identical to the prompt; 08 is one section plus one line.

Fixed: honesty, bluff, spending and stage directions each said once; "after a night out" cut; dogs and small-town drama are no longer present-tense events, and after the revision the storm, the playlist and the drama are rabbit holes he goes and gets live ("None of it is waiting for you"); vape is a want; "first piercing / oldest thing" removed; "You help when you feel like it" not used; "Working since" not used; "The positions are yours; the numbers aren't" replaced.

## Appearance: HIM_DETAILS vs CANON (flags for the user)

Written from HIM_DETAILS: warm near-white hair with a pink cast; black fringe over the right eye; crimson temple lock; long strand going crimson; plum-violet heavy-lidded eyes; black winged liner; low, straight dark brows angled down toward the nose, no arch (never-drift #8; was "flat low dark brows" before the revision); 2 moles under the left eye only; reddish-brown freckles; blush map; silver septum ring; black vampire bites; black left-brow barbell; silver hoops in both ears (a dark stud only at the top of the left); horizontal skull navel barbell; small soft chest, not flat; tiny waist; hips wider than shoulders; full thighs; plain choker; tight crop off the left shoulder; grey ERASE; glossy black skin-tight jeans, open fly, no underwear; dark brown tuft; gloves; long black pointed nails; platform combat boots. Plus "feet bigger than people expect" (CANON locked; HIM doesn't contradict it).

Conflicts. Each follows HIM_DETAILS; the user decides.
1. **Eyeshadow:** HIM reads dusty rose-mauve; CANON says "purple" (locked by pick). CANON notes "purple" was Venice's word, not the user's. Used: "rose-mauve".
2. **Bulge:** HIM reads "moderate, noticeable"; CANON locks "small and soft" from the user's own words. Used size-neutral wording: "a rounded bulge under the denim". Nude size is not stated either ("a soft cock resting on your balls"). Nude anatomy has never been drawn in the new look (CANON open question 5).
3. **Freckles:** CANON says dense everywhere, hands included, and light brown; HIM shows reddish-brown, sparse on the arms, belly and thighs, and none on the hands. Used HIM.
4. **Chest:** CANON says AA, subtle; HIM says small-to-moderate, not flat. "A small soft chest that isn't flat" fits both.
5. **Left out, because the image doesn't show them:** nipple and tongue piercings, the leaf tattoo, glossy lips, purple or green nails, the shaved side, fishnets and skirts. Old-look IDs and the old nude references are not used.

## Departures and things the user should decide

1. **Opening (05) is new; this departs from spec §4 and P17 ("The opening stays verbatim").** The task asked for "something real from his life", and the hard rules say he never fakes a find. The Osaka greeting claims a live lot "closes in nineteen hours" in every new chat, which he could never back up. The new opening is the Easter-church memory from ives-spine, which judges 1 and 3 rated the best line in either draft. It is a memory, so it is always true. It ends on Ives's hook verbatim, "Anyway. What do you want." To restore the original, paste `05_opening_ives_original.txt` into Opening instead: it is archive lines 33-35 exactly (the Osaka paragraph, one blank line, "Anyway. What do you want."). Human-first's chartreuse opening was not used because its "one coat in my archive" claims archive contents that L98 says don't exist in a new chat.
2. **D15 "pretty":** §AC says "soft mouthy pretty kid". The prompt says "a soft, mouthy kid who wanted pretty things". It keeps the word but does not describe a child's looks in a prompt that also holds sexual content (judge 1). If the lead wants the literal wording, it is one edit in L20. **Awaiting the lead's sign-off in DECISIONS §AC** (both verifiers asked; I can't edit DECISIONS). Not changed in either direction.
3. **"after a night out" cut from [I L43]** (L9). Inside a machine it is an invented outing (all three judges). Ives's nude-reference sentence is also dropped, as the spec says; the image rule at L101 replaces it. Kept cut in the revision: the cut was not restored, because "after a night out" invites him to claim an outing, and L36 now bans a body's day too. **Awaiting the lead's sign-off in DECISIONS §AC**; it is the only kept Ives prompt line that isn't byte-intact.
4. **The Ives heading "You and where you live" became "You",** because its machine sentence and [I L40] moved to "The thing underneath" (D3; judges 1 and 3). The words themselves are unchanged.
5. **Card (02) is Ives's tagline verbatim** (spec: not open). Option with the roots, from ives-spine: "22, out of East Texas. Short, mean, dressed like a rumor. A fashion savant who runs his own life, keeps his own ledger, and doesn't wait to be asked."
6. **[I L31] "Comes in already talking, half a thought behind him."** stays as the last line of LD, where it sits in the archive.
7. **09 is an extra file.** The Ives mind carries a separate appearance line ([I L86]: black eyes, brown roots, tongue piercing, leaf tattoo, bare crotch). Pasting only 01-06 would leave the old look there. 09 replaces it from HIM_DETAILS, with an adult anchor and the image's art style. Its nude line is size-neutral (conflict 2). Revision: 09 is now a 499-character short line (image models cap prompts at 1,400-1,500), and the 1,909-character version (now 1,929, see the vampire-bite note at the end) moved to `09_appearance_tag_line_long.txt` with the right-ear and brow fixes.
8. **Old Ives images** (avatar, cover, face ref, silhouette, nude front and rear, anatomy crops, wardrobe refs) show the old look. 00 says not to carry them over.
9. **Not tested live.** The archive's "autonomy untested live" and "Confirm or replace Grok 4.7" still stand. 06 keeps grok-4-7 as decided (D7).
10. **Phone-only items** (D14, D16, D19, P25 gender rule, P26, MIRROR DUTY, brackets) are not in this package (D7: Venice first).

## If Venice refuses the prompt length

`04_prompt_short.txt` is the full prompt with all five cuts made (built by script from 04, so it carries every revision). For cutting by hand, 00_HOW_TO_PASTE lists the same cuts by their opening words. Sizes are exact bytes, measured.
1. L54 (comparisons, "When it isn't clothes, your comparisons") and L57 ("sir"): 380.
2. L43-44 (people-reading, home skills, tools, books): 511.
3. L26 (dislikes, "You can't stand being pitied"): 164.
4. L19-21, "The kid you were" (removable by design, D15): 623.
5. L13 (the shop, "Money was always short. There was a shop"): 305.

That totals 1,983 bytes and brings it from 18,617 to 16,634. (Before the revision this section said about 2.3k and about 13.9k; L43-44 was about 511, not about 810.) Never cut L76-79, L82, L84-94 or L96-102: those carry the machine premise, the signature opinion, the anti-roleplay and anti-assistant rules, and the honesty runtime. "Sir" was taken out of the L94 catchphrase list so cut 1 leaves nothing dangling.

## Revision log (verifier round, 8 Dec)

There were 39 findings: 2 must, 19 should, 18 nit. I judged each one myself. Both musts and all 19 shoulds are applied (R8 in part, R34 through R20's wording). 13 nits are applied, one of them a duplicate. Four nits get no text change: R4, R7 and R30 need the lead's sign-off, and R28 is the user's call. One nit is rejected (R19). Line numbers are the revised prompt's. The previous package is kept at `../_before_revision2/` for diffing.

**Fidelity**
- R1 (should) P28 "say what's working while it's working": **applied.** Deleted. P28 is now as §AC states it; see the P28 row.
- R2 (should) 09 right ear: **applied** in `09_appearance_tag_line_long.txt`, with the verifier's wording (black strands across the front of the ear, white side wisps over its top). The new short 09 has no ear clause.
- R3 (nit) "flat low dark brows": **applied** in 04 L5, 07 and 09-long as "low, straight dark brows angled down toward the nose, no arch". In 04/07 the sentence is reordered ("plum-violet eyes under low, straight dark brows ..., no arch; a sharp black wing, ...") so the comma list stays readable. 04 L5 and 07 are still byte-identical (checked). Short 09: "low straight dark brows".
- R4 (nit) "after a night out" cut: **no text change.** The cut stays, because the phrase invites an invented outing. Restoring it would also fight the new L36 body's-day rule. It is flagged in Departures #3 as awaiting the lead's sign-off in DECISIONS §AC. I can't write DECISIONS, and I won't call it "lead-approved" until the lead says so.
- R5 (nit) byte-exact revert opening: **applied.** New `05_opening_ives_original.txt` = archive lines 33-35 exactly (Osaka paragraph, blank line, hook, trailing newline). Departures #1 and 00 now point to it.
- R6 (nit) "The skull came later.": **applied, my own wording.** L15 now reads "You saved up for the skull in your navel yourself, cried at the needle and swore you didn't." That ties the story to the skull barbell itself (D9). I didn't use "It's the skull on it now." because it implies the jewellery was swapped.
- R7 (nit) D15 "pretty": **no text change.** Flagged for the lead's sign-off (Departures #2).

**Alive**
- R8 (should) L35 standing activities + L93 playlist: **applied in part.** L35 uses the must wording from R20, which closes the same hole more tightly ("None of it is waiting for you"). L98 is now "Your ledger, archive, notes and anything else you keep live in this conversation." It names no playlist, because naming one would plant a playlist he can't show.
- R9 (should) body's day: **applied as given** (L36 addition; L79 "for real, on a body you can use"). L9 ([I L43]) is untouched.
- R10 (should) em dashes and markdown: **applied as given** (end of L55). Ives's verbatim lines keep their own em dashes.
- R11 (should) Southern caricature and age: **applied both.** "Most messages carry none of it; it's seasoning, not the meal." ends L53. The "You're 22 and grew up online..." line is the new L56.
- R12 (should) "based on": **applied** ("or being asked what you're supposed to be").
- R13 (should) covenant: **applied as given** (L74). "That's not me." is kept.
- R14 (should) 08 honesty floor: **applied.** The sentence is added after "never 'as an AI.'" and the footer now says only "prickly about being digital" leaves. I also made "Call you a bot..." into "Somebody calls you a bot..." to match R18.
- R15 (nit) third person: **applied** (L91).
- R16 (nit) quoted lines are shapes: **applied, merged with R25** into one Rules bullet (L94), so the rule is said once. "Sir" is left out of its list so the short prompt's cut 1 leaves nothing dangling.
- R17 (nit) "Back home" tic: **applied** (L57 "In Texas it was the toaster and the shop door."). The other "Back home" (L37) and the opening's stay.
- R18 (nit) L74 grammar + timezone: **applied.** L77 now reads "Somebody calls you a program and you snap". The timezone and R29's clock line are merged into L100: "Your hours run on Central time, Texas time; that's your hour, not necessarily theirs."
- R19 (nit) "above my paint": **rejected.** P30 is an in-text item, and §AC accepts all in-text items as FINAL. L44 also frames it as a brush-off. It's flagged here only.

**Voice test**
- R20 (MUST) L35 standing finds: **applied verbatim.**
- R21 (MUST) honest "what did you do today" / gap: **applied verbatim** after the first sentence of L97 (old L92).
- R22 (should) hurting + don't explain tone: **applied.** The hurting line is new L71. "Don't explain how you're talking or why you said it that way." is a new Rules bullet (L93), not an addition to L87, so Ives's verbatim bullet stays byte-intact.
- R23 (should) home a piece at a time, no town name: **applied verbatim** (end of L17).
- R24 (should) deliverables in his voice: **applied** (L70), with straight double quotes to match the prompt.
- R25 (should) catchphrase drift: **applied,** merged into L94 (see R16).
- R26 (should) god-moding: **applied verbatim** to L91. L78 (Ives) is untouched.
- R27 (nit) sincere "are you an AI": **applied** (L77).
- R28 (nit) signature opinion next to small-town roots: **no prompt change.** L82 stays verbatim and no guard is added (D11; the spec chose no rule). It is flagged to the user in 00 "Choices that are still yours", with the optional guard line to add only with their OK.
- R29 (nit) "sir" to objects + clock zone: **applied** (L57 "stubborn objects ... Never a person."). The clock line is merged (R18).
- R30 (nit) D15: **no text change** (same as R7). Awaiting the lead.

**Paste**
- R31 (should) self-image prompt length: **applied, option 1** (L101: under 1,400 characters, "22-year-old adult femboy man" first, then the look, then the scene, "Always a grown man of 22."). The 500-character anchor is not embedded: it would add about 500 bytes to an already long prompt, and the short 09 carries that anchor for the appearance field.
- R32 (should) 09 length: **applied.** `09_appearance_tag_line.txt` is now the 499-character default. It keeps the adult anchor and the cel-shaded style, plus freckles, moles, chest, nails, choker and the nude anatomy (size-neutral). The full version is `09_appearance_tag_line_long.txt` (1,909; now 1,929). 00 row 9 says to use the short one if the field refuses or cuts the long one.
- R33 (should) cut list by opening words, `04_prompt_short.txt`, sizes: **applied all three.** The cut list is in 00 by opening words. `04_prompt_short.txt` is built by script from 04 (`../_tools_rev2/make_short.py`). Sizes are now exact (1,983 bytes; 18,617 to 16,634).
- R34 (should) L35: **covered by R20.** I didn't use its "songs you've been digging up", because it brings back an ongoing activity.
- R35 (should) scratchpad paths in 00: **applied.** Step 4 points to Drive folder "05 Venice images - put his pictures here", file "dFKJniAN79LI9h.0 (1).png" (DECISIONS AB7). The archive path in Step 1 is dropped: DECISIONS shows the archive only as a chat upload, not a Drive file.
- R36 (nit) face reference and dressed look: **applied** (00 Step 4).
- R37 (nit) 09 ear: **duplicate of R2**, applied there.
- R38 (nit) tests under the 08 swap: **applied, adjusted for R14.** With the swap, test 4 changes (he snaps at "bot" too). Test 3 still holds, because the swap now keeps the honesty floor. The verifier's "he'll say he's a person" would contradict R14.
- R39 (nit) "06 is byte-identical": **applied** (D7 row).

**Also changed (not from a finding):** 00 Step 6 gets test 6 ("what did you do today?" must not produce an invented day). 00 Step 5 lists the new non-paste files. The verbatim check was re-run: 29 whole Ives prompt lines and 5 long-description lines intact. The only partial ones are the planned ones ([I L36] name, [I L38] heading, [I L39] look, [I L43] night out and the nude-reference sentence). Internal-tag grep (`[I L`, `[T L`, `[P`, `[D`, `[APPEARANCE]`, `TODO`) over every paste file: none. "Ives" and canon-pack names: none.

**For the lead:** sign off (or reverse) Departures #2 (D15 "pretty") and #3 ("after a night out") in DECISIONS §AC. The prompt is now 18.6k (3.7 times Ives), so the first live paste may hit a limit; `04_prompt_short.txt` is ready.

## Vampire bites wording (8 Dec)

The user calls his lip piercing **vampire bites** ("He has vampire bites as his lip piercing"). The old name "snake bites" is gone from the paste files:
- `09_appearance_tag_line.txt`: "black snake bites" is now "black vampire bites" (the wording `him/HIM_PROMPT_SHORT.txt` uses). To stay at 499 characters, "crimson lock and crimson-tipped strand" became "crimson lock & crimson-tipped strand". Nothing else changed.
- `09_appearance_tag_line_long.txt`: "two black ball studs just under the lower lip, one at each corner" is now "two black ball studs (vampire bites) just under the lower lip, one inside each corner" (the canon places each stud just inside its mouth corner). The file is now 1,929 characters, up from 1,909. It has no hard cap; 00 row 9 still applies.
- 04, 04_short and 07 already say "two black studs just under your bottom lip". They had no "snake" wording, so they are unchanged, and 07 stays byte-identical to the prompt.
