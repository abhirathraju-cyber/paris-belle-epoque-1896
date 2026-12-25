"""Blender: blender -b --factory-startup --python portrait.py -- <raw glb> <folder of its skin> <out prefix> [yaws] [span in metres] : a head in soft light, for judging a face without the game"""
import bpy,sys,math,os
a=sys.argv[sys.argv.index('--')+1:]; glb,tex,out=a[:3]; yaws=[float(x) for x in (a[3] if len(a)>3 else '0,35,90').split(',')]; span=float(a[4]) if len(a)>4 else .42
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb,merge_vertices=False)
P=os.path.abspath(__file__+'/../../../../public/tex')+'/'
def img(f,cs='sRGB'): i=bpy.data.images.load(f); i.colorspace_settings.name=cs; return i
for ob in list(bpy.data.objects):
    if ob.type=='ARMATURE': ob.data.pose_position='REST'
    if ob.type!='MESH': continue
    print('MESH',ob.name,[c.name for c in ob.data.color_attributes],[m.name for m in ob.data.materials])
    ca='Color' if 'Color' in ob.data.color_attributes else None
    for m in ob.data.materials:
        m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputMaterial'); b=N('ShaderNodeBsdfPrincipled'); L(b.outputs[0],o.inputs[0]); k=m.name.split('@')[0].split('.')[0]; v=N('ShaderNodeVertexColor'); v.layer_name=ca; I=b.inputs
        def T(f,cs='sRGB'): t=N('ShaderNodeTexImage'); t.image=img(f,cs); return t
        def mul(x,y,f=1): q=N('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type='MULTIPLY'; q.inputs[0].default_value=f; L(x,q.inputs[6]); 
        I['Roughness'].default_value=.75
        def mulc(x,y):
            q=N('ShaderNodeVectorMath'); q.operation='MULTIPLY'; L(x,q.inputs[0])
            if isinstance(y,(int,float)): q.inputs[1].default_value=(y,)*3
            else: L(y,q.inputs[1])
            return q.outputs[0]
        if k in('skinhdf','skinhd'):
            L(mulc(T(tex+'/c.webp').outputs[0],v.outputs[0]),I['Base Color']); r=N('ShaderNodeSeparateColor'); L(T(tex+'/r.webp','Non-Color').outputs[0],r.inputs[0]); L(r.outputs[1],I['Roughness']); n=N('ShaderNodeNormalMap'); L(T(tex+'/n.webp','Non-Color').outputs[0],n.inputs[1]); L(n.outputs[0],I['Normal'])
            I['Subsurface Weight'].default_value=.12; I['Subsurface Radius'].default_value=(.009,.003,.0015); I['Subsurface Scale'].default_value=1
        elif k=='eyehd':
            gm=N('ShaderNodeMath'); gm.operation='POWER'; L(v.outputs[1],gm.inputs[0]); gm.inputs[1].default_value=.7; L(mulc(T(P+'people-eyes/'+m.name.split('@')[1].split('.')[0]+'.webp').outputs[0],gm.outputs[0]),I['Base Color']); I["Roughness"].default_value=.35
        elif k in('cornea','eyewet'):
            t=N('ShaderNodeBsdfTransparent'); g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.04; x=N('ShaderNodeMixShader'); x.inputs[0].default_value=.045; L(t.outputs[0],x.inputs[1]); L(g.outputs[0],x.inputs[2]); d=N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(0,0,0,1); y=N('ShaderNodeMixShader'); L(v.outputs[1],y.inputs[0]) if k=='cornea' else setattr(y.inputs[0],'default_value',0); L(x.outputs[0],y.inputs[1]); L(t.outputs[0],y.inputs[2])
            tr=N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(0,0,0,1); L(tr.outputs[0],y.inputs[2]); L(y.outputs[0],o.inputs[0])
        elif k in('hairhd','hairstrand'): L(mulc(v.outputs[0],.42 if k=='hairhd' else .8),I['Base Color']); I['Roughness'].default_value=.46
        else: L(v.outputs[0],I['Base Color']) if ca else None
s=bpy.context.scene; mm=[ob for ob in bpy.data.objects if ob.type=='MESH' and len(ob.data.vertices)>50000 or ob.type=='MESH']
from mathutils import Vector
top=0
for ob in mm:
    if any(m.name.startswith('eye') for m in ob.data.materials):
        idx=[i for i,m in enumerate(ob.data.materials) if m.name.startswith('eye')]; vs={v for p in ob.data.polygons if p.material_index in idx for v in p.vertices}; W=[ob.matrix_world@ob.data.vertices[v].co for v in vs]; c=sum(W,Vector())/len(W)
print('EYES',c)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.75,.85,1,1); bg.inputs[1].default_value=.55
l=bpy.data.lights.new('k','AREA'); l.energy=30; l.size=1.6; l.color=(1,.95,.86); lo=bpy.data.objects.new('k',l); s.collection.objects.link(lo)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.lens_unit='FOV'; d=1.5; cam.angle=2*math.atan(span/2/d)
s.render.engine='CYCLES'; s.cycles.samples=48; s.cycles.use_denoising=True; s.cycles.transparent_max_bounces=24; s.render.resolution_x=s.render.resolution_y=640; s.view_settings.view_transform='AgX'; s.view_settings.exposure=.4; s.render.image_settings.file_format='JPEG'
fwd=Vector((0,-1,0)) if c.y<0 else Vector((0,1,0)); aim=c-fwd*.05-Vector((0,0,.025))
for i,y in enumerate(yaws):
    q=math.radians(y); f=Vector((fwd.x*math.cos(q)-fwd.y*math.sin(q),fwd.x*math.sin(q)+fwd.y*math.cos(q),0)); 
    r=math.radians(35); lf=Vector((fwd.x*math.cos(r)-fwd.y*math.sin(r),fwd.x*math.sin(r)+fwd.y*math.cos(r),.8)); lo.location=aim+lf*1.8; lo.rotation_euler=(aim-lo.location).to_track_quat('-Z','Y').to_euler()
    co.location=aim+f*d; co.rotation_euler=(aim-co.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'{out}-{i}.jpg'; bpy.ops.render.render(write_still=True)
