#!/usr/bin/env bash
# waitlocal.sh <file> <egrep pattern> <max seconds>: wait until the pattern appears in a local file.
F=$1; PAT=$2; MAX=$3; t=0
until grep -E -q "$PAT" "$F" 2>/dev/null; do t=$((t+10)); [ $t -ge $MAX ] && { echo TIMEOUT; tail -3 "$F"; exit 1; }; sleep 10; done
grep -E "$PAT" "$F" | tail -2; tail -3 "$F"
