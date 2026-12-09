#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
tools="$ANDROID_HOME/build-tools/34.0.0"
platform="$ANDROID_HOME/platforms/android-34/android.jar"
mkdir -p "$build"/{classes,dex,assets,res/drawable}
cp "$root/index.html" "$root/manifest.webmanifest" "$build/assets/"
cp -r "$root/icons" "$build/assets/"
cp "$root/icons/bird-192.png" "$build/res/drawable/bird.png"

"$tools/aapt2" compile --dir "$build/res" -o "$build/resources.zip"
"$tools/aapt2" link -I "$platform" --manifest "$root/android/AndroidManifest.xml" \
  -A "$build/assets" -o "$build/unsigned.apk" "$build/resources.zip"
javac --release 8 -classpath "$platform" -d "$build/classes" \
  "$root/android/src/com/thomasphysics/flappybird/GameActivity.java"
"$tools/d8" --min-api 24 --lib "$platform" --output "$build/dex" \
  "$build/classes/com/thomasphysics/flappybird/GameActivity.class"
(cd "$build/dex" && zip -q "$build/unsigned.apk" classes.dex)
"$tools/zipalign" -f 4 "$build/unsigned.apk" "$build/aligned.apk"
"$tools/apksigner" sign --ks "$ANDROID_KEYSTORE" --ks-pass env:ANDROID_KEYSTORE_PASSWORD \
  --out "$root/flappy-bird.apk" "$build/aligned.apk"
"$tools/apksigner" verify --verbose "$root/flappy-bird.apk"
unzip -t "$root/flappy-bird.apk"
