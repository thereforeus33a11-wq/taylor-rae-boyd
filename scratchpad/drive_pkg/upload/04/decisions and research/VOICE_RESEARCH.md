# Taylor's voice: making it not bland, and still correct (research notes)

Scope: the four questions in the brief: (1) rural Texas / Southern speech in young women, (2) what makes synthetic
speech bland and how to measure it, (3) Qwen3-TTS voice design, cloning and mood, (4) Piper moods and runtime knobs.
Companion file: `VOICE_PROFILE.md` in this folder (a sibling job's description of how she should sound). This file is
about the evidence and the machinery.

All paths below are absolute. The scratch folder is
`/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice2/` (called `voice2/`
below only inside tables).

---

## 0. What to do, in order (the short version)

1. **The dataset step is the main risk, not the voice pick.** `dataset.py` clones all 3,638 lines from ONE reference
   clip in ICL mode. Qwen3-TTS's ICL cloning keeps the reference's prosody (the technical report says ICL "better
   preserves prosody"; source in §3). So every line inherits the delivery of "Reckon I'm made of somethin', sugar...",
   and Piper then learns one tune. Fix: 5-7 mood reference clips in the same voice (§3.4), one per line group, and pick
   the liveliest passing take of 2-3 (§3.5).
2. **The ASR gate quietly selects bland takes.** Whisper WER <= 0.12, retry until it passes, keep the first pass:
   expressive or strongly drawled takes fail more often, so the kept data drifts toward clear, General-American reads.
   Keep the gate, but generate 2-3 candidates and keep the *liveliest* passing one (§3.5). Track reject rate per tag.
3. **The line pool has almost no excitement in it.** Only 6 of 3,638 lines contain "!"; 434 lines still spell full
   "-ing" (she drops every one, ID §3); the 177 `sad` lines would be read sadly, and she doesn't do sad (ID §6:
   "discussed lightly, briefly, no weight"). Add ~250 flare/exclaim lines, convert polysyllabic -ing to -in', and
   deliver `sad` lines as a shrug (§1.6, §3.5).
4. **The phone's phonemizer mangles exactly her words** (tested here with the phone's own code, §5): "ridin'" comes out
   "riddin", "makin'" "mackin", "takin'" "tackin", "comin'" "cahmin", "bikin'" "bickin", "ye" "yee", "Aight" "eight",
   "ol'" "all", "mm-hm" "em-em-aitch-em". She will say these constantly. Fix it once in `piper.js` (shared by training
   ids and the phone), then remake `phone_ids.tsv`. piper.js is read-only for me now; this is for whoever owns the app.
5. **Train Piper with moods as speakers** (§4). Piper 1.8 at commit 46c3c71 warm-starts a multi-speaker model from the
   single-speaker hifi_tts_92 checkpoint cleanly (it zeroes the new speaker-conditioning layers so training starts as
   the base). The current `piper.js` already sends `sid = 0` when the model has a `sid` input, so the app keeps working
   unchanged (speaker 0 = her default sunny mood) until someone wires mood -> sid.
6. **Use the meter.** `voice2/blandness.py` (§2.4) scores a voice 0-100 for blandness and for "spread" (do lines differ
   from each other). Validated on pitch-flattened controls and against the blind judges' verdicts. Run it on the
   design auditions, the mood references, the dataset per tag, and the trained Piper voice per speaker.
7. **Before `design.py` runs** (it is next on the pod): the audition lines are all one calm mood and use "ye" twice
   (both read as "yee" by the phone phonemizer and possibly by Qwen). Suggested lines and instruct wording are in §3.3.
   If `LINES` change in design.py, `dataset.py`'s copy of `LINES` must change with it (it uses `LINES[li]` as the
   reference transcript).
8. Side finding: `setup.sh` installs `sherpa-onnx` unpinned; PyPI's current version is 2.0.3, and 2.0.0 "removed
   espeak-ng and piper-phonemize from sherpa-onnx" (its CHANGELOG). `phone_test.py` passes `data_dir=espeak-ng-data`,
   which the 2.x header marks "Deprecated. Ignored since v2.0.0". Pin `sherpa-onnx<2` (e.g. 1.12.40) or expect
   `export.sh`'s test step to fail or mis-speak. The phone itself does not use sherpa-onnx (piper.js + ONNX Runtime).

---

## 1. Rural Texas / Southern speech in a 21-year-old small-town woman

### 1.1 Is a strong accent plausible at 21? Yes, if she is rural, and that is the point

- Southern features have been receding since the mid-20th century, mostly among **young and urban** speakers. A Georgia
  study of seven generations found the Southern Vowel Shift peaked in speakers born around WWII and dropped sharply from
  Gen X on; younger suburban speakers have fewer SVS features (Renwick et al. 2023; NPR 2023).
- Texas has a documented **rural/metropolitan split**: "young rural Anglos preserve two stereotypical features of the
  Texas accent, monophthongal /ai/, as in *night*, and lowered onsets of /e/, as in *day*, while young Anglos from
  metropolitan centers lack these features" (Thomas 1997, from survey data incl. Texas high schools). In one small
  Central Texas study (30 speakers) the youngest speakers had no monophthongal /ai/ at all (Jung 2011).
- Hinrichs (UT Austin, Texas English Project) puts young Anglo **women** at the front of accent change, i.e. leading
  the move *away* from the old accent, especially in cities; but young city speakers still switch the twang on "when
  they're talking about matters close to their heart, like food and family" (UT News 2012).
- "Y'all" and "fixin' to" are the exception: Bailey & Tillery found them *spreading*, even to newcomers (via Texas
  Monthly; Warner-Garcia 2012 on y'all's stance uses among young Texans).

So: a deep drawl on a 21-year-old woman is believable only because she is **small-town and rural**, and it reads as
a choice of identity rather than age. That matches the ID ("not an accent you perform; it's the shape of your
thinking"). It also means the accent must sound *native and casual*, not old-timey or theatrical.

### 1.2 The features, and where to set each one for her

| Feature | What it sounds like | Strength in young rural speakers | Setting for Taylor |
|---|---|---|---|
| /ai/ glide weakening ("PRICE" vowel) | *I, my, time, ride* -> "ah, mah, tahm, rahd" | The stage-1 Southern Shift feature; retained by young rural Texans (Thomas 1997). Before voiceless consonants (*right, nice, bike*) it is rarer and specifically Inland South/Texas, "traditionally regarded as typical of rural speech" (Brunet 2022) | Strong before voiced consonants and at word end (*I, my, ride, time*); partial, variable before voiceless ones (*right, nice, bike, ice*) |
| Lowered /e/ onset ("FACE") | *day, way* -> "dah-ee" | Retained by young rural Texans (Thomas 1997) | Moderate |
| Drawl (front lax vowels lengthened and broken into glides) | *bed* -> "bay-uhd", *yes* -> "yay-us" | The classic drawl is "lengthening and diphthongization of lax anterior vowels" (Feagin, cited in Brunet 2022); described as declining, most typical of speakers born before 1960 | Present on **stressed, phrase-prominent** words only, stronger when she slows down or leans on a word; not on every vowel |
| Pin-pen merger | *pen = pin, ten = tin, when = win* | Spread across the South by WWII; "one of the most recognizable Southern features"; now recessive in metros (Texas English summaries) | On (consistent) |
| -in' for -ing | *ridin', somethin', mornin'* | Verbs favour -in' everywhere; Southern speakers use -in in "something/nothing" almost always (Houston 1985 data: ~0-2% -ing), but *everything/anything* mostly keep -ing (~94-100%) (via Campbell-Kibler) | ID says every terminal g dropped: do it on all polysyllabic -ing words; monosyllables keep it (*thing, sing, ring, bring*) |
| Rhoticity | r's fully pronounced | Modern Southern and Texas speech is rhotic; the r-less "plantation/Southern belle" accent is old coastal-elite and mostly gone (Atlas of North American English; general knowledge, not re-verified in this session) | **Rhotic.** An r-dropping read is the single fastest way to sound like a fake Southerner |
| Lexicon | y'all, fixin' to, reckon, welp, ain't, might could | y'all / fixin' to spreading (Bailey & Tillery) | 1-2 per message, as the ID says; "saturation is a costume" |
| Front stress on some words | INsurance, UMbrella, PO-lice, THEater | Commonly reported Southern trait (not verified in this session's sources) | Optional, occasional |
| Twang (voice quality) | Bright, narrow, "edgy" resonance | Perceived twang rises with pharyngeal narrowing, vocal-tract shortening and lower open quotient; listeners disagree a lot about it and confuse it with nasality (Titze et al. 2003; Steinhauer et al. 1992) | A little brightness on stressed vowels; **not** nasal; "a little grit", not a honk |

### 1.3 Prosody of Southern speech

- **Rate**: Southern (North Carolina) speakers articulate significantly slower than Northern (Wisconsin) speakers in
  both reading and conversation (Jacewicz, Fox, O'Neill & Salmons 2009; confirmed with 192 speakers, Jacewicz, Fox &
  Wei 2010). The "slow Southerner" impression also comes from pause frequency/duration and vowel lengthening, not only
  articulation rate (Clopper review). For her: slow-ish *stressed vowels*, normal-speed small words. The drawl is
  uneven timing, not uniformly slow timing.
- **Intonation**: in read speech, Southern women used more H- phrase accents (plateaus/rises linking phrases) than
  Midland women, who used more L- falls (Clopper & Smiljanic 2011); a secondary summary adds more L* pitch accents in
  Southern talkers (Burdin 2016 dissertation). That is the "lilting, linked" feel. Female talkers in both dialects
  preferred L+H* (scooped, emphatic) accents.
- **For her**: phrases inside a turn link with level/rising joins; **statements end low and certain** (falls), no
  uptalk on statements (she never second-guesses, ID §1, §5); scooped L+H* accents on the words she leans on.

### 1.4 What sounds fake or overdone

1. **Saturation**: dialect words in every clause. The ID's own rule (1-2 tics per message) is also the linguistic
   reality: lexical markers are seasoning.
2. **The generic Hollywood "Southern"**: an r-less Georgia/Southern-belle default ("why Augusta, Ga., is the usual
   default fake accent" - Arkansas Democrat-Gazette column; dialect coaches note the South is many accents, not one).
   Wrong region, wrong class, wrong century for a 21-year-old rural Texan. Also wrong: "Foghorn Leghorn".
3. **Uniform drawl**: every vowel stretched and broken at every speed. Real drawl concentrates on stressed,
   prominent syllables and fades in quick speech. (Her quick flare lines should be *less* drawled.)
4. **Hillbilly caricature**: honking nasality, constant "hyuck", grammar broken in every clause, slow uniform pace with
   hesitations. This also reads as "low intelligence", which is wrong for her (§1.5).
5. **Over-rolled / cartoon r's** ("caRR-toon"; dialect-coach forum comment): rhotic, but not hyper-rhotic.
6. **Eye-dialect that the engine mispronounces**: "ye" read as archaic "yee" (both the phone phonemizer and, possibly,
   Qwen); see §5. Real casual "you" here is reduced "ya/yuh".

### 1.5 Her personality and intelligence, translated into sound

The ID: intelligence is perceptual, not academic ("books defeat you, people don't"), decisions in two seconds and never
revisited, brutal honesty "luxuriously delivered", perfect timing, warmth with talking-down, a nine-second loud flare
then sunny, and a rare quiet cold edge. Anxiety, apology, doubt, dread, nostalgia, guilt: absent.

| Trait | Sounds like | Sounds wrong |
|---|---|---|
| Settled contentment | Low-mid, relaxed phonation, unhurried pace, statements that fall to a settled floor | Breathy, whispery, sleepy all the time; or bubbly high energy |
| Quick, perceptual mind | No filled pauses or restarts ("um", "uh" while searching), quick onsets, short clauses, comic beat *before* the punchline (not mid-thought) | Slow uniform pace + hesitations (reads as dim); crisp over-enunciation, full "-ing", lecture cadence (reads as bookish) |
| Big words come out bent | "Supposably" said with total confidence, no hedge-rise | A self-correcting pause or a questioning rise on the hard word |
| Talks down lovingly | Sing-song, scooped contour on endearments ("sugar", "hon"), slower, lengthened | Sarcastic sneer; baby talk |
| Brutal honesty, luxurious | Slows down, drops pitch, lengthens the key word, a beat before it; quiet, not loud | Loud, harsh, fast |
| Ambient flirtation / tease | Lower, lazier, longer vowels, smile, a chuckle in it | Breathy "sultry" voice (the judge brief already rejects it) |
| Anger flare (9 s) | Loud, bright, fast, short clauses, subjects dropped ("Left it. Don't care."), then the next sentence is sunny | Whiny, hurt, tearful; sulky trailing off |
| Edge (rare, under 2 s) | Quiet, flat, clipped, low, cold. This is the one place where acoustically "flat" is correct | Loud (that is temper, not edge; ID §13 says never invert them) |
| Joy / appetite | Laughs with the whole mouth, wide pitch swings, faster | Polite customer-service brightness |
| No sadness, no apology | `sad`-tagged content delivered light and brief, a shrug | Falling, slow, quiet, trembly "sad" prosody |

The comic's own lines show the range the voice must cover: "Oh come onnnn!!!" (elongation, triple "!"), "You sir, are
very, very annoying!" (emphatic repetition), "That damn chain, get back in place!", the lazy "Welp, we're on American
soil...", the dazed "Uhh... what on earth was that-" and "My head.. ugh-". (The dazed hesitation is situational, after
a knock; it is not her baseline.)

### 1.6 What this means for the line pool (`taylor_lines.tsv`)

Counted here: only **6** lines contain "!", 85 contain an ellipsis, 1,104 are questions, 109 have interjections
("heh", "welp", "ugh"...). **434** lines still have full polysyllabic "-ing" (going 28, something 25, morning 22,
nothing 13...). The `sad` tag (177 lines) includes lines like "I didn't mean to snap at folks like that." (an apology
she would never make) and "Always rain on the bad days." Suggestions:
- Convert polysyllabic -ing to -in' in the text that Qwen reads (and remake the phone ids, §5).
- Add ~250 exclamation/flare lines (annoyed, react, bike trouble, joy), several with the comic's shapes
  ("Oh come on!", "Bad bike!", "You, sir, are very, very annoying!").
- Give `sad` lines her delivery (light, brief, shrug) or rewrite/drop the ones that contradict the ID (apology, guilt,
  dread, nostalgia).

---

## 2. What makes synthetic speech bland, and a meter for it

### 2.1 What the literature says

- **Pitch movement in semitones is what listeners hear as liveliness.** Listeners equate F0 excursions of equal size in
  semitones, and liveliness ratings scale with excursion size (Traunmüller & Eriksson 1994/95). Use semitones, never Hz,
  so a lower or higher voice is judged fairly.
- **Normalized F0 variation predicts rated liveliness**; for women, so does mean length of runs (syllables between pauses
  > 250 ms) (Hincks 2005, eight-judge panel, presentation speech). The "pitch variation quotient" PVQ = SD(F0)/mean(F0)
  in Hz. In a later classroom study a monotone recording scored PVQ 0.092 and a dynamic re-recording of the same talk
  0.179 (Kazakh presentations paper, arXiv 1801.00453). Converting (SD in st ≈ 17.3 × PVQ for small values): monotone
  ≈ 1.6 st, dynamic ≈ 3.1 st.
- **Read vs spontaneous**: most studies find no significant difference in F0 SD between reading and conversation;
  a seven-language study found spontaneous values higher everywhere but not significantly (abralin review). So
  "read speech" is not automatically flatter in pitch SD; flatness in TTS shows more in *timing* and *movement*.
- **F0-only metrics miss most of it.** For zero-shot TTS, log-F0 RMSE between two takes correlated only r ≈ 0.30 with
  human prosody-diversity judgments; a token-based metric (DS-WED, HuBERT units + weighted edit distance) reached
  r ≈ 0.77. Listeners were more sensitive to intonation and word stress than to pause length. Duration perturbation
  at inference raised diversity 14-29%; RL tuning for intelligibility (DPO) *reduced* prosody diversity (DS-WED paper,
  arXiv 2509.19928). The last point is the same mechanism as our WER gate.
- **Emotion profiles** (Juslin & Laukka 2003 meta-analysis, via reviews): happiness/anger -> higher F0, more F0
  variation, faster; sadness/fear -> less F0 variation. Tenderness -> low F0, low variability, slow. Her baseline
  ("contentment at factory setting... not manic") is low-arousal positive, so **not bland ≠ high arousal**. Pushing
  every line toward "happy" would make the bubbly cheerleader the judge brief rejects. Her liveliness has to come from
  pitch *movement*, timing contrast and loudness dynamics at a relaxed energy, plus real contrast *between* moods.
- **VITS can flatten or wobble expressive data**: Period VITS was built because plain VITS has pitch instability on
  emotional speech (arXiv 2210.15964). Expect Piper to come out somewhat flatter than its Qwen training data (§4.4).

### 2.2 The measures (what `blandness.py` computes)

Per line, speaker-normalised (semitones relative to the voice's own median F0), with Praat via parselmouth:

| Measure | What it is | Why |
|---|---|---|
| `f0_sd_st`, `f0_range_st` | SD and 5th-95th percentile span of F0 (st) | Classic pitch variability (Hincks, Traunmüller) |
| `f0_vel_st_s` | median absolute F0 velocity inside voiced runs (st/s) | How much the melody *moves*; robust to register drift |
| `slope_sd` | SD of per-voiced-run F0 slopes | Variety of rises, falls, levels |
| `int_sd_db` | loudness SD over voiced frames | Dynamics |
| `art_rate` | syllable nuclei per second of phonation (de Jong & Wempe 2009 method) | Tempo |
| `dur_cv` | CV of inter-syllable intervals | Long drawled vs clipped syllables (the drawl's signature) |
| `pauses_10syl` | internal pauses (>= 120 ms) per 10 syllables | Phrasing and timing |
| across lines: `x_f0_sd_st`, `x_rate_cv`, `x_int_sd_db` | SD of per-line register, CV of per-line tempo, SD of per-line loudness | Does each line get its own delivery, or is every line one tune? |

**BLANDNESS (0-100)** = 100 minus a weighted mean of the within-line measures mapped between a "flat read TTS" end and
a "lively conversational" end. **SPREAD (0-100)** does the same for the across-line measures. `--target taylor` also
flags any measure outside her band (§2.5). F0 uses the two-pass floor/ceiling method (floor 0.75×q25, ceiling
1.5×q75 of a wide first pass; De Looze & Hirst 2008).

### 2.3 Validation (run here)

**Controls** (Praat PSOLA, F0 excursions scaled by k around the median, timing untouched; `controls.py`):

| File | k = 0 (monotone) | 0.5 | 1.0 (resynth) | 1.8 (exaggerated) |
|---|---|---|---|---|
| Kokoro audition af_zd00 (4 lines) | 72.8 | 61.9 | 35.0 | 14.0 |
| CMU ARCTIC female read sentence (slt, a0009) | 94.8 | 88.9 | 76.4 | 52.2 |

Monotonic in k as it should be. The k = 0 Kokoro file stays at 73, not 100, because its timing and loudness are still
alive, which is right. The plain ARCTIC read sentence scores 76.7 as recorded (F0 SD 2.1 st, range 6.0 st), i.e. "plain
read speech" lands where it should. (ARCTIC clips came bundled in the nnmnkwii and pysptk source packages; CMU licence:
free for any use.)

**Against the blind judges**: the 31 Kokoro auditions in `voicepick/` (25 distinct audios, same 4 lines each, judged
earlier by 3 Gemini audio models × 2-3 reps). Spearman correlations with the judges:

| Measure | judges calling it flat/robotic/deadpan (word rate) | judges' naturalness |
|---|---|---|
| `f0_vel_st_s` (melody movement) | **-0.50** (p 0.01) | **+0.44** (p 0.03) |
| `dur_cv` (syllable-length contrast) | **-0.40** (p 0.04) | **+0.50** (p 0.01) |
| `pauses_10syl` | **-0.48** (p 0.01) | +0.28 (ns) |
| `int_sd_db` (loudness dynamics) | -0.23 (ns) | **+0.42** (p 0.04) |
| `f0_sd_st` / `f0_range_st` (global) | +0.48 / +0.43 (the "wrong" sign) | -0.20 / -0.11 (ns) |
| BLANDNESS (composite) | +0.21 (ns) | **-0.50** (p 0.01) |
| across-line register SD (`x_f0_sd_st`) | +0.24 (ns) | -0.41 (p 0.04) |

Reading: within these near-identical Kokoro voices, "flat" verdicts follow **melodic movement, uneven syllable timing
and pausing**, not global pitch SD (lower-pitched blends had larger semitone SD and still got called "deadpan"). That
agrees with the DS-WED finding that F0-only measures track people poorly, and it is why the composite weights movement,
timing and dynamics above global SD. Caveats: one TTS engine, one text, LLM judges, n = 25. Re-check the correlation
on the Qwen auditions once judge2 has scored them (the JSON outputs line up by id).

All Kokoro auditions had very low SPREAD: per-line register varied only 0.12-0.57 st and tempo CV 0.01-0.11 across
the four lines. That is the measurable "every line has the same tune" problem, and the one-reference clone would
reproduce it in the dataset. SPREAD itself is **not** validated by these judges: within Kokoro the small line-to-line
register shifts are unmotivated drift (they even went with lower naturalness), not mood. Validate SPREAD on the
mood-tagged Qwen dataset instead (does the `annoyed` group sit louder, higher and faster than `sleepy`?).

Measured ranges for the 25 Kokoro auditions (useful as "typical current TTS" numbers): median F0 145-208 Hz; F0 SD
2.1-4.0 st; range 7.0-12.9 st; F0 velocity 20.5-29.4 st/s; loudness SD 4.1-6.0 dB; articulation rate 3.4-4.6 syl/s;
dur_cv 0.32-0.59; BLANDNESS 28.5-57.8 (median 33.9); SPREAD 1-16 (median 8).

### 2.4 Using the meter

```
V=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice2
# a design audition (4 lines joined by gaps):
$V/venv/bin/python -I $V/blandness.py --split --nlines 4 --target taylor d_sunny_1.wav
# a folder of per-line wavs (design.py's <id>_l<i>.wav copied into one folder, or a Piper test set):
$V/venv/bin/python -I $V/blandness.py --target taylor path/to/folder/
# the dataset, per tag (samples 40 lines per tag), plus a BETWEEN TAGS line (register SD, tempo CV):
$V/venv/bin/python -I $V/blandness.py --tags taylor_lines.tsv --sample 40 --target taylor /path/to/ds/wavs/
# --json out.json keeps every per-line number
```
Pure CPU, no network; ~0.2 s per line. Install: `python3 -m venv venv && venv/bin/pip install praat-parselmouth numpy
soundfile scipy` (already done in `voice2/venv`). It runs on the pod too if copied there (needs the same pip install).

Suggested gates:
- **Casting**: add the meter to judge2's ranking as a tie-breaker, e.g. `+0.15 × (liveliness/10)` on its 10-point
  scale, but only for voices inside the Taylor F0 band, and penalise any HIGH flags (cartoon range).
- **Dataset**: per tag, BLANDNESS <= ~45 except `sleepy` and the edge/refuse mood (they are allowed to be flatter);
  BETWEEN TAGS register SD >= ~1 st and tempo CV >= ~0.08. If the dataset fails SPREAD, the mood references are not
  doing their job.
- **Piper**: compare each speaker's held-out output with the same-tag dataset lines; if Piper loses more than ~25% of
  `f0_vel_st_s` or `dur_cv`, raise that speaker's `noise_scale` / `noise_w` (§4.4).

### 2.5 Taylor's target bands (engineering targets, my judgement from §1 and §2.1; tune by ear)

| Measure | Band | Reasoning |
|---|---|---|
| median F0 | 165-215 Hz | "grounded, not squeaky, not deep", low-mid for a young woman |
| F0 SD | 2.8-5.0 st | above the ~1.6 st "monotone" PVQ point, below cartoon |
| F0 range (5-95%) | 8-16 st | wide on the words she leans on |
| F0 velocity | 12-40 st/s | moving melody; Kokoro sat at 20-29 |
| loudness SD | 4.5-9 dB | flare vs lazy porch |
| articulation rate | 3.6-5.2 syl/s | Southern-slow at rest, faster when she flares |
| dur_cv | 0.40-0.80 | the drawl: long stressed vowels, swallowed small words |
| across-line register SD | 1.0-3.0 st | different lines, different deliveries |
| across-line tempo CV | 0.08-0.25 | lazy vs flare |

---

## 3. Qwen3-TTS: design, clone, and mood

### 3.1 What VoiceDesign understands

- The model card: natural-language instructions give "flexible control over timbre, emotion, and prosody"; the README
  says tone, speaking rate and emotional expression adapt to "instructions and text semantics" (the *text itself*
  steers delivery too).
- The technical report (arXiv 2601.15621) evaluates VoiceDesign on **InstructTTSEval**, whose acoustic-parameter task
  specifies 12 attributes: **pitch, speed, emotion, gender, age, clarity, fluency, accent, texture, tone, volume,
  personality** (InstructTTSEval, arXiv 2506.16381). So accent and personality are things it was scored on. The 1.7B
  VoiceDesign model scored 82.9 (English) on attribute accuracy, ahead of Hume and VoiceSculptor. During training a
  "thinking pattern" was probabilistically activated to help with complex descriptions.
- Instructs are prepended in ChatML (`<|im_start|>user\n{instruct}<|im_end|>`, seen in
  `qwen_tts/inference/qwen3_tts_model.py` on the pod).
- Official examples are sentence-style and state-of-mind oriented: "Speak in an incredulous tone, but with a hint of
  panic beginning to creep into your voice." and "Male, 17 years old, tenor range, gaining confidence - deeper breath
  support now, though vowels still tighten when nervous" (README).
- Accent: a docs mirror shows "Female, Southern US accent, warm and hospitable tone" as an example; third-party guides
  say gender, age, pitch, pace, emotional tone and timbre are reliable while **accent is the least reliable** (and some
  English voices carry a Chinese accent). No published test of Southern US accent quality exists; our blind judges'
  `accent` field is the test.
- Prompting tips gathered: be specific and multi-dimensional (Alibaba: a bare "female voice" is too vague; combine
  gender, age, pitch, pace, emotion; 2,048-char cap on their API); use concrete adjectives ("deep, crisp, fast-paced",
  not "nice"); describe the emotional state, not only the sound; **lead with gender** before emotion words, because
  emotion words can pull the timbre (a HF model-card note). Prefer positive descriptions; negations in instructs are
  unreliable in instruction-tuned TTS generally (my caution, not a documented Qwen finding), so keep "never X" to one.

### 3.2 Base voice clone: does it carry mood? Yes, the reference's

- Two clone modes (pod source and README): `x_vector_only_mode=True` uses only the speaker embedding (no transcript
  needed, README warns quality may drop); `x_vector_only_mode=False` = **ICL mode**: the model conditions on the
  reference transcript + reference speech codes and continues from them. The report says ICL "better preserves
  prosody" (HF papers summary of 2601.15621). In code, the speaker embedding is used in both modes, and ICL adds the
  reference codes (`generate_icl_prompt` in `modeling_qwen3_tts.py`).
- **No instruct control on Base**: the capability table lists Instruction Control "No" for both Base models;
  `generate_voice_clone` has no `instruct` argument. A HF discussion reports that passing an instruction to Base "only
  clones the voice as it is"; the suggested route was fine-tuning, with "mediocre at best" results.
- Consequence for us: in ICL mode the reference clip *is* the style control. One reference = one style for 3,600 lines.

### 3.3 Same voice, different emotion: what Qwen3-TTS offers

| Route | Same voice? | Mood control? | Verdict |
|---|---|---|---|
| CustomVoice 1.7B + instruct | Yes, but only its 9 preset speakers | Yes ("Very happy.", "用特别愤怒的语气说") | Not her voice |
| VoiceDesign with a mood clause added | The description *is* the voice, so changing it can change the person; seeds vary timbre | Yes | Use only to make mood *references*, then check identity (§3.4) |
| Fine-tune Base on her lines (official finetuning/, single-speaker only) | Yes | Not documented; base has no instruct training; "mediocre" per the HF thread | Not worth it now |
| Base ICL with a mood-specific reference clip | Mostly (timbre from the clip) | Yes, by example | **The practical route** |
| Base ICL, mood clip's codes + the canonical clip's speaker embedding (hybrid, below) | Anchored by the canonical embedding | By example | Promising; untested, A/B it |

**Suggested audition lines and wording for design.py** (before it runs; all phrases positive, gender and age first):
```
LINES = ["Heya. Yeah, that's yours there. Napkins is already in the bag.",
         "Ya keep lookin'. Go on, I'm in no hurry.",
         "Oh come on! That's like the third time this month! Gotta tell Jim 'bout it.",
         "Reckon I'm made of somethin', sugar. Everything is. Anyways, ya eaten?"]
BASE = ("Female, 21 years old, from a small town in rural Texas, talking easy to someone she likes. "
        "Natural Texas country accent, lived-in and not exaggerated: drawn-out vowels on the words she leans on, "
        "'I' and 'my' flattened toward 'ah' and 'mah', clear r's. Low-mid, warm voice with a little grit and a smile "
        "you can hear. ")
# each style adds movement, not just mood words:
'sunny': "Relaxed and completely at ease but lively: her pitch rises and falls a lot, she stretches the words that "
         "matter and rattles off the little ones quick, and statements land low and sure. Amused and confident."
'tease': "Teasing and amused, talking down to him lovingly like a favorite nephew, a playful sing-song melody and a "
         "low chuckle in her voice, a beat of pause before the punchline."
'porch': "Lazy hot-afternoon drawl, content and sure of herself, wide lazy pitch glides on long vowels, dry humor."
'bold':  "Bold, sunny country girl with a quick laugh, punchy and expressive, big pitch swings on emphasis, sassy."
```
(Index 3 stays the calm reference line `dataset.py` uses; the flare line gives the judges and the meter something to
measure range on. If any accent phrasing wins clearly, keep it. A/B the accent wording, e.g. "Texas country accent"
vs "rural Texan accent" vs "Southern American accent with a Texas twang", on the judges' `accent_fit`.)

### 3.4 Making mood references in the same voice

1. Take the winner's exact instruct and seed. For each mood, add one mood sentence and give it 3-4 mood-appropriate
   lines (with "!" where it fits). Generate 3-4 seeds per mood.
2. Identity gate: on the Base model, `create_voice_clone_prompt(ref_audio=..., x_vector_only_mode=True)` returns
   `ref_spk_embedding` (the Base model's own speaker encoder). Compute cosine similarity of each mood clip to the
   canonical clip; set the bar from the winner's own 4 lines (their pairwise cosines = "same person" range) and keep
   only mood clips inside it. Also have judge2 rate "same person as this reference?" if needed.
3. Fallback that guarantees identity: clone mood-laden text from the canonical reference with Base (the text steers
   tone), sample a few takes, keep those whose meter readings fit the mood (e.g. flare: loudest/highest/fastest), and
   use *those* as the mood references (bootstrapping).
4. Hybrid prompt (anchors timbre, borrows the mood's prosody). From the pod source, a prompt item is
   `VoiceClonePromptItem(ref_code, ref_spk_embedding, x_vector_only_mode, icl_mode, ref_text)`, and
   `generate_voice_clone` accepts a list of items, one per line in the batch:
```python
from qwen_tts.inference.qwen3_tts_model import VoiceClonePromptItem
canon = tts.create_voice_clone_prompt(ref_audio=canon_wav, ref_text=canon_text)[0]
m = tts.create_voice_clone_prompt(ref_audio=mood_wav, ref_text=mood_text)[0]
mood_item = VoiceClonePromptItem(ref_code=m.ref_code, ref_spk_embedding=canon.ref_spk_embedding,
                                 x_vector_only_mode=False, icl_mode=True, ref_text=mood_text)
wavs, sr = tts.generate_voice_clone(text=texts, language=["English"] * len(texts),
                                    voice_clone_prompt=[items_by_mood[mood_of(r)] for r in batch])
```
   Untested: compare plain mood-clip ICL vs hybrid on speaker cosine to canon and on the meter.

Suggested moods (map from the 17 tags; target >= 300 lines each for Piper, §4):

| Mood (Piper sid) | Tags | Lines now | Delivery |
|---|---|---|---|
| 0 sunny (default) | plain, route, bike, farm, numbers, search, phone, question, greet, warm, sad (as shrug) | ~2,550 | relaxed, lively melody, falls land sure |
| 1 tease | tease, react | 513 | sing-song, chuckle, lazy vowels, beat before punchline |
| 2 flare | annoyed (+ new "!" lines) | 135 (+~200) | loud, bright, fast, short clauses, resets sunny |
| 3 firm | refuse | 163 (+~140) | cool, low, short, final falls (the quiet "edge" lives here, used sparingly) |
| 4 sleepy | sleepy | 148 (+~150) | slow, low, content, half-yawn |
| 5 story (optional) | story | 94 (+~200) | gossip with relish, quicker, rising to the good part |

### 3.5 Dataset generation changes (dataset.py), in priority order

1. One prompt item per mood (above) instead of one global `prompt`.
2. Generate 2-3 candidates per line; keep the passing take (WER gate as now) with the **lowest blandness within the
   mood's band** (call the meter's `line_stats` in-process; it is cheap). Costs ~2-3× the generation time (~1-1.5 h now,
   so +1-3 h at $2.69/h).
3. Log reject rate per tag; if `annoyed`/`tease` reject far more than `plain`, the gate is filtering out expressiveness:
   relax WER to ~0.2 for lines under 6 words or for exclamatory lines, and add "onnnn"-style elongations and
   interjections to the normaliser.
4. Sampling defaults (pod source): temperature 0.9, top_k 50, top_p 1.0, repetition_penalty 1.05, same for the
   sub-talker. Leave them; candidate selection is a safer lever than temperature (WER climbs fast).

---

## 4. Piper (piper1-gpl, commit 46c3c71): moods as speakers

### 4.1 Can one voice be trained multi-speaker with each speaker a mood, warm-started from hifi_tts_92? Yes

Read from the commit's source (raw GitHub at 46c3c71) and cross-checked in the published piper-tts 1.9.0 wheel:
- **Data**: with `--model.num_speakers N` (> 1) the CSV becomes `id|speaker|text|phoneme_ids` for
  `--data.dataset_type phoneme_ids` (the reader takes `row[1]` as the speaker *name* and `row[-2]`, `row[-1]` as text
  and ids). Names map to ids in order of first appearance; the map is written into the voice config as
  `speaker_id_map`. Put the default mood's lines first (or sort) so "sunny" gets id 0. `model.num_speakers` is linked
  to `data.num_speakers` by the CLI; the data module asserts the CSV has no more speakers than that.
- **Model**: `num_speakers > 1` with `gin_channels` 0 is raised to 512 automatically. The speaker embedding
  `emb_g = nn.Embedding(n_speakers, gin_channels)` conditions the duration predictor, the flow, the decoder and the
  posterior encoder; the **text encoder does not see the speaker** (so moods act on durations, the latent-to-audio flow
  and the vocoder, which is where prosody and voice quality live in VITS).
- **Warm start from a single-speaker base**: `--model.warmstart_ckpt` copies every parameter whose name and shape
  match, starts a fresh optimizer, and (this commit) **zeroes the new speaker-conditioning projections**
  (`.cond.*`, `.cond_layer.*`). Its docstring: without this, "about a quarter of the generator [adds] noise to
  activations the copied weights were trained without... At zero, each speaker's contribution starts at exactly
  nothing, so the model begins as the base and learns the speakers apart from there." This is exactly the case of
  hifi_tts_92 (single speaker). Old rhasspy Piper needed `--resume_from_single_speaker_checkpoint` for this; 1.8's
  warm start covers it.
- **train.sh changes**: add `--model.num_speakers <N>` (optionally `--model.gin_channels 256` to keep the model a bit
  smaller), and make dataset.py write `id|mood|text|ids`. Everything else stays.
- **Size**: the extra conditioning adds roughly 3-4 M parameters to the exported generator at gin 512 (four flow
  coupling layers × 512×1536 plus decoder/duration projections; my estimate, not measured), i.e. a few MB in int8.
- **Balance**: with shared weights a mood can learn from a few hundred lines, but very small groups (story 94) risk
  mumbling; aim for >= 300 per mood or merge (story -> tease, sleepy stays).
- **Literature**: emotion IDs as a global VITS condition is the standard approach (Period VITS uses speaker and emotion
  embeddings as global conditions; a Coqui-TTS commit adds an emotion embedding to VITS next to the speaker one).

### 4.2 Runtime: speaker id and the three scales

- **Exported ONNX** (export_onnx.py at 46c3c71): inputs `input`, `input_lengths`, `scales` = [noise_scale,
  length_scale, noise_scale_w], and `sid` when num_speakers > 1.
- **The phone (piper.js)**: builds `scales` per call from the config's `inference` block (defaults 0.667 / 1.0 / 0.8,
  `length / speed`), and already adds `sid = 0` when the model has a `sid` input. So a mood model drops in with no app
  change and speaks mood 0. Wiring moods later = pass `sid` (and optionally per-mood scales) per call; both are cheap
  per-call tensors in ONNX Runtime.
- **sherpa-onnx**: `sid` and `speed` are per call (`generate(text, sid=..., speed=...)`; an out-of-range sid falls back
  to 0 with a warning); `noise_scale` (0.667), `noise_scale_w` (0.8) and `length_scale` (1.0) are fixed in
  `OfflineTtsVitsModelConfig` at load time; `speed != 1` overrides length_scale as `1/speed`. Per-mood noise values in
  sherpa would need one engine instance per preset. It reads `n_speakers` from the ONNX metadata (sherpa_meta.py
  already writes it from the config). See item 8 in §0 about sherpa-onnx 2.x.

### 4.3 What the scales do (VITS inference, from models.py at 46c3c71)

- `noise_scale`: the acoustic latent is sampled as `z_p = m_p + randn × exp(logs_p) × noise_scale`. Higher = more
  frame-level variation (pitch, energy, texture); lower = cleaner and flatter. Too high = wobble and rasp. Community
  docs say the same: lower "cleaner but more monotone", higher "more variation but may introduce artifacts" (phoonnx
  docs; platypush calls it the "expressiveness scale").
- `noise_w` (`noise_scale_w`): scales the stochastic duration predictor's noise; 0 makes durations deterministic
  (robotic, even timing); higher = more rhythmic variety ("phoneme width variation"). This is the knob for the drawl's
  uneven timing. The DS-WED study found duration perturbation alone raised measured prosody diversity 14-29%.
- `length_scale`: multiplies all durations (tempo). It does *not* make a drawl (uniform stretch); use it per mood.

Starting presets to tune with the meter and ears (not tested yet; need the trained model):

| Mood | noise_scale | length_scale | noise_w |
|---|---|---|---|
| sunny | 0.72 | 1.05 | 0.90 |
| tease | 0.75 | 1.10 | 1.00 |
| flare | 0.75 | 0.90 | 0.80 |
| firm / edge | 0.55 | 1.00 | 0.50 |
| sleepy | 0.60 | 1.20 | 0.80 |

### 4.4 Expect some flattening, and check it

VITS-family models tend to average expressive data. After training, synthesise the held-out lines per speaker,
measure with `blandness.py`, and compare with the same tag in the dataset. If a speaker lost more than ~25% of melody
movement or timing contrast, first raise its noise values, then consider more epochs (GAN training keeps improving
detail after mel loss saturates, as the commit's own `__main__.py` comment notes).

---

## 5. The phone phonemizer and her dialect words (tested here)

Run through the phone's own code (`piperweb/ids_for_training.mjs` -> `live/js/piper.js` + Kokoro's espeak-ng), saved in
`voice2/espeak_probe/`. Training uses the same ids, so whatever this says is what Piper learns and what the phone sends.

| She writes | Phone phonemes | Heard as | Should be |
|---|---|---|---|
| ridin' / drivin' / hidin' / writin' / bikin' / smilin' / likin' / bitin' | ɹˈɪdɪn, dɹˈɪvɪn, hˈɪdɪn, ɹˈɪtɪn, bˈɪkɪn... | "riddin", "drivven", "hiddin", "rittin", "bickin" | ɹˈaɪdɪn, dɹˈaɪvɪn... |
| makin' / takin' / wakin' / bakin' / shakin' | mˈækɪn, tˈækɪn... | "mackin", "tackin" | mˈeɪkɪn, tˈeɪkɪn |
| comin' / hopin' / closin' | kˈɑːmɪn, hˈɑːpɪn, klˈɑːsɪn | "cahmin", "hoppin", "clossin" | kˈʌmɪn, hˈoʊpɪn, klˈoʊzɪn |
| bein' / givin' / changin' / hangin' | bˈeɪn, dʒˈɪvɪn, tʃˈæŋɡɪn, hˈæŋɡɪn | "bane", "jivvin", "chang-gin" | bˈiːɪn, ɡˈɪvɪn, tʃˈeɪndʒɪn, hˈæŋɪn |
| ye | jiː | archaic "yee" | jə ("ya" already gives jɐ) |
| Aight | ˈeɪt | "eight" | ˈaɪt / ˈɑːt ("A'ight" gives ɐˈaɪt) |
| ol' | ˈɑːl | "all" | ˈoʊl ("ole" gives it) |
| mm-hm / mhm | ˌɛmˈɛmˌeɪtʃˈɛm | spelled out | m̩ˈhm̩ (override) |
| hmph / pfft | ˌeɪtʃˌɛmpˌiːˈeɪtʃ / pˌiːˌɛf... | spelled out | override or avoid |
| Oh come onnnn!!! | ˈoʊ kˈʌm ˈɑːn! | length lost | optional: map repeated letters to ː |

In the current dataset: 175 distinct "-in'" words (931 tokens); 47 of them (150 tokens) get a different stem than
their "-ing" form (worst: evenin' 25, eatin' 14, comin' 14, bein' 9, hangin' 9, ridin' 5); "Aight" 22 lines, "ol'" 30,
"mm-hm" 12. Small in the data, but these are the words the live LLM will write all day in her voice.

**Fix (one place, in piper.js `phonemize`, which both the trainer's id tool and the phone use)**: for a word ending in
`in'`, phonemize the `-ing` form and turn its final `ŋ` into `n`; add a tiny override table (`ye`->`jə`, `aight`->`ˈaɪt`,
`ol'`->`ˈoʊl`, `mm-hm`/`mhm`->`mˈhm`). Optionally treat every word-final polysyllabic `ɪŋ` as `ɪn` at runtime, which
matches "every terminal G dropped" even when the LLM spells "-ing". Then remake `phone_ids.tsv` with
`ids_for_training.mjs` *before* training. Also use "ya" instead of "ye" in the design/dataset reference lines so Qwen
does not say "yee".

---

## 6. Files made here

- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice2/blandness.py`: the meter
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice2/controls.py`: pitch-scaled validation controls
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice2/kokoro_auditions.txt` and `.json`: the 31 earlier auditions measured
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice2/controls.txt`: control results
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice2/espeak_probe/`: phone-phonemizer probes
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice2/venv/`: parselmouth 0.4.7 (Praat 6.1.38), numpy, scipy, soundfile

Nothing was started on the pod (read-only `grep`/`sed` of the installed qwen_tts source only); no app files touched;
nothing committed.

---

## Sources

Southern / Texas English
- Thomas, E. R. (1997). A rural/metropolitan split in the speech of Texas Anglos. *Language Variation and Change* 9.
  https://resolve.cambridge.org/core/journals/language-variation-and-change/article/ruralmetropolitan-split-in-the-speech-of-texas-anglos/50DDC25C6F1724D4A284B665F8445DC2
- Brunet (2022), *Anglophonia*: /ai/ monophthongization contexts, SVS, drawl. https://journals.openedition.org/anglophonia/4781
- Jung (2011), /ai/ in Central Texas (SALSA). https://asol.ling.utexas.edu/salsa/proceedings/2011/07TLF54-Jung.pdf
- UT News (2012), "Do you speak Texan?" (Hinrichs, Texas English Project). https://news.utexas.edu/2012/05/07/do-you-speak-texan/
- Texas Monthly, "Drawl or nothin'" (Bailey & Tillery findings). https://www.texasmonthly.com/articles/drawl-or-nothin/
- Warner-Garcia (2012), y'all among young Texans (SALSA). https://asol.ling.utexas.edu/salsa/proceedings/2012/WarnerGarcia.pdf
- Renwick et al. (2023), Boomer peak or Gen X cliff? SVS to LBMS in Georgia English. https://resolve.cambridge.org/core/services/aop-cambridge-core/content/view/6AEA44E9263DFAE376F3BB20E087E5F9/S095439452300011Xa.pdf/boomer-peak-or-gen-x-cliff-from-svs-to-lbms-in-georgia-english.pdf
- NPR (2023), Are Southern accents disappearing? https://www.npr.org/2023/09/17/1200026181/are-southern-accents-disappearing-linguists-say-yes
- Renwick, UGA, on pin-pen and decline. https://mrenwick.franklinresearch.uga.edu/node/520
- Southern Vowel Shift overview. https://www.wikiwand.com/en/articles/Southern_Vowel_Shift
- Drawl; pin-pen (Wikipedia mirrors). https://EN.wikipedia.com/wiki/Drawl , https://EN.wikipedia.com/wiki/Kit_split
- Feagin (2000), review on Southern "long i" (American Speech). https://muse.jhu.edu/article/2767
- Jacewicz, Fox, O'Neill & Salmons (2009), Articulation rate across dialect, age, and gender. https://www.cambridge.org/core/journals/language-variation-and-change/article/articulation-rate-across-dialect-age-and-gender/163BEAF756A364466D91DCF39796CE66
- Jacewicz, Fox & Wei (2010), JASA. https://pmc.ncbi.nlm.nih.gov/articles/PMC2933259
- Clopper & Smiljanic (2011), Effects of gender and regional dialect on prosodic patterns in American English. https://pmc.ncbi.nlm.nih.gov/articles/PMC3113495/
- Burdin (2016) dissertation (secondary summary of Clopper & Smiljanic). https://linguistics.osu.edu/sites/linguistics.osu.edu/files/RachelBurdin_diss.pdf
- Campbell-Kibler dissertation ch. 2 (Houston 1985 ING data). https://www.asc.ohio-state.edu/campbell-kibler.1/KCK_diss_ch2.pdf
- Laturnus et al. (NWAV45), ING by morphological class, North vs South. https://ling-webapps.fass.sfu.ca/nwav45/wp-content/uploads/2016/09/240-Laturnus-et-al.pdf
- Fake-accent commentary: https://www.backstage.com/magazine/article/how-to-do-a-southern-accent-75899/ ,
  https://www.pressreader.com/usa/arkansas-democrat-gazette/20211218/282389812795051 , https://gardenandgun.com/?p=209139 ,
  https://strommeninc.com/southern-accent-tutors/ , https://boards.straightdope.com/t/actors-from-outside-the-southeastern-u-s-or-even-the-country-doing-southern-accents-do-they-usually-do-it-well/914563?page=4
- Twang: Titze et al. (2003). https://experts.arizona.edu/en/publications/source-and-filter-adjustments-affecting-the-perception-of-the-voc/ ;
  Steinhauer et al. (1992) ASA abstract https://auditory.org/asamtgs/asa92nwo/2pSP/2pSP13.html ; NPR (2025) https://www.npr.org/2025/11/19/nx-s1-5601868/how-a-twangy-voice-can-help-you-be-heard

Prosody and blandness
- Hincks (2005), Measuring liveliness in presentation speech (Interspeech). https://www.isca-archive.org/interspeech_2005/hincks05_interspeech.html
- PVQ values (monotone 0.092 vs dynamic 0.179). https://arxiv.org/pdf/1801.00453
- Traunmüller & Eriksson, F0 excursions and liveliness. https://journals.lub.lu.se/LWPL/article/download/2563/2138/5217
- Read vs spontaneous F0 variability (review, Revista Abralin). https://revista.abralin.org/index.php/abralin/article/download/1800/2234/
- DS-WED: Measuring prosody diversity in zero-shot TTS. https://arxiv.org/html/2509.19928v2 (summary: https://huggingface.co/papers/2509.19928)
- StoryTTS (pitch SD as an expressiveness statistic). https://arxiv.org/html/2404.14946v1
- Juslin & Laukka (2003) via review. https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2013.00184/pdf
- Period VITS. https://arxiv.org/pdf/2210.15964
- Method references (not re-fetched): de Jong & Wempe (2009) Behavior Research Methods 41(2) (syllable nuclei);
  De Looze & Hirst (2008) Speech Prosody (two-pass pitch range).

Qwen3-TTS
- README. https://github.com/QwenLM/Qwen3-TTS (raw: https://raw.githubusercontent.com/QwenLM/Qwen3-TTS/HEAD/README.md)
- Technical report arXiv 2601.15621. https://arxiv.org/abs/2601.15621 ; https://huggingface.co/papers/2601.15621
- Fine-tuning README. https://raw.githubusercontent.com/QwenLM/Qwen3-TTS/HEAD/finetuning/README.md
- VoiceDesign model card. https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign
- HF discussion: instruct on Base. https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice/discussions/38
- InstructTTSEval. https://arxiv.org/pdf/2506.16381
- Alibaba Model Studio voice design. https://help.aliyun.com/en/model-studio/qwen-tts-voice-design
- Third-party guides (accent reliability, examples): https://www.mintlify.com/QwenLM/Qwen3-TTS/guides/voice-design ,
  https://betterstack.com/community/guides/ai/qwen3-tts/
- Installed source on the pod (read only): `qwen_tts/inference/qwen3_tts_model.py`, `qwen_tts/core/models/modeling_qwen3_tts.py`.

Piper / sherpa-onnx
- piper1-gpl at 46c3c71: https://raw.githubusercontent.com/OHF-Voice/piper1-gpl/46c3c71/docs/TRAINING.md ,
  .../src/piper/train/vits/lightning.py , .../models.py , .../dataset.py , .../src/piper/train/__main__.py ,
  .../src/piper/train/export_onnx.py ; cross-checked in the piper-tts 1.8.0 and 1.9.0 wheels from PyPI.
- rhasspy Piper TRAINING.md (single->multi flag). https://GitHub.com/rhasspy/piper/blob/master/TRAINING.md
- piper-checkpoints discussion. https://huggingface.co/datasets/rhasspy/piper-checkpoints/discussions/8
- sherpa-onnx: https://raw.githubusercontent.com/k2-fsa/sherpa-onnx/master/sherpa-onnx/csrc/offline-tts-vits-model.cc ,
  .../offline-tts-vits-impl.h , .../offline-tts-vits-model-config.h , .../python/csrc/offline-tts-vits-model-config.cc ,
  CHANGELOG https://raw.githubusercontent.com/k2-fsa/sherpa-onnx/master/CHANGELOG.md
- noise_scale / noise_w descriptions: https://deepwiki.com/TigreGotico/phoonnx/5.2-synthesis-configuration ,
  https://docs.platypush.tech/platypush/plugins/tts.piper.html
- Emotion embedding in VITS (Coqui commit). https://hiplab.mc.vanderbilt.edu/git/Medix-AI/coqui-tts/commit/e3520e9e9f371bbc742e00408eb29492ab81bf63

Network note: arxiv.org, pmc.ncbi.nlm.nih.gov, wikipedia.org, pbs.org, isca-archive.org, alibabacloud.com, getstream.io
and mintlify.com could not be fetched from this session (not in its allowed hosts); facts from those come from search
summaries and are marked as such where it matters.
