import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);src,out=sys.argv[1:3]
bpy.ops.import_scene.gltf(filepath=src);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.render.resolution_x=900;sc.render.resolution_y=560
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background'];g=nt.nodes.new('ShaderNodeTexGradient');tc=nt.nodes.new('ShaderNodeTexCoord');m=nt.nodes.new('ShaderNodeMapping');m.inputs['Rotation'].default_value=(0,math.radians(90),0);nt.links.new(tc.outputs['Generated'],m.inputs[0]);nt.links.new(m.outputs[0],g.inputs[0]);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.01,.012,.02,1);r.color_ramp.elements[1].color=(.25,.3,.4,1);nt.links.new(g.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],bg.inputs[0])
def sun(rot,e,c):
    l=bpy.data.lights.new('s','SUN');l.energy=e;l.color=c;l.angle=.05;o=bpy.data.objects.new('s',l);o.rotation_euler=[math.radians(a) for a in rot];sc.collection.objects.link(o)
sun((38,18,40),4.2,(1,.96,.9));sun((60,0,-130),1.6,(.5,.7,1))
for x in bpy.data.materials:
    if x.name.startswith('Circuit'):x.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5
ob=[o for o in sc.objects if o.type=='MESH'];pts=[o.matrix_world@Vector(c) for o in ob for c in o.bound_box];mn=Vector([min(p[i] for p in pts) for i in range(3)]);mx=Vector([max(p[i] for p in pts) for i in range(3)]);ct=(mn+mx)/2;S=max(mx-mn)
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.lens=60
for i,d in enumerate([(.01,-.001,1),(.75,-.75,.5),(.8,.72,.42),(-1,-.25,.55)]):
    v=Vector(d).normalized();cam.location=ct+v*S*(2.05 if i==0 else 1.95);cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{out}_{i}.png';bpy.ops.render.render(write_still=True)
