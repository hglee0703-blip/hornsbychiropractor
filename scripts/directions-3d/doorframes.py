# The frames in which the glass door swings open, rendered directly, only where the door is: python doorframes.py SPP [first last]
import sys
from keys import *
from bpy_extras.object_utils import world_to_camera_view as proj
def leaf():
    hg=bpy.data.objects['hinge'];return [o for o in bpy.data.objects if o.type=='MESH' and hg in [q for q in iter_up(o)]]
def iter_up(o):
    while o: yield o;o=o.parent
if __name__=='__main__':
    spp=int(sys.argv[1]);a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (38,64);n,U=leg(5);sc,co,cam=setup(spp,1080,720,tree=True);L=leaf();r=sc.render;r.use_border=True;r.use_crop_to_border=False
    for k in range(a,b+1):
        f=D+f'keys/door_{k:04d}.png'
        if os.path.exists(f): continue
        aim(co,cam,at(U(k)),62);bpy.context.view_layer.update();P=[proj(sc,co,o.matrix_world@Vector(c)) for o in L for c in o.bound_box];m=.03
        if min(p.z for p in P)<.05: box=(0,1,0,1)
        else: box=(max(0,min(p.x for p in P)-m),min(1,max(p.x for p in P)+m),max(0,min(p.y for p in P)-m),min(1,max(p.y for p in P)+m))
        r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=box;r.filepath=D+'keys/_door_%d.png'%os.getpid();t=time.time();bpy.ops.render.render(write_still=True);os.replace(r.filepath,f);print('door',k,round(time.time()-t,1),'s','box',[round(q,2) for q in box],flush=True)
