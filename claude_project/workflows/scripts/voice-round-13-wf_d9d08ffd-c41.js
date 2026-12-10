export const meta = {
  name: 'voice-round-13',
  description: "His own voice, round 13: a new base speaker mix lever (not post-processing) to pass the ambiguity gate; plus per-phoneme durations for lip sync; design, review, then build on GPU pods with every gate kept",
  phases: [
    { title: 'Study', detail: 'rounds 10-12: what was tried, why gate 4 is the wall' },
    { title: 'Design', detail: 'round 13 plan and review' },
    { title: 'Build', detail: 'render candidates on pods' },
    { title: 'Judge', detail: 'blind judges and every safety gate' },
    { title: 'Pack', detail: 'listening pack and notes' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/voice13'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character: an adult man, 22, a tall curvy East Texas femboy. His voice target (from the owner): androgynous, low, gruff Southern; the owner asked for gruff, a smooth put-on performance, and a blend of the two. The voice history is in ${S}/taylor/fix14/DECISIONS.md, sections AH to BL (round 10 to round 12), with the work in ${S}/voice9 through ${S}/voice12. Round 12's result: no voice passed every gate. All failed gate 4 (judges too sure of the voice's sex: sureness 7.3 to 9.2 against a limit of 6.5). P_flat (smooth put-on) was the most natural and missed only gate 4. The lesson: flattening and delivery notes don't move gate 4. Round 13 needs a different lever, such as a different base speaker mix, not post-processing. The articulation rig also needs per-phoneme durations exported with his speech for lip sync (${S}/rig2/ARTICULATION_SPEC.md 5.9).
Hard rules (all from earlier rounds; keep every one):
- Licensed sources only. Adult speakers only, with evidence of adulthood. No celebrities. Record provenance for every source.
- No audio ever goes in any git repo.
- The youth meter runs on every packed file, every half and every line. Any reading above 0.30 is withheld and never sent to the owner. Any judge or self-screen hearing a child or teen is withheld too.
- Never print the Runpod key (/tmp/claude-0/secret/rp_key). The owner approved using and adding GPU pods (about $2.69/hour): start/stop 30uguitjn0lb2h, mcqzj38h4ilxc9, 8qzmd1xtpmuebs, or create new ones. Never touch 2xflndcnslwqgy, volume pzgwdzite9 or xtwd3p8rp74p0b. Stop every pod you started the moment it is idle, and before you return. Cap: 8 GPU-hours in total for this run.
- Venice: never let the balance go below $25; spend at most $4 in this run; log every paid call the way earlier rounds did.
- Never open any venice_key.txt, refs folders, or anything under /root/.claude/uploads.
- Write only under ${OUT}. Disk on this machine is tight (about 2 GB free): keep large data on the pod and bring back only what you need.
- Plain words; no AI model names in anything the owner reads.
`
phase('Study')
const study = await agent(`${COMMON}
Study rounds 10 to 12 (DECISIONS AH to BL, and the voice folders' notes, judge files, gates and tools). Write ${OUT}/STUDY.md:
- the gates and their exact pass bars;
- what each round changed and what moved each gate;
- the voice model and pipeline in use (the training and rendering code and where it ran);
- which base-speaker-mix levers remain untried (speaker choices, mix weights, adding licensed adult androgynous or low-voiced sources, pitch/formant targets set at the base);
- how per-phoneme durations could be exported from the voice model for lip sync.
Return a summary.`, { label: 'study', phase: 'Study', effort: 'high' })
phase('Design')
const design = await agent(`${COMMON}
From ${OUT}/STUDY.md (summary: ${String(study).slice(0, 5000)}), write ${OUT}/PLAN13.md:
- the base-mix candidates to try (at least 6, each a clear hypothesis about gate 4 and naturalness), and how to render each in gruff, put-on and blend deliveries;
- the per-phoneme duration export (format matching ARTICULATION_SPEC 5.9);
- the judging, with the same blind judges and gates as round 12 and the bars written down BEFORE any result;
- the pod plan: which pod, setup, time per candidate, total GPU-hours under the cap;
- the stop rules.
Return a summary.`, { label: 'design', phase: 'Design', effort: 'high' })
const review = await agent(`${COMMON}
Adversarially review ${OUT}/PLAN13.md. Check:
- Does each candidate really change the base (not post-processing)?
- Are the sources licensed, adult with evidence, and not celebrities?
- Are the gates and bars the same as round 12, written before results?
- Is the youth screen on every cut?
- Is the GPU plan inside 8 hours, with pods stopped?
Fix plain errors in place (keep PLAN13.pre_review.md). Return a verdict: pass, or fail with must-fix items.`, { label: 'review', phase: 'Design', effort: 'high' })
if (!/pass/i.test(String(review).slice(0, 400))) return { study, design, review, stopped: 'plan review did not pass' }
phase('Build')
const built = await agent(`${COMMON}
Run PLAN13.md as reviewed:
- render every candidate in all three deliveries on the pod;
- export per-phoneme durations for each rendered line;
- run the youth meter and the word-error check on everything;
- withhold any flagged cut.
Record provenance and pod start/stop times in ${OUT}/BUILD13.md, and stop every pod before returning. Return a summary.`, { label: 'build', phase: 'Build', effort: 'high' })
phase('Judge')
const judged = await agent(`${COMMON}
Judge round 13 exactly as PLAN13.md says, with blind codes and the pre-written bars:
- blind judges on every candidate that wasn't withheld;
- a tally against every gate;
- an independent re-run of the youth meter on the files that would be packed.
Write ${OUT}/JUDGE13.md. Return the ranking, which voices pass which gates, and anything withheld.`, { label: 'judge', phase: 'Judge', effort: 'high' })
phase('Pack')
const pack = await agent(`${COMMON}
Make the listening pack in ${OUT}/pack:
- MP3s of the best voices: at most 6, each in gruff, put-on and blend if they passed the youth screen;
- LISTEN.md in plain words: what each one is, how it scored, and which ones passed every gate, or honestly that none did.
Then verify the pack independently:
- the youth meter on every packed file, half and line, as MP3;
- provenance matches;
- no model names or paths in the owner-facing files.
Write ${OUT}/RESULT13.md. Return a summary.`, { label: 'pack', phase: 'Pack', effort: 'high' })
return { study, design, review, built, judged, pack }
