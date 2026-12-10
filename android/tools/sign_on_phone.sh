#!/bin/sh
# Signs an unsigned release APK on his phone with the key from make_key.sh, after checking it is the APK the build
# named. Usage: sh sign_on_phone.sh app-release-unsigned.apk <sha256 from BUILD.md or build.sh>
set -e
in=$1; want=$2; dir=${TAYLOR_KEY_DIR:-$HOME/.taylor-key}
[ -f "$in" ] && [ -n "$want" ] || { echo "usage: sh sign_on_phone.sh <unsigned apk> <sha256>"; exit 1; }
[ -f "$dir/taylor.jks" ] || { echo "no key in $dir: run make_key.sh first"; exit 1; }
got=$(sha256sum "$in" | cut -d' ' -f1)
if [ "$got" != "$want" ]; then echo "sha256 does not match: got $got, want $want. Not signing."; exit 1; fi
out=$(dirname "$in")/$(basename "$in" -unsigned.apk)-signed.apk
case "$out" in *-signed.apk) ;; *) out="$in.signed.apk";; esac
apksigner sign --ks "$dir/taylor.jks" --ks-key-alias taylor --ks-pass "file:$dir/pass" --v4-signing-enabled false \
  --out "$out" "$in"
apksigner verify --print-certs "$out"
echo "signed: $out"
