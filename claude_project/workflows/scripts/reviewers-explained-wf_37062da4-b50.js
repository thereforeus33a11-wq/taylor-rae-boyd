export const meta = {
  name: 'reviewers-explained',
  description: 'Gather every reviewer used on Taylor (role, goal, pass bar, images seen, verdicts), build shareable image strips, and fact-check it all',
  phases: [
    { title: 'Gather', detail: 'three readers: turnaround age/femme/likeness reviews, earlier art reviews, voice and app reviews' },
    { title: 'Images', detail: 'web-size strips of exactly what the reviewers saw, shareable files only' },
    { title: 'Check', detail: 'cross-check every number and quote against the journals' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const WS = '/root/.claude/projects/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/workflows/scripts'
const JB = '/root/.claude/projects/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/subagents/workflows'
const OUT = `${S}/reviewers_page`

const WHY = `WHY: The user (who created Taylor Rae Boyd, an original 22-year-old femboy man, 5'2", cel-shaded anime style) asked: "where are the reviewers their functions and goals along with the images they are lookin at? I realized alot of the stuff youve talked about, I cannot see." We are building a plain-English page that shows each reviewer, what it is told to do, what it must decide, the pass bar, the exact images it saw, and what it said. Be honest: the "reviewers" are AI sub-agents (Claude instances given a role prompt and only the files in one folder), not people. "Blind" means each one sees coded images with no labels and is not told which is the original or what changed.`

const RULES = `RULES:
- Read-only on everything except ${OUT}/ (create it). Never overwrite or delete anything else.
- NEVER open or use any file whose name contains cb07da2d. Never open anything under /root/.claude/uploads/. Never open refs_excluded or refs_drive.
- Do not VIEW (open as an image) any full-body image from ${S}/adult_cues/ or ${S}/adult_femme/ (options/*, blind/*, view/*, merged/*): those carry the drawn open fly and are quarantined. You may read their JSON/MD/TXT files and list filenames. Do not view any nude or bare image anywhere.
- Never print or read API keys (venice_key*, rp_key, anything under /tmp/claude-0/secret).
- Quote reviewer instructions accurately; copy key sentences verbatim from the script source. Numbers must come from journals or result files, not memory. If something is not recorded, say "not recorded".
- No model identifiers (model names or IDs) in anything you write.`

const ROUND = {
  type: 'object',
  properties: {
    rounds: { type: 'array', items: { type: 'object', properties: {
      id: { type: 'string' }, title: { type: 'string' }, date: { type: 'string' },
      what_was_tested: { type: 'string' },
      script_path: { type: 'string' }, journal_path: { type: 'string' }, result_files: { type: 'array', items: { type: 'string' } },
      code_key: { type: 'string', description: 'blind code -> what it really was, e.g. K5=control' },
      reviewers: { type: 'array', items: { type: 'object', properties: {
        name: { type: 'string' }, kind: { type: 'string', description: 'age judge, likeness judge, femme screen, youth meter, code tester, etc.' },
        goal: { type: 'string', description: 'what it must decide, plain English' },
        instructions_verbatim: { type: 'string', description: 'the key lines of its prompt, verbatim' },
        pass_bar: { type: 'string' },
        inputs: { type: 'string', description: 'exact folder/files it was given, and what each file really was' },
        results: { type: 'string', description: 'what it returned per item: ages, verdicts, scores, short quotes of its reasons' },
      }, required: ['name', 'kind', 'goal', 'instructions_verbatim', 'pass_bar', 'inputs', 'results'] } },
      outcome: { type: 'string' },
      shareable_images: { type: 'array', items: { type: 'string' }, description: 'absolute paths of images a reviewer saw (or exact equivalents) that are safe to show: clothed, fly closed, not quarantined' },
      held_back_images: { type: 'string', description: 'which images the reviewers saw that cannot be shown and why' },
    }, required: ['id', 'title', 'what_was_tested', 'reviewers', 'outcome'] } },
    notes: { type: 'string' },
  },
  required: ['rounds'],
}

phase('Gather')
const gathers = await parallel([
  () => agent(`${WHY}

TASK: Document the turnaround AGE / FEMME / LIKENESS review rounds in full detail. Sources (script, then journal of each agent's actual return value):
1. adult-cues study: ${WS}/adult-cues-study-wf_9372d7b5-d67.js, ${JB}/wf_9372d7b5-d67/journal.jsonl
2. chest swell + adult cues: ${WS}/chest-swell-and-adult-cues-wf_e3db83c0-c28.js, ${JB}/wf_e3db83c0-c28/journal.jsonl
3. adult femme options E/F/G: ${WS}/adult-femme-options-wf_e1492121-92a.js, ${JB}/wf_e1492121-92a/journal.jsonl
4. fire / attitude H1-H3: ${WS}/fire-attitude-study-wf_1651a01c-a02.js, ${JB}/wf_1651a01c-a02/journal.jsonl
5. fire round 2: ${WS}/fire-round-2-wf_f18d1e78-d41.js, ${JB}/wf_f18d1e78-d41/journal.jsonl (stopped by us before review; say what got done)
Also read: ${S}/adult_cues/{PLAN,BASELINE,FOR_THE_USER}.md, ${S}/adult_cues/work/_blind_info.json, ${S}/adult_cues/merged/MERGE.md, ${S}/adult_femme/{PLAN,SCREEN,FOR_THE_USER}.md, ${S}/fire/{PLAN,RESULT,FOR_THE_USER}.md, and any key/codes JSON in their blind/ folders (list the folders; read text files only).
Also check ${S}/judge_age/ and ${S}/judge/ and ${S}/judge_likeness/ for an earlier age review: identify which script/round made them (grep ${WS}/*.js for those folder names) and document it as its own round too, with the same detail. Do not view its images unless they are clearly clothed with the fly closed; describe by filename otherwise.

For each round and each reviewer agent (every blind age judge, likeness judge, femme screen, report/unblinder, measuring step that gates), fill the schema. For the age judges give each judge's per-image youngest/oldest guess, verdict, femme/cute/masculine/confident scores and their stated "drivers" (what made it read young), unblinded to the real option names. Give the exact pass bars (adult: all three say unmistakably_adult and every youngest guess >= 20; femme: femme >= 7, cute >= 6, masculine <= 4, still_femboy for all; likeness >= 7), as written in each script.
shareable_images: list blind-pack files from the fire round (${S}/fire/blind/aj1/*.png and lj/*) only after you confirm from the code key and the build notes that they are the closed-fly control and H1-H3 (fly closed). Also list ${S}/fire/drive/attitude_lineup.jpg, ${S}/adult_cues/drive/faces_closeup.jpg, ${S}/adult_femme/drive/faces_EFG.jpg, ${S}/fly_closed/final/clothed_front.png where they match what a reviewer saw.
Write the full result as JSON to ${OUT}/data/turnaround_reviews.json and return it.
${RULES}`, { label: 'gather-turnaround', phase: 'Gather', schema: ROUND, effort: 'high' }),

  () => agent(`${WHY}

TASK: Document the EARLIER art reviewers (before the adult-cues work) more briefly. Find every script in ${WS}/ whose name or body has judge, verify, audit, recheck, likeness, quality, critic or review, excluding these five (another reader has them): adult-cues-study, chest-swell-and-adult-cues, adult-femme-options, fire-attitude-study, fire-round-2. Include the hands design reviews, chest-flat-canon, close-fly-canon-and-swell-rig, half-open-fly-standin, consistency-layers-study, the views judges, likeness audit, front judges, face quality, v6/v7/v8 verify, n21 views judge, freckles, smudge hunt. For each, read the script's reviewer agent prompts and the journal (${JB}/wf_<id>/journal.jsonl, id from the filename) for what they returned.
One round per script. Keep each reviewer's instructions_verbatim to the 1-3 most important lines and results to a short summary with the key numbers. shareable_images: leave empty for these (we only show text for early rounds), and in held_back_images just say "early-round images not shown on this page".
Order rounds by date. Write ${OUT}/data/earlier_art_reviews.json and return it.
${RULES}`, { label: 'gather-earlier-art', phase: 'Gather', schema: ROUND, effort: 'high' }),

  () => agent(`${WHY}

TASK: Document the VOICE reviewers and the PHONE APP / SAFETY reviewers.
VOICE: scripts in ${WS}/ named voice*, taylor-voice-*, voice12b-rerun.js, plus ${S}/voice12/ (LISTEN.md, PROVENANCE.json, verify_gates/VERIFY2.json) and the voice8-voice11 folders' result/notes files. Explain in plain English: the "youth meter" (what it actually is, what tool or model scores it, what "child reading > 0.30" means, how files are cut into full/half/line pieces), any accent/character/likeness-to-source/distinctness checks, the pass bars, and what each round returned (numbers). Note the gruff file that tripped at 0.335 and was swapped.
APP/SAFETY: scripts alive2-abc-build-one-update-wf_28f47a95-d1b.js, safety-switch-and-doc-patch-wf_4a6fe371-3e9.js, phone-final-him-wf_f01d15b0-5bb.js, phone-free-will-wf_72b2ec74-bec.js, taylor-live-self-*.js, him-relationships-look-state-human-goal-wf_fcd52bdf-37c.js, and ${S}/safety/ and ${S}/phone_swap/ report files. Document the testers/reviewers there: what tests run (tests/run.sh suites), live checks, code review agents, safety checks, their pass bars and results. alive2 may still be running; report what its journal holds so far and mark it "in progress".
For these, shareable_images is empty. Write ${OUT}/data/voice_app_reviews.json and return it.
${RULES}`, { label: 'gather-voice-app', phase: 'Gather', schema: ROUND, effort: 'high' }),
])

const [turn, early, voice] = gathers
log(`gathered: turnaround ${turn ? turn.rounds.length : 0} rounds, earlier art ${early ? early.rounds.length : 0}, voice/app ${voice ? voice.rounds.length : 0}`)

phase('Images')
const IMG = {
  type: 'object',
  properties: {
    images: { type: 'array', items: { type: 'object', properties: {
      file: { type: 'string' }, round_id: { type: 'string' }, caption: { type: 'string' }, seen_by: { type: 'string' }, source: { type: 'string' }, width: { type: 'number' }, height: { type: 'number' }, bytes: { type: 'number' },
    }, required: ['file', 'round_id', 'caption', 'seen_by', 'source'] } },
    excluded: { type: 'string' },
  },
  required: ['images', 'excluded'],
}
const shareable = (turn ? turn.rounds : []).map(r => ({ id: r.id, title: r.title, code_key: r.code_key || '', shareable: r.shareable_images || [] }))
const imgs = await agent(`${WHY}

TASK: Make web-size JPG images for the page into ${OUT}/img/ (create it), showing exactly what the reviewers looked at.
Per-round shareable candidates from the reader (verify each yourself before use):
${JSON.stringify(shareable, null, 1)}

ALLOWLIST: use only these sources: ${S}/fire/blind/** (after confirming every file there is clothed with the fly closed: the control and H1-H3), ${S}/fire/drive/attitude_lineup.jpg, ${S}/adult_cues/drive/faces_closeup.jpg, ${S}/adult_femme/drive/faces_EFG.jpg, ${S}/fly_closed/final/*.png, ${S}/fly_closed/drive/*.jpg, ${S}/chest_swell/drive/chest_before_after.jpg. Open each image and confirm it is clothed, with the jeans fly closed and no skin below the waistband, before using it. Anything that fails: leave it out and say so.
Make:
1. reviewer_view_fire.jpg: the four full-body images exactly as the blind age judges saw them (grey matte, same scale), side by side, each with its blind code printed small underneath and, on a second line, what it really was (Control, H1, H2, H3). Max 1600 px wide.
2. likeness_reference.jpg: the reference image the likeness judge compared against, max 900 px tall.
3. Copies, resized to max 1400 px wide and quality 85, of attitude_lineup, faces_closeup, faces_EFG, chest_before_after, and the control turnaround sheet (fly_closed/drive/SHEET_clothed.jpg).
4. control_front.jpg and og_note: do NOT include the OG canon images (they carry the drawn open fly); the page will link to the OG by its file path only.
Keep every file under 600 KB. Strip metadata. Write ${OUT}/img/MANIFEST.json and return it.
${RULES}`, { label: 'images', phase: 'Images', schema: IMG, effort: 'medium' })

phase('Check')
const CHK = {
  type: 'object',
  properties: {
    errors: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, round_id: { type: 'string' }, claim: { type: 'string' }, truth: { type: 'string' }, source: { type: 'string' } }, required: ['file', 'claim', 'truth', 'source'] } },
    missing: { type: 'array', items: { type: 'string' } },
    image_problems: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['errors', 'missing', 'image_problems', 'verdict'],
}
const check = await agent(`${WHY}

TASK: Fact-check, adversarially. Three readers wrote ${OUT}/data/turnaround_reviews.json, ${OUT}/data/earlier_art_reviews.json and ${OUT}/data/voice_app_reviews.json, and an image maker wrote ${OUT}/img/ with MANIFEST.json.
1. For the turnaround file, check EVERY number (ages, verdicts, scores, likeness) and every pass bar against the journals (${JB}/wf_<id>/journal.jsonl) and scripts (${WS}/). Check the code keys (which blind code was which option). Check the verbatim quotes really appear in the scripts.
2. Spot-check at least 3 rounds in each of the other two files the same way.
3. Missing: any reviewer agent in those scripts that is not documented? Any review round in ${WS}/ not covered by any of the three files? List them.
4. Open every image in ${OUT}/img/: each must be clothed, jeans fly closed, no skin below the waistband, no nudity, and the captions must match the code key. Report problems.
Fix nothing; report. Write ${OUT}/data/CHECK.json and return it.
${RULES}`, { label: 'fact-check', phase: 'Check', schema: CHK, effort: 'high' })

return { turn, early, voice, imgs, check }
