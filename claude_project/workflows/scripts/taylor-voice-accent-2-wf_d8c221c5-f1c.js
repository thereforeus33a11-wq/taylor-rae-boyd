export const meta = {
  name: 'taylor-voice-accent-2',
  description: 'Voice accent follow-up: E1 (Higgs Audio v2 + Dia2 accent-first mining on the pod) in parallel with E2a (local Kokoro phoneme accent probe), E2b if E2a passes, then decide and stop the idle pod',
  phases: [
    { title: 'E2a', detail: 'local Kokoro phoneme-rewrite accent probe, 6 judge calls' },
    { title: 'E1', detail: 'free pod disk, install Higgs v2 + Dia2, mine ~96 draws, screen, accent pre-screen, full judge' },
    { title: 'E2b', detail: 'only if E2a passes: Qwen Base hybrid prompt (Kokoro vowels + b22 timbre)' },
    { title: 'Decide', detail: 'write DECISION2.md; stop the pod unless an Apache-clean winner is ready' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const T = '/home/user/kyoko-agent/taylor'
const POD = '2xflndcnslwqgy'
const OUT = S + '/voice4'

const CTX = `
CONTEXT (read before acting)
- Project: an original adult comic character, Taylor Rae Boyd, 21, bike courier from rural East Texas. We need HER OWN on-device
  voice (Piper). The voice must not be plain or bland and must be plausible for her background, IQ and personality: a real,
  lived-in rural East Texas accent (not General American, not a cartoon), young woman, quick mind, warm but firm.
- Read first: ${S}/voice3/DECISION.md (sections 3-6 are your plan; follow its steps, numbers and stop rules exactly),
  ${S}/voice3/SHORTLIST.md (diagnostic lines), ${S}/voice2/VOICE_PROFILE.md (the target), ${T}/voice_pod/RUN.md.
- All 54 earlier auditions (Qwen3-TTS VoiceDesign, VoxCPM2, MOSS, Maya1) failed on accent (judges: "General American" or
  "forced Southern"). Best timbre so far: b22 = A_qa_docs_std_k11 (Qwen VD, 207 Hz). Not an accent source.
- Your output folder: ${OUT}/<your step>/ (create it). Never write into git-tracked files. The repo is public; ${T} is
  gitignored. Never commit anything.
- Judges: ${S}/voicepick/judge3.py (usage in its docstring; stages A/B/C; REPS env). Three Gemini audio models through
  Venice (gemini-3-5-flash, gemini-4-neon, gemini-3-1-pro-preview). The Venice key is injected by the network proxy: NEVER
  read, print, log or store any key; send requests to https://api.venice.ai/api/v1/... with no Authorization header of your
  own (copy how judge3.py's ask() does it). About $0.03 per judge call. Check the balance before and after with
  GET https://api.venice.ai/api/v1/api_keys/rate_limits (report only the USD balance number). HTTP 402 = out of credit:
  stop and report it, do not retry.
- For an accent-only judge, write a small script modelled on judge3.py's ask()/audio_b64() (16 kHz mono audio) with a
  JSON reply: accent_heard (free text), native_rural_texan 1-10, features heard (list from: "Ah for I", "-in' for -ing",
  "pin/pen merger", "drawl glides/breaking", "none"), pitch (low/low-mid/mid/mid-high/high), girlish yes/no, cartoon yes/no,
  breathy yes/no, age estimate, famous_person (a name or "none": does it sound like a specific famous person?). Tell the
  judge the exact text spoken. Blind: never tell the judge which model or method made it.
- Runpod pod ${POD} (RTX PRO 6000 Blackwell, 96 GB; $2.69/h, billing now). Talk to it ONLY with
  python3 ${T}/voice_pod/podio.py exec ${POD} '<sh command>' [timeout<=25]   (also: up <local> <remote>, down <remote> <local>).
  The pod shell is sh: use ". /workspace/taylor/env.sh" (sets HF_HOME=/root/tl/hf, HF_HUB_ENABLE_HF_TRANSFER=0), never
  "source". Anything longer than ~20 s: setsid nohup sh -c '...' > /workspace/taylor/accent/logs/<x>.log 2>&1 &  and wait with
  bash ${S}/podwait.sh ${POD} <log> <DONE-marker> '[s]cripts-or-[n]ame-pattern'   (the bracket trick stops pgrep matching
  itself; run it with a long Bash timeout, up to 600000 ms, and re-run it if it times out). Pod files ONLY under
  /workspace/taylor and /root/tl. Venvs and HF cache live on the local disk /root/tl (uv at /usr/local/bin/uv,
  UV_CACHE_DIR=/root/tl/uvcache UV_LINK_MODE=copy). Install templates: /workspace/taylor/accent/inst_*.sh. Existing pod tools in
  /workspace/taylor/accent: asr.py, wern.py, msel.py, common.py (lines.json = the 7 audition lines + moods), qwen_clone.py,
  qwen_mine.py, qpy.sh; Qwen env /root/tl/qwen-env. Local copies of these scripts: ${S}/voice3/pod/. Never touch other
  volume dirs, never touch any other pod. Never print the Runpod key (podio reads it itself).
- HARD RULES: never clone, imitate or convert a real person's voice; never use a real person's recording as a voice or style
  reference or input. Every voice must be generated (sampled speaker or text description) or come from our own generated
  audio. Drop any draw a judge says sounds like a specific famous person. Use standard spelling (respelling backfired).
  State each model's license. Don't reword prompts to dodge any filter. No model identifiers of the assistant anywhere.
`

const E2A_SCHEMA = { type: 'object', properties: {
  passed: { type: 'boolean' },
  accent_std: { type: 'number' }, accent_rw: { type: 'number' }, accent_rw_breaking: { type: 'number' },
  best_variant: { type: 'string' }, cartoon_votes: { type: 'number' },
  rewritten_wav: { type: 'string', description: 'full path of the best rewritten clip (16 kHz+), for E2b' },
  rewritten_text_and_phonemes: { type: 'string' },
  spent_usd: { type: 'number' }, notes: { type: 'string' } }, required: ['passed', 'accent_std', 'accent_rw', 'notes'] }

const E1_SCHEMA = { type: 'object', properties: {
  higgs_ok: { type: 'boolean' }, dia2_ok: { type: 'boolean' },
  draws: { type: 'number' }, passed_screen: { type: 'number' }, prescreened: { type: 'number' },
  prescreen_top: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, model: { type: 'string' }, condition: { type: 'string' }, seed: { type: 'number' },
    texan: { type: 'number' }, f0: { type: 'number' }, flags: { type: 'string' }, accent_heard: { type: 'string' } },
    required: ['id', 'model', 'texan'] } },
  stop_rule_hit: { type: 'boolean' },
  stageA: { type: 'string', description: 'judge3 stage A results on the top 4 (accent/personality/age/total), or "skipped"' },
  stageB: { type: 'string', description: 'stage B (Qwen Base ICL vs the model own clone) on the top 2, or "skipped"' },
  winner: { type: 'string', description: 'winner id + model + recipe + pod path of its L0 wav and text, or "none"' },
  winner_license: { type: 'string' },
  pod_disk_free_gb: { type: 'number' }, spent_usd: { type: 'number' }, notes: { type: 'string' } },
  required: ['higgs_ok', 'dia2_ok', 'stop_rule_hit', 'winner', 'notes'] }

const E2B_SCHEMA = { type: 'object', properties: {
  accent: { type: 'number' }, personality: { type: 'number' }, age: { type: 'number' }, total: { type: 'number' },
  same_speaker_as_b22: { type: 'string' }, passed: { type: 'boolean' }, pod_dir: { type: 'string' },
  spent_usd: { type: 'number' }, notes: { type: 'string' } }, required: ['passed', 'notes'] }

const DEC_SCHEMA = { type: 'object', properties: {
  verdict: { type: 'string', description: 'WINNER <id> | WINNER-NEEDS-HIGGS-LICENSE <id> | NO WINNER' },
  pod_state: { type: 'string', description: 'running or stopped, as checked after acting' },
  next_step: { type: 'string' }, decision_file: { type: 'string' },
  audition_files: { type: 'array', items: { type: 'string' }, description: 'local wavs the user could listen to (best few)' },
  total_spent_usd: { type: 'number' }, venice_balance_usd: { type: 'number' } },
  required: ['verdict', 'pod_state', 'next_step', 'decision_file'] }

const E2A = `${CTX}
YOUR STEP: E2a in DECISION.md section 5, local only, no pod. Output folder ${OUT}/e2a/.
1. Take the 7 audition lines (${S}/voice3/pod/lines.json) through the phone app's own phonemizer: ${T}/voice_pod/phone_norm.mjs
   plus espeak-ng as used by ${T}/live/vendor/kokoro (kokoro.web.js). If calling that JS path is impractical, use espeak-ng
   (en-us) phonemes in the same Kokoro phoneme alphabet the vendored model expects, and say which you used.
2. Apply DECISION's fixed IPA rewrite (aI -> a: word-finally and before voiced sounds; keep aI before voiceless; unstressed
   -IN -> -In; E -> I before n/m; keep every r). Make two rewritten versions: without and with /ae/ breaking in stressed closed
   syllables. Log the before/after phoneme strings.
3. Render standard and both rewritten versions with Kokoro from phonemes on the local CPU using the repo's ONNX model
   ${T}/live/vendor/kokoro/models/kokoro/onnx/model_quantized.onnx (Python onnxruntime in a venv under ${OUT}/e2a/venv is fine;
   or node). Same stock voice and speed for all versions; pick one female American voice from ${T}/live/vendor/kokoro/voices
   (Kokoro-82M is Apache-2.0; its stock voices only carry phonemes here). Listen-check proxies: all clips must decode and the
   words must be the line's words (run a quick ASR if you can, e.g. faster-whisper small in the venv; optional).
4. Judge: accent-only prompt to all 3 judges, REPS 1: standard clip vs the better-sounding rewritten clip (6 calls, about $0.18).
   You may add the breaking variant (3 more calls) only if the first rewritten one comes within 1 point of passing.
   Use 7 lines joined with ~0.45 s gaps per clip, or L0+L1-style 2-3 lines; same for both clips.
5. Stop rule (DECISION): pass only if the rewritten clip's accent average >= 5, it beats standard by >= 2, and fewer than 2
   judges tag it cartoon. Report the numbers exactly as measured. Write ${OUT}/e2a/RESULT.md.`

const E1 = `${CTX}
YOUR STEP: E1 in DECISION.md section 5, end to end (steps 0-6), on the pod. Output folder ${OUT}/e1/ locally,
/workspace/taylor/accent/e1/ on the pod. Work fast: the pod bills by the hour.
0. Free disk exactly as DECISION says: prune /root/tl/uvcache (uv cache prune / clean with UV_CACHE_DIR=/root/tl/uvcache),
   delete /root/tl/maya-env and the maya1 weights (/root/tl/hf/hub/models--maya-research--maya1 and
   models--hubertsiuzdak--snac_24khz only if nothing else uses it: it is Maya1's codec). Use explicit absolute paths in rm -rf,
   never globs or variables. Report free space.
1. Install Higgs Audio v2 (github boson-ai/higgs-audio; bosonai/higgs-audio-v2-generation-3B-base + bosonai/higgs-audio-v2-tokenizer)
   and Dia2-2B (github nari-labs/dia2; nari-labs/Dia2-2B) into /root/tl/higgs-env and /root/tl/dia2-env, in parallel, with
   setsid nohup, logs under /workspace/taylor/accent/logs/. Pick torch builds that support the Blackwell GPU (cu128; torch>=2.7).
   Smoke-test each with one short line. If one model will not install or run after a reasonable fix (about 20 min), go on
   with the other and say why.
2. Text: one draw = one paragraph in standard spelling: L0 (lines.json line 0) followed by SHORTLIST's diagnostic L1
   "Well, I don't mind riding five miles in this heat, but my tire's been flat twice since Wednesday." (standard spelling).
3. Conditions, 16 seeds each, temperature 0.7-1.0 as DECISION lists: Higgs smart voice (no description); Higgs smart voice
   + scene ("recorded on a front porch in a small town in rural East Texas"); Higgs profile description (exact text in
   DECISION, no low/warm/chest/alto/husky words); same description at temperature 1.0; Dia2 x 2 conditions (single speaker
   tag; one plain, one with whatever speaker/style conditioning Dia2 supports that is text-only; NEVER an audio prompt from a
   real recording). About 96 draws. Save each as /workspace/taylor/accent/e1/raw/<model>_<cond>_s<seed>.wav + a json with recipe.
4. Screen on the pod with the existing asr.py/wern.py/msel.py (or equivalent faster-whisper large-v3 + F0): WER <= 0.2 on the
   L0+L1 text and median F0 165-230 Hz. Do NOT rank by BLANDNESS. Download passing draws as 16 kHz mono to ${OUT}/e1/pass/.
5. Accent-only pre-screen: one gemini-4-neon call per passing draw, at most 30 (pick the 30 by a fair spread over
   conditions if more pass), at most $0.90. Drop any draw a judge links to a famous person. Stop rule: if no draw scores
   native_rural_texan >= 6 with no girlish/cartoon/breathy flag, STOP E1 here (report stop_rule_hit=true).
6. Otherwise: cut each top draw's L0 alone (split at the gap; or re-render L0 alone with the same seed/condition if that
   reproduces), then judge3 stage A (lines.json beside it holding only the reference line; REPS=2) on the top 4.
   Then stage B on the top 2: lines 1-6 made two ways, (a) Qwen3-TTS Base ICL from our L0 draw (the dataset path:
   ${T}/voice_pod/clone_audition.py / qwen_clone.py) and (b) the winning model's own reference-audio cloning from our own L0
   draw. judge3 stage B REPS=2 on those 4 auditions. A winner needs average accent, personality and age each >= 5 AND accent >= 6.
Licenses: Dia2 Apache-2.0; Higgs Audio v2 = Boson Higgs Audio 2 Community License (fine for testing; a Higgs voice may only
be USED after the user accepts the license, so mark any Higgs winner as needing that). Write ${OUT}/e1/RESULT.md with
every number, the recipe of each top draw, and the pod and local paths of the wavs. Leave the pod RUNNING when you finish.`

const E2B = (e2a) => `${CTX}
YOUR STEP: E2b in DECISION.md section 5 (E2a passed: ${JSON.stringify(e2a)}). Output ${OUT}/e2b/ locally,
/workspace/taylor/accent/e2b/ on the pod. Another worker may be running E1 jobs on the same pod and GPU at the same time;
don't kill their processes and don't touch /workspace/taylor/accent/e1 or /root/tl/higgs-env, /root/tl/dia2-env.
1. Upload E2a's best rewritten Kokoro clip (${e2a.rewritten_wav || 'see ' + OUT + '/e2a/RESULT.md'}) and its exact text.
2. In /root/tl/qwen-env, Qwen3-TTS-12Hz-1.7B-Base hybrid prompt as RUN.md's lever D / dataset.py: ref_code from the rewritten
   Kokoro clip (with its text), ref_spk_embedding from b22's L0 draw (/workspace/taylor/accent/aud/A_qa_docs_std_k11_l0.wav or
   /workspace/taylor/accent/mine/qwen/qa_docs_std_k11.wav), icl_mode=True. Speak the 7 lines in standard spelling; several
   seeds; keep the best by WER and F0 in band.
3. WavLM-SV check that the result is still the b22 voice (report the similarity and the same-speaker threshold you used).
4. judge3 stage B, REPS=2 (lines.json beside the wav). Pass: accent >= 6, personality >= 5, age >= 5. Write ${OUT}/e2b/RESULT.md.`

const DEC = (r) => `${CTX}
YOUR STEP: decide. Results so far: ${JSON.stringify(r)}.
Read ${OUT}/*/RESULT.md. Write ${S}/voice3/DECISION2.md: plain short sentences; a scorecard (every audition judged this
round, with accent/personality/age/total, model, recipe, license); the verdict; the next step.
- If there is an Apache-clean winner (Dia2, Qwen/E2b): write the exact section-6 recipe for it (design.json layout under
  /workspace/taylor/accent/win, DESIGN_DIR, which engine for lines 1-6, ID_MIN calibration), and prepare
  /workspace/taylor/accent/win/ on the pod as section 6 says, but do NOT start dataset.py. Leave the pod running.
- If the only winner is a Higgs voice: say that the user must accept the Boson Higgs Audio 2 Community License first
  (summarise its terms in one short paragraph: free under 100k annual active users; a model trained on its outputs, if ever
  distributed or made available, must be named "Higgs Audio 2 ..." and credit Boson; outputs must not improve another LLM),
  save the winner's wavs and recipe on /workspace/taylor (persists) and locally, then STOP the pod.
- If NO WINNER: rank what came closest, say what E3 (CC0 Southern multi-speaker fine-tune, needs the user's OK) and the judge
  calibration would cost and what they would show, then STOP the pod.
To stop: cd ${T}/voice_pod && python3 -c "import podio; print(podio.call('POST','/pods/${POD}/action',{'action':'stop'}))"
then verify the state with a GET of /pods/${POD} (report only status fields; never print keys). Copy the 3-4 best clips (16 kHz
wav) to ${OUT}/listen/ with clear names. Report total spend this round and the Venice balance (number only).`

const branchE2 = async () => {
  phase('E2a')
  const e2a = await agent(E2A, { label: 'E2a:kokoro-phoneme-probe', phase: 'E2a', schema: E2A_SCHEMA })
  if (!e2a) return { e2a: null, e2b: 'E2a agent failed' }
  log(`E2a: std ${e2a.accent_std}, rewritten ${e2a.accent_rw}, passed=${e2a.passed}`)
  if (!e2a.passed) return { e2a, e2b: 'skipped (E2a stop rule)' }
  const e2b = await agent(E2B(e2a), { label: 'E2b:qwen-hybrid-b22', phase: 'E2b', schema: E2B_SCHEMA })
  return { e2a, e2b }
}
const branchE1 = async () => {
  const e1 = await agent(E1, { label: 'E1:higgs+dia2-mine', phase: 'E1', schema: E1_SCHEMA })
  if (e1) log(`E1: winner=${e1.winner} stop_rule_hit=${e1.stop_rule_hit}`)
  return e1
}
const [e2, e1] = await parallel([branchE2, branchE1])
phase('Decide')
const dec = await agent(DEC({ e2, e1 }), { label: 'decide+pod', phase: 'Decide', schema: DEC_SCHEMA })
return { e2, e1, dec }
