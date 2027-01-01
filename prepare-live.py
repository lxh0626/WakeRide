import pathlib,plistlib,subprocess,sys
P=pathlib.Path
subprocess.run([sys.executable,'make.py'],check=True)
s=P('app.rs').read_text().split('global_asm!(r#"',1)[1].rsplit('"#);',1)[0]
assert '.globl _main' in s and 'bl liveUpdate' in s
P('ios/RideCore.s').write_text(s+'\n')
base=dict(CFBundleExecutable='$(EXECUTABLE_NAME)',CFBundleName='$(PRODUCT_NAME)',CFBundleDisplayName='醒站',CFBundleIdentifier='$(PRODUCT_BUNDLE_IDENTIFIER)',CFBundleInfoDictionaryVersion='6.0',CFBundleVersion='$(CURRENT_PROJECT_VERSION)',CFBundleShortVersionString='$(MARKETING_VERSION)')
host=dict(base,CFBundlePackageType='APPL',LSRequiresIPhoneOS=True,UILaunchScreen={},UISupportedInterfaceOrientations=['UIInterfaceOrientationPortrait'],NSLocationWhenInUseUsageDescription='保存下车点并在行程中监测到站和过站，锁屏后继续定位。',NSMotionUsageDescription='在省电模式下感知停稳以辅助定位。',UIBackgroundModes=['location'],NSSupportsLiveActivities=True,CFBundleIcons=dict(CFBundlePrimaryIcon=dict(CFBundleIconFiles=['Icon60'])))
widget=dict(base,CFBundlePackageType='XPC!',NSExtension={'NSExtensionPointIdentifier':'com.apple.widgetkit-extension'})
for n,d in [('Host',host),('Widget',widget)]:P('ios/'+n+'.plist').write_bytes(plistlib.dumps(d))
