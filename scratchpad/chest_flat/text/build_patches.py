#!/usr/bin/env python3
"""Authoring script for the flat-chest text patches (8 Dec, late; DECISIONS AU).

Reads the CURRENT source files (read-only), defines every patch, checks that each
old string occurs exactly once (after the earlier patches to the same file), and
writes, all inside chest_flat/text/:
  - apply_patches.py   (self-contained: the patch data is embedded)
  - HIM_PROMPT_LONG.txt, HIM_PROMPT_SHORT.txt (patched copies)
  - work/patch_rows.json (data for PATCHES.md)
It never writes outside chest_flat/text/.
"""
import json, os, re, sys, hashlib, pprint

S = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad"
OUT = S + "/chest_flat/text"
HD = S + "/venice_help/him/HIM_DETAILS.md"
PL = S + "/venice_help/him/HIM_PROMPT_LONG.txt"
PS = S + "/venice_help/him/HIM_PROMPT_SHORT.txt"
FIN = S + "/venice_help/out_mind/venice_paste/final"
VO = S + "/venice_help/out"
TA = S + "/venice_help/turnaround/TURNAROUND.md"
FU = S + "/archive912/FOR_THE_USER.md"

USER_QUOTE = ("\"His breasts are way too big too. He is a guy. "
              "So make em flat with a slight softness to his pecs.\"")


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def lines_block(p, a, b):
    """Exact text of lines a..b (1-based, inclusive), without the final newline."""
    L = read(p).split("\n")
    return "\n".join(L[a - 1:b])


P = []


def add(pid, path, old, new, why, group="canon"):
    P.append(dict(id=pid, file=path, old=old, new=new, why=why, group=group))


# ---------------------------------------------------------------- HIM prompts
add("PL1", PL, "pale pink-toned fair skin", "pale pink-toned skin",
    "Frees 5 characters so the flat-chest wording fits the 1400-character cap. "
    "\"fair\" repeats \"pale\"; the short prompt already says \"pale pink-toned skin\". "
    "Not a chest change (flagged).", "prompt")
add("PL2", PL, "soft round chest, bare midriff", "flat chest, soft pecs, bare midriff",
    "Canon is now a flat male chest with a slight softness to the pecs (AU). "
    "\"soft round chest\" is what drew the bust.", "prompt")
add("PS1", PS, "black choker, cropped black ERASE tee",
    "black choker, flat chest, cropped black ERASE tee",
    "The short prompt had no chest word at all, so image models fall back to their femboy "
    "default (a bust). \"flat chest\" sits right before the tee so the tee drapes flat.", "prompt")
add("PS2", PS, "crimson lock and long white-to-crimson strand",
    "crimson lock, long white-to-crimson strand",
    "Length only (\" and\" to a comma, same meaning) so PS1 fits under 500 bytes. Flagged.", "prompt")
add("PS3", PS, "skinny jeans with open fly and bulge", "skinny jeans, open fly, bulge",
    "Length only (same items, comma list) so PS1 fits under 500 bytes. Flagged.", "prompt")

# ---------------------------------------------------------------- HIM_DETAILS
add("HD1", HD,
    "Everything below describes only what is visible in that one image. Coordinates are original pixels (x right, y down).",
    "Everything below describes only what is visible in that one image, except the chest and the front of the tee, "
    "which follow the 8 Dec flat-chest canon (DECISIONS §AU; see \"Chest\"). Coordinates are original pixels (x right, y down).",
    "After the rewrite the chest lines describe the flattened canon front, not him_front_Apose.png; the header must say so.")
add("HD2", HD,
    "  - **Position:** centred on the chest across the fullest part, about 237-243 px wide (x about 728-965, about 75% of chest width), "
    "with letters about 100-118 px tall. It bends a little with the chest and drifts lower toward his left "
    "(letter bottoms from y about 772 on the first E to about 787 on the final E).",
    "  - **Position:** centred on the chest at pec level, about 237-243 px wide (x about 728-965, about 80% of the chest width), "
    "with letters about 100-118 px tall. It lies nearly flat, with only a very slight bend (the chest pass moved the letters "
    "by 4 px at most), and drifts lower toward his left "
    "(letter bottoms from y about 772 on the first E to about 787 on the final E).",
    "No \"fullest part\" and no bend over a bust on a flat chest. Chest width is now about 295-300, so 240 px is about 80%. "
    "Letter positions moved 1.9 px on average, 3.6 px at most (chest_flat/front/NOTES.md), so the coordinates stand.")
add("HD3", HD,
    "  - Under the chest the fabric drops like a short curtain, standing off the stomach and casting a soft shadow.",
    "  - Below the pecs the fabric falls nearly straight to the hem and lies close to the stomach, with no under-bust shadow "
    "(8 Dec, late, §AU). In profile it hangs close to the body down to the hem.",
    "The curtain and its shadow came from the bust tenting the tee out. The target says the tee falls nearly straight from the pec line.")
OLD_CHEST = lines_block(HD, 192, 199)
assert OLD_CHEST.startswith("### Chest (honest description)\n"), OLD_CHEST[:60]
assert OLD_CHEST.rstrip().endswith("down to the under-curve at about y 800-810."), OLD_CHEST[-80:]
NEW_CHEST = "\n".join([
    "### Chest",
    "- **Flat male chest with just a slight softness to the pecs** (8 Dec 2026, late; DECISIONS §AU, which overrides §AR). "
    "The user: " + USER_QUOTE + " It reads like a slim guy who doesn't work out: no breast shape or mounds, no under-curve or "
    "underbust shadow, no cleavage, no bust highlight, and no side curve in profile. The archive's soft A-cup \"pudding breasts\" "
    "(Part 9) and the 7 Dec \"AA\" are older wording.",
    "- Under the shirt the front of the tee lies nearly flat, as one plate across the chest. The only pec cue is a very faint, wide "
    "shadow under a male lower-pec line, level at the breastbone (about y 774) and rising toward each armpit (about y 730), with a "
    "faint lift just above it. It is only a few brightness levels on the black fabric, so in normal view the chest reads flat. "
    "No nipples show through (the soft nipple-piercing impression, §AS, comes with the later piercing pass).",
    "- The tee's sides run nearly straight down from under the sleeves: his right (image-left) from about x 690 at y 700 to x 699 "
    "at y 801; his left (image-right) from about x 1000 at y 690 to x 982 at y 795.",
    "- **Size:**",
    "  - Chest width under the shirt is about 295-300 px (about 322 with the old bust), against about 263 at the lower ribcage "
    "and about 212 at the waist (chest to waist about 1.4).",
    "  - That is about two thirds of shoulder width.",
    "  - The neckline crosses the midline at about y 618 (about y 633-641 over his left chest).",
    "- **Source of these lines:** the flat-chest front from the 8 Dec chest pass (`venice_help/turnaround/final/clothed_front.png` once "
    "installed; built in the scratchpad's `chest_flat/front/`). Every pixel outside x 660-1013, y 618-833 is unchanged, so all "
    "other coordinates in this sheet still hold. `him_front_Apose.png` itself still shows the old fuller chest (two soft rounded "
    "mounds with an under-curve at about y 800-810); for the chest it is no longer canon. The old chest-apex landmark "
    "(1.82 heads) is replaced by the lower pec line (about 1.93 heads).",
])
add("HD4", HD, OLD_CHEST, NEW_CHEST,
    "The \"Chest (honest description)\" block described the bust (two mounds, under-curve, \"clearly not flat\"). Rewritten to the "
    "new canon with the chest pass's measurements; the archive job's AU note (old line 195) is folded in, because its last sentence "
    "(\"the separate chest pass ... rewrites them\") stops being true once this lands.")
add("HD5", HD, "| Chest under the shirt | about 322 |",
    "| Chest under the shirt | about 295-300 (flat; about 322 before the 8 Dec chest pass) |",
    "Measurement table: the bust made the chest about 20-25 px wider at y 735-740.")
add("HD6", HD, "| Chest to waist | about 1.5 |", "| Chest to waist | about 1.4 (about 1.5 before the chest pass) |",
    "Follows HD5 (297 / 212).")
add("HD7", HD, "| Chin | Shoulders | Chest apex | Waist |", "| Chin | Shoulders | Lower pec line | Waist |",
    "A flat chest has no apex in front view. Landmark renamed (value in HD8).")
add("HD8", HD, "| 1.0 | 1.19 | 1.82 | 2.36 |", "| 1.0 | 1.19 | about 1.93 | 2.36 |",
    "Crown is at about y 199-203 (chin y about 500 minus one 297 px head; waist y 900 = 2.36 heads). The lower pec line at the "
    "breastbone is about y 774 (chest_flat/front/NOTES.md), so about 1.92-1.94 heads. The old 1.82 was the bust's fullest point (about y 740).")
add("HD9", HD,
    "  - **Cast shadows:** under the chin, under the chest onto the shirt, and from the hair onto the forehead.",
    "  - **Cast shadows:** under the chin and from the hair onto the forehead. (The shadow under the old bust is gone with the flat chest.)",
    "The under-chest shadow (about y 795-810) was removed by the chest pass.")
add("HD10", HD,
    "25. Under the shirt there is a soft, rounded, small-to-moderate chest volume, not flat. There is no cleavage line and no visible nipples.",
    "25. The chest is **flat**: a man's chest with only a slight softness to the pecs (§AU). No breast shape, mounds, under-curve, "
    "underbust shadow, cleavage or side curve in profile; the tee lies nearly flat over it and the print bends only very slightly. "
    "No nipples show (the soft nipple-piercing impression, §AS, comes with the piercing pass).",
    "Never-drift #25 said \"not flat\", the exact opposite of the new canon.")
add("HD11", HD,
    "- **Chest size label:** \"small-to-moderate\" is a judgement. The measured ratios are the objective part.",
    "- **Pec softness:** \"a slight softness to the pecs\" is a judgement. On the black tee it is only a few brightness levels, so "
    "from the front the chest reads simply flat; the side views carry most of it. The measured widths are the objective part.",
    "Ambiguities list: the old size label no longer applies.")
add("HD12", HD,
    "with no cleavage and no nipples visible** (m09). |",
    "with no cleavage and no nipples visible** (m09). *Superseded 8 Dec, late (DECISIONS §AU): the chest is now flat with a slight "
    "softness to the pecs; see \"Chest\".* |",
    "Resolved-disagreements row m09 is a record of how the old image was read, so it is kept and marked superseded, not rewritten.")

# ---------------------------------------------------------------- Venice paste: final/
add("F1", FIN + "/09_appearance_tag_line.txt",
    "Small soft chest, tiny waist, wide hips.", "Flat, soft pecs, tiny waist, wide hips.",
    "The short appearance line still said \"Small soft chest\" (PATCH_NOTES hands it to this job). \"Flat, soft pecs\" keeps both "
    "halves of the user's note and the file drops from 499 to 498 bytes (\"Flat chest, soft pecs\" would be 504).")
add("F2", FIN + "/09_appearance_tag_line_long.txt",
    "a small soft chest that is not flat,", "a flat male chest with just a slight softness to the pecs,",
    "The long appearance line said \"not flat\". 1,929 -> 1,951 bytes; 00 says to use it only if the field takes it whole.")
add("F3", FIN + "/00_HOW_TO_PASTE.md",
    "The files that changed are 03, 04, 04_short, 07 and 08.",
    "The files that changed are 03, 04, 04_short, 07 and 08, plus both 09 files for the chest.",
    "User-facing change list: the 09 files now change too.", "notes")
add("F4", FIN + "/00_HOW_TO_PASTE.md",
    "`09_appearance_tag_line.txt` (short, 499 characters) |",
    "`09_appearance_tag_line.txt` (short, 498 characters) |",
    "Size after F1.", "notes")
add("F5", FIN + "/00_HOW_TO_PASTE.md",
    "(about 1,900 characters)", "(about 1,950 characters)",
    "Size after F2.", "notes")
add("F6", FIN + "/00_HOW_TO_PASTE.md",
    "His pictures are being redrawn with the flat chest, and until that pass is done the separate appearance line (both `09` files) still says \"small soft chest\".",
    "His pictures get the flat chest in a separate redraw, and the separate appearance line (both `09` files) says it too.",
    "Becomes false once F1/F2 land. Worded so it stays true whether or not the art is installed yet.", "notes")
add("F7", FIN + "/NOTES.md",
    "| 09_appearance_tag_line.txt | 499 |", "| 09_appearance_tag_line.txt | 498 |", "Size after F1.", "notes")
add("F8", FIN + "/NOTES.md",
    "| 09_appearance_tag_line_long.txt | 1929 |", "| 09_appearance_tag_line_long.txt | 1951 |", "Size after F2.", "notes")
add("F9", FIN + "/NOTES.md",
    "The pictures are being flattened in a separate chest pass, which also updates 09 (both 09 files still say \"small soft chest\").",
    "The pictures are being flattened in a separate chest pass, which also updated both 09 files (short: \"Flat, soft pecs\"; long: "
    "\"a flat male chest with just a slight softness to the pecs\").",
    "Becomes false once F1/F2 land.", "notes")
add("F10", FIN + "/NOTES.md",
    "(8 Dec, late: their \"small soft chest\" is now out of date; the separate chest pass rewrites them to the flat chest, DECISIONS §AU.)",
    "(8 Dec, late: the chest pass rewrote their chest to the flat chest, DECISIONS §AU; see the last section.)",
    "Becomes false once F1/F2 land.", "notes")
_notes = read(FIN + "/NOTES.md")
_last = "The phone doc patch got the same shared lines.\n"
assert _notes.endswith(_last), repr(_notes[-80:])
add("F11", FIN + "/NOTES.md", _last,
    _last + "\n### Chest pass, 8 Dec (late)\n\n"
    "- **09 files:** the chest now follows your note: " + USER_QUOTE + " Short line: \"Small soft chest\" became "
    "\"Flat, soft pecs\" (498 bytes, so it stays under 500). Long line: \"a small soft chest that is not flat\" became "
    "\"a flat male chest with just a slight softness to the pecs\" (1,951 bytes). Nothing else in either file changed.\n"
    "- The sizes in the table at the top and in 00 row 9 are updated to match.\n",
    "Records the 09 change where the user reads what changed (end of NOTES, as 00 says).", "notes")

# ---------------------------------------------------------------- archive912 user note
add("U1", FU,
    "His pictures are being redrawn to match. Until then, the separate appearance line (the 09 files) still says \"small soft chest\".",
    "His pictures get the flat chest in a separate redraw, and the separate appearance line (the 09 files) says it too.",
    "Becomes false once F1/F2 land (same wording as F6).", "notes")

# ---------------------------------------------------------------- turnaround notes
add("T1", TA,
    "| Low to medium | Give the prompt a size anchor (\"small soft chest, about 1/6 head in front of the belly in profile\") or a silhouette guide taken from the front's chest width. |",
    "| Low to medium | **Superseded 8 Dec, late (DECISIONS §AU):** the chest is now flat with a slight softness to the pecs. The chest "
    "pass flattens both profiles: the chest line runs nearly straight from the collarbone to the ribcage, with at most a gentle "
    "soft pec swell, and the tee falls close to the body down to the hem. Do not use the old \"small soft chest\" size anchor. |",
    "Review row 7 proposed a \"small soft chest\" anchor for the profiles; that fix now points the wrong way. The finding itself "
    "(old bust 45-55 px) is kept as the record.", "notes")

# ---------------------------------------------------------------- older Venice kit: venice_help/out/
add("V1", VO + "/00_README.txt",
    "- Chest: your chat says a subtle AA, but your best picture reads fuller. Everything follows the picture for now.",
    "- Chest: answered later (8 Dec, late): flat, with a slight softness to the pecs. That replaces the chat's AA, and the pictures "
    "are flattened to match.",
    "Open question now answered by the user.", "kit")
add("V2", VO + "/PASTE_1_appearance_chat.txt",
    "Chest exactly as in image 1, never bigger.",
    "Chest flat: a man's chest with only a slight softness to the pecs, no breast shape, never bigger.",
    "Locked spec line 2 copied the old upload's chest, which is the bust. Reused with the old upload it would bring the bust back.", "kit")
add("V3", VO + "/PASTE_1_appearance_chat.txt",
    "only if I say so, a smaller form-fitting shirt, then a subtle-AA chest (image 1 reads fuller than my AA);",
    "only if I say so, a smaller form-fitting shirt; then, if image 1 still shows the old fuller chest, a flat chest with only a "
    "slight softness to the pecs;",
    "The optional AA step becomes the flat-chest step (needed whenever image 1 is the old upload).", "kit")
add("V4", VO + "/PASTE_1b_turnaround_followup.txt",
    "STEP 1c, only if I say so (seedream, newest lock). This + the full spec:",
    "STEP 1c, only if the lock still shows the old fuller chest (seedream, newest lock). This + the full spec:",
    "Step trigger changes from \"only if I say so\" (he has said so) to \"while the lock still has the bust\". Existing tool word "
    "kept as it was; nothing new added.", "kit")
add("V5", VO + "/PASTE_1b_turnaround_followup.txt",
    "make his chest smaller, a subtle AA chest, only a small soft shape under the shirt. Same shirt.",
    "make his chest flat, a man's flat chest with only a slight softness to the pecs, no breast shape, the shirt lying nearly flat "
    "over it. Same shirt.",
    "The STEP 1c prompt itself.", "kit")
add("V6", VO + "/PASTE_2_mind_appearance.txt",
    "a subtle AA chest that's only a small soft shape, pierced nipples",
    "a flat chest with just a slight softness to the pecs, pierced nipples",
    "Older mind-paste paragraph (superseded by final/04 L5, which already says this); kept consistent so it can't be pasted back "
    "with the old chest.", "kit")
add("V7", VO + "/PASTE_2_mind_appearance.txt",
    "big feet. Subtle AA chest, only a small soft shape; pierced nipples;",
    "big feet. Flat chest with just a slight softness to the pecs; pierced nipples;",
    "Older tag-line paste (superseded by the 09 files); chest words only, nothing else in the line touched.", "kit")
_p2 = "   The image prompts (PASTE_1, 1b, 1c) keep the chest as it is in that image until you say otherwise; making it AA is an optional edit you run only if you ask for it."
add("V8", VO + "/PASTE_2_mind_appearance.txt", _p2,
    _p2 + "\n   SUPERSEDED 8 Dec (late): " + USER_QUOTE + " Canon is now a flat chest with just a slight softness to the pecs "
    "(sections 1 and 2 above say so), and the pictures are flattened to match.",
    "Part 8 answer #1 kept as the record (his 7 Dec words stay verbatim); one superseded line added under it.", "kit")
add("V9", VO + "/PASTE_2_mind_appearance.txt",
    " i. \"small soft chest\" -> \"a subtle AA chest that's only a small soft shape\". Source: Part 8 #1.",
    " i. \"small soft chest\" -> \"a subtle AA chest that's only a small soft shape\". Source: Part 8 #1. 8 Dec (late): now "
    "\"a flat chest with just a slight softness to the pecs\" (your later note).",
    "Change log must match V6.", "kit")
add("V10", VO + "/PASTE_2_mind_appearance.txt",
    "\"Subtle AA chest, only a small soft shape; pierced nipples; silver skull charm on a navel barbell\". The nipples are unchanged (OPEN).",
    "\"Subtle AA chest, only a small soft shape; pierced nipples; silver skull charm on a navel barbell\". The nipples are unchanged (OPEN). "
    "8 Dec (late): the chest is now \"Flat chest with just a slight softness to the pecs\" (your later note).",
    "Change log must match V7.", "kit")
OLD_C7 = lines_block(VO + "/CANON_APPEARANCE.md", 123, 125)
assert OLD_C7.startswith("- **AA cup, subtle:**") and OLD_C7.endswith("VENICE_PROTOCOL §4.a.4)."), OLD_C7[-60:]
NEW_C7 = "\n".join([
    "- **Flat, with just a slight softness to the pecs:** a man's flat chest, like a slim guy who doesn't work out. No breast shape, "
    "no under-curve or underbust shadow, no cleavage, no side curve in profile; the tight tee lies nearly flat over it and falls "
    "nearly straight from the pec line, and the \"ERASE\" print only bends very slightly. `[LOCKED]` *(Updated 8 Dec, late; project "
    "log AU.)* The user: " + USER_QUOTE,
    "  - Answers Ives open decision #1 (\"flat, or A-cup\"): flat, with a slight softness to the pecs.",
    "  - Supersedes the 7 Dec \"AA\" (7 Dec 5:24 PM: \"His tits are AA cups meaning they are subtle (second image ref).\") and the "
    "archive's soft A-cup \"pudding breasts\" (log AR). Both are older wording.",
    "  - **Image:** dFKJniAN79LI9h.0 (`him/him_front_Apose.png`) reads fuller (`HIM_DETAILS.md`; log AB8). For the chest the user's "
    "later word wins over that image: the canon clothed views are flattened in the 8 Dec chest pass, and the clothed prompts ask for "
    "the flat chest (PASTE_1 spec line 2, PASTE_1b STEP 1c, VENICE_PROTOCOL §4.a.4).",
])
add("V11", VO + "/CANON_APPEARANCE.md", OLD_C7, NEW_C7,
    "CANON §7 (handed to this job by archive912/PATCH_NOTES.md). The 7 Dec quote is kept verbatim inside the new text.", "kit")
add("V12", VO + "/CANON_APPEARANCE.md",
    "11. **Chest:** the subtle AA you asked for, or the fuller chest in dFKJniAN79LI9h.0? The prompts keep the image's chest unless you ask for the AA edit.",
    "11. **Chest:** the subtle AA you asked for, or the fuller chest in dFKJniAN79LI9h.0? The prompts keep the image's chest unless you ask for the AA edit. "
    "*(Answered 8 Dec, late: flat, with a slight softness to the pecs (log AU); the pictures are flattened to match.)*",
    "Open question 11 answered; same style as the other answered questions in that list.", "kit")
add("V13", VO + "/CANON_APPEARANCE.md",
    "AA chest (his words; his best image reads fuller, OPEN)",
    "flat chest with a slight softness to the pecs (his words, 8 Dec late; earlier \"AA\")",
    "\"Now\" column of the older-sources table.", "kit")
add("V14", VO + "/CONFLICTS.md",
    "The image prompts keep \"chest exactly as in image 1\" and offer the AA edit only if he asks. |",
    "The image prompts keep \"chest exactly as in image 1\" and offer the AA edit only if he asks. **Superseded 8 Dec, late (log AU):** "
    + USER_QUOTE + " Canon is now flat with a slight softness to the pecs; the art is flattened to match. |",
    "Conflicts log: kept as the record, superseded marker added in the last cell.", "kit")
add("V15", VO + "/CONFLICTS.md",
    "| No. Check that the A-pose image really reads subtle. |",
    "| No. Check that the A-pose image really reads subtle. **Superseded 8 Dec, late (log AU):** flat, with a slight softness to the pecs. |",
    "Part 8 question 1 row: superseded marker.", "kit")
add("V16", VO + "/CONFLICTS.md",
    "- **Chest:** answered (AA).",
    "- **Chest:** answered (AA); superseded 8 Dec, late (log AU): flat, with a slight softness to the pecs.",
    "Status list: superseded marker.", "kit")
add("V17", VO + "/VENICE_PROTOCOL.md",
    "restore, pubic hair, and the optional shirt and chest steps)",
    "restore, pubic hair, the optional shirt step and the chest step)",
    "The chest step is no longer optional while the lock has the old bust (see V20).", "kit")
add("V18", VO + "/VENICE_PROTOCOL.md",
    "| L4 (optional) | | newest lock | §4.a.4 chest to subtle AA (only if the user asks) | | |",
    "| L4 (if needed) | | newest lock | §4.a.4 chest to flat, with a slight softness to the pecs (needed while the lock still shows L0's fuller chest) | | |",
    "Lock ledger row for the chest step.", "kit")
add("V19", VO + "/VENICE_PROTOCOL.md",
    "→ chest, only if wanted (§4.a.4) →",
    "→ flat chest, while the lock still shows L0's fuller chest (§4.a.4) →",
    "Order of work.", "kit")
add("V20", VO + "/VENICE_PROTOCOL.md",
    "his chest exactly as in image 1, never bigger;",
    "a flat chest, a man's chest with only a slight softness to the pecs, never bigger, no breast shape;",
    "[BUILD] block goes into every clothed edit; copying image 1's chest kept L0's bust.", "kit")
add("V21", VO + "/VENICE_PROTOCOL.md",
    "#### 4.a.4 Only if the user asks: chest down to subtle AA (seedream, image 1 = newest lock)",
    "#### 4.a.4 While the lock still shows L0's fuller chest: chest to flat (seedream, image 1 = newest lock)",
    "Step heading (existing tool word kept, nothing new added).", "kit")
add("V22", VO + "/VENICE_PROTOCOL.md",
    "Source: 7 Dec 5:24:02 PM, \"His tits are AA cups meaning they are subtle (second image ref).\" L0, which the user named best later, "
    "reads fuller than that under the tight shirt (`him/HIM_DETAILS.md`, \"Chest (honest description)\"; log AB8). Images win by the "
    "standing rule, so every block says \"chest exactly as in image 1\" and this step runs **only if he asks for it**. It is in `PASTE_1b` as STEP 1c.",
    "Source: the user, 8 Dec (late): " + USER_QUOTE + " (project log AU; it replaces the 7 Dec \"His tits are AA cups meaning they "
    "are subtle (second image ref).\" and the archive's A-cup). L0 reads fuller than that under the tight shirt (`him/HIM_DETAILS.md`; "
    "log AB8), so this step runs on any lock that still has L0's chest. The flat-chest canon front from the 8 Dec chest pass already "
    "has it. It is in `PASTE_1b` as STEP 1c.",
    "Step source paragraph.", "kit")
add("V23", VO + "/VENICE_PROTOCOL.md",
    "One change only: make his chest smaller, a subtle AA chest, only a small soft shape under the shirt. Keep the same shirt, print, neckline and fit.",
    "One change only: make his chest flat, a man's flat chest with only a slight softness to the pecs: no breast shape, no under-curve "
    "or underbust shadow, no cleavage; the shirt lies nearly flat over it and the ERASE print only bends very slightly. Keep the same "
    "shirt, print, neckline and hem.",
    "Step prompt. \"fit\" dropped from the keep-list because the tee no longer tents out.", "kit")
add("V24", VO + "/VENICE_PROTOCOL.md",
    "| 16 | Chest size | \"Chest exactly as in image 1\" (L0 reads fuller than AA) | The user said \"AA cups meaning they are subtle\" "
    "(7 Dec 5:24:02 PM), then named L0 best. Images win by the standing rule; §4.a.4 makes it AA only if he asks. |",
    "| 16 | Chest size | Flat, with only a slight softness to the pecs (the user, 8 Dec late, log AU) | It replaces the 7 Dec "
    "\"AA cups meaning they are subtle\" (7 Dec 5:24:02 PM) and the archive's A-cup. L0 reads fuller, so §4.a.4 flattens any lock "
    "that still has L0's chest. |",
    "Defaults table row 16.", "kit")


# ---------------------------------------------------------------- validate
def simulate(patches):
    texts, rows, problems = {}, [], []
    for p in patches:
        f = p["file"]
        if f not in texts:
            texts[f] = read(f)
        t = texts[f]
        n = t.count(p["old"])
        if n != 1:
            problems.append(f"{p['id']}: old occurs {n} times in {f}")
            continue
        i = t.index(p["old"])
        line = t.count("\n", 0, i) + 1
        rows.append(dict(p, line=line))
        texts[f] = t.replace(p["old"], p["new"], 1)
    return texts, rows, problems


texts, rows, problems = simulate(P)
if problems:
    print("\n".join(problems))
    sys.exit(1)

# no model identifiers added to user-facing files
MODEL_RE = re.compile(r"seedream|qwen|flux|sdxl|gpt|claude|opus|sonnet|gemini|llama|stable diffusion", re.I)
for p in P:
    if os.path.basename(p["file"]) in ("NOTES.md", "FOR_THE_USER.md", "00_HOW_TO_PASTE.md"):
        assert not MODEL_RE.search(p["new"]), p["id"]
    # never add model words anywhere they weren't already
    added = set(m.group(0).lower() for m in MODEL_RE.finditer(p["new"])) - \
        set(m.group(0).lower() for m in MODEL_RE.finditer(p["old"]))
    assert not added, (p["id"], added)

LIMITS = {PL: ("max_chars", 1400), PS: ("max_bytes", 499), FIN + "/09_appearance_tag_line.txt": ("max_bytes", 499)}
for f, (kind, lim) in LIMITS.items():
    t = texts[f]
    v = len(t) if kind == "max_chars" else len(t.encode("utf-8"))
    print(f"{os.path.basename(f)}: {v} ({kind} {lim})")
    assert v <= lim, f

# patched copies of the two prompts
for src, name in ((PL, "HIM_PROMPT_LONG.txt"), (PS, "HIM_PROMPT_SHORT.txt")):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as fh:
        fh.write(texts[src])

# per-file sizes before/after for PATCHES.md
sizes = {}
for f in texts:
    b = read(f).encode("utf-8")
    a = texts[f].encode("utf-8")
    sizes[f] = dict(before=len(b), after=len(a), chars_before=len(read(f)), chars_after=len(texts[f]),
                    sha_before=hashlib.sha256(b).hexdigest()[:12])
os.makedirs(OUT + "/work", exist_ok=True)
with open(OUT + "/work/patch_rows.json", "w", encoding="utf-8") as fh:
    json.dump(dict(rows=rows, sizes=sizes, limits={k: list(v) for k, v in LIMITS.items()}), fh, ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- write apply_patches.py
data = [dict(id=p["id"], group=p["group"], file=p["file"], old=p["old"], new=p["new"]) for p in P]
limits = {k: list(v) for k, v in LIMITS.items()}
tmpl = read(OUT + "/apply_template.py")
body = tmpl.replace("__PATCHES__", pprint.pformat(data, width=120, sort_dicts=False)) \
           .replace("__LIMITS__", pprint.pformat(limits, width=120))
with open(OUT + "/apply_patches.py", "w", encoding="utf-8") as fh:
    fh.write(body)
os.chmod(OUT + "/apply_patches.py", 0o755)
print(f"{len(P)} patches over {len(texts)} files OK; apply_patches.py written")
