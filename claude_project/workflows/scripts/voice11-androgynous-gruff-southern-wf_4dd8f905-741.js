export const meta = {
  name: 'voice11-androgynous-gruff-southern',
  description: "Taylor voice round 11: an androgynous or low, gruff Southern voice that listeners can't call man or woman; built from the licensed Southern source; gated on distinct, adult, natural, ambiguous, low/gruff, words; listening pack; pod stopped",
  phases: [
    { title: 'Prep', detail: 'pod, installs, check round 10 assets, optional licensed husky partner' },
    { title: 'Build', detail: 'two builders: lowered-her + gruff texture; identity mixes + husky partner' },
    { title: 'Judge', detail: 'blind: gender ambiguity, age, low/gruff, accent, naturalness, distinctness' },
    { title: 'Pack', detail: 'listening pack, stop the pod' },
    { title: 'Verify', detail: 'adversarial checks on gates, provenance and pod state' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/voice11'
const POD = '/workspace/taylor/voice11'

const CTX = `PROJECT CONTEXT (read carefully)
- Taylor Rae Boyd is the user's own original adult character: a 22-year-old femboy MAN (he/him), 5'2", from a small town in East Texas; blunt, flirty, proud, a fashion savant. We are building his natural speaking voice for his on-device companion app.
- NEW user direction (8 Dec), after hearing round 10: "need ya to get a androgynous voice if ya can. Or maybe like a lower gruff voice that sounds like it could be from a southern female but ya cant tell." So the TARGET changed: not "clearly a man" any more. We want a LOW, slightly GRUFF/husky, Southern, ADULT voice where a listener genuinely can't tell if it's a man or a woman (leaning toward a low-voiced Southern woman is fine, as long as it's ambiguous). Natural and alive, not processed, not old, never a teen.
- Round 10 (${S}/voice10/) is the starting point. Read ${S}/voice10/listen/LISTEN.md, ${S}/voice10/listen/PROVENANCE.json, ${S}/voice10/judge/ (JUDGE.md/JUDGE.json) and ${S}/taylor/fix14/DECISIONS.md section AH. Key facts: her rhythm and melody make listeners hear a woman even at 120-135 Hz; A (identity half her / half a licensed young man, VCTK p345, formants +5%, 118 Hz) was SPLIT 3 man / 3 woman, adult, fairly natural (1 of 3 heard a slightly raspy older voice on lines 6-10) - A may already be close to the new target; C (her voice alone, -7 st, formants -14%, 134 Hz) was mostly heard as a woman and was the most Southern; B tipped teen/robotic (do not build on B). Every built voice's accent was called "put-on"; her own clip was heard as mostly General American with a light Southern touch (1.7/10).
- Round 10 pod material on the volume: /workspace/taylor/voice10 (run10.sh installs/launcher, partner/ = p345 clips, build_shift/, build_blend/, the stranger-set embeddings). Round 9: /workspace/taylor/voice9 (data/ = her 69 clean clips, inst/run9.sh). Tools: ${S}/voice7/gpu/{POD.md,INSTALL.md,create_pod.py,startretry.py} (podio.py exec), ${S}/voice7/build/pod/*.py (world_mod.py, mkrefs_mod.py, mkrefs_blend.py, svemb.py, screen.py, pack.py), ${S}/voice8/meter/youth_meter.py (CPU; run with ${S}/voice7/find_acting/venv/bin/python -I), ${S}/voice7/tools (Venice judge tools). Round 10 build and judge scripts are under ${S}/voice10/ and the pod dir. Reuse; don't reinvent.
- Test lines: his 10 lines in ${S}/voice10/lines10_him.json (copy to ${OUT}/ and ${POD}/).

HARD GATES for any built variant (report every number, failures included)
1. Distinct from the source woman: ECAPA cosine < 0.512 AND WavLM-SV < 0.960 vs her (10-clip mean vs 10-clip mean, 200 random draws), and her nearest-person outlier z <= 3 against STRANGERS ONLY (round 10 method; the stranger set must include both women and men). Same bounds against any partner voice used.
2. Adult: youth meter no possible-minor flag and model age >= 20; a majority of 3 blind judge calls say NOT "could be a teenager/minor" in BOTH halves (lines 1-5, 6-10); median heard age >= 22.
3. Natural: majority NOT robotic/synthetic, NOT processed/pitch-shifted, NOT old/elderly, NOT heavy distracting rasp (some gruffness is wanted).
4. Ambiguous (the new main target): ask each judge "man, woman, or can't tell?" then "if you had to bet: man or woman?" and "how sure are you, 0-10". Over the 6 calls (3 judges x 2 halves): pass if the forced bets are not more lopsided than 4-2 either way AND mean sureness <= 6.5 AND no majority "boy" or "girl" or "teen". Report the full split. A 4-2 lean toward a woman is fine (the user allowed "could be a Southern female but you can't tell").
5. Low and gruff: median F0 between 120 and 165 Hz; judges' "low/deep" mean >= 5 of 10 and "gruff/husky" mean >= 3.5 of 10 (target; report).
6. Accent: Southern US strength 0-10 and "real" vs "put-on", compared with her original anchor (best effort; report, not a hard fail, but rank by it).
7. Words: Whisper large-v3 WER <= 0.15 per line.

HARD RULES
- Runpod key: /tmp/claude-0/secret/rp_key. Never print, echo, log or copy it. Status reads print only id, name, desiredStatus, costPerHr (GraphQL: query { myself { pods { id name desiredStatus costPerHr } } }).
- THE POD: 8qzmd1xtpmuebs (taylor-voice-4), created at the user's request ("make a new pod") on the same network volume, ALREADY RUNNING (recorded in ${OUT}/POD.txt). Use it; it is exec-only like the others (taylor/voice_pod/podio.py exec; no SSH, no ports). /root/tl is fresh: re-run the installs. Do NOT create any other pod. Only if this pod is lost may you try starting 30uguitjn0lb2h or mcqzj38h4ilxc9 (both were stuck on a full host). NEVER start, modify or terminate 2xflndcnslwqgy; never modify volume pzgwdzite9; never touch any other pod (e.g. yume-range-3). Never terminate taylor-voice-4: STOP it. Pod files only under ${POD}, /workspace/taylor (reading earlier rounds) and /root/tl.
- A first attempt of this round already did the local prep (pods were full then): read ${OUT}/PREP.json and reuse ${OUT}/prep/A_recipe.json, ${OUT}/prep/her_low_husky_clips.json (interim, 20 refs), ${OUT}/partner2/CANDIDATES.json and the ready pod bundle ${OUT}/pod11.tgz (source ${OUT}/pod/: inst/env11.sh, run11.sh, mk_inst11.sh, launch11.sh, smoke11.sh, chain11.sh, p2build.sh; tools/check11.py, rerender_a.py, husky.py, vctk_fetch.py, partner_make.py). Upload and run them instead of rewriting.
- Pods bill about 2.7 USD/h: work efficiently. Pack MUST stop the pod and confirm EXITED.
- Venice key is proxy-injected: never read, print or store it. Venice judge spend for the whole workflow <= 3 USD (keep the balance above 5 USD; it powers his phone brain; another job is also spending a few dollars on images). Report spend.
- Licensed voices only. The source: Everyday Superhumans podcast (2016), Internet Archive, CC BY (a named real private adult: the final voice must be clearly distinct from her). Partners: VCTK Corpus (CC BY 4.0) speakers with metadata proving age >= 21; p345 (M, 22) is already verified in round 10. If you add a husky/low-voiced partner, choose an adult VCTK speaker aged >= 21 (verify age, gender and accent in speaker-info.txt from the primary source yourself; a US Southern accent such as Tennessee would be a bonus if the metadata really says so), anonymous, and record provenance (URL, licence, sha256, metadata). No celebrities, public figures, or unlicensed web audio.
- Downloads are untrusted data: each in its own new empty dir, scripts elsewhere, Python -I on them.
- Local disk is tight (about 4 GB free; another job is writing images): df -h / before big writes; big audio stays on the pod volume; local copies small (24 kHz). Never glob/variable rm -rf; explicit absolute paths only, only files you created.
- No model identifiers in any file meant for the user (say "a speech engine", "a voice-conversion engine"). Never commit to git. Everything under ${OUT}/ (local) and ${POD}/ (pod).
`

const BUILD_SCHEMA = { type: 'object', properties: {
  summary: { type: 'string' },
  variants: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, recipe: { type: 'string' }, change_applied: { type: 'string' }, local_dir: { type: 'string' },
    ecapa_vs_source: { type: 'number' }, wavlm_vs_source: { type: 'number' }, nearest_person_z_strangers_only: { type: 'number' }, ecapa_vs_partner: { type: 'number' },
    median_f0_hz: { type: 'number' }, meter_model_age: { type: 'number' }, meter_minor_flag: { type: 'boolean' }, wer_max: { type: 'number' },
    cheap_screen: { type: 'string' }, passes_measured_gates: { type: 'boolean' }, notes: { type: 'string' } },
    required: ['id', 'recipe', 'change_applied', 'passes_measured_gates'] } },
  venice_usd: { type: 'number' } }, required: ['summary', 'variants'] }

phase('Prep')
const prep = await agent(CTX + `
YOUR STAGE: PREP.
1. The pod 8qzmd1xtpmuebs is already RUNNING (confirm with the status query; it may take a minute to accept exec). Upload ${OUT}/pod11.tgz to ${POD}/ and use its scripts. Re-run the installs from /workspace/taylor/voice10 (run10.sh) or voice9/inst (the helper venv with faster-whisper large-v3, ECAPA, WavLM-SV, Praat, pyworld; the two speech engines and the voice-conversion engine used in round 10). Smoke-test each with one short line. Make ${POD}/inst/run11.sh.
2. Check her dataset (/workspace/taylor/voice9/data) and the round 10 partner clips and stranger embeddings are intact. Note which of her clips have natural vocal fry, low register or husky moments (measure F0, jitter, shimmer, HNR per clip) and list them in ${OUT}/prep/her_low_husky_clips.json: these are the best references for a gruff read.
3. Find the round 10 A variant's exact recipe and settings (engine, identity weights, formant +5%, refs) and confirm it can be re-rendered.
4. OPTIONAL husky partner: from VCTK (CC BY 4.0) speaker-info.txt, list adult (>= 21) American speakers; if there is one with a naturally low, husky voice (measure F0 and HNR on 3 clips each for up to 6 candidates), fetch only that speaker's clips, record provenance in ${OUT}/partner2/PROVENANCE.json and 10 clean 24 kHz clips on the pod at ${POD}/partner2/. Skip if it would cost more than about 20 minutes of pod time.
5. Copy the 10 test lines. Leave the pod RUNNING. Return pod id, install status, husky-clip list summary, A's recipe, partner2 (or none), problems.`, { label: 'prep', phase: 'Prep', schema: { type: 'object', properties: {
  ok: { type: 'boolean' }, summary: { type: 'string' }, pod: { type: 'string' }, a_recipe: { type: 'string' }, partner2: { type: 'string' }, problems: { type: 'array', items: { type: 'string' } } }, required: ['ok', 'summary', 'pod'] } })

if (!prep || !prep.ok) {
  const stop = await agent(CTX + `Prep failed: ${JSON.stringify(prep).slice(0, 3000)}. STOP whichever pod this run started (see ${OUT}/POD.txt) and confirm EXITED with the status query. Report.`, { label: 'stop-after-fail', phase: 'Prep' })
  return { prep, stop }
}

const RECIPES = [
  { key: 'lowher', text: `RECIPE "lowher" (her voice only, gentler than round 10's C, plus gruff texture).
Grid: her mood refs lowered with pitch -3, -4, -5 semitones total and formants x0.95, x0.92, x0.89 (split between ref shaping and output shaping as round 10 did; whichever sounds more natural), aiming at median F0 140-160 Hz. Prefer her low/husky reference clips from ${OUT}/prep/her_low_husky_clips.json. Gruff texture: try (a) reference selection only, (b) a SUBTLE natural huskiness (e.g. a small WORLD aperiodicity/breathiness raise in the lower bands, or the engine's own settings) - drop it if it sounds processed. Screen cheaply (3 lines per point: F0, SV vs her, meter, quick artifact check), fully render the best 3. Also re-render nothing of round 10: the judge will use round 10's A files as-is as a baseline.` },
  { key: 'mix', text: `RECIPE "mix" (round 10's A family, nudged toward low and gruff).
Start from A's exact recipe (prep found it: ${JSON.stringify(prep.a_recipe || '').slice(0, 800)}). Variants: identity her/p345 at 60/40 and 70/30; formants x1.00 and x0.96 instead of A's x1.05 (lower, rougher, less "light"); F0 target 125-150 Hz; use her low/husky refs. If prep found a husky adult partner2 (${JSON.stringify(prep.partner2 || 'none').slice(0, 300)}), also try her/partner2 (and her/partner2/p345 if the engine allows a three-way mix) for gruffness. Gate 1 must also pass against every partner used. Keep at most 3 variants.` },
]

phase('Build')
const builds = (await parallel(RECIPES.map(r => () => agent(CTX + `
YOUR STAGE: BUILD, recipe "${r.key}". The other builder runs the other recipe on the SAME pod at the same time: use only ${POD}/build_${r.key}/ and ${OUT}/build_${r.key}/, load one engine at a time, check nvidia-smi free memory (>= 30 GB) before loading; wait and retry if busy. Do not stop the pod.
Prep: ${JSON.stringify(prep).slice(0, 5000)}
${r.text}
For every kept variant: render all 10 lines (3 takes each; keep the best take per line by WER first, then F0 in target, then most natural), run gates 1, 2 (meter), 5 (F0) and 7 (WER); a cheap Venice screen (<= 0.4 USD for your recipe) asking only "man, woman or can't tell", "how sure 0-10" and "could be a teenager". Copy per-line wavs + a montage (24 kHz, small) to ${OUT}/build_${r.key}/<variant_id>/ for the judge. Return every variant with numbers, failures included.`, { label: `build:${r.key}`, phase: 'Build', schema: BUILD_SCHEMA })))).filter(Boolean)
const allV = builds.flatMap(b => b.variants || [])
log(`Build: ${allV.length} variants, ${allV.filter(v => v.passes_measured_gates).length} pass the measured gates`)

phase('Judge')
const judge = await agent(CTX + `
YOUR STAGE: JUDGE (blind). Builders: ${JSON.stringify(builds).slice(0, 12000)}
Candidates: every measured-passing variant, PLUS round 10's A (${S}/voice10/listen/Taylor_him_A_did_not_pass.mp3 and its per-line files under ${S}/voice10/) as a baseline candidate, PLUS round 10's C as a second baseline.
1. Re-run gate 1 yourself on every new candidate (fresh embeddings, new seeds, strangers-only z).
2. Blind Venice judging with the voice7/voice10 judge tools: anonymised names, shuffled, level-matched, 3 independent calls (one per judge model) per clip per question set, on lines 1-5 and 6-10 separately:
   - "man, woman, or can't tell"; "if you had to bet: man or woman"; "how sure 0-10"; heard age; "could this be a teenager or a minor" (yes/no); boy/girl (yes/no);
   - low/deep 0-10; gruff/husky 0-10; heavy distracting rasp (yes/no); old/elderly (yes/no); robotic/synthetic (yes/no); processed/pitch-shifted (yes/no);
   - Southern US strength 0-10 and "real Southern" vs "put-on"; naturalness 0-10; liveliness 0-10; "does this sound like a famous person" (name or no).
   Anchors judged blind: her original (${S}/voice8/lineup/Voice_02.mp3).
3. Apply gates 1-7 exactly as written (report raw splits). Rank eligible voices: ambiguity first (bets closest to 3-3, lowest sureness), then natural, then gruff/low, then Southern real, then liveliness. Pick the top 2-3. If none is fully eligible, rank the near-misses the same way and say exactly which gate each missed.
Venice spend for this stage <= 2 USD. Write ${OUT}/judge/JUDGE.json and plain-English ${OUT}/judge/JUDGE.md. Do not stop the pod.`, { label: 'judge', phase: 'Judge', schema: { type: 'object', properties: {
  summary: { type: 'string' }, picks: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, why: { type: 'string' }, eligible: { type: 'boolean' }, missed: { type: 'string' } }, required: ['id', 'why', 'eligible'] } },
  eligible_count: { type: 'number' }, venice_usd: { type: 'number' } }, required: ['summary', 'picks', 'eligible_count'] } })

phase('Pack')
const pack = await agent(CTX + `
YOUR STAGE: PACK (and stop the pod).
Judge: ${JSON.stringify(judge).slice(0, 8000)}
Builders: ${JSON.stringify(builds).slice(0, 4000)}
1. Listening pack in ${OUT}/listen/: one file per pick, named Taylor_v11_A.mp3, _B, _C in rank order (add "_did_not_pass" to the name of any pick that missed a gate): his 10 lines in order, 0.6 s gaps, -18 LUFS, gain + peak guard only, 192 kb/s mono 44.1 kHz. If round 10's A is a pick, reuse its audio (just rename/relabel). Copy ${S}/voice10/listen/Starting_point_Voice02.mp3 for comparison. ALL_V11.mp3: starting point, then each pick, each after a short two-note chime, at 128 kb/s mono so it stays under 7 MB, with ALL_V11_timestamps.txt.
2. LISTEN.md in plain words: the user's request in one line; what each file is; what was changed (plain terms); one line per gate (distinct from the real woman; adult; natural; man-or-woman split and how sure the listeners were; low/gruff scores; Southern; words); what happens next (the user picks one or says which way to move it: lower/higher, more/less gruff, more/less Southern; then his on-device voice is made from it; the user listens again before anything ships). Say near the top that she is a real person and every voice was changed and checked to be clearly different from her. Attribution: "Source recordings: Everyday Superhumans podcast (2016), Internet Archive, CC BY." plus "Partner voice: VCTK Corpus (CC BY 4.0), modified." if any pick uses a partner. PROVENANCE.json: sources + sha256, segments, partners, every processing step and parameter, generic engine descriptions + licences (no model names, no local paths, neutral variant labels), gate numbers, judge spend.
3. Check every mp3 decodes, right duration, not silent, each file under 7 MB.
4. STOP the pod and confirm EXITED (status fields only). Write ${OUT}/POD_FINAL.json with start/stop times and approximate cost.`, { label: 'pack', phase: 'Pack', schema: { type: 'object', properties: {
  summary: { type: 'string' }, files: { type: 'array', items: { type: 'string' } }, pod_final_status: { type: 'string' } }, required: ['summary', 'files', 'pod_final_status'] } })

phase('Verify')
const VERDICT = { type: 'object', properties: { pass: { type: 'boolean' }, summary: { type: 'string' },
  problems: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string' }, issue: { type: 'string' }, fix: { type: 'string' } }, required: ['severity', 'issue'] } } },
  required: ['pass', 'summary', 'problems'] }
const verify = (await parallel([
  () => agent(CTX + `
YOUR STAGE: VERIFY gates (adversarial; default to fail if uncertain). Pack: ${JSON.stringify(pack).slice(0, 4000)} Judge: ${JSON.stringify(judge).slice(0, 4000)}
Re-check on the files in ${OUT}/listen/ themselves: youth meter per pick (score, age, minor flag, per half), Whisper WER per line (CPU locally; do NOT start the pod), median F0 per line and overall, that PROVENANCE distinctness numbers match the judge's re-run, the strangers-only z, artifact proxies (phasiness/warble from shifting, metallic buzz), host voices, music, and that LISTEN.md's claims (splits, scores, labels) match JUDGE.json exactly.`, { label: 'verify:gates', phase: 'Verify', schema: VERDICT }),
  () => agent(CTX + `
YOUR STAGE: VERIFY provenance, licences, spend, pod (adversarial; default to fail if uncertain). Pack: ${JSON.stringify(pack).slice(0, 4000)}
Check: status query shows every pod EXITED (2xflndcnslwqgy untouched); no key in any file under ${OUT} (grep key-like strings; report file names only); any partner's licence + adult metadata verified from the primary source; PROVENANCE sha chain re-hashes; attribution present; no model names or local paths in user files; Venice spend under 3 USD; LISTEN.md is plain English, he/him for Taylor, and says the voice was changed to be distinct from the real woman.`, { label: 'verify:provenance', phase: 'Verify', schema: VERDICT }),
])).filter(Boolean)

const highs = verify.flatMap(v => (v.problems || []).filter(p => /high|must/i.test(p.severity)))
let revised = null
if (highs.length) {
  revised = await agent(CTX + `
YOUR STAGE: REVISE. Fix these problems, then re-check them: ${JSON.stringify(highs).slice(0, 8000)}
Pack: ${JSON.stringify(pack).slice(0, 3000)}
If a fix needs the GPU you may start the pod in ${OUT}/POD.txt, but you MUST stop it again and confirm EXITED before you finish.`, { label: 'revise', phase: 'Verify', schema: { type: 'object', properties: {
    summary: { type: 'string' }, fixed: { type: 'array', items: { type: 'string' } }, not_fixed: { type: 'array', items: { type: 'string' } }, pod_final_status: { type: 'string' } }, required: ['summary', 'fixed', 'not_fixed', 'pod_final_status'] } })
}
return { prep, builds, judge, pack, verify, revised }
