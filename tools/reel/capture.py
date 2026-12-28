#!/usr/bin/env python3
"""Loot Fleet reel capture: plays a real game run on autopilot with a virtual clock and saves 1080x1920 JPEG frames.
usage: capture.py OUTDIR --ship razor --tier 3 --secs 14 --weap missile:5,arc:4 --seed 7 [--boss]
"""
import argparse,json,os,subprocess,sys,time,random
from playwright.sync_api import sync_playwright
ap=argparse.ArgumentParser();ap.add_argument('out');ap.add_argument('--ship',default='razor');ap.add_argument('--tier',type=int,default=3)
ap.add_argument('--secs',type=float,default=14);ap.add_argument('--weap',default='');ap.add_argument('--warm',type=float,default=4);ap.add_argument('--port',type=int,default=8790)
ap.add_argument('--scene',default='swarm',help='swarm|boss|horde');ap.add_argument('--ups',type=int,default=0);ap.add_argument('--zoom',type=float,default=0.72);ap.add_argument('--cam',default='normal');ap.add_argument('--map',type=int,default=-1);ap.add_argument('--dim',type=float,default=-1,help='backdrop brightness for this clip (the game dims bright worlds for play since 2.11.0; e.g. 0.45 brings an earth-like planet back for scenery-led hooks)');ap.add_argument('--bossat',type=float,default=.1,help='with --scene boss: seconds into the clip when the boss arrives (e.g. 4.5 for a "then the boss shows up" story)');ap.add_argument('--endgame',action='store_true',help='COMBAT LOOK: fully built ship (hangar 10/10, legendary parts, weapon rank 5, level 38, masteries, mods, extra fighters) against big waves; reports oneshot/hugging/around in meta.json');ap.add_argument('--wave',type=int,default=150,help='with --endgame: ships per wave');ap.add_argument('--every',type=float,default=0.9,help='with --endgame: seconds between waves');ap.add_argument('--tall',action='store_true',help='iPhone-shaped picture (888x1920) for tile.py, the phone-frame format');ap.add_argument('--root',default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
a=ap.parse_args();os.makedirs(a.out,exist_ok=True)
ROOT=a.root
src=open(ROOT+'/game.html').read().replace('let G=null;','let G=null;window.__A={S:()=>S,G:()=>G,ng:(...x)=>newGame(...x),pro:()=>{PRO.local=Date.now()+864e5},th:()=>toHangar(),ol:()=>openLevel(),sp:(t,n,r0,r1)=>{const p=G.p;for(let i=0;i<n;i++){const a=Math.random()*6.283,r=r0+Math.random()*(r1-r0);spawn(t,p.x+Math.cos(a)*r,p.y+Math.sin(a)*r)}},sz:z=>setZoom(z,1),tb:()=>drawTB(),pr:()=>renderer.getPixelRatio(),gl:()=>GFX.lv(),dim:v=>{surfMat.uniforms.uDim.value=v},gp:(...x)=>genPart(...x),XM:()=>XM};',1)
if a.endgame:
 src=src.replace('function hitE(e,d,cc){if(e.dead)return;','function hitE(e,d,cc){if(e.dead)return;e.__h=(e.__h||0)+1;',1).replace(' killFx(e);',' (window.__K||(window.__K=[])).push(e.__h||0);killFx(e);',1)
 assert 'e.__h=(e.__h' in src and 'window.__K' in src,'endgame hooks not found in game.html'
tmp=ROOT+'/__reel.html';open(tmp,'w').write(src)
VCLOCK="""(()=>{let t=performance.now(),q=[];const real=performance.now.bind(performance);
performance.now=()=>t;window.requestAnimationFrame=f=>{q.push(f);return q.length};window.cancelAnimationFrame=()=>{};
window.__step=(n,dt)=>{for(let i=0;i<n;i++){t+=dt;const c=q;q=[];for(const f of c){try{f(t)}catch(e){console.error(e)}}}};})();"""
srv=subprocess.Popen([sys.executable,'-m','http.server',str(a.port)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
  ctx=b.new_context(viewport={'width':444 if a.tall else 540,'height':960},device_scale_factor=2,is_mobile=True,has_touch=True)
  ctx.add_init_script(VCLOCK);pg=ctx.new_page();pg.route('**/version.json*',lambda r:r.abort());errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto(f'http://127.0.0.1:{a.port}/__reel.html');
  for _ in range(60):pg.evaluate("()=>__step(3,33.3)");time.sleep(.05)
  pg.evaluate("()=>{const g=document.getElementById('lgGu');g&&g.click()}");pg.evaluate("()=>__step(20,33.3)")
  pg.evaluate("""([sh,cam])=>{const S=__A.S();S.tutDone=1;S.coach=0;S.saveAsk=99;S.nagT=Date.now()+864e5;S.fleet[sh]=S.fleet[sh]||{up:{}};S.fleet[sh].up={hull:8,shd:8,wpn:8,rate:8};S.dps=0;S.ship=sh;S.view=sh;S.lvl=45;S.autoF=1;S.cam=cam;S.mute=1;S.tips=new Proxy({},{get:()=>1});S.gfx='high';__A.pro();__A.th();dispatchEvent(new Event('resize'));
   document.querySelectorAll('#pickS,.ov.modal').forEach(m=>m.classList.add('hide'))}""",[a.ship,a.cam])
  if a.endgame:
   pg.evaluate("""([sh,ws])=>{const S=__A.S();S.fleet[sh].up={hull:10,shd:10,wpn:10,rate:10,eng:10,rea:10,spec:10,bay:10};S.pt={r:{cannon:5},q:[]};for(const k of ws)S.pt.r[k]=5;
    S.inv=[];S.equip={};for(const sl of ['cannon','reactor','armor','thruster','module']){let best=null,bs=-1;for(let i=0;i<60;i++){const it=__A.gp(sl,4,30),v={};for(const[k,x]of it.aff)v[k]=(v[k]||0)+x;const sc=3*(v.dmg||0)+(v.rate||0)+(v.crit||0)+.5*(v.splash||0);if(sc>bs){bs=sc;best=it}}
    if(best.id==null)best.id=S.nid++;S.inv.push(best);S.equip[sl]=best.id}}""",[a.ship,[x.split(':')[0] for x in a.weap.split(',') if x]])
  pg.evaluate("()=>__step(10,33.3)")
  pg.evaluate("([t,mp])=>__A.ng('run',{mi:(mp>=0?mp:Math.min(7,t+1)),tier:t})",[a.tier,a.map]);pg.evaluate("()=>__step(5,33.3)")
  pg.evaluate("([z])=>{__A.sz(z);const G=__A.G();G.p.maxHp*=400;G.p.hp=G.p.maxHp}",[a.zoom])
  if a.dim>0:pg.evaluate("v=>__A.dim(v)",a.dim)
  w=dict(x.split(':') for x in a.weap.split(',') if x)
  pg.evaluate("([w])=>{const G=__A.G();for(const k in w)G.weap[k]=+w[k];const st=document.createElement('style');st.textContent='#dpsW,#zm,#sk,#hpt{display:none!important}';document.head.appendChild(st);try{__A.tb()}catch(_){}}",[w])
  if a.endgame:
   r=pg.evaluate("""()=>{const G=__A.G(),p=G.p,XM=__A.XM(),ks=Object.keys(G.weap);if(ks.length>G.cap)return 'too many weapons: '+ks.length+' > cap '+G.cap;
    G.lvl=38;G.next=1e9;for(const k of ks)if(XM[k])G.mast[k]=1;
    const MD={missile:{mCount:2,mAoe:1},cluster:{clN:2,clAoe:2},arc:{aJump:3,aDmg:2,aRange:2},rail:{rlD:2,rlN:2,rlCd:2},flak:{fkN:3,fkR:2},prism:{prN:2,prD:2},comet:{coB:2,coN:2},cryo:{crR:2,crCd:2},blade:{blN:2,blD:2},ion:{ioN:2,ioD:2,ioR:2}};
    const add=o=>{for(const k in o)G.mod[k]=(G.mod[k]||0)+o[k]};for(const k of ks)if(MD[k])add(MD[k]);if(p.broad)add({bN:2,bD:2});if(p.payload)add({pAoe:2,pCd:2});
    if(p.bay){add({fN:3,fD:3});for(let i=0;i<6;i++)G.fgt.push({x:p.x,y:p.y,vx:0,vy:0,cd:.3,t:null})}try{__A.tb()}catch(_){}return 'ok cap '+G.cap+' fighters '+G.fgt.length}""")
   print('endgame:',r)
   if not r.startswith('ok'):raise SystemExit(r)
  wavejs="([n])=>{const G=__A.G();if(!G||!G.p)return;const p=G.p;for(let i=0;i<n;i++){const u=Math.random(),t=u<.72?'drone':u<.88?'spitter':'lancer',an=Math.random()*6.283,r=460+Math.random()*440;__A.sp(t,1,r,r)}}"
  wf=max(1,round(a.every*30));W0=int(a.warm*30)-24
  heal="const G=__A.G();if(G&&G.p){if(G.p.hp<G.p.maxHp*.9)G.p.hp=G.p.maxHp;if(G.state==='level'){G.pend=1;__A.ol()}}document.querySelectorAll('.tipB,.coach,#toastM,#coachB').forEach(e=>e.remove());"
  for j in range(int(a.warm*30)):
   if a.endgame and j>=W0 and (j-W0)%wf==0:pg.evaluate(wavejs,[a.wave])
   pg.evaluate("()=>{__step(1,33.3);"+heal+"}")
  if a.endgame:
   if a.scene=='boss':pg.evaluate("b=>{const G=__A.G();G.bossT=G.t+b}",a.bossat)
  elif a.scene=='swarm':pg.evaluate("()=>{const G=__A.G();G.swarmT=0.05}")
  elif a.scene=='boss':pg.evaluate("b=>{const G=__A.G();G.bossT=G.t+b;__A.sp('drone',80,260,600)}",a.bossat)
  else:pg.evaluate("()=>{__A.sp('drone',80,260,620);__A.sp('spitter',14,350,650);__A.sp('lancer',8,350,650);__A.sp('brute',5,400,650)}")
  n=int(a.secs*30);hug=[];aro=[];pg.evaluate("()=>{window.__K=[]}")
  for i in range(n):
   if a.endgame and (i+int(a.warm*30)-W0)%wf==0:pg.evaluate(wavejs,[a.wave])
   pg.evaluate("()=>{__step(1,33.3);"+heal+"}")
   if a.endgame:
    h,o=pg.evaluate("()=>{const G=__A.G();if(!G||!G.p)return[0,0];const p=G.p,R=4*p.r;let h=0,o=0;for(const e of G.en){if(e.dead)continue;const d=Math.hypot(e.x-p.x,e.y-p.y);if(d<R+e.r)h++;if(d<900)o++}return[h,o]}");hug.append(h);aro.append(o)
   if not a.endgame and i and i%75==0:pg.evaluate("()=>{const G=__A.G();if(G&&G.en&&G.en.length<90){__A.sp('drone',45,300,620);__A.sp('spitter',8,350,650);__A.sp('lancer',4,350,650)}}")
   pg.screenshot(path=f'{a.out}/f{i:04d}.jpg',type='jpeg',quality=92)
  st=pg.evaluate("()=>{const G=__A.G();return G?{pr:__A.pr(),gfx:__A.gl(),kills:G.kills,lvl:G.lvl,weap:G.weap,state:G.state}:null}")
  if a.endgame:
   K=pg.evaluate("()=>window.__K||[]");st['endgame']={'kills_counted':len(K),'oneshot':round(sum(1 for k in K if k<=1)/max(1,len(K)),3),'hugging_avg':round(sum(hug)/max(1,n),2),'hugging_max':max(hug or [0]),'around_avg':round(sum(aro)/max(1,n),1),'fighters':pg.evaluate("()=>__A.G().fgt.length"),'wave':a.wave,'every':a.every}
  json.dump({'stats':st,'errors':errs[:5],'frames':n},open(a.out+'/meta.json','w'));print(json.dumps(st),errs[:3])
  b.close()
finally:
 srv.terminate();os.path.exists(tmp) and os.remove(tmp)
