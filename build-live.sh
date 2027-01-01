#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
# UIKit Liquid Glass requires the iOS 26 SDK even for a deployment target of 17.
if [[ $(xcrun --sdk iphoneos --show-sdk-version | cut -d. -f1) -lt 26 ]]; then
  for app in /Applications/Xcode_26*.app; do
    [[ -d "$app" ]] && export DEVELOPER_DIR="$app/Contents/Developer"
  done
fi
xcodebuild -version
[[ $(xcrun --sdk iphoneos --show-sdk-version | cut -d. -f1) -ge 26 ]] || { echo "Use Xcode 26 or newer"; exit 1; }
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
grep -q 'syncDock:state:' "$out/objc.txt"
grep -q 'markTimeSensitive:' "$out/objc.txt"
cp ios/Host.entitlements dist/WakeRide-Host.entitlements
ditto "$app" "$out/Payload/WakeRide.app"
dest="$PWD/dist/WakeRide-5.3-Live-unsigned.ipa"
(cd "$out" && /usr/bin/zip -qry "$dest" Payload)
unzip -tq "$dest"
