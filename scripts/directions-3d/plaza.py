# Around the fountain: what stands on the other corners of Florence St and Hunter St. Same coordinates (x east, y up, z south), metres.
# trim() takes the first model's stand-ins away while build.py loads them; plaza() builds the real neighbours at the end.
CUT,TURN,SPAN=-118+18*158/53,26*158/53,40.     # where the round bridge meets the north building; how far its east half is turned to make the south half
RING={'sandDark','pale','metal','roof','curtain','spandrel','timber','tile','steel','white','light','shade'};LOW={'shade','curtain','pale','steel'};SPIN={}
def trim(k,where,P,N,U):
    """P, N, U: the triangles of one shape. Returns the ones to keep, and stores a turned copy of the bridge."""
    T_=P.reshape(-1,3,3);c=T_.mean(1);a=np.degrees(np.arctan2(c[:,2],c[:,0]));r=np.hypot(c[:,0],c[:,2]);cen=(P.min(0)+P.max(0))/2;keep=np.ones(len(T_),bool);size=np.ptp(P,axis=0)
    pick=lambda q:(P.reshape(-1,3,3)[q].reshape(-1,3),N.reshape(-1,3,3)[q].reshape(-1,3),U.reshape(-1,3,2)[q].reshape(-1,2))
    if where=='front': return pick(~((c[:,0]<62)&(c[:,2]>-60)&(c[:,2]<75)))      # stand-in blocks to the west and south
    if k in ('paving','asphalt','band','m1') or cen[0]>33:
        if k in ('pale','concrete','roof') and size[0]>60 and cen[2]<-20 and P[:,2].min()<-40: return pick(keep&False)   # north building: rebuilt with the right west wall
        return P,N,U
    long=size.max()>25
    if k in ('concrete',): return pick(keep&False)
    if k in ('pale','roof') and P[:,2].min()<-60: return pick(keep&False)
    if long and size[1]<14:
        if k in RING and r.min()>17:                       # the bridge itself and its rails: turn, then cut
            q=(a>SPAN-TURN)&(a<SPAN)&(c[:,1]>4.4)
            if P[:,1].min()>4.4 and q.any(): keepturn(k,*pick(q))
            low=P[:,1].min()<.3 or k=='pale';keep=a>(-118+17*94/31 if low else CUT)
        return pick(keep)
    ca=math.degrees(math.atan2(cen[2],cen[0]));cr=math.hypot(cen[0],cen[2])
    if 14<cr<33 and P[:,1].max()>.1:
        if ca<CUT+(1.2 if cr>18 and k in ('white','m3') and size.max()>4 else -.1) and cen[2]<-12 and not (k in ('white','m3') and cen[0]>8): return pick(keep&False)
        if SPAN-TURN+.5<ca<SPAN and cr>17 and ((k in RING|{'m3'} and P[:,1].min()>4.4 and size.max()<12) or k in ('navy','grey') and cr>21 and P[:,1].min()<.1) and not (k in ('white','m3') and size.max()>3.2):
            if k in ('navy','grey') and abs(ca-21)<6: return P,N,U
            keepturn(k,P,N,U)
    return P,N,U
def keepturn(k,P,N,U):
    t=math.radians(TURN);c,s=math.cos(t),math.sin(t);M_=np.array([[c,0,s],[0,1,0],[-s,0,c]],'f4');SPIN.setdefault(k,[]).append((P@M_,N@M_,U))

SOFT=[float(v) for v in os.environ.get('SOFT','3400,3600,700,2200').split(',')]
def plaza():
    PM={};PQ={};global BX,Q
    RG=np.random.default_rng(77)
    # ---- surfaces
    def clad(name,hexcol,w,h,rough=.55,seam=.35):          # sheets of metal or concrete with open joints
        g=G(name);o=g.xyz();j=lambda v,s:g.ramp(g.m_('ABSOLUTE',g.m_('SUBTRACT',g.m_('FRACT',g.m_('DIVIDE',v,s)),.5)),.5-.022/s,.5-.006/s,0.,1.)
        ln=g.m_('MAXIMUM',j(g.m_('ADD',o[0],o[1]),w),j(o[2],h));n=g.noise(.8,5,.65);run=g.noise(1,5,.7,g.scale(g.pos,(2.6,2.6,.12)))
        c=g.tone(lin(hexcol),g.ramp(n,.25,.75,.93,1.05));c=g.mix(g.m_('MULTIPLY',g.ramp(run,.5,.8),.22),c,(.12,.11,.10));c=g.mix(g.m_('MULTIPLY',ln,seam),c,(.05,.05,.05));return g.done(g.pbr(c,rough,g.bump(ln,.006,-1.),spec=.4))
    reg('w_cream',wall('w_cream','#d5c6a9',streak=.34));reg('w_brown',wall('w_brown','#5d5042',.0014,.3));reg('w_char',wall('w_char','#33353a',.0008,.12,.2,.5));reg('w_beige',wall('w_beige','#c0a983',.002,.3));reg('w_beige2',wall('w_beige2','#ad946c',.002,.3));reg('w_apt',wall('w_apt','#e5d8b4',.0014,.2));reg('w_brick',wall('w_brick','#8a6a55',.003,.25))
    reg('w_grey',wall('w_grey','#8d9092',.0012,.25));reg('w_granite',wall('w_granite','#a3937f',.002,.2,.5,.7));reg('w_podium',wall('w_podium','#73777a',.0008,.15,.4,.45));reg('w_clad',clad('w_clad','#a3a5a1',3.0,1.2));reg('w_mintm',metal('w_mintm','#b9d6cb',.18,coat=.6));reg('w_box',facade('w_box','#33495b',.34,3.4,1.2,None,.6));reg('w_dark',facade('w_dark','#10171c',.10,1.35,1.4,None,.25));reg('w_shop',facade('w_shop','#1a2024',.12,2.4,3.6,None,2.2))
    reg('w_red',metal('w_red','#c4112b',.32,coat=.3));reg('w_blue',metal('w_blue','#1787bd',.3,coat=.3));reg('w_tile',wall('w_tile','#a35a3c',.004,.2));reg('w_orange',wood('w_orange','#9a4f24','#c97a3f',.5,2,.4));reg('w_soffit',metal('w_soffit','#e4e4df',.5,bev=0));reg('w_ppale',paved('w_ppale','foot',1.6,rough=.7,stain=.6,tint=(1.45,1.38,1.28)));reg('w_pred',paved('w_pred','red',1.6,rough=.76,stain=.6,tint=(1.35,1.12,1.05)));reg('w_leafgreen',metal('w_leafgreen','#2d6b6e',.4))
    for n,gl in (('w_stg',.25),('w_branch',.25),('w_square',.2),('w_atm',.4),('w_anz',.25),('w_news',.1),('w_food',.05),('w_event',.35),('w_mint',.0),('w_ban1',0.),('w_ban2',0.),('w_ban3',0.),('w_lamp',0.)): reg(n,printed(n,n+'.png',.34,gl))
    fig=leafmat('w_fig','#17290f','#2b4417','#54702c',.30,.36);gum=leafmat('w_gum','#2e3f20','#4d6231','#8a9558',.34,.5);plane=leafmat('w_plane','#3b5f1c','#6f9630','#b5c552',.45)
    KIND={'leaf':leafy}
    for n,m in (('fig',fig),('gum',gum),('plane',plane)): KIND[n]=m
    LV={};T=[(bpy.data.meshes[f'wood{i}'],bpy.data.meshes[f'leaves{i}']) for i in range(4)]
    def tree(x,z,s,k,kind='plane',tall=1.):
        if kind not in LV: LV[kind]=[]; [LV[kind].append(q[1].copy()) for q in T]; [me.materials.clear() or me.materials.append(KIND[kind]) for me in LV[kind]]
        r=float(RG.uniform(0,6.28));sc_=(s*RG.uniform(.94,1.06),s*RG.uniform(.94,1.06),s*tall)
        for me in (T[k][0],LV[kind][k]): o=put(me,'front',(x,-z,0),(0,0,r),sc_)
    # ---- drawing helpers
    def add(m,v,f,tag=''): PM.setdefault((WH[0],m),[]).append((np.asarray(v,'f4').reshape(-1,3),np.asarray(f,int)))
    WH=['front'];BOXF=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
    def bx_(m,x0,x1,y0,y1,z0,z1):
        x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1));add(m,[[x,y,z] for y in (y0,y1) for z in (z0,z1) for x in (x0,x1)],BOXF)
    class Fr:
        """A wall seen from outside, from its left end to its right end: u along it, y up, d out of it."""
        def __init__(s,l,r): s.o=np.array(l,float);v=np.array(r,float)-s.o;s.L=float(np.hypot(*v));s.t=v/s.L;s.n=np.array([-s.t[1],s.t[0]])
        def p(s,u,y,d): q=s.o+s.t*u+s.n*d;return [q[0],y,q[1]]
        def b(s,m,u0,u1,y0,y1,d0,d1): add(m,[s.p(u,y,d) for y in (y0,y1) for d in (d0,d1) for u in (u0,u1)],BOXF)
        def q(s,m,u0,u1,y0,y1,d,uv=((0,0),(1,0),(1,1),(0,1))): PQ.setdefault((WH[0],m),[]).append(([s.p(u0,y0,d),s.p(u1,y0,d),s.p(u1,y1,d),s.p(u0,y1,d)],uv))
        def grid(s,m,u0,u1,y0,y1,nu,ny,w=.05,d0=-.03,d1=.03):
            for i in range(nu+1): u=u0+(u1-u0)*i/nu;s.b(m,u-w/2,u+w/2,y0,y1,d0,d1)
            for j in range(ny+1): y=y0+(y1-y0)*j/ny;s.b(m,u0,u1,y-w/2,y+w/2,d0,d1-.004)
        def glazed(s,m,frame,u0,u1,y0,y1,nu,ny,w=.06,d=-.08): s.b(m,u0,u1,y0,y1,d-.06,d);s.grid(frame,u0,u1,y0,y1,nu,ny,w,d-.02,d+.06)
    def prism(m,pts,y0,y1):
        n=len(pts);v=[[x,y,z] for y in (y0,y1) for x,z in pts];tri=[[0,i,i+1,i+1] for i in range(1,n-1)];add(m,v,[t for t in tri]+[[a+n for a in t] for t in tri]+[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)])
    def ring(m,cx,cz,r0,r1,y0,y1,a0,a1,n=24):
        a=np.radians(np.linspace(a0,a1,n+1));v=[[cx+r*math.cos(q),y,cz+r*math.sin(q)] for q in a for y in (y0,y1) for r in (r0,r1)];f=[]
        for i in range(n): o=i*4;f+=[[o,o+1,o+5,o+4],[o+2,o+6,o+7,o+3],[o,o+4,o+6,o+2],[o+1,o+3,o+7,o+5]]
        e=n*4;add(m,v,f+[[0,2,3,1],[e,e+1,e+3,e+2]])
    SM={}
    def cyl(m,x,z,prof,k=28): # a turned shape: list of (radius, height)
        a=np.arange(k)/k*2*np.pi;v=np.array([[x+r*math.cos(q),y,z+r*math.sin(q)] for r,y in prof for q in a]);f=[[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in range(len(prof)-1) for j in range(k)];SM.setdefault((WH[0],m),[]).append((v,np.array(f)))
    def column(x,z,h,r=.3,y=0.): cyl('navy',x,z,[(r,y+1.2),(r,h)]);cyl('steel2',x,z,[(r+.05,y),(r+.05,y+1.22),(r,y+1.22)])
    def tent(m,x,z,w,y0,y1,skirt=.28,pole=True,frame='white'):
        pr=[(1,0),(.80,.12),(.60,.28),(.40,.50),(.20,.76),(.05,1.)];v=[];f=[]
        for a,h in pr: v+=[[x+a*w*sx,y0+(y1-y0)*h,z+a*w*sz] for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]
        for i in range(len(pr)-1): f+=[[i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j] for j in range(4)]
        o=len(v);v+=[[x+w*sx,y0-skirt,z+w*sz] for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))];f+=[[j,(j+1)%4,o+(j+1)%4,o+j] for j in range(4)];e=o-4;f.append([e,e+1,e+2,e+3]);add(m,v,f)
        if pole:
            for sx in (-1,1):
                for sz in (-1,1): bx_(frame,x+sx*(w-.04)-.04,x+sx*(w-.04)+.04,0,y0,z+sz*(w-.04)-.04,z+sz*(w-.04)+.04)
    def lamp(x,z,side=1,h=6.4,ban='w_lamp'):
        cyl('grey',x,z,[(.10,0),(.085,h)],14);bx_('grey',x,x+side*1.25,h-.32,h-.24,z-.03,z+.03);bx_('grey',x+side*.75,x+side*1.45,h-.30,h-.20,z-.10,z+.10)
        bx_('grey',x+side*.05,x+side*.95,h-.62,h-.58,z-.02,z+.02);bx_('grey',x+side*.05,x+side*.95,h-3.12,h-3.08,z-.02,z+.02)
        f=Fr((x+side*.50-.4,z+.012),(x+side*.50+.4,z+.012));f.q(ban,0,.8,h-3.08,h-.62,0);f=Fr((x+side*.50+.4,z-.012),(x+side*.50-.4,z-.012));f.q(ban,0,.8,h-3.08,h-.62,0)
    def bench(x,z,ang,L=1.9):
        c,s=math.cos(ang),math.sin(ang);f=Fr((x-c*L/2,z-s*L/2),(x+c*L/2,z+s*L/2))
        for i in range(5): f.b('steel2',0,L,.43,.455,-.22+i*.10,-.22+i*.10+.075)
        for i in range(3): f.b('steel2',0,L,.58+i*.12,.66+i*.12,-.30-i*.03,-.275-i*.03)
        for u in (.12,L-.12): f.b('steel',u-.03,u+.03,0,.43,-.20,.16);f.b('steel',u-.03,u+.03,.43,.95,-.36,-.31)
    # ---- what the first model had here: shrubs of the café stay, its trees and blocks go
    for o in list(C['plants'].objects):
        x,z=o.location.x,-o.location.y
        if (x<33 and -62<z<72 and not (x>6 and 8<z<17) or -120<x<33 and abs(z)<75 and x<-20) and o.dimensions.z>1.5: bpy.data.objects.remove(o)
    for o in [o for n in ('main','front') for o in C[n].objects if o.name.startswith('far')]:
        n=len(o.data.vertices);v=np.empty(n*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);lo,hi=v.min(0),v.max(0);x0,x1,z0,z1=lo[0],hi[0],-hi[1],-lo[1]
        if x0<76 and x1>-105 and z0<76 and z1>-62: bpy.data.objects.remove(o)
        elif x1>-20 and x0<12 and abs((z0+z1)/2)>70: bpy.data.objects.remove(o)      # Hunter St runs through here
    for k,L in SPIN.items():
        P,N,U=(np.concatenate([l[i] for l in L]) for i in range(3));mesh('south:'+k,b3(P),np.arange(len(P)).reshape(-1,3),M[k],'front',U,b3(N))
    print('bridge, south half:',{k:len(v) for k,v in SPIN.items()})
    # ==== Ground: the mall to the west, with its red and white chequered paving
    bx_('paving',-99,-57.9,-.3,-.003,-13,13.5);bx_('paving',-13,12,-.3,-.003,60.9,76)
    for sec in range(7):
        x0=-21.5-sec*11.4
        for z0 in (-4.9,1.1):
            for i in range(7):
                for j in range(3): bx_('w_pred' if (i+j)%2 else 'w_ppale',x0-(i+1)*1.2,x0-i*1.2,-.05,.011,z0+j*1.2,z0+(j+1)*1.2)
            for zz in (z0-.32,z0+3.6): bx_('w_podium',x0-8.4,x0,-.05,.012,zz,zz+.32)
        bx_('w_podium',x0-10.1,x0-9.7,-.05,.011,-7.4,7.6)
    # ==== North west: the St.George corner, then the shops along both streets
    S1,E1=(-14.5,-10.8),(-10.8,-15.);ch=Fr(S1,E1);so_=Fr((-36.,-10.8),S1);ea=Fr(E1,(-10.8,-33.4))
    prism('w_cream',[(-36,-10.85),(-14.52,-10.85),(-10.85,-15.02),(-10.85,-33.4),(-36,-33.4)],4.3,6.75);prism('roof',[(-36,-11),(-14.6,-11),(-11,-15.1),(-11,-33.4),(-36,-33.4)],6.75,7.0)
    def cornice(f,u0,u1): # three heavy brown steps
        for y0,y1,d in ((6.72,6.98,.10),(6.98,7.10,.30),(7.10,7.46,.46),(7.46,7.56,.38),(7.56,7.86,.56)): f.b('w_brown',u0,u1,y0,y1,-.35,d)
    cornice(so_,0,so_.L-.05);cornice(ea,.05,ea.L)
    def strip(f,wins,y0=5.05,y1=6.36):
        for u0,u1,n in wins: f.glazed('w_dark','dark',u0,u1,y0,y1,n,1,.06,-.02);f.b('w_brown',u0-.05,u1+.05,y0-.09,y0-.03,-.1,.10)
    strip(ch,[(.75,ch.L-.75,4)]);strip(ea,[(1.0,6.4,5),(6.95,8.9,2),(9.45,11.4,2),(11.95,13.4,2),(13.9,17.8,4)]);strip(so_,[(.6,4.6,4),(5.2,7.2,2),(7.8,9.8,2),(10.4,12.4,2),(13.,15.,2),(15.6,20.3,5)])
    k=20;top=lambda u:6.7+(.62+1.48*max(0.,1-((u-ch.L/2)/(ch.L/2-.12))**2)**.62)      # the round gable over the corner
    for i in range(k):
        u0,u1=ch.L*i/k,ch.L*(i+1)/k;a,b_=top(u0),top(u1);v=[ch.p(u,y,d) for d in (-.35,.12) for u,y in ((u0,6.7),(u1,6.7),(u1,b_),(u0,a))];add('w_cream',v,[[4,5,6,7],[0,3,2,1],[3,7,6,2]]);v=[ch.p(u,y,d) for d in (-.36,.17) for u,y in ((u0,a),(u1,b_),(u1,b_+.10),(u0,a+.10))];add('w_brown',v,[[4,5,6,7],[3,7,6,2],[0,1,5,4]])
    ch.b('white',ch.L/2-.70,ch.L/2+.70,7.02,8.42,.12,.26);ch.q('w_square',ch.L/2-.68,ch.L/2+.68,7.04,8.40,.264)
    # the awning, with the bank's colours round the corner
    aS,aE=(-13.75,-7.9),(-7.75,-14.);prism('w_soffit',[(-36,-10.7),(-14.45,-10.7),(-10.7,-14.95),(-10.7,-33.4),(-7.75,-33.4),aE,aS,(-36,-7.9)][::-1],3.50,3.56) if 0 else None
    for poly in ([(-36,-11),(-36,-7.9),aS,S1],[S1,aS,aE,E1],[E1,aE,(-7.75,-33.4),(-11,-33.4)]): prism('w_soffit',poly,3.50,3.58);prism('w_grey',poly,4.20,4.30)
    fc,fs,fe=Fr(aS,aE),Fr((-36,-7.9),aS),Fr(aE,(-7.75,-33.4))
    for f in (fc,fs,fe): f.b('w_soffit',0,f.L,3.52,4.22,-.10,0.);f.b('grey',-.01,f.L+.01,4.20,4.34,-.14,.06)
    def fascia(f,L,y0=3.55,y1=4.18):
        for m,u0,u1,sl0,sl1 in L: c_=(u0-sl0,u1-sl1,u1+sl1,u0+sl0);a_,b_=min(c_),max(c_);PQ.setdefault((WH[0],m),[]).append(([f.p(c_[0],y0,.012),f.p(c_[1],y0,.012),f.p(c_[2],y1,.012),f.p(c_[3],y1,.012)],[((q-a_)/(b_-a_),h) for q,h in zip(c_,(0,0,1,1))]))
    fascia(fc,[('w_branch',0.,5.6,0,0),('w_red',5.6,6.7,0,.36),('w_stg',6.7,fc.L,.36,0)]);fascia(fe,[('w_stg',0,2.7,0,-.36),('w_red',2.7,3.5,-.36,0),('w_branch',3.5,7.0,0,0),('w_red',7.0,7.9,0,-.36),('w_stg',7.9,10.6,-.36,0),('w_anz',11.6,14.9,0,0),('w_blue',14.9,18.4,0,0)])
    fascia(fs,[('w_stg',fs.L-3.4,fs.L,.36,0),('w_red',fs.L-4.6,fs.L-3.4,0,.36),('w_branch',fs.L-8.2,fs.L-4.6,0,0),('w_red',fs.L-10.,fs.L-8.2,.36,0),('w_news',.4,4.4,0,0)])
    # the banking hall behind dark piers and tall glass
    bx_('vinyl',-35.8,-11,-.2,.02,-33,-11);bx_('w_soffit',-35.8,-11,3.42,3.5,-33,-11.);bx_('roomwall',-35.8,-11.1,0,3.5,-19.2,-19.);bx_('roomwall',-27.2,-27,0,3.5,-19,-11.2);bx_('roomwall',-19.2,-19.,0,3.5,-33,-19)
    for x in np.arange(-25.4,-12.4,2.4):
        for z in (-12.8,-15.2,-17.6):
            if x-z<1.2: bx_('panel',x-.55,x+.55,3.40,3.418,z-.14,z+.14)
    bx_('timber',-24,-19,0,1.05,-17.6,-17);bx_('white',-24.1,-18.9,1.05,1.10,-17.7,-16.9);bx_('w_red',-24,-15,2.0,2.7,-18.99,-18.95)
    for x,z in ((-17.2,-13.4),(-16.2,-14.6),(-22.5,-13.),(-14.,-17.4)): bx_('w_leafgreen',x-.32,x+.32,.40,.48,z-.32,z+.32);bx_('w_leafgreen',x-.32,x+.32,.48,.95,z-.32,z-.26);bx_('dark',x-.04,x+.04,0,.4,z-.04,z+.04)
    st=Fr((-17.9,-14.4),(-14.4,-18.4)) # the stair seen through the corner glass
    for i in range(9): st.b('w_grey',.3+i*.30,.62+i*.30,.17*i+.10,.17*i+.17,-1.1,0.)
    for i in range(9): st.b('steel2',.44+i*.30,.47+i*.30,.17*i+.17,.17*i+1.07,-.02,.01)
    def shopglass(f,parts,y1=3.44,base=.38):
        for m,u0,u1,n in parts:
            if m=='pier': f.b('w_char',u0,u1,0,y1+.08,-.45,.03);continue
            f.b('w_char',u0,u1,0,base,-.30,-.02);f.b('w_char',u0,u1,y1-.45,y1+.08,-.3,-.02);f.b('clear' if m=='glass' else m,u0,u1,base,y1-.45,-.14,-.12)
            for i in range(n+1): u=u0+(u1-u0)*i/n;f.b('steel',u-.012,u+.012,base,y1-.45,-.15,-.10)
    shopglass(ch,[('pier',-.05,.62,0),('glass',.62,ch.L-.62,5),('pier',ch.L-.62,ch.L+.05,0)]);shopglass(ea,[('pier',0,.35,0),('glass',.35,5.4,4),('pier',5.4,6.0,0),('w_shop',6.0,8.6,1),('pier',8.6,9.6,0),('w_shop',9.6,14.2,3),('pier',14.2,14.9,0),('w_shop',14.9,18.0,2),('pier',18.0,18.4,0)])
    shopglass(so_,[('w_shop',.3,5.6,3),('pier',5.6,6.2,0),('w_shop',6.2,9.8,2),('pier',9.8,10.4,0),('glass',10.4,15.2,3),('pier',15.2,15.8,0),('glass',15.8,21.1,4),('pier',21.1,21.5,0)])
    for f,u in ((ch,1.5),(ea,3.6),(so_,17.6)):   # small lit signs hung under the awning, square to the street
        a,b_=f.p(u,0,.55),f.p(u,0,2.15);h=Fr((a[0],a[2]),(b_[0],b_[2]));h.b('white',0,1.6,2.72,3.14,-.05,.05);h.q('w_atm',0,1.6,2.73,3.13,.054);h2=Fr((b_[0],b_[2]),(a[0],a[2]));h2.q('w_atm',0,1.6,2.73,3.13,.054);[h.b('grey',v-.02,v+.02,3.14,3.5,-.02,.02) for v in (.3,1.3)]
    cyl('grey',-15.2,-8.8,[(.17,0),(.17,.92),(.13,.95),(.13,1.10),(.0,1.14)]) # the light post at the corner
    # neighbours: plain two-storey shops with awnings
    def shops(f,u,end,seed,signs={}):
        g_=np.random.default_rng(seed);i=0
        while u<end-3:
            w=min(float(g_.uniform(6.5,10.5)),end-u);h=float(g_.uniform(6.6,9.2));m=['w_brick','w_cream','w_beige','w_grey','cream','terracotta'][int(g_.integers(0,6))];f.b(m,u,u+w-.02,3.4,h,-18,0);f.b('w_brown' if i%2 else 'concrete',u,u+w-.02,h,h+.28,-18,.16)
            n=max(2,int(w/2.1))
            for j in range(n): c=u+w*(j+.5)/n;f.glazed('w_dark','dark' if i%2 else 'white',c-.62,c+.62,4.95,6.15 if h<8 else 6.7,2,1,.06,.0)
            f.b('w_soffit',u,u+w-.02,3.18,3.28,0,2.7);f.b(['w_blue','steel','w_brown','w_leafgreen','w_grey','sage'][int(g_.integers(0,6))],u,u+w-.02,3.16,3.78,2.62,2.72);f.b('grey',u,u+w-.02,3.78,3.84,-.02,2.74)
            if i in signs: f.q(signs[i],u+w*.1,u+w*.9,3.22,3.74,2.728)
            f.b('w_char',u,u+w-.02,0,3.4,-.6,-.25);f.b('w_shop',u+.3,u+w-.3,.35,2.95,-.24,-.2);f.grid('steel',u+.3,u+w-.3,.35,2.95,max(2,int(w/1.5)),1,.05,-.2,-.16);f.b('w_char',u,u+.3,0,3.4,-.25,.0);f.b('w_char',u+w-.32,u+w-.02,0,3.4,-.25,.0);u+=w;i+=1
    shops(ea,18.5,78,5);wr=Fr((-96,-10.8),(-36.05,-10.8));shops(wr,0,wr.L,11,{7:'w_news'})
    # ==== Apartments behind the bank: seven pale floors with round balconies, and a steel pergola on the roof
    ap=Fr((-24.,-34.),(-24.,-62.));bx_('w_apt',-44,-24,0,17.4,-62,-34);bx_('w_apt',-42,-27,17.4,20.0,-58,-38);bx_('w_brown',-44.2,-23.8,17.4,17.7,-62.2,-33.8)
    sf=Fr((-44,-34),(-24,-34))
    for fl in range(2,6):
        y=fl*2.95+.4
        for f,us in ((ap,(3.4,9.6,15.8,22.)),(sf,(3.5,10.,16.5))):
            for u in us:
                f.glazed('w_dark','white',u-1.25,u+1.25,y+.1,y+2.25,3,1,.06,.02);c=f.p(u,0,0);a0=math.degrees(math.atan2(-f.t[1],-f.t[0]));ring('w_apt',c[0],c[2],0.,1.95,y-.16,y,a0-180 if 0 else a0+180 if 0 else math.degrees(math.atan2(f.n[1],f.n[0]))-90,math.degrees(math.atan2(f.n[1],f.n[0]))+90,14);na=math.degrees(math.atan2(f.n[1],f.n[0]))
                ring('dark',c[0],c[2],1.88,1.93,y+1.0,y+1.06,na-90,na+90,14);ring('w_apt',c[0],c[2],1.86,1.95,y,y+.42,na-90,na+90,14);[ring('dark',c[0],c[2],1.895,1.915,y+h,y+h+.02,na-90,na+90,14) for h in (.55,.67,.79,.91)]
            for u in (us[0]+3.1,us[1]+3.1): f.glazed('w_dark','white',u-.45,u+.45,y+.8,y+2.,1,1,.06,.02)
    for i in range(9): z=-37.5-i*2.6;bx_('steel',-30.5,-22.6,20.7+.35*math.sin(i*.55),20.85+.35*math.sin(i*.55),z-.05,z+.05)
    for x in np.arange(-30.4,-22.5,.75): bx_('steel',x-.035,x+.035,21.0,21.08,-59,-37)
    for x in (-30,-23): [bx_('steel',x-.06,x+.06,17.6,20.9,z-.06,z+.06) for z in (-38,-48,-58)]
    # ==== North east: Westfield north, west side along Hunter St
    WH[0]='extra'
    bx_('w_beige',9.6,69.6,0,12.0,-96,-30.1);bx_('w_beige',12.,31.2,0,4.6,-30.2,-24.9) if 0 else None;bx_('concrete',9.4,69.8,12.0,12.45,-96,-29.9)
    prism('dark',[(7.12,-34.9),(7.12,-21.15),(8.85,-20.45),(8.55,-19.1),(9.4,-19.1),(14.6,-30),(14.6,-34.9)],5.45,10.55);prism('grey',[(6.95,-35.05),(6.95,-20.95),(8.95,-20.2),(8.45,-18.9),(9.5,-18.9),(15,-29.9),(15,-35.05)],10.55,10.95);prism('dark',[(7.,-35),(7.,-21.),(8.9,-20.3),(8.4,-18.9),(9.4,-18.9),(14.8,-30),(14.8,-35)],5.36,5.46)
    bw=Fr((7,-35),(7,-21));bs=Fr((7,-21),(8.9,-20.3));rc=Fr((8.9,-20.35),(8.35,-18.95))
    for f,n in ((bw,5),(bs,1)): f.b('dark',0,f.L,5.46,6.55,-.1,.02);f.b('w_box',0,f.L,6.55,10.55,-.1,0.);f.grid('white',0,f.L,6.55,10.55,n,3,.085,-.02,.07);f.b('white',0,f.L,5.42,5.52,-.02,.10);f.b('white',-.05,f.L+.05,10.5,10.62,-.05,.12)
    rc.b('spandrel',0,rc.L,5.4,6.4,-.1,0);rc.b('curtain',0,rc.L,6.4,9.7,-.1,-.01);rc.grid('steel2',0,rc.L,6.4,9.7,2,2,.05,-.02,.04)
    for z in np.arange(-34.8,-21,1.2): bx_('grey',7.06,7.10,10.95,11.95,z-.02,z+.02)
    for y in (11.4,11.92): bx_('grey',7.05,7.11,y,y+.05,-35,-21)
    # restaurants under the glass box, on a stepped terrace
    gw=Fr((11.0,-48),(11.0,-24.9));gw.b('w_char',0,gw.L,0,4.4,-1.4,0);bx_('w_soffit',7.6,11,4.36,4.42,-48,-21.4);gw.b('w_shop',.6,gw.L-.4,1.1,3.6,.0,.03);gw.grid('dark',.6,gw.L-.4,1.1,3.6,14,1,.07,.03,.08);prism('w_char',[(7.7,-35),(7.7,-22.),(9.4,-21.),(10.9,-24.7),(10.9,-35)],4.42,5.36)
    for x in np.arange(1.,23,2.2): gw.b('bulbs',x,x+.10,2.75,2.85,.5,.6)
    for x,z in ((8.3,-20.9),(8.2,-28.),(8.2,-34.4)): column(x,z,5.4,y=0 if z>-22 else .75)
    pod=[(2.4,-21.9),(1.2,-23.2),(.5,-25.),(.4,-36.2),(11,-36.2),(11,-21.7),(6.,-20.9),(4.,-21.1)];prism('w_podium',pod,-.02,.75);prism('w_podium',[(x+(-.06 if x<9 else 0),z+(.06 if z>-30 else -.06)) for x,z in pod],.70,.78)
    for i in range(4): # curved granite steps at the corner
        r=2.6+(3-i)*.36;ring('w_granite',3.7,-24.3,.2,r,-.02,.15*(i+1)+.0,95,205,22)
    for a in (118,160,196):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a));q=[(3.7+c*r,-24.3+s*r,y) for r,y in ((2.2,1.65),(3.55,1.02))];[cyl('steel2',x,z,[(.022,y-.92),(.022,y)],10) for x,z,y in q]
        a_,b_=q;n=10;f=Fr((a_[0],a_[1]),(b_[0],b_[1]));v=[f.p(u,y,d) for u,y in ((0,a_[2]),(f.L,b_[2])) for d in (-.022,.022)];v+=[[p[0],p[1]+.045,p[2]] for p in v];add('steel2',v,[[0,1,3,2],[4,6,7,5],[0,2,6,4],[1,5,7,3],[0,4,5,1],[2,3,7,6]])
    for z in (-24.6,-28.6,-32.6):
        tent('sail',5.4,z,1.95,3.25,4.35,.26,False)
        for sx in (-1,1):
            for sz in (-1,1): bx_('white',5.4+sx*1.88-.05,5.4+sx*1.88+.05,.78,3.25,z+sz*1.88-.05,z+sz*1.88+.05)
        bx_('white',3.46,3.52,.80,1.75,z-1.8,z+1.8);bx_('cool',3.44,3.46,.95,1.6,z-1.6,z+1.6)
        for x,q in ((4.6,-.9),(6.2,.8),(4.7,.9),(6.3,-.9)): bx_('timber',x-.34,x+.34,1.48,1.52,z+q-.34,z+q+.34);bx_('dark',x-.03,x+.03,.78,1.48,z+q-.03,z+q+.03);[bx_('dark',x+s*.6-.2,x+s*.6+.2,1.22,1.26,z+q-.2,z+q+.2) or bx_('dark',x+s*.78-.02,x+s*.78+.02,.78,1.66,z+q-.2,z+q+.2) for s in (-1,1)]
    bx_('white',3.5,7.4,.80,1.75,-22.74,-22.68);bx_('cool',3.7,7.2,.95,1.6,-22.68,-22.66)
    WH[0]='front'
    # the long wall further up the street: shop panels, banners, and the cinema on top
    hw=Fr((9.45,-96),(9.45,-35));hw.b('w_beige',0,hw.L,4.4,12.0,-.5,.02);hw2=Fr((7.75,-48.5),(7.75,-35));hw2.b('w_beige',0,hw2.L,4.4,12.6,-2,0);hw2.b('concrete',-.1,hw2.L,12.6,12.85,-2.2,.12);bx_('w_soffit',7.8,11.,4.3,4.4,-48.5,-35)
    hw2.b('white',.3,6.0,4.75,9.6,0,.06);hw2.q('w_food',.4,5.9,6.95,9.5,.066);hw2.b('w_shop',.4,5.9,4.85,6.85,.05,.066);hw2.b('white',6.3,hw2.L-.2,4.75,9.6,0,.06);hw2.q('w_mint',6.4,hw2.L-.3,6.3,9.5,.066);hw2.b('w_mintm',6.4,hw2.L-.3,4.85,6.2,.05,.066);[hw2.b('white',u-.025,u+.025,4.75,9.6,.06,.09) for u in np.arange(6.35,hw2.L,1.35)]
    for i,z in enumerate((-51,-59,-67,-75,-83)):
        for s,m in ((1,('w_ban1','w_ban2','w_ban3')[i%3]),(-1,('w_ban1','w_ban2','w_ban3')[i%3])): f=Fr((7.1,z+.03),(9.0,z+.03)) if s>0 else Fr((9.0,z-.03),(7.1,z-.03));f.q(m,0,1.75,5.6,11.6,0)
        for y in (5.5,11.65): bx_('grey',7.05,9.5,y,y+.07,z-.03,z+.03)
        bx_('w_beige2',9.0,9.5,0,12.,z+3.2,z+4.2)
    for z in np.arange(-94,-50,4.4): bx_('w_shop',9.3,9.44,.3,3.3,z,z+3.6);bx_('w_mintm',6.9,9.4,4.0,4.12,z-.3,z+4.)
    bx_('w_clad',10.6,62,12.3,18.2,-88,-34.);bx_('w_clad',12.5,62,12.3,17.,-34.,-31.);bx_('concrete',10.4,62.2,18.2,18.5,-88.2,-33.8);cw=Fr((10.6,-88),(10.6,-34))
    for u in np.arange(2,53,6.4): cw.b('concrete',u,u+.5,12.3,18.9,0,.42);cw.b('grey',u+.2,u+.28,18.9,19.7,.1,.18)
    for u in np.arange(2.7,50,6.4): cw.glazed('w_dark','steel',u+.1,u+5.6,13.0,13.9,4,1,.05,.03)
    cw.b('dark',cw.L-6.6,cw.L-.6,15.4,16.55,.05,.16);cw.q('w_event',cw.L-6.5,cw.L-.7,15.45,16.5,.165);cs=Fr((10.6,-34.),(16.,-34));cs.b('dark',.4,5.,15.4,16.4,.05,.16);cs.q('w_event',.5,4.9,15.45,16.35,.165)
    # the street itself: gums, banners on the lamp posts, and dark figs in raised beds
    for x,z,s,k_ in ((-6.9,-30.8,1.5,1),(-6.4,-39.5,1.62,2),(-6.8,-52.,1.55,3),(-6.2,-65,1.6,1),(-6.6,-78,1.5,0),(-6.,-92,1.6,2)): tree(x,z,s,k_,'gum',1.28)
    for z in (-27.6,-46.,-60,-74): lamp(-6.9,z)
    for pts,h in (([(-2.6,-39.),(-1.4,-40.2),(5.2,-40.2),(5.2,-52),(-2.8,-52),(-3.2,-46)],.62),([(-2.4,-57),(5.2,-57),(5.2,-70),(-2.8,-70)],.62)): prism('w_podium',pts,0,h);cx=np.mean([p[0] for p in pts]);cz=np.mean([p[1] for p in pts]);prism('soil',[(cx+(x-cx)*.94,cz+(z-cz)*.96) for x,z in pts],h-.05,h+.02)
    for x,z,s,k_ in ((1.6,-44.8,1.42,0),(2.2,-50.3,1.3,3),(1.4,-61,1.45,1),(2.,-67.5,1.35,2)): tree(x,z,s,k_,'fig',.92)
    for i in range(46):
        z=RG.uniform(-51.5,-40.6);x=RG.choice([-2.2,-1.6,4.4])+RG.uniform(-.3,.4);put(Bm[int(RG.integers(0,2))]['hedge'],'front',(x,-z,.75+RG.uniform(0,.2)),(RG.uniform(-.3,.3),0,RG.uniform(0,6.28)),float(RG.uniform(.42,.7)))
    for z,a in ((-37.2,0.),(-55,0.),(-72.4,0.)): bench(-1.,z,a+math.pi)
    # ==== South west: Westfield south, with its entrance across the corner
    pl=Fr((-9.2,17.8),(-14.7,13.4));bx_('w_beige',-95,-28.6,0,13.2,13.3,74);bx_('w_beige',-28.7,-11.4,0,13.2,24.6,74);bx_('concrete',-95,-11.2,13.2,13.5,24.4,74.2)
    up=[(-9.35,18.05),(-14.6,13.85),(-15.3,14.9),(-17.95,14.9),(-17.95,12.05),(-28.55,12.05),(-28.55,24.8),(-11.3,24.8)];prism('dark',[up[0],up[1],up[2],up[7]],5.3,10.3);prism('dark',[up[2],up[3],(-18.,24.8),up[7]],5.3,10.3);prism('dark',[up[4],up[5],up[6],(-17.95,24.8)],5.45,10.55)
    prism('grey',[(-9.1,17.95),(-14.7,13.55),(-15.4,14.7),(-11.2,25)],10.3,10.6);prism('grey',[(-15.4,14.7),(-18.,14.7),(-18.,25),(-11.2,25)],10.3,10.6);prism('grey',[(-17.85,11.8),(-28.7,11.8),(-28.7,25),(-17.85,25)],10.55,10.95)
    pl.b('white',-.05,pl.L+.05,5.35,9.95,-.05,.12);pl.q('m3',.05,pl.L-.05,5.45,9.85,.126,((.252,.363),(.492,.363),(.492,.593),(.252,.593)));pl.b('grey',-.06,pl.L+.06,9.95,10.05,-.2,.2)
    g0=pl.L/2;WF=((.748,.604),(.930,.604),(.930,.676),(.748,.676));pl.b('steel2',2.35,4.75,4.42,5.18,-.42,-.30);pl.q('m3',2.40,4.70,4.46,5.14,-.294,WF)
    rs=Fr((-14.75,13.7),(-18.,15.0));rs.b('spandrel',0,rs.L,5.4,6.4,-.1,0);rs.b('w_box',0,rs.L,6.4,10.2,-.1,-.01);rs.grid('steel2',0,rs.L,6.4,10.2,3,2,.05,-.02,.04)
    sb=Fr((-18.,11.9),(-28.6,11.9));se=Fr((-18.,14.9),(-18.,11.9))
    for f,n in ((sb,6),(se,1)): f.b('dark',0,f.L,5.46,6.55,-.1,.02);f.b('w_box' if n>1 else 'w_orange',0,f.L,6.55,10.55,-.1,0.);f.grid('white',0,f.L,6.55,10.55,n,3,.085,-.02,.07);f.b('white',0,f.L,5.42,5.52,-.02,.10);f.b('white',-.05,f.L+.05,10.5,10.62,-.05,.12)
    for x in np.arange(-28.4,-17.8,1.2): bx_('grey',x-.02,x+.02,10.95,11.9,12.0,12.04)
    for y in (11.35,11.86): bx_('grey',-28.6,-17.9,y,y+.05,11.99,12.05)
    prism('timber',[(-9.15,17.8),(-14.7,13.35),(-18.,14.8),(-19.2,16.6),(-11.2,23.6)],5.26,5.31);prism('w_soffit',[(-18,12.05),(-28.6,12.05),(-28.6,16.),(-18,16.)],5.36,5.44)
    for x,z in ((-10.3,20.4),(-15.9,14.5),(-22.2,13.4),(-27.6,13.4)): column(x,z,5.4)
    dr=Fr((-11.6,22.9),(-18.9,16.6)) # the glass doors, a mint band above them, and the white waves of the ceiling
    dr.b('w_mintm',0,dr.L,3.25,4.35,-.12,0);dr.b('steel2',2.2,8.4,3.0,3.25,-.2,.10);[dr.b('steel2',u-.2,u+.2,0,3.0,-.2,.10) for u in (2.4,8.2)]
    for u0,u1 in ((2.62,3.6),(3.62,4.6),(6.1,7.05),(7.07,7.98)): dr.b('clear',u0,u1,.08,2.95,-.04,-.02);dr.grid('alu',u0,u1,.06,2.96,1,1,.09,-.07,.01)
    dr.b('w_shop',0,2.2,.1,3.25,-.1,-.05);dr.grid('steel2',0,2.2,.1,3.25,2,2,.05,-.05,.0);dr.b('w_shop',8.4,dr.L,.1,3.25,-.1,-.05);dr.grid('steel2',8.4,dr.L,.1,3.25,1,2,.05,-.05,.0)
    dr.b('m24',-1,dr.L,-.04,.012,-7.5,.0);dr.b('w_soffit',2.,8.6,3.02,3.1,-7.5,-.2);dr.b('roomwall',2.,2.2,0,3.1,-7.5,-.2);dr.b('roomwall',8.4,8.6,0,3.1,-7.5,-.2);dr.b('w_shop',2.,8.6,0,3.1,-7.6,-7.5);[dr.b('panel',u,u+.9,2.99,3.01,-d-.12,-d) for u in (3.2,5.0,6.8) for d in (1.4,3.2,5.0)];dr.b('w_red',2.6,5.2,2.2,2.8,-7.49,-7.45);dr.b('w_blue',5.6,8.,2.2,2.8,-7.49,-7.45)
    for i in range(4):
        for j in range(3): # sagging plates
            u0,u1=1.1+i*1.9,1.1+i*1.9+1.82;d0=.25+j*1.45;y=4.42+.17*j+.10*(i%2);n=6;v=[]
            for q in range(n+1): t=q/n;h=y-.16*math.sin(math.pi*t);v+=[dr.p(u0+(u1-u0)*t,h,d0),dr.p(u0+(u1-u0)*t,h+.12*j*.2,d0+1.38)]
            add('w_soffit',v+[[p[0],p[1]+.05,p[2]] for p in v],[[q*2,q*2+1,q*2+3,q*2+2] for q in range(n)]+[[q*2+2*n+2,q*2+2*n+4,q*2+2*n+5,q*2+2*n+3] for q in range(n)]+[[q*2,q*2+2,q*2+2*n+4,q*2+2*n+2] for q in range(n)]+[[q*2+1,q*2+2*n+3,q*2+2*n+5,q*2+3] for q in range(n)])
    for u in (1.,2.6,4.2,5.8,7.4,9.): a=dr.p(u,0,1.3);cyl('steel2',a[0],a[2],[(.06,0),(.06,.95),(.0,.97)],12)
    sh_=Fr((-18.9,15.6),(-25.2,15.6));sh_.b('w_shop',0,sh_.L,.15,3.7,-.12,-.05);sh_.b('w_char',0,sh_.L,3.7,5.4,-.12,.0);sh_.b('w_mintm',.1,sh_.L-.1,3.75,4.5,-.0,.05);sh_.grid('steel2',0,sh_.L,.15,3.7,4,1,.06,-.05,.02);dr2=Fr((-18.9,16.6),(-18.9,15.6));dr2.b('w_char',0,1,0,5.4,-.1,0)
    # the long front on the mall: arches between piers, banners, a slatted canopy
    ma=Fr((-25.2,12.7),(-94.,12.7));pw=6.6
    ma.b('w_beige',0,1.3,0,5.3,-.6,.8);wg=Fr((-25.2,15.6),(-25.2,13.2));wg.b('w_shop',0,wg.L,.15,3.7,-.12,-.05);wg.grid('steel2',0,wg.L,.15,3.7,2,1,.06,-.05,.02);wg.b('w_char',0,wg.L,3.7,5.4,-.12,0.);sp0=1.3
    y0_,ys,yt=4.7,7.9,12.6
    for i in range(10):
        a=i*pw+.9;b_=a+pw;ma.b('w_beige2',b_-.95,b_-.05,0,yt+.1,-.6,.34);ma.b('w_beige2',b_-1.05,b_+.05,yt-.35,yt+.1,-.6,.44)
        lo_=a;u0,u1=lo_+.35,b_-1.3;c=(u0+u1)/2;R_=(u1-u0)/2;arc_=lambda u:ys+2.9*math.sqrt(max(0.,1-((u-c)/R_)**2));n=18
        ma.b('w_beige',lo_-.05,u0,y0_,yt,-.55,0.);ma.b('w_beige',u1,b_-.9,y0_,yt,-.55,0.);ma.b('w_beige',u0,u1,y0_,6.0,-.55,0.);ma.b('w_beige2',u0-.05,u1+.05,5.92,6.06,-.5,.10)
        for q in range(n):
            a0,a1=u0+(u1-u0)*q/n,u0+(u1-u0)*(q+1)/n;h0,h1=arc_(a0),arc_(a1);v=[ma.p(u,y,d) for d in (-.55,0.) for u,y in ((a0,h0),(a1,h1),(a1,yt),(a0,yt))];add('w_beige',v,[[4,5,6,7],[0,1,5,4]]);v=[ma.p(u,y,d) for d in (-.02,.07) for u,y in ((a0,h0),(a1,h1),(a1,h1+.22),(a0,h0+.22))];add('w_beige2',v,[[4,5,6,7],[3,7,6,2],[0,1,5,4]])
        ma.b('w_dark',u0,u1,6.0,ys+3.,-.52,-.46);[ma.b('dark',u-.035,u+.035,6.0,arc_(u),-.46,-.38) for u in np.linspace(u0,u1,6)];[ma.b('dark',c-R_*math.sqrt(max(0,1-max(0,(y-ys)/2.9)**2)),c+R_*math.sqrt(max(0,1-max(0,(y-ys)/2.9)**2)),y-.03,y+.03,-.46,-.40) for y in (6.03,7.0,ys,8.9,9.8)]
        ma.b('w_beige',lo_ if i else 1.3,b_-.95,3.9,y0_,-.5,0.);ma.b('w_shop',lo_ if i else 1.4,b_-.95,.25,3.9,-.42,-.36);ma.grid('dark',lo_ if i else 1.4,b_-.95,.25,3.9,4,1,.07,-.36,-.28)
        u=b_-.5;p0,p1=ma.p(u,0,.55),ma.p(u,0,1.95)
        for s in (1,-1): l,r_=((p1,p0) if s>0 else (p0,p1));f=Fr((l[0]+.03*s,l[2]),(r_[0]+.03*s,r_[2]));f.q(('w_ban2','w_ban3','w_ban1')[i%3],0,1.4,6.2,12.1,0)
        for y in (6.1,12.12): ma.b('grey',u-.03,u+.03,y,y+.06,.3,2.05)
        cyl('grey',*(lambda p:(p[0],p[2]))(ma.p(u,0,2.05)),[(.05,5.9),(.05,12.4)],10)
    ma.b('w_beige2',-.0,68.6,yt+.1,yt+.45,-1.,.30);ma.b('w_beige',0,68.6,yt+.45,13.25,-1.,.05);ma.b('concrete',0,68.6,13.25,13.4,-1.2,.16)
    for d in np.arange(.15,2.3,.24): ma.b('steel',4.5,66,4.72,4.80,d,d+.08)
    for u in np.arange(4.6,66,3.3): ma.b('steel',u-.05,u+.05,4.58,4.74,0,2.35)
    for x in (-33,-58): cyl('grey',x,17,[(.08,13.3),(.07,18.4)],12);bx_('grey',x-.1,x+.9,18.35,18.45,16.9,17.1)
    # Hunter St south side of the same building
    he=Fr((-11.38,74),(-11.38,24.6))
    for u in np.arange(1.,46,6.4): he.b('w_beige2',u-.45,u+.45,0,13.2,0,.30);he.b('w_shop',u+.8,u+5.6,.25,3.7,.0,.05);he.grid('dark',u+.8,u+5.6,.25,3.7,3,1,.07,.05,.10);he.glazed('w_dark','dark',u+1.,u+5.4,6.2,9.4,4,2,.06,.03)
    for d in np.arange(.15,2.3,.24): he.b('steel',1.,46,4.5,4.58,d,d+.08)
    # ==== The mall: a plane tree, smaller trees, benches, pale umbrellas
    for x,z,s,k_ in ((-39.,-3.4,1.42,0),(-57,-3.6,1.3,2),(-74,-3.4,1.35,1),(-88,-3.,1.3,3)): tree(x,z,s,k_,'plane',1.12)
    for x,z,s,k_ in ((-31.2,7.4,.86,1),(-37.8,7.8,.92,2),(-64,7.6,1.,3),(-71.5,7.6,.95,0),(-80,7.4,1.,1)): tree(x,z,s,k_,'leaf',1.)
    for x,z in ((-39.,-3.4),(-57,-3.6),(-31.2,7.4),(-37.8,7.8)): bx_('w_podium',x-.75,x+.75,0,.03,z-.75,z+.75);bx_('soil',x-.6,x+.6,0,.04,z-.6,z+.6)
    for x,z,a in ((-29.2,6.6,math.pi),(-33.6,6.6,math.pi),(-36.6,-3.4,-math.pi/2),(-41.4,-3.4,math.pi/2),(-39,-1.2,0.),(-54.6,-3.6,-math.pi/2)): bench(x,z,a)
    for i in range(4): tent('sail',-43.6-i*3.7,6.,1.75,2.85,3.85,.3,True,'w_beige')
    for i in range(4):
        for q in (-.8,.8): x=-43.6-i*3.7+q;bx_('timber',x-.33,x+.33,.72,.76,5.7,6.36);bx_('dark',x-.03,x+.03,0,.72,6.0,6.06);bx_('dark',x-.2,x+.2,.43,.47,5.0,5.4);bx_('dark',x-.2,x+.2,.43,.47,6.6,7.0)
    for x,z in ((-41.2,4.4),(-41.2,7.6)): bx_('w_podium',x-.4,x+.4,0,.6,z-.4,z+.4);[put(Bm[i%2]['hedge'],'front',(x+RG.uniform(-.2,.2),-(z+RG.uniform(-.2,.2)),.8),(0,0,i),.55) for i in range(4)]
    for x in np.arange(-150,-101,9): [tree(float(x+RG.uniform(-3,3)),float(z+RG.uniform(-3,3)),float(RG.uniform(1.2,1.7)),int(RG.integers(0,4)),'leaf') for z in (-14,-6,2,10,18)]
    # green ends to both long views, where the next streets begin
    for x in np.arange(-26,34,5.2):
        for z in (-128,-137): tree(float(x+RG.uniform(-2,2)),float(z+RG.uniform(-3,3)),float(RG.uniform(1.2,1.7)),int(RG.integers(0,4)),'leaf')
    for z in np.arange(-9,14,4.6): tree(-107+float(RG.uniform(-2,2)),float(z),float(RG.uniform(1.,1.3)),int(RG.integers(0,4)),'leaf')
    bx_('w_brick',-24,30,0,7.5,-160,-146);bx_('w_grey',-24.4,30.4,7.5,7.9,-160.4,-145.6);[Fr((-24,-145.98),(30,-145.98)).glazed('w_dark','white',u,u+2.4,y,y+1.5,3,1,.06,.03) for u in np.arange(1.5,51,4.4) for y in (1.,4.6)]
    # ---- soft light on the shaded side of the plaza, as a camera would open up for it
    def soft(x,y,z,tx,ty,tz,w,h,e):
        l=bpy.data.lights.new('soft','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=e;l.color=(1.,.95,.88);o=bpy.data.objects.new('soft',l);a_=Vector((x,-z,y));o.location=a_;o.rotation_euler=(Vector((tx,-tz,ty))-a_).to_track_quat('-Z','Y').to_euler();C['front'].objects.link(o);o.visible_camera=False;o.visible_glossy=False
    soft(-3.,15.,-4.,-18.,3.5,16.,16,8,SOFT[0]);soft(-30.,16.,-12.,-42,4.5,13.,30,8,SOFT[1]);soft(2.,4.4,33.,2.,0.,33.,14,14,SOFT[2]);soft(-1.,14.,-40.,-10.8,3.,-34.,24,8,SOFT[3])
    # ==== South east: the café's street front runs on round the corner, and the domed building stands behind the bridge
    ring('shade',0,0,27.1,32.6,0,4.7,40.02,66,9);ring('w_shop',0,0,27.0,27.12,.25,3.5,40.02,66,9);ring('pale',0,0,26.88,27.12,3.5,4.7,40.02,66,9);ring('steel',0,0,26.9,27.12,0,.25,40.02,66,9);ring('pale',0,0,27.0,32.62,0,4.7,65.98,66.2,1)
    [ring('steel',0,0,26.94,27.0,.25,3.5,a-.08,a+.08,1) for a in np.arange(42,66.1,3.2)]
    body=[(61,16.6),(35.2,16.6),(23.6,24.6),(16.6,31.4),(11.4,34.),(11.4,52),(61,52)];prism('w_beige',body,0,13.4);prism('concrete',[(61.2,16.4),(35.1,16.4),(23.4,24.4),(16.4,31.2),(11.2,33.9),(11.2,52.2),(61.2,52.2)],13.4,13.75)
    t2=[(57,21),(36.5,21),(26,28),(18,35),(18,50),(57,50)];prism('w_beige2',t2,13.7,17.4);prism('concrete',[(57.2,20.8),(36.4,20.8),(25.8,27.8),(17.8,34.9),(17.8,50.2),(57.2,50.2)],17.4,17.7)
    cx,cz=32.6,28.6
    for f in (Fr((36.5,21),(26,28)),Fr((26,28),(18,35)),Fr((57,21),(36.5,21))): f.glazed('w_dark','dark',.8,f.L-.8,14.2,16.6,max(3,int(f.L/1.6)),1,.07,.02)
    cyl('w_beige',cx,cz,[(6.1,17.5),(6.1,19.0),(5.7,19.0)],48);cyl('w_dark',cx,cz,[(5.6,19.0),(5.6,21.0)],48);cyl('w_beige',cx,cz,[(5.7,21.0),(6.0,21.0),(6.0,22.2),(6.5,22.35),(6.5,22.6)],48);cyl('w_grey',cx,cz,[(6.5,22.6),(5.2,24.0),(3.4,25.2),(1.5,26.2),(.55,26.6)],48);cyl('w_beige',cx,cz,[(.5,26.5),(.5,27.3),(.62,27.35),(.05,28.0),(.05,33.)],20)
    for a in np.arange(0,360,15): c,s=math.cos(math.radians(a)),math.sin(math.radians(a));cyl('w_beige',cx+5.62*c,cz+5.62*s,[(.16,19.),(.16,21.)],8)
    for f,us in ((Fr((61,16.6),(35.2,16.6)),np.arange(1.6,25,3.6)),(Fr((35.2,16.6),(23.6,24.6)),np.arange(1.2,13,3.6)),(Fr((23.6,24.6),(16.6,31.4)),np.arange(1.,9,3.6)),(Fr((11.4,34.),(11.4,52)),np.arange(1.4,17,3.6))):
        for u in us:
            for y in (5.3,9.3): f.glazed('w_dark','white',u,u+2.2,y,y+2.0,3,1,.06,.03);f.b('concrete',u-.1,u+2.3,y-.16,y-.03,-.1,.14)
        f.b('concrete',0,f.L,8.3,8.55,-.1,.12)
    for f in (Fr((11.4,34.),(11.4,52)),Fr((16.6,31.4),(11.4,34)),Fr((23.6,24.6),(16.6,31.4))): f.b('w_char',0,f.L,0,4.3,-.3,.03);f.b('w_shop',.4,f.L-.4,.35,3.3,.03,.06);f.grid('steel',.4,f.L-.4,.35,3.3,max(3,int(f.L/1.7)),1,.06,.06,.11);f.b('w_soffit',0,f.L,3.55,3.65,0,1.9);f.b('w_leafgreen',0,f.L,3.55,4.05,1.85,1.95)
    ln_=Fr((61,16.6),(35.2,16.6));ln_.b('concrete',.3,ln_.L-.3,0,.45,0,.10)
    for u in np.arange(.5,ln_.L-3.2,3.6): ln_.b('w_dark',u,u+3.1,.45,3.0,.02,.05);ln_.grid('white',u,u+3.1,.45,3.0,3,1,.07,.05,.11);ln_.b('white',u,u+3.1,2.3,2.37,.05,.10)
    v=[ln_.p(u,y,d) for u in (.0,ln_.L) for y,d in ((4.5,0),(3.15,3.4),(3.05,3.4),(4.38,0))];add('w_tile',v,[[0,1,5,4],[1,2,6,5],[2,3,7,6],[0,4,7,3],[0,3,2,1],[4,5,6,7]])
    for u in np.arange(.2,ln_.L,3.6): ln_.b('white',u-.07,u+.07,0,3.1,3.1,3.24)
    ln_.b('brick',4.6,ln_.L-.3,0,.62,3.5,4.1);[put(Bm[i%2]['hedge'],'front',(36+i*.62,-(12.75+RG.uniform(-.08,.08)),.78),(0,0,float(RG.uniform(0,6))),.62) for i in range(34)]
    # Hunter St south: trees, umbrellas, and Westfield again at the far end
    for x,z,s,k_ in ((5.6,37,1.1,1),(-4.6,41,1.05,2),(5.4,49,1.15,3),(-4.4,54,1.1,0),(4.8,62,1.15,2),(-4.8,67,1.1,1)): tree(x,z,s,k_,'plane',1.05)
    for x,z in ((.4,34.5),(.8,45.5),(.2,58.)): tent('sail',x,z,1.7,2.8,3.7,.28,True)
    for x,z,a in ((-3.6,36.4,math.pi/2),(4.4,42.4,-math.pi/2),(-3.6,48,math.pi/2)): bench(x,z,a)
    for x,z in ((-1.,31.4),(3.6,31.6)): bx_('w_podium',x-1.1,x+1.1,0,.55,z-.45,z+.45);[put(Bm[i%2]['hedge'],'front',(x-.8+i*.4,-z,.72),(0,0,i*1.3),.5) for i in range(5)]
    bx_('w_beige',-12,30,0,13,76,96);bx_('w_mintm',-10,12,4.2,5.6,75.9,76.02);bx_('w_shop',-9,11,.2,4.,75.9,76.02);bx_('concrete',-12,30,13,13.3,75.8,96)
    # slatted steel wings above both entrance panels, tipped up towards the sky
    for f,wh in ((pl,'front'),(Fr((8.05,-18.95),(13.45,-15.4)),'extra')):
        WH[0]=wh
        for u in np.linspace(-.6,f.L+.6,5): v=[f.p(q,y,d) for q in (u-.05,u+.05) for y,d in ((9.9,-1.8),(11.9,2.5),(11.75,2.5),(9.75,-1.8))];add('shade',v,[[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]])
        for i in range(15): t=i/14;f.b('steel',-.7,f.L+.7,9.92+2.*t+.03,9.92+2.*t+.10,-1.8+4.3*t-.06,-1.8+4.3*t+.06)
    # ---- hand everything to Blender
    for (wh,m),L in PM.items():
        by={}
        for v,f in L: by.setdefault(f.shape[1],[]).append((v,f))
        for kk,l in by.items():
            o=0;V=[];F_=[]
            for v,f in l: V.append(v);F_.append(f+o);o+=len(v)
            mesh('w_'+m,b3(np.concatenate(V)),np.concatenate(F_),M[m],wh).data.shade_flat()   # the faces share corners, and Blender would round them off
    for (wh,m),L in SM.items():
        o=0;V=[];F_=[]
        for v,f in L: V.append(v);F_.append(f+o);o+=len(v)
        ob=mesh('w_s_'+m,b3(np.concatenate(V)),np.concatenate(F_),M[m],wh,smooth=True);ob.data.set_sharp_from_angle(angle=math.radians(38))
    for (wh,m),L in PQ.items():
        v=np.array([p for p,_ in L],'f4').reshape(-1,3);u=np.array([u for _,u in L],'f4').reshape(-1,2);mesh('w_q_'+m,b3(v),np.arange(len(v)).reshape(-1,4),M[m],wh,uv=u)
    print('plaza: boxes and shapes',sum(len(l) for l in PM.values()),'pictures',sum(len(l) for l in PQ.values()))
