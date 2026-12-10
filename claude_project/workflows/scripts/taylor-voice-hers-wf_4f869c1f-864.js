export const meta = {
  name: 'taylor-voice-hers',
  description: 'Find licensed real source voices (public domain / CC0 / CC-BY Southern US women), verify licences, get a GPU, clone and re-shape them in expressive teachers until the voice is distinctly hers, judge emotion, liveliness, accent and distinctness, optional accent fine-tune, package clips, stop the pod',
  phases: [
    { title: 'Find', detail: 'four source sweeps in parallel, plus GPU and teacher installs' },
    { title: 'Vet', detail: 'adversarial licence and provenance check of the top candidates' },
    { title: 'Shortlist', detail: 'primary sources and blend partners, reference clips' },
    { title: 'Build', detail: 'pod: timbre variants, re-performed in 7 moods + 3 emotional lines' },
    { title: 'Judge', detail: 'blind emotion, liveliness, naturalness, accent, age, speaker-ID distinctness' },
    { title: 'Accent', detail: 'only if the accent falls short: multi-speaker Southern fine-tune, re-judge' },
    { title: 'Decide', detail: 'rank, listen pack, decision doc, pods stopped' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const T = '/home/user/kyoko-agent/taylor'
const O = S + '/voice7'
const POD0 = '2xflndcnslwqgy'

const CTX = `
CONTEXT (read before acting)
- Taylor Rae Boyd, 21, the user's OWN original comic character: a bike courier from rural East Texas; quick-witted and sharp, warm but
  firm, teasing, tough, lively. Identity: ${T}/docs/Taylor_ID.txt (section 5-A: how she talks). Voice target: ${S}/voice2/VOICE_PROFILE.md.
- The user on the earlier voices (Kokoro, Qwen "b22"): "flat, monotone and has no life to it. It doesn't have any emotion in it. I want
  her voice to be natural." Priorities: (1) natural, emotional, alive; (2) a young woman about 21; (3) a believable rural East Texas
  accent; (4) fits her personality.
- THE USER'S NEW INSTRUCTION (5 Dec 2026), verbatim: "Need ya to find a voice and or train her voice on a person's voice you can use.
  Either way we will mod it so it isnt gonna be the same as the source." and "Want her voice to be distinctly hers." The user also said
  YES to (a) using real recordings to calibrate the judges and (b) fine-tuning on many real Southern speakers (the E3 route,
  ${S}/voice6/research/ACCENT.md section 3).
- So the OLD rule "never use a real person's recording" is REPLACED by these rules:
  1. A real person's recording may be a SOURCE only if its licence clearly allows reuse including commercial use and derivatives:
     public domain (LibriVox recordings are dedicated to the public domain; US federal government works), CC0, or CC-BY (attribution
     recorded). Not allowed: NC, ND, SA (avoid share-alike), research-only, custom terms that forbid voice cloning / TTS / AI training,
     unclear or missing licences, or uploads by someone who is not the speaker or rights holder. AI-generated voices are not sources.
  2. Never a celebrity, public figure, or well-known actor / voice actor / streamer / YouTuber, nor anyone a judge links to a famous
     person. The speaker must be an adult. Never try to identify anonymous speakers (Common Voice / GLOBE terms).
  3. Record provenance for every source: URL, licence plus quoted licence evidence, the speaker label as published, retrieval date,
     file sha256, duration. Keep ${O}/SOURCES.json and ${O}/CREDITS.md (attribution lines for CC-BY) up to date.
  4. The final voice must be DISTINCTLY HERS: changed so it is not the same as any source (timbre change, blending sources,
     re-performance by an expressive model, optionally the multi-speaker accent fine-tune), and proven with two speaker-verification
     models (bars calibrated as in ACCENT.md section 3.5) plus the famous-person question. Naturalness must not suffer from the change.
  5. Models must have licences that allow using their outputs to train her phone voice (no NC; no "may not improve other models":
     IndexTTS2/2.5, Fish S1/S2 and F5 weights are out). State every licence. Chatterbox's inaudible watermark stays in.
- Earlier work to reuse (read it, do not repeat it): ${S}/voice6/research/TEACHERS.md (expressive teachers ranked), ON_DEVICE.md (phone
  engine: Piper/VITS via sherpa-onnx, moods as speakers), ACCENT.md (accent routes, GLOBE_V2 metadata scan, E3 plan, timbre checks),
  ${S}/voice6/PLAN.md (teacher candidates, install recipes, rubric), ${S}/voice6/plan/ (lines10.json = 7 moods + 3 emotional lines; pod
  drafts), ${S}/voice6/bake/ (pod scripts). History: ${S}/voice3/DECISION2.md, ${S}/voice4/*/RESULT.md (phoneme accent rewrite works),
  ${S}/voice4/e1/RESULT.md (Higgs/Dia2 installs).
- Judges (Gemini audio via Venice, roughly 0.013 USD per model call, 3 models per clip):
  ${O}/tools/screen_judge.py  (blind screening of real source recordings; no transcript needed; tested OK),
  ${O}/tools/emotion_judge.py (BLIND emotion recognition of generated lines; told the words, never the mood),
  ${S}/voice4/e2a/tools/accent_judge.py (blind accent; needs the exact lines), ${S}/voicepick/judge3.py (full rubric),
  ${S}/voice4/e2a/tools/balance.py (Venice balance), ${S}/voice2/blandness.py (prosody / monotone meter).
  The Venice key is injected by the proxy: NEVER read, print or store any key. HTTP 402 = out of credit: stop and report.
  Venice balance was about 29 USD; this whole round may spend at most 12 USD on judges. Report the balance as a number only.
- Network from this container: huggingface.co, librivox.org, archive.org (search and metadata; file downloads redirect to
  ia*.us.archive.org which may be blocked here, then download on the pod), freesound.org + cdn.freesound.org (HQ mp3 previews need no
  login), opengameart.org, commons.wikimedia.org + upload.wikimedia.org, api.venice.ai, api.runpod.io, docs.runpod.io. The pod has open
  internet. WebSearch works (load it with ToolSearch "select:WebSearch"); WebFetch may fail, use curl. ffmpeg is installed here.
- GPU pod: the pod id to use is in ${O}/POD.txt (the GPU step writes it). Original pod ${POD0} (RTX PRO 6000 96 GB, 2.69 USD/h, data
  centre EUR-IS-1) mounts NETWORK VOLUME pzgwdzite9 at /workspace (persists); its host recently had no free GPU. Talk to a pod only via
  python3 ${T}/voice_pod/podio.py exec <pod> '<sh>' [timeout <= 25 s] (also "up" / "down" for files). podio.call('GET','/pods/<id>')
  for status (print only status fields, never env). After a stop the container disk (/root/tl: venvs, HF cache) is wiped; /workspace
  persists. Shell is sh: ". /workspace/taylor/env.sh" (recreate /root/tl and /root/tl/hf if missing). Long jobs: setsid nohup ... >
  /workspace/taylor/voice7/logs/x.log 2>&1 & and wait with bash ${S}/podwait.sh <pod> <log> <DONE-marker> '[p]attern' (long Bash
  timeout; re-run on timeout). uv at /usr/local/bin/uv, UV_CACHE_DIR=/root/tl/uvcache UV_LINK_MODE=copy. Pod files only under
  /workspace/taylor and /root/tl. Never print the Runpod key. Pod budget for this whole round: about 8 GPU-hours. Only ONE agent does
  GPU work on the pod at a time; source finders may use it only to download files into /workspace/taylor/voice7/dl, never to start,
  stop or run GPU jobs.
- Housekeeping: your folder is ${O}/<your step>/. Never write into ${T}; never commit; no assistant model identifiers in any file.
  Reports in plain, short sentences.
`

const CAND = { type: 'object', properties: {
  report_file: { type: 'string' }, summary: { type: 'string' }, judge_usd: { type: 'number' },
  candidates: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, kind: { type: 'string' }, title: { type: 'string' }, url: { type: 'string' },
    license: { type: 'string' }, license_evidence: { type: 'string' }, speaker_label: { type: 'string' },
    minutes_available: { type: 'number' }, sample_wav: { type: 'string' },
    southern_us: { type: 'number' }, native_rural_texan: { type: 'number' }, liveliness: { type: 'number' },
    natural_talking: { type: 'number' }, expressiveness: { type: 'number' }, recording_quality: { type: 'number' },
    age_est: { type: 'number' }, famous: { type: 'string' }, notes: { type: 'string' } },
    required: ['id', 'url', 'license', 'license_evidence', 'sample_wav', 'southern_us', 'native_rural_texan', 'liveliness', 'natural_talking', 'recording_quality'] } } },
  required: ['report_file', 'summary', 'candidates'] }

const COMMON_FIND = `For EVERY kept candidate: save the screened sample as ${O}/find_KEY/samples/<id>.wav (30-45 s, 16 kHz mono, one speaker)
and the original download beside it; record the licence evidence (quote the licence text and give the page URL), the speaker label
as published, the minutes of clean audio available from that speaker, and the screen_judge.py summary numbers. Keep at most 8
candidates, female only, age estimate 18-40, no famous-person match, ranked by southern_us + native_rural_texan + liveliness +
natural_talking + 0.5 x recording_quality. Write ${O}/find_KEY/REPORT.md. Return judge_usd (your judge spend).`

const FINDERS = [
  { key: 'librivox', usd: 2.5, task: `find PUBLIC-DOMAIN source voices on LibriVox (librivox.org API + archive.org). Target: women whose NATURAL
speech is Southern US, ideally Texas / East Texas, else Louisiana, Oklahoma, Arkansas, Mississippi, Alabama, Georgia, Tennessee;
younger-sounding (20s-30s); lively. Best of all: readers in LibriVox dramatic works, plays and dialogue-heavy books who act characters
(expressive, emotional), as long as their own base voice is naturally Southern (a put-on character accent is not enough). Search:
WebSearch (e.g. "librivox reader Texas", "librivox southern accent female reader", LibriVox forum threads), the LibriVox API
(api/feed/audiobooks, reader pages), archive.org advancedsearch for librivox items. For each promising reader, download 1-3 short
sections, cut 30-45 s of clean solo speech with ffmpeg, and screen with screen_judge.py (REPS 1). Licence evidence: LibriVox's public
domain dedication plus the item page.` },
  { key: 'globe', usd: 3, task: `find CC0 source voices in GLOBE_V2 (huggingface.co MushanW/GLOBE_V2, CC0, a cleaned subset of Common Voice 14
English; ACCENT.md section 3.1 has the metadata scan; files in ${S}/voice6/research/accent_dl/globe). Pull audio only for chosen speakers
(parquet row groups via HTTP range requests, or only the needed shards). (a) The tagged Southern women (11 ids, including the two New
Orleans women with about 14 minutes each). (b) Mining: sample untagged "United States English" women in their twenties (then thirties)
with at least 2 minutes of audio; join 30-45 s per speaker; pre-screen cheaply if you can (for example the PRICE /ai/ -> [a:] and pin/pen
checks with the espeak wav2vec2 CTC recogniser, on CPU here or on the pod), then screen_judge.py (REPS 1) on the most Southern-sounding
40 or so. These speakers also seed the accent fine-tune pool: write ${O}/find_globe/SOUTHERN_POOL.json listing every speaker (any
gender) you judge Southern, with minutes and the evidence.` },
  { key: 'acting', usd: 2, task: `find CC0 / CC-BY recordings by voice actors or volunteers: Freesound (search terms like southern accent female,
texas accent woman, cowgirl voice, country girl, southern drawl, redneck woman; licence filter Creative Commons 0 or Attribution only;
HQ mp3 previews at cdn.freesound.org need no login), OpenGameArt voice packs (CC0 / CC-BY only), Wikimedia Commons spoken audio and
oral histories released CC0 / CC-BY / public domain (Texas or Southern women), and any other site with clear CC0 / CC-BY voice packs
that this container (or the pod) can reach. Especially valuable: EXPRESSIVE lines (laughing, annoyed, teasing, caring) by ONE female
speaker with a natural Southern accent. Reject packs whose uploader is not clearly the speaker or rights holder, AI voices, and anything
NC / ND / SA. For each candidate: download, cut 20-45 s of the speaker, screen with screen_judge.py (REPS 1).` },
  { key: 'datasets', usd: 2.5, task: `sweep permissive speech DATASETS for usable Southern US women, expressive if possible: LibriTTS-R and MLS
English (CC BY 4.0; their reader ids are LibriVox readers, so look for Southern readers), Hi-Fi TTS (CC BY 4.0), Emilia-YODAS (CC BY 4.0;
check whether it is gated; if gated, say so and skip; it contains public figures, so be strict on rule 2), CREMA-D (acted emotions; check
the real licence terms and whether commercial use is allowed; any Southern-sounding actresses?), JL-Corpus, and any other dataset with
an explicit CC0 / CC-BY / public-domain licence and accent or region metadata (search Hugging Face and the web). Excluded on licence:
EARS, Expresso, RAVDESS, TESS, ESD, MSP-Podcast, original Emilia. datasets-server.huggingface.co is blocked; use huggingface.co
resolve / parquet URLs. For each promising speaker: download only what you need, cut 30-45 s, screen with screen_judge.py (REPS 1).` },
]

const FIND = (f) => `${CTX}
YOUR STEP: ${f.task}
${COMMON_FIND.split('KEY').join(f.key)} Spend at most ${f.usd} USD on judges.`

const VET_SCHEMA = { type: 'object', properties: {
  verdict: { type: 'string', enum: ['clean', 'doubtful', 'reject'] }, reasons: { type: 'string' },
  license_confirmed: { type: 'string' }, attribution: { type: 'string' } }, required: ['verdict', 'reasons'] }

const VET = (c) => `${CTX}
YOUR STEP: try to REFUTE that this candidate source may be used under the rules above. Candidate (from a finder; do not trust it):
${JSON.stringify(c)}
Check for yourself (fetch the pages with curl or search; read the actual licence text):
(1) the licence really is public domain / CC0 / CC-BY, with no NC, ND or SA, and no extra terms forbidding voice cloning, TTS, AI
    training or commercial use;
(2) the uploader is the speaker or the rights holder (not a re-upload; not ripped from TV, film, games or YouTube unless that original
    itself was released CC-BY by its rights holder);
(3) the speaker is an adult and not a public figure or well-known performer (search a published name or handle, but never try to
    identify an anonymous Common Voice / GLOBE speaker);
(4) the sample is one human speaker, not AI-generated.
Default to "reject" if you cannot confirm a point; "doubtful" if it is probably fine but one point is unconfirmed. Give the exact
attribution line if it is CC-BY. Do not spend on judges. Write nothing outside ${O}/vet/.`

const SHORT_SCHEMA = { type: 'object', properties: {
  ok: { type: 'boolean' }, primaries: { type: 'array', items: { type: 'string' } }, blends: { type: 'array', items: { type: 'string' } },
  report_file: { type: 'string' }, summary: { type: 'string' }, judge_usd: { type: 'number' } },
  required: ['ok', 'primaries', 'report_file', 'summary'] }

const SHORT = (cands) => `${CTX}
YOUR STEP: choose the sources. Candidates from four sweeps, with screening scores and the licence verdicts of independent vetters:
${JSON.stringify(cands)}
Use only candidates whose vet verdict is "clean" (a "doubtful" one only as a blend partner, and say why). If scores are close, run a
head-to-head with screen_judge.py REPS 2 on up to 6 clean candidates (at most 1 USD).
Pick 2-3 PRIMARY sources: female, adult, most Southern / East Texas + lively + natural + good recording quality, with enough clean
audio for a 10-20 s reference (more is better; emotional speech is a plus). Pick 2-3 BLEND partners: clean, female, voices that, mixed
with a primary, move the timbre toward Taylor (early 20s, mid pitch, bright, a little rasp, warm, firm; not breathy, girlish or sultry).
Prepare for each pick, in ${O}/shortlist/refs/<id>/: a 10-20 s clean reference (loudness-normalised, mono, 24 kHz or more), plus 3-5
extra emotional snippets if the source has them, plus the source's transcript for each clip if known. Write ${O}/shortlist/SHORTLIST.md
and update ${O}/SOURCES.json and ${O}/CREDITS.md. If NO candidate is clean, say so plainly, set ok=false and stop.`

const GPU_SCHEMA = { type: 'object', properties: {
  pod_id: { type: 'string' }, gpu: { type: 'string' }, pod_state: { type: 'string' }, created_new_pod: { type: 'boolean' },
  teachers_ok: { type: 'array', items: { type: 'string' } }, teachers_failed: { type: 'array', items: { type: 'string' } },
  report_file: { type: 'string' }, summary: { type: 'string' } },
  required: ['pod_id', 'pod_state', 'teachers_ok', 'report_file', 'summary'] }

const GPU = `${CTX}
YOUR STEP (runs while others search for sources): get a working GPU pod and install the teachers and helper tools.
1. Try to start ${POD0}: python3 -c "import sys; sys.path.insert(0,'${T}/voice_pod'); import podio; print(podio.call('POST','/pods/${POD0}/action',{'action':'start'}))".
   If it fails with "not enough free GPUs", retry every 90 s for up to 10 minutes.
2. If it still cannot start, create a NEW pod in data centre EUR-IS-1 that mounts the same network volume pzgwdzite9 at /workspace,
   with image runpod/pytorch:2.1.0-cu1320-torch280-ubuntu2404 (or the closest PyTorch 2.8 / CUDA 12.8+ image), container disk 120 GB,
   SECURE cloud, name "taylor-voice-2". GPU preference: RTX PRO 6000 Blackwell, H200, H100 (any form factor), A100 80GB, L40S,
   RTX 6000 Ada. Work out the create-pod request from docs.runpod.io and from the GET shape of ${POD0} (this API is
   https://api.runpod.io/v2 through podio.call). Never terminate or change ${POD0} or its volume; touch no other pod. Check that the exec
   call works on the new pod. If EUR-IS-1 has no usable GPU at all, keep retrying both routes for up to 30 more minutes, then report
   pod_state "no-gpu" (do not create a volume elsewhere).
3. Write just the pod id to ${O}/POD.txt, and GPU type, cost per hour and start time to ${O}/gpu/POD.md.
4. Install (venvs under /root/tl, models cached under /root/tl/hf) the teachers from ${S}/voice6/PLAN.md: Chatterbox (+ Turbo, and its
   voice-conversion model if the package has it), ZONOS3-Mini, VoxCPM2, Ming-3.0-tts-0.5b; Higgs Audio v2 only as a reserve if two of
   those fail. Also one helper venv with faster-whisper (large-v3 or turbo), speechbrain ECAPA (speechbrain/spkrec-ecapa-voxceleb),
   microsoft/wavlm-base-plus-sv, praat-parselmouth, pyworld, librosa, soundfile; and an espeak wav2vec2 phoneme CTC model
   (facebook/wav2vec2-lv-60-espeak-cv-ft) for accent mining. Keep the install scripts in /workspace/taylor/voice7/inst/ (so a restart can
   re-run them) with copies in ${O}/gpu/.
5. Smoke-test each teacher with one short line cloned from a clip of OUR OWN generated audio (any voice5/voice6 clip on disk here), and
   test each helper. Record per teacher: works or failed (and why), VRAM, seconds per line, and the exact Python call that works
   (voice reference, speaker embedding access, emotion controls). Write ${O}/gpu/INSTALL.md.
6. Leave the pod RUNNING for the next steps (they start soon) unless everything failed; in that case stop it and verify EXITED.`

const BUILD_SCHEMA = { type: 'object', properties: {
  report_file: { type: 'string' }, summary: { type: 'string' }, pod_state: { type: 'string' }, pod_hours: { type: 'number' },
  variants: { type: 'array', items: { type: 'object', properties: {
    name: { type: 'string' }, teacher: { type: 'string' }, recipe: { type: 'string' }, dir: { type: 'string' },
    sv_nearest_source_ecapa: { type: 'number' }, sv_nearest_source_wavlm: { type: 'number' } }, required: ['name', 'teacher', 'dir'] } } },
  required: ['report_file', 'summary', 'pod_state', 'variants'] }

const BUILD = (short, gpu) => `${CTX}
YOUR STEP: build "distinctly hers" voices on the pod (id in ${O}/POD.txt). Inputs: ${O}/shortlist/SHORTLIST.md and refs (shortlist:
${JSON.stringify(short)}), ${O}/gpu/INSTALL.md (GPU step: ${JSON.stringify(gpu)}), and the lines in ${S}/voice6/plan/lines10.json
(7 moods + 3 emotional lines; use those moods and words).
Make 4-6 TIMBRE VARIANTS, each with an exact recorded recipe:
- V-mod: one primary with a moderate timbre change applied to its reference (praat-parselmouth "Change gender": formant shift ratio
  about 1.03-1.10 and/or pitch +0.5 to +2 semitones, pitch range kept or widened; pyworld as the alternative), then RE-PERFORMED by the
  teachers (each teacher clones from the modified reference, which also washes out processing artefacts).
- V-blend: two sources blended. Where a teacher exposes a speaker embedding (Chatterbox voice-encoder conditionals, ZONOS3 speaker
  embedding), interpolate (for example 60/40 and 50/50); otherwise build the reference by converting one source's clip toward the other
  with Chatterbox VC (or the closest MIT / Apache VC model), then clone.
- V-mod+blend: both together.
Render every line in every variant with the 2-3 best working teachers, driving emotion with each teacher's own controls (Chatterbox
exaggeration / cfg_weight per mood and Turbo tags like [laugh] [sigh]; ZONOS3 emotion controls; VoxCPM2 / Ming instruct or emotion
tasks) and per-mood references where useful (the source's own emotional snippets, timbre-changed the same way). Two seeds or settings
per line.
Screen on the pod: faster-whisper WER <= 0.25, F0 median 165-260 Hz, no clipping, long silences or warble. Then a QUICK distinctness
pre-check: ECAPA and WavLM-SV cosine between each variant (centroid of its clips) and each source (centroid of the source's clean
clips), next to the same-speaker cosine between two halves of each source's own audio. A variant that is about as close to a source as
the source is to itself is NOT hers: push the change further (more formant or pitch shift, another blend partner or ratio) and re-run.
Keep the best 2 takes per line per variant per teacher. Download to ${O}/build/<variant>/<teacher>/ as 16 kHz mono wav plus the full-rate
original and recipe.json (sources, changes, teacher, settings, seeds). Write ${O}/build/RESULT.md. Leave the pod RUNNING (the judge step
needs it). Pod time for this step: at most 3 h.`

const JUDGE_SCHEMA = { type: 'object', properties: {
  report_file: { type: 'string' }, summary: { type: 'string' }, passing: { type: 'array', items: { type: 'string' } },
  best_accent_passing: { type: 'number' }, need_accent_finetune: { type: 'boolean' }, judge_usd: { type: 'number' } },
  required: ['report_file', 'summary', 'passing', 'need_accent_finetune'] }

const JUDGE = (build) => `${CTX}
YOUR STEP: judge the built voices. Build summary: ${JSON.stringify(build)}. Read ${O}/build/RESULT.md. Your folder: ${O}/judge/.
1. Calibrate (allowed now): run emotion_judge.py and accent_judge.py on 6-10 REAL clips from the vetted sources (their natural speech,
   with transcripts) as anchors, plus 2 flat anchors: "${S}/drive_pkg/upload/04/clips to listen to/1_E2a_kokoro_vowel_rewrite_rwA_accent5.0.wav"
   and "${S}/drive_pkg/upload/04/clips to listen to/3_E2b_her_b22_timbre_hybrid_H_l1_7lines_accent2.0.wav" (their lines are in ${S}/voice4).
   Report what real Southern speech and the flat anchors score.
2. Blind emotion: emotion_judge.py (REPS 1) on every line of every variant x teacher (best take per line if a cheap local pre-pass is
   needed to stay in budget). Per voice: emotion accuracy over the 10 lines, liveliness, real_person, naturalness, age, flags, famous.
3. Accent: accent_judge.py on a 4-line montage per voice (REPS 2 for the top 6).
4. Prosody: blandness.py on the 7 mood lines (pitch contrast across moods; bright and flare lines above the sleepy one).
5. Distinctness (on the pod), two models (ECAPA and WavLM-SV). Calibrate the same-person bar as ACCENT.md section 3.5: same-speaker
   cosines from each source's own clips; different-speaker cosines among the sources plus about 30 GLOBE women; bar = max(EER threshold,
   1st percentile of same-speaker). A voice (centroid of 10+ clips across moods) passes only if it is below the bar against EVERY source
   on BOTH models and no closer to its nearest source than the 99th percentile of different-speaker pairs. Also check it is ONE voice:
   its own clips across moods must stay above the bar against each other. Write ${O}/judge/TIMBRE_CHECK.json.
6. Rank. Pass bars: emotion accuracy >= 0.6, liveliness >= 7, real_person >= 7, naturalness >= 7, median age 18-28, accent >= 6 (or the
   calibrated equivalent), distinctness pass, no famous match, no girlish or cartoon majority. need_accent_finetune = true only if the
   best voice passes everything except the accent. Write ${O}/judge/SCORECARD.md. Leave the pod RUNNING. At most 7 USD of judges.`

const ACCENT_SCHEMA = { type: 'object', properties: {
  report_file: { type: 'string' }, summary: { type: 'string' }, improved: { type: 'boolean' }, pod_state: { type: 'string' },
  judge_usd: { type: 'number' }, pod_hours: { type: 'number' } }, required: ['report_file', 'summary', 'improved', 'pod_state'] }

const ACCENT = (judge) => `${CTX}
YOUR STEP: the accent fine-tune (approved by the user), because the best voices pass everything except the accent. Judge summary:
${JSON.stringify(judge)}. Follow ACCENT.md section 3 (data, mining, what to fine-tune, keeping the emotion, stop rules), using
${O}/find_globe/SOUTHERN_POOL.json, the vetted LibriVox / dataset Southern speakers, and more mining if needed. Stop rule before
training: at least 10 h from at least 50 speakers, no speaker above 3 % of the hours, at least 15 women; if not reachable, stop and say
so. Fine-tune the teacher that the passing voices use (low-rank LoRA, mixed 50/50 with that teacher's own expressive outputs in our
voices, early stop). Re-render the top 2 voices with the tuned teacher and re-run the accent, emotion and distinctness checks (also
against every training speaker, as section 3.5). Folder: ${O}/accent/. Pod time at most 4 h; judges at most 2 USD. Leave the pod RUNNING
for the decide step.`

const DEC_SCHEMA = { type: 'object', properties: {
  verdict: { type: 'string' }, winner: { type: 'string' }, scorecard: { type: 'string' },
  listen: { type: 'array', items: { type: 'string' } }, pod_state: { type: 'string' }, next_steps: { type: 'string' },
  spent_usd: { type: 'number' }, venice_balance_usd: { type: 'number' } },
  required: ['verdict', 'winner', 'scorecard', 'listen', 'pod_state', 'next_steps'] }

const DECIDE = (all) => `${CTX}
YOUR STEP: decide and package for the user. Results so far: ${JSON.stringify(all)}.
Read ${O}/judge/SCORECARD.md, ${O}/judge/TIMBRE_CHECK.json and ${O}/accent/ if it exists. Pick the top 3-4 "Taylor" voices (fewer if fewer
pass; if none pass, the best 3 with honest reasons). For each, put in ${O}/listen/: an "all moods" montage (the 10 lines with 0.6 s gaps,
as mp3 192k and wav) and its 3 best single lines, named clearly (for example A_blend-mod_chatterbox_all_moods.mp3). Also put the 2 OLD
flat clips there for comparison, named OLD_*. Write ${S}/voice3/DECISION5.md in plain short sentences: what each voice is (which
licensed sources, what was changed, which engine), its scores, the distinctness proof, licences and credits (CREDITS.md), the
recommended pick, and the next steps (the dataset render and Piper phone-voice training from ON_DEVICE.md, with time and cost).
STOP every pod used this round and verify each is EXITED (write the final states). Report the total spend this round (pod hours and USD,
judges USD) and the Venice balance (number only).`

// ---------------- run ----------------
const score = (c) => (c.southern_us || 0) + (c.native_rural_texan || 0) + (c.liveliness || 0) + (c.natural_talking || 0) + 0.5 * (c.recording_quality || 0)

phase('Find')
const gpuP = agent(GPU, { label: 'gpu+install', phase: 'Find', schema: GPU_SCHEMA })

const found = await pipeline(
  FINDERS,
  (f) => agent(FIND(f), { label: `find:${f.key}`, phase: 'Find', schema: CAND }),
  (res, f) => {
    if (!res || !res.candidates) return { finder: f.key, res, vetted: [] }
    const top = [...res.candidates].sort((a, b) => score(b) - score(a)).slice(0, 4)
    return parallel(top.map((c) => () =>
      agent(VET(c), { label: `vet:${f.key}:${c.id}`.slice(0, 60), phase: 'Vet', schema: VET_SCHEMA })
        .then((v) => ({ ...c, finder: f.key, vet: v }))))
      .then((vs) => ({ finder: f.key, res, vetted: vs.filter(Boolean) }))
  },
)

const allCands = found.filter(Boolean).flatMap((x) => x.vetted)
const clean = allCands.filter((c) => c.vet && c.vet.verdict === 'clean')
log(`candidates vetted: ${allCands.length}, clean: ${clean.length}`)
const findSummaries = found.filter(Boolean).map((x) => ({ finder: x.finder, summary: x.res && x.res.summary, n: x.res && x.res.candidates ? x.res.candidates.length : 0, judge_usd: x.res && x.res.judge_usd }))

phase('Shortlist')
const short = await agent(SHORT(allCands), { label: 'shortlist', phase: 'Shortlist', schema: SHORT_SCHEMA })
const gpu = await gpuP

if (!short || !short.ok) {
  log('No usable licensed source found; stopping before pod work.')
  const stop = await agent(`${CTX}\nYOUR STEP: no clean source was found (shortlist: ${JSON.stringify(short)}). STOP the pod named in ${O}/POD.txt (if any) and verify EXITED. Report its final state.`, { label: 'stop-pod', phase: 'Decide' })
  return { findSummaries, allCands, short, gpu, stop }
}
if (!gpu || !gpu.pod_id || /no-gpu|fail|exited/i.test(gpu.pod_state || '')) {
  log('No working GPU pod; sources are shortlisted, build cannot run.')
  return { findSummaries, allCands, short, gpu }
}

phase('Build')
const build = await agent(BUILD(short, gpu), { label: 'build:pod', phase: 'Build', schema: BUILD_SCHEMA })

phase('Judge')
const judge = await agent(JUDGE(build), { label: 'judge', phase: 'Judge', schema: JUDGE_SCHEMA })

let accent = null
if (judge && judge.need_accent_finetune) {
  phase('Accent')
  accent = await agent(ACCENT(judge), { label: 'accent-finetune', phase: 'Accent', schema: ACCENT_SCHEMA })
} else {
  log('Accent fine-tune not needed (or no voice passed the other bars); skipping it.')
}

phase('Decide')
const dec = await agent(DECIDE({ findSummaries, short, gpu, build, judge, accent }), { label: 'decide', phase: 'Decide', schema: DEC_SCHEMA })
return { findSummaries, clean: clean.map((c) => ({ id: c.id, finder: c.finder, url: c.url, license: c.license })), short, gpu, build, judge, accent, dec }
