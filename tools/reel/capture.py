#!/usr/bin/env python3
"""Loot Fleet reel capture: plays a real game run on autopilot with a virtual clock and saves 1080x1920 JPEG frames.
usage: capture.py OUTDIR --ship razor --tier 3 --secs 14 --weap missile:5,arc:4 --seed 7 [--boss]
"""
import argparse,json,os,subprocess,sys,time,random
from playwright.sync_api import sync_playwright
ap=argparse.ArgumentParser();ap.add_argument('out');ap.add_argument('--ship',default='razor');ap.add_argument('--tier',type=int,default=3)
ap.add_argument('--secs',type=float,default=14);ap.add_argument('--weap',default='');ap.add_argument('--warm',type=float,default=4);ap.add_argument('--port',type=int,default=8790)
ap.add_argument('--scene',default='swarm',help='swarm|boss|horde');ap.add_argument('--ups',type=int,default=0);ap.add_argument('--zoom',type=float,default=0.72);ap.add_argument('--cam',default='normal');ap.add_argument('--map',type=int,default=-1);ap.add_argument('--dim',type=float,default=-1,help='backdrop brightness for this clip (the game dims bright worlds for play since 2.11.0; e.g. 0.45 brings an earth-like planet back for scenery-led hooks)');ap.add_argument('--bossat',type=float,default=.1,help='with --scene boss: seconds into the clip when the boss arrives (e.g. 4.5 for a "then the boss shows up" story)');ap.add_argument('--tall',action='store_true',help='iPhone-shaped picture (888x1920) for tile.py, the phone-frame format');ap.add_argument('--root',default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
a=ap.parse_args();os.makedirs(a.out,exist_ok=True)
ROOT=a.root
src=open(ROOT+'/game.html').read().replace('let G=null;','let G=null;window.__A={S:()=>S,G:()=>G,ng:(...x)=>newGame(...x),pro:()=>{PRO.local=Date.now()+864e5},th:()=>toHangar(),ol:()=>openLevel(),sp:(t,n,r0,r1)=>{const p=G.p;for(let i=0;i<n;i++){const a=Math.random()*6.283,r=r0+Math.random()*(r1-r0);spawn(t,p.x+Math.cos(a)*r,p.y+Math.sin(a)*r)}},sz:z=>setZoom(z,1),tb:()=>drawTB(),pr:()=>renderer.getPixelRatio(),gl:()=>GFX.lv(),dim:v=>{surfMat.uniforms.uDim.value=v}};',1)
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
  pg.evaluate("()=>__step(10,33.3)")
  pg.evaluate("([t,mp])=>__A.ng('run',{mi:(mp>=0?mp:Math.min(7,t+1)),tier:t})",[a.tier,a.map]);pg.evaluate("()=>__step(5,33.3)")
  pg.evaluate("([z])=>{__A.sz(z);const G=__A.G();G.p.maxHp*=400;G.p.hp=G.p.maxHp}",[a.zoom])
  if a.dim>0:pg.evaluate("v=>__A.dim(v)",a.dim)
  w=dict(x.split(':') for x in a.weap.split(',') if x)
  pg.evaluate("([w])=>{const G=__A.G();for(const k in w)G.weap[k]=+w[k];const st=document.createElement('style');st.textContent='#dpsW,#zm,#sk,#hpt{display:none!important}';document.head.appendChild(st);try{__A.tb()}catch(_){}}",[w])
  heal="const G=__A.G();if(G&&G.p){if(G.p.hp<G.p.maxHp*.9)G.p.hp=G.p.maxHp;if(G.state==='level'){G.pend=1;__A.ol()}}document.querySelectorAll('.tipB,.coach,#toastM,#coachB').forEach(e=>e.remove());"
  for _ in range(int(a.warm*30)):pg.evaluate("()=>{__step(1,33.3);"+heal+"}")
  if a.scene=='swarm':pg.evaluate("()=>{const G=__A.G();G.swarmT=0.05}")
  elif a.scene=='boss':pg.evaluate("b=>{const G=__A.G();G.bossT=G.t+b;__A.sp('drone',80,260,600)}",a.bossat)
  else:pg.evaluate("()=>{__A.sp('drone',80,260,620);__A.sp('spitter',14,350,650);__A.sp('lancer',8,350,650);__A.sp('brute',5,400,650)}")
  n=int(a.secs*30)
  for i in range(n):
   pg.evaluate("()=>{__step(1,33.3);"+heal+"}")
   if i and i%75==0:pg.evaluate("()=>{const G=__A.G();if(G&&G.en&&G.en.length<90){__A.sp('drone',45,300,620);__A.sp('spitter',8,350,650);__A.sp('lancer',4,350,650)}}")
   pg.screenshot(path=f'{a.out}/f{i:04d}.jpg',type='jpeg',quality=92)
  st=pg.evaluate("()=>{const G=__A.G();return G?{pr:__A.pr(),gfx:__A.gl(),kills:G.kills,lvl:G.lvl,weap:G.weap,state:G.state}:null}")
  json.dump({'stats':st,'errors':errs[:5],'frames':n},open(a.out+'/meta.json','w'));print(json.dumps(st),errs[:3])
  b.close()
finally:
 srv.terminate();os.path.exists(tmp) and os.remove(tmp)
