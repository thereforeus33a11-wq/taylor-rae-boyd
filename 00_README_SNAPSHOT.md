# Taylor: snapshot at 01:15 AM PST, 10 Dec 2026 (09:15 UTC)

You asked me to pause everything and upload all progress, notes, updates, logs and work as it stood at 01:15 AM PST, with nothing from after it. This snapshot is that.

**How the cutoff was applied**
- **Files:** a file is in only if it was last changed at or before 09:15:00 UTC. Anything changed after that is left out. Every left-out file is named in `AFTER_CUTOFF_EXCLUDED.txt`.
- **Logs that run past the cutoff:** two are cut at the line rather than dropped.
  - `DECISIONS_until_0115pst.md` is the decisions log up to its last entry before 01:15. It stops before the first later entry (GH).
  - `session_transcript_until_0115pst.jsonl` is the main work log up to its last line stamped before 01:15 (09:14:55 UTC). In this copy:
    - your email address is replaced with "[owner email removed]";
    - the 124 pictures embedded in it (images viewed or pasted during the work) are replaced with "[image removed from this copy]", for the same reason as the images below.

    Nothing else in it is changed.
- **One file restored:** after 01:15, a stopped job overwrote `chest_restore/patch_B.png`, but its own pre-change copy survived. That copy is used here. I checked it: applied to final_E2_MB it rebuilds the 01:15 `now_B.png` exactly, pixel for pixel.
- **What I added:** this README, `MANIFEST_ALL.tsv`, `AFTER_CUTOFF_EXCLUDED.txt` and `GITHUB_BRANCH_TIPS_AT_0115PST.tsv`. I wrote them at the pause only to describe the snapshot.
- Nothing inside the snapshot was edited, rebuilt or redone.

## What is in it

| Part | What |
|---|---|
| `scratchpad/` | Every text file of the work: code, specs, plans, notes, reports, reviews, test results, logs, JSON data, prompts and build scripts. Original folder layout. |
| `claude_project/workflows/` | The script of every workflow that ran. |
| `claude_project/workflow_journals/` | Each workflow's journal, with every agent's returned result, for every run whose journal was last written before 01:15. |
| `session_transcript_until_0115pst.jsonl` | The main work log, cut at 01:15 as described above. |
| `DECISIONS_until_0115pst.md` | The decisions log, cut at 01:15 as described above. |
| `look_clothed_current/` | His current clothed look as of 01:15. See the list below. |
| `MANIFEST_ALL.tsv` | Every file in the work area, packed or not: path, size, time changed (UTC) and status. |
| `GITHUB_BRANCH_TIPS_AT_0115PST.tsv` | Each GitHub branch's commit at 01:15, its commit now, and how many commits came after. |

**`look_clothed_current/` holds:**
- `head_sizes/`: all six head sizes (h08, h16, h21, h32, h44, hog), the unchanged head ("now"), and both lineups. All have the jaw-corner fix.
- `chest/`:
  - `now_B` and `h32_B`, his breasts under the black crop tee;
  - `patch_B`, the chest patch;
  - the four candidates and the comparison sheet.
- `final_E2_MB.png`, the base body.

## What is not in it, and why

- **Other images (about 42,000 files, 20.7 GB):**
  - Most are build intermediates: crops, check sheets, packs and zooms.
  - I can't verify each one is clothed. Some earlier work folders hold nude art, including art of the earlier bodies that you've said aren't him. So I packed only the clothed look set above.
  - His earlier look versions are already in your Drive, in the Taylor folder, under 02.
  - Every image is listed in `MANIFEST_ALL.tsv`.
- **Audio, voice models, weights, arrays and zips (about 26,000 files, 15.8 GB):** too large for these uploads. Each is listed in the manifest.
- **Third-party library and dataset copies (about 16,000 files):** downloaded code and data, not work done here. Examples: node_modules, vendor engines and the StyleTTS2 checkout.
- **Raw agent transcripts (6.3 GB):** the complete step-by-step logs of each helper agent. Each agent's final result is already in the workflow journals.
- **Left out on purpose (593 files):**
  - files in folders I was told never to open or that were quarantined;
  - anything nude;
  - credential files (the Venice key and the Runpod key are never copied anywhere).

## State at 01:15 (from the decisions log and the branch tips)

See the end of `DECISIONS_until_0115pst.md` and `GITHUB_BRANCH_TIPS_AT_0115PST.tsv`. Commits after 01:15 are still on their branches. On GitHub, the tags `snapshot-0115pst/<branch>` mark each branch's 01:15 commit.
