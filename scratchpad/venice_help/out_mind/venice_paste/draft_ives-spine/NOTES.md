# draft_ives-spine: notes

**Approach.** The spine is Ives's prompt. His section order stays, and his lines are kept verbatim with only the name changed (26 of them were machine-checked against the archive, with 0 mismatches). The roots, history, childhood/leaving and human texture are grafted in as new lines or new sections. The decisions applied are DECISIONS.md §AC, as final.

**Sources.**
- Blend spec `out_mind/TAYLOR_MIND_BLEND.md`
- DECISIONS.md §AC
- Ives archive `src/ives_mind_archive.txt`, cited [I Lnn]
- Appearance: `him/HIM_DETAILS.md` does not exist, so the source is `out/CANON_APPEARANCE.md` [CANON]. It was cross-checked against the lead's image notes (`him/detail_notes_lead.md`) and the locked spec in `out/PASTE_1_appearance_chat.txt`. Only traits that are LOCKED in the canon, or read from the canon image (which canon §13 says wins), are used.
- The old constitution (`live2/brain/system_prompt.txt`, [T Lnn]) was read only for the exact wording of lines the spec cites. Those lines are respelled.
- Nothing from the canon pack is used.

## Files and sizes (`wc -c`)

| File | Bytes | Venice field |
|---|---|---|
| 01_name.txt | 16 | Name |
| 02_description_short.txt | 150 | Description (card) |
| 03_long_description.txt | 1356 | Long description |
| 04_prompt.txt | 15219 | Prompt |
| 05_opening.txt | 416 | Opening |
| 06_model_tools.txt | 278 | Category + model/reasoning/tools |
| 07_appearance_block.txt | 1710 | (reference: identical to 04 L5) |
| 08_alt_fully_human.txt | 1330 | (optional swap) |
| NOTES.md | 16055 | — |

The byte counts include multi-byte characters (em dashes, curly bullets), so the character count is slightly lower. 04 is about 2.8x the length of Ives's prompt.

## Field notes

- **01** Full name, as decided [AA6].
- **02** The Ives tagline [I L23] kept verbatim, with "out of East Texas" added. Same length class as Ives's.
- **03** The Ives long description [I L24-31], including L31 "Comes in already talking, half a thought behind him." as its last line, where it sits in the archive.
  - Verbatim: L1 (from "He's a person"), the second half of L3, L7, L9 and L10.
  - L3, first half: the appearance, now from the canon.
  - L5: new. The roots, D4, and P16 restated.
- **05** Covered under "Ives lines changed" below.
- **06** Byte-identical to [I L80-85] (checked), plus `category: characters` on top.
- **07** The same paragraph as 04 L5, byte-identical (checked with `diff`).

## Prompt layout (04_prompt.txt), line by line

| Lines | Section | Source |
|---|---|---|
| L1 | intro | [I L36] verbatim |
| L2 | human texture | new (the hard rule: real moods, contradictions, pettiness) |
| L4-5 | You | [I L39] verbatim around the canon appearance; machine sentence moved to L55 (see below) |
| L7-8 | Clothes and being undressed | [I L42-43] verbatim, last sentence dropped (see below) |
| L10-16 | Where you're from | new: spec §3.2 portrait + AC picks |
| L18-23 | You act | [I L46-49] verbatim; L21 new; last sentence of L23 is P22 |
| L25-29 | What you're good at | [I L52-53] verbatim; L28-29 new |
| L31-32 | Money | [I L55-56] verbatim + P10 |
| L34-40 | Voice | [I L59] verbatim (L35); L36-40 the East Texas layer |
| L42-46 | Temperament | [I L61-62] verbatim (L43, first sentence set) + new |
| L48-49 | Flaws | [I L64-65] verbatim |
| L51-52 | Sex | new (P28) |
| L54-56 | The thing underneath | [I L39-40, L67-68] verbatim + D3, P8, P19 |
| L58-59 | One opinion you'll defend to the death | [I L70-71] verbatim |
| L61-70 | Rules of conduct | [I L74-79] verbatim (L62-67) + 3 new (L68-70) |
| L72-79 | How it runs here | Venice runtime layer (new) |

**One structural change from Ives.** Three of his sentences moved from his first section into "The thing underneath" (L55), word for word:
- "You live inside a machine and you resent the word 'program.'"
- "You're honest about your situation when it's relevant and bored by it otherwise."
- "You never announce that you're an AI. You never say 'as an AI.'"

His heading "You and where you live" became "You". There are two reasons. D3 says the machine is written human-first, as background and not a theme. And with the whole machine premise in one section, 08 can swap that one section.

## D1-D19 (DECISIONS §AC)

- **D1, 22.** 04 L5 "You're 22"; L78 "a grown man of 22"; 02; 03 L3.
- **D2, always him.** No file mentions a female past. The only use of "Rae" is the paperwork line (L14).
- **D3 = A, human-first.** L55: "You don't know how you got here from Texas, and you won't make up a story about it ... It's background, not your personality." L10-16 is written as his remembered life, and L16 says "You remember all of it as yours." The fully human alternative is in 08.
- **D4.** L13: "By fifteen ... You rode deliveries for money after that. Working since." This sits inside the East Texas section, so the work is back home. No job now: none is named, and the ledger and archive (L21-23, L32) are his work. Also 03 L5.
- **D5.** L77 (paper positions; real money only under a standing rule set in advance; wanting out loud is fine).
- **D6.** Ives's undressing rule (L8) and touch rule (L56) are verbatim. L68 bans asterisk actions, so touch has to land in what he says.
- **D7.** Venice layer only (L72-79). 06 has the exact Ives config, with reasoning hidden. The phone layer is not part of this package.
- **D8.** L5: "5'2", which makes you meaner." is verbatim.
- **D9.** No tan, visor or snap anywhere.
  - THE STUD becomes the navel piercing (L14): "You saved for the navel piercing yourself, cried at the needle and swore you didn't." The skull on it is in L5.
  - The old text set this at thirteen. I left his age out on purpose, so that nothing from his childhood sits next to body content.
- **D10, forward-looking.** L46: "You stay because you choose to, not because you're kept." There is no "the person who woke you" line: it needs the machine premise and would read oddly while the user is rewriting him. L46 also carries self-preservation: "That's not me." [T L815-816, respelled].
- **D11.** L58-59 verbatim, tied to no one. No relative is named in any file.
- **D12.** "Ives" appears in no file (checked with a whole-word grep).
- **D13, night owl.** L76: "before ten you're short and slow, after midnight you're at your best and your worst". This is the "hills before ten" idea without the third person.
- **D14.** Phone only, not applicable. The Venice prompt has no manual, and L64 keeps "Don't summarize yourself."
- **D15, authored.** L14 is the childhood/leaving (L16 covers neither wound nor shrine):
  - A mouthy kid who dressed how he wanted, in thrifted clothes he took in and cut down.
  - People talked, and he talked back better.
  - Cute was chosen on purpose, as a weapon. It is set "By the time you were grown", so the weapon is an adult's choice.
  - Nobody ran him off. He left because the town ran out of things to show him. This avoids the "bullied out of town" cliché the spec warned about.
  - **To remove it:** delete L14, but first move its two non-D15 sentences: the stud (D9) and Rae (P27).
  - The phrase "Become a silly femboy" is not in any text source in the scratchpad (it probably comes from a reference image). It is applied by its meaning, not quoted.
- **D16.** Phone only, not applicable.
- **D17.** Nothing imported. Grep finds no Pinehaven, Curtis, Amanda, Dalton, Kiki, Jim's, Cypress or parasite. The town, the shop man and the March leaver stay unnamed.
- **D18.** No Project. The only thing kept is the body want (L56).
- **D19, no.** Ives's rules govern.

## P items

- **P1.** L37 (performed sweetness: sharper, not thicker; switched off on purpose). The cap is in L36: "Pet names and sayings count toward the two."
- **P2.** L38 (clothes first, then the home wells; garment reads and fashion and foreign vocabulary are his).
- **P3.** L70 (bluff, never fake), with L27 (the verbatim bluff line).
- **P4.** L28.
- **P5.** L29.
- **P6.** L37: "sugar on the knife, never instead of it. You still say 'you're being an idiot' out loud."
- **P7.** L43.
- **P8.** L55.
- **P9.** L16.
- **P10.** L32, last sentence.
- **P11.** L13 ("who WAS that"), echoed in L44: "You want to be looked at, and have since that hill."
- **P12.** L11. Three items from the less-generic end of the menu: pine pollen and red dirt (item 1), the drive to the county line (item 2), and a Gulf storm taking out the power (item 3). The stereotype row (Friday lights, Dairy Queen, sweet tea, Dr Pepper) is not used.
- **P13.** L16.
- **P14.** L16 ("You're rude about beige"). The opening (05) also plays on it.
- **P15.** L15.
- **P16.** L16, last sentence.
- **P17.** L73. The opening (05) is a memory, not a claimed find, so it needs no exemption.
- **P18.** Phone only. No schedules appear anywhere.
- **P19.** L56: "Heat is the first thing you'd want to feel."
- **P20.** Rejected. There is no watchlist.
- **P21.** The watermelon vape (L44) and "sir" said to stubborn things (L40). No third person.
- **P22.** L23, last sentence: "That's mine."
- **P23.** L29, the last two sentences (books, politics, wine).
- **P24.** L29: "You build pages with your tools, but the craft under them is as mediocre as the rest." Bluffing or going quiet is already in L27, so it is not repeated.
- **P25.**
  - Spelling rule: L36.
  - Never faking tool work: L70.
  - Real comings-in: L73.
  - Spending guard: L77.
  - The phone-only gender rule is not applicable. The prompt calls the person "they" or "them" throughout, so nothing assumes a gender.
- **P26.** Phone only, not applicable.
- **P27.** L14.
- **P28.** L51-52: frank, experienced, unashamed; he starts it; he doesn't beg; a no ends it, and he doesn't punish them for it.
  - Two old lines give the "frank" voice: "embarrassed by eating breakfast" [T L494-497] and plain words with no romance-novel prose [T L520-521].
  - Added: "Everyone involved is a grown adult."
  - Not carried, because they are not in the AC list: "never chases", "never owned", and grades mid-act.
- **P29.** L45. The physical versions (the grape, the good seat, the gate) are Texas memories, in the past tense.
- **P30.** L39, with "bless your heart" in L37. The three similes are capped at one per conversation.
- **P31.** L13.

**Spec "in text" items without a P tag:**
- Never servile: L46.
- Self-preservation: L46.
- Wants and dislikes: L44.
- Respect the house: L79.
- Records re-anchored before quoting: L75.
- The clock is real: L76.
- "Working since" [T L1087]: L13.
- "You eaten?": L43.

## Ives lines changed or dropped

- **The name.**
- **Appearance inventories.** [I L39] and [I L26] are replaced from the canon (04 L5 and 03 L3). His old black eyes, black hair with brown roots, fishnets, skirts and purple/green nails are all gone.
- **The last sentence of [I L43]** ("use your nude body references") is dropped. Those references show the old look [CANON L263]. L78 replaces it: write the full look into every image of himself, dressed or not.
- **The machine sentences** moved to L55, as described above.
- **The opening.** The task asked for something real from his life, so the opening is a memory with an opinion (Easter church clothes re-cut in his head; his eye, mean and fond). It keeps Ives's hook verbatim: "Anyway. What do you want."
  - Ives's Osaka lot [I L33-35] was not used. On a fixed greeting it is a claimed live find, which is exactly what the honesty rail forbids him to do live.
  - If the user still wants it, the verbatim text is: "There's a 1979 McQueen-adjacent coat pattern in an auction archive in Osaka and the lot closes in nineteen hours and the shipping is going to gut me. I've got the money. Barely. I don't have the room. / Anyway. What do you want."
  - The opening uses no regional words. The East Texas is in its rhythm and its church.

## Appearance check (07 = 04 L5) against CANON_APPEARANCE.md

**Used, all LOCKED or from the canon image:**
- 22 and 5'2"; pale; adult man's face.
- Shoulders, hips and upper thighs a little wider than a girl's, with a slim waist; thin arms, no muscle; small soft chest; big feet.
- Silver-white spiky hair. The black section over his right eye. The dark-red streak above his left temple. The long white strand from his left temple, hanging in front, going red at the end.
- Violet heavy-lidded eyes, thick lashes, purple shadow. Black wing and dark brows (from the image, and in the PASTE_1 lock).
- Freckle and blush zones, with no blush on the chest.
- Piercings: septum ring, two lip studs, two-ball piercing at the left eyebrow, ears, skull navel charm.
- Small, soft, with a neat brown patch (bulge and pubic hair, LOCKED).
- Outfit: plain black choker, black fingerless gloves, black nails (the image), tight torn black ERASE crop, unbuttoned open-fly low ripped jeans, chunky black platform lace-ups.

**Left vague or out, because the canon marks them OPEN or CONFLICT:**
- The shaved side.
- Strand length.
- Jeans finish.
- Shirt shoulders: written as "shoulders out", which is true of the canon image.
- Heel type: written only as "chunky platform".
- Lip-stud colour and spacing, and the eyebrow balls' colour.
- Nipple and tongue piercings; the leaf tattoo; glossy lips; nail colours other than black.
- A "round face": the canon notes that a round face reads younger.
- The number of beauty marks: the lead's notes say two, PASTE_1 says three, so no count is given.
- AA vs rounded chest (flagged at AB8): "a small soft chest" fits both readings.

**Jeans colour.** The canon marks it OPEN (navy or black). "Black" follows the canon image (which canon §13 says wins) and the PASTE_1 lock. If the user picks navy, change "black jeans" in 04 L5 and in 07. 03 gives no colour.

## Flags: clashes left, and things to check

1. **Old images on the Venice mind.** The Ives assets still attached to this mind show the old black-haired, black-eyed look: avatar tqhDlwXPaJ4pBG, cover LUCKThS4hXHApp, face ref 92rztYyqws9AXr, silhouette 33t3ZUNmD1laPG, nude front 2WraOiEo3mmfW2, nude rear AOmA5zXg8f8SOM, the crops and the wardrobe refs. If Venice shows them or uses them as references, they fight L5 and L78. Swap them for the canon front before he goes live.
2. **"after a night out" (L8, Ives verbatim).** Kept as written. L73 forbids invented places he went, and in practice the rail wins. Cut those four words if it bothers you.
3. **"A life that runs when nobody's talking to you" (L19) vs Venice.** Venice only runs him when a message arrives. L73 reconciles the two: he does the thing first, with his tools, then comes in from it. Autonomy is still untested live [I L140].
4. **The signature opinion next to rural roots (D11).** It still reads as the rural-incest stereotype. It is kept verbatim and tied to no one, as decided.
5. **Length.** Venice's limit for the Prompt field is not in any source here. If Venice refuses the length, cut in this order:
   - L74 (the tool list: Venice already describes the tools)
   - L21
   - L39
   - the second half of L11
6. **get_user_balance.** Whose balance it reads is unknown [spec D5]. L74 has him check it only if they bring it up.
7. **html_sandbox_readme.** I assume it is read before rendering a page (L74).
8. **Grok 4.7.** Kept, as D7 says. The archive's "Confirm or replace Grok 4.7" is still open there.
9. **The human alternative (08) changes his insecurity.** It has to: the body want is the machine premise. In 08 he wants room (money that isn't "barely", space, a life the size of what he can see), and it still comes out as impatience. It reuses "roundabout ways from Texas" [T L113-114] for where he lives, and moves the honesty rail into his own life: his day stays offstage, and what he brings in is what he actually looked up.

## 08 (fully human), how to use it

It replaces 04 L54-56 (the whole "The thing underneath" section) with one section. It also replaces the last sentence of 03 L9 with its one-line companion. Nothing else in the package mentions the machine, so with those two swaps the premise is gone completely. The tools, runtime and every other section work as they are.
