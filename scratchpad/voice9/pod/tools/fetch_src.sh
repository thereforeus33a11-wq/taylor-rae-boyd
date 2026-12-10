#!/bin/sh
# Re-fetch the source mp3 from the Internet Archive into its own dir; try archive.org/download then data nodes.
cd /workspace/taylor/voice9/src || exit 1
for u in 'https://archive.org/download/AshleyFontenot/Ashley%20Fontenot.mp3' \
         'https://ia801406.us.archive.org/26/items/AshleyFontenot/Ashley%20Fontenot.mp3' \
         'https://ia601406.us.archive.org/26/items/AshleyFontenot/Ashley%20Fontenot.mp3'; do
  rm -f src.mp3.part
  curl -sS -L --max-time 400 -o src.mp3.part -w '%{http_code} %{size_download} %{url_effective}\n' "$u" && \
  echo "52bda2e43ec40d16851d68191c2294ba5658267d60ddb05f6ebc19e5f0d7944c  src.mp3.part" | sha256sum -c - && { mv src.mp3.part src.mp3; echo "FROM $u"; echo FETCH-OK; exit 0; }
  echo "failed $u"
done
echo FETCH-FAIL
