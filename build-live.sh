#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
xcodebuild -version
for f in test flow stages cards; do node "$f.js"; done
python3 prepare-live.py
xcodegen generate
out="$(mktemp -d)"
xcodebuild -project WakeRide.xcodeproj -scheme WakeRide -configuration Release -destination 'generic/platform=iOS' -derivedDataPath "$out" CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO ARCHS=arm64 build
app="$out/Build/Products/Release-iphoneos/WakeRide.app"
widget="$app/PlugIns/WakeRideLive.appex"
test -x "$app/WakeRide"
test -x "$widget/WakeRideLive"
test -e "$app/signal1.wav"
test "$(plutil -extract NSSupportsLiveActivities raw "$app/Info.plist")" = true
test "$(plutil -extract NSExtension.NSExtensionPointIdentifier raw "$widget/Info.plist")" = com.apple.widgetkit-extension
otool -ov "$app/WakeRide" > "$out/objc.txt"
grep -q WRLiveBridge "$out/objc.txt"
mkdir -p "$out/Payload" dist
grep -q 'markTimeSensitive:' "$out/objc.txt"
cp ios/Host.entitlements dist/WakeRide-Host.entitlements
ditto "$app" "$out/Payload/WakeRide.app"
dest="$PWD/dist/WakeRide-5.2-Live-unsigned.ipa"
(cd "$out" && /usr/bin/zip -qry "$dest" Payload)
unzip -tq "$dest"
