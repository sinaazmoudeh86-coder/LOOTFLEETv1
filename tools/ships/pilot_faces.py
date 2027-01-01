# square head shots of the 31 pilots for chat, rankings, the galaxy and the HUD
from PIL import Image,ImageDraw
import os
D='/home/claude/lootfleetv1/img/pilots/';os.makedirs(D+'f',exist_ok=True)
B=dict(ashe=(82,58,46),brann=(78,26,25),corvin=(85,30,27),crane=(85,26,27),dax=(88,66,46),gaskin=(90,35,27),harrow=(80,38,27),iven=(71,36,29),juno=(78,45,29),karo=(77,38,28),kessia=(88,40,27),
kolt=(88,35,28),lyss=(88,68,45),mira=(80,42,31),noor=(60,32,34),nyx=(108,82,50),orik=(70,60,44),ovid=(75,42,31),pip=(75,42,37),rhen=(115,62,44),roxa=(78,38,31),sable=(85,72,46),
sera=(88,45,31),sy=(62,40,31),sylle=(94,42,31),thane=(90,70,46),vespa=(85,45,31),vex=(88,35,29),wren=(88,78,48),xarn=(75,42,31),zaria=(113,78,46))
S=Image.new('RGB',(11*136,3*154),(40,44,80));d=ImageDraw.Draw(S)
for i,k in enumerate(sorted(B)):
    im=Image.open(D+k+'.webp').convert('RGBA');t=im.copy();t.thumbnail((168,275));s=im.width/t.width;x,y,h=[v*s for v in B[k]];y=max(y,h*.86)
    c=Image.new('RGBA',(int(2*h),int(2*h)));c.paste(im,(int(h-x),int(h-y)));c=c.resize((128,128),Image.LANCZOS);
    import numpy as np
    a=np.asarray(c).astype(float);m=a[...,3]>200;L=(a[...,:3]@[.3,.59,.11])[m].mean();g=min(1.75,max(1,98/L))
    if g>1:
        v=a[...,:3]/255;v=v**.88*g;a[...,:3]=np.clip(v/(1+.22*np.maximum(0,v-.6))*255,0,255);c=Image.fromarray(a.astype('uint8'),'RGBA')
    c.save(D+'f/'+k+'.webp',quality=86,method=6)
    S.paste(c,(i%11*136+4,i//11*154+4),c);d.text((i%11*136+6,i//11*154+136),k,fill='white')
S.save('/tmp/o3.jpg',quality=90)
