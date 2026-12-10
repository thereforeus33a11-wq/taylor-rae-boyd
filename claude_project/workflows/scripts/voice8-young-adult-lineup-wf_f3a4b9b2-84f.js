export const meta = {
  name: 'voice8-young-adult-lineup',
  description: 'Find licensed recordings of real young adult women (20s, US, Southern if possible), calibrate a youth meter on the voices the user called old, screen, and build a short lineup for the user to pick by ear',
  phases: [
    { title: 'Find', detail: 'parallel finders by source, plus a youth meter calibrated on the voices the user rejected as old' },
    { title: 'Screen', detail: 'measure every candidate, drop anything old-sounding or possibly under 20, rank' },
    { title: 'Lineup', detail: 'build the listening lineup and plain notes' },
    { title: 'Verify', detail: 'licence, adult-age, celebrity and youth checks on the lineup' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const V7 = S + '/voice7'
const V8 = S + '/voice8'

const CTX = `
PROJECT CONTEXT
- Taylor Rae Boyd is the user's own original adult comic character: 21 years old, a bike courier from rural East Texas, lively, teasing, warm. We are building her own voice for an on-device phone app.
- The user just rejected all three round-7 voices with: "Those are old lady voices. None of em are for taylor. Need a young adult for the voice."
  Round-7 files (all judged OLD by the user; use them as negative calibration): ${V7}/listen/A_gmod2-mod_voxcpm2_all_moods.wav, B_mixmod-blend-mod_chatterbox_all_moods.wav, C_mixmod-blend-mod_ming_all_moods.wav. Their sources were GLOBE S_002191 (judged 25-55, low warm raspy), LibriVox Allyson Hester, Pam Castille (about 39-45); samples in ${V7}/find_globe/ and ${V7}/find_librivox/samples/ (look around). The round-7 LLM judges guessed these voices at age 25-27, so the LLM age guesses are NOT trustworthy; the user's ear is the truth.
- GOAL OF THIS ROUND: a short LINEUP of real, licensed source voices that clearly sound like a YOUNG ADULT woman (target: sounds 19-25, ideally about 21), so the user can pick the starting timbre by ear. Priorities, in order: (1) sounds young-adult (bright, light, clear, no rasp, no matronly/narrator quality); (2) natural and lively (conversational or dialogue delivery beats flat narration); (3) recording quality and enough minutes of that speaker (at least 5 min, more is better); (4) a Southern US accent is a bonus, not a gate.
- HARD RULES:
  - Licences: public domain, CC0 or CC-BY only (CC-BY-SA only if flagged clearly). NO non-commercial (NC), no-derivatives, research-only or unknown licences. Record the licence URL and a quote for every source.
  - ADULTS ONLY, with evidence: prefer sources with age labels or metadata (e.g. a dataset label "twenties" or a stated age 20-29). Exclude anyone labelled teens or under 20, anyone whose age evidence is missing AND who could plausibly be under 20, and anyone any check flags as possibly a minor. When in doubt, exclude.
  - No celebrities or widely recognised voices (e.g. exclude LJSpeech's reader, famous YouTubers, actors, streamers). No voice that any check identifies as a known person.
  - Record provenance: source URL, dataset, speaker id, licence, retrieval date, sha256 of every downloaded or cut file.
  - Venice LLM judges: use the existing judge helpers (${V7}/tools/vjudge_common.py, screen_judge.py). The API key is injected by the proxy: NEVER read, print, log or store any key. Total judge budget for this whole workflow: 3 USD; each agent states its spend. Prefer local measurements over judges.
  - NO GPU pods in this round. Do not start, create, stop or modify any Runpod pod or volume. CPU only, in this container (4 CPUs, 15 GB RAM). Existing Python venvs with audio tooling may be in ${V7}/find_datasets/venv and ${V7}/find_acting/venv (check what they have; you may create a new venv under ${V8}/venv).
  - Disk is limited: keep each agent's downloads under about 3 GB, cut what you need, delete large raw downloads you no longer need (explicit absolute paths only; no glob or variable rm -rf).
  - Write only under ${V8}/ (create subfolders). Read anything under ${V7} and ${S}/voice3 for reference; do not modify them.
  - Never open or use the file cb07da2d anywhere.
- Earlier notes worth reading: ${S}/voice3/DECISION5.md, ${V7}/SOURCES.json, ${V7}/CREDITS.md, the finder reports under ${V7}/find_* (what was already searched and why it failed: the Southern women found were mostly over 40).
`

const FINDERS = [
  { key: 'vctk', title: 'VCTK (CC-BY 4.0, ages in metadata)',
    brief: `VCTK Corpus (CSTR, Edinburgh; CC-BY 4.0). Its speaker-info lists age, gender and accent per speaker. Find every FEMALE speaker aged 20-26 with an American (or Canadian, as a fallback) accent; also note young female speakers with other accents only if they sound clearly young and American-adjacent. Get a few sentences per candidate (use a per-speaker download route, e.g. a Hugging Face mirror with per-file access or streaming; avoid the full 11 GB zip). Concatenate into a 20-30 s sample per speaker. Note: VCTK is read sentences, so liveliness is limited; still valuable for confirmed ages and clean young timbre.` },
  { key: 'commonvoice', title: 'Common Voice / GLOBE (CC0, age labels)',
    brief: `Mozilla Common Voice (CC0) and GLOBE_V2 (curated from Common Voice, CC0; already used in round 7, see ${V7}/find_globe). Use the self-reported metadata: gender female, age "twenties" ONLY (exclude "teens"), accent United States English; give a bonus to self-described Southern/Texas accents. Also check whether Mozilla's Common Voice Spontaneous Speech (CC0) is reachable: spontaneous answers are far livelier than read sentences. Pick speakers with enough clips (at least 5 min) and good audio. Build a 20-30 s sample for each candidate from their liveliest clips. Avoid the round-7 speakers S_002191 and S_007685.` },
  { key: 'librivox', title: 'LibriVox / LibriTTS-R (public domain / CC-BY)',
    brief: `LibriVox (public domain) and LibriTTS-R (CC-BY 4.0, derived from LibriVox). Look for women readers who sound clearly young-adult and lively, ideally in dialogue-heavy readings (plays, dramatic readings, children's books with character voices) and ideally Southern. Age evidence is weak here: include a reader only if a stated age, bio or other evidence supports 20+ AND the youth meter and judges agree she sounds 20-25 and not younger. Exclude Annie Hendren? No: re-check her (round 7 found her the most natural Southern base, judged 22-35); include her ONLY if she clearly sounds young-adult in her best dialogue sections. Avoid Hester and Castille (rejected as old). Exclude very prolific, widely known narrators.` },
  { key: 'other', title: 'Other licensed corpora (expressive or conversational)',
    brief: `Any other licensed corpus with young adult women and expressive or conversational speech. Candidates to check (verify each licence yourself; NC, research-only and unknown are OUT): HiFi-TTS (CC-BY 4.0; check speaker ages/genders), CREMA-D (actors with age metadata, emotional acted lines; check its licence terms carefully and flag if share-alike or attribution requirements are unusual), Emilia-YODAS (CC-BY 4.0 subset of Emilia; in-the-wild, lively; ages unknown, so include only speakers who are clearly adult and not public figures, and flag the weaker age evidence), and any other corpus you can verify (e.g. CC-BY podcast or spoken-word collections with adult speakers). Expresso, EARS, RAVDESS, ESD, DAPS and similar NC sets are OUT.` },
  { key: 'ccweb', title: 'Creative Commons videos and audio on the open web (YouTube CC-BY and more)',
    brief: `The user asked us to search widely: YouTube, social media and other sites, download, cross-reference and look around. Do that, within the licence rule: being free to watch is NOT a licence; content is copyrighted by default unless the item itself carries an explicit licence. Qualifying: items explicitly marked Creative Commons Attribution (CC-BY) or CC0 or public domain ON THE ITEM PAGE (YouTube's own licence field "Creative Commons Attribution licence (reuse allowed)", Vimeo CC-BY/CC0, Internet Archive items with a CC-BY/CC0/PD licence URL, Wikimedia Commons audio/video files (CC-BY, CC0, PD; flag CC-BY-SA), Freesound CC0/CC-BY voice recordings, CC-BY podcasts). Standard YouTube licence, TikTok, Instagram, Facebook, X and similar default-licence posts are OUT.
What to look for: young adult women (about 20-26) talking naturally: vlogs, college or life talks, tutorials, interviews, storytimes, ideally Southern/Texan. Lively conversational speech is exactly what the round-7 narrators lacked.
Method: search engines and site search with the CC filters (e.g. YouTube search with the Creative Commons filter, "creativecommons" licence queries on archive.org, Wikimedia Commons categories for spoken audio, Freesound tags). Check what this container can reach; if a site or download tool is blocked by the network, say exactly which host failed and use other sources (Emilia-YODAS is CC-BY YouTube audio already on Hugging Face; set HF_HUB_DISABLE_XET=1). For every candidate, CROSS-REFERENCE: capture the item page's licence text (quote it, with URL and retrieval date), confirm the uploader is the speaker or plausibly owns the recording, and confirm ADULT AGE with evidence on the page or channel (stated age, university, job, years of activity); exclude any doubt. Exclude public figures, influencers with large followings, and anyone recognisable. Cut only the speaker's own voice (no music, no other speakers). Record everything in provenance.` },
]

const CAND_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    candidates: { type: 'array', items: { type: 'object', properties: {
      id: { type: 'string' }, source: { type: 'string' }, speaker: { type: 'string' },
      licence: { type: 'string' }, licence_url: { type: 'string' },
      age_evidence: { type: 'string' }, accent: { type: 'string' }, minutes_available: { type: 'number' },
      delivery: { type: 'string', description: 'read / dialogue / spontaneous / acted' },
      sample_wav: { type: 'string' }, notes: { type: 'string' },
    }, required: ['id', 'source', 'licence', 'age_evidence', 'sample_wav'] } },
    judge_usd: { type: 'number' },
    report_file: { type: 'string' },
  },
  required: ['summary', 'candidates', 'report_file'],
}

phase('Find')
const calibP = agent(`${CTX}\nYOUR TASK: build a YOUTH METER calibrated on the user's verdict.\n- Negatives (user: "old lady voices"): the three round-7 voices and their source speakers (see paths above).\n- Positives: find a few clearly young-adult women's voices from licensed adult sources for calibration only (e.g. VCTK speakers with metadata ages 20-24; Common Voice/GLOBE "twenties" speakers). Do not use them as candidates unless they also come through the finders.\n- Measure on each clip, locally on CPU: F0 mean, median and range; HNR, jitter, shimmer (Praat via parselmouth if available); creak/vocal-fry fraction; spectral tilt / brightness (e.g. H1-H2, alpha ratio, spectral centroid); speaking rate; and, if you can run it on CPU, a speech age-regression model (e.g. audeering wav2vec2-large-robust age-gender; check its licence and use it ONLY as a measuring tool, never to make or train a voice; say so in the notes). Also test whether an LLM judge with a better prompt (forced choice "18-24 / 25-34 / 35+", plus explicit calibration examples) can separate the negatives from the positives; report its accuracy and cost; do not rely on it if it fails.\n- Output ${V8}/meter/youth_meter.py (CLI: python youth_meter.py file.wav ... -> JSON per file with features, a youth score 0-10 and a verdict young/borderline/old) and ${V8}/meter/METER.md (which features separate young from the user's "old" set, thresholds, accuracy on calibration, limits). The round-7 voices MUST come out "old".\nReturn a short summary with the meter path and its calibration accuracy.`,
  { label: 'find:youth-meter', phase: 'Find', schema: { type: 'object', properties: { summary: { type: 'string' }, meter_path: { type: 'string' }, meter_doc: { type: 'string' }, judge_usd: { type: 'number' } }, required: ['summary', 'meter_path', 'meter_doc'] } })

const finderPs = FINDERS.map(f => agent(`${CTX}\nYOUR TASK: finder "${f.title}".\n${f.brief}\nFor each candidate make a 20-30 s mono 24 kHz (or source rate) WAV sample of her liveliest, cleanest speech, loudness-normalised (about -18 LUFS), with no other speaker. Save to ${V8}/find_${f.key}/samples/<id>.wav. Write ${V8}/find_${f.key}/REPORT.md and SOURCES_${f.key}.json (provenance, licence quotes, age evidence, minutes available, sha256). Aim for 6-15 candidates; quality over quantity. You may do a quick local youth check (F0, brightness, rasp) to drop obviously old-sounding voices early. Return the candidates.`,
  { label: `find:${f.key}`, phase: 'Find', schema: CAND_SCHEMA }))

const [calib, ...found] = await Promise.all([calibP, ...finderPs])
const allCands = found.filter(Boolean).flatMap((r, i) => (r.candidates || []).map(c => ({ finder: FINDERS[i].key, ...c })))
log(`Finders returned ${allCands.length} candidates; meter: ${calib ? 'ready' : 'FAILED'}`)

phase('Screen')
const screen = await agent(`${CTX}\nYOUTH METER: ${calib ? JSON.stringify(calib) : 'FAILED - build a minimal one yourself from the features listed in the plan: F0, HNR/rasp, brightness, rate, calibrated so the round-7 voices are "old"'}\nCANDIDATES (${allCands.length}):\n${JSON.stringify(allCands, null, 1)}\nFinder reports: ${found.filter(Boolean).map(r => r.report_file).join(', ')}.\n\nYOUR TASK: screen and rank.\n1. Run the youth meter on every candidate sample and on the round-7 negatives (as a control).\n2. Drop: any "old" or borderline-old verdict; any candidate whose age evidence is weak AND who could sound under 20; any licence problem; any clip with a second speaker, music or bad audio; duplicates (same person in two sources).\n3. Listen-proxy checks (judges, within the shared 3 USD total): naturalness/liveliness, perceived age bracket (forced choice), accent, "is this a famous person?". Treat judge ages as weak evidence; the meter calibrated on the user's verdict wins when they disagree.\n4. Rank by: youth first, then natural/lively, then recording quality and minutes available, then a Southern bonus.\n5. Choose 8-10 for the LINEUP, deliberately varied (pitch, brightness, energy, accent), all clearly young-adult.\nWrite ${V8}/screen/SCREEN.md and screen.json (all measurements, verdicts, reasons for every drop). Return the chosen list.`,
  { label: 'screen:rank', phase: 'Screen', schema: { type: 'object', properties: {
    summary: { type: 'string' },
    lineup: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, sample_wav: { type: 'string' }, source: { type: 'string' }, licence: { type: 'string' }, age_evidence: { type: 'string' }, youth_score: { type: 'number' }, why: { type: 'string' }, minutes_available: { type: 'number' }, accent: { type: 'string' } }, required: ['id', 'sample_wav', 'source', 'licence', 'age_evidence', 'youth_score', 'why'] } },
    dropped_count: { type: 'number' }, judge_usd: { type: 'number' }, report_file: { type: 'string' },
  }, required: ['summary', 'lineup', 'report_file'] } })

phase('Lineup')
const lineup = await agent(`${CTX}\nCHOSEN LINEUP:\n${JSON.stringify(screen, null, 1)}\n\nYOUR TASK: build the listening pack for the user in ${V8}/lineup/.\n- One MP3 per voice, named "Voice_01.mp3" ... (192 kbps, loudness-normalised to the same level, 20-30 s, a short fade in/out), in the screen's rank order but with neutral names (no source names in the filename).\n- One combined MP3, "ALL_VOICES_lineup.mp3": each voice preceded by a short distinct beep pattern or a 1-second gap, in order, plus a timestamps list.\n- LINEUP.md in plain English for the user: for each number, the source and licence, the age evidence (e.g. "dataset label: twenties", "stated age 22"), accent, how many minutes of her exist (how much we could build from), and one line on how she sounds. Also a short note on what happens next: the user picks one or two; we then make a voice that keeps her youth and liveliness but is distinctly Taylor's (light changes, no heavy processing that ages the voice), and the user listens again before anything is trained.\n- LINEUP_PROVENANCE.json with full provenance per voice (URLs, licence quotes, speaker ids, sha256 of each file).\nVerify every MP3 plays (ffprobe duration) and is not silent. Return the file list.`,
  { label: 'lineup:build', phase: 'Lineup', schema: { type: 'object', properties: { summary: { type: 'string' }, mp3s: { type: 'array', items: { type: 'string' } }, combined: { type: 'string' }, lineup_md: { type: 'string' }, provenance: { type: 'string' } }, required: ['summary', 'mp3s', 'lineup_md'] } })

phase('Verify')
const CHECKS = [
  { key: 'licence_age', prompt: `Check every lineup voice's LICENCE (open the licence page yourself; quote it; NC/research-only/unknown = fail) and ADULT AGE evidence (label or metadata showing 20+; fail anything weak that could be under 20). Also check provenance and sha256 match the files.` },
  { key: 'youth', prompt: `Check YOUTH: run the youth meter on every lineup MP3 and on the round-7 voices; confirm every lineup voice is clearly separated from the round-7 "old" set; listen-proxy with one forced-choice age judge pass per voice (small spend). Flag any voice likely to strike the user as old, matronly, raspy, narrator-like, or as too young (under 20). Also flag any voice that sounds like a famous person.` },
]
const checks = await parallel(CHECKS.map(c => () => agent(`${CTX}\nLINEUP:\n${JSON.stringify(lineup)}\nSCREEN:\n${JSON.stringify(screen)}\n\nYOUR TASK: ${c.prompt}\nWrite ${V8}/verify_${c.key}.md. Return pass/fail per voice with reasons. If a voice fails, say so plainly; do not fix files yourself.`,
  { label: `verify:${c.key}`, phase: 'Verify', schema: { type: 'object', properties: { summary: { type: 'string' }, failures: { type: 'array', items: { type: 'object', properties: { voice: { type: 'string' }, reason: { type: 'string' } }, required: ['voice', 'reason'] } }, judge_usd: { type: 'number' } }, required: ['summary', 'failures'] } })))

return { calib, found, screen, lineup, checks }
