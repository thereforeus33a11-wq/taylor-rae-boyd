export const meta = {
  name: 'taylor-voice-accent',
  description: "All 24 Qwen3-TTS auditions came back as General American with a forced or cartoon Southern coat and too high a pitch. Find generation methods that give Taylor an authentic, natural rural Texas accent at the right pitch, run a bake-off on the GPU pod, judge it blind, and recommend",
  phases: [
    { title: 'Research', detail: 'open-weights TTS that can do a real Southern/Texas accent; Qwen prompting levers' },
    { title: 'Bake-off', detail: 'run every lever on the pod, same lines, blind copies' },
    { title: 'Judge', detail: 'blind judges + prosody meter' },
    { title: 'Decide', detail: 'unblind, recommend, next steps' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const T = '/home/user/kyoko-agent/taylor'
const V = `${T}/voice_pod`
const W = `${S}/voice3`
const POD = '2xflndcnslwqgy'

const CTX = `
## Context
Taylor is the user's own original adult character (21), a sunny, confident bike courier from small-town rural Texas who lives on the user's phone. Her trained phone voice (Piper, on-device) will learn from about 3,600 lines generated in ONE designed voice (pipeline in ${V}/, read RUN.md; voice profile ${S}/voice2/VOICE_PROFILE.md; research ${S}/voice2/VOICE_RESEARCH.md). The user: "make sure her voice doesnt sound plain and bland. It has to be correct and plausible given her background, IQ and her personality."
RESULT SO FAR: 24 Qwen3-TTS VoiceDesign auditions (8 descriptions x 3 seeds, design.py, lines in ${S}/voicepick/r5/design/lines.json, audio in ${S}/voicepick/r5/design/) were judged blind by 3 Gemini audio models (${S}/voicepick/judge3.py; results ${S}/voicepick/r5/judge3.log and judge3b.log, unblinding ${S}/voicepick/r5/unblind.json). Every one scored about 2 of 10: the judges heard General American with a forced, inconsistent or cartoon Southern coat, bubbly/girlish, and the median pitch was too high in all of them (240-340 Hz; the meter's band for her is lower). The livelier ones measured BLANDNESS 21-30 (lower = livelier).
HARD RULES: never clone, imitate or convert any real person's voice, and never use a real person's recording as a voice or style reference for generation. Models and their outputs must be licensed so the outputs can train her own voice (Apache-2.0, MIT, CC-BY, or a license that allows it: check and state it). Keep money in mind: the Venice balance pays for the judges (about $0.03 per judge call) and the GPU pod costs $2.69/hour: be efficient, never leave long jobs idle. The Venice key is injected by the network proxy: never read, print or store it.
POD: id ${POD}; use python3 ${V}/podio.py exec ${POD} '<cmd>' 25 (25 s max per call; start long jobs with setsid nohup ... > log 2>&1 < /dev/null & and poll the log), up/down for files. Shell is sh (use . not source). Put everything under /workspace/taylor/accent/ for small files and /root/tl/ for environments, caches and model weights (fast local disk, 100 GB free; source /workspace/taylor/env.sh sets HF_HOME=/root/tl/hf). Don't touch anything else on the pod or the volume. The GPU is an RTX PRO 6000 (96 GB). The existing Qwen3-TTS env is /workspace/taylor/qwen-env (models already downloaded).
Local scratch: ${W}/ only. Never commit anything.`

const SHORT = { type: 'object', properties: {
  candidates: { type: 'array', items: { type: 'object', properties: {
    name: { type: 'string' }, hf_repo: { type: 'string' }, license: { type: 'string' }, size_gb: { type: 'number' },
    how_accent: { type: 'string', description: 'how it is told the accent/voice: description text, tags, respelling...' },
    install: { type: 'string' }, example_call: { type: 'string' }, evidence: { type: 'string', description: 'why we believe it can do a natural Southern US accent; sources' } },
    required: ['name', 'license', 'how_accent', 'evidence'] } },
  qwen_levers: { type: 'string', description: 'concrete prompt and text variants to try with Qwen3-TTS VoiceDesign' },
  respelling_guide: { type: 'string', description: 'how to respell her lines (eye dialect) to push Southern vowels without breaking the ASR check' } },
  required: ['candidates', 'qwen_levers', 'respelling_guide'] }

phase('Research')
const short = await agent(`You are a TTS engineer. ${CTX}
Load WebSearch with ToolSearch ("select:WebSearch"); shell downloads from this container are blocked (the pod can download from Hugging Face and pip).
Find, as of late 2026, the open-weights TTS models most likely to produce a NATIVE-sounding Southern US / Texas accent for a young woman, from a text description of the voice (voice design), from inline tags, or from respelled text, WITHOUT any reference recording of a real person. Look at least at: Maya1 (Maya Research, voice description prompts), Parler-TTS (description), Higgs Audio v2 (scene/speaker descriptions), Orpheus, Dia, Chatterbox, Spark-TTS, IndexTTS2, VibeVoice, CosyVoice 3, Step-Audio-EditX, and newer ones you find. For each: license (outputs usable to train her voice?), size, how accent is controlled, evidence (model cards, demos, papers, community reports) that it can do a real Southern accent, and the exact install and call. Shortlist at most 4, best first.
Also give concrete Qwen3-TTS VoiceDesign levers to try: accent wordings (the docs' own example "Female, Southern US accent, warm and hospitable tone", "Texas accent", Chinese-language instructions such as 美国南方口音 / 德克萨斯口音 since the model was trained largely on Chinese instructions), explicit lower pitch, shorter vs longer instructions; and a respelling guide (eye dialect) for her lines: which words to respell (I/my/time/ride -> Ah/mah/tahm/rahd, -ing -> -in', pen -> pin ...) and how far, so the speech gets Southern vowels while the text we keep for training stays standard (the phone's phonemizer reads standard text; the audio carries the accent). Write ${W}/SHORTLIST.md.`, { label: 'research:models', phase: 'Research', schema: SHORT })

phase('Bake-off')
const bake = await agent(`You run the accent bake-off on the GPU pod. ${CTX}
Shortlist and levers: ${JSON.stringify(short || {}).slice(0, 16000)} (full notes ${W}/SHORTLIST.md).
Use the same 7 audition lines as before (${S}/voicepick/r5/design/lines.json: their order, moods and words), and for each method write per-line wavs <id>_l<i>.wav plus the joined <id>.wav with 0.45 s gaps, exactly like design.py, so judge3.py works unchanged; keep the standard text in lines.json and use respelled text only as the model input where a method uses it.
Run, efficiently (load each model once, batch, stop each process when done):
A. Qwen3-TTS VoiceDesign levers (env and weights already on the pod): about 4 instruction variants (including the docs' own "Southern US accent" phrasing, a Chinese-language instruction, and one short variant), each with an explicit low-mid pitch, x {standard text, respelled text}, 2 seeds each (about 16 auditions).
B. Each shortlisted open model that installs and runs within about 20 minutes of effort: 4-6 auditions each (2-3 voice descriptions x 2 seeds, with respelling if it helps that model). Install into its own venv under /root/tl/. If one fails to install or run, note why and move on.
Then download everything (pack on the pod at 16 kHz 16-bit with sox, xz, then podio down) into ${W}/bake/, make blind copies (random ids b00..bNN, each with its _l<i> files and a lines.json beside them) in ${W}/blind/, a key file ${W}/key_blind.json (blind id -> absolute wav path) and ${W}/unblind.json (blind id -> method, model, variant, seed). Also measure each audition locally with ${S}/voice2/blandness.py (its venv python ${S}/voice2/venv/bin/python) and record median F0. Write ${W}/BAKEOFF.md (what ran, how long, what failed). Leave the pod idle (no processes of yours running) when you finish.`, { label: 'bakeoff:pod', phase: 'Bake-off' })

phase('Judge')
const judged = await agent(`Run the blind judges on the accent bake-off. ${CTX}
Bake-off report: ${String(bake).slice(0, 6000)}
Run: cd ${S}/voicepick && REPS=1 python3 judge3.py ${W}/key_blind.json ${W}/judged.json > ${W}/judge.log 2>&1 (a long run: start it in the background with nohup and poll the log every few minutes with short commands). REPS=1 keeps cost down; if two auditions tie at the top, re-judge just those with REPS=2 into ${W}/judged_top.json. If calls fail with HTTP 402 (no balance), stop and report it. Report the full ranking (the log's summary lines) and the per-model comments for the top 5.`, { label: 'judge:blind', phase: 'Judge' })

phase('Decide')
const decision = await agent(`Decide how Taylor's voice gets its accent. ${CTX}
Judging: ${String(judged).slice(0, 12000)}
Files: ${W}/judge.log, ${W}/judged.json, ${W}/unblind.json, ${W}/BAKEOFF.md, ${W}/SHORTLIST.md.
Unblind and compare methods (mean and best per method, accent_authenticity, overall, expressiveness, pitch, consistency, BLANDNESS). Is any audition good enough to become her voice (target: overall and accent at least 6, expressiveness at least 6, no cartoon or girlish tags, pitch in her band)? If yes: name it, its exact generation recipe (model, description, respelling, seed), and how to generate the 3,600-line dataset with it while keeping ONE voice (clone from its best line with Qwen3-TTS Base, or generate with the same model and seed; check speaker consistency), and what to change in ${V}/dataset.py. If no: say what came closest, why, and the best next experiments (with costs), without breaking the hard rules. Write ${W}/DECISION.md and return it.`, { label: 'decide:accent', phase: 'Decide' })
return { decision }