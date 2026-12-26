import bpy,json,math,numpy as np,os,sys,time
from paths import *;from mats import *;import mats
t0=time.time();bpy.ops.wm.read_factory_settings(use_empty=True)
W=world();B=floats();sc=bpy.context.scene
def coll(n):
    c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
C={k:coll(k) for k in ('main','front','plants','extra','arrows','line','lamps','badges')}
b3=lambda a:np.stack([a[...,0],-a[...,2],a[...,1]],-1)
def mesh(name,v,f,mat,where='extra',uv=None,nor=None,attr=None,smooth=False,link=True):
    v=np.asarray(v,'f4');f=np.asarray(f,'i4');k=f.shape[1];me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype='i4'))
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,'f4').ravel())
    me.update(calc_edges=True)
    if nor is not None: me.normals_split_custom_set([tuple(x) for x in nor])
    if attr is not None: me.attributes.new('tint','FLOAT','POINT').data.foreach_set('value',np.asarray(attr,'f4'))
    me.materials.append(mat)
    if not link: return me
    o=bpy.data.objects.new(name,me);C[where].objects.link(o);return o
def put(me,where,loc,rot=(0,0,0),s=1.):
    o=bpy.data.objects.new(me.name,me);o.location=loc;o.rotation_euler=rot;o.scale=(s,)*3 if np.isscalar(s) else s;C[where].objects.link(o);return o

# ---- Materials by the names used in the web model
M={}
def reg(n,m): M[n]=m
reg('cream',wall('cream','#e3cfa8'));reg('sand',wall('sand','#c9aa80',streak=.3));reg('sandPale',wall('sandPale','#d6bc93'));reg('sandDark',wall('sandDark','#a0835f',streak=.35));reg('concrete',wall('concrete','#b9aE9c'.lower(),.003,.4));reg('pale',wall('pale','#d8d1c3',streak=.3));reg('terracotta',wall('terracotta','#bd7449',streak=.25))
reg('stone',wall('stone','#d9c49a',.0024,.25,.45,.8,.03));reg('band',paved('band','mosaic',1.6,stain=.6,tint=(1.15,1.12,1.08)))
reg('brick',paved('brick','brick',1.36,rough=.85,stain=.5,bump=.005));reg('paving',paved('paving','plaza',1.6,rough=.80,stain=.75,rot=.22));reg('footpath',paved('footpath','foot',1.6,rough=.66,stain=.85));reg('redPaving',paved('redPaving','red',1.6,rough=.76,stain=.8));reg('asphalt',asphalt('asphalt'));reg('turf',turf('turf'));reg('water',water('water'))
reg('glass',glass('glass'));reg('glassHigh',facade('glassHigh',cellw=1.55,cellh=1.95));reg('curtain',facade('curtain','#1d2c3a',.20,1.45,3.0,arc=21.15,lit=1.2))
reg('white',metal('white','#e6e6e1',.42,dirt=.14));reg('grey',metal('grey','#a9aeb2',.45));reg('steel',metal('steel','#7f8a92',.40,.0,.08));reg('steel2',metal('steel2','#ccd0d2',.17,1.,.03,.004,0.,.05));reg('metal',metal('metal','#98a1a7',.36,.35));reg('dark',metal('dark','#1d2226',.40));reg('shade',metal('shade','#2b3237',.45));reg('joint',wall('joint','#7d6e5c'));reg('bronze',bronze('bronze'));reg('navy',metal('navy','#1c2c42',.35,coat=.3));reg('roof',wall('roof','#b9bdbf',.002,.5));reg('unit',metal('unit','#a6adb1',.5,.2,.1))
reg('timber',wood('timber','#6d3f20','#a8703f',.16,0));reg('spandrel',metal('spandrel','#9fc3c4',.16,0.,.05,coat=.6));reg('pane',glass('pane',(.80,.90,.93),.004,.14,.0,1.6,.85));reg('sail',cloth('sail','#efece4',.4))
reg('tile',metal('tile','#5a4339',.55));reg('yellow',metal('yellow','#e8940f',.42,dirt=.25));reg('orange',metal('orange','#cf5a1e',.45));reg('blue',metal('blue','#2c7cb0',.3,coat=.3));reg('red',metal('red','#a3261f',.4));reg('sage',metal('sage','#93ab82',.45));reg('soil',wall('soil','#2b241d',.02,0.,0.,.95,0.001));reg('trunk',bark('trunk'))
reg('wall',wall('wall','#dcdad4',.0009,.06,.25));reg('wallWarm',wall('wallWarm','#dcd4bf',.0009,.08,.3));reg('ceiling',wall('ceiling','#e4e3df',.0005,.0,.0));reg('stair',metal('stair','#3a3d40',.62,0.,.12,.006));reg('nosing',metal('nosing','#c4c6c8',.38,.4,.03,.003,0.,.02));reg('door',metal('door','#20253a',.42));reg('beige',metal('beige','#cbb997',.5));reg('frame',metal('frame','#c2c5c8',.40,.25,.015,.002,0.,.0));reg('rail',metal('rail','#ddd6c0',.4));reg('handrail',metal('handrail','#17130f',.28,coat=.5))
reg('light',emit('light',(1.,.92,.80),6.));reg('tube',emit('tube',(1.,.97,.93),46.));reg('gloss',gloss('gloss','#d2d3d4'));reg('cool',wall('cool','#c3cad2',.0008,.05,.35,.55));reg('tread',wall('tread','#c9c2b2',.0012,.1,.25,.55,.01));reg('alu',metal('alu','#cfd1d2',.40,.25,.012,.0018,0.,.0));reg('glow',emit('glow',(1.,.86,.60),1.6));reg('m1',wall('ground','#8d9a78',.01));reg('m2',printed('carpet','m2_ffffff.png',.8));reg('m3',printed('signs','m3_ffffff.png',.3,.0))
for k,h in {'m5':'#eceded','m6':'#1d3350','m7':'#a5abb0','m8':'#33383d','m9':'#7a1717','m10':'#41586a','m11':'#d3d7da'}.items(): reg(k,metal(k,h,.32,.15,.01,.012,1.,.03))
reg('m14',wall('m14','#93857a',.0008,.05));reg('m15',wall('m15','#a9c4d8',.0008,.05));reg('m16',wall('m16','#4573a4',.0008,.05));reg('m17',wood('m17','#6e4527','#96623c',.2));reg('m22',(lambda g:g.done(g.n('ShaderNodeMixShader',{0:.55,1:g.pbr((.42,.52,.55),.35,None),2:g.n('ShaderNodeBsdfTranslucent',{0:(.6,.72,.75,1)}).outputs[0]}).outputs[0]))(G('frosted')))
for k,f in (('m18','m18_ffffff'),('m21','m21_ffffff'),('m23','m23_ffffff')): reg(k,printed(k,f+'.png',.4))
reg('m24',paved('m24','tile',1.2,rough=.28,stain=.25,bump=.0012));reg('m25',printed('m25','m25_ffffff.png',.3,1.2));reg('m26',printed('m26','m26_ffffff.png',.22,.25));reg('m27',printed('m27','m27_ffffff.png',.22,.25))
skip={'m0','m19','m20','m29','turf'}
# ---- Parts of the web model that are rebuilt here (None) or get another surface
A=(-1e4,1e4);IN=(96.6,118.5,3.0,8.0,-17.5,-8.8);RULES=[({'steel'},(-6,6,.3,9.5,-6,6),'steel2'),({'light'},(95.5,96.2,3.9,4.3,-8.1,-7.5),None),({'m26','m27'},A*3,None),({'frame','nosing'},(103.2,118,4,7,-12.1,-11.8),None),({'m22','m23'},A*3,None),({'frame'},(96.7,99.3,.8,3.1,-11.6,-11.5),None),
 ({'m3'},(75,113,.8,1.8,-8.19,-8.15),None),({'shade'},(6,9,2,3,-23,-20),'sandDark'),({'shade'},(24,27,2,3,14,18),'sandDark'),({'shade'},(72,75.1,1,2,-9.2,-8.9),'m14'),({'tile'},(73,74,1,2,-10,-9.7),'m14'),({'light'},(97,102,6.9,7.2,-17,-13),'tube'),({'light'},(99,119,6.6,6.9,-12,-10),'tube'),({'light'},(97,99,3.7,3.9,-11,-10),'tube'),
 ({'wall'},(96.5,102.1,.5,7.3,-17.1,-11.5),'gloss'),({'ceiling'},(96.5,102.1,.5,7.3,-17.1,-11.5),'ceiling'),({'wall'},(96.5,99.5,0,4.1,-11.7,-8.2),'cool'),({'wallWarm'},(96.6,99.4,0,1,-11.7,-8.2),'tread'),({'wallWarm'},(80.5,82.5,0,.6,-11.7,-8.1),'tread')]
CARS=[(73.9,-.85,'van','white'),(79.6,-.85,'hatch','navy'),(102,-.75,'suv','silver'),(107.3,-.75,'hatch','graphite'),(112.8,-.75,'van','white'),(118.4,-.75,'hatch','red'),(124,-.75,'suv','teal'),(86,7.3,'hatch','pearl'),(92,7.3,'suv','red'),(103,7.3,'hatch','navy'),(109,7.3,'suv','silver'),(120,7.3,'hatch','white')]
for x,z,v,_ in CARS: RULES.append(({'m5','m6','m7','m8','m9','m10','m11','shade','dark','grey','white','red','yellow'},(x-.1,x+4.9 if v=='van' else x+4.3,-.1,2.05,z-1.0,z+1.0),None))
# ---- The web model's own geometry
# Boxes that share a plane and overlap render black where they meet. Find them all, and make the smaller of each pair a hair larger, until none are left.
def grown():
    L=[];bars=0
    for gi,g in enumerate(W['list']):
        key=g['key'].split(':');k=key[-1].split('_')[0];where='front' if key[0]=='front' else 'main'
        if k in skip and k!='turf': continue
        P=B[g['pos'][0]:g['pos'][0]+g['pos'][1]].reshape(-1,3)*(np.array([1,1/.18,1],'f4') if where=='front' else 1);off=g['off']+[len(P)]
        for s,e in zip(off[:-1],off[1:]):
            q=P[s:e];lo,hi=q.min(0),q.max(0);d=0.
            if where=='main' and np.sort(hi-lo)[1]<.17 and (hi-lo).max()>.2: bars+=1;d=.0006*(bars%9)
            if (hi-lo).min()>.001 and np.minimum(np.abs(q-lo),np.abs(q-hi)).max()<2e-4: L.append((lo-d,hi+d,gi,s))
    lo0=np.array([l[0] for l in L],'f8');hi0=np.array([l[1] for l in L],'f8');vol=np.prod(hi0-lo0,1);more=np.zeros(len(L))
    for turn in range(40):
        lo,hi=lo0-more[:,None],hi0+more[:,None];bump=set()
        for ax in range(3):
            o=[q for q in range(3) if q!=ax]
            for S in (lo,hi):
                r=np.argsort(S[:,ax]);v=S[r,ax]
                for i in range(len(r)):
                    j=i+1
                    while j<len(r) and v[j]-v[i]<1.5e-4:
                        a,b=r[i],r[j];j+=1
                        if all(min(hi[a,q],hi[b,q])-max(lo[a,q],lo[b,q])>.002 for q in o): bump.add(min((a,b),key=lambda c:(vol[c],c)))
        if not bump: break
        more[list(bump)]+=.0007
    print('boxes',len(L),'made larger',int((more>0).sum()),'by at most mm',round(more.max()*1000,1),'turns',turn);return {(L[a][2],L[a][3]):more[a] for a in np.nonzero(more)[0]}
GROW=grown()
PLAZA=os.environ.get('PLAZA','1')!='0'   # PLAZA=0: the walk alone, for the model seen from above
exec(open(HERE+'plaza.py').read())   # trim() for the loop below, plaza() for the end
for gi,g in enumerate(W['list']):
    key=g['key'].split(':');k=key[-1].split('_')[0];where='front' if key[0]=='front' else 'main'
    if k in skip and k!='turf': continue
    a=lambda n:B[g[n][0]:g[n][0]+g[n][1]]
    P0=a('pos').reshape(-1,3);N0=a('nor').reshape(-1,3);U0=a('uv').reshape(-1,2);off=g['off']+[len(P0)];sets={}
    if where=='front': # exported while sunk for the bird's-eye view: give the buildings their real height back
        P0=P0*np.array([1,1/.18,1],'f4');N0=N0*np.array([1,.18,1],'f4');N0=N0/np.linalg.norm(N0,axis=1,keepdims=True)
    for s,e in zip(off[:-1],off[1:]):
        lo,hi=P0[s:e].min(0),P0[s:e].max(0);cen=(lo+hi)/2;to=k
        if where=='main' and np.sort(hi-lo)[1]<.17 and (hi-lo).max()>.2: # bars that cross in the same plane render black where they meet: make each a hair thicker than the last
            nbar=globals().get('nbar',0)+1;P0[s:e]=P0[s:e]+np.sign(P0[s:e]-cen)*(.0006*(nbar%9))
        if k in ('sandDark','redPaving') and (gi,s) not in GROW: P0[s:e,1]+=-.0012 if k=='sandDark' else .0012
        if (gi,s) in GROW: P0[s:e]=P0[s:e]+np.sign(P0[s:e]-cen)*GROW[gi,s]
        if key[0]=='door' and len(key)>1: to=None
        for ms,bb,new in RULES:
            if (ms is None or k in ms) and all(bb[2*q]<=cen[q]<=bb[2*q+1] for q in range(3)): to=new;break
        if to: sets.setdefault(to,[]).append(np.arange(s,e))
    if k=='m25': U0=U0*np.array([-1,1],'f4')+np.array([1,0],'f4') # the exit sign hangs with its back to the wall
    for to,ix in sets.items():
        got=[trim(to,where,P0[i],N0[i],U0[i]) for i in ix] if PLAZA and P0[:,0].min()<62 else [(P0[i],N0[i],U0[i]) for i in ix];P1,N1,U1=(np.concatenate([q[a] for q in got]) for a in range(3))
        if len(P1): mesh(where+':'+to,b3(P1),np.arange(len(P1)).reshape(-1,3),M[to],where,U1,b3(N1))
arr=W['route']['arrows'];AM=np.array(arr).reshape(-1,4,4)
print('model',round(time.time()-t0,1))
# ---- Trees, hedges and shrubs
leafy=leafmat('leaf','#33501a','#5d7f26','#a3b348');hedge=leafmat('hedge','#1f3a14','#3a5c20','#6f8f3a',.3);autumn=leafmat('autumn','#8a3f12','#c0701c','#e0a43a',.4)
T=[]
for i in range(4):
    z=np.load(D+f'tree{i}.npz');T.append((mesh(f'wood{i}',z['bv'],z['bf'],M['trunk'],smooth=True,link=False),mesh(f'leaves{i}',z['lv'],z['lf'],leafy,attr=z['tint'],link=False)))
rng=np.random.default_rng(5)
for i,(x,z,s,c) in enumerate(W['trees']):
    k=int(rng.integers(0,4)) if i%3 else i%4;r=float(rng.uniform(0,6.28));q=s*(1. if c>20 else 1.15)
    for me in T[k]: put(me,'plants',(x,-z,0),(0,0,r),q)
Bm={}
for i in range(2):
    z=np.load(D+f'bush{i}.npz');Bm[i]={n:mesh(f'bush{i}{n}',z['lv'],z['lf'],m,attr=z['tint'],link=False) for n,m in (('hedge',hedge),('autumn',autumn))}
for x,y,z,s,kind in W['shrubs']: put(Bm[int(rng.integers(0,2))][kind],'plants',(x,-z,y-.05*s),(float(rng.uniform(-.3,.3)),0,float(rng.uniform(0,6.28))),s*1.12)
# ---- Repeated small things: fruit, string lights, neighbouring blocks
def boxmesh():
    v=np.array([[x,y,z] for z in (0,1) for y in (-.5,.5) for x in (-.5,.5)]);return v,np.array([[0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]])
def ball(k=2):
    import bmesh;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=k,radius=1);v=np.array([x.co[:] for x in bm.verts]);f=np.array([[x.index for x in q.verts] for q in bm.faces]);bm.free();return v,f
bv,bf=ball(3);nb=0
for inst in W['inst']:
    k=inst['name'].split('_')[0]
    if k in ('trunk','m12','m28'): continue
    MM=np.array(inst['matrix']).reshape(-1,4,4)
    for j,m in enumerate(MM):
        p=m[3,:3];co=inst['color'][j*3:j*3+3] if inst['color'] else (1,1,1);loc=(p[0],-p[2],p[1])
        if k=='m4':
            key='fruit'+'%02x%02x%02x'%tuple(int(255*c) for c in co)
            if key not in bpy.data.meshes: g=G(key);mesh(key,bv,bf,g.done(g.pbr(tuple(c*.8 for c in co),.35,g.bump(g.noise(90),.002),Coat_Weight=.2)),smooth=True,link=False)
            put(bpy.data.meshes[key],'extra',loc,(0,0,0),.078)
        elif k=='light':
            if 'bulb' not in bpy.data.meshes: mesh('bulb',bv,bf,emit('bulb',(1.,.86,.62),3.),smooth=True,link=False)
            put(bpy.data.meshes['bulb'],'extra',loc,(0,0,0),.075)
        elif k=='m13':
            sx,sy,sz=(np.linalg.norm(m[i,:3]) for i in range(3));key=f'block{nb%5}'
            if key not in bpy.data.materials:
                g=G(key);o=g.xyz();fx=g.m_('FRACT',g.m_('DIVIDE',g.m_('ADD',o[0],o[1]),2.6));fz=g.m_('FRACT',g.m_('DIVIDE',o[2],3.1));win=g.m_('MULTIPLY',g.m_('MULTIPLY',g.m_('GREATER_THAN',fx,.3),g.m_('LESS_THAN',fx,.78)),g.m_('MULTIPLY',g.m_('GREATER_THAN',fz,.32),g.m_('LESS_THAN',fz,.78)))
                c=g.mix(win,lin(['#cdbfa8','#b99b7e','#d9d3c6','#a98468','#c4c0b6'][nb%5]),(.05,.07,.09));g.done(g.pbr(c,g.ramp(win,0,1,.85,.12),None))
            v,f=boxmesh();mesh(f'far{nb}',v*np.array([sx,sz,sy])+np.array(loc),f,bpy.data.materials[key],'front' if inst['front'] else 'main');nb+=1
# ---- Lawn blades, one patch repeated
g0=np.random.default_rng(3);n=9000;P=np.c_[g0.uniform(-.5,.5,(n,2)),np.zeros(n)];a=g0.uniform(0,6.28,n);h=g0.uniform(.014,.034,n);w=g0.uniform(.0011,.0019,n);d=np.c_[np.cos(a),np.sin(a),0*a];s=np.c_[-d[:,1],d[:,0],0*a];b=g0.uniform(.2,.9,n)[:,None]*h[:,None]
v=np.stack([P-s*w[:,None],P+s*w[:,None],P+s*w[:,None]*.8+d*b*.35+np.c_[0*a,0*a,h*.62],P-s*w[:,None]*.8+d*b*.35+np.c_[0*a,0*a,h*.62],P+d*b+np.c_[0*a,0*a,h]],1)
f=(np.array([[0,1,2],[0,2,3],[3,2,4]])[None]+np.arange(n)[:,None,None]*5).reshape(-1,3);bl=mesh('blades',v.reshape(-1,3),f,blade('blade'),attr=np.repeat(np.clip(g0.normal(.5,.25,n),0,1),5),link=False)
for i in range(35):
    for j in range(19): put(bl,'plants',(33.8+.5+i*.985,-(-10.2+.5+j*.98),.04),(0,0,math.pi/2*int(g0.integers(0,4))),1.)
exec(open(HERE+'skymix.py').read())
# ---- Sky and sun: late afternoon in summer, sun behind people walking east
wd=bpy.data.worlds.new('sky');sc.world=wd;wd.use_nodes=True;nt=wd.node_tree;bg=nt.nodes['Background'];sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='MULTIPLE_SCATTERING';sky.sun_disc=False
EL,AZ=math.radians(46),math.radians(44);dirv=np.array([-math.cos(EL)*math.cos(AZ),-math.cos(EL)*math.sin(AZ),math.sin(EL)])
sky.sun_elevation=EL;sky.sun_rotation=math.atan2(dirv[0],dirv[1]);sky.altitude=80;sky.air_density=1.;sky.aerosol_density=.35;sky.ozone_density=1.9
SKYMIX(nt,sky,bg)
sl=bpy.data.lights.new('sun','SUN');sl.energy=5.4;sl.angle=math.radians(.6);sl.color=(1.,.90,.76);so=bpy.data.objects.new('sun',sl);sc.collection.objects.link(so)
from mathutils import Vector;so.rotation_euler=Vector(-dirv).to_track_quat('-Z','Y').to_euler()
exec(open(HERE+'more.py').read())
if PLAZA: plaza()
sc.render.engine='CYCLES';bpy.ops.wm.save_as_mainfile(filepath=D+'scene.blend',compress=False);print('saved',round(time.time()-t0,1),'objects',len(bpy.data.objects))
