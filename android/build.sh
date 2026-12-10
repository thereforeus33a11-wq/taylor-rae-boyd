#!/bin/sh
# Builds his app, runs the JVM tests and lint, and prints both APKs' size and sha256.
# app-release-unsigned.apk is the one for his phone: it is signed there (tools/sign_on_phone.sh).
# app-debug.apk is for tests here only and is never installed on his phone.
# Needs JDK 21 and the Android SDK (platform 36, build-tools 36.0.0); ANDROID_HOME or local.properties points at it.
set -e
cd "$(dirname "$0")"
if [ -z "$ANDROID_HOME" ] && [ ! -f local.properties ]; then echo "set ANDROID_HOME or write local.properties (sdk.dir=...)"; exit 1; fi
./gradlew --no-daemon clean :app:assembleDebug :app:assembleRelease :app:testDebugUnitTest :app:lintDebug
for apk in app/build/outputs/apk/release/app-release-unsigned.apk app/build/outputs/apk/debug/app-debug.apk; do
  echo "APK: $apk"
  echo "  size: $(wc -c < "$apk") bytes"
  echo "  sha256: $(sha256sum "$apk" | cut -d' ' -f1)"
done
