export const meta = {
  name: 'taylor-docs-reconcile',
  description: "Find every discrepancy in the user's three Taylor documents (against the original comic images, the user's decisions and each other), verify each, and fix them with minimal edits in each document's own voice, with a change log",
  phases: [
    { title: 'Find', detail: 'appearance vs originals and decisions; cross-references and internal consistency; story facts vs the comic pages' },
    { title: 'Verify', detail: 'try to refute each discrepancy' },
    { title: 'Edit', detail: 'minimal edits to copies of the docs, change log' },
    { title: 'Review', detail: 'diff review: accuracy, minimality, voice, no premise leak' },
    { title: 'Fix', detail: 'apply review notes' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const T = '/home/user/kyoko-agent/taylor'
const D = `${T}/docs`
const W = `${S}/docs_work`

const CTX = `
## Context
Taylor is the user's own original adult comic character (21). The user wrote three documents and has now said: "You can edit any discrepancies in my docs."
- ID = ${UP}/cce26d6f-Taylor_ID.txt: "TAYLOR RAE BOYD, COMPLETE SELF DOCUMENT", loaded word for word as the live AI character's identity. It must NEVER contain the hidden premise of the canon pack (the parasite/infection story, stages, anything she "can't know"): its §5-B and §7 keep her ignorant of her own makings on purpose. Do not add anything from the canon pack to ID that she must not know.
- CANON = ${UP}/abacf999-Taylor_Canon_pack_v4.txt: the comic's creative canon (hidden premise, stages, image-audit checklist).
- SPEC = ${UP}/f394aab0-Project_Build_Spec_Taylor.txt: the build spec for her Android runtime.
GROUND TRUTH, in this order: (1) the user's explicit decisions; (2) the original comic images; (3) the documents.
- The user's decisions: ${S}/taylor/fix14/DECISIONS.md (sections H, I and especially K, all from the user), ${T}/QUESTIONS.md (answers marked Answered), the design spec ${S}/taylor/fix14/taylor_spec_before_v14.md (its "user correction" items and section 0). Key ones: T-shirt tan (short-sleeve crop tee) + denim-shorts tan, NOT a sports-bra tan; the navel jewellery is the red gem belly-button piercing exactly as in the originals (look at it: say what it physically is); NEW: a horizontal silver barbell through each nipple (the nipples show through the shirt as the biggest bump with a smaller ball bump each side); band-aid on HER LEFT knee, not the thigh; hair exactly as in the original images (no darker crown; do not change hair colour wording beyond removing what the originals contradict); bare hands fully tan (no glove tan); no fang; no backpack and no choker in the turnaround (story stages may still mention them: a story-stage mention is NOT a discrepancy).
- The original comic images: ${UP}/9a2d88df-image.jpg (p1), 33a7fbe2-image.jpg (p2), f0e82b9e-image.png (p3) and the user's close-ups cut from them: 12798f63, e588cf40, 7570699c, 3401617f, dbcb6747, eb06e4b5, 682ff3a1, c59e6b45, 6df88b20, e0ecdde0, 54c7567f (all in ${UP}/, .png or .jpg). NEVER open cb07da2d. Crops of the nipple piercings: ${S}/taylor/nip/.
- PENDING: freckle distribution on the body (and any freckle wording) is being researched right now: do NOT edit freckle wording; list freckle discrepancies separately as "pending research".
- Story stages in CANON (eyes changing at infection, visor knocked back then backward, choker at stage 3, flip-flops retired at stage 4, clothes cut) are the story, not discrepancies, unless they contradict a user decision about her constant features.
Write scratch files only in ${W}/ (create it). Never commit anything (the repo is public).`

const FINDS = { type: 'object', properties: {
  items: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, doc: { type: 'string', enum: ['ID', 'CANON', 'SPEC'] }, location: { type: 'string', description: 'section and line number(s)' },
    quote: { type: 'string', description: 'the exact current text' }, conflicts_with: { type: 'string', description: 'which decision, image (file + region) or other doc line' },
    proposed: { type: 'string', description: 'the minimal replacement text, in the doc voice' }, kind: { type: 'string', enum: ['fix', 'pending-research', 'question-for-user'] } },
    required: ['id', 'doc', 'location', 'quote', 'conflicts_with', 'proposed', 'kind'] } },
  notes: { type: 'string' } },
  required: ['items'] }

const VERD = { type: 'object', properties: {
  verdicts: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, real: { type: 'boolean' }, reason: { type: 'string' }, better_text: { type: 'string' } },
    required: ['id', 'real', 'reason'] } } },
  required: ['verdicts'] }

const LENSES = [
  { key: 'appearance', text: `APPEARANCE. List every physical or visual claim about Taylor in all three documents (hair, eyes, face, freckles, skin, tan lines, body, height and build, jewellery and piercings, clothing, gloves, visor, footwear, band-aid, bike and box, anything she carries) and check each against the user's decisions and against the original images (look at them; crop and zoom with Python in ${W}/). Report every claim that contradicts them, including the audit checklists and image prompts in CANON, and claims that are now incomplete in a way that matters (e.g. "your only jewelry" when she has nipple piercings).` },
  { key: 'cross-reference', text: `CROSS-REFERENCES AND INTERNAL CONSISTENCY. Check every section reference between and within the documents (e.g. SPEC citing "Doc §18" for memory-log entries, §16/§16-B manifest items, §5-A, §7, §17, §19, §20, §21; "§0-§20" vs the assembly note), section numbering, duplicated or contradictory statements inside one document (age, name, places, people, dates, timelines, numbers, version labels), and contradictions between ID, CANON and SPEC on non-appearance facts. Only report real discrepancies (a reference that points to the wrong section, two statements that cannot both be true), with the exact fix.` },
  { key: 'comic-story', text: `STORY FACTS VS THE COMIC PAGES. Read the dialogue, signs and props in the original pages (p1, p2, p3: speech balloons, the shirt lettering, the bike, the box, the setting) and check the documents' story facts against them: her employer and its name, her way of talking in the balloons, the bike and its box, who and what she mentions, the order of events on the pages, her outfit details (crop tee trim colours, shorts type, fly, gloves, visor colour and state, footwear), the eyes per panel. Report only real contradictions between a document and the pages (story stages that come after the pages are not contradictions).` },
]

phase('Find')
const found = await pipeline(LENSES,
  L => agent(`You are a meticulous continuity editor. ${CTX}
Your lens: ${L.text}
Read the three documents in full first. Return each discrepancy with its exact location, the exact current text, what it conflicts with (with evidence: decision text, or image file + pixel region and what you saw), and a minimal replacement in that document's own voice and line style. Mark freckle items kind=pending-research; mark items that need the user to decide (the decisions and the originals do not settle them) kind=question-for-user.`, { label: `find:${L.key}`, phase: 'Find', schema: FINDS }),
  (f, L) => f && f.items.length ? agent(`You are a skeptical second editor. ${CTX}
Try to REFUTE each discrepancy below: is the quoted text really in the document at that place, does it really contradict the decision or the image (look at the image yourself), is it maybe a story-stage statement, would the proposed text be wrong or introduce a new error or leak the hidden premise into ID? For each, say real true/false with the reason, and give better replacement text if the proposal is off.
Discrepancies (${L.key}): ${JSON.stringify(f.items).slice(0, 20000)}`, { label: `verify:${L.key}`, phase: 'Verify', schema: VERD }).then(v => ({ lens: L.key, items: f.items, verdicts: v ? v.verdicts : [] })) : { lens: L.key, items: [], verdicts: [] })

const all = found.filter(Boolean)
const confirmed = all.flatMap(g => g.items.map(it => ({ ...it, lens: g.lens, verdict: (g.verdicts || []).find(v => v.id === it.id) })))
  .filter(it => it.verdict && it.verdict.real)
const dropped = all.flatMap(g => g.items.filter(it => !((g.verdicts || []).find(v => v.id === it.id) || {}).real).map(it => ({ id: it.id, lens: g.lens, quote: it.quote, why: ((g.verdicts || []).find(v => v.id === it.id) || {}).reason || 'not verified' })))
log(`${confirmed.length} discrepancies confirmed, ${dropped.length} refuted or unverified`)

phase('Edit')
const edit = await agent(`You edit the user's documents. ${CTX}
Make corrected copies: ${D}/Taylor_ID.txt (from ID), ${D}/Taylor_Canon_pack.txt (from CANON), ${D}/Project_Build_Spec_Taylor.txt (from SPEC). Copy each original byte for byte first, then apply ONLY these confirmed discrepancies of kind "fix" (use the verifier's better_text where given), each as a minimal edit in the document's own voice, keeping its line width (wrap like the surrounding lines), punctuation style and formatting. Do not rewrite, improve, reorder or "tidy" anything else. Do not invent backstory (for the nipple piercings, state the fact plainly in the appearance lines; no new memories). Do not apply pending-research or question-for-user items.
Confirmed: ${JSON.stringify(confirmed).slice(0, 40000)}
Then write ${D}/CHANGES.md: for each document, every edit as location, before, after, reason (one line each, plain English); then a list of the pending-research items and the questions for the user; then the refuted candidates in one short list (${JSON.stringify(dropped).slice(0, 6000)}).
Verify with diff (diff -u original copy) that nothing else changed; save the diffs to ${W}/diffs/. Return the diff summary.`, { label: 'edit', phase: 'Edit' })

phase('Review')
const review = await agent(`You review edits to the user's documents. ${CTX}
Compare ${D}/Taylor_ID.txt, ${D}/Taylor_Canon_pack.txt, ${D}/Project_Build_Spec_Taylor.txt with the originals (diff -u) and read ${D}/CHANGES.md. Check every hunk: is it accurate against the decisions and the original images (look), minimal, in the document's voice and line style, free of collateral changes, and (for Taylor_ID.txt) free of anything from the hidden premise? Is anything the decisions require still unfixed in any document (search all three for: sports bra, thigh, band-aid, crown, platinum, stud, only jewel, barbell, ring, glove, tan)? Report each problem with the exact fix, or say the edits are clean.`, { label: 'review', phase: 'Review' })

phase('Fix')
const fixed = await agent(`Apply the reviewer's notes to the corrected documents. ${CTX}
Reviewer: ${String(review).slice(0, 14000)}
Check each note yourself, fix the real ones in ${D}/ (keep edits minimal and in voice), update ${D}/CHANGES.md, re-run the diffs against the originals, and confirm nothing else changed. Return CHANGES.md in full.`, { label: 'fix', phase: 'Fix' })
return { confirmed: confirmed.length, dropped: dropped.length, changes: fixed }