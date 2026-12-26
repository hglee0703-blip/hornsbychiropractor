# Rebuilt parts, in the web model's coordinates (x east, y up, z south).
R=np.random.default_rng(12);BX={};GB=[];Q={}
def bx(m,x0,x1,y0,y1,z0,z1):
    if min(abs(x1-x0),abs(y1-y0),abs(z1-z0))>1e-5: BX.setdefault(m,[]).append((min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),min(z0,z1),max(z0,z1)))
def good(x0,x1,y0,y1,z0,z1,c): GB.append(((x0,x1,y0,y1,z0,z1),c))
def quad(m,p,uv=((0,0),(1,0),(1,1),(0,1))): Q.setdefault(m,[]).append((p,uv))
def boxes(L):
    a=np.array(L,'f4');n=len(a);v=np.stack([np.stack([a[:,i],-a[:,j],a[:,k]],-1) for k in (2,3) for j in (4,5) for i in (0,1)],1)
    f=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]);return v.reshape(-1,3),(f[None]+np.arange(n)[:,None,None]*8).reshape(-1,4)
def poster(m,w,h,x,y,z): quad(m,[(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z)])
for n in ('p_bazaar','p_chart','p_open','p_momos','pull'): reg(n,printed(n,n+'.png',.35))
reg('film',film('film'));reg('film_logo',film('film_logo','film_logo.png',.22));reg('clear',glass('clear',(.93,.96,.95),.0015,.02,0.,1.3,1.1));reg('panel',emit('panel',(1.,.97,.92),5.));reg('panel2',emit('panel2',(1.,.96,.88),120.));reg('goods',goods('goods'));reg('vinyl',wall('vinyl','#cfc9bd',.0003,.0,.0,.35));reg('roomwall',wall('roomwall','#e6e3da',.0006,.03,.05));reg('rubber',metal('rubber','#17181a',.8,bev=0))
reg('brass',metal('brass','#b99a57',.32,.8));reg('darkwood',wood('darkwood','#3a2415','#5d3b22',.18,0,.45));reg('slat',cloth('slat','#eef0ef',.12));reg('vane',cloth('vane','#dcdca6',.55));reg('paint',(lambda g:g.done(g.pbr(g.mix(g.ramp(g.noise(9,6,.7),.62,.74),lin('#27a545'),lin('#4f7f52')),.5,None,Emission_Color=lin('#1f9a3c'),Emission_Strength=.30)))(G('paint')))
def dg():
    g=G('doorglass');fr=g.m_('ADD',g.m_('MULTIPLY',g.n('ShaderNodeFresnel',{'IOR':1.5}).outputs[0],1.7),.05,clamp=True);b=g.n('ShaderNodeMixShader',{0:.45,1:g.pbr(lin('#59636a'),.5,None),2:g.n('ShaderNodeBsdfTranslucent',{0:lin('#8b979d')}).outputs[0]}).outputs[0]
    return g.done(g.n('ShaderNodeMixShader',{0:fr,1:b,2:g.n('ShaderNodeBsdfGlossy',{0:(.95,.97,1,1),1:.018}).outputs[0]}).outputs[0])
reg('doorglass',dg())
# ---- Parked cars
def lathe(prof,k=40):
    p=np.array(prof);a=np.arange(k)/k*2*np.pi;v=np.stack([p[:,None,0]*np.cos(a),np.repeat(p[:,None,1],k,1),p[:,None,0]*np.sin(a)],-1).reshape(-1,3);n=len(p);i=np.arange(n-1)[:,None]*k;j=np.arange(k)[None];jj=(j+1)%k
    return v,np.stack([i+j,i+k+j,i+k+jj,i+jj],-1).reshape(-1,4)
tv,tf=lathe([(.70,-.095),(.93,-.10),(.985,-.075),(1.,-.045),(1.,.045),(.985,.075),(.93,.10),(.70,.095)]);rv,rf=lathe([(.70,-.09),(.68,-.10),(.655,-.085),(.64,-.03),(.02,-.03)]);sp=[];sf=[]
for i in range(10):
    a=i*math.pi/5+(.13 if i%2 else -.13)*0;c,s=math.cos(a),math.sin(a);w=.055;o=len(sp)
    for r,ww,d in ((.10,w*1.3,-.075),(.66,w,-.085)):
        for q in (-1,1):
            for t in (0,.03): sp.append((r*c-q*ww*s,d+t,r*s+q*ww*c))
    sf+=[(o,o+2,o+6,o+4),(o,o+4,o+5,o+1),(o+2,o+3,o+7,o+6)]
hv,hf=lathe([(.16,-.03),(.155,-.092),(.0,-.095)],24);W3=(mesh('tyre',tv,tf,M['rubber'],smooth=True,link=False),mesh('rim',rv,rf,M['alu'],smooth=True,link=False),mesh('spokes',np.array(sp),np.array(sf),M['alu'],link=False),mesh('hub',hv,hf,M['alu'],smooth=True,link=False))
import importlib.util;sp_=importlib.util.spec_from_file_location('cars',HERE+'cars.py');cars=importlib.util.module_from_spec(sp_);sp_.loader.exec_module(cars)
CC=dict(white='#e9eaea',navy='#14263f',silver='#a9aeb3',graphite='#2c3136',red='#6d1216',teal='#2f4d5c',pearl='#d8dade');shells={}
for x,z,k,c in CARS:
    K=cars.KIND[k];key=(k,c)
    if key not in shells: d=np.load(D+f'tex/car_{k}.npz');shells[key]=mesh(f'car_{k}_{c}',d['v'],d['f'],carpaint(f'car_{k}_{c}',CC[c],k,K['L'],K['W'],0. if c in('white','red') else .35),smooth=True,link=False)
    put(shells[key],'extra',(x,-z,0))
    for wx in K['wheel']:
        for s in (-1,1):
            for me in W3:
                o=put(me,'extra',(x+wx,-z+s*(K['W']/2-.085),K['r']),(float(R.uniform(0,1.2)) if 0 else 0,0,0 if s<0 else math.pi),K['r'])
                o.scale=(K['r'],1.,K['r'])
    mx,mz={'van':(.60,1.27),'hatch':(1.58,1.05),'suv':(1.54,1.20)}[k]
    for s in (-1,1): bx('dark',x+mx-.06,x+mx+.06,mz-.09,mz+.09,z+s*(K['W']/2+.02),z+s*(K['W']/2+.20));
    bx('yellow',x-.012,x+.004,.46,.57,z-.18,z+.18);bx('yellow',x+K['L']-.004,x+K['L']+.012,.66 if k!='van' else .50,.77 if k!='van' else .61,z-.18,z+.18)
# ---- Rooms behind the shop windows
pal={'spice':['#c8461f','#e0a020','#7c9a2c','#e8d8b0','#9c2a20','#2f6aa8','#f0c63a','#6b3a1c','#d9d2c4'],'soft':['#dfe3e6','#c9d3d8','#8fa3ad','#f0efe9','#b9c7cc'],'mix':['#c23b2e','#2d5f8f','#e6b32e','#4f8a4a','#f1eee6','#8a8f94','#d98236','#5b3a6b']}
def shelves(x,z0,z1,p,h=1.75,both=True,deep=.38):
    n=5;bx('white',x-.03,x+.03,0,h,z0,z1);bx('white',x-deep if both else x,x+deep,0,.12,z0,z1)
    for i in range(n):
        y=.12+i*(h-.12)/n;bx('white',x-deep if both else x,x+deep,y,y+.02,z0,z1)
        for s in ((-1,1) if both else (1,)):
            z=z0+.03
            while z<z1-.12:
                w=R.uniform(.07,.17);k=R.integers(1,4);c=pal[p][R.integers(0,len(pal[p]))];hh=R.uniform(.13,(h-.12)/n-.05)
                for _ in range(k):
                    if z+w<z1: good(*sorted((x+s*(deep-.03),x+s*(deep-.17))),y+.02,y+.02+hh,z,z+w*.94,c)
                    z+=w
def room(x0,x1,kind,zb=-15.2):
    bx('vinyl' if kind!='cafe' else 'darkwood',x0-.2,x1+.2,-.05,.03,zb,-8.32);bx('roomwall',x0-.3,x1+.3,3.32,3.5,zb,-8.32);w='roomwall' if kind!='cafe' else 'darkwood'
    bx(w,x0-.32,x0-.2,0,3.4,zb,-8.31);bx(w,x1+.2,x1+.32,0,3.4,zb,-8.31);bx(w,x0-.3,x1+.3,0,3.4,zb-.12,zb)
    for x in np.arange(x0+1.1,x1-.3,2.2):
        for z in np.arange(-9.6,zb+.6,-2.2): bx('panel' if kind!='cafe' else 'bulbs',*((x-.6,x+.6,3.30,3.325,z-.15,z+.15) if kind!='cafe' else (x-.09,x+.09,2.35,2.55,z-.09,z+.09)))
    if kind=='bazaar':
        for x in np.arange(x0+.75,x1-.4,1.25): shelves(x,zb+.8,-9.35,'spice')
        shelves(x0-.18,zb+.2,-8.9,'spice',2.2,False)
    elif kind=='optical':
        for y in (1.0,1.35,1.7,2.05): 
            bx('white',x0,x1,y,y+.02,zb,zb+.25);bx('panel',x0,x1,y-.012,y-.002,zb+.02,zb+.06)
            for x in np.arange(x0+.15,x1-.1,.22): good(x,x+.055,y+.03,y+.07,zb+.12,zb+.15,'#15181b');good(x+.075,x+.13,y+.03,y+.07,zb+.12,zb+.15,'#15181b')
        for x in (x0+1.,x0+2.7): bx('white',x-.55,x+.55,.72,.76,-11.4,-10.7);bx('grey',x-.03,x+.03,0,.72,-11.1,-11.0);bx('blue',x-.24,x+.24,.44,.5,-10.4,-9.95);bx('blue',x-.24,x+.24,.5,.95,-9.99,-9.94)
    elif kind=='cafe':
        for x in np.arange(x0+1.,x1-.4,1.7):
            for z in (-9.5,-11.4,-13.): 
                bx('timber',x-.36,x+.36,.72,.76,z-.36,z+.36);bx('dark',x-.03,x+.03,0,.72,z-.03,z+.03)
                for s in (-1,1): bx('dark',x+s*.62-.2,x+s*.62+.2,.43,.47,z-.2,z+.2);bx('dark',x+s*.80-.02,x+s*.80+.02,.47,.9,z-.2,z+.2)
        bx('white',x0+.4,x1-.4,1.05,1.1,zb+.7,zb+1.4);bx('timber',x0+.4,x1-.4,0,1.05,zb+.75,zb+1.35)
        for i in range(26): x=R.uniform(x0+.5,x1-.6);good(x,x+.08,1.75+.4*(i%2),2.0+.4*(i%2),zb+.1,zb+.18,pal['mix'][R.integers(0,8)])
    else:
        for x in np.arange(x0+1.,x1-.6,1.6): shelves(x,zb+1.,-10.,kind,1.5)
reg('bulbs',emit('bulbs',(1.,.80,.52),24.))
for a in ((75.5,79.9,'bazaar'),(83.6,87.2,'optical'),(88.0,94.4,'cafe'),(106.8,112.4,'mix'),(113.3,119.4,'soft'),(120.3,126.4,'mix'),(127.3,133.3,'soft')): room(*a)
poster('p_bazaar',.86,1.20,76.10,1.32,-8.175);poster('p_open',.46,.246,78.95,1.62,-8.175);poster('p_chart',.52,.70,84.0,1.42,-8.175);poster('p_open',.42,.225,86.85,1.62,-8.175);poster('p_momos',.60,.82,90.75,1.30,-8.175);poster('p_open',.42,.225,108.4,1.6,-8.175);poster('p_open',.42,.225,122.,1.6,-8.175)
bx('tube',72.6,74.6,3.02,3.05,-9.4,-9.3)
for i in range(3): bx('film',72.75+i*.62,73.30+i*.62,2.05,2.75,-9.795,-9.78);bx(('orange','sage','red')[i],72.80+i*.62,73.25+i*.62,2.42,2.70,-9.779,-9.775);[bx('dark',72.80+i*.62,73.20+i*.62-.06*q,2.32-q*.07,2.345-q*.07,-9.779,-9.775) for q in range(4)]
for i in range(11): good(72.72+i*.128,72.80+i*.128,1.36,1.52,-9.0,-8.9,pal['spice'][i%7])
# ---- West Entrance: glass on the doors and a light inside
for x in (80.79,81.61): quad('doorglass',[(x,.6,-10.83),(x+.6,.6,-10.83),(x+.6,2.34,-10.83),(x,2.34,-10.83)])
bx('tube',80.95,82.05,2.93,2.95,-10.0,-9.9)
# ---- East Entrance: frosted glass doors in aluminium, the left leaf on its own hinge
def frame(m,x0,x1,y0,y1,z0,z1,l,t,b): bx(m,x0,x0+l,y0,y1,z0,z1);bx(m,x1-l,x1,y0,y1,z0,z1);bx(m,x0+l,x1-l,y1-t,y1,z0,z1);bx(m,x0+l,x1-l,y0,y0+b,z0,z1)
frame('alu',96.72,99.28,.8,3.05,-11.61,-11.50,.045,.05,.02);frame('alu',98.03,99.23,.82,3.0,-11.58,-11.53,.05,.06,.12);quad('doorglass',[(98.08,.94,-11.555),(99.18,.94,-11.555),(99.18,2.94,-11.555),(98.08,2.94,-11.555)])
bx('cool',96.6,96.72,.8,3.05,-11.62,-11.5);bx('cool',99.28,99.4,.8,3.05,-11.62,-11.5);bx('white',96.76,96.79,1.62,1.80,-11.25,-11.14);bx('dark',96.788,96.795,1.70,1.76,-11.23,-11.16);bx('white',99.0,99.06,2.70,2.80,-11.50,-11.46)
keepB,keepQ=BX,Q;BX,Q={},{};LX=1.245
frame('alu',.0,LX,.02,2.2,-.025,.025,.07,.07,.13);quad('doorglass',[(.07,.15,0),(LX-.07,.15,0),(LX-.07,2.13,0),(.07,2.13,0)])
for x,a,b in ((.50,.92,1.50),(.565,.78,1.62),(.63,.74,1.58),(.695,.95,1.40)): bx('dark',x,x+.022,a,b,.003,.006)
bx('alu',LX-.052,LX-.022,.72,1.42,.075,.10);bx('alu',LX-.052,LX-.022,.74,.77,.02,.08);bx('alu',LX-.052,LX-.022,1.37,1.40,.02,.08);quad('pull',[(LX-.060,1.06,.0262),(LX-.012,1.06,.0262),(LX-.012,1.24,.0262),(LX-.060,1.24,.0262)])
leafB,leafQ=BX,Q;BX,Q=keepB,keepQ;hinge=bpy.data.objects.new('hinge',None);hinge.location=(96.775,11.555,.80);C['extra'].objects.link(hinge)
def flush(B_,Q_,tag,parent=None):
    out=[]
    for m,L in B_.items(): v,f=boxes(L);out.append(mesh(tag+m,v,f,M[m],'extra'))
    for m,L in Q_.items():
        v=np.array([b3(np.array(p,'f4')) for p,_ in L]).reshape(-1,3);u=np.array([u for _,u in L],'f4').reshape(-1,2);out.append(mesh(tag+'q_'+m,v,np.arange(len(v)).reshape(-1,4),M[m],'extra',uv=u))
    for o in out:
        if parent: o.parent=parent
flush(leafB,leafQ,'leaf_',hinge)
# ---- Clinic front: aluminium glazing, blinds and the frosted band with the logo
UP=4.05;ZG=-11.985
bx('alu',103.24,117.,UP+2.60,6.75,-12.07,-11.93)
frame('alu',103.25,104.65,UP,UP+2.62,-12.06,-11.94,.06,.06,.012);frame('alu',103.325,104.575,UP+.015,UP+2.55,-12.03,-11.965,.085,.09,.15)
clear=lambda x0,x1,y0,y1:quad('clear',[(x0,y0,ZG),(x1,y0,ZG),(x1,y1,ZG),(x0,y1,ZG)]);band=lambda m,x0,x1:quad(m,[(x0,UP+1.0,ZG-.006),(x1,UP+1.0,ZG-.006),(x1,UP+1.9,ZG-.006),(x0,UP+1.9,ZG-.006)])
clear(103.41,104.49,UP+.165,UP+2.46);band('film_logo',103.41,104.49)
bx('alu',104.50,104.535,UP+.80,UP+1.55,-11.915,-11.89);[bx('alu',104.505,104.53,y,y+.025,-11.965,-11.90) for y in (UP+.83,UP+1.5)];bx('alu',104.495,104.54,UP+1.66,UP+1.72,-11.965,-11.952)
for y in np.arange(UP+.18,UP+2.45,.0255): t=.0125;quad('slat',[(103.42,y-t*.62,-12.045+t*.78),(104.48,y-t*.62,-12.045+t*.78),(104.48,y+t*.62,-12.045-t*.78),(103.42,y+t*.62,-12.045-t*.78)])
for x in (103.62,104.28): bx('white',x-.002,x+.002,UP+.17,UP+2.46,-12.047,-12.043)
x=104.66
while x<116.4:
    a,b=x,x+1.27;frame('alu',a,b,UP,UP+2.62,-12.05,-11.945,.035,.05,.09);clear(a+.035,b-.035,UP+.09,UP+2.57);band('film',a+.035,b-.035)
    for v in np.arange(a+.05,b-.02,.079):
        t=-math.radians(24+R.normal(0,4));c,s=math.cos(t)*.0445,math.sin(t)*.0445;quad('vane',[(v-c,UP+.10,-12.12+s),(v+c,UP+.10,-12.12-s),(v+c,UP+2.5,-12.12-s),(v-c,UP+2.5,-12.12+s)])
    x+=1.27
bx('vinyl',102.2,118,UP-.05,UP+.01,-16.2,-12.2);bx('roomwall',102.2,118,UP,6.8,-16.3,-16.2);bx('roomwall',102.1,102.2,UP,6.8,-16.2,-12.05);bx('roomwall',118,118.1,UP,6.8,-16.2,-12.05);bx('roomwall',102.2,118,6.738,6.843,-16.2,-12.05);bx('roomwall',102.0,103.24,UP,6.8,-12.1,-12.02)
for x in np.arange(103.6,117.5,2.4): bx('panel2',x-.6,x+.6,6.73,6.755,-14.2,-13.9)
bx('navy',105.2,107.1,UP+.5,UP+.62,-14.9,-14.3);bx('white',105.3,107.0,UP,UP+.5,-14.75,-14.45);bx('timber',109.5,111.2,UP+.7,UP+.75,-15.6,-15.0)
# ---- Hallway and stair details
for x in np.arange(99.9,118.2,.6): bx('white',x-.011,x+.011,6.742,6.752,-12 if x>102.6 else -13,-10 if x>102.6 else -8.95)
for z in (-9.35,-9.95,-10.55,-11.15,-11.75,-12.35): bx('white',99.5,118.2 if -12<z<-10 else 102.55,6.742,6.752,z-.011,z+.011)
for a in ((99.55,99.565,UP,UP+.10,-12.9,-9.0),(102.7,118.2,UP,UP+.10,-10.012,-10.0),(99.55,100.06,UP,UP+.10,-8.985,-8.95),(101.04,101.31,UP,UP+.10,-8.985,-8.95),(102.29,102.55,UP,UP+.10,-8.985,-8.95)): bx('grey',*a)
for x in (100.1,101.35): bx('brass',x+.10,x+.18,UP+.95,UP+1.28,-9.012,-8.99);bx('beige',x-.05,x,UP,6.20,-9.02,-8.95);bx('beige',x+.9,x+.95,UP,6.20,-9.02,-8.95);bx('beige',x-.05,x+.95,6.15,6.20,-9.02,-8.95)
for x in (98.26,): bx('alu',x-.03,x+.03,2.95,3.05,-16.63,-16.56);bx('alu',x-.12,x+.0,2.99,3.01,-16.58,-16.56)
bx('alu',97.42,97.70,4.0,4.08,-16.64,-16.56);bx('alu',97.55,97.57,4.03,4.05,-16.60,-16.35)
for y in (2.0,): frame('beige',97.30,98.40,2,4.16,-16.70,-16.62,.05,.06,.0)
# Closed sides under the upper flights, so the well reads as painted plaster and not a hole
quad('gloss',[(100.235,.8,-12.98),(100.235,.8,-15.12),(100.235,2.99,-15.12),(100.235,4.14,-12.98)]);quad('gloss',[(98.74,.8,-15.085),(100.25,.8,-15.085),(100.25,2.86,-15.085),(98.74,2.10,-15.085)]);quad('gloss',[(98.765,.8,-12.98),(98.765,.8,-15.1),(98.765,2.12,-15.1),(98.765,.93,-12.98)])
bx('tube',98.9,100.1,7.03,7.07,-15.2,-14.9)
bx('tread',96.6,99.4,-.2,.012,-8.36,-7.96);bx('tread',80.45,82.55,-.2,.012,-8.36,-7.96)
# ---- Painted arrows, laid just above whatever is underneath
sh=np.array([[-.34,-.26],[0,.10],[.34,-.26],[.34,.02],[0,.38],[-.34,.02]]);AV=[];AF=[]
# The web model lifted the arrows behind the fountain onto stair treads that are not there, so lay that stretch out again, evenly.
way=np.array(W['route']['path'],'f8')[:,[0,2]];run=np.r_[0,np.cumsum(np.hypot(*np.diff(way,axis=0).T))];near=lambda m:run[np.argmin(np.hypot(way[:,0]-m[3,0],way[:,1]-m[3,2]))]
bad=[i for i,m in enumerate(AM) if m[3,0]<60 and m[3,2]<-8.1];i0,i1=bad[0]-1,bad[-1]+1
def flat(s):
    q=lambda s:np.array([np.interp(s,run,way[:,0]),np.interp(s,run,way[:,1])]);c=q(s);d=q(s+.3)-q(s-.3);d/=np.linalg.norm(d);return np.array([[-d[1],0,d[0],0],[0,1,0,0],[-d[0],0,-d[1],0],[c[0],0,c[1],1]])
s0,s1=near(AM[i0]),near(AM[i1]);k=int(round((s1-s0)/1.55));AM=np.array(list(AM[:i0+1])+[flat(s0+(s1-s0)*j/k) for j in range(1,k)]+list(AM[i1:]));print('arrows relaid',len(bad),'->',k-1)
for m in AM:
    p=np.c_[sh[:,0],np.zeros(6),-sh[:,1],np.ones(6)]@m;p=p[:,:3];x,y,z=m[3,0],m[3,1],m[3,2]
    if x>90 and -9.7<z<-9.3: continue   # half inside a step
    if z>-8.1 or x<60: h=.075 if 33.8<x<68.2 else .034 if x>69 else .068 if x>33.2 else .036 if x>25.4 else .026;p[:,1]=h
    else: p[:,1]=p[:,1]-.012
    o=len(AV);AV+=list(p);AF+=[(o+0,o+1,o+4,o+5),(o+1,o+2,o+3,o+4)]
mesh('arrows',b3(np.array(AV)),np.array(AF),M['paint'],'arrows')
# ---- More trees: across the street and all around, so the horizon is green like the real one
def grow(x,z,s,k=None):
    k=int(R.integers(0,4)) if k is None else k;r=float(R.uniform(0,6.28))
    for me in T[k]: put(me,'plants',(x,-z,0),(0,0,r),(s*R.uniform(.92,1.08),s*R.uniform(.92,1.08),s*R.uniform(.95,1.1)))
for x in np.arange(74,137,5.6): grow(x+R.uniform(-.8,.8),11.6+R.uniform(-.8,.9),R.uniform(1.0,1.3))
for x in np.arange(137,150,5.): 
    for z in np.arange(-26,30,6.): grow(x+R.uniform(-1.5,1.5),z+R.uniform(-1.5,1.5),R.uniform(1.15,1.6))
for i in range(130):
    a=R.uniform(0,6.28);d=R.uniform(105,210);x,z=60+d*math.cos(a)*1.15,d*math.sin(a)
    if abs(z)<34 and -60<x<150: continue
    grow(x,z,R.uniform(1.1,1.7))
for x,z in ((-20,-30),(-28,-24),(-34,-32),(-27,30),(-20,36),(-10,34),(2,36),(14,34),(24,30),(28,22)): grow(x,z,R.uniform(1.1,1.4))
# ---- Fallen leaves
n=520;lx=np.r_[R.uniform(70,100,300),R.uniform(34,68,120),R.uniform(100,130,100)];lz=np.r_[-7.85+R.beta(1.2,1.6,300)*5.6,R.uniform(-9.5,8,120),R.uniform(-7.8,-2,100)];sh=np.array([[0,.34],[0,-.08],[.24,-.02],[.50,.12],[.30,.30],[.44,.62],[.17,.60],[0,1.0],[-.17,.60],[-.44,.62],[-.30,.30],[-.50,.12],[-.24,-.02]]);tr=np.array([[0,i,i%12+1] for i in range(1,13)])
a=R.uniform(0,6.28,n);s=R.uniform(.07,.14,n);X=sh[None,:,0]*s[:,None];Y=(sh[None,:,1]-.4)*s[:,None];h=np.where((lx>33.8)&(lx<68.2),.075,.03)[:,None]+R.uniform(.002,.02,n)[:,None]+np.abs(X)*R.uniform(.1,.6,n)[:,None]+Y**2*R.uniform(0,5,n)[:,None]
v=np.stack([lx[:,None]+X*np.cos(a)[:,None]-Y*np.sin(a)[:,None],-lz[:,None]+X*np.sin(a)[:,None]+Y*np.cos(a)[:,None],h],-1);reg('litter',leafmat('litter','#4a2f17','#8a5a24','#b98d3a',.15,.6));mesh('litter',v.reshape(-1,3),(tr[None]+np.arange(n)[:,None,None]*13).reshape(-1,3),M['litter'],attr=np.repeat(R.uniform(0,1,n),13))
# ---- Round enamel signs: not this door, come in here
def badge(tag,hexc,x,y,z,file,R0=.42,yaw=0.):
    def en(g,c): return g.done(g.pbr(c,.16,None,Coat_Weight=1.,Coat_Roughness=.03,Emission_Color=c,Emission_Strength=.40))
    g=G('en_'+tag);reg('en_'+tag,en(g,g.image(file,uv=True,ext='EXTEND')))
    if 'en_w' not in M: reg('en_w',en(G('en_w'),(.88,.88,.88,1)))
    k=96;an=np.arange(k)/k*2*np.pi;cy,sy=math.cos(yaw),math.sin(yaw)
    def world(p): p=np.asarray(p,'f4');return b3(np.stack([x+p[...,0]*cy+p[...,2]*sy,y+p[...,1],z-p[...,0]*sy+p[...,2]*cy],-1))
    V=[];Fc=[];pr=[(R0*.90,.018),(R0*.915,.036),(R0*.985,.036),(R0,.02),(R0,-.03),(R0*.98,-.036),(0.001,-.036)]
    for r,zz in pr: V+=[(r*math.cos(q),r*math.sin(q),zz) for q in an]
    for q in range(len(pr)-1):
        for i in range(k): j=(i+1)%k;Fc.append((q*k+i,(q+1)*k+i,(q+1)*k+j,q*k+j))
    mesh('badge',world(V),np.array(Fc),M['en_w'],'badges')
    r=R0*.905;V=[(0,0,.018)]+[(r*math.cos(q),r*math.sin(q),.018) for q in an];F_=np.array([[0,1+i,1+(i+1)%k] for i in range(k)]);uv=np.array([(.5+p[0]/R0*118/256,.5+p[1]/R0*118/256) for p in V])[F_.ravel()];mesh('badge',world(V),F_,M['en_'+tag],'badges',uv=uv);Vb=[(-a_,b_,-.0365) for a_,b_,_ in V];mesh('badge',world(Vb),F_,M['en_'+tag],'badges',uv=uv)
badge('no','#c8201a',81.5,1.62,-8.02,'bd_no.png',.42,.10)
badge('yes','#1f9a3c',98.,2.90,-7.93,'bd_yes.png',.40,-.20)
# ---- Daylight fill under the Westfield bridge, where a camera would open up its exposure
def area(x,y,z,sx,sz,w,col=(1.,.93,.84),up=False):
    l=bpy.data.lights.new('fill','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sz;l.energy=w;l.color=col;o=bpy.data.objects.new('fill',l);o.location=(x,-z,y);o.rotation_euler=(math.pi if up else 0,0,0);C['lamps'].objects.link(o);o.visible_camera=False;o.visible_glossy=False;return o
for x,z in ((17,-4),(23,-3),(29,-2),(22,-12),(22,8)): area(x,4.6,z,5,6,230);area(x,1.2,z,5,6,150,(1.,.90,.78),True)
area(91.2,3.2,-11.5,5,4,90,(1.,.86,.66))
flush(BX,Q,'b_')
v,f=boxes([g for g,_ in GB]);o=mesh('goods',v,f,M['goods']);c=np.array([lin(c) for _,c in GB],'f4').repeat(8,0);o.data.attributes.new('col','FLOAT_COLOR','POINT').data.foreach_set('color',c.ravel());print('goods',len(GB))
exec(open(HERE+'fountain.py').read())
