# sizzle capture: cap.py FMT SHOT [secs]  -> /home/claude/siz/f/FMT/SHOT/f%04d.jpg   real game, virtual clock
import sys,os,json,time,subprocess,socket
from playwright.sync_api import sync_playwright
FMT,SHOT=sys.argv[1:3];SECS=float(sys.argv[3]) if len(sys.argv)>3 else 3
VP={'phone':((443,960),2,True),'wide':((1280,720),1.5,False),'ipad':((800,1067),1.5,True)}[FMT]
ROOT='/home/claude/lootfleetv1';OUT=f'/home/claude/siz/f/{FMT}/{SHOT}';os.makedirs(OUT,exist_ok=True)
for x in os.listdir(OUT):os.remove(f'{OUT}/{x}')
src=open(ROOT+'/game.html').read();assert 'let G=null;' in src
src=src.replace('let G=null;','let G=null;window.__E=c=>eval(c);',1)
tmp=f'{ROOT}/__sz_{os.getpid()}.html';open(tmp,'w').write(src)
s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
V="""(()=>{let t=performance.now(),q=[];performance.now=()=>t;window.requestAnimationFrame=f=>{q.push(f);return q.length};window.cancelAnimationFrame=()=>{};
window.__step=(n,dt)=>{for(let i=0;i<n;i++){t+=dt;const c=q;q=[];for(const f of c){try{f(t)}catch(e){console.error(e)}}}};window.__UID='me-uid'})();"""
srv=subprocess.Popen([sys.executable,'-m','http.server',str(port),'--bind','127.0.0.1'],cwd=ROOT,stdout=-3,stderr=-3);time.sleep(1)
CARR={'hive','slipstream','leviathan','sovereign'}
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
  c=b.new_context(viewport={'width':VP[0][0],'height':VP[0][1]},device_scale_factor=VP[1],is_mobile=VP[2],has_touch=VP[2]);c.add_init_script(V);pg=c.new_page();errs=[]
  pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.route('**/version.json*',lambda r:r.abort())
  pg.route('**/supabase.js',lambda r:r.fulfill(body=open('/home/claude/gfx/rel/mock_supabase.js').read(),content_type='application/javascript'));pg.route('**/*supabase.co/**',lambda r:r.abort())
  pg.goto(f'http://127.0.0.1:{port}/{os.path.basename(tmp)}')
  E=lambda code:pg.evaluate("c=>{try{return __E(c)}catch(e){return 'ERR '+e.stack.slice(0,500)}}",code)
  st=lambda n=1:pg.evaluate("n=>__step(n,33.3)",n)
  for _ in range(60):st(3);time.sleep(.05)
  ship={'horde':'sovereign','auto':'hive','cards':'leviathan','boss':'sovereign','copilot':'leviathan','siege':'sovereign'}.get(SHOT,'sovereign')
  r=E("""(()=>{$('login').classList.add('hide');S.tutDone=1;S.coach=0;S.hintro=1;S.saveAsk=99;S.nagT=Date.now()+864e5;S.lvl=62;S.st.runs=60;S.cr=48250000;S.autoF=1;S.mute=1;S.gfx='high';S.tips=new Proxy({},{get:()=>1});S.dayPop=today();S.dps=0;PRO.local=%s;
   S.camp=Object.fromEntries(MAPS.map(m=>[m.id,3]));for(const k in SHIPS)if(!SHIPS[k].titan&&!SHIPS[k].bm&&!SHIPS[k].pro)S.fleet[k]=S.fleet[k]||{up:{}};
   const sh='%s';S.fleet[sh].up={hull:10,shd:10,wpn:10,rate:10,eng:10,rea:10,spec:10,bay:10};S.ship=S.view=sh;S.copilot=null;if(sh==='leviathan'&&%d){S.fleet.eclipse.up={hull:10,shd:10,wpn:10,rate:10,eng:10,rea:10,spec:10};S.copilot='eclipse'}
   S.inv=[];S.equip={};for(const sl of ['cannon','reactor','armor','thruster','module']){let best=null,bs=-1;for(let i=0;i<60;i++){const it=genPart(sl,4,30),v={};for(const[k,x]of it.aff)v[k]=(v[k]||0)+x;const sc=3*(v.dmg||0)+(v.rate||0)+(v.crit||0);if(sc>bs){bs=sc;best=it}}if(best.id==null)best.id=S.nid++;S.inv.push(best);S.equip[sl]=best.id;for(let r=0;r<9;r++){const x=genPart(sl,r,20+r*6);if(x.id==null)x.id=S.nid++;S.inv.push(x)}}
   S.pt={r:{cannon:5,rail:5,arc:5,missile:5,flak:5,prism:5,comet:5},q:[]};document.querySelectorAll('#pickS,.ov.modal').forEach(m=>m.classList.add('hide'));toHangar();dispatchEvent(new Event('resize'));return Object.keys(SHIPS).filter(k=>S.fleet[k]).join()})()"""%("Date.now()+864e5" if SHOT not in("fleet","loot","galaxy") else "0",ship,int(SHOT=="copilot")));print('setup',r)
  st(20)
  pg.add_style_tag(content='#dps,#dpsShow,#autoB,#spdB,#speedB,#zm,#sk,.fp,#flightP,#planB,#fplan,#gridN,#syncD,#ovdHB,#hpt,#dpsW,.tipB,.coach,#toastM,#coachB,#toast,#chatB,#alertM{display:none!important}')
  WE={'sovereign':['rail','arc','missile','flak','prism','comet'],'hive':['rail','arc','missile','flak'],'leviathan':['rail','arc','missile','flak','prism','comet']}[ship]
  ARM="""(()=>{const p=G.p;G.weap={};for(const k of %s)G.weap[k]=5;G.lvl=38;G.next=1e9;for(const k in G.weap)if(XM[k])G.mast[k]=1;
   const M={missile:{mCount:2,mAoe:1},arc:{aJump:3,aDmg:2,aRange:2},rail:{rlD:2,rlN:2,rlCd:2},flak:{fkN:3,fkR:2},prism:{prN:2,prD:2},comet:{coB:2,coN:2}},add=o=>{for(const k in o)G.mod[k]=(G.mod[k]||0)+o[k]};for(const k in G.weap)if(M[k])add(M[k]);if(p.broad)add({bN:2,bD:2});if(p.payload)add({pAoe:2,pCd:2});
   if(p.bay){add({fN:3,fD:3});for(let i=0;i<6;i++)G.fgt.push({x:p.x,y:p.y,vx:0,vy:0,cd:.3,t:null})}p.maxHp*=400;p.hp=p.maxHp;try{drawTB()}catch(_){}return G.cap+' '+G.fgt.length})()"""%json.dumps(WE)
  WAVE="(()=>{const p=G&&G.p;if(!p)return;for(let i=0;i<%d;i++){const u=Math.random(),t=u<.72?'drone':u<.88?'spitter':'lancer',a=Math.random()*6.283,r=(%d)+Math.random()*440;spawn(t,p.x+Math.cos(a)*r,p.y+Math.sin(a)*r)}})()"
  HEAL="(()=>{if(G&&G.p){if(G.p.hp<G.p.maxHp*.9)G.p.hp=G.p.maxHp;if(G.state==='level'&&!window.__CARD){G.pend=1;openLevel()}}document.querySelectorAll('.tipB,.coach').forEach(e=>e.remove())})()"
  R0=520 if FMT=='wide' else 440
  tick=lambda i:None;warm=60
  if SHOT in('horde','auto','boss','cards','copilot'):
   mp,t={'horde':(3,3),'auto':(0,3),'boss':(5,3),'cards':(8,3),'copilot':(4,3)}[SHOT]
   E("newGame('run',{mi:%d,tier:%d});1"%(mp,t));st(5);E("setZoom(%s,1);1"%({'phone':.72,'wide':.62,'ipad':.72}[FMT]));print('arm',E(ARM))
   wv=lambda i:E(WAVE%(240,R0-40)) if i%21==0 else None
   def tick(i):
    wv(i+3)
    if SHOT=='boss' and i==0:E("G.bossT=G.t+.05;1")
    if SHOT=='boss' and i==4:print(E("(()=>{const b=G.boss;if(!b)return 'noboss';b.max*=6;b.hp=b.max;return b.max})()"))
    if SHOT=='boss' and i==int(SECS*30)-16:E("(()=>{if(G.boss){SRC='cannon';hitE(G.boss,G.boss.hp+1e9,true)}return 1})()")
    if SHOT=='cards':
     if i==12:print('cards',E("(()=>{window.__CARD=1;S.autoF=0;G.pend=1;G.lvl=12;G.weap={rail:5,arc:4,missile:4,flak:3};openLevel();return G.state})()"))
     if i==int(SECS*30)-22:E("(()=>{const b=document.querySelector('#lvM .card,#cards .card,.lvC,.card');if(b)b.click();window.__CARD=0;S.autoF=1;return b?b.className:'none'})()")
  elif SHOT=='arena':
   print(E("newGame('arena',{mi:2,tier:3,arena:1});1"));st(5);E("setZoom(.66,1);1");print('arm',E(ARM));warm=150
  elif SHOT=='siege':
   print('own',E("""(()=>{galInit();AUTH.uid=AUTH.uid||'me-uid';S.gx.own={'-2,5':{t:0,cit:0}};LIVE.on=true;LIVE.ok=true;LIVE.t=Date.now()+9e9;LIVE.rows['-3,5']={tile_id:'-3,5',owner_id:'u-nova',owner_name:'NOVA',power:900,ship:'onyx',citadel_lv:5};
    const n=Date.now(),iso=h=>new Date(n+h*36e5).toISOString();CAP.t=Date.now()+9e9;capApply({cities:[{owner_id:'u-nova',owner_name:'NOVA',tile_id:'-3,5',sys_name:'x',state:'standing',ready_at:iso(-40),up_at:iso(-30),holder_id:null,holder_name:null,taken_at:null,deadline:null,shield_until:iso(-1),siege_until:null,siege_by:null,parts:60}],comps:{},jobs:[],tries:{},breakers:{'u-x':1},ship:null,now:iso(0)});
    const c=capCfg('-3,5');newGame('siege',{mi:c.mi,tier:c.tier,siege:c});return [c.tier,c.mi,c.hp]})()"""));st(5);E("setZoom(%s,1);1"%({'phone':.46,'wide':.42,'ipad':.48}[FMT]));print('arm',E(ARM));warm=30
   E("(()=>{G.p.x=0;G.p.y=520;cam.x=0;cam.z=520;window.__IV=null;return 1})()")
   def tick(i):
    E('(()=>{const k=%f,p=G.p;p.x=-190+k*250;p.y=470-k*190;p.vx=p.vy=0;return 1})()'%min(1,i/(SECS*30)))
    if i%24==0:E(WAVE%(90,R0))
    if i==0:E("(()=>{for(const b of capBasts())b.hp=Math.min(b.hp,b.maxHp*.12||1e4);return 1})()")
    if i==36:E("(()=>{for(const b of capBasts()){SRC='cannon';hitE(b,b.hp+1e9,false)}return 1})()")
    if i==int(SECS*30)-24:E("(()=>{const d=G.en.find(e=>e.cap==='dome');if(d){d.arx=1;hitE(d,d.hp*.9,false)}return 1})()")
  elif SHOT=='fleet':
   E("(()=>{S.tab='fleet';renderMenu();%s return 1})()"%("document.body.classList.remove('shMax');document.body.classList.add('shMin');dispatchEvent(new Event('resize'));" if FMT!='wide' else ''));seq=['mantis','aegis','nemesis','eclipse','slipstream','leviathan','sovereign']
   seq=[x for x in seq if x in r.split(',')];per=max(1,int(SECS*30/len(seq)));warm=20
   def tick(i):
    if i%per==0 and i//per<len(seq):E("(()=>{S.view='%s';renderMenu();return 1})()"%seq[i//per])
  elif SHOT=='loot':
   E("(()=>{S.tab='load';renderMenu();return 1})()");st(5);E("(()=>{const b=[...document.querySelectorAll('button,[role=tab]')].find(b=>b.offsetParent&&b.textContent.trim()==='Inventory');if(b)b.click();return !!b})()");warm=20
   def tick(i):E("(()=>{const p=$('panel');p.scrollTop=%f;return 1})()"%(max(0,i-14)*(5 if FMT!='wide' else 6)))
  elif SHOT=='galaxy':
   print(E("""(()=>{galInit();AUTH.uid=AUTH.uid||'me-uid';S.gx.own={};const c=TBY['-3,5'];const st=new Set([c]);for(let k=0;k<2;k++)for(const a of[...st])for(const b of nbrs(a))if(b&&b.type!=='cit')st.add(b);const near=[...st];for(const t of near)S.gx.own[t.id]={t:Date.now(),cit:t===c?5:(Math.random()<.3?3:1)};LIVE.on=true;LIVE.ok=true;LIVE.t=Date.now()+9e9;S.gx.v++;S.tab='gal';document.body.classList.add('shMin');renderMenu();galFocus('-3,5');galSel=null;renderMenu();return [near.length,Object.keys(GV).join(),GV.dist]})()"""));warm=20
   E("(()=>{GV.dist=GV.tdist=560;return 1})()")
   def tick(i):E("(()=>{GV.dist=GV.tdist=%f;GV.yaw+=.006;GV.tyaw=GV.yaw;if('rot' in GV)GV.rot+=.006;return 1})()"%(520+i*11))
  if SHOT in('horde','auto','boss','cards','copilot'):
   for j in range(warm):
    if j>=warm-30 and (j-(warm-30))%21==0:E(WAVE%(240,R0-40))
    st();E(HEAL)
  else:
   for j in range(warm):st();E(HEAL) if SHOT in('arena','siege') else None
  n=int(SECS*30);t0=time.time()
  for i in range(n):
   tick(i);st();
   if SHOT not in('fleet','loot','galaxy'):E(HEAL)
   if SHOT in('fleet','loot','galaxy'):E("(()=>{document.querySelectorAll('.nsH').forEach(b=>b.parentElement.style.display='none');document.querySelectorAll('button,a').forEach(b=>{if(/^\\W*(GO )?PRO/i.test(b.textContent.trim())&&b.textContent.length<60)b.style.visibility='hidden'});document.querySelectorAll('body *').forEach(e=>{if(e.children.length<2&&/^Offline/.test(e.textContent.trim()))e.style.visibility='hidden'});return 1})()")
   pg.screenshot(path=f'{OUT}/f{i:04d}.jpg',type='jpeg',quality=93)
  print(FMT,SHOT,n,'frames',round((time.time()-t0)/n,2),'s/frame',errs[:3]);b.close()
finally:
 srv.terminate();os.path.exists(tmp) and os.remove(tmp)
