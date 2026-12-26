# Writes directions-map.js: where the route and the numbers sit on the two bird's-eye pictures, and where each photo looks.
import json,math
from frame import *
P=np.array(W['route']['path'],'f8')[:,:3].copy();P[:,1]-=1.62;P[:,1]=np.maximum(P[:,1],0)+.12
SPOTS=np.array([[0,2.2,0],[34,.1,0],[73,.1,-5.4],[81.5,.1,-7.4],[93.4,.1,-4.7],[97.9,.1,-6.2],[97.9,3.2,-13.4],[103.9,4.6,-12.0]])
SPOTS[0]=[-12,.12,6.5]
CAMS=dict(wide=((-34,42,40),(2000,None),(112,166)),tall=((-70,48,58),(1200,None),(96,166)))
# Numbers sit off their spot, in pixels of a stage 1100 (wide) or 325 (tall) across.
OFF=dict(wide=(1100,[(-52,34),(-34,62),(-30,72),(-14,88),(6,102),(52,86),(-6,-74),(58,-62)]),tall=(325,[(5,-30),(-58,18),(-92,3),(-96,31),(-91,43),(-88,74),(52,-62),(80,-32)]))
def thin(q,tol=.35):
    """Drop points that a straight line already covers."""
    if len(q)<3: return q
    a,b=q[0],q[-1];n=np.array([-(b-a)[1],(b-a)[0]]);L=np.linalg.norm(n)+1e-9;d=np.abs((q-a)@n)/L;i=int(d.argmax())
    return np.vstack([q[[0]],q[[-1]]]) if d[i]<tol else np.vstack([thin(q[:i+1],tol)[:-1],thin(q[i:],tol)])
path=lambda q:'M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in thin(q))
out={}
for n,((y,t,f),(w,_),(h0,h1)) in CAMS.items():
    c=fit(y,t,f);h=round(w/c['aspect']);C=cam(c['target'],y,t,c['dist'],f);px=lambda q:proj(q,C,w/h)*np.array([w,h])
    s0=int(W['route']['stops'][0]*900);q=px(P);seen=path(q[s0:h0+1])+path(q[h1:571]);hid=path(q[h0:h1+1])+path(q[570:901])
    ref,o=OFF[n];s=px(SPOTS);b=s+np.array(o,'f8')*w/ref
    out[n]=dict(name='map-'+n,size=[w,h],seen=seen,hidden=hid,pins=np.c_[s,b].round().astype(int).tolist());T=c['target'];print(n,f"orbit:{T[0]},{T[1]},{T[2]},{y},{t},{c['dist']}:{f}",w,h)
ahead=[]
from walk import at,STOPS
for s in STOPS: q=at(s);d=q[3:]-q[:3];ahead.append([round(math.atan2(d[2],d[0]),4),round(math.atan2(d[1],math.hypot(d[0],d[2])),4)])
js='''// Positions on the two bird's-eye pictures, in their own pixels. Written by a script from the 3D model.
// seen, hidden: the route in the open, and under a roof. pins: the spot of each stop, then its number.
export const MAPS = {
'''+''.join(f'''  {n}: {{
    name: "{m['name']}",
    size: [{m['size'][0]}, {m['size'][1]}],
    seen: "{m['seen']}",
    hidden: "{m['hidden']}",
    pins: [{', '.join('['+', '.join(map(str,p))+']' for p in m['pins'])}],
  }},
''' for n,m in out.items())+'''};

// Where the photo at each stop looks, in radians: turned from east towards south, then up.
export const AHEAD = ['''+', '.join(f'[{a}, {b}]' for a,b in ahead)+'''];
'''
open(SITE+'directions-map.js','w').write(js);print(len(js),'bytes');json.dump(out,open(D+'mapdata.json','w'))
