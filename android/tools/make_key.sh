#!/bin/sh
# Makes the one signing key both of his apps share, once, outside git, and writes keystore.properties for Gradle.
# Usage: sh tools/make_key.sh [key folder, default ~/.taylor-key]
set -e
here=$(cd "$(dirname "$0")/.." && pwd)
dir=${1:-$HOME/.taylor-key}
store="$dir/taylor.jks"
props="$here/keystore.properties"
if [ -f "$store" ]; then echo "key already there: $store"; else
  mkdir -p "$dir"; chmod 700 "$dir"
  pass=$(head -c 24 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24)
  keytool -genkeypair -keystore "$store" -storepass "$pass" -keypass "$pass" -alias taylor \
    -keyalg RSA -keysize 4096 -validity 36500 -dname "CN=Taylor" >/dev/null
  printf 'storeFile=%s\nstorePassword=%s\nkeyAlias=taylor\nkeyPassword=%s\n' "$store" "$pass" "$pass" > "$dir/keystore.properties"
  chmod 600 "$store" "$dir/keystore.properties"
  echo "made $store"
fi
cp "$dir/keystore.properties" "$props"
echo "wrote $props (gitignored)"
