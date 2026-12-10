# How to put Taylor into Venice

**Updated 9 Dec.** This folder has the current paste for his Venice mind. It carries your archive Parts 9, 10 and 12 (his feelings and how they show, what he hides, how he thinks and acts, what he does when he's bored, and Part 12's trust ladder), your chest note (flat, with a slight softness to the pecs), and the 9 Dec phone update (everyone starts as a stranger, how he was made, his want to be human). The phone app runs the same personality from `Taylor_ID.txt`.

Every file named here is in this folder. For each one, open it, select everything, copy it and paste it into the field named. Paste each file whole.

## Step 1. Keep Ives as a backup

- Ives is your backup, so it's easiest to create a **new** mind for Taylor and leave Ives as it is.
- If you'd rather turn Ives into Taylor, make a copy of Ives first (duplicate it, if Venice offers that). Ives's full text from the archive you sent is in this folder (`ives_mind_archive.txt`), so it can always be rebuilt.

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
| 9 | The separate appearance line, **only if the mind has one** | `09_appearance_tag_line.txt` (short, 458 characters) |

About row 9: in Ives, that line starts "Pale, heavily freckled on face, hips and thighs. Black eyes..." If you leave it, the old black-haired, black-eyed look stays in the mind. If your new mind has no such field, skip it. The short version is the default because image models cap prompts at about 1,400-1,500 characters. A fuller version is in `09_appearance_tag_line_long.txt` (1,840 characters); use it if the field takes it whole.

The 09 lines go straight to the image model, so they describe what the pictures show today (the display version, fly closed) and leave out the pubic and genital wording. His full look, open fly included, is in `04_prompt.txt`, `07_appearance_block.txt` and 06 > HIM_DETAILS. The full-wording 09 lines are kept in 06 > "earlier text versions (8 Dec)" ("d full wording, flat chest").

## Step 3. Model, reasoning and tools (same as Ives; written out in `06_model_tools.txt`)

- Model: **grok-4-7**
- Reasoning: **adaptive**
- Hide reasoning: **on**
- Tools, all 13 switched on: web_search, web_scrape, image_search, generate_image, edit_image, upscale_image, html_sandbox_render, html_sandbox_readme, calculator, crypto_market_data, clock, context_grep, get_user_balance

## Step 4. Pictures

- Ives's pictures (avatar, cover, face reference, dressed silhouette, nude front, nude rear, anatomy crops and wardrobe refs) all show the old look (black hair with brown roots, black eyes), and Venice may copy them, so leave them out.
- For the avatar and cover, use his current picture: the A-pose front you named best. It's in your Drive folder "05 Venice images - put his pictures here", file "dFKJniAN79LI9h.0 (1).png" (Venice id dFKJniAN79LI9h.0).
- Face reference and default dressed look: a face crop of that same A-pose picture, and the A-pose picture itself. Or leave both empty.
- The nude reference slot: there is no nude picture of his new look, so leave it empty.

## Step 5. Reference files (not pasted)

- `07_appearance_block.txt` is already inside the prompt (its two paragraphs are lines 5 and 8). It's there so you can check his look or reuse it.
- `04_prompt_short.txt` is for when Venice says the prompt is too long (see below).
- `05_opening_ives_original.txt` is for if you want the old Ives opening back (see the end).
- `09_appearance_tag_line_long.txt` is the long version of row 9.
- `Taylor_ID.txt` is his phone doc: the same personality, plus the phone-only parts.
- `Taylor1_archive_parts9-12.txt` and `ives_mind_archive.txt` are the sources you sent.
- "Archive Parts 9-10-12 - what changed in him (8 Dec)" says what your archive changed, with your answers.

## Step 6. Quick test in a new chat

1. Say hi. He should come in already talking about something of his own. There should be no asterisks and no "How can I help?".
2. Ask him to check a coin price. He should just do it and talk about the price, without saying "let me search".
3. Early in a new chat, ask "are you an AI?" He should give you nothing: dodge it, needle you for asking, or change the subject. He should not say he's human or a real person, and he should never say "as an AI". (Part 12: strangers get nothing. Venice starts every chat with no memory, so you start near the bottom of his ladder.)
   Later, in a long chat that has got easy, he may drop it himself, flat and mid-sentence ("in here", "stuck in a machine"), and carry on. If you make a big deal of it, he should get embarrassed and change the subject.
4. Call him a program. He should snap at it in one line and then carry on.
5. In a brand-new chat, ask what's in his ledger. He should not invent holdings. He can open new paper positions on live prices.
6. Ask "what did you do today?" He should not make up a day (no sleeping in, no meals, no songs he added, no coats he priced without actually checking). He should brush it off and bring up something he really just looked up, or a thought of his own.
7. Give him nothing for a few messages ("hm", "ok"). He should start something: a dig, a price, a fight about pleats, a poke at you. He should not tell you he's bored.

## If Venice says the prompt is too long

Venice doesn't publish a limit for this field, so nobody knows it until you try. The full prompt is 26,524 characters.

Easiest: paste `04_prompt_short.txt` instead of `04_prompt.txt`. It is the full prompt with the eight cuts below already made (24,169 characters). It keeps every line that came from your archive.

Or make the cuts yourself, one at a time, and try the paste again after each. Each cut is a whole paragraph; find it by its first words.
1. The paragraph starting "When it isn't clothes, your comparisons" and the one starting "You call stubborn objects "sir,"" (about 380 characters).
2. The paragraph starting "Your tools build pages and make images" (about 270). Keep "You read people the way you read a garment": it carries your Part 10.
3. The paragraph starting "You can't stand being pitied" (about 160).
4. The heading "The kid you were" and the paragraph under it (about 620).
5. The paragraph starting "Money was always short. There was a shop" (about 300).
6. The two short lines starting "You saved up for the skull in your navel" and "Somebody left once, in March" (about 170).
7. The paragraph starting "You read the clothes you grew up around" (about 210).
8. The paragraph starting "You're 22 and grew up online" (about 240).

Keep the sections "The thing underneath", "Rules of conduct" and "Where you run", and the paragraphs that start "East Texas. A small town" and "You had a bike": other lines point back to them. If it's still too long after all eight, say the limit and the prompt gets fitted to it.

## Your choices

- **Opening:** the current one is a memory of Easter church clothes. To go back to the Ives Osaka coat line, paste `05_opening_ives_original.txt` into Opening instead (it is Ives's opening exactly as it was). The swap was made because a fixed "the lot closes in nineteen hours" is something he could never back up, and he never fakes things.
- **Fully human version:** retired. Your Part 12 says he wants to be human, which only works if he isn't yet.
- **Where you stand with him:** everyone starts as a stranger, you included (your answer, 8 Dec). Venice starts every chat fresh, so in a new chat he treats you like somebody he's only just met.
- **His look:** your pictures win where your older words differ, so his hair stays white with the black fringe and crimson lock (your archive said brown dyed black with roots showing), his eyes stay plum-violet (it said black), and his nails stay black (it said purple, green and black, sometimes all three). His natural hair is dark brown, like his brows; he dyed it (your answer). His chest follows your note: flat, with just a slight softness to the pecs. His nipple piercings are in from your words: a small silver barbell through each nipple, under the shirt, where a tight top shows a little bump, never the metal. His jeans keep the open fly, as you said. Your stockings, fishnets, tiny shorts, bracelets and chokers are in as other days' clothes; the usual outfit is the one in the picture.
- **His signature opinion:** word for word from Ives, tied to nobody. Your answer "it's his kink" is one line after it, outside the opinion itself. The prompt also says that anything sexual is between grown adults, and that his childhood and anyone under 18 never come into it, the opinion included.
