# 00 START HERE: Taylor project status

Last updated 5 December 2026. This folder holds every finished, failed and in-progress piece of the Taylor Rae Boyd project that could be uploaded.

## Folder map

| Folder | What is in it |
|---|---|
| [01 Art - current](https://drive.google.com/drive/folders/11fsLRrheqlVjMRDkxnj-6UiHPZVoZWmx) | The newest turnaround: front, her-left, her-right and back, each clothed and bare, plus the two progress sheets. |
| [02 Art - every version](https://drive.google.com/drive/folders/1JxDoKUlaZEa0fLFLEzADj55Kzc0eJJNZ) | Every version from v01 to v14a, one subfolder each, plus "zz rejected and failed attempts" (contact sheets). |
| [03 Docs, spec, decisions, research](https://drive.google.com/drive/folders/1nn306op-MEYTd-JNlXMwoXo4Is9F1fiX) | Corrected copies of your docs, the change list, the art decisions log, open questions, the tan-line and freckle research, art reviews and artist notes, and the AI brain choice. |
| [04 Voice](https://drive.google.com/drive/folders/1ch-azUi5PWoLDRCzUjA_jj2JavqNocR1) | Voice decisions and research, the clips to listen to, and every audition (mp3, zipped). |
| [05 Live app](https://drive.google.com/drive/folders/1L2tyTIipQOegRg8z6CFNytsVisrRo9cL) | Empty for now: both app zips are over the upload limit (see below). |
| [06 Code, tools, notes and logs](https://drive.google.com/drive/folders/1-xKApAIFkjWvirQcEVBqfTGi2ZiUKuYp) | Tool code, notes and logs (zipped), and LIST_OF_EVERY_FILE, which lists every file in the workspace, including the ones not uploaded. |

## Done

- **Art, front and back (v14):** natural freckles, real two-step tee tan, pinker strip, butt freckles, light body scatter. Final for this round.
- **Your docs:** discrepancies against the original images fixed. Every change is listed in CHANGES.
- **Brain (AI model):** chosen and tested. Main brain is Venice's Gemma 4 26B uncensored; fallback is the role-play model. See 03 / brain.
- **Live app:** loads the corrected Taylor_ID. All tests pass except one timing test that flakes under load (it failed before the change too).
- **Research:** real tan lines and butt freckles, applied in v14.

## In progress

- **Front face (your note: "should be facing straight ahead").** None of the original images shows her face square-on, so the front head is being built from the two near-front panels ("Welp, we're on American soil..." on page 1 and "My head... ugh" on page 2), then turned to a true 0° and made symmetric. The first pass is done and under review. The v14 front had a slight three-quarter turn, which caused the "off" look.
- **Side views (v14 final):** the clean side views are in 01 now; the final side views with freckles go in when that job finishes.
- **v15:** all four views get the new front head, strict 90° side profiles, the nipple barbells and bumps on the shirt, the side-view height fix, and fixes for the last review defects (a shadow band along the tan line on the back, a flat colour patch, the front arm asymmetry).
- **Voice, natural and emotional:** the flat base voice (Kokoro) and the b22 hybrid are dropped, as you asked. A new round is aiming for a natural, lively, emotional voice that fits her. New clips go in 04 / clips when it finishes.

## Failed or dropped (kept for the record)

- **Voice:**
  - The Kokoro base voice sounded flat and monotone, so it was dropped.
  - Carrying the accent onto another voice with Qwen didn't work.
  - Higgs and Dia2 only produce General American voices.
  - One Piper build on the GPU server failed.
  - All of these auditions are in 04 / all auditions.
- **Art:** the rejected and failed attempts are in 02 / zz rejected.

## What is not in Drive, and why

The Drive connector can upload about 7.5 MB per file. These files are bigger, so they are **not uploaded**:

- **Art:** v01 taylor_turnaround.png (8.6 MB).
- **Voice audition zips** (about 7.5 to 9.5 MB each):
  - round5_qwen_design_auditions parts 01 to 04;
  - round6_accent_bakeoff_30 parts 01 to 05;
  - voice2_character parts 01 to 08.
- **Code, notes and logs:** code_notes_logs parts 01 to 03.
- **The live app:**
  - taylor-live.zip (12.3 MB), the app;
  - taylor-live-full.zip (136 MB), the app with models.

About 11 GB of intermediate files (raw generations, model weights, caches) were also left out on purpose. LIST_OF_EVERY_FILE in folder 06 names each one.

**Note:** the workspace these files live in is temporary. Anything not in Drive (or saved some other way) will be gone when the session ends.

### Options for the missing files

1. **Repack into parts under 7 MB and upload** (recommended). Nothing is lost; you unzip the parts together.
2. **JPG copy** of the one big PNG (v01 is an old version anyway).
3. **Connect your computer** with Remote Control in the Claude desktop app, so the files can be copied straight to a folder on it.

## Sharing warning

This "Taylor" folder is currently shared as **anyone with the link can edit**. It holds the nude reference art. Setting it to **Restricted** in Drive's Share menu is recommended. It was left unchanged.

## Questions waiting on you

1. **Voice judge check (about $0.15):** may one public-domain recording of a real East Texas woman be used only as a test item, to check that the accent judge scores real speech correctly? It would never be used as her voice.
2. **Accent fine-tune ($11 to $14):** may the voice model be fine-tuned on 50+ public-domain Southern speakers, so the accent comes out naturally? Again, no single person's voice would be copied.
3. **The over-limit files:** which option above do you want?
