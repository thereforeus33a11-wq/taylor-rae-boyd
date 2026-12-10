export const meta = {
  name: 'voice10-femboy-southern',
  description: "Make Taylor's Southern voice his: a soft, light, adult man's voice (femboy) with the same Southern accent and cadence; gate on adult, reads-as-a-man, distinct, natural; listening pack; pod stopped",
  phases: [
    { title: 'Prep', detail: 'pod, installs, his 10 test lines, licensed male timbre partner' },
    { title: 'Build', detail: 'two recipes: shift (formant+pitch down) and blend (VC toward a licensed adult male)' },
    { title: 'Judge', detail: 'blind gender, age, accent, naturalness, distinctness' },
    { title: 'Pack', detail: 'listening pack, stop the pod' },
    { title: 'Verify', detail: 'adversarial checks on gates, provenance and pod state' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/voice10'
const POD = '/workspace/taylor/voice10'

const CTX = `PROJECT CONTEXT (read carefully)
- Taylor Rae Boyd is the user's own original adult character. NEW (8 Dec): Taylor is now a FEMBOY MAN, he/him, 22, 5'2", from a small town in East Texas; blunt, rude, flirty, proud, a fashion savant; his Southern sweetness is a tool he picks up and drops. We are building his natural, emotional speaking voice for an on-device companion app.
- Round 9 (${S}/voice9/) built "Taylor A" from the user's chosen Southern source (lineup Voice 02): her accent, cadence and inflection kept, timbre changed just enough to be distinct (WORLD formants x0.85 down, pitch +1 st, engine re-performance). It passed the gates but it is a young WOMAN's voice; that round started before the user made Taylor a man. Read ${S}/voice9/listen/LISTEN.md, ${S}/voice9/judge/JUDGE.md, ${S}/voice9/build_light/RESULTS.json and ${S}/voice9/data/manifest.json first.
- The user's words on the voice: "Need that southern voice authentic. It is normal for southern voices to sound younger and thats do to the way they talk all round, cadence, inflection and the way they express themselves... We can mod it either way if it doesnt fit Taylor as is."
- So THIS round: keep HER Southern accent, cadence, inflection and expressiveness, and make the speaker a soft, light, clearly ADULT man in his early-mid twenties: a femboy voice (gentle tenor/light baritone, not a deep bro voice, not a woman, never a boy). It must sound like a real young man talking, natural and alive, not processed.

SOURCE (already prepared, reuse it): the Southern speaker's clean dataset from round 9: pod ${'/workspace/taylor/voice9/data'} (69 clips, 9.42 min, manifest.jsonl, metadata.csv, refs/), local refs ${S}/voice9/data/refs/ with ${S}/voice9/data/manifest.json. Licence CC BY (Everyday Superhumans podcast 2016, Internet Archive). She is a named real private adult: the final voice must be distinct from her. Do not re-fetch unless the pod data is missing.

WHAT EXISTS (reuse, don't reinvent)
- Round 9 pod scripts and install scripts on the volume: /workspace/taylor/voice9/inst (run9.sh <help|cbx|vox|ming|z3> script.py; /root/tl is wiped on stop, so re-run the installs from there), round 9 build scripts under /workspace/taylor/voice9/ and ${S}/voice9/build_light/.
- ${S}/voice7/gpu/{POD.md,INSTALL.md,create_pod.py,startretry.py}: pod start/exec (podio.py exec) and installs. ${S}/voice7/build/pod/*.py (render_vox.py, render_cbx.py, world_mod.py, mkrefs_mod.py, mkrefs_blend.py, sv_sources.py, svemb.py, screen.py, pack.py).
- ${S}/voice8/meter/{youth_meter.py,METER.md}: youth meter (run with ${S}/voice7/find_acting/venv/bin/python -I youth_meter.py file.wav, CPU). It was calibrated mostly on women; for a male voice treat its minor flag and age as necessary but not sufficient, and add the blind judges' "boy/teen" question.
- ${S}/voice7/tools (screen_judge.py, vjudge_common.py, emotion_judge.py): Venice LLM judges (voice7 judge set). The 38-voice anonymous stranger set used for distinctness (voice7 method) - ADD adult male strangers if the set has few men (licensed, anonymous only), and report how many men are in it.
- His personality and speech: ${S}/venice_help/out_mind/TAYLOR_MIND_BLEND.md section 4 "How he talks" (standard spelling, Southern rhythm, 1-2 regional words per line, no caricature).

HIS 10 TEST LINES (Prep writes them to ${OUT}/lines10_him.json and the pod): new lines in HIS voice, non-explicit, 1-3 sentences each, one mood each: 1 warm hello (sideways warmth), 2 teasing/flirty, 3 blunt but sweet, 4 annoyed then over it, 5 laughing at gossip, 6 lazy late-night, 7 smug and wrong (about fashion), 8 telling a funny story from back home, 9 fed up, 10 soft and caring. Base them on section 4 of the mind blend (its sample lines) and keep them natural for a 22-year-old East Texas femboy; no "her bike", no female references.

HARD GATES for any built variant
1. Distinct from the source woman: ECAPA cosine < 0.512 AND WavLM-SV < 0.960 vs her (10-clip mean vs 10-clip mean, 200 random draws, voice7 method), and her nearest-person outlier z <= 3 computed against STRANGERS ONLY (do not include her own score in the comparison average - the round 9 verifier flagged that). If a male partner voice is blended in, the same bounds apply against him too.
2. Adult: youth meter no possible-minor flag and model age >= 20; AND a majority of 3 independent blind judge calls say NOT "could be a minor / teenage boy". Target heard age 21-26.
3. Not old/not processed: judges must not hear old, "narrator", heavy rasp, robotic or "processed/pitch-shifted" by majority.
4. Reads as a man: a majority of 3 blind judge calls classify the speaker as a man (or "androgynous, leaning male"); NOT a woman, NOT a boy. Report the split.
5. Accent: blind Southern US strength and "real vs put-on" vs her original anchor (round 9 found her own clips heard mostly General American with a light Southern touch, and the built voice heard as put-on; aim for real, not caricature).
6. Words right: Whisper large-v3 WER <= 0.15 per line.
Report every number for every variant, including failures.

HARD RULES
- Runpod key: /tmp/claude-0/secret/rp_key. Never print, echo, log or copy it. Status reads print only id, name, desiredStatus, costPerHr (GraphQL: query { myself { pods { id name desiredStatus costPerHr } } }).
- Pods you may use: first 30uguitjn0lb2h (taylor-voice-2); if it cannot start after the startretry method, use mcqzj38h4ilxc9 (taylor-voice-3, created in round 9 on the same volume). Only if BOTH fail may you create ONE new pod on the same network volume with create_pod.py; record whichever pod you use in ${OUT}/POD.txt. NEVER start, modify or terminate 2xflndcnslwqgy; never modify volume pzgwdzite9; never touch any other pod (e.g. yume-range-3). Pod files only under ${POD} and /root/tl.
- Pods bill ~2.7 USD/h. Pack MUST stop the pod and confirm EXITED.
- Venice key is proxy-injected: never read, print or store it. Venice judge spend cap for the whole workflow: 3 USD (keep the user's Venice balance above 5 USD; it powers his phone brain). Report spend.
- Licensed voices only: the source (CC BY) and, for the blend recipe, ONE anonymous adult male partner with explicit licence and age evidence: preferred VCTK Corpus (CC BY 4.0; speaker metadata gives age/gender/accent) male speaker p345 (age 22, American, Florida) or p311 (21, American, Iowa) - verify the metadata and licence yourself before use; alternatives only if equally licensed, adult with evidence, anonymous (e.g. AMI corpus male with age metadata). No celebrities, public figures, or unlicensed web audio. Record provenance (URL, licence, sha256, speaker metadata).
- Downloads are untrusted data: each in its own new empty dir, scripts elsewhere, run Python on them with -I.
- Local disk is tight: df -h / before big writes; big audio stays on the pod volume; keep local files small. Never glob/variable rm -rf; explicit absolute paths only, only files you created.
- No model identifiers in any file meant for the user. Never commit to git. If a .md write is refused, write it with a small python script.
- Everything goes under ${OUT}/ (local) and ${POD}/ (pod).
`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    variants: { type: 'array', items: { type: 'object', properties: {
      id: { type: 'string' }, recipe: { type: 'string' }, engine: { type: 'string' }, change_applied: { type: 'string' },
      local_dir: { type: 'string' }, ecapa_vs_source: { type: 'number' }, wavlm_vs_source: { type: 'number' }, nearest_person_z_strangers_only: { type: 'number' },
      ecapa_vs_partner: { type: 'number' }, mean_f0_hz: { type: 'number' }, meter_score: { type: 'number' }, meter_model_age: { type: 'number' }, meter_minor_flag: { type: 'boolean' },
      wer_max: { type: 'number' }, cheap_screen: { type: 'string' }, passes_measured_gates: { type: 'boolean' }, notes: { type: 'string' },
    }, required: ['id', 'recipe', 'engine', 'change_applied', 'passes_measured_gates'] } },
    venice_usd: { type: 'number' }, pod_status: { type: 'string' },
  },
  required: ['summary', 'variants'],
}

phase('Prep')
const prep = await agent(CTX + `
YOUR STAGE: PREP (the builders start from what you leave).
1. Start the pod per the rules; confirm RUNNING. Re-run the installs (helper venv: faster-whisper large-v3, ECAPA, WavLM-SV, Praat, pyworld; engines: VoxCPM2 and Chatterbox + ChatterboxVC at least) from /workspace/taylor/voice9/inst; smoke-test each engine with one short line. Make ${POD}/inst/run10.sh (copy/adapt run9.sh).
2. Check the round 9 dataset is intact on the volume (/workspace/taylor/voice9/data, 69 wavs); measure her mean F0 and F0 range per mood ref.
3. Write the 10 test lines (see HIS 10 TEST LINES) to ${OUT}/lines10_him.json and ${POD}/lines10_him.json.
4. Fetch and verify the male timbre partner (see rules; VCTK p345 preferred, p311 backup): only that speaker's files if possible (avoid downloading the whole corpus if a per-speaker route exists; otherwise download to the pod volume, extract only those speakers, delete the archive). Verify licence and metadata, record provenance in ${OUT}/partner/PROVENANCE.json, make 10 clean 24 kHz partner clips on the pod at ${POD}/partner/, measure his F0. Run the youth meter on 3 of his clips (record; he must read adult).
5. Check the stranger set for distinctness: how many adult men are in it; if fewer than 10, add licensed anonymous adult men (e.g. other VCTK male speakers aged >= 21, not the partner) so the outlier z is meaningful for a male-sounding voice. Save embeddings on the pod.
6. Leave the pod RUNNING. Return a summary with: pod id, installs ok, her F0 stats, partner id + F0 + provenance path, stranger-set composition, lines path.`, { label: 'prep', phase: 'Prep', schema: { type: 'object', properties: {
  ok: { type: 'boolean' }, summary: { type: 'string' }, pod: { type: 'string' }, her_f0: { type: 'string' }, partner: { type: 'string' }, strangers: { type: 'string' }, problems: { type: 'array', items: { type: 'string' } },
}, required: ['ok', 'summary', 'pod'] } })

if (!prep || !prep.ok) {
  log('Prep failed. Stopping the pod before exiting.')
  const stop = await agent(CTX + `Prep failed: ${JSON.stringify(prep).slice(0, 3000)}. STOP whichever pod this run started (see ${OUT}/POD.txt) and confirm EXITED with the status query. Report.`, { label: 'stop-after-fail', phase: 'Prep' })
  return { prep, stop }
}

const RECIPES = [
  { key: 'shift', text: `RECIPE "shift" (engine: VoxCPM2 first, Chatterbox second if time allows).
Make reference clips from HER clean speech per mood, with WORLD (voice7 world_mod.py): pitch DOWN and formants DOWN together to an adult male vocal tract, then let the engine re-perform his 10 lines from those refs so her cadence and inflection carry over.
Grid (pitch semitones x formant scale): pitch -4, -5, -6, -7, -8 st x formants x0.86, 0.83, 0.80, 0.77. Screen cheaply first (render 3 lines per grid point, measure mean F0, youth meter, SV vs her, quick artifact check), then fully render the best 3 points. Target mean F0 about 125-165 Hz (soft male), natural (no warble/phasey artifacts), meter adult with no minor flag. Also try ONE "post" variant: render with her lightly-shifted refs, then shift the engine output (to see which sounds more natural). Keep at most 3 variants.` },
  { key: 'blend', text: `RECIPE "blend" (engine: Chatterbox with ChatterboxVC for timbre; VoxCPM2 second if time allows).
Use ChatterboxVC to convert HER mood reference clips toward the licensed male partner's timbre (partner clips in ${POD}/partner/) at blend weights her/partner 50/50, 40/60, 30/70 (voice7 mkrefs_blend.py shows the method); optionally a light WORLD pitch touch (<= 2 st) to land F0 in 125-165 Hz. Prosody stays hers because the performances are hers. Then re-perform his 10 lines. Gate 1 must also pass against the partner. Keep at most 3 variants.` },
]

phase('Build')
const builds = (await parallel(RECIPES.map(r => () => agent(CTX + `
YOUR STAGE: BUILD, recipe "${r.key}". Another builder runs the other recipe on the SAME pod at the same time: use only ${POD}/build_${r.key}/ and ${OUT}/build_${r.key}/, load one engine at a time, check nvidia-smi free memory (>= 30 GB) before loading; wait and retry if busy. Do not stop the pod.
Prep summary: ${JSON.stringify(prep).slice(0, 5000)}
${r.text}
For every kept variant: render all 10 lines (3 takes each; keep the best take per line by WER first, then F0 in target, then the most natural), run gates 1 (vs her, vs partner if used, strangers-only z), 2 (meter), 6 (WER), measure mean F0; a cheap Venice screen (<= 0.4 USD for your recipe) asking only gender read and "could be a teenage boy". Copy per-line wavs + a montage (24 kHz, small) to ${OUT}/build_${r.key}/<variant_id>/ for the judge. Return every variant with numbers, failures included.`, { label: `build:${r.key}`, phase: 'Build', schema: BUILD_SCHEMA })))).filter(Boolean)
const allV = builds.flatMap(b => b.variants || [])
log(`Build: ${allV.length} variants, ${allV.filter(v => v.passes_measured_gates).length} pass measured gates`)

phase('Judge')
const judge = await agent(CTX + `
YOUR STAGE: JUDGE (blind). Builders: ${JSON.stringify(builds).slice(0, 12000)}
1. Re-run gate 1 yourself on every measured-passing variant (fresh embeddings, new seeds, strangers-only z).
2. Blind Venice judging with the voice7 judge tools: anonymised names, shuffled, level-matched, 3 independent calls (one per judge model) per clip per question set. Ask on lines 1-5 and 6-10 separately:
   - gender read (man / woman / androgynous-leaning-male / androgynous-leaning-female / boy), heard age (number), "could this be a teenage boy or a minor" (yes/no);
   - old / narrator / heavy rasp / robotic / processed-pitch-shifted (yes/no each);
   - Southern US strength 0-10 and "real Southern" vs "put-on";
   - naturalness 0-10, liveliness 0-10, emotion read per line; "does this sound like a famous person" (name or no).
   Anchors judged blind: her original (${S}/voice8/lineup/Voice_02.mp3), round 9 Taylor A (${S}/voice9/listen/Taylor_A.mp3), and one partner clip if a blend variant is judged.
3. Eligible = gates 1-6 all pass (majority rules as written; report raw splits). Rank: reads as a natural young man first, then accent real and close to her anchor, then heard age 21-26, then liveliness. Pick the top 2 (3 if close). Venice spend for this stage <= 2 USD.
Write ${OUT}/judge/JUDGE.json and plain-English ${OUT}/judge/JUDGE.md. Do not stop the pod.`, { label: 'judge', phase: 'Judge', schema: { type: 'object', properties: {
  summary: { type: 'string' }, picks: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, why: { type: 'string' }, montage: { type: 'string' } }, required: ['id', 'why'] } },
  eligible_count: { type: 'number' }, anchors: { type: 'string' }, venice_usd: { type: 'number' },
}, required: ['summary', 'picks', 'eligible_count'] } })

phase('Pack')
const pack = await agent(CTX + `
YOUR STAGE: PACK (and stop the pod).
Judge: ${JSON.stringify(judge).slice(0, 8000)}
Builders: ${JSON.stringify(builds).slice(0, 5000)}
1. If 0 eligible picks, say so plainly and pack the best near-misses clearly labelled "did not pass", with what failed.
2. Listening pack in ${OUT}/listen/: Taylor_him_A.mp3, Taylor_him_B.mp3 (and _C if picked): his 10 lines in order, 0.6 s gaps, -18 LUFS, gain + peak guard only, 192 kb/s mono 44.1 kHz. Also copy ${S}/voice9/listen/Taylor_A.mp3 as Round9_Taylor_A_female.mp3 and ${S}/voice9/listen/Starting_point_Voice02.mp3 for comparison. ALL_HIS_VOICES.mp3: starting point, round 9 A, then each pick, each after a short chime, with a timestamps txt. LISTEN.md in plain words: what each file is, what was changed (in plain terms), gate results one line each (distinct from the real woman; adult; reads as a man - with the judge split; accent vs her original; natural), and what happens next (user picks or says which way to move it: deeper/lighter, more/less Southern, softer/rougher; then his on-device voice is trained; user listens again before anything ships). Attribution lines: "Source recordings: Everyday Superhumans podcast (2016), Internet Archive, CC BY." plus the partner corpus attribution if a blend pick is in the pack. PROVENANCE.json: sources + sha256, segments, partner provenance, every processing step and parameter, generic engine description + licence (no model names), gate numbers, judge spend.
3. Check every mp3 decodes, right duration, not silent.
4. STOP the pod and confirm EXITED (status fields only). Write ${OUT}/POD_FINAL.json with start/stop times and approximate cost.`, { label: 'pack', phase: 'Pack', schema: { type: 'object', properties: {
  summary: { type: 'string' }, files: { type: 'array', items: { type: 'string' } }, pod_final_status: { type: 'string' },
}, required: ['summary', 'files', 'pod_final_status'] } })

phase('Verify')
const VERDICT = { type: 'object', properties: { pass: { type: 'boolean' }, summary: { type: 'string' },
  problems: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string' }, issue: { type: 'string' }, fix: { type: 'string' } }, required: ['severity', 'issue'] } } },
  required: ['pass', 'summary', 'problems'] }
const verify = (await parallel([
  () => agent(CTX + `
YOUR STAGE: VERIFY gates (adversarial; default to fail if uncertain). Pack: ${JSON.stringify(pack).slice(0, 4000)} Judge: ${JSON.stringify(judge).slice(0, 4000)}
Re-check on the files in ${OUT}/listen/ themselves: youth meter per pick (score, age, minor flag, per-half), Whisper WER per line (CPU locally; do NOT start the pod), mean F0 per line, that PROVENANCE distinctness numbers match the judge's re-run, the strangers-only z, and a listen-proxy for artifacts (phasiness/warble from pitch shifting: spectral checks), host voices, music. No user file is unmodified source except the Starting_point copy.`, { label: 'verify:gates', phase: 'Verify', schema: VERDICT }),
  () => agent(CTX + `
YOUR STAGE: VERIFY provenance, licences, spend, pod (adversarial; default to fail if uncertain). Pack: ${JSON.stringify(pack).slice(0, 4000)}
Check: status query shows every pod EXITED (2xflndcnslwqgy untouched); no key in any file under ${OUT} (grep key-like strings; report file names only); partner licence + adult metadata verified from the primary source; PROVENANCE sha chain re-hashes; attribution text present; Venice spend under 3 USD; no glob rm -rf in scripts under ${OUT}; LISTEN.md is plain English, he/him, and says the voice was changed to be distinct from the real woman.`, { label: 'verify:provenance', phase: 'Verify', schema: VERDICT }),
])).filter(Boolean)

const highs = verify.flatMap(v => (v.problems || []).filter(p => /high/i.test(p.severity)))
let revised = null
if (highs.length) {
  revised = await agent(CTX + `
YOUR STAGE: REVISE. Fix these high-severity problems, then re-check them: ${JSON.stringify(highs).slice(0, 8000)}
Pack: ${JSON.stringify(pack).slice(0, 3000)}
If a fix needs the GPU, you may start the pod recorded in ${OUT}/POD.txt, but you MUST stop it again and confirm EXITED before you finish.`, { label: 'revise', phase: 'Verify', schema: { type: 'object', properties: {
    summary: { type: 'string' }, fixed: { type: 'array', items: { type: 'string' } }, not_fixed: { type: 'array', items: { type: 'string' } }, pod_final_status: { type: 'string' },
  }, required: ['summary', 'fixed', 'not_fixed', 'pod_final_status'] } })
}
return { prep, builds, judge, pack, verify, revised }
