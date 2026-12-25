# stills.py photo|around W H SPP stop [stop ...]   photo: the forward view (a little wider than needed), around: all the way round, 62 degrees up and down
import sys,os,math,time
from keys import *
if __name__=='__main__':
    kind,w,h,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);sc,co,cam=setup(spp,w,h);OUT=os.environ.get('OUT',D+'stills/');os.makedirs(OUT,exist_ok=True)
    for s in sys.argv[5:]:
        i=int(s);p=at(STOPS[i-1]);aim(co,cam,p,KFOV);inside=bool(p[2]<-8.4);sc.cycles.use_light_tree=inside;sc.cycles.samples=int(spp*(1.6 if inside else 1))
        if kind=='around':
            cam.type='PANO';q=cam if hasattr(cam,'latitude_max') else cam.cycles;cam.panorama_type='EQUIRECTANGULAR' if hasattr(cam,'panorama_type') else None;q.latitude_min=-math.radians(62);q.latitude_max=math.radians(62);co.rotation_euler=(math.pi/2,0,-math.pi/2)
        f=OUT+f'{kind}{i}.png';sc.render.filepath=OUT+f'_{os.getpid()}.png';t=time.time();bpy.ops.render.render(write_still=True);os.replace(sc.render.filepath,f);
        if kind=='photo':   # the same picture, smaller, serves the film as a key picture
            from PIL import Image;im=Image.open(f);small=im.resize((KW,KH),Image.LANCZOS)
            for leg_ in (i-2,i-1):
                if 0<=leg_<7: n=len(keyframes(leg_));small.save(D+'keys/%s%02d.png'%('abcdefg'[leg_],n-1 if leg_==i-2 else 0))
        print('still',kind,i,round(time.time()-t,1),'s',flush=True)
