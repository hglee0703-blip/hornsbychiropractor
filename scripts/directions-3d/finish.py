# finish.py photos|arounds|map-wide|map-tall [N..] : colour-finish the renders and write the web pictures
import sys,os,numpy as np;from PIL import Image;from grade import grade
import cv2
from paths import *;O=os.environ.get('OUT',D+'final/');os.makedirs(O,exist_ok=True);kb=lambda f:round(os.path.getsize(f)/1024)
Q=dict(photo=int(os.environ.get('QP','78')),around=int(os.environ.get('QA','70')),small=int(os.environ.get('QS','55')),map=int(os.environ.get('QM','80')))
def fin(im): return Image.fromarray((grade(np.asarray(im.convert('RGB'),'f4')/255)*255+.5).astype('u1'))
def save(im,name,q,**k): f=O+name+'.webp';im.save(f,quality=q,method=6,**k);print(name,im.size,kb(f),'KB',flush=True)
kind,ids=sys.argv[1],sys.argv[2:]
if kind=='photos':
    for i in ids:
        im=Image.open(D+f'stills/photo{i}.png').convert('RGB');w,h=im.size;im=fin(im.crop(((w-1920)//2,(h-1280)//2,(w-1920)//2+1920,(h-1280)//2+1280)));im.save(D+f'fin/photo{i}.png');save(im,f'stop-{i}',Q['photo'])
elif kind=='arounds':
    for i in ids: im=fin(Image.open(D+f'stills/around{i}.png'));save(im,f'around-{i}',Q['around']);save(im.resize((1024,round(1024*im.height/im.width)),Image.LANCZOS),f'around-{i}-small',Q['small'])
else:
    a=np.asarray(Image.open(ids[0]).convert('RGBA'),'f4')/255;c=grade(a[...,:3]);al=a[...,3];h,w=al.shape
    # Outside the model there is only its shadow: smooth the grain out of it and let it end before the edge of the picture.
    solid=cv2.dilate((al>.97).astype('u1'),np.ones((5,5),'u1')).astype('f4');free=1-solid;s=w/250;sh=cv2.GaussianBlur(al*free,(0,0),s)/np.maximum(cv2.GaussianBlur(free,(0,0),s),1e-3);sh=np.clip((sh-.035)/.965,0,1)
    yy,xx=np.mgrid[0:h,0:w];e=np.clip(np.minimum(np.minimum(xx,w-1-xx)/w,np.minimum(yy,h-1-yy)/h)/.03,0,1);sh*=e*e*(3-2*e)
    near=cv2.GaussianBlur(solid,(0,0),1.2);al=np.where(free>0,sh*(1-near)+al*near,al);dark=np.where((free>0)[...,None]&(al<.6)[...,None],np.array([.10,.13,.17],'f4'),c)
    save(Image.fromarray((np.dstack([dark,al])*255+.5).astype('u1')),kind,Q['map'],alpha_quality=85)
