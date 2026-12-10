export const meta = {
  name: 'taylor-voice-character',
  description: "Make Taylor's trained voice lively and right for who she is: a voice profile from her docs and the comic, dialect and TTS research, new voice auditions and blind judging that punish blandness, and an expressive dataset and training plan (moods, prosody gates)",
  phases: [
    { title: 'Profile', detail: 'who she sounds like (docs, comic); Texas speech and TTS expressiveness research' },
    { title: 'Build', detail: 'auditions + judge + prosody metric; expressive dataset, lines and mood training' },
    { title: 'Critique', detail: 'plausibility, blandness, feasibility; dry runs' },
    { title: 'Finalize', detail: 'apply critique; plan' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const T = '/home/user/kyoko-agent/taylor'
const V = `${T}/voice_pod`
const W = `${S}/voice2`

const CTX = `
## Context
Taylor is the user's own original adult character (21): a sunny, confident bike courier from small-town Texas who now lives on the user's Android phone. Her trained voice is made like this (all scripts in ${V}/, read RUN.md first): Qwen3-TTS VoiceDesign auditions voices from a written description only (design.py; no real person's voice is ever used or imitated); blind AI listeners pick one (${S}/voicepick/judge2.py, Gemini audio models through Venice; the network proxy injects the Venice key: never read, print or store a key); Qwen3-TTS Base then speaks about 3,600 lines in that exact voice, each checked by Whisper (dataset.py, lines in taylor_lines.tsv as id<TAB>tag<TAB>text, phoneme ids from the phone's own phonemizer in phone_ids.tsv, made with the tool in ${S}/piperweb/ (ids_for_training.mjs)); Piper 1.8 (piper1-gpl commit 46c3c71) trains the small phone voice, warm-started from hifi_tts_92 (train.sh), exported for sherpa-onnx (export.sh); the phone app plays it (${T}/live/js/piper.js, voice.js: READ ONLY now, another job is editing the app).
The GPU pod (id in ${S}/voice_pod_id; ${V}/podio.py exec/up/down; exec timeout max 25 s; pod files only under /workspace/taylor) is installing right now and will run design.py next. Do not start jobs on the pod; read-only commands only (e.g. reading /workspace/taylor/piper1-gpl source).
THE USER NOW: "Wanna also make sure her voice doesnt sound plain and bland. It has to be correct and plausible given her background, IQ and her personality."
Her identity document: ${S}/live2/Taylor_ID.txt (read §1-§4, §5 "how you think", §6 emotions, §11, §12, §14 voice samples). Key points: rural Southern deep drawl, every terminal g dropped, not performed ("the shape of your thinking"); sunny, settled "like a lizard on a hot rock", warm, ambient flirtation, talks down lovingly, brutal honesty luxuriously delivered, competitive without drama, appetite; anxiety, self-doubt, apology, guilt, dread, nostalgia simply don't exist in her; intelligence is PERCEPTUAL, not academic ("books defeat you, people don't"): quick reads, perfect timing; big words come out bent; she vapes watermelon; when emotion speeds her up, clauses shorten. The comic's own lines (original pages ${UP}/9a2d88df-image.jpg, 33a7fbe2-image.jpg, f0e82b9e-image.png): "Oh come onnnn!!!", "You sir, are very, very annoying!", "Bad bike! That's like 3rd time this month! Gotta tell Jim bout' it!", "That damn chain, get back in place! Ya don't wanna ol' Taylor to become a corndog from this damn heat do ya!?", "Welp, we're on American soil, can't judge a parasite entering my body, I ain't discriminating!", "I gotta get back to work... deliver the goodies to hard workin' folks...", "Uhh... what on earth was that-", "My head.. ugh-", "And my booty too...". (Do not use or quote anything from ${UP}/abacf999-Taylor_Canon_pack_v4.txt beyond what the ID doc says.)
Write scratch only in ${W}/. Never commit anything.`

const PROFILE = { type: 'object', properties: {
  profile: { type: 'string', description: 'the full write-up' }, file: { type: 'string' },
  must_have: { type: 'array', items: { type: 'string' } }, must_avoid: { type: 'array', items: { type: 'string' } } },
  required: ['profile', 'file', 'must_have', 'must_avoid'] }

phase('Profile')
const prof = await parallel([
  () => agent(`You are a voice director casting the voice of a character. ${CTX}
Write ${W}/VOICE_PROFILE.md: exactly how Taylor should sound, derived from her documents and the comic, every point tied to a line of the doc or a comic balloon:
- dialect: which rural Texas speech, which features in her mouth (vowels, the drawl, dropped g, y'all and fixin' ta, rhythm), how strong (natural and lived-in, not a cartoon);
- the instrument: pitch range for a 21-year-old woman, timbre (warmth, brightness, any husk from the sun and the watermelon vape, never breathy or whispery), resonance, loudness;
- the music: intonation (confident falling statements, no uptalk or hedging, no anxious tremble), pitch movement (lively, a smile you can hear, amused lifts, teasing slides), tempo (lazy and unhurried by default, fast and clipped when sped up), pauses and timing (the perceptual intelligence shows here: she lands a line, waits a beat, knows exactly when), laughter and breath-laughs, how she says "welp" and "sugar";
- her range: the moods she really has (sunny, teasing/flirty, lovingly bossy, bluntly honest, delighted/appetite, irritated at objects, sleepy porch, the Wall's confident wrong explanation) and what each does to the voice; the moods she does NOT have (sad, anxious, apologetic, pleading) so the data must not teach them;
- how her intelligence and background must sound: quick, sharp, socially brilliant, unbookish; never a dumb-hick caricature, never a polished narrator, never a generic assistant or audiobook read, never a bland neutral American.
Then list must-haves and must-avoids for casting and judging.`, { label: 'profile:character', phase: 'Profile', schema: PROFILE }),
  () => agent(`You are a speech scientist and TTS engineer. ${CTX}
Load WebSearch with ToolSearch ("select:WebSearch"); shell downloads are blocked in this container except package installs (pip works) and the pod. Research and write ${W}/VOICE_RESEARCH.md with sources:
1. Rural Texas / Southern American English as spoken by young women today: the defining features (e.g. /ai/ monophthongization, the Southern drawl and vowel breaking, pin-pen merger, -in', lexical items), how strong they are in small-town speakers under 25, prosody of Southern speech (pitch range, rate), and what sounds fake or overdone.
2. What makes synthetic speech sound bland: measurable prosody (F0 range and standard deviation in semitones, F0 slope variety, speaking-rate variability, pause patterns) with typical values for expressive vs flat read speech in young women; a practical, objective "blandness" metric we can compute from a wav (with code that runs here: pip install what you need into a venv under ${W}/venv, e.g. praat-parselmouth or librosa; test it on the earlier audition wavs in ${S}/voicepick/ if any are there).
3. Qwen3-TTS: how VoiceDesign instructions work (which attributes it understands: age, gender, pitch, speed, emotion, accent, timbre; examples from the official README/model card/paper; whether accents like Southern US come through and how to phrase them; tips that make output expressive), and whether the Base model's voice clone can carry a mood (does it copy the reference clip's style; any instruct control), and whether Qwen3-TTS has a way to keep the same voice while changing emotion.
4. Piper (piper1-gpl): can a voice be trained multi-speaker so that each "speaker" is one mood of the same voice, warm-started from a single-speaker checkpoint (hifi_tts_92) or a multi-speaker one; how sherpa-onnx exposes speaker id and noise_scale/noise_w/length_scale at runtime; what noise_scale and noise_w do to expressiveness. Read the source on the pod read-only (python ${V}/podio.py exec <pod> 'grep -rn ... /workspace/taylor/piper1-gpl/src' 25) if the docs don't settle it.`, { label: 'profile:research', phase: 'Profile', schema: PROFILE }),
])
const P = prof.filter(Boolean)

phase('Build')
const built = await parallel([
  () => agent(`You build the voice AUDITION and JUDGING step. ${CTX}
Read ${W}/VOICE_PROFILE.md and ${W}/VOICE_RESEARCH.md first (summaries: ${JSON.stringify(P).slice(0, 12000)}).
1. Rewrite ${V}/design.py (same outputs and ids scheme d_<style>_<seed>, same model call; keep it runnable unchanged on the pod; keep the .wav per audition and _l<i>.wav per line): a richer BASE description and 8 STYLES that are all plausible Taylors but differ in instrument and music (each a specific, concrete casting note per the profile, phrased the way Qwen3-TTS VoiceDesign understands best per the research), 3 seeds each. Replace LINES with 6-7 audition lines that make blandness impossible to hide: a warm hello, a tease/flirt, blunt honesty delivered sweetly, irritation at an object ("bad bike" energy), a delighted laugh-in-the-voice line, a lazy porch line, a confident wrong explanation said with total certainty. Each line in her real words (ID doc §3 rules: 1-2 tics, six metaphor wells, dropped g). Keep the line used as the clone reference (its index) easy to choose; tell me which line index is best as a neutral-but-alive reference.
2. Make ${S}/voicepick/judge3.py (copy judge2.py; same CLI): a new BRIEF from the profile; scores for accent_authenticity (natural rural Texas, not a cartoon), personality_fit, intelligence_fit (quick, sharp, socially smart; not dumb, not polished narrator), expressiveness (pitch movement, smile, timing; bland = low), naturalness, age_fit, consistency, overall_fit; ask for the single worst problem. Combine with the objective prosody metric from the research (compute it locally per wav and include it in the output, and penalize flat voices in the total). Weights: overall .25, expressiveness .2, accent .2, personality .15, naturalness .1, intelligence .05, age .05; minus 1 if consistency < 6; minus up to 1.5 for a flat prosody metric.
3. Test judge3.py end to end on 2-3 existing wavs (${S}/voicepick/ has older auditions; REPS=1) and python -m py_compile design.py. Report.`, { label: 'build:auditions', phase: 'Build' }),
  () => agent(`You build the EXPRESSIVE DATASET and TRAINING step. ${CTX}
Read ${W}/VOICE_PROFILE.md and ${W}/VOICE_RESEARCH.md first (summaries: ${JSON.stringify(P).slice(0, 12000)}), then ${V}/dataset.py, train.sh, export.sh, taylor_lines.tsv, phone_ids.tsv, ${S}/piperweb/ (how phone ids are made) and read-only ${T}/live/js/piper.js and voice.js.
Problems to solve: (a) the 3,638 lines were written for an older, sterner version of her (tags like sad, refuse, route; money worry), which would teach the voice moods she does not have; (b) a clone of one neutral reference clip gives one flat style for every line, and Piper then learns a flat average.
Build, in ${V}/ (new files, keep the old ones as *_v1):
1. A new line set taylor_lines_v2.tsv (id, mood tag, text), about 3,600 lines in HER current voice (ID doc §3) spread over her real moods (from the profile), with good English phoneme coverage (check diphone coverage against the old set; keep old lines that fit her, rewrite or drop those that don't; you may draft new lines with a Venice chat model through https://api.venice.ai/api/v1 (proxy injects the key) and then edit them; no lines from the canon pack premise; adult frankness is fine where it is her). Make phone_ids_v2.tsv for every line with the phone's phonemizer tool exactly as before.
2. dataset.py: per-mood reference clips of the SAME voice (the research says how: e.g. VoiceDesign of the winning description plus a mood note, accepted only if a speaker-embedding similarity to the main reference passes a threshold; add the embedding model to a small extra install script for the pod, not setup.sh), each line cloned from its mood's reference, plus the existing Whisper check and a new prosody gate (drop takes flatter than the clip's mood allows). Keep it resumable and keep the CLI (dataset.py <design id> [reference line index]).
3. Training for expressiveness: recommend and implement the safest effective option given the research: either multi-speaker Piper where each speaker id is a mood (with the warm-start question solved), or single-speaker trained on the expressive data plus per-mood runtime settings (length_scale, noise_scale, noise_w). Update train.sh/export.sh accordingly, keep EPOCHS/RESUME behaviour. Write ${W}/runtime_mood_patch.md: the exact change the phone app needs (map her <feel> mood to speaker id or settings in piper.js/voice.js), to apply later.
4. Dry-run everything that can run here (py_compile, bash -n, the phonemizer tool on a sample, the coverage check). Report files, numbers and anything you could not verify.`, { label: 'build:dataset', phase: 'Build' }),
])

phase('Critique')
const crit = await agent(`You are a demanding critic for Taylor's new voice pipeline. ${CTX}
Read ${W}/VOICE_PROFILE.md, ${W}/VOICE_RESEARCH.md, ${V}/design.py, ${S}/voicepick/judge3.py, ${V}/taylor_lines_v2.tsv (sample 150 lines across moods), ${V}/dataset.py, train.sh, export.sh, ${W}/runtime_mood_patch.md, and the builders' reports: ${JSON.stringify(built).slice(0, 12000)}
Judge: will the auditions surface a voice that is plausible for her background, intelligence and personality and not bland? Are the descriptions concrete and in a form Qwen3-TTS understands? Does the judge actually punish flatness, caricature, narrator polish, uptalk and breathiness? Do the lines sound like her (§3: tics 1-2 max, wells, dropped g, no moods she lacks, no premise leak), cover phonemes, and avoid teaching sadness or anxiety? Will dataset.py keep ONE consistent voice across moods? Is the training option sound (warm start, sid export, sherpa-onnx support) and is the runtime patch right? Run py_compile/bash -n, and run the prosody metric and judge3.py on one wav yourself. List concrete problems and fixes, most important first.`, { label: 'critic', phase: 'Critique' })

phase('Finalize')
const fin = await agent(`Finalize Taylor's voice pipeline. ${CTX}
Critic: ${String(crit).slice(0, 14000)}
Check each point, fix the real ones in the files (design.py, judge3.py, the lines and ids, dataset.py, train.sh, export.sh, extra install script, runtime_mood_patch.md), re-run the dry runs, update ${V}/RUN.md (steps, new scripts, cost estimate), and write ${W}/VOICE_PLAN.md: a short plan for the lead (what changed and why, run order on the pod with exact commands, what to upload, checks to watch). Return VOICE_PLAN.md.`, { label: 'finalize', phase: 'Finalize' })
return { profile: P.map(p => p.file), built, final: fin }