# Round 8 lineup: licence, adult-age and provenance check

Checked 2026-12-08. This is an independent re-check of the 10 voices in `voice8/lineup/` (Voice_01 to Voice_10) against the brief's hard rules. I opened the licence and age sources myself wherever this session's network allowed it, and re-hashed the files. I changed nothing in `lineup/`, `screen/`, `voice7/` or `voice3/`.

## Verdict

**9 voices pass and 1 fails.** Voice 08 fails on the age-evidence bar.

| Voice | Source, speaker | Licence | Adult-age evidence | Hashes | Verdict |
|---|---|---|---|---|---|
| 01 | AMI, FEE060 | PASS: CC BY 4.0 | PASS: official label, age 21 | PASS | **PASS** |
| 02 | Internet Archive podcast, guest "Ashley" | PASS: CC BY (3.0 on the item, 4.0 in the show notes) | PASS: no number, but strong context (mother of three, business and non-profit founder) | PASS | **PASS**, with a consent flag |
| 03 | AMI, FEE036 | PASS: CC BY 4.0 | PASS: official label, age 23 | PASS | **PASS** |
| 04 | VCTK, p329 | PASS: CC BY 4.0 | PASS: official label, age 23 | PASS | **PASS** |
| 05 | VCTK, p341 | PASS: CC BY 4.0 | PASS: official label, age 26 | PASS | **PASS** |
| 06 | LibriVox, Arielle Lipshaw (reader 3536) | PASS: public domain | PASS: indirect, but strong | PASS (local) | **PASS**, with a consent flag |
| 07 | VCTK, p339 | PASS: CC BY 4.0 | PASS: official label, age 21 | PASS | **PASS** |
| 08 | LibriVox, Anusha Iyer (reader 9063) | PASS: public domain | **FAIL: indirect only, and too weak for this brief** | PASS (local) | **FAIL** |
| 09 | VCTK, p299 | PASS: CC BY 4.0 | PASS: official label, age 25 | PASS | **PASS** |
| 10 | GLOBE_V2 / Common Voice, S_009193 | PASS: CC0 1.0 | PASS: self-reported "twenties" on every clip | PASS | **PASS** |

No licence is NC, no-derivatives, ShareAlike, research-only or unknown.

**Action for the orchestrator:** take Voice 08 out of the pack, or hold it, until there is a stated age. `LINEUP.md` currently says all ten have adult age evidence, which is not true for 08 under this brief. I did not edit any files.

## Hashes and provenance

- `lineup/SHA256SUMS.txt`: all 14 files OK (10 MP3s, the combined MP3, the timestamps, `LINEUP.md` and `LINEUP_PROVENANCE.json`).
- `screen/lineup/SHA256SUMS.txt`: all 10 WAVs OK.
- `LINEUP_PROVENANCE.json` file chains: all 40 local entries re-hashed and OK. For each voice these are the finder sample, the screen file, the pre-encode WAV and the MP3. The combined MP3 and its pre-encode WAV are OK. The `screen.json` input hash (95750e5a...) is OK.
- **Upstream spot checks.** I re-read the stored source bytes by HTTP range reads and hashed them:
  - **AMI FEE060:** 6 of 6 segments match their recorded sha256. Every row's speaker_id is FEE060 (HF `edinburghcstr/ami`, `ihm/train-00017-of-00042.parquet`, row groups 1, 5, 15, 16, 21).
  - **VCTK p339:** 8 of 8 sample utterances match. Every row's speaker_id is p339.
  - **GLOBE S_009193:** 7 of 7 sample clips match. Every row is speaker S_009193, labelled twenties, female, US English, and every transcript matches.
  - **Ashley source MP3** (read-only round-7 copy): sha256 52bda2e4...944c matches the provenance. Its sha1 1f7b0a61...9281 matches archive.org's own record for `Ashley Fontenot.mp3`, so the local copy is the archive's original file.
  - **LibriVox source MP3s (06, 08):** I could not re-hash these, because archive.org's download host is blocked in this session. The archive.org metadata API is reachable and confirms each file's name, publish date, size, sha1 and md5 as the provenance records them.
- **Provenance completeness.** Every voice has a source URL, dataset, speaker id, licence and URL, licence quote, retrieval date and a sha256 chain. Voice 02 records both the finder sample (0d70a702...) and the screen's guest-only re-cut (ee43412f...), with the cut times.

## Per voice

### Voice 01: AMI FEE060. PASS

- **Licence:** CC BY 4.0.
  - The official AMI annotation package (`ami_public_manual_1.6.2.zip`, taken from the HF mirror `FluidInference/ami-corpus-mirror`, zip sha256 56e29112...776c) contains `LICENCE.txt`. It says: "The AMI corpus and its annotations are released under the Creative Commons Attribution 4.0 International Public License agreement (CC BY 4.0)."
  - The HF card for `edinburghcstr/ami` (the dataset the audio came from) says `license: - cc-by-4.0`. The API tag is `license:cc-by-4.0` and the dataset is not gated.
  - I could not open `groups.inf.ed.ac.uk` (blocked). Web search shows the official download page wording: "All of the signals and transcription, and some of the annotations, have been released publicly under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0)."
  - **Caveat:** older AMI documents (2007) cite an NC-SA 2.5-based licence. The copy we use is the current CC BY 4.0 release, but the attribution should not cite the old terms.
- **Age:** the official `corpusResources/participants.xml` in the same package reads `<participant nite:id="FEE060" sex="F" age_at_collection="21.0" ... meeting="ES2015">`. That file is byte-identical (sha256 8d82a092...) to the GitHub copy the finder used. The sample segments are her own headset channel in ES2015b-d.

### Voice 02: Everyday Superhumans podcast guest, Internet Archive `AshleyFontenot`. PASS, with a consent flag

- **Licence:** CC BY.
  - archive.org metadata (fetched today) shows `"licenseurl": "http://creativecommons.org/licenses/by/3.0/"`.
  - The uploader is `everydaysuperhumans@gmail.com` and the creator is "Everyday Superhumans", so the podcast posted it itself.
  - The show notes say: "Everyday Superhumans is protected under the Creative Commons Attribution 4.0 . Feel free to use our podcast as you please as long as you give us a name drop!"
  - Both versions allow commercial use and adaptation with attribution.
- **Age:** no number is given. The show notes say "she's an entrepreneur, philanthropist, fitness enthusiast, and a mother of three", that she co-runs a fitness business and that she founded a non-profit (recorded 2016).
  - I judge under-20 not plausible, so the voice passes. It is not a numeric label, though.
  - There is no transcript of the episode to check further.
- **Consent flag:** she is a named private person. The CC BY 4.0 legal code (section 2(b)(1)) says publicity, privacy and other personality rights "are not licensed". The deed says such rights "may limit how you use the material". The licence covers the recording, not her agreement to become the base of an adult character's voice. The same applies to 06 and 08. `LINEUP.md` already says so.

### Voice 03: AMI FEE036. PASS

- **Licence:** as Voice 01.
- **Age:** the official `participants.xml` reads `<participant nite:id="FEE036" sex="F" age_at_collection="23.0" ... meeting="ES2009">`.

### Voices 04, 05, 07 and 09: VCTK p329, p341, p339 and p299. PASS

- **Licence:** CC BY 4.0. I streamed `README.txt` out of the official package `DS_10283_3443.zip` myself, through the HF mirror `duanyu027/vctk_0.92` with range reads. Its sha256 (ba814954...) is the same as the finder's copy. The text says: "COPYING This corpus is licensed under the Creative Commons License: Attribution 4.0 International http://creativecommons.org/licenses/by/4.0/legalcode".
  - The HF card for `CSTR-Edinburgh/vctk` also says `license: - cc-by-4.0`.
  - The audio mirror `sanchit-gandhi/vctk` has no licence tag of its own. It repackages VCTK, which CC BY allows, so the corpus licence applies.
  - I could not open `datashare.ed.ac.uk` (blocked).
- **Age:**
  - I inflated `speaker-info.txt` from the official package myself, with my own script. It is byte-identical (sha256 ee6447ed...) to the finder's copy. The lines are:
    - `p299  25  F    American  California`
    - `p329  23  F    American`
    - `p339  21  F    American  Pennsylvania`
    - `p341  26  F    American  Ohio`
  - Independently, the parquet rows the finder used carry the same age, gender and accent in every row for each speaker.
- **Purpose:** the VCTK README calls it a corpus "for CSTR Voice Cloning Toolkit", so the speakers recorded for speech synthesis.

### Voice 06: LibriVox, Arielle Lipshaw. PASS, with a consent flag

- **Licence:** public domain.
  - `librivox.org/pages/public-domain/` (fetched today) says: "LibriVox recordings are in the public domain, which means people can do anything they like with them."
  - `librivox.org/pages/about-librivox/` says: "All our audio is in the public domain, so you may use it for whatever purpose you wish."
  - The archive.org item `my_actor_husband_2101_librivox` has `licenseurl` set to `http://creativecommons.org/publicdomain/mark/1.0/`. The PD Mark deed says: "You can copy, modify, distribute and perform the work, even for commercial purposes, all without asking permission."
  - The text is anonymous and from 1912.
- **Age:** indirect but strong.
  - The LibriVox API confirms she (reader_id 3536) read four chapters of Good Wives, published 2009-03.
  - The cached catalog shows 2009-10 work including The Duchess of Malfi, Othello, Measure for Measure, Hedda Gabler and Uncle Vanya.
  - The sample section (My Actor-Husband ch. 2, published 2021-01) is a solo reading by her alone, confirmed in the API.
  - To be under 20 in 2021 she would have had to be under about 8 when she did that 2009-10 work. That is not plausible.
- **Consent and known-voice flag:** she is named. Her reader page lists a personal website, and she has 785 sections, so she may be a semi-professional narrator whose voice is widely distributed. I did not check this further; it is outside this check's scope.

### Voice 08: LibriVox, Anusha Iyer. FAIL (age evidence)

- **Licence:** PASS. Same LibriVox dedication as Voice 06. The item `mythsofthenorthamericanindians_2602_librivox` carries the PD Mark. The API confirms section 18 is her solo reading.
- **Age: FAIL.** This is not a finding that she is a minor. She is most likely an adult. The evidence just does not meet this brief's bar:
  - **No stated age exists.** The only evidence is career span: her first LibriVox project was published 2014-03 (the API confirms 5 sections of de la Mare's Collected Poems), and the sample is from 2026-02.
  - **That first project was partly children's verse.** "The Scarecrow", "Tartary", "Bunches of Grapes" and "Down-Adown-Derry" are children's poems.
  - **Her forum name may point to a birth year.** It is `anushar04`. If "04" is a birth year (a guess, not a fact), she started at about 10 and was about 21 at the 2025-26 recordings the lineup counts. That is at the very edge of the 20+ bar.
  - **The acoustic corroboration may not hold.** In that same case, the screen's claim that "the first-year recording measures as an adult voice" would be a meter reading of a child's voice (model age 21, no flag). The meter would then not support the inference.
  - **The rule.** With no label and a plausible edge-of-adulthood reading, this fails "fail anything weak that could be under 20" and "when in doubt, exclude".
  - **What would fix it:** a stated age or year of birth from the reader herself. It is also the voice the LLM listens disagreed on.

### Voice 10: GLOBE_V2 / Mozilla Common Voice, S_009193. PASS

- **Licence:** CC0 1.0.
  - The GLOBE_V2 README at the pinned revision ff1d667d (sha256 c95b8fd7..., same as the finder's copy) says `license: cc0-1.0` and `source_datasets: - mozilla-foundation/common_voice_14_0`. The API tag is `license:cc0-1.0` and it is not gated.
  - The Common Voice card (`legacy-datasets/common_voice`) says: "Licensing Information: Public Domain, CC-0".
  - It also carries one extra term: "You agree to not attempt to determine the identity of speakers in the Common Voice dataset." That is not NC and not research-only. The provenance keeps only a 12-character client_id prefix, so the term is respected.
  - The CC0 legal code waives rights "for any purpose whatsoever, including without limitation commercial".
- **Age:**
  - I read the GLOBE_V3 rows the finder cited (shard 101, rows 11-587) myself. All 577 carry the original Common Voice self-report `common_voice_age = twenties`, plus `female_feminine` and `United States English`.
  - 267 of her 300 GLOBE_V2 sentences that I read fall inside that run.
  - All 7 clips used in the sample are speaker S_009193 and labelled `twenties` in GLOBE_V2.
  - There is no "teens" label anywhere. I did not re-stream the 573 MB Common Voice 17 TSV that gives the "897 clips" figure, but the V3 check covers the same self-report.

## What I could not open

These hosts are blocked in this session (DNS fails or the proxy refuses):

- `creativecommons.org`: I used the official CC legal-code source files from `github.com/creativecommons/cc-legal-tools-data` instead.
- `groups.inf.ed.ac.uk` (AMI): covered by the official `LICENCE.txt` in the annotation package, plus web search.
- `datashare.ed.ac.uk` (VCTK): covered by the official README streamed from a mirror of the package.
- archive.org's download host: this is why the LibriVox source bytes were not re-hashed.
- `datasets-server.huggingface.co`.

If the orchestrator wants the primary pages opened directly, these hosts have to be allowed in the session's network settings.

## Spend and footprint

- **Spend:** 0 USD on judges. No Venice calls, one web search, no GPU.
- **Downloads:** about 210 MB was streamed through RAM by range reads. One 23 MB zip (the AMI annotations) was saved, three files were kept from it, and the zip folder was deleted.
- **Files written**, all under `voice8/verify/`, about 1.3 MB:
  - `pages/`: licence pages, cards and metadata;
  - `range/`: `range_checks.json`, `globe_v3_check.json`, `clip_hash_check.json`, and the official VCTK README and speaker-info;
  - `tools/`: the three check scripts;
  - `pages_SHA256SUMS.txt` and `range_SHA256SUMS.txt`.
