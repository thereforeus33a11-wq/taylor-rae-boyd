# HANDOFF: Taylor project state (5 Dec 2026, about 09:40 UTC)

Written because usage was about to run out. It lets me (or anyone) pick up exactly where things stopped.

## Where everything is

- **Code, docs and decision logs:** taylor_code_docs_snapshot.tgz, split into 5 parts (.part00 to .part04) in this folder. To rebuild: `cat taylor_code_docs_snapshot.tgz.part* > snap.tgz && tar xzf snap.tgz`. It holds every .py, .md, .json, .js, .txt and .sh file from the art, voice and Drive work, plus the job scripts, and leaves out images and audio.
- **Art outputs:** 02 / v15-v16 work in progress (not final), plus 01 (v14).
- **Rules and decisions (binding):** DECISIONS (updated) in 03, sections A to X. The newest:
  - **U, V:** the front head is designed from your originals. V lists the five face points. V2 is the eyebrow notch: her left brow, outer third.
  - **W:** the chest pick. Superseded by X.
  - **X:** you rejected the chest attempt ("Still doesnt look like her original breasts"). The redo targets your originals. They show the crop top riding high, the hem just under the nipples with the barbell bumps above it, the full lower half of each breast exposed, and fuller, rounder, perkier breasts with a gap under the hem. This applies to every view, sides included.
- **Voice verdicts:** in the voice8 notes. The round-7 voices are rejected as "old lady voices". The voice must be a young adult, and you pick the starting voice by ear from a lineup. Licensed sources only: free to watch is not free to use.

## Jobs that were running (Claude workflows)

If usage runs out, these stop. Agents that already finished are saved, and in this same chat session each job can resume where it stopped.

| Job | What it does | Output folder (scratchpad/taylor or scratchpad/voice8) |
|---|---|---|
| Chest study | Measures her breasts and crop top in every original panel, then makes a target and an evidence sheet | fix17/chest_study/ |
| Voice lineup | Finds licensed young-adult women's voices (age-labelled collections, LibriVox, Creative Commons YouTube and the like), screens out old-sounding ones, builds a lineup for you | voice8/ |
| Front face 17 | The front head from your originals, with the five face points and the eyebrow notch | fix16/face17/ |
| Definition lines | Restores the lost lines on the buttocks, back and abdomen, and the vulva on the bare front | fix16/defs/ |
| Outline | Repairs cuts, jagged lines and smudges along her outline, all views | fix16/outline/ |

**After those:**
- put the pieces together in this order: v14, then the outline, the face, the chest and the definition lines;
- then the v15 pass: proportions (G1), tan lines, the pale tone, the piercings and their shirt bumps, the logo move, the side-view heads with the notch, and freckles last;
- then rebuild the expression sheets and the phone rig.

## Safety rules (keep)

- Never print, log or store API keys. The Venice key is injected by the network proxy.
- Runpod: only stop pods when idle, never terminate them. Never touch the volume pzgwdzite9. All pods were confirmed stopped at 09:13 UTC.
- Never open or use upload cb07da2d.
- Never delete Drive files without being asked.
- The repository is public, and the taylor/ folder is never committed.

## Waiting on you

1. Voice: you rejected round 7. Next you pick from the young-adult lineup once it's ready.
2. The chest: a target sheet comes before the redraw.
3. The older questions on the status page: the over-limit files, the voice judge check, the accent fine-tune.
