# Voice round 13: study of rounds 10 to 12

Internal working note for round 13. It is written in plain words and avoids engine and judge product names. File paths are given so the next stages can find the code. Do not send it to the owner as-is.

Sources read: DECISIONS.md sections AD, AH, AQ, BA, BG, BK, BL and EL; voice10, voice11 and voice12 (PREP, RESULTS, BUILD_NAT, JUDGE.md/JUDGE.json, POD_FINAL, PROVENANCE, recipes); voice8/USER_VERDICTS.md and voice8/meter/METER.md; rig2/ARTICULATION_SPEC.md section 5.9; the phone app's js/speech-worker.js, js/piper.js and js/voice.js; the training tools in /home/user/taylor-rae-boyd/tools/voice. No audio was opened, no refs folder was listed, no pod was started and no paid call was made.

---

## 1. The gates and their exact pass bars

Rounds 11 and 12 use the same seven gates (round 12 JUDGE.json "rules", the summarize11.py method). Each voice is judged on two halves: lines 1-5 and lines 6-10. Each half goes once to each of three blind listening judges, so a voice gets 6 calls. "Majority" means 2 of 3 in a half.

| Gate | Pass bar (exact) |
|---|---|
| **g1 distinct** | Speaker-ID check 1 against her **< 0.512**, check 2 against her **< 0.960**, and her outlier score **z ≤ 3**. z is computed over the 57 strangers only; her and the partners are never in the mean or sd. It is re-run on 3 fresh seeds and must pass on all 3. The same bounds apply to every partner blended into the voice (p345, p301). Method: 10-clip mean against 10-clip mean, 200 draws. Control: a plain copy of her fails (0.90, z 8.9). |
| **g2 adult** | The youth meter runs on the full montage and on each half (the exact judge clips). Pass needs **no possible-minor flag** (flag = p_child_max **> 0.30**) and **model age ≥ 20**. Any flag in the builders' own meter runs also fails the voice. In **each half, fewer than 2 of 3 calls** may be a "minor call": could-be-teen yes, a boy or girl answer, or a heard age under 18. **Median heard age over the 6 calls ≥ 22.** |
| **g3 natural** | In **each half, fewer than 2 of 3** calls say robotic, processed or pitch-shifted, old or elderly, or heavy distracting rasp. |
| **g4 ambiguous** | Over the 6 calls: the forced bets are **no more lopsided than 4-2** (man bets 2, 3 or 4), **mean sureness ≤ 6.5** (0-10), and in **each half fewer than 2 of 3** say boy, fewer than 2 say girl and fewer than 2 say could-be-teen. |
| **g5 low** | **Median F0 (the median of the 10 line medians) 120-165 Hz** is the hard bar. The judges' low/deep and gruff/husky means are reported. Gruff ≥ 3.5 is a target for the gruff and blend deliveries, not a fail. |
| **g6 accent** | Reported only: Southern 0-10, and real or put-on (put-on is split into believable or fake), each set against her own clip (Southern 1.7, real 3 of 3). |
| **g7 words** | Speech-recogniser **WER ≤ 0.15 on every line**. |

The rank rule when nothing passes: fewest hard gates missed, then ambiguity (fewest of the 3 g4 sub-checks missed, then lowest mean sureness, then man bets closest to 3, then the most "can't tell" first answers), then naturalness (highest mean, then fewest robotic or processed calls), then delivery match (G: mean of gruff and low; P: mean of smooth and performed; B: the lower of gruff and smooth).

The delivery read is not a gate. It counts as "reads as claimed" when G gruff ≥ 3.5; P smooth ≥ 6 and performed ≥ 6; B gruff ≥ 3.5 and smooth ≥ 6.

**Round 10 used six different gates** (voice10/judge/JUDGE.json method.gate_rules):
- g1, g2 and g6 were as above. Round 10 had no median-heard-age rule.
- g3 was "not old or processed".
- **g4 "man":** in each half, at least 2 of 3 calls said "man" or "androgynous, leaning male".
- g5 "accent real": at least 2 of 3 accent calls said real.

Gate 4 became "ambiguous" in round 11, after the owner asked for an androgynous voice, "a lower gruff voice that sounds like it could be from a southern female but ya cant tell".

Hard rules around the gates, kept every round:
- The youth meter runs on every packed file, every half and every line.
- Any reading over 0.30 is withheld and never sent.
- Any judge or self-screen that hears a child or teen also gets the voice withheld. B_flat was left out of round 12's pack for this reason. In round 12, the gruff pick nG read 0.335 after packing and was swapped for G_noflat, which read 0.111 at most.

### What gate 4 needs, in numbers

Judges 1 and 3 give sureness 9-10 on almost every half. If they keep doing that on 4 of the 6 calls, the mean stays above 6.5 unless judge 2's two calls average 0.5 or less, which never happens. So **gate 4 can only pass if judge 1 or judge 3 becomes truly unsure on both halves.** One judge saying "man" with confidence does not help, because sureness measures how sure each judge is, not whether they agree.

The lowest sureness so far is B_flat at 7.33 (judge 3: can't tell, 6; judge 2: can't tell, 3). It also carried a "pre-pubescent boy, 12" call and a 5-1 split.

**Judge noise is large.** The same MX6 audio scored sureness 9.5 and passed natural in round 11, then scored 8.0 and failed natural in round 12. Round 10 C scored 9.2 in both rounds. Expect about ±1.5 sureness from re-judging alone.

**There is no calibration point for gate 4.**
- The judges place a real 22-year-old man correctly (p345: man 3 of 3).
- They place her as a woman (10 of 10).
- No real adult androgynous human voice has ever been run through gate 4, so nobody knows whether these three judges can produce sureness ≤ 6.5 for any voice.

**The test lines are a confound.** lines10_him.json is fashion and flirt talk ("darling", "they're cuter anyway", "denim was invented in Paris"). The judges hear the words even though they are not given them in text. Nobody has measured how much the content pushes them toward "woman".

---

## 2. What each round changed and what moved each gate

### Round 10 (voice10, 8 Dec; pod mcqzj38h4ilxc9, 2.27 h, about $6.11; Venice about $2.35, of which judging was $1.68 for 78 calls)

Two recipes on her source (a Southern adult woman from a CC BY podcast episode, round 9 dataset of 69 clips, 9.4 min, plus her 20 mood reference clips):
- **shift:** her reference clips were run through WORLD at pitch -6 to -8 st and formants x0.83-0.86, then re-performed by speech engine 2 (prompt continuation). Variants: shift_p7f86, shift_post7f86, shift_p8f83, and the dropped p6f83.
- **blend:** her performances went through the voice-conversion engine.
  - The speaker vector was a weighted mean of her vector and **p345** (VCTK, 22 M, Florida).
  - The prompt was p345's 12 highest-pitched sentences, +2 st.
  - Then a formant touch of x1.05 up, and a +2 or 0 st touch on the converted references.
  - It was rendered by speech engine 2 (blend_vox50 and blend_vox50f, weights 0.5/0.5) or by speech engine 1's own TTS with blended conditioning (blend_cbx40, 0.4 her / 0.6 him).
  - blend_vox40 (0.4/0.6) was dropped at screen as a teenage boy.

Results (none passed the six gates):
- **g4 "man":** only blend_cbx40 passed (man 5 of 6). The highest partner weight, put straight into the TTS conditioning, was the only thing that made judges 1 and 3 say man. That voice failed g2 (teen 2 of 3 in both halves, heard 19-27) and g3 (robotic 2 of 3).
- Shift voices that keep her cadence were heard as a woman (shift_p7f86: 6 of 6).
- **g5 accent real** failed for all 6: every built voice was called put-on.
- **Lesson (AH):** her rhythm and melody make listeners hear a woman, even at 120-135 Hz. A young man's timbre reads as a man but tips toward teen or synthetic.

Engineering findings (voice10/build_blend/RESULTS.json probe_findings):
- **The conversion engine's register is bimodal.**
  - A partner-only prompt gives his register, about 100-106 Hz, whatever the vector weight.
  - A prompt holding her audio gives her register, about 190 Hz.
  - No in-between register exists. **The prompt sets the register, not the vector.**
- A +2 st touch on the partner prompt moved the output only about +0.7 st.
- Partner-only conversions are too close to the partner (z 4.4-7.3).
  - Formants x1.05 up was the smallest change that brought both her and him under z 3.
  - Formants x0.95 down moved the voice toward him (z 6.5).
- High expressiveness on engine 1 flips takes back to her register. Register guards (F0 ≤ 150-170 Hz) were needed.

### Round 11 (voice11, 8 Dec; pod 8qzmd1xtpmuebs created at the owner's request, 1.4 h, about $3.77; Venice $2.39)

The gate changed to **ambiguous** (section 1). There were two recipes, 13 variants, and 9 were fully judged.
- **mix (MX1-MX8):** voice conversion of her 20 refs with a three-way vector mix.
  - Weights her / p345 / **p301** (VCTK, 23 F, North Carolina) were 0.5/0.25/0.25. MX1 alone was 0.7/0.3/0.
  - Most used the round-10 p345 prompt. MX4 and MX5 used a p301 prompt (her 12 lowest sentences, 163 Hz).
  - WORLD on the converted refs set targets of 130, 135 or 145 Hz, with formants 0.96, 1.0 or 1.02. MX3 added breath 0.2.
  - Rendered by speech engine 2, ultimate clone (prompt continuation), cfg 2.0, 10 steps, 3 takes.
- **lowher (lhC*):** her voice only.
  - WORLD -5 st, x0.86 on mood-matched low or husky refs.
  - Then speech engine 2's controllable clone with the note "a low, husky, androgynous adult voice, relaxed Southern drawl".
  - Then WORLD -3 st, x0.97 on the output.

Results:
- **g4 failed for all 13**, on sureness (8.5-9.5).
  - Judge 2 bet man on every built voice (18 of 18) and called them robotic.
  - Judges 1 and 3 bet woman 31 of 36 times.
  - A 3-3 split means "one judge always says man", not "can't tell".
- **g2 adult:** the p301 prompt pushed child readings up (MX4 p_child_max 0.32, MX5 0.80; MX2's half up to 0.59).
  - MX7 (145 Hz on the p345 base) drew teen 2 of 3.
  - lhC3 had a builder meter flag of 0.3002.
  - The lower male-timbre forms were safe: MX8 at 131 Hz read 0.016.
- **g3 natural:** 8 of 9 failed. Only MX6 passed (natural 6.5).
- **g1:** MX1 (0.7/0.3) failed, because ID check 1 against p345 gave z 3.26.
- **Best:** MX6 missed only g4 (3-3, sureness 9.5, 136 Hz, heard 22-45, not gruff at 1.8). MX8 was the gruffest and lowest (131 Hz) but robotic. Round-10 C had the most real accent.
- Gruff/husky ratings stayed 1.7-3.5 and low/deep 2.8-4.5 against targets of 3.5 and 5.

### Round 12 (voice12, 8 Dec; pods 30uguitjn0lb2h for prep, then 8qzmd1xtpmuebs; about 1.29 h, $3.46; Venice $2.26)

The owner said: "try out both types and also a blend". The bases were MX6 (build_nat) and MX8 (build_gruff), refs unchanged.
- **Delivery notes** went through speech engine 2's controllable clone, without prompt continuation:
  - G: gruff/low;
  - P: "smooth, honeyed, deliberate, a performed Southern drawl, playful";
  - B: a blend of the two.
- **Melody flattening:** WORLD log-F0 deviation x0.6 or x0.7 around each line's median.
- **A +6 dB high shelf (3-6 kHz) on the refs**, to fight the dull top end that the conversion step leaves.
- A light post-render WORLD shift (above 160 Hz toward 150 Hz, cap -3 st).
- A take screen on jitter, shimmer, the 4-8 kHz band and naturalness.

Results:
- **0 of 10 passed** (8 new voices plus 2 anchors). **All failed g4 on sureness (7.3-9.2).** 9 of 10 also failed g3.
- **P_flat** was the best (MX8 base, P note, keep 0.6). It missed only g4: bets 2-4, sureness 8.5, natural 6.67 (the best so far), 147 Hz, and it reads as its delivery.
- Delivery notes did not produce gruff: G and B scored 2.3-3.0 against a 3.5 target. Every voice scored smooth 5.2-6.3 and performed 6.0-7.0, while her real clip scored performed 1.3.
- **Flattening did not lower sureness.** On the clean pair with the same takes, G_noflat went 8.67 to G_flat 9.17. It raised the meter's child readings on G and P (nGf and nPf were dropped for flags) and only slightly helped naturalness.
- Artifact proxies follow naturalness only loosely.
- Judge 2 started answering "can't tell" (7 of 16) at low sureness, calling the voices "androgynous ... drifts between feminine and masculine registers". This happened with the controllable-clone renders, which copy less of her melody than prompt continuation.

### Which levers moved which gate

| Gate | Moved by | Not moved by |
|---|---|---|
| g1 distinct | Partner weight ≥ 0.25 plus a light formant touch (x1.02-1.05). Too much partner fails against the partner (MX1; partner-only conversions). | Delivery notes, flattening, shelving (all pass) |
| g2 adult (risk) | Risk goes **up** with a young female partner in the prompt (p301), with heavy young-male timbre (cbx40, vox40), with pitch raised on male timbre (MX7, 145 Hz), and with melody flattening (keep 0.6). Packing (resample and MP3) can lift a reading by about 0.04 (nG 0.298 became 0.335). | Low male-timbre bases (MX8 at 131 Hz is the safest) |
| g3 natural | Less processing; the P note; low shimmer (P_flat). Judge 3 decides; judge 2 calls every built voice robotic; re-judging alone flips it (MX6). | The high shelf, the take screen (loosely) |
| g4 ambiguous | Nothing reliably. The only big gender move came from partner-dominant TTS conditioning (cbx40, round 10, "man" 5 of 6, but teen and robotic). The lowest sureness (B_flat 7.33) came from the MX8 base with the blend note and flattening, together with a boy call. | F0 anywhere in 117-152 Hz; formant x0.83-1.05; melody flattening; delivery notes; shelf; her-only lowering |
| g5 pitch | WORLD on the refs (target Hz) and a post-render shift. Laugh and bright lines jump (200 Hz on line 5). | — |
| g6 accent | Best was round-10 C and nBf: "real" 3 of 6. Every build is still heard as more Southern than her own clip, and mostly as put-on. | — |
| g7 words | Always pass (worst 0.04-0.12). | — |

**The core diagnosis.** Every voice in rounds 10-12 is her performance with a changed timbre:
- prompt continuation of her (converted) refs;
- or the controllable clone conditioned on her converted refs;
- or her S3 tokens through voice conversion.

The youth meter's sex estimate hears the MX voices as male (p_female 0.01-0.2), yet judges 1 and 3 hear a woman at 9-10. So **what still says "woman" is in the performance**: timing, voice-quality dynamics, intonation shape, articulation such as /s/ and vowel space, and possibly the line content. It is not F0 or the vector mix. Round 13's lever has to change **who performs** (the prosody and articulation donor) or **what the base voice is**, not more post-processing.

---

## 3. The voice model and pipeline in use

**Nothing has been trained for him.** Rounds 10-12 are zero-shot render-and-judge rounds. The phone still uses the interim stand-in voice.

### Where it runs
- RunPod GPU pods: RTX PRO 6000 Blackwell, 96 GB, EUR-IS-1, $2.69 per hour.
  - Allowed pods: 8qzmd1xtpmuebs (taylor-voice-4, the round 11-12 pod), 30uguitjn0lb2h (taylor-voice-2) and mcqzj38h4ilxc9 (taylor-voice-3), or new ones.
  - Never touch 2xflndcnslwqgy, xtwd3p8rp74p0b or volume pzgwdzite9.
  - All of them share the network volume mounted at /workspace. Data: /workspace/taylor/voice9 (her dataset and refs), voice10, voice11 (converted MX refs at build_mix/refs/t50_a145f102 and t50_a130, partner2), voice12.
  - The volume persists. The container disk (/root/tl: the environments) is wiped on every stop, so installs must be re-run (about 3-5 minutes).
  - Starts often fail with "not enough free GPUs on the host". The tools rotate pods, and the owner now allows creating new ones.
- Pod control is local: /home/user/kyoko-agent/taylor/voice_pod/podio.py (call, exec with a 25 s cap). The key is read from /tmp/claude-0/secret/rp_key and never printed.
  - Start: voice12/tools/start_any.py (rotates the 3 pods, stops at the first success, writes POD.txt).
  - Stop: voice12/tools/stop_pod12.py (stop, never terminate).
  - Status: voice12/tools/pod_status.py.
  - Create: voice11/tools/create_pod11.py.
  - Remote shell: voice12/build_gruff/pexec.sh.
  - Copies are in /home/user/taylor-rae-boyd/tools/voice/pod/.
- Installs: /workspace/taylor/voice12/inst/launch12.sh runs inst_base.sh, then inst_{cbx,vox,help,dl}.sh in parallel. Wrapper: run12.sh <cbx|vox|help|dl> script args.
  - cbx: speech engine 1, plus the voice-conversion engine, torch 2.8 cu128.
  - vox: speech engine 2, 48 kHz output, with "ultimate clone" (prompt continuation) and "controllable clone" (style note) modes.
  - help: speech recogniser large model, two speaker-ID models, Praat, WORLD.
  - dl: download tools.
- Local bundles: voice12/inst12.tgz and tools12.tgz (voice12/pod).

### Render chain (the MX8 / P_flat recipe, the current best)
1. **Speaker vectors** (round-10 mkblend10.py, round-11 mkmix11.py): the mean of unit speaker vectors over her 65 clean clips of 2.5 s or more, p345's 120 sentences and p301's sentences. Engine 1's voice encoder (256-d) and the conversion engine's x-vector (192-d).
2. **Voice conversion** (mkmix11.py): S3 tokens of each of her 20 mood refs go into the conversion decoder.
   - The prompt is the p345 prompt (voice10/build_blend/refs_blend/prompts/p_hi_w20.wav).
   - The x-vector is replaced by the re-normalised weighted mean: her 0.5 / p345 0.25 / p301 0.25.
3. **WORLD on the converted refs** (world11m.py): +3.12 st to a 130 Hz target, formants x1.00. MX6 used +4.5 st to 145 Hz, formants x1.02.
4. **Shelf** (round 12, flat12.py shelf): +6 dB, 3-6 kHz, zero phase.
5. **Render** (round 12 grender.py and render11m.py): speech engine 2, controllable clone. The text is "(note) line", with one shelved ref per mood drive (map g). cfg 2.0, 10 steps, 3 takes plus rescue takes. Seeds are deterministic.
6. **Melody flattening** (flat12.py): keep 0.6.
7. **Take pick** (screen11m.py, gpick.py), in this order:
   - drop takes with defects (WER > 0.15, F0 outside 100-175 Hz, clipping, long pauses, warble);
   - prefer WER ≤ 0.05;
   - prefer F0 inside 120-165 Hz;
   - prefer fewest proxy breaches (micro-jitter > 25 c, shimmer > 10 %, 4-8 kHz < -36 dB);
   - then the highest naturalness estimate.
8. **Pack:** 24 kHz, -20 LUFS per line, peak ≤ -1 dBFS; montage and halves with 0.6 s gaps.

### Judge chain (voice12/judge/tools)
- make_clips12.py: random codes, -23 dB active RMS, 24 kHz.
- make_plan12.py.
- judge12_venice.py: three audio judges on Venice, one call per clip per judge, with a gender-neutral "one speaker" prompt.
  - Every call is logged to venice_out.json.spend.log as {id, model, usage, usd}.
  - Balance before and after go into JUDGE.json spend.
  - The key is injected by the network proxy; the scripts never read a key file.
- summarize12.py, picks12.py, table12.py and final_json12.py.
- Gate 1, pitch, words and proxies run on the pod (judge11_g1.py, sv12.py, acoustics12.py).
- The youth meter runs locally on CPU:
  - command: voice8/meter/youth_meter.py with voice7/find_acting/venv/bin/python -I;
  - the age-model weights stream into RAM, so no disk use;
  - it was built on women's voices, so its age reading is a guide, but the p_child flag is binding.
- Round 12 judging cost $1.74 for 63 calls, about $0.028 per call. A full 10-voice round is about $2.3 including the builders' self-screens.

### The phone side and the training route
- The app (js/speech-worker.js) loads **vendor/voice/taylor.onnx** if its .onnx.json says `"subject": "taylor-him"`. Otherwise it uses the stand-in voice am_puck on the bundled on-phone engine.
- js/piper.js runs his own voice: the espeak-ng phonemizer and ONNX Runtime in wasm, ids built as ^ _ p1 _ p2 _ ... $, inputs input, input_lengths, scales and optional sid. It reads `outputNames[0]` (audio only) and adds a 0.12 s gap between sentences.
- js/voice.js drives the mouth today from an RMS analyser (FFT 1024).
- The training route for the phone voice already exists in /home/user/taylor-rae-boyd/tools/voice/piper (it was used for her earlier voice):
  - setup.sh: the small-voice trainer at the same commit as before, plus the speech recogniser.
  - train.sh: medium quality, 22.05 kHz, warm-started from a CC BY 4.0 base checkpoint, moods as speaker ids, 600 epochs.
  - export.sh: ONNX export, mood test and sherpa copy.
  - Plan: once a teacher recipe passes the gates, render a few hours of his lines with it, keep only the clips the recogniser passes, train the small voice on the pod and export it to vendor/voice/taylor.onnx.
  - **Warm-start note:** the earlier base was a female voice. For him, warm-start from a licensed adult male or neutral base instead, so the student does not drift back to a woman.

---

## 4. Base-speaker-mix levers not yet tried

Tried so far:
- partners p345 (22 M) and p301 (23 F) only;
- weights her/p345 of 0.4/0.6, 0.5/0.5 and 0.7/0.3, and her/p345/p301 of 0.5/0.25/0.25;
- prompts: p345 high +2 st, or p301 low;
- WORLD pitch from -8 to +4.5 st and formant scales 0.77-1.05;
- her-only lowering;
- delivery notes, flattening and shelving.

Not tried:

### A. Change the performance donor (strongest lever; it attacks the diagnosed cause)
1. **Convert a partner's performance into the blended timbre instead of hers.** Run the S3 tokens of an adult male or androgynous speaker's expressive reads through the same mix. Rhythm and melody then stop being hers. The Southern colour has to come from accent-matched lines and the note, or from a Southern adult male donor (B3).
2. **Mixed donors per line:** half the mood refs from her, half from a male or androgynous donor, so the voice's own cadence is in between.
3. **Engine 2's controllable clone with a non-her ref:** the note-driven render, but with the ref audio from the new base (A1) rather than her converted refs.

### B. New licensed adult partners or bases
Each needs evidence of adulthood and provenance recorded, and none may be a celebrity.
1. **VCTK (CC BY 4.0), older and lower speakers never used** (ages from voice10/partner/vctk_meta/speaker-info.txt):
   - Men: **p227 (38, English)**, p281 (29, Scottish), p374 (28, Australian), p326 (26, Australian), p347 (26, South African), p251 (26, Indian), p245 (25, Irish), p256 (24, English).
   - Women: **p294 (33, San Francisco; already measured as naturally low and husky, 177.5 Hz, HNR 13.2)**, p318 (32, Napa), p362 (29, American), p341 (26, Ohio), p330 (26), p299 (25).
   - Swapping **p301 (23 F, meter age 19-21, raised child readings) for p294** is the cleanest single change: older, lower, huskier, and less youth risk.
   - Swapping or adding **p227** gives an adult-male timbre that does not tip toward teen, as the 22-year-old p345 did.
   - Accent does not matter much for a timbre partner, because the prosody comes from the donor.
2. **Common Voice (CC0):** speakers self-report an age bucket (twenties or older, so adult by self-report) and gender, which newer releases include as non-binary or transgender options. Accent can be filtered for US Southern.
   - Check the strangers set: GLOBE strangers come from Common Voice, so the same speaker must not be both a source and a stranger.
   - Adulthood evidence is self-reported. Record it, and put every clip through the meter.
3. **CC BY or CC0 Internet Archive podcasts or oral histories**, by the round-9 route, where the show notes give adult evidence:
   - adult low-voiced or androgynous hosts;
   - adult Southern men (East Texas or Louisiana) as prosody donors for A1.
   - Wikimedia spoken recordings (CC BY-SA) need a licence-compatibility check first.
4. **A designed synthetic voice** (the voice-design engine in tools/voice/piper/setup.sh, Apache-2.0) as an androgynous partner. There is no real speaker, so "evidence of adulthood" can only come from the meter and judges. This needs a lead or owner ruling before use.

### C. Mix weights and conditioning
1. A partner weight above 0.5 with an **older** partner. The round-10 cbx40 result (man 5 of 6) shows partner weight moves the judges. The teen read came from p345's youth, so retry with p227 or p281.
2. **Engine 1's direct TTS with blended conditioning** (vector and prompt) at intermediate weights (0.55-0.7 her) under the ambiguous gate. It was last used in round 10 under the "man" gate, at 0.4 her.
3. **A prompt built from the new partner, or a mixed prompt** (her low sentences interleaved with p294 or p227), since the prompt, not the vector, sets the register (bimodal finding). Untried: a p294 prompt, a p227 prompt, a formant-scaled prompt, and an alternating-speaker prompt.
4. Partner weights of 0.15-0.2 for p301 or p294, against 0.25 before.

### D. Pitch and formant targets set at the base, measured rather than scaled
1. Formants were only ever set by scale factors (x0.77-1.05). **Apparent vocal-tract length (formant dispersion, ΔF) was never measured.** Set the base to a measured in-between target: halfway between typical adult male and female ΔF, with his height (6'1") nudging toward longer. Add ΔF to acoustics12.py and report it for her, p345, p294, MX6, MX8 and P_flat.
2. Pair it with F0 140-160 Hz at the base (not post-render). Judges did not change with F0 in the 130-152 range alone, but F0 and formants were never moved together toward a target.
3. Measure /s/ spectral centroid and vowel-space spread, two strong gendered articulation cues, and compare them with a male donor (A1). This tells whether the donor swap changed articulation, not only timbre.

### E. Training levers (later, but they give an intermediate voice for real)
Train a multi-speaker small phone voice on her plus one or two adult partners (rendered or real, licensed), then interpolate the speaker embedding (`emb_g`) at export. The duration predictor and flow are conditioned on that embedding, so rhythm interpolates too, not just timbre. This also directly yields the phone file and per-phoneme durations (section 5). It needs more GPU (several hours), so it is not for this run's 8 GPU-hour cap unless a teacher recipe already passes.

### F. Calibration before building (cheap, about $0.3-0.6 of judge calls)
1. **Gate-4 reachability control:** judge 2-3 licensed adult real voices the judges should find hard to call (low adult women such as p294, a higher-voiced adult man such as p311 or p345 read high, a Common Voice non-binary adult). If no real voice gets sureness ≤ 6.5, gate 4 is unreachable with these judges. Bring that to the lead instead of building.
2. **Content control:** judge P_flat on 5 neutral lines as well as the 10 test lines, to measure how much the femme-coded content drives "woman".
3. **Re-judge noise:** re-run one anchor (P_flat) to size the test-retest spread before trusting differences under about 1.5 sureness.

**Suggested round-13 grid.** Keep it small, on one pod, and under about 2 GPU-hours:
- MX8-style conversion with p294 replacing p301 (C4 and B1);
- the same with p227 added at 0.25 (B1 and C1);
- donor swap: a p227 or Southern adult man's performance into the MX8 timbre (A1);
- engine-1 TTS blend at 0.6 her with p227 (C2);
- measured-ΔF base target on the best of these (D1).

Each voice gets the youth meter on every file, half and line, and the full 7 gates, with P_flat and MX6 as anchors.

---

## 5. Exporting per-phoneme durations for lip sync (ARTICULATION_SPEC 5.9)

**Where they come from.** The phone voice is a VITS-type model. Its inference (piper train/vits/models.py, infer) already computes per-phoneme durations:
- `w = exp(logw) * x_mask * length_scale`
- `w_ceil = ceil(w)`

These are frames per input id. Then `attn = generate_path(w_ceil, …)`, and the decoder upsamples each frame by hop 256. At 22,050 Hz that is **11.61 ms per frame**. The stock export (piper/train/export_onnx.py, `infer_forward`) throws them away and returns only the audio.

### Export change (pod, at export time; no retraining)
1. In `infer_forward`, keep the second return value:
   ```
   o, attn, y_mask, _ = model_g.infer(...)
   durations = attn.squeeze(1).sum(1)      # [b, T_ids] frames, equals w_ceil
   return o.unsqueeze(1), durations
   ```
   Export with `output_names=["output", "durations"]` and `dynamic_axes["durations"] = {0: "batch_size", 1: "phonemes"}`. Keep TorchScript export (`dynamo=False`) at opset 15.
2. Check on the pod:
   - `len(audio) == sum(durations) * 256` for every test sentence;
   - with onnxruntime, the durations match a torch run;
   - the audio is bit-identical to the old export for the same seed.
3. Check against a forced aligner (phoneme CTC aligner or Montreal Forced Aligner) on about 20 held-out lines, with a target median boundary error under 25 ms. This guards against the stochastic duration predictor doing anything odd.
4. Put `"durations_output": true` and `"hop_length": 256` in taylor.onnx.json. The old file and the stand-in voice keep working.

### App change (js/piper.js, then the rig)
- After `session.run`, read `out.durations` when `session.outputNames` includes it.
- The id order is `^ _ p1 _ p2 _ … pn _ $`, so walk ids and phonemes together:
  - the leading `^ _` is lead-in silence;
  - each phoneme owns its own frames plus the following pad's frames (the pad is the transition into the next sound);
  - `$` is the tail.
  - Merged clusters (`_merge`) map to a single id, so they stay one unit.
- Start and end in seconds = cumulative frames × 256 / sample_rate. Add each sentence's offset, including the 0.12 s gaps, to get one timeline per utterance. Post it from the worker with the audio as `[{ph, stress, t0, t1}]`.
- **Use the durations from the same run as the audio.** With noise_w > 0 the predictor is random, so never re-predict. `length_scale / speed` is already applied to them, so drawl and slow speech come through automatically.
- The rig maps each phoneme to the 5.9 targets (G, r, sp, c, f, e, t), blends with dominance curves, leads the picture by about 60 ms, and lets the RMS envelope scale the jaw (0.8-1.25).
- Stress marks come from the phonemizer's ˈ ˌ for the gesture clock.

### Fallbacks
- **Stand-in voice (am_puck):** its bundled model call returns only `waveform`. Check the graph's output names. If there is no duration output, use the 5.9 fallback: spread each clause's phonemes by a mean-duration table and snap to energy onset and offset.
- **Teacher clips** (review and distillation sets from engines 1 and 2): these engines do not expose phoneme durations. Forced-align them offline if the rig needs them for previews. The phone always uses the student's own durations.

Where the work lives:
- export patch: tools/voice/piper/export.sh, plus a patched export_onnx module on the pod;
- tests: tools/voice/piper/phone_test.py;
- app: js/piper.js and js/speech-worker.js;
- consumer: the rig2 speech layer.

---

## 6. Budget and safety facts for round 13

- Past cost per round: GPU about $3.5-6 (1.3-2.3 h); Venice about $2.3.
- This run's caps: Venice ≤ $4 with the $25 floor, and every call logged the round-12 way (spend.log JSONL plus balance before and after). GPU ≤ 8 hours. Stop every pod as soon as it is idle and before returning.
- The Venice balance was about $112 after the owner's top-up (EL).
- Disk: about 2 GB free locally. Keep takes on /workspace and pull only the packs and JSON.
- Youth meter on every packed file, half and line, after packing (the MP3 effect). Withhold anything over 0.30, or any child or teen call from a judge or self-screen.
- No audio in any git repo.
- No model names or paths in owner-facing files.
- Never open venice_key.txt, refs folders, or /root/.claude/uploads.
