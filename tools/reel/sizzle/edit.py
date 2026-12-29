# edit.py FMT OUT : cuts the sizzle on the 120 BPM grid. Full-bleed game footage + headline overlays (Apple allows only in-app footage: no device frame, no other platforms, no prices).
import sys,glob,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
FMT,OUT=sys.argv[1:3];W,H={'phone':(886,1920),'wide':(1920,1080),'ipad':(1200,1600)}[FMT];TR='/home/claude/lootfleetv1'
F=lambda b,s:ImageFont.truetype(f"{TR}/tools/reel/fonts/ChakraPetch-{'Bold' if b else 'SemiBold'}.ttf",int(s))
hx=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5));CY,GO,PK,GR,PU,BL='#3df0ff','#ffc94a','#ff4d6d','#7dff6a','#b58cff','#5aa8ff'
# shot, seconds, headline lines (*accent*), sub line, accent, y centre per format (0..1), align for wide
SH=[('horde',3.5,['ONE SHIP.','*WHOLE FLEETS.*'],'',CY,dict(phone=.75,wide=.74,ipad=.75)),
('auto',2.5,['YOU STEER.','THE *GUNS* DO THE REST'],'',CY,dict(phone=.75,wide=.74,ipad=.75)),
('cards',2.5,['PICK YOUR *UPGRADES*'],'19 weapons, 10 defensive systems',GO,dict(phone=.925,wide=.88,ipad=.92)),
('copilot',2.5,['FLY WITH A','*COPILOT*'],'A second ship fights beside you',PU,dict(phone=.75,wide=.74,ipad=.75)),
('fleet',3.0,['*21 SHIPS*','TO EARN'],'From interceptors to supercarriers',GR,dict(phone=.70,wide=.20,ipad=.72)),
('loot',2.0,['LOOT IN','*10 TIERS*'],'',GO,dict(phone=.17,wide=.20,ipad=.15)),
('galaxy',2.5,['CONQUER THE','*GALAXY*'],'Your systems earn while you are away',BL,dict(phone=.72,wide=.80,ipad=.74)),
('siege',3.5,['BREAK A','*CAPITOL CITY*'],'Three-stage city sieges',PK,dict(phone=.75,wide=.74,ipad=.75)),
('boss',3.5,['THEN THE *BOSS*','SHOWS UP'],'',PK,dict(phone=.75,wide=.74,ipad=.75))]
base=min(W,H*.62) if FMT!='wide' else 1180
def parts(l):return[(p,i%2==1) for i,p in enumerate(l.split('*')) if p]
def layer(lines,sub,acc,yc,left):
    fs=base*(.128 if FMT!='wide' else .098);d=ImageDraw.Draw(Image.new('L',(1,1)));w=lambda l,f:sum(d.textlength(t,font=f) for t,_ in parts(l))
    mw=W*(.92 if FMT!='wide' else .6)
    while max(w(l,F(1,fs)) for l in lines)>mw:fs-=2
    f=F(1,fs);ss=fs*(.40 if FMT!='wide' else .38);fb=F(0,ss)
    while sub and d.textlength(sub,font=fb)>mw:ss-=1;fb=F(0,ss)
    lh=fs*1.06;th=lh*len(lines)+(ss*1.5 if sub else 0);y0=H*yc-th/2
    sc=Image.new('L',(1,H),0)
    for y in range(H):
        k=abs(y-H*yc)/(th/2+H*.075);sc.putpixel((0,y),int(205*max(0,1-k**2.2)) if k<1 else 0)
    if left:
        g=Image.new('L',(W,1));[g.putpixel((x,0),int(255*max(0,min(1,(W*.62-x)/(W*.22))))) for x in range(W)];sc=ImageChops.multiply(sc.resize((W,H)),g.resize((W,H)))
    else:sc=sc.resize((W,H))
    scr=Image.new('RGBA',(W,H),(4,3,16,0));scr.putalpha(sc)
    tx=Image.new('RGBA',(W,H),(0,0,0,0));gl=Image.new('RGBA',(W,H),(0,0,0,0));gd=ImageDraw.Draw(gl);td=ImageDraw.Draw(tx);y=y0;A=hx(acc)
    for l in lines:
        x=W*.04 if left else (W-w(l,f))/2
        for t,h in parts(l):
            if h:gd.text((x,y),t,font=f,fill=A+(190,))
            td.text((x,y),t,font=f,fill=(A if h else (255,255,255))+(255,),stroke_width=max(2,int(fs*.02)),stroke_fill=(6,5,20,255));x+=td.textlength(t,font=f)
        y+=lh
    if sub:x=W*.04 if left else (W-td.textlength(sub,font=fb))/2;td.text((x,y+ss*.12),sub,font=fb,fill=(222,230,255,255),stroke_width=2,stroke_fill=(6,5,20,255))
    g2=gl.filter(ImageFilter.GaussianBlur(fs*.18));g2.alpha_composite(tx);return scr,g2
def end():
    fr=sorted(glob.glob(f'f/{FMT}/horde/*.jpg'))[-1];im=Image.open(fr).convert('RGB').resize((W,H)).filter(ImageFilter.GaussianBlur(26));im=Image.blend(im,Image.new('RGB',(W,H),(6,4,22)),.62).convert('RGBA')
    lg=Image.open(TR+'/logo.webp').convert('RGBA');m=W*.86 if FMT!='wide' else W*.36;r=m/lg.width;lg=lg.resize((int(lg.width*r),int(lg.height*r)),Image.LANCZOS);y=int(H*(.42 if FMT=='wide' else .46)-lg.height/2);im.alpha_composite(lg,((W-lg.width)//2,y))
    d=ImageDraw.Draw(im);f=F(1,base*.075);t='TAKE COMMAND';d.text(((W-d.textlength(t,font=f))/2,y+lg.height+H*.02),t,font=f,fill=hx(CY)+(255,))
    f=F(0,max(22,base*.034));t='Optional in-app purchases. Free account saves progress.';d.text(((W-d.textlength(t,font=f))/2,H*.93),t,font=f,fill=(200,208,240,255));return im.convert('RGB')
T=sum(s[1] for s in SH)+2.0;print('length',T)
ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-stream_loop','-1','-i',TR+'/tools/reel/music.m4a','-map','0:v','-map','1:a','-t',str(T),'-af',f'afade=t=out:st={T-1.0}:d=1.0,volume=.9','-c:v','libx264','-profile:v','high','-level','4.0' if FMT!='ipad' else '4.2','-preset','slow','-crf','17','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
ease=lambda t:1-(1-min(1,max(0,t)))**3
ZM={('phone','fleet'):(1.8,.5,.44)}
def cover(im,key=None):
    if key in ZM:z,fx,fy=ZM[key];w,h=im.width/z,im.height/z;x=im.width*fx-w/2;y=im.height*fy-h/2;im=im.crop((int(x),int(y),int(x+w),int(y+h)))
    r=max(W/im.width,H/im.height);im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS) if abs(r-1)>.002 or im.size!=(W,H) else im;x=(im.width-W)//2;y=(im.height-H)//2;return im.crop((x,y,x+W,y+H))
N=0
for si,(s,dur,ln,sub,acc,yc) in enumerate(SH):
    fr=sorted(glob.glob(f'f/{FMT}/{s}/*.jpg'));n=int(dur*30);off={'cards':10}.get(s,0);left=FMT=='wide' and s in('fleet','loot','galaxy');scr,tx=layer(ln,sub,acc,yc[FMT],left)
    for i in range(n):
        im=cover(Image.open(fr[min(len(fr)-1,i+off)]).convert('RGB'),(FMT,s))
        z=1+.07*(1-ease(i/8))
        if z>1.001:cw,ch=W/z,H/z;im=im.resize((W,H),Image.BILINEAR,box=((W-cw)/2,(H-ch)/2,(W+cw)/2,(H+ch)/2))
        im=im.convert('RGBA');k=ease((i-2)/7);o=1-ease((i-(n-4))/4) if i>=n-4 else 1
        if k>0:
            a=k*o;S2=scr.copy();S2.putalpha(scr.getchannel('A').point(lambda v:int(v*a)));im.alpha_composite(S2)
            t2=tx if a>=1 else tx.copy()
            if a<1:t2.putalpha(tx.getchannel('A').point(lambda v:int(v*a)))
            dy=int((1-k)*H*.03);im.alpha_composite(t2.crop((0,0,W,H-dy)),(0,dy))
        im=im.convert('RGB')
        if si and i<3:im=Image.blend(im,Image.new('RGB',(W,H),(225,240,255)),(.42,.2,.08)[i])
        if N in(20,) :im.save(OUT.rsplit('.',1)[0]+'-first.jpg',quality=92)
        ff.stdin.write(im.tobytes());N+=1
e=end()
for i in range(60):
    z=1+.05*(1-ease(i/14));im=e.resize((W,H),Image.BILINEAR,box=((W-W/z)/2,(H-H/z)/2,(W+W/z)/2,(H+H/z)/2)) if z>1.001 else e
    if i<4:im=Image.blend(im,Image.new('RGB',(W,H),(255,255,255)),(.6,.35,.18,.06)[i])
    ff.stdin.write(im.tobytes())
ff.stdin.close();ff.wait();print(OUT,N+60)
