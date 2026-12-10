#!/bin/sh
# partner2 build: p2build.sh SPK  -> all of SPK's mic2 sentences into a NEW empty dir dl/vctk_p2_SPK (dl venv, -I), then
# 24 kHz sentences + 10 clean reference clips into /workspace/taylor/voice11/partner2 (round-10 partner_make.py), F0/HNR on the clips.
set -e
SPK=$1; cd /workspace/taylor/voice11
D=/workspace/taylor/voice11/dl/vctk_p2_$SPK
[ -e $D ] && { echo "exists: $D"; exit 3; }
mkdir -p $D
sh inst/run11.sh dl -I tools/vctk_fetch.py spk $D $SPK:all:mic2 > logs/vctk_p2.log 2>&1
tail -n 2 logs/vctk_p2.log
sh inst/run11.sh dl -I tools/partner_make.py $SPK $D /workspace/taylor/voice11/partner2 mic2 > logs/p2_make.log 2>&1
tail -n 1 logs/p2_make.log
sh inst/run11.sh help -I tools/husky.py prep/partner2_clips_husky.json "/workspace/taylor/voice11/partner2/clips/*.wav" > logs/p2_husky.log 2>&1
echo "P2BUILD-DONE $(date -u +%T)"
