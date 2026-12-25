# World positions seen from a camera, as fast as possible: one plain material, one sample, no light.
import bpy,math,numpy as np,time,os,OpenEXR
from mathutils import Vector
from paths import *;SH='/dev/shm/gp%d'%os.getpid()
cv=lambda q:Vector((float(q[0]),-float(q[2]),float(q[1])))
class GPass:
    def __init__(s,w,h,blend=D+'scene.blend',hide=()):
        bpy.ops.wm.open_mainfile(filepath=blend);s.sc=sc=bpy.context.scene;cam=bpy.data.cameras.new('c');s.co=bpy.data.objects.new('c',cam);sc.collection.objects.link(s.co);sc.camera=s.co;s.cam=cam;cam.sensor_fit='VERTICAL';cam.clip_start=.04;cam.clip_end=5000
        for n in hide: bpy.data.collections[n].hide_render=True
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1800,location=(50,0,0))
        m=bpy.data.materials.new('plain');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');e=nt.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=0;nt.links.new(e.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE' if hasattr(m,'cycles') else 'NONE'
        vl=bpy.context.view_layer;vl.material_override=m;vl.use_pass_position=True;vl.use_pass_object_index=True;hg=bpy.data.objects.get('hinge')
        for q in bpy.data.objects:   # number the swinging door, so its pixels can be told apart
            r_=q
            while r_ is not None and r_!=hg: r_=r_.parent
            q.pass_index=1 if r_ is not None and hg is not None else 0
        vl=vl
        for l in [q for q in bpy.data.objects if q.type=='LIGHT']: bpy.data.objects.remove(l)
        sc.world=None;r=sc.render;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100;r.use_persistent_data=True;r.film_transparent=False;c=sc.cycles;c.device='CPU';c.samples=1;c.use_adaptive_sampling=False;c.use_denoising=False;c.max_bounces=0;c.use_light_tree=False;c.pixel_filter_type='BLACKMAN_HARRIS';s.c=c
        i=r.image_settings
        if hasattr(i,'media_type'): i.media_type='MULTI_LAYER_IMAGE'
        i.file_format='OPEN_EXR_MULTILAYER';i.color_depth='32';i.exr_codec='NONE';r.filepath=SH;r.use_file_extension=False
    def __call__(s,eye,look,fov,jitter=(0.,0.)):
        e,l=cv(eye),cv(look);s.co.location=e;s.cam.angle_y=math.radians(fov);s.co.rotation_euler=(l-e).to_track_quat('-Z','Y').to_euler();h=s.sc.render.resolution_y;s.cam.shift_x=jitter[0]/h;s.cam.shift_y=-jitter[1]/h   # position passes look through pixel centres, so move the frame instead
        bpy.ops.render.render(write_still=True);f=OpenEXR.File(SH);p=f.parts[0].channels if len(f.parts)==1 else {k:v for q in f.parts for k,v in q.channels.items()}
        s.index=next((np.asarray(p[q].pixels) for q in p if 'Index' in q),None);k=[k for k in p if 'Position' in k]
        if len(k)==1: a=np.asarray(p[k[0]].pixels)
        else: a=np.stack([p[next(q for q in k if q.endswith(x))].pixels for x in 'XYZ'],-1)
        return np.stack([a[...,0],a[...,2],-a[...,1]],-1).astype('f4')   # back to web coordinates
if __name__=='__main__':
    import json,sys
    W=world();g=GPass(1080,720);q=W['route']['poses'][2];e=np.array(q['eye'],'f8');f=np.array(q['look'],'f8')-e;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);F=360/math.tan(math.radians(31))
    for j in ((0,0),(.5,0),(0,.5),(-.3,.4)):
        t=time.time();P=g(q['eye'],q['look'],62,j)-e;t=time.time()-t;z=P@f;x=539.5+F*(P@r)/z;y=359.5-F*(P@u)/z;Y,X=np.mgrid[0:720,0:1080];print(j,'offset',np.median(x-X).round(3),np.median(y-Y).round(3),'spread',np.percentile(np.abs(x-X-j[0]),99).round(4),np.percentile(np.abs(y-Y-j[1]),99).round(4),'s',round(t,2))
