#!/usr/bin/env python3
"""Writes chest_flat/text/PATCHES.md from apply_patches.py's embedded data, the current
source files (read-only) and work/dryrun.txt. Writes only inside chest_flat/text/."""
import importlib.util, json, os, re

S = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad"
OUT = S + "/chest_flat/text"
LIVE = "/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt"

spec = importlib.util.spec_from_file_location("ap", OUT + "/apply_patches.py")
ap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ap)
why = {r["id"]: r["why"] for r in json.load(open(OUT + "/work/patch_rows.json", encoding="utf-8"))["rows"]}

KW = re.compile(r"chest|bust|breast|boob|a-cup|\bAA\b|\bcups?\b|pudding|\bpecs?\b|flat", re.I)


def read(p):
    with open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def rel(p):
    return p.replace(S + "/", "S/")


def cell(s):
    return s.replace("\\", "\\\\").replace("|", "\\|").replace("\n", "<br>")


def raw_hits(p):
    return sum(1 for l in read(p).split("\n") if KW.search(l))


# ---------------------------------------------------------------- patch table rows
rows = []
for p in ap.PATCHES:
    t = read(p["file"])
    line = t.count("\n", 0, t.index(p["old"])) + 1  # line in the CURRENT (unpatched) file
    n_lines = p["old"].count("\n")
    rows.append((p["id"], rel(p["file"]), f"{line}" + (f"-{line + n_lines}" if n_lines else ""), p["old"], p["new"], why[p["id"]]))

FIN = S + "/venice_help/out_mind/venice_paste/final"
VO = S + "/venice_help/out"
A9 = S + "/archive912"
summary = [
    # file, chest-size places, patches, note
    (S + "/venice_help/him/HIM_DETAILS.md", "12", "HD1-HD12 (12)",
     "11 places rewritten (print, tee drape, Chest block, 2 table rows, landmark, cast shadow, never-drift #25, ambiguity label, m09 row) "
     "plus the header (HD1, no keyword). L133 already says \"flat chest (§AU)\". The other keyword lines are skin colour on the chest, "
     "freckles, neckline position, flat brows/background/belly/pocket/button."),
    (S + "/venice_help/him/HIM_PROMPT_LONG.txt", "1", "PL1-PL2 (2)", "\"soft round chest\" -> \"flat chest, soft pecs\"; PL1 trims \"fair\" to stay at 1400."),
    (S + "/venice_help/him/HIM_PROMPT_SHORT.txt", "0", "PS1-PS3 (3)", "No chest word at all; PS1 adds \"flat chest\", PS2/PS3 are length-only."),
    (FIN + "/09_appearance_tag_line.txt", "1", "F1", "\"Small soft chest\""),
    (FIN + "/09_appearance_tag_line_long.txt", "1", "F2", "\"a small soft chest that is not flat\""),
    (FIN + "/00_HOW_TO_PASTE.md", "2", "F3-F6 (4)", "L3 and L86 (\"09 still says small soft chest\"); F4/F5 are the 09 sizes. L57 is \"flat\" (his voice)."),
    (FIN + "/NOTES.md", "6", "F7-F11 (5)", "L130 and L267 said the 09 files still say \"small soft chest\"; sizes; a closing note. L19, L124, L235, L283 are already flat or marked superseded. The rest is \"flat\" voice wording."),
    (FIN + "/04_prompt.txt", "1", "none",
     "Holds the OLD prompt right now (18,655 bytes, \"a small soft chest that isn't flat\"), put back on purpose for the live test pairing "
     "(archive912/staged/README.txt). archive912/staged/04_prompt.txt (already flat) replaces it in the safety-switch change. Not patched."),
    (FIN + "/04_prompt_short.txt", "1", "none", "Already \"a flat chest with just a slight softness to the pecs\"."),
    (FIN + "/07_appearance_block.txt", "1", "none", "Already flat."),
    (FIN + "/08_alt_fully_human.txt", "0", "none", "\"flatly\" only."),
    (FIN + "/VOICE_TEST.md", "0", "none", "\"flat\" voice wording only."),
    (FIN + "/01_name.txt", "0", "none", "Also 02, 03, 05, 05_ives_original, 06: no hits."),
    (LIVE, "1", "none",
     "L26 \"a small soft chest that isn't flat\". Replaced as a whole by archive912/Taylor_ID.new.txt (already flat) in the safety-switch "
     "build; a separate patch would break the doc/prompt pairing test and the doc sha pinned in config.js. Read-only here."),
    (A9 + "/Taylor_ID.new.txt", "1", "none", "L26 already flat. The other 10 keyword lines are \"flat\" voice wording."),
    (A9 + "/FOR_THE_USER.md", "1", "U1", "L17 said the 09 files still say \"small soft chest\". L18 (\"bare chest\") is the piercing note, fine."),
    (A9 + "/PATCH_NOTES.md", "5", "none", "Patch history and the hand-off note to this job (L160): a record, left as is."),
    (A9 + "/RECONCILE.md", "6", "none", "Every chest row (A6, C1, N3) already carries a \"Superseded 8 Dec, late, by DEC AU\" marker."),
    (A9 + "/Taylor_ID.diff", "2", "none", "Generated diff of the phone-doc patch; never hand-edited."),
    (S + "/venice_help/turnaround/TURNAROUND.md", "1", "T1", "Review row 7 suggested a \"small soft chest\" profile anchor. L138/L146 are \"flat flap\" / \"flatter\" hair."),
    (VO + "/00_README.txt", "1", "V1", "Open question on the chest, now answered."),
    (VO + "/PASTE_1_appearance_chat.txt", "2", "V2-V3", "Spec line 2 and the optional AA step. Other lines: freckles/blush, hem \"under the chest\", flat background."),
    (VO + "/PASTE_1b_turnaround_followup.txt", "1", "V4-V5", "STEP 1c (AA) becomes the flat step (V4 is its heading line, no keyword). L7 \"Don't change his chest\" (shirt step) is fine."),
    (VO + "/PASTE_1c_nude_set.txt", "2", "none (on purpose)", "See \"Not patched on purpose\"."),
    (VO + "/PASTE_2_mind_appearance.txt", "6", "V6-V10 (5)", "Paste paragraph, tag line, the Part 8 answer and two change-log lines. L63-65 (his 7 Dec words) and L152 stay as the record."),
    (VO + "/CANON_APPEARANCE.md", "7", "V11-V13 (3)", "§7, open question 11, the older-sources table. L340/341/355/377 are the review log (record). L118 is the nipple row (not size; see flags)."),
    (VO + "/CONFLICTS.md", "3", "V14-V16 (3)", "Superseded markers; the user's quotes stay verbatim."),
    (VO + "/VENICE_PROTOCOL.md", "14", "V17-V24 (8)", "[BUILD] block, the chest step (§4.a.4), ledger, order of work, defaults row 16. L471/485/492/500 are nude-set prompts (on purpose); L450/502 already list \"breasts, cleavage, large chest\" as negatives."),
]

md = []
w = md.append
w("# Flat chest: text patch proposals (8 Dec, late)")
w("")
w("New canon (DECISIONS §AU, overrides §AR): **a flat male chest with just a slight softness to the pecs**. The user: \"His breasts are way "
  "too big too. He is a guy. So make em flat with a slight softness to his pecs.\" No breast shape, no under-curve or underbust shadow, no "
  "cleavage, no side curve in profile; the tee falls nearly straight from the pec line. Everything else about him is unchanged.")
w("")
w("**Status: proposals only.** No source file was edited. `apply_patches.py` applies all of them; its dry run passes on the files as they "
  "are now (output at the end). Apply after the archive job, as §AU says.")
w("")
w(f"**{len(ap.PATCHES)} patches in {len(set(p['file'] for p in ap.PATCHES))} files.** Groups: `prompt` (HIM prompts, 5), `canon` (HIM_DETAILS + both 09 lines, 14), "
  "`notes` (00, NOTES, FOR_THE_USER, TURNAROUND, 11), `kit` (the older Venice kit in `venice_help/out/`, 24).")
w("")
w("## How to apply")
w("")
w("```")
w("cd " + OUT)
w("python3 -I apply_patches.py --dry-run          # check only; writes nothing")
w("python3 -I apply_patches.py                    # all patches")
w("python3 -I apply_patches.py --group prompt --group canon   # a subset")
w("python3 -I apply_patches.py --only F1 --only F2            # single ids")
w("```")
w("")
w("- Every old string must occur exactly once (counted after the earlier patches to the same file), or the script stops, lists every "
  "problem and writes nothing. A patch that is already in (its new text present once, and no old text outside it; this also covers the "
  "patches that append to the old text) is reported as ALREADY APPLIED; `--skip-applied` skips those instead of stopping, so a "
  "second run changes nothing. Tested on a throwaway copy of all 16 files: first run applied 54/54 and matched the preview, a second run "
  "with `--skip-applied` left every file byte-identical, and a run with one anchor broken stopped and wrote nothing.")
w("- Length caps are checked before writing: HIM_PROMPT_LONG at most 1400 characters, HIM_PROMPT_SHORT and the short 09 line at most 499 bytes.")
w("- A real run copies each file it touches to `chest_flat/text/backups/<UTC stamp>/...` first, then writes atomically with the same permissions.")
w("- `build_patches.py` is the authoring script (it holds the patch texts and regenerates `apply_patches.py` and the two prompt copies); "
  "`gen_md.py` writes this file.")
w("- **Not touched by any patch:** the live phone doc and `final/04_prompt.txt` (see the summary table). Their flat-chest text is already in "
  "`archive912/Taylor_ID.new.txt` and `archive912/staged/04_prompt.txt`, which go in together in the safety-switch build.")
w("")
w("## Patched prompt copies (ready to copy)")
w("")
for name, cap in (("HIM_PROMPT_LONG.txt", "at most 1400 characters"), ("HIM_PROMPT_SHORT.txt", "under 500 bytes")):
    t = read(OUT + "/" + name)
    src = read(S + "/venice_help/him/" + name)
    w(f"**`{OUT}/{name}`**: {len(t)} characters, {len(t.encode())} bytes ({cap}; was {len(src.encode())}). No trailing newline, same as the source.")
    w("")
    w("```")
    w(t)
    w("```")
    w("")
w("- LONG: \"soft round chest\" became \"flat chest, soft pecs\" (+5), so \"pale pink-toned fair skin\" became \"pale pink-toned skin\" (-5) to stay "
  "at 1400. \"fair\" only repeated \"pale\", and the short prompt already says \"pale pink-toned skin\". If you'd rather not touch the skin words, "
  "the chest-only alternative is \"flat, soft pecs\" (1399 characters), at the cost of the plain \"flat chest\" phrase image models know best.")
w("- SHORT: it never named the chest, so models used their femboy default (a bust). \"flat chest\" is added just before the tee. To stay under "
  "500 bytes, two lists lost their \"and\"/\"with\": \"crimson lock, long white-to-crimson strand\" and \"skinny jeans, open fly, bulge\" "
  "(same items, same meaning). No room for \"soft pecs\" here; the long prompt carries it.")
w("")
w("## Hits per file")
w("")
w("Keyword lines = lines matching chest, bust, breast, boob, A-cup, AA, cup(s), pudding, pec(s), flat (case-insensitive, whole words for AA/cup/pec). "
  "Chest-size places = the ones that describe his chest's size or shape (or that become false once the 09 lines change).")
w("")
w("| File | Keyword lines | Chest-size places | Patches | Notes |")
w("|---|---|---|---|---|")
for f, n_size, pids, note in summary:
    w(f"| {cell(rel(f))} | {raw_hits(f)} | {n_size} | {cell(pids)} | {cell(note)} |")
w("| S/venice_help/out_mind/venice_paste/_before_revision2, draft_human-first, draft_ives-spine, _tools_* (35 files) | 36 | about 14 | none | Backups and drafts, superseded by `final/`. Left as they are. |")
w("| S/archive912/ subfolders (frozen, him_orig, out_paste, paste_orig, rev1, snap, snap2, staged, testtree*, testvenice*, proposed, tools) | 542 | about 100 | none | Snapshots, backups and test trees. `staged/04_prompt.txt` is already flat. Left as they are. |")
w("")
w("## Patches")
w("")
w("Line = where the old text starts in the file as it is now.")
w("")
w("| ID | File | Line | Old text | New text | Why |")
w("|---|---|---|---|---|---|")
for pid, f, line, old, new, y in rows:
    w(f"| {pid} | {cell(f)} | {line} | {cell(old)} | {cell(new)} | {cell(y)} |")
w("")
w("## Not patched on purpose")
w("")
w("- **Nude-set prompts:** `venice_help/out/PASTE_1c_nude_set.txt` L6, L8 and the §4.c blocks in `VENICE_PROTOCOL.md` (L471, L485, L492, L500). "
  "The nude set is off (§AT, §AU, §AV) and the lead's line is no explicit nudes of this look until a picked adult-cues option passes a fresh "
  "review. I didn't rework prompts that only exist to make that set. They say \"chest as in image 1\", so with the flattened art as image 1 "
  "they'd follow it anyway. Suggest marking `PASTE_1c` and §4.c as retired, not updating them. The §4.c negative lists (L450, L502) already "
  "exclude \"breasts, cleavage, large chest\".")
w("- **Live phone doc and the OLD `final/04_prompt.txt`:** see the summary table. Both are replaced whole by files that already say "
  "\"a flat chest with just a slight softness to the pecs\".")
w("- **Records:** the user's own past words (\"His tits are AA cups meaning they are subtle\", the archive's \"pudding breasts\") are never "
  "rewritten. Where a log could be mistaken for current canon it gets a dated \"superseded\" marker; review logs and patch histories "
  "(PATCH_NOTES, RECONCILE, CANON review fixes, HIM_DETAILS verification log) stay as they are.")
w("- **Still true on a flat chest, unchanged:** freckles on the upper chest, no blush on the chest, skin hex sampled on the chest, the "
  "neckline crossing the upper chest, \"cropped just under the chest\", the drag folds and \"smooth across the front of the chest\" (the "
  "front pass kept the folds in place), \"camera at chest height\", \"Don't change his chest\" in the shirt-only steps.")
w("")
w("## Flags and ambiguities")
w("")
w("1. **Measurements in HD4/HD5/HD6/HD8 come from the front chest pass as of 19:20** (`chest_flat/front/NOTES.md`): tee sides x 690->699 "
  "and x 1000->982, lower-pec line y 774 rising to about 730, print moved at most 3.6 px. The chest width (about 295-300) is interpolated from "
  "those side lines, not measured on its own (the sleeves and arms merge with the tee in a simple row scan). If the front is rebuilt, "
  "re-check these numbers before applying the `canon` group.")
w("2. **`him/him_front_Apose.png` is not in the chest pass list.** HIM_DETAILS calls it its source. Its chest area matches the canon front "
  "pixel for pixel (no difference above 8 levels in x 600-1100, y 600-900), so the front pass's panel would drop straight onto it. Until "
  "someone decides, HD1/HD4 say the chest lines follow the flattened front and that this file still shows the old chest.")
w("3. **HIM_PROMPT_SHORT and the short 09 line** needed small non-chest wording changes or a compressed chest phrase to fit their caps "
  "(PS2, PS3; \"Flat, soft pecs\" in F1). The meaning is the same; say if you'd rather drop \"soft pecs\" or keep the old wording and accept a longer file.")
w("4. **The landmark \"Chest apex\" (1.82 heads) is renamed \"Lower pec line\" (about 1.93).** If any script reads the HIM_DETAILS table by "
  "column name, it will need the new name.")
w("5. **The older Venice kit (`venice_help/out/`)** is a morning-of-8-Dec workflow built around the old upload (L0). The `kit` patches make it "
  "ask for the flat chest (spec line 2, [BUILD], STEP 1c / §4.a.4) so a rerun can't bring the bust back. `00_README.txt` still says to upload "
  "dFKJniAN79LI9h.0 (the old fuller chest); with these patches STEP 1c flattens it. Uploading the flattened front instead would be simpler. "
  "If nobody will run that kit again, the `kit` group can be skipped.")
w("6. **CANON_APPEARANCE §6 nipple row** still says `[CONFLICT]`, and §10 (nails) is still pending. RECONCILE N3 lists both for an update. "
  "They're not about chest size, so they're left for their owner.")
w("7. **HIM_DETAILS verification log #52** still quotes the long prompt's \"pale pink-toned fair skin\". It's a log entry, so it's left as is; "
  "PL1 makes it historical.")
w("8. The \"slight softness\" is barely visible from the front on the black tee (the front pass says so too). HD4 and HD11 say that plainly "
  "instead of claiming a visible pec shape.")
w("")
w("## Dry run (verbatim)")
w("")
w("```")
w(read(OUT + "/work/dryrun.txt").rstrip("\n"))
w("```")
w("")
with open(OUT + "/PATCHES.md", "w", encoding="utf-8") as fh:
    fh.write("\n".join(md))
print("PATCHES.md written:", len("\n".join(md)), "chars")
