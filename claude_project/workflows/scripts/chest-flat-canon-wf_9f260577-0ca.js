export const meta = {
  name: 'chest-flat-canon',
  description: 'User: back to the OG face; make his chest flat with slight pec softness on all canon views + rig body plate; adversarial review; sheet; text patch proposals',
  phases: [
    { title: 'Edit', detail: 'front; sides + back; text patch proposals' },
    { title: 'Review', detail: 'adversarial, cross-view' },
    { title: 'Fix', detail: 'one fix round if needed' },
    { title: 'Rig', detail: 'flatten the phone rig body plate (copy)' },
    { title: 'Assemble', detail: 'sheet, Drive jpgs, notes' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/chest_flat'
const V = S + '/venice_help'

const CTX = `
CONTEXT. Taylor Rae Boyd is the user's own original adult character: a 22-year-old femboy MAN (he/him), 5'2", slim, cel-shaded anime style. He must always read clearly as an adult man.
THE USER'S NEW INSTRUCTIONS (verbatim, 8 Dec): "Id say go back to the canon, the OG look before ya made the changes. On another thing. His breasts are way too big too. He is a guy. So make em flat with a slight softness to his pecs."
So: the canon is the ORIGINAL face (NOT the v2 revised face; ignore ${V}/turnaround/v2 entirely). Canon clothed views to edit (copy them first, never overwrite the originals):
- front: ${V}/turnaround/final/clothed_front.png
- his left: ${V}/turnaround/final/clothed_hisleft.png
- his right: ${V}/turnaround/final/clothed_hisright.png
- back: ${V}/turnaround/final/clothed_back.png
Canon look spec: ${V}/him/HIM_DETAILS.md (read the Shirt, torso and body sections). Decision log: ${S}/taylor/fix14/DECISIONS.md (sections AR, AS, AT, AU).
TARGET CHEST (new canon, overrides the old "soft A-cup"): a flat male chest with only a slight softness to the pecs, like a slim guy who doesn't work out. NO breast shape, no bust mass, no underbust fold or shadow, no cleavage, no side-bust curve in profile, no bust highlight. In profile the chest line runs nearly straight from the collarbone down to the ribcage, with at most a very gentle soft pec swell. The black cropped tee drapes nearly flat over the chest; it no longer tents out from a bust, so in profile it falls close to the body down to the hem; the "ERASE" print lies nearly flat (only a very slight bend). Keep the hem height, the torn hem shape, the slits, the sleeves, the print letters and their style. Keep everything else EXACTLY as is: face, hair, all piercings (vampire bites, septum, brow barbell, ear hoops, navel skull), choker, arms, gloves, nails, waist, hips, butt, thighs, jeans, boots, background, pose, line style and shading style. Hips/butt/thighs are NOT to be changed. Nipple impressions are NOT added in this job (a later piercing pass does that).
METHODS: (a) local warp/liquify + repaint with PIL/cv2/numpy (deterministic, zero drift elsewhere), and/or (b) a Venice clothed edit then composite ONLY the chest/tee region back onto the original with a feathered mask. Venice tool: python3 ${V}/turnaround/tools/vimg.py status | edit --model seedream-v5-5-edit --prompt-file P --image IMG --out OUT [--extra '{"resolution":"2K"}'] --note "...". Short plain prompts. Run status before every call; stop calling if last_balance < 25 (other jobs need the rest). Spend cap for this whole job: about $3. Never reword a prompt to get past a content filter.
PROOF REQUIRED: changed pixels confined to the chest/tee/upper-torso box (report the box and a diff mask); the image size is unchanged; crop checks of the face and piercings show them byte-identical; before/after crops of the chest.
HARD RULES: write ONLY under ${OUT}/. Read-only everywhere else (other jobs are writing in ${V}/piercing_detail, ${S}/layers, ${S}/archive912, ${S}/freewill, ${S}/hands, ${S}/voice11, /home/user/kyoko-agent/taylor/live). No pods, no GPU. No nude images. Never read or print API keys. No model identifiers in user-facing files (NOTES.md for the user, FOR_THE_USER.md). Be honest about flaws.
`

const REVIEW_SCHEMA = {
  type: 'object',
  properties: {
    views: { type: 'array', items: { type: 'object', properties: {
      view: { type: 'string' }, pass: { type: 'boolean' }, chest_read: { type: 'string' },
      problems: { type: 'array', items: { type: 'string' } }, fix_instructions: { type: 'string' } },
      required: ['view', 'pass', 'chest_read', 'problems', 'fix_instructions'] } },
    cross_view_consistent: { type: 'boolean' },
    cross_view_notes: { type: 'string' },
  },
  required: ['views', 'cross_view_consistent', 'cross_view_notes'],
}

phase('Edit')
const [front, sides, text] = await parallel([
  () => agent(`${CTX}
YOUR JOB: FRONT VIEW. Folder ${OUT}/front/. Final file: ${OUT}/final/clothed_front.png (same size as the original).
In the front view the bust shows as rounded shading/highlights on the tee across the chest, a curved print and shadow under the bust, and possibly a widened silhouette at the sides of the chest. Make it read as a flat male chest with slight pec softness, per the target. Try both methods if useful and keep the one that reads best and keeps everything else identical. Write ${OUT}/front/NOTES.md (method, box, measurements, flaws). Return a short plain summary with the final path, the changed box, spend, and any flaws.`, { label: 'edit:front', phase: 'Edit' }),
  () => agent(`${CTX}
YOUR JOB: SIDE VIEWS AND BACK. Folder ${OUT}/sides/. Final files: ${OUT}/final/clothed_hisleft.png, ${OUT}/final/clothed_hisright.png, ${OUT}/final/clothed_back.png (same sizes as the originals).
In profile the bust is obvious: a rounded forward bulge under the tee. Flatten it to the target profile (nearly straight chest line, very gentle pec swell), make the tee fall close to the body from the pec line to the hem, keep the arm, glove and hand that may overlap the chest untouched where possible (repaint carefully where the bulge used to be behind/in front of them), and keep the back and butt curves exactly. Measure the chest projection before/after (pixels forward of a line from the collarbone/neck base to the lower ribcage) in both side views and make the two sides match each other. For the back view: check whether any bust curve shows at the sides of the torso; if it does, trim it; if not, copy the original unchanged and say so.
Write ${OUT}/sides/NOTES.md. Return a short plain summary with paths, boxes, before/after projection numbers, spend, flaws.`, { label: 'edit:sides+back', phase: 'Edit' }),
  () => agent(`${CTX}
YOUR JOB: TEXT PATCH PROPOSALS (do NOT edit the source files; other jobs may be writing some of them). Folder ${OUT}/text/.
Find every place his chest/bust/breasts are described (case-insensitive: chest, bust, breast, boob, A-cup, AA, cup, pudding, pecs, flat) in:
- ${V}/him/HIM_DETAILS.md, ${V}/him/HIM_PROMPT_LONG.txt (MUST stay at most 1400 characters), ${V}/him/HIM_PROMPT_SHORT.txt (keep about the same length, under 500 bytes)
- ${S}/venice_help/out_mind/venice_paste/final/ (all files) and any other Venice paste folders under ${V}
- the phone doc /home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt and the pending doc patch ${S}/archive912/Taylor_ID.new.txt (if it exists)
- ${S}/archive912/ notes, and the turnaround notes ${V}/turnaround/*.md
For each hit, write the exact proposed replacement so the canon becomes: flat male chest with a slight softness to his pecs (and, where he speaks about his own body in first person, wording true to him as a guy with a flat chest; do not invent new personality). Keep his doc's voice. Produce:
- ${OUT}/text/PATCHES.md: file | line | old text | new text | why
- ready-to-copy patched copies of HIM_PROMPT_LONG.txt and HIM_PROMPT_SHORT.txt in ${OUT}/text/ with measured lengths
- a python script ${OUT}/text/apply_patches.py that applies all patches exactly (string replace, each old string must occur exactly once or the script stops and reports) with a --dry-run mode; run the dry run and paste its output into PATCHES.md.
Return a short plain summary: number of hits per file, anything ambiguous.`, { label: 'text-patches', phase: 'Edit' }),
])

const editNote = `\nEDIT RESULTS:\nFRONT: ${front}\nSIDES/BACK: ${sides}\n`

phase('Review')
const reviewPrompt = (round) => `${CTX}${editNote}
YOUR JOB: ADVERSARIAL REVIEW (round ${round}). Compare ${OUT}/final/clothed_{front,hisleft,hisright,back}.png with the originals in ${V}/turnaround/final/. Make your own crops and diffs (PIL); do not trust the editors' notes.
Fail a view if ANY of: the chest still reads as breasts or a bust from normal viewing distance; there is an underbust fold/shadow, cleavage or side-bust curve; the chest is unnaturally concave or looks cut/scooped; the tee looks wrong (broken print letters, smeared hem, missing slits or tears, odd folds, seams/halos at the composite edge); anything outside the chest/tee area changed (face, piercings, choker, arms, gloves, hips, butt, jeans, background) beyond invisible noise; the hips/butt shape changed; the style or line weight in the patch doesn't match the rest.
Also check cross-view consistency: the front's chest width/shading should agree with the side profiles; the two sides should have the same projection.
For every failed view give exact fix instructions with coordinates. Write ${OUT}/review_r${round}.md.`
let review = await agent(reviewPrompt(1), { label: 'review:r1', phase: 'Review', schema: REVIEW_SCHEMA })

const failed = (r) => !r ? ['front', 'hisleft', 'hisright', 'back'] : r.views.filter(v => !v.pass).map(v => v.view)
let fails = failed(review)
if (fails.length || (review && !review.cross_view_consistent)) {
  phase('Fix')
  log(`Review round 1 failed: ${fails.join(', ') || 'cross-view only'}; one fix round`)
  const fix = await agent(`${CTX}${editNote}
REVIEW ROUND 1 (structured): ${JSON.stringify(review)}
YOUR JOB: FIX every failed item (views: ${fails.join(', ') || 'cross-view consistency'}). Keep a copy of each current final as ${OUT}/fix/prev_<name>.png before changing it, overwrite ${OUT}/final/<name>.png, keep the same proofs (diff box, face/piercing identity). Write ${OUT}/fix/NOTES.md. Return a short summary.`, { label: 'fix:r1', phase: 'Fix' })
  review = await agent(reviewPrompt(2) + `\nFIX NOTES: ${fix}`, { label: 'review:r2', phase: 'Fix', schema: REVIEW_SCHEMA })
  fails = failed(review)
  if (fails.length) log(`Still failing after the fix round: ${fails.join(', ')}`)
}

phase('Rig')
const rig = await agent(`${CTX}
REVIEW STATUS: ${JSON.stringify(review)}
YOUR JOB: THE PHONE RIG BODY PLATE. The phone avatar is a 2D rig in ${S}/rig_him/ (read ${S}/rig_him/REVIEW.md and ${S}/rig_him/body/NOTES.md, regions.json, masks/). Its body plate was built from the canon front, so it has the same bust. Make a flattened copy that matches ${OUT}/final/clothed_front.png's chest exactly (same method: map the front's chest change onto the plate's coordinates, or redo it on the plate), plus any other rig file that bakes in the chest (masks, region maps, preview, contact sheets: check). Write everything to ${OUT}/rig/ mirroring the rig_him relative paths (e.g. ${OUT}/rig/body/body.png), same sizes and formats. Do NOT modify ${S}/rig_him or the live app. Make a before/after crop and a rendered preview if the rig has a preview tool you can run against copies. Write ${OUT}/rig/INSTALL_NOTES.md: exactly which files replace which, in rig_him and in the live app (find where the live app keeps the rig images under /home/user/kyoko-agent/taylor/live; read only), with checksums. If the front view failed review, still do the work but say so. Return a short summary.`, { label: 'rig-plate', phase: 'Rig' })

phase('Assemble')
const asm = await agent(`${CTX}
REVIEW STATUS: ${JSON.stringify(review)}
RIG: ${rig}
TEXT: ${text}
YOUR JOB: ASSEMBLE. 
1. A turnaround sheet ${OUT}/SHEET_clothed_flat.png using the same layout and method as the existing sheets (look for the sheet scripts under ${V}/turnaround/, e.g. _assemble/ or tools/; reuse them on copies; same guide lines and labels; title "Taylor Rae Boyd — turnaround (clothed, flat chest)").
2. ${OUT}/drive/: JPEGs (quality 88, longest side <= 2000 px, each under 5 MB): the sheet, the 4 views, and chest_before_after.jpg (front + both sides, before vs after, chest crops side by side).
3. ${OUT}/NOTES.md for the user: plain English, no model names: what changed, what stayed, flaws, spend; plus the list of text patches waiting to be applied (from ${OUT}/text/PATCHES.md) and the rig files waiting to be installed.
4. Final check: open every delivered image; confirm all are clothed and that the face is the ORIGINAL canon face (compare the head box with ${V}/turnaround/final/clothed_front.png: identical).
Return a plain summary (max 25 lines) with the file list and any open flaws.`, { label: 'assemble', phase: 'Assemble' })

return { review, rig, text, asm }
