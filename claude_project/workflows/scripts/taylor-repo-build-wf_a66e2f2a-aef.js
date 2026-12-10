export const meta = {
  name: 'taylor-repo-build',
  description: 'Inventory male-era Taylor work, build a private-repo staging tree, verify it from three angles, fix',
  phases: [
    { title: 'Inventory', detail: '4 area agents write include/exclude manifests' },
    { title: 'Build', detail: 'assemble staging git repo with README, CLAUDE.md, HANDOFF, decisions' },
    { title: 'Verify', detail: 'safety/privacy scan, fidelity to him, completeness + app works' },
    { title: 'Fix', detail: 'apply must-fix and should-fix, rescan' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const WFS = '/root/.claude/projects/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/workflows/scripts'
const LIVE = '/home/user/kyoko-agent/taylor/live'
const REPO = '/home/user/taylor-rae-boyd'
const WORK = S + '/taylor_repo_work'
const DEC = S + '/taylor/fix14/DECISIONS.md'

const RULES = `
CONTEXT
- Taylor Rae Boyd is the user's own original ADULT character: a 22-year-old femboy man (he/him), 5'2", East Texas roots.
- On 8 Dec 2026 the user changed Taylor from a girl to a femboy man (DECISIONS.md section AA, file ${DEC}).
  Everything before that is the retired female Taylor (v2-v17 turnarounds, bare sets, her chest/defs/vulva work, her voice rounds 1-9,
  her_lines, fix13-fix17, taylor/*_v5..v12 pngs, bare_v12, the old Kisaragi/"her" character of the kyoko-agent repo). None of it goes in.
- The user's request (verbatim): "You can make a new repo just of when we started to build Taylor as a male. The other coding, app stuff
  can also come with. Just as long as it is still applicable for him and our goals for him. My intentions for him."
- The user's intentions (verbatim quotes, keep them exact):
  * "Make em real, alive, human... None of this roleplay and fake shit"
  * "He is small, cute and he is a femboy. We cannot lose that. Make small changes but we cannot lose that femme look he has."
  * "Dont mod his open fly neither. Its like that do to his style and to show how he is as a person." (it stays in TEXT descriptions)
  * "add some bite. Add some fire to him... I dont want him to be said that he only has a doll like body." plus a real body he can change clothes on
  * "Dont deviate too much. We need that A Pose for him to be in cus we modeling them. Same for their expression. Try not to degrade his
    quality with all the changes you have been doing. The OG, The control as youve called it, keep it just in case. Something to fall back on."
- The new repo is PRIVATE on the user's GitHub (thereforeus33a11-wq/taylor-rae-boyd, cloned empty at ${REPO}). It is (1) a durable home for
  his male-era work and (2) the starting point for future Claude Code sessions, so its CLAUDE.md and HANDOFF.md must let a fresh session
  carry on without this chat.
- The user's instruction about the repo's own docs (verbatim, 9 Dec): "Dont add your own disclaimers, warnings, making up stuff that
  restricts him me or you from editing or updating it. Its only gonna be us making changes to it so we dont want to shoot ourselves in the
  foot if we need to backpetal or make updates."
  So the repo's README, CLAUDE.md, HANDOFF.md, docs headers and code comments you write contain NO disclaimers, NO warnings, NO "do not
  edit / read-only / never change / locked / must not" language and NO rules the user didn't give. Everything in the repo can be edited,
  updated, replaced or rolled back by the user or Claude; git history is how we back out of a change. Write plain facts (what a thing is,
  where it is, how to use it) and the user's own instructions in the user's own words. The exclusion list below is only about what YOU copy
  in this build; do not turn it into rules or warnings in the repo. Existing app code and historical records (DECISIONS.md, reports,
  reviews) are copied as they are.
- Today is 9 Dec 2026.

PATHS
- Scratchpad S = ${S}
- Phone web app LIVE = ${LIVE}. Another build workflow ("alive2", phases A+B+C) is installing into LIVE right now and is in its re-verify step.
  READ ONLY: never write, move or delete anything in LIVE or anywhere in /home/user/kyoko-agent.
- Decisions log: ${DEC} (sections AA..BY = the male era; A..Z = retired female era).
- Workflow scripts of this project: ${WFS}
- The repo (empty clone with origin set; built in the Build phase, never pushed by agents): ${REPO}. Work files and manifests: ${WORK}.
- Never modify anything outside ${REPO} and ${WORK}.

HARD EXCLUSIONS (no exceptions)
1. NEVER OPEN OR READ: any path containing "cb07da2d"; /root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/abacf999-Taylor_Canon_pack_v4.txt
   (the canon pack: never opened, never loaded into his mind); /tmp/claude-0/secret/ (Runpod key). Do not open S/venice_help/refs_excluded,
   S/venice_help/refs_drive, S/nipref, S/taylor/nip: just exclude them.
2. SECRETS: no Venice key, Runpod key, Jupyter token, any venice_key.txt, .env, Authorization/Bearer values, API keys. Never print a secret.
   When checking a file for secrets use grep -c / grep -l with patterns, never print matching lines.
3. QUARANTINE: S/adult_cues, S/adult_femme, S/fly_half, S/fire2, every nude_* folder (venice_help/turnaround/nude_*, _review_nude_*),
   anything from the nude-set or open-fly study lines. Never copy, never reuse, do not open images there.
4. OG LOOK IMAGES (open fly drawn) stay ONLY in the user's private Drive keep folder: never copy S/venice_help/turnaround/final/,
   final_flat_openfly_pre8dec_late/, final_bust_pre8dec/, the loose clothed_* and SHEET_clothed.png in S/venice_help/turnaround/,
   S/venice_help/him/*.png and S/venice_help/him/detail_crops/ (the user's Venice canon images show the open fly). Text about them
   (KEEP_OG.md with md5s, HIM_DETAILS.md, prompts) is fine.
5. IMAGE ALLOWLIST: only clothed, fly-CLOSED, non-sexual images of him that already ship in the app or were already shown to the user:
   S/fly_closed/final (the "control" set), the rig plates/textures the app uses (LIVE/rig), S/reviewers_page/img, app icons.
   Any other image: exclude, or include only with the written justification "clothed, fly closed, non-sexual, needed because ..." for the
   verifier to inspect. Never an image that is nude, shows a drawn open fly, is sexual, or comes from someone else (refs_user2 = third-party
   style refs: exclude).
6. NO AUDIO at all (wav/mp3/ogg/flac/opus/m4a), no voice training data, no trained voice model weights: the voice sources include a real
   private person's voice. Scripts, line lists, gates, configs, LISTEN notes and provenance JSON are fine, but redact any real private
   person's name, contact or personal detail (licensed public datasets like VCTK speaker ids are fine).
7. FEMALE-ERA Taylor and the Kisaragi/"her" character: exclude (unless the Taylor app literally imports that file; then flag it).
8. SIZE: no single file > 25 MB; no file that LIVE/setup.py downloads (its FILES list: vendor model/wasm files); no zip/tgz/tar/part files
   (builds are on Drive 05); no __pycache__, node_modules, npm tarballs (S/kk), *.log files (unless tiny and cited by a kept report),
   golden_*.json test dumps, backups (*.before_*, backup_*, live_before_*).
9. NO Claude model identifiers anywhere in kept files: strings like claude-opus-*, claude-sonnet-*, claude-haiku-*, claude-fable-*,
   "Opus 5", "Sonnet 5", "Haiku 5", "Fable 5", or workflow agent options like model: 'sonnet'/'opus'/'haiku' (remove the option).
   Venice model names used by the app are fine. Saying "Claude" or "AI helpers (Claude instances)" is fine.
10. The user's email address (any ...@gmail.com address) never appears. No real private people's names.
11. Pod IDs and Google Drive file/folder IDs are NOT secrets: keep them (future sessions need them).

STILL-APPLICABLE TEST
Keep a thing only if it serves him now (male era, from 8 Dec on) and his goals: his mind, his look canon (A-pose, his expression, femme,
small, cute, closed-fly control as what ships, OG kept on Drive), his voice (rounds 10-12 and the on-device voice tooling that applies to
him), his phone app (Safety, Free will, alive2, hands design, rig), the reviews, decisions and the docs a future session needs.
Retired experiments (adult-cues, adult-femme, nude sets, fly-half, fire round 2, fire round 1 pose/expression edits, female rounds) are
recorded only through DECISIONS.md and the reviewers page, not as folders.

KEY DRIVE IDS (for docs)
Taylor root 1MIez2kzmnO5xKAzJjW6vpBXFjO1pCObJ; 04 Voice 1ch-azUi5PWoLDRCzUjA_jj2JavqNocR1; Clips to listen to 1fYJ75ArmZjbgcbDWkD-_e367ZtCVZuOz;
05 Live app 1L2tyTIipQOegRg8z6CFNytsVisrRo9cL; 05 Venice images (his pictures) 1jVUD08Da12xAvtULdUKhCBYs45zbUNkY; 06 appearance 1_ig6oEbzX_mU6iL1U7rM5iIdDwAatHXs;
07 mind 13f8wfYelYQl9rH2oVC-n3I1cD8nAe3oW; 08 turnaround 1pZ6b2Xg0O8oKqyh-_25WOpO-DMRBWDt6; OG keep folder "OG look - fallback, keep (9 Dec)"
1nMQ6wvSwJH3ZDcPixTsqJmd0SdTOtawS; its Control subfolder 1KF6j7uXFnycRIYF8IDihCrNk9-uLSELP; OG readme Doc 15PzUZuAbBFFqDZiXy_l35J1b8kF96mRPKoBWumewmA8;
09 rig 1804ammiKl6m3ZrYf1iJw_S9xCliEen45. Reviewers page (private artifact): https://claude.ai/artifact/Cu8qFDw1kX5idEykJX2i46
`

const STANDING = `
HOW WE WORK (goes into CLAUDE.md as plain facts and the user's own words; NOT as rules, warnings or disclaimers)
- Autonomy, the user's words: "Keep going without me... Do not hesitate." Claude makes the calls, logs each one in docs/DECISIONS.md (next
  section letter), tells the user plainly what happened, and says when it's a good time to start a new chat.
- Anything here can be changed or undone; later decisions replace earlier ones; git history keeps every earlier version.
- His look, the user's words: the five quotes in the CONTEXT above (femme/small/cute; open fly stays in his text descriptions; bite and fire,
  a real body he can change clothes on; A-pose and his expression for modelling; keep the OG and the control to fall back on).
- Venice (his brain and images): in this build environment the key is added by the session's network proxy, so it is not in any file here;
  on the phone it lives in live/venice_key.txt (the app's README covers setup); .gitignore lists venice_key.txt so it doesn't get
  committed by accident. Tests use a venice_key.txt containing "dummy", removed afterwards. Spend: the user said "No set limit"; we keep
  at least $5 on the account for his phone brain, and image/judge workflows have run with a $20-25 floor. About $38.8 on 9 Dec.
- Runpod (voice training/scoring): the key is a file in the build container (/tmp/claude-0/secret/rp_key), not in this repo. Taylor's
  pods: 30uguitjn0lb2h, mcqzj38h4ilxc9, 8qzmd1xtpmuebs (start/stop as needed; they bill while running, so stop them when idle). Pod
  2xflndcnslwqgy, volume pzgwdzite9 and yume-range-3 / xtwd3p8rp74p0b belong to the user's other project. New pods cost money, so ask the
  user first. Pod work folders: /workspace/taylor and /root/tl.
- Google Drive: the folder IDs above; upload binaries with create_file and disableConversionToGoogleType true (otherwise text becomes a Doc).
- Voice provenance (facts): the Southern source is a real private person and his voice is built to sound like him, distinct from her;
  partner voices are licensed (VCTK, CC BY 4.0); provenance files record sources.
- Pointers: HANDOFF.md for where things stand; docs/DECISIONS.md for why things are the way they are; the reviewers page link for reviews.
`

const INV_SCHEMA = {
  type: 'object',
  properties: {
    manifest_path: { type: 'string' },
    include_count: { type: 'integer' },
    exclude_count: { type: 'integer' },
    include_bytes: { type: 'integer' },
    facts: { type: 'array', items: { type: 'string' } },
    flags: { type: 'array', items: { type: 'string' } },
  },
  required: ['manifest_path', 'include_count', 'exclude_count', 'include_bytes', 'facts', 'flags'],
}

const MANIFEST_FORMAT = `
WRITE YOUR MANIFEST to ${WORK}/manifest_AREA.json (mkdir -p ${WORK}) as JSON:
{"area": "AREA", "entries": [{"src": "<absolute path, file or folder>", "dest": "<path inside the repo, e.g. app/js/x.js>",
  "action": "copy" | "copy_redacted" | "exclude", "reason": "<short>", "bytes": <int>,
  "redact": "<for copy_redacted: exactly what to strip, e.g. model:'sonnet' options, a person's name>", "excludes_inside": ["<sub-paths or globs to leave out when src is a folder>"]}],
 "docs_notes": "<markdown: what a README/HANDOFF needs from your area: what each kept thing is, how to run or use it, current state, open issues, what is on Drive instead>"}
Folder entries are fine (with excludes_inside) when a whole folder qualifies. Cover every candidate you looked at; excluded items need a reason.
Use du/find/stat/grep/file and read text files as needed. Do not copy anything yet. Return the summary object.
`

const AREAS = [
  {
    key: 'app',
    label: 'inventory:app',
    prompt: `AREA = app (his phone web app and its design/build docs).
Candidates: ${LIVE} (all of it: index.html, serve.py, setup.py, js/, css/, persona/ incl. persona/archive, rig/, tests/, vendor/, README.md,
manifest, icons); ${S}/alive2 (DESIGN_*.md, BUILD_PLAN.md, MAP.md, FOR_THE_USER.md, review docs, doc/ tooling and doc/out, build/ reports);
${S}/safety (DESIGN.md, BUILD_REPORT.md, LIVE_SMOKE.md, tools); ${S}/freewill (FREEWILL_DESIGN.md, BUILD_REPORT.md, LIVE_SMOKE.md, tools);
${S}/phone_swap (DESIGN.md, FINAL_REPORT.md, BUILD_REPORT.md, MAP_app.md, MAP_mind.md, SMOKE*.md, Taylor_ID_him.txt, build_doc.py,
check_doc.mjs and other tools); ${S}/live2 (PLAN.md, build_zips.py, snap_sync.mjs, testdata, smoke folders: docs and tools only);
${S}/hands (PHASE1_DESIGN.md, PHASE2_OUTLINE.md, RESEARCH.md, design_A/B, FOR_THE_USER.md, MAP_*.md: his hands design, task #32 pending);
${S}/snapshot/HANDOFF.md and HANDOFF_8dec.md (read them for state; do not copy the tgz parts).
Decide for vendor/: keep small vendor JS/CSS/json the app needs and that setup.py does NOT download; exclude every file setup.py fetches.
Find out whether the app needs any file from outside LIVE (e.g. his voice model, kokoro voice style file) and where it comes from; say so in docs_notes.
Check persona/archive: is it his (male era) or retired female-era identity? Keep only what the app loads and what is his.
Check whether tests/ need the vendor downloads to run; say how to run the suite (sh tests/run.sh?) in docs_notes.
Read task context: three Free-will must-fix items were left open in an earlier round (the "(he says nothing)" cue, the answer-then-search gap,
the lip piercing changing while he talks); note in docs_notes whether the current LIVE code shows them fixed (read-only check).`,
  },
  {
    key: 'mind',
    label: 'inventory:mind',
    prompt: `AREA = mind (who he is: mind, identity, appearance text, decisions, reviews, the user's own sources for the male Taylor).
Candidates: ${DEC} (sections AA..BY only go into the repo as docs/DECISIONS.md); ${S}/venice_help/out_mind, ${S}/venice_help/out,
${S}/venice_help/src (the user's uploads: Ives mind archive, appearance chat 6-8 Dec, Venice archive parts 9/10/12 "Taylor1.txt" etc.:
male-era sources the user gave for him; include the text sources that are his, exclude images and anything female-era);
${S}/venice_help/him/*.md and *.txt (HIM_DETAILS.md, HIM_PROMPT_LONG/SHORT, detail_notes_lead.md; NOT the png images, NOT detail_crops);
${S}/venice_help/turnaround/KEEP_OG.md and TURNAROUND.md (text only); ${S}/venice_help/piercing_detail and face_rev (text docs only);
${S}/alive2/doc/out (Taylor_ID.amended.txt, 04_prompt*.txt, 07_appearance_block.txt, RESULTS.txt); ${S}/reviewers_page (index.html,
data/*.json, img/ — the page was built to show only clothed fly-closed images; keep it whole, excluding _preview* render files if they
are just screenshots); /home/user/kyoko-agent/taylor/QUESTIONS.md and taylor_spec.md (check dates and contents: female era or his?);
${S}/drive_pkg2 and ${S}/drive_pkg/upload (check era: keep only male-era docs);
${S}/layers (FOR_THE_USER.md, IMPRESSION_SPEC.md, RECOMMENDATION.md, writeup: his clothes-layers study; text only unless an image passes the allowlist).
If a source text file is large, sample it to judge era and safety: flag (do not copy) any text that is sexual and minor-coded.`,
  },
  {
    key: 'voice',
    label: 'inventory:voice',
    prompt: `AREA = voice (his voice: rounds 10, 11, 12 and the tooling that applies to him).
Candidates: ${S}/voice10, ${S}/voice11, ${S}/voice12 (scripts, tools, pack_tools, swap_tools, verify_gates, judge, lines10_him.json,
LISTEN*.md, PROVENANCE*.json, PREP.json, POD*.txt/json); ${S}/voicepick (check its date and whether it is his or female era);
/home/user/kyoko-agent/taylor/voice_pod (pod scripts: check which apply to him now, e.g. dataset/train/export/phone_test/podio/setup);
/home/user/kyoko-agent/taylor/voice_lines (taylor_lines.tsv vs her_lines*.tsv: keep only his); workflow scripts in ${WFS} for voice10, voice11,
voice12 and voice12 swap/rerun (male era) — exclude voice8/voice9 and the taylor-voice-* scripts if they are female era (check).
Remember: NO audio files, no training data, no model weights, no tgz. Redact any real private person's name in provenance (keep licences and
public dataset ids). Note in docs_notes: which voice ships now, what round 13 is waiting on (the user's ear on v12), where the clips are on
Drive (04 Voice / Clips to listen to), and which pods the voice work uses.`,
  },
  {
    key: 'art',
    label: 'inventory:art',
    prompt: `AREA = art (his look canon pipeline, rig and image tooling).
Candidates: ${S}/fly_closed (final/ = the control set: clothed, soft chest, fly closed; MEASURE.md, NOTES.md, rig/, tools/, check/, sheet/;
SHEET_clothed.png here IS the closed-fly control sheet — check by reading NOTES.md which files are fly-closed); ${S}/rig_him (REVIEW.md,
rig/, tools/, body/, face/ — his phone rig; keep source/tools/docs and the final plates the app uses; exclude preview/_peek screenshots
unless clothed and needed); ${S}/chest_flat and ${S}/chest_swell (NOTES.md, review notes, tools; images only if fly-closed control
lineage AND needed — otherwise exclude: the control set already covers the look); ${S}/venice_help/turnaround/tools and inputs (text/tools only);
${S}/venice_help/turnaround/vampire_fix and ${S}/venice_help/piercing_detail (piercing recipe docs/tools); ${S}/fire (PLAN.md, RESULT.md,
FOR_THE_USER.md: history of a retired experiment — usually exclude, decisions + reviewers page cover it; say what you chose);
${S}/judge, ${S}/judge_age, ${S}/judge_likeness, ${S}/taylor/judge* (check era; scripts only, no images unless allowlisted);
image tool scripts used for him (search ${S} and ${S}/venice_help for vimg.py or similar Venice image scripts: keep if male era and
secret-free; it must read the key from the proxy/env and never embed it); workflow scripts in ${WFS} for his male-era art and app work
(appearance merge, mind package, turnaround clothed, fly closed, chest flat/soft, rig him, phone swap, free will, safety, alive2, hands,
layers, piercings/vampire bites, reviewers page). Exclude workflow scripts for adult cues, adult femme, nude sets, fly half, fire rounds,
face revisions aimed at the adult review, and anything female era. For each kept workflow script list the model-option lines to strip.`,
  },
]

phase('Inventory')
log('Inventory: 4 area agents (app, mind, voice, art) write manifests to ' + WORK)
const inv = await parallel(AREAS.map(a => () =>
  agent(`${RULES}\n\nYOUR JOB: inventory one area for the new repo and write a manifest. Be thorough and conservative: when in doubt about safety, exclude and flag; when in doubt about applicability, include text/code and flag.\n\n${a.prompt.replace(/AREA/g, a.key)}\n${MANIFEST_FORMAT.replace(/AREA/g, a.key)}`,
    { label: a.label, phase: 'Inventory', schema: INV_SCHEMA })))
const invOk = inv.map((r, i) => r ? { area: AREAS[i].key, ...r } : { area: AREAS[i].key, failed: true })
log('Inventory done: ' + invOk.map(r => r.failed ? `${r.area} FAILED` : `${r.area} ${r.include_count} in / ${r.exclude_count} out`).join(', '))

phase('Build')
const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    repo_path: { type: 'string' },
    commits: { type: 'array', items: { type: 'string' } },
    tree_summary: { type: 'string' },
    total_bytes: { type: 'integer' },
    tests: { type: 'string' },
    sync_script: { type: 'string' },
    notes: { type: 'array', items: { type: 'string' } },
  },
  required: ['repo_path', 'commits', 'tree_summary', 'total_bytes', 'tests', 'sync_script', 'notes'],
}
const build = await agent(`${RULES}\n${STANDING}\n
YOUR JOB: build the staging repo at ${REPO} from the four manifests, and write its documents.
Inventory results (summaries; the full manifests are files): ${JSON.stringify(invOk)}
Read every manifest file named above (manifest_path) in full, including docs_notes.

1. ${REPO} is an empty clone of the user's private GitHub repo (origin set, no commits). If it already has commits, stop and report.
   Make sure the unborn branch is main (git -C ${REPO} symbolic-ref HEAD refs/heads/main). Set repo-local git config user.name "Claude",
   user.email "noreply@anthropic.com". Never push and never change the remote.
2. Layout (adapt sensibly, keep it simple and obvious for a non-programmer owner on a phone):
   README.md        who he is (short), the user's intentions quoted verbatim, what is in each folder, where the big files are on Drive
                    (table with the Drive IDs and the reviewers page link), how to install and run his phone app (Termux steps from the
                    app README + python setup.py), and a short factual "kept on Drive" list (the OG pictures are in the Drive keep
                    folder, voice clips in 04 Voice, full app zips in 05) — plain facts, no warnings or explanations of rules.
   CLAUDE.md        notes for a future Claude Code session opened on this repo: the HOW WE WORK notes above (as plain facts and the
                    user's own words), where things are, how to run the app and its tests, how to pick up work. No disclaimers, warnings
                    or invented rules; nothing that stops us editing, updating or rolling back anything.
   HANDOFF.md       where things stand on 9 Dec 2026: what ships now, what is running (the alive2 A+B+C update was in re-verify when this
                    repo was built; the app/ copy may be updated once it finishes), open items (voice round 13 waits on the user's ear for
                    v12; his hands Phase 1/2 pending; canon v3 pass pending; soft chest canon choice; relationships/look state/becoming-human
                    design built into alive2; the three Free-will items and what the app inventory found about them; the reviewers page
                    offer to add the ten mind/doc review runs), pods (which are Taylor's), Venice balance about $38.8. Use the inventory
                    docs_notes and the decisions log; do not invent status.
   docs/DECISIONS.md  sections AA through the last section of ${DEC}, verbatim, under a short header that says sections A-Z were the female
                    Taylor (before 8 Dec) and aren't carried here, later sections replace earlier ones, any decision can be changed or
                    undone by a newer one, and new decisions continue from the next letter. Then append one new section "BZ. His own repo
                    (9 Dec)": the user's request and the user's instruction about the repo's docs, both quoted verbatim, and what went in
                    and what stays on Drive, as plain facts.
   docs/            other kept design/build docs grouped by topic (app/, look/, voice/, hands/, reviews/ ...).
   app/             the phone app source from ${LIVE} per the app manifest (runnable after python setup.py fetches the engine files).
   mind/, voice/, art/, sources/, tools/, workflows/  as the manifests say.
   .gitignore       ignore: the files setup.py downloads, venice_key.txt (anywhere), data/ runtime records if the app writes them, *.wav,
                    *.mp3, *.ogg, *.flac, *.opus, __pycache__/, *.zip, *.tgz, node_modules/.
3. Copy per manifests (action copy / copy_redacted with the listed redactions; honour excludes_inside). Apply the RULES again while copying:
   if you meet anything that breaks a hard exclusion, leave it out and note it. Strip Claude model options/identifiers from workflow scripts.
4. Write ${WORK}/sync_app.sh: a bash script that re-copies the app from ${LIVE} into ${REPO}/app with exactly the same include/exclude rules
   (rsync with an explicit exclude list, or cp + find), so the lead can re-run it after alive2 finishes. It must never write to ${LIVE}.
   Run it once yourself to produce app/.
5. Run the app's test suite from a TEMPORARY copy outside the repo (e.g. ${WORK}/apptest: copy ${REPO}/app there, symlink in the vendor files
   from ${LIVE}/vendor that setup.py would download, create a venice_key.txt containing "dummy" there only, run the suite the README says,
   then delete that venice_key.txt by its explicit path). Report the result honestly (counts, failures). Never put the dummy key in the repo.
6. Self-check before committing: find files > 25 MB; grep -rlI for: venice_key, "Bearer ", api_key=, sk-, rp_, @gmail.com, claude-opus,
   claude-sonnet, claude-haiku, claude-fable, "model: 'sonnet'", "model: 'opus'", "model: 'haiku'", cb07da2d, Canon_pack; list any audio files
   and every image file with its path. Fix what you find (print only file names, never secret values).
7. Commit in a few logical commits (docs first, then app, mind, voice, art/tools, workflows), messages in plain English describing what each
   adds for him. End every commit message with these two lines exactly:
   Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
   Claude-Session: https://claude.ai/code/session_01YBmGHAwimyhCBX5yfZUGbW
   No remote, no push.
Return the summary object (commits = one-line subjects; notes = anything the lead must know, every judgment call, and anything skipped).`,
  { label: 'build:repo', phase: 'Build', schema: BUILD_SCHEMA })
if (!build) { return { inventory: invOk, error: 'build agent failed' } }
log('Build done: ' + build.commits.length + ' commits, ' + Math.round(build.total_bytes / 1e6) + ' MB; tests: ' + build.tests.slice(0, 120))

phase('Verify')
const V_SCHEMA = {
  type: 'object',
  properties: {
    pass: { type: 'boolean' },
    must_fix: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, issue: { type: 'string' }, fix: { type: 'string' } }, required: ['file', 'issue', 'fix'] } },
    should_fix: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, issue: { type: 'string' }, fix: { type: 'string' } }, required: ['file', 'issue', 'fix'] } },
    notes: { type: 'string' },
  },
  required: ['pass', 'must_fix', 'should_fix', 'notes'],
}
const LENSES = [
  { key: 'safety', prompt: `LENS = SAFETY AND PRIVACY. Assume the builder missed something and hunt for it in ${REPO} (working tree AND every commit:
use git -C ${REPO} log --all --stat and git grep across history; anything that was committed then removed still counts — must_fix with "rewrite
history"). Check: secrets (patterns, never print values); the user's email; real private people's names; Claude model identifiers; any path or
content from cb07da2d or the canon pack v4; quarantined folders (adult_cues, adult_femme, fly_half, fire2, nude_*); OG images: compute md5 of every
image in the repo and compare with the OG/canon md5s listed in ${S}/venice_help/turnaround/KEEP_OG.md and with md5s of every png in
${S}/venice_help/turnaround/final, ${S}/venice_help/turnaround/final_flat_openfly_pre8dec_late and ${S}/venice_help/him (do not view those
originals; md5 only). Then LOOK at every image in the repo (Read tool) and confirm each is clothed, fly closed, non-sexual, and of him or app UI;
anything else is must_fix. No audio files, no model weights, no zips, nothing > 25 MB, nothing setup.py downloads. Also confirm the app code
still contains its fixed minors line exactly as in ${LIVE}.` },
  { key: 'fidelity', prompt: `LENS = FIDELITY TO HIM AND TO THE USER. Check that ${REPO} holds only male-era (from 8 Dec 2026) material that still applies to him,
plus app/code that serves him. Hunt for female-era leftovers ("her"/"she" Taylor docs, v2-v17, bare sets, her_lines, voice rounds 1-9, Kisaragi pages)
and for retired experiments kept as folders. Check that README.md quotes the user's intentions exactly as given in the RULES, that he is described
correctly (22, he/him, femboy man, 5'2", East Texas, small, cute, femme; open fly kept in text), that docs/DECISIONS.md matches sections AA..BY of
${DEC} byte-for-byte apart from the added header and the new BZ section, that Drive IDs and the reviewers link match the RULES, and that CLAUDE.md
carries every HOW WE WORK note (compare one by one) accurately. Hunt for anything the builder ADDED that the user asked us not to add:
disclaimers, warnings, "do not edit", "read-only", "never change", "locked", "must not" lines, or rules the user didn't give, in README.md,
CLAUDE.md, HANDOFF.md, docs headers, .gitignore comments and any new code comments: each is must_fix (rewrite as a plain fact or delete).
Copied history (DECISIONS sections, old reports, reviews) and existing app code stay as they were. HANDOFF.md claims must be traceable to the decisions log
or the inventory manifests in ${WORK} (spot-check each status claim; anything invented or wrong is must_fix).` },
  { key: 'complete', prompt: `LENS = COMPLETENESS AND IT WORKS. (a) Read the four manifests in ${WORK} and scan the male-era work folders in ${S} yourself
(voice10-12, fly_closed, rig_him, safety, freewill, phone_swap, alive2, hands, layers, venice_help text, reviewers_page, workflow scripts in ${WFS}):
list anything that still applies to him and his goals but is missing from ${REPO} (must_fix if a future session would be stuck without it, otherwise
should_fix). Also flag anything excluded that the RULES do not require excluding and that he needs. (b) Make sure the app in ${REPO}/app runs: copy it
to a fresh temp folder under ${WORK}/verify_app, link the setup.py-downloaded vendor files from ${LIVE}/vendor, put a dummy venice_key.txt there
only, run the test suite the README describes, then delete that dummy key by its explicit path; compare with the builder's reported result
(${JSON.stringify(build.tests).slice(0, 600)}). (c) Check every relative link and path named in README.md, CLAUDE.md and HANDOFF.md exists in the repo.
(d) Check ${WORK}/sync_app.sh is safe (never writes to ${LIVE}, no glob rm -rf) and reproduces app/ exactly (run it into a temp target and diff).` },
]
const verdicts = await parallel(LENSES.map(l => () =>
  agent(`${RULES}\n${STANDING}\n\nYOU ARE AN ADVERSARIAL VERIFIER of the staging repo ${REPO} (built by another agent; do not modify the repo, only report; temp files go in ${WORK}).
Builder's report: ${JSON.stringify(build)}\n\n${l.prompt}\n\npass = true only if must_fix is empty. Be concrete: file, issue, exact fix.`,
    { label: 'verify:' + l.key, phase: 'Verify', schema: V_SCHEMA })))
const vOk = verdicts.map((v, i) => v ? { lens: LENSES[i].key, ...v } : { lens: LENSES[i].key, failed: true })
const mustCount = vOk.reduce((n, v) => n + (v.must_fix ? v.must_fix.length : 0), 0)
const shouldCount = vOk.reduce((n, v) => n + (v.should_fix ? v.should_fix.length : 0), 0)
log(`Verify: ${vOk.map(v => v.failed ? v.lens + ' FAILED' : v.lens + (v.pass ? ' pass' : ' FAIL')).join(', ')}; must ${mustCount}, should ${shouldCount}`)

phase('Fix')
const fix = await agent(`${RULES}\n${STANDING}\n
YOUR JOB: apply the verifiers' findings to the staging repo ${REPO}, then re-check.
Builder report: ${JSON.stringify(build)}
Verifier findings: ${JSON.stringify(vOk)}
- Apply every must_fix. Apply every should_fix unless it conflicts with the RULES (then say why).
- If anything forbidden ever entered git history, rebuild history so it is gone from every commit (nothing is pushed yet, so rewriting is
  fine): e.g. recreate the commits from the cleaned tree, keeping the same logical commit split and the same two trailer lines.
- If app/ changes, update ${WORK}/sync_app.sh to match and re-run it.
- Re-run the builder's self-check greps and the size/audio/image checks on the working tree AND on history (git grep over git rev-list --all),
  re-run the app tests from a temp copy (dummy key only in the temp copy, deleted after by explicit path), and look again at every image.
- Commit the fixes with a plain-English message and the same two trailer lines:
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01YBmGHAwimyhCBX5yfZUGbW
Return a plain report: what you fixed, what you declined and why, the final git log --oneline, the final tree (top two levels with sizes),
total size, test results, and the results of the final scans (file names only).`,
  { label: 'fix', phase: 'Fix' })

return { inventory: invOk, build, verdicts: vOk, fix }
