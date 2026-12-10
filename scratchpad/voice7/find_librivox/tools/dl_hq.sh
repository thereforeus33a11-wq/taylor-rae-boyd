#!/bin/sh
# dl_hq.sh <64kb listen_url> <out dir> : fetch the 128 kbps (or original) version of a LibriVox section if it exists, else 64 kbps
u=$(echo "$1" | sed 's#https\?://www.archive.org#https://archive.org#')
mkdir -p "$2"
for c in "$(echo $u | sed 's#_64kb.mp3#_128kb.mp3#')" "$(echo $u | sed 's#_64kb.mp3#.mp3#')" "$u"; do
  o="$2/$(basename $c)"
  code=$(curl -s -m 300 -o "$o" -w '%{http_code}' "$c?tunnel=1")
  if [ "$code" = "200" ] && [ $(stat -c %s "$o") -gt 100000 ]; then echo "$o"; exit 0; fi
  rm -f "$o"
done
exit 1
