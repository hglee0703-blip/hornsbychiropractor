# The camera path in time: same route as the web page, with a gentle start and stop on every leg.
import json,os,numpy as np
from paths import *
W=world();PATH=np.array(W['route']['path'],'f8');EFF=np.array(W['route']['effort'],'f8');STOPS=W['route']['stops'];FPS=30
def at(u):
    x=np.clip(u,0,1)*900;i=min(int(x),899);f=x-i;return PATH[i]*(1-f)+PATH[i+1]*f
_n=np.arange(901)/900
def _bump(c,w): t=np.clip(1-np.abs(_n-c)/w,0,1);return t*t*(3-2*t)   # BUMP
PATH[:,4]+=1.0*_bump(0,.08)+.56*_bump(.6,.05)   # look a little higher at stops 1 and 6, so nothing is cut off on wide screens
eff=lambda u:float(np.interp(u,np.arange(901)/900,EFF));inv=lambda e:float(np.interp(e,EFF,np.arange(901)/900))
def ease(t,a=.22):
    """Constant speed with soft ends (a = share of the time spent speeding up or slowing down)."""
    t=np.clip(t,0,1);v=1/(1-a)
    f=lambda x:v*(x*x/(2*a)-0) if x<a else v*(x-a/2)
    return f(t) if t<=1-a else 1-f(1-t)
# Turning the head costs more time than in the web version, so nothing whips past.
_d=np.linalg.norm(np.diff(PATH[:,:3],axis=0),axis=1);_L=PATH[:,3:]-PATH[:,:3];_L/=np.linalg.norm(_L,axis=1)[:,None];TURN=np.arccos(np.clip((_L[1:]*_L[:-1]).sum(1),-1,1));EFF=np.r_[0,np.cumsum(_d+TURN*6)]
SECS=[6.2,4.8,2.6,3.4,2.0,3.4,7.0]
SPACE=[(3.4,30),(3.4,30),(1.6,28),(1.9,28),(1.3,26),(1.05,26),(1.2,30)]   # metres, degrees between key pictures
for _q in os.environ.get('SPACE','').split():   # for tests: leg:metres:degrees
    _i,_a,_b=_q.split(':');SPACE[int(_i)]=(float(_a),float(_b))
MORE=[(.295,.35,2.),(.600,.640,1.8),(.660,.672,1.6),(.672,.700,2.4),(.700,.760,2.)]   # where things pass close by, key pictures sit closer together
def keyframes(i):
    a,b=STOPS[i],STOPS[i+1];us=np.linspace(a,b,1600);P=np.array([at(u) for u in us]);d=np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1);L=P[:,3:]-P[:,:3];L/=np.linalg.norm(L,axis=1)[:,None];tu=np.degrees(np.arccos(np.clip((L[1:]*L[:-1]).sum(1),-1,1)))
    more=np.ones(len(d));mid=(us[1:]+us[:-1])/2
    for u0,u1,f in MORE: more[(mid>u0)&(mid<u1)]=f
    c=np.r_[0,np.cumsum((d/SPACE[i][0]+tu/SPACE[i][1])*more)];n=max(2,int(np.ceil(c[-1])));return [float(np.interp(k*c[-1]/n,c,us)) for k in range(n+1)]
def leg(i):
    n=round(SECS[i]*FPS);a,b=eff(STOPS[i]),eff(STOPS[i+1]);return n,lambda k:inv(a+(b-a)*ease(k/n))   # k may be fractional (0..n)
if __name__=='__main__':
    print('key pictures',[len(keyframes(i)) for i in range(7)],sum(len(keyframes(i))-1 for i in range(7))+1)
    for i in range(7):
        n,u=leg(i);P=np.array([at(u(k)) for k in range(n+1)]);d=np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1);L=P[:,3:]-P[:,:3];L/=np.linalg.norm(L,axis=1)[:,None];tu=np.degrees(np.arccos(np.clip((L[1:]*L[:-1]).sum(1),-1,1)))
        print(i+1,'->',i+2,'frames',n,'metres',round(d.sum(),1),'top speed m/s',round(d.max()*FPS,1),'top turn deg/s',round(tu.max()*FPS,1))
