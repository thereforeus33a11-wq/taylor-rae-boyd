import json, sys
W = sys.argv[1]; OUT = sys.argv[2]
p = json.load(open(f"{W}/plan_raw.json")); paths = p["paths"]
inv = {e["id"]: e for e in json.load(open(f"{OUT}/drive_inventory.json"))["files"]}
def ent(i, why): return {"id": i, "path": paths[i], "why": why}
keep = sorted([ent(i, w) for i, w in p["keep"].items()], key=lambda e: e["path"])
trash = sorted([ent(i, w) for i, w in p["trash"].items()], key=lambda e: e["path"])
C = []
def cl(i, what): C.append({"id": i, "path": paths[i], "what_to_strip": what})
cl("1lmdzFvG0sxA4_OqxEchG9IkbwA_dlAe_",
   "Strip the 'not yet his' banner: '> **No voice passed every check this round, so none of these is Taylor yet.** Each file name says \"did not pass\", and each one is explained below. Nothing has been trained.' "
   "(Nothing has been trained can stay as a plain fact.) Optional, only if the user wants: drop the '_did_not_pass' suffix from Taylor_v12_gruff/smooth/blend_did_not_pass.mp3 (that is a rename). "
   "Keep every per-check result, including the adult check and the check that each voice is distinct from the real source speaker.")
cl("1iwsPFWvn0D0GIBPD-eFCbBHb3AE_QYcP",
   "Once the matching app update has shipped, strip the hold banner: '**Where it stands:** everything is written, but hold off on re-pasting into Venice for now. The main Venice prompt and the phone version are checked against each other, so they go in together with the next app update. I'll tell you when; his phone will then ask you to accept the new file.' "
   "Keep the line 'On Venice it sits next to a line that keeps anything sexual between grown adults.'")
cl("1X7bGpIhYuybXLgpJdZ9CnuD-tVaZTG_n",
   "(a) Stale 'for now' note, settled on 8 Dec (flat chest with a slight softness, per the Archive Parts doc): '- Chest: your chat says a subtle AA, but your best picture reads fuller. Everything follows the picture for now.' "
   "(b) Stale step that contradicts the 8 Dec age review, so it is a safety fix and not a restriction on his look: '4. For the nude set, turn Safe Mode off in Venice settings, then paste PASTE_1c_nude_set.txt.' Replace it with one line saying the nude set is parked (see the age review). Keep PASTE_1c itself as a record.")
cl("1eCTNOsH8G61it9pV_hGxwUJ7LKUeEXOe",
   "Stale against the Archive Parts doc (8 Dec): (a) test 3 '3. Ask \"are you an AI?\" He should answer short and honest (he lives in a machine), sound bored by it, and never say \"as an AI\".' (the trust ladder replaced it: strangers get a dodge). "
   "(b) The bullet '**Fully human version:** `08_alt_fully_human.txt` removes the machine completely. ...' (that version is retired). "
   "(c) Step 5 names files that are not on Drive (07_appearance_block.txt, 05_opening_ives_original.txt, 08_alt_fully_human.txt, 09_appearance_tag_line_long.txt, NOTES.md): upload them or drop the mentions.")
cl("1iZMCDfUJqX-jCWrX0IrCN_pu3ADAifWJ",
   "Relabel only, do not strip: in 'His standard look will be the soft-chest views with the jeans zipped and buttoned, and no skin or hair showing.' change 'His standard look' to the default display version (what is shown), and add that his look stays recorded in the OG set and HIM_DETAILS. "
   "Do NOT strip the age-review results, 'Nude views stay off.', or the reason given ('since he can read under 18 to some viewers').")
cl("1eY32FG91csWo22pUUiKydjbsHhg4w7Tx",
   "Meta-notes only: (a) header line 'Built from the four inventories (`detail_work/inv_head.md`, `inv_upper.md`, `inv_lower.md`, `inv_global.md`), the lead's notes (`detail_notes_lead.md`), and my own check crops in `detail_work/master/`.' "
   "(b) '(checked on crops in `detail_work/master/`)' in the section 6 table header. "
   "(c) In section 7: 'Each verifier item was re-checked on the image (own crops in `detail_work/apply_fixes/`, a01-a25, plus pixel sampling) before it was applied. Backups of the pre-fix files are in `detail_work/apply_fixes/*.before.*`.', "
   "the 'Prompt character counts (wc -c)' subsection, and 'Checked on fresh crops `detail_work/critic/c01`-`c36` plus pixel sampling; pre-critic backup at `detail_work/critic/HIM_DETAILS.before_critic.md`.' "
   "Keep every look fact and every measurement note (sections 1-6, including 'Proportions and measurements', and the correction and 'Added' lists in section 7).")
cl("1GP053ijWztAPiV9b4i3nqYDp7pBbASjW",
   "Safety fix, the opposite of a restriction: strip 'Keep words about minors out of nude prompts, negative field included. They add nothing that \"22-year-old adult man\" does not already say, and they can trip a filter.' "
   "It advises dropping minor-related negative terms so a safety filter is not triggered, and the 8 Dec age review found no version reads clearly adult. Keep the adult rule at the top of the doc and every look fact.")
notes = (
"READ ONLY run: nothing on Drive was changed by this step. Walked every subfolder of Taylor (1MIez2kzmnO5xKAzJjW6vpBXFjO1pCObJ) with an ancestors search plus a trashed=true search. "
"His look = the OG look: flat chest he chose, open fly (fully open zipper V), small neat dark pubic tuft, bulge, bare midriff, moles, blush, V-lines, piercings, and the clothes he picks for who he is. "
"The OG keep folder and its Control subfolder are kept exactly as they are. Control (soft chest, fly closed) and the phone rig previews are display versions (what his phone avatar shows), not his look. "
"The flat-chest folder is jpg copies of the OG look (uploaded 8 Dec 20:22, before the fly was closed for display). The loose 8 Dec 13:12 views in 08 are his first male-era turnaround (open fly, rounder chest) and stay as the record of his look before the fixes. "
"Every male-era appearance text stays (06 folder, HIM_DETAILS with its measurement notes, 07 mind, Archive Parts), as do the layers proof (clothes as separate removable layers over his full skin body, never baked in), the age review, and the pending lineups (bite and fire H1-H3, femme E-G, soft chest) until the user decides. "
"KEEP_OG.md is not on Drive; its Drive counterpart is 'READ ME - the OG fallback (9 Dec)'. "
"Trash = female-era material from before 8 Dec (01 Art, 02 Art, 03 Docs, the 5 Dec voice research, auditions and clips, the 5 Dec code packages, two OLD status pages), voice rounds 7-10 (except round 10's PROVENANCE.json), the shelved v2 face and three work comparison sheets. "
"A folder is on the trash list only when every file inside it is too. Every item on the trash and clean lists has canTrash and canEdit true. Capabilities came from the search results (the same capabilities object get_file_metadata returns) and were spot-checked with get_file_metadata on 20 items. "
"Not trashable or editable by this connector: the Taylor root and the two user uploads in '05 Venice images' (both kept). "
"Already in Drive trash before this plan, so not listed: 6 docs renamed '..._FIXED.md' with the description 'Fixed version of the ... doc from 2026-12-05, with corrections to Taylor's canon details' and trashed on 9 Dec between 04:39 and 04:49 UTC (QUESTIONS, HANDOFF, 00 START HERE, taylor_spec, DECISIONS, G1_DECISION), and the user's own upload dFKJniAN79LI9h.1.png (trashed 8 Dec). After the cleanup the root has no status page, so a male-era START HERE would help. "
"Not stripped on purpose: the age-review findings and 'nude views stay off', the adult-read hard rule in CANON_APPEARANCE and VENICE_PROTOCOL, TURNAROUND.md's adult-reading verdict, and the grown-adults line. These keep him from being drawn explicitly while his face can read under 18. They do not change who he is, and his full look stays recorded. "
"Same-size pairs (md5 not available): loose 08 clothed_back.png = OG_clothed_back.png = CONTROL_clothed_back.png (1294795 bytes; the back view does not change). All three are kept as the user asked. Voice: round 9 Taylor_A.mp3 = round 10 Round9_Taylor_A_female.mp3, and both Starting_point_Voice02.mp3 copies match (all trashed). "
"Nothing on Drive is an app zip, INSTALL or trained voice pack: '05 Live app (phone)' is empty, and round 12 says nothing has been trained.")
json.dump({"keep": keep, "trash": trash, "clean_in_place": C, "notes": notes}, open(f"{OUT}/drive_plan_draft.json", "w"), indent=1, ensure_ascii=False)
isf = lambda i: inv[i]["mimeType"] == "application/vnd.google-apps.folder"
print("keep", len(keep), "folders", sum(isf(e["id"]) for e in keep), "| trash", len(trash), "folders", sum(isf(e["id"]) for e in trash), "| clean", len(C))
print("clean all in keep:", all(c["id"] in p["keep"] for c in C))
print("trash bytes", sum(inv[e["id"]]["size"] or 0 for e in trash))
