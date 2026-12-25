# Summer cumulus drawn by marching rays through layered noise; saved as light + cover for the sky dome.
import numpy as np, time, sys
from scipy import ndimage as nd
from paths import *;D+='tex/';t0=time.time();rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 7)
N=112
COVER=float(sys.argv[4]) if len(sys.argv)>4 else .42
def vol(freqs,amps):
    out=np.zeros((N,)*3,np.float32)
    for f,a in zip(freqs,amps):
        g=rng.standard_normal((f,)*3).astype('f4');k=N/f;g=np.pad(g,2,mode='wrap');z=nd.zoom(g,k,order=3,mode='nearest',grid_mode=True);c=int(round(2*k));out+=a*z[c:c+N,c:c+N,c:c+N]
    return (out-out.mean())/out.std()
def worley(cells):
    p=(np.stack(np.meshgrid(*[np.arange(cells)]*3,indexing='ij'),-1)+rng.random((cells,)*3+(3,))).reshape(-1,3)/cells
    q=(np.stack(np.meshgrid(*[np.arange(N)]*3,indexing='ij'),-1)+.5).reshape(-1,3)/N
    from scipy.spatial import cKDTree
    d,_=cKDTree(p%1.0,boxsize=1.0).query(q,workers=4);return (1-np.clip(d*cells/1.0,0,1)).reshape((N,)*3).astype('f4')
A=vol([5,10,20],[1,.55,.3]);C2=vol([3,6,12,24],[1,.6,.4,.22])
F1=worley(7);F2=worley(14);F3=worley(28)
def samp(V,P,per):
    q=(P/per)%1.0*N;return nd.map_coordinates(V,q.reshape(-1,3).T,order=1,mode='grid-wrap').reshape(P.shape[:-1])
BASE,TOP=1150.,2000.
def dens(P,fine=True):
    h=np.clip((P[...,2]-BASE)/(TOP-BASE),0,1);flat=np.stack([P[...,0],P[...,1],P[...,0]*0+700],-1)
    cov=np.clip((samp(C2,flat,11000.)-COVER)*.62,0,1.0)
    body=cov-1.02*h**1.15-.10*np.clip(.06-h,0,1)*20*.5
    puff=1-samp(F1,P,1500.)*1.15
    d=body-puff*(.16+.16*h)
    if fine: d=d-(1-samp(F2,P,820.)*1.1)*(.07+.10*h)-(1-samp(F3,P,430.)*1.1)*.055
    return np.clip(d*5.5,0,1)*(h>0)*(h<1)
EL=np.radians(46);SA=np.radians(180+44+318);S=np.array([np.cos(EL)*np.cos(SA),np.cos(EL)*np.sin(SA),np.sin(EL)])
WP,HP=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (3072,512)   # azimuth x elevation 0..60 degrees, denser near the horizon
az=(np.arange(WP)+.5)/WP*2*np.pi;el=np.radians(1.2)+(np.radians(72)-np.radians(1.2))*((np.arange(HP)+.5)/HP)**1.35
def rows(r):
    e=el[r][:,None];d=np.stack([np.cos(e)*np.cos(az)[None],np.cos(e)*np.sin(az)[None],np.repeat(np.sin(e),WP,1)],-1).astype('f4')
    t0_=(BASE/d[...,2]);t1=(TOP/d[...,2]);n=44;dt=(t1-t0_)/n;T=np.ones(d.shape[:2],'f4');L=np.zeros(d.shape[:2],'f4');Am=np.zeros(d.shape[:2],'f4');dist=np.zeros(d.shape[:2],'f4');jit=rng.random(d.shape[:2])
    for i in range(n):
        P=d*(t0_+(i+jit)*dt)[...,None];q=dens(P);m=q>0
        if not m.any(): continue
        sig=q*.011;tau=np.zeros_like(q)
        for s,wt in ((60,80),(160,130),(340,230)): tau+=dens(P+S*s,s<200)*wt*.011
        beer=np.exp(-tau)*.75+np.exp(-tau*.22)*.28;pw=1-np.exp(-q*5.);cosv=(d@S);g=.55;ph=.55+.55*(1-g*g)/(1+g*g-2*g*cosv)**1.5*.6
        a=1-np.exp(-sig*np.minimum(dt,120.));hh=np.clip((P[...,2]-BASE)/(TOP-BASE),0,1)
        L+=T*a*beer*(.55+.45*pw)*ph;Am+=T*a*(.45+.55*hh);dist+=T*a*(t0_+i*dt);T*=1-a
    return L,Am,1-T,dist
from concurrent.futures import ThreadPoolExecutor
ch=np.array_split(np.arange(HP),16)
with ThreadPoolExecutor(4) as ex: R=list(ex.map(rows,ch))
L,Am,Al,Di=[np.concatenate([r[i] for r in R]) for i in range(4)]
Di=Di/np.maximum(Al,1e-4);fade=np.exp(-Di/15000.)
np.savez(D+'clouds.npz',L=L.astype('f2'),Am=Am.astype('f2'),Al=(Al*fade).astype('f2'),el=el.astype('f4'));print('clouds',round(time.time()-t0,1),'s cover',float((Al>.3).mean()))
