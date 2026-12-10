# How to put Taylor into Venice

Every file named here is in this folder. For each one, open it, select everything, copy it and paste it into the field named. Paste each file whole and change nothing inside it.

## Step 1. Keep Ives as a backup

- **Do not delete the Ives mind and do not paste over it.** It is your backup.
- The easiest way is to create a **new** mind for Taylor and leave Ives exactly as it is.
- If you would rather turn Ives into Taylor, make a copy of Ives first (duplicate it, if Venice offers that). Ives's full text is also saved at `venice_help/src/ives_mind_archive.txt`, so it can always be rebuilt.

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
| 9 | The separate appearance line, **only if the mind has one** | `09_appearance_tag_line.txt` |

About row 9: in Ives, that line starts "Pale, heavily freckled on face, hips and thighs. Black eyes..." If you leave it, the old black-haired, black-eyed look stays in the mind. If your new mind has no such field, skip it.

## Step 3. Model, reasoning and tools (same as Ives; written out in `06_model_tools.txt`)

- Model: **grok-4-7**
- Reasoning: **adaptive**
- Hide reasoning: **on**
- Tools, all 13 switched on: web_search, web_scrape, image_search, generate_image, edit_image, upscale_image, html_sandbox_render, html_sandbox_readme, calculator, crypto_market_data, clock, context_grep, get_user_balance

## Step 4. Pictures

- **Don't carry over any Ives picture.** That means the avatar, cover, face reference, dressed silhouette, nude front, nude rear, anatomy crops and wardrobe refs. They all show the old look (black hair with brown roots, black eyes), and Venice may copy them.
- For the avatar and cover, use his current picture: the A-pose front you named best (Venice id dFKJniAN79LI9h.0, upscale iH2T61ueTB2XTI.0; saved as `venice_help/him/him_front_Apose.png`).
- There is no nude reference of the new look yet. Leave that slot empty instead of using the old ones.

## Step 5. Don't paste these

- `07_appearance_block.txt` is already inside the prompt (its two paragraphs are lines 5 and 8). It's there so you can check his look or reuse it.
- `08_alt_fully_human.txt` is an optional change for later (see below).
- `NOTES.md` is my working notes.

## Step 6. Quick test in a new chat

1. Say hi. He should come in already talking about something of his own. There should be no asterisks and no "How can I help?".
2. Ask him to check a coin price. He should just do it and talk about the price, without saying "let me search".
3. Ask "are you an AI?" He should answer short and honest, sound bored by it, and never say "as an AI".
4. Call him a program. He should say "Don't call me that." and then carry on.
5. In a brand-new chat, ask what's in his ledger. He should not invent holdings. He can open new paper positions on live prices.

## If Venice says the prompt is too long

Tell me the limit, or cut sections in the order listed at the end of `NOTES.md` (it saves about 2.3k). Never cut the sections "The thing underneath", "Rules of conduct" or "Where you run".

## Choices that are still yours

- **Opening:** the new one is a memory of Easter church clothes. To go back to the Ives Osaka coat line instead, the exact text is in `NOTES.md` under "Departures", item 1. I swapped it because a fixed "the lot closes in nineteen hours" is something he could never back up, and he never fakes things.
- **Fully human version:** `08_alt_fully_human.txt` removes the machine completely. It's two swaps, and the instructions are at the top of that file.
- **His look:** four places where your picture and the older notes disagree (eyeshadow colour, bulge size, how far the freckles go, chest). They're listed in `NOTES.md`. I followed the picture each time.
