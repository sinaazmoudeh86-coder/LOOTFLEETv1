#!/usr/bin/env python3
"""Turn captured frames into a vertical Reel: hook title, kicker caption, end card with CTA.
usage: compose.py FRAMEDIR OUT.mp4 --hook "..." --kicker "..." [--cta "..."]
"""
import argparse,os,subprocess,glob,textwrap
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ap=argparse.ArgumentParser();ap.add_argument('frames');ap.add_argument('out')
ap.add_argument('--hook',required=True);ap.add_argument('--kicker',default='');ap.add_argument('--cta',default='Play free · lootfleet.com')
ap.add_argument('--sub',default='Make a free account to keep your fleet');ap.add_argument('--thumb',default='',help='homepage carousel thumbnail; default <root>/img/fb/<out name>.webp');ap.add_argument('--small',action='store_true',help='fallback only: old 1.65 Mbps cap (~3 MB) if an upload is rejected for size');ap.add_argument('--hq',action='store_true',help='high bitrate (~8 Mbps); use when the upload path accepts files over 4 MB');ap.add_argument('--root',default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
a=ap.parse_args();W,H=1080,1920
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';FM='/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
tmp=a.out+'.parts';os.makedirs(tmp,exist_ok=True)
def textblock(d,txt,y,size,fill,font=FB,width=18,stroke=8):
  f=ImageFont.truetype(font,size)
  for line in textwrap.wrap(txt,width):
    w=d.textlength(line,font=f);d.text(((W-w)/2,y),line,font=f,fill=fill,stroke_width=stroke,stroke_fill=(5,8,20));y+=int(size*1.18)
  return y
# overlay: hook at top for first seconds, kicker lower third later
def overlay(path,top,bottom):
  im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
  if top:
    band=Image.new('RGBA',(W,520),(0,0,0,0));bd=ImageDraw.Draw(band)
    for i in range(520):bd.line([(0,i),(W,i)],fill=(4,6,18,int(200*(1-i/520))))
    im.alpha_composite(band,(0,0));textblock(d,top,170,88,(255,255,255))
  if bottom:
    y=1380;f=ImageFont.truetype(FB,62);lines=textwrap.wrap(bottom,24);h=len(lines)*76+50
    pill=Image.new('RGBA',(W-120,h),(0,0,0,0));ImageDraw.Draw(pill).rounded_rectangle([0,0,W-121,h-1],radius=34,fill=(6,10,26,200),outline=(61,240,255,255),width=4)
    im.alpha_composite(pill,(60,y-25));textblock(d,bottom,y,62,(61,240,255),width=24,stroke=0)
  im.save(path)
overlay(tmp+'/hook.png',a.hook,'');overlay(tmp+'/kick.png','',a.kicker)
# end card from the last frame, blurred
frames=sorted(glob.glob(a.frames+'/f*.jpg'));
# homepage carousel thumbnail (540x960 WebP): a frame from the hook moment with the hook text on it
_th=a.thumb or os.path.join(a.root,'img','fb',os.path.splitext(os.path.basename(a.out))[0]+'.webp');os.makedirs(os.path.dirname(_th),exist_ok=True)
_f=Image.open(frames[min(len(frames)-1,len(frames)//8)]).convert('RGBA').resize((W,H));_f.alpha_composite(Image.open(tmp+'/hook.png').convert('RGBA'))
_f.convert('RGB').resize((540,960),Image.LANCZOS).save(_th,'WEBP',quality=74,method=6);print('thumb',_th)
last=Image.open(frames[-1]).convert('RGB').resize((W,H)).filter(ImageFilter.GaussianBlur(18))
card=Image.alpha_composite(last.convert('RGBA'),Image.new('RGBA',(W,H),(4,6,18,170)));d=ImageDraw.Draw(card)
try:
  lg=Image.open(a.root+'/logo.webp').convert('RGBA');lg.thumbnail((900,520));card.alpha_composite(lg,((W-lg.width)//2,430))
  y=430+lg.height+90
except Exception:y=600;y=textblock(d,'LOOT FLEET',y,130,(255,255,255))
y=textblock(d,'Survive the swarm. Build your fleet. Conquer the galaxy.',y,58,(220,235,255),font=FM,width=26,stroke=0)+70
f=ImageFont.truetype(FB,64);cta=a.cta;w=d.textlength(cta,font=f)+120
d.rounded_rectangle([(W-w)/2,y,(W+w)/2,y+130],radius=65,fill=(61,240,255));d.text(((W-w)/2+60,y+28),cta,font=f,fill=(4,10,24))
textblock(d,a.sub,y+190,50,(255,201,74),font=FM,width=34,stroke=0)
card.convert('RGB').save(tmp+'/end.jpg',quality=94)
n=len(frames);secs=n/30;hook_end=min(3.2,secs*.3);kick_at=max(hook_end+.8,secs*.55)
# Bullet-hell footage (particles, bloom, hundreds of sprites) needs bitrate. Default: ~3.2 Mbps, ~6 MB for 15 s,
# tuned with -preset slow + tune animation so detail survives. --hq: ~8 Mbps for the sharpest result.
# Facebook re-encodes anyway, so a soft upload becomes a blurry reel: never go back to the old 1.65 Mbps cap.
if a.small:enc=['-c:v','libx264','-preset','slow','-tune','animation','-crf','23','-maxrate','1650k','-bufsize','3300k','-pix_fmt','yuv420p','-r','30']
elif a.hq:enc=['-c:v','libx264','-preset','slow','-tune','animation','-crf','17','-maxrate','8M','-bufsize','16M','-profile:v','high','-pix_fmt','yuv420p','-r','30']
else:enc=['-c:v','libx264','-preset','slow','-tune','animation','-crf','20','-maxrate','3200k','-bufsize','6400k','-profile:v','high','-pix_fmt','yuv420p','-r','30']
subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-i',a.frames+'/f%04d.jpg','-loop','1','-framerate','30','-i',tmp+'/hook.png','-loop','1','-framerate','30','-i',tmp+'/kick.png','-filter_complex',
 f"[0:v]scale={W}:{H}[b];[1:v]format=rgba,fade=t=out:st={hook_end-.4:.2f}:d=0.4:alpha=1[h];[2:v]format=rgba,fade=t=in:st={kick_at:.2f}:d=0.3:alpha=1[k];[b][h]overlay=0:0:shortest=1:enable='lte(t,{hook_end:.2f})'[x];[x][k]overlay=0:0:enable='gte(t,{kick_at:.2f})',format=yuv420p",
 *enc,'-t',str(secs),tmp+'/a.mp4.tmp.mp4'],check=True);os.replace(tmp+'/a.mp4.tmp.mp4',tmp+'/a.mp4')
subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-i',tmp+'/end.jpg','-vf','format=yuv420p,loop=-1:1,trim=duration=3,fade=t=in:st=0:d=0.35',*enc,tmp+'/b.mp4.tmp.mp4'],check=True);os.replace(tmp+'/b.mp4.tmp.mp4',tmp+'/b.mp4')
open(tmp+'/list.txt','w').write("file 'a.mp4'\nfile 'b.mp4'\n")
# silent track so platforms treat it as a normal video
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',tmp+'/list.txt','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-c:v','copy','-c:a','aac','-shortest','-movflags','+faststart',a.out+'.tmp.mp4'],check=True)
os.replace(a.out+'.tmp.mp4',a.out);print(a.out,round(secs+3,1),'s')
