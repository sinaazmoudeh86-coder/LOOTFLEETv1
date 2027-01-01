# Loot Fleet ship kit: hard-surface modelling in Blender from code. Ship space: +x bow, +y up, +z starboard.
import bpy,bmesh,math,random,sys,os
from mathutils import Vector
R=random.Random(1)
MATS={}
def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True);R.seed(seed);MATS.clear();NEON['hull']=False
V=lambda x,y,z:Vector((-z,-x,y))           # ship space -> Blender (exports as glTF +Z forward)
def mat(n):
    if n not in MATS:
        m=bpy.data.materials.new(n);m.use_nodes=True;MATS[n]=m
    return MATS[n]
def obj(vs,fs,m,name='p',mirror=False):
    me=bpy.data.meshes.new(name);me.from_pydata([V(*v) for v in vs],[],fs);me.materials.append(mat(m))
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(me);bm.free()
    if mirror:obj([(x,y,-z) for x,y,z in vs],[tuple(reversed(f)) for f in fs],m,name+'m')
    return o
# hull profiles: half outline from top centre to keel, (side,up) in -1..1
PROF={'fuse':[(0,1),(.42,.9),(.8,.5),(1,.02),(.82,-.5),(.4,-.9),(0,-1)],
 'dart':[(0,1),(.3,.82),(.62,.36),(1,-.02),(.6,-.5),(.26,-.86),(0,-1)],
 'slab':[(0,1),(.62,1),(.86,.66),(1,.1),(.9,-.5),(.55,-1),(0,-1)],
 'deck':[(0,.72),(.56,.72),(.66,1),(.9,.8),(1,.05),(.72,-.8),(0,-1)],
 'round':[(math.sin(a),math.cos(a)) for a in [i*math.pi/7 for i in range(8)]]}
# ---- neon trim: thin light lines on the metal. One down each shoulder of the main hull, one behind every painted stripe, one round every engine
NEON={'hull':False}
SHO={'slab':(.87,.68),'dart':(.63,.38),'fuse':(.81,.52)}
def tube(pts,r,mirror=True):
    vs=[];fs=[];n=4
    for x,y,z in pts:
        for a in range(n):q=a*math.pi/2+math.pi/4;vs.append((x,y+math.sin(q)*r,z+math.cos(q)*r))
    for i in range(len(pts)-1):
        for j in range(n):k=(j+1)%n;fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    fs+=[tuple(range(n)),tuple(reversed(range(len(vs)-n,len(vs))))];obj(vs,fs,'Circuit','neon',mirror)
def hullneon(sec,prof,mirror):
    a,b=SHO[prof];L=sec[-1][0]-sec[0][0];x0,x1=sec[0][0]+L*.1,sec[0][0]+L*.86;q=[s for s in sec];P=[]
    def at(x):
        for s,t in zip(q,q[1:]):
            if min(s[0],t[0])<=x<=max(s[0],t[0]):k=(x-s[0])/((t[0]-s[0]) or 1);return [u+(v-u)*k for u,v in zip(s,t)]
    xs=[x0]+[s[0] for s in q if x1<s[0]<x0]+[x1]
    for sd in((1,-1) if mirror else (1,)):tube([(x,at(x)[1]+b*at(x)[4]+.004,at(x)[2]+sd*(a*at(x)[3]+.004)) for x in xs],.0145)
def loft(sec,m='Armor',prof='fuse',mirror=False,cap=True,name='hull'):
    """sec: [x, y centre, z centre, half width, half height]"""
    h=PROF[prof];ring=h+[(-a,b) for a,b in reversed(h[1:-1])];n=len(ring);vs=[];fs=[]
    for x,y,z,w,hh in sec:
        for a,b in ring:vs.append((x,y+b*hh,z+a*w))
    for i in range(len(sec)-1):
        for j in range(n):k=(j+1)%n;fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    if cap:fs.append(tuple(range(n)));fs.append(tuple(reversed(range((len(sec)-1)*n,len(sec)*n))))
    if m=='Armor' and not NEON['hull'] and prof in SHO:NEON['hull']=True;hullneon(sec,prof,mirror)
    return obj(vs,fs,m,name,mirror)
AF=[(0,0),(.1,.62),(.38,1),(.72,.62),(1,.06),(.72,-.5),(.38,-.72),(.1,-.5)]   # leading edge -> trailing edge
def wing(st,m='Armor',mirror=True,name='wing'):
    """st: stations [x leading, x trailing, y, z, half thickness]; optional 6th: tilt vector (dy,dz) of the thickness"""
    vs=[];fs=[];n=len(AF)
    for s in st:
        xl,xt,y,z,t=s[:5];ty,tz=s[5] if len(s)>5 else (1,0)
        for a,b in AF:vs.append((xl+(xt-xl)*a,y+b*t*ty,z+b*t*tz))
    for i in range(len(st)-1):
        for j in range(n):k=(j+1)%n;fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    fs.append(tuple(range(n)));fs.append(tuple(reversed(range((len(st)-1)*n,len(st)*n))))
    if m=='Paint' and not name=='neon':wing([[q[1]+.006,q[1]-.034]+list(q[2:4])+[q[4]*1.12]+list(q[5:]) for q in st],'Circuit',mirror,'neon')
    return obj(vs,fs,m,name,mirror)
def curve(st,k=3):
    """smooth a list of wing or hull stations (Catmull-Rom)"""
    o=[]
    for i in range(len(st)-1):
        p0,p1,p2,p3=st[max(0,i-1)],st[i],st[i+1],st[min(len(st)-1,i+2)]
        for j in range(k):
            t=j/k;o.append([.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a,b,c,d in zip(p0[:5],p1[:5],p2[:5],p3[:5])])
    for q in o:
        q[4]=max(.002,q[4])
        if len(st[0])==5 and st[0][0]>st[0][1] and st[0][4]<.25 and abs(st[0][0]-st[0][1])>abs(st[0][4]):pass
    return o+[list(st[-1][:5])]
def box(x,y,z,l,h,w,m='Hull',mirror=False,taper=0,skew=0):
    a,b,c=l/2,h/2,w/2;t=taper
    vs=[(x-a,y-b,z-c),(x+a,y-b,z-c),(x+a,y-b,z+c),(x-a,y-b,z+c),(x-a*(1-t)+skew,y+b,z-c*(1-t)),(x+a*(1-t)+skew,y+b,z-c*(1-t)),(x+a*(1-t)+skew,y+b,z+c*(1-t)),(x-a*(1-t)+skew,y+b,z+c*(1-t))]
    return obj(vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m,'box',mirror)
def lathe(pts,y,z,m='Hull',n=18,mirror=False,cap=True):
    """pts: [(x, radius)]"""
    vs=[];fs=[]
    for x,r in pts:
        for j in range(n):a=j/n*math.tau;vs.append((x,y+math.cos(a)*r,z+math.sin(a)*r))
    for i in range(len(pts)-1):
        for j in range(n):k=(j+1)%n;fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    if cap:fs.append(tuple(range(n)));fs.append(tuple(reversed(range((len(pts)-1)*n,len(pts)*n))))
    return obj(vs,fs,m,'lathe',mirror)
ENG=[]
def engine(x,y,z,r,l=.5,mirror=True,n=20):
    """a nacelle with a real bell: outer shroud, inner throat, lit core"""
    for s in ([1,-1] if mirror and abs(z)>.001 else [1]):
        zz=z*s
        lathe([(x+l,r*.72),(x+l*.8,r*.98),(x+l*.3,r*1.04),(x+.1*l,r*.98),(x,r*.92),(x-.12*r,r*.8)],y,zz,'Hull',n)
        lathe([(x+.02,r*.84),(x-.5*r,r*.88),(x-.95*r,r*.74),(x-.97*r,r*.68),(x-.5*r,r*.74),(x-.05,r*.5)],y,zz,'Dark',n,cap=False)
        lathe([(x-.1*r,r*.6),(x-.16*r,r*.58),(x-.2*r,.001)],y,zz,'Circuit',n,cap=False)
        lathe([(x+.04,r*.96),(x+.035,r*1.05),(x+.016,r*1.05),(x+.01,r*.92)],y,zz,'Circuit',n,cap=False)
        for k in range(8):
            a=k/8*math.tau+.2;box(x+l*.16,y+math.cos(a)*r*1.0,zz+math.sin(a)*r*1.0,l*.3,r*.1,r*.1,'Dark')
        e=bpy.data.objects.new('Engine_%d'%len(ENG),None);e.location=V(x-.3*r,y,zz);bpy.context.collection.objects.link(e);ENG.append(e)
def gun(x,y,z,l,r,mirror=True,m='Dark'):
    lathe([(x,r*1.9),(x+l*.28,r*1.9),(x+l*.32,r*1.2),(x+l*.86,r),(x+l*.87,r*1.5),(x+l,r*1.5),(x+l,r*.8)],y,z,m,10,mirror)
def turret(x,y,z,s=1,mirror=True,back=0):
    d=-1 if back else 1
    for q in ([1,-1] if mirror and abs(z)>.001 else [1]):
        lathe2(x,y,z*q,.1*s,.03*s)
        loft([[x-.1*s*d,y+.055*s,z*q,.06*s,.03*s],[x-.02*s*d,y+.065*s,z*q,.085*s,.045*s],[x+.07*s*d,y+.055*s,z*q,.06*s,.03*s]],'Armor','slab')
        for k in(-1,1):
            lathe([(x+.05*s*d,.014*s),(x+.24*s*d,.011*s),(x+.245*s*d,.018*s),(x+.28*s*d,.018*s)],y+.06*s,z*q+k*.03*s,'Dark',8)
def lathe2(x,y,z,r,h,m='Hull',n=14):
    vs=[];fs=[]
    for yy,rr in((y-.01,r),(y+h*.7,r),(y+h,r*.86)):
        for j in range(n):a=j/n*math.tau;vs.append((x+math.cos(a)*rr,yy,z+math.sin(a)*rr))
    for i in range(2):
        for j in range(n):k=(j+1)%n;fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    fs.append(tuple(range(2*n,3*n)));return obj(vs,fs,m,'disc')
def canopy(x0,x1,y,w,h,z=0):
    L=x1-x0;loft([[x0,y,z,w*.12,h*.1],[x0+L*.16,y+h*.1,z,w*.72,h*.66],[x0+L*.42,y+h*.16,z,w,h],[x0+L*.72,y+h*.05,z,w*.78,h*.78],[x1,y-h*.16,z,w*.12,h*.1]],'Glass','round')
def strip(x0,x1,y,z,w=.012,h=.012,m='Circuit',mirror=True):box((x0+x1)/2,y,z,abs(x1-x0),h,w,m,mirror)
def greeble(n,x0,x1,z0,z1,yf,s=.05,mirror=True):
    for _ in range(n):
        x=R.uniform(x0,x1);z=R.uniform(z0,z1);l=s*R.uniform(.5,2.2);w=s*R.uniform(.4,1.1);h=s*R.uniform(.25,.7);y=yf(x,z)
        box(x,y+h*.3,z,l,h,w,R.choice(['Hull','Dark','Dark','Armor']),mirror,taper=.12)
        if R.random()<.3:lathe([(x-l,s*.1),(x+l,s*.1)],y+h*.5,z+w,'Dark',6,mirror)
def panels(o,cuts=1,inset=.008,d=.006,p=.8,amin=.004):
    """break big faces into plates with real seams"""
    me=o.data;bm=bmesh.new();bm.from_mesh(me)
    if cuts:bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.16],cuts=cuts,use_grid_fill=True)
    fs=[f for f in bm.faces if f.calc_area()>amin and len(f.verts)==4 and R.random()<p]
    for f in fs:
        if not f.is_valid:continue
        dd=R.choice([d,d,-d*.8,d*.4]);bmesh.ops.inset_individual(bm,faces=[f],thickness=min(inset,math.sqrt(f.calc_area())*.16),depth=dd,use_even_offset=True)
    bm.to_mesh(me);bm.free()
def finish(name,col,skin,out,size=1024,samples=10,stripes=None,bev=.006):
    """join, bevel, unwrap, bake one colour map (plating, paint, grime, bare-metal edges, ambient shadow), export"""
    sc=bpy.context.scene;sk=['Hull','Armor','Dark','Paint','Trim']
    parts=[o for o in sc.objects if o.type=='MESH'];solid=[o for o in parts if o.data.materials[0].name in sk];rest=[o for o in parts if o not in solid]
    # one id per material for the bake
    for o in parts:
        bpy.context.view_layer.objects.active=o
    def join(os,nm):
        bpy.ops.object.select_all(action='DESELECT')
        for o in os:o.select_set(True)
        bpy.context.view_layer.objects.active=os[0]
        if len(os)>1:bpy.ops.object.join()
        os[0].name=nm;return os[0]
    S=join(solid,'Skin')
    b=S.modifiers.new('b','BEVEL');b.width=bev;b.segments=1;b.limit_method='ANGLE';b.angle_limit=math.radians(38);b.use_clamp_overlap=True
    bpy.ops.object.modifier_apply(modifier='b')
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0016,area_weight=.2);bpy.ops.object.mode_set(mode='OBJECT')
    img=bpy.data.images.new('skin',size,size);sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.device='CPU';sc.render.bake.margin=3
    base={'Hull':skin['hull'],'Armor':skin['armor'],'Dark':skin['dark'],'Paint':col,'Trim':(.84,.68,.475)}
    keep=os.environ.get('REUSE') and os.path.exists(out+'/'+name+'.png')
    for m in ([] if keep else S.data.materials):
        nt=m.node_tree;N=nt.nodes;N.clear();L=nt.links;ad=lambda t,**k:[N.new(t)][0]
        def math_(op,a,b=None,cl=False):
            q=N.new('ShaderNodeMath');q.operation=op;q.use_clamp=cl
            for i,x in enumerate((a,b)):
                if x is None:continue
                if isinstance(x,(int,float)):q.inputs[i].default_value=x
                else:L.new(x,q.inputs[i])
            return q.outputs[0]
        def mix(f,a,b,mode='MIX'):
            q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type=mode;q.clamp_factor=True
            for sock,x in((q.inputs[0],f),(q.inputs[6],a),(q.inputs[7],b)):
                if isinstance(x,(int,float)):sock.default_value=x
                elif isinstance(x,tuple):sock.default_value=(*x,1)
                else:L.new(x,sock)
            return q.outputs[2]
        tc=N.new('ShaderNodeTexCoord');P=tc.outputs['Object']
        no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=3.2;no.inputs['Detail'].default_value=6;L.new(P,no.inputs['Vector'])
        n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=26;n2.inputs['Detail'].default_value=4;L.new(P,n2.inputs['Vector'])
        # streaks run aft
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(22,1.6,22);L.new(P,mp.inputs['Vector']);n3=N.new('ShaderNodeTexNoise');n3.inputs['Scale'].default_value=1.4;n3.inputs['Detail'].default_value=3;L.new(mp.outputs[0],n3.inputs['Vector'])
        # plates: staggered rows of panels along the hull, each its own shade, with dark seams between
        se=N.new('ShaderNodeSeparateXYZ');L.new(P,se.inputs[0]);ps=skin.get('plate',5.2)
        def plate(k,off):
            v=math_('MULTIPLY',math_('ADD',math_('ABSOLUTE',se.outputs[0]),math_('MULTIPLY',se.outputs[2],1.13)),k);v=math_('ADD',v,off);row=math_('FLOOR',v)
            w1=N.new('ShaderNodeTexWhiteNoise');w1.noise_dimensions='1D';L.new(row,w1.inputs['W'])
            u=math_('ADD',math_('MULTIPLY',se.outputs[1],math_('MULTIPLY',math_('ADD',.3,math_('MULTIPLY',w1.outputs[0],.4)),k)),math_('MULTIPLY',w1.outputs[0],17.3));cl=math_('FLOOR',u)
            cv=N.new('ShaderNodeCombineXYZ');L.new(row,cv.inputs[0]);L.new(cl,cv.inputs[1]);cv.inputs[2].default_value=off;w2=N.new('ShaderNodeTexWhiteNoise');w2.noise_dimensions='3D';L.new(cv.outputs[0],w2.inputs[0]);sc_=N.new('ShaderNodeSeparateColor');L.new(w2.outputs[1],sc_.inputs[0])
            fv=math_('FRACT',v);fu=math_('FRACT',u);ev=math_('MINIMUM',fv,math_('SUBTRACT',1.0,fv));eu=math_('MULTIPLY',math_('MINIMUM',fu,math_('SUBTRACT',1.0,fu)),1.9)
            return sc_,math_('MULTIPLY',math_('MINIMUM',ev,eu),1/.045,True)
        sp,seam=plate(ps,.37);sp2,seam2=plate(ps*2.6,.81)
        c=mix(1.0,base[m.name],math_('ADD',.74,math_('ADD',math_('MULTIPLY',sp.outputs[0],.42),math_('MULTIPLY',sp2.outputs[0],.14))),'MULTIPLY')
        if m.name=='Armor':c=mix(math_('GREATER_THAN',sp.outputs[1],skin.get('paint',.9)),c,tuple(x*.8 for x in col))
        c=mix(math_('MULTIPLY',math_('SUBTRACT',no.outputs[0],.46,True),1.8,True),c,tuple(x*.38 for x in base['Hull']))
        c=mix(math_('MULTIPLY',math_('SUBTRACT',n3.outputs[0],.56,True),2.4,True),c,tuple(x*.3 for x in base['Hull']))
        # bare metal on the edges
        be=N.new('ShaderNodeBevel');be.samples=6;be.inputs['Radius'].default_value=.016;ge=N.new('ShaderNodeNewGeometry');dt=N.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L.new(be.outputs[0],dt.inputs[0]);L.new(ge.outputs['Normal'],dt.inputs[1])
        ed=math_('MULTIPLY',math_('SUBTRACT',1.0,dt.outputs['Value'],True),skin.get('wear',5.5),True);ed=math_('MULTIPLY',ed,math_('MULTIPLY',n2.outputs[0],1.5,True),True)
        c=mix(ed,c,skin.get('edge',(.62,.65,.7)))
        c=mix(1.0,c,math_('MULTIPLY',math_('ADD',.34,math_('MULTIPLY',seam,.66)),math_('ADD',.74,math_('MULTIPLY',seam2,.26))),'MULTIPLY')
        ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=12;ao.inputs['Distance'].default_value=.34;a=math_('POWER',ao.outputs['AO'],1.35)
        a2=N.new('ShaderNodeAmbientOcclusion');a2.samples=8;a2.inputs['Distance'].default_value=.045;aa=math_('MULTIPLY',a,math_('ADD',.3,math_('MULTIPLY',a2.outputs['AO'],.7)))
        c=mix(1.0,c,aa,'MULTIPLY')
        em=N.new('ShaderNodeEmission');L.new(c,em.inputs[0]);ou=N.new('ShaderNodeOutputMaterial');L.new(em.outputs[0],ou.inputs[0])
        ti=N.new('ShaderNodeTexImage');ti.image=img;N.active=ti
    bpy.ops.object.select_all(action='DESELECT');S.select_set(True);bpy.context.view_layer.objects.active=S
    if keep:img=bpy.data.images.load(out+'/'+name+'.png')
    else:bpy.ops.object.bake(type='EMIT')
    d=out+'/'+name;
    if not keep:img.filepath_raw=d+'.png';img.file_format='PNG';img.save()
    km=bpy.data.materials.new('Skin');km.use_nodes=True;bs=km.node_tree.nodes['Principled BSDF'];bs.inputs['Metallic'].default_value=skin.get('metal',.55);bs.inputs['Roughness'].default_value=skin.get('rough',.42)
    ti=km.node_tree.nodes.new('ShaderNodeTexImage');ti.image=img;km.node_tree.links.new(ti.outputs[0],bs.inputs['Base Color'])
    S.data.materials.clear();S.data.materials.append(km)
    by={}
    for o in rest:by.setdefault(o.data.materials[0].name,[]).append(o)
    for k,os_ in by.items():
        o=join(os_,k);bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40));bs=mat(k).node_tree.nodes['Principled BSDF']
        if k=='Glass':bs.inputs['Base Color'].default_value=(.02,.04,.07,1);bs.inputs['Metallic'].default_value=1;bs.inputs['Roughness'].default_value=.08
        else:bs.inputs['Emission Color'].default_value=(*col,1);bs.inputs['Emission Strength'].default_value=1
    bpy.ops.export_scene.gltf(filepath=d+'.raw.glb',export_format='GLB',export_yup=True,export_image_format='WEBP',export_image_quality=82,export_apply=True,export_animations=False)
    t=sum(len(p.vertices)-2 for o in sc.objects if o.type=='MESH' for p in o.data.polygons);print(name,'tris',t,'raw',os.path.getsize(d+'.raw.glb')//1024,'KB')
