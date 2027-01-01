const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
let now=2000000000
const a=vm.createContext({low:false,saved:'',Date:{now:()=>now*1000}})
vm.runInContext(fs.readFileSync('engine.js','utf8'),a)
function op(k){a.act(k);return a.render()}
function pt(x,y=0){return {x:30+x/111195,y:120+y/96300}}
function fix(x,y,v=3,acc=8,dt=8){
 now+=dt;let p=pt(x,y)
 Object.assign(a,{lat:p.x,lon:p.y,velocity:v,stamp:now,acc})
 return op('fix')
}
op('init')
const r=a.cfg.lines[0]
r.target=pt(0);r.points=[pt(-1000),pt(0)]
r.tail={points:[pt(0),pt(35),pt(35,300)]};r.beyond=pt(35,300);r.tones={wake:0,check:12,urgent:4,pass:5}
op('start')
assert.equal(fix(-900,0).firstTone,'')
let n=op('awake');assert.equal(n.delay,120);assert.equal(n.repeat,60)
assert.equal(n.firstTone,'custom12.wav');assert.equal(n.nextTone,'signal4.wav')
now+=40;assert.equal(op('awake').cancel,false)
now+=80;assert.equal(op('awake').cancel,true);assert.ok(a.state.confirmed)
fix(-100,0,3,8,150);fix(-20,0);fix(5,0);fix(29,0)
assert.equal(fix(35,9).alarm,'')
let pass=fix(35,35)
assert.equal(pass.firstTone,'signal5.wav');assert.equal(pass.repeat,25)
assert.equal(op('awake').cancel,false)
op('stop');op('start')
fix(-140,0);fix(-50,0)
assert.equal(fix(35,95,10,8,18).repeat,25)
op('stop');op('start')
fix(-30,0);fix(10,0)
assert.equal(fix(35,90,3,300).alarm,'')
assert.equal(fix(35,90,0,8,80).alarm,'')
assert.equal(fix(35,65,3).alarm,'')
op('stop');r.noOver=true;op('start')
fix(-40,0);fix(35,10);assert.equal(fix(35,65).alarm,'')
op('stop');r.once=true;op('start');assert.equal(op('awake').delay,0)
console.log('Stage scheduling, soft turn, sparse fixes, poor accuracy, reverse, disable passed')
op('stop');r.once=false;r.noOver=false;op('start')
for(let x=-20;x<=35;x+=5)fix(x,0,2.6,7,2)
for(let y=5;y<=60;y+=5)fix(35,y,2.6,7,2)
assert.equal(a.state.passed,true)
op('stop');r.once=false;r.media={near:2,arrive:1};r.tones={near:16,arrive:17};r.punch=true
op('start');let res=fix(-1900,0,15)
assert.equal(res.clock,true);assert.ok(res.alarm)
op('awake');res=fix(-490,0,14,8,110)
assert.ok(res.near);assert.equal(res.nearTone,'custom16.wav')
now+=1;assert.equal(a.mediaDue(),2)
assert.equal(fix(-320,0,15).near,false)
op('awake');res=fix(-75,0,15,8,20)
assert.ok(res.arrive);assert.equal(res.arriveTone,'custom17.wav')
assert.equal(fix(-45,0).arrive,false)
op('stop');op('start');fix(-130,0,16)
assert.equal(fix(120,0,16,10,15).arrive,true)
op('stop');op('start');fix(-130,120,16)
assert.equal(fix(120,120,16,10,15).arrive,false)
op('stop');r.noNear=true;r.noArrival=true;op('start')
assert.equal(fix(-400,0).near,false)
assert.equal(fix(-60,0).arrive,false)
console.log('Wake, punch, approach, arrival, missed sample, bypass, media and toggles passed')
for(let n=1;n<=6;n++){
 op('stop');r.once=n===1;r.rounds=n;r.gap=1;r.grace=30;op('start')
 for(let i=1;i<=n;i++){
  let q=op('awake')
  assert.equal(a.state.done,i)
  assert.equal(q.delay,i===n?0:60)
  assert.equal(q.repeat,i===n?0:30)
  if(i<n)assert.ok(q.alarm.includes((i+1)+'/'+n))
  now+=20;assert.equal(op('awake').cancel,false);assert.equal(a.state.done,i)
  now+=100
 }
 assert.equal(a.state.confirmed,true)
}
console.log('1-6 rounds, delayed responses, duplicate taps and reset passed')
op('stop');a.cfg.location={far:5,meters:100,seconds:30,near:1000,fine:10,check:15}
r.eco=false;r.lead=3;op('start')
fix(-9000,0,10,8,120)
assert.equal(a.state.filter,100);assert.equal(a.state.recheck,30)
fix(-3000,0,10,8,200)
assert.ok(a.state.filter<=300);assert.ok(a.state.recheck<=90)
fix(-950,0,10,8,130)
assert.equal(a.state.filter,10);assert.equal(a.state.recheck,15)
now+=16;assert.equal(a.render().sample,true)
console.log('Location zones and stale fix checks passed')
op('stop');r.timer=35;r.rounds=1;r.once=false;a.requestMinutes=15
res=op('start');assert.equal(res.delay,900);assert.equal(res.repeat,0)
op('stop');assert.equal(op('start').delay,2100)
op('stop');a.requestMinutes=0;assert.equal(op('start').delay,0)
assert.equal(r.timer,35)

op('stop')
assert.equal(a.render().firstSensitive,false)
r.sensitive={timer:true,urgent:true,near:true,punch:true}
a.phase='timer'
res=a.render()
assert.ok(res.firstSensitive&&res.nextSensitive&&res.nearSensitive&&res.punchSensitive&&!res.arriveSensitive)
a.phase='pass'
assert.ok(!a.render().firstSensitive&&!a.render().nextSensitive)
r.sensitive.pass=true
assert.ok(a.render().firstSensitive&&a.render().nextSensitive)
a.cfg.i=1
assert.equal(a.render().firstSensitive,false)
console.log('Per-route and per-stage notification levels passed')
