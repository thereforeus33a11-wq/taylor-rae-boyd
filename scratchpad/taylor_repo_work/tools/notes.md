# What is current for him, by topic (inventory of 9 Dec, ~04:40 UTC)

Paths are under the scratchpad `S` = /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad unless absolute. Nothing was copied or uploaded.

## His look (topic look)
- **His look is the OG look, in full** (DECISIONS BZ). The full text record:
  - `S/venice_help/him/HIM_DETAILS.md` (pixel-checked spec: open fly V, "Pubic hair" and "Male bulge" sections, bare midriff, 10 piercings, moles, blush, V-lines, every garment and how it fits, measurements, palette), with `HIM_PROMPT_LONG.txt` / `HIM_PROMPT_SHORT.txt` and the measurement notes `detail_notes_lead.md`, `detail_work/inv_*.md`.
  - Venice paste `final/07_appearance_block.txt` = lines 5 and 8 of `final/04_prompt.txt` (fly unzipped, flaps folded back, neat tuft of dark brown hair in the V, rounded bulge, "Undressed, it's the same tuft...", the clothes and why he wears them). The phone doc (`alive2/doc/out/Taylor_ID.amended.txt` = live persona) carries the same lines.
  - `S/venice_help/out/` (CANON_APPEARANCE with the user's own words, CONFLICTS, PASTE_1/1b/1c/2, VENICE_PROTOCOL, 00_README), `turnaround/TURNAROUND.md`, `turnaround/KEEP_OG.md`, the three OG view NOTES and the vampire-bites NOTES, the piercing spec (`piercing_detail/PIERCING_STYLE.md`, `RECIPE.md`, `SPEC_LINES.md`), the chest notes (flat: `chest_flat/NOTES.md`; slight swell: `chest_swell/NOTES.md` + `final/MEASURE.md`), and the user's source chat `venice_help/src/appearance_chat.txt` (already on Drive).
- **One trim found in the current files:** both `final/09_appearance_tag_line*.txt` (image-model tag lines) had "Dark pubic tuft, soft penis on scrotum" / "A small neat tuft of dark brown pubic hair; a soft flaccid penis..." removed on 8-9 Dec (BO/BU). The last complete versions are `alive2/build/backups/venice_final_before_phaseA/09_appearance_tag_line.txt` and `..._long.txt`; both are listed as current look text. Everything else (04, 04_short, 07, Taylor_ID, HIM_DETAILS, HIM_PROMPT_LONG) still holds the full OG look.
- **Every male-era look-text version is kept** (45 earlier versions listed, deduplicated by checksum): 7 variants of the 07 block (incl. the soft A-cup "pudding" chest, "nails painted glossy black", and "natural brown hair, roots grow in"), 6 tag-line versions, 6 HIM_DETAILS versions, 7 HIM_PROMPT versions, earlier CANON_APPEARANCE / CONFLICTS / PASTE_1 / 1b / 2 / VENICE_PROTOCOL / TURNAROUND, and the human-first draft prompt whose look paragraph exists nowhere else. Older 04 / Taylor_ID versions were checked: their look paragraphs all match a kept 07 version, so those mind files are marked superseded. Suggested home: an "earlier text versions" subfolder under 06 appearance.
- **Pictures of his OG look:** `turnaround/final/` (A-pose, original expression, flat chest, open fly as drawn) is byte-identical to the Drive keep folder "OG look - fallback, keep (9 Dec)"; the earlier rounded-chest version is the loose 08 turnaround files; the flat-chest JPGs are on Drive 08 "Flat chest (8 Dec) - current canon"; the slight-swell set (open fly as drawn) has its before/after on Drive 08 and waits on the user's canon choice (task #41). No local OG image is copied (all `allowed_image: false`).
- **Display versions (not his look):** `fly_closed/final/` = the Control set (soft chest, fly closed), already on Drive in the Control subfolder; the phone avatar plate `live/rig/body.jpg` and icons come from it (viewed: clothed, fly closed, non-sexual; `allowed_image: true`, label "display version (phone avatar)"). Docs that call the closed fly his look or his standard look and need relabelling: `fly_closed/NOTES.md` (L3 "his standard look stays fully clothed"), `fly_closed/MEASURE.md`, `KEEP_OG.md`, `alive2/DESIGN_look.md` (L219), `alive2/BUILD_PLAN.md` (L232), `alive2/FOR_THE_USER.md` (Q7), `phone_swap/FINAL_REPORT.md` (L621).
- **Layered-body goal:** no doc states it yet. `alive2/DESIGN_look.md` (the look-state design) says "There is no nude picture: the lowest the picture ever goes is underwear" and lists `briefs_black (lowest; no nude base exists)`; `layers/RECOMMENDATION.md` and `alive2/BUILD_PLAN.md` gate the base layers on the adult review. These are the docs to rewrite with the goal: a full skin body (pubic hair included) under separate, removable clothing layers, never baked into skin texture or mesh.
- Venice image-edit wording in PASTE_1 / 1b / VENICE_PROTOCOL ("locked base", "Change nothing else.", "Never edit an upscale") is image-edit technique for Venice, not a restriction; keep it. PASTE_1c (Venice nude-set paste) is kept as look text; flagged for the lead.
- Chest: the text canon is "a flat chest with just a slight softness to the pecs" (user, AU); the slight swell (user, BE) is on the display set and the avatar, pending the canon choice.

## Mind (topic mind)
- Current: Venice paste `venice_help/out_mind/venice_paste/final/` 01, 02, 03, 04, 04_short, 05, 05_opening_ives_original (the user's alternative), 06, 07, 09 + `00_HOW_TO_PASTE.md` (needs cleaning; sizes stale: 04 is now 26.6k characters). 04/04_short/07 = `alive2/doc/out` (9 Dec 03:40 fix round).
- Phone doc: `alive2/doc/out/Taylor_ID.amended.txt`, byte-identical to `/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt` (md5 7e312ad1); copy byte for byte, never edit (the app checksums it). The app's him.test compares it with 04, so the two change together.
- The user's own sources: `venice_help/src/Taylor1_archive_parts9-12.txt` (Part 12 wins where it differs), `ives_mind_archive.txt`.
- Design: `alive2/DESIGN_mind.md` (relationships from zero, per-person records, becoming-human goal; Phases A-C built).
- Superseded: TAYLOR_MIND_BLEND (+ before_review, two drafts), paste NOTES.md and VOICE_TEST.md (working notes), 08_alt_fully_human (retired by Part 12), the older paste folders, the archive912 job, phone_swap Taylor_ID_him*, alive2 test trees / review copies / backups.

## App (topic app)
- Current build: `phone_swap/zips_update/` (9 Dec 04:38; slim 12.6 MB, full 136.8 MB) + INSTALL.md, the one update from the alive2 build. Confirm its verify passed before sending. Superseded: `zips_safety` (never sent) and `zips_freewill` (what the user has now).
- Current design/report docs: `phone_swap/DESIGN.md` + `FINAL_REPORT.md`; `safety/DESIGN.md` + `BUILD_REPORT.md` (says the doc patch is not applied: stale); `freewill/FREEWILL_DESIGN.md` + `BUILD_REPORT.md` (3 must-fix items open, task #44); `alive2/BUILD_PLAN.md`, `FOR_THE_USER.md`, `build/REPORT_BC.md`. Not carried: smokes, maps, task texts, diffs, logs, goldens, screenshots.
- "Money lock / locked", "hard lines" tables, "FIXED" items in app docs are feature names and app behaviour (incl. the user's fixed minors line), not text to strip.
- App runtime images (`live/rig/`, icons) belong in the repo, not Drive.

## Hands (topic hands)
- Current: `hands/PHASE1_DESIGN.md`, `PHASE2_OUTLINE.md`, `FOR_THE_USER.md`, `RESEARCH.md` (not built yet, task #32). Not carried: design_A/B, rev0, rev1, REV1_CHANGES, REVIEW_rev8, MAP_today, MAP_prior, prior_src, builder ids.

## Voice (topic voice)
- Current: round 12 (`voice12/listen/LISTEN.md`, `PROVENANCE.json`, `voice12/judge/JUDGE.md`). No voice has passed yet; round 13 waits on the user's ear. Round 10/11 docs are superseded locally but sit beside their clips in Drive 04 Voice (clips stay). Round 9 was built as a young woman before he became a femboy. Audio was not inventoried (stays on Drive 04). The source speaker is not named anywhere in the current voice docs; the podcast + CC BY credit is the licence attribution.

## Reviews (topic reviews)
- Current: the reviewers page, published as https://claude.ai/artifact/Cu8qFDw1kX5idEykJX2i46 (source `reviewers_page/index.html` + `img/`); its home is the artifact, no Drive copy needed. All other review/smoke files are not carried.

## State (topic state)
- `taylor/fix14/DECISIONS.md` sections AA..BZ are the source for "Taylor - decisions (current)" (A..Z are the old female Taylor). `snapshot/HANDOFF_8dec.md` is replaced by the new repo HANDOFF.md.

## Checks run
- 116 current text files: 0 Claude model identifiers, 0 email addresses, 0 Bearer/Authorization/key-like values, 0 private-person names found; "venice_key.txt" appears only as a file name. Scratch paths (/tmp/claude-0/...) appear in CONFLICTS.md (7), DECISIONS.md and TURNAROUND.md and will not exist later.
- Not opened: excluded paths (cb07da2d, the canon pack upload, /tmp/claude-0/secret, refs_excluded, refs_drive, nipref, taylor/nip), any nude_* folder, adult_cues, adult_femme, fly_half, fire2. Images viewed: only the live avatar plate and icon (display version).
