# Taylor: snapshot at 01:15 AM PST, 10 Dec 2026 (09:15 UTC)

You asked me to pause everything and upload all progress, notes, updates, logs and work as it stood at 01:15 AM PST, with nothing from after it. This snapshot is that. It was made in three passes; the second pass put back things the first pass had held out, and the third added the body-3 images.

**How the cutoff was applied**
- **Files:** a file is in only if it was last changed at or before 09:15:00 UTC. Every file changed after that is named in `AFTER_CUTOFF_EXCLUDED.txt`.
- **Logs that run past the cutoff** are cut at the line, not dropped:
  - `DECISIONS_until_0115pst.md` stops before the first later entry (GH).
  - `session_transcript_until_0115pst.jsonl` (the main work log) stops at its last line stamped before 01:15 (09:14:55 UTC). It is the raw log, line for line. Your email is in it as written. The only change: the 122 pictures embedded in it are replaced with "[image removed from this copy]".
- **One file restored:** after 01:15 a stopped job overwrote `chest_restore/patch_B.png`; its own pre-change copy survived and is used here. Applied to final_E2_MB it rebuilds the 01:15 `now_B.png` pixel for pixel.
- **Files I wrote at the pause, only to describe the snapshot:** this README, `MANIFEST_ALL.tsv`, `AFTER_CUTOFF_EXCLUDED.txt`, `GITHUB_BRANCH_TIPS_AT_0115PST.tsv`, `ADDED_IN_PASS_2_HELD_BACK_TEXT.txt`, the `HOW_TO_JOIN_THE_PARTS.txt` files and `GOALS_AND_TASKS_until_0115pst.md`.
- Nothing inside the snapshot was edited, rebuilt or redone.

## What is in it

| Part | What |
|---|---|
| `scratchpad/` | Every text file of the work: code, specs, plans, notes, reports, reviews, test results, logs, JSON data, prompts and build scripts. Original folder layout. |
| `claude_project/workflows/` | The script of every workflow that ran. |
| `claude_project/workflow_journals/` | Each workflow's journal, with every agent's returned result, for every run whose journal was last written before 01:15. |
| `session_transcript_until_0115pst.jsonl` | The main work log, raw, cut at 01:15. |
| `DECISIONS_until_0115pst.md` | The decisions log, cut at 01:15. |
| `GOALS_AND_TASKS_until_0115pst.md` | Every goal and task up to 01:15: (1) all 95 of your messages, word for word; (2) the goals and task sections of every summary written during the work; (3) the task list as it stood at 01:15 (63 tasks). |
| `app_9dec_build/` | The complete 9 Dec app build on your phone (repo main 222c892): the full build in two parts, the slim build, and INSTALL.md. |
| `helper_agent_logs/` | The complete step-by-step log of every helper agent (3,913 logs), pictures replaced with "[image removed from this copy]". Three parts. |
| `look_clothed_current/` | His clothed look as of 01:15 (list below). |
| `MANIFEST_ALL.tsv` | Every file in the work area, packed or not: path, size, time changed (UTC) and status from the first pass. |
| `ADDED_IN_PASS_2_HELD_BACK_TEXT.txt` | The 157 text files the first pass held back and the second pass put back (notes, prompts, plans, tools and measurements from the adult-cues, adult-femme, fly-half, fire2 and nude-turnaround work, the Canon pack copies, and two workflow scripts). |
| `GITHUB_BRANCH_TIPS_AT_0115PST.tsv` | Each GitHub branch's commit at 01:15, its commit now, and how many commits came after. |

**`look_clothed_current/` holds:**
- `head_sizes/`: all six head sizes (h08, h16, h21, h32, h44, hog), the unchanged head ("now"), and both lineups, all with the jaw-corner fix.
- `chest/`: `now_B` and `h32_B` (his breasts under the black crop tee), `patch_B`, the four candidates and the comparison sheet.
- `final_E2_MB.png`, the base body.

## Pass 3: body 3 images (`images_body3/`)

You asked for body 3 (the newest, 8-heads-tall, 6'1" body we worked on from 9 Dec onward), not the old bodies. So the old-body images and the layers study are skipped at your request.

- **What's in it:** 3,904 image files from the body-3 folders, byte for byte as they were at 01:15 (no re-encoding), at their original paths under `images_body3/`. That is 2,697 different pictures plus 1,207 exact copies that sit at a second path.
- **Folders:** `canon/`, `chest_restore/`, `clean/`, `clean_diag/`, `for_user/`, `new_body/` (`check4`, `detail`, `drive`, `head_sweep`, `packs`, `tall5`, `test`, `work`, and `user_front_clothed_51489.png`, the image body 3 started from), `rig2/`, `tall/`, `view/`.
- **Not included, because they aren't body 3:** `new_body/decoys/` (the 107 other figures used in the blind tests), `new_body/style_r1/` and `style_r2/` (6 Dec), `mouth3/` and `v3/` (old body), and the old-body and layers folders.
- **How it was checked:** I looked at every picture by eye on contact sheets, then at close-ups of the fly area of every full-figure picture. Two pictures are held out: `new_body/work/e_seed.png` and `new_body/work/e_seed2.png`, two image-model tests with the jeans fly open and pubic hair showing. That is the same open-fly rule as the earlier passes. Everything else is in, including your own front picture (`user_front_clothed_51489.png`) and the crops made from it, as you gave them.
- **On Drive:** the same pictures as one tar file split into 7 MB parts (each picture stored once). Join the parts, unpack, then run `restore_copies.sh` to put back the 1,207 copies listed in `body3_dups.tsv`.

## What is still not in it, and why

- **Nude images.** I don't make or hand out nude or sexual images of Taylor. Nude images from the earlier bodies stay out (taylor/bare, the venice_help/turnaround nude sets, why_nudes, the quarantined study images).
- **Other images from the old bodies, including the layers.** Skipped at your request (you asked for body 3 only). They are listed in the manifest.
- **Audio, voice models, weights and arrays (about 26,000 files, 15.8 GB).** The voice models the app uses are inside the full app build. The rest is listed in the manifest.
- **Third-party library and dataset copies (about 16,000 files):** downloaded code and data, not work done here (node_modules, vendor engines, the StyleTTS2 checkout).
- **Files in folders I was told never to open** (your reference uploads and the reference folders): 11 text files and their images. They were never opened, so they aren't copied.
- **Credential files:** the Venice key and the Runpod key are never copied anywhere.

## State at 01:15

See the end of `DECISIONS_until_0115pst.md` and `GITHUB_BRANCH_TIPS_AT_0115PST.tsv`. Commits after 01:15 are still on their branches. GitHub refused the tags that were meant to mark each branch's 01:15 commit, so use the commit IDs in `GITHUB_BRANCH_TIPS_AT_0115PST.tsv`.
