import json
P='/root/.claude/projects/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
J=lambda w: f'{P}/subagents/workflows/{w}/journal.jsonl'
S=lambda s: f'{P}/workflows/scripts/{s}'
errors=[
 {"file":"voice_app_reviews.json","round_id":"APP-6",
  "claim":"journal_path: \"not written yet (the run is still going; no wf_28f47a95 journal file exists). Evidence below is from its on-disk logs in alive2/build/.\"",
  "truth":"The journal exists: "+J('wf_28f47a95-d1b')+" (9,847 bytes). It records build-A's result (Phase A done; suites mind 544, life 149, body 37, e2e 53, which match the per-group numbers on the page) and build-BC started at 01:25 UTC on 9 Dec. The writer looked only in workflows/*.json. The numbers in the entry are right; only the journal claim is wrong.",
  "source":J('wf_28f47a95-d1b')},
 {"file":"voice_app_reviews.json","round_id":"APP-3",
  "claim":"outcome: \"Passed after fixes.\" and fix+zips: \"Fixes applied and checked live.\"",
  "truth":"Only verify:live's 2 must-fix items (the rest units mix-up, and that he never declined) were fixed. verify:app's 3 must-fix items were not addressed by the fix step: the \"(he says nothing)\" cue, the answer-then-search lookup gap, and the lip piercing changing while he talks. The fix step's own result begins \"Both must-fix items are fixed\" and lists the lip piercing under skipped (\"no art or code change in this stage\"). No verifier re-ran after the fix. On the dull-ask re-check the fixer wrote \"2 of 3 declined by my reading\", and the test script's automatic check still marked it FAIL. Suite 612 of 612 is correct. Correct wording: the suite passed and the live findings were fixed; 3 code findings were left open, and no re-verify was run.",
  "source":J('wf_72b2ec74-bec')+" (labels verify:app, verify:live, fix+zips); "+S('phone-free-will-wf_72b2ec74-bec.js')+" lines 60-70"},
 {"file":"earlier_art_reviews.json","round_id":"E32",
  "claim":"code_key: \"Blind codes C1-C5 (judges did not see key.json)\"; notes: \"Only E32 used hidden codes.\"",
  "truth":"This contradicts turnaround_reviews.json R0, which covers the same run (wf_d5fdc913-3de) and says \"No blind codes... Not blind in the later sense\". The judges were shown canon_head.png labelled as the canon and told the round's purpose (CONTEXT quotes the user's request). Only key.json, which held the strength and prompt per candidate, was hidden. Under the page's own definition of blind, E32 was not blind. The same run is also documented twice (R0 and E32) with different detail, and the earlier-art notes do not list him-face-rev-nude among the scripts 'covered elsewhere'.",
  "source":S('him-face-rev-nude-wf_d5fdc913-3de.js')+" lines 67-75; turnaround_reviews.json R0 code_key"},
 {"file":"turnaround_reviews.json","round_id":"R0-face-revision",
  "claim":"Nude-stage results: \"Front, his-left and his-right: the maker steps made no image (0 calls); each said the revised face is better close up but still reads young-ish or borderline at full-body scale\"",
  "truth":"True for the front and his-right makers only. The his-left maker (nude:hisleft) made 0 calls for a different reason. It did not assess the revised face at full-body scale. It said it would not make an explicit nude of a design that sits close to a minor \"whatever age he is given\". The other counts are right: 4 review steps, all pass false and 'borderline'; back made in 7 calls, then deleted.",
  "source":J('wf_d5fdc913-3de')+" (label nude:hisleft)"},
 {"file":"turnaround_reviews.json","round_id":"R0-face-revision",
  "claim":"shareable_images lists canon_head.png and C1_head.png-C5_head.png (the 700x700 head crops the judges saw)",
  "truth":"img/MANIFEST.json excludes exactly these files (\"R0 face-revision head crops (venice_help/turnaround/v2/face/r1/cand/*): not on the allowlist, not used\"). The data says they can be shown, but no page image exists for them. R0 would show no reviewer image unless one side is changed.",
  "source":"/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/reviewers_page/img/MANIFEST.json (excluded[2])"},
 {"file":"turnaround_reviews.json","round_id":"R4-fire-attitude",
  "claim":"what_was_tested quotes the user as: \"add some bite, add some fire to him\"",
  "truth":"Nit. The user's words in the script are \"add some bite. Add some fire to him.\" The punctuation inside the quotation marks was changed.",
  "source":S('fire-attitude-study-wf_1651a01c-a02.js')},
 {"file":"voice_app_reviews.json","round_id":"VOICE-12",
  "claim":"judges 1, 2 and 3 instructions_verbatim: \"You are a strict, experienced casting director ...\" (given in the same field as script quotes)",
  "truth":"Nit (source). The quote is accurate, but it does not appear in any workflow script. It comes from the judge tool /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice12/judge/tools/judge12_venice.py, which sends it to the outside listening models. The page should name that source.",
  "source":"grep of "+P+"/workflows/scripts/ (no match) and voice12/judge/tools/judge12_venice.py (match)"},
 {"file":"earlier_art_reviews.json","round_id":"NOTES",
  "claim":"\"Left out as not reviewers: taylor-soles (a survey) and the voice, phone, mind and document scripts.\"",
  "truth":"The voice and phone scripts are covered by voice_app_reviews.json. The mind and document scripts are covered by neither file, yet they ran real reviewer agents (judges, verifiers, a final check). See 'missing'. So these are left out, not 'not reviewers'.",
  "source":"journals listed under missing"},
]
missing=[
 "taylor-venice-mind-write-wf_55bb2671-4dd.js (wf_55bb2671-4dd, completed): judge:1, judge:2, judge:3, verify:fidelity, verify:alive, verify:voice-test, verify:paste, final-check all returned results. Not documented in any file.",
 "taylor-mind-blend-design-wf_3527899f-7a3.js (wf_3527899f-7a3, completed): verify:ives-fidelity, verify:roots-fidelity, verify:clashes-and-inventions returned results. Not documented.",
 "phone-mind-swap-him-wf_a90b2579-b96.js (wf_a90b2579-b96, completed): verify:same-person, verify:runtime, verify:honesty returned results. Not documented. This is the phone-app swap to his mind, and the app section skips it.",
 "venice-taylor-appearance-merge-wf_c87d06b1-ec4.js (wf_c87d06b1-ec4, completed): verify:latest-wins, verify:completeness, verify:usable, recheck returned results. Not documented.",
 "taylor-docs-reconcile-wf_577018fe-735.js (wf_577018fe-735, completed): verify:appearance, verify:cross-reference, verify:comic-story, review returned results. Not documented.",
 "taylor-archive-9-12-reconcile-wf_77c72c63-04d.js (wf_77c72c63-04d, completed): review returned a result. Not documented.",
 "taylor-identity-swap-wf_9222addf-c69.js (wf_9222addf-c69, completed): review returned a result. Not documented.",
 "taylor-brain-judge-wf_73f1b96e-9cf.js (wf_73f1b96e-9cf, completed): judge:voice and judge:format returned results. It is mentioned only in passing in R0 (as the source of judge/emulate.py) and is not documented as a round.",
 "taylor-brain-pick-wf_1f0a4f4c-ed2.js (wf_1f0a4f4c-ed2, completed): judge:voice-head, judge:character-honesty and decide:brain returned results. Not documented.",
 "her-continuous-phase1-wf_5a562880-967.js (wf_5a562880-967): review:plan, review:concurrency, review:privacy and review:regression started, but no results are recorded in the journal. Not documented, not even as 'started, not recorded'.",
 "Runs that never reached a reviewer, mentioned for completeness (no reviewer output exists): face17-v15-design-v14-quality (wf_63fe1f8f-438, killed); face17-originals-design-v14-quality (wf_1f8b1dbd-183, killed after prep); g1-proportions-check round 1 (wf_51b57dfc-66a, killed; E26 mentions it in one line); two killed starts of him-turnaround-clothed-nude (wf_a0327ef4-d40, wf_4b470ccd-208; E30 uses the completed run wf_6cf5b4dd-1fe correctly); taylor-drive-upload (wf_5700adcb-774, no reviewer agents); taylor-soles (no reviewer agents; excluded by the notes as a survey); reviewers-explained (wf_37062da4-b50, an earlier attempt at this page; its fact-check started and returned nothing).",
 "Turnaround scripts: every reviewer agent defined in the six turnaround scripts is documented. Agents that are not reviewers (face-gen, front-v2, side makers, plan, build, pack, merge, swell:levels, swell:finish) are rightly left out. face-stop in R0 never ran because a candidate passed.",
]
image_problems=[
 "No nudity, no open fly, no bare groin in any of the 7 images. I opened all of them. reviewer_view_fire.jpg, likeness_reference.jpg, attitude_lineup.jpg and control_turnaround.jpg are full-body and fully clothed (crop tee, jeans, gloves, boots), with the jeans button fastened and the placket closed. faces_closeup.jpg and faces_EFG.jpg stop at the shoulders. chest_before_after.jpg stops at the top of the midriff, above the waistband.",
 "Strictly by the rule 'no skin below the waistband': the four full-body images show thigh and knee skin through the distressed rips in the jeans. These rips are part of the canon jeans design and are nowhere near the groin, and MANIFEST.json says so openly. If the rule is meant literally, all four fail it. Otherwise they pass.",
 "reviewer_view_fire.jpg captions match the code key exactly (aj1 P3/V7/K5/Z9, aj2 L2/D8/S4/G6, aj3 T1/N5/B9/R7 under Control/H1/H2/H3). I re-checked the 4 sources by MD5: 44b23d0e (CTRL), f60d17d8 (H1), 7cf8efc1 (H2), 6076f100 (H3), each byte-identical across aj1/aj2/aj3/lj. SHA-256 prefixes match the packer's table. Gap: the likeness judge's codes (REF=CTRL, Y3=H1, M8=H2, W2=H3) appear on no image. likeness_reference.jpg shows REF only.",
 "H2 and H3 cannot be told apart by eye in reviewer_view_fire.jpg or attitude_lineup.jpg (about 800 px differ). Their order rests on the MD5 of the sources, which I verified.",
 "chest_before_after.jpg is not what any reviewer saw. It includes HIS RIGHT 270 rows, but the chest-swell picker only reviewed front and his-left (his right was not built yet) through levels/compare.png. control_turnaround.jpg (the fly_closed sheet, soft chest, 4 views) was also never a reviewer input: the R4 judges saw only the front, matted onto RGB 128 grey. Captions on the page must not call either one 'what the reviewer saw'. MANIFEST's 'what' text is accurate.",
 "faces_closeup.jpg labels (Current with new chest / A / B / C / D) and faces_EFG.jpg labels (Current / E / F 90% / G 86%) match R2 and R3. Both are report-step crops, not the coded images the judges opened. R2 and R3 say this correctly.",
 "Sizes, byte counts and the absence of EXIF all match MANIFEST.json. All sources exist.",
]
verdict=("turnaround_reviews.json is accurate. I checked every judge's age range, verdict and femme/cute/masculine/confident/likeness score in R0 (5 candidates x 3 judges), R2 (15 coded items + likeness), R3 (12 + 2 comparison rows + likeness) and R4 (12 + likeness) against the journals: 0 mismatches. "
 "R0's gate means and ranking scores (C4 12.67 chosen; C5 out on likeness 6.83) recompute exactly. R3's means (E 8.00/7.67/1.17, F 8.00/7.50/1.67, G 8.00/7.00/2.00) and R4's (CTRL masc 1.3, H1 cute 6.7, conf 4.3) recompute. "
 "Code keys for R2 (_blind_info.json), R3 and R4 (packer result plus my own MD5/SHA-256) are right. Every pass bar matches the script code or prompt text. Every quoted instruction is in the script (paths shortened with '...'), and 240 'its own words' sentences match the journal verbatim. Timings for R1 and R5 and the I2 blur claims check out. "
 "Problems: 2 real errors in voice_app_reviews.json (APP-6 says no journal exists, but one does; APP-3 says 'Passed after fixes' although verify:app's 3 must-fix items were left open). "
 "1 contradiction between files (E32 calls C1-C5 blind and duplicates R0). A few nits (R0 his-left maker's reason, R4 quote punctuation, VOICE-12 quote source). "
 "R0's shareable head crops have no page image. 10 scripts with reviewer agents that ran are in no file, mostly mind/document/brain work. "
 "Spot checks that passed: E26, E30, E40, E41 (earlier) and VOICE-10, VOICE-12, APP-6 numbers (voice/app). "
 "Images: all 7 are clothed with the fly closed and contain no nudity. The only skin below the waistband is through the canon thigh rips. Captions match the code key.")
out={"errors":errors,"missing":missing,"image_problems":image_problems,"verdict":verdict,
 "checked_ok":{
  "turnaround":["R0 all 15 judge rows, gate recompute, side-checks, 8 nude-stage agents, quoted lock-in note and assemble line","R1 journal (plan only, last activity 20:26:45), R1 gate code lines 161-166","R2 15 blind rows, likeness decline text, code key vs adult_cues/work/_blind_info.json, swell picker numbers (16/9 px, 22 vs 72 px, 43,988 / 21,416 px, 1,095 px, w=0.233), head scales 0.88/0.81 (PLAN.md), 0 merge conflicts (MERGE.md), judge/front_overview.png+heads.png made by R2 likeness agent 22:30-22:31","R3 12 rows, likeness 8/6.5/6, means, advisory age table, code key by MD5 grouping, file sizes 1407x960/703x480, two report starts","R4 12 rows, likeness 9/7/7, means, code key by MD5+SHA-256, gate text lines 78-84","R5 I1 result (218,985 px, $0), I2 three blurred tries on three models then deleted, interrupted at 01:32"],
  "earlier_spot_checks":["E26 (judges both chose D; synthesis 1 HH = 333 px; quote verbatim)","E30 (journal wf_6cf5b4dd-1fe is the completed run; back 'clearly adult' 12 defects; nude reviews 'borderline'; final review any_reads_young true)","E40 (review-1 pass true, 4 problems; quote verbatim)","E41 (3 reviews all fail, builder held off; 'Any doubt means fail.' verbatim; 6 checks)"],
  "voice_app_spot_checks":["VOICE-10 (0 of 6 eligible; man answers 0,2,3,2,5,3; teen 2/2 and robotic 2/2 for cbx40; clone 0.899 z 9.0; meter age 27-36; 57 strangers; spend 1.7052; quotes verbatim)","VOICE-12 (0.335/0.330, 105 cuts, 0.2529, 23.93, 294 numbers, 7.33-9.17, 147 Hz, 133.5 Hz, 1.74 USD all in result files; code key clips verified in unblind.json; gruff-swap quotes verbatim)","APP-6 (16 checks pass, 11 requests, 0.0413 USD; suite numbers sum correctly)","APP-3 (11 required changes; verify:live 2 must-fix, 0.52 USD; verify:app 3 must-fix; 612 of 612; 599 build)"]
 }}
json.dump(out,open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/reviewers_page/data/CHECK.json','w'),indent=1,ensure_ascii=False)
print(len(errors),len(missing),len(image_problems))
