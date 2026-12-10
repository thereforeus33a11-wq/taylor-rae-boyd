import json, os, hashlib
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
OUT = S + '/taylor_repo_work/manifest_docs.json'
E = []

def p(rel):
    return rel if rel.startswith('/') else S + '/' + rel

def add(src, kind, topic, current, reason, superseded_by='', needs_cleaning=False, what_to_clean='', allowed_image=None):
    E.append({'src': p(src), 'kind': kind, 'topic': topic, 'current': current,
              'superseded_by': p(superseded_by) if superseded_by else '',
              'needs_cleaning': needs_cleaning, 'what_to_clean': what_to_clean,
              'allowed_image': allowed_image, 'reason': reason})

VP = 'venice_help/out_mind/venice_paste/final/'
HIM = 'venice_help/him/'
OUTD = 'venice_help/out/'
TA = 'venice_help/turnaround/'

# ---------------------------------------------------------------- STATE
add('taylor/fix14/DECISIONS.md', 'doc', 'state', True,
    'Source for the new Drive doc "Taylor - decisions (current)". Only the male-era sections AA..BZ (8 Dec on) carry over; A..Z are the old female Taylor. Later decisions replace earlier ones (e.g. BZ: his look is the OG look; BW: A-pose and expression kept; BO: open fly stays in text).',
    needs_cleaning=True,
    what_to_clean='Rewrite AA..BZ as plain current facts + the user\'s quotes; drop held-line / gate wording that is not the user\'s: AF "This is a hard line, not a settings problem"; AB4 "Hard rule for all art"; BM "This is not up for a vote while he can read under 18" and "the fly closes on the canon views and in the outfit text" (withdrawn by BO/BZ); BO "HELD LINE: images I make or ship ... do not show pubic hair"; BV "quarantined: never shown, shared or reused"; AV "MY LINE (unchanged)"; BK "Hard rule: it does not go to the user"; workflow ids, pod/spend chatter. Start with a "His look" section (OG look, layered-body goal, user quotes). Keep the user\'s own fixed minors line (AP) as the user\'s choice.')
add('snapshot/HANDOFF_8dec.md', 'doc', 'state', False,
    'Handoff of 8 Dec (male era, written before the free-will/safety/alive2 builds and the look decisions BM-BZ). Replaced by the new repo HANDOFF.md.',
    superseded_by='/home/user/taylor-rae-boyd/HANDOFF.md')
add('snapshot/HANDOFF.md', 'doc', 'state', False, 'Handoff of 5 Dec: old female Taylor. Not carried.',
    superseded_by='/home/user/taylor-rae-boyd/HANDOFF.md')
add('snapshot/list.txt', 'doc', 'state', False, 'File list for the 5 Dec code snapshot tgz (female era). Work file.')

# ---------------------------------------------------------------- MIND (Venice paste, current)
add(VP + '01_name.txt', 'paste', 'mind', True, 'Venice field: Name. Current.')
add(VP + '02_description_short.txt', 'paste', 'mind', True, 'Venice field: short description card. Current.')
add(VP + '03_long_description.txt', 'paste', 'mind', True, 'Venice field: long description. Current (8 Dec 18:54, archive Parts 9/10/12 applied).')
add(VP + '04_prompt.txt', 'paste', 'mind', True,
    'His Venice mind prompt, current (9 Dec 03:40, alive2 fix round; same bytes as alive2/doc/out/04_prompt.txt). Holds his full OG look in lines 5 and 8 (open fly V, dark tuft, bulge, midriff, clothes and why). The app\'s him.test checks the phone doc against this file, so the two change together.',
    what_to_clean='None found. Identity text: keep as is. Its "Anything sexual is between grown adults ... anyone under 18 never come into it" line is the user\'s kept minors line (AP), not a disclaimer.')
add(VP + '04_prompt_short.txt', 'paste', 'mind', True,
    'Shorter 04 for when Venice says the prompt is too long. Current (9 Dec 03:40). Same look lines as 04.',
    what_to_clean='None found (same minors line as 04, kept).')
add(VP + '05_opening.txt', 'paste', 'mind', True, 'Venice opening message (Easter church clothes memory). Current.')
add(VP + '05_opening_ives_original.txt', 'paste', 'mind', True, 'The user\'s original Ives opening line, kept as the user\'s alternative choice for the Opening field.')
add(VP + '06_model_tools.txt', 'paste', 'mind', True, 'Venice model, reasoning and tool switches (Venice model name only). Current.')
add(VP + '07_appearance_block.txt', 'paste', 'look', True,
    'His look block, current (= lines 5 and 8 of 04). Full OG look: open fly with both flaps back, small neat dark tuft in the V, bulge under the denim, bare midriff, piercings, moles, blush, the clothes and why he wears them.',
    what_to_clean='None. Keep word for word.')
add(VP + '09_appearance_tag_line.txt', 'paste', 'look', True,
    'Short image-model tag line, current file (9 Dec 00:52). NOTE: this version DROPS "Dark pubic tuft, soft penis on scrotum" (lead decision BO/BU, because these lines instruct image models directly). The full version with every OG detail is alive2/build/backups/venice_final_before_phaseA/09_appearance_tag_line.txt (listed below, kept).',
    needs_cleaning=True,
    what_to_clean='Trimmed vs his OG look (pubic tuft and genitals removed). Lead to decide: restore the full line from the before_phaseA version, or keep this as a labelled display/image-prompt variant next to the full one. "never childlike" is part of the adult descriptor, not a disclaimer.')
add(VP + '09_appearance_tag_line_long.txt', 'paste', 'look', True,
    'Long image-model tag line, current file (9 Dec 00:52). NOTE: drops the last sentence "A small neat tuft of dark brown pubic hair; a soft flaccid penis resting on top of the scrotum, pointing down." The full version is alive2/build/backups/venice_final_before_phaseA/09_appearance_tag_line_long.txt (kept).',
    needs_cleaning=True,
    what_to_clean='Trimmed vs OG (pubic tuft + genitals sentence removed). Same lead decision as the short line.')
add(VP + '00_HOW_TO_PASTE.md', 'doc', 'mind', True,
    'How to paste him into Venice. Current guide for the current paste, but a few facts are stale (says the prompt is "about 25.0k characters"; 04 is now 26.6k after the 9 Dec fix round).',
    needs_cleaning=True,
    what_to_clean='"Paste each file whole and change nothing inside it."; "Do not delete the Ives mind and do not paste over it."; Step 5 "Don\'t paste these" list naming retired 08 ("Don\'t paste anything from it"); "There is no nude reference of the new look yet. Leave that slot empty"; "Never cut the sections ..."; "Fully human version: retired" paragraph; update sizes and dates.')
add(VP + '08_alt_fully_human.txt', 'paste', 'mind', False,
    'Retired alternative ("fully human, no machine") replaced by the user\'s archive Part 12 (he wants to be human, he is not yet). Starts with a RETIRED banner. Mind text only; no look text in it.',
    superseded_by=VP + '04_prompt.txt')
add(VP + 'NOTES.md', 'doc', 'mind', False,
    'Working notes: line-by-line provenance of the paste (00 calls it "my working notes"). Line numbers are stale after the 9 Dec fix round; full of RETIRED/Superseded markers. The paste itself is the current text; DECISIONS AC/AE/AR/AW hold the calls.',
    superseded_by=VP + '04_prompt.txt')
add(VP + 'VOICE_TEST.md', 'doc', 'reviews', False,
    'Test run of an earlier paste (8 Dec), marked "Superseded in part" by archive Parts 9/12. Working notes.',
    superseded_by=VP + '04_prompt.txt')

# Older paste folders and mind drafts
for d, why in [('venice_help/out_mind/venice_paste/_before_revision2/', 'paste before revision 2 (8 Dec 12:01)'),
               ('venice_help/out_mind/venice_paste/draft_human-first/', 'human-first draft (8 Dec 11:21)'),
               ('venice_help/out_mind/venice_paste/draft_ives-spine/', 'Ives-spine draft (8 Dec 11:19)'),
               ('venice_help/out_mind/venice_paste/_tools_human-first/', 'draft build tools/template')]:
    add(d, 'paste', 'mind', False,
        'Superseded ' + why + '. Mind files only; its look-text files (07/09/04 look paragraph) are listed separately below as kept look versions.',
        superseded_by=VP)
add('venice_help/out_mind/TAYLOR_MIND_BLEND.md', 'doc', 'mind', False,
    'Mind blend spec of 8 Dec ("Draft for your review ... Nothing has been pasted"). Implemented in the Venice paste; later changes (archive Parts 9/10/12, alive2) are not in it. Decisions D1-D19 are in DECISIONS AC/AE.',
    superseded_by=VP + '04_prompt.txt')
add('venice_help/out_mind/TAYLOR_MIND_BLEND.before_review.md', 'doc', 'mind', False, 'Pre-review copy of the blend spec.',
    superseded_by='venice_help/out_mind/TAYLOR_MIND_BLEND.md')
add('venice_help/out_mind/draft_ives-first.md', 'doc', 'mind', False, 'First blend draft (Ives-first). Merged into the blend spec.',
    superseded_by='venice_help/out_mind/TAYLOR_MIND_BLEND.md')
add('venice_help/out_mind/draft_roots-first.md', 'doc', 'mind', False, 'First blend draft (roots-first). Merged into the blend spec.',
    superseded_by='venice_help/out_mind/TAYLOR_MIND_BLEND.md')

# Phone doc
add('alive2/doc/out/Taylor_ID.amended.txt', 'doc', 'mind', True,
    'His phone doc, current: byte-identical (md5 7e312ad1) to the live app\'s persona/Taylor_ID.txt that the repo copies. A Drive copy lets the user read it; the repo copy is the runtime file. Holds his full OG look (open fly, tuft, bulge).',
    what_to_clean='Do not edit (the app checksums it; copy byte for byte). No meta notes found; "money is locked" is app behaviour.')
add('archive912/Taylor_ID.new.txt', 'doc', 'mind', False, 'Archive-patch doc (sha 93b377a2), applied by the Safety build, then amended by alive2. Its look paragraphs match a kept 07 version.',
    superseded_by='alive2/doc/out/Taylor_ID.amended.txt')
for f in ['phone_swap/Taylor_ID_him.txt', 'phone_swap/Taylor_ID_him.before_fix.txt', 'phone_swap/Taylor_ID_him.before_guards.txt']:
    add(f, 'doc', 'mind', False, 'Earlier phone doc for him (8 Dec). Look paragraphs are in a kept 07 version.',
        superseded_by='alive2/doc/out/Taylor_ID.amended.txt')
for f in ['alive2/doc/out/04_prompt.txt', 'alive2/doc/out/04_prompt_short.txt', 'alive2/doc/out/07_appearance_block.txt']:
    add(f, 'paste', 'mind', False, 'Byte duplicate of the same file in venice_help/out_mind/venice_paste/final/.',
        superseded_by=VP + os.path.basename(f))
add('alive2/doc/out/RESULTS.txt', 'doc', 'state', False, 'Check results of the doc amendment run (work file).')
add('alive2/doc/out/Taylor_ID.amended.diff', 'doc', 'mind', False, 'Diff of the amendment (work file); the amended doc is current.')
add('alive2/doc/out/linemap.json', 'doc', 'mind', False, 'Line map for the amendment tool (work file).')
add('alive2/doc/AMENDMENTS.md', 'doc', 'mind', False, 'Generated old|new|why list of the Phase A doc amendments; all applied in the current doc.',
    superseded_by='alive2/doc/out/Taylor_ID.amended.txt')
for d in ['alive2/doc/before_fixround/', 'alive2/doc_nolook/', 'alive2/review_mech/', 'alive2/doc/testtree/', 'alive2/doc/testtree_base/',
          'alive2/doc/testtree_venice/', 'alive2/doc/testtree_base_venice/', 'alive2/doc/tt_plain/', 'alive2/doc/fulltree/', 'alive2/build/backups/']:
    add(d, 'doc', 'mind', False,
        'Work/test copies of the doc and paste from the alive2 build (test trees, review copies, backups). Look-text versions inside them that differ from the current 07/09 are listed separately below and kept.')
add('archive912/', 'doc', 'mind', False,
    'Archive Parts 9/10/12 reconcile job (RECONCILE.md, PATCH_NOTES.md, FOR_THE_USER.md, staged/, frozen/, test trees): all applied (AW, BU). Its distinct HIM_DETAILS and 07 versions are listed separately below and kept.',
    superseded_by='alive2/doc/out/Taylor_ID.amended.txt')

# Sources (the user's own)
add('venice_help/src/appearance_chat.txt', 'doc', 'look', True,
    'The user\'s Venice appearance chat 6-8 Dec, where he became a femboy (source of his look and the user\'s own words). Already on Drive as file 1ainpJC90GWhQRyxveS5vMofXZ0zpy3pf; no new copy needed.')
add('venice_help/src/Taylor1_archive_parts9-12.txt', 'doc', 'mind', True,
    'The user\'s Venice archive Parts 9, 10, 12 (his interview, interior, relation to being digital). The user\'s own words and the source of truth where it differs (DECISIONS AR). Upload only if not already on Drive.')
add('venice_help/src/ives_mind_archive.txt', 'doc', 'mind', True,
    'The user\'s Ives mind archive (the personality source). Kept because 00_HOW_TO_PASTE tells the user a copy is kept so Ives can be rebuilt; the user also has it in Venice. Upload only if not already on Drive.')

# ---------------------------------------------------------------- LOOK (current)
add(HIM + 'HIM_DETAILS.md', 'doc', 'look', True,
    'His full OG look spec, pixel-checked from the canon front: open fly V, pubic hair section, male bulge section, midriff, every piercing, moles, blush, clothes and fit, measurements, palette. Current (8 Dec 20:19, flat-chest + nipple-bar notes).',
    needs_cleaning=True,
    what_to_clean='Keep every detail. Only meta: L492 inline "*Superseded 8 Dec, late (DECISIONS §AU): ...*" note on the old chest line; heading "4. Never drift (must-keep facts)" could read "Details that stay the same in every view" (content unchanged).')
add(HIM + 'HIM_PROMPT_LONG.txt', 'paste', 'look', True, 'Long image prompt of his look (1400 chars), current; includes the open fly and pubic tuft.', what_to_clean='None.')
add(HIM + 'HIM_PROMPT_SHORT.txt', 'paste', 'look', True, 'Short image prompt of his look (499 chars), current; includes fly and bulge.', what_to_clean='None.')
add(HIM + 'detail_notes_lead.md', 'doc', 'look', True, 'Lead notes on his details from the canon front (input to HIM_DETAILS). Male-era look text.')
for f in ['inv_head.md', 'inv_upper.md', 'inv_lower.md', 'inv_global.md']:
    add(HIM + 'detail_work/' + f, 'doc', 'look', True, 'Region inventory of the canon front (measurement notes behind HIM_DETAILS). Male-era look text, kept.')
add(TA + 'KEEP_OG.md', 'doc', 'look', True,
    'Index of his OG look pictures (md5s, local paths, Drive links to the keep folder and Control subfolder).',
    needs_cleaning=True,
    what_to_clean='L4 "Never overwrite or delete these." -> plain "Kept as the fallback (user: ...)"; label the Control set as the display version (what the phone avatar shows), not his look; drop local scratch paths that will not exist later.')
add(TA + 'TURNAROUND.md', 'doc', 'look', True,
    'His OG turnaround (front, his-left, back, his-right): how each view matches the front, known flaws. Current (8 Dec 20:19, flat chest).',
    needs_cleaning=True,
    what_to_clean='Nude-set gate commentary around the look: L22/L105 "judged the canon face \'borderline, not clearly adult\'", L114 "A head-only crop could read as under 18 ...", L134 nude-generation steps ("Never edit the groin twice in a row"). Keep the view descriptions and flaws list.')
for f, why in [('clothed_back/NOTES.md', 'back'), ('clothed_hisleft/NOTES.md', 'his-left'), ('clothed_hisright/NOTES.md', 'his-right')]:
    add(TA + f, 'doc', 'look', True, 'Build notes of the OG ' + why + ' view (what it shows, measurements, flaws). Male-era look record, kept with the OG look.',
        what_to_clean='Process notes (rounds, prompts); no disclaimers needed removing beyond any nude-gate remarks.')
add(TA + 'vampire_fix/NOTES.md', 'doc', 'look', True, 'Notes of the vampire-bites fix the user asked for (AL), on the OG side views. Male-era look record.')
add(OUTD + 'CANON_APPEARANCE.md', 'doc', 'look', True,
    'His appearance canon from the user\'s Venice chat, with the user\'s own words and timestamps (8 Dec 20:19, flat chest applied).',
    needs_cleaning=True,
    what_to_clean='About 70 "`[LOCKED]`" tags (they mean "the user asked for it or approved it") -> e.g. "[user\'s pick]"; L4 "Adult read (hard rule): he must read as an adult man ..." -> plain fact with the user\'s quotes ("Dont make him a chibi", "You made him a dwarf"); "Superseded" inline notes. Content stays.')
add(OUTD + 'CONFLICTS.md', 'doc', 'look', True,
    'Where his look sources (chat, Ives, the pictures) disagree and how each was settled. Male-era look text.',
    needs_cleaning=True, what_to_clean='Inline "**Superseded 8 Dec, late (log AU):**" notes (L66, L114, L124) -> state the current answer plainly.')
add(OUTD + 'PASTE_1_appearance_chat.txt', 'paste', 'look', True,
    'Venice appearance-chat paste: his look spec (13 lines) + the image-edit method. Current.',
    what_to_clean='"LOCKED SPEC FOR HIM" heading could read "SPEC FOR HIM". "Change nothing else." / "Never edit an unlocked result" are Venice image-edit technique, keep.')
add(OUTD + 'PASTE_1b_turnaround_followup.txt', 'paste', 'look', True, 'Venice follow-up paste for back and side views. Current.',
    what_to_clean='"Change nothing else." / "locked" = image-edit technique, keep. L17 "The nude set comes in my next message" points at 1c.')
add(OUTD + 'PASTE_1c_nude_set.txt', 'paste', 'look', True,
    'Venice nude-set paste (8 Dec 11:48, written for the user to run in Venice with Safe Mode off). Male-era look text, kept as a record per the user\'s 9 Dec message. Chest wording predates the flat chest (BC left it unpatched).',
    what_to_clean='None removed. Flag for the lead: it instructs an image model to make nudes; BC planned to mark it retired, and the project\'s own nude work is off (BW/BS). Store as a record.')
add(OUTD + 'PASTE_2_mind_appearance.txt', 'paste', 'look', True, 'Paste of his appearance into the old Ives mind (Venice). Current (8 Dec 20:19).',
    needs_cleaning=True, what_to_clean='L14 "Hard rule in every block: he reads as an adult man ..." -> plain fact; L68 "SUPERSEDED 8 Dec (late): ..." inline -> current chest answer.')
add(OUTD + 'VENICE_PROTOCOL.md', 'doc', 'look', True,
    'Why the Venice image chat degraded and the step-by-step method (locked base, detail list, groin edits). Current (8 Dec 20:19).',
    what_to_clean='"locked base", "Never edit an upscale", "Never use qwen for clothed work" = image-edit technique, keep. Section 4.c nude prompts: same note as PASTE_1c.')
add(OUTD + '00_README.txt', 'doc', 'look', True, 'Readme for the venice_help/out pastes (what to paste in which order; open look questions). Current.',
    needs_cleaning=True, what_to_clean='"It locks his look (13 lines)"; open-questions list partly answered (chest) -> state answers; step 4 nude set line (same note as PASTE_1c).')
add('venice_help/piercing_detail/PIERCING_STYLE.md', 'doc', 'look', True, 'How each of his 10 piercings looks in 3D (user, AO). Current spec; applied in the canon v3 pass (task #34).',
    what_to_clean='"Must NOT become (any piece): ..." lists are art spec (how not to draw them), keep; "not canon" on the swatch line.')
add('venice_help/piercing_detail/RECIPE.md', 'doc', 'look', True, 'The dimensional-piercing recipe (AZ). Current.',
    needs_cleaning=True, what_to_clean='Title "the locked recipe" -> "the recipe"; L111 "(... do not delete)" on kept model sources.')
add('venice_help/piercing_detail/SPEC_LINES.md', 'doc', 'look', True, 'Exact HIM_DETAILS/prompt lines for the dimensional piercings (dry-run OK, not yet applied). Current.')
add('fly_closed/NOTES.md', 'doc', 'look', True,
    'Notes for the closed-fly set (soft chest, fly zipped): the DISPLAY VERSION the phone avatar shows now, not his look.',
    needs_cleaning=True,
    what_to_clean='L3 "Why. A review of his age cues found that his art can read as under 18 to some viewers, so his standard look stays fully clothed, with nothing showing at the fly." and "The jeans are now zipped and buttoned in every view" -> relabel: "Display version (phone avatar). His look is the OG look with the open fly (HIM_DETAILS)."')
add('fly_closed/MEASURE.md', 'doc', 'look', True, 'Measurements of the closed-fly display set. Label as display version.',
    needs_cleaning=True, what_to_clean='Title "Closed fly on the soft-chest set" -> add "display version (phone avatar), not his look".')
add('chest_flat/NOTES.md', 'doc', 'look', True, 'What changed for the flat chest the user asked for (AU) on the OG views, with measurements. The OG pictures are this flat-chest set.',
    what_to_clean='L63 mentions the old "never change" rule in HIM_DETAILS (history only).')
add('chest_swell/NOTES.md', 'doc', 'look', True, 'The slight chest swell the user asked for (BE). Waiting on the user\'s choice to make it his canon (task #41); today it is on the display version and the phone avatar.')
add('chest_swell/final/MEASURE.md', 'doc', 'look', True, 'Measurements of the chosen swell level s2.')
add('layers/RECOMMENDATION.md', 'doc', 'look', True,
    'Consistency study result: the user\'s layers idea is the core (body base + garment layers + accessory kit + anchor table). Basis for the layered body.',
    needs_cleaning=True,
    what_to_clean='L4 "Everything made in this study is a test copy, NOT CANON."; L87 "Nude set | Stays off (§AU, §AV); nothing here overrides the adult gate"; L111 "The adult gate is unchanged by any of this." Add the repo goal: full skin body (pubic hair included) under separate removable clothing layers, never baked.')
add('layers/IMPRESSION_SPEC.md', 'doc', 'look', True,
    'How the nipple bars show through his thin tee (AS). Values partly replaced by the newer defaults in DECISIONS BE (from S/nipref/FINDINGS.md, not opened here).',
    needs_cleaning=True, what_to_clean='L21 "(OG face, old bust, NOT CANON)"; L117 "the nude set stays off (§AU, §AV) ... adult gate"; update values to BE.')
add('layers/FOR_THE_USER.md', 'doc', 'look', True, 'Plain-words summary for the user of the layers study and the shirt impression.')
add('layers/audit/DRIFT_AUDIT.md', 'doc', 'look', True, 'Audit of past drift between views; its leftover slips are fixed in the pending canon v3 pass (#34).',
    what_to_clean='"read-only derived copy" notes; her-era section 3b (v12-v17) could go.')
add('layers/B_proxy3d/error_table.md', 'doc', 'look', False, 'Study evidence (3D proxy errors), summarised in RECOMMENDATION.md.', superseded_by='layers/RECOMMENDATION.md')
for f in ['layers/A_layers2d/', 'layers/C_modelside/', 'layers/judge_practical/', 'layers/judge_work/', 'layers/writeup/', 'layers/B_proxy3d/work/']:
    add(f, 'doc', 'look', False, 'Study work files (NOT_CANON.txt markers, prompts, measurements, test images).', superseded_by='layers/RECOMMENDATION.md', allowed_image=False)

# ---------------------------------------------------------------- LOOK: earlier text versions (all kept, per the user's 9 Dec message)
KEEPV = 'Earlier male-era version of his look text; kept as the record of what he looked like (user, 9 Dec). '
look_versions = [
    ('venice_help/out_mind/venice_paste/_before_revision2/07_appearance_block.txt', 'paste', 'Look block before revision 2 (8 Dec 12:01).', VP + '07_appearance_block.txt'),
    ('venice_help/out_mind/venice_paste/draft_ives-spine/07_appearance_block.txt', 'paste', 'Look block, Ives-spine draft (8 Dec 11:19).', VP + '07_appearance_block.txt'),
    ('venice_help/out_mind/venice_paste/draft_human-first/07_appearance_block.txt', 'paste', 'Look block, human-first draft (8 Dec 11:21; same bytes as _tools_human-first/appearance_block.txt).', VP + '07_appearance_block.txt'),
    ('venice_help/out_mind/venice_paste/draft_human-first/04_prompt.txt', 'paste', 'Human-first draft prompt; its look paragraph (line 5) is a variant not kept anywhere else.', VP + '04_prompt.txt'),
    ('archive912/paste_orig/07_appearance_block.txt', 'paste', 'Look block after the vampire-bites rename, before the archive reconcile (8 Dec 12:02).', VP + '07_appearance_block.txt'),
    ('archive912/rev1/final/07_appearance_block.txt', 'paste', 'Look block with the soft A-cup "pudding" chest from the user\'s archive (8 Dec 18:54), before the flat chest.', VP + '07_appearance_block.txt'),
    ('alive2/doc/before_fixround/out/07_appearance_block.txt', 'paste', 'Look block variant "long pointed nails painted glossy black" (8 Dec 20:57; same bytes as alive2/build/backups/venice_final_before_fixround/07).', VP + '07_appearance_block.txt'),
    ('alive2/review_mech/doc/out/07_appearance_block.txt', 'paste', 'Look block variant from a review copy: natural brown hair, dyed, roots grow in brown (the user\'s AY-4 answer; today that fact lives in the phone ON YOU block).', VP + '07_appearance_block.txt'),
    ('alive2/build/backups/venice_final_before_phaseA/09_appearance_tag_line.txt', 'paste', 'LAST FULL short tag line (8 Dec 20:19, flat chest) with "Dark pubic tuft, soft penis on scrotum." before BO/BU trimmed it. This is the OG-complete version.', VP + '09_appearance_tag_line.txt'),
    ('alive2/build/backups/venice_final_before_phaseA/09_appearance_tag_line_long.txt', 'paste', 'LAST FULL long tag line (8 Dec 20:19) ending "A small neat tuft of dark brown pubic hair; a soft flaccid penis resting on top of the scrotum, pointing down." OG-complete version.', VP + '09_appearance_tag_line_long.txt'),
    ('archive912/paste_orig/09_appearance_tag_line.txt', 'paste', 'Short tag line before the flat chest (8 Dec 17:54; same bytes in archive912/rev1/final and the chest_flat backup).', VP + '09_appearance_tag_line.txt'),
    ('archive912/paste_orig/09_appearance_tag_line_long.txt', 'paste', 'Long tag line before the flat chest (8 Dec 17:54).', VP + '09_appearance_tag_line_long.txt'),
    (TA + 'vampire_fix/orig/out_mind_venice_paste_final_09_appearance_tag_line.txt', 'paste', 'Short tag line before the vampire-bites rename (8 Dec 12:03).', VP + '09_appearance_tag_line.txt'),
    (TA + 'vampire_fix/orig/out_mind_venice_paste_final_09_appearance_tag_line_long.txt', 'paste', 'Long tag line before the vampire-bites rename (8 Dec 12:02).', VP + '09_appearance_tag_line_long.txt'),
    ('venice_help/out_mind/venice_paste/_before_revision2/09_appearance_tag_line.txt', 'paste', 'Tag line before revision 2 (8 Dec 12:01).', VP + '09_appearance_tag_line.txt'),
    ('archive912/rev1/him/HIM_DETAILS.md', 'doc', 'HIM_DETAILS after the archive reconcile (8 Dec 18:56), soft chest.', HIM + 'HIM_DETAILS.md'),
    ('chest_flat/text/backups/20261208T201934Z/venice_help/him/HIM_DETAILS.md', 'doc', 'HIM_DETAILS just before the flat-chest patch (8 Dec 19:18).', HIM + 'HIM_DETAILS.md'),
    ('archive912/him_orig/HIM_DETAILS.md', 'doc', 'HIM_DETAILS before the archive reconcile (8 Dec 17:39).', HIM + 'HIM_DETAILS.md'),
    (HIM + 'detail_work/HIM_DETAILS.before_vampire.md', 'doc', 'HIM_DETAILS before the vampire-bites wording (8 Dec 17:38).', HIM + 'HIM_DETAILS.md'),
    (HIM + 'detail_work/critic/HIM_DETAILS.before_critic.md', 'doc', 'HIM_DETAILS before the completeness critic (8 Dec 11:58).', HIM + 'HIM_DETAILS.md'),
    (HIM + 'detail_work/apply_fixes/HIM_DETAILS.before.md', 'doc', 'First HIM_DETAILS draft before verifier fixes (8 Dec 11:46).', HIM + 'HIM_DETAILS.md'),
    ('chest_flat/text/backups/20261208T201934Z/venice_help/him/HIM_PROMPT_LONG.txt', 'paste', 'HIM_PROMPT_LONG before the flat chest.', HIM + 'HIM_PROMPT_LONG.txt'),
    (HIM + 'detail_work/HIM_PROMPT_LONG.before_vampire.txt', 'paste', 'HIM_PROMPT_LONG before the vampire-bites wording.', HIM + 'HIM_PROMPT_LONG.txt'),
    (HIM + 'detail_work/apply_fixes/HIM_PROMPT_LONG.before.txt', 'paste', 'First HIM_PROMPT_LONG.', HIM + 'HIM_PROMPT_LONG.txt'),
    (HIM + 'detail_work/apply_fixes/long_draft.txt', 'paste', 'Draft of HIM_PROMPT_LONG (8 Dec 11:49).', HIM + 'HIM_PROMPT_LONG.txt'),
    ('chest_flat/text/backups/20261208T201934Z/venice_help/him/HIM_PROMPT_SHORT.txt', 'paste', 'HIM_PROMPT_SHORT before the flat chest.', HIM + 'HIM_PROMPT_SHORT.txt'),
    (HIM + 'detail_work/HIM_PROMPT_SHORT.before_vampire.txt', 'paste', 'HIM_PROMPT_SHORT before the vampire-bites wording.', HIM + 'HIM_PROMPT_SHORT.txt'),
    (HIM + 'detail_work/apply_fixes/HIM_PROMPT_SHORT.before.txt', 'paste', 'First HIM_PROMPT_SHORT.', HIM + 'HIM_PROMPT_SHORT.txt'),
    ('chest_flat/text/backups/20261208T201934Z/venice_help/out/CANON_APPEARANCE.md', 'doc', 'CANON_APPEARANCE before the flat chest (A-cup wording).', OUTD + 'CANON_APPEARANCE.md'),
    ('review_backup/CANON_APPEARANCE.md', 'doc', 'CANON_APPEARANCE before its review (8 Dec 11:42).', OUTD + 'CANON_APPEARANCE.md'),
    ('chest_flat/text/backups/20261208T201934Z/venice_help/out/CONFLICTS.md', 'doc', 'CONFLICTS before the flat chest.', OUTD + 'CONFLICTS.md'),
    ('review_backup/CONFLICTS.md', 'doc', 'CONFLICTS before its review.', OUTD + 'CONFLICTS.md'),
    ('chest_flat/text/backups/20261208T201934Z/venice_help/out/PASTE_1_appearance_chat.txt', 'paste', 'PASTE_1 before the flat chest.', OUTD + 'PASTE_1_appearance_chat.txt'),
    ('review_backup/PASTE_1_appearance_chat.txt', 'paste', 'PASTE_1 before its review.', OUTD + 'PASTE_1_appearance_chat.txt'),
    ('chest_flat/text/backups/20261208T201934Z/venice_help/out/PASTE_1b_turnaround_followup.txt', 'paste', 'PASTE_1b before the flat chest.', OUTD + 'PASTE_1b_turnaround_followup.txt'),
    ('review_backup/PASTE_1b_turnaround_followup.txt', 'paste', 'PASTE_1b before its review.', OUTD + 'PASTE_1b_turnaround_followup.txt'),
    ('chest_flat/text/backups/20261208T201934Z/venice_help/out/PASTE_2_mind_appearance.txt', 'paste', 'PASTE_2 before the flat chest.', OUTD + 'PASTE_2_mind_appearance.txt'),
    ('review_backup/PASTE_2_mind_appearance.txt', 'paste', 'PASTE_2 before its review.', OUTD + 'PASTE_2_mind_appearance.txt'),
    ('chest_flat/text/backups/20261208T201934Z/venice_help/out/VENICE_PROTOCOL.md', 'doc', 'VENICE_PROTOCOL before the flat chest.', OUTD + 'VENICE_PROTOCOL.md'),
    ('review_backup/VENICE_PROTOCOL.md', 'doc', 'VENICE_PROTOCOL before its review.', OUTD + 'VENICE_PROTOCOL.md'),
    ('chest_flat/text/backups/20261208T201934Z/venice_help/turnaround/TURNAROUND.md', 'doc', 'TURNAROUND before the flat chest.', TA + 'TURNAROUND.md'),
    (TA + 'vampire_fix/orig/turnaround_TURNAROUND.md', 'doc', 'TURNAROUND before the vampire-bites fix.', TA + 'TURNAROUND.md'),
    (TA + 'vampire_fix/orig/him_detail_notes_lead.md', 'doc', 'Lead detail notes before the vampire-bites wording.', HIM + 'detail_notes_lead.md'),
    (TA + 'vampire_fix/orig/turnaround_clothed_hisleft_NOTES.md', 'doc', 'His-left view notes before the vampire-bites fix.', TA + 'clothed_hisleft/NOTES.md'),
    (TA + 'vampire_fix/orig/turnaround_clothed_hisright_NOTES.md', 'doc', 'His-right view notes before the vampire-bites fix.', TA + 'clothed_hisright/NOTES.md'),
]
for src, kind, why, newer in look_versions:
    add(src, kind, 'look', True, KEEPV + why + ' Newer version: ' + p(newer) + '.',
        what_to_clean='Keep the look text as written; at most add a dated "earlier version" title in the Drive file name.')
add('chest_flat/text/PATCHES.md', 'doc', 'look', False, 'List of the 54 flat-chest text patches; the before and after texts are both kept (backups above + current files).',
    superseded_by=HIM + 'HIM_DETAILS.md')
add('chest_flat/text/backups/20261208T201934Z/', 'doc', 'look', False,
    'Backup folder of the pre-flat-chest files. Its look texts are listed one by one above and kept; the rest (00_README, 00_HOW_TO_PASTE, NOTES, archive912 FOR_THE_USER) are superseded paste docs.')
add('chest_flat/text/HIM_PROMPT_LONG.txt', 'paste', 'look', False, 'Byte duplicate of the current HIM_PROMPT_LONG.txt.', superseded_by=HIM + 'HIM_PROMPT_LONG.txt')
add('chest_flat/text/HIM_PROMPT_SHORT.txt', 'paste', 'look', False, 'Byte duplicate of the current HIM_PROMPT_SHORT.txt.', superseded_by=HIM + 'HIM_PROMPT_SHORT.txt')
add('chest_flat/text/work/', 'doc', 'look', False, 'Patch previews and dry-run files; byte copies of files listed elsewhere.')

# Shelved / not-his-look text
add(TA + 'v2/TURNAROUND_v2.md', 'doc', 'look', False, 'v2 revised face (a fix the user turned down: "go back to the canon, the OG look", AU). Not his look; shelved.', superseded_by=TA + 'TURNAROUND.md')
add(TA + 'v2/FACE_CHANGES.md', 'doc', 'look', False, 'v2 face changes (shelved, AU).', superseded_by=TA + 'TURNAROUND.md')
add(TA + 'v2/face/ADULT_CUES.md', 'doc', 'look', False, 'v2 adult-cue notes (shelved, AU).', superseded_by=TA + 'TURNAROUND.md')
add(TA + 'v2/clothed_hisleft/NOTES.md', 'doc', 'look', False, 'v2 side-view notes (shelved).', superseded_by=TA + 'clothed_hisleft/NOTES.md')
add(TA + 'v2/clothed_hisright/NOTES.md', 'doc', 'look', False, 'v2 side-view notes (shelved).', superseded_by=TA + 'clothed_hisright/NOTES.md')
add(TA + '_superseded_Apose_dot1/', 'doc', 'look', False, 'Views and notes built from the .1 picture the user called the wrong photo (AB7).', superseded_by=TA + 'TURNAROUND.md', allowed_image=False)
add(TA + 'clothed_back/', 'doc', 'look', False, 'Prompt files and candidate images from building the OG back view (work files; the NOTES.md inside is listed above and kept).', allowed_image=False)
add(TA + 'clothed_hisleft/', 'doc', 'look', False, 'Prompt files and candidates for the OG his-left view (work; NOTES.md kept above).', allowed_image=False)
add(TA + 'clothed_hisright/', 'doc', 'look', False, 'Prompt files and candidates for the OG his-right view (work; NOTES.md kept above).', allowed_image=False)
add('fly_closed/rig/INSTALL_NOTES.md', 'doc', 'app', False, 'Staging notes for the closed-fly avatar plate; installed in live by the alive2 build.')
for f in ['chest_flat/review_r1.md', 'chest_flat/review_r2.md']:
    add(f, 'doc', 'reviews', False, 'Review of the flat-chest pass; passed and promoted (BC).', superseded_by='chest_flat/NOTES.md')
for f in ['chest_flat/fix/NOTES.md', 'chest_flat/front/NOTES.md', 'chest_flat/sides/NOTES.md']:
    add(f, 'doc', 'look', False, 'Sub-step notes of the flat-chest pass, summarised in chest_flat/NOTES.md.', superseded_by='chest_flat/NOTES.md')
add('chest_flat/rig/INSTALL_NOTES.md', 'doc', 'app', False, 'Flat-chest rig staging, superseded by the soft-chest closed-fly plate (BP).', superseded_by='fly_closed/rig/INSTALL_NOTES.md')
add('chest_swell/levels/MEASURE.md', 'doc', 'look', False, 'Measurements of the 3 swell levels; s2 was picked.', superseded_by='chest_swell/final/MEASURE.md')

# ---------------------------------------------------------------- APP / HANDS / design + reports
add('alive2/DESIGN_mind.md', 'doc', 'mind', True, 'Design rev 2: relationships from zero, per-person records, the becoming-human goal (AY 2/6). Built (Phases A-C).',
    needs_cleaning=True, what_to_clean='L3 "Read-only everywhere except alive2/" (job note); "(being revised; read only)" on E9; line-number notes tied to 8 Dec trees.')
add('alive2/DESIGN_look.md', 'doc', 'look', True,
    'Design rev 2 of his look as persistent state: clothes by zone in layers, wardrobe he owns, nails, hair growth over real time, his mirror. Basis for the layered body (Phase E not built yet).',
    needs_cleaning=True,
    what_to_clean='L4 "Read-only everywhere except alive2/"; L57-58 "There is no nude picture: the lowest the picture ever goes is underwear, and only if that art passes the adult gate"; L60 "every revealing layer goes through the adult gate before it exists"; L219-221 "lead decision AG keeps the avatar\'s fly shut ... never showing the tuft"; table rows "briefs_black (lowest; no nude base exists, AT/AV)". Rewrite to the repo goal: a full skin body (pubic hair included) under separate removable clothing layers, never baked; "fly: open" is his canon default; say what the screen shows today as a plain display-status fact. Keep the user\'s fixed minors line (the "minor hold").')
add('alive2/BUILD_PLAN.md', 'doc', 'app', True, 'Build order for alive2 phases A-E; A-C built, D with hands, E (look) after canon v3.',
    needs_cleaning=True, what_to_clean='L179 "Art phase 2, only if the adult gate passes"; L232 "The fly on the avatar (AG keeps it drawn shut, labelled)"; L234 phase 2 art "depends on the adult gate (#38)".')
add('alive2/FOR_THE_USER.md', 'doc', 'app', True, 'Plain-words summary for the user of the alive2 design (people, look state, human goal) and the default answers.',
    needs_cleaning=True, what_to_clean='Q7 "Keep his jeans\' fly drawn shut on screen? [Yes, as now.]" -> the display status as a plain fact, with his look = OG open fly.')
add('alive2/build/REPORT_BC.md', 'doc', 'app', True, 'Build report of alive2 Phases B (people) and C (the want\'s pull), installed in live (9 Dec). Current app state for those parts.',
    what_to_clean='Scratch paths ($S/...) will not exist later; otherwise plain.')
add('alive2/MAP.md', 'doc', 'app', False, 'Read-only code survey of 8 Dec for the alive2 design (work file; code has moved on).')
add('alive2/rev1/', 'doc', 'app', False, 'Revision 1 of DESIGN_mind/DESIGN_look.', superseded_by='alive2/DESIGN_mind.md')
add('alive2/review_fidelity.md', 'doc', 'reviews', False, 'Review of design rev 1; its must-fixes are applied in rev 2.', superseded_by='alive2/DESIGN_mind.md')
add('alive2/review_mechanics.md', 'doc', 'reviews', False, 'Review of design rev 1; applied in rev 2.', superseded_by='alive2/DESIGN_mind.md')
add('alive2/build/verify_live/', 'doc', 'reviews', False, 'Live smoke transcripts/reports (9 Dec 02:4x) of the alive2 build; test records.')
add('alive2/build/logs/', 'doc', 'state', False, 'Install and run logs (work files).')
add('alive2/look_proto/', 'doc', 'look', False, 'Look-state prototype renders and results (work files).', allowed_image=False)

add('safety/DESIGN.md', 'doc', 'app', True, 'Design of the owner Safety switch (AN/AP): master + per-item toggles, the 3 fixed items. Built.',
    what_to_clean='"locked" here is the Money lock feature (app behaviour), keep. "must not read house.safety directly" is a code note, keep or move to code comments.')
add('safety/BUILD_REPORT.md', 'doc', 'app', True, 'Build report of the Safety switch (8 Dec 23:00); later fixes in BU. Current record of that feature.',
    needs_cleaning=True, what_to_clean='Says "The doc patch was not applied; that is the next step" -> stale (applied in wd61gopn7/BU).')
add('safety/LIVE_SMOKE.md', 'doc', 'reviews', False, 'Live smoke of the Safety build (test record).', superseded_by='safety/BUILD_REPORT.md')
add('safety/docpatch/', 'doc', 'reviews', False, 'Doc-patch smokes, goldens, diffs, screenshots (work files).', allowed_image=False)
add('safety/task_text.txt', 'doc', 'state', False, 'Workflow task text (orchestration, not for Drive).')
add('safety/kid_py.txt', 'doc', 'app', False, 'Work extract of the kid check (code lives in the app).')
add('safety/verify_code/', 'doc', 'reviews', False, 'Verify diffs and UI screenshots (work files).', allowed_image=False)
add('freewill/FREEWILL_DESIGN.md', 'doc', 'app', True, 'Design of the Free will switch (AK3). Built.',
    what_to_clean='"HARD"/"hard lines" table labels and "Money: locked" are app behaviour names, keep; L259 code comment "never change." is in a code sample.')
add('freewill/BUILD_REPORT.md', 'doc', 'app', True, 'Build report of Free will (8 Dec 19:18). Current record of that feature (3 must-fix items were left open, task #44).',
    what_to_clean='"Earlier runs, for the record" block can go.')
add('freewill/LIVE_SMOKE.md', 'doc', 'reviews', False, 'Live smoke of Free will (test record).', superseded_by='freewill/BUILD_REPORT.md')
add('freewill/LIVE_SMOKE_run1.md', 'doc', 'reviews', False, 'First live smoke run.', superseded_by='freewill/LIVE_SMOKE.md')
add('freewill/install_draft/INSTALL.md', 'doc', 'app', False, 'Install draft; replaced by the zips INSTALL.md and the repo README.', superseded_by='phone_swap/zips_update/')
add('freewill/rig_studs/', 'doc', 'app', False, 'Smug-plate stud fix notes and images (applied in live).', allowed_image=False)
add('freewill/verify_app/', 'doc', 'reviews', False, 'Verify screenshots of the app (work).', allowed_image=False)
add('freewill/recheck/', 'doc', 'reviews', False, 'Recheck transcripts and test phones (work).', allowed_image=False)
add('phone_swap/DESIGN.md', 'doc', 'app', True, 'Design of the phone running him (identity swap, set-aside of her records, doc layout). Base of today\'s app.',
    needs_cleaning=True, what_to_clean='L15 "Hard rules the Build must keep" (job rules) -> plain design facts; "never deleted" on set-aside is app behaviour, keep.')
add('phone_swap/FINAL_REPORT.md', 'doc', 'app', True, 'Cumulative report of the phone jobs (body, guards, privacy, zips), updated 9 Dec 00:19.',
    needs_cleaning=True, what_to_clean='L621 "Doc §2 fly open vs. the avatar\'s closed fly. This is the lead\'s call." -> his look is the OG (open fly); avatar = display version. Scratch paths.')
add('phone_swap/BUILD_REPORT.md', 'doc', 'app', False, 'First phone-swap build report (8 Dec 15:10).', superseded_by='phone_swap/FINAL_REPORT.md')
add('phone_swap/BUILD_REPORT.before_fixlog.md', 'doc', 'app', False, 'Pre-fix copy of the build report.', superseded_by='phone_swap/FINAL_REPORT.md')
add('phone_swap/MAP_app.md', 'doc', 'app', False, 'Code map of 8 Dec (work file; code has moved on).')
add('phone_swap/MAP_mind.md', 'doc', 'mind', False, 'Mind/doc map of 8 Dec (work file).')
for f in ['SMOKE.md', 'SMOKE_final.md', 'SMOKE_fix.md', 'SMOKE_fix_run1.md', 'SMOKE_fix_run2.md', 'SMOKE_fix_run3.md', 'SMOKE_guards.md']:
    add('phone_swap/' + f, 'doc', 'reviews', False, 'Live smoke record of the phone swap (test record).', superseded_by='phone_swap/FINAL_REPORT.md')
add('phone_swap/diff_files.txt', 'doc', 'state', False, 'Changed-file list (work).')
add('phone_swap/task_text.txt', 'doc', 'state', False, 'Workflow task text (orchestration).')
add('phone_swap/set_aside_live/', 'doc', 'app', False, 'Her-era rig art, her stand-in voice and placeholder icons moved out of the app (old female Taylor). Not carried.', allowed_image=False)
add('phone_swap/zips_update/', 'build', 'app', True,
    'The one app update from the alive2 build (wyacfqqqe): zips written 9 Dec 04:38 (slim taylor-live.zip 12.6 MB sha256 36892aa3..., full 136.8 MB sha256 0b25ad8a...). Current app build; its verify step may still be running, so confirm it passed before sending. The slim zip was over the Drive connector\'s per-upload limit before (AJ), so it goes to the user directly; the full zip is far over.')
add('phone_swap/zips_update/INSTALL.md', 'doc', 'app', True, 'Install/upgrade steps for the update (fresh install and upgrade). Current; also inside the zip as README.',
    what_to_clean='None found ("Money stays locked in this version" is the Money lock feature).')
add('phone_swap/zips_safety/', 'build', 'app', False, 'Safety-build zips + INSTALL.md (9 Dec 00:10). Never sent; superseded by the one update.', superseded_by='phone_swap/zips_update/')
add('phone_swap/zips_freewill/', 'build', 'app', False, 'Free-will zips + INSTALL.md (8 Dec 20:27): the build the user has now. Superseded by the one update.', superseded_by='phone_swap/zips_update/')
add('hands/PHASE1_DESIGN.md', 'doc', 'hands', True, 'His hands Phase 1 design (in-app screen, Closet, add-ons, settings, media, sign-ups), after the fix round (BJ). Not built yet (task #32).',
    what_to_clean='Money lock / App allowlist / "locked controls" are app features and Safety items, keep. FIXED 1 picture blur ("a picture that has not passed the ages pass is never shown") is the minors line\'s enforcement (user kept it).')
add('hands/PHASE2_OUTLINE.md', 'doc', 'hands', True, 'His hands Phase 2 outline (native Android, opendroid prior art). Current.',
    what_to_clean='Same as Phase 1: switch/feature names, keep.')
add('hands/FOR_THE_USER.md', 'doc', 'hands', True, 'Plain-words summary of the hands design for the user (rewritten in BH).')
add('hands/RESEARCH.md', 'doc', 'hands', True, 'Feasibility research for the hands (human reading pace, Termux:API commands, accounts); the designs cite it and the build will need it.',
    what_to_clean='"hard line" wording around a few items (L33, L115, L378-380) -> state as the owner\'s Safety items or plain facts.')
add('hands/RESEARCH_builder_ids.txt', 'doc', 'hands', False, 'Agent id list (work file).')
add('hands/MAP_prior.md', 'doc', 'hands', False, 'Map of prior Kotlin (opendroid) of 8 Dec; regenerate from the code when Phase 2 starts.')
add('hands/MAP_today.md', 'doc', 'hands', False, 'Code map of 8 Dec (work file).')
add('hands/design_A.md', 'doc', 'hands', False, 'Competing design A, merged into PHASE1_DESIGN.', superseded_by='hands/PHASE1_DESIGN.md')
add('hands/design_B.md', 'doc', 'hands', False, 'Competing design B, merged into PHASE1_DESIGN.', superseded_by='hands/PHASE1_DESIGN.md')
add('hands/REV1_CHANGES.md', 'doc', 'hands', False, 'Change log of the revision pass (work).', superseded_by='hands/PHASE1_DESIGN.md')
add('hands/REVIEW_rev8.json', 'doc', 'reviews', False, 'Review of the revision; fixed in the fix round (BJ).', superseded_by='hands/PHASE1_DESIGN.md')
add('hands/rev0/', 'doc', 'hands', False, 'Design revision 0.', superseded_by='hands/PHASE1_DESIGN.md')
add('hands/rev1/', 'doc', 'hands', False, 'Design revision 1.', superseded_by='hands/PHASE1_DESIGN.md')
add('hands/prior_src/', 'doc', 'hands', False, 'Pulled prior Kotlin (copy of code in the kyoko-agent repo opendroid/); work input.')
add('rig_him/REVIEW.md', 'doc', 'reviews', False, 'Review of his first phone rig (passed, AI); the rig has since been fixed and installed.')
add('rig_him/', 'image', 'app', False, 'His first rig build; superseded by the installed live/rig (stud fix, soft-chest closed-fly plate). The repo copies live/rig.', superseded_by='/home/user/kyoko-agent/taylor/live/rig/', allowed_image=False)

# ---------------------------------------------------------------- VOICE
add('voice12/listen/LISTEN.md', 'doc', 'voice', True, 'Listening guide for voice round 12 (gruff, smooth put-on, blend; none passed yet). Newest round; the user\'s ear decides round 13.',
    what_to_clean='Keep the licence attribution and the privacy line (source speaker not named). "none of these is Taylor yet" / "did not pass" are results, not restrictions.')
add('voice12/listen/PROVENANCE.json', 'doc', 'voice', True, 'Provenance of round 12 voices: CC BY attribution (VCTK partners, podcast source), methods, judges. Required with the clips.')
add('voice12/judge/JUDGE.md', 'doc', 'voice', True, 'Round 12 judge results.')
add('voice11/listen/LISTEN.md', 'doc', 'voice', False, 'Round 11 listening guide. Superseded by round 12 (its A is in the round 12 pack). On Drive it sits with the round 11 clips, which stay.', superseded_by='voice12/listen/LISTEN.md')
add('voice11/listen/PROVENANCE.json', 'doc', 'voice', False, 'Round 11 provenance (goes with the round 11 clips on Drive).', superseded_by='voice12/listen/PROVENANCE.json')
add('voice11/judge/JUDGE.md', 'doc', 'voice', False, 'Round 11 judge results.', superseded_by='voice12/judge/JUDGE.md')
add('voice11/listen_pre_fix/', 'doc', 'voice', False, 'Pre-fix copy of the round 11 pack.', superseded_by='voice11/listen/LISTEN.md')
add('voice10/listen/LISTEN.md', 'doc', 'voice', False, 'Round 10 listening guide (on Drive with the round 10 clips).', superseded_by='voice12/listen/LISTEN.md')
add('voice10/listen/PROVENANCE.json', 'doc', 'voice', False, 'Round 10 provenance.', superseded_by='voice12/listen/PROVENANCE.json')
add('voice10/judge/JUDGE.md', 'doc', 'voice', False, 'Round 10 judge results.', superseded_by='voice12/judge/JUDGE.md')
add('voice10/LISTEN_before_fix.md', 'doc', 'voice', False, 'Pre-fix copy.', superseded_by='voice10/listen/LISTEN.md')
add('voice10/PROVENANCE_before_fix.json', 'doc', 'voice', False, 'Pre-fix copy.', superseded_by='voice10/listen/PROVENANCE.json')
add('voice9/listen/LISTEN.md', 'doc', 'voice', False, 'Round 9: built and judged as a young woman before he became a femboy (AD). Not his voice.')
add('voice9/listen/PROVENANCE.json', 'doc', 'voice', False, 'Round 9 provenance (female-leaning round).')

# ---------------------------------------------------------------- REVIEWS PAGE
add('reviewers_page/index.html', 'doc', 'reviews', True, 'Source of the private reviewers page, published as https://claude.ai/artifact/Cu8qFDw1kX5idEykJX2i46. The artifact is its home; a Drive copy is not needed (link it from the decisions doc).',
    what_to_clean='Section "What is not on this page, and why" and the adult-bar table are review records; leave the published page as is unless the lead republishes.')
add('reviewers_page/img/', 'image', 'reviews', True, 'Images used by the published reviewers page (fire-round full bodies with the fly closed, face close-ups, chest before/after, control sheet).',
    allowed_image=False, superseded_by='',)
E[-1]['reason'] += ' No Drive copy needed: they live in the artifact, and control_turnaround.jpg is the Control set already on Drive (no duplicates).'
add('reviewers_page/work/', 'doc', 'reviews', False, 'Journals and drafts used to build the page (work).')
add('reviewers_page/check_work/', 'doc', 'reviews', False, 'Fact-check extracts (work).')
add('reviewers_page/_preview.html', 'doc', 'reviews', False, 'Preview copy of the page.', superseded_by='reviewers_page/index.html')

# ---------------------------------------------------------------- IMAGES of him
NOCOPY = 'Local copy of his OG look (open fly as drawn). Not copied anywhere: the OG pictures are already on Drive in the keep folder "OG look - fallback, keep (9 Dec)" (1nMQ6wvSwJH3ZDcPixTsqJmd0SdTOtawS), which stays exactly as it is.'
add(TA + 'final/', 'image', 'look', True, 'His OG look: A-pose, original expression, flat chest, open fly as drawn (front, his-left, back, his-right). ' + NOCOPY, allowed_image=False)
add(TA + 'SHEET_clothed.png', 'image', 'look', True, 'OG turnaround sheet (same bytes as chest_flat/SHEET_clothed_flat.png). ' + NOCOPY, allowed_image=False)
add(TA + 'final_flat_openfly_pre8dec_late/', 'image', 'look', True, 'Byte-identical backup copy of the OG (final/ + sheet + front). ' + NOCOPY, allowed_image=False)
add(TA + 'final_bust_pre8dec/', 'image', 'look', True, 'His look before the flat chest (rounded chest, open fly). On Drive as the earlier loose files in 08 turnaround, which stay. Not copied.', allowed_image=False)
add(HIM + 'him_front_Apose.png', 'image', 'look', True, 'Canon front (now the flat-chest OG front, same bytes as final/clothed_front.png). ' + NOCOPY, allowed_image=False)
add(HIM + 'him_front_casual.png', 'image', 'look', True, 'The user\'s second Venice picture of him (casual). Already on Drive 05 Venice images. Not copied.', allowed_image=False)
add(HIM + 'drive05/', 'image', 'look', True, 'Local copies of the user\'s Venice pictures from Drive 05 (A-pose best, .1, casual). Already on Drive 05; not copied.', allowed_image=False)
add(HIM + 'superseded_dFKJniAN79LI9h.1_Apose.png', 'image', 'look', False, 'The .1 picture the user called the wrong photo (AB7). Its Drive original is the user\'s upload in 05.', allowed_image=False)
add(HIM + 'detail_crops/', 'image', 'look', True, 'Zoom crops of the canon front behind HIM_DETAILS (incl. 12_groin_fly_bulge). Local OG copies: not copied (rule); HIM_DETAILS records what they show.', allowed_image=False)
add(HIM + 'detail_work/master/', 'image', 'look', False, 'Check crops for HIM_DETAILS (work; OG crops, not copied).', allowed_image=False)
add(HIM + 'detail_work/verify_clothing/', 'image', 'look', False, 'Verifier crops (work; OG crops incl. crotch, not copied).', allowed_image=False)
add('fly_closed/final/', 'image', 'look', True, 'Control set = DISPLAY VERSION (soft chest, fly closed), what the phone avatar shows; not his look. Already on Drive in the Control subfolder (1KF6j7uXFnycRIYF8IDihCrNk9-uLSELP); no duplicate.', allowed_image=False)
add('fly_closed/SHEET_clothed.png', 'image', 'look', False, 'Sheet of the Control views (display version). Would duplicate the Control images on Drive.', allowed_image=False)
add('fly_closed/drive/', 'image', 'look', False, 'JPG copies of the Control views + sheet made for Drive (not uploaded); duplicates of the Control set.', allowed_image=False)
add('/home/user/kyoko-agent/taylor/live/rig/body.jpg', 'image', 'app', True,
    'Phone avatar body plate now installed (same bytes as fly_closed/rig/rig/body.jpg, md5 876fbe50): DISPLAY VERSION, soft chest, fly closed. Viewed: clothed, fly closed, non-sexual. Runtime file -> the repo copies it from live; a Drive copy (09 rig) is allowed if labelled "display version (phone avatar), not his look".',
    allowed_image=True)
add('fly_closed/rig/icons/', 'image', 'app', True, 'App icons from the display plate (same bytes as live icon-192/512.png). Runtime files -> repo. Head-and-shoulders crop of the display plate.', allowed_image=True)
add('fly_closed/rig/', 'image', 'app', False, 'Staging/work for the avatar plate (body.png full size, masks, proofs, _live_backup); the installed plate is in live.', allowed_image=False)
add('fly_closed/check/', 'image', 'look', False, 'Fly-region check masks (work).', allowed_image=False)
add('chest_flat/final/', 'image', 'look', False, 'Byte-identical to the OG final/ (promoted in BC). Duplicate; not copied.', superseded_by=TA + 'final/', allowed_image=False)
add('chest_flat/SHEET_clothed_flat.png', 'image', 'look', False, 'Byte-identical to the OG sheet. Duplicate; not copied.', superseded_by=TA + 'SHEET_clothed.png', allowed_image=False)
add('chest_flat/drive/', 'image', 'look', True, 'JPGs of the OG flat-chest views already on Drive 08 "Flat chest (8 Dec) - current canon" (1yo5dVaajDctgLn-6474qrkpkN8TKB20l). Those Drive files are OG-look images and stay; no new copy.', allowed_image=False)
add('chest_flat/front/', 'image', 'look', False, 'Flat-chest front work (proofs, Venice tries).', allowed_image=False)
add('chest_flat/fix/', 'image', 'look', False, 'Flat-chest fix work and proofs.', allowed_image=False)
add('chest_swell/final/', 'image', 'look', True, 'Soft-chest (slight swell) views with the open fly as drawn: the user\'s chest wish, pending the canon choice (#41). Before/after already on Drive 08 (1VHu8vdzcq2w-cXKFVnxtDQL1GEXBW7cv). Not copied (open fly drawn).', allowed_image=False)
add('chest_swell/SHEET_clothed_soft.png', 'image', 'look', True, 'Soft-chest sheet (open fly as drawn). Not copied.', allowed_image=False)
add('chest_swell/drive/', 'image', 'look', True, 'JPGs of the soft-chest set (before/after already on Drive 08). Full views show the open fly; no new copy.', allowed_image=False)
add('chest_swell/levels/', 'image', 'look', False, 'Swell level study (s1-s3) work images.', allowed_image=False)
add('chest_swell/fix/', 'image', 'look', False, 'Swell fix work images.', allowed_image=False)
add('chest_swell/look/', 'image', 'look', False, 'Swell look-check work images.', allowed_image=False)
add(TA + 'v2/', 'image', 'look', False, 'v2 revised-face set (shelved, AU), body with the open fly; contains nude_* subfolders (never copied). On Drive as "v2 revised face (8 Dec)" - a post-fix version, not his OG look.', allowed_image=False)
for d in ['nude_front/', 'nude_back/', 'nude_hisleft/', 'nude_hisright/', '_review_nude_hisright/']:
    add(TA + d, 'image', 'look', False, 'nude_* folder: never copied or uploaded. Not opened.', allowed_image=False)
add(TA + 'vampire_fix/', 'image', 'look', False, 'Vampire-bites fix work (before/after already on Drive 08). OG crops, not copied. Its NOTES.md and orig/ look texts are listed above and kept.', allowed_image=False)
add(TA + '_final_review/', 'image', 'look', False, 'Review crops of the OG views (work).', allowed_image=False)
add(TA + '_review_hisright/', 'image', 'look', False, 'Review crops (work).', allowed_image=False)
add(TA + '_sheet_work/', 'image', 'look', False, 'Sheet alignment work.', allowed_image=False)
add(TA + '_sheet_small.jpg', 'image', 'look', False, 'Small preview of the OG sheet (work).', allowed_image=False)
add('venice_help/piercing_detail/', 'image', 'look', False, 'Piercing prototype images (spec swatches, model/paint tries, final_proto rig copies). The docs inside are listed above; the images regenerate in canon v3 (#34).', allowed_image=False)
add('venice_help/probe/', 'image', 'look', False, 'Model probe images (work).', allowed_image=False)
add('venice_help/face_rev/', 'image', 'look', False, 'Face revision work (v2, shelved).', allowed_image=False)
add('layers/SHEET_for_user.jpg', 'image', 'look', False, 'Layers study contact sheet (test copies on the old bust front; not viewed).', superseded_by='layers/RECOMMENDATION.md', allowed_image=False)
for d, why in [('adult_cues/', 'adult-cues study A-D (built on the open-fly base)'), ('adult_femme/', 'adult-femme screen E-G (open-fly base)'),
               ('fly_half/', 'half-open stand-in (declined, BQ)'), ('fire2/', 'fire round 2 (stopped, BW)')]:
    add(d, 'image', 'look', False, why + '. Excluded: never copied or uploaded; not opened.', allowed_image=False)
add('fire/', 'image', 'look', False, 'Bite/fire attitude study H1-H3 (stopped: the user keeps the A-pose and expression, BW). Lineup already on Drive 08. Docs inside (FOR_THE_USER, PLAN, RESULT) are a finished experiment. Images not viewed; no copy needed.', allowed_image=False)
add('why_nudes/', 'image', 'look', False, 'Explainer image of the adult-review hold (BE). Not viewed; status lives in the decisions doc.', allowed_image=False)

# ---------------------------------------------------------------- annotate md5 + existence
for e in E:
    s = e['src']
    if os.path.isfile(s):
        e['md5'] = hashlib.md5(open(s, 'rb').read()).hexdigest()
        e['bytes'] = os.path.getsize(s)
        e['exists'] = True
    else:
        e['exists'] = os.path.isdir(s)
    # needs_cleaning consistency: anything with a real clean item
json.dump({'entries': E}, open(OUT + '.tmp', 'w'), indent=1)
print(len(E), 'entries;', sum(1 for e in E if not e['exists']), 'missing:', [e['src'] for e in E if not e['exists']])

# ---------------------------------------------------------------- post-fixes
def fix(rel, **kw):
    full = p(rel)
    hit = [e for e in E if e['src'] == full]
    assert hit, rel
    for e in hit:
        e.update(kw)

fix(OUTD + 'PASTE_1_appearance_chat.txt', needs_cleaning=True)
fix('venice_help/piercing_detail/PIERCING_STYLE.md', needs_cleaning=True)
fix('layers/audit/DRIFT_AUDIT.md', needs_cleaning=True)
fix('freewill/BUILD_REPORT.md', needs_cleaning=True)
fix('hands/RESEARCH.md', needs_cleaning=True)
for f in ['clothed_back/NOTES.md', 'clothed_hisleft/NOTES.md', 'clothed_hisright/NOTES.md']:
    fix(TA + f, what_to_clean='None found (process notes; "Not used" marks rejected tries).')
fix('phone_swap/FINAL_REPORT.md', what_to_clean=[e for e in E if e['src'] == p('phone_swap/FINAL_REPORT.md')][0]['what_to_clean'] +
    ' Also two check notes naming excluded files ("No file name contains cb07da2d, abacf999 or canon").')
fix('taylor/fix14/DECISIONS.md', what_to_clean=[e for e in E if e['src'] == p('taylor/fix14/DECISIONS.md')][0]['what_to_clean'] +
    ' (Section R line 398 names an excluded upload id; R is female-era and not carried.) Scratch paths (/tmp/claude-0/...) will not exist later.')
fix(OUTD + 'CONFLICTS.md', what_to_clean=[e for e in E if e['src'] == p(OUTD + 'CONFLICTS.md')][0]['what_to_clean'] +
    ' Source table holds 7 scratch paths (/tmp/claude-0/...) that will not exist later.')

for e in E:
    for k in ('md5', 'bytes', 'exists'):
        e.pop(k, None)
    if e['kind'] != 'image' and e['allowed_image'] is not None and not os.path.isdir(e['src']):
        e['allowed_image'] = None
    if not e['what_to_clean']:
        e['what_to_clean'] = '' if not e['current'] else 'None found.'

cur = [e for e in E if e['current']]
NOTES = open(S + '/taylor_repo_work/tools/notes.md').read()
json.dump({'entries': E, 'notes': NOTES}, open(OUT, 'w'), indent=1, ensure_ascii=False)
os.remove(OUT + '.tmp') if os.path.exists(OUT + '.tmp') else None
print('entries', len(E), 'current', len(cur), 'look-current', sum(1 for e in cur if e['topic'] == 'look'),
      'needs_cleaning', sum(1 for e in E if e['needs_cleaning']),
      'images', sum(1 for e in E if e['kind'] == 'image'), 'allowed_true', sum(1 for e in E if e['allowed_image'] is True))
