function step(s,d,v,t,after,km,lead,power) {
  let gap=t-s.time
  if(gap<=0 || (gap<60 && Math.abs(d-s.last)>gap*55+120)) return false
  let moving=v>=4
  s.speed=moving ? (s.speed ? .7*s.speed+.3*v : v) : 0
  s.eta=s.speed ? d/s.speed/60 : -1
  s.near=Math.min(s.near,d)
  s.out=(gap<=90 && s.near<=300 && moving && d>s.last+12 && after) ? s.out+1 : 0
  s.pass=s.out>=2 && d>s.near+150
  s.wake=d<=km*1000 || (s.eta>0 && s.eta<=lead)
  let margin=d-Math.max(km*1000,lead*60*Math.max(12,s.speed))
  s.filter=Math.max(15,Math.min(power?1200:600,margin*.14))
  s.time=t
  s.last=d
  return true
}
var state={last:0,time:-1e10,near:1e9,out:0}
function update() {
  return step(state,...arguments) ? JSON.stringify(state) : ''
}
var cfg={i:0,lines:[{},{}]}, ride=false,fix=null,weak=false,stopped=0
var message='先授权，再到站点保存位置', status='未开始', detail='等待精确定位', alarm='',cancel=false,delay=0,repeat=0,clock=false
function distance(a,b){
 let k=Math.PI/180
 return 12742000*Math.asin(Math.min(1,Math.hypot(Math.sin((a.x-b.x)*k/2),Math.sqrt(Math.cos(a.x*k)*Math.cos(b.x*k))*Math.sin((a.y-b.y)*k/2))))
}
var extra={},mediaQueue=[],mediaLog='',fullCancel=false,phase='wake'
function mediaDue(){
 let t=Date.now()/1000,mode=0
 mediaQueue=mediaQueue.filter(e=>{if(e.t>t)return true;if(t-e.t<4)mode=Math.max(mode,e.mode);return false})
 return mode
}
function mark(k,text){
 if(!state.log)state.log=[]
 state.log.unshift({t:Date.now(),k,text})
 state.log.length=Math.min(32,state.log.length)
}
function crossings(r,p,d,left){
 let prior=state.previous,now=p.t,passed=false
 if(prior&&now-prior.t<45&&prior.acc<=45&&acc<=45){
  let m=project(r.target,[prior,p])
  passed=m.off<=(r.arrival||80)&&m.at>0&&m.at<m.total&&m.total<45*(now-prior.t)+50
 }
 state.previous={...p,acc:+acc}
 if(state.passed||state.arrived)return
 let arrived=(d<=(r.arrival||80)&&acc<=Math.min(60,r.arrival||80))||passed
 if(!state.close&&(left<=(r.close||500)||arrived)){
   state.close=true
   if(!r.noNear&&!arrived){extra.near=true;message='即将到站，请准备下车';mark('near',message)}
 }
 if(arrived){
   state.arrived=true
   if(!r.noArrival){extra.arrive=true;message='已到下车点，请下车';mark('arrive',message)}
 }
}
function schedule(r,now){
 if(fullCancel)mediaQueue=[]
 else if(cancel)mediaQueue=mediaQueue.filter(e=>e.independent)
 function add(k,wait,independent=false){
  let mode=r.media?.[k]||0
  if(mode)mediaQueue.push({t:now+wait-.9,mode,independent})
 }
 if(delay){
   add(phase,delay)
   if(ride)mark(phase,alarm+' · '+delay+' 秒后')
   if(repeat)for(let i=1;i<7;i++)add(phase==='pass'?'pass':'urgent',delay+i*repeat)
 }
 if(extra.near)add('near',1,true)
 if(extra.arrive)add('arrive',1,true)
 if(clock){mark('punch','进入打卡圈');add('punch',3,true)}
}
function act(op){
 extra={};fullCancel=['stop','start','test'].includes(op)
 runAction(op)
 schedule(cfg.lines[cfg.i],Date.now()/1000)
}
function rounds(r){return r.once?1:Math.max(1,Math.min(6,Math.floor(Number(r.rounds)||2)))}
function tone(r,k){
 let id=r.tones?.[k]??({wake:1,timer:2,check:3,urgent:4,pass:5,punch:2,near:2,arrive:4}[k]||1)
 return id===0?'':id>=10&&id<=79?'custom'+id+'.wav':'signal'+id+'.wav'
}
function project(p,line){
 let off=Infinity,at=0,total=0,cos=Math.cos(p.x*Math.PI/180)
 for(let i=1;i<line.length;i++){
  let a=line[i-1],b=line[i],u=(a.y-p.y)*111195*cos,w=(a.x-p.x)*111195
  let dx=(b.y-a.y)*111195*cos,dy=(b.x-a.x)*111195,len=Math.hypot(dx,dy)
  if(len<.2)continue
  let f=Math.max(0,Math.min(1,-(u*dx+w*dy)/(len*len))),e=Math.hypot(u+dx*f,w+dy*f)
  if(e<off){off=e;at=total+len*f}
  total+=len
 }
 return {off,at,total}
}
function passedRoute(s,r,p,d,accuracy){
 let path=r.tail?.path||r.tail?.points||(r.beyond?[r.target,r.beyond]:null)
 if(!path||path.length<2)return false
 let m=project(p,path),a=s.anchor||s.match
 s.match={...m,t:p.t,d,accuracy}
 let near=m.off<=Math.min(65,Math.max(30,accuracy*1.4))
 let prior=r.path||r.points
 let onInbound=prior?.length>1&&project(p,prior).off+12<m.off
 let dt=a?p.t-a.t:0,advance=a?m.at-a.at:0
 if(!a||dt>90||!near||accuracy>50||advance< -5||advance>=Math.max(12,accuracy*.7))s.anchor=s.match
 else s.anchor=a
 let ok=near&&!onInbound&&accuracy<=50&&a&&a.accuracy<=55&&dt>0&&dt<=90&&s.near<350&&
   m.at>=Math.max(55,accuracy*2)&&advance>=Math.max(12,accuracy*.7)&&
   (p.v>=2.5||advance/dt>=3)&&advance/dt<50&&
   (a.off<=70||a.d<300&&m.at>=90&&a.d+m.at<dt*50+60)
 s.reason=onInbound?'仍在进站路线':!near?'尚未进入过站段':('过站段 '+Math.round(m.at)+' m · 偏移 '+Math.round(m.off)+' m')
 return !!ok
}
function runAction(op){
 phase='wake'
 alarm='';cancel=false;delay=0;repeat=0;clock=false
 if(op==='init' && saved)cfg=JSON.parse(saved)
 if(op==='switch'&&!ride)cfg.i=1-cfg.i
 let r=cfg.lines[cfg.i], now=Date.now()/1000
 if(op==='fix'){
   let p={accuracy:+acc,x:+lat,y:+lon,t:+stamp,v:+velocity}
   weak=+acc>80||+acc<0
   if(weak||Math.abs(now-p.t)>45){detail='定位不稳定 · 请保留定时提醒';return}
   if(fix && p.t<=fix.t)return
   fix=p
   if(ride||recording){
     let last=track[track.length-1]
     if(!last||(distance(last,p)>15&&distance(last,p)<(p.t-last.t)*60+100)){
       track.push(p)
       if(track.length>1800)track=track.filter((_,i)=>i%2===0)
     }
   }
   detail=p.x.toFixed(5)+' , '+p.y.toFixed(5)+'  ±'+Math.round(acc)+'m'
 }
 if(['target','beyond','switch','tune','lead','gap','eco','timer','punch'].includes(op)&&ride){message='请先结束本次行程再修改';return}
 if(op==='target'||op==='beyond'){
   if(!fix||now-fix.t>40||weak){message='请先刷新定位，等坐标更新';return}
   if(op==='target'){r.target=fix;delete r.beyond}else{
     if(!r.target||distance(fix,r.target)<200){message='请在过站后至少 200 米处标记';return}
     r.beyond=fix
   }
   message='已保存到本机'
 }
 function cycle(key,list){if(op===key)r[key]=list[(list.indexOf(r[key]??({tune:2,lead:5,gap:2,timer:0})[key])+1)%list.length]}
 cycle('tune',[1,2,3,0.5]);cycle('lead',[5,10,3]);cycle('gap',[2,3]);cycle('timer',[10,20,25,30,35,40,45,50,60,0])
 if(op==='eco')r.eco=!r.eco
 if(op==='punch')r.punch=!r.punch
 let km=r.tune||2, mins=r.lead||5, gap=r.gap||2
 function notify(text,wait=1,n=gap*60){alarm=text;delay=wait;repeat=rounds(r)===1&&n>25?0:n}
 if(op==='test'&&!ride){cancel=true;notify('测试提醒 · 请确认能听到声音',8,0);message='请锁屏，8 秒后测试通知'}
 if(op==='start'&&!ride){
   let duration=typeof requestMinutes==='number'&&requestMinutes>=0&&requestMinutes<=120?requestMinutes:r.timer
   requestMinutes=null
   if(!r.target&&!duration){message='请保存终点或设置倒计时';return}
   sessionStart=Date.now();lastCard="";lastSent=-1e10;track=[];stopped=0;ride=true;cancel=true;state={last:0,time:-1e10,near:1e9,out:0}
   status='守护中 · 等待定位';message='请锁屏，保持应用在后台'
   if(duration){phase='timer';state.due=now+duration*60;notify('定时叫醒 · 请打开应用确认清醒',duration*60)}
 }
 if(op==='stop'){if(ride)mark('stop','结束行程');if(ride)r.log=state.log||[];if(ride&&track.length>1)r.history=track;ride=false;cancel=true;status='行程已结束';message='已停止定位和提醒'}
 if(op==='awake'&&ride&&!state.passed){if(state.confirmed)return
   if(state.checkAt&&now<state.checkAt){message='稍后再确认，过站监测仍在运行';return}
   state.awake=true;cancel=true
   state.done=(state.done||0)+1;let total=rounds(r);mark('ack','清醒确认 '+state.done+'/'+total)
   if(state.done>=total){state.confirmed=true;state.checkAt=0;message='已确认清醒 · 行程监测继续'}
   else{
     phase='check';state.checkAt=now+gap*60
     message='已确认 '+state.done+'/'+total+' · '+gap+' 分钟后再次确认'
     notify('第 '+(state.done+1)+'/'+total+' 次清醒确认，请打开醒站回应',gap*60,r.grace||60)
   }}
 if(op==='fix'&&ride&&r.target){
   let d=distance(fix,r.target),b=r.beyond
   let after=!b||distance(fix,b)**2<d*d+distance(b,r.target)**2
   if(!step(state,d,fix.v,fix.t,after,km,mins,r.eco||low))return
   state.cardFix=fix;let rule=cfg.location||{}
   if(d<=(rule.near||900)){
     state.filter=rule.fine||5;state.recheck=rule.check||30
   }else if(d>=(rule.far||8)*1000){
     let budget=Math.min(1200,(rule.meters||600)*(r.eco||low?2:1))
     let margin=d-Math.max(km*1000,mins*60*Math.max(12,state.speed))
     state.filter=Math.min(budget,Math.max(15,margin*.14))
     state.recheck=Math.min(rule.seconds||180,Math.max(30,state.filter/3))
   }else{
     state.filter=Math.min(300,state.filter)
     state.recheck=Math.max(45,Math.min(90,state.filter/3))
   }
   let matched=passedRoute(state,r,fix,d,+acc)
   if(track.length&&track.at(-1).t===fix.t)track.at(-1).note=state.reason||'直线距离 '+Math.round(d)+' m'
   let left=along(r.path,fix,state,d)
   state.eta=state.speed?left/state.speed/60:-1
   state.wake=d<=km*1000||(state.eta>0&&state.eta<=mins)
   status=(left/1000).toFixed(2)+' km  ·  '+(state.eta>0?'约 '+Math.ceil(state.eta)+' 分钟':'速度不足')
   crossings(r,fix,d,left)
   state.left=left
   if(state.wake&&!state.warn&&!state.awake&&!r.noWake&&!state.arrived&&!extra.near){
     state.warn=true;cancel=true;message='快到站了 · 请确认清醒';notify(message)
   }
   if(extra.near||state.arrived)state.warn=true
   if(r.punch&&!state.passed&&d<=2000&&!state.punched){clock=true;state.punched=true;if(!extra.near&&!extra.arrive&&!alarm)message='已进 2 公里打卡圈'}
   if((matched||state.pass)&&!state.passed&&!r.noOver){
     phase='pass';extra={};clock=false;state.checkAt=0;state.reason=matched?'匹配过站路线':'连续远离下车点'
     state.passed=true;cancel=true;message='疑似坐过站！请立即查看位置';notify(message,1,25)
   }
 }
}
function render(){
 let r=cfg.lines[cfg.i]
 const sensitive=k=>r.sensitive?.[k]===true
 return {firstSensitive:sensitive(phase),nextSensitive:sensitive(phase==='pass'?'pass':'urgent'),
 punchSensitive:sensitive('punch'),nearSensitive:sensitive('near'),arriveSensitive:sensitive('arrive'),
 fullCancel,near:!!extra.near,arrive:!!extra.arrive,nearTone:tone(r,'near'),arriveTone:tone(r,'arrive'),firstTone:tone(r,phase),nextTone:tone(r,phase==='pass'?'pass':'urgent'),punchTone:tone(r,'punch'),nextText:phase==='pass'?alarm:'尚未确认清醒，请立即查看下车位置',ui:payload(),saved:JSON.stringify(cfg),status,detail,message,alarm,cancel,delay,repeat,clock,ride,
 motion:!!r.eco,coarse:ride&&state.filter>300&&!weak,sample:ride&&((stopped&&Date.now()-stopped>6000&&Date.now()-stopped<16000)||weak||Date.now()/1000-state.time>(state.recheck||45)),filter:ride?(state.filter||20):10,
 title:cfg.i?'晚班    回家   ⇄':'早班    去公司   ⇄',
 target:r.target?'更新终点 · '+r.target.x.toFixed(4)+', '+r.target.y.toFixed(4):'用当前位置保存下车点',
 beyond:r.beyond?'已存过站方向 · 点击更新':'标记过站后的途经点（可选）',
 tune:'提前距离     '+(r.tune||2)+' km',lead:'提前时间     '+(r.lead||5)+' 分钟',
 gap:'复提醒     '+(r.gap||2)+' 分钟',timer:'倒计时     '+(r.timer?r.timer+' 分钟':'关闭'),
 eco:'激进省电     '+(r.eco?'开':'关'),punch:'打卡圈     '+(r.punch?'开':'关')}
}


var recording=false,track=[]
function payload(){
 let r=cfg.lines[cfg.i]
 return 'window.receive&&receive('+JSON.stringify({cfg,liveAvailable,ride,fix,mediaLog,log:state.log,eta:state.eta,left:state.left,filter:state.filter,recheck:state.recheck,detail,message,status,recording,track:track.length,last:track.at(-1),reason:state.reason,done:state.done||0,rounds:rounds(cfg.lines[cfg.i]),checkAt:state.checkAt,confirmed:!!state.confirmed,awake:!!state.awake,arrived:!!state.arrived,close:!!state.close,passed:!!state.passed,warning:!!state.warn,due:state.due})+')'
}
function change(data){
 if(ride)return
 if(data.type==='record'){recording=true;track=[];message='正在录制，请在下车点停止';return}
 if(data.type==='finish'){
   if(track.length>1){cfg.lines[cfg.i].history=track;message='轨迹已存入本路线'}
   else message='有效定位点不足，未保存'
   recording=false;return
 }
 if(recording)return
 if(data.type==='cfg'&&data.cfg.lines[data.cfg.i]){
   cfg=JSON.parse(JSON.stringify(data.cfg));message='路线已更新'
 }
}
function along(route,here,s,direct){
 if(!route||route.length<2)return direct
 let k=111195,cos=Math.cos(here.x*Math.PI/180),tail=0,best=Infinity,remaining=direct
 for(let i=route.length-1;i>0;i--){
  let a=route[i-1],b=route[i],x=(a.y-here.y)*k*cos,y=(a.x-here.x)*k
  let dx=(b.y-a.y)*k*cos,dy=(b.x-a.x)*k,len=Math.hypot(dx,dy)
  if(len<.1)continue
  let f=Math.min(1,Math.max(0,-(x*dx+y*dy)/(len*len)))
  let off=Math.hypot(x+dx*f,y+dy*f),left=tail+len*(1-f)
  let score=off+(s.routeLeft==null?0:Math.min(75,Math.abs(left-s.routeLeft)*.025))
  if(off<120&&score<best){best=score;remaining=left}
  tail+=len
 }
 s.routeLeft=best===Infinity?null:remaining
 return Math.max(direct,remaining)
}
var liveAvailable=false,lastCard='',lastSent=-1e10,sessionStart=0
function timeLabel(t){
 if(!t)return '—'
 let dt=new Date(t*1000)
 return [dt.getHours(),dt.getMinutes()].map(n=>String(n).padStart(2,'0')).join(':')
}
function cardData(){
 let r=cfg.lines[cfg.i],now=Date.now()/1000
 let updated=state.cardFix?.t||0,check=updated?updated+(state.recheck||45):0
 let eta=updated&&state.eta>0?updated+state.eta*60:0
 let due=state.checkAt||(!state.awake&&!state.warn?state.due:0)||0
 let old=!!r.target&&(!updated||now>check+15||weak)
 let phase=state.passed?'疑似过站':state.arrived?'已到站':state.close?'即将到站':due&&now>=due?'请确认清醒':state.confirmed?'已确认清醒':state.checkAt?'等待再次确认':r.target?'守护中':'定时叫醒'
 let distance=state.left==null?'—':state.left>=1000?(state.left/1000).toFixed(1)+' km':Math.round(state.left)+' m'
 let speed=state.cardFix?.v
 return {session:String(sessionStart),route:cfg.privateCard?'班车守护':String(r.name||(cfg.i?'下班班车':'上班班车')).slice(0,18),phase,distance,updated,check,eta,due,old,usesGPS:!!r.target,speed:speed>=0?Math.round(speed*3.6):-1,done:state.done||0,total:rounds(r),danger:!!state.passed}
}
function cardEvent(){
 if(!ride){
  if(lastCard==='idle')return {action:0}
  lastCard='idle';lastSent=-1e10
  return {action:liveAvailable?1:0,json:'{}'}
 }
 let mode=cfg.cardMode||(liveAvailable?'live':'notice')
 if(mode==='off')return {action:0}
 let card=cardData(),now=Date.now()/1000,live=mode==='live'&&liveAvailable
 let key=[card.phase,card.done,!!card.updated,card.old].join('/')
 let change=lastCard!==key
 if(!change&&now-lastSent<(live?12:(cfg.statusGap||300)))return {action:0}
 if(!live&&!change&&(!card.updated||card.old))return {action:0}
 lastSent=now;lastCard=key
 if(live)return {action:1,json:JSON.stringify(card)}
 let body=card.usesGPS?(card.old?'等待有效定位':card.distance+' · 预计到站 '+timeLabel(card.eta)):'定时提醒 '+timeLabel(card.due)
 if(card.updated)body+='\n定位 '+timeLabel(card.updated)+' · 预计复查 '+timeLabel(card.check)
 if(card.due&&card.usesGPS)body+=' · 确认 '+timeLabel(card.due)
 return {action:2,title:card.route+' · '+card.phase,body:body+'\n'+timeLabel(now)+' 更新 · 清醒确认 '+card.done+'/'+card.total}
}
