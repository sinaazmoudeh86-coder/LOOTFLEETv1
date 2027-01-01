# pilot portraits out of the old game's commanders: full colour back, neighbours' scraps off
import os,glob
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from scipy import ndimage
s=open('/tmp/cast.py').read();i=s.index("def fix(k):");j=s.index("for n,row in enumerate(R):");exec(s[i:j])
CUT=dict(juno=[(.9,0,1,1)],ovid=[(.865,.15,1,.62)],lyss=[(0,0,.07,1)],nyx=[(.943,.3,1,1)],sera=[(.865,.36,1,.77)],sy=[(0,0,.125,1),(.865,.66,1,1),(.935,0,1,1)],zaria=[(0,0,.063,1)],pip=[(.81,.73,1,1)])
O='/home/claude/lootfleetv1/img/pilots/';os.makedirs(O,exist_ok=True);tot=0
for f in sorted(glob.glob('/tmp/cmd/commanders/*.png')):
    k=os.path.basename(f)[:-4];im=fix(k);W,H=im.size;a=np.asarray(im).copy()
    for x0,y0,x1,y1 in CUT.get(k,[]):a[int(y0*H):int(y1*H),int(x0*W):int(x1*W),3]=0
    l,n=ndimage.label(a[...,3]>20);sz=ndimage.sum(a[...,3]>20,l,range(1,n+1))
    for c in range(1,n+1):
        if sz[c-1]<40:a[l==c,3]=0
    # dim paintings get a lift, bright ones stay
    m=a[...,3]>200;lum=a[...,:3][m].mean()
    if lum<62:
        r=a[...,:3].astype(float)/255;r=np.clip(r**.9*1.5,0,1.4);a[...,:3]=np.clip(255*(r/(1+r*.28)*1.12),0,255)
    # some paintings were cut out by brightness, so their dark parts are see-through: put a solid body behind them, then lift
    A=a[...,3]/255.;sil=ndimage.binary_closing(A>.34,iterations=max(2,W//160))
    h0,nh=ndimage.label(~sil);hz=ndimage.sum(~sil,h0,range(1,nh+1))
    for q in np.where(hz<W*H*.0012)[0]:sil|=h0==q+1
    sil=ndimage.binary_opening(sil,iterations=max(1,W//300));inner=ndimage.binary_erosion(sil,iterations=3);mA=A[inner].mean()
    if mA<.96:
        base=np.array([20,20,36.]);c=a[...,:3].astype(float)*A[...,None]+base*(1-A[...,None]);lm=c[inner].mean();g=min(1.22,max(1,74/lm));x=c/255*g;c=np.clip(x/(1+.12*np.maximum(0,x-.7))*255,0,255)
        c=np.clip(128+(c-128)*1.06,0,255);sm=np.clip(ndimage.gaussian_filter(sil.astype(float),1.4)*2-.95,0,1);a[...,:3]=np.where((sm>.02)[...,None],c,a[...,:3]);a[...,3]=(np.maximum(A*(1-sm)+sm,A)*255).astype('uint8')
    # soft lower edge, so a cropped figure fades into its card
    h=int(H*.14);ramp=np.ones(H);ramp[-h:]=np.linspace(1,0,h)**.8;a[...,3]=(a[...,3]*ramp[:,None]).astype('uint8')
    im=Image.fromarray(a,'RGBA');im=im.crop(im.getbbox())
    if im.height>520:im.thumbnail((420,520),Image.LANCZOS)
    im.save(O+k+'.webp',quality=84,method=6);tot+=os.path.getsize(O+k+'.webp')
print(tot//1024,'KB')
S=Image.new('RGB',(11*174,3*290),(22,24,46))
for n,f in enumerate(sorted(glob.glob(O+'*.webp'))):
    im=Image.open(f);im.thumbnail((172,286));S.paste(im,(n%11*174,n//11*290),im)
S.save('/tmp/o.jpg',quality=90)
