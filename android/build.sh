#!/bin/sh
# Builds his app, runs the JVM tests and lint, and prints the APK's size and sha256.
# Needs JDK 21 and the Android SDK (platform 36, build-tools 36.0.0); ANDROID_HOME or local.properties points at it.
set -e
cd "$(dirname "$0")"
if [ -z "$ANDROID_HOME" ] && [ ! -f local.properties ]; then echo "set ANDROID_HOME or write local.properties (sdk.dir=...)"; exit 1; fi
./gradlew --no-daemon :app:assembleDebug :app:testDebugUnitTest :app:lintDebug
apk=app/build/outputs/apk/debug/app-debug.apk
echo "APK: $apk"
echo "size: $(wc -c < "$apk") bytes"
echo "sha256: $(sha256sum "$apk" | cut -d' ' -f1)"
