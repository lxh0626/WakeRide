import plistlib,zipfile,struct,pathlib
from PIL import Image, ImageDraw
P=pathlib.Path
b=P("WakeRide").read_bytes()
assert struct.unpack_from("<4I",b)[:2]==(0xfeedfacf,0x100000c) and struct.unpack_from("<I",b,12)[0]==2
i=32; commands=[];libs=[]
for _ in range(struct.unpack_from("<I",b,16)[0]):
 c,n=struct.unpack_from("<II",b,i);commands.append(c)
 if c==12:libs.append(b[i+24:i+n].split(b'\0')[0].decode().split('/')[-1])
 if c==50:assert struct.unpack_from("<II",b,i+8)==(2,17<<16)
 i+=n
print(libs)
assert set('MapKit WebKit UIKit Foundation CoreMotion CoreLocation JavaScriptCore UserNotifications'.split())<=set(libs)
assert 50 in commands and 0x80000028 in commands and 29 not in commands
assert P('engine.js').read_text(encoding='utf-8-sig').encode() in b
assert P('panel.html').read_text(encoding='utf8').encode() in b
d=dict(CFBundleExecutable='WakeRide',CFBundleName='WakeRide',CFBundleDisplayName='醒站',CFBundleIdentifier='cn.lxh0626.wakeride',CFBundleInfoDictionaryVersion='6.0',CFBundlePackageType='APPL',CFBundleVersion='10',CFBundleShortVersionString='5.1',CFBundleSupportedPlatforms=['iPhoneOS'],MinimumOSVersion='17.0',UIDeviceFamily=[1],LSRequiresIPhoneOS=True,UILaunchScreen={},UISupportedInterfaceOrientations=['UIInterfaceOrientationPortrait'],NSLocationWhenInUseUsageDescription='保存下车点并在行程中监测到站和过站，锁屏后继续定位。',NSMotionUsageDescription='在省电模式下感知停稳以辅助定位。',UIBackgroundModes=['location'],CFBundleIcons=dict(CFBundlePrimaryIcon=dict(CFBundleIconFiles=['Icon60'])))
out=P('../../outputs');out.mkdir(exist_ok=True)
f=out/'WakeRide-5.1-Status-unsigned.ipa'
root='Payload/WakeRide.app/'
with zipfile.ZipFile(f,'w',8) as z:
 a=zipfile.ZipInfo(root+'WakeRide');a.create_system=3;a.external_attr=0o100755<<16;z.writestr(a,b)
 img=Image.new('RGB',(600,600),'#0c1727');pen=ImageDraw.Draw(img)
 pen.rounded_rectangle((122,103,478,444),80,'#6decc6')
 pen.rounded_rectangle((160,149,440,321),39,'#0c1727')
 for x in [201,399]:
  pen.ellipse((x-27,354,x+27,408),'#0c1727')
  pen.line((x,448,x,478),'#6decc6',50)
 pen.line([(201,249),(264,249),(296,186),(334,275),(365,224),(398,224)],'#6decc6',18)
 for scale in [2,3]:
  name=f'Icon60@{scale}x.png';img.resize((60*scale,)*2,Image.Resampling.LANCZOS).save(name);z.write(name,root+name)
 import signals,io,wave
 buf=io.BytesIO()
 with wave.open(buf,'wb') as w:
  w.setparams((1,2,8000,0,'NONE',''));w.writeframes(bytes(48000))
 z.writestr(root+'quiet.wav',buf.getvalue())
 for n in range(1,6):z.writestr(root+f'signal{n}.wav',signals.wav(n))
 z.writestr(root+'Info.plist',plistlib.dumps(d))
with zipfile.ZipFile(f) as z:
 assert z.testzip()==None and plistlib.loads(z.read(root+'Info.plist'))==d
 print(z.namelist())

