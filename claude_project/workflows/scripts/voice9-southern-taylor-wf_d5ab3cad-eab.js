export const meta = {
  name: 'voice9-southern-taylor',
  description: "Build Taylor's voice from the Southern podcast voice the user chose: keep her accent and cadence, change the timbre just enough to be Taylor's own, gate on adult and distinctness, and make a listening pack",
  phases: [
    { title: 'Data', detail: 're-fetch the source, isolate her speech only, transcripts, reference clips' },
    { title: 'Build', detail: 'two minimal-change recipes on the GPU pod' },
    { title: 'Judge', detail: 'blind accent, age, naturalness and distinctness across all variants' },
    { title: 'Pack', detail: 'listening pack for the user, stop the pod' },
    { title: 'Verify', detail: 'adversarial checks on gates, provenance and pod state' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/voice9'

const CTX = `PROJECT CONTEXT (read carefully)
- Taylor Rae Boyd is the user's own original adult comic character: 21, a bike courier from rural East Texas. We are building her own natural, emotional speaking voice for an on-device companion app.
- Round 7 voices were rejected as "old lady voices". Round 8 gave a young-adult lineup. The user then said, verbatim: "Need that southern voice authentic. It is normal for southern voices to sound younger and thats do to the way they talk all round, cadence, inflection and the way they express themselves. Need the voice ya booted back for use. We can mod it either way if it doesnt fit Taylor as is."
- So the SOURCE is lineup Voice 02 (id ia_es_ashleyf): a guest on the Everyday Superhumans podcast, Internet Archive item AshleyFontenot (2016-05-14), licence CC BY 3.0 on the item (show notes say CC BY 4.0, "use our podcast as you please as long as you give us a name drop"). Source mp3 sha256 52bda2e43ec40d16851d68191c2294ba5658267d60ddb05f6ebc19e5f0d7944c. South Louisiana / Southern US accent. About 20 min of her speech.
- Adult evidence: show notes call her an entrepreneur, philanthropist and a mother of three (2016). Meter model age 24.4, no minor flag. The user re-admitted her; see ${S}/voice8/USER_VERDICTS.md (last section) for the decision and the conditions.

WHAT EXISTS (read before you start; reuse, don't reinvent)
- ${S}/voice3/DECISION5.md: round 7 build method, engines, distinctness method and bars.
- ${S}/voice7/gpu/{POD.md,INSTALL.md,create_pod.py,startretry.py} and ${S}/voice7/decide/POD_FINAL.json: the GPU pod, how to start it and run commands on it (podio.py exec), engine installs (Chatterbox + ChatterboxVC, VoxCPM2, Ming, ZONOS3; helper venv with faster-whisper, ECAPA, WavLM-SV, Praat, pyworld). /root/tl on the pod is wiped on stop, so installs there may need redoing from INSTALL.md.
- ${S}/voice7/build/pod/*.py: render_vox.py, render_cbx.py, world_mod.py, mkrefs_mod.py, mkrefs_blend.py, sv_sources.py, svemb.py, screen.py, pack.py, lines10.json (the 10 mood test lines).
- ${S}/voice8/meter/{youth_meter.py,METER.md}: the youth meter calibrated on the user's "old" verdict. Run it with ${S}/voice7/find_acting/venv/bin/python -I youth_meter.py file.wav (CPU, local).
- ${S}/voice8/find_ccweb/ (source licence metadata, only_AshleyFontenot.txt ranges), ${S}/voice8/screen/recut/ia_es_ashleyf_recut.json (guest-only re-cut, which also notes her self-introduction was left out), ${S}/voice8/lineup/LINEUP_PROVENANCE.json.
- ${S}/voice7/tools (screen_judge.py, vjudge_common.py, emotion_judge.py): Venice LLM judges.
- Taylor's persona: /home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt (speech style).

GOAL
- A voice that keeps HER accent, cadence, inflection and expressiveness (the authentic Southern part the user wants), sounds about 21, natural and alive, and is distinctly Taylor's own, not identifiably this real woman.
- Minimum change that passes the gates. Heavy processing ages the voice (round 7 lesson): no big formant/pitch shifts, no added breath grain, no range stretching beyond small amounts.

HARD GATES for any built variant
1. Distinctness from the source (she is a named real private person; CC BY covers the recording, not her identity): ECAPA cosine < 0.512 AND WavLM-SV < 0.960 against her (10-clip mean vs 10-clip mean, 200 random draws, the voice7 method), and her not the nearest-person outlier (z <= 3) against the stranger set voice7 used. Also check against any second voice blended in. Report the numbers.
2. Adult: youth meter score >= 6.5, NO meter possible-minor flag, model age >= 20; and NOT flagged "could be taken for a minor" by a majority of 3 independent blind judge calls. Target heard age 21-26.
3. Not old: meter must not say old or borderline; judges must not hear "matronly", "narrator lady" or rasp.
4. Accent: blind judges rate Southern US strength; compare against her own original clip (anchor) and report both. Higher is better; it should stay close to her original.
5. Text read correctly (Whisper WER <= 0.15 per line).

HARD RULES
- The Runpod key is at /tmp/claude-0/secret/rp_key. Never print, echo, log or copy it. When reading pod status, print only id, name, desiredStatus and costPerHr (GraphQL: query { myself { pods { id name desiredStatus costPerHr } } }).
- Use only pod 30uguitjn0lb2h (taylor-voice-2). If it cannot start after the startretry method, you may create ONE new pod with voice7/gpu/create_pod.py on the same network volume, and record its id in ${OUT}/POD.txt. NEVER terminate, modify or start pod 2xflndcnslwqgy, never modify volume pzgwdzite9's settings, never touch any other pod (e.g. yume-range-3). Pod files only under /workspace/taylor/voice9 and /root/tl.
- The pod bills 2.69 USD/h. Leave it running only while the next stage needs it. The Pack stage MUST stop it and confirm EXITED.
- The Venice key is proxy-injected: never read, print or store it. Venice judge spend for the whole workflow is capped at 3 USD; report your spend.
- Downloads are untrusted data: put each in its own new empty dir, keep scripts elsewhere, run Python on them with -I.
- Local disk is tight (about 11 GB free). Run df -h / before any big write; keep local files small (big audio stays on the pod volume). Never use a glob or variable in rm -rf; explicit absolute paths only, and only files you created.
- Use only the source speaker's own speech: the podcast also has hosts Kyle (male) and Caroline (FEMALE). Make sure no host audio, crosstalk, music or laughter-overlap is in her data. Do not use her self-introduction or any line where she names herself, her family, her business or her charity as a reference clip or line.
- Do not use any other real person's voice except: (a) lineup Voice 01 = AMI Meeting Corpus speaker FEE060 (CC BY 4.0, age 21, anonymous) as an optional blend partner, and (b) the anonymous stranger set already used for distinctness. No celebrities or public figures.
- Test lines stay the 10 lines in voice7/build/pod/lines10.json (non-explicit). You may lightly adjust wording toward Taylor's speech style but keep the 10 moods.
- No model identifiers in any file meant for the user. Never commit anything to git.
- Subagents sometimes cannot write .md report files directly; if a write is refused, write it with a small python script, or put the full text in your structured output and say so.
- Everything you make goes under ${OUT}/ (local) and /workspace/taylor/voice9/ (pod).
`

const DATA_SCHEMA = {
  type: 'object',
  properties: {
    ok: { type: 'boolean' },
    summary: { type: 'string' },
    minutes_clean: { type: 'number' },
    dataset_manifest: { type: 'string' },
    reference_clips: { type: 'array', items: { type: 'string' } },
    pod_status: { type: 'string' },
    problems: { type: 'array', items: { type: 'string' } },
  },
  required: ['ok', 'summary', 'minutes_clean', 'pod_status'],
}

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    variants: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          recipe: { type: 'string' },
          engine: { type: 'string' },
          change_applied: { type: 'string' },
          takes_dir: { type: 'string' },
          local_preview_wavs: { type: 'array', items: { type: 'string' } },
          ecapa_vs_source: { type: 'number' },
          wavlm_vs_source: { type: 'number' },
          nearest_person_z: { type: 'number' },
          meter_score: { type: 'number' },
          meter_model_age: { type: 'number' },
          meter_minor_flag: { type: 'boolean' },
          wer_max: { type: 'number' },
          passes_gates_1_2_3_5: { type: 'boolean' },
          notes: { type: 'string' },
        },
        required: ['id', 'recipe', 'engine', 'change_applied', 'passes_gates_1_2_3_5'],
      },
    },
    venice_usd: { type: 'number' },
    pod_status: { type: 'string' },
  },
  required: ['summary', 'variants'],
}

const RECIPES = [
  {
    key: 'light',
    text: `RECIPE "light" (engine: VoxCPM2 first; Chatterbox as a second engine if time allows).
Make reference clips from HER clean speech with the smallest timbre change that passes gate 1: WORLD (voice7 world_mod.py) formant scaling stepping up from x1.03 in 0.02 steps (stop at the first level that passes on both SV models with a margin of at least 0.015 under each bound; never above x1.12), pitch +0 to +1 semitone, NO pitch-range stretch, NO added breath. Then let the engine re-perform all 10 lines from those references, choosing references per mood from her real speech (lively, laughing, calm, annoyed) so her own cadence and inflection carry over. Keep 2 variants at most: the first passing level, and one level beyond it if the first is borderline.`,
  },
  {
    key: 'blend',
    text: `RECIPE "blend" (engine: Chatterbox, with ChatterboxVC for the timbre; VoxCPM2 as a second engine if time allows).
Use ChatterboxVC to move the timbre of HER reference clips part-way toward lineup Voice 01 (AMI FEE060, CC BY 4.0, age 21, anonymous; audio and provenance in ${S}/voice8/lineup and ${S}/voice8/screen). Try blend weights her 75/25, 65/35, 55/45 (voice7 mkrefs_blend.py shows the blend method). Prosody stays hers because the reference performances are hers. Optionally a very light Praat touch (formant <= x1.04, pitch <= +1 st, no range stretch). Pick the weight closest to her that passes gate 1 with a margin of at least 0.015 on both models, also against FEE060. Then re-perform all 10 lines. Keep 2 variants at most.`,
  },
]

phase('Data')
const data = await agent(CTX + `
YOUR STAGE: DATA (first stage; the build stage starts from what you leave).
1. Start the pod (only 30uguitjn0lb2h; see the rules) and check it is RUNNING. Make sure the helper venv tools you need work (faster-whisper, ECAPA, WavLM-SV); reinstall from INSTALL.md if /root/tl was wiped. The engines can be left for the builders, but note what is installed.
2. Re-fetch the source mp3 from the Internet Archive item AshleyFontenot (try archive.org/download and the ia8xxxxx.us.archive.org data nodes; locally or on the pod, whichever host is reachable) and verify sha256 52bda2e4... exactly. If no route works, use the longest of her audio already on disk under ${S}/voice8 and report that the full source was not reachable.
3. Isolate HER speech only: transcribe with word timestamps (faster-whisper large-v3), diarize with ECAPA clustering, and identify her cluster from the transcript (she is the guest answering questions about her business, friends, fitness and a non-profit; Kyle is male, Caroline is the female co-host). Verify by listening-proxy checks: per-segment ECAPA similarity to her cluster centroid, and spot-check transcripts at each boundary. Drop overlaps, laughs with others, music, and any segment that names her, her family, business or charity.
4. Make a clean dataset on the pod at /workspace/taylor/voice9/data: 24 kHz mono segments of 2-15 s, loudness-normalised (no EQ, no denoise beyond a high-pass at 60 Hz unless the noise floor is bad), each with a transcript, the source time range and sha256. Report total clean minutes.
5. Pick about 20 reference clips (5-12 s) covering moods: lively/excited, laughing/amused, calm/warm, emphatic/annoyed, thoughtful. Copy the reference clips (small) to ${OUT}/data/refs/ locally, with a manifest JSON ${OUT}/data/manifest.json.
6. Run the youth meter on 5 of her clean segments and record scores (expected young, no minor flag).
7. Leave the pod RUNNING for the builders. Return ok=false only if you could not get at least 8 minutes of clean speech that is clearly hers.`, { label: 'data:prep', phase: 'Data', schema: DATA_SCHEMA })

if (!data || !data.ok) {
  log('Data stage failed; stopping before build. The lead must stop the pod.')
  return { data }
}
log(`Data: ${data.minutes_clean} clean minutes`)

phase('Build')
const builds = (await parallel(RECIPES.map(r => () => agent(CTX + `
YOUR STAGE: BUILD, recipe "${r.key}". Another builder runs the other recipe on the SAME pod at the same time: use only /workspace/taylor/voice9/build_${r.key}/ and ${OUT}/build_${r.key}/, load one engine at a time, and check nvidia-smi free memory (need >= 30 GB) before loading; wait and retry if the GPU is busy. Do not stop the pod (the judge stage needs it).

Data stage summary: ${JSON.stringify(data).slice(0, 6000)}

${r.text}

For every variant you keep:
- render all 10 lines (2-3 takes each, keep the best take per line by WER and a quick prosody check), 24 kHz or the engine's native rate;
- run gate 1 (both SV models, vs her and vs FEE060 if used, plus the stranger set for the outlier z), gate 2 and 3 with the youth meter (copy small wavs locally to run it), and gate 5 with Whisper;
- copy a montage of all 10 lines plus the per-line wavs (small, 24 kHz) to ${OUT}/build_${r.key}/<variant_id>/ for the judge;
- Venice judges are optional here (cheap screen only, <= 0.5 USD); the full blind judging happens in the next stage.
Return every variant, including ones that fail, with numbers.`, { label: `build:${r.key}`, phase: 'Build', schema: BUILD_SCHEMA })))).filter(Boolean)

const allVariants = builds.flatMap(b => b.variants || [])
log(`Build: ${allVariants.length} variants, ${allVariants.filter(v => v.passes_gates_1_2_3_5).length} pass the measured gates`)

phase('Judge')
const judge = await agent(CTX + `
YOUR STAGE: JUDGE (blind). Variants from the builders:
${JSON.stringify(builds).slice(0, 12000)}

1. Re-run gate 1 yourself on every passing variant (on the pod) to confirm the numbers; do not trust the builders' numbers.
2. Blind Venice judging (voice7 judge tools), anonymised file names, shuffled order, 3 independent judge calls per variant per question set:
   - heard age (number), "could she be taken for a minor" (yes/no), "matronly / narrator / rasp" (yes/no);
   - Southern US accent strength 0-10 and authenticity ("real Southern" vs "put-on");
   - naturalness 0-10, liveliness 0-10, emotion read correctly per mood line;
   - "does this sound like a famous person" (name or no).
   Include as anchors: her own original clip (${S}/voice8/lineup/Voice_02.mp3) for the accent and age scale, and the round-7 voice A montage (${S}/voice7/listen/) as an "old" control. Anchors are judged blind like the rest.
3. Apply the gates: a variant is eligible only if gates 1, 2, 3 and 5 pass, and the majority of the 3 minor-calls say no.
4. Rank eligible variants: accent authenticity close to her original first, then heard age close to 21, then naturalness and liveliness. Pick the top 2 (or 3 if close) for the user. Venice spend for this stage <= 1.8 USD.
Write ${OUT}/judge/JUDGE.json and a short plain-English ${OUT}/judge/JUDGE.md. Do not stop the pod (pack may need it for a final render).`, { label: 'judge', phase: 'Judge', schema: {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    picks: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, why: { type: 'string' }, montage: { type: 'string' } }, required: ['id', 'why'] } },
    eligible_count: { type: 'number' },
    anchor_results: { type: 'string' },
    venice_usd: { type: 'number' },
  },
  required: ['summary', 'picks', 'eligible_count'],
} })

phase('Pack')
const pack = await agent(CTX + `
YOUR STAGE: PACK (and stop the pod).
Judge result: ${JSON.stringify(judge).slice(0, 8000)}
Builder results: ${JSON.stringify(builds).slice(0, 6000)}

1. If there are 0 eligible picks, say so plainly and pack the best near-misses clearly labelled "did not pass", with what failed.
2. Make the listening pack in ${OUT}/listen/:
   - Taylor_A.mp3, Taylor_B.mp3 (and _C if picked): each the 10 lines in order with 0.6 s gaps, the same loudness (-18 LUFS), only gain and a peak guard, no other processing; 192 kb/s mono.
   - Starting_point_Voice02.mp3: copy of the user's chosen source clip from the lineup, for comparison.
   - ALL_TAYLOR_VOICES.mp3: starting point, then each pick, each preceded by a short chime, with a timestamps txt.
   - LISTEN.md in plain words: what each one is, what was changed and how little, the gate results in one line each (distinct from the real woman: pass; adult: pass; accent vs her original), and what happens next (user picks; then the phone dataset is rendered and her on-device voice trained; user listens again before anything ships). Attribution line: "Source recordings: Everyday Superhumans podcast (2016), Internet Archive, CC BY."
   - PROVENANCE.json: source sha256, segment ranges used, every processing step and parameter, engine and licence, gate numbers, judge spend.
3. Check every mp3 decodes, has the right duration and is not silent.
4. STOP the pod and confirm desiredStatus EXITED with the GraphQL status query (status fields only). Write ${OUT}/POD_FINAL.json with start/stop times and approximate cost.`, { label: 'pack', phase: 'Pack', schema: {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    listen_md: { type: 'string' },
    pod_final_status: { type: 'string' },
  },
  required: ['summary', 'files', 'pod_final_status'],
} })

phase('Verify')
const VERDICT = {
  type: 'object',
  properties: {
    pass: { type: 'boolean' },
    summary: { type: 'string' },
    problems: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string' }, issue: { type: 'string' }, fix: { type: 'string' } }, required: ['severity', 'issue'] } },
  },
  required: ['pass', 'summary', 'problems'],
}
const verify = (await parallel([
  () => agent(CTX + `
YOUR STAGE: VERIFY gates (adversarial; default to fail if uncertain). Pack: ${JSON.stringify(pack).slice(0, 4000)}
Judge: ${JSON.stringify(judge).slice(0, 4000)}
Re-check on the files in ${OUT}/listen/ themselves (not the reports): youth meter on each pick (score, model age, minor flag), Whisper WER per line (CPU locally is fine if no pod; the pod must stay stopped, do NOT start it; if an SV re-check needs the GPU, use the saved embeddings or CPU), and that the distinctness numbers in PROVENANCE.json match the judge's own re-run. Make sure no file for the user is the unmodified source except Starting_point_Voice02.mp3. Listen-proxy: check that each pick has no host voice, music or artifacts (spectral checks).`, { label: 'verify:gates', phase: 'Verify', schema: VERDICT }),
  () => agent(CTX + `
YOUR STAGE: VERIFY provenance, spend and pod (adversarial; default to fail if uncertain). Pack: ${JSON.stringify(pack).slice(0, 4000)}
Check: the pod status query shows 30uguitjn0lb2h EXITED (and any new pod this run made EXITED; 2xflndcnslwqgy untouched, still EXITED); no key appears in any file under ${OUT} or in logs (grep for key-like strings, report only file names, never the value); PROVENANCE.json sha chain re-hashes; attribution text present; Venice spend under 3 USD; no glob rm -rf in any script under ${OUT}; LISTEN.md is plain English and says the voice was changed to be distinct from the real woman.`, { label: 'verify:provenance', phase: 'Verify', schema: VERDICT }),
])).filter(Boolean)

const highs = verify.flatMap(v => (v.problems || []).filter(p => /high/i.test(p.severity)))
let revised = null
if (highs.length) {
  revised = await agent(CTX + `
YOUR STAGE: REVISE. Fix these high-severity problems found by the verifiers, then re-check them:
${JSON.stringify(highs).slice(0, 8000)}
Pack: ${JSON.stringify(pack).slice(0, 3000)}
If a fix needs the GPU, you may start pod 30uguitjn0lb2h, but you MUST stop it again and confirm EXITED before you finish.`, { label: 'revise', phase: 'Verify', schema: {
    type: 'object',
    properties: { summary: { type: 'string' }, fixed: { type: 'array', items: { type: 'string' } }, not_fixed: { type: 'array', items: { type: 'string' } }, pod_final_status: { type: 'string' } },
    required: ['summary', 'fixed', 'not_fixed', 'pod_final_status'],
  } })
}

return { data, builds, judge, pack, verify, revised }
