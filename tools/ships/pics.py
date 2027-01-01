# site and pop-up pictures out of the hero renders
import json,math,os,re,sys
from PIL import Image,ImageDraw,ImageFilter,ImageChops,ImageFont
import numpy as np
H='/home/claude/gfx/ships/hero/';R='/home/claude/lootfleetv1/img/'
ns={};src=open('/home/claude/gfx/ships/hero.py').read();i=src.index('COL=');exec("import re\n"+src[i:src.index('os.makedirs')],ns);COL=ns['COL']
def lay(k):
    """ship with its engine light, RGBA 1200x828, plus a light layer to add"""
    a=Image.open(H+k+'.png').convert('RGBA');W,Hh=a.size;L=np.zeros((Hh,W,3),np.float32);yy,xx=np.mgrid[0:Hh,0:W].astype(np.float32);c=np.array(COL[k])*.8+.12
    for p,q in json.load(open(H+k+'.json')):
        x0,y0,x1,y1=p[0]*W,(1-p[1])*Hh,q[0]*W,(1-q[1])*Hh;dx,dy=x1-x0,y1-y0;n=math.hypot(dx,dy);ux,uy=dx/n,dy/n
        t=(xx-x0)*ux+(yy-y0)*uy;d=abs((xx-x0)*uy-(yy-y0)*ux);ln=n*1.0;r=n*.16*np.clip(1-t/ln,0.02,1)
        core=np.exp(-(d/(r*.5))**2)*np.clip(t/8,0,1)*np.clip(1-t/ln,0,1)**1.2;hal=np.exp(-((xx-x0-ux*n*.2)**2+(yy-y0-uy*n*.2)**2)/(n*.34)**2)
        L+=core[...,None]*(c*1.5+.35)+hal[...,None]*c*.5
    # the neon itself, and its bloom
    g=Image.open(H+k+'_n.png').convert('L');M=np.asarray(g).astype(np.float32)/255;b=lambda r:np.asarray(g.filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
    cc=c/c.max();A=np.asarray(a).astype(np.float32)/255;A[...,:3]=A[...,:3]*(1-M[...,None])+M[...,None]*(cc*.72+.28);a=Image.fromarray((np.clip(A,0,1)*255).astype('uint8'),'RGBA')
    N=(b(4)*.75+b(14)*1.5+b(40)*1.1)[...,None]*cc
    return a,L+N*2
def scene(k,size,glow=1,zoom=1,stars=1,bg=None):
    W,Hh=size;yy,xx=np.mgrid[0:Hh,0:W].astype(np.float32);c=np.array(COL[k]);rr=np.hypot((xx-W*.5)/(W*.6),(yy-Hh*.55)/(Hh*.62));v=np.clip(1-rr,0,1)**1.6
    B=np.array([.022,.027,.055])[None,None]+v[...,None]*(c*.17+.035)*glow
    if stars:
        rng=np.random.default_rng(sum(map(ord,k)));
        for _ in range(int(W*Hh/2600)):x,y=rng.integers(0,W),rng.integers(0,Hh);B[y,x]+=rng.random()**3*.8
    a,L=lay(k);s=min(W/1200,Hh/828)*zoom;w,h=int(1200*s),int(828*s);a=a.resize((w,h),Image.LANCZOS);Lm=Image.fromarray((np.clip(L/2.2,0,1)*255).astype('uint8')).resize((w,h),Image.LANCZOS);L=np.asarray(Lm).astype(np.float32)/255*2.2
    im=Image.new('RGBA',(W,Hh));ox,oy=(W-w)//2,(Hh-h)//2;im.paste(a,(ox,oy));A=np.asarray(im).astype(np.float32)/255;LL=np.zeros((Hh,W,3),np.float32)
    y0,x0=max(0,oy),max(0,ox);y1,x1=min(Hh,oy+h),min(W,ox+w);LL[y0:y1,x0:x1]=L[y0-oy:y1-oy,x0-ox:x1-ox]
    al=A[...,3:];O=(B+LL)*(1-al)+A[...,:3]*al*1.06+LL*.5*al
    return Image.fromarray((np.clip(O,0,1)*255).astype('uint8'))
if __name__=='__main__':
    for k in COL:
        if k[:2]=='x_' or k=='nightshade':continue
        scene(k,(720,497)).save(R+f'ship-{k}.webp',quality=82,method=6)
    for k in('aurelion','nyxara','omnarch'):scene('x_'+k,(960,702),1.5).save(R+f'dc/titan-{k}.jpg',quality=86)
    # the whole fleet in one picture
    def line(ks,out,size=(1280,720)):
        W,Hh=size;B=np.asarray(scene('sovereign',size,zoom=.01)).astype(np.float32)/255
        im=Image.fromarray((B*255).astype('uint8'))
        for k,x,y,s in ks:
            a,L=lay(k);w,h=int(1200*s),int(828*s);a=a.resize((w,h),Image.LANCZOS);Lm=Image.fromarray((np.clip(L,0,1)*255).astype('uint8')).resize((w,h));p=(int(x-w/2),int(y-h/2));t=Image.new('RGB',size);t.paste(Lm,p);im=ImageChops.add(im,t);im.paste(a,p,a);im=ImageChops.add(im,t.point(lambda v:v//2))
        im.save(out,quality=87)
    line([('razor',110,640,.17),('mantis',265,560,.2),('tempest',190,400,.3),('bastion',420,250,.38),('hive',330,90,.3),('leviathan',960,160,.52),('eclipse',1060,520,.58),('sovereign',640,430,.74)],R+'dc/ships-226.jpg')
    line([('x_aurelion',330,230,.58),('x_nyxara',950,220,.58),('x_omnarch',640,490,.74)],R+'dc/titans-226.jpg')

    from importlib.util import spec_from_file_location
    t=open('/home/claude/gfx/rel/mk_bm_img.py').read();i=t.index('def goo(');ns2={'Image':Image,'ImageDraw':ImageDraw};exec(t[i:t.index('with Game(')],ns2)
    for i,(k,n) in enumerate((('nightshade','nightshade'),('x_hemlock','hemlock'),('x_basilisk','basilisk'))):
        im=scene(k,(1200,1200),1.6,stars=0);gs=ns2['goo'](1200,150,i);gl=gs.filter(ImageFilter.GaussianBlur(12));im.paste(gl,(0,0),gl);im.paste(gs,(0,0),gs);im.save(R+f'bm-{n}.jpg',quality=88)
