const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs')
const engine=fs.readFileSync('engine.js','utf8'),panel=fs.readFileSync('panel.html','utf8').split('<script>')[1].split('</script>')[0]
const nodes={},events=[]
let now=1850000000
let a=vm.createContext({saved:'',low:false,Date:{now:()=>now*1000}})
vm.runInContext(engine,a);a.act('init')
const ui=vm.createContext({window:{webkit:{messageHandlers:{ride:{postMessage:m=>events.push(JSON.parse(JSON.stringify(m)))}}}},document:{getElementById:id=>nodes[id]??={}},scrollTo(){},setTimeout(){},clearTimeout(){}})
const run=s=>vm.runInContext(s,ui)
function sync(){run(a.payload().replace('window.receive&&',''));for(let m of nodes.root.innerHTML.matchAll(/on(?:click|input|change)="([^"]+)"/g))new Function(m[1])}
function flush(){while(events.length){let m=events.shift();if(['record','finish','cfg'].includes(m.type))a.change(m);else if(['start','awake','stop'].includes(m.type))a.act(m.type)}sync()}
function fix(x){now+=30;Object.assign(a,{lat:x,lon:120,acc:8,stamp:now,velocity:9});a.act('fix');sync()}
run(panel);flush();assert.match(nodes.root.innerHTML,/创建第一条路线/)
run('edit(0)')
for(let [n,x] of [['家',30],['公司',30.1],['公园',30.05]]){
 run('pick();picked('+x+',120)');nodes.point={value:n};run('acceptPoint()')
}
assert.equal(run('d.points[1].n'),'公园')
run('move(1,-1);move(0,1);plan()')
assert.equal(events.at(-1).type,'road')
run('routed(5500,[{x:30,y:120},{x:30.05,y:120}]);routed(5600,[{x:30.05,y:120},{x:30.1,y:120}]);saveRoute()')
flush()
assert.equal(a.cfg.lines[0].meters,11100)
assert.equal(a.cfg.lines[0].target.n,'公司')
let restart=vm.createContext({saved:a.render().saved});vm.runInContext(engine,restart);restart.act('init')
assert.equal(restart.cfg.lines[0].path.length,4)
run("go('routes');reverse(0);saveRoute()");flush()
assert.equal(a.cfg.lines[2].target.n,'家')
assert.equal(a.cfg.lines[2].path,undefined)
run("go('settings');setting('tune',3);go('home');send('start')");flush()
assert.equal(a.cfg.lines[2].tune,3)
assert.equal(a.ride,true)
fix(30.02);fix(30.018);assert.equal(a.state.warn,true)
run("send('awake')");flush();assert.equal(a.state.awake,true)
run("send('stop')");flush();assert.equal(a.ride,false)
run("go('routes');send('record')");flush();assert.equal(a.recording,true)
fix(30.01);fix(30.008);fix(30.005)
run("send('finish')");flush();assert.equal(a.cfg.lines[2].history.length,3)
run("historyView(2);$('adopt').onclick();saveRoute()");flush()
assert.equal(a.cfg.lines[3].target.x,30.005)
run("edit(3);plan();routed(0)");assert.equal(run('planning'),null)
console.log('Map workflow passed: edit, ordering, planning, persisted path, return, settings, ride, recording, adoption, failure')

const bend=[{x:30,y:120},{x:30.02,y:120},{x:30.02,y:120.01},{x:30,y:120.01}]
assert.ok(a.along(bend,bend[0],{},963)>5300)
assert.equal(a.along(bend,{x:30.1,y:120.1},{},10000),10000)
run("go('home');edit(0);editTail();pick();picked(30.11,120)");nodes.point={value:'下一站'}
run("acceptPoint();saveRoute();saveRoute()");flush()
assert.equal(a.cfg.lines[0].tail.points.at(-1).n,'下一站')
run("edit(0);pick(1,true);picked(30.06,120)");nodes.point={value:'新途经点'}
run("acceptPoint();saveRoute()");flush()
assert.equal(a.cfg.lines[0].tail.points.length,2)
run("go('settings');setTone('check',12)");flush()
assert.equal(a.cfg.lines[0].tones.check,12)
run("go('sounds');pendingAudio={name:'Morning',id:16};imported(true)");flush()
run("setTone('near',16)");flush()
run("use(1)");flush();run("setTone('arrive',16)");flush()
assert.equal(run("usage(16).length"),2)
assert.equal(a.cfg.sounds.find(x=>x.id===16).name,'Morning')
run("cycleMedia('arrive')");flush()
assert.equal(a.cfg.lines[1].media.arrive,1)
