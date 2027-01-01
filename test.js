const assert=require('node:assert/strict')
const vm=require('node:vm')
let api={}
vm.runInNewContext(require('fs').readFileSync(__dirname+'/engine.js','utf8'),api)
let t=1000
function run(d,v=10,a=true,p=false,dt=30){
 return JSON.parse(api.update(d,v,t+=dt,a,2,5,p)||'null')
}
assert.equal(run(15000).wake,false)
assert.equal(run(15500,15,true,true).filter,1200)
assert.equal(run(16000).pass,false)
assert.equal(run(3500,25,true,false,600).wake,true)
assert.equal(run(1800,0).wake,true)
assert.equal(run(100,0,true,false,1),null)
assert.equal(run(1200,0).eta,-1)
assert.equal(run(500).filter,15)
assert.equal(run(80).pass,false)
assert.equal(run(200,10,false).pass,false)
assert.equal(run(360,10,false).pass,false)
assert.equal(run(510,1).pass,false)
assert.equal(run(650).pass,false)
assert.equal(run(800).pass,true)
assert.equal(run(1000,10,true,false,120).pass,false)
console.log('15 checks passed')

let now=2000000000
api.Date={now:()=>now*1000}
api.saved='';api.low=false
function act(o){api.act(o);return api.render()}
function fix(m,v=12,a=10){
 now+=40
 Object.assign(api,{lat:30+m/111195,lon:120,stamp:now,acc:a,velocity:v})
 return act('fix')
}
assert.equal(act('init').ride,false)
assert.equal(act('start').ride,false)
fix(0);act('target');fix(600);act('beyond')
act('timer');act('punch');act('eco')
assert.equal(act('start').delay,600)
assert.equal(fix(-3500).repeat,120)
assert.equal(fix(-1800).clock,true)
assert.equal(act('awake').cancel,true)
assert.equal(fix(-200,15,500).alarm,'')
assert.equal(fix(-70).alarm,'')
assert.equal(fix(120).repeat,25)
assert.equal(fix(390).alarm,'')
assert.equal(fix(600).alarm,'')
assert.equal(act('stop').ride,false)
assert.equal(act('switch').target,'用当前位置保存下车点')
assert.equal(act('switch').motion,true)
console.log('14 trip checks passed')

