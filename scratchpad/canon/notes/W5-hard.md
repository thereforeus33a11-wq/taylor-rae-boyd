# W5 hard parts — STOPPED at the disk check (nothing built)

Date 2026-12-10 09:07.

## What happened
- The disk check before starting showed / (which holds the scratchpad and /tmp) at 290 MB free
  (df: 258020 MB size, 70170 MB used, 290 MB avail, 100%). Checked twice, same result.
- CANON_PLAN §1 floor is 1.2 GB free: below it, stop and report. So W5 was not started.
- Load average was 38 (4 CPUs), far above the ~9 expected, so other jobs are running and
  may be filling the disk.
- The scratchpad is 46 GB in total. I deleted nothing, because those files belong to other tracks.

## Made
- Nothing under canon/outfit/. No pods, no Venice calls, no spend.

## Needed to resume
- The lead frees disk to at least 1.2 GB (better 2+ GB, since W5 writes about 12 to 20 layer PNGs
  of full-frame RGBA plus check sheets), then re-runs W5 as briefed.

## Fix pass, 09:08 to 09:10: still stopped, still below the floor
- Disk on / went from 276 MB free to 246 MB free while I looked. It is still under the 1.2 GB floor,
  so W5 was not re-run. Nothing was built and nothing was deleted (the files belong to other tracks).
  No pods, no Venice calls, no spend. The only write is this note.
- Load average is 38 on 4 CPUs.
- What is writing to the disk now (bytes changed in the last 20 minutes, read-only check):
  - scratchpad/chest_restore/work: about 256 MB in 20 minutes. It holds 94 files, 373 MB in all,
    mostly *_mask.npy files (Wg1xx, Wq1xx, V0xx). This is the main thing using up the disk.
  - /root/.claude/projects session transcripts and subagent logs: about 100 MB.
  - clean/master_G3/work/in: about 24 MB (the clean-G3 job inputs).
  - hands_build/lanes/H8, H9, H11 live2 test data and body shots: about 40 MB.
- Biggest scratchpad folders: taylor 23.9 GB, voice7 3.3 GB, phone_swap 2.2 GB, voice5 1.4 GB,
  new_body 1.1 GB, drive_pkg 1.0 GB.
- CPU load comes from: the voice13 meter run (voice8/meter/youth_meter.py), node unit tests
  (livesight, mind), agtmp/simq.mjs, and about 5 headless browser GPU processes (live2 and hands_build checks).
- What the lead needs to do: stop chest_restore from writing masks to disk (move them to /dev/shm
  or to its pod), free at least 1.2 GB (2+ GB is better), ideally from old taylor/voice7/phone_swap scratch,
  then re-run W5-hard.

## Fix pass 2, 09:09: still stopped, still below the floor (verifier's must-fix 2 not met)
- df: / has 262 MB, then 259 MB free (258020 MB size, 100% used). Floor is 1.2 GB. So W5 was not run,
  and must-fix 1 (build the layers) cannot be done until the disk is freed.
- canon/ itself is 9 MB, so this track has nothing of its own to free. I deleted nothing from other tracks.
- Still writing to disk: chest_restore/work is 373 MB (its *_mask.npy files), and the hands_build H9
  live2 test runs keep leaving 21 MB original_wallpaper.png copies under
  hands_build/lanes/H9/live2/vcheck/l2m/testdata/life_run_*/ (a new one every few minutes).
- Load average 34-35 on 4 CPUs (should-fix): when W5 re-runs, the layer painting and check sheets
  should run in /dev/shm with only picks written to canon/outfit, or on a small art pod.
- No pods, no Venice calls, $0 spent, no forbidden paths opened. The only write is this note.
- Needed from the lead: free at least 1.2 GB (2+ GB better) on /, for example by moving
  chest_restore masks to /dev/shm or its pod and clearing the H9 testdata leftovers, then re-run W5-hard.
