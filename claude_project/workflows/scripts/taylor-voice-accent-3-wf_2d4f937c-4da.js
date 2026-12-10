export const meta = {
  name: 'taylor-voice-accent-3',
  description: 'Local accent round (no pod): richer subtle Texas phoneme rules in her app voice af_taylor, plus two ways to put the phoneme accent on her designed timbre b22 (StyleTTS2 from phonemes, kNN-VC voice conversion); judge, decide, prepare an app patch',
  phases: [
    { title: 'Explore', detail: 'E2c rule sets on Kokoro af_taylor; E5 StyleTTS2 phonemes + b22 style; E4 kNN-VC into b22' },
    { title: 'Decide', detail: 'compare, write DECISION3.md, prepare the app phonemizer patch (not applied)' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const T = '/home/user/kyoko-agent/taylor'
const O = S + '/voice5'

const CTX = `
CONTEXT (read before acting)
- Project: Taylor Rae Boyd, 21, the user's OWN original comic character, a bike courier from rural East Texas. We need her own
  phone voice. It must not be plain or bland and must be plausible for her background, IQ and personality: a real, lived-in rural
  East Texas accent (not General American, not a cartoon), a young woman, quick mind, warm but firm. Target: ${S}/voice2/VOICE_PROFILE.md.
- Read first: ${S}/voice3/DECISION2.md (latest results), ${S}/voice4/e2a/RESULT.md (the phoneme probe that worked: all three judges
  heard "Ah for I" and pin/pen once the phonemes were rewritten; accent 5.0 vs 1.33; still heard as "General American base vowels and
  Kokoro's flat cadence"; the /ae/ breaking variant was tagged cartoon), ${S}/voice4/e2b/RESULT.md (Qwen ICL keeps either the voice
  or the accent, never both), ${S}/voice3/DECISION.md sections 4-6.
- Reuse E2a's tools: ${S}/voice4/e2a/ (rewrite_render.py, phon.mjs + kokoro_phon.web.mjs = the phone's own phonemizer path:
  ${T}/voice_pod/phone_norm.mjs normText -> kokoro-js phonemize (espeak-ng en-us, vendored) -> dropG; venv with onnxruntime and
  faster-whisper small; tools/accent_judge.py = the blind accent-only judge; tools/balance.py = Venice balance). Copy into your own
  folder before changing anything. Kokoro model: ${T}/live/vendor/kokoro/models/kokoro/onnx/model_quantized.onnx; voices in
  ${T}/live/vendor/kokoro/voices/ (af_taylor.bin = HER CURRENT APP VOICE, a blend; af_heart = E2a's).
- Her designed timbre "b22" (Qwen3-TTS VoiceDesign, generated, ours): ${S}/voice3/bake/aud/A_qa_docs_std_k11.wav and _l0.._l6.wav
  (16 kHz); more b22-timbre lines: ${S}/voice4/e2b/aud/C_b22.wav, H_l1_l0..l6.wav. Same-speaker check: WavLM-SV as in E2b
  (${S}/voice4/e2b/tools; threshold 0.930 against b22, and closer to b22 than to the source voice).
- Judges: tools/accent_judge.py (accent-only, ~$0.039 per call: gemini-3-5-flash, gemini-4-neon, gemini-3-1-pro-preview) and
  ${S}/voicepick/judge3.py (full rubric; stages A/B; REPS env). Venice key is injected by the network proxy: NEVER read, print or
  store any key. HTTP 402 = out of credit: stop and report. Report the Venice balance (number only) before and after.
  Judge noise is large (single judges swing 3 vs 8 on the same clip): always use REPS 2 for anything you rank on.
- No pod: the Runpod pod is stopped and must stay stopped. Everything here runs on this machine's CPU.
- HARD RULES: never clone, imitate or convert a real person's voice; never use a real person's recording as a voice or style
  reference or as VC target/source. Sources and targets here are only synthetic voices: Kokoro stock/blended voices and b22. Drop
  anything a judge links to a famous person. Standard spelling for text (respelling backfired; the accent goes in the PHONEMES).
  State every model's license. Never write into ${T} (another worker is editing the app); never commit anything.
`

const RES = { type: 'object', properties: {
  best: { type: 'string', description: 'best variant id + recipe' },
  scores: { type: 'string', description: 'table: variant, accent avg (per judge), cartoon votes, personality/age/expressiveness if judged, same-speaker sims' },
  passed: { type: 'boolean', description: 'accent >= 6 avg at REPS 2, cartoon < 2 judges, and (if full-judged) personality >= 5, age >= 5' },
  files: { type: 'array', items: { type: 'string' } },
  spent_usd: { type: 'number' }, notes: { type: 'string' } }, required: ['best', 'scores', 'passed', 'notes'] }

const E2C = `${CTX}
YOUR STEP: E2c, richer subtle Texas phoneme rules in HER APP VOICE (Kokoro af_taylor). Folder ${O}/e2c/.
1. Check which IPA symbols the vendored Kokoro vocabulary accepts (unsupported ones are silently dropped: verify, never assume).
2. Build rule sets on top of E2a's rwA (/aI/ -> [a:] word-finally and before voiced sounds; /E/ -> [I] before n/m; -in' already by dropG):
   R1 = rwA + MOUTH /aU/ -> [aeU] (fronted onset) + GOAT /oU/ -> [@U] or [3U] fronting + GOOSE /u:/ fronting ([}:] or the nearest
        supported symbol);
   R2 = R1 + FACE /eI/ -> [EI] (lowered onset, Southern shift);
   R3 = R2 + PRICE monophthong also before voiceless in a few very common words (like, right, night: East Texas does this; check it
        does not tip into cartoon);
   R4 = R2 + very light drawl: lengthen (add the length mark to) stressed vowels in phrase-final words only, no breaking.
   Also each best rule set at Kokoro speed 0.93 (a touch slower, Southern pacing) vs 1.0.
   Make the rules a small, documented, deterministic function over the phone's phoneme string (word-aware: keep a word list for
   function words where a rule must not fire, e.g. reduced "my" stays [maː] not [mə]); log before/after per word.
3. Render E2a's diagnostic clip (L0 + L1 + L2, same texts as rwA) with af_taylor for std, rwA and R1-R4 (and speed variants).
   Whisper-small check: every clip decodes with the right words (report WER; do not reject on accent-driven WER alone).
4. Pre-screen all variants with gemini-4-neon, REPS 2 (~$0.08 each). Then the top 2 plus rwA(af_taylor) on all 3 judges REPS 2.
   Then judge3 stage A (REPS 2) on the winner's 7-line audition in af_taylor (render the 7 audition lines from
   ${S}/voice3/pod/lines.json with the winning rules; lines.json beside the wav as judge3 expects) to get personality, age,
   expressiveness, naturalness. Budget cap for this step: $2.50.
5. Write ${O}/e2c/RESULT.md and a clean rules module ${O}/e2c/texas_rules.mjs (JS, for the phone: a pure function
   phonemes -> phonemes, with tests) plus a Python twin for dataset work. Keep both byte-for-byte equivalent on a test set.`

const E5 = `${CTX}
YOUR STEP: E5, StyleTTS2 from rewritten phonemes with b22's style (her designed timbre). Folder ${O}/e5/.
1. Install StyleTTS2 locally (github yl4579/StyleTTS2, MIT code; LibriTTS multi-speaker checkpoint from Hugging Face
   yl4579/StyleTTS2-LibriTTS; read and record that checkpoint's usage condition: disclose synthetic speech, and only use
   reference voices whose owner permits it. b22 is our own generated voice, so it qualifies). CPU is fine for a few lines.
   espeak-ng: use a system package if available (apt through the proxy), else phonemize with E2a's JS path and feed IPA directly.
2. Feed phonemes directly (bypass its phonemizer): the same L0+L1+L2 texts, standard phonemes vs rwA rewrite (and, if ${O}/e2c/
   texas_rules exists by then, its best rule set; do not wait for it). Reference style: b22's L0 wav (and try b22's full 7-line wav).
   Tune alpha/beta/diffusion steps/embedding_scale modestly for liveliness without losing b22's timbre.
3. Same-speaker check (WavLM-SV): sim to b22 >= 0.930 and closer to b22 than to any LibriTTS default voice you used.
4. Judge: accent-only 3 judges REPS 2 on std vs best rewritten (12 calls). If the rewritten one reaches accent >= 5, also judge3
   stage A (REPS 2) on a 7-line audition. Budget cap $1.50.
5. Write ${O}/e5/RESULT.md (recipe, settings, scores, timing per second of audio on CPU, licenses).`

const E4 = `${CTX}
YOUR STEP: E4, voice conversion of the phoneme-accented Kokoro audio into b22's timbre. Folder ${O}/e4/.
1. kNN-VC (github bshall/knn-vc, MIT; WavLM-Large + its prematched HiFi-GAN via torch.hub) on CPU. Matching set = ALL the b22-timbre
   audio listed above (b22 L0-L6, C_b22, H_l1 lines; about 1-2 min; note quality limits with a small set). If kNN-VC will not
   install or sounds broken, try OpenVoice v2's tone-colour converter (MIT) with b22 as the target, and say why.
2. Sources: E2a's rwA (af_heart) and std clips (${S}/voice4/e2a/aud_diag/), and af_taylor renders if ${O}/e2c has them by then
   (do not wait). Convert std and rwA.
3. Same-speaker check (WavLM-SV): converted sim to b22 >= 0.930 and closer to b22 than to the Kokoro source.
4. Judge: accent-only 3 judges REPS 2 on converted std vs converted rwA (12 calls). If converted rwA reaches accent >= 5, judge3
   stage A REPS 2 on a 7-line converted audition. Budget cap $1.50.
5. Write ${O}/e4/RESULT.md (recipe, scores, artefacts heard, licenses). Note whether this could make a 3,600-line Piper dataset
   (time per line on CPU; would a GPU be needed).`

const DEC = (r) => `${CTX}
YOUR STEP: decide. Results: ${JSON.stringify(r)}. Read ${O}/*/RESULT.md.
Write ${S}/voice3/DECISION3.md (plain short sentences): scorecard of every variant judged this round with per-judge accents; which
route is best for (a) the app NOW (Kokoro af_taylor + rules on the phone) and (b) her own trained Piper voice later.
For (b), spell out the consistent pipeline: the Piper training transcripts must be the SAME rewritten phonemes the audio was made
from, and the phone must apply the same rules at runtime (texas_rules.mjs), so model, data and phone agree. Say which engine makes
the 3,600-line dataset (StyleTTS2 / Kokoro+kNN-VC / Qwen) and its cost and time, and whether it needs the pod.
Prepare (do NOT apply) the app patch in ${O}/app_patch/: the minimal change to the live app's phonemizer path (find it under
${T}/live/js/, read only) that runs texas_rules after dropG for the Kokoro voice, behind a setting defaulting ON, with a unified diff,
a test, and notes on where Piper's phonemes would also pass through it. Copy the best 3-4 clips (16 kHz) to ${O}/listen/ with
clear names. Report total spend and the Venice balance (number only).`

const DEC_SCHEMA = { type: 'object', properties: {
  verdict: { type: 'string' }, app_now: { type: 'string' }, piper_later: { type: 'string' },
  patch_dir: { type: 'string' }, decision_file: { type: 'string' },
  listen: { type: 'array', items: { type: 'string' } }, total_spent_usd: { type: 'number' }, venice_balance_usd: { type: 'number' } },
  required: ['verdict', 'app_now', 'piper_later', 'decision_file'] }

phase('Explore')
const [e2c, e5, e4] = await parallel([
  () => agent(E2C, { label: 'E2c:texas-rules-af_taylor', phase: 'Explore', schema: RES }),
  () => agent(E5, { label: 'E5:styletts2-b22', phase: 'Explore', schema: RES }),
  () => agent(E4, { label: 'E4:knnvc-b22', phase: 'Explore', schema: RES }),
])
phase('Decide')
const dec = await agent(DEC({ e2c, e5, e4 }), { label: 'decide+patch', phase: 'Decide', schema: DEC_SCHEMA })
return { e2c, e5, e4, dec }
