from playwright.sync_api import sync_playwright
from pathlib import Path
import signals
Path("signal1-test.wav").write_bytes(signals.wav(1))
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport={'width':440,'height':956})
 page.on('pageerror',lambda error: print('ERROR',error))
 page.add_init_script("""window.onerror=(m,s,l,c)=>console.log(m+' '+l+' '+c);window.webkit={messageHandlers:{ride:{postMessage:m=>window.last=m}}}""")
 page.on('console',lambda m: print(m.text[:100]));page.goto('about:blank');page.set_content(Path('panel.html').read_text(encoding='utf8'));print(page.title(),page.locator('body').inner_text()[:80])
 print(page.evaluate("[typeof receive,document.scripts.length,document.scripts[0]?.textContent.length,typeof send,typeof window.webkit]"));page.wait_for_timeout(200)
 page.evaluate("""receive({cfg:{i:0,lines:[{name:'早班车',points:[{x:30,y:120,n:'家'},{x:30.1,y:120,n:'公司'}],target:{x:30.1,y:120,n:'公司'}},{}]},ride:false,recording:false})""")
 for h in [812,852,932,956]:
  page.set_viewport_size({'width':440,'height':h})
  for t in ['home','settings','system','sounds','routes']:
   page.evaluate("go('"+t+"')")
   box=page.locator('#dock').bounding_box()
   page.evaluate("document.querySelector('main').scrollTop=5000")
   assert page.locator('#dock').bounding_box()==box and box['y']+box['height']<=h+1
   assert page.evaluate("document.querySelector('main').scrollWidth")<=440
 page.evaluate("go('home')");page.set_viewport_size({'width':440,'height':956})
 page.wait_for_timeout(500)
 page.screenshot(path='panel.png')
 assert page.evaluate("!resize(.65)&&size===.48&&!getComputedStyle($('grip')).visibility.includes('visible')")
 page.evaluate("v.liveAvailable=true;c.lines.push({name:'Airport Express Long Route'},{name:'Train'});paint()")
 page.wait_for_timeout(450)
 page.screenshot(path='extras.png')
 assert page.locator('#chips button').count()==2
 page.locator('#chips select').select_option('2')
 assert page.evaluate("c.i===2&&document.querySelector('.moreRoute.current').firstChild.textContent===line().name")
 page.wait_for_timeout(450)
 page.screenshot(path='chosen.png')
 assert page.evaluate("""async()=>{
  const positions=[]
  for(const t of ['settings','home']){
   go(t)
   for(let i=0;i<28;i++){
    await new Promise(requestAnimationFrame)
    positions.push($('dock').getBoundingClientRect().bottom)
   }
  }
  return positions.every(y=>Math.abs(innerHeight-y)<1)
 }""")
 page.evaluate("use(0);window.dockButton=$('dock').querySelector('button');go('settings')")
 assert page.evaluate("dockButton===$('dock').querySelector('button')")
 page.wait_for_timeout(450)
 for width in [320,375,440]:
  page.set_viewport_size({'width':width,'height':956})
  assert page.evaluate("""()=>{
   const groups=[...document.querySelectorAll('#root .soundStage')]
   return groups.length===8&&groups.every(g=>{
    const [title,level,tone,listen,media]=g.querySelectorAll('b,select,button')
    tone.options[tone.selectedIndex].text='已经到站提醒音频测试'.repeat(6)
    const [a,b,c,d,e]=[title,level,tone,listen,media].map(x=>x.getBoundingClientRect())
    return level.getAttribute('aria-label')===title.textContent+'通知级别'&&a.right<=b.left&&a.bottom<=b.bottom&&b.bottom<=c.top&&c.top===d.top&&d.top===e.top&&e.right<=g.getBoundingClientRect().right+1
   })
  }""")
 page.locator('#root .soundStage').first.scroll_into_view_if_needed()
 page.locator('#root .soundStage').first.screenshot(path='stage.png')
 page.locator('select[aria-label$=通知级别]').first.select_option('time')
 assert page.evaluate("line().sensitive.timer&&!c.lines[1].sensitive")
 page.evaluate("testLevel(true)")
 assert page.evaluate("window.last.type==='testLevel'&&window.last.sensitive===true")
 page.evaluate("testLevel(false)")
 assert page.evaluate("window.last.sensitive===false")
 page.evaluate("go('settings')")
 page.locator('#rounds').focus()
 page.keyboard.press('End')
 assert page.evaluate('window.last.cfg.lines[0].rounds')==6
 page.keyboard.press('Home')
 assert page.evaluate('window.last.cfg.lines[0].once')
 assert page.get_by_role('switch',name='多次清醒确认').count()==0
 assert not page.locator('#roundDetails').is_visible()
 page.locator('#rounds').press('ArrowRight')
 assert page.locator('#roundDetails').is_visible()
 assert page.locator('#rounds').is_visible()
 page.evaluate("saveRounds(6);go('system');demoStart()")
 for i in range(6):
  page.locator('main button.go').click()
  assert page.evaluate('demo.done')==i+1
  if i<5:page.evaluate("demoNext('check')")
 assert page.evaluate('demo.stage')=='near'
 page.evaluate("go('settings');demoStart();demoNext('urgent');demoAck()")
 assert page.evaluate('demo.done')==1
 page.evaluate("demoNext('pass')")
 assert page.evaluate("demo.stage")=='pass'
 page.evaluate("go('sounds')")
 page.locator('#wav').set_input_files('signal1-test.wav')
 page.locator('#saveSound').wait_for(timeout=4000)
 page.locator('#title').fill('专用叫醒声')
 assert page.locator('#saveSound').inner_text()=='保存到共享库'
 assert page.locator('#saveSound').evaluate('(b)=>getComputedStyle(b).backgroundColor!==getComputedStyle(b).color')
 page.screenshot(path='import.png')
 page.locator('#saveSound').click()
 assert page.evaluate('window.last.slot')==16
 print('Layout, grip, WAV conversion passed')
 page.evaluate("go('settings')")
 page.set_viewport_size({'width':440,'height':956})
 page.screenshot(path='route.png')
 page.get_by_role('switch',name='提前叫醒').click()
 assert page.locator('#f_tune').count()==0
 page.get_by_role('switch',name='提前叫醒').click()
 assert page.locator('#f_tune').count()==1
 page.get_by_text('系统设置',exact=True).click()
 page.screenshot(path='sys.png')
 page.locator('#f_far').select_option('5')
 assert page.evaluate('window.last.cfg.location.far')==5
 page.evaluate("go('home');go('routes');window.moves=[];window.webkit.messageHandlers.ride.postMessage=m=>{if(m.type==='resize')moves.push(m.size)};void 0")
 for i,delta in enumerate([-42,-45,-45,45,45,45]):
  page.wait_for_timeout(440)
  y=page.locator("#grip").bounding_box()["y"]+12
  page.mouse.move(220,y)
  page.mouse.down()
  page.mouse.move(220,y+delta,steps=8)
  assert page.evaluate('moves.length')==i
  page.mouse.up()
 assert page.evaluate('moves')==[.65,.8,.9,.8,.65,.48]
 page.evaluate("window.webkit.messageHandlers.ride.postMessage=m=>window.last=m;go('system')")
 assert page.evaluate("window.last.type==='focus'&&window.last.dx<.18")
 page.evaluate("go('home');go('settings');go('home')")
 assert page.evaluate("window.last.type==='focus'&&window.last.dx<.18&&size===.48")
 page.evaluate("go('system')")
 page.locator('#f_meters').select_option('200')
 page.locator('#f_seconds').select_option('30')
 page.locator('#f_near').select_option('1500')
 page.locator('#f_fine').select_option('10')
 page.locator('#f_check').select_option('15')
 summary=page.locator('#ruleSummary').inner_text()
 assert all(k in summary for k in ['5 公里','200 米','30 秒','1500 米','10 米','15 秒'])
 page.locator('#ruleSummary').scroll_into_view_if_needed()
 page.screenshot(path='logic.png')
 page.evaluate("go('home')")
 page.locator('#quickTimer').select_option('15')
 page.get_by_text('开始守护',exact=True).click()
 assert page.evaluate("window.last.minutes")==15
 page.evaluate("receive({...v,ride:true,fix:{x:30,y:121,t:Date.now()/1000,v:10},left:1250,eta:4,done:0,rounds:3,message:'已开始守护'})")
 page.evaluate("window.prevButton=document.getElementById('awake');receive({...v,left:1100})")
 assert page.evaluate("window.prevButton===document.getElementById('awake')")
 page.set_viewport_size({'width':440,'height':956});page.screenshot(path='ride.png')
 page.get_by_text('结束行程',exact=True).click()
 assert page.locator('#confirmBox').bounding_box()['y']>=956*.52-1
 page.locator('#confirmBox button').first.click()
 assert page.evaluate("window.last.type")!='stop'
 page.locator('#dock .bad').click()
 page.locator('#askYes').click()
 assert page.evaluate("window.last.type")=='stop'
 page.evaluate("receive({...v,ride:false});edit(0);dropPoint(1);undoDrop()")
 assert page.evaluate('d.points.length')==2
 print('Location summary, four stops, quick timer, stable button, stop protection, undo passed')
 page.evaluate("go('home');use(1)")
 assert page.evaluate("document.querySelectorAll('main').length===2 && $('root').getAnimations().length===1")
 page.evaluate("go('routes');edit(0);go('settings');go('home')")
 page.wait_for_timeout(450)
 assert page.evaluate("receive({...v});document.querySelectorAll('main').length===1 && !$('root').getAnimations().length")
 page.emulate_media(reduced_motion='reduce')
 assert page.evaluate("go('settings');document.querySelectorAll('main').length===1 && !$('root').getAnimations().length")
 assert page.evaluate("resize(.9);window.last.reduce===true")
 print('Route animation, rapid navigation, stationary updates and reduced motion passed')
 page.evaluate("window.events=[];window.webkit.messageHandlers.ride.postMessage=m=>{events.push(m);if(m.type==='dock')window.barState=m};go('home');enableGlassDock()")
 assert page.evaluate("window.barState.mode==='nav'&&window.barState.index===0&&$('dock').offsetHeight===0")
 page.evaluate("window.oldSeq=dockSeq;glassTap(1,dockSeq);glassTap(2,oldSeq)")
 assert page.evaluate("tab==='routes'&&window.barState.index===1")
 page.evaluate("edit(0)")
 assert page.evaluate("window.barState.mode==='hidden'&&$('dock').offsetHeight>0")
 page.evaluate("go('home');receive({...v,ride:true,confirmed:false,passed:false,checkAt:0})")
 assert page.evaluate("window.barState.mode==='ride'&&window.barState.enabled")
 page.evaluate("glassTap(3,dockSeq)")
 assert page.evaluate("events.at(-1).type==='awake'")
 page.evaluate("receive({...v,checkAt:Date.now()/1000+45});glassTap(3,dockSeq)")
 assert page.evaluate("window.barState.mode==='ride'&&!window.barState.enabled")
 page.evaluate("glassTap(4,dockSeq)")
 assert page.evaluate("window.barState.mode==='hidden'&&$('confirmBox').open")
 page.locator('#confirmBox button').first.click()
 page.wait_for_function("window.barState.mode==='ride'")
 assert page.evaluate("!events.some(m=>m.type==='stop')&&events.filter(m=>m.type==='awake').length===1")
 page.evaluate("glassTap(4,dockSeq)")
 page.locator('#askYes').click()
 assert page.evaluate("events.filter(m=>m.type==='stop').length===1")
 print('Glass navigation, edit fallback, tap guards, countdown and stop confirmation passed')
 b.close()


