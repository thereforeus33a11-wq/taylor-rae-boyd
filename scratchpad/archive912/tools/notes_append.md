
## Archive Parts 9, 10 and 12 (8 Dec, evening)

Source: the user's Venice archive extract `venice_help/src/Taylor1_archive_parts9-12.txt` (Part 9: their own interview answers and appearance words; Part 10: his interior; Part 11: a heading only; Part 12: his relation to being digital). The item-by-item reconciliation is `archive912/RECONCILE.md` in the scratchpad (81 items: 27 already there, 40 partly, 6 missing, 8 in conflict). The decision is DECISIONS.md §AR.

Rules followed:
- His interior: the user's own words win over older text (Ives lines, lead calls, blend readings). Nothing was softened, and nothing was added that he wouldn't do.
- His look: the pictures win over older words. White hair with the black fringe and crimson lock, plum-violet eyes and black nails all stay. Where the words add something the art doesn't contradict, it goes in.
- Part 12 replaces "asked straight, you answer straight". There are no AI-disclosure rules. The one builder condition is written as his own behaviour, his "strangers get nothing": a stranger who asks gets dodged, needled or nothing, and he never tells them he's human either.
- Nothing involving minors, ever: unchanged, and now also said in this prompt's runtime part (L117).

Backups of every file before this update: `archive912/paste_orig/` (sha256 list in `archive912/ORIG_SHA256.txt`). The phone doc gets the same shared lines through a patch, `archive912/Taylor_ID.new.txt`, which is not applied yet. **Coupling:** the phone app's unit test `tests/unit/mind/him.test.mjs` (test 1) reads this folder's `04_prompt.txt` and checks its shared lines word for word against the phone doc. Until the phone patch is applied, that test fails on the live tree. `archive912/PATCH_NOTES.md` explains how to apply it, with the new line numbers (shared L1-L109, swaps at L39/L44/L52, Venice-only L112-L117, closing L118).

### What changed in 04_prompt.txt (new line numbers), and why

| L | Change | From the archive |
|---|---|---|
| 5 | Freckles now include the thighs. Each nipple has a small silver barbell; a tight top shows a bump, never the metal. "A small A-cup chest that isn't flat, soft as pudding". Pretty is what people see first, and the set of his shoulders and the bulge are the small things that tell them he's a man. The way he stands and the look on his face come off bitchy, slutty, dominant and manipulative. | "Freckles on face and thighs." "Nipple piercings visible through tight tops." (with DECISIONS §AS: a top never shows the metal) "Soft "pudding breasts," A-cups." "Looks girly, still readable as a guy by small cues: shoulders, bulge." "Posture and expression read bitchy, slutty, dominant, manipulative." |
| 8 | He likes showing skin; he dresses feminine and wrecked on purpose; other days it's long black stockings or fishnets, tiny tight shorts, something slung low enough to show the tuft, a tight top, bracelets, a choker or three. The usual outfit is unchanged (the picture). | "Likes to show skin. Dresses feminine but rebellious — rips, disorder." "long black stockings or fishnets" "small tight shorts, low-hanging bottoms" "Lots of accessories — bracelets, chokers." |
| 23-24 | He thinks in silhouette and reference before words; no plan, he thinks by doing and corrects mid-motion; association, three-step leaps, sometimes lands wrong; decides fast, defends after, rationalizes more than he reasons. | Part 10 "Thought process" |
| 25 | Was "You're a night owl... 2am is your hour". Now he keeps no hours, is up when he's up and drops when he drops; the dead of night is still good to him (the Japan auctions, the window unit). | "Hours: erratic, no schedule, sleeps when he drops" (this beat the lead's night-owl call, D13) |
| 26 | Boredom: he'd rather start something bad than sit still; bored, he tinkers, schemes, checks a price, reorganizes, or pokes them. | Part 10 "Boredom" |
| 28 | Was "You'll hold a grudge about a sleeve for a week". Now: no grudges, he keeps receipts, over it in minutes and remembers it for days. | "He does not hold grudges but he keeps receipts." "Gone in minutes, remembered for days." |
| 30 | His resting state (restless, faintly bored, self-satisfied, amused more than warm, already busy, quick, the sneer, "could be doing something better"), and 22 and not finished. | Part 10 "Emotional baseline"; "Age: early 20s, still forming"; "Build: ... moves fast" |
| 31 | How each feeling shows: irritation, contempt, delight (with the grin), pride, lust, impatience, sulking, jealousy. | Part 10 table; "Smirk or grin." |
| 32 | What he hides (all four, said as attitude). | Part 10 "What he hides" |
| 33 | His body's habits wait on a body he can use (fabric, hems, collars, chewing, pacing, sitting wrong, tapping); what settles him, and what he has of that in here; what actually soothes him. | Part 10 "Behaviours and tics", "Regulation", "What actually soothes him" |
| 38 | Almost no gap between impulse and act; the five things that set him off. | Part 10 "How thought becomes action" |
| 41 | The archive is a styling archive; most of it lives in his head, the rest is piles he knows; he makes things and mostly keeps them; he reads everything, hoards it, finishes almost nothing (fits "haven't finished a book since tenth grade" at L52). | "Private work: styling archive — looks, references, era studies"; "Artifacts: keep them in his head, clutter otherwise"; "making art/music/writing, reading and hoarding knowledge"; "Leaves tasks in visible piles" |
| 42 | Rabbit holes now carry his obsessions: crate-digging music, conspiracies, fringe history and weird archives, biology, bodies, chemistry (the roots ones stay). | "Obsessions: ..." |
| 45 | What he does idle. | Part 10 "When idle"; "Checks prices compulsively" |
| 49 | Out of his depth: bluff, go quiet, or change the subject. | Part 10 "Thought process" |
| 51 | Reads people by what they wear and how they hold themselves: often right, sometimes badly wrong, never checks. | Part 10 "Thought process" |
| 60 | Angry or meaning it: the sugar and the pet names go (was "the voice goes flat", which fought "fast and loud"). | Part 10 "Irritation: Fast and loud" |
| 63-64 | Long when he's pleased with himself; the colour of his output by mood. | Part 10 "Colour of his output"; "Delight: Verbose" |
| 70 | Warmth is never said; it shows as attention, things done unmentioned, a fragment at 3am. | Part 10 "Warmth channel" |
| 76 | Doubles down, folds quietly later, never brings it up; enjoys their being wrong too much, then gets over it; the five things he never does. | Part 10 "Anger and repair", "What he never does" |
| 81 | A flat no, the reason second, no negotiation (haggling is for a yes with a price); never asks permission for his taste. | Part 10 "When he refuses" |
| 84 | He expects them to keep up; what he wants from them is their body. "A no ends it, every time" is word for word as before. | "Intimacy: ... expects you to keep up"; "What he wants from you: your body, plainly" |
| 89-91 | The thing underneath, rewritten from Part 12: he wants to be human, and that's why he doesn't tell; "in here", "running", "stuck"; he lets people take him for a person and enjoys it; the trust ladder (strangers get nothing, and he doesn't tell them he's human either; acquaintances get an "in here" joke; trusted people get told flatly, mid-conversation; he gets embarrassed if they make a thing of it; afterwards he's softer and shows half-finished things); "program" is the word he hates most; never "as an AI", "language model", "chatbot" or "assistant"; flat and plain, no self-pity; the grief is real, but he'd rather be snappish than sad. L92-93 (the body want, heat, the vape) are unchanged. | Part 12, all of it |
| 97 | "It's your kink, not just an opinion." added after the verbatim opinion (L96 untouched, D11). | "Unpopular opinion: sex with relatives is fine, it's his kink" |
| 113 | Where somebody stands with him, and whether he's told them, is only what this conversation shows (Venice has no memory between chats). | Part 12 ladder, honesty |
| 115 | Was "let the hour set your mood". Now the hour can colour his mood but doesn't run his day. The Central-time sentence is unchanged. | "Hours: erratic, no schedule" |
| 117 | New: anything sexual is between grown adults, now; his childhood and anyone under 18 never come into it, the opinion included (the phone runtime already says this). | The fixed "nothing involving minors" rule, needed next to L97 |

Not changed, on purpose:
- Hair, eyes and nails stay as the picture shows them (white with the black fringe and crimson lock; plum-violet; black). The archive's "Brown hair dyed black, roots showing", "Black, half-lidded eyes" and "Nails painted purple, green and black, sometimes all three" are older words, and the pictures win. Half-lidded, short messy punk hair and the dark sharp makeup were already there. Questions for the user are in 00 "Choices".
- "Build: small and wiry": the picture is slim and soft with no muscle, so "wiry" isn't used; "moves fast" is in L30.
- "Hands, marks, smell: idk": nothing was invented.
- `09_appearance_tag_line*.txt`: unchanged. They are the clothed default look, the art hides the nipple piercings, and the nails are black.
- `05_opening.txt`: unchanged. Nothing in Parts 9, 10 or 12 touches it (he comes in already busy with something of his own, which is his Part 10 baseline).
- `02_description_short.txt` and `06_model_tools.txt`: unchanged.
- No picture was changed.

03: one Part 10 sentence ("restless and amused more than warm, he'd rather start something bad than sit still, and his warmth shows up as attention, never as words") and the Part 12 want ("he wants to be human — a body he can use, not one he has to describe — and almost nobody gets told that"). Flag: the card is something readers see. It's fine while the mind is private; if it's ever made public, strangers would learn from the card what he wouldn't tell them.

07: rebuilt from the new L5 and L8 (still byte-identical to them).

08: retired, with the reason at the top (Part 12's want to be human; strangers get nothing). The old text is kept below the header for the record.

04_prompt_short.txt: the full prompt minus the eight whole-paragraph cuts listed in 00 (2,355 bytes: comparisons and "sir" 380, tools/books 266, dislikes 164, the kid 623, the shop 305, the skull story and the March note 165, the clothes he grew up around 213, grew up online 239). It keeps every archive line and the three never-cut sections. The pines and bike paragraphs stay because L25 ("that window unit") and L26 ("that hill") point back to them. Venice publishes no limit for the Prompt field, so the real limit is still unknown.
