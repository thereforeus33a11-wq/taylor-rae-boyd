# Pilot result (independent judge), 2026-12-10 about 07:25 UTC

## Verdict: no verdict possible. The pilot has not been run.

There is nothing to judge. No route is named for any piece type, and no piece type is declared failed. A type that was never tried has not "failed every route", so the nude base does **not** go to the lead on this basis. The pilot (CANON_PLAN §4.3 items 2-6) has to run first, then a judge reads it against `pilot/BARS.md`, which stays as written.

| Piece type | Primary | Fallback | Status |
|---|---|---|---|
| Nude base | none | none | not run: no candidates, no numbers, no anatomy review |
| Garment fabric | none | none | not run |
| Clothed new view | none | none | not run (only the proxy renders exist, see below) |
| Layer split | none | none | not run (the tool is installed on Pod A, but nothing has been tried on the clean front) |
| Hands | none | none | not run |

## What I checked
- `canon/pilot/` holds only `BARS.md` (05:41). **`PILOT.md` does not exist**, and there are no numbers, previews or picks.
- Pod queue (`canon/pods/queue/{A,B}/done`): 5 jobs, all track W2 setup: venv and layer-split installs on A, a Blender smoke test and a listing on B. None is a pilot job. Nothing is pending or running.
- Pod B's art disk (`/root/art`, a listing only): setup, models, proxy, smoke, out, jobs and logs. There is no pilot folder. Pod A is stopped. Per `proxy/FIT.md`, "Pod A was not used", and pod A would have run the nude base, garment, layer-split and hand items.
- `ledger.md`, last line 07:19: "W2 part 2 (proxy) done ... hold W2proxy released ... Image models. None were called." W2 has covered pilot item 1 (time to first image: Pod A about 6.1 min, Pod B about 6.5 min from a fresh disk; clean path about 3.2 and 3.9 min) and the proxy fit. Items 2-6 were never started.
- Re-measuring: there are no returned previews or picks to sample, so I re-measured nothing. I looked at no nude-base candidate because none exists. I called no image model and spent nothing on Venice. Pod time for this check is one listing call on Pod B, which was already running.

## Things the pilot run must settle before it starts (from what I found)
1. **Bar 1 replacement has triggered.** `clean/JUDGE.md` landed at 06:04, after `BARS.md` and before any pilot result. So, under BARS' own rule, its crispness bar replaces bar 1. But JUDGE.md is a **rater bar** for the clean master: 2 of 3 raters score it 2+ crisper, faithful 8+, artefacts 7+, plus IoU 0.99, edge shift under 1 px and region ΔE 3 or less. It is not a σ number, and its round ended with **no winner**. The pilot owner must write down, **before any result**, how that bar applies to pilot candidates (for example, the σ ≤ 0.35 stays as a recorded code number and JUDGE's rater test is added, or the lead rules on it). It must not be decided after the numbers are seen.
2. **No 2× master exists.** `clean/master_2x` is empty and `clean/RESULT.md` has not landed. Bar 1 says "measured on the 2× master after FINISH". Until a 2× exists, the pilot measures the provisional 2× (the provisional restore plus code re-ink, as BARS allows) and records that it did.
3. **Nude base, items 2 and bars 7-10:** on T5 only, full figure with his head in every frame, both framings (shrunk full frame and the full 1× frame with the unmasked figure fixed), and explicit-zone numbers on their own line. The anatomy reviewer sees full figures, with any zoom only beside the full figure in the same image. No headless or zoomed generative step anywhere in that zone. Nothing to Venice.
4. The watchdog fix (the 409 on stopAt for a stopped pod) is patched in `podq.py` but the running daemon (pid 10728) has not restarted, so a pilot job queued for stopped Pod A may not auto-start. The daemon also still caps at $130 until it restarts (the lead raised the cap to $215). Restart the daemon, or start A by hand and log it, before queuing the pilot.

## Next step
Run CANON_PLAN §4.3 items 2-6 on the pods, against the bars in `BARS.md` and the bar-1 note above. Write `pilot/PILOT.md` with every run's resolution, seed, denoise, controls, seconds per image and numbers. Then call a fresh judge. Spend so far: canon pods about $6.0 (daemon counter at 07:20), Venice $0.
