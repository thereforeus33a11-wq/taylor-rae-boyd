# Taylor: snapshot at 01:15 AM PST, 10 Dec 2026 (09:15 UTC)

You asked me to pause everything and upload all progress, notes, updates, logs and work as it stood at 01:15 AM PST, with nothing from after it. This snapshot is that. It was made in two passes; the second pass put back things the first pass had held out.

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

## What is still not in it, and why

- **Nude images.** I don't make or hand out nude or sexual images of Taylor. Nude images from the earlier bodies stay out (taylor/bare, the venice_help/turnaround nude sets, why_nudes, the quarantined study images).
- **Other images (about 42,000 files, 20.7 GB), including the layers.** Being checked and added in parts to Drive. The nudity checker I tried to use was blocked, so I'm checking by eye.
- **Audio, voice models, weights and arrays (about 26,000 files, 15.8 GB).** The voice models the app uses are inside the full app build. The rest is listed in the manifest.
- **Third-party library and dataset copies (about 16,000 files):** downloaded code and data, not work done here (node_modules, vendor engines, the StyleTTS2 checkout).
- **Files in folders I was told never to open** (your reference uploads and the reference folders): 11 text files and their images. They were never opened, so they aren't copied.
- **Credential files:** the Venice key and the Runpod key are never copied anywhere.

## State at 01:15

See the end of `DECISIONS_until_0115pst.md` and `GITHUB_BRANCH_TIPS_AT_0115PST.tsv`. Commits after 01:15 are still on their branches. GitHub refused the tags that were meant to mark each branch's 01:15 commit, so use the commit IDs in `GITHUB_BRANCH_TIPS_AT_0115PST.tsv`.
