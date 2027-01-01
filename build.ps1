$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
node test.js
if($LASTEXITCODE){throw 'Tests failed'}
node flow.js
if($LASTEXITCODE){throw 'Flow checks failed'}
node stages.js
if($LASTEXITCODE){throw 'Stage checks failed'}
node cards.js
if($LASTEXITCODE){throw 'Status checks failed'}
python make.py
if($LASTEXITCODE){throw 'Generate failed'}
$env:RUSTC_BOOTSTRAP='1'
$env:IPHONEOS_DEPLOYMENT_TARGET='17.0'
rustc -A internal_features --target aarch64-apple-ios --emit=obj app.rs -o app.o
if($LASTEXITCODE){throw 'Compile failed'}
$lld=(Get-Item "$HOME/.rustup/toolchains/1.98*/lib/rustlib/*/bin/rust-lld.exe").FullName
& $lld -flavor darwin -arch arm64 -platform_version ios 17.0 18.0 app.o -o WakeRide -L. -lSystem -lobjc -lUIKit -needed-lAVFAudio -needed-lMapKit -needed-lWebKit -needed-lFoundation -needed-lCoreLocation -needed-lCoreMotion -needed-lJavaScriptCore -needed-lUserNotifications -no_adhoc_codesign
if($LASTEXITCODE){throw 'Link failed'}
python pack.py
if($LASTEXITCODE){throw 'Pack failed'}
