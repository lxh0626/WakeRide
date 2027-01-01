from pathlib import Path
import struct
code=['.text']
data={}
slots={}
def emit(*a):code.extend(a)
def raw(s):
 if s not in data:data[s]='Lstr'+str(len(data))
 return '&'+data[s]
def addr(r,label):emit(f'adrp {r}, {label}@PAGE',f'add {r}, {r}, {label}@PAGEOFF')
def slot(s):
 if s not in slots:slots[s]='Lvar'+str(len(slots))
 return slots[s]
def save(s):
 l=slot(s);emit(f'adrp x12,{l}@PAGE',f'str x0,[x12,{l}@PAGEOFF]')
def load(r,v):
 if isinstance(v,int):emit(f'mov {r},#{v}')
 elif v.startswith('&'):addr(r,v[1:])
 elif v.startswith('%'):emit('mov '+r+','+v[1:])
 else:
  l=slot(v);emit(f'adrp x12,{l}@PAGE',f'ldr {r},[x12,{l}@PAGEOFF]')
def fp(x,i=0):
 n=struct.unpack('Q',struct.pack('d',x))[0]
 emit('mov x11,#0')
 for k in range(4):
  if (n>>(16*k))&65535:emit(f'movk x11,#{(n>>(16*k))&65535},lsl #{16*k}')
 emit(f'fmov d{i},x11')
def msg(o,s,*args,out=None,d=()):
 if o=='.':save('tmp')
 if o.startswith('+'):
  load('x0',raw(o[1:]));emit('bl _objc_getClass');save('cls')
 load('x0',raw(s));emit('bl _sel_registerName','mov x1,x0')
 load('x0','tmp' if o=='.' else 'cls' if o.startswith('+') else o)
 for i,v in enumerate(args):load('x'+str(i+2),v)
 for i,x in enumerate(d):
  if isinstance(x,str):
   load('x11',x);emit(f'fmov d{i},x11')
  else:fp(x,i)
 emit('bl _objc_msgSend')
 if out:save(out)
def string(s,out='str'):msg('+NSString','stringWithUTF8String:',raw(s),out=out);return out
def start(name):emit('.p2align 2',name+':','stp x29,x30,[sp,#-32]!','mov x29,sp')
def end():emit('ldp x29,x30,[sp],#32','ret')
def call(n):emit('bl '+n)
def js(src,out=None):msg('js','evaluateScript:',string(src),out=out)
def put(k,v):msg('js','setObject:forKeyedSubscript:',v,string(k))
def get(k,t='toString',out='val'):
 msg('result','objectForKeyedSubscript:',string(k));msg('.',t,out=out);return out
def branch(label):emit('cbz w0,'+label)
def num(obj,s,k):
 msg(obj,s);emit('fmov x0,d0');save('num')
 msg('+NSNumber','numberWithDouble:',d=['num'],out='box');put(k,'box')
def new(c,n):msg('+'+c,'new',out=n)
def color(k,r,g,b):
 msg('+UIColor','colorWithRed:green:blue:alpha:',d=[r/255,g/255,b/255,1]);msg('.','retain',out=k)
def view(n,y,h,title='',op='',size=16,bg='panel',fg='white',x=12,w=326):
 new('UIButton' if op else 'UILabel',n)
 msg(n,'setFrame:',d=[x,y,w,h]);msg(n,'setBackgroundColor:',bg)
 msg(n,'layer',out='layer');msg('layer','setCornerRadius:',d=[14]);msg(n,'setClipsToBounds:',1)
 msg('+UIFont','boldSystemFontOfSize:',d=[size],out='font')
 if op:
  msg(n,'titleLabel');msg('.','setFont:','font')
  msg(n,'setTitleColor:forState:',fg,0)
  msg(n,'addTarget:action:forControlEvents:','self',selector(op+':'),64)
  if title:msg(n,'setTitle:forState:',string(title),0)
 else:
  msg(n,'setFont:','font');msg(n,'setTextColor:',fg);msg(n,'setTextAlignment:',1)
  if title:msg(n,'setText:',string(title))
 msg('scroll','addSubview:',n)
def selector(s):
 load('x0',raw(s));call('_sel_registerName');save('sel');return 'sel'
ops='switch target beyond tune lead gap timer punch eco start stop awake test refresh'.split()
emit('.globl _main')
start('_main')
emit('stp x0,x1,[sp,#16]');call('_objc_autoreleasePoolPush')
load('x0',raw('UIResponder'));call('_objc_getClass');load('x1',raw('RideDelegate'));emit('mov x2,#0');call('_objc_allocateClassPair');save('delegate')
for name,fn,typ in [('userContentController:didReceiveScriptMessage:','bridge','v@:@@'),('mapView:rendererForOverlay:','renderer','@@:@@'),('hold:','hold','v@:@'),('webViewWebContentProcessDidTerminate:','restart','v@:@'),('window','getWindow','@@:'),('userNotificationCenter:willPresentNotification:withCompletionHandler:','presentNote','v@:@@@'),('application:didFinishLaunchingWithOptions:','launch','B@:@@'),('locationManager:didUpdateLocations:','fix','v@:@@'),('locationManagerDidChangeAuthorization:','auth','v@:@'),('locationManager:didFailWithError:','fail','v@:@@'),('releaseAudio:','releaseAudio','v@:@'),('tick:','tick','v@:@')]+[(o+':','op'+o,'v@:@') for o in ops]:
 selector(name);emit('mov x1,x0');load('x0','delegate');addr('x2',fn);load('x3',raw(typ));call('_class_addMethod')
load('x0','delegate');call('_objc_registerClassPair')
string('RideDelegate');emit('mov x3,x0','mov x2,#0','ldp x0,x1,[sp,#16]');call('_UIApplicationMain');end()
start('getWindow');load('x0','win');end()
start('presentNote');emit('mov x0,x4','mov x1,#26','ldr x9,[x0,#16]','blr x9');end()
start('launch');save('self')
new('JSContext','js');js(Path('engine.js').read_text(encoding='utf-8-sig'))
load('x0',raw('WRLiveBridge'));call('_objc_getClass');save('liveClass');emit('cbz x0,LwithoutLive');js('liveAvailable=true');emit('LwithoutLive:')
msg('+NSUserDefaults','standardUserDefaults',out='prefs')
msg('prefs','stringForKey:',string('routes'),out='cfg');branch('empty');put('saved','cfg');emit('b loaded','empty:');put('saved',string('','blank'));emit('loaded:')
msg('+UNUserNotificationCenter','currentNotificationCenter',out='center')
msg('+UIDevice','currentDevice',out='device');msg('device','setBatteryMonitoringEnabled:',1)
msg('center','setDelegate:','self');new('CLLocationManager','gps');msg('gps','setPausesLocationUpdatesAutomatically:',0);msg('gps','setActivityType:',2)
new('UIWindow','win');msg('+UIScreen','mainScreen');msg('.','bounds')
emit('fmov x0,d2');save('width');emit('fmov x0,d3');save('height')
msg('win','setFrame:',d=[0,0,'width','height'])
new('UIViewController','vc');msg('win','setRootViewController:','vc');msg('vc','view',out='root')
for v in [('navy',12,23,39),('panel',27,44,65),('mint',109,236,198),('white',238,246,255),('blue',164,194,222),('red',255,168,146)]:color(*v)
msg('root','setBackgroundColor:','navy')
exec(Path('native.py').read_text(encoding='utf8'))
msg('win','makeKeyAndVisible');msg('gps','setDelegate:','self')
js("act('init');render()",'result');call('paint')
emit('mov w0,#1');end()
start('paint')
call('syncUI')
get('saved');msg('prefs','setObject:forKey:','val',string('routes'))
get('cancel','toBool');branch('keep')
get('fullCancel','toBool');branch('LonlyWake')
msg('center','removeAllPendingNotificationRequests');msg('center','removeAllDeliveredNotifications')
emit('b keep','LonlyWake:')
msg('+NSMutableArray','array',out='ids')
for i in range(7):msg('ids','addObject:',string('wake'+str(i)))
msg('center','removePendingNotificationRequestsWithIdentifiers:','ids')
emit('keep:')
get('filter','toDouble');emit('fmov x0,d0');save('dist')
js('recording');msg('.','toBool');emit('cbnz w0,LrecordFilter');msg('gps','setDistanceFilter:',d=['dist']);emit('LrecordFilter:')
get('delay','toInt32');branch('noAlarm')
get('alarm','toString','body')
get('repeat','toInt32','interval')
for i in range(7):
 if i:load('x0','interval');branch('noAlarm')
 get('delay','toInt32')
 load('x9','interval');emit(f'mov w10,#{i}','madd w0,w9,w10,w0','ucvtf d0,w0','fmov x0,d0');save('seconds')
 if i:get('nextText','toString','body')
 get('nextTone' if i else 'firstTone','toString','soundFile')
 get('nextSensitive' if i else 'firstSensitive','toBool','sensitive')
 string('wake'+str(i),'ident');call('notify')
emit('noAlarm:')
get('clock','toBool');branch('noClock')
get('punchSensitive','toBool','sensitive');get('punchTone','toString','soundFile');string('已进入公司 2 公里范围，请打卡','body');string('punch','ident');fp(3);emit('fmov x0,d0');save('seconds');call('notify')
emit('noClock:')
for stage,label in [('near','即将到站，请准备下车'),('arrive','已到下车点，请下车')]:
 get(stage,'toBool');branch('Lskip'+stage)
 get(stage+'Sensitive','toBool','sensitive');get(stage+'Tone','toString','soundFile');string(label,'body');string(stage,'ident');fp(1);emit('fmov x0,d0');save('seconds');call('notify');emit('Lskip'+stage+':')
call('pump');call('liveUpdate');end()
exec(Path('media.py').read_text(encoding='utf8'))
start('notify')
msg('+UNMutableNotificationContent','new',out='content')
load('x0','sensitive');branch('LordinaryNote');msg('liveClass','markTimeSensitive:','content');emit('LordinaryNote:')
msg('content','setTitle:',string('醒站 · 通勤提醒'));msg('content','setBody:','body')
msg('soundFile','length');branch('LdefaultSound')
msg('+UNNotificationSound','soundNamed:','soundFile',out='sound');emit('b LsoundSet','LdefaultSound:')
msg('+UNNotificationSound','defaultSound',out='sound');emit('LsoundSet:');msg('content','setSound:','sound')
msg('+UNTimeIntervalNotificationTrigger','triggerWithTimeInterval:repeats:',0,d=['seconds'],out='trigger')
msg('+UNNotificationRequest','requestWithIdentifier:content:trigger:','ident','content','trigger',out='request')
msg('center','addNotificationRequest:withCompletionHandler:','request',0);msg('content','release');end()
start('permission')
msg('center','requestAuthorizationWithOptions:completionHandler:',6,'&block')
msg('gps','requestWhenInUseAuthorization');end()
start('noop');end()
start('auth');msg('gps','authorizationStatus');emit('cmp w0,#3','b.lt denied','cmp w0,#4','b.gt denied');msg('gps','requestLocation');emit('denied:');end()
start('fail');js("detail='定位失败，请检查定位权限与信号';render()",'result');call('syncUI');end()
start('fix');emit('mov x0,x3');save('locations');msg('locations','lastObject',out='loc');branch('nofix')
msg('loc','coordinate');emit('fmov x0,d0');save('latitude');emit('fmov x0,d1');save('longitude')
for k,v in [('lat','latitude'),('lon','longitude')]:
 msg('+NSNumber','numberWithDouble:',d=[v],out='box');put(k,'box')
num('loc','horizontalAccuracy','acc');num('loc','speed','velocity');msg('loc','timestamp',out='date');num('date','timeIntervalSince1970','stamp')
msg('+NSProcessInfo','processInfo');msg('.','isLowPowerModeEnabled',out='power')
msg('+NSNumber','numberWithBool:','power',out='lowbox');put('low','lowbox')
js("act('fix');render()",'result');call('paint')
get('ride','toBool');branch('nofix')
get('coarse','toBool');branch('fine')
msg('gps','setDesiredAccuracy:',d=[100]);emit('b nofix','fine:');msg('gps','setDesiredAccuracy:',d=[-1])
emit('nofix:');end()
start('tick');call('pump');call('liveUpdate')
js("render()",'result');get('ride','toBool');branch('idle')
get('sample','toBool');branch('idle');msg('gps','setDistanceFilter:',d=[-1]);msg('gps','setDesiredAccuracy:',d=[-1])
emit('idle:');end()
for op in ops:
 start('op'+op)
 if op=='start':
  js('ride');msg('.','toBool');emit('cbnz w0,Lnotready')
 if op in ('refresh','test','start'):call('permission')
 if op=='refresh':
  msg('gps','setDesiredAccuracy:',d=[-1]);msg('gps','requestLocation')
 js(f"act('{op}');render()",'result');call('paint')
 if op=='start':
  get('ride','toBool');branch('notready')
  msg('gps','setAllowsBackgroundLocationUpdates:',1);msg('gps','setShowsBackgroundLocationIndicator:',1);msg('gps','startUpdatingLocation')
  msg('+NSTimer','scheduledTimerWithTimeInterval:target:selector:userInfo:repeats:','self',selector('tick:'),0,1,d=[1]);msg('.','retain',out='timerRef')
  get('motion','toBool');branch('notready')
  msg('+CMMotionActivityManager','isActivityAvailable');branch('notready')
  new('CMMotionActivityManager','motionMgr');msg('+NSOperationQueue','mainQueue',out='queue')
  msg('motionMgr','startActivityUpdatesToQueue:withHandler:','queue','&motionBlock')
  emit('notready:')
 if op=='stop':
  msg('gps','stopUpdatingLocation');msg('gps','setAllowsBackgroundLocationUpdates:',0);msg('timerRef','invalidate');msg('timerRef','release');emit('mov x0,#0');save('timerRef');msg('motionMgr','stopActivityUpdates');msg('motionMgr','release');emit('mov x0,#0');save('motionMgr')
 end()
exec(Path('bridge.py').read_text(encoding='utf8'))
start('liveUpdate')
load('x0','result');save('savedResult')
js('cardEvent()','result');get('action','toInt32');emit('cbz w0,LcardEnd','cmp w0,#1','b.ne Lsnapshot')
msg('liveClass','updateJSONString:',get('json'));emit('b LcardEnd','Lsnapshot:')
new('UNMutableNotificationContent','summary')
msg('summary','setTitle:',get('title'));msg('summary','setBody:',get('body'))
msg('summary','setThreadIdentifier:',string('wakeride.progress'))
msg('+UNNotificationRequest','requestWithIdentifier:content:trigger:',string('wakeride.status'),'summary',0,out='snapshot')
msg('center','addNotificationRequest:withCompletionHandler:','snapshot',0);msg('summary','release')
emit('LcardEnd:');load('x0','savedResult');save('result');end()
start('motionEvent');emit('mov x0,x1');save('activity');msg('activity','stationary');branch('moving');js('if(!stopped) stopped=Date.now()');emit('b doneMotion','moving:');js('stopped=0');emit('doneMotion:');end()
emit('.section __DATA,__data','.p2align 3','desc:','.quad 0,32')
for name,func in [('searchBlock','found'),('roadBlock','routed'),('block','noop'),('motionBlock','motionEvent'),('sheetBlock','layoutSheet')]:
 emit(name+':','.quad __NSConcreteGlobalBlock','.long 0x10000000,0','.quad '+func+',desc')
for l in slots.values():emit(l+':','.quad 0')
emit('.section __TEXT,__cstring,cstring_literals')
for s,l in data.items():
 emit(l+':')
 b=s.encode()+bytes(1)
 for i in range(0,len(b),64):emit('.byte '+','.join(map(str,b[i:i+64])))
import re
for label in ['empty','loaded','keep','noAlarm','noClock','denied','nofix','fine','idle','notready','moving','doneMotion']:
 code=[re.sub(r'\b'+label+r'\b','L'+label,line) for line in code]
Path('app.rs').write_text('''#![feature(no_core,rustc_attrs)]
#![no_core]
#![crate_type="lib"]
#[rustc_builtin_macro]
macro_rules! global_asm { () => {} }
global_asm!(r#"'''+ '\n'.join(code)+'\n"#);')
for name,syms in dict(System='__NSConcreteGlobalBlock dyld_stub_binder',objc='_objc_autoreleasePoolPush _objc_getClass _sel_registerName _objc_allocateClassPair _objc_registerClassPair _class_addMethod _objc_msgSend',UIKit='_UIApplicationMain',AVFAudio='__dummy',MapKit='_MKCoordinateForMapPoint',WebKit='__dummy',Foundation='__dummy',CoreLocation='__dummy',CoreMotion='__dummy',JavaScriptCore='__dummy',UserNotifications='__dummy').items():
 path={'System':'/usr/lib/libSystem.B.dylib','objc':'/usr/lib/libobjc.A.dylib'}.get(name,f'/System/Library/Frameworks/{name}.framework/{name}')
 Path('lib'+name+'.tbd').write_text(f"""--- !tapi-tbd
tbd-version: 4
targets: [ arm64-ios ]
install-name: '{path}'
exports:
  - targets: [ arm64-ios ]
    symbols: [ {', '.join(syms.split())} ]
...
""")

