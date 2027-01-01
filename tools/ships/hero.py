# hero pictures: hero.py name... -> /home/claude/gfx/ships/hero/<name>.png (transparent), engines lit
import bpy,sys,math,os
from mathutils import Vector
sys.path.insert(0,'/home/claude/gfx/ships')
COL=dict(razor=(.1,.7,1),hive=(.1,.7,1),nightshade=(.2,1,.05))
import re
for m in re.finditer(r"@ship\(\(([^)]*)\)[^\n]*\ndef (\w+)",open('/home/claude/gfx/ships/fleet.py').read()):COL[m[2]]=tuple(float(x) for x in m[1].split(','))
os.makedirs('/home/claude/gfx/ships/hero',exist_ok=True)
for name in sys.argv[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'/home/claude/gfx/ships/out/{name}.raw.glb')
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.render.resolution_x=1200;sc.render.resolution_y=828;sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
    c=COL[name]
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];g=nt.nodes.new('ShaderNodeTexGradient');tc=nt.nodes.new('ShaderNodeTexCoord');m=nt.nodes.new('ShaderNodeMapping');m.inputs['Rotation'].default_value=(0,math.radians(90),0);nt.links.new(tc.outputs['Generated'],m.inputs[0]);nt.links.new(m.outputs[0],g.inputs[0]);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.01,.014,.03,1);r.color_ramp.elements[1].color=(.32,.4,.55,1);nt.links.new(g.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],bg.inputs[0])
    def sun(rot,e,cl):
        l=bpy.data.lights.new('s','SUN');l.energy=e;l.color=cl;l.angle=.04;o=bpy.data.objects.new('s',l);o.rotation_euler=[math.radians(a) for a in rot];sc.collection.objects.link(o)
    sun((40,-12,-38),5,(1,.95,.88));sun((66,0,120),2.6,tuple(.35+.65*x for x in c))
    for x in bpy.data.materials:
        if x.name.startswith('Circuit'):
            b=x.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=2.2;b.inputs['Base Color'].default_value=(0,0,0,1)
    ob=[o for o in sc.objects if o.type=='MESH'];pts=[o.matrix_world@Vector(q) for o in ob for q in o.bound_box]
    mn=Vector([min(p[i] for p in pts) for i in range(3)]);mx=Vector([max(p[i] for p in pts) for i in range(3)]);ct=(mn+mx)/2;ct.y+=.1
    cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.lens=70
    v=Vector((-.86,-.5,.56)).normalized();cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();cam.location=ct+v*9;bpy.context.view_layer.update()
    # fit to frame
    from bpy_extras.object_utils import world_to_camera_view as W
    vs=[o.matrix_world@q.co for o in sc.objects if o.type=='MESH' for q in list(o.data.vertices)[::3]]
    for _ in range(4):
        q=[W(sc,cam,p) for p in vs];x0,x1=min(a.x for a in q),max(a.x for a in q);y0,y1=min(a.y for a in q),max(a.y for a in q);cd.shift_x+=(x0+x1)/2-.5;cd.shift_y+=((y0+y1)/2-.5)*828/1200;cd.lens*=.88/max(x1-x0,y1-y0);bpy.context.view_layer.update()
    import json;json.dump([[list(W(sc,cam,e.matrix_world.translation)),list(W(sc,cam,e.matrix_world.translation+Vector((0,.45,0))))] for e in sc.objects if e.name.startswith('Engine')],open(f'/home/claude/gfx/ships/hero/{name}.json','w'))
    sc.render.filepath=f'/home/claude/gfx/ships/hero/{name}.png';bpy.ops.render.render(write_still=True)

    # second picture: only the neon, white on black
    for l in [o for o in sc.objects if o.type=='LIGHT']:bpy.data.objects.remove(l)
    bg.inputs[1].default_value=0
    for x in bpy.data.materials:
        if not x.use_nodes:continue
        nt=x.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(1,1,1,1);e.inputs[1].default_value=1 if x.name.startswith('Circuit') else 0;o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0])
    sc.view_settings.view_transform='Standard';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.film_transparent=False;sc.render.filepath=f'/home/claude/gfx/ships/hero/{name}_n.png';bpy.ops.render.render(write_still=True)
