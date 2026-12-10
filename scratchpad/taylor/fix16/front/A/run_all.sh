#!/bin/bash
# Rebuild artist A's v16face images from v14 and check them. No image model.
# Runs one variant at a time (memory). About 10 minutes.
set -e
A="$(cd "$(dirname "$0")" && pwd)"
FRONT="$(cd "$A/.." && pwd)"
cd "$A/scripts"
python s1_freckles.py clothed bare        # find v14 dots; dot-free skin for the eye move
python s2_jaw.py bare
python s2_jaw.py clothed                  # jaw, chin, R outline (mirror of L outside the face)
python s3_eyes.py bare
python s3_eyes.py clothed                 # eyes and brows de-rolled, L = mirror of R
python s4_nose_mouth.py bare
python s4_nose_mouth.py clothed           # nose and mouth de-rolled, centred
python s5_visor.py                        # clothed head = bare head + frontal visor + shadow
python s6_freckles.py                     # put back the dots the new R edge cut off
cp ../work/fr_clothed.png ../work/cand_clothed.png
cp ../work/fr_bare.png ../work/cand_bare.png
python s8_outputs.py                      # finals, compares, guides
cd "$FRONT"
for v in clothed bare; do
  python tools/qgate.py "A/${v}_v16face.png" --json "A/qgate_${v}.json" --dots "A/work/qdots_${v}.png"
  python tools/straight.py "A/${v}_v16face.png" --json "A/work/st_auto_${v}.json" --quiet || true
  (cd A/scripts && python s7_landmarks.py "../${v}_v16face.png" "../work/st_auto_${v}.json" "../landmarks_${v}.json")
  python tools/straight.py "A/${v}_v16face.png" --landmarks "A/landmarks_${v}.json" \
         --json "A/straight_${v}.json" --overlay "A/straight_overlay_${v}.png"
done
