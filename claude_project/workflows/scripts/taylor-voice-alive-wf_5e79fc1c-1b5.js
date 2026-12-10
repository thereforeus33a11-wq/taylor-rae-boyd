export const meta = {
  name: 'taylor-voice-alive',
  description: 'New voice direction: natural, emotional, alive. Research expressive open TTS + on-device engines, plan, pod bake-off of designed (never cloned) voices across 7 moods with an emotion-recognition judge, decide, stop the pod',
  phases: [
    { title: 'Research', detail: 'expressive teacher models; on-device engines that keep emotion; accent routes' },
    { title: 'Plan', detail: 'pick 3-4 candidates, voice designs, rubric, budget' },
    { title: 'Bake-off', detail: 'pod: install, design Taylor in each, 7 moods, screen' },
    { title: 'Judge', detail: 'blind emotion recognition + liveliness + naturalness + age + accent; decide; stop pod' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const T = '/home/user/kyoko-agent/taylor'
const POD = '2xflndcnslwqgy'
const O = S + '/voice6'

const CTX = `
CONTEXT (read before acting)
- Taylor Rae Boyd, 21, the user's OWN original comic character: a bike courier from rural East Texas, quick-witted, warm but firm,
  teasing, tough, lively. Her identity: ${T}/docs/Taylor_ID.txt (§5-A voice, how she talks). Target voice: ${S}/voice2/VOICE_PROFILE.md.
- THE USER'S NEW VERDICT (most important): after listening to our best clips (Kokoro and the Qwen-designed "b22"): "it sounds flat,
  monotone and has no life to it. It doesn't have any emotion in it. I want her voice to be natural. Don't keep that base voice if ya
  can't radically alter it to properly fit her personality and identity." So: NATURAL + EMOTIONAL + ALIVE first; the believable rural
  East Texas accent is still wanted, second. Drop Kokoro af_* and b22 as her voice. A new designed timbre is fine.
- History: ${S}/voice3/DECISION.md, ${S}/voice3/DECISION2.md, ${S}/voice4/e2a/RESULT.md (writing the accent in PHONEMES works: judges
  heard "Ah for I" and pin/pen once phonemes were rewritten), ${S}/voice4/e2b/RESULT.md, ${S}/voice3/SHORTLIST.md (earlier model survey;
  update it, don't repeat it). Models tried so far: Qwen3-TTS VoiceDesign/Base, VoxCPM2, MOSS-VoiceGenerator, Maya1, Higgs Audio v2,
  Dia2-2B, Kokoro-82M. Every one was judged flat ("narrator", "bland") or General American.
- Final product: an ON-DEVICE voice on her Android phone (currently planned: Piper/VITS via sherpa-onnx, trained on a dataset made by a
  "teacher" TTS; moods as separate speaker ids, picked by the brain's <feel> tags). Pipeline files: ${T}/voice_pod/ (RUN.md, dataset.py,
  moodvoice.py, taylor_lines_v2.tsv, setup.sh, train.sh, export.sh). Emotion on the phone can only be as good as the teacher's data and
  the engine's ability to hold it.
- HARD RULES: never clone, imitate or convert a real person's voice; never use a real person's recording as a voice/style reference or
  VC source/target. Voices must be designed from text, or sampled speakers, or come from our OWN generated audio. Avoid a model's
  single-speaker stock voices that are a specific real person (e.g. a named voice actor's voice) as HER voice. Drop anything a judge links
  to a famous person. Licenses must allow using the outputs to train her on-device model (no NC, no "may not train other models").
  State every license. No model identifiers of the assistant in any file. Never write into ${T}; never commit. Your folder: ${O}/<step>/.
- Judges: Gemini audio models through Venice; tools ${S}/voicepick/judge3.py (full rubric; stages A/B; lines.json beside wav with moods),
  ${S}/voice4/e2a/tools/accent_judge.py (blind accent-only), ${S}/voice4/e2a/tools/balance.py (Venice balance). ~$0.04 per call. The Venice key
  is injected by the proxy: NEVER read, print or store any key. HTTP 402 = out of credit: stop and report. Report the balance (number only).
- Pod ${POD} (RTX PRO 6000 Blackwell 96 GB, $2.69/h) is STOPPED. Talk to it only via python3 ${T}/voice_pod/podio.py exec ${POD} '<sh>' [<=25 s]
  (also up/down). Start: cd ${T}/voice_pod && python3 -c "import podio; print(podio.call('POST','/pods/${POD}/action',{'action':'start'}))";
  stop: same with 'stop'; check: podio.call('GET','/pods/${POD}') (print only status fields). After a stop the container disk (/root/tl:
  venvs, HF cache) is wiped; /workspace persists. Shell is sh: ". /workspace/taylor/env.sh" (creates nothing; recreate /root/tl and
  /root/tl/hf if missing; env.sh sets HF_HOME=/root/tl/hf HF_HUB_ENABLE_HF_TRANSFER=0). Long jobs: setsid nohup ... > /workspace/taylor/
  alive/logs/x.log 2>&1 & and wait with bash ${S}/podwait.sh ${POD} <log> <DONE-marker> '[p]attern' (long Bash timeout, re-run on timeout).
  uv at /usr/local/bin/uv, UV_CACHE_DIR=/root/tl/uvcache UV_LINK_MODE=copy; install templates /workspace/taylor/accent/inst_*.sh and the E1
  Higgs/Dia2 notes in ${S}/voice4/e1/RESULT.md. Pod files only under /workspace/taylor and /root/tl. Never print the Runpod key.
`

const RES = { type: 'object', properties: { report_file: { type: 'string' }, summary: { type: 'string' } }, required: ['report_file', 'summary'] }

const R1 = `${CTX}
YOUR STEP: research the best OPEN expressive TTS "teachers" available now (Dec 2026) for a natural, emotional, lively young woman.
Use WebSearch (load it with ToolSearch "select:WebSearch"; WebFetch may fail DNS here, so rely on search excerpts, model cards via
search, and GitHub/HF pages if fetchable). Cover at least: Chatterbox (and newer variants; "exaggeration" emotion control), Zonos,
Orpheus, Sesame CSM, VibeVoice, IndexTTS2, CosyVoice 3, Qwen3-TTS (instruct emotion), Higgs Audio v2 (expressive, we only tested accent),
Dia2 (nonverbals), Step-Audio-EditX (edits emotion/style of existing audio), Kyutai TTS, Spark-TTS, MOSS-TTSD, Maya1 (emotion tags),
StyleTTS2, Parler-TTS (text-described voices incl. accent), Llasa, OuteTTS, Fish/OpenAudio, F5/E2 (license?), and anything newer and better.
For each: emotional range and control (tags, instruct, exaggeration, reference style), naturalness evidence (benchmarks, demos), how a
voice is made without a real person's reference (text design, sampled speaker, or a reference from our own generated audio), English
accent abilities (any Southern US?), license and whether outputs may train another TTS, GPU/VRAM and speed, install maturity.
Write ${O}/research/TEACHERS.md with a ranked shortlist (top 5) and why.`

const R2 = `${CTX}
YOUR STEP: research the ON-DEVICE side: which engine can run on a mid-range Android phone in real time AND keep emotion/liveliness.
Options to compare: Piper/VITS multi-speaker (moods as speakers; noise_scale/length_scale per utterance), Kokoro fine-tuning (StyleTTS2
style vectors: could moods be style vectors? community training code status), Matcha-TTS, sherpa-onnx supported models (VITS, Matcha,
Kokoro, Kitten, any new expressive small models), small LLM-based TTS that can run on phones (e.g. via ONNX/NNAPI/QNN; sizes, RTF),
and hybrid ideas (phone engine + prosody/emotion controls, nonverbals like laughs/sighs as separate clips). Use WebSearch (load it with
ToolSearch "select:WebSearch"). Also read the app's current speech path read-only (${T}/live/js/voice.js, speech-worker.js) and say how each
option would plug in. Recommend one engine with the reasons, the training data it needs (hours, per-mood split), and the expected quality
ceiling. Write ${O}/research/ON_DEVICE.md.`

const R3 = `${CTX}
YOUR STEP: research the ACCENT route given the new priority (emotion first). Write ${O}/research/ACCENT.md:
(1) For each likely teacher (Chatterbox, Zonos, Orpheus, CSM, VibeVoice, IndexTTS2, CosyVoice3, Qwen3-TTS, Higgs v2, Parler-TTS, StyleTTS2):
can it take phonemes or IPA (so our proven phoneme rewrite can carry the accent), or be steered by text description, or only by a
reference clip? (2) Can a Piper/VITS (or Kokoro) phone model trained on an expressive General American teacher dataset produce the
accent at runtime from rewritten phonemes (tokens are per IPA codepoint)? What would make it reliable (e.g. transcribe the teacher's
audio with a phoneme recognizer such as wav2vec2 espeak-CV so training phonemes match what was really said; include rewritten-phoneme
lines from a phoneme-input teacher)? (3) The fine-tune route on licensed multi-speaker Southern US speech (CC0 Common Voice accent tags;
other permissive corpora with Southern speakers), its cost, and how to guarantee her final timbre is no real speaker (same-speaker bar
against every training speaker). That route needs the user's OK; describe it so the user can decide. Use WebSearch via ToolSearch.`

const PLAN = (r) => `${CTX}
YOUR STEP: plan the bake-off. Read ${O}/research/*.md (summaries: ${JSON.stringify(r)}).
Pick 3-4 teacher candidates that best fit NATURAL + EMOTIONAL + license-clean + no-real-person voice, and that run on the pod within
about 2.5 h total (install + generate). For each: how her voice is designed (text description written from VOICE_PROFILE and Taylor_ID:
young woman 21, rural East Texas, lively, teasing, warm but firm, quick; mid pitch, NOT breathy/sultry/girlish/old; or a sampled speaker
picked by screening; or a designed reference from another model's generated audio), how each of the 7 moods is driven (tags, instruct,
exaggeration, style reference per mood), settings to try, and seeds. Lines: the 7 audition lines with moods in ${S}/voice3/pod/lines.json
(read the moods), plus 3 lines of your own in her voice with strong emotion (a laugh mid-line, an annoyed line, a soft caring line),
standard spelling. Rubric for judging (write it): (a) BLIND emotion recognition per line (judge is NOT told the intended mood; scored
against it), (b) liveliness/not-monotone 1-10, (c) sounds like a real person talking (not reading) 1-10, (d) age fit, (e) personality fit,
(f) accent (lower weight), (g) famous-person check. Pass bar: emotion accuracy >= 5/10 lines, liveliness >= 7, real-person >= 7, age >= 6.
Budget: pod <= 3 h ($8), judges <= $8. Write ${O}/PLAN.md with exact install and run steps for the bake-off worker.`

const BAKE = (plan) => `${CTX}
YOUR STEP: run the bake-off exactly as ${O}/PLAN.md says (planner's summary: ${JSON.stringify(plan)}). Start the pod, install the
candidates (in parallel where safe), design Taylor in each, render all lines in all moods with several seeds/settings, screen locally on
the pod (Whisper WER <= 0.25 on the words, F0 median 165-240 Hz, no clipping/silence glitches), keep the best 2 takes per candidate per
setting, download them to ${O}/bake/<candidate>/ (16 kHz mono wav + the full-rate original + recipe json), and write ${O}/bake/RESULT.md.
Do NOT judge with Venice (the next step does that). STOP the pod when generation is done (verify status EXITED), unless the plan
explicitly needs it for a follow-up, and say so. Pod budget: 3 h.`

const JUDGE = (bake) => `${CTX}
YOUR STEP: judge and decide. Bake-off summary: ${JSON.stringify(bake)}. Read ${O}/PLAN.md (rubric) and ${O}/bake/RESULT.md.
Write a blind emotion judge (model it on accent_judge.py: 16 kHz mono, JSON reply; NOT told the intended mood) that returns per clip:
emotion heard (from: happy, amused/laughing, teasing, annoyed, angry, sad, tender/caring, tired, excited, neutral), intensity 1-10,
liveliness 1-10, real-person-talking 1-10, age estimate, accent heard, girlish/breathy/cartoon flags, famous_person (name or none).
Run all 3 judges, REPS 2, on each candidate's best audition (all lines), and judge3 stage B (REPS 2) on the top 2 candidates.
Budget $8. Rank. Write ${S}/voice3/DECISION4.md (plain short sentences): scorecard, winner (or none), why, and the next steps:
(a) the on-device route (from ${O}/research/ON_DEVICE.md) and how the winner's data would train it with moods,
(b) the accent route (from ACCENT.md), with what needs the user's OK. Copy the best 3 clips per top candidate (and one "all moods"
montage per candidate) to ${O}/listen/ with clear names so the USER can listen and choose. Make sure the pod is STOPPED (verify).
Report total spend this round (pod + judges) and the Venice balance (number only).`

const DEC_SCHEMA = { type: 'object', properties: {
  verdict: { type: 'string' }, winner: { type: 'string' }, scorecard: { type: 'string' },
  listen: { type: 'array', items: { type: 'string' } }, pod_state: { type: 'string' },
  next_steps: { type: 'string' }, spent_usd: { type: 'number' }, venice_balance_usd: { type: 'number' } },
  required: ['verdict', 'winner', 'scorecard', 'listen', 'pod_state', 'next_steps'] }

phase('Research')
const res = await parallel([
  () => agent(R1, { label: 'research:teachers', phase: 'Research', schema: RES }),
  () => agent(R2, { label: 'research:on-device', phase: 'Research', schema: RES }),
  () => agent(R3, { label: 'research:accent', phase: 'Research', schema: RES }),
])
phase('Plan')
const plan = await agent(PLAN(res.filter(Boolean)), { label: 'plan', phase: 'Plan', schema: RES })
phase('Bake-off')
const bake = await agent(BAKE(plan), { label: 'bake-off:pod', phase: 'Bake-off', schema: RES })
phase('Judge')
const dec = await agent(JUDGE(bake), { label: 'judge+decide', phase: 'Judge', schema: DEC_SCHEMA })
return { res, plan, bake, dec }
