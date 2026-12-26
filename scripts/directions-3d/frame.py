# Fit the bird's-eye camera around the model, and place the route and pins on the finished pictures.
import math,json,numpy as np
from paths import *;W=world()
X0,X1,Z0,Z1,XS,ZS=-27.,121.,-29.95,26.,31.,15.2
BOX=[(x,y,z) for x,z in ((X0,Z1),(XS,Z1),(XS,ZS),(X1,ZS),(X1,Z0),(X0,Z0)) for y in (-3.4,0)]+[(x,y,z) for x,z,y in ((33,-29,9.9),(20,-29,9.9),(31,-11,10.5),(69,-29,10.5),(121,-29,11.2),(121,-13,10.3),(70,-29,11),(12,21,9.9),(0,0,11.5),(75,11,9),(119,11,9),(-15,-29,9.9))]
BOX=np.array(BOX,'f8')
def cam(target,yaw,tilt,dist,fov):
    y,t=math.radians(yaw),math.radians(tilt);e=np.array(target)+np.array([-math.sin(y)*math.cos(t),math.sin(t),math.cos(y)*math.cos(t)])*dist;f=np.array(target)-e;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);return e,r,u,f,math.tan(math.radians(fov)/2)
def proj(P,c,aspect):
    """Picture position, 0..1 from the top left."""
    e,r,u,f,t=c;d=np.atleast_2d(P)-e;z=d@f;return np.c_[.5+(d@r)/z/t/aspect/2,.5-(d@u)/z/t/2]
def fit(yaw,tilt,fov,margin=(.03,.03,.03,.03),aspect=None):
    """margin: left, top, right, bottom as a share of the picture."""
    tg=np.array([55.,0,-6]);dist=250.;a=aspect or 1.8
    for _ in range(60):
        c=cam(tg,yaw,tilt,dist,fov);q=proj(BOX,c,a);lo,hi=q.min(0),q.max(0)
        if aspect is None: a=a*((hi[0]-lo[0])/(1-margin[0]-margin[2]))/((hi[1]-lo[1])/(1-margin[1]-margin[3]));continue_=True
        s=max((hi[0]-lo[0])/(1-margin[0]-margin[2]),(hi[1]-lo[1])/(1-margin[1]-margin[3]));dist*=1+(s-1)*.8
        off=((lo+hi)/2-np.array([(margin[0]+1-margin[2])/2,(margin[1]+1-margin[3])/2]));e,r,u,f,t=c;tg=tg+r*off[0]*2*t*a*dist*.8-u*off[1]*2*t*dist*.8/1.;k=tg[1]/f[1];tg=tg-f*k
    return dict(target=[round(float(v),3) for v in tg],yaw=yaw,tilt=tilt,dist=round(float(dist),2),fov=fov,aspect=round(float(a),4))
if __name__=='__main__':
    for n,y,t,f in (('wide',30,44,22),('wide2',24,42,22),('tall',60,48,26),('tall2',66,52,26)):
        c=fit(y,t,f);q=proj(BOX,cam(c['target'],y,t,c['dist'],f),c['aspect']);print(n,c,q.min(0).round(3),q.max(0).round(3))
        P=proj(np.array([[0,0,0],[34,0,0],[73,0,-5.4],[81.5,0,-7.6],[93.4,0,-4.7],[97.9,0,-5.6],[98,8.5,-14],[104,8.5,-12]]),cam(c['target'],y,t,c['dist'],f),c['aspect']);print('   pins',P.round(3).tolist())
    print('--- from the clinic side')
    P3=np.array([[0,0,0],[34,0,0],[73,0,-5.4],[81.5,0,-7.6],[93.4,0,-4.7],[97.9,0,-5.6],[98,8.5,-14],[104,8.5,-12]])
    for n,y,t,f,w in (('wide',-26,40,34,1100),('wide2',-32,38,40,1100),('tall',-60,46,40,380),('tall2',-66,46,50,380)):
        c=fit(y,t,f);q=proj(P3,cam(c['target'],y,t,c['dist'],f),c['aspect'])*np.array([w,w/c['aspect']]);print(n,c);print('   pins px',q.round(0).tolist())
