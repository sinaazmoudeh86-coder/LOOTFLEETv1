# What the later ships wear on top of the plain hull: gold, arches, haloes, feathers, windows, more guns.
from kit import *
from mathutils import Vector
LUX={};BIG={'nemesis','eclipse','sovereign','leviathan','x_aurelion','x_nyxara','x_omnarch','x_hemlock','x_basilisk'}
def lux(f):LUX[f.__name__]=f;return f
D=math.radians
def arc(x,y,z,Ra,Rb,a0,a1,w,t,m='Hull',plane='v',rake=0,n=None,taper=0,mirror=False,rise=0,lean=0):
    """a curved beam. plane 'v': an arch over the hull (angle from straight up); 'h': a crescent lying flat (angle from the bow)"""
    n=n or max(6,int(abs(a1-a0)/9));vs=[];fs=[]
    for i in range(n+1):
        q=i/n;a=D(a0+(a1-a0)*q);e=abs(2*q-1);k=1-taper*e**2;c,s=math.cos(a),math.sin(a);W=w*k/2;T=t*k/2
        for dw,dt in((-W,-T),(W,-T),(W,T),(-W,T)):
            if plane=='v':vs.append((x+dw-rake*e*e-lean*c*(Ra+dt),y+c*(Ra+dt),z+s*(Rb+dt)))
            else:vs.append((x+c*(Ra+dt),y+dw+rise*e*e,z+s*(Rb+dt)))
    for i in range(n):
        for j in range(4):k=(j+1)%4;fs.append((i*4+j,i*4+k,(i+1)*4+k,(i+1)*4+j))
    fs+=[(0,1,2,3),tuple(reversed(range(n*4,n*4+4)))];return obj(vs,fs,m,'arc',mirror)
def arch(x,y,Ry,Rz,a=100,w=.07,t=.05,rake=0,m='Armor'):
    """an arch with a neon line along its crown and gold feet"""
    arc(x,y,0,Ry,Rz,-a,a,w,t,m,rake=rake,taper=.25);arc(x,y,0,Ry+t*.52,Rz+t*.52,-a*.86,a*.86,w*.34,t*.3,'Circuit',rake=rake*.74)
    arc(x+w*.5,y,0,Ry,Rz,-a*.98,a*.98,w*.22,t*1.25,'Trim',rake=rake,taper=.2)
def crescent(x,y,R,a,w=.05,t=.09,m='Trim',sq=1,rise=0,neon=True):
    arc(x,y,0,R,R*sq,-a,a,w,t,m,'h',taper=.75,rise=rise)
    if neon:arc(x,y+w*.5,0,R,R*sq,-a*.9,a*.9,w*.35,t*.3,'Circuit','h',rise=rise*.81)
LN=.6
def halo(x,y,R,w=.05,t=.06,rays=0,m='Trim',sq=1):
    """a standing ring behind the bridge"""
    arc(x,y,0,R,R*sq,-180,180,w,t,m,n=40,lean=LN);arc(x,y,0,R-t*.62,(R-t*.62)*sq,-180,180,w*.5,t*.3,'Circuit',n=40,lean=LN)
    for i in range(rays):
        a=-90+180*i/(rays-1);c,s=math.cos(D(a)),math.sin(D(a));L=R*(.55 if i%2 else .85)
        o=-LN*c*R;vs=[(x+o+w*.3,y+c*R-s*.03,s*R+c*.03),(x+o+w*.3,y+c*R+s*.03,s*R-c*.03),(x+o-w*.5,y+c*R,s*R),(x-LN*c*(R+L)-L*.25,y+c*(R+L),s*(R+L))];obj(vs,[(0,1,2),(0,1,3),(1,2,3),(2,0,3)],m,'ray')
def ray(o,d,far):
    """distance to the hull from o along d, or None"""
    bpy.context.view_layer.update();h=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(V(*o)),Vector(V(*d)),distance=far)
    return (h[1]-Vector(V(*o))).length if h[0] else None
def windows(x0,x1,y,z,n,s=.012,rows=1,mirror=True,dy=.035,snap=True):
    P=[]
    for r in range(rows):
        for i in range(n):
            x=x0+(x1-x0)*i/(n-1);keep=R.random()<.84;zz=z;yy=y+r*dy
            if snap:
                t=ray((x,yy,z+.22),(0,0,-1),.5)
                if t is None:continue
                zz=z+.22-t+.001
            if keep:P.append((x,yy,zz))
    for x,yy,zz in P:box(x,yy,zz,s*1.9,s*.9,.014,'Circuit',mirror)
def spire(x,y,z,h,s=1,m='Armor',mirror=True):
    wing([[x+.1*s,x-.14*s,y,z,.035*s,(0,1)],[x+.02*s,x-.15*s,y+h*.55,z,.02*s,(0,1)],[x-.12*s,x-.16*s,y+h,z,.003,(0,1)]],m,mirror and abs(z)>.001)
    for k in(1,-1):tube([(x+.0*s,y+.02,z+k*.034*s),(x-.05*s,y+h*.55,z+k*.021*s),(x-.13*s,y+h*.95,z+k*.005)],.007*s,mirror and abs(z)>.001)
def feather(x,y,z,dx,dy,dz,c,m='Armor',edge=True):
    """a long blade: root chord c, from (x,y,z) out to +dx,dy,dz"""
    c*=min(2.4,max(1,.72*math.hypot(dx,dz)/abs(dz)));st=[[x+c*.5,x-c*.5,y,z,.028],[x+dx*.45+c*.42,x+dx*.45-c*.35,y+dy*.45,z+dz*.55,.018],[x+dx+.01,x+dx-.02,y+dy,z+dz,.003]];wing(st,m)
    if edge:tube([(q[0]+.004,q[2],q[3]) for q in st],.0105)
def nacelle(x,y,z,l,r,m='Armor'):
    wing([[x+l*.12,x-l*.34,y,max(.05,z-.45),.035],[x+l*.05,x-l*.34,y,z,.03]],'Hull')
    loft([[x+l*.5,y,z,r*.15,r*.15],[x+l*.36,y,z,r*.8,r*.8],[x-l*.3,y,z,r,r],[x-l*.5,y,z,r*.8,r*.8]],m,'fuse',True);lathe([(x+l*.2,r*1.06),(x+l*.17,r*1.09),(x+l*.12,r*1.09),(x+l*.09,r*1.06)],y,z,'Trim',16,True,False);lathe([(x-l*.1,r*1.05),(x-l*.11,r*1.08),(x-l*.13,r*1.08),(x-l*.14,r*1.05)],y,z,'Circuit',16,True,False);engine(x-l*.5-.1,y,z,r*.85,.24)
def guns(l,s):
    """turrets, each set down on whatever plating is under it; none where there is nothing to stand on"""
    P=[]
    for x,y,z in l:
        t=ray((x,y+.3,z),(0,-1,0),.75)
        if t is not None:P.append((x,y+.3-t-.008,z))
    for x,y,z in P:turret(x,y,z,s)
def citadel(x,y,z,s=1,n=3):
    """stepped tower with lit decks"""
    for i in range(n):
        k=1-.24*i;yy=y+i*.1*s;loft([[x+.24*s*k,yy,z,.06*s*k,.03*s],[x+.14*s*k,yy+.045*s,z,.13*s*k,.055*s],[x-.2*s*k,yy+.05*s,z,.14*s*k,.06*s],[x-.32*s*k,yy+.03*s,z,.08*s*k,.04*s]],'Armor' if i%2==0 else 'Hull','slab',abs(z)>.001)
        for q in((1,-1) if abs(z)>.001 else (1,)):windows(x-.2*s*k,x+.12*s*k,yy+.055*s,z*1+q*.139*s*k,max(4,int(7*k)),.009*s,mirror=abs(z)>.001,snap=False)
    box(x-.1*s,y+(n*.1+.1)*s,z,.014,.24*s,.014,'Trim',abs(z)>.001)
def bowblade(x0,x1,y,h,m='Trim'):wing([[x0,x0-.16,y,0,.012,(0,1)],[x1+.25,x1,y+h,0,.022,(0,1)]],m,False)

@lux
def shard():
    crescent(-.15,.14,.62,50,.03,.05);guns([(.0,.2,.1)],.6);windows(-.9,.1,.11,.252,10)
@lux
def reaper():
    for x in(-.2,-.55,-.9):arch(x,.02,.27,.36,62,.05,.035,.12)
    spire(-1.1,.16,0,.5,1.2);windows(-1.2,-.1,.05,.262,12)
@lux
def onyx():
    crescent(.28,.1,1.16,58,.06,.13,sq=.98,rise=-.05);guns([(.05,.22,.72),(-.5,.22,.7)],.7);guns([(.95,.22,0)],.8)
    wing([[-.65,-1.3,.08,.5,.06],[-1.2,-1.7,.14,.98,.035],[-2.0,-2.12,.1,1.16,.004]],'Hull');wing([[-1.0,-1.14,.12,.72,.02],[-1.62,-1.74,.13,1.06,.014]],'Paint')
    spire(-.95,.2,.28,.52,1.2);windows(-.9,1.0,.16,.575,16)
@lux
def tempest():
    loft([[1.15,.17,.19,.03,.03],[.95,.18,.19,.055,.05],[.0,.19,.2,.06,.055],[-.2,.18,.2,.03,.03]],'Hull','slab',True);gun(1.0,.19,.19,1.25,.03)
    for q in(1.35,1.65,1.95):lathe([(q,.034),(q-.02,.05),(q-.05,.05),(q-.07,.034)],.19,.19,'Trim',12,True,False)
    nacelle(-.35,-.02,.98,1.2,.1);wing([[.0,-.7,-.02,.5,.05],[-.1,-.7,-.02,.95,.04]],'Hull');guns([(.0,.09,.98),(-.45,.09,.98)],.7)
    for x in(-.25,-.95):arch(x,.0,.36,.52,58,.07,.05,.1)
    spire(-1.15,.2,0,.72,1.5);spire(-1.2,.14,.3,.5,1.1);windows(-1.2,1.0,.06,.345,22,rows=1);crescent(.9,.0,.62,48,.04,.08)
@lux
def revenant():
    for x in(.15,-.35,-.85):arch(x,.02,.34,.4,64,.07,.045,.12)
    for s,x0 in((1,.9),(-1,-.35)):pass
    feather(-.7,.02,.3,-1.1,.18,.95,.5);feather(-.95,-.04,.28,-1.0,-.1,.62,.4,'Hull');spire(-.75,.2,.16,.62,1.3);spire(-1.05,.2,0,.8,1.5)
    windows(-1.1,1.3,.05,.298,22);guns([(.2,.16,1.0),(.45,.06,.62)],.75);crescent(1.05,-.01,.55,52,.04,.07)
@lux
def sabre():
    st=curve([[.35,-.15,.1,.2,.03],[.15,-.25,.2,.55,.022],[-.3,-.6,.27,.92,.015],[-.95,-1.1,.27,1.12,.009],[-1.7,-1.72,.2,1.1,.002]],3)
    wing(st,'Trim');tube([(q[0]+.004,q[2],q[3]) for q in st],.011)
    wing([[-.3,-1.15,.2,0,.035,(0,1)],[-.85,-1.4,.62,0,.02,(0,1)],[-1.5,-1.65,1.0,0,.004,(0,1)]],'Armor',False);tube([(-.3,.22,0),(-.85,.63,0),(-1.5,1.0,0)],.012,False)
    for x in(.15,-.3):arch(x,.03,.27,.3,60,.05,.035,.1)
    windows(-1.1,.5,.04,.238,18);guns([(-.55,.17,.2),(-.9,.16,.18)],.6);feather(-.95,-.05,.2,-1.0,-.28,.72,.38,'Hull')
@lux
def bastion():
    citadel(-.2,.3,.0,1.5,3);citadel(.45,.16,.33,.9,3);citadel(-.95,.16,.3,.9,3)
    for x in(.98,-.55):arch(x,.0,.43,.62,82,.11,.075,.16)
    wing([[1.9,1.5,.02,.55,.1],[1.95,1.45,.02,.98,.08],[1.75,1.35,.02,1.12,.02]],'Armor');tube([(1.9,.03,.55),(1.95,.03,.98),(1.77,.03,1.11)],.016);bowblade(2.05,1.45,.05,.3)
    guns([(1.35,.28,.42),(1.35,.28,.75)],1.0);nacelle(-1.15,-.02,.98,.85,.13);windows(-1.3,1.1,-.06,.44,24,rows=2);spire(-1.35,.18,0,.8,1.7)
@lux
def warlock():
    x0=-.15
    arc(x0,.0,0,1.12,1.12,26,334,.06,.06,'Trim','h',n=46);arc(x0,.035,0,1.12,1.12,28,332,.02,.022,'Circuit','h',n=46)
    for i in range(1,12):
        a=D(30*i);c,s=math.cos(a),math.sin(a)
        if abs(c)>.95 and c>0:continue
        vs=[(x0+c*1.1-s*.06,.0,s*1.1+c*.06),(x0+c*1.1+s*.06,.0,s*1.1-c*.06),(x0+c*1.1,.07,s*1.1),(x0+c*1.1,-.07,s*1.1),(x0+c*(1.42 if i%2 else 1.26),.0,s*(1.42 if i%2 else 1.26))]
        obj(vs,[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(0,1,2),(0,1,3)],'Armor' if i%2 else 'Trim','thorn')
        if i<7:box(x0+c*.98,.0,s*.98,.26 if abs(c)>.5 else .05,.05,.05 if abs(c)>.5 else .26,'Hull',s>.01)
    for h,R_ in((.5,.2),):halo(-.62,.46,.26,.045,.05,7)
    spire(-.95,.18,.15,.6,1.2);windows(-1.1,.5,.04,.24,18);guns([(-.35,.1,.82),(.0,.1,.8)],.65)
@lux
def hive():
    for x in(1.1,.35,-.4):arch(x,.02,.44,.56,80,.085,.06,.2)
    citadel(-.95,.2,.42,1.25,3);spire(-1.25,.2,.42,.85,1.5);nacelle(-.75,-.05,.98,1.15,.13);wing([[-.3,-1.1,.0,.5,.05],[-.35,-1.1,-.03,.96,.045]],'Hull')
    windows(-1.3,1.5,.03,.535,30,rows=2);guns([(1.25,.11,.36),(.75,.13,.39)],.75);guns([(-.5,.09,.98),(-.95,.09,.98)],.65);feather(-1.25,-.1,.55,-.95,-.2,.85,.5)
@lux
def slipstream():
    for i,(x,z,h) in enumerate(((-.9,.3,.5),(-1.05,.0,.72))):spire(x,.1,z,h,1.4)
    for x in(.35,-.15,-.65):arch(x,.02,.25,.44,60,.06,.04,.18)
    for i in range(4):feather(-1.05-.05*i,-.02,.95+.17*i,-.95+.1*i,.1,.28,.3,'Armor' if i%2 else 'Hull')
    wing([[.92,.78,.03,.24,.05],[.32,.2,.03,.72,.045],[-.4,-.5,.01,1.24,.03],[-1.06,-1.12,-.03,1.7,.01]],'Trim');tube([(.93,.02,.24),(.33,.02,.72),(-.39,.0,1.24),(-1.05,-.04,1.69)],.015)
    nacelle(-.55,-.02,.0001 if 0 else .78,.9,.09);windows(-.9,.6,.03,.385,18);citadel(-.6,.14,0,1.0,3);guns([(-.5,.09,1.3),(.05,.12,.3),(-.75,.06,1.5)],.65)
@lux
def nemesis():
    for i in range(6):feather(.55-i*.3,.0,.72 if i<4 else .6,-.35-.05*i,.12-.05*i,.62+.07*i if i<4 else .72,.24,'Armor' if i%2 else 'Trim')
    j=curve([[2.75,-.02,.1,.008,.012],[2.4,.0,.36,.05,.06],[1.9,.04,.62,.09,.1],[1.2,.08,.78,.1,.11],[.6,.1,.78,.06,.07]],2);loft(j,'Armor','fuse',True);tube([(q[0],q[1]+q[4]*.9,q[2]) for q in j[:-3]],.014)
    for i in range(6):
        x=.35-i*.32;spire(x,.24+(.04 if i<4 else -.03),0,.42+.1*min(i,4),1.2,'Trim' if i%2 else 'Armor')
    for x in(.15,-.4,-.95):arch(x,.02,.38,.66 if x>-.9 else .5,70,.08,.06,.14)
    citadel(-.7,.3,.0,1.2,3);windows(-1.2,.5,.0,.43,20,rows=2);guns([(1.25,.16,.56),(-.8,.15,.5),(1.7,.1,.68)],.8);nacelle(-1.05,-.05,.86,1.0,.13);halo(-1.0,.3,.42,.06,.06,0)
@lux
def eclipse():
    halo(-.72,.5,.5,.07,.08,11);arc(-.72,.5,0,.36,.36,-180,180,.03,.03,'Trim',n=36,lean=LN)
    for i in range(6):feather(-.95-.02*i,-.02,.25+.2*i,-1.15+.13*i,-.06,.35+.03*i,.3,'Armor' if i%2 else 'Hull')
    st=curve([[.72,.5,.06,.2,.05],[.6,.42,.09,.62,.045],[.66,.5,.06,1.07,.035],[1.0,.86,.02,1.43,.02],[1.55,1.48,-.01,1.53,.008],[2.25,2.23,-.05,1.3,.002]],3);wing(st,'Trim');tube([(q[0]+.006,q[2],q[3]) for q in st],.016)
    for x in(.35,-.2):arch(x,.03,.34,.42,66,.08,.055,.14)
    citadel(-.35,.3,0,1.35,3);guns([(.2,.1,1.18),(-.55,.15,.25),(.9,.04,1.45),(.7,.14,.22)],.75);windows(-1.2,.9,.1,.29,24);windows(-.5,.3,.12,.72,10);bowblade(1.62,.95,.07,.2);spire(-1.15,.22,.18,.7,1.5)
@lux
def sovereign():
    for x in(.85,-.75):arch(x,-.02,.44,.78,88,.12,.085,.34)
    halo(-1.05,.72,.46,.07,.08,9)
    citadel(-.3,.34,0,1.9,4);citadel(.35,.27,.0,1.1,3);citadel(-.95,.24,.2,1.0,4)
    for s in(1,):
        loft([[1.95,-.03,.78,.02,.02],[1.6,-.03,.78,.1,.05],[1.3,-.03,.78,.17,.07]],'Armor','slab',True);tube([(1.95,-.0,.78),(1.6,.03,.78),(1.34,.055,.78)],.014)
        wing([[.7,-.9,.0,1.06,.05],[.1,-1.05,.05,1.32,.035],[-.75,-1.35,.16,1.62,.006]],'Armor');wing([[.12,-.06,.07,1.2,.02],[-.5,-.66,.12,1.48,.01]],'Paint');tube([(.72,.0,1.06),(.12,.05,1.32),(-.74,.16,1.62)],.015)
    for i in range(3):spire(-1.1-.12*i,.06,.95-.14*i if i else .95,.55-.08*i,1.2)
    bowblade(2.45,1.3,.06,.28);wing([[2.35,1.5,-.02,.02,.05],[1.75,1.35,-.02,.42,.012]],'Trim');tube([(2.35,-.01,.03),(1.76,-.01,.42)],.014)
    windows(-1.5,1.5,.04,.29,36,rows=3);windows(-1.15,1.15,-.04,.99,30,rows=1);guns([(1.55,.13,0),(1.05,.14,.16),(.6,.06,.66),(-.3,.06,.66),(-.9,.06,.66)],.7)
@lux
def leviathan():
    for i in range(7):
        x=.95-i*.36;h=[.45,.7,.88,.95,.85,.66,.45][i];wing([[x+.22,x-.2,.3,0,.03,(0,1)],[x-.05,x-.34,.3+h*.55,0,.016,(0,1)],[x-.38,x-.44,.3+h,0,.003,(0,1)]],'Trim' if i%2 else 'Armor',False);tube([(x+.225,.3,0),(x-.045,.3+h*.55,0),(x-.375,.3+h,0)],.013,False)
    for(x,l,y) in((1.15,1.3,-.1),(.45,1.65,-.12),(-.35,1.7,-.12),(-1.05,1.3,-.1)):feather(x,y+.1,.35,-.75,y,l-.35,.46,'Armor');feather(x-.17,y+.02,.35,-.72,y-.14,(l-.35)*.72,.34,'Trim',False)
    wing(curve([[-1.75,-2.15,.06,.06,.05],[-2.1,-2.45,.1,.5,.03],[-2.75,-2.95,.12,1.0,.012],[-3.2,-3.22,.1,1.1,.002]],2),'Armor');tube([(q[0],q[2],q[3]) for q in curve([[-1.75,-2.15,.06,.06,.05],[-2.1,-2.45,.1,.5,.03],[-2.75,-2.95,.12,1.0,.012],[-3.2,-3.22,.1,1.1,.002]],2)],.016)
    for z,l in((.24,.75),(.4,.55)):tube([q[:3] for q in curve([[1.85,-.05,z,0,.01],[2.25,-.12,z+.12,0,.01],[1.95+l,-.2,z+.02,0,.01],[2.15+l,-.18,z-.1,0,.01]],3)],.02)
    for z in(.24,):loft(curve([[2.75,-.16,.1,.01,.015],[2.4,-.12,.26,.05,.05],[1.9,-.04,.33,.07,.07]],3),'Trim','fuse',True)
    for x in(1.25,-.85):arch(x,.03,.36,.48,96,.07,.05,.05)
    windows(-1.5,1.6,-.02,.435,34,rows=2);guns([(.85,.22,.3),(.2,.24,.33),(-.5,.22,.3)],.75)
@lux
def vesper():
    st=curve([[.05,-.5,.06,.16,.03],[-.35,-.8,-.0,.5,.022],[-1.0,-1.3,-.06,.85,.014],[-1.9,-2.02,-.1,1.05,.006],[-2.75,-2.77,-.1,1.0,.002]],4);wing(st,'Trim');tube([(q[0]+.004,q[2],q[3]) for q in st],.011)
    for i in range(3):feather(-.75-.12*i,.13+.05*i,.55+.22*i,-.95,.1,.22,.2,'Armor')
    halo(-.55,.24,.2,.03,.03,7);tube([(-1.5,.02,.05),(-2.3,.0,.1),(-3.0,-.03,.06)],.014)
@lux
def nightshade():
    for i in range(4):feather(-.6-.17*i,-.03,.25,-.85-.05*i,-.16,.85-.12*i,.24,'Hull')
    for i in range(5):spire(.25-i*.27,.17,0,.3+.07*i,1.0)
    windows(-1.1,.6,.04,.25,16)
@lux
def x_hemlock():
    for i in range(7):spire(.7-i*.27,.2,0,.4+.1*min(i,4),1.2)
    for i in range(5):feather(-.5-.2*i,-.05,.25,-1.05,-.22,1.05-.12*i,.26,'Hull')
    arch(.35,.0,.34,.44,80,.07,.05,.16);arch(-.15,.0,.38,.48,80,.07,.05,.16);arch(-.65,.0,.34,.42,80,.07,.05,.16);windows(-1.2,1.1,.03,.33,24);guns([(.3,.18,.26),(-.45,.18,.24)],.75);halo(-.95,.4,.36,.05,.05,9,'Armor')
@lux
def x_basilisk():
    for i in range(9):spire(.55-i*.3,.28-.012*i,0,.5+.09*min(i,4)-.07*max(0,i-5),1.3)
    for i in range(5):feather(1.35-.28*i,.06-.02*i,.85+.13*min(i,3),-.35,.1,.5+.06*i,.22,'Armor')
    st=curve([[1.66,1.5,.1,.3,.05],[1.52,1.35,.14,.76,.045],[.97,.8,.1,1.28,.03],[.2,.05,-.01,1.54,.014],[-.55,-.6,-.12,1.43,.003]],3);tube([(q[0]+.01,q[2],q[3]) for q in st],.017)
    halo(.15,.5,.42,.06,.06,9,'Armor');windows(-1.6,1.0,-.01,.37,30,rows=2);feather(-1.7,-.02,.2,-1.05,-.1,.9,.42)
@lux
def x_aurelion():
    halo(-.95,.55,.72,.08,.09,13);arc(-.95,.55,0,.52,.52,-180,180,.035,.035,'Trim',n=40,lean=LN)
    for i in range(6):feather(-.55-.22*i,-.06,1.1 if i<3 else .9,-.75,-.05+.05*i,.95-.1*i,.3,'Trim' if i%2 else 'Armor')
    for x in(.75,-.1):arch(x,.02,.42,.46,86,.09,.065,.2)
    citadel(-.35,.3,.0,1.5,4);bowblade(2.9,1.4,.05,.3);windows(-1.3,1.5,.0,.34,34,rows=3);guns([(1.2,.17,.14),(.15,.1,.75),(-.35,.1,.7)],.8);crescent(1.35,.0,.75,46,.05,.1)
@lux
def x_nyxara():
    halo(-.55,.62,.55,.06,.07,11,'Armor')
    for i in range(7):feather(-.35-.24*i,-.06,.35+.03*i,-1.05,-.14,1.35-.1*i,.24,'Hull' if i%2 else 'Armor')
    for sx in(1,):
        st=curve([[.75,.55,.14,.3,.03],[.95,.75,.2,.75,.025],[1.5,1.3,.22,1.15,.016],[2.2,2.05,.16,1.28,.008],[2.95,2.93,.03,.95,.002]],3);wing(st,'Trim');tube([(q[0]+.006,q[2],q[3]) for q in st],.015)
    for x in(.35,-.15,-.65):arch(x,.03,.38,.5,84,.075,.055,.16)
    for i in range(5):spire(-.8-i*.24,.26-.03*i,0,.75-.08*i,1.4)
    windows(-1.2,1.0,.02,.37,26,rows=2);guns([(.85,.16,.9),(-.3,.14,.7),(1.3,.1,1.2)],.8)
@lux
def x_omnarch():
    halo(-.85,.72,.62,.08,.09,13);arc(-.85,.72,0,.44,.44,-180,180,.035,.035,'Trim',n=36,lean=LN);arc(-.85,.72,0,.82,.82,-120,120,.03,.03,'Circuit',n=36,lean=LN)
    for x in(.95,-.5):arch(x,-.02,.52,1.04,88,.13,.09,.42)
    for i in range(6):feather(.45-.38*i,-.02,1.15,-.85,.1-.05*i,.85-.05*i,.34,'Trim' if i%2 else 'Armor')
    citadel(-.2,.36,0,2.0,4);citadel(.5,.3,0,1.2,3);citadel(-.95,.28,.24,1.0,4);citadel(-.35,.12,1.03,.9,3)
    wing([[2.85,1.4,.0,.03,.06],[2.0,1.25,.0,.5,.03],[1.75,1.5,.0,.85,.004]],'Trim');tube([(2.86,.01,.04),(2.01,.01,.5),(1.76,.01,.85)],.016);bowblade(3.0,1.3,.06,.34)
    windows(-1.5,1.6,.02,.36,40,rows=3);windows(-1.3,.9,-.02,1.2,30,rows=2);guns([(1.55,.15,0),(1.1,.2,.17),(.2,.13,.95)],.8);spire(-1.45,.16,.3,.9,1.7)
