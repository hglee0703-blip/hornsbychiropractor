# checkfilm.py LEG(1-7): do the first and last film frames match the stop photos, and is there any flicker or jump in between?
import sys,glob,numpy as np,cv2;from grade import grade
from paths import *;n=int(sys.argv[1]);F=sorted(glob.glob(D+f'film/{"abcdefg"[n-1]}/[0-9]*.png'));fin=lambda f:grade(cv2.imread(f)[...,::-1].astype('f4')/255)
for f,s in ((F[0],n),(F[-1],n+1)):
    a=fin(f);b=cv2.resize(cv2.imread(D+f'fin/photo{s}.png')[...,::-1],(1080,720),interpolation=cv2.INTER_AREA).astype('f4')/255;d=a-b
    g=lambda x:cv2.GaussianBlur(x.mean(-1).astype('f4'),(0,0),1.5);sh,r=cv2.phaseCorrelate(g(a).astype('f8'),g(b).astype('f8'));print('film',n,'against photo',s,'mean colour shift',(d.mean((0,1))*255).round(2),'typical',round(float(np.abs(d).mean()*255),2),'moved by px',np.round(sh,2))
M=np.array([cv2.resize(cv2.imread(f),(54,36),interpolation=cv2.INTER_AREA).astype('f4') for f in F]);m=M.mean((1,2,3));j=np.abs(np.diff(m));e=np.abs(np.diff(M,axis=0)).mean((1,2,3));acc=np.abs(M[2:]-2*M[1:-1]+M[:-2]).mean((1,2,3));print('frames',len(F),'largest brightness step',j.max().round(2),'at',int(j.argmax()),'| largest unevenness',acc.max().round(2),'at',int(acc.argmax())+1,'typical',np.median(acc).round(2))
