#!/bin/sh
# Bundle what comes home (no takes, no banks, no sources audio): packed lines + halves + pick.json per voice, JSON results,
# timing files, phone-voice dry-run JSON. Montages stay on the pod (= the halves joined; metered there).
cd /workspace/taylor/voice13
ls -d build/S0_P build/C[1-7]_[GPB] 2>/dev/null > res/pull_dirs.txt
F=""; for d in $(cat res/pull_dirs.txt); do F="$F $d/l[0-9].wav $d/half_1to5.wav $d/half_6to10.wav $d/pick.json"; done
tar czf res/pull13.tgz $F res/pick_*.json res/meter res/meter_exclude.json res/g1 res/manip13_*.json res/align_check*.json res/acoustics13_dF.json res/T1m.json \
  res/cands_pod.json res/phon.json timing phon/EXPORT_DRYRUN.json phon/model_timing bank13/D/picks.json bank13/her/segments.json bank13/c5c6.json \
  sources/PROVENANCE13_pod.json sources/*/manifest*.json jobs/*.json logs 2>/dev/null
ls -la res/pull13.tgz
