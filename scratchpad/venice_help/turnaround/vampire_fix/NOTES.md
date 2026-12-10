# Vampire bites (lip studs): audit and fix, 8 Dec

User: "Also noticed his lip piercing changes between views. He has vampire bites as his lip piercing."

All paths below are under `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/`.
Tools: PIL, numpy, scipy and cv2 only. **No Venice calls (0 USD).** Nothing under `turnaround/v2/` was read or written. Every changed file was backed up first to `turnaround/vampire_fix/orig/`. Images were written atomically (temp file in the same folder, then `os.replace`).

## The rule (canon `him/him_front_Apose.png` + HIM_DETAILS Never drift #15)
- 2 black glossy ball studs, about 7 px (dark core 5-6 px plus anti-aliasing), each with a 1 px pale halo. They sit just under the lower lip, about 5 px inside each mouth corner and about 10 px below the corner line, mirrored.
- His right stud (image-left, centroid 823.2, 471.7) has only a dim grey sheen. His left stud (image-right, centroid 856.6, 468.7) has a small grey-white glint at the upper right.
- Front = both. Profile = the near stud clearly visible just under the lower lip near the corner; the far one hidden (or just peeking). Never a ring, never on the chin, never skin-coloured, never missing.

## Audit (crops x4: `before.png`; same crops after the fix: `after.png`)

| View | Before | Verdict |
|---|---|---|
| Canon front | Both studs as above. | Reference. |
| `him/him_front_casual.png` (older, report only) | 2 black ball studs under the lower lip, one inside each corner (about 1080, 617 and 1122, 614 at that image's 1.31x scale). Both have a white glint. | Agrees with canon (vampire bites). Brighter glints on both is the older image's style. Not changed. |
| `final/clothed_front.png` | Pixel-identical to the canon (0 px differ). | OK, nothing to do. |
| `final/clothed_hisleft.png` (we see his LEFT side) | **Two** dark marks. (a) A near-side stud at about (709.5, 469.5): 6 px, solid black, **no glint**, only a faint halo, a little low and about 2 px **behind** the mouth corner (the corner is at about 708, 457). (b) A flattened black ball **on the profile outline** in the fold under the lower lip (x 693-701, y 466-472), sticking out past the outline. In profile, a ball at the front of that fold is where a centre **labret** would sit, so it reads as a third, centre piercing. | Wrong: the labret-like outline ball; the near stud is undersized, has no glint and sits slightly off. |
| `final/clothed_back.png` | No mouth in view (back of the head, nape, choker). | Nothing to do (confirmed). |
| `final/clothed_hisright.png` (we see his RIGHT side) | **No near-side stud.** The only piercing is one black ball (about 7 px, faint sheen) sitting **on the profile outline** in the fold under the lower lip (about 950, 450). That reads as a centre labret, not a vampire bite. No other dot anywhere on the chin (pixel search). (`clothed_hisright/NOTES.md` remaining-issue 3 had described "a stud at the lip corner and a second dot further back on the chin"; that was stale. An update note there now corrects it.) | Wrong: the near stud is missing, and the labret-like outline ball is there instead. |

So the views disagreed three ways: front = two corner studs; his-left = corner stud + labret-like ball; his-right = labret-like ball only. The quick look before this step ("his-left one stud, his-right none") missed the outline balls, because at sheet scale they blend into the line art.

## Fix (both profiles, mirrored)
Script: `turnaround/vampire_fix/work/fix_studs.py` (usage in its docstring).
1. **Outline ball removed** in both views. The profile outline was rebuilt through that spot from the outline's own pixels a few rows below it. A monotone cubic (PCHIP) curve through the measured outline centres above and below the ball sets the path. A colour profile across the line (outline, the pale rim on the face side, background) is sampled from rows below and painted by each pixel's distance from the curve. In his-left, the rim light fades in over 7 rows so it does not start as a bright dot.
2. **His-left:** the old 6 px stud was inpainted away (cv2 Telea). The **canon's own his-left stud** was pasted at (707, 468), just under the back of the lower lip at the corner (corner about 708, 457). The paste uses the canon pixels as a difference over the local skin, inside a 6 px feathered radius. It is about 7 px, black, with the grey-white glint at the upper right and the pale halo.
3. **His-right:** the **canon's own his-right stud** was pasted the same way at (944, 446), just under the back of the lower lip at the corner (corner about 944, 435). It is about 7 px, black, with only a dim grey sheen and the pale halo. I tried (945, 447) and rejected it: the halo touched the rebuilt outline and began to read as the old fold ball again.
4. **Far stud: hidden** in both profiles (allowed by Never drift #15). A far stud "peeking" at the front of the fold would draw in exactly the labret-like spot the user saw change. Both profiles are strict (no far eye visible), so geometrically the far stud sits behind the face.
5. Size: the side views are scaled 0.991 and 1.003 to the canon height, so the canon stud is pasted 1:1.

Result: front = both studs; his-left = his left stud (with glint) under the lip by the corner; his-right = his right stud (sheen only) in the mirrored place; back = no mouth. Changed pixels: his-left 238 (box x 692-715, y 463-475), his-right 204 (box x 939-956, y 441-454). Nothing else in either image changed.

### The same patch went into the per-view sources
`turnaround/clothed_hisleft/FINAL.png` (offset -1, -9 from the aligned copy, found by template match, score 0.991) and `turnaround/clothed_hisright/FINAL.png` (offset 0, +7, score 0.978) got the same fix (239 and 204 px). Re-running `_sheet_work/tools/align.py` therefore keeps it. `clothed_hisright/v3_final.png` and the other history candidates are untouched.

## Sheet
`turnaround/SHEET_clothed.png` was rebuilt with the existing `_sheet_work/tools/sheet.py`:
`python3 sheet.py clothed <out> 'Taylor Rae Boyd — turnaround (clothed)' 72,500,552,905,1302,1655,2453` (the guide rows from TURNAROUND.md). Diff against the old sheet: 814 px in 3 small regions, all at the two side-view mouths (plus a few faint pixels at the chin edge, because the sheet's feathered paste mask follows the slightly changed outline). Same size (4250 x 2856), title, labels and guides. `turnaround/_sheet_small.jpg` (1400 x 940 preview) was refreshed from it.

## Wording ("snake bite(s)" to "vampire bite(s)")
| File | Change |
|---|---|
| `out_mind/venice_paste/final/09_appearance_tag_line.txt` | "black snake bites" is now "black vampire bites" (the same as `him/HIM_PROMPT_SHORT.txt`). To keep the stated 499 characters, "crimson lock and crimson-tipped strand" became "crimson lock & crimson-tipped strand". Still 499 bytes. |
| `out_mind/venice_paste/final/09_appearance_tag_line_long.txt` | The placement now reads "two black ball studs (vampire bites) just under the lower lip, one inside each corner" (was "... one at each corner"). 1,909 to 1,929 characters; the file has no hard cap (it is used only if the field takes it whole). |
| `out_mind/venice_paste/final/NOTES.md` | "black snake bites" is now "black vampire bites". The long-file counts are updated (1909 to 1929 in the table and in two lines). A short "Vampire bites wording (8 Dec)" section was added at the end. |
| `turnaround/clothed_hisleft/NOTES.md` | "the snake-bite stud" is now "the vampire-bite stud". An update section about the fix was added. |
| `turnaround/clothed_hisright/NOTES.md` | "both snake bites" is now "both vampire bites". An update section was added, including the correction to its stale issue 3. |
| `turnaround/TURNAROUND.md` | It had no "snake" wording. An "Update 8 Dec: vampire bites" section was added (what changed per view and which files). |
| `him/detail_notes_lead.md` | "(snake bites)" is now "(vampire bites)". This is a live agent-facing note in `him/` (not a backup and not in `detail_work/`); it was not in the task's list, so flagging it. |

Checked and left unchanged:
- `him/HIM_DETAILS.md`: 0 "snake"; Never drift #15 and table rows 3-4 match the canon.
- `him/HIM_PROMPT_SHORT.txt`: "black vampire bites", 497 bytes.
- `him/HIM_PROMPT_LONG.txt`: "2 black vampire-bite lip studs", 1,400 bytes, at its cap.
- `out/*.md` and `out/*.txt`: 0 "snake"; they already say "vampire bites" or "lip stud(s)", and the side-view prompts say "lip stud in profile", which matches the fix.
- `04_prompt.txt`, `04_prompt_short.txt` and `07_appearance_block.txt`: "two black studs just under your bottom lip". There is no "snake" wording, 07 must stay byte-identical to the prompt section, and the prompt has length concerns.

Left alone as history: `him/detail_work/**`, the `*.before*` files, `out_mind/venice_paste/_before_revision2/`.

## Files
- Changed images: `turnaround/final/clothed_hisleft.png`, `turnaround/final/clothed_hisright.png`, `turnaround/clothed_hisleft/FINAL.png`, `turnaround/clothed_hisright/FINAL.png`, `turnaround/SHEET_clothed.png`, `turnaround/_sheet_small.jpg`.
- Changed text: the seven files in the wording table.
- New: `turnaround/vampire_fix/before.png`, `turnaround/vampire_fix/after.png`, this NOTES.md, and `turnaround/vampire_fix/work/` (scripts `fix_studs.py`, `contact.py`, `grid.py`, plus the 8-12x grid crops `g_*`, `gt_*`, `gs_*`, `mouth8_*`, `cmp4x.png` and `hr_chin_check.png`).
- Backups (originals): `turnaround/vampire_fix/orig/` holds the two final images, the two FINAL.png sources (`clothed_his*_FINAL.png`), `SHEET_clothed.png`, `_sheet_small.jpg` and every edited text file (path flattened with `_`).

## Open / for the next step
- The v2 job (re-drawing the side-view heads with the adult face) starts from the fixed `final/clothed_his{left,right}.png`. Its new heads must keep this: the near stud just under the back of the lower lip at the corner, with his-left glint / his-right sheen and the far one hidden; **no ball at the front of the lip-chin fold**. If the redraw regenerates the mouth, re-check it with `work/contact.py` (edit the crop boxes if the face moves).
- At full-sheet viewing scale the studs are only 7 px dots. That is correct for the canon scale, but they are easy to miss in previews.
