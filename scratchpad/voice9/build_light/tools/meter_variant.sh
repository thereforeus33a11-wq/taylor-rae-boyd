#!/bin/sh
# meter_variant.sh <variant dir>: youth meter on the montage and every line; writes <dir>/meter.jsonl
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
D=$1
$S/voice7/find_acting/venv/bin/python -I $S/voice8/meter/youth_meter.py $D/montage_all10.wav $D/l01.wav $D/l02.wav $D/l03.wav $D/l04.wav $D/l05.wav $D/l06.wav $D/l07.wav $D/l08.wav $D/l09.wav $D/l10.wav > $D/meter.jsonl 2> $D/meter.err
echo METER-DONE $D
