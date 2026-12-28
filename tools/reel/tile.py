#!/usr/bin/env python3
"""App Store tile format for Reels and Shorts: real gameplay inside a phone frame, with headline beats that tell the story.
usage: tile.py FRAMEDIR OUT.mp4 --story story.json [--small]
story.json: {"accent":"#3df0ff","end":"Search “Loot Fleet” to play free",
  "beats":[{"secs":3.5,"head":["YOU STEER.","THE *GUNS* DO THE REST"],"sub":"One thumb. That is the whole control scheme.","call":"Auto-aim is on"},
           {"secs":2.5,"screen":"cards","head":["PICK AN *UPGRADE*","EVERY LEVEL"],"sub":"...","accent":"#ffc94a"}]}
A beat without "screen" shows the captured clip (capture.py --tall), which carries on where the last clip beat stopped.
A beat with "screen" shows tools/reel/screens/<name>.jpg (or a path). *Stars* mark the accent words. "call" is an optional small
label on the phone's edge. Keep 4 to 6 beats, 12 to 18 seconds: first the hook, then what the feature does, then the payoff.
--small keeps the file under 3.7 MB (HEVC) for the YouTube Studio upload tool."""
import argparse,glob,json,os,random,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE))
ap=argparse.ArgumentParser();ap.add_argument('frames');ap.add_argument('out');ap.add_argument('--story',required=True);ap.add_argument('--small',action='store_true');ap.add_argument('--thumb',default='');a=ap.parse_args()
st=json.load(open(a.story));W,H=1080,1920;SW,SH=640,1384;X0,Y0=(W-SW)//2,452;RAD=58;BZ=15
F=lambda b,s:ImageFont.truetype(f"{HERE}/fonts/ChakraPetch-{'Bold' if b else 'SemiBold'}.ttf",int(s))
tmp=a.out+'.parts';os.makedirs(tmp,exist_ok=True)
hexc=lambda h,al=255:(int(h[1:3],16),int(h[3:5],16),int(h[5:7],16),al)
segs=lambda l:[(p,i%2==1) for i,p in enumerate(l.split('*')) if p]
def bg(acc):
    g=Image.new('RGB',(1,H))
    for y in range(H):t=y/(H-1);g.putpixel((0,y),(int(12*(1-t)+4*t),int(10*(1-t)+3*t),int(38*(1-t)+13*t)))
    im=g.resize((W,H))
    for cx,cy,r,col,al in[(W*.5,H*.08,W*.95,hexc(acc)[:3],105),(W*.95,H*.95,W*.8,(40,60,210),60)]:
        l=Image.new('L',(W//4,H//4),0);ImageDraw.Draw(l).ellipse([(cx-r)/4,(cy-r)/4,(cx+r)/4,(cy+r)/4],fill=al);l=l.filter(ImageFilter.GaussianBlur(r/9)).resize((W,H));im=Image.composite(Image.new('RGB',(W,H),col),im,l)
    d=ImageDraw.Draw(im,'RGBA');R=random.Random(7)
    for _ in range(240):x,y,r=R.randrange(W),R.randrange(H),R.choice([1,1,1,2,2,3]);d.ellipse([x-r,y-r,x+r,y+r],fill=(210,225,255,R.randrange(40,170)))
    return im.convert('RGBA')
def text(im,x,y,parts,f,acc,glow=True):
    if glow and any(h for _,h in parts):
        gl=Image.new('RGBA',im.size,(0,0,0,0));gd=ImageDraw.Draw(gl);xx=x
        for t,h in parts:
            if h:gd.text((xx,y),t,font=f,fill=hexc(acc,170))
            xx+=gd.textlength(t,font=f)
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(f.size*.17)))
    d=ImageDraw.Draw(im)
    for t,h in parts:d.text((x,y),t,font=f,fill=hexc(acc) if h else (255,255,255,255));x+=d.textlength(t,font=f)
def plate(b,acc,path):
    """Everything around the screen: backdrop, headline and phone, with a clear hole where the picture shows."""
    im=bg(acc);d=ImageDraw.Draw(im);fs=100;w=lambda l,f:sum(d.textlength(t,font=f) for t,_ in segs(l))
    while max(w(l,F(1,fs)) for l in b['head'])>W*.9:fs-=2
    f=F(1,fs);y=120 if len(b['head'])>1 else 170
    for l in b['head']:text(im,(W-w(l,f))/2,y,segs(l),f,acc);y+=fs*1.1
    if b.get('sub'):
        ss=42;d=ImageDraw.Draw(im)
        while d.textlength(b['sub'],font=F(0,ss))>W*.9 and ss>32:ss-=1
        d.text(((W-d.textlength(b['sub'],font=F(0,ss)))/2,y+14),b['sub'],font=F(0,ss),fill=(205,215,255,255))
    gl=Image.new('RGBA',(W,H),(0,0,0,0));box=[X0-BZ,Y0-BZ,X0+SW+BZ,Y0+SH+BZ];ImageDraw.Draw(gl).rounded_rectangle(box,radius=RAD+BZ,fill=hexc(acc,135));im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(38)))
    d=ImageDraw.Draw(im);d.rounded_rectangle(box,radius=RAD+BZ,fill=(14,14,24,255),outline=hexc(acc,220),width=4)
    hole=Image.new('L',(W*2,H*2),255);ImageDraw.Draw(hole).rounded_rectangle([X0*2,Y0*2,(X0+SW)*2-1,(Y0+SH)*2-1],radius=RAD*2,fill=0);im.putalpha(Image.composite(im.getchannel('A'),Image.new('L',(W,H),0),hole.resize((W,H),Image.LANCZOS)))
    if b.get('call'):
        fc=F(1,40);d=ImageDraw.Draw(im);tw=d.textlength(b['call'],font=fc);x1=X0+SW+96;x0=x1-tw-68;cy=Y0+int(SH*b.get('cally',.62))
        s=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(s).rounded_rectangle([x0,cy,x1,cy+84],radius=42,fill=(0,0,0,190));im.alpha_composite(s.filter(ImageFilter.GaussianBlur(14)))
        d=ImageDraw.Draw(im);d.rounded_rectangle([x0,cy,x1,cy+84],radius=42,fill=hexc(acc));d.text((x0+34,cy+15),b['call'],font=fc,fill=(5,8,22,255))
    im.save(path)
enc=['-c:v','libx264','-preset','medium','-tune','animation','-crf','17','-maxrate','9M','-bufsize','18M','-profile:v','high','-pix_fmt','yuv420p','-r','30','-video_track_timescale','15360','-an']
pos=0;total=len(glob.glob(a.frames+'/f*.jpg'));L=[];T=0
for i,b in enumerate(st['beats']):
    acc=b.get('accent',st.get('accent','#3df0ff'));p=f'{tmp}/p{i}.png';plate(b,acc,p);n=int(b['secs']*30);o=f'{tmp}/s{i}.mp4'
    if b.get('screen'):
        q=b['screen'] if os.path.exists(b['screen']) else f"{HERE}/screens/{b['screen']}.jpg"
        src=['-loop','1','-framerate','30','-i',q];vf=f"scale={SW*2}:{SH*2}:force_original_aspect_ratio=increase,crop={SW*2}:{SH*2},zoompan=z='1+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih*.45-(ih/zoom*.45)':d=1:s={SW}x{SH}:fps=30"
    else:
        if pos+n>total:raise SystemExit(f'the clip has {total/30:.1f} s; beat {i+1} needs it until {(pos+n)/30:.1f} s')
        src=['-framerate','30','-start_number',str(pos),'-i',a.frames+'/f%04d.jpg'];pos+=n;vf=f'scale={SW}:{SH}:force_original_aspect_ratio=increase:flags=lanczos,crop={SW}:{SH}'
    # each beat arrives with a short rise of the headline plate over the previous look
    subprocess.run(['ffmpeg','-y','-v','error',*src,'-loop','1','-framerate','30','-i',p,'-f','lavfi','-i',f'color=0x05030d:s={W}x{H}:r=30','-filter_complex',f"[0:v]{vf},setsar=1[v];[2:v][v]overlay={X0}:{Y0}[a];[1:v]format=rgba[p];[a][p]overlay=0:0{',fade=t=in:st=0:d=0.2:color=0x0a0826' if i else ''},format=yuv420p",'-frames:v',str(n),*enc,o+'.tmp.mp4'],check=True);os.replace(o+'.tmp.mp4',o);L.append(o);T+=n/30
    if i==0:
        fr=Image.new('RGBA',(W,H),(0,0,0,255));k=sorted(glob.glob(a.frames+'/f*.jpg'))[min(total-1,n//2)] if not b.get('screen') else q
        g=Image.open(k).convert('RGB');r=max(SW/g.width,SH/g.height);g=g.resize((round(g.width*r),round(g.height*r)),Image.LANCZOS).crop((0,0,SW,SH));fr.paste(g,(X0,Y0));fr.alpha_composite(Image.open(p));fr.convert('RGB').save(a.out.rsplit('.',1)[0]+'-cover.jpg',quality=93)
        th=a.thumb or f"{ROOT}/img/fb/{os.path.splitext(os.path.basename(a.out))[0]}.webp";os.makedirs(os.path.dirname(th),exist_ok=True);fr.convert('RGB').resize((540,960),Image.LANCZOS).save(th,'WEBP',quality=76,method=6)
# end card
acc=st.get('accent','#3df0ff');c=bg(acc);d=ImageDraw.Draw(c);lg=Image.open(ROOT+'/logo.webp').convert('RGBA');lg.thumbnail((880,640));c.alpha_composite(lg,((W-lg.width)//2,470));y=470+lg.height+70
for l,s,b in[('Play free in your browser',66,1),('No download. Also on iPhone and Android',44,0)]:
    f=F(b,s);d=ImageDraw.Draw(c);d.text(((W-d.textlength(l,font=f))/2,y),l,font=f,fill=(255,255,255,255) if b else (205,215,255,255));y+=s*1.55
f=F(1,58);t=st.get('end','lootfleet.com');w=d.textlength(t,font=f)+120;y+=40;d.rounded_rectangle([(W-w)/2,y,(W+w)/2,y+124],radius=62,fill=hexc(acc));d.text(((W-w)/2+60,y+24),t,font=f,fill=(5,8,22,255));c.convert('RGB').save(tmp+'/end.png')
o=tmp+'/end.mp4';subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-i',tmp+'/end.png','-vf','format=yuv420p,loop=-1:1,trim=duration=2.6,fade=t=in:st=0:d=0.25:color=0x0a0826',*enc,o],check=True);L.append(o);T+=2.6
open(tmp+'/list.txt','w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in L));T=round(T,2)
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',tmp+'/list.txt','-stream_loop','-1','-i',HERE+'/music.m4a','-map','0:v','-map','1:a','-c:v','copy','-af',f'afade=t=out:st={T-1.2}:d=1.2,volume=.85','-c:a','aac','-b:a','160k','-t',str(T),'-movflags','+faststart',a.out+'.tmp.mp4'],check=True);os.replace(a.out+'.tmp.mp4',a.out);print(a.out,T,'s',os.path.getsize(a.out))
if a.small:
    br=int((3.45e6*8/T-100e3)/1000);s=a.out.rsplit('.',1)[0]+'-small.mp4'
    for ps in (1,2):subprocess.run(['ffmpeg','-y','-v','error','-i',a.out,'-c:v','libx265','-tag:v','hvc1','-preset','medium','-b:v',f'{br}k','-x265-params',f'pass={ps}:stats={tmp}/x265.log:log-level=error','-pix_fmt','yuv420p',*(['-an','-f','null','/dev/null'] if ps==1 else ['-c:a','aac','-b:a','96k','-movflags','+faststart',s])],check=True)
    print(s,os.path.getsize(s))
