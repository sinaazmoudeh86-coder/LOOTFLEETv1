from PIL import Image,ImageDraw,ImageFilter,ImageFont
import random
D='/home/claude/lootfleetv1/img/';W,H=1280,720
def H2(h):return tuple(int(h[i:i+2],16) for i in(1,3,5))
def bg(seed,a=(9,12,40),b=(3,3,12)):
    im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H;d.line([(0,y),(W,y)],fill=tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3)))
    r=random.Random(seed)
    for _ in range(240):
        x,y=r.random()*W,r.random()*H;c=r.randint(60,200);q=r.choice([.6,.8,1.3]);d.ellipse([x-q,y-q,x+q,y+q],fill=(c,c,min(255,c+40)))
    return im
def glow(im,cx,cy,rx,ry,col,al):
    g=Image.new('L',(W//4,H//4),0);ImageDraw.Draw(g).ellipse([(cx-rx)/4,(cy-ry)/4,(cx+rx)/4,(cy+ry)/4],fill=int(al*255));g=g.filter(ImageFilter.GaussianBlur(28)).resize((W,H));im.paste(Image.new('RGB',(W,H),col),(0,0),g)
def put(im,n,cx,bot,h,fade=.16):
    p=Image.open(D+f'pilots/{n}.webp').convert('RGBA');p=p.resize((int(p.width*h/p.height),h),Image.LANCZOS)
    im.paste(p,(int(cx-p.width/2),int(bot-h)),p)
im=bg(3)
L=[('zaria',150,560,'#ff3d8b'),('kolt',1130,560,'#ffd34a'),('roxa',345,620,'#ff9a3d'),('nyx',935,620,'#b06bff')]
for n,x,h,c in L:glow(im,x,330,150,240,H2(c),.42)
glow(im,640,330,240,330,(70,190,255),.7)
for n,x,h,c in L:put(im,n,x,735,h)
put(im,'_box',640,712,690)
v=Image.new('L',(1,H),0)
for y in range(H):v.putpixel((0,y),int(max(0,(y-560)/160)*235))
im.paste(Image.new('RGB',(W,H),(6,5,18)),(0,0),v.resize((W,H)))
put(im,'_box',640,712,690);im.save(D+'dc/pilots-227.jpg',quality=86)
import re
src=open('/home/claude/lootfleetv1/src/game.src.html').read();C=re.search(r"RCOL=\[([^\]]+)\]",src).group(1).replace("'","").split(',');N=re.search(r"RAR=\[([^\]]+)\]",src).group(1).replace("'","").split(',')
im=bg(8);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
pick=[(0,'gaskin'),(2,'sable'),(4,'dax'),(6,'rhen'),(9,'orik')];x=34
for i,(r,n) in enumerate(pick):
    w=190+i*17;h=int(w*1.56);y=(H-h)//2+6;c=H2(C[r]);glow(im,x+w/2,y+h/2,w*.62,h*.56,c,.34+.09*i)
    card=Image.new('RGBA',(w,h),(10,10,28,255));g=Image.new('L',(w,h),0);ImageDraw.Draw(g).ellipse([0,0,w,h*.8],fill=150);card.paste(Image.new('RGBA',(w,h),c+(255,)),(0,0),g.filter(ImageFilter.GaussianBlur(34)))
    p=Image.open(D+f'pilots/{n}.webp').convert('RGBA');k=w/p.width;p=p.resize((w,int(p.height*k)),Image.LANCZOS);card.paste(p,(0,8),p)
    s=Image.new('L',(1,h),0)
    for q in range(h):s.putpixel((0,q),int(min(1,max(0,(q-h*.66)/(h*.2)))*240))
    card.paste(Image.new('RGBA',(w,h),(6,5,18,255)),(0,0),s.resize((w,h)))
    d=ImageDraw.Draw(card);d.text((w/2,h-32),N[r],font=f,fill=c,anchor='mm')
    m=Image.new('L',(w,h),0);ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],18,fill=255);im.paste(card,(x,y),m);ImageDraw.Draw(im).rounded_rectangle([x,y,x+w-1,y+h-1],18,outline=c,width=4);x+=w+21
im.save(D+'dc/pilots-rar.jpg',quality=86);print(C,N,x)
