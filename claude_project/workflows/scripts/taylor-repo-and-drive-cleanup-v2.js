export const meta = {
  name: 'taylor-repo-and-drive-cleanup',
  description: 'Code-only private repo for Taylor + lean, cleaned Google Drive (docs/images current only, no disclaimers)',
  phases: [
    { title: 'Inventory', detail: 'repo code, local docs/images, the Drive tree' },
    { title: 'Build', detail: 'code-only repo; cleaned current docs + Drive plan' },
    { title: 'Verify', detail: 'repo check; adversarial Drive-plan check' },
    { title: 'Apply', detail: 'fix repo; run the Drive plan (upload, update, trash)' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const WFS = '/root/.claude/projects/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/workflows/scripts'
const WFJ = '/root/.claude/projects/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/subagents/workflows'
const LIVE = '/home/user/kyoko-agent/taylor/live'
const REPO = '/home/user/taylor-rae-boyd'
const WORK = S + '/taylor_repo_work'
const DCL = S + '/drive_clean'
const DEC = S + '/taylor/fix14/DECISIONS.md'
const ROOT = '1MIez2kzmnO5xKAzJjW6vpBXFjO1pCObJ'

const RULES = `
WHO AND WHAT
- Taylor Rae Boyd is the user's own original ADULT character: a 22-year-old femboy man (he/him), 5'2", East Texas roots. On 8 Dec 2026 the
  user changed Taylor from a girl to a femboy man (decisions log ${DEC}, section AA). Everything before that is the old female Taylor.
- Today is 9 Dec 2026.

THE USER'S INSTRUCTIONS FOR THIS JOB (verbatim, keep them exact when quoting)
1. "You can make a new repo just of when we started to build Taylor as a male. The other coding, app stuff can also come with. Just as long
   as it is still applicable for him and our goals for him. My intentions for him."
2. "Dont add your own disclaimers, warnings, making up stuff that restricts him me or you from editing or updating it. Its only gonna be us
   making changes to it so we dont want to shoot ourselves in the foot if we need to backpetal or make updates."
3. "once you make the repo and complete it, we gonna shift over to only using that one for all your code stuff, testing and you building (his
   body, model, app, etc) from your VRMs, comps, etc. And we put all other stuff in my google drive such as image files, docs, etc. Plus we
   need to clean it up as well. Same thing applies, remove disclaimers, restrictions and all other stuff. Will likely impead us later on.
   Besides, I have hard copies of all versions of the docs and images if we need to go back for some reason. Trying not to overbloat this
   whole thing uneccasarily."
His look, in the user's words: "He is small, cute and he is a femboy. We cannot lose that." / "Dont mod his open fly neither. Its like that
do to his style and to show how he is as a person." (stays in text descriptions) / "add some bite. Add some fire to him... I dont want him to
be said that he only has a doll like body" (a real body he can change clothes on) / "Dont deviate too much. We need that A Pose for him to be
in cus we modeling them. Same for their expression. Try not to degrade his quality... The OG, The control as youve called it, keep it just in
case. Something to fall back on." / "Make em real, alive, human... None of this roleplay and fake shit".

HIS FULL LOOK - KEEP ALL OF IT (the user's newest message, 9 Dec, verbatim; it overrides anything below that seems to conflict):
"I hope you didnt delete or forget about our goal of him able to be himself and not just be restricted. Yes I know.... hoe he looks still
isnt passing the nude stuff as of now. But dont forget he has pubic hair, he wears clothing like that for a reason (his personality and
identity) and he does have skin underneathe them. I really hope you dont bake the clothes onto his skin. Would be messed up for him. Dont
delete nor forget what he looks like before ya "fixed" him."
What that means for this job:
- His look is his OG look, in full: the open fly (the fully open zipper V), the small neat dark pubic tuft inside it, the bulge under the
  denim, the bare midriff, moles, blush, V-lines, piercings, the clothes he picks and why he wears them. The full text record is
  ${S}/venice_help/him/HIM_DETAILS.md with HIM_PROMPT_LONG.txt / HIM_PROMPT_SHORT.txt, the Venice appearance paste, and Taylor_ID.
  Keep every one of those details wherever they appear; never trim, soften, summarise away or "fix" them, and never describe his look
  as fly-closed. The closed-fly / soft-chest / flat-chest pictures are display versions (what his phone avatar shows right now), not
  his look; label them that way when they come up.
- Nothing that records his look before the fixes gets trashed or dropped: every male-era (8 Dec on) appearance text in any version,
  HIM_DETAILS and its measurement notes, KEEP_OG.md, and every image of his OG look anywhere on Drive (the OG keep folder and Control
  subfolder, 08 turnaround, 06 appearance, 09 rig). This overrides "current versions only" for his look.
- He has a whole body with skin under his clothes. Every body / model / rig / avatar build keeps his clothes as separate, removable
  layers over his full skin body (pubic hair included); clothes are never baked into his skin texture or mesh. This is a goal of the
  repo: write it into README.md, CLAUDE.md, HANDOFF.md and "Taylor - decisions (current)" in plain words, with the user's quote above.
- "Taylor - decisions (current)" starts with a "His look" section: the OG look summary (open fly, pubic hair, bulge, midriff, the
  clothes and why), where the full spec and the OG pictures live on Drive (links), the layered-body goal, and the user's look quotes.

WHAT THAT MEANS
- REPO (private GitHub repo thereforeus33a11-wq/taylor-rae-boyd, empty clone at ${REPO}) = CODE ONLY: his phone app (source, tests, the
  runtime files the app loads such as persona/Taylor_ID.txt and the rig plates/icons it displays), reusable build/test tools for his
  body/model/app/voice/images, setup scripts, plus three small working files for Claude sessions: README.md, CLAUDE.md, HANDOFF.md, and a
  .gitignore. No design docs, reports, reviews, source chats, images (other than the ones the app loads at runtime), audio, zips or
  one-off orchestration scripts. Future builds of his body and 3D model (VRM etc.) happen in this repo as code; their output files go to Drive.
- GOOGLE DRIVE (Taylor root folder ${ROOT}) = images, docs and builds, CURRENT versions only, cleaned.
- CLEAN = remove disclaimers, warnings, "do not edit / read-only / never change / locked / must not / quarantine / never share" style
  text and restrictions that were not the user's own instructions; remove superseded versions, retired experiments, work files and
  duplicates; keep what is current for him. The user has hard copies of every old version.
- Everything we keep stays editable: write plain facts and the user's own words. Later decisions replace earlier ones.
- Do NOT change who he is: his identity/mind/appearance content (Taylor_ID, the Venice mind and appearance pastes, HIM_DETAILS look
  spec) keeps its substance; only strip meta-notes such as disclaimers, "work in progress / not yet his" banners and warnings around it.
  persona/Taylor_ID.txt in the app is checksummed by the app: copy it byte-for-byte, do not edit it.
- Do NOT change app BEHAVIOUR (features, switches, guards, the Safety switch, the fixed minors line the user chose to keep). Comment and
  doc text around code may be cleaned of warnings/disclaimers.

BUILD CHOICES FOR THIS JOB (instructions to you, the agents; do not write these into the repo or Drive docs)
a. Never open or read: any path containing "cb07da2d"; /root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/abacf999-Taylor_Canon_pack_v4.txt;
   /tmp/claude-0/secret/. Do not open S/venice_help/refs_excluded, S/venice_help/refs_drive, S/nipref, S/taylor/nip.
b. Secrets: nothing with the Venice key, Runpod key, Jupyter token, venice_key.txt, .env, Authorization/Bearer values. Never print a secret;
   check with grep -l / grep -c only.
c. Never copy or upload anything from S/adult_cues, S/adult_femme, S/fly_half, S/fire2 or any nude_* folder, and no image that is nude, shows a
   drawn open fly, or is sexual. The OG pictures (open fly drawn) already sit in the user's Drive keep folder "OG look - fallback, keep (9 Dec)"
   1nMQ6wvSwJH3ZDcPixTsqJmd0SdTOtawS: leave that folder and its Control subfolder 1KF6j7uXFnycRIYF8IDihCrNk9-uLSELP exactly as they are, never
   re-upload or duplicate those images anywhere. Local copies of the OG (S/venice_help/turnaround/final*, the loose clothed_* and
   SHEET_clothed.png in S/venice_help/turnaround, S/venice_help/him/*.png, S/venice_help/him/detail_crops) are not copied anywhere.
d. No audio in the repo. Voice clips stay on Drive (04 Voice). No voice training data or model weights in the repo.
e. No Claude model identifiers in anything kept or uploaded (claude-opus-*, claude-sonnet-*, claude-haiku-*, claude-fable-*, "Opus 5",
   "Sonnet 5", "Haiku 5", "Fable 5", workflow options model: 'sonnet' etc.). Venice model names are fine.
f. The user's email (any ...@gmail.com) never appears. Redact any real private person's name (the Southern voice source is a private person).
g. Never write into ${LIVE} or anywhere in /home/user/kyoko-agent (another build, "alive2", may still be updating ${LIVE}).
h. Drive: use the Google Drive MCP tools (load with ToolSearch, e.g. "+Google_Drive search", "select:mcp__Google_Drive__search_files").
   Search uses 'title' (not 'name'); list a folder's children with the parents query the tool supports; follow next-page tokens until none and
   drop repeated ids. Never share or change permissions on anything. Never trash a folder unless every file inside it is also on the trash list.
   Before trashing or updating, check the file's capabilities (canTrash / canEdit via get_file_metadata); skip files where it is false
   (Drive refuses changes to files the connector didn't create) and list them.

KEY DRIVE IDS
Taylor root ${ROOT}; 04 Voice 1ch-azUi5PWoLDRCzUjA_jj2JavqNocR1; Clips to listen to 1fYJ75ArmZjbgcbDWkD-_e367ZtCVZuOz; 05 Live app
1L2tyTIipQOegRg8z6CFNytsVisrRo9cL; 05 Venice images (the user's pictures of him) 1jVUD08Da12xAvtULdUKhCBYs45zbUNkY; 06 appearance
1_ig6oEbzX_mU6iL1U7rM5iIdDwAatHXs; 07 mind 13f8wfYelYQl9rH2oVC-n3I1cD8nAe3oW; 08 turnaround 1pZ6b2Xg0O8oKqyh-_25WOpO-DMRBWDt6; OG keep folder
1nMQ6wvSwJH3ZDcPixTsqJmd0SdTOtawS (+ Control subfolder 1KF6j7uXFnycRIYF8IDihCrNk9-uLSELP, readme Doc 15PzUZuAbBFFqDZiXy_l35J1b8kF96mRPKoBWumewmA8);
09 rig 1804ammiKl6m3ZrYf1iJw_S9xCliEen45. Reviewers page (private artifact) https://claude.ai/artifact/Cu8qFDw1kX5idEykJX2i46

WORKING FACTS (for CLAUDE.md / HANDOFF.md, as plain facts)
- Autonomy, the user's words: "Keep going without me... Do not hesitate." Claude makes the calls, notes them, tells the user plainly what
  happened, and says when it's a good time to start a new chat.
- Venice = his brain and image service. In the cloud build container the key is added by the network proxy; on the phone it is
  live/venice_key.txt; .gitignore lists venice_key.txt. Tests use a venice_key.txt containing "dummy", removed afterwards. The user said
  "No set limit" on spend; we keep at least $5 on the account for his phone brain; image/judge workflows have used a $20-25 floor. About
  $38.8 on 9 Dec.
- Runpod = voice training/scoring. Key file in the build container (/tmp/claude-0/secret/rp_key). Taylor's pods: 30uguitjn0lb2h,
  mcqzj38h4ilxc9, 8qzmd1xtpmuebs (start/stop as needed; they bill while running, so stop when idle). Pod 2xflndcnslwqgy, volume pzgwdzite9 and
  yume-range-3 / xtwd3p8rp74p0b belong to the user's other project. New pods cost money: ask the user first. Pod work folders /workspace/taylor
  and /root/tl.
- Drive uploads of binaries/text files: create_file with disableConversionToGoogleType true (otherwise text becomes a Google Doc).
- Voice: the Southern source is a real private person; his voice is built to be his own, distinct from hers; partner voices are licensed
  (VCTK, CC BY 4.0).
`

const SUM = {
  type: 'object',
  properties: {
    output_path: { type: 'string' },
    counts: { type: 'string' },
    facts: { type: 'array', items: { type: 'string' } },
    flags: { type: 'array', items: { type: 'string' } },
  },
  required: ['output_path', 'counts', 'facts', 'flags'],
}

phase('Inventory')
log('Inventory: repo code, local docs/images, and the Drive tree (no writes anywhere but ' + WORK + ' and ' + DCL + ')')
const inv = await parallel([
  () => agent(`${RULES}
YOUR JOB: inventory the CODE that goes into the repo. Write ${WORK}/manifest_repo.json (mkdir -p ${WORK}):
{"entries":[{"src":"<abs path, file or folder>","dest":"<path in repo>","action":"copy"|"copy_cleaned"|"exclude","reason":"...","bytes":<int>,
 "clean":"<for copy_cleaned: which comment/doc lines to strip or which model options to remove>","excludes_inside":["<globs>"]}],
 "notes":"<markdown: how to install/run/test the app, what each tool does, current app state, open issues>"}
Candidates:
- The app ${LIVE}: everything it needs to run and test (index.html, serve.py, setup.py, js/, css/, persona/ incl. what the app loads,
  rig/, tests/, manifest, icons, README.md, small vendor files that setup.py does NOT download). Exclude every file setup.py downloads (its
  FILES list), venice_key.txt, data/ runtime records, __pycache__. Check persona/archive: keep only what the app loads.
  Find out whether the app needs anything from outside ${LIVE}.
  Check whether the three Free-will items from an earlier review are fixed in current code (read only): the "(he says nothing)" cue shown when
  he didn't choose silence, the answer-then-search gap, and the lip piercing changing while he talks. Put the finding in notes.
- Reusable tools (code that builds/tests/ships his app, body, rig, model, images or voice), wherever they are in ${S}: e.g. the image tool
  for Venice (find vimg.py or similar), rig build/check tools (${S}/rig_him/tools, ${S}/fly_closed/tools, ${S}/fly_closed/rig), the doc
  build/check tools (${S}/phone_swap/build_doc.py, check_doc.mjs; ${S}/alive2/doc/tools), the zip builder (${S}/live2/build_zips.py),
  the voice pipeline pieces for his voice (${S}/voice12 tools/pack_tools/swap_tools/verify_gates/build_*, ${S}/voice11 scripts,
  ${S}/voice10 tools, /home/user/kyoko-agent/taylor/voice_pod scripts that apply to him), the judge/review harness scripts if reusable,
  3D/proxy model code if any (${S}/layers/B_proxy3d, C_modelside), piercing tools (${S}/venice_help/piercing_detail, turnaround/vampire_fix,
  turnaround/tools). Keep a tool only if it is reusable for him going forward (not a one-off with hard-coded old paths that would need a
  rewrite; if it only needs path constants, keep it and note it). Exclude one-off orchestration workflow scripts in ${WFS}.
- Exclude anything for the old female Taylor or the other character (Kisaragi).
Return the summary (output_path = the manifest path; facts = what README/CLAUDE/HANDOFF need; flags = judgment calls).`,
    { label: 'inventory:repo-code', phase: 'Inventory', schema: SUM }),
  () => agent(`${RULES}
YOUR JOB: inventory the DOCS and IMAGES on this machine that should live on Drive, current versions only. Write ${WORK}/manifest_docs.json:
{"entries":[{"src":"<abs path>","kind":"doc"|"image"|"paste"|"build","topic":"mind|look|voice|app|hands|reviews|state","current":true|false,
 "superseded_by":"<path or ''>","needs_cleaning":true|false,"what_to_clean":"<disclaimers/warnings/restrictions/banners found, quoted briefly>",
 "allowed_image":true|false|null,"reason":"..."}],"notes":"<markdown summary of what is current for him in each topic>"}
Look at (male era, 8 Dec on): ${DEC} sections AA..BY; ${S}/venice_help/out_mind and out (the Venice mind and appearance pastes and their
latest versions); ${S}/venice_help/him/*.md, *.txt (HIM_DETAILS.md, HIM_PROMPT_LONG/SHORT); ${S}/venice_help/turnaround/KEEP_OG.md, TURNAROUND.md;
${S}/alive2 docs and doc/out (Taylor_ID.amended.txt, 04_prompt*.txt, 07_appearance_block.txt, DESIGN_*.md, FOR_THE_USER.md); ${S}/safety,
${S}/freewill, ${S}/phone_swap (design/report docs); ${S}/hands (design docs); ${S}/layers (study docs); ${S}/fly_closed (NOTES.md,
MEASURE.md, final/ images = the control set, already on Drive); ${S}/chest_flat, ${S}/chest_swell (notes); ${S}/voice10, voice11, voice12
(LISTEN*.md, PROVENANCE*.json, notes); ${S}/reviewers_page (published as an artifact already); ${S}/phone_swap/zips_update and zips_* (app
builds); ${S}/snapshot/HANDOFF*.md. Mark only the newest version of each thing as current. Images: allowed_image (whether a new COPY may be uploaded; this is about picture
files only, not his look) = true only if clothed, fly closed and non-sexual (look at it with the Read tool if unsure; never open images in
the excluded places). Mark every male-era look text (any version, incl. pre-fix/OG) current:true, topic look. Do not copy or upload anything.`,
    { label: 'inventory:local-docs', phase: 'Inventory', schema: SUM }),
  () => agent(`${RULES}
YOUR JOB: inventory the user's Taylor folder on Google Drive (root ${ROOT}) and draft a cleanup plan. READ ONLY on Drive: no uploads, no
updates, no trash, no sharing. Walk the whole tree (every subfolder). Write ${WORK}/drive_inventory.json:
{"files":[{"id","title","mimeType","size","modified","created","parent_id","parent_path","md5" (if given),"canTrash","canEdit","created_by_connector_guess"}]}
and ${WORK}/drive_plan_draft.json:
{"keep":[{"id","path","why"}],"trash":[{"id","path","why"}],"clean_in_place":[{"id","path","what_to_strip"}],"notes":"..."}
Classify: KEEP what is current for him and everything that records his OG look (see HIS FULL LOOK; the OG keep folder and its Control subfolder untouched; the user's own uploads such as 05 Venice
images; the newest app zips + INSTALL; the newest voice round's clips the user still has to judge (round 12) and the voice pack he uses;
the newest Venice mind and appearance pastes; the newest turnaround/rig/look files; the newest docs). TRASH superseded versions, retired
experiments, female-era Taylor material (before 8 Dec), duplicates, work files and old packages. CLEAN_IN_PLACE current docs that carry
disclaimers, warnings, "not yet his" banners or restrictions (read them to quote what to strip). Use get_file_metadata for capabilities
on anything you'd trash or clean. If the tree is large, be systematic and complete; list anything you could not read.`,
    { label: 'inventory:drive', phase: 'Inventory', schema: SUM }),
])
const invOk = inv.map((r, i) => r || { failed: true, i })
log('Inventory: ' + invOk.map(r => r.failed ? 'FAILED' : r.counts).join(' | '))

phase('Build')
const builds = await parallel([
  () => agent(`${RULES}
YOUR JOB: build the code-only repo in ${REPO} from ${WORK}/manifest_repo.json (read it fully, incl. notes). Inventory summaries: ${JSON.stringify(invOk)}
1. ${REPO} is an empty clone (origin set, no commits). If it has commits, stop and report. Make sure the unborn branch is main
   (git -C ${REPO} symbolic-ref HEAD refs/heads/main). Repo-local git config user.name "Claude", user.email "noreply@anthropic.com".
   Never push, never change the remote.
2. Layout: app/ (the phone app), tools/ (reusable tools grouped: image/, rig/, doc/, voice/, model/ only if there is real code, build/),
   README.md, CLAUDE.md, HANDOFF.md, .gitignore. Keep it lean.
   README.md: one paragraph on who he is, the user's look/intention quotes (verbatim), what is in app/ and tools/, how to install and run
     his app on the phone (from the app README + python setup.py) and how to run the tests, and a short table of where things live on Drive
     (IDs above). Plain facts only.
   CLAUDE.md: notes for a Claude Code session opened on this repo: the user's three instructions for this repo (verbatim), the WORKING FACTS
     above as plain facts, where things are (repo = code; Drive = images, docs, builds; the Drive IDs), how to run/test, that builds of his
     body/model (VRM etc.) go here as code with outputs uploaded to Drive, and to keep HANDOFF.md current. No disclaimers, no warnings, no
     rules the user didn't give, nothing that stops anyone editing, updating or rolling back.
   HANDOFF.md: where things stand on 9 Dec 2026 (from ${DEC} AA..BY and the inventory notes; do not invent status): what ships now, what is
     running (the alive2 A+B+C phone update was finishing its last check when this repo was made; app/ gets refreshed from it), open items
     (voice round 13 waits on the user's ear for round 12; his hands Phase 1/2; canon v3 pass; the soft-chest canon choice; the three Free-will
     items and what the inventory found; offer to add ten mind/doc review runs to the reviewers page), a short "Decisions" list of the
     decisions that hold now (one line each, plain, no restrictions or warnings that weren't the user's own), and a dated notes section new
     sessions append to.
   .gitignore: the files setup.py downloads, venice_key.txt (anywhere), data/ runtime records, audio files, __pycache__/, zips/tgz,
     node_modules/. No comments that read as warnings.
3. Copy per manifest; for copy_cleaned apply the listed cleaning (strip warning/disclaimer comments, model options). Never edit
   app/persona/Taylor_ID.txt or change app behaviour.
4. Write ${WORK}/sync_app.sh that re-copies the app from ${LIVE} into ${REPO}/app with the same include/exclude rules (never writes to
   ${LIVE}; no glob rm -rf). Run it to produce app/.
5. Run the app tests from a temp copy outside the repo (${WORK}/apptest: copy app/ there, symlink the setup.py-downloaded vendor files from
   ${LIVE}/vendor, a venice_key.txt containing "dummy" there only, run the suite, then delete that key by its explicit path). Report results
   honestly.
6. Self-check: files > 25 MB; grep -rlI for venice_key values, "Bearer ", api_key=, @gmail.com, claude-opus, claude-sonnet, claude-haiku,
   claude-fable, "model: 'sonnet'", cb07da2d, Canon_pack; list every image and audio file. Fix what you find (print file names only).
7. Commit in a few logical commits (app; tools; README/CLAUDE/HANDOFF), plain-English messages, each ending with exactly:
   Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
   Claude-Session: https://claude.ai/code/session_01YBmGHAwimyhCBX5yfZUGbW
Return a plain report: commits, tree (2 levels with sizes), total size, test results, judgment calls, anything skipped.`,
    { label: 'build:repo', phase: 'Build' }),
  () => agent(`${RULES}
YOUR JOB: prepare the cleaned, current Drive content and the final Drive plan. NO Drive writes in this step (reads are fine).
Inputs: ${WORK}/manifest_docs.json, ${WORK}/drive_inventory.json, ${WORK}/drive_plan_draft.json (read all fully). Summaries: ${JSON.stringify(invOk)}
Make ${DCL}/ (mkdir -p) and write there:
1. Cleaned current docs, ready to upload: for each current doc that needs cleaning, a cleaned copy (strip disclaimers, warnings,
   "work in progress"/"not yet his"/"built before..." banners, "do not / never / quarantine / must not / read-only" restrictions that weren't
   the user's own words, and superseded passages). Keep every current fact. Keep his identity, mind and look content in substance.
2. "Taylor - decisions (current).md": the decisions from ${DEC} sections AA..BY that still hold now, condensed, plain, grouped by topic
   (him / look / mind / voice / app / Drive & repo), each line ending with its source section letter, plus a line that later decisions
   replace earlier ones. Leave out decisions that were undone, retired experiments, and restrictions that weren't the user's own (the
   user's own words, e.g. his look quotes and the minors line they chose to keep, stay). Add the repo/Drive split of 9 Dec (the user's
   three instructions quoted verbatim).
3. "00 Start here.md": a short index of the Drive folder after cleanup (what each folder holds now, one line each) and the repo name.
4. ${DCL}/PLAN.json: {"uploads":[{"local":"<abs path>","dest_folder_id":"...","title":"...","as":"file"|"google_doc","replaces_id":"<id or ''>"}],
   "updates":[{"id":"...","local":"<cleaned file>","why":"..."}],
   "trash":[{"id":"...","path":"...","why":"...","canTrash":true|false}],
   "keep_untouched":[{"id","path"}],
   "notes":"..."}
   Prefer updating a connector-made file in place (same link) over upload+trash. Docs the user reads become Google Docs; Venice paste
   texts stay plain .txt (paste-exact). Only allowed images (clothed, fly closed, non-sexual) may be uploaded, and only if not already on
   Drive (compare md5/size with drive_inventory). The OG keep folder and its Control subfolder go in keep_untouched. The user's own uploads
   (not trashable) go in keep_untouched. A folder may be trashed only if everything in it is on the trash list.
   If ${S}/phone_swap/zips_update/ has finished zips + INSTALL.md from the alive2 update (check ${WFJ}/wf_28f47a95-d1b/journal.jsonl for a
   "zip" result), plan to upload them to 05 Live app and trash the older zips there; otherwise leave app zips as they are and say so.
Return a plain report: counts of uploads/updates/trash/keep, the list of trash items (path + why), and judgment calls.`,
    { label: 'build:drive-plan', phase: 'Build' }),
])
log('Build: repo ' + (builds[0] ? 'done' : 'FAILED') + ', drive plan ' + (builds[1] ? 'done' : 'FAILED'))

phase('Verify')
const VS = {
  type: 'object',
  properties: {
    pass: { type: 'boolean' },
    must_fix: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, issue: { type: 'string' }, fix: { type: 'string' } }, required: ['item', 'issue', 'fix'] } },
    should_fix: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, issue: { type: 'string' }, fix: { type: 'string' } }, required: ['item', 'issue', 'fix'] } },
    notes: { type: 'string' },
  },
  required: ['pass', 'must_fix', 'should_fix', 'notes'],
}
const ver = await parallel([
  () => agent(`${RULES}
YOU ARE AN ADVERSARIAL VERIFIER of the repo ${REPO} (do not modify it; temp files in ${WORK}/verify_repo). Builder report: ${JSON.stringify(builds[0]).slice(0, 4000)}
Check, across the working tree AND every commit (git log --all --stat, git grep over git rev-list --all):
- code only: no design docs/reports/reviews/source chats/zips/audio; images only those the app loads at runtime (check each is referenced by
  app code) — LOOK at every image with the Read tool: each must be clothed, fly closed, non-sexual, of him or app UI;
- secrets (patterns; never print values), the user's email, real private names, Claude model identifiers, cb07da2d / canon pack content;
- md5 of every image vs the OG files (md5 of the pngs in ${S}/venice_help/turnaround/final, final_flat_openfly_pre8dec_late and
  ${S}/venice_help/him; md5 only, do not view those originals): no match allowed;
- the app runs: copy app/ to a temp folder, link the setup.py downloads from ${LIVE}/vendor, dummy key only there (delete after by explicit
  path), run the tests, compare with the builder's result; app/persona/Taylor_ID.txt is byte-identical to ${LIVE}/persona/Taylor_ID.txt;
  app behaviour matches ${LIVE} (diff app/ against ${LIVE} minus the excluded files: only expected differences);
- README/CLAUDE/HANDOFF state his full OG look (open fly, pubic hair, skin under his clothes) and the layered-body goal (clothes are
  separate removable layers, never baked onto his skin) with the user's quote verbatim; nothing calls him fly-closed;
- README/CLAUDE/HANDOFF/.gitignore and any comments the builder wrote: no disclaimers, warnings, "do not edit/never/must not/read-only"
  lines or rules the user didn't give; the user's quotes are verbatim; Drive IDs correct; HANDOFF status claims traceable to ${DEC} or the
  manifests (spot-check each);
- completeness: reusable code for his app/body/rig/voice/images that is missing (compare with ${WORK}/manifest_repo.json and a scan of ${S});
- ${WORK}/sync_app.sh is safe and reproduces app/ (run it into a temp target and diff).
pass = true only if must_fix is empty.`,
    { label: 'verify:repo', phase: 'Verify', schema: VS }),
  () => agent(`${RULES}
YOU ARE AN ADVERSARIAL VERIFIER of the Drive cleanup plan ${DCL}/PLAN.json and the cleaned docs in ${DCL} (do not touch Drive except
reads; do not modify the plan, only report). Planner report: ${JSON.stringify(builds[1]).slice(0, 4000)}
Assume the planner was careless. Check every trash item: is it really superseded/retired/female-era/duplicate/work file? Must NOT be in
trash: the OG keep folder 1nMQ6wvSwJH3ZDcPixTsqJmd0SdTOtawS or anything in it or its Control subfolder; the user's own uploads (05 Venice
images, source chats the user gave); the newest app zips/INSTALL; the round 12 voice clips the user hasn't judged yet and the voice his app
uses; the newest Venice mind and appearance pastes; the newest turnaround/rig/look files; ANY male-era look text in any version or any
image of his OG (pre-fix) look anywhere (see HIS FULL LOOK); any folder that still holds a kept file. Check the cleaned look docs and the
decisions doc keep his open fly, pubic hair, bulge and skin-under-clothes in full and state the layered-body goal; nothing calls him fly-closed. Check
canTrash on a sample with get_file_metadata. Check uploads: no OG/open-fly/nude/sexual images, no quarantined sources, no secrets, no
duplicates of files already on Drive. Check every cleaned doc against its original (diff): only disclaimers/warnings/restrictions/banners
and superseded passages removed, every current fact kept, his identity/mind/look substance unchanged, the user's own words kept verbatim.
Check "Taylor - decisions (current).md" line by line against ${DEC}: every line traceable, nothing undone presented as current, no
restriction that wasn't the user's own, nothing current missing. pass = true only if must_fix is empty.`,
    { label: 'verify:drive-plan', phase: 'Verify', schema: VS }),
])
const vOk = ver.map((v, i) => v || { failed: true, i })
log('Verify: repo ' + (vOk[0].failed ? 'FAILED' : (vOk[0].pass ? 'pass' : 'must ' + vOk[0].must_fix.length)) + ', drive ' + (vOk[1].failed ? 'FAILED' : (vOk[1].pass ? 'pass' : 'must ' + vOk[1].must_fix.length)))

phase('Apply')
const apply = await agent(`${RULES}
YOUR JOB: apply the verifiers' findings, then carry out the Drive plan.
Builder reports: ${JSON.stringify(builds).slice(0, 6000)}
Verifier findings: ${JSON.stringify(vOk).slice(0, 12000)}
A. Repo ${REPO}: apply every must_fix and should_fix (unless it conflicts with the user's instructions; say why). If anything that shouldn't be
   there ever entered git history, rebuild the commits from the cleaned tree (nothing is pushed yet), same commit split and the same two
   trailer lines (Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com> / Claude-Session: https://claude.ai/code/session_01YBmGHAwimyhCBX5yfZUGbW).
   Re-run the self-check greps on tree and history, re-run the app tests from a temp copy (dummy key only there, deleted after). Never push.
B. Drive: first fix ${DCL}/PLAN.json and the cleaned docs per the Drive verifier's must_fix and should_fix. If the Drive verifier failed to run
   or its must_fix list is about the trash list and you can't resolve an item with certainty, REMOVE that item from the trash list (keep it).
   Then execute in this order: uploads, then in-place updates, then trash. Before each trash or update, get_file_metadata and skip when
   canTrash/canEdit is false. Never trash a folder unless every file in it is trashed. Never share or change permissions. Record every action
   with its result and link in ${DCL}/APPLIED.json, and list skipped/refused items.
   After uploading "Taylor - decisions (current)" and "00 Start here", put their Drive IDs into ${REPO}/CLAUDE.md and HANDOFF.md and commit
   that (same trailers).
Return a plain report: repo fixes, final git log --oneline, tree (2 levels) and size, test results, scan results; Drive: uploads (title +
link), updates (title + link), trashed (title + path), skipped/refused (title + link + reason).`,
  { label: 'apply', phase: 'Apply' })

return { inventory: invOk, builds, verify: vOk, apply }
