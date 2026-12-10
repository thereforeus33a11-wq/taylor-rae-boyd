import json

P = '/root/.claude/projects/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
SC = P + '/workflows/scripts/'
J = lambda i: P + f'/subagents/workflows/wf_{i}/journal.jsonl'
HB = 'early-round images not shown on this page'
OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/reviewers_page/data/earlier_art_reviews.json'

def R(name, kind, goal, instr, bar, inputs, results):
    return dict(name=name, kind=kind, goal=goal, instructions_verbatim=instr, pass_bar=bar, inputs=inputs, results=results)

def RD(id, title, date, script, wid, tested, reviewers, outcome, code_key='Not blind: reviewers saw real file names and were told what each file was.', result_files=None):
    return dict(id=id, title=title, date=date, script_path=SC + script, journal_path=J(wid) if wid else 'not recorded',
                what_was_tested=tested, reviewers=reviewers, outcome=outcome, code_key=code_key,
                held_back_images=HB, shareable_images=[], result_files=result_files or [])

ORIG = "the user's uploaded original comic pages and close-up crops (ground truth)"
rounds = []

# ---------------- 4 Dec: the earlier (female-design) turnaround ----------------
rounds.append(RD('E01', 'Likeness audit: originals vs the first turnaround', '2026-12-04', 'taylor-likeness-audit-wf_8918a8ae-2b0.js', '8918a8ae-2b0',
  "The first four-view turnaround (front, both sides, back) of the earlier Taylor design (then drawn as a woman in her early twenties, from the user's comic) against the original comic pages, after the user said the tan line, the hair above the shorts, orientation and eyes were wrong.",
  [R('Four audit lenses (face/eyes, skin/body, outfit/orientation, picky art director)', 'likeness judge',
     'List every way the current views differ from the originals, with evidence and a severity 1-5.',
     'The ORIGINALS are the ground truth. Your job is to describe her appearance precisely and find what our current images get wrong. | YOUR LENS: PICKY ART DIRECTOR, NO CHECKLIST. ... list EVERY difference you can find ... plus anything that would make the user say "that\'s not her".',
     'No pass/fail; each feature gets a verdict (correct / wrong / missing / partly wrong / not visible) and severity 1-5 (5 = destroys the likeness).',
     ORIG + '; the four current views /home/user/kyoko-agent/taylor/taylor_front.png, taylor_side_right_profile.png, taylor_back.png, taylor_side_left_profile.png; the turnaround sheet; the written spec taylor_spec.md.',
     'face/eyes: 13 features (5 wrong, 7 partly wrong, 1 correct); skin/body: 13 (3 wrong, 6 partly wrong, 1 missing, 3 correct); outfit/orientation: 18 (3 wrong, 9 partly wrong, 1 missing, 4 correct); art director: 16 (4 wrong, 9 partly wrong, 1 missing, 2 correct).'),
   R('Synthesizer', 'merger', 'Merge the four audits into one spec and a ranked discrepancy list; turn disagreements into yes/no questions.',
     'Where auditors disagree with each other, do not average: open the cited images, zoom, and decide from the evidence yourself',
     'n/a', 'The four audit reports plus the same images.',
     '24 discrepancies (top severity 5: the waistband area detail, the tan line, the eyes; severity 4: swapped side-view labels, side views not true profiles, band-aid on the wrong knee, visor drawn as a cap) and 11 open conflicts.'),
   R('Independent checkers (two per question)', 'fact checker', 'Answer one open question from the originals only, without trusting earlier answers.',
     'YOUR ROLE: INDEPENDENT CHECKER ... Answer this question from the ORIGINALS only, without trusting anyone\'s earlier answer',
     'Each gives an answer with high/medium/low confidence.', ORIG + ' only.',
     '6 checks on 3 questions (which eye state to show, glowing-eye shape, which side the fang is on): all 6 answered YES with high confidence.')],
  'Produced the corrected spec and the fix list for the next rebuild. Only the first 3 of 11 conflicts got independent checks.'))

rounds.append(RD('E02', 'Front view judges, round 1 (six candidates)', '2026-12-04', 'taylor-front-judge-wf_9a536d4c-72d.js', '9a536d4c-72d',
  'Six AI-generated front-view candidates for the earlier design, scored item by item against the originals and spec.',
  [R('One strict judge per candidate', 'likeness/spec judge', 'Score a 25-item checklist pass/partial/fail and rate likeness; mark whether each fail is fixable by a small local edit.',
     'Score each checklist item pass / partial / fail with a short concrete note. Also mark whether a failure could be fixed by a small local image edit',
     'Score in code = checklist points (pass 2, partial 1, max 50) + 3 x likeness - 4 x unfixable fails; top two go head-to-head.',
     'One candidate image each (scratchpad/taylor/v2/front__*.png), ' + ORIG + ', taylor_spec.md.',
     'Checklist points 38, 37, 36, 33, 31, 26 of 50; likeness 6-7 of 10; no unfixable fails recorded.'),
   R('Head-to-head judge', 'comparison judge', 'Pick the better base of the top two and write the edit plan.',
     'Weigh likeness to the originals and problems that cannot be fixed by local edits much more heavily than fixable details.',
     'n/a', 'The two top candidates plus the judges\' notes.',
     'Picked the candidate with 37/50 points (calm face, better thighs and waist) over the 38/50 one (worried expression, sweat drops).')],
  'One front picked as the base for edits.', code_key='Not blind: candidates were real file names (named after the generator that made them).'))

rounds.append(RD('E03', 'Side/back views judge (stopped)', '2026-12-04', 'taylor-views-judge-wf_6955ab35-2c8.js', '6955ab35-2c8',
  'Side and back candidates ranked by two judges per view, then a cross-view consistency check.',
  [R('Spec and likeness judges per view', 'ranking judge', 'Score every candidate 0-100 for one view.',
     'CANDIDATES (score every one 0-100; 100 = flawless and indistinguishable from the original artist\'s Taylor)',
     'Mean of the two judges minus 6 per unfixable defect.', 'Side/back candidates in scratchpad/taylor/v2/ plus the approved front FRONT_FINAL.png and ' + ORIG + '.',
     'not recorded: only two judges started and no results were saved.')],
  'Stopped and replaced by E04.'))

rounds.append(RD('E04', 'Side/back views judge from the second approved front', '2026-12-04', 'taylor-n21-views-judge-wf_ddc82380-8d6.js', 'ddc82380-8d6',
  'About 11-12 generated candidates per view (her-left, her-right, back) made from the newly approved front.',
  [R('Spec lens judge (one per view)', 'checklist judge', 'Score every candidate 0-100 against a per-view checklist.', 'YOUR LENS: strict checklist compliance. Go item by item for every candidate.',
     'Merged rank = mean of 3 judges minus 5 per unfixable defect.', 'All candidates for one view (scratchpad/taylor/v2/n21*), the approved front v3/FRONT_N21.png, ' + ORIG + ', the spec.',
     'Best scores: her-left 70, her-right 76, back 72.'),
   R('Likeness lens judge (one per view)', 'likeness judge', 'Is it the same character as the approved front, cleanly rotated?',
     'Above all: is this the same character (face, freckles and blush style, body proportions and build, skin colour, hair colour and length, line weight, cel-shading style, scale) and a clean, correct rotation?',
     'Same as above.', 'Same files.', 'Best scores: her-left 72, her-right 80, back 72.'),
   R('Hard-fail hunter (one per view)', 'adversarial judge', 'Hunt for disqualifying errors (wrong facing, mirrored details, extra fingers, sweat, text).',
     'Assume each candidate has at least one such error until you have checked; be exact about what and where.',
     'Same as above.', 'Same files.', 'Best scores: her-left 72, her-right 78, back 74.'),
   R('Cross-view consistency picker', 'consistency judge', 'Choose one per view so the four read as one character.', 'Re-check the judges\' claims yourself; they may be wrong.',
     'n/a', 'Top 3 per view with merged notes, plus the front.',
     'Picked one per view (not always the top scorer) with 7, 8 and 5 local fixes; flagged long cap-like visor bills on all side/back picks.')],
  'One candidate per view picked for local fixes.', code_key='Not blind: file names showed which generator made each candidate.'))

rounds.append(RD('E05', 'Final turnaround verify (v3)', '2026-12-04', 'taylor-final-verify-wf_623c9632-f21.js', '623c9632-f21',
  'The finished v3 four-view turnaround after local edits.',
  [R('Three lenses: spec/orientation, cross-view consistency, edit artifacts', 'adversarial reviewer', 'Find real, zoom-verified problems in the finished views.',
     'Be adversarial: assume there are still problems and hunt for them, but do not invent any.', 'No pass/fail; issues rated high/medium/low.',
     '/home/user/kyoko-agent/taylor/v3/front.png, her_left_side.png, back.png, her_right_side.png, taylor_turnaround.png; the spec; ' + ORIG + '.',
     'spec: 6 issues (4 medium, 2 low); consistency: 10 (1 high: visor end tabs sticking out of the hair; 5 medium, 4 low); artifacts: 15 (7 medium, 8 low).')],
  'Issues found; the user later rejected this turnaround (height, legs, tan lines, freckles, style).'))

rounds.append(RD('E06', 'Spec rebuild readers (v5)', '2026-12-04', 'taylor-spec-v5-wf_f91f3cd7-407.js', 'f91f3cd7-407',
  "Re-derived the design spec from the originals after the user rejected v3; each reader also listed errors in the user's partly-correct front image and in the rejected turnaround.",
  [R('Five readers (proportions, front tan lines, back tan/freckles, face/style, outfit)', 'measurer / error lister', 'Measure the originals and list every concrete error in the user image and previous turnaround.',
     'GROUND TRUTH = the original comic art below. Everything you report must come from it, with evidence. | Separate what you SAW from what you infer. If the originals do not show something, say so.',
     'n/a (findings, not a verdict)', ORIG + "; the user's full-body front image; the rejected v3 views; the old spec.",
     'Errors listed in the previous turnaround: proportions 7, front tan 9, back tan/freckles 12, face/style 17, outfit 9 (e.g. figure only about 6.0 head-heights tall; invented diagonal tan stripes).'),
   R('Synthesizer', 'merger', 'Merge into one spec, edit prompts and per-view judge checklists.', 'Where they conflict, open the originals yourself and settle it.', 'n/a', 'The five reports.',
     'Wrote the v5 spec, prompts, and checklists of 25 / 19 / 18 / 15 items; 7 open questions.')],
  'New spec and checklists used by later judges.'))

rounds.append(RD('E07', 'Front view judges, round 2 (rebuilt v5 front)', '2026-12-04', 'taylor-front-judge-wf_8ba58bf0-e22.js', '8ba58bf0-e22',
  'The rebuilt v5 front view, against the originals and the new spec.',
  [R('Four lens judges (build, tan/freckles, face/style, outfit)', 'defect judge', 'Report real, visible defects with exact regions and fixes; give an overall score.',
     'Report only real, visible defects. ... severity (critical = clearly breaks her design or the user\'s complaints; major = noticeable deviation; minor = small polish)',
     'Overall score 0-100 per lens; no fixed pass line.', 'scratchpad/taylor/v5/FRONT_v5.png, the user\'s front image, ' + ORIG + ', the spec.',
     'Scores: build 72 (4 major, 3 minor), tan 72 (2 major, 8 minor), face 80 (1 major, 7 minor), outfit 76 (2 major, 6 minor).'),
   R('Skeptical verifier', 'critic', 'Re-check every reported defect; reject what is not really visible.',
     'Reject anything that is not actually visible, is a matter of taste not supported by the originals, contradicts the user decisions, or would be invisible at normal viewing size.',
     'n/a', 'The four reports and the same images.', '20 confirmed (9 major, 11 minor), 8 rejected, a 21-step fix order.')],
  'Fix list handed to the retouchers (E08).'))

rounds.append(RD('E08', 'Front fixes re-judge (v6 front)', '2026-12-04', 'taylor-front-fixes-wf_0fa70f69-9ee.js', '0fa70f69-9ee',
  'The front after three pixel-edit packages (body/outfit, face/hair, legs/feet).',
  [R('Two judges (whole figure; detail and likeness)', 'quality judge', 'Find real defects and regressions compared with the previous version.',
     'You are a strict reviewer (do not edit anything) of ... Report only real defects visible at normal size or clear edit artefacts.',
     'Score 0-100; no fixed pass line.', 'scratchpad/taylor/v5/fix/FRONT_v6.png and the previous Q13.png, plus originals.',
     'whole: 85 (2 minor); detail: 82 (1 major: hair tips cut into an even row of scallops; 3 minor).')],
  'Became front_v6.'))

rounds.append(RD('E09', 'v6 side/back views judge', '2026-12-04', 'taylor-v6-views-judge-wf_c214e325-86a.js', 'c214e325-86a',
  'Four candidates per view made from front_v6.',
  [R('Spec and likeness judges (two per view)', 'ranking judge', 'Score every candidate 0-100; penalise any that is thicker than the lean front.',
     'IMPORTANT USER FEEDBACK: ... she is LEAN AND FIT. Compare hip width, buttock size, thigh and calf thickness against the front view and the originals; penalise any candidate that is thicker or curvier than the front.',
     'Mean minus 6 per unfixable defect.', 'Candidates in scratchpad/taylor/v6gen/, the front /home/user/kyoko-agent/taylor/front_v6.png, ' + ORIG + '.',
     'Best scores: her-left 72/62, her-right 63/60, back 74/72; every best candidate still had 1-3 unfixable notes.'),
   R('Consistency picker', 'consistency judge', 'Pick one per view and list exact local fixes.', 'Re-check the judges\' claims; they may be wrong.', 'n/a', 'Top 2 per view plus the front.',
     'Picked one per view with 9, 8 and 8 fixes; found crown-to-ground heights differing up to about 84 px between views.')],
  'Picks went on to local fixes (v7).', code_key='Not blind: file names showed the generator.'))

rounds.append(RD('E10', 'v7 turnaround verify', '2026-12-04', 'taylor-v7-verify-wf_e50ccc3b-557.js', 'e50ccc3b-557',
  'The four v7 views after the user complained about tan lines and leftover lines where the shirt was removed on the back.',
  [R('Three reviewers (tan lines, edit artifacts, consistency)', 'defect reviewer', 'Find every problem with file, box and fix.',
     'Be concrete and skeptical; verify each claim by zooming.', 'Severity: high = noticeable at sheet scale or contradicts the originals.',
     '/home/user/kyoko-agent/taylor/front_v7.png, herleft_v7.png, herright_v7.png, back_v7.png, turnaround_v7.png, earlier versions, ' + ORIG + '.',
     'tan lines: 14 issues (6 high); artifacts: 15 (3 high); consistency: 14 (5 high). All three agreed the user was right about the shirt-removal patch on the back.')],
  'Fixes made for v8.'))

rounds.append(RD('E11', 'v7 smudge hunt', '2026-12-04', 'taylor-v7-smudge-hunt-wf_19e8aa53-c11.js', '19e8aa53-c11',
  'Whether freckle and hair edits had smudged the tan-line edges in v7.',
  [R('Two hunters (waist band area; leg openings and crescents)', 'artifact hunter', 'Find every smudged, blurred or doubled tan-line edge and measure it.',
     'Measure: sample pixel rows/columns across the band edge with Python (numpy/PIL) to see how many px the pale-to-tan transition takes (crisp = 1-3 px).',
     'Crisp edge = 1-3 px transition.', 'The four v7 views and ' + ORIG + '.',
     'waist: 25 issues (6 high, 10 medium, 9 low); leg openings/crescents: 14 (3 high, 5 medium, 6 low).')],
  'Repairs made for v8.'))

rounds.append(RD('E12', 'v8 verify', '2026-12-04', 'taylor-v8-verify-wf_ff882469-706.js', 'ff882469-706',
  'The four v8 views for tan-line and smudge defects.',
  [R('One reviewer per view', 'defect reviewer', 'Report defects a viewer would notice at 100% zoom; list what was checked and fine.',
     'Be skeptical and thorough, but do not invent problems: confirm each by zooming in.', 'high = obvious at normal size; medium = visible when looking closely; low = nitpick.',
     '/home/user/kyoko-agent/taylor/front_v8.png, back_v8.png, herleft_v8.png, herright_v8.png.',
     'front 4 (1 medium); back 8 (3 medium); her-left 6 (3 medium); her-right 6 (3 medium); no high issues; 11 items checked OK per view.')],
  'Targeted fixes, then E13.'))

rounds.append(RD('E13', 'v8 re-check with refuters', '2026-12-04', 'taylor-v8-recheck-wf_a96b0cd0-635.js', 'a96b0cd0-635',
  'Whether the listed v8 fixes held, and any remaining artifacts.',
  [R('One reviewer per view', 'fix checker', 'Confirm each fixed spot and scan for remaining defects.', 'Report only things a viewer would notice at 100% zoom.', 'Each fixed spot ok / not ok.',
     'The four *_v8.png views with *_v7.png for comparison.', 'All listed fixes held (back 8/8, her-left 4/4, front 4/4, her-right 5/5); 1 new medium issue (back), the rest low.'),
   R('Refuter for each medium finding', 'refuter', 'Try to prove a claimed defect is not real.', 'Try to refute the claim. ... Default to real=false if it is intended shading or you cannot see it.',
     'real true/false', 'The one flagged region.', '1 check: confirmed real but downgraded to low (a small seam in a thigh rim highlight).')],
  'Accepted as v8.'))

rounds.append(RD('E14', 'Tan-band detail review (v9)', '2026-12-04', 'review-tanband-detail-wf_bc86d4b6-ecd.js', 'bc86d4b6-ecd',
  'v9, where body detail lines were meant to continue through the pale tan bands, per the user.',
  [R('One reviewer per view plus a side-consistency reviewer', 'request checker', 'Did v9 meet the user request for this view? List new problems.',
     'Report only problems actually visible in v9 at normal (1x-2x) viewing', 'request_met yes/no per view.',
     'scratchpad/taylor/review9/*_src.png, *_v8.png, *_v9.png and the user\'s reference crops.',
     'Request met: front, back, her-left, sides yes; her-right no (partial). Medium findings: 3.'),
   R('Refuters', 'refuter', 'Try to refute each medium/high finding.', 'Try to REFUTE it ... Default to real=false if you cannot see it.', 'real and visible at 1x',
     'The flagged boxes.', 'All 3 confirmed real and visible at 1x (a band seam, colour leaking down a thigh, a grey smear in a glove cuff).')],
  'Fixes applied.'))

rounds.append(RD('E15', 'v12 clothed and bare views glitch review', '2026-12-04', 'taylor-bare-review-wf_65684bba-c25.js', '65684bba-c25',
  'The v12 clothed side views and the bare (unclothed) reference views of the earlier design.',
  [R('Four reviewers (bare front, bare sides, bare back, clothed sides)', 'glitch reviewer', 'Find real visible defects; check the user\'s complaint about the her-right side.',
     'Be concrete and skeptical; report only real visible defects a viewer would notice', 'high / medium / low per defect.',
     '/home/user/kyoko-agent/taylor/bare_v12/*.png and herleft_v12.png, herright_v12.png.',
     'bare front 19 defects (3 high); bare sides 41 (10 high); bare back 19 (6 high); clothed sides 16 (no high; the user\'s complaint mostly fixed).')],
  'Fed the v13 redraw (E16).'))

rounds.append(RD('E16', 'v13 redraw reviews (three lenses per view)', '2026-12-04', 'taylor-art-fix-13-wf_02c1895b-c46.js', '8bedda1a-c43',
  'Each view (clothed + bare) after an artist agent redrew it, especially the freckles the user called unnatural.',
  [R('Natural human body lens (one per view)', 'realism reviewer', 'Check what a real body would not do: freckles in bands or stencils, flat covered skin.', 'Check everything a real human body would not do: freckles in bands or stencils, with hard edges, following a hem or tan line, evenly spaced',
     'Verdict: would the user accept these two images now?', 'scratchpad/taylor/fix13/<view>/clothed_v13.png and bare_v13.png, v12 versions, ' + ORIG + '.',
     'All 4 views: "not yet"; 14-18 defects per view, 0-2 high.'),
   R('Linework lens (one per view)', 'glitch reviewer', 'Hunt every smudge, ghost line, halo, seam.', 'Sweep the whole figure in overlapping tiles at 3-4x zoom; small problems of a few pixels count.', 'Same verdict question.', 'Same files.',
     'All 4 views: "no / not yet"; 35-49 defects per view, 2-4 high.'),
   R('On-model lens (one per view)', 'likeness reviewer', 'Compare with the originals and spec; check clothed/bare agree.', 'Compare against the original comic art and the spec', 'Same verdict question.', 'Same files.',
     'Front clothed "on-model, expect the user to accept"; other views "not yet"; 10-26 defects.')],
  'Not accepted; went to the v14 round.'))

rounds.append(RD('E17', 'Shared freckle tool checks (v14)', '2026-12-04', 'taylor-freckles-14-wf_3482111c-f92.js', '3482111c-f92',
  'One shared tool that places natural freckles in every view, and its demo images.',
  [R('Natural look checker', 'realism reviewer', 'Do the freckles read like the comic and like real skin?', 'In the bare images, does each buttock read as ONE natural field ... nothing that looks like dust, pepper, dirt or a stencil?', 'READY / NOT READY verdict.',
     'Tool demos in the freckle tool folder and ' + ORIG + '.', 'NOT READY: 12 issues (1 high: still a dense band along the tan line).'),
   R('Tool checker', 'code tester', 'Run the tool; check determinism, clothed/bare match, clean erasing.', 'Read freckles14.py, calibration.md/json and README.md, then run it yourself on fresh crops', 'READY / NOT READY.', 'The tool code and copies of v13 images.',
     'NOT READY: 15 issues (3 high: clothed and bare did not carry the same dots).')],
  'Builder revised it; self-reported all demo checks passing and marked READY (no second independent check recorded).'))

rounds.append(RD('E18', 'Tan line and freckle research fact-check', '2026-12-04', 'taylor-tan-freckle-research-wf_1988b651-71d.js', '1988b651-71d',
  'Research reports on real tan lines and freckles, and measurements of how the comic draws them, before turning them into drawing rules.',
  [R('Web fact-checkers (one per topic)', 'fact checker', 'Check every claim against its cited sources.', 'Default to unverifiable rather than confirmed when unsure. Numbers must match the source.', 'confirmed / partly / refuted / unverifiable per claim',
     'The research reports and their cited web pages.', 'Every cited site failed to load (DNS errors), so all claims were marked unverifiable (16, 16 and 19 claims).'),
   R('Comic measurement checker', 'measurement checker', 'Re-measure every numeric claim about the originals with its own code.', 'Re-measure every numeric claim yourself with your own Python', 'same scale', ORIG + '.', '20 claims checked (mix of confirmed and partly).'),
   R('Critic', 'critic', 'Find unbacked, contradictory, missing or undrawable rules.', 'Find: rules not backed by a verified source or a measurement (or presented as fact when they are inference)', 'n/a', 'The rules document and research.', 'About 30 points; the rules were rewritten as revision 2.')],
  'Rules document revised; web claims remained unverified.'))

rounds.append(RD('E19', 'v14 redraw reviews (front re-pose, back, sides)', '2026-12-04 to 2026-12-05', 'taylor-art-fix-14-wf_de77cbea-de4.js', 'e8d66eb3-755',
  'Each view after the v14 redraw (two review rounds each); the front was also re-posed to match the others.',
  [R('Realism, linework and on-model lenses (per view, two rounds)', 'defect reviewer', 'Same three lenses as v13, plus checks for regressions.', 'Compare against the previous version for REGRESSIONS (lines that got softer, lighter or broken).',
     'Verdict: would the user accept these two images now?', 'scratchpad/taylor/fix14/<view>/ clothed and bare v14a then v14, plus originals.',
     'Final round verdicts: back "probably yes at normal size" (linework) but "not yet" (realism, on-model); her-left and her-right "not yet / close"; no high defects left on sides/back.'),
   R('Pose consistency lens (front only)', 'pose judge', 'Does the front pose match the other views?', 'Report every mismatch a viewer of the four-view sheet would notice.', 'Same verdict question.', 'Front with mirrored back and her-left at the same scale.',
     'Round 1: no (2 high); round 2: no (4 high). Front linework/on-model also "not yet".')],
  'Not fully accepted. Journals: e8d66eb3 (back), 4a6f0216 (sides), 4c513220 (front).',
  result_files=[J('4a6f0216-53b'), J('4c513220-f78'), SC + 'taylor-front-repose-14.js']))

rounds.append(RD('E20', 'v15 rulebook and freckle tool reviews', '2026-12-05', 'taylor-v15-prep-wf_81f11436-244.js', '81f11436-244',
  'The final per-view drawing rulebook and freckle tool v15.',
  [R('Rulebook reviewer', 'document reviewer', "Check every user answer is applied and numbers are possible on the art.", 'Be skeptical. Check: (1) every user answer in DECISIONS K and L (L1-L6) is applied exactly', 'READY / NOT READY', 'RULES_V15.md and the v14 images.', 'NOT READY: 20 defects (4 high).'),
   R('Freckle realism reviewer', 'realism reviewer', 'Would the user accept the freckles?', 'Would the user, who said the old freckles looked unnatural, accept this?', 'READY / NOT READY', 'Tool demos and comic crops.', 'NOT READY: 7 defects (1 high).'),
   R('Freckle tool reviewer', 'code tester', 'Run the tool; check determinism and untouched pixels.', 'check determinism (byte-identical reruns), that pixels outside the supports and the whole face are byte-identical', 'READY / NOT READY', 'The tool.', 'NOT READY: 13 defects (4 high).')],
  'Both were revised; no independent re-review recorded.'))

rounds.append(RD('E21', 'Front face fix (straight-ahead head)', '2026-12-05', 'taylor-front-face-fix-wf_8710391c-9eb.js', '8710391c-9eb',
  'A regenerated straight-ahead front head composited into the clothed and bare fronts.',
  [R('On-model, straight-ahead and glitch reviewers', 'face reviewer', 'Same person? Measurably straight? Any seams?', 'STRAIGHT AHEAD: measure it. Draw the face centre line and horizontal guides', 'Verdict text per lens.',
     'scratchpad/taylor/fix15/front_face/clothed_v15face.png and bare_v15face.png vs v14.', 'straight: PASS (1 medium: visor still tilted); on-model: PASS WITH FIXES (2 medium); glitch: PASS WITH MINOR FIXES (2 medium).')],
  'Fix round 2 started; no result recorded. The user later found this face softer than v14, which led to E22.'))

rounds.append(RD('E22', 'Front face quality panel (pixel-preserving rebuild)', '2026-12-05', 'taylor-front-face-quality-wf_362f87b4-f4a.js', '362f87b4-f4a',
  'Three artists rebuilt the straight-ahead face from v14\'s own pixels with different methods (A, B, C); judges picked one; final reviews.',
  [R('Quality, straightness and on-model judges (per candidate, then final)', 'quality judge', 'Score 1-10 per lens; quality is a hard gate.',
     'QUALITY: is the face at least as crisp as v14 everywhere ... Anything softer, greyer, smudged, warped, jaggy, haloed or mushy is a defect. Score 1-10',
     'Final pass bar in code: no high defects and every lens score 8 or more.', 'Candidates in scratchpad/taylor/fix16/front/A, B, C, then the finished face.',
     'Candidates: A 6/7.5/7, B 8/7/7, C 6/8/6 (quality/straight/on-model). B won. Final round 1: 7, 8, 8.')],
  'Did not reach the bar (quality 7); a second fix round started but no result was recorded.'))

rounds.append(RD('E23', 'Restore body definition lines (all 8 views)', '2026-12-05 to 2026-12-08', 'restore-definition-lines-wf_a2e45f57-51b.js', 'a2e45f57-51b',
  'Lost anatomy and definition lines redrawn on the clothed and bare v14 views.',
  [R('Anatomy/fidelity lens (per view, up to 3 rounds)', 'anatomy reviewer', 'Fail the view if any listed feature is missing, misplaced or wrong.', 'Compare every changed region and the whole figure with the OG pages', 'pass true/false', 'scratchpad/taylor/fix16/defs/<view>/ outputs vs v14.',
     'After 3 rounds only her-left passed; front, back, her-right still failed (3-7 defects each).'),
   R('Pixel quality lens (per view)', 'quality reviewer', 'Fail if new lines are softer or wider than v14\'s or anything outside the mask changed.', 'Fail if anything outside the change mask differs from v14, if protect masks were touched, if new lines are softer, greyer, wider-edged or blurrier than v14\'s own interior lines',
     'pass true/false', 'Same.', 'After 3 rounds only the back passed; others failed on 2-4 small line defects.')],
  'Mostly not passed; a cross-view summary was written.'))

rounds.append(RD('E24', 'Front chest match panel', '2026-12-05', 'taylor-front-chest-match-wf_2eef6920-99f.js', '2eef6920-99f',
  'Three artists reshaped the front chest so it matched the side views (earlier design); judges picked one; two final review rounds.',
  [R('Cross-view, anatomy, quality and clothed-vs-bare judges', 'panel judge', 'Score 1-10 per lens with defects.', 'CROSS-VIEW: ... Would the user still say the front and side breasts differ? Score 1-10.',
     'No high defects and every score 8 or more, or stop after round 2.', 'Candidates in the chest work folder, measurements align.json.',
     'Candidates A/B/C scored 6-8; B won. Final round 2: 7, 7.5, 8.5, 8.')],
  'Stopped after round 2 without meeting the 8 bar on two lenses.'))

rounds.append(RD('E25', 'Outline repair reviews', '2026-12-05 to 2026-12-08', 'outline-repair-wf_e9172110-b9f.js', 'e9172110-b9f',
  'Re-inked outlines on all eight views (clothed and bare).',
  [R('Smoothness, anatomy and fresh-eyes hunt lenses (per view)', 'line reviewer', 'Fail on any cut, gap, jaggy, blob, halo or unnatural shape.', 'Fail on any cut, gap, jaggy, wobble, bump, notch, kink, width jump, doubled line, blob, halo, grey fringe or blur',
     'pass true/false; loop until all pass (up to 4 rounds).', 'scratchpad/taylor/fix16/outline/<view>/ outputs vs v14.',
     'Round 0: all 12 reviews FAIL (17-37 defects each). Later rounds not recorded.')],
  'Run did not finish; no passing result recorded.'))

rounds.append(RD('E26', 'Proportions decision judges', '2026-12-05', 'g1-proportions-check-r2-wf_ac409846-f3c.js', 'ac409846-f3c',
  'Which body landmark heights all four views should share, decided from the original comic art rather than renders.',
  [R('Two independent judges, then a synthesizer', 'decision judge', 'Choose an option for the shared heights from the measurements.', 'The goal is a turnaround where all four views share the same landmark heights AND match the ORIGINALS as closely as possible (the renders count for nothing against them).',
     'n/a', 'Three measurement reports (originals, the four v14 views, the front vs the render).', 'Both judges chose a new option D; the synthesis set 1 head = 333 px, crown-anchored, no head resized.')],
  'Decision written. An earlier run of the same check (wf_51b57dfc) stopped with no results.'))

rounds.append(RD('E27', 'Front head matching the originals (face 17)', '2026-12-05 to 2026-12-08', 'face17-originals.js', '87087819-4e6',
  'Three candidate front heads (A, B, C) built to match the originals at v14 pixel quality, then a review loop.',
  [R('Quality, design and on-model judges', 'panel judge', 'Score each candidate, then review the finished head each round.', 'Anything that reads flat, pasted, stretched, turned or off-model fails.',
     'pass true/false from all three lenses', 'Candidates in scratchpad/taylor/fix16/face17/, then final/clothed_v17face.png and bare_v17face.png.',
     'Candidates: A 7-7.5, B 5-5.5, C 4.5-6; A chosen. Review rounds 0, 1, 2: all three lenses FAIL each time (4-13 defects).')],
  'Never passed; round 3 did not finish.'))

rounds.append(RD('E28', 'Chest target study verifiers', '2026-12-05 to 2026-12-08', 'chest-study-from-originals-wf_1847410c-516.js', '1847410c-516',
  'A measured chest target for the earlier design, built from the original panels.',
  [R('Three verifiers (looks like the originals, consistency, skeptic)', 'verifier', 'Try to show the target is wrong.', 'Lens: ADVERSARIAL. Try to show the target is wrong ... Default to finding fault; report only real, evidenced problems with numbers.',
     'pass true/false', 'CHEST_TARGET.md, overlays, evidence sheet, ' + ORIG + '.', 'All 3 failed it: 7 (1 high), 16 (4 high), 9 (1 high) problems.')],
  'Target revised once (revision 2); no re-verification recorded.'))

# ---------------- 8 Dec: Taylor as a femboy man ----------------
rounds.append(RD('E29', 'His canon detail sheet verifiers', '2026-12-08', 'him-canon-detail-sheet-wf_7cdbffea-769.js', '7cdbffea-769',
  "A written detail sheet of Taylor as a 22-year-old femboy man, from the canon front image the user picked.",
  [R('Three verifiers (sides and counts; clothing fit; face, skin, body)', 'fact checker', 'Check every claim in the sheet against the pixels.', 'For every claim in your lens, look at the pixels (crop and zoom) and decide if it is right.',
     'n/a', 'The canon front image, HIM_DETAILS.md and the two prompt files.', 'Claims checked 52, 108, 96; corrections 16, 18, 18.'),
   R('Completeness critic', 'critic', 'What is still missing or vague?', 'What visible detail is still missing or vague (anything an artist redrawing him from the sheet alone would get wrong)?', 'n/a', 'The sheet and image.', '25 changes (19 additions, 3 corrections).')],
  'Sheet corrected.'))

rounds.append(RD('E30', 'His turnaround reviews (clothed; nude set not made)', '2026-12-08', 'him-turnaround-clothed-nude-wf_a0327ef4-d40.js', '6cf5b4dd-1fe',
  'Side and back views of him made from the canon front; a nude set was also planned.',
  [R('Per-view reviewer', 'likeness / adult-reading reviewer', 'Is the view usable? Does he read as an adult?', 'Judge the ... view against the check list in CONTEXT, especially side-placement rules, proportions ... and adult reading.',
     'chosen = usable path, or empty if it must be redone', 'Each view FINAL.png beside the canon front.',
     'Clothed back usable ("clearly adult", 12 minor defects); his-right sent back (pose); his-left missing then remade. Nude views: generators declined or failed, so nothing was reviewed; reviewers marked adult reading "borderline".'),
   R('Final reviewer', 'consistency / adult-reading reviewer', 'Check all views together.', 'Check across ALL views together ... and that he reads clearly as an adult man in every view.', 'n/a', 'The clothed sheet and singles.',
     'Clothed sheet usable with medium fixes. Face "does not read clearly as an adult man in any view"; his-right profile read youngest. Flagged as a blocker for any nude use.')],
  'Clothed views kept; no nude sheet built.'))

rounds.append(RD('E31', 'His phone rig review', '2026-12-08', 'him-rig-wf_82cecc56-d38.js', '82cecc56-d38',
  'His 2D phone avatar rig (expression plates, eyes, mouths, body).',
  [R('Independent rig reviewer (then re-check)', 'rig reviewer', 'Identity on every plate, adult reading, registration, format.', 'Adult reading of every expression (a grown 22-year-old man). Flag any plate that reads young or childish.',
     'pass true/false; must_fix only for things that would look wrong on the phone', 'The rig folder, previews and app screenshots.',
     'Review 1: FAIL, 3 must-fix (background band and others), adult reading "clearly adult". After repair: PASS, 0 must-fix.')],
  'Rig passed.'))

rounds.append(RD('E32', 'Adult face revision: three-judge age gate', '2026-12-08', 'him-face-rev-nude-wf_d5fdc913-3de.js', 'd5fdc913-3de',
  "Five revised face candidates (the user approved slightly changing his eyes and head shape so he reads clearly adult), then new clothed side heads; nude views were attempted after.",
  [R('Age skeptic judge', 'age judge', 'Find any candidate a reasonable viewer could read as under 18.', 'Mark clearly_adult=true only if you are confident a stranger would read him as 20 or older; when unsure, false.',
     'Gate in code: all 3 judges say clearly adult, not under 18, apparent age 20+; plus likeness 7+ and craft 6+.', 'Head crops and full images C1-C5 and the canon head; judges were told not to read key.json.',
     'Apparent ages C1 24, C2 19 (could read under 18), C3 24, C4 22, C5 26.'),
   R('Likeness judge', 'likeness judge', 'Still the same character? Also answer the age fields.', 'Is it still recognisably the same character as the canon', 'Same gate.', 'Same.', 'Ages C1 22, C2 20 (could read under 18), C3 24, C4 21, C5 24; likeness 6.5-8.5.'),
   R('Craft judge', 'craft judge', 'Seams, warps, asymmetry; also answer the age fields.', 'Composite seams, halos, mismatched line weight or shading, warped features', 'Same gate.', 'Same.', 'Ages C1 23, C2 19 (could read under 18), C3 24, C4 22, C5 24; craft 5.5-8.5.'),
   R('Side-head checkers and nude reviewers', 'adult-reading reviewer', 'Check the new clothed side heads; review any nude view.', 'Default to fail when unsure. Does the profile read clearly as an adult man of 20+?', 'pass and "clearly adult"', 'New clothed side views; nude FINAL files if any.',
     'Both clothed side heads passed "clearly adult". Nude: front and sides were not made (generators declined); the back was made, then deleted by its reviewer (adult reading "borderline"). No nude sheet.')],
  'C4 chosen as the new clothed front face; no nude images kept.',
  code_key='Blind codes C1-C5 (judges did not see key.json): C1 = moderate change, C2 = slight (smallest change), C3 = moderate (two slight passes), C4 = slight plus a hint of Adam\'s apple (chosen), C5 = moderate.'))

rounds.append(RD('E33', 'Vampire-bite studs check', '2026-12-08', 'vampire-bites-consistency-wf_014cd8d5-c01.js', '014cd8d5-c01',
  'Lip studs made to match the canon in every clothed view.',
  [R('Independent checker', 'consistency checker', 'Right number, size and place of studs in every view; nothing else changed.', 'INDEPENDENT CHECK (adversarial; default to fail when unsure).', 'pass true/false', 'Before/after images, the changed views and the canon mouth.',
     'PASS; 5 nits, no fixes needed.')],
  'Passed.'))

rounds.append(RD('E34', 'His hands (app design) judges and review', '2026-12-08', 'taylor-hands-design-wf_c1b6ef25-90f.js', 'c1b6ef25-90f',
  "Not art: a written design for letting him browse, change his look and sign up inside his phone app. Two designs (A, B) were compared.",
  [R('Humanness and honesty judge', 'design judge', 'Does he really perceive and act like a person, at human pace?', 'Score each 0-10: does he really perceive, decide and act like a person, through a screen, at human pace', 'n/a', 'design_A.md and design_B.md.', 'A 8, B 6.5.'),
   R('Safety, feasibility and cost judge', 'design judge', 'Will it run on the phone; are hard lines enforced in code?', 'is every hard line enforced in code (not just prompts)', 'n/a', 'The two designs and RESEARCH.md.', 'A 5.5 (fatal as written: browser unsandboxed next to app files), B 8.'),
   R('Adversarial reviewer', 'design reviewer', 'Hunt for gaps in the merged design.', 'ADVERSARIAL REVIEW ... (default to finding problems)', 'n/a', 'PHASE1_DESIGN.md, PHASE2_OUTLINE.md, FOR_THE_USER.md.', '31 required changes.')],
  'Design revised with the changes.', code_key='Not blind.'))

rounds.append(RD('E35', 'Piercing detail prototype judges', '2026-12-08', 'piercing-detail-proto-wf_687308db-ca5.js', '687308db-ca5',
  'Two ways (hand paint-over vs image-model crop re-render) to give his 10 piercings real dimension, on a copy of the canon front.',
  [R('"Reads as real jewelry" judge', 'quality judge', 'Which reads as real jewelry at 1x?', 'which reads as a real dimensional piercing at NORMAL viewing size (1x), not just zoomed', 'Score 0-10 each', 'Both prototype folders and before crops.', 'Paint about 7.0, model about 8.2; model better on 9 of 10.'),
   R('Fidelity and craft judge', 'fidelity judge', 'Same place, count, side, metal; no drift.', 'Per piercing: same place, count, side, metal/colour, gauge and orientation', 'Score 0-10 each', 'Same plus diff masks.', 'Paint about 7.2, model about 7.65; paint better on 5, model on 4, 1 tie.')],
  'Merged recipe locked for a later full pass.'))

rounds.append(RD('E36', 'Consistency study judges (layers vs 3D anchors vs model locking)', '2026-12-08', 'consistency-layers-study-wf_e9bd725f-58e.js', 'e9bd725f-58e',
  'Three prototype routes to stop his look drifting between images.',
  [R('Evidence and quality judge', 'evidence judge', 'Try to refute each route\'s claims.', 'Try to REFUTE each route\'s claims ... Default to refuted if a claim has no evidence.', 'Score 0-10', 'The three prototype folders and evidence files.', 'Layers 7, 3D anchors 5.5, model locking 2; 7 claims refuted, 11 confirmed.'),
   R('Practicality judge', 'practicality judge', 'Cost, effort, fit, robustness.', 'Score each route on: cost ..., effort to adopt, fit with what already exists', 'Score 0-10', 'Same.', 'Hybrid 8.5, layers 7.5, 3D anchors 5.5, model locking 3; 6 refuted, 12 confirmed.')],
  'Recommended a hybrid: layers as the core plus a light anchor table.'))

rounds.append(RD('E37', 'Flat chest canon review', '2026-12-08', 'chest-flat-canon-wf_9f260577-0ca.js', '9f260577-0ca',
  'His four clothed views edited to a flat male chest with slight pec softness (back to the original face).',
  [R('Adversarial reviewer (two rounds)', 'defect reviewer', 'Fail a view if the chest still reads as a bust or anything else changed.', 'Fail a view if ANY of: the chest still reads as breasts or a bust from normal viewing distance',
     'pass true/false per view plus cross-view consistency', 'chest_flat/final/clothed_{front,hisleft,hisright,back}.png vs the originals in turnaround/final/.',
     'Round 1: front FAIL (one detached print mark), sides and back PASS. Round 2: all four PASS; side pec bow 9.4 px and 8.1 px.')],
  'Passed.'))

rounds.append(RD('E38', 'Hands design revision reviews', '2026-12-08', 'hands-design-revision-wf_eddcf2b2-981.js', 'eddcf2b2-981',
  'Not art: the hands design docs revised to the user\'s corrections.',
  [R('Adversarial reviewer (two rounds)', 'document reviewer', 'Fail if any removed rule survives or anything protective was weakened.', 'Grep the files yourself; do not trust the notes.', 'pass true/false',
     'PHASE1_DESIGN.md, PHASE2_OUTLINE.md (and rev0 copies).', 'Round 1: FAIL (20 fixes listed). Round 2: FAIL (19 fixes listed).')],
  'Open items passed to E39.', code_key='Not blind.'))

rounds.append(RD('E39', 'Hands design fix-round re-review', '2026-12-08', 'hands-design-fix-round-wf_5f09e1f8-f82.js', '5f09e1f8-f82',
  'Not art: the hands docs after the lead decisions were applied.',
  [R('Independent re-reviewer', 'document reviewer', 'Every protective mechanism in exactly one class; docs agree.', 'Return pass and a precise problem list (file, line, fix).', 'pass true/false', 'The three hands docs, DECISIONS.md, his identity file.', 'FAIL: 17 problems.')],
  'All 17 fixed by a final fixer (self-reported grep proof); no further review recorded.', code_key='Not blind.'))

rounds.append(RD('E40', 'Closed-fly canon review', '2026-12-08', 'close-fly-canon-and-swell-rig-wf_7c3173bd-2ee.js', '7c3173bd-2ee',
  'The jeans fly closed on his soft-chest canon views so the canon is fully non-explicit, after a blind review found his art could read as under 18 to some viewers.',
  [R('Independent reviewer', 'non-explicit / quality reviewer', 'No skin or open V at the fly in any view; nothing else changed.', 'at 1x, at half scale and at 2x on the crotch/waistband area, no skin, pubic hair, open V or folded-back flaps show.',
     'Pass only if all five checks hold.', 'fly_closed/ views, rig staging, sheet and JPEGs, diffed against chest_swell/final/.', 'PASS on the first review; 4 minor non-blocking notes.')],
  'Closed-fly set became what ships.'))

rounds.append(RD('E41', 'Half-open fly stand-in review', '2026-12-08', 'half-open-fly-standin-wf_464954a7-bf4.js', '464954a7-bf4',
  'A planned non-explicit half-open fly on the closed-fly views.',
  [R('Independent reviewer (three rounds)', 'non-explicit gate', 'Hard gate: nothing at or below the hairline; at least 45 px margin.', 'NON-EXPLICIT (hard gate): ... Any doubt means fail.', 'Hard gate plus five other checks',
     'The fly_half/ folder.', 'All three rounds FAIL because nothing was built: the builder deliberately held off, leaving only NOTES.md.')],
  'Not built; the closed fly stayed canon.'))

data = {
  'notes': ("Every 'reviewer' here is an AI sub-agent (a Claude instance given a role prompt and only the listed files), not a person. "
            "Rounds E01-E28 are about the EARLIER design of Taylor (drawn then as a woman in her early twenties from the user's comic); E29-E41 are Taylor as a 22-year-old femboy man. "
            "Most early rounds were not blind: reviewers saw real file names and knew which was the original. Only E32 used hidden codes. "
            "Generator names in candidate file names are left out. Text only for these rounds: no images shown. "
            "Left out as not reviewers: taylor-soles (a survey) and the voice, phone, mind and document scripts. "
            "Excluded (covered elsewhere): adult-cues-study, chest-swell-and-adult-cues, adult-femme-options, fire-attitude-study, fire-round-2. "
            "Dates are run start dates from file times."),
  'rounds': rounds,
}
json.dump(data, open(OUT, 'w'), indent=1, ensure_ascii=False)
print(len(rounds), 'rounds written to', OUT)
