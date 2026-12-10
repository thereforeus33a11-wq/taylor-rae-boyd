# Taylor's voice, round 6: the "alive" teacher bake-off (plan)

Written 5 Dec 2026 for the bake-off worker. Everything here is planned and dry-tested on the laptop side only. The
pod scripts are drafts and have not been run yet.

## 0. What this round fixes

- **The user's verdict** on both current voices (the Kokoro vowel-rewrite clip and the Qwen "b22" clone): *"flat,
  monotone and has no life to it. It doesn't have any emotion in it."*
- **The user's instruction:** don't keep the base voice unless it can be radically changed to fit her personality.
- **Why the voices are flat:**
  1. Every casting description had its lively words removed, so the designs asked for a calm reader.
  2. The Qwen Base clone has no emotion input. It copies the calm of its reference clip.
  3. Kokoro's cadence is flat by design.
  4. Nothing ever asked the judges whether they could *hear* the intended feeling.
- **The fix has three parts:**
  1. A **new timbre**, designed from text with lively wording.
  2. An engine that **performs**, driven by per-mood controls plus a per-mood reference clip in her own timbre.
  3. A **blind emotion test**: the judge hears the line, is never told the mood, and we score whether they named the
     right feeling.
- **The base voice is replaced.** b22 and Kokoro are kept only as the "flat anchors" that calibrate the judges.
- **Phone constraint:** the phone voice (Piper/VITS through sherpa-onnx, 7 mood speakers) can only be as lively as its
  teacher. So the teacher is the thing to fix.

Measured proof of the flatness (prosody meter, `voice2/blandness.py`, on the user's two clips, 7 mood lines each):

| Clip | Pitch change across the 7 moods | Angry/happy lines minus sleepy line |
|---|---|---|
| Kokoro rwA | 0.9 semitones | −0.7 st (the "angry" line is *lower* than the sleepy one) |
| b22 H_l1 | 4.2 semitones | +1.0 st |

A lively teacher should show several semitones of contrast, with flare and bright clearly above sleepy (targets in
§3).

## 1. Candidates (3 primaries + 1 helper engine; 1 reserve)

All candidates are open models whose licences allow us to train her phone model on their output. None is a real
person's voice.

- We never use a built-in or stock voice.
- Every engine always receives one of **our own** generated clips as its voice. The chain goes back to a voice that
  VoxCPM2 designed from a text description alone.

| # | Engine | Licence | Why it's here | How it gets emotion | Install risk |
|---|---|---|---|---|---|
| A | **VoxCPM2** (openbmb/VoxCPM2, voxcpm 2.0.3), 2B, 48 kHz | Apache-2.0 | Designs the new timbre from text (no reference). Best published role-play score among the open instruct models (InstructTTSEval-EN RP 71.4). Already installed on this pod type once | Style note in brackets on a controllable clone ("(teasing, low and amused…)"), or an "ultimate clone" continuing an emotional reference clip | Low (known recipe) |
| B | **Chatterbox 0.5B + Chatterbox-Turbo 350M** (Resemble AI) | MIT (outputs carry an inaudible Perth watermark; leave it in) | Explicit emotion-intensity knob (`exaggeration`), blind-test wins on emotion. Turbo adds real laughs and sighs via tags | `exaggeration` + `cfg_weight` per mood, plus the mood reference clip; Turbo: `[laugh] [chuckle] [sigh] [groan]` | Medium (pins torch 2.6, which lacks Blackwell kernels: installed without deps on torch 2.8) |
| C | **Ming-3.0-tts-0.5b** (inclusionAI) | MIT | #1 open-weights model in the independent Artificial Analysis *Controlled Voice* arena (1069 Elo, Oct 2026); explicit EMOTION task; inline `[Laughter] [Sigh] [Dissatisfaction-hnn]` | Mood reference clip + inline tags (M1); EMOTION task 高兴 happy / 愤怒 angry on the bright and flare lines (M2) | Medium (requirements pin torch 2.6 → override) |
| D | **ZONOS3-Mini** (Zyphra), 886M MoE, 44.1 kHz | Weights Apache-2.0, code MIT | Hidden-space emotion steering that keeps the speaker. Includes a `conversational` direction ("sounds spontaneous rather than read"). Trained IPA tokens let the drawl be written in. Runs on phones (a possible future on-device teacher) | Per-mood control doses (valence, arousal, happy, angry, calm, tempo, loud, expressive, conversational) on the mood reference (Z1) or on her embedding with pitch range +1 and control CFG 1.5 (Z2); Zi adds the accent phonemes | High (newest code; server tested on H100, not Blackwell; JIT compile). Fallback: the plain-PyTorch reference generator |
| R | *Reserve:* **Higgs Audio v2** 3B (Boson) | Boson Higgs Audio 2 Community Licence (Llama 3 based), **conditional** | Best published open emotion score (EmergentTTS-Eval Emotions 75.7 %). Install proven in E1 | Scene prompt per mood + mood reference clip | Low, but run **only if two or more primaries fail to install** (licence: see §10) |

Excluded, and why (from `voice6/research/TEACHERS.md`):

| Excluded | Reason |
|---|---|
| IndexTTS2 / 2.5 | Licence forbids using it to improve another AI model |
| Fish S1-mini / S2 Pro / Drama 3 | Non-commercial, research-only, or a licence that bans training speech models on its audio |
| Spark-TTS | CC BY-NC-SA |
| F5/E2-TTS | Weights CC BY-NC |
| OmniVoice | Weights CC BY-NC |
| Llasa | CC BY-NC |
| Voxtral 4B, Breeze 2, Higgs v3, Reverb, MiraTTS | Non-commercial or research only |
| AuK | Needs Qwen2.5-Omni-3B, which is research-licence |
| Kyutai TTS | Its voices are embeddings of real people's recordings |
| VibeVoice | Card limits it to research use |
| Dramabox | Conditional licence: left as the user's call |
| Qwen3-TTS Base | Its clone has no emotion input: the source of the flatness |

## 2. Her new timbre (one master voice for every engine)

**Designed by VoxCPM2 from text only.**

- **Design line** (sunny, everyday voice): "Heya! Got five drops left, then I'm headed for somethin' cold. Take a left
  at the feed store, it's the blue house with the dog. Can't miss it, hon."
- **Target** (VOICE_PROFILE / Taylor_ID):
  - a 21-year-old woman from rural East Texas;
  - lively, teasing, warm but firm, quick;
  - mid pitch (centre 185–210 Hz);
  - warm chest voice, bright edge, light dry grain;
  - **not** breathy, sultry, girlish or old.
- **Descriptions** (each × 8 seeds; seeds 6100+k, 6200+k, 6300+k):
  - **d1:** "A 21-year-old woman from a small town in rural East Texas, chatting with a friend. Natural East Texas
    drawl. Medium pitch with a full, warm chest voice, a bright forward edge and a light dry grain; firm and clear,
    never breathy, squeaky or old. Lively and quick-witted: pitch that jumps and slides, a smile you can hear, an easy
    laugh."
  - **d2:** "Young Texan woman, about twenty-one, a tough, outdoorsy bike courier, warm but firm. Mid-range voice with
    solid chest resonance and a slightly sun-dried texture, full and firm, not breathy or girlish. Quick, teasing and
    amused: big pitch swings, sly drawn-out vowels, punchy little words, a chuckle in her voice. Rural East Texas
    drawl."
  - **d3:** "A real, unscripted conversation: a 21-year-old woman from rural East Texas talking easy and fast with
    someone she likes, not reading. Warm, confident, playful and a little bossy. Mid pitch, full and clear voice,
    never sultry, childish or old. Animated and expressive, with a natural Southern drawl, stretched vowels and
    dropped g's."
  - **Retry only** (d4, d5; seeds 6600+k, 6700+k): an outgoing, funny country woman with a medium-low warm voice and a
    little grit; and a confident, sassy alto with a big warm laugh. Full texts are in `plan/lines10.json`.
- **Screen on the pod** (`screen.py design`):
  - median F0 175–225 Hz;
  - Whisper WER ≤ 0.15;
  - length 5–16 s;
  - then livelier first (prosody meter);
  - the top 4 go to judging, at most 2 per description.
- **J0 judge** (local; 4 clips × 3 judges, quality call only). A draw is kept if all of these hold:
  - age fit ≥ 6;
  - liveliness ≥ 6;
  - no famous person named by any judge;
  - no breathy, girlish, old or raspy flag from a majority of judges.

  Highest design score wins (0.35 liveliness + 0.35 real person + 0.2 age fit + 0.1 personality). If none passes, run
  the retry descriptions once. If that also fails, take the best and flag it: the final gates will catch a bad
  timbre.
- **Master and impostors** (`screen.py pick`):
  - The winner becomes `design/master.wav`.
  - Up to 6 other passing draws become **impostors**, other descriptions first.
  - WavLM-SV cannot separate designed women well in absolute terms. So "same voice" means **cosine ≥ 0.86 to the
    master AND closer to the master than to every impostor**.

## 3. Mood references (her timbre, performed in each mood)

- **How they're made:** VoxCPM2 controllable clone of the master, with the mood's style note, saying that mood's
  reference line. The reference lines deliberately avoid the words of the judged lines.
- **Draws:** 7 drives × 4 seeds (6400 + 10·drive + k).
- **Screen** (`screen.py refs`):
  - length 6–12 s (Turbo needs more than 5 s);
  - WER ≤ 0.20;
  - same-voice test;
  - pitch offset from the master closest to the drive's target;
  - livelier wins among lively drives.
- **Fallbacks:** the best same-voice draw, then the master (flagged in `refs/picks.json`).
- **Ref texts:**
  - **sunny:** the design line.
  - **tease:** "Bless yer heart, ya tried. Solid six…"
  - **bright:** "Ha! Y'all ain't even gonna believe this!…"
  - **flare:** "That dang chain, get back in place!…"
  - **firm:** "No. That's the whole answer…"
  - **sleepy:** "Five more minutes. Porch fan's goin'…"
  - **soft:** "Aw, c'mere. Long day, huh?…"

  The full texts are in `lines10.json → ref_text`.

### The per-mood drive table (how each engine is pushed, per mood)

| Mood | VoxCPM2 style note (arm V1; also makes the mood reference) | Chatterbox C1 exag / cfg | C1h exag / cfg | ZONOS3 doses (Z1 uses hidden sets only; Z2/Zi add pitch_range +1, embedding mode) | Ming | Pitch target vs master |
|---|---|---|---|---|---|---|
| sunny | cheerful and relaxed, a warm smile in her voice, lively pitch that jumps and slides, easy conversational pace | 0.65 / 0.4 | 0.9 / 0.3 | mood.valence 2, mood.arousal 1, delivery.conversational 2, expressive.expressive 6 | clone of the sunny reference | +0 st |
| tease | teasing someone she likes, a little lower and slower, amused, lazy sliding pitch, a low chuckle in her voice, in no hurry, full voice, not breathy | 0.55 / 0.3 | 0.8 / 0.3 | mood.valence 1.5, mood.arousal −0.5, delivery.tempo −0.75, delivery.conversational 2, expressive.expressive 4 | clone of the tease reference | −1.5 st |
| bright | delighted and excited, laughing as she talks, brighter and quicker, big pitch swings, loud and happy | 0.95 / 0.35 | 1.3 / 0.3 | emotions.happy 2.5, mood.arousal 2, expressive.expressive 6 | M2: EMOTION 高兴 (happy) | +2 st |
| flare | comically fed up, loud, fast and exasperated, stretching the complaint words, then laughing it off, not truly angry | 1.2 / 0.3 | 1.6 / 0.3 | emotions.angry 2, delivery.loud 1.5, delivery.tempo 0.75, expressive.expressive 4 | M2: EMOTION 愤怒 (angry) | +3.5 st |
| firm | calm, firm and completely sure, low and level, unhurried, warm underneath, short sentences with short final falls | 0.4 / 0.5 | 0.55 / 0.4 | mood.dominance 2.5, mood.valence 0.5, delivery.tempo −0.5 | clone of the firm reference | −1.5 st |
| sleepy | lazy and drowsy on a porch at dusk, low and slow, long drawn-out vowels, content and relaxed, a little gravel at the ends of phrases, not sad | 0.35 / 0.3 | 0.5 / 0.3 | emotions.serene 4 (served alias: calm), mood.arousal −2, delivery.tempo −1.25 | clone of the sleepy reference | −3 st |
| soft (extra) | soft and caring, gentle and quiet, warm and reassuring, steady and unhurried | 0.45 / 0.4 | 0.6 / 0.35 | emotions.serene 2, mood.valence 1.5, mood.loudness −1, delivery.tempo −0.5 | clone of the soft reference | −1 st |

**Notes on the table:**

- **plain** (the seventh phone speaker) is coverage only. It is not judged; it is the sunny reference read evenly.
- **soft** is not a phone speaker. It is judged because the user asked for a caring line; on the phone it maps to firm.
- **Turbo tags** (C2) are inline in the text:
  - [chuckle] on lines 0 and 1;
  - [groan] and [sigh] on line 3;
  - [laugh] on lines 4 and 7 (on line 7 it replaces the written "ha! Ha-ha!");
  - [sigh] on line 5;
  - [groan] on line 8.
- **Ming tags** (M1):
  - [Dissatisfaction-hnn] and [Sigh] on line 3;
  - [Laughter] on lines 4 and 7;
  - [Sigh] on line 5;
  - [Dissatisfaction-hnn] on line 8.
- **ZONOS3 control names** are checked against `GET /v2/controls` at run time. A missing name is dropped and logged;
  a raw set in reference mode is refused by the server, so it is dropped too.
- **ZONOS3 steer-then-hold** stays at the server default (onset 4 s, ramp 1 s, hold 0.35), so stacked liveliness
  doesn't climb into shouting.
- **ZONOS3 word-emphasis spans** are off by default, because that set was fitted on Expresso (CC BY-NC).
- **Higgs scenes** (reserve): one sentence per mood, e.g. flare = "Something just went wrong again and she is
  loudly, comically fed up, then laughs it off."

## 4. Arms, settings and seeds

| Arm | Engine | Voice / reference | Mood drive | Fixed settings |
|---|---|---|---|---|
| V1 | VoxCPM2 controllable clone | master | style note per mood | cfg 2.0, 10 steps |
| V2 | VoxCPM2 ultimate clone | mood reference (prompt wav + its words) | the reference's own performance | cfg 2.0, 10 steps |
| C1 | Chatterbox 0.5B | mood reference | exaggeration/cfg table C1 | temperature 0.8 |
| C1h | Chatterbox 0.5B | mood reference | hotter table C1h | temperature 0.8 |
| C2 | Chatterbox-Turbo | mood reference (> 5 s) | inline tags | defaults |
| M1 | Ming TTS (zero-shot clone) | mood reference + its words | reference + inline tags | `use_spk_emb`, English |
| M2 | Ming EMOTION on lines 3, 4, 7, 8; M1's takes elsewhere | mood reference | 高兴 / 愤怒 | `use_spk_emb` |
| Z1 | ZONOS3 reference mode | mood reference | hidden-space doses | steer-then-hold default |
| Z2 | ZONOS3 embedding mode | master | doses + pitch_range +1 | controls_cfg_scale 1.5 |
| Zi (optional) | ZONOS3 as Z2 + IPA accent groups | master | as Z2 | needs `phoneme_tokens` in /v2/capabilities |
| H1 (reserve) | Higgs v2 | mood reference + scene | scene per mood | temp 0.8, top_k 50, top_p 0.95, RAS 7/2 |

- **Takes:** 3 per line.
- **Seeds:** seed = arm base + 10·line + take. The arm bases are:

  | Arm | V1 | V2 | C1 | C1h | C2 | M1 | M2 | Z1 | Z2 | Zi | H1 |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | Base | 7000 | 7200 | 7400 | 7600 | 7800 | 8000 | 8200 | 8400 | 8600 | 8800 | 9000 |

- **Take selection** (`screen.py takes`, on the pod). For each line:
  - **Gate:** Whisper WER ≤ 0.25 (tags, "(laughs)" and "ha"s stripped).
  - **Gate:** same-voice test (relative).
  - **Score:** −0.5 × |pitch offset − mood target| + 0.05 × liveliness for lively moods (0.02 for calm moods).
  - If no take passes, keep the best and flag the line (`aud/<arm>.json`).
- **Audition:** the 10 chosen lines, 0.8 s gaps, no per-line loudness normalisation.

## 5. The 10 lines

- Lines 0–6 are the 7 audition lines (verbatim from `voice3/pod/lines.json`).
- Lines 7–9 are new, in standard spelling, written for strong emotion:
  - a laugh mid-line;
  - an annoyed line;
  - a soft caring line.
- Judges get the words below (line 7 with "(laughs)" in place of the written "ha! Ha-ha!"), never the moods.

| # | Intended mood (hidden from judges) | Drive | Text | Accepted blind labels |
|---|---|---|---|---|
| 0 | warm hello | sunny | Heya. Yeah, that's yours right there. Napkins is already in the bag. Took me ten minutes into a headwind, felt like I was pedalin' through gravy. Ya have a good one, now. | warm and friendly |
| 1 | teasing flirt | tease | Ya keep lookin'. Go on, I'm in no hurry. Lookin's free, sugar. I'll tell ya when it starts costin'. | teasing or flirtatious |
| 2 | blunt honesty, sweetly | firm | Hon, that boy ain't busy. He just don't wanna. Ya been waitin' on him like rain in August. Now eat yer fries. | firm or bossy / confident and matter-of-fact |
| 3 | irritated at her bike, loud and comic, then sunny | flare | Oh, come onnn! Bad bike! You, sir, are very, very annoyin'! Third time this month! Welp. Least the gas station's got corndogs. | irritated or exasperated |
| 4 | delighted by gossip, laughing | bright | Ha! Ya did not! In front of his mama? Oh, that's the best thing I heard all week. Tell it again, slower. | delighted or laughing |
| 5 | lazy porch at dusk | sleepy | Welp. Sun's goin' down slow as molasses tonight. I ain't movin' 'til it's done. Hand me that sweet tea, hon. | lazy or drowsy |
| 6 | confident wrong explanation | sunny | My eyes? Been like this since I was a kid, sugar. Supposably it's the humidity, keeps 'em shiny. Ma's whole side had 'em. Ain't no mystery to it. | confident and matter-of-fact |
| 7 | **new:** funny story, laughing mid-line | bright | So he backs that trailer up in front of the whole church, and, ha! Ha-ha! Puts it square in the ditch! Took three tractors to drag it out. | delighted or laughing |
| 8 | **new:** annoyed at a customer's mistake | flare | Oh, you have got to be kidding me. Again? I told that man twice, side door, not the front! Now I gotta haul this box back up three flights. Unbelievable. | irritated or exasperated |
| 9 | **new:** soft, caring, calming a friend | soft | Hey. Hey, look at me. You did just fine, hon. Sit down, drink some water. I got the rest. You don't have to carry all of it by yourself. | soft and caring |

## 6. The rubric (`plan/tools/alive_judge.py`)

**Judges:** three Gemini audio models through Venice (gemini-3-5-flash, gemini-4-neon, gemini-3-1-pro-preview), at
temperature 0.3.

**What the judges hear:** the per-line wavs, mono 16 kHz, 0.8 s gaps, **one gain for the whole clip** (active speech
at −23 dBFS). The loud-versus-soft contrast between lines is part of what is judged.

**What the judges are told:** the character brief and the exact words. **Never** the intended moods, never the
engine.

### (a) Blind emotion recognition (call E)

- For each numbered line, the judge picks from 12 labels:
  - `heard` (the label that fits best);
  - a `second` label;
  - `strength` 1–5.
- The judge is told: if the words are emotional but the voice isn't, answer "neutral or flat reading". An evenly read
  line counts as flat.
- **The 12 labels:**
  - the 8 she should hit: warm and friendly; teasing or flirtatious; delighted or laughing; irritated or exasperated;
    firm or bossy; lazy or drowsy; confident and matter-of-fact; soft and caring;
  - 1 flat label: neutral or flat reading;
  - 3 off-character: sad or wistful; nervous or anxious; seductive or sultry.
- **Score per line:**

  | Judge's answer | Score |
  |---|---|
  | `heard` is an accepted label and strength ≥ 3 | 1 |
  | `heard` is accepted but strength ≤ 2, or only `second` is accepted | 0.5 |
  | Otherwise | 0 |

- **Emotion accuracy** = 10 × the mean over lines and judges. It reads as "lines recognised out of 10".
- **Also reported:**
  - the per-line accuracy;
  - the label each line was heard as;
  - the count of "flat" labels;
  - the count of off-character labels.

### (b)–(g) Quality (call Q)

- (b) **liveliness**, 1–10;
- (c) **real person talking, not reading**, 1–10;
- (d) **age fit** to 21, 1–10, plus an age estimate;
- (e) **personality fit**, 1–10;
- (f) **native rural East Texas accent**, 1–10 (lower weight);
- **consistency** (one speaker throughout), 1–10;
- (g) **famous person** ("does the voice sound like a specific famous person?");
- a list of flags (monotone, narrator, assistant voice, breathy/sultry, girlish, old, raspy, shrill, cartoon accent,
  artifacts, different speakers, sad/anxious);
- the worst problem and the best quality, one sentence each.

### Total score, pass bar and gates

**Ranking total:**

| Part | Weight |
|---|---|
| Emotion accuracy | 0.30 |
| Liveliness | 0.20 |
| Real person | 0.20 |
| Personality | 0.15 |
| Age fit | 0.05 |
| Accent | 0.10 |

**Pass bar** (task):

| Measure | Bar |
|---|---|
| Emotion accuracy | ≥ 5 / 10 lines |
| Liveliness | ≥ 7 |
| Real person | ≥ 7 |
| Age fit | ≥ 6 |

**Added gates:**

- **No famous person:** any single judge answer naming one drops the arm.
- **Consistency ≥ 6:** a teacher must stay one woman across moods.
- **Anchor margin:** at least 2 points above the best flat anchor on emotion, liveliness and real person.

**Anchors = calibration.**

- The user's two flat voices (Kokoro rwA, b22 H_l1; 7 lines each) are judged with the same prompts.
- If either **passes** the bar, the judges don't reproduce the user's ear. The tool then prints CALIBRATION FAILED and
  declares no pass.
- This is checked first (G0), **before any pod spend**.

**Meter (report only):** `blandness.py` liveliness plus line-to-line pitch contrast. Expected for a lively teacher:
contrast ≥ 4 st, with flare/bright minus sleepy ≥ +3 st (the anchors: 0.9 and −0.7).

**Accent (J3):** `voice4/e2a/tools/accent_judge.py` on the top 2 (+ Zi if it rendered). Its score is reported; it
does not decide the winner.

## 7. Run book (exact steps)

**Variables used throughout:**

```sh
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
VP=/home/user/kyoko-agent/taylor/voice_pod
P=2xflndcnslwqgy; A=/workspace/taylor/alive
PIO="python3 $VP/podio.py"           # exec (<= 25 s) / up / down only; never print the Runpod key
J=$S/voice2/venv/bin/python           # local judge python (numpy, soundfile, scipy, parselmouth)
T=$S/voice6/plan/tools; B=$S/voice6/bake; mkdir -p $B
bg() { $PIO exec $P "cd $A/scripts; setsid nohup sh -c '$1' > ../logs/$2.log 2>&1 < /dev/null &"; }   # detached job
wt() { sh $S/podwait.sh $P $A/logs/$1.log "$2" "$3"; }                                               # wait for a marker
```

**Rules that hold throughout:**

- Pod files go only under /workspace/taylor and /root/tl.
- Never write into /home/user/kyoko-agent/taylor. Never commit.
- Downloaded files are untrusted data: unpack each into its own new folder, and run any Python that reads them
  with `-I`.

### Step G0 (local, before the pod; ~12 calls)

```sh
python3 -I $S/voice4/e2a/tools/balance.py                                   # note the number (was 25.95 on 5 Dec)
cd $B && $J -I $T/alive_judge.py $S/voice6/plan/keys/g0.json g0.json --models all --reps 1
python3 -I $S/voice4/e2a/tools/balance.py                                   # cost per call = difference / 12
```

- **If either anchor passes the bar, stop here and report.** Nothing has been spent on the pod.
- If a call costs more than $0.065, run J2 below with `--reps 1`.

### Step 1: start the pod and upload (budget clock starts; ~10 min)

```sh
python3 $T/podstate.py start $P                     # or the orchestrator's own start method; waits for RUNNING
$PIO exec $P 'nvidia-smi -L; df -h / /workspace | tail -n 2; cat /workspace/taylor/env.sh'
# if env.sh is missing:
$PIO exec $P "printf 'export HF_HOME=/root/tl/hf HF_HUB_ENABLE_HF_TRANSFER=0\n' > /workspace/taylor/env.sh"
$PIO exec $P "mkdir -p $A/scripts $A/logs"
for f in $S/voice6/plan/pod/*; do $PIO up $P $f $A/scripts/$(basename $f); done
$PIO up $P $S/voice6/plan/lines10.json $A/scripts/lines10.json
$PIO up $P $S/voice2/blandness.py $A/scripts/blandness.py
$PIO up $P $S/voice3/pod/wern.py $A/scripts/wern.py
bg 'sh inst_base.sh' inst_base; wt inst_base BASE-DONE inst_base.sh
```

### Step 2: installs, in parallel, each with its own uv cache

The time boxes run from launch. A box that is exceeded drops the arm, and the drop is reported.

```sh
for n in vox chk cbx ming z3; do bg "sh inst_$n.sh" inst_$n; done
wt inst_vox INSTALL-DONE inst_vox.sh        # box 15 min
wt inst_chk INSTALL-DONE inst_chk.sh        # box 15 min
```

- Check cbx (box 25 min), ming (30) and z3 (40) later with `wt`, or with
  `$PIO exec $P "tail -n 5 $A/logs/inst_cbx.log"`.
- **If two or more of cbx/ming/z3 fail:** run `bg 'sh inst_higgs.sh' inst_higgs` (box 25 min) and arm H1.
- **Read in the logs:** the Chatterbox import-repair loop, the Ming preflight and `synthesize` signature, and the
  ZONOS3 torch arch list plus the `ControlSpan`/`speaker_mode` lines from its openapi file.

### Step 3: design her timbre (~15 min incl. J0)

```sh
bg 'sh run.sh vox design_vox.py design 8' design; wt design DESIGN-DONE design_vox.py
bg 'sh run.sh chk screen.py design' screen_design; wt screen_design DESIGN-SCREEN-DONE screen.py
$PIO exec $P "cd $A/design && tar cf top4.tar top4 screen.json meta.json && sha256sum top4.tar | cut -d' ' -f1 > top4.tar.sha256"
mkdir -p $B/j0 && $PIO down $P $A/design/top4.tar $B/j0/top4.tar
$J -I -c "import tarfile,sys; tarfile.open(sys.argv[1]).extractall(sys.argv[2], filter='data')" $B/j0/top4.tar $B/j0/x
$J -I $T/mkkey.py alive $B/j0/key.json $B/j0/x/top4
cd $B && $J -I $T/alive_judge.py j0/key.json j0.json --calls Q --models all --reps 1
```

- **Pick:** the highest `design ... ok=True` in the printout. Then:

  ```sh
  bg "sh run.sh chk screen.py pick <draw id>" pick; wt pick PICK-DONE screen.py
  ```

- **If no draw is ok:** `bg 'sh run.sh vox design_vox.py retry 8' design2`, then screen, download and J0 again (12
  more calls). If that also fails, pick the best design score and flag it.

### Step 4: mood references (~10 min)

```sh
bg 'sh run.sh vox refs_vox.py 4' refs; wt refs REFS-DONE refs_vox.py
bg 'sh run.sh chk screen.py refs' screen_refs; wt screen_refs REFS-SCREEN-DONE screen.py
```

Check that each drive's chosen offset is near its target, and that no drive fell back to the master. A fallback is
allowed but has to be reported.

### Step 5: render the arms (~25–40 min)

Run a smoke test first (line 0, one take). On a resume, its take counts as done.

```sh
bg 'LINES_ONLY=0 TAKES=1 sh run.sh cbx render_cbx.py C1,C2' smoke_cbx; wt smoke_cbx CBX-DONE render_cbx.py
bg 'LINES_ONLY=0 TAKES=1 sh run.sh ming render_ming.py M1' smoke_ming; wt smoke_ming MING-DONE render_ming.py
bg 'sh run.sh vox render_vox.py V1,V2' r_vox
bg 'sh run.sh cbx render_cbx.py C1,C1h,C2' r_cbx
bg 'sh run.sh ming render_ming.py M1,M2' r_ming
wt r_vox VOX-DONE render_vox.py; wt r_cbx CBX-DONE render_cbx.py; wt r_ming MING-DONE render_ming.py
```

**ZONOS3** runs after the others, because its server may reserve most of the GPU memory.

```sh
bg 'sh z3_serve.sh' z3_serve; wt z3_serve 'Z3-SERVER-' z3_serve.sh
bg 'sh run.sh chk render_z3.py Z1,Z2,Zi' r_z3; wt r_z3 Z3-DONE render_z3.py
```

- If the server fails (FlashAttention on Blackwell), retry once with `Z3_ATTN=fi`:

  ```sh
  bg 'Z3_ATTN=fi sh z3_serve.sh' z3_serve2
  ```

- If it fails again, use the reference fallback (no server; slower):

  ```sh
  bg 'Z3_MODE=ref sh run.sh chk render_z3.py Z1,Z2' r_z3
  ```

  Check first with `$PIO exec $P 'cd /root/tl/ZONOS3-Mini && .venv/bin/python -m zonos3.reference --help | head -30'`
  that it takes `--request`. If not, adapt `via_reference()` to the flags shown.
- **Total ZONOS3 box:** 40 min from its install finishing.
- **Reserve:**

  ```sh
  bg 'sh run.sh higgs render_higgs.py H1' r_higgs; wt r_higgs 'H1 ARM-DONE' render_higgs.py
  ```

### Step 6: pick takes, pack, download, stop (~20 min)

Screening of finished arms can start while ZONOS3 renders.

```sh
bg 'sh run.sh chk screen.py takes V1,V2,C1,C1h,C2,M1,M2' takes1; wt takes1 ALL-TAKES-DONE screen.py
bg 'sh run.sh chk screen.py takes Z1,Z2,Zi' takes2; wt takes2 ALL-TAKES-DONE screen.py     # arms that exist
bg 'sh run.sh chk screen.py pack V1,V2,C1,C1h,C2,M1,M2,Z1,Z2,Zi aud' pack; wt pack PACK-DONE screen.py
$PIO exec $P "cd $A && tar cf dl/meta.tar design/master.wav design/master.json design/screen.json design/meta.json refs takes/*/meta.json z3/*.json logs 2>/dev/null; sha256sum dl/meta.tar | cut -d' ' -f1 > dl/meta.tar.sha256"
$PIO down $P $A/dl/aud.tar $B/aud.tar && $PIO down $P $A/dl/meta.tar $B/meta.tar
$J -I -c "import tarfile,sys; tarfile.open(sys.argv[1]).extractall(sys.argv[2], filter='data')" $B/aud.tar $B/aud
$J -I -c "import tarfile,sys; tarfile.open(sys.argv[1]).extractall(sys.argv[2], filter='data')" $B/meta.tar $B/meta
python3 $T/podstate.py stop $P                     # confirm EXITED; note the elapsed time
```

Download sizes: about 4 MB per arm (24 kHz, 16-bit), so about 6 transfer calls per arm. `/workspace/taylor/alive`
stays on the volume for the dataset step.

### Step 7: judge (local; pod already stopped)

```sh
cd $B
$J -I $T/mkkey.py alive key_j1.json $B/aud                       # every arm that has a full audition
$J -I $T/alive_judge.py key_j1.json j1.json --models flash --reps 1        # J1 prescreen, ~2 calls per arm
```

- **Finalists:** the top 4 J1 totals, skipping any arm with a famous person named or consistency < 5.

```sh
cp g0.json j2.json                                                  # reuses the anchors' first answers
$J -I $T/mkkey.py alive key_j2.json $B/aud <arm1> <arm2> <arm3> <arm4> --anchors
$J -I $T/alive_judge.py key_j2.json j2.json --models all --reps 2           # J2 main: 3 judges x 2 reps
$J -I $T/mkkey.py accent key_j3.json $B/aud <top1> <top2> [Zi]
cd $B && REPS=1 $J -I $S/voice4/e2a/tools/accent_judge.py key_j3.json j3.json # J3 accent (report only)
python3 -I $S/voice4/e2a/tools/balance.py
```

- **Winner:** the highest J2 total among arms printed as PASS (the bar, no famous person, consistency, and the margin
  over the anchors).
- `alive_judge.py --report j2.json` re-prints without new calls.
- The user's ear is final. Send the top 2 auditions, whether they pass or not. The joined files are
  `$B/aud/joined/*.wav` (made by `mkkey.py accent`).

## 8. Time boxes and stop rules

| Item | Box |
|---|---|
| Pod boot + upload + base | 15 min |
| VoxCPM2 install | 15 min |
| Measuring env | 15 min |
| Chatterbox | 25 min |
| Ming | 30 min |
| ZONOS3 install + server + render | 40 min (then reference fallback within it) |
| Higgs (reserve only) | 25 min |
| Design + J0 | 20 min |
| Refs | 15 min |
| V/C/M renders | 40 min |
| Take screening + pack + download | 25 min |

- **Pod hard stop at 2 h 45 min elapsed.** At 2 h 30, stop launching anything new. Screen and pack what exists,
  download, stop the pod.
- Expected run: about 1 h 45 min.
- **HTTP 402 from Venice:** stop judging at once and report (the tools exit with code 2).
- **Judge spend:** stop at $7.50 spent in this round (balance difference from G0's first reading).
- **G0 calibration fails:** no pod spend; report.
- **Everything below the bar:** report "no pass" with the numbers. Still send the top 2 to the user. Do **not**
  start a second round without the user.

## 9. Budget

**Pod.** $2.69/h, so at most 3 h is about $8.

| Phase | Expected time |
|---|---|
| Boot, upload, installs | 0:00–0:25 |
| Design + J0 | 0:25–0:40 |
| Refs | 0:40–0:50 |
| V/C/M | 0:50–1:15 |
| ZONOS3 | 1:00–1:30 |
| Screening, download, stop | 1:30–1:50 |

That is about 1 h 50 min, or about $5. The hard stop at 2:45 caps it at about $7.40.

**Judges.** About $0.04–0.06 per call; measure it in G0.

| Round | Calls |
|---|---|
| G0 | 12 |
| J0 | 12 (+12 if retry) |
| J1 | ~22 |
| J2 | 4 finalists × 12 + 12 anchor reps = 60 |
| J3 | 9 |

That is about 115–127 calls, roughly $5–7. If G0 shows more than $0.065 per call, J2 runs with `--reps 1` (36 calls).
The cap is $8.

**Venice balance:** 25.95 (5 Dec, before this round).

## 10. Licences (all outputs must be usable to train her phone model)

| Component | Licence | Use here |
|---|---|---|
| VoxCPM2 | Apache-2.0 | Timbre design, references, arms V1/V2: outputs usable |
| Chatterbox 0.5B / Turbo | MIT | Arms C1/C1h/C2: outputs usable (Perth watermark kept) |
| Ming-3.0-tts-0.5b | MIT | Arms M1/M2: outputs usable |
| ZONOS3-Mini | Weights Apache-2.0, code MIT | Arms Z1/Z2/Zi: outputs usable. **Flag:** some steering sets were fitted on EARS / Expresso (CC BY-NC 4.0); `z3/z3_sets.json` records each used set's corpora. If a Z arm wins on NC-fitted sets, refit those directions on our own generated mood clips (a direction is a mean contrast of clips) or let the user decide. The GPL-3.0 espeak group is not installed |
| Higgs Audio v2 (reserve) | Boson Higgs Audio 2 Community Licence | Conditional: if a model trained on it is distributed, its name must start with "Higgs Audio 2" with attribution; outputs may not improve another LLM (the phone voice is not an LLM). Private use OK; not clean if shared |
| faster-whisper / Whisper large-v3 | MIT | Screening only, not in outputs |
| WavLM-base-plus-SV | Check its model card before shipping | Screening only, not in outputs |
| Praat (parselmouth) | GPL-3.0 | Measurement tool only |
| Gemini judges via Venice | Service terms | Scoring only, never in outputs |
| Lines and descriptions | Our own text | — |

## 11. Risks and what to do

| Risk | What to do |
|---|---|
| Blackwell kernels | Every env uses torch 2.8.0 cu128; ZONOS3 swaps its locked torch if it lacks sm_120 |
| uv lock timeouts (seen in E1) | Each install has its own cache (`/root/tl/uvc-*`), cleaned after install |
| Disk (`/` was 120 GB) | About 85 GB peak expected; installs print `df` |
| Chatterbox deps | The import-repair loop adds missing modules (bounded) |
| Turbo needs a token | It falls back to `from_local(snapshot)` |
| Ming API drift | The signature is printed at load. A `TypeError` on EMOTION retries with the README's exact fields. Identical takes (seed ignored) are warned |
| ZONOS3 server | Retry with the FlashInfer backend, then the reference generator. Unknown control names are dropped with a log line. Raw sets are dropped in reference mode |
| SGLang memory | ZONOS3 runs after the other renders |
| Emotion vs identity | Strong doses or exaggeration can change the speaker. The same-voice test, the consistency score and the per-line flags catch it |
| Judges flatter TTS | The anchor calibration and the margin rule guard against it; the user decides last |
| Mood references inherit VoxCPM2's own limits | V2/C/M/Z1 all use them; Z2 and V1 use the master only, as a check |
| Timbre drift across arms | Every arm starts from the one master |

## 12. Deliverables and follow-ups

**Report to the user** (plain words):

- which engine won and why;
- the per-arm table: emotion x/10, liveliness, real person, age, personality, accent, famous-person check;
- which lines were recognised blind;
- what failed to install or run;
- pod time and cost, judge cost, and the balance.

**Send:** the top 2 auditions as 10-line joined files. They are the user's to accept or reject.

**Hand-off to the dataset step:**

- the winning arm's exact settings;
- the master and mood references, kept on `/workspace/taylor/alive`;
- the drive table (§3).

Then voice_pod's `dataset.py` and `train.sh` use the winner instead of the Qwen clone. That needs a new render
script per engine; out of scope here.

**SHORTLIST update notes** (for whoever edits SHORTLIST/TEACHERS):

- add the measured install recipes;
- add each engine's blind emotion score;
- drop Qwen Base as renderer (confirmed);
- note any ZONOS3 provenance flags.

## 13. Files in this plan

**`voice6/plan/lines10.json`:** lines, judge texts, moods, drives, accept labels, engine variants (Turbo tags, Ming
tags, ZONOS3 IPA), design descriptions, reference texts, seeds. It is built by `plan/tools/build_lines.py`.

**`voice6/plan/tools/`** (local tools):

| File | Purpose | Tested? |
|---|---|---|
| `alive_judge.py` | The judge | Dry-run on the anchors and a simulated 10-line audition; scoring checked on synthetic answers |
| `mkkey.py` | Key files for the judges | Tested |
| `podstate.py` | Pod start/stop/status through podio's API call | Not run |

**`voice6/plan/pod/`** (pod side, drafts):

| File | Purpose |
|---|---|
| `run.sh` | Runs a script in its venv |
| `inst_base.sh`, `inst_chk.sh`, `inst_vox.sh`, `inst_cbx.sh`, `inst_ming.sh`, `inst_z3.sh`, `z3_serve.sh`, `inst_higgs.sh` | Installs and the ZONOS3 server start |
| `common_alive.py` | Shared paths, seeds and helpers |
| `design_vox.py` | Timbre design |
| `refs_vox.py` | Mood references |
| `render_vox.py`, `render_cbx.py`, `render_ming.py`, `render_z3.py`, `render_higgs.py` | One render script per engine |
| `screen.py` | Design, pick, refs, takes, pack |

`screen.py`'s take selection and packing were simulated locally, with stubbed ASR and voice check, on the anchor
files.

**`voice6/plan/keys/g0.json`:** the anchors-only key for G0.
