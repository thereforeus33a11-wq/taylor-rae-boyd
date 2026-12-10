---
license: cc-by-4.0
language:
  - en
pretty_name: ICSI Meeting Corpus (signals and annotations, unmodified copy)
task_categories:
  - automatic-speech-recognition
  - voice-activity-detection
tags:
  - meetings
  - speaker-diarization
  - multi-speaker
  - icsi
size_categories:
  - n<1K
---

# ICSI Meeting Corpus: unmodified copy

This repository is an **unmodified copy** of the ICSI Meeting Corpus public release 1.0 (signals and annotations, with
the third-party contributions), as produced by the distributor's official download builder.

## Source

- **Corpus**: the ICSI Meeting Corpus, recorded at the International Computer Science Institute (ICSI), Berkeley.
- **Distributor**: the University of Edinburgh (AMI Consortium), <https://groups.inf.ed.ac.uk/ami/icsi/>.
- **How this copy was obtained**: from the Hugging Face mirror `ggfox00000/dia-ICSIMeetingCorpus-all`
  (revision `e0cf8ffbd8d4e6a876378e68bdba0119b382c9c8`), which holds the files of the official download build.
  The build manifest is included (`icsiBuild-144322-Tue-Apr-21-2026.manifest.txt`).
- **What was processed**: nothing. Every file is byte-for-byte as obtained. The mirror's own README was replaced by
  this card, and download-cache files were left out.

## Contents

| Path | What |
|---|---|
| `Signals/<meeting>/<meeting>.interaction.wav` | 75 meetings (about 72 hours), the mixed "interaction" stream |
| `ICSI/` | core annotations in NXT format: words, segments, dialogue acts, speech quality, speakers, metadata |
| `ICSIplus/` | the core annotations plus third-party contributions (`ICSIplus/Contributions/`, see its README) |
| `ICSI_original_transcripts/` | the original transcripts (`.mrt`) |
| `CCBY4.0.txt`, `ICSI/LICENCE.txt` | the licence text as shipped by the distributor |

## Licence

CC BY 4.0. The distributor states: "The ICSI corpus and its annotations are released under the Creative Commons
Attribution 4.0 license agreement (also called CC BY 4.0)." The full text ships in `CCBY4.0.txt` and
`ICSI/LICENCE.txt`. When you use this data, credit the original creators as below. This copy adds no terms.

## Attribution

Please cite the corpus:

> A. Janin, D. Baron, J. Edwards, D. Ellis, D. Gelbart, N. Morgan, B. Peskin, T. Pfau, E. Shriberg, A. Stolcke and
> C. Wooters. "The ICSI Meeting Corpus." In Proc. ICASSP 2003.

For the third-party annotations under `ICSIplus/Contributions/`, also cite the works named in their READMEs.

## Why this copy exists

This copy keeps the full release available in one stable place for reproducible research. The mirror it was obtained
from is a single user's upload. For the authoritative distribution, use the Edinburgh site above.

## Privacy

These are recordings of real meetings, identical to the public release. Speakers are identified by the original
corpus's pseudonymous codes. Nothing was added.
