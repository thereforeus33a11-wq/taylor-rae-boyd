#!/bin/sh
# dl.sh <archive listen_url> <out file> : download a LibriVox mp3 through archive.org (tunnel mode)
u=$(echo "$1" | sed 's#https://www.archive.org#https://archive.org#; s#http://www.archive.org#https://archive.org#')
mkdir -p "$(dirname "$2")"
curl -s -m 300 -L -o "$2" "$u?tunnel=1" -w '%{http_code} %{size_download}\n'
