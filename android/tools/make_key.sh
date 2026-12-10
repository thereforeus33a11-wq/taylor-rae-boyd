#!/bin/sh
# Makes the one signing key both of his apps share. Run it once, on his phone, in Termux
# (pkg install apksigner: it brings openjdk-21, which has keytool). The key never leaves the phone except as the
# owner's own backup. Usage: sh make_key.sh [key folder, default ~/.taylor-key]
set -e
dir=${1:-$HOME/.taylor-key}
store="$dir/taylor.jks"
if [ -f "$store" ]; then echo "key already there: $store (not touched)"; exit 0; fi
mkdir -p "$dir"; chmod 700 "$dir"
pass=$(head -c 32 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24)
keytool -genkeypair -keystore "$store" -storetype PKCS12 -storepass "$pass" -keypass "$pass" -alias taylor \
  -keyalg RSA -keysize 4096 -validity 36500 -dname "CN=Taylor" >/dev/null
printf '%s\n' "$pass" > "$dir/pass"
printf 'storeFile=%s\nstorePassword=%s\nkeyAlias=taylor\nkeyPassword=%s\n' "$store" "$pass" "$pass" > "$dir/keystore.properties"
chmod 600 "$store" "$dir/pass" "$dir/keystore.properties"
echo "made $store"
echo "Back up the whole folder $dir somewhere off the phone. A lost key means uninstall and set up the grants again."
