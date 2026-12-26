# The bird's-eye picture: the street as a scale model on a plain base.
import bpy,bmesh,math,numpy as np,sys,time,random
from paths import *;from mats import *;import mats
t0=time.time();bpy.ops.wm.open_mainfile(filepath=D+'scene.blend');sc=bpy.context.scene
X0,X1,Z0,Z1,XS,ZS=-27.,121.,-29.95,26.,31.,15.2
inside=lambda x,z,m=0.:X0-m<x<X1+m and Z0-m<z<(Z1 if x<XS else ZS)+m
C=bpy.data.collections;R=np.random.default_rng(4)
for n in ('front','arrows','line','badges'):
    for o in list(C[n].objects): bpy.data.objects.remove(o)
gone=0
for n in ('plants','extra'):
    for o in list(C[n].objects):
        x,z=o.location.x,-o.location.y
        if (abs(x)+abs(z)>.01) and not inside(x,z,-1.2): bpy.data.objects.remove(o);gone+=1
for o in list(C['plants'].objects): # thin the trees in front of the shops
    x,z=o.location.x,-o.location.y
    if 9<z<14 and 75<x<112: bpy.data.objects.remove(o)
print('outside objects removed',gone)
for o in list(C['main'].objects):
    if o.name.split(':')[-1].split('.')[0]=='concrete' and o.dimensions.z>.3 and o.data.vertices[0].co.z>5: bpy.data.objects.remove(o)
cut=0
for o in [o for n in ('main','extra') for o in C[n].objects if o.type=='MESH' and not o.parent and o.location.length<.01]:
    me=o.data;n=len(me.vertices)
    if not n: continue
    v=np.empty(n*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);lo,hi=v.min(0),v.max(0)
    if lo[0]>=X0 and hi[0]<=X1 and -hi[1]>=Z0 and -lo[1]<=(ZS if hi[0]>XS else Z1): continue
    bm=bmesh.new();bm.from_mesh(me);cut+=1
    for co,no in (((X0,0,0),(-1,0,0)),((X1,0,0),(1,0,0)),((0,-Z0,0),(0,1,0)),((0,-Z1,0),(0,-1,0))):
        g=bm.verts[:]+bm.edges[:]+bm.faces[:];bmesh.ops.bisect_plane(bm,geom=g,plane_co=co,plane_no=no,clear_outer=True)
    for co,no in (((XS,0,0),(1,0,0)),((0,-ZS,0),(0,-1,0))):
        g=bm.verts[:]+bm.edges[:]+bm.faces[:];bmesh.ops.bisect_plane(bm,geom=g,plane_co=co,plane_no=no)
    dead=[f for f in bm.faces if (lambda c:c.x>XS and -c.y>ZS)(f.calc_center_median())];bmesh.ops.delete(bm,geom=dead,context='FACES')
    if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
    bm.to_mesh(me);bm.free()
print('trimmed meshes',cut,round(time.time()-t0,1))
# ---- helpers in web coordinates
b3=lambda a:np.stack([a[...,0],-a[...,2],a[...,1]],-1)
def mesh(name,v,f,mat,smooth=False,link=True):
    v=np.asarray(v,'f4');f=np.asarray(f,'i4');k=f.shape[1];me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype='i4'))
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    me.update(calc_edges=True);me.materials.append(mat)
    if not link: return me
    o=bpy.data.objects.new(name,me);C['extra'].objects.link(o);return o
BX={}
def bx(m,x0,x1,y0,y1,z0,z1): BX.setdefault(m,[]).append((min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),min(z0,z1),max(z0,z1)))
def boxes(L):
    a=np.array(L,'f4');n=len(a);v=np.stack([np.stack([a[:,i],-a[:,j],a[:,k]],-1) for k in (2,3) for j in (4,5) for i in (0,1)],1)
    f=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]);return v.reshape(-1,3),(f[None]+np.arange(n)[:,None,None]*8).reshape(-1,4)
# ---- the base the model stands on
P=[(X0,Z1),(XS,Z1),(XS,ZS),(X1,ZS),(X1,Z0),(X0,Z0)];B=3.4
bm=bmesh.new();vs=[bm.verts.new((x,-z,-B)) for x,z in P];f=bm.faces.new(vs);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,verts=[e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)],vec=(0,0,B-.10));bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);me=bpy.data.meshes.new('base');bm.to_mesh(me);bm.free()
g=G('base');z_=g.xyz()[2];soil=g.mix(g.ramp(g.noise(1.4,6,.7),.35,.65),lin('#8c6b4c'),lin('#a98a66'));me.materials.append(g.done(g.pbr(g.mix(g.ramp(z_,-.62,-.58),lin('#f1eee6'),g.mix(g.ramp(z_,-.24,-.22),soil,lin('#b9b2a6'))),.62,g.bevel(.10))));o=bpy.data.objects.new('base',me);C['extra'].objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=1600,location=(55,0,-B));fl=bpy.context.object;fl.is_shadow_catcher=True
# ---- a plain end wall where the shops are cut off
w=bpy.data.materials['cream'];e=bpy.data.materials['pale']
for (z0,z1,y0,y1),m in (((-29.95,-8.02,0,8.44),w),((-26,-13,8.4,10.1),e)):
    v=np.array([[x,-z,y] for y in (y0,y1) for z in (z1,z0) for x in (X1-.35,X1-.005)]);me=bpy.data.meshes.new('end');me.from_pydata([tuple(map(float,q)) for q in v],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.materials.append(m);C['extra'].objects.link(bpy.data.objects.new('end',me))
# ---- roofs: seams, panels, plant
def roofmat(name,a,b,step=.62):
    g=G(name);o=g.xyz();n=g.noise(.35,6,.7);w=g.m_('PINGPONG',o[0],step/2);rib=g.ramp(w,0.,.035,1.,0.);st=g.ramp(g.noise(.9,6,.75,g.scale(g.pos,(1,.25,1))),.45,.8);c=g.mix(g.ramp(n,.3,.7),lin(a),lin(b));c=g.mix(g.m_('MULTIPLY',st,.45),c,lin('#6d6a63'));return g.done(g.pbr(c,g.ramp(n,.2,.8,.42,.62),g.bump(rib,.03,1.),.25,.5))
rm=bpy.data.materials.get('roof');new=roofmat('roof2','#c9cdcf','#b3b9bd');flat=roofmat('roof3','#d5d2c9','#c2beb3',2.4)
for me in bpy.data.meshes:
    for i,m in enumerate(me.materials):
        if m and rm and m==rm: me.materials[i]=new
M={}
def reg(n,m): M[n]=m
reg('solar',(lambda g:g.done(g.pbr(g.mix(g.m_('MAXIMUM',g.ramp(g.m_('PINGPONG',g.xyz()[0],.085),0,.006,1.,0.),g.ramp(g.m_('PINGPONG',g.xyz()[1],.085),0,.006,1.,0.)),(.006,.012,.035,1),(.10,.13,.19,1)),.12,None,.1,.6,Coat_Weight=1.)))(G('solar')))
reg('alu2',metal('alu2','#c9cccd',.4,.5));reg('unit2',metal('unit2','#dadbd8',.45));reg('fan',metal('fan','#23272a',.5));reg('duct',metal('duct','#a8adb0',.35,.7))

def unit(x,z,y,w=2.6,d=1.9,h=1.35,fans=2):
    bx('unit2',x-w/2,x+w/2,y+.18,y+h,z-d/2,z+d/2);bx('fan',x-w/2+.1,x+w/2-.1,y,y+.2,z-d/2+.1,z+d/2-.1)
    for i in range(6): bx('duct',x-w/2+.12,x+w/2-.12,y+.30+i*.15,y+.36+i*.15,z+d/2,z+d/2+.03)
    for i in range(fans): FANS.append((x-w/2+(i+.5)*w/fans,z,y+h,min(w/fans,d)*.40))
FANS=[]
def solar(x0,nx,z0,nz,y):
    for j in range(nz):
        for i in range(nx): x=x0+i*1.09;z=z0+j*2.25;SOL.append((x,z,y))
SOL=[]
solar(33.6,15,-27.6,2,10.42);solar(52.5,14,-19.6,3,10.42);solar(84.4,7,-24.3,4,10.16);solar(96.8,10,-24.3,4,10.16);solar(110.0,8,-24.3,4,10.16);solar(71.2,2,-26,6,8.54)
for a in ((36.5,-15.2,10.42),(41.,-15.2,10.42),(62.5,-14.,10.42),(47.5,-17.,10.42,3.4,2.1,1.6,3),(77.6,-17.,10.16),(82.,-15.2,10.16),(112.5,-16.2,10.16,3.4,2.1,1.6,3),(117.6,-15.6,10.16),(100.2,-10.6,8.5,1.7,1.,1.,1),(88.,-10.8,8.5,1.7,1.,1.,1),(115.,-10.6,8.5,1.7,1.,1.,1)): unit(*a)
for x0,x1,z,y in ((37.8,46.,-15.2,10.42),(48.8,61.2,-15.6,10.42),(83.4,96.,-16.6,10.16)): bx('duct',x0,x1,y+.35,y+.85,z-.3,z+.3)
for x,z,y in ((44,-12.9,10.42),(57,-12.6,10.42),(74.9,-11.,8.5),(92,-10.2,8.5),(105,-10.,8.5),(111.,-10.2,8.5)): bx('duct',x-.18,x+.18,y,y+.7,z-.18,z+.18);bx('unit2',x-.28,x+.28,y+.7,y+.78,z-.28,z+.28)
th=math.radians(8);V=[];Fc=[]
for x,z,y in SOL:
    o=len(V);c,s=math.cos(th),math.sin(th)
    for u,w in ((-.52,-.98),(.52,-.98),(.52,.98),(-.52,.98)): V.append((x+u,-(z+w*c),y+.34+w*s))
    Fc.append((o+3,o+2,o+1,o))
mesh('solar',V,np.array(Fc),M['solar'])
for x,z,y in SOL[::1]: bx('alu2',x-.54,x+.54,y+.02,y+.10,z-.05,z+.05)
k=20;V=[];Fc=[]
for x,z,y,r in FANS:
    o=len(V);V+=[(x+r*math.cos(q),-z+r*math.sin(q),y+h) for h in (0,.12) for q in np.arange(k)/k*2*np.pi]+[(x,-z,y+.06)]
    Fc+=[(o+i,o+(i+1)%k,o+k+(i+1)%k,o+k+i) for i in range(k)]+[(o+k+i,o+k+(i+1)%k,o+2*k,o+2*k) for i in range(k)]
me=bpy.data.meshes.new('fans');me.from_pydata([tuple(map(float,p)) for p in V],[],[tuple(dict.fromkeys(f)) for f in Fc]);me.materials.append(M['fan']);C['extra'].objects.link(bpy.data.objects.new('fans',me))
# ---- people, as in an architect's model
def lathe(prof,k=14,sx=1.,sy=.72):
    p=np.array(prof);a=np.arange(k)/k*2*np.pi;v=np.stack([p[:,None,0]*np.cos(a)*sx,p[:,None,0]*np.sin(a)*sy,np.repeat(p[:,None,1],k,1)],-1).reshape(-1,3);i=np.arange(len(p)-1)[:,None]*k;j=np.arange(k)[None];jj=(j+1)%k
    return v,np.stack([i+j,i+jj,i+k+jj,i+k+j],-1).reshape(-1,4)
def person():
    tone=lambda n,sat:(lambda g:g.done(g.pbr(g.n('ShaderNodeHueSaturation',{'Hue':g.n('ShaderNodeObjectInfo').outputs['Random'],'Saturation':sat,'Value':1.,'Color':(.55,.16,.12,1)}).outputs[0],.7,None)))(G(n))
    top,skin,leg=tone('top',.85),(lambda g:g.done(g.pbr(lin('#c69474'),.6,None)))(G('skin')),(lambda g:g.done(g.pbr(lin('#2b3444'),.7,None)))(G('leg'))
    out=[]
    for prof,m,off in (([(.001,0),(.075,0),(.085,.4),(.10,.84),(.001,.86)],leg,-.09),([(.001,0),(.075,0),(.085,.4),(.10,.84),(.001,.86)],leg,.09),([(.001,.80),(.19,.82),(.185,1.05),(.225,1.38),(.13,1.47),(.001,1.49)],top,0),([(.001,1.44),(.06,1.45),(.06,1.53),(.105,1.60),(.115,1.68),(.085,1.77),(.001,1.81)],skin,0)):
        v,f=lathe(prof,14,1.,.72 if m is top else 1.);v=v+np.array([off,0,0]);out.append(mesh('p',v,f,m,True,False))
    for s in (-1,1): v,f=lathe([(.001,.82),(.045,.83),(.055,1.1),(.06,1.38),(.001,1.41)],10,1.,1.);v=v+np.array([s*.245,.02,0]);out.append(mesh('p',v,f,top,True,False))
    return out
PM=person();spots=[]
def folk(n,x0,x1,z0,z1,ok=lambda x,z:True):
    c=0
    while c<n:
        x,z=R.uniform(x0,x1),R.uniform(z0,z1)
        if ok(x,z) and all((x-a)**2+(z-b)**2>1. for a,b in spots): spots.append((x,z));c+=1
        if ok(x,z) and R.random()<.35 and c<n: spots.append((x+.62,z+R.uniform(-.2,.2)));c+=1
folk(34,-24,12,-24,24,lambda x,z:7.6<math.hypot(x,z)<19 and not (x>9 and z>6));folk(22,35,67,-9,7,lambda x,z:abs(z)>1.6);folk(20,72,119,-7.0,-2.6);folk(8,70,80,1,9)
for x,z in spots:
    h=.92+R.uniform(0,.14);r=R.uniform(0,6.28);e=bpy.data.objects.new('who',None)
    for me in PM: o=bpy.data.objects.new('p',me);o.location=(x,-z,.04);o.rotation_euler=(0,0,r);o.scale=(h,h,h);C['extra'].objects.link(o)
for m,L in BX.items(): v,f=boxes(L);mesh('r_'+m,v,f,M[m])
# Light: the same sun, a little lower and softer, as in a studio
so=bpy.data.objects['sun'];EL,AZ=math.radians(41),math.radians(52);from mathutils import Vector
so.rotation_euler=Vector((math.cos(EL)*math.cos(AZ),math.cos(EL)*math.sin(AZ),-math.sin(EL))).to_track_quat('-Z','Y').to_euler();so.data.energy=4.6;so.data.angle=math.radians(1.6)
sc.render.film_transparent=True;bpy.ops.wm.save_as_mainfile(filepath=D+'diorama.blend',compress=False);print('diorama saved',round(time.time()-t0,1),'objects',len(bpy.data.objects))
