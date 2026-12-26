# Plane trees grown branch by branch, with every leaf as its own small shape. Saves plain arrays for build.py.
import numpy as np, math, sys
from paths import *
UP=np.array([0,0,1.])
def unit(v): return v/(np.linalg.norm(v)+1e-9)
def side(d,ang,spin):
    a=np.array([1,0,0.]) if abs(d[2])>.9 else UP
    u=unit(np.cross(d,a));v=np.cross(d,u);r=u*math.cos(spin)+v*math.sin(spin)
    return unit(d*math.cos(ang)+r*math.sin(ang))
def tree(seed,H=8.8,fork=2.5,R=.17,crown=3.3,dens=1.0,leaf=.15):
    g=np.random.default_rng(seed);tubes=[];L=[]
    def path(p,d,length,r0,r1,step,wob,lift):
        n=max(2,int(length/step));P=[p];d=unit(d)
        for i in range(n):
            d=unit(d+g.normal(0,wob,3)+UP*lift);P.append(P[-1]+d*length/n)
        P=np.array(P);t=np.linspace(0,1,len(P));return P,r0+(r1-r0)*t**.8
    def leaves(P,every,spread=1.):
        seg=np.linalg.norm(np.diff(P,axis=0),axis=1);tot=seg.sum();c=np.r_[0,np.cumsum(seg)]
        k=max(1,int(tot/every*dens))
        for s in np.sort(g.uniform(.08,1,k))*tot:
            i=min(len(seg)-1,np.searchsorted(c,s)-1);i=max(i,0);p=P[i]+(P[i+1]-P[i])*((s-c[i])/seg[i]);d=unit(P[i+1]-P[i])
            L.append((p,side(d,g.uniform(.7,1.3)*spread,g.uniform(0,6.28))))
        L.append((P[-1],unit(P[-1]-P[-2])))
    lean=g.normal(0,.05,3);trunk,tr=path(np.zeros(3),UP+lean*UP[::-1],H*.8,R,.03,.3,.035,.05);tubes.append((trunk,tr,10))
    zs=[];z=fork
    while z<H*.78: zs.append(z);z+=g.uniform(.34,.58)
    spin=g.uniform(0,6)
    for z in zs:
        i=np.searchsorted(trunk[:,2],z);i=min(i,len(trunk)-1);p=trunk[i];f=(z-fork)/(H*.78-fork)
        spin+=2.4+g.normal(0,.35);reach=crown*(math.sin(math.pi*(.2+.68*(1-abs(f-.32)**1.3)))**.8)*(1-.42*f)*g.uniform(.82,1.12)
        d=side(UP,math.radians(66-34*f+g.normal(0,6)),spin)
        limb,lr=path(p,d,reach*1.1,max(.03,tr[i]*.62),.012,.24,.085,.05);tubes.append((limb,lr,6))
        s=.3;n=len(limb);alt=1
        for j in range(max(1,int(n*.18)),n):
            for _ in range(1+(g.random()<.55)):
                q=limb[j];dd=unit(limb[j]-limb[j-1]);alt=-alt;w=(1-j/n)
                sub,sr=path(q,side(dd,g.uniform(.6,1.05),(0 if alt>0 else math.pi)+g.normal(0,.8)),(.45+1.15*w)*g.uniform(.7,1.2),lr[j]*.55+.003,.004,.16,.12,.045);tubes.append((sub,sr,4))
                for m in range(1,len(sub)):
                    if g.random()<.92:
                        tw,twr=path(sub[m],side(unit(sub[m]-sub[m-1]),g.uniform(.5,1.1),g.uniform(0,6.28)),g.uniform(.18,.5),.0045,.002,.1,.14,.02);tubes.append((tw,twr,3));leaves(tw,.05)
                leaves(sub[len(sub)//2:],.09)
    # branches as tubes
    V=[];F=[];o=0
    for P,r,k in tubes:
        T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
        a=np.where(np.abs(T[:,2:3])>.95,[[1,0,0]],[[0,0,1]]);u=np.cross(T,a);u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(T,u)
        an=np.arange(k)/k*2*math.pi;ring=P[:,None]+r[:,None,None]*(u[:,None]*np.cos(an)[None,:,None]+v[:,None]*np.sin(an)[None,:,None])
        V.append(ring.reshape(-1,3));n=len(P);i=np.arange(n-1)[:,None]*k;j=np.arange(k)[None];jj=(j+1)%k
        F.append((np.stack([i+j,i+jj,i+k+jj,i+k+j],-1).reshape(-1,4))+o);o+=n*k
    V=np.concatenate(V);F=np.concatenate(F)
    # leaves: five-lobed outline, folded along the middle and drooping at the tip
    out=np.array([[0,-.08],[.24,-.02],[.50,.12],[.30,.30],[.44,.62],[.17,.60],[0,1.0],[-.17,.60],[-.44,.62],[-.30,.30],[-.50,.12],[-.24,-.02]]);mid=np.array([0,.34])
    shape=np.r_[[mid],out];tri=np.array([[0,i,i%12+1] for i in range(1,13)])
    n=len(L);P=np.array([l[0] for l in L]);O=np.array([l[1] for l in L]);size=leaf*g.uniform(.62,1.15,n)
    nor=UP*1.0+g.normal(0,.52,(n,3))+O*.35;nor/=np.linalg.norm(nor,axis=1)[:,None]
    y=O+np.array([0,0,-.35])+g.normal(0,.25,(n,3));y-=nor*(y*nor).sum(1)[:,None];y/=np.linalg.norm(y,axis=1)[:,None];x=np.cross(y,nor)
    sx,sy=shape[:,0],shape[:,1];fold=g.uniform(.05,.5,n);droop=g.uniform(.0,.35,n)
    zz=np.abs(sx)[None]*fold[:,None]-(sy**2)[None]*droop[:,None]
    base=P+O*(.04)
    lv=base[:,None]+size[:,None,None]*(x[:,None]*sx[None,:,None]+y[:,None]*sy[None,:,None]+nor[:,None]*zz[...,None])
    lf=tri[None]+np.arange(n)[:,None,None]*len(shape)
    depth=np.linalg.norm((P-np.array([0,0,H*.62]))/np.array([crown,crown,H*.38]),axis=1)
    tint=np.clip(.5+.22*g.normal(0,1,n)+.28*(depth-.7),0,1)
    return dict(bv=V.astype('f4'),bf=F.astype('i4'),lv=lv.reshape(-1,3).astype('f4'),lf=lf.reshape(-1,3).astype('i4'),tint=np.repeat(tint,len(shape)).astype('f4'),n=n)
def bush(seed,n=2600,leaf=.05):
    g=np.random.default_rng(seed);d=g.normal(0,1,(n,3));d/=np.linalg.norm(d,axis=1)[:,None];d[:,2]=np.abs(d[:,2])*1.0-.15
    r=g.uniform(.55,1,n)**.5;P=d*r[:,None]*.5;P*=(1+.16*np.sin(d[:,0:1]*7+seed)*np.cos(d[:,1:2]*6))
    shape=np.array([[0,0],[.28,.35],[.2,.75],[0,1],[-.2,.75],[-.28,.35]]);tri=np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5]])
    nor=d+g.normal(0,.6,(n,3))+UP*.5;nor/=np.linalg.norm(nor,axis=1)[:,None];y=d+g.normal(0,.7,(n,3));y-=nor*(y*nor).sum(1)[:,None];y/=np.linalg.norm(y,axis=1)[:,None];x=np.cross(y,nor)
    s=leaf*g.uniform(.6,1.2,n);lv=P[:,None]+s[:,None,None]*(x[:,None]*shape[None,:,0:1]+y[:,None]*shape[None,:,1:2]+nor[:,None]*(np.abs(shape[None,:,0:1])*.4))
    lf=tri[None]+np.arange(n)[:,None,None]*6;tint=np.clip(.35+.5*r-.2+g.normal(0,.15,n),0,1)
    return dict(lv=lv.reshape(-1,3).astype('f4'),lf=lf.reshape(-1,3).astype('i4'),tint=np.repeat(tint,6).astype('f4'),n=n)
w=sys.argv[1]
if w.startswith('t'):
    i=int(w[1:]);t=tree(20+i,dens=[2.3,2.2,2.3,2.1][i],leaf=.155,H=[9.2,10.,8.8,7.8][i],crown=[4.1,4.4,3.8,3.2][i],fork=[2.5,2.8,2.4,2.3][i]);np.savez(D+f'tree{i}.npz',**t)
else:
    i=int(w[1:]);t=bush(50+i,leaf=[.05,.075][i]);np.savez(D+f'bush{i}.npz',**t)
print(w,'leaves',t['n'],'triangles',len(t['lf'])+2*len(t.get('bf',[])))
