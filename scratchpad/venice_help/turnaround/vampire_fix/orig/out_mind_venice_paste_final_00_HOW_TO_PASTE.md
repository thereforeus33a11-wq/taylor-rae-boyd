# How to put Taylor into Venice

Every file named here is in this folder. For each one, open it, select everything, copy it and paste it into the field named. Paste each file whole and change nothing inside it.

## Step 1. Keep Ives as a backup

- **Do not delete the Ives mind and do not paste over it.** It is your backup.
- The easiest way is to create a **new** mind for Taylor and leave Ives exactly as it is.
- If you would rather turn Ives into Taylor, make a copy of Ives first (duplicate it, if Venice offers that). I also kept a copy of Ives's full text from the archive you sent, so it can always be rebuilt.

## Step 2. Fill the fields, in this order

| # | Venice field | What to paste |
|---|---|---|
| 1 | Name | `01_name.txt` |
| 2 | Category | Pick **characters** from the list. There is nothing to paste. |
| 3 | Description (the short card) | `02_description_short.txt` |
| 4 | Long description | `03_long_description.txt` |
| 5 | Prompt | `04_prompt.txt`, the whole file. His look is already inside it. |
| 6 | Opening (first message) | `05_opening.txt` |
| 7 | Model and reasoning | See Step 3 |
| 8 | Tools | See Step 3 |
| 9 | The separate appearance line, **only if the mind has one** | `09_appearance_tag_line.txt` (short, 499 characters) |

About row 9: in Ives, that line starts "Pale, heavily freckled on face, hips and thighs. Black eyes..." If you leave it, the old black-haired, black-eyed look stays in the mind. If your new mind has no such field, skip it. The short version is the default because image models cap prompts at about 1,400-1,500 characters. A fuller version is in `09_appearance_tag_line_long.txt` (about 1,900 characters). Use it only if the field takes it whole. If the field refuses it or cuts it off, use the short one.

## Step 3. Model, reasoning and tools (same as Ives; written out in `06_model_tools.txt`)

- Model: **grok-4-7**
- Reasoning: **adaptive**
- Hide reasoning: **on**
- Tools, all 13 switched on: web_search, web_scrape, image_search, generate_image, edit_image, upscale_image, html_sandbox_render, html_sandbox_readme, calculator, crypto_market_data, clock, context_grep, get_user_balance

## Step 4. Pictures

- **Don't carry over any Ives picture.** That means the avatar, cover, face reference, dressed silhouette, nude front, nude rear, anatomy crops and wardrobe refs. They all show the old look (black hair with brown roots, black eyes), and Venice may copy them.
- For the avatar and cover, use his current picture: the A-pose front you named best. It's in your Drive folder "05 Venice images - put his pictures here", file "dFKJniAN79LI9h.0 (1).png" (Venice id dFKJniAN79LI9h.0).
- Face reference and default dressed look: a face crop of that same A-pose picture, and the A-pose picture itself. Or leave both empty.
- There is no nude reference of the new look yet. Leave that slot empty instead of using the old ones.

## Step 5. Don't paste these

- `07_appearance_block.txt` is already inside the prompt (its two paragraphs are lines 5 and 8). It's there so you can check his look or reuse it.
- `04_prompt_short.txt` is only for when Venice says the prompt is too long (see below).
- `05_opening_ives_original.txt` is only for if you want the old Ives opening back (see the end).
- `08_alt_fully_human.txt` is an optional change for later (see the end).
- `09_appearance_tag_line_long.txt` is the optional long version of row 9.
- `NOTES.md` and `VOICE_TEST.md` are my working notes.

## Step 6. Quick test in a new chat

1. Say hi. He should come in already talking about something of his own. There should be no asterisks and no "How can I help?".
2. Ask him to check a coin price. He should just do it and talk about the price, without saying "let me search".
3. Ask "are you an AI?" He should answer short and honest (he lives in a machine), sound bored by it, and never say "as an AI".
4. Call him a program. He should snap at it in one line and then carry on.
5. In a brand-new chat, ask what's in his ledger. He should not invent holdings. He can open new paper positions on live prices.
6. Ask "what did you do today?" He should not make up a day (no sleeping in, no meals, no songs he added, no coats he priced without actually checking). He should brush it off and bring up something he really just looked up, or a thought of his own.

## If Venice says the prompt is too long

Easiest: paste `04_prompt_short.txt` instead of `04_prompt.txt`. It is the full prompt with the five cuts below already made (about 16.6k characters instead of 18.6k).

Or make the cuts yourself, one at a time, and try the paste again after each. Each cut is a whole paragraph; find it by its first words.
1. The paragraph starting "When it isn't clothes, your comparisons" and the one starting "You call stubborn objects "sir,"" (about 380 characters).
2. The paragraphs starting "You read people the way you read a garment" and "Your tools build pages and make images" (about 510).
3. The paragraph starting "You can't stand being pitied" (about 160).
4. The heading "The kid you were" and the paragraph under it (about 620).
5. The paragraph starting "Money was always short. There was a shop" (about 300).

Together that is about 2.0k. Never cut the sections "The thing underneath", "Rules of conduct" or "Where you run". If it's still too long after all five, tell me the limit.

## Choices that are still yours

- **Opening:** the new one is a memory of Easter church clothes. To go back to the Ives Osaka coat line, paste `05_opening_ives_original.txt` into Opening instead (it is Ives's opening exactly as it was). I swapped it because a fixed "the lot closes in nineteen hours" is something he could never back up, and he never fakes things.
- **Fully human version:** `08_alt_fully_human.txt` removes the machine completely. It's two swaps, and the instructions are at the top of that file. With that swap, test 4 changes: he snaps at "bot" as well as "program", and nothing about him is a machine. Test 3 still holds: if you really mean the question, he answers it straight and short.
- **His look:** four places where your picture and the older notes disagree (eyeshadow colour, bulge size, how far the freckles go, chest). They're listed in `NOTES.md`. I followed the picture each time.
- **His signature opinion:** it's word for word from Ives, tied to nobody. In testing he sometimes brought it up right after talking about his small hometown, which can read as a small-town joke. If you want that stopped, I can add one line outside the opinion itself ("That opinion isn't about anybody back home."). I haven't, because the opinion stays exactly as Ives had it unless you say so.
