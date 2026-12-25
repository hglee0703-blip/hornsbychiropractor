# The water clock: more of its gears, wheel, wings, stone base and running water. Built like the web model, then turned.
TURN=-1.62;reg('chime',metal('chime','#b9bec3',.22,.92,.03,.004,0,.05));reg('slate',(lambda g:g.done(g.pbr(g.mix(g.ramp(g.noise(5,6,.7),.3,.7),lin('#20211f'),lin('#4b4a45')),g.ramp(g.noise(3,5,.6),.3,.7,.22,.75),g.bump(g.m_('ADD',g.noise(6,6,.65),g.m_('MULTIPLY',g.noise(26,4,.6),.3)),.05,1.,g.bevel(.03)),spec=.5)))(G('slate')))
reg('jet',(lambda g:g.done(g.n('ShaderNodeMixShader',{0:.46,1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:g.pbr((.90,.95,.98),.10,g.bump(g.noise(40,3,.6),.02,1.),spec=.6)}).outputs[0]))(G('jet')))
reg('foam',(lambda g:g.done(g.n('ShaderNodeMixShader',{0:g.ramp(g.noise(26,5,.75),.50,.62),1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:g.pbr((.88,.93,.95),.4,None)}).outputs[0]))(G('foam')))
def turned(p,t=TURN):
    p=np.asarray(p,'f4');c,s=math.cos(t),math.sin(t);return np.stack([p[...,0]*c+p[...,2]*s,p[...,1],-p[...,0]*s+p[...,2]*c],-1)
def solid(name,v,f,m,smooth=False,t=TURN):
    o=mesh(name,b3(turned(v,t)),f,M[m],'extra',smooth=smooth);return o
def spline(P,n):
    P=np.array(P,'f4');P=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]];k=len(P)-3;u=np.linspace(0,k-1e-4,n);i=u.astype(int);t=(u-i)[:,None];a,b,c,d=P[i],P[i+1],P[i+2],P[i+3]
    return .5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3)
def pipe(name,P,r,m,n=40,k=12,t=TURN):
    P=spline(P,n);r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r));T_=np.gradient(P,axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None]+1e-9;ref=np.array([.31,.2,.93]);u=np.cross(T_,ref);u/=np.linalg.norm(u,axis=1)[:,None];w=np.cross(T_,u);a=np.arange(k)/k*2*np.pi
    v=(P[:,None]+r[:,None,None]*(u[:,None]*np.cos(a)[None,:,None]+w[:,None]*np.sin(a)[None,:,None])).reshape(-1,3);i=np.arange(n-1)[:,None]*k;j=np.arange(k)[None];jj=(j+1)%k;return solid(name,v,np.stack([i+j,i+k+j,i+k+jj,i+jj],-1).reshape(-1,4),m,True,t)
def gear(c,yaw,Rg,teeth,th,m,hole=.55,spokes=5,tilt=0.):
    """Toothed ring with spokes, facing along its own z axis."""
    k=teeth*4;a=np.arange(k)/k*2*np.pi;ro=np.where((np.arange(k)%4)<2,Rg,Rg*(1-.16*min(1,14/teeth)-.02));V=[];Fc=[]
    for z in (-th/2,th/2):
        for r in (ro,np.full(k,Rg*hole+.0)): V+=list(np.c_[r*np.cos(a),r*np.sin(a),np.full(k,z)])
    for i in range(k): j=(i+1)%k;Fc+=[(i,k+i,k+j,j),(2*k+i,2*k+j,3*k+j,3*k+i),(i,j,2*k+j,2*k+i),(k+i,3*k+i,3*k+j,k+j)]
    for s in range(spokes):
        b=s*2*np.pi/spokes+.3;d=np.array([np.cos(b),np.sin(b)]);e=np.array([-d[1],d[0]])*Rg*.06;o=len(V)
        for z in (-th*.35,th*.35):
            for q in (d*0-e,d*0+e,d*Rg*(hole+.03)+e,d*Rg*(hole+.03)-e): V.append((q[0],q[1],z))
        Fc+=[(o,o+3,o+2,o+1),(o+4,o+5,o+6,o+7),(o,o+1,o+5,o+4),(o+1,o+2,o+6,o+5),(o+2,o+3,o+7,o+6),(o+3,o,o+4,o+7)]
    V=np.array(V,'f4');ct,st=math.cos(tilt),math.sin(tilt);V=np.stack([V[:,0],V[:,1]*ct-V[:,2]*st,V[:,1]*st+V[:,2]*ct],-1);cy,sy=math.cos(yaw),math.sin(yaw);V=np.stack([V[:,0]*cy+V[:,2]*sy,V[:,1],-V[:,0]*sy+V[:,2]*cy],-1)+np.array(c);solid('gear',V,np.array(Fc),m)
for c,yaw,Rg,n,th in (((-.15,2.5,1.35),.1,.78,22,.10),((.72,3.45,1.05),-.15,.52,16,.09),((-.95,4.05,1.12),.3,.60,18,.09),((.15,4.85,.75),.0,.44,14,.08),((1.25,2.35,.75),-.5,.62,18,.09),((-.35,6.35,.62),.2,.40,12,.07),((.95,5.75,.35),-.3,.34,12,.07),((1.9,1.75,.35),-.7,.55,16,.09),((-1.5,1.75,1.55),.35,.46,14,.09)): gear(c,yaw,Rg,n,th,'bronze')
# Water wheel: second rim, paddles and thin spokes
def onwheel(r,a,z): x=r*math.cos(a);return (-2.3+x*math.cos(.54)+z*math.sin(.54),2.7+r*math.sin(a),.2-x*math.sin(.54)+z*math.cos(.54))
for z in (-.34,.34): 
    for r in (1.36,.62): pipe('rim',[onwheel(r,a,z) for a in np.linspace(0,2*np.pi,25)],.045,'bronze',96,8)
for i in range(24):
    a=i*math.pi/12;p=[onwheel(r,a+d,z) for r,d,z in ((1.16,.0,-.34),(1.16,.0,.34),(1.52,.05,.34),(1.52,.05,-.34))];q=[onwheel(r,a+d,z) for r,d,z in ((1.16,.02,-.34),(1.16,.02,.34),(1.52,.07,.34),(1.52,.07,-.34))];solid('paddle',np.array(p+q),np.array([[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]),'bronze')
    if i%2==0:
        for z in (-.34,.34): pipe('spoke',[onwheel(.1,a,z*.5),onwheel(.7,a,z*.85),onwheel(1.33,a,z)],.018,'bronze',6,6)
# Leaf blade, wings at the top, twisting vines and bamboo-like joints
def leafblade(P,w,m,th=.05):
    P=spline(P,30);T_=np.gradient(P,axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None];s=np.cross(T_,np.array([.2,.1,1.]));s/=np.linalg.norm(s,axis=1)[:,None];n=np.cross(s,T_);u=np.linspace(0,1,30);ww=(w*np.sin(np.pi*u**.75)**.9+.004)[:,None]
    V=np.concatenate([P-s*ww,P+n*(th*np.sin(np.pi*u))[:,None],P+s*ww,P-n*(th*np.sin(np.pi*u))[:,None]],0);Fc=[]
    for i in range(29):
        for a,b in ((0,1),(1,2),(2,3),(3,0)): Fc.append((a*30+i,a*30+i+1,b*30+i+1,b*30+i))
    solid('blade',V,np.array(Fc),m,True)
leafblade([(-1.75,2.2,1.6),(-2.15,3.8,1.45),(-2.35,5.1,1.1),(-2.2,6.4,.7)],.30,'bronze');leafblade([(1.5,1.2,1.3),(1.9,2.4,1.25),(1.95,3.6,.9)],.17,'bronze')
for s in (-1,1):
    leafblade([(.35,9.72,0),(.35+s*.75,9.95,-s*.55),(.4+s*1.5,9.78,-s*1.15),(.45+s*2.05,9.42,-s*1.6)],.24,'bronze',.07)
    for k in range(3): pipe('arm',[(.5,7.1+k*.05,0),(.6+s*.9,7.5+k*.13,-s*.7),(.65+s*2.2,7.72+k*.12,-s*1.75)],.022,'chime',14,8)
pipe('mast',[(.2,10.1,0),(.24,10.7,.02),(.2,11.3,0)],(.05,.03,.012),'bronze',10,8)
for P,r in (([(1.3,.9,.9),(.6,2.6,1.25),(-.35,4.2,.95),(.25,5.9,.55),(.9,7.2,.15),(.55,8.6,.1)],.075),([(-.6,.9,-1.),(.5,2.8,-.7),(-.3,4.6,-.4),(.75,6.4,-.15),(.35,8.2,.05)],.085),([(-1.9,.9,.3),(-1.2,2.4,.5),(-1.5,3.9,.9),(-.6,5.4,.7),(.1,6.9,.35)],.07),([(2.2,.9,-.4),(1.4,2.3,-.1),(1.7,3.8,-.3),(1.2,5.2,-.1),(.8,6.4,.05)],.06)): pipe('vine',P,(r,r*.9,r*.6),'bronze',70)
for y,r in ((2.2,.26),(3.4,.25),(4.6,.24),(5.8,.23),(7.,.22)):
    pass
for a in np.linspace(0,2*np.pi,26)[:-1]: pipe('railpost',[(2.95*math.cos(a),.9,2.95*math.sin(a)),(2.95*math.cos(a),1.32,2.95*math.sin(a))],.02,'bronze',3,6)
pipe('railtop',[(2.95*math.cos(a),1.32,2.95*math.sin(a)) for a in np.linspace(0,2*np.pi,33)],.028,'bronze',130,8)
# Layered stone around the base
V=[];Fc=[]
for lay,(rad,y0,y1,n) in enumerate(((3.55,.30,.62,30),(3.38,.60,.88,27),(3.12,.86,1.06,24))):
    for i in range(n):
        a=(i+R.uniform(-.2,.2))/n*2*np.pi;w=2*np.pi*rad/n*R.uniform(.46,.60);d=R.uniform(.30,.46);h0,h1=y0-.03,y1+R.uniform(-.05,.06);c,s=math.cos(a),math.sin(a);o=len(V)
        for y in (h0,h1):
            for r,t in ((rad-d,-w*.9),(rad+R.uniform(-.06,.10),-w),(rad+R.uniform(-.06,.10),w),(rad-d,w*.9)): V.append((r*c-t*s,y,r*s+t*c))
        Fc+=[(o,o+1,o+2,o+3),(o+4,o+7,o+6,o+5),(o,o+4,o+5,o+1),(o+1,o+5,o+6,o+2),(o+2,o+6,o+7,o+3),(o+3,o+7,o+4,o)]
solid('stones',np.array(V),np.array(Fc),'slate')
# Running water: thin falling streams that break into drops, with foam where they land
_ico=np.array([(0,1,1.618),(0,-1,1.618),(0,1,-1.618),(0,-1,-1.618),(1,1.618,0),(-1,1.618,0),(1,-1.618,0),(-1,-1.618,0),(1.618,0,1),(-1.618,0,1),(1.618,0,-1),(-1.618,0,-1)])/1.902
_icf=np.array([(0,1,8),(0,9,1),(0,8,4),(0,4,5),(0,5,9),(1,6,8),(1,7,6),(1,9,7),(2,3,11),(2,10,3),(2,4,10),(2,5,4),(2,11,5),(3,6,7),(3,10,6),(3,7,11),(4,8,10),(5,11,9),(6,10,8),(7,9,11)])
def drops(name,pts,r,mat):
    pts=np.asarray(pts);r=np.asarray(r);n=len(pts);V=(pts[:,None]+_ico[None]*r[:,None,None]*np.array([1,1.35,1])).reshape(-1,3);F_=(_icf[None]+np.arange(n)[:,None,None]*12).reshape(-1,3);solid(name,V,F_,mat,True,0.)
for i in range(11):
    a=i*2*np.pi/11+.2;c,s=math.cos(a),math.sin(a);r0,y0,vr,vy=3.3,.98,1.55,2.05;T=(vy+math.sqrt(vy*vy+2*9.8*(y0-.51)))/9.8   # a thrown stream: up a little, then down into the pool
    at_=lambda t,j=0.:np.array([(r0+vr*t)*c-j*s,y0+vy*t-4.9*t*t,(r0+vr*t)*s+j*c])
    for q in range(4):
        w=R.normal(0,1,3);P=[at_(T*u,.018*w[0]*u)+np.array([0,.02*w[1]*u,0]) for u in np.linspace(0,.55+.13*q,9)];pipe('jet',[tuple(p) for p in P],(.007,.009,.008,.0045),'jet',20,6,0.)
    u=R.beta(3.2,1.3,300);drops('jet',np.array([at_(T*x) for x in u])+R.normal(0,1,(300,3))*(.006+.05*u[:,None]**3),R.uniform(.0028,.0085,300)*(1.15-.35*u),'jet')
    e=at_(T);k=170;an=R.uniform(0,6.283,k);d=np.abs(R.normal(0,.15,k));h=np.abs(R.normal(0,.075,k))*np.exp(-d*3);drops('jet',np.c_[e[0]+d*np.cos(an),.515+h,e[2]+d*np.sin(an)],R.uniform(.003,.009,k),'jet')
    k=28;b=np.arange(k)/k*2*np.pi;rr=R.uniform(.22,.34)*(1+.18*np.sin(b*3+R.uniform(0,6))+.10*np.sin(b*7+R.uniform(0,6)));V=np.r_[[[e[0],.525,e[2]]],np.c_[e[0]+rr*np.cos(b),np.full(k,.508),e[2]+rr*np.sin(b)]];solid('foam',V,np.array([[0,1+(j+1)%k,1+j] for j in range(k)]),'foam',True,0.)
