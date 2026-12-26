# Drawn paving, brick and tile maps (colour + height), so nothing is copied from photos.
import numpy as np, sys, os
from PIL import Image
from scipy import ndimage as nd
from paths import *;D+='tex/'
def noise(n,scale,rng,octaves=4):
    out=np.zeros((n,n),np.float32);amp=1;tot=0
    for o in range(octaves):
        k=max(2,int(round(scale*2**o)))
        if k>n: break
        g=rng.standard_normal((k,k)).astype(np.float32)
        g=np.pad(g,3,mode='wrap');z=nd.zoom(g,n/k,order=3,mode='nearest',grid_mode=True)
        c=int(round(3*n/k));out+=amp*z[c:c+n,c:c+n];tot+=amp;amp*=.55
    out-=out.mean();return out/out.std()
def save(name,col,h):
    Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8)).save(D+name+'_c.png')
    h=(h-h.min())/(h.max()-h.min());Image.fromarray((h*65535).astype(np.uint16)).save(D+name+'_h.png')
def hexc(s): return np.array([int(s[i:i+2],16)/255 for i in (0,2,4)],np.float32)
def layout(n,units,bricks):
    """bricks: (x,y,w,h) in units, wrapped. Returns id, distance to edge (units), local coords."""
    s=n/units;idm=np.full((n,n),-1,np.int32);dist=np.zeros((n,n),np.float32);u=np.zeros((n,n),np.float32);v=np.zeros((n,n),np.float32)
    for i,(x,y,w,h) in enumerate(bricks):
        X=np.arange(int(round(x*s)),int(round((x+w)*s)));Y=np.arange(int(round(y*s)),int(round((y+h)*s)))
        lx=(X+.5)/s-x;ly=(Y+.5)/s-y
        d=np.minimum(np.minimum(lx,w-lx)[None,:],np.minimum(ly,h-ly)[:,None])
        ix=np.ix_(Y%n,X%n);idm[ix]=i;dist[ix]=d;u[ix]=(lx/w*2-1)[None,:];v[ix]=(ly/h*2-1)[:,None]
    return idm,dist,u,v
def pave(name,n,units,unit_mm,bricks,colors,joint,seed,joint_mm=3,bevel=5,var=.055,rough=.35,tilt=1.0):
    rng=np.random.default_rng(seed);idm,dist,u,v=layout(n,units,bricks);assert idm.min()>=0,name
    # wobble the edges a little so joints are not ruler straight
    d=dist*unit_mm+noise(n,40,rng,3)*.55
    k=len(bricks);base=np.stack([hexc(c) for c in colors])[rng.integers(0,len(colors),k)]
    base=base*(1+rng.normal(0,var,(k,1)))+rng.normal(0,.0028,(k,3))
    col=base[idm].astype(np.float32)
    fine=noise(n,220,rng,3);mid=noise(n,24,rng,4);big=noise(n,3,rng,3)
    sc=1 if rough>.1 else .25;col*=(1+sc*(.05*fine+.05*mid+.03*big))[...,None]
    pits=(noise(n,400,rng,2)>2.45*(1 if rough>.1 else 9));col[pits]*=.72
    edge=np.clip((d-joint_mm/2)/bevel,0,1);edge=edge*edge*(3-2*edge)
    grime=np.exp(-np.clip(d-joint_mm/2,0,None)/9)*(.5+.5*np.clip(mid*.5+.5,0,1))
    col*=(1-.28*grime)[...,None]
    j=hexc(joint)*(1+.16*fine+.12*mid)[...,None]
    m=np.clip((d-joint_mm/2)/1.2,0,1)[...,None];col=j*(1-m)+col*m
    a=rng.normal(0,.35*tilt,(k,));b=rng.normal(0,.35*tilt,(k,));c=rng.normal(0,.5*tilt,(k,))
    h=edge*3.2+(a[idm]*u+b[idm]*v+c[idm])*edge+rough*fine*.45*edge+rough*mid*.5*edge-1.2*pits*edge
    save(name,col,h.astype(np.float32));print(name,'height range mm',float(h.max()-h.min()))
def herring(U):
    out=[]
    seen=set()
    for q in range(-U,2*U):
        for m in range(-U,U):
            for b in ((q+2*m,q-2*m,2,1),(q+2*m+2,q-2*m-1,1,2)):
                key=(b[0]%U,b[1]%U,b[2])
                if key not in seen: seen.add(key);out.append((b[0]%U,b[1]%U,b[2],b[3]))
    return out
def running(U,w=2,h=1): return [(c*w+(r%2)*w/2,r*h,w,h) for r in range(int(U/h)) for c in range(int(U/w))]
which=sys.argv[1:]
if 'foot' in which: pave('foot',2048,16,100,herring(16),['756c68','6c6360','7f7571','615a58','877b75','71655f'],'4b4541',5,tilt=1.2)
if 'red' in which: pave('red',2048,16,100,herring(16),['9c7565','8f6959','a88172','946f61','b08a79'],'6b5548',6)
if 'plaza' in which: pave('plaza',2048,16,100,running(16),['b7a495','ad998b','bfae9f','a8968a','c4b2a2','b3a196'],'847567',7,tilt=.7,var=.045)
if 'brick' in which: pave('brick',2048,16,1920/16,running(16,2,.6875/1.0) if False else running(16),['8a5642','7c4a39','965f4a','74432f','9f6a53','834f3f'],'b5a796',8,joint_mm=9,bevel=3,tilt=.5)
if 'mosaic' in which: pave('mosaic',2048,16,100,[(c,r,1,1) for r in range(16) for c in range(16)],['d0c4b7','9f9085','bfab9d','dcd2c7','8d7f76'],'7d7067',9,tilt=.8,var=.05)
if 'tile' in which: pave('tile',1536,4,300,[(c*2+(r%2),r,2,1) for r in range(4) for c in range(2)],['cfccc5','d3d0ca','cac7c0'],'9b9892',10,joint_mm=3,bevel=1.5,var=.012,rough=.06,tilt=.12)
