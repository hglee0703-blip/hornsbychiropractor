# keys.py SPP [name:u ...]  -> keys/name.png : key pictures along the walk, a little wider than the film frame (all of them without names, or those of the legs given as a..g)
import bpy,sys,math,time,os
from mathutils import Vector
from walk import *
KW,KH=1166,778;KFOV=2*math.degrees(math.atan(math.tan(math.radians(31))*KH/720))
cv=lambda q:Vector((float(q[0]),-float(q[2]),float(q[1])))
def setup(spp,w,h,tree=False,blend='scene.blend'):
    bpy.ops.wm.open_mainfile(filepath=D+blend);sc=bpy.context.scene;cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='VERTICAL';cam.clip_start=.04;cam.clip_end=3000
    r=sc.render;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100;r.use_persistent_data=True;c=sc.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE'
    c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=4;c.transparent_max_bounces=10;c.sample_clamp_indirect=6;c.caustics_reflective=c.caustics_refractive=False;c.use_light_tree=tree;c.blur_glossy=.5
    v=sc.view_settings;v.view_transform='AgX';v.look='AgX - Medium High Contrast';v.exposure=0;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';return sc,co,cam
def door(z,x):
    """Door angle for a camera at x,z, as on the web page: it opens as you reach it."""
    return max(0.,min(1.,(-8.2-z)/1.5))*1.6 if 96<x<99.5 and z<-8.2 else 0.
def aim(co,cam,p,fov): e,l=cv(p[:3]),cv(p[3:]);co.location=e;cam.angle_y=math.radians(fov);co.rotation_euler=(l-e).to_track_quat('-Z','Y').to_euler();bpy.data.objects['hinge'].rotation_euler=(0,0,-door(p[2],p[0]))
if __name__=='__main__':
    sc,co,cam=setup(int(sys.argv[1]),KW,KH)
    jobs=[q for q in sys.argv[2:] if ':' in q] or [f'{t}{k:02d}:{u:.6f}' for i,t in enumerate('abcdefg') if t in (sys.argv[2:] or 'abcdefg') for k,u in enumerate(keyframes(i)[:-1]) if k]
    for j in jobs:
        n,u=j.split(':');f=D+f'keys/{n}.png'
        if os.path.exists(f): continue
        p=at(float(u));aim(co,cam,p,KFOV);sc.cycles.use_light_tree=bool(p[2]<-8.4);sc.cycles.samples=int(int(sys.argv[1])*(1.5 if p[2]<-8.4 else 1));sc.render.filepath=D+'keys/_part_%d.png'%os.getpid();t=time.time();bpy.ops.render.render(write_still=True);os.replace(D+'keys/_part_%d.png'%os.getpid(),f);print('key',n,round(time.time()-t,1),'s',flush=True)
