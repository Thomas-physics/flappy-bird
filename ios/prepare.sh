#!/usr/bin/env bash
set -euo pipefail

ios=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$ios")
mkdir -p "$ios/Game" "$ios/Assets.xcassets/AppIcon.appiconset"
cp "$root/index.html" "$root/manifest.webmanifest" "$ios/Game/"
cp -r "$root/icons" "$ios/Game/"
sips --resampleHeightWidth 1024 1024 "$root/icons/bird-512.png" \
  --out "$ios/Assets.xcassets/AppIcon.appiconset/AppIcon.png" >/dev/null
printf '%s\n' '{"images":[{"filename":"AppIcon.png","idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"author":"xcode","version":1}}' \
  > "$ios/Assets.xcassets/AppIcon.appiconset/Contents.json"
cd "$ios"
xcodegen generate
