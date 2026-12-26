# render.py WIDTH HEIGHT SAMPLES job [job ...]   job = name=stop:N[:fov] | name=view:ex,ey,ez>lx,ly,lz[:fov] | name=pano:N   (web coordinates)
import bpy,sys,math,time,json,os
from mathutils import Vector
from paths import *;a=sys.argv[1:];t=time.time();bpy.ops.wm.open_mainfile(filepath=os.environ.get('BLEND',D+'scene.blend'));sc=bpy.context.scene;W=world()
w,h,spp=int(a[0]),int(a[1]),int(a[2]);cv=lambda q:Vector((float(q[0]),-float(q[2]),float(q[1])))
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.sensor_fit='VERTICAL';cam.clip_start=.04;cam.clip_end=3000
r=sc.render;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100;r.use_persistent_data=True;c=sc.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=float(os.environ.get('NOISE','.03'));c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE'
c.max_bounces=5;c.diffuse_bounces=int(os.environ.get('DB','2'));c.glossy_bounces=3;c.transmission_bounces=4;c.transparent_max_bounces=10;c.sample_clamp_indirect=6;c.caustics_reflective=False;c.caustics_refractive=False;c.use_light_tree=os.environ.get('TREE','0')=='1';c.blur_glossy=.5
v=sc.view_settings;v.view_transform='AgX';v.look='AgX - '+os.environ.get('LOOK','Medium High Contrast');v.exposure=float(os.environ.get('EXP','0'))
for q in filter(None,os.environ.get('HIDE','').split(',')): bpy.data.collections[q].hide_render=True
print('loaded',round(time.time()-t,1))
for j in a[3:]:
    name,job=j.split('=');p=job.split(':');fov=52.
    if p[0]=='stop': q=W['route']['poses'][int(p[1])-1];e,l=cv(q['eye']),cv(q['look']);fov=float(p[2]) if len(p)>2 else 52.
    elif p[0]=='view': e,l=[cv(x.split(',')) for x in p[1].split('>')];fov=float(p[2]) if len(p)>2 else 52.
    elif p[0]=='orbit':
        tx,ty,tz,yaw,tilt,dist=[float(q) for q in p[1].split(',')];fov=float(p[2]);l=Vector((tx,-tz,ty));yw,tl=math.radians(yaw),math.radians(tilt);e=l+Vector((-math.sin(yw)*math.cos(tl),-math.cos(yw)*math.cos(tl),math.sin(tl)))*dist
    elif p[0]=='pano': q=W['route']['poses'][int(p[1])-1];e=cv(q['eye'])
    co.location=e
    if p[0]=='pano': cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';co.rotation_euler=(math.pi/2,0,-math.pi/2)
    else: cam.type='PERSP';cam.angle_y=math.radians(fov);co.rotation_euler=(l-e).to_track_quat('-Z','Y').to_euler()
    sc.view_settings.exposure=float(os.environ.get('EXP','0'))
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA' if r.film_transparent else 'RGB';r.filepath=D+'out/'+name+'.png';t=time.time();bpy.ops.render.render(write_still=True);print('rendered',name,round(time.time()-t,1),'s',flush=True)
