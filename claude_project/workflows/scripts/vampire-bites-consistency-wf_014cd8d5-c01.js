export const meta = {
  name: 'vampire-bites-consistency',
  description: 'Make his vampire-bite lip studs match the canon in every turnaround view and doc: audit, precise fixes, rebuilt clothed sheet, renamed wording, independent check',
  phases: [
    { title: 'Audit+Fix', detail: 'every view and doc; PIL-precise stud fixes; sheet rebuild; wording' },
    { title: 'Check', detail: 'independent zoomed check' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const V = S + '/venice_help'
const T = V + '/turnaround'
const W = T + '/vampire_fix'

const CTX = `CONTEXT
- Taylor Rae Boyd: the user's own original adult character, a 22-year-old femboy man (he/him). User today: "Also noticed his lip piercing changes between views. He has vampire bites as his lip piercing."
- Canon (the user's chosen image, wins on everything): ${V}/him/him_front_Apose.png. His lip piercing ("vampire bites", the user's name; older notes say "snake bites") = 2 black glossy ball studs, about 7 px at canon scale, seated just under the lower lip, one just inside EACH mouth corner, mirrored (his right one at about (824,472), his left at about (857,469)); his left (image-right) stud has a small grey-white glint at its upper right, his right one only a dim grey sheen; both have a pale outline halo. Read ${V}/him/HIM_DETAILS.md (piercings table rows 3-4, Never drift #15, which now spells out every view: front = both; three-quarter = both, the far one partly behind the lip curve; profile = the near-side stud clearly visible just under the lower lip near the corner, the far one hidden or just peeking; never a ring, never on the chin, never skin-coloured, never missing).
- Turnaround: ${T}/final/clothed_{front,hisleft,back,hisright}.png (aligned 1664x2496), ${T}/SHEET_clothed.png (built by ${T}/_sheet_work/ scripts; see ${T}/TURNAROUND.md). "his-left" = we see his LEFT side (he faces image-left), so his left stud is the near one; "his-right" = we see his RIGHT side, so his right stud is the near one. A quick look found: his-left shows one stud (check placement and look), his-right shows NONE.
- ANOTHER JOB IS RUNNING (do not disturb it): ${T}/v2/ is being built from ${T}/final/clothed_hisleft.png and clothed_hisright.png (it re-draws their heads with a revised adult face). So fix those two files FIRST and write them atomically (save to a temp file in the same folder, then os.replace), so that job picks up the fixed versions. Never touch anything under ${T}/v2/.
- Tools: PIL/numpy (preferred: precise, no drift). The Venice image tool ${T}/tools/vimg.py exists (seedream-v5-5-edit for clothed crop edits, about 0.05 USD) if a stud needs real redrawing; at most 4 calls; auth is proxy-injected, never look for a key.
- Rules: back up every file you change to ${W}/orig/ first; no git, no Drive, no pods; never glob rm -rf; disk is tight, keep work small. Do not edit anything under /home/user/kyoko-agent/taylor/live or ${S}/rig_him (another job owns the rig).`

phase('Audit+Fix')
const fix = await agent(CTX + `
YOUR STAGE: AUDIT AND FIX.
1. Zoomed crops (x4) of the mouth area in: the canon front, ${V}/him/him_front_casual.png (older image, report only), every ${T}/final/clothed_*.png, and the side views' history files if useful. Contact sheet ${W}/before.png. For each view: what is there now vs what the canon + Never drift #15 require (count, colour, size, position relative to the lip and corner, glint, halo).
2. Fix clothed_hisright.png (add his right stud as the near-side profile stud) and clothed_hisleft.png (correct whatever is off) FIRST, atomically. Match the canon's line weight, size at that view's scale, glint side, halo. Then anything else (the back view shows no mouth: confirm nothing to do).
3. Rebuild ${T}/SHEET_clothed.png with the existing sheet scripts (back up the old one), and make ${W}/after.png (same crops as before.png).
4. Wording: replace "snake bite(s)"/"snake-bite" with "vampire bite(s)"/"vampire-bite" in user-facing and agent-facing text under ${V}: out_mind/venice_paste/final/09_appearance_tag_line.txt and its NOTES.md, ${T}/clothed_hisleft/NOTES.md, ${T}/clothed_hisright/NOTES.md, ${T}/TURNAROUND.md, ${V}/out/*.md and *.txt if present, and HIM_DETAILS-derived prompt files (HIM_DETAILS.md and HIM_PROMPT_*.txt are already done: check only). Keep each paste file within any length limit its NOTES state; where a placement description helps an image model, use "two black ball studs under the lower lip, one inside each corner". Leave historical backups (*.before*, detail_work/) alone.
5. Write ${W}/NOTES.md: what was wrong per view, what you changed, which files.
Return the summary and changed files.`, { label: 'audit-fix', phase: 'Audit+Fix', schema: { type: 'object', properties: { summary: { type: 'string' }, changed: { type: 'array', items: { type: 'string' } }, per_view: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'changed', 'per_view'] } })

phase('Check')
const check = await agent(CTX + `
YOUR STAGE: INDEPENDENT CHECK (adversarial; default to fail when unsure). Fixer: ${JSON.stringify(fix).slice(0, 5000)}
Open ${W}/after.png and each changed image yourself, zoomed, next to the canon mouth. In every view that shows the mouth: the right number of studs for that angle, black glossy balls, right size and spot (under the lower lip near the corner, not on the chin, not a ring), glint and halo like the canon, no seam or smudge from the edit, nothing else in the image changed (diff against ${W}/orig/ and report the changed bounding boxes). Check the rebuilt sheet matches the singles. Grep the edited text files for leftover "snake". If something fails and is fixable with PIL in a few steps, fix it (atomic writes, back up first). Return the verdict.`, { label: 'check', phase: 'Check', schema: { type: 'object', properties: { pass: { type: 'boolean' }, problems: { type: 'array', items: { type: 'string' } }, fixed: { type: 'array', items: { type: 'string' } }, summary: { type: 'string' } }, required: ['pass', 'problems', 'summary'] } })

return { fix, check }
