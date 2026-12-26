# compose.py LEG [every=1] [subframes=5]: film frames between two stops, re-projected from the key pictures through exact scene positions
import sys,os,math,time,json,numpy as np,cv2
from walk import *;from gpass import GPass;import bpy
LEG=int(sys.argv[1]);EVERY=int(sys.argv[2]) if len(sys.argv)>2 else 1;SUB=int(sys.argv[3]) if len(sys.argv)>3 else 5;TAG='abcdefg'[LEG];FROM,TO=[int(q) for q in (sys.argv[4] if len(sys.argv)>4 else '0:100000').split(':')]
FW,FH=1080,720;KW,KH=1166,778;KF=(720/2)/math.tan(math.radians(31));KFOV=2*math.degrees(math.atan((KH/2)/KF));cv2.setNumThreads(2)
from keys import door
KDIR=os.environ.get('KEYS','keys');FDIR=os.environ.get('FILM','film');BLANK='BLANK' in os.environ;os.makedirs(D+'dist',exist_ok=True)   # stand-in folders for tests; BLANK: only measure what is seen
def basis(p):
    e=np.array(p[:3],'f8');f=np.array(p[3:],'f8')-e;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);return e,r,u,f
yy,xx=np.mgrid[0:KH,0:KW].astype('f4');RAY=1/np.sqrt(1+((xx-(KW/2-.5))/KF)**2+((yy-(KH/2-.5))/KF)**2)   # distance -> depth along the view
def shape(d):
    """Inverse depth (flat surfaces stay linear in it) and how clean each pixel is: 0 next to an outline, 1 on a surface."""
    v=1/np.maximum(d*RAY,.02);bend=np.abs(cv2.filter2D(v,-1,np.array([[1,1,1],[1,-8,1],[1,1,1]],'f4')/3,borderType=cv2.BORDER_REPLICATE))/v
    near=cv2.dilate((bend>.03).astype('f4'),np.ones((3,3),'u1'));ker=np.ones((3,3),'u1');return v,1-near,cv2.erode(v,ker),cv2.dilate(v,ker)
us=keyframes(LEG);n,U=leg(LEG);g=GPass(FW,FH,D+'scene.blend');sc=g.sc
def setdoor(p): bpy.data.objects['hinge'].rotation_euler=(0,0,-door(p[2],p[0]))
# distance of every key picture
KEY=[];sc.render.resolution_x,sc.render.resolution_y=KW,KH
for k,u in enumerate(us):
    p=at(u);f=D+f'dist/{TAG}_{u:.6f}.npy';setdoor(p)
    if os.path.exists(f): d=np.load(f)
    else: P=g(p[:3],p[3:],KFOV);d=np.linalg.norm(P-np.array(p[:3],'f4'),axis=-1).astype('f4');np.save(f,d)
    c=np.zeros((KH,KW,3),'f4') if BLANK else cv2.imread(D+f'{KDIR}/{TAG}{k:02d}.png').astype('f4')/255;KEY.append((basis(p),c*c,*shape(d),u))
sc.render.resolution_x,sc.render.resolution_y=FW,FH
def project(P,K):
    (e,r,u,f),c,v,clean,lo,hi,_=K;M=np.stack([r,u,f]).astype('f4');q=cv2.transform(P-e.astype('f4'),M);z=np.maximum(q[...,2],1e-3);x=(KW/2-.5+KF*q[...,0]/z).astype('f4');y=(KH/2-.5-KF*q[...,1]/z).astype('f4')
    inside=(q[...,2]>.03)&(x>0)&(x<KW-1)&(y>0)&(y<KH-1);m=lambda a,h:cv2.remap(a,x,y,h,borderMode=cv2.BORDER_REPLICATE)
    off=np.abs(m(v,cv2.INTER_LINEAR)*z-1);same=np.exp(-(off/.012)**2)*(m(clean,cv2.INTER_LINEAR)**2+.004);loose=(m(lo,cv2.INTER_NEAREST)*z<1.015)&(m(hi,cv2.INTER_NEAREST)*z>.985)
    rim=np.clip(np.minimum(np.minimum(x,KW-1-x),np.minimum(y,KH-1-y))/110,0,1);rim=rim*rim*(3-2*rim)+.002   # fade towards the edge of the picture, so that no edge shows on walls
    return m(c,cv2.INTER_CUBIC),inside*(same*rim+loose*.0004*rim+1e-7),z
JIT=[((i*.7548776662+.5)%1-.5,(i*.5698402910+.5)%1-.5) for i in range(64)]
def sample(p,u,seed):
    jx,jy=JIT[seed%64];P=g(p[:3],p[3:],62,(jx*1.25,jy*1.25));k=int(np.clip(np.searchsorted(us,u,side='right')-1,0,len(us)-2));t=float(np.clip((u-us[k])/(us[k+1]-us[k]),0,1));t=t*t*(3-2*t);e=np.array(p[:3],'f4');dn=np.linalg.norm(P-e,axis=-1)
    num=0;den=0
    for j,b in ((k,1-t),(k+1,t)):
        c,w,d=project(P,KEY[j]);w=w*(b+1e-3)*np.clip(dn/d,.4,1.6);num=num+c*w[...,None];den=den+w
    Y,X=np.nonzero(den<3e-5)   # what neither of the two nearest key pictures saw, the next ones may have seen
    if len(Y):
        m=-len(Y)%256;pick=lambda a:np.concatenate([a[Y,X],np.repeat(a[Y[-1:],X[-1:]],m,0)]).reshape((-1,256)+a.shape[2:]);Q=pick(P);dq=pick(dn);nq=0;eq=0
        for j in (k-1,k+2):
            if not 0<=j<len(us): continue
            c,w,d=project(Q,KEY[j]);w=w*.015*np.clip(dq/d,.4,1.6);nq=nq+c*w[...,None];eq=eq+w
        if not np.isscalar(eq): num[Y,X]+=nq.reshape(-1,3)[:len(Y)];den[Y,X]+=eq.reshape(-1)[:len(Y)]
    ok=den>3e-5;col=np.maximum(num/np.maximum(den,1e-12)[...,None],0);return fill(col,ok,np.log(np.maximum(dn,.05)).astype('f4')),ok.astype('f4')
SPIN=[(1.2+44*(i/71)**1.6,i*2.399963) for i in range(72)]
def fill(col,ok,ld):
    """Where no key picture saw the spot, borrow the colour from the same surface right beside it."""
    Y,X=np.nonzero(~ok)
    if not len(Y): return col
    l0=ld[Y,X];num=np.zeros((len(Y),3),'f4');den=np.zeros(len(Y),'f4');far=np.zeros((len(Y),3),'f4');fden=np.zeros(len(Y),'f4')
    for r,an in SPIN:
        y=np.clip(Y+int(round(r*math.sin(an))),0,FH-1);x=np.clip(X+int(round(r*math.cos(an))),0,FW-1);good=ok[y,x];dl=np.abs(ld[y,x]-l0);s=math.exp(-r/9);w=good*np.exp(-(dl/.035)**2)*s;v=good*np.exp(-dl/.25)*s*1e-3;c=col[y,x];num+=c*w[:,None];den+=w;far+=c*v[:,None];fden+=v
    out=col.copy();q=(num+far)/np.maximum(den+fden,1e-12)[:,None];known=(den+fden)>1e-9;out[Y[known],X[known]]=q[known];return out
if BLANK:
    out=[]
    for i in range(0,n+1,EVERY):
        u=U(i);p=at(u);setdoor(p);a,ok=sample(p,u,i*16);gap=1-ok
        if LEG==5: gap=gap*(g.index==0)
        big=cv2.erode(gap,np.ones((7,7),'u1'));out.append((i,int(np.searchsorted(us,u,side='right')-1),100*gap.mean(),100*big.mean()))
    print('leg',TAG,'keys',len(us),'| frame(key):unseen%/wide holes%',' '.join(f'{i}({k}):{a:.1f}/{b:.2f}' for i,k,a,b in out),flush=True);sys.exit()
if __name__=='__main__':
    os.makedirs(D+f'{FDIR}/{TAG}',exist_ok=True);T=time.time();miss=[]
    for i in range(max(0,FROM),min(n,TO)+1,EVERY):
        f=D+f'{FDIR}/{TAG}/{i:04d}.png'
        if os.path.exists(f): continue
        tot=0;leaf=0
        for s in range(SUB):
            q=float(np.clip(i+((s+.5)/SUB-.5)*.4,0,n));u=U(q);p=at(u);setdoor(p);a,ok=sample(p,u,i*16+s);tot=tot+np.maximum(a,0)
            if LEG==5: leaf=leaf+(g.index>0).astype('f4')
            if s==0: miss.append(float(1-ok.mean()))
        o=np.sqrt(np.maximum(tot/SUB,0));direct=D+f'{KDIR}/door_{i:04d}.png'
        if LEG==5 and os.path.exists(direct): # while the door swings, its own pixels come from a direct render
            m=cv2.GaussianBlur(cv2.dilate(leaf/SUB,np.ones((3,3),'u1')),(0,0),1.)[...,None];o=o*(1-m)+cv2.imread(direct).astype('f4')/255*m
        bl=cv2.GaussianBlur(o,(0,0),.9);o=np.clip(o+(o-bl)*.35,0,1);cv2.imwrite(f,(o*255+.5).astype('u1'))
    print('leg',TAG,'frames',len(miss),'unseen share mean/max',round(np.mean(miss),5),round(max(miss),5),'s/frame',round((time.time()-T)/max(1,len(miss)),2),flush=True)
