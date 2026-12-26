# Drawn side, front and rear maps for the parked cars (windows, trims, lamps) plus their body outlines.
import numpy as np, math
from PIL import Image, ImageDraw
from paths import *;D+='tex/';S=420  # pixels per metre
KIND={
 'van':dict(L=4.84,W=1.72,H=1.98,wheel=[.86,3.78],r=.335,
  top=[(0,.62),(.02,.98),(.10,1.13),(.30,1.24),(.86,1.84),(1.02,1.92),(1.35,1.965),(2.6,1.98),(4.2,1.965),(4.62,1.93),(4.78,1.80),(4.84,1.2),(4.84,.55)],
  belt=[(0,.95),(.4,1.10),(4.84,1.12)],wide=[(0,.66),(.10,.76),(.35,.83),(.9,.855),(4.3,.86),(4.7,.835),(4.84,.79)],roof=.735,
  side=[[(.52,1.16),(.60,1.12),(1.92,1.12),(1.92,1.70),(1.04,1.72)]],seams=[[(.50,.42),(.46,1.10),(1.0,1.80)],[(1.98,.40),(1.98,1.86)],[(3.28,.44),(3.28,1.86)],[(1.98,1.10),(4.70,1.10)]],
  front=dict(glass=[(-.70,1.18),(.70,1.18),(.62,1.80),(-.62,1.80)],lamp=[(.44,.80,.36,.20)],grille=(.42,.70,.90),lower=(.70,.36,.52)),
  rear=dict(glass=[(-.62,1.18),(.62,1.18),(.58,1.70),(-.58,1.70)],lamp=[(.70,.78,.13,.42)],lower=(.80,.36,.50))),
 'hatch':dict(L=4.24,W=1.78,H=1.47,wheel=[.80,3.40],r=.32,
  top=[(0,.52),(.03,.70),(.16,.80),(.50,.90),(1.12,.985),(1.30,1.03),(1.95,1.40),(2.25,1.455),(2.75,1.47),(3.35,1.43),(3.80,1.33),(4.06,1.06),(4.20,.94),(4.24,.60)],
  belt=[(0,.70),(.6,.86),(1.3,.92),(3.2,.98),(4.0,1.02),(4.24,.98)],wide=[(0,.60),(.12,.74),(.4,.84),(.9,.88),(3.3,.89),(3.9,.85),(4.15,.77),(4.24,.68)],roof=.60,
  side=[[(1.52,.99),(2.42,1.01),(2.42,1.385),(2.10,1.375)],[(2.49,1.01),(3.28,1.035),(3.30,1.34),(2.49,1.385)],[(3.35,1.04),(3.62,1.06),(3.52,1.27),(3.36,1.33)]],seams=[[(1.26,.34),(1.22,.70),(1.40,.94),(2.0,1.40)],[(2.45,.30),(2.45,1.40)],[(3.02,.42),(3.30,.74),(3.33,1.02),(3.33,1.36)],[(1.2,.80),(3.9,.86)]],
  front=dict(glass=[(-.72,.99),(.72,.99),(.58,1.36),(-.58,1.36)],lamp=[(.44,.66,.36,.14)],grille=(.46,.52,.64),lower=(.62,.26,.42)),
  rear=dict(glass=[(-.58,1.04),(.58,1.04),(.52,1.34),(-.52,1.34)],lamp=[(.50,.86,.26,.15)],lower=(.66,.28,.44))),
 'suv':dict(L=4.52,W=1.86,H=1.68,wheel=[.84,3.58],r=.36,
  top=[(0,.60),(.03,.86),(.16,.97),(.55,1.05),(1.10,1.11),(1.26,1.15),(1.86,1.57),(2.2,1.65),(3.0,1.68),(3.7,1.64),(4.10,1.56),(4.34,1.20),(4.48,1.05),(4.52,.66)],
  belt=[(0,.84),(.6,1.0),(1.3,1.05),(3.4,1.10),(4.52,1.10)],wide=[(0,.64),(.12,.78),(.4,.88),(.9,.92),(3.6,.93),(4.2,.88),(4.42,.80),(4.52,.70)],roof=.66,
  side=[[(1.48,1.12),(2.46,1.14),(2.46,1.56),(2.02,1.545)],[(2.53,1.14),(3.40,1.165),(3.42,1.53),(2.53,1.56)],[(3.48,1.17),(3.94,1.19),(3.80,1.47),(3.49,1.525)]],seams=[[(1.22,.40),(1.18,.80),(1.36,1.07),(1.94,1.58)],[(2.49,.36),(2.49,1.58)],[(3.16,.50),(3.44,.86),(3.46,1.15),(3.46,1.54)],[(1.2,.92),(4.2,.97)]],
  front=dict(glass=[(-.76,1.11),(.76,1.11),(.64,1.54),(-.64,1.54)],lamp=[(.46,.80,.36,.13)],grille=(.50,.62,.84),lower=(.66,.32,.50)),
  rear=dict(glass=[(-.64,1.18),(.64,1.18),(.58,1.52),(-.58,1.52)],lamp=[(.52,.92,.28,.16)],lower=(.72,.34,.52)))}
def maps(k,c):
    """R glass, G black trim, B lamps; second image: panel gaps as height."""
    A=2
    def canvas(w,h): im=Image.new('RGB',(int(w*S*A),int(h*S*A)));return im,ImageDraw.Draw(im)
    def put(im,name): im.resize((im.width//A,im.height//A),Image.LANCZOS).save(D+f'car_{k}_{name}.png')
    H=2.2;L,W=c['L'],c['W'];P=lambda x,z:(x*S*A,(H-z)*S*A);px=S*A
    im,d=canvas(L,H);gap,g=canvas(L,H);g.rectangle([0,0,gap.width,gap.height],fill=(255,)*3)
    for w in c['side']:
        q=[P(*p) for p in w];d.line(q+q[:2],fill=(0,255,0),width=int(.050*px),joint='curve');d.polygon(q,fill=(255,0,0))
    for x in c['wheel']:
        r=(c['r']+.055)*px;X,Z=P(x,c['r']);d.ellipse([X-r,Z-r,X+r,Z+r],fill=(0,255,0))
    d.rectangle([*P(0,.30 if k!='van' else .36),*P(L,0)],fill=(0,255,0));d.line([P(.25,.56),P(c['wheel'][0]-c['r']-.08,.56)],fill=(0,0,0),width=2)
    for s in c['seams']: g.line([P(*p) for p in s],fill=(0,0,0),width=int(.009*px),joint='curve')
    for s in c['side'][:2 if k!='van' else 1]:
        x=max(p[0] for p in s)-.20;z=min(p[1] for p in s)-.11;d.rounded_rectangle([*P(x-.10,z+.013),*P(x+.10,z-.013)],int(.012*px),fill=(0,120,0))
    lamp=c['front']['lamp'][0];X0,Z0=P(0,lamp[1]+lamp[3]/2);X1,Z1=P(.34 if k!='van' else .20,lamp[1]-lamp[3]/2);d.rounded_rectangle([X0-40,Z0,X1,Z1],int(.05*px),fill=(0,0,178));d.rounded_rectangle([X0-40,Z1-.034*px,X1-.03*px,Z1-.014*px],int(.009*px),fill=(0,0,255))
    lamp=c['rear']['lamp'][0];X0,Z0=P(L-(.22 if k!='van' else .07),lamp[1]+lamp[3]/2);X1,Z1=P(L,lamp[1]-lamp[3]/2);d.rounded_rectangle([X0,Z0,X1+40,Z1],int(.03*px),fill=(0,0,255));put(im,'side');put(gap,'sidegap')
    for end in ('front','rear'):
        e=c[end];im,d=canvas(W+.1,H);gap,g=canvas(W+.1,H);g.rectangle([0,0,gap.width,gap.height],fill=(255,)*3);Q=lambda y,z:((y+W/2+.05)*px,(H-z)*px)
        q=[Q(*p) for p in e['glass']];d.line(q+q[:2],fill=(0,255,0),width=int(.05*px),joint='curve');d.polygon(q,fill=(255,0,0))
        for y,z,w,h in e['lamp']:
            for s in (-1,1):
                m=s*(y+w/2);front=end=='front';d.rounded_rectangle([*Q(m-w/2,z+h/2),*Q(m+w/2,z-h/2)],int(min(w,h)*.35*px),fill=(0,0,178 if front else 255))
                if not front: continue
                # behind the clear cover: two round reflectors in a dark housing, and a light strip below them
                r=h*(.36 if k!='van' else .30)
                for o in (-.075,.085): X,Z=Q(m+s*o,z+h*.08);d.ellipse([X-r*px,Z-r*px,X+r*px,Z+r*px],fill=(0,0,255));q=r*.42;d.ellipse([X-q*px,Z-q*px,X+q*px,Z+q*px],fill=(0,0,205))
                d.rounded_rectangle([*Q(m-w/2+.03,z-h/2+.034),*Q(m+w/2-.03,z-h/2+.014)],int(.009*px),fill=(0,0,255))
        if 'grille' in e:
            w,a,b=e['grille'];d.rounded_rectangle([*Q(-w,b),*Q(w,a)],int(.04*px),fill=(0,255,0))
            for i in range(1,5): z=a+(b-a)*i/5;d.line([Q(-w+.03,z),Q(w-.03,z)],fill=(0,90,0),width=int(.008*px))
        w,a,b=e['lower'];d.rounded_rectangle([*Q(-w,b),*Q(w,a)],int(.04*px),fill=(0,255,0));d.rectangle([*Q(-W,.27),*Q(W,0)],fill=(0,255,0))
        if end=='rear': zz=min(p[1] for p in e['glass']);g.line([Q(-.74,1.0 if k!='van' else 1.86),Q(-.72,.60),Q(.72,.60),Q(.74,1.0 if k!='van' else 1.86)],fill=(0,0,0),width=int(.009*px),joint='curve')
        put(im,end);put(gap,end+'gap')
def body(c,NX=150,NS=26):
    """Lofted shell: x along the car, half sections mirrored."""
    L=c['L'];x=L*(.5-.5*np.cos(np.linspace(0,np.pi,NX)))*.5+np.linspace(0,L,NX)*.5
    def curve(p,smooth=5):
        a=np.array(p);y=np.interp(x,a[:,0],a[:,1]);k=np.ones(smooth)/smooth;q=np.pad(y,smooth//2,mode='edge');return np.convolve(q,k,'valid')
    top=curve(c['top'],3);belt=np.minimum(curve(c['belt']),top-.02);wide=curve(c['wide'],5);zb=np.full(NX,.24)+.10*np.clip((.45-x)/.45,0,1)**2+.12*np.clip((x-L+.5)/.5,0,1)**2
    cab=np.clip((top-belt)/(c['H']-belt.max()),0,1);cab=cab*cab*(3-2*cab)
    t=np.linspace(0,1,NS);Y=np.zeros((NX,NS*2+6));Z=np.zeros_like(Y)
    for i in range(NX):
        w=wide[i];b=belt[i];h=top[i];zl=zb[i]
        # underside, sill, door, shoulder
        y=[0,w*.75];z=[zl,zl];s=np.linspace(0,1,NS);yy=w*(.93+.07*np.sin(np.pi*np.clip(s*.93+.06,0,1)));zz=zl+.02+(b-zl-.02)*s;yy[0]=w*.90
        y+=list(yy);z+=list(zz)
        # glasshouse or bonnet: lean in, then round over to the centre line
        wr=c['roof']*(1-cab[i])*1.15+c['roof']*cab[i];wr=min(wr,yy[-1]*.94);u=np.linspace(0,1,NS+2)[1:]
        lean=np.minimum(u/.62,1);turn=np.clip((u-.62)/.38,0,1);edge=.10*cab[i]+.035
        yl=yy[-1]+(wr-yy[-1])*lean;zl2=b+(max(h-edge,b)-b)*lean;ang=turn*np.pi/2
        yc=np.where(turn>0,wr*np.cos(ang)**.42,yl);zc=np.where(turn>0,max(h-edge,b)+(h-max(h-edge,b))*np.sin(ang)**.75,zl2)
        y+=list(yc);z+=list(zc);y.append(0);z.append(h);Y[i,:len(y)]=y;Z[i,:len(z)]=z;m=len(y)
    Y=Y[:,:m];Z=Z[:,:m];V=np.concatenate([np.stack([np.repeat(x[:,None],m,1),Y,Z],-1),np.stack([np.repeat(x[:,None],m,1),-Y,Z],-1)])
    idx=lambda i,j,o:(o*NX+i)*m+j;F=[]
    for i in range(NX-1):
        for j in range(m-1):
            F.append((idx(i,j,0),idx(i+1,j,0),idx(i+1,j+1,0),idx(i,j+1,0)));F.append((idx(i,j,1),idx(i,j+1,1),idx(i+1,j+1,1),idx(i+1,j,1)))
    for o in (0,1):
        for e in (0,NX-1):
            for j in range(1,m//2):
                a=(idx(e,j,o),idx(e,j+1,o),idx(e,m-2-j,o),idx(e,m-1-j,o));F.append(a if (o==0)==(e==0) else a[::-1])
    return V.reshape(-1,3),np.array(F)
if __name__=='__main__':
    for k,c in KIND.items(): maps(k,c);v,f=body(c);np.savez(D+f'car_{k}.npz',v=v.astype('f4'),f=f.astype('i4'));print(k,len(v),len(f))
